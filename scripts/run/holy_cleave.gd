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


func setup(weapon_id: String) -> void:
	def = GameData.weapon(weapon_id)
	art = def["art"]
	z_index = 5
	_overcharge_left = _overcharge_every()


func _shoulder() -> Vector2:
	return player.position + GameData.vec2(def["tune_shoulder"])


func _reach() -> float:
	return float(def["tune_reach"]) * GameState.weapon_pct("size") * GameState.pct("area_pct")


func _process(delta: float) -> void:
	_cooldown_left -= delta
	if GameState.has_jackpot("overcharge"):
		_overcharge_left -= delta
	for i in range(_queued.size() - 1, -1, -1):
		_queued[i] -= delta
		if _queued[i] <= 0.0:
			_queued.remove_at(i)
			swing()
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
func swing(damage_mult := 1.0, reach_mult := 1.0, at_angle := INF) -> Array[EnemyManager.Enemy]:
	var origin := _shoulder()
	var angle := at_angle
	if angle == INF:
		var target := enemies.nearest(origin, float(def["tune_range"]))
		if target == null:
			return []
		angle = (target.center() - origin).angle()
	var k := posmod(roundi(angle / (PI / 8.0)), 16)
	var reach := _reach() * reach_mult
	var s := _take()
	s.position = origin
	s.scale = Vector2.ONE * (reach / float(def["tune_reach"]))
	s.play("d%d" % k)
	_pose(angle)
	combat.sfx.play(def["sfx_fire"], -8.0)
	var half_arc := deg_to_rad(float(def["tune_arc_degrees"])) / 2.0
	var damage := float(def["tune_damage"]) * GameState.weapon_pct("damage") * damage_mult
	var hit: Array[EnemyManager.Enemy] = []
	for e in enemies.query_circle(origin, reach):
		var to := e.center() - origin
		if absf(angle_difference(angle, to.angle())) <= half_arc or to.length() < 10.0:
			combat.hit(e, damage, "cleave")
			e.push = to.normalized() * float(def["tune_knockback"])
			hit.append(e)
	return hit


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
	return s


func _overcharge_every() -> float:
	return float(GameData.file("boons")["tune_jackpots"]["overcharge"]["every_seconds"])
