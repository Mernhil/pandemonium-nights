class_name HolyCleave
extends Node2D
## The Paladin's starting weapon (form: melee arc). A holy arc swung at the nearest enemy, in 16
## directions: art/holy_cleave has animations d0..d15, angle = k x 22.5 deg clockwise from right,
## centred on the shoulder. The Paladin turns and picks the closest pose (attack, attack_up, attack_down).
## Tree stats on the way: damage, cooldown (swing speed), size (arc width and reach), count (extra slashes).

var combat: Combat
var player: Player
var enemies: EnemyManager
var def: Dictionary
var art := "holy_cleave"
var _cooldown_left := 0.4
var _queued: Array[float] = []
var _overcharge_left := 0.0
var _free: Array[AnimatedSprite2D] = []
var _swings := 0
var _bands: Array[Dictionary] = []  # {left, angle, origin, reach}
var _waves: Array[Dictionary] = []  # {pos, vel, left, hit, sprite}
var _rings: Array[Dictionary] = []  # {pos, left, sprite}
var _ring_tick := 0.0


func setup(weapon_id: String) -> void:
	def = GameData.weapon(weapon_id)
	art = def["art"]
	z_index = 5
	_overcharge_left = _overcharge_every()


func _shoulder() -> Vector2:
	return player.position + GameData.vec2(def["tune_shoulder"])


func _reach() -> float:
	return float(def["tune_reach"]) * GameState.weapon_pct("size") * GameState.pct("area_pct")


func _m(part: String, level: int, key: String) -> float:
	return float(GameData.mech(part, level)[key])


func _process(delta: float) -> void:
	_tick_bands(delta)
	_tick_waves(delta)
	_tick_rings(delta)
	_cooldown_left -= delta
	if GameState.has_jackpot("overcharge"):
		_overcharge_left -= delta
	for i in range(_queued.size() - 1, -1, -1):
		_queued[i] -= delta
		if _queued[i] <= 0.0:
			_queued.remove_at(i)
			_tree_swing()
	if _cooldown_left > 0.0 or enemies.nearest(_shoulder(), float(def["tune_range"])) == null:
		return
	_cooldown_left = maxf(0.2, float(def["tune_cooldown"]) * GameState.pct("cooldown_pct") * GameState.weapon_pct("cooldown"))
	var count := int(def["tune_count"]) + int(GameState.mod("count")) + GameState.weapon_add("count")
	if GameState.has_jackpot("overcharge") and _overcharge_left <= 0.0:
		_overcharge_left = _overcharge_every()
		count *= 2
	for n in count:
		_queued.append(n * float(def["tune_slash_gap"]))


## One arc at the nearest enemy. Returns the enemies it hit (the tree builds on this).
func swing(damage_mult := 1.0, reach_mult := 1.0, at_angle := INF, pose := true) -> Array[EnemyManager.Enemy]:
	var origin := _shoulder()
	var angle := at_angle
	if angle == INF:
		var target := enemies.nearest(origin, float(def["tune_range"]), [], true)
		if target == null:
			return []
		angle = (target.center() - origin).angle()
	var k := posmod(roundi(angle / (PI / 8.0)), 16)
	var reach := _reach() * reach_mult
	var s := _take()
	s.position = origin
	s.scale = Vector2.ONE * (reach / float(def["tune_reach"]))
	s.play("d%d" % k)
	if pose:  # a back-slash does not turn the hero round mid-swing
		_pose(angle)
	combat.sfx.play(def["sfx_fire"], -8.0)
	var damage := float(def["tune_damage"]) * GameState.weapon_pct("damage") * damage_mult
	var hit: Array[EnemyManager.Enemy] = []
	for e in enemies.query_circle(origin, reach):
		var to := e.center() - origin
		if _in_slash(to, k, reach):
			combat.hit(e, damage, "cleave")
			e.push = to.normalized() * float(def["tune_knockback"])
			hit.append(e)
	return hit


## True when `to` (enemy centre minus shoulder) is inside the drawn crescent: the half ellipse in front,
## `reach` forward and reach * tune_width to each side, turned to sprite direction `k` (the art is the hit box).
func _in_slash(to: Vector2, k: int, reach: float) -> bool:
	if to.length() < 10.0:
		return true
	var d := to.rotated(-k * PI / 8.0)
	var b := reach * float(def["tune_width"])
	return d.x >= -4.0 and (d.x / reach) * (d.x / reach) + (d.y / b) * (d.y / b) <= 1.0


## A normal swing plus everything the Radiance trunk adds to it.
func _tree_swing() -> void:
	_swings += 1
	var target := enemies.nearest(_shoulder(), float(def["tune_range"]), [], true)
	if target == null:
		return
	var angle := (target.center() - _shoulder()).angle()
	if GameState.has("radiance_3") and _swings % int(_m("radiance_3", 1, "tune_every")) == 0:
		_spin()
		return
	var heavy := GameState.has("holy_cleave", 6) and _swings % int(_m("holy_cleave", 6, "tune_every")) == 0
	var hit := swing(_m("holy_cleave", 6, "tune_damage") if heavy else 1.0, _m("holy_cleave", 6, "tune_reach") if heavy else 1.0, angle)
	if heavy:
		for e in hit:
			e.push *= _m("holy_cleave", 6, "tune_knockback")
	if GameState.has("holy_cleave", 3):
		swing(_m("holy_cleave", 3, "tune_damage"), _m("holy_cleave", 3, "tune_reach"), angle + PI, false)
	if GameState.has("radiance_1"):
		_bands.append({"left": _m("radiance_1", 1, "tune_delay"), "angle": angle, "origin": _shoulder(), "reach": _reach()})
	if GameState.has("radiance_2"):
		var every := int(_m("radiance_2", 5, "tune_every")) if GameState.has("radiance_2", 5) else int(_m("radiance_2", 1, "tune_every"))
		if _swings % every == 0:
			if GameState.has("radiance_2", 6):
				var spread := deg_to_rad(_m("radiance_2", 6, "tune_spread_deg"))
				_wave(angle - spread)
				_wave(angle + spread)
			else:
				_wave(angle)


func _band_damage() -> float:
	return float(def["tune_damage"]) * GameState.weapon_pct("damage") * _m("radiance_1", 1, "tune_ratio") * GameState.weapon_pct("band_damage")


func _tick_bands(delta: float) -> void:
	for i in range(_bands.size() - 1, -1, -1):
		var b := _bands[i]
		b["left"] = float(b["left"]) - delta
		if float(b["left"]) > 0.0:
			continue
		_bands.remove_at(i)
		var origin: Vector2 = b["origin"]
		var angle: float = b["angle"]
		var reach := float(b["reach"]) * GameState.weapon_pct("band_size")
		var s := _take()
		s.position = origin
		s.scale = Vector2.ONE * (reach / float(def["tune_reach"]))
		s.modulate = Color(1.6, 1.4, 0.6, 0.8)  # the cleave's own art, replayed as golden light
		s.play("d%d" % posmod(roundi(angle / (PI / 8.0)), 16))
		for e in enemies.query_circle(origin, reach):
			var to := e.center() - origin
			if _in_slash(to, posmod(roundi(angle / (PI / 8.0)), 16), reach):
				if GameState.has("radiance_1", 3):
					e.apply_slow(_m("radiance_1", 3, "tune_slow"), _m("radiance_1", 3, "tune_time"))
				var killed := combat.hit(e, _band_damage(), "band", "", false, false)
				if GameState.has("radiance_3"):
					player.heal(_m("radiance_3", 1, "tune_heal_per_hit") * GameState.weapon_pct("heal"))
				if killed and GameState.has("radiance_1", 6):
					player.heal(player.max_health * _m("radiance_1", 6, "tune_heal"))


func _wave(angle: float) -> void:
	var s := AnimatedSprite2D.new()
	s.sprite_frames = GameData.sprite_frames("dawn_wave")
	s.play("d%d" % posmod(roundi(angle / (PI / 8.0)), 16))
	s.position = _shoulder()
	add_child(s)
	var life := _m("radiance_2", 1, "tune_life") * (_m("radiance_2", 3, "tune_life_mult") if GameState.has("radiance_2", 3) else 1.0)
	_waves.append({"pos": _shoulder(), "vel": Vector2.from_angle(angle) * _m("radiance_2", 1, "tune_speed"), "left": life, "hit": [], "sprite": s})


func _tick_waves(delta: float) -> void:
	var damage := float(def["tune_damage"]) * GameState.weapon_pct("damage") * _m("radiance_2", 1, "tune_ratio") * GameState.weapon_pct("wave_damage")
	var r := _m("radiance_2", 1, "tune_radius") * GameState.weapon_pct("size")
	for i in range(_waves.size() - 1, -1, -1):
		var w := _waves[i]
		w["left"] = float(w["left"]) - delta
		w["pos"] = (w["pos"] as Vector2) + (w["vel"] as Vector2) * delta
		var s: AnimatedSprite2D = w["sprite"]
		s.position = w["pos"]
		s.modulate.a = clampf(float(w["left"]) * 3.0, 0.0, 1.0)
		for e in enemies.query_circle(w["pos"], r):
			if not (w["hit"] as Array).has(e):
				(w["hit"] as Array).append(e)
				combat.hit(e, damage, "wave")
				if not GameState.has("radiance_2", 3) and (w["hit"] as Array).size() >= 3:
					w["left"] = 0.0  # without L3 the wave stops after a few enemies
		if float(w["left"]) <= 0.0:
			s.queue_free()
			_waves.remove_at(i)


func _spin() -> void:
	var origin := _shoulder()
	var reach := _reach() * _m("radiance_3", 1, "tune_reach") * GameState.weapon_pct("spin_area")
	if GameState.has("radiance_3", 3):
		for e in enemies.query_circle(origin, reach * 1.6):
			e.push = (origin - e.center()).normalized() * _m("radiance_3", 3, "tune_pull")
	var s := combat.sprite("fx_spin_cleave", origin, self, 1)
	s.scale = Vector2.ONE * (reach / 44.0)
	s.animation_finished.connect(s.queue_free)
	player.play_attack("attack")
	combat.sfx.play(def["sfx_fire"], -6.0)
	var damage := float(def["tune_damage"]) * GameState.weapon_pct("damage") * _m("radiance_3", 1, "tune_ratio")
	for e in enemies.query_circle(origin, reach):
		combat.hit(e, damage, "cleave")
	if GameState.has("radiance_3", 6):
		var ring := combat.sprite("fx_light_ring", player.position, get_parent().get("ground_layer"), 0)
		ring.scale = Vector2.ONE * (reach / 56.0)  # fx_light_ring is drawn at 2x
		_rings.append({"pos": player.position, "left": _m("radiance_3", 6, "tune_life"), "sprite": ring, "r": reach})


func _tick_rings(delta: float) -> void:
	_ring_tick -= delta
	var tick := _ring_tick <= 0.0
	if tick:
		_ring_tick = 0.25
	for i in range(_rings.size() - 1, -1, -1):
		var g := _rings[i]
		g["left"] = float(g["left"]) - delta
		var s: AnimatedSprite2D = g["sprite"]
		s.modulate.a = clampf(float(g["left"]), 0.0, 1.0)
		if float(g["left"]) <= 0.0:
			s.queue_free()
			_rings.remove_at(i)
		elif tick:
			for e in enemies.query_circle(g["pos"], float(g["r"])):
				combat.hit(e, _m("radiance_3", 6, "tune_dps") * 0.25, "band", "", false, false)


func _pose(angle: float) -> void:
	var deg := rad_to_deg(angle)
	var anim := "attack"
	if deg < -45.0 and deg > -135.0:
		anim = "attack_up"
	elif deg > 45.0 and deg < 135.0:
		anim = "attack_down"
	player.play_attack(anim, signf(cos(angle)))


func _take() -> AnimatedSprite2D:
	var s: AnimatedSprite2D
	if _free.is_empty():
		s = AnimatedSprite2D.new()
		s.sprite_frames = GameData.sprite_frames(art)
		s.animation_finished.connect(func() -> void:
			s.visible = false
			_free.append(s))
		add_child(s)
	else:
		s = _free.pop_back()
	s.visible = true
	s.modulate = Color.WHITE
	return s


func _overcharge_every() -> float:
	return float(GameData.file("boons")["tune_jackpots"]["overcharge"]["every_seconds"])
