class_name Fireball
extends Node2D
## The Fire line weapon (form: area). The bolt becomes a fireball that explodes (burst, not burn).
##   Fire I    explodes on impact; L3 knockback; L6 enemies it kills explode too
##   Fire II   a second, delayed blast; L3 it pulls enemies in first; L6 it goes off twice
##   Fire III  explosions throw small fireballs; L3 they explode too; L6 a giant fireball every 8 s
## Stats from the whole chain carry over (Rune Bolt and Arcane I levels convert: size -> radius,
## count -> fireballs, speed -> fireball speed).

const MUZZLE := Vector2(0, -18)
const MIN_COOLDOWN := 0.2

const TRAIL_EVERY := 0.05  # seconds between fire puffs behind a fireball
var combat: Combat
var player: Player
var enemies: EnemyManager
var def: Dictionary
var sun: LivingSun  # Living Sun: the second sun (L6) also casts
var phoenix: Phoenix  # Living Sun: fireballs leave from the phoenix
var scorch: Node  # ScorchTrail, for the Living Sun's solar flares
var _alternate := false
var _cooldown_left := 0.6
var _giant_left := 0.0
var _queued: Array[float] = []
var _overcharge_left := 0.0
var _balls: Array[Dictionary] = []  # {pos, vel, life, age, damage, radius, small, giant, sprite}
var _delayed: Array[Dictionary] = []  # {pos, left, damage, radius, pulls}


func setup(weapon_id: String) -> void:
	def = GameData.weapon(weapon_id)
	z_index = 4
	_overcharge_left = _overcharge_every()
	if GameState.has("fire_3", 6):
		_giant_left = float(GameData.mech("fire_3", 6)["tune_every"])


func _m(part: String, level: int, key: String) -> float:
	return float(GameData.mech(part, level)[key])


func _damage() -> float:
	return float(def["tune_damage"]) * _m("fire_1", 1, "tune_damage_mult") * GameState.weapon_pct("damage")


func _radius() -> float:
	return _m("fire_1", 1, "tune_area") * GameState.weapon_pct("size") * GameState.pct("area_pct")


func _process(delta: float) -> void:
	_cooldown_left -= delta
	if GameState.has_jackpot("overcharge"):
		_overcharge_left -= delta
	for i in range(_queued.size() - 1, -1, -1):
		_queued[i] -= delta
		if _queued[i] <= 0.0:
			_queued.remove_at(i)
			_cast(false)
	if _cooldown_left <= 0.0 and enemies.nearest(player.position + MUZZLE, float(def["tune_range"])) != null:
		var cd := float(def["tune_cooldown"]) * _m("fire_1", 1, "tune_cooldown_mult")
		_cooldown_left = maxf(MIN_COOLDOWN, cd * GameState.pct("cooldown_pct") * GameState.weapon_pct("cooldown"))
		var count := int(def["tune_count"]) + int(GameState.mod("count")) + GameState.weapon_add("count")
		if GameState.has_jackpot("overcharge") and _overcharge_left <= 0.0:
			_overcharge_left = _overcharge_every()
			count *= 2
		for n in count:
			_queued.append(n * 0.1)
		player.play_attack()
	if GameState.has("fire_3", 6):
		_giant_left -= delta
		if _giant_left <= 0.0 and enemies.nearest(player.position, float(def["tune_range"])) != null:
			_giant_left = _m("fire_3", 6, "tune_every")
			_cast(true)
	_tick_balls(delta)
	_tick_delayed(delta)


func _cast(giant: bool) -> void:
	var origin := player.staff_tip()
	if sun != null:
		_alternate = not _alternate and sun.has_second_sun()
		if _alternate:
			origin = sun.sun_origin(true)
		elif phoenix != null:
			origin = phoenix.shoot_origin()
	var target := enemies.nearest(origin, float(def["tune_range"]))
	if target == null:
		return
	var dir := (target.center() - origin).normalized().rotated(randf_range(-0.12, 0.12))
	var scale_k := _m("fire_1", 1, "tune_scale") * sqrt(GameState.weapon_pct("size"))
	var damage := _damage()
	if giant:
		scale_k *= _m("fire_3", 6, "tune_scale")
		damage *= _m("fire_3", 6, "tune_damage_mult")
	var speed := float(def["tune_projectile_speed"]) * GameState.weapon_pct("speed")
	_spawn_ball(origin, dir * speed, origin.distance_to(target.center()) / speed + 0.25, damage, scale_k, false, giant)
	combat.sfx.play("mage_fireball_cast", -10.0)


func _spawn_ball(pos: Vector2, vel: Vector2, life: float, damage: float, scale_k: float, small: bool, giant: bool) -> void:
	var s := combat.sprite("fx_fireball", pos, self, 0)
	s.scale = Vector2.ONE * scale_k
	s.rotation = vel.angle()
	_balls.append({"pos": pos, "vel": vel, "life": life, "age": 0.0, "damage": damage, "small": small, "giant": giant,
		"sprite": s, "hit_radius": 6.0 * scale_k})


func _tick_balls(delta: float) -> void:
	for i in range(_balls.size() - 1, -1, -1):
		var b := _balls[i]
		b["age"] = float(b["age"]) + delta
		var pos: Vector2 = b["pos"] + (b["vel"] as Vector2) * delta
		b["pos"] = pos
		(b["sprite"] as AnimatedSprite2D).position = pos
		b["trail"] = float(b.get("trail", 0.0)) + delta
		if float(b["trail"]) >= TRAIL_EVERY:                      # a puff of fire left behind
			b["trail"] = 0.0
			combat.fx.play("fx_fire_trail", pos, 0.6 if bool(b["small"]) else 1.0)
		var touched := enemies.query_circle(pos, float(b["hit_radius"]))
		if touched.is_empty() and float(b["age"]) < float(b["life"]):
			continue
		_balls.remove_at(i)
		(b["sprite"] as Node).queue_free()
		var ground := pos - MUZZLE * 0.5  # explode around the bodies' feet
		if b["small"]:
			if GameState.has("fire_3", 3):
				_explode(ground, float(b["damage"]), _m("fire_3", 3, "tune_area"), false, 0)
			elif not touched.is_empty():
				combat.hit(touched[0], float(b["damage"]), "explosion", "fx_hit_fire", true)
			continue
		_explode(ground, float(b["damage"]), _radius() * (_m("fire_3", 6, "tune_scale") if b["giant"] else 1.0), true, 0,
			int(_m("fire_3", 6, "tune_small")) if b["giant"] else -1)


## One explosion. primary = from a cast fireball (delayed blasts and small fireballs follow it).
func _explode(at: Vector2, damage: float, radius: float, primary: bool, depth: int, small_override := -1) -> void:
	combat.sfx.play("mage_fire_explosion", -12.0)
	if primary and sun != null and sun.flares() and scorch != null:
		var m := GameData.mech("fire_final", 5)
		for k in int(m["tune_flares"]):
			scorch.call("add_patch", at + Vector2.from_angle(TAU * k / float(m["tune_flares"]) + randf()) * float(m["tune_ring"]), "fx_solar_flare")
	var killed := combat.area(at, radius, damage, "explosion", "fx_mage_fire_explosion", combat.fx.fit("fx_mage_fire_explosion", radius), true)
	if GameState.has("fire_1", 3):
		var push := _m("fire_1", 3, "tune_push")
		for e in enemies.query_circle(at, radius):
			var away := (e.pos - at)
			e.push = (away.normalized() if away.length() > 0.5 else Vector2.from_angle(randf() * TAU)) * push
	if GameState.has("fire_1", 6) and depth < 2:
		var ratio := _m("fire_1", 6, "tune_ratio")
		var area_ratio := _m("fire_1", 6, "tune_area_ratio")
		for e in killed:
			_explode.call_deferred(e.pos, damage * ratio, radius * area_ratio, false, depth + 1)
	if not primary:
		return
	if GameState.has("fire_2"):
		var blasts := 2 if GameState.has("fire_2", 6) else 1
		for k in blasts:
			_delayed.append({"pos": at, "left": _m("fire_2", 1, "tune_delay") * (k + 1), "damage": damage * _m("fire_2", 1, "tune_ratio"),
				"radius": radius, "pulled": false})
	if GameState.has("fire_3"):
		var n := small_override if small_override > 0 else int(_m("fire_3", 1, "tune_count")) + GameState.weapon_add("small_count")
		var small_damage := damage * _m("fire_3", 1, "tune_ratio") * GameState.weapon_pct("small_damage")
		for k in n:
			var dir := Vector2.from_angle(TAU * k / n + randf_range(-0.2, 0.2))
			_spawn_ball(at + MUZZLE * 0.5, dir * _m("fire_3", 1, "tune_speed"), _m("fire_3", 1, "tune_life"), small_damage, 0.4, true, false)


func _tick_delayed(delta: float) -> void:
	for i in range(_delayed.size() - 1, -1, -1):
		var d := _delayed[i]
		d["left"] = float(d["left"]) - delta
		if GameState.has("fire_2", 3) and not d["pulled"] and float(d["left"]) <= 0.25:
			d["pulled"] = true
			var pull := _m("fire_2", 3, "tune_pull")
			for e in enemies.query_circle(d["pos"], float(d["radius"]) * 1.6):
				e.push = ((d["pos"] as Vector2) - e.pos).normalized() * pull
		if float(d["left"]) <= 0.0:
			_delayed.remove_at(i)
			_explode(d["pos"], float(d["damage"]), float(d["radius"]), false, 0)


func _overcharge_every() -> float:
	return float(GameData.file("boons")["tune_jackpots"]["overcharge"]["every_seconds"])
