class_name HammerSlam
extends Node2D
## The Crusader line weapon (form: area). The cleave becomes a hammer slam: shockwave rings around
## the hero. Stats carry over from the trunk (size -> ring radius, count -> extra rings).
##   Crusader I    L3 stuns at the centre; L6 you leap onto the densest group nearby
##   Crusader II   cracks that erupt; L3 cracks spread in a line ahead; L6 eruptions stun + vulnerable
##   Crusader III  a second, larger shockwave; L3 it drags enemies in; L6 every 4th slam is triple
##   Dawnbreaker (final): molten hammer, every slam leaves a burning sunrise crater; L3 each slam plants
##                  a sun standard and craters near one flare; L5 the charge ends in a huge slam;
##                  L6 you take 30% less damage while standing in a crater

signal landed(at: Vector2)

var combat: Combat
var player: Player
var enemies: EnemyManager
var ground_layer: Node2D
var def: Dictionary
var banner: WarBanner  # Dawnbreaker L3 plants it as a sun standard
var _cooldown_left := 0.6
var _slams := 0
var _later: Array[Dictionary] = []  # {left, kind, at, radius, damage}
var _cracks: Array[Dictionary] = []  # {left, at, sprite}
var _leap: Dictionary = {}
var _craters: Array[Dictionary] = []  # Dawnbreaker: {at, r, left, sprite, flare_left}
var _crater_tick := 0.0
var _sheltered := false  # Dawnbreaker L6 reduction applied


func setup(weapon_id: String) -> void:
	def = GameData.weapon(weapon_id)
	z_index = 5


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
	_tick_craters(delta)
	_cooldown_left -= delta
	if _cooldown_left > 0.0 or not _leap.is_empty():
		return
	if enemies.nearest(player.position, float(def["tune_range"]) + 30.0) == null:
		return
	_cooldown_left = maxf(0.35, float(def["tune_cooldown"]) * _m("crusader_1", 1, "tune_cooldown_mult")
		* GameState.pct("cooldown_pct") * GameState.weapon_pct("cooldown"))
	_start()


func _start() -> void:
	var to := player.position
	if GameState.has("crusader_1", 6):
		var spot := enemies.densest(player.position, _m("crusader_1", 6, "tune_range"), 30.0)
		if spot != Vector2.INF and (world_map_free(spot)):
			to = spot
	_leap = {"from": player.position, "to": to, "t": 0.0, "time": _m("crusader_1", 6, "tune_leap_time"), "height": 12.0}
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
		_crater(at, minf(r * _m("crusader_final", 1, "tune_crater_size"), _m("crusader_final", 1, "tune_crater_max")), damage)
		if GameState.has("crusader_final", 3) and banner != null:
			banner.plant(at)
	landed.emit(at)


## Dawnbreaker L5: the charge ends in a huge slam that leaves a great crater (HolyCharge calls this).
func charge_slam(at: Vector2) -> void:
	if not GameState.has("crusader_final", 5):
		return
	var r := _radius() * _m("crusader_final", 5, "tune_radius_mult")
	var damage := _damage() * _m("crusader_final", 5, "tune_damage_mult")
	_ring(at, r, damage)
	var big := combat.sprite("fx_dawn_slam", at, get_parent(), 2)
	big.scale = Vector2.ONE * combat.fx.fit("fx_dawn_slam", r)
	big.animation_finished.connect(big.queue_free)
	combat.sfx.play("boss_sweep", -4.0)
	_crater(at, minf(r * _m("crusader_final", 1, "tune_crater_size"), _m("crusader_final", 1, "tune_crater_max"))
		* _m("crusader_final", 5, "tune_crater_mult"), damage)


func _crater(at: Vector2, r: float, slam_damage: float) -> void:
	while _craters.size() >= int(_m("crusader_final", 1, "tune_max_craters")):
		var old: Dictionary = _craters.pop_front()
		(old["sprite"] as Node).queue_free()
	var s := combat.sprite("fx_sunrise_crater", at, ground_layer, 0)
	s.offset = Vector2(0, -12)  # 144x96 (drawn at 3x), ground centre (72, 60)
	s.scale = Vector2(r / 66.0, r / 66.0)  # the sprite's dish is 66 px wide (radius)
	_craters.append({"at": at, "r": r, "left": _m("crusader_final", 1, "tune_crater_life") * GameState.weapon_pct("duration"),
		"sprite": s, "slam": slam_damage, "dps": slam_damage * _m("crusader_final", 1, "tune_crater_dps"), "flare_left": 0.4})


func _tick_craters(delta: float) -> void:
	if _craters.is_empty():
		_shelter(false)
		return
	_crater_tick -= delta
	var tick := _crater_tick <= 0.0
	if tick:
		_crater_tick = 0.25
	var standards: Array[Vector2] = banner.positions() if banner != null and GameState.has("crusader_final", 3) else []
	var sheltered := false
	for i in range(_craters.size() - 1, -1, -1):
		var c := _craters[i]
		c["left"] = float(c["left"]) - delta
		var s: AnimatedSprite2D = c["sprite"]
		s.modulate.a = clampf(float(c["left"]) * 1.5, 0.0, 0.8)
		if float(c["left"]) <= 0.0:
			s.queue_free()
			_craters.remove_at(i)
			continue
		var at: Vector2 = c["at"]
		var r := float(c["r"])
		if player.position.distance_to(at) <= r:
			sheltered = true
		if tick:
			for e in enemies.query_circle(at, r):
				combat.hit(e, float(c["dps"]) * 0.25, "slam", "", false, false)
		if standards.is_empty():
			continue
		c["flare_left"] = float(c["flare_left"]) - delta
		if float(c["flare_left"]) > 0.0:
			continue
		var near := false
		for p in standards:
			if p.distance_to(at) <= _m("crusader_final", 3, "tune_standard_radius"):
				near = true
				break
		if not near:
			continue
		c["flare_left"] = _m("crusader_final", 3, "tune_flare_every")
		var f := combat.sprite("fx_crater_flare", at, get_parent(), 2)
		f.offset = Vector2(0, -32)  # 128x128 drawn at 2x, ground centre (64, 96)
		f.scale = Vector2.ONE * clampf(r / 44.0, 0.35, 1.0)
		f.animation_finished.connect(f.queue_free)
		for e in enemies.query_circle(at, r * 1.2):
			combat.hit(e, float(c["slam"]) * _m("crusader_final", 3, "tune_flare_ratio"), "slam")
	_shelter(sheltered and GameState.has("crusader_final", 6))


func _shelter(on: bool) -> void:
	if on == _sheltered:
		return
	_sheltered = on
	var mods := {"damage_taken_pct": _m("crusader_final", 6, "tune_reduction")}
	if on:
		GameState.add_mods(mods)
	else:
		GameState.remove_mods(mods)


func _ring(at: Vector2, r: float, damage: float) -> void:
	var s := combat.sprite("fx_slam_shockwave", at, ground_layer, 1)
	s.scale = Vector2.ONE * combat.fx.fit("fx_slam_shockwave", r)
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
