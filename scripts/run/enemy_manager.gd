class_name EnemyManager
extends Node2D
## Owns every enemy: pooled sprites, one update loop, a spatial grid for hits and spacing.
## No physics bodies: enemies steer toward the hero and push apart from close neighbours.

signal enemy_killed(enemy: Enemy)
signal enemy_damaged(enemy: Enemy, amount: float)
signal enemy_released(enemy: Enemy)  # back in the pool: anything holding it must let go

const CELL := 32.0
const MAX_NEIGHBOURS := 16  # overlapping neighbours resolved per enemy per frame
const HURT_FLASH := 0.12


class Enemy:
	extends RefCounted
	var id: String
	var def: Dictionary
	var sprite: AnimatedSprite2D
	var pos := Vector2.ZERO
	var vel := Vector2.ZERO
	var hp := 0.0
	var max_hp := 0.0
	var speed := 0.0
	var radius := 0.0  # body for hits
	var space := 0.0  # personal space: how far apart enemies keep (roughly the drawn width)
	var flying := false
	var damage := 0.0
	var body_offset := Vector2.ZERO  # from feet/shadow to the middle of the body
	var behaviour := "chase"
	var dying := false
	var hurt_left := 0.0
	var phase := 0.0
	var controlled := false  # a boss: its own script moves and animates it
	var serial := 0  # changes every time the pooled enemy is reused
	# Statuses from the hero's weapons.
	var slow_left := 0.0
	var slow := 0.0  # 0.3 = 30% slower
	var weak_left := 0.0
	var weak := 0.0  # 0.3 = deals 30% less damage
	var stun_left := 0.0
	var vuln_left := 0.0
	var vuln := 0.0  # 0.25 = takes 25% more damage
	var push := Vector2.ZERO  # knockback / pull, decays
	var last_source := ""  # what dealt the last hit ("bolt", "explosion", "beam", ...)
	var damage_taken := 1.0  # armored elites take less
	var tint := Color.WHITE  # elite affix colour under the status tints
	var fam: Dictionary = {}  # data/enemy_fx.json family: hurt tint and death puff
	var tag := ""  # who owns this enemy (an event, an affix child)
	# Behaviour state: the charger's plant/charge, the smog wraith's next patch.
	var act := ""  # "", "plant", "charge"
	var act_left := 0.0
	var act_dir := Vector2.ZERO
	var act_hit := false
	var cd := 0.0
	var tele: Array = []  # telegraph sprites of a planted charger

	func apply_slow(amount: float, time: float) -> void:
		if amount >= slow or slow_left <= 0.0:
			slow = amount
		slow_left = maxf(slow_left, time)

	func apply_vuln(amount: float, time: float) -> void:
		if amount >= vuln or vuln_left <= 0.0:
			vuln = amount
		vuln_left = maxf(vuln_left, time)

	func apply_weak(amount: float, time: float) -> void:
		if amount >= weak or weak_left <= 0.0:
			weak = amount
		weak_left = maxf(weak_left, time)

	func center() -> Vector2:
		return pos + body_offset

	func alive() -> bool:
		return not dying


var player: Player
var world_map: WorldMap  # walkers stop at water and blockers
var sfx: SfxPlayer  # enemy sounds named in data (sfx_plant, sfx_charge, sfx_smog)
var fx: FxPool  # enemy effects named in data (fx_plant)
var ground_layer: Node2D  # telegraphs and smog patches
var _smogs: Array[Dictionary] = []  # {pos, left, sprite, slow, radii}
var taunts: Array[Dictionary] = []  # {node: Node2D, radius}: enemies that close steer to it (the Guardian)
var recent_contacts: Dictionary = {}  # Enemy -> seconds since it last touched the hero (Saint's judgment)
var active: Array[Enemy] = []
var despawn_distance := 700.0
var spawn_distance := 360.0
var _pool: Dictionary = {}  # enemy id -> Array of free Enemy
var _grid: Dictionary = {}  # Vector2i -> Array of Enemy
var _unstick_left := 0.0  # walkers inside a building are stepped out a few times a second, not every frame


func _ready() -> void:
	y_sort_enabled = true


func spawn(id: String, pos: Vector2, health_multiplier: float) -> Enemy:
	var e := _take(id)
	e.pos = free_spot(pos, bool(e.def.get("flying", false)))
	e.vel = Vector2.ZERO
	e.max_hp = float(e.def["tune_health"]) * health_multiplier
	e.hp = e.max_hp
	e.dying = false
	e.hurt_left = 0.0
	e.serial += 1
	e.slow_left = 0.0
	e.weak_left = 0.0
	e.stun_left = 0.0
	e.vuln_left = 0.0
	e.push = Vector2.ZERO
	e.last_source = ""
	e.speed = float(e.def["tune_speed"])
	e.damage = float(e.def["tune_contact_damage"]) * GameState.diff("tune_damage")
	e.damage_taken = 1.0
	e.tint = Color.WHITE
	e.tag = ""
	e.sprite.scale = Vector2.ONE
	e.phase = randf() * TAU
	e.act = ""
	e.act_hit = false
	e.cd = randf_range(1.0, float(e.def.get("tune_charge_cooldown", e.def.get("tune_smog_every", 2.0))))
	e.sprite.position = pos
	e.sprite.visible = true
	e.sprite.modulate = Color.WHITE
	e.sprite.play("walk")
	e.sprite.frame = randi() % e.sprite.sprite_frames.get_frame_count("walk")
	active.append(e)
	return e


## Adds an enemy driven by its own script (a boss). def needs tune_health/speed/radius/contact_damage,
## ground_offset and art.
func add_controlled(def: Dictionary, pos: Vector2) -> Enemy:
	var e := Enemy.new()
	e.id = "_controlled"
	e.def = def
	e.controlled = true
	e.speed = float(def["tune_speed"])
	e.radius = float(def["tune_radius"])
	e.space = float(def.get("tune_space_radius", e.radius))
	e.damage = float(def["tune_contact_damage"])
	e.max_hp = float(def["tune_health"])
	e.hp = e.max_hp
	var offset := GameData.vec2(def["ground_offset"])
	e.body_offset = Vector2(0, offset.y)
	e.pos = pos
	e.sprite = AnimatedSprite2D.new()
	e.sprite.sprite_frames = GameData.sprite_frames(def["art"])
	e.sprite.offset = offset
	e.sprite.position = pos
	add_child(e.sprite)
	active.append(e)
	return e


func remove_controlled(e: Enemy) -> void:
	active.erase(e)
	e.sprite.queue_free()


## The arena closes: walkers outside the ring and every élite crumble without loot.
func clear_outside(center: Vector2, radius: float) -> void:
	for e in active:
		if e.controlled or e.dying:
			continue
		if e.pos.distance_to(center) > radius or e.def.get("elite", false):
			e.dying = true
			e.sprite.play("death")


## A spawn point near `at` that is inside the map and, for walkers, not in water or a blocker.
func free_spot(at: Vector2, flying := false) -> Vector2:
	if world_map == null:
		return at
	var b := world_map.bounds.grow(-24)
	var p := at.clamp(b.position, b.end)
	if flying:
		return p
	for i in 12:
		if not world_map.is_blocked(p):
			return p
		p = (at + Vector2.from_angle(randf() * TAU) * (20.0 + i * 12.0)).clamp(b.position, b.end)
	return p


func alive_count() -> int:
	var n := 0
	for e in active:
		if e.alive():
			n += 1
	return n


func _take(id: String) -> Enemy:
	var free: Array = _pool.get(id, [])
	if not free.is_empty():
		return free.pop_back()
	var e := Enemy.new()
	e.id = id
	e.def = GameData.enemy(id)
	var efx := GameData.file("enemy_fx")
	e.fam = efx.get("families", {}).get(String(efx.get("enemies", {}).get(id, "")), {})
	e.speed = float(e.def["tune_speed"])
	e.radius = float(e.def["tune_radius"])
	e.space = float(e.def.get("tune_space_radius", e.radius))
	e.flying = bool(e.def.get("flying", false))
	e.damage = float(e.def["tune_contact_damage"])
	e.behaviour = e.def["behaviour"]
	var offset := GameData.vec2(e.def["ground_offset"])
	e.body_offset = Vector2(0, offset.y)
	e.sprite = AnimatedSprite2D.new()
	e.sprite.sprite_frames = GameData.sprite_frames(e.def["art"])
	e.sprite.offset = offset
	add_child(e.sprite)
	return e


func _release(e: Enemy) -> void:
	_clear_tele(e)
	e.act = ""
	enemy_released.emit(e)
	e.sprite.visible = false
	e.sprite.stop()
	if not _pool.has(e.id):
		_pool[e.id] = []
	_pool[e.id].append(e)


func _process(delta: float) -> void:
	if player == null:
		return
	_rebuild_grid()
	_tick_smogs(delta)
	_unstick_left -= delta
	var target := player.position
	var i := active.size() - 1
	while i >= 0:
		var e := active[i]
		if e.controlled:
			if not e.dying and e.pos.distance_to(target) < e.radius + player.hit_radius:
				player.take_damage(e.damage)
			e.sprite.position = e.pos
			i -= 1
			continue
		if e.dying:
			if not e.sprite.is_playing():
				active.remove_at(i)
				_release(e)
			i -= 1
			continue
		_tick_status(e, delta)
		var step := e.push * delta
		var goal := target
		for t in taunts:
			var tn: Node2D = t["node"]
			if is_instance_valid(tn) and tn.visible and e.pos.distance_to(tn.position) < float(t["radius"]):
				goal = tn.position
				break
		var acting := false
		if e.behaviour == "charger":
			acting = _tick_charger(e, delta)
		elif e.behaviour == "smog":
			_tick_smog_drop(e, delta)
		if acting:
			step += e.act_dir * float(e.def["tune_charge_speed"]) * delta if e.act == "charge" else Vector2.ZERO
		elif e.stun_left <= 0.0:
			_steer(e, goal, delta)
			step += e.vel * (1.0 - e.slow) * delta
		if world_map != null and not e.flying:
			e.pos = world_map.slide(e.pos, step)
		else:
			e.pos += step
		# Spacing as a position fix: overlapping enemies step apart, so the horde spreads instead of
		# stacking. Walkers keep apart from walkers (and the boss), flyers from flyers. Walkers take the
		# spacing step through the map too, so a crowd never squeezes one of them into a building.
		var spacing := _separation(e).limit_length(e.space)
		if world_map != null and not e.flying and not e.controlled:
			e.pos = world_map.slide(e.pos, spacing)
			if _unstick_left <= 0.0 and world_map.is_blocked(e.pos):
				e.pos = free_spot(e.pos)  # already inside (knocked in, spawned on an edge): step out
		else:
			e.pos += spacing
		var to_player := target - e.pos
		var dist := to_player.length()
		if dist > despawn_distance:
			# Fell far behind: bring it back on the ring ahead of the hero instead of losing it.
			var ahead := player.velocity.normalized() if player.velocity != Vector2.ZERO else -to_player / dist
			e.pos = free_spot(target + ahead.rotated(randf_range(-0.8, 0.8)) * spawn_distance, e.flying)
		elif dist < e.radius + player.hit_radius:
			player.take_damage(e.damage * (1.0 - e.weak))
			recent_contacts[e] = 0.0
		e.sprite.position = e.pos
		if absf(e.vel.x) > 1.0:
			e.sprite.flip_h = e.vel.x < 0.0
		if e.hurt_left > 0.0:
			e.hurt_left -= delta
			if e.hurt_left <= 0.0 and e.act == "":
				e.sprite.play("walk")
		i -= 1
	if _unstick_left <= 0.0:
		_unstick_left = 0.25


func _tick_status(e: Enemy, delta: float) -> void:
	if e.slow_left > 0.0:
		e.slow_left -= delta
		if e.slow_left <= 0.0:
			e.slow = 0.0
	if e.weak_left > 0.0:
		e.weak_left -= delta
		if e.weak_left <= 0.0:
			e.weak = 0.0
	if e.stun_left > 0.0:
		e.stun_left -= delta
	if e.vuln_left > 0.0:
		e.vuln_left -= delta
		if e.vuln_left <= 0.0:
			e.vuln = 0.0
	if e.push != Vector2.ZERO:
		e.push = e.push.move_toward(Vector2.ZERO, 600.0 * delta)
	var tint := e.tint
	if e.stun_left > 0.0:
		tint = Color(1.3, 1.3, 0.7)
	elif e.slow_left > 0.0:
		tint = Color(0.75, 0.9, 1.25)
	if e.weak_left > 0.0:
		tint = tint * Color(1.2, 0.75, 0.75)
	if e.hurt_left > 0.0 and e.fam.has("hurt_tint"):
		var h: Array = e.fam["hurt_tint"]
		tint = tint * Color(h[0], h[1], h[2])
	if e.sprite.modulate != tint:
		e.sprite.modulate = tint


func _steer(e: Enemy, target: Vector2, delta: float) -> void:
	var to := target - e.pos
	var dir := to.normalized()
	# In the city, walkers follow the flow field round buildings while the hero is not right there.
	if not e.flying and world_map != null and target == player.position and to.length_squared() > 1600.0:
		var f := world_map.flow_dir(e.pos)
		if f != Vector2.ZERO:
			dir = f
	match e.behaviour:
		"swarm":
			# Swoops: turns slowly, so a flock overshoots and loops back.
			e.vel = e.vel.lerp(dir * e.speed, clampf(1.6 * delta, 0.0, 1.0))
			if e.vel.length() < e.speed * 0.5:
				e.vel = e.vel.normalized() * e.speed * 0.5 if e.vel != Vector2.ZERO else dir * e.speed
			return
		"zigzag":
			e.phase += delta * float(e.def["tune_zigzag_frequency"])
			dir = (dir + dir.orthogonal() * sin(e.phase) * float(e.def["tune_zigzag_amplitude"])).normalized()
	e.vel = dir * e.speed


func _separation(e: Enemy) -> Vector2:
	var push := Vector2.ZERO
	var hits := 0
	var c := _cell(e.pos)
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			var list: Array = _grid.get(c + Vector2i(dx, dy), [])
			for other: Enemy in list:
				if other == e or other.flying != e.flying:
					continue
				var d := e.pos - other.pos
				var min_d := e.space + other.space
				var dist2 := d.length_squared()
				if dist2 >= min_d * min_d:
					continue
				var dist := sqrt(dist2)
				if dist < 0.01:
					push += Vector2.from_angle(randf() * TAU) * 0.5
				else:
					# A controlled boss does not move aside, so the other one takes the whole step.
					var share := 1.0 if other.controlled else 0.5
					push += d / dist * (min_d - dist) * share
				hits += 1
				if hits >= MAX_NEIGHBOURS:
					return push
	return push


func _cell(p: Vector2) -> Vector2i:
	return Vector2i(floori(p.x / CELL), floori(p.y / CELL))


func _rebuild_grid() -> void:
	_grid.clear()
	for e in active:
		if e.dying:
			continue
		var c := _cell(e.pos)
		if not _grid.has(c):
			_grid[c] = []
		_grid[c].append(e)


## Living enemies whose body overlaps the circle.
func query_circle(center: Vector2, r: float) -> Array[Enemy]:
	var out: Array[Enemy] = []
	var reach := r + 48.0  # the grid is by feet; bodies sit up to ~42 px above them
	var lo := _cell(center - Vector2(reach, reach))
	var hi := _cell(center + Vector2(reach, reach))
	for cy in range(lo.y, hi.y + 1):
		for cx in range(lo.x, hi.x + 1):
			var list: Array = _grid.get(Vector2i(cx, cy), [])
			for e: Enemy in list:
				if e.alive() and e.center().distance_to(center) <= r + e.radius:
					out.append(e)
	return out


## Living enemies within range, any order.
func in_range(from: Vector2, max_range: float) -> Array[Enemy]:
	var out: Array[Enemy] = []
	var r2 := max_range * max_range
	for e in active:
		if not e.dying and from.distance_squared_to(e.center()) <= r2:
			out.append(e)
	return out


## The spot within range with the most enemies around it (for meteors and the like).
func boss_in_range(from: Vector2, max_range: float, skip: Array = []) -> Enemy:
	for e in active:
		if e.controlled and not e.dying and not skip.has(e) and from.distance_squared_to(e.center()) <= max_range * max_range:
			return e
	return null


func densest(from: Vector2, max_range: float, radius: float) -> Vector2:
	var best := Vector2.INF
	var best_n := 0
	var candidates := in_range(from, max_range)
	var step := maxi(1, candidates.size() / 40)  # sample at most ~40 centres
	for i in range(0, candidates.size(), step):
		var c := candidates[i].pos
		var n := query_circle(c + candidates[i].body_offset, radius).size()
		if n > best_n:
			best_n = n
			best = c
	return best


## prefer_boss: a boss in range wins over closer enemies (the base weapons use it, so summons cannot
## shield the boss from a hero with no tree yet; docs/plan_balance.md).
func nearest(from: Vector2, max_range: float, skip: Array = [], prefer_boss := false) -> Enemy:
	if prefer_boss:
		var b := boss_in_range(from, max_range, skip)
		if b != null:
			return b
	var best: Enemy = null
	var best_d := max_range * max_range
	for e in active:
		if e.dying or skip.has(e):
			continue
		var d := from.distance_squared_to(e.center())
		if d < best_d:
			best_d = d
			best = e
	return best


func damage(e: Enemy, amount: float, source := "") -> void:
	if e.dying:
		return
	e.last_source = source
	amount *= e.damage_taken * (1.0 + e.vuln)
	e.hp -= amount
	enemy_damaged.emit(e, amount)
	if e.controlled:
		if e.hp <= 0.0:
			e.dying = true
			enemy_killed.emit(e)
		return
	if e.hp <= 0.0:
		e.dying = true
		e.sprite.play("death")
		if fx != null and e.fam.has("death"):
			fx.play(String(e.fam["death"]), e.center(), float(e.fam["death_scale"]) * clampf(e.radius / 8.0, 0.7, 1.8))
		enemy_killed.emit(e)
	elif e.act == "":
		e.hurt_left = HURT_FLASH
		e.sprite.play("hurt")


# --- Charger (the Bouncer): plant the feet (telegraph line), then charge in a straight line ----

## Returns true while planted or charging (the enemy then moves only by its charge).
func _tick_charger(e: Enemy, delta: float) -> bool:
	var d := e.def
	match e.act:
		"":
			e.cd -= delta
			if e.cd <= 0.0 and e.stun_left <= 0.0 and e.pos.distance_to(player.position) <= float(d["tune_charge_range"]):
				e.act = "plant"
				e.act_left = float(d["tune_charge_windup"])
				e.act_dir = (player.position - e.pos).normalized()
				e.act_hit = false
				e.sprite.play("plant")
				e.sprite.flip_h = e.act_dir.x < 0.0
				_show_tele(e, float(d["tune_charge_speed"]) * float(d["tune_charge_time"]))
				_sound(d, "sfx_plant")
				if fx != null and d.has("fx_plant"):
					fx.play(String(d["fx_plant"]), e.pos, 0.5)
				return true
			return false
		"plant":
			if e.stun_left > 0.0:
				_end_charge(e)
				return false
			e.act_left -= delta
			if e.act_left <= 0.0:
				_clear_tele(e)
				e.act = "charge"
				e.act_left = float(d["tune_charge_time"])
				e.sprite.play("charge")
				_sound(d, "sfx_charge")
			return true
		"charge":
			e.act_left -= delta
			if not e.act_hit and e.pos.distance_to(player.position) < e.radius + float(d["tune_charge_width"]) + player.hit_radius:
				e.act_hit = true
				player.take_damage(float(d["tune_charge_damage"]) * GameState.diff("tune_damage") * (1.0 - e.weak))
			var ahead := e.pos + e.act_dir * 6.0
			if e.act_left <= 0.0 or e.stun_left > 0.0 or (world_map != null and world_map.is_blocked(ahead)):
				_end_charge(e)
				return false
			return true
	return false


func _end_charge(e: Enemy) -> void:
	_clear_tele(e)
	e.act = ""
	e.cd = float(e.def["tune_charge_cooldown"])
	if not e.dying:
		e.sprite.play("walk")


func _show_tele(e: Enemy, length: float) -> void:
	if ground_layer == null:
		return
	var root := Node2D.new()
	root.position = e.pos
	root.rotation = e.act_dir.angle()
	ground_layer.add_child(root)
	for k in int(ceil(length / 32.0)):
		var s := AnimatedSprite2D.new()
		s.sprite_frames = GameData.sprite_frames("fx_telegraph_lane")
		s.centered = false
		s.offset = Vector2(0, -28)  # 32x56, centre-left origin, drawn at half width 26
		s.position = Vector2(k * 32, 0)
		s.scale.y = (e.radius + float(e.def["tune_charge_width"])) / 26.0  # 1.0 with today's numbers
		s.play("default")
		root.add_child(s)
	e.tele = [root]


func _clear_tele(e: Enemy) -> void:
	for n in e.tele:
		if is_instance_valid(n):
			(n as Node).queue_free()
	e.tele = []


# --- Smog (the Smog Wraith): patches on the ground that slow the hero ---------------------

func _tick_smog_drop(e: Enemy, delta: float) -> void:
	e.cd -= delta
	if e.cd > 0.0 or ground_layer == null:
		return
	e.cd = float(e.def["tune_smog_every"])
	var s := AnimatedSprite2D.new()
	s.position = e.pos
	var r := GameData.vec2(e.def["tune_smog_radii"])
	s.sprite_frames = GameData.sprite_frames(GameData.sized("fx_smog_patch", r.x / 20.0))  # drawn at radii 20 x 10
	ground_layer.add_child(s)
	s.play("default")
	_sound(e.def, "sfx_smog")
	_smogs.append({"pos": e.pos, "left": float(e.def["tune_smog_life"]), "sprite": s, "slow": float(e.def["tune_smog_slow"]), "radii": r})


func _tick_smogs(delta: float) -> void:
	for i in range(_smogs.size() - 1, -1, -1):
		var p := _smogs[i]
		p["left"] = float(p["left"]) - delta
		var s: AnimatedSprite2D = p["sprite"]
		s.modulate.a = clampf(float(p["left"]), 0.0, 1.0)
		if float(p["left"]) <= 0.0:
			s.queue_free()
			_smogs.remove_at(i)
			continue
		var r: Vector2 = p["radii"]
		var d := player.position - (p["pos"] as Vector2)
		if (d.x * d.x) / (r.x * r.x) + (d.y * d.y) / (r.y * r.y) <= 1.0:
			player.apply_slow(float(p["slow"]), 0.3)


func _sound(d: Dictionary, key: String) -> void:
	if sfx != null and d.has(key):
		sfx.play(String(d[key]))
