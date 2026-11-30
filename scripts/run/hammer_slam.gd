class_name HammerSlam
extends Node2D
## The Crusader line weapon (form: area). The cleave becomes a hammer slam: shockwave rings around
## the hero. Stats carry over from the trunk (size -> ring radius, count -> extra rings).
##   Crusader I    L3 stuns at the centre; L6 you leap onto the densest group nearby
##   Crusader II   cracks that erupt; L3 cracks spread in a line ahead; L6 eruptions stun + vulnerable
##   Crusader III  a second, larger shockwave; L3 it drags enemies in; L6 every 4th slam is triple
##   Avenging Angel (final): every slam is a dive from above; L3 a banner where you land;
##                  L5 hammers fall after every dive; L6 you take 30% less damage

signal landed(at: Vector2)

var combat: Combat
var player: Player
var enemies: EnemyManager
var ground_layer: Node2D
var def: Dictionary
var banner: WarBanner  # Avenging Angel L3 plants one
var hammers: HolyHammers  # Avenging Angel L5 drops some
var _cooldown_left := 0.6
var _slams := 0
var _later: Array[Dictionary] = []  # {left, kind, at, radius, damage}
var _cracks: Array[Dictionary] = []  # {left, at, sprite}
var _leap: Dictionary = {}


func setup(weapon_id: String) -> void:
	def = GameData.weapon(weapon_id)
	z_index = 5
	if GameState.has("crusader_final", 6):
		GameState.add_mods({"damage_taken_pct": _m("crusader_final", 6, "tune_reduction")})


func _m(part: String, level: int, key: String) -> float:
	return float(GameData.mech(part, level)[key])


func _radius() -> float:
	var r := _m("crusader_1", 1, "tune_radius") * GameState.weapon_pct("size") * GameState.pct("area_pct")
	if GameState.has("crusader_final"):
		r *= _m("crusader_final", 1, "tune_radius_mult")
	return r


func _damage() -> float:
	var d := float(def["tune_damage"]) * _m("crusader_1", 1, "tune_damage_mult") * GameState.weapon_pct("damage")
	if GameState.has("crusader_final"):
		d *= _m("crusader_final", 1, "tune_damage_mult")
	return d


func _process(delta: float) -> void:
	_tick_leap(delta)
	_tick_later(delta)
	_tick_cracks(delta)
	_cooldown_left -= delta
	if _cooldown_left > 0.0 or not _leap.is_empty():
		return
	if enemies.nearest(player.position, float(def["tune_range"]) + 30.0) == null:
		return
	_cooldown_left = maxf(0.35, float(def["tune_cooldown"]) * _m("crusader_1", 1, "tune_cooldown_mult")
		* GameState.pct("cooldown_pct") * GameState.weapon_pct("cooldown"))
	_start()


func _start() -> void:
	var dive := GameState.has("crusader_final")
	var leap := dive or GameState.has("crusader_1", 6)
	var to := player.position
	if leap:
		var range_px := _m("crusader_final", 1, "tune_range") if dive else _m("crusader_1", 6, "tune_range")
		var spot := enemies.densest(player.position, range_px, 30.0)
		if spot != Vector2.INF and (world_map_free(spot)):
			to = spot
	_leap = {"from": player.position, "to": to, "t": 0.0, "time": _m("crusader_1", 6, "tune_leap_time"), "height": 26.0 if dive else 12.0}
	player.ghost = true  # untouchable in the air
	player.play_attack("attack_down")


func world_map_free(p: Vector2) -> bool:
	return player.world_map == null or not player.world_map.is_blocked(p)


func _tick_leap(delta: float) -> void:
	if _leap.is_empty():
		return
	_leap["t"] = float(_leap["t"]) + delta / float(_leap["time"])
	var k := clampf(float(_leap["t"]), 0.0, 1.0)
	player.position = (_leap["from"] as Vector2).lerp(_leap["to"], k)
	player.sprite.position.y = -sin(k * PI) * float(_leap["height"])
	if k >= 1.0:
		player.sprite.position.y = 0.0
		player.ghost = false
		_leap = {}
		_slam(player.position)


func _slam(at: Vector2) -> void:
	_slams += 1
	var r := _radius()
	var damage := _damage()
	_ring(at, r, damage)
	var rings := 1 + GameState.weapon_add("count") + int(GameState.mod("count"))
	for k in range(1, rings):
		_later.append({"left": _m("crusader_1", 1, "tune_ring_gap") * k, "kind": "ring", "at": at, "radius": r + 18.0 * k, "damage": damage * 0.7})
	if GameState.has("crusader_3"):
		var second := {"left": _m("crusader_3", 1, "tune_delay"), "kind": "second", "at": at,
			"radius": r * _m("crusader_3", 1, "tune_radius"), "damage": damage * _m("crusader_3", 1, "tune_ratio") * GameState.weapon_pct("second_damage")}
		_later.append(second)
		if GameState.has("crusader_3", 6) and _slams % int(_m("crusader_3", 6, "tune_every")) == 0:
			var third := second.duplicate()
			third["left"] = float(second["left"]) * 2.0
			third["radius"] = float(second["radius"]) * 1.3
			_later.append(third)
	if GameState.has("crusader_2"):
		_crack_up(at)
	if GameState.has("crusader_final"):
		if GameState.has("crusader_final", 3) and banner != null:
			banner.plant(at)
		if GameState.has("crusader_final", 5) and hammers != null:
			hammers.drop_on(at, int(_m("crusader_final", 5, "tune_hammers")))
	landed.emit(at)


func _ring(at: Vector2, r: float, damage: float) -> void:
	var s := combat.sprite("fx_shockwave", at, ground_layer, 1)
	s.scale = Vector2.ONE * (r / 40.0)
	s.animation_finished.connect(s.queue_free)
	combat.sfx.play("paladin_holy_cleave", -6.0)
	for e in enemies.query_circle(at, r):
		combat.hit(e, damage, "slam")
		if GameState.has("crusader_1", 3) and e.pos.distance_to(at) <= r * _m("crusader_1", 3, "tune_core"):
			e.stun_left = maxf(e.stun_left, _m("crusader_1", 3, "tune_stun"))
		e.push = (e.pos - at).normalized() * 60.0


func _tick_later(delta: float) -> void:
	for i in range(_later.size() - 1, -1, -1):
		var l := _later[i]
		l["left"] = float(l["left"]) - delta
		if float(l["left"]) > 0.0:
			continue
		_later.remove_at(i)
		if l["kind"] == "second" and GameState.has("crusader_3", 3):
			for e in enemies.query_circle(l["at"], float(l["radius"]) * 1.4):
				e.push = ((l["at"] as Vector2) - e.pos).normalized() * _m("crusader_3", 3, "tune_pull")
		_ring(l["at"], float(l["radius"]), float(l["damage"]))


func _crack_up(at: Vector2) -> void:
	var n := int(_m("crusader_2", 1, "tune_cracks"))
	var length := _m("crusader_2", 1, "tune_length")
	var spots: Array[Vector2] = []
	for k in n:
		spots.append(at + Vector2.from_angle(TAU * k / n + randf() * 0.5) * length)
	if GameState.has("crusader_2", 3):
		var target := enemies.nearest(at, 160.0)
		var dir := (target.pos - at).normalized() if target else Vector2.RIGHT
		for k in int(_m("crusader_2", 3, "tune_line")):
			spots.append(at + dir * length * (k + 1.2))
	for p in spots:
		var s := combat.sprite("fx_crack", p, ground_layer, 0)
		s.rotation = (p - at).angle()
		_cracks.append({"left": _m("crusader_2", 1, "tune_delay") * GameState.weapon_pct("duration"), "at": p, "sprite": s})


func _tick_cracks(delta: float) -> void:
	for i in range(_cracks.size() - 1, -1, -1):
		var c := _cracks[i]
		c["left"] = float(c["left"]) - delta
		if float(c["left"]) > 0.0:
			continue
		_cracks.remove_at(i)
		(c["sprite"] as Node).queue_free()
		var at: Vector2 = c["at"]
		var erupt := combat.sprite("fx_crack_erupt", at, get_parent(), 2)
		erupt.offset = Vector2(0, -16)
		erupt.animation_finished.connect(erupt.queue_free)
		var r := _m("crusader_2", 1, "tune_radius") * GameState.weapon_pct("size")
		var damage := _damage() * _m("crusader_2", 1, "tune_ratio") * GameState.weapon_pct("crack_damage")
		for e in enemies.query_circle(at, r):
			combat.hit(e, damage, "slam")
			if GameState.has("crusader_2", 6):
				e.stun_left = maxf(e.stun_left, _m("crusader_2", 6, "tune_stun"))
				e.apply_vuln(_m("crusader_2", 6, "tune_vuln"), _m("crusader_2", 6, "tune_vuln_time"))
