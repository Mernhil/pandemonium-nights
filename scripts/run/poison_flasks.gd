class_name PoisonFlasks
extends Node2D
## Necromancy subclass (zone): flying minions drop flasks on enemies. Every flask deals small area
## damage; the types take turns:
##   glass (L1, yellow art): slows          poison (L3, green): leaves a poison pool
##   weakening (L6, purple art: there is no red flask art): enemies hit deal less damage
## Carriers: 1, +1 at L5, +1 at L6 (count stat). Their art does not exist yet, so the flasks fall
## from above the screen for now (docs/missing_art.md).

const PART := "necro_poison"
const FALL_FROM := Vector2(0, -90)
const ZONE_OFFSET := Vector2.ZERO

var combat: Combat
var ground_layer: Node2D
var _left: Array[float] = []
var _turn := 0
var _falling: Array[Dictionary] = []  # {target, t, type, sprite}
var _pools: Array[Dictionary] = []  # {pos, left, sprite}
var _pool_tick := 0.0


func _m(level: int, key: String) -> float:
	return float(GameData.mech(PART, level)[key])


func _ready() -> void:
	z_index = 7
	var carriers := 1 + int(GameState.sstat(PART, "count"))
	for i in carriers:
		_left.append(0.4 * i)


func _types() -> Array[String]:
	var out: Array[String] = ["glass"]
	if GameState.has(PART, 3):
		out.append("poison")
	if GameState.has(PART, 6):
		out.append("weaken")
	return out


func _process(delta: float) -> void:
	var every := _m(1, "tune_every") / GameState.spct(PART, "attack_speed") * GameState.pct("cooldown_pct")
	for i in _left.size():
		_left[i] -= delta
		if _left[i] <= 0.0:
			_left[i] = every
			_throw()
	for i in range(_falling.size() - 1, -1, -1):
		var f := _falling[i]
		f["t"] = float(f["t"]) + delta / _m(1, "tune_fall")
		var s: AnimatedSprite2D = f["sprite"]
		s.position = (f["target"] as Vector2) + FALL_FROM * (1.0 - clampf(float(f["t"]), 0.0, 1.0))
		if float(f["t"]) >= 1.0:
			_falling.remove_at(i)
			s.queue_free()
			_shatter(f["target"], f["type"])
	_tick_pools(delta)


func _throw() -> void:
	var near := combat.enemies.in_range(combat.player.position, _m(1, "tune_range"))
	if near.is_empty():
		return
	var e: EnemyManager.Enemy = near.pick_random()
	var types := _types()
	var type: String = types[_turn % types.size()]
	_turn += 1
	var art: String = {"glass": "fx_flask_yellow", "poison": "fx_flask_green", "weaken": "fx_flask_purple"}[type]
	var s := combat.sprite(art, e.pos + FALL_FROM, self, 0)
	_falling.append({"target": e.pos, "t": 0.0, "type": type, "sprite": s})


func _shatter(at: Vector2, type: String) -> void:
	var r := _m(1, "tune_area") * GameState.spct(PART, "size") * GameState.pct("area_pct")
	combat.sfx.play("mage_flask_shatter", -10.0)
	var zone: String = {"glass": "fx_poison_zone_yellow", "poison": "fx_poison_zone_green", "weaken": "fx_poison_zone_purple"}[type]
	var splash := combat.sprite(zone, at, ground_layer, 0)
	splash.scale = Vector2.ONE * (r / 24.0)
	var damage := _m(1, "tune_damage") * GameState.spct(PART, "damage")
	for e in combat.enemies.query_circle(at, r):
		combat.hit(e, damage, "poison")
		match type:
			"glass":
				e.apply_slow(_m(1, "tune_slow"), _m(1, "tune_slow_time"))
			"weaken":
				e.apply_weak(_m(6, "tune_weaken"), _m(6, "tune_weaken_time"))
	if type == "poison":
		_pools.append({"pos": at, "left": _m(3, "tune_duration") * GameState.spct(PART, "duration"), "sprite": splash, "r": r})
	else:
		# A quick splash, then gone.
		var t := create_tween()
		t.tween_property(splash, "modulate:a", 0.0, 0.5)
		t.tween_callback(splash.queue_free)


func _tick_pools(delta: float) -> void:
	_pool_tick -= delta
	var tick := _pool_tick <= 0.0
	if tick:
		_pool_tick = 0.25
	for i in range(_pools.size() - 1, -1, -1):
		var p := _pools[i]
		p["left"] = float(p["left"]) - delta
		var s: AnimatedSprite2D = p["sprite"]
		s.modulate.a = clampf(float(p["left"]) * 2.0, 0.0, 1.0)
		if float(p["left"]) <= 0.0:
			_pools.remove_at(i)
			s.queue_free()
		elif tick:
			for e in combat.enemies.query_circle(p["pos"], float(p["r"])):
				combat.hit(e, _m(3, "tune_dps") * GameState.spct(PART, "damage") * 0.25, "poison", "", false, false)
