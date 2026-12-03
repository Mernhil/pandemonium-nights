class_name Player
extends Node2D
## The hero. The node position is the feet. Moves with the move_* actions; takes contact damage.

signal health_changed(health: float, max_health: float)
signal died
signal dashed  # a dash started (stamina pips in the HUD read dash_charges / dash_max)

var hero_id: String
var def: Dictionary
var sprite: AnimatedSprite2D
var health: float
var max_health: float
var hit_radius: float
var velocity := Vector2.ZERO
var _invulnerable := 0.0
## Staff tip from the feet for the PixelLab mages, facing right (user, 3 Dec 2026: beams and bolts leave the staff).
const STAFF_TIPS := {"mage_sun": Vector2(-6, -25), "mage_lich": Vector2(-1, -20),
	# the butlers' cane knob (48x44, feet (24, 39))
	"demon_butler": Vector2(6, -16), "demon_butler_time": Vector2(6, -16), "demon_butler_master": Vector2(6, -16),
	"demon_butler_service": Vector2(6, -16), "demon_butler_lord": Vector2(6, -16)}
const STAFF_TIP := Vector2(6, -23)
var look := ""  # the SpriteFrames key the hero wears
var _busy_anim := ""  # attack or hurt playing; walk/idle wait for it
var _revived := false
var _autopilot_angle := 0.0
var _bot_dir := Vector2.RIGHT  # the decent bot's heading
var _bot_think := 0.0
var _layers: Array[AnimatedSprite2D] = []
var _face_lock := 0.0  # keep facing the swing for a moment
var block_guard: Callable  # Bastion: returns true when a shield takes the hit
var death_guard: Callable  # Lich King: returns true when it takes over a death (ghost form)
var ghost := false
var world_map: WorldMap  # Lich King ghost form: cannot be hurt
var arena_center := Vector2.ZERO
var arena_radius := 0.0  # > 0 while the boss arena is closed
var enemies: EnemyManager  # autopilot dodges with it
# Dash: a short burst in the move direction, untouchable for a moment. Charges refill one at a time.
var dash_max := 1
var dash_charges := 1.0  # fractional while a pip refills
var _dash_left := 0.0
var _dash_dir := Vector2.ZERO
var _ghost_left := 0.0
var _facing := Vector2.RIGHT
var dash_count := 0  # smoke test report
var slow := 0.0  # smog and other hazards: 0.35 = 35% slower (a dash ignores it)
var _slow_left := 0.0


func setup(id: String) -> void:
	hero_id = id
	def = GameData.hero(id)
	hit_radius = float(def["tune_hit_radius"])
	sprite = AnimatedSprite2D.new()
	# The active family recolours the hero (subclass accessory layers removed by the user, 3 Dec 2026).
	look = Upgrades.look(id)
	sprite.sprite_frames = GameData.sprite_frames(look)
	sprite.offset = Vector2(0, -17)
	sprite.animation_finished.connect(_on_animation_finished)
	add_child(sprite)
	max_health = _max_health()
	health = max_health
	dash_max = int(def["tune_dash_charges"])
	dash_charges = dash_max
	sprite.play("idle")
	GameState.boons_changed.connect(_on_boons_changed)


func _process(delta: float) -> void:
	var dir := Input.get_vector("move_left", "move_right", "move_up", "move_down")
	if GameState.autopilot:
		if GameState.autopilot_skill == "decent":
			dir = _bot_move(delta)
		else:
			_autopilot_angle += delta * 0.35
			dir = Vector2.from_angle(_autopilot_angle)
			var boss: EnemyManager.Enemy = enemies.boss_in_range(position, 100000.0) if enemies != null and arena_radius > 0.0 else null
			if boss != null:  # boss fight: circle the boss at the base weapon's reach
				var to := boss.center() - position
				dir = (to.orthogonal().normalized() + to.normalized() * clampf((to.length() - _bot_reach()) / 40.0, -1.0, 1.0)).normalized()
	if dir != Vector2.ZERO:
		_facing = dir.normalized()
	_tick_dash(delta)
	if (Input.is_action_just_pressed("dash") or (GameState.autopilot and _autopilot_wants_dash())) and dash_charges >= 1.0 and _dash_left <= 0.0:
		_start_dash()
	_slow_left = maxf(0.0, _slow_left - delta)
	if _slow_left <= 0.0:
		slow = 0.0
	velocity = dir * float(def["tune_move_speed"]) * GameState.pct("move_speed_pct") * (1.0 - slow)
	if _dash_left > 0.0:
		velocity = _dash_dir * float(def["tune_dash_distance"]) / float(def["tune_dash_time"])
	if world_map != null:
		position = world_map.slide(position, velocity * delta)
	else:
		position += velocity * delta
	if arena_radius > 0.0 and position.distance_to(arena_center) > arena_radius:
		position = arena_center + (position - arena_center).limit_length(arena_radius)
	_face_lock = maxf(0.0, _face_lock - delta)
	if absf(dir.x) > 0.01 and _face_lock <= 0.0:
		sprite.flip_h = dir.x < 0.0
	if _busy_anim == "":
		var anim := "walk" if dir != Vector2.ZERO else "idle"
		if sprite.animation != anim:
			sprite.play(anim)
	_sync_layers()
	_invulnerable = maxf(_invulnerable - delta, 0.0)
	if not GameState.has_jackpot("blood_price"):
		heal(GameState.mod("regen_per_sec") * delta)


## Where a staff shot starts: the staff tip, mirrored when the hero faces left.
func staff_tip() -> Vector2:
	var tip: Vector2 = STAFF_TIPS.get(look, STAFF_TIP)
	return position + Vector2(-tip.x if sprite.flip_h else tip.x, tip.y)


## anim: attack, attack_up or attack_down (the Paladin). face: -1/1 turns the hero toward the swing.
func play_attack(anim := "attack", face := 0.0) -> void:
	if _busy_anim == "hurt":
		return
	if not sprite.sprite_frames.has_animation(anim):
		anim = "attack"
		if not sprite.sprite_frames.has_animation(anim):
			return
	if face != 0.0:
		sprite.flip_h = face < 0.0
		_face_lock = 0.3
	_busy_anim = anim
	sprite.play(anim)


func apply_slow(amount: float, time: float) -> void:
	slow = maxf(slow, amount)
	_slow_left = maxf(_slow_left, time)


# --- Dash -------------------------------------------------------------------------------------

func _start_dash() -> void:
	dash_charges -= 1.0
	_dash_dir = _facing
	_dash_left = float(def["tune_dash_time"])
	_invulnerable = maxf(_invulnerable, float(def["tune_dash_invulnerable"]))
	_ghost_left = 0.0
	var dust := AnimatedSprite2D.new()
	dust.sprite_frames = GameData.sprite_frames("fx_dash_dust")
	dust.offset = Vector2(0, -3)  # 32x20, ground centre (16, 13)
	dust.position = position
	dust.flip_h = _dash_dir.x < 0.0
	dust.z_index = -1
	dust.animation_finished.connect(dust.queue_free)
	get_parent().add_child(dust)
	dust.play("default")
	dash_count += 1
	dashed.emit()


func _tick_dash(delta: float) -> void:
	if dash_charges < dash_max:
		dash_charges = minf(dash_max, dash_charges + delta / float(def["tune_dash_recharge"]))
	if _dash_left <= 0.0:
		return
	_dash_left -= delta
	_ghost_left -= delta
	if _ghost_left <= 0.0:
		_ghost_left = 0.035
		_after_image()


## A fading copy of the hero's current frame, tinted in the hero's colour.
func _after_image() -> void:
	var tex := sprite.sprite_frames.get_frame_texture(sprite.animation, sprite.frame)
	if tex == null:
		return
	var g := Sprite2D.new()
	g.texture = tex
	g.offset = sprite.offset
	g.flip_h = sprite.flip_h
	g.position = position
	var glow := CanvasItemMaterial.new()
	glow.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	glow.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	g.material = glow
	g.modulate = Color(def["dash_tint"])
	g.modulate.a = 0.75
	get_parent().add_child(g)
	var tw := g.create_tween()
	tw.tween_property(g, "modulate:a", 0.0, 0.22)
	tw.tween_callback(g.queue_free)


## Smoke tests: dash away when enemies crowd the hero.
func _autopilot_wants_dash() -> bool:
	if enemies == null or dash_charges < 1.0:
		return false
	if Shots.enabled() and dash_count == 0 and GameState.time >= 3.88:
		return true  # the 4 s screenshot catches a dash in flight
	var close := enemies.query_circle(position, 22.0)
	if GameState.autopilot_skill == "decent":
		if close.size() < 2:
			return false
		_facing = _bot_dir  # dash along the bot's escape line, not straight back
		return true
	if close.size() < 3:
		return false
	var away := Vector2.ZERO
	for e in close:
		away += position - e.pos
	if away != Vector2.ZERO:
		_facing = away.normalized()
	return true


## Smoke bots in a boss fight stay this close to the boss: inside the base weapon's range.
func _bot_reach() -> float:
	return float(GameData.file("weapons")["weapons"][def["weapon"]]["tune_range"]) * 0.6


## The decent smoke bot (a stand-in for a new player who plays sensibly): every 0.12 s it scores 16
## headings by the crowd ahead, walls, and the arena edge, and keeps its heading unless another is clearly
## better. No telegraph reading: that is the skill margin a real player adds.
func _bot_move(delta: float) -> Vector2:
	_bot_think -= delta
	if _bot_think > 0.0 or enemies == null:
		return _bot_dir
	_bot_think = 0.12
	# Boss fight: close in to the base weapon's reach (else a melee hero never hits the boss), but not into him.
	var to_boss := Vector2.ZERO
	var boss_pull := 0.0
	var boss: EnemyManager.Enemy = enemies.boss_in_range(position, 100000.0) if arena_radius > 0.0 else null
	if boss != null:
		var reach := _bot_reach()
		var dist := position.distance_to(boss.center())
		to_boss = (boss.center() - position) / maxf(dist, 0.001)
		boss_pull = 2.5 if dist > reach else (-3.0 if dist < boss.radius + 26.0 else 0.0)
	var best := _bot_dir
	var best_s := -INF
	for k in 16:
		var d := Vector2.from_angle(TAU * k / 16.0)
		var s := d.dot(_bot_dir) * 0.6
		s += d.dot(to_boss) * boss_pull
		for r: float in [24.0, 56.0, 96.0]:
			var p := position + d * r
			if world_map != null and world_map.is_blocked(p):
				s -= 6.0 if r < 60.0 else 2.0
			if arena_radius > 0.0 and p.distance_to(arena_center) > arena_radius - 12.0:
				s -= 4.0
			s -= enemies.query_circle(p, 40.0).size() * (1.5 if r < 60.0 else 0.8)
		if s > best_s:
			best_s = s
			best = d
	_bot_dir = best
	return best


func take_damage(amount: float) -> void:
	if _invulnerable > 0.0 or health <= 0.0 or GameState.god_mode or ghost:
		return
	if block_guard.is_valid() and block_guard.call():
		_invulnerable = float(def["tune_invulnerable_after_hit"])
		return
	amount = maxf(1.0, (amount + GameState.mod("flat_damage_taken")) * GameState.pct("damage_taken_pct"))
	health -= amount
	_invulnerable = float(def["tune_invulnerable_after_hit"])
	if sprite.sprite_frames.has_animation("hurt"):
		_busy_anim = "hurt"
		sprite.play("hurt")
	else:
		sprite.modulate = Color(1.8, 0.6, 0.6)
		create_tween().tween_property(sprite, "modulate", Color.WHITE, 0.2)
	if health <= 0.0:
		if GameState.has_jackpot("second_wind") and not _revived:
			_revived = true
			health = max_health * float(GameData.file("boons")["tune_jackpots"]["second_wind"]["revive_health"])
		elif death_guard.is_valid() and death_guard.call():
			health = 1.0
		else:
			die_now()
			return
	health_changed.emit(health, max_health)


func die_now() -> void:
	health = 0.0
	health_changed.emit(health, max_health)
	died.emit()


func heal(amount: float) -> void:
	if amount <= 0.0 or health <= 0.0 or health >= max_health:
		return
	health = minf(health + amount, max_health)
	health_changed.emit(health, max_health)


func _max_health() -> float:
	return maxf(1.0, float(def["tune_max_health"]) * GameState.pct("max_health_pct"))


func _on_boons_changed() -> void:
	var new_max := _max_health()
	health = clampf(health + (new_max - max_health), 1.0, new_max)
	max_health = new_max
	health_changed.emit(health, max_health)


func _sync_layers() -> void:
	for layer in _layers:
		if layer.sprite_frames.has_animation(sprite.animation):
			layer.visible = true
			if layer.animation != sprite.animation:
				layer.play(sprite.animation)
			layer.frame = sprite.frame
			layer.flip_h = sprite.flip_h
		else:
			layer.visible = false


func _on_animation_finished() -> void:
	_busy_anim = ""
