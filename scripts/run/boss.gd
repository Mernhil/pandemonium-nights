class_name Boss
extends Node2D
## The Scarecrow Lord (data/bosses.json). Walks at the hero and alternates two telegraphed attacks:
## a scythe sweep in front of him and a crow summon that dives onto marked circles.
## Phase 2 at 50% health: on fire, faster, and leaves burning patches behind.

signal health_changed(health: float, max_health: float, phase_two: bool)
signal defeated(at: Vector2)

enum State { CHASE, SWEEP_WINDUP, SWEEP_RECOVER, SUMMON_WINDUP, DYING, DEAD }

var boss_id: String
var def: Dictionary
var enemies: EnemyManager
var player: Player
var fx: FxPool
var sfx: SfxPlayer
var ground_layer: Node2D  # telegraphs and fire patches, drawn under the walkers

var e: EnemyManager.Enemy
var phase_two := false
var _state := State.CHASE
var _t := 0.0  # time left in the current state
var _windup := 0.0
var _recover := 0.4  # length of the recovery after a hit (frames 2 -> 3 -> 4)
var _sweep_cd := 2.0
var _summon_cd := 4.0
var _facing := 1.0
var _flash := 0.0
var _telegraph: AnimatedSprite2D
var _circles: Array[Dictionary] = []  # {pos, sprite}
var _patches: Array[Dictionary] = []  # {pos, life, sprite}
var _patch_cd := 0.0


func setup(id: String, at: Vector2) -> void:
	boss_id = id
	def = GameData.boss(id)
	e = enemies.add_controlled(def, at)
	e.max_hp *= GameState.diff("tune_boss_health")
	e.hp = e.max_hp
	e.damage *= GameState.diff("tune_boss_damage")
	e.sprite.play("walk")
	enemies.enemy_damaged.connect(_on_damaged)
	enemies.enemy_killed.connect(_on_killed)
	_telegraph = AnimatedSprite2D.new()
	_telegraph.sprite_frames = GameData.sprite_frames("fx_telegraph_sweep")
	_telegraph.visible = false
	ground_layer.add_child(_telegraph)
	health_changed.emit(e.hp, e.max_hp, false)


func _attack(name: String) -> Dictionary:
	return def["attacks"][name]


func _p2(key: String) -> float:
	return float(def["phase_two"][key]) if phase_two else 1.0


func _process(delta: float) -> void:
	if e == null or _state == State.DEAD:
		return
	_tick_flash(delta)
	_tick_patches(delta)
	if _state == State.DYING:
		if not e.sprite.is_playing():
			_finish_death()
		return
	_sweep_cd -= delta
	_summon_cd -= delta
	_t -= delta
	var to := player.position - e.pos
	match _state:
		State.CHASE:
			if absf(to.x) > 2.0:
				_facing = signf(to.x)
			e.sprite.flip_h = _facing < 0.0
			var sweep := _attack("sweep")
			if _summon_cd <= 0.0:
				_start_summon()
			elif _sweep_cd <= 0.0 and to.length() <= float(sweep["tune_range"]):
				_start_sweep()
			elif to.length() > 24.0:
				e.pos += to.normalized() * e.speed * _p2("tune_speed_multiplier") * delta
				if e.sprite.animation != "walk":
					e.sprite.play("walk")
				_drop_patches(delta)
			elif e.sprite.animation != "idle":
				e.sprite.play("idle")
		State.SWEEP_WINDUP:
			e.sprite.frame = 0 if _t > _windup / 2.0 else 1
			if _t <= 0.0:
				_sweep_hit()
		State.SWEEP_RECOVER:
			e.sprite.frame = _recover_frame()
			if _t <= 0.0:
				_telegraph.visible = false
				_state = State.CHASE
		State.SUMMON_WINDUP:
			e.sprite.frame = 0 if _t > _windup / 2.0 else 1
			if _t <= 0.0:
				_summon_dive()


## Attack art has 5 frames: 0-1 wind-up, 2 hit, 3 recovery, 4 settle. During the recovery after a hit
## (`_recover` seconds) this walks frames 2 -> 3 -> 4.
func _recover_frame() -> int:
	var k := 1.0 - _t / maxf(_recover, 0.01)
	return 2 if k < 0.3 else (3 if k < 0.65 else 4)


func _start_sweep() -> void:
	var a := _attack("sweep")
	_state = State.SWEEP_WINDUP
	_windup = float(a["tune_windup"]) * _p2("tune_windup_multiplier")
	_t = _windup
	e.sprite.play("attack_sweep")
	e.sprite.pause()
	e.sprite.frame = 0
	_place_sweep_sprite(_telegraph)
	_telegraph.visible = true
	_telegraph.play("default")
	_telegraph.frame = 0
	sfx.play("boss_telegraph", -6.0)


func _place_sweep_sprite(s: AnimatedSprite2D) -> void:
	# Art origin: the boss feet sit at (40, 60) of the 128x88 frame; mirror for the left.
	s.position = e.pos
	s.flip_h = _facing < 0.0
	s.offset = Vector2(24.0 * _facing, -16.0)


func _sweep_hit() -> void:
	var a := _attack("sweep")
	e.sprite.frame = 2
	_state = State.SWEEP_RECOVER
	_recover = 0.4
	_t = _recover
	_sweep_cd = float(a["tune_cooldown"]) * _p2("tune_cooldown_multiplier")
	var slash := AnimatedSprite2D.new()
	slash.sprite_frames = GameData.sprite_frames("fx_boss_sweep")
	slash.z_index = 6
	_place_sweep_sprite(slash)
	slash.animation_finished.connect(slash.queue_free)
	get_parent().add_child(slash)
	slash.play("default")
	sfx.play("boss_sweep", -4.0)
	var c := GameData.vec2(a["tune_hitbox_center"])
	var r := GameData.vec2(a["tune_hitbox_radii"])
	var center := e.pos + Vector2(c.x * _facing, c.y)
	if _in_ellipse(player.position, center, r):
		player.take_damage(float(a["tune_damage"]) * GameState.diff("tune_boss_damage"))


func _start_summon() -> void:
	var a := _attack("summon")
	_state = State.SUMMON_WINDUP
	_windup = float(a["tune_windup"]) * _p2("tune_windup_multiplier")
	_t = _windup
	e.sprite.play("attack_summon")
	e.sprite.pause()
	e.sprite.frame = 0
	var spread := float(a["tune_spread"])
	for i in int(a["tune_crows"]):
		var p := player.position
		if i > 0:
			p += Vector2.from_angle(randf() * TAU) * randf_range(spread * 0.3, spread)
		var s := AnimatedSprite2D.new()
		s.sprite_frames = GameData.sprite_frames("fx_telegraph_circle")
		s.position = p
		ground_layer.add_child(s)
		s.play("default")
		_circles.append({"pos": p, "sprite": s})
	sfx.play("boss_telegraph", -6.0)


func _summon_dive() -> void:
	var a := _attack("summon")
	e.sprite.frame = 2
	sfx.play("boss_summon", -4.0)
	sfx.play("crow_caw", -8.0)
	var r := GameData.vec2(a["tune_dive_radii"])
	var hit := false
	for c in _circles:
		var p: Vector2 = c["pos"]
		if not hit and _in_ellipse(player.position, p, r):
			player.take_damage(float(a["tune_dive_damage"]) * GameState.diff("tune_boss_damage"))
			hit = true
		enemies.spawn("crow", p, 1.0)
		(c["sprite"] as Node).queue_free()
	_circles.clear()
	_summon_cd = float(a["tune_cooldown"]) * _p2("tune_cooldown_multiplier")
	_state = State.SWEEP_RECOVER  # same short recovery, then chase
	_recover = 0.45
	_t = _recover


func _drop_patches(delta: float) -> void:
	if not phase_two:
		return
	_patch_cd -= delta
	if _patch_cd > 0.0:
		return
	var p2: Dictionary = def["phase_two"]
	_patch_cd = float(p2["tune_fire_patch_every"])
	var s := AnimatedSprite2D.new()
	s.sprite_frames = GameData.sprite_frames("fx_boss_fire_patch")
	s.position = e.pos
	ground_layer.add_child(s)
	s.play("default")
	_patches.append({"pos": e.pos, "life": float(p2["tune_fire_patch_life"]), "sprite": s})


func _tick_patches(delta: float) -> void:
	if _patches.is_empty():
		return
	var p2: Dictionary = def["phase_two"]
	var r := GameData.vec2(p2["tune_fire_patch_radii"])
	var i := _patches.size() - 1
	while i >= 0:
		var patch := _patches[i]
		patch["life"] = float(patch["life"]) - delta
		var s: AnimatedSprite2D = patch["sprite"]
		s.modulate.a = clampf(float(patch["life"]), 0.0, 1.0)
		if float(patch["life"]) <= 0.0:
			s.queue_free()
			_patches.remove_at(i)
		elif _in_ellipse(player.position, patch["pos"], r):
			player.take_damage(float(p2["tune_fire_patch_damage"]) * GameState.diff("tune_boss_damage"))
		i -= 1


func _in_ellipse(p: Vector2, center: Vector2, radii: Vector2) -> bool:
	var d := p - center
	return (d.x * d.x) / (radii.x * radii.x) + (d.y * d.y) / (radii.y * radii.y) <= 1.0


func _on_damaged(target: EnemyManager.Enemy, _amount: float) -> void:
	if target != e:
		return
	_flash = 0.08
	if not phase_two and e.hp <= e.max_hp * float(GameData.progression()["boss"]["phase_two_at_health"]) and e.hp > 0.0:
		_enter_phase_two()
	health_changed.emit(maxf(e.hp, 0.0), e.max_hp, phase_two)


func _enter_phase_two() -> void:
	phase_two = true
	var anim := e.sprite.animation
	var frame := e.sprite.frame
	var playing := e.sprite.is_playing()
	e.sprite.sprite_frames = GameData.sprite_frames(def["art_phase_two"])
	e.sprite.play(anim)
	e.sprite.frame = frame
	if not playing:
		e.sprite.pause()
	sfx.play("mage_fire_explosion", -6.0)


func _tick_flash(delta: float) -> void:
	if _flash > 0.0:
		_flash -= delta
		e.sprite.modulate = Color(1.6, 1.3, 1.3) if _flash > 0.0 else Color.WHITE


func _on_killed(target: EnemyManager.Enemy) -> void:
	if target != e:
		return
	_state = State.DYING
	_telegraph.visible = false
	for c in _circles:
		(c["sprite"] as Node).queue_free()
	_circles.clear()
	e.sprite.modulate = Color.WHITE
	e.sprite.play("death")
	sfx.play(String(def.get("sfx_death", "boss_death")), -2.0)
	if def.has("fx_death"):
		fx.play(String(def["fx_death"]), e.pos + Vector2(0, -30), 0.6)


func _finish_death() -> void:
	_state = State.DEAD
	for patch in _patches:
		(patch["sprite"] as Node).queue_free()
	_patches.clear()
	var at := e.pos
	enemies.remove_controlled(e)
	defeated.emit(at)
