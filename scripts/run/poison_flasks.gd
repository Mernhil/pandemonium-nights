class_name PoisonFlasks
extends Node2D
## Necromancy subclass (zone): flying minions carry flasks, fly over an enemy and drop them. Every
## flask deals small area damage; the types take turns:
##   glass (L1, yellow): slows          poison (L3, green): leaves a poison pool
##   weakening (L6, red): enemies hit deal less damage
## Carriers: 1, +1 at L5, +1 at L6 (count stat). minion_flask_carrier (32x32 balloon): shadow is the node position.

const PART := "necro_poison"
const DROP_HEIGHT := Vector2(0, -22)  # the flask leaves the carrier this far above the ground
const CARRIER_SPEED := 150.0

var combat: Combat
var ground_layer: Node2D
var _carriers: Array[Dictionary] = []  # {sprite, state, target, type, left, angle}
var _turn := 0
var _falling: Array[Dictionary] = []  # {target, t, type, sprite}
var _pools: Array[Dictionary] = []  # {pos, left, sprite, r}
var _pool_tick := 0.0


func _m(level: int, key: String) -> float:
	return float(GameData.mech(PART, level)[key])


func _ready() -> void:
	z_index = 7
	var n := 1 + int(GameState.sstat(PART, "count"))
	for i in n:
		var s := AnimatedSprite2D.new()
		s.sprite_frames = GameData.sprite_frames("minion_flask_carrier")
		s.offset = Vector2(0, -13)   # 32x32 balloon (PixelLab), shadow (16, 29) = node position
		s.position = combat.player.position
		s.play("fly")
		add_child(s)
		var c := {"sprite": s, "state": "orbit", "target": Vector2.ZERO, "type": "glass", "left": 0.5 + 0.5 * i, "angle": TAU * i / n}
		s.animation_finished.connect(_on_drop_done.bind(c))
		_carriers.append(c)


func _types() -> Array[String]:
	var out: Array[String] = ["glass"]
	if GameState.has(PART, 3):
		out.append("poison")
	if GameState.has(PART, 6):
		out.append("weaken")
	return out


func _process(delta: float) -> void:
	var every := _m(1, "tune_every") / GameState.spct(PART, "attack_speed") * GameState.pct("cooldown_pct")
	var player := combat.player
	for c in _carriers:
		var s: AnimatedSprite2D = c["sprite"]
		match c["state"]:
			"orbit":
				c["angle"] = float(c["angle"]) + delta * 1.8
				var home := player.position + Vector2.from_angle(c["angle"]) * 26.0
				var to := home - s.position
				s.position += to.limit_length(CARRIER_SPEED * delta)
				if absf(to.x) > 1.0:
					s.flip_h = to.x < 0.0
				c["left"] = float(c["left"]) - delta
				if float(c["left"]) <= 0.0:
					c["left"] = every
					_send(c)
			"fly":
				var to: Vector2 = (c["target"] as Vector2) - s.position
				s.flip_h = to.x < 0.0
				s.position += to.limit_length(CARRIER_SPEED * 1.4 * delta)
				if to.length() < 3.0:
					c["state"] = "drop"
					s.play("drop")
	for i in range(_falling.size() - 1, -1, -1):
		var f := _falling[i]
		f["t"] = float(f["t"]) + delta / 0.2
		var fs: AnimatedSprite2D = f["sprite"]
		fs.position = (f["target"] as Vector2) + DROP_HEIGHT * (1.0 - clampf(float(f["t"]), 0.0, 1.0))
		if float(f["t"]) >= 1.0:
			_falling.remove_at(i)
			fs.queue_free()
			_shatter(f["target"], f["type"])
	_tick_pools(delta)


func _send(c: Dictionary) -> void:
	var near := combat.enemies.in_range(combat.player.position, _m(1, "tune_range"))
	if near.is_empty():
		return
	var e: EnemyManager.Enemy = near.pick_random()
	var types := _types()
	c["type"] = types[_turn % types.size()]
	_turn += 1
	c["target"] = e.pos
	c["state"] = "fly"


## Released on the last frame of the drop animation.
func _on_drop_done(c: Dictionary) -> void:
	if c["state"] != "drop":
		return
	var art: String = {"glass": "fx_flask_yellow", "poison": "fx_flask_green", "weaken": "fx_flask_red"}[c["type"]]
	var fs := combat.sprite(art, (c["target"] as Vector2) + DROP_HEIGHT, self, 0)
	_falling.append({"target": c["target"], "t": 0.0, "type": c["type"], "sprite": fs})
	c["state"] = "orbit"
	(c["sprite"] as AnimatedSprite2D).play("fly")
func _shatter(at: Vector2, type: String) -> void:
	var r := _m(1, "tune_area") * GameState.spct(PART, "size") * GameState.pct("area_pct")
	combat.sfx.play("mage_flask_shatter", -10.0)
	combat.fx.play({"glass": "fx_flask_shatter_yellow", "poison": "fx_flask_shatter_green", "weaken": "fx_flask_shatter_red"}[type], at)
	var zone: String = {"glass": "fx_poison_zone_yellow", "poison": "fx_poison_zone_green", "weaken": "fx_poison_zone_red"}[type]
	var splash := combat.sprite(GameData.sized(zone, r / 24.0), at, ground_layer, 0)  # drawn at that size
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
