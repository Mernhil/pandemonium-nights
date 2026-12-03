class_name OrbitShields
extends Node2D
## The Bastion line weapon (form: orbit). The cleave becomes shields circling the hero that bash what
## they touch. Stats carry over (size -> orbit radius, count -> shields, speed -> orbit speed).
##   Bastion I    L3 knockback; L6 shields leave a trail of light
##   Bastion II   each shield blocks a hit, then recharges; L3 a block bursts light; L6 a block = +30% damage
##   Bastion III  shields fly out at the nearest enemies and come back; L3 they bounce to a second enemy;
##                L6 every 3rd throw they spin on the spot for 2 s
##   Saint (final): +2 shields that grow with every block; L5 the guardian gets a halo;
##                  L6 Judgment strikes whatever touched you lately

signal blocked

var combat: Combat
var player: Player
var enemies: EnemyManager
var ground_layer: Node2D
var def: Dictionary
var _shields: Array[Dictionary] = []  # {sprite, angle, state, pos, target, hit_left: {}, recharge, home_t, spin_left, bounced}
var _angle := 0.0
var _throw_left := 2.0
var _throws := 0
var _trail: Array[Dictionary] = []
var _trail_left := 0.0
var _trail_tick := 0.0
var _blocks := 0
var _bonus_left := 0.0
var _halo: AnimatedSprite2D


func setup(weapon_id: String) -> void:
	def = GameData.weapon(weapon_id)
	z_index = 6
	var n := int(_m("bastion_1", 1, "tune_shields")) + GameState.weapon_add("count") + int(GameState.mod("count"))
	if GameState.has("bastion_final"):
		n += int(_m("bastion_final", 1, "tune_extra_shields"))
		pass  # the Saint sprite already wears a halo: no second one (user, 3 Dec 2026)
	for i in n:
		var s := combat.sprite("fx_orbit_shield", player.position, self, 0)
		_shields.append({"sprite": s, "state": "orbit", "pos": player.position, "target": null, "hits": {}, "recharge": 0.0,
			"spin_left": 0.0, "bounced": false})
	if GameState.has("bastion_2"):
		player.block_guard = _try_block


func _m(part: String, level: int, key: String) -> float:
	return float(GameData.mech(part, level)[key])


func _radius() -> float:
	return _m("bastion_1", 1, "tune_radius") * GameState.weapon_pct("size") * GameState.pct("area_pct")


func _damage() -> float:
	var d := float(def["tune_damage"]) * _m("bastion_1", 1, "tune_damage_mult") * GameState.weapon_pct("damage")
	if GameState.has("bastion_final"):
		d *= 1.0 + minf(_blocks * _m("bastion_final", 1, "tune_growth_per_block"), _m("bastion_final", 1, "tune_growth_max")) / 100.0
	return d


func _process(delta: float) -> void:
	var speed := _m("bastion_1", 1, "tune_speed") * GameState.weapon_pct("speed")
	_angle += speed * delta
	var n := _shields.size()
	var center := player.position + Vector2(0, -12)
	if _halo:
		_halo.position = player.position + Vector2(0, -44)
	if _bonus_left > 0.0:
		_bonus_left -= delta
		if _bonus_left <= 0.0:
			GameState.remove_mods({"damage_pct": _m("bastion_2", 6, "tune_bonus")})
	if GameState.has("bastion_3"):
		_throw_left -= delta
		if _throw_left <= 0.0:
			_throw_left = _m("bastion_3", 1, "tune_every") * GameState.pct("cooldown_pct") * GameState.weapon_pct("cooldown")
			_throw()
	for i in n:
		var sh := _shields[i]
		var s: AnimatedSprite2D = sh["sprite"]
		if float(sh["recharge"]) > 0.0:
			sh["recharge"] = float(sh["recharge"]) - delta
			s.modulate.a = 0.35
		else:
			s.modulate.a = 1.0
		var home := center + Vector2.from_angle(_angle + TAU * i / n) * _radius()
		match sh["state"]:
			"orbit":
				sh["pos"] = home
			"out":
				var t: EnemyManager.Enemy = sh["target"]
				if t == null or t.dying:
					sh["state"] = "back"
				else:
					var to := t.center() - (sh["pos"] as Vector2)
					sh["pos"] = (sh["pos"] as Vector2) + to.limit_length(_m("bastion_3", 1, "tune_speed") * GameState.weapon_pct("speed") * delta)
					if to.length() < 8.0:
						_bash(t, sh)
						if GameState.has("bastion_3", 3) and not sh["bounced"]:
							sh["bounced"] = true
							sh["target"] = enemies.nearest(t.center(), 80.0, [t])
						elif float(sh["spin_left"]) > 0.0:
							sh["state"] = "spin"
						else:
							sh["state"] = "back"
			"spin":
				sh["spin_left"] = float(sh["spin_left"]) - delta
				sh["pos"] = (sh["pos"] as Vector2) + Vector2.from_angle(_angle * 4.0) * 0.6
				if float(sh["spin_left"]) <= 0.0:
					sh["state"] = "back"
			"back":
				var to := home - (sh["pos"] as Vector2)
				sh["pos"] = (sh["pos"] as Vector2) + to.limit_length(_m("bastion_3", 1, "tune_speed") * delta)
				if to.length() < 4.0:
					sh["state"] = "orbit"
		s.position = sh["pos"]
		_touch(sh, delta)
	_tick_trail(delta)


## Bash whatever the shield touches (each enemy once per hit_every).
func _touch(sh: Dictionary, delta: float) -> void:
	var hits: Dictionary = sh["hits"]
	for k: EnemyManager.Enemy in hits.keys():
		hits[k] = float(hits[k]) - delta
		if float(hits[k]) <= 0.0:
			hits.erase(k)
	for e in enemies.query_circle(sh["pos"], _m("bastion_1", 1, "tune_hit_radius")):
		if not hits.has(e):
			_bash(e, sh)


func _bash(e: EnemyManager.Enemy, sh: Dictionary) -> void:
	(sh["hits"] as Dictionary)[e] = _m("bastion_1", 1, "tune_hit_every")
	combat.hit(e, _damage(), "shield", "fx_shield_block", false)
	if GameState.has("bastion_1", 3):
		e.push = (e.pos - player.position).normalized() * _m("bastion_1", 3, "tune_push")


func _throw() -> void:
	_throws += 1
	var spin := GameState.has("bastion_3", 6) and _throws % int(_m("bastion_3", 6, "tune_every")) == 0
	var taken: Array = []
	for sh in _shields:
		if sh["state"] != "orbit":
			continue
		var t := enemies.nearest(player.position, _m("bastion_3", 1, "tune_range") * GameState.weapon_pct("range"), taken)
		if t == null:
			return
		taken.append(t)
		sh["state"] = "out"
		sh["target"] = t
		sh["bounced"] = false
		sh["spin_left"] = _m("bastion_3", 6, "tune_spin") if spin else 0.0


## Bastion II: a ready shield takes the hit for the hero.
func _try_block() -> bool:
	for sh in _shields:
		if float(sh["recharge"]) <= 0.0 and sh["state"] == "orbit":
			sh["recharge"] = _m("bastion_2", 1, "tune_recharge")
			_blocks += 1
			blocked.emit()
			combat.sfx.play("ui_confirm", -10.0)
			if GameState.has("bastion_2", 3):
				var r := _m("bastion_2", 3, "tune_radius") * GameState.pct("area_pct")
				combat.area(player.position, r, _m("bastion_2", 3, "tune_damage") * GameState.weapon_pct("damage"), "shield", "fx_holy_burst", combat.fx.fit("fx_holy_burst", r))
			if GameState.has("bastion_2", 6):
				if _bonus_left <= 0.0:
					GameState.add_mods({"damage_pct": _m("bastion_2", 6, "tune_bonus")})
				_bonus_left = _m("bastion_2", 6, "tune_time")
			return true
	return false


func _tick_trail(delta: float) -> void:
	if not GameState.has("bastion_1", 6):
		return
	_trail_left -= delta
	if _trail_left <= 0.0:
		_trail_left = _m("bastion_1", 6, "tune_every")
		for sh in _shields:
			var s := combat.sprite("fx_holy_fire", sh["pos"] + Vector2(0, 12), ground_layer, 0)
			s.scale = Vector2.ONE * 0.5
			_trail.append({"pos": sh["pos"] + Vector2(0, 12), "left": _m("bastion_1", 6, "tune_life"), "sprite": s})
	_trail_tick -= delta
	var tick := _trail_tick <= 0.0
	if tick:
		_trail_tick = 0.25
	for i in range(_trail.size() - 1, -1, -1):
		var t := _trail[i]
		t["left"] = float(t["left"]) - delta
		(t["sprite"] as AnimatedSprite2D).modulate.a = clampf(float(t["left"]) * 2.0, 0.0, 1.0)
		if float(t["left"]) <= 0.0:
			(t["sprite"] as Node).queue_free()
			_trail.remove_at(i)
		elif tick:
			for e in enemies.query_circle(t["pos"], 8.0):
				combat.hit(e, _m("bastion_1", 6, "tune_dps") * 0.25, "shield", "", false, false)
