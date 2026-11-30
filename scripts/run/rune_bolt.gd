class_name RuneBolt
extends Node2D
## The Mage's starting weapon: homing bolts fired at the nearest enemy. Stats from data/weapons.json,
## scaled by the run's boons. Bolts are pooled sprites updated in one loop.

const MUZZLE := Vector2(0, -18)  # from the hero's feet to the staff
const MIN_COOLDOWN := 0.15

var player: Player
var enemies: EnemyManager
var fx: FxPool
var numbers: DamageNumbers
var sfx: SfxPlayer
var def: Dictionary

var _cooldown_left := 0.5
var _queued: Array[float] = []  # delays of bolts still to fire in this volley
var _overcharge_left := 0.0
var _bolts: Array[Dictionary] = []
var _free: Array[AnimatedSprite2D] = []


func setup(weapon_id: String) -> void:
	def = GameData.weapon(weapon_id)
	z_index = 4
	_overcharge_left = _overcharge_every()


func _process(delta: float) -> void:
	_tick_fire(delta)
	_tick_bolts(delta)


func _tick_fire(delta: float) -> void:
	_cooldown_left -= delta
	if GameState.has_jackpot("overcharge"):
		_overcharge_left -= delta
	var i := _queued.size() - 1
	while i >= 0:
		_queued[i] -= delta
		if _queued[i] <= 0.0:
			_queued.remove_at(i)
			_fire_one()
		i -= 1
	if _cooldown_left > 0.0:
		return
	if enemies.nearest(player.position + MUZZLE, float(def["tune_range"])) == null:
		return
	_cooldown_left = maxf(MIN_COOLDOWN, float(def["tune_cooldown"]) * GameState.pct("cooldown_pct") * GameState.weapon_pct("cooldown"))
	var count := int(def["tune_count"]) + int(GameState.mod("count")) + GameState.weapon_add("count")
	if GameState.has_jackpot("overcharge") and _overcharge_left <= 0.0:
		_overcharge_left = _overcharge_every()
		count *= 2
	var spread := float(def["tune_volley_spread_delay"])
	for n in count:
		_queued.append(n * spread)
	player.play_attack()


func _fire_one() -> void:
	var origin := player.position + MUZZLE
	# Each bolt of a volley takes a different target when it can.
	var taken: Array = []
	for b in _bolts:
		if b["age"] < 0.15 and b["target"] != null:
			taken.append(b["target"])
	var target := enemies.nearest(origin, float(def["tune_range"]), taken)
	if target == null:
		target = enemies.nearest(origin, float(def["tune_range"]))
	if target == null:
		return
	var dir := (target.center() - origin).normalized()
	var s := _take_sprite()
	s.position = origin
	s.rotation = dir.angle()
	var size := float(def["tune_size"]) * GameState.pct("area_pct") * GameState.weapon_pct("size")
	s.scale = Vector2.ONE * size
	_bolts.append({
		"sprite": s, "pos": origin,
		"vel": dir * float(def["tune_projectile_speed"]) * GameState.weapon_pct("speed"),
		"target": target, "age": 0.0,
		"pierce": int(def["tune_pierce"]) + GameState.weapon_add("pierce"), "hit": [],
		"radius": float(def["tune_hit_radius"]) * size,
	})
	sfx.play(def["sfx_fire"], -10.0)


func _tick_bolts(delta: float) -> void:
	var damage := float(def["tune_damage"]) * GameState.pct("damage_pct") * GameState.weapon_pct("damage")
	var turn := float(def["tune_homing_turn_rate"])
	var life := float(def["tune_lifetime"])
	var i := _bolts.size() - 1
	while i >= 0:
		var b := _bolts[i]
		b["age"] = float(b["age"]) + delta
		var pos: Vector2 = b["pos"]
		var vel: Vector2 = b["vel"]
		var target: EnemyManager.Enemy = b["target"]
		if target == null or not target.alive():
			target = enemies.nearest(pos, float(def["tune_range"]), b["hit"])
			b["target"] = target
		if target != null:
			var want := (target.center() - pos).angle()
			var now := vel.angle()
			var step := clampf(angle_difference(now, want), -turn * delta, turn * delta)
			vel = vel.rotated(step)
		pos += vel * delta
		b["pos"] = pos
		b["vel"] = vel
		var s: AnimatedSprite2D = b["sprite"]
		s.position = pos
		s.rotation = vel.angle()
		var spent := float(b["age"]) >= life
		if not spent:
			for e in enemies.query_circle(pos, float(b["radius"])):
				if (b["hit"] as Array).has(e):
					continue
				(b["hit"] as Array).append(e)
				_hit(e, damage)
				b["pierce"] = int(b["pierce"]) - 1
				if int(b["pierce"]) < 0:
					spent = true
					break
		if spent:
			_bolts.remove_at(i)
			s.visible = false
			_free.append(s)
		i -= 1


func _hit(e: EnemyManager.Enemy, damage: float) -> void:
	var at := e.center()
	fx.play(def["impact_art"], at)
	sfx.play(def["sfx_impact"], -14.0)
	numbers.show_number(at + Vector2(0, -8), damage)
	enemies.damage(e, damage)


func _take_sprite() -> AnimatedSprite2D:
	var s: AnimatedSprite2D
	if _free.is_empty():
		s = AnimatedSprite2D.new()
		s.sprite_frames = GameData.sprite_frames(def["art"])
		add_child(s)
	else:
		s = _free.pop_back()
	s.visible = true
	s.play("default")
	return s


func _overcharge_every() -> float:
	return float(GameData.file("boons")["tune_jackpots"]["overcharge"]["every_seconds"])
