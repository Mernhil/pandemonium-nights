class_name MeteorShower
extends Node2D
## Fire subclass (barrage): every few seconds meteors fall on the densest group near the hero.
##   L3 +1 meteor; L6 the last meteor is a giant that stuns.

const PART := "fire_barrage"
const FALL_FROM := Vector2(-60, -120)  # meteors come in from the top left
const IMPACT_OFFSET := Vector2(0, -8)  # fx_meteor_impact: 64x40, ground centre at (32, 28)
const ROCK_OFFSET := Vector2(-3, -11)  # fx_meteor_fall: 20x40, the rock at (13, 31)

var combat: Combat
var _left := 2.0
var _falling: Array[Dictionary] = []  # {target, t, giant, sprite}
var _queue: Array[Dictionary] = []  # {delay, target, giant}


func _m(level: int, key: String) -> float:
	return float(GameData.mech(PART, level)[key])


func _ready() -> void:
	z_index = 7


func _process(delta: float) -> void:
	_left -= delta
	if _left <= 0.0:
		_left = _m(1, "tune_every") * GameState.spct(PART, "cooldown") * GameState.pct("cooldown_pct")
		_shower()
	for i in range(_queue.size() - 1, -1, -1):
		_queue[i]["delay"] = float(_queue[i]["delay"]) - delta
		if float(_queue[i]["delay"]) <= 0.0:
			var q: Dictionary = _queue[i]
			_queue.remove_at(i)
			_start_fall(q["target"], q["giant"])
	var fall := _m(1, "tune_fall")
	for i in range(_falling.size() - 1, -1, -1):
		var f := _falling[i]
		f["t"] = float(f["t"]) + delta / fall
		var s: AnimatedSprite2D = f["sprite"]
		var k := clampf(float(f["t"]), 0.0, 1.0)
		s.position = (f["target"] as Vector2) + FALL_FROM * (1.0 - k) - ROCK_OFFSET * s.scale.x
		if float(f["t"]) >= 1.0:
			_falling.remove_at(i)
			s.queue_free()
			_impact(f["target"], f["giant"])


func _shower() -> void:
	var center := combat.enemies.densest(combat.player.position, 220.0, 30.0)
	if center == Vector2.INF:
		return
	var n := int(_m(1, "tune_count")) + int(GameState.sstat(PART, "count"))
	var spread := _m(1, "tune_spread")
	for k in n:
		var giant := GameState.has(PART, 6) and k == n - 1
		var at := center if giant else center + Vector2(randf_range(-spread, spread), randf_range(-spread, spread) * 0.6)
		_queue.append({"delay": k * _m(1, "tune_gap"), "target": at.round(), "giant": giant})


func _start_fall(at: Vector2, giant: bool) -> void:
	var s := combat.sprite("fx_meteor_fall", at + FALL_FROM, self, 0)
	s.scale = Vector2.ONE * (_m(6, "tune_scale") if giant else 1.0)
	_falling.append({"target": at, "t": 0.0, "giant": giant, "sprite": s})


func _impact(at: Vector2, giant: bool) -> void:
	var scale_k := _m(6, "tune_scale") if giant else 1.0
	var r := _m(1, "tune_area") * GameState.spct(PART, "size") * GameState.pct("area_pct") * scale_k
	var damage := _m(1, "tune_damage") * GameState.spct(PART, "damage") * (_m(6, "tune_damage_mult") if giant else 1.0)
	var s := combat.sprite("fx_meteor_impact", at, get_parent(), -1)
	s.offset = IMPACT_OFFSET
	s.scale = Vector2.ONE * (r / 26.0)
	s.animation_finished.connect(s.queue_free)
	combat.sfx.play("mage_fire_explosion", -8.0)
	for e in combat.enemies.query_circle(at, r):
		combat.hit(e, damage, "meteor", "", true)
		if giant:
			e.stun_left = maxf(e.stun_left, _m(6, "tune_stun"))
