class_name HolyHammers
extends Node2D
## Crusader subclass (barrage): holy hammers fall on the densest group. L3 +1 hammer; L5 they stun;
## L6 the last hammer is a giant that leaves holy fire.

const PART := "crusader_hammers"

var combat: Combat
var ground_layer: Node2D
var _left := 2.0
var _falling: Array[Dictionary] = []  # {to, t, giant, sprite}
var _fires: Array[Dictionary] = []
var _fire_tick := 0.0


func _m(level: int, key: String) -> float:
	return float(GameData.mech(PART, level)[key])


func _ready() -> void:
	z_index = 7


func _process(delta: float) -> void:
	if GameState.has(PART):
		_left -= delta
		if _left <= 0.0:
			_left = _m(1, "tune_every") * GameState.spct(PART, "cooldown") * GameState.pct("cooldown_pct")
			var spot := combat.enemies.densest(combat.player.position, 220.0, 30.0)
			if spot != Vector2.INF:
				drop_on(spot, int(_m(1, "tune_count")) + int(GameState.sstat(PART, "count")))
	for i in range(_falling.size() - 1, -1, -1):
		var f := _falling[i]
		f["t"] = float(f["t"]) + delta / _m(1, "tune_fall")
		var s: AnimatedSprite2D = f["sprite"]
		s.position = (f["to"] as Vector2) + Vector2(0, -110) * (1.0 - clampf(float(f["t"]), 0.0, 1.0)) - Vector2(0, 10)
		if float(f["t"]) >= 1.0:
			s.queue_free()
			_falling.remove_at(i)
			_impact(f["to"], f["giant"])
	_tick_fires(delta)


## Drops n hammers around a spot (also used by the Avenging Angel's dives).
func drop_on(at: Vector2, n: int) -> void:
	var spread := _m(1, "tune_spread")
	for k in n:
		var giant := GameState.has(PART, 6) and k == n - 1
		var to := at if k == 0 else at + Vector2(randf_range(-spread, spread), randf_range(-spread, spread) * 0.6)
		var s := combat.sprite("fx_holy_hammer", to + Vector2(0, -110), self, 0)
		s.scale = Vector2.ONE * (_m(6, "tune_scale") if giant else 1.0)
		_falling.append({"to": to, "t": -0.12 * k, "giant": giant, "sprite": s})


func _impact(at: Vector2, giant: bool) -> void:
	var r := _m(1, "tune_radius") * GameState.spct(PART, "size") * GameState.pct("area_pct") * (_m(6, "tune_scale") if giant else 1.0)
	var wave := combat.sprite("fx_shockwave", at, ground_layer, 1)
	wave.scale = Vector2.ONE * (r / 40.0)
	wave.animation_finished.connect(wave.queue_free)
	combat.sfx.play("paladin_holy_cleave", -8.0)
	for e in combat.enemies.query_circle(at, r):
		combat.hit(e, _m(1, "tune_damage") * GameState.spct(PART, "damage") * (2.0 if giant else 1.0), "hammer")
		if GameState.has(PART, 5):
			e.stun_left = maxf(e.stun_left, _m(5, "tune_stun"))
	if giant:
		var fire := combat.sprite("fx_holy_fire", at, ground_layer, 0)
		fire.scale = Vector2.ONE * (r / 24.0)
		_fires.append({"pos": at, "left": _m(6, "tune_fire_life"), "sprite": fire, "r": r})


func _tick_fires(delta: float) -> void:
	_fire_tick -= delta
	var tick := _fire_tick <= 0.0
	if tick:
		_fire_tick = 0.25
	for i in range(_fires.size() - 1, -1, -1):
		var f := _fires[i]
		f["left"] = float(f["left"]) - delta
		(f["sprite"] as AnimatedSprite2D).modulate.a = clampf(float(f["left"]), 0.0, 1.0)
		if float(f["left"]) <= 0.0:
			(f["sprite"] as Node).queue_free()
			_fires.remove_at(i)
		elif tick:
			for e in combat.enemies.query_circle(f["pos"], float(f["r"])):
				combat.hit(e, _m(6, "tune_fire_dps") * 0.25, "hammer", "", false, false)
