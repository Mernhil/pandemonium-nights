class_name RuneBolt
extends Node2D
## The Mage's Arcane weapon: homing bolts at the nearest enemy (data/weapons.json), grown by the
## tree (data/upgrades.json levels, data/mechanics.json numbers):
##   Rune Bolt L6   every 5th cast fires a big bolt that explodes
##   Arcane I       sharper homing; hits leave rune marks that burst; L3 marks slow; L6 a killing
##                  burst marks the nearest enemy
##   Arcane II      bolts split into shards on their last hit; L6 shards burst marks at once (+50%)
##   Arcane III     shards mark too; L3 a rune circle marks everyone near you; L6 bursts set off
##                  nearby marks (chain reaction)

const MUZZLE := Vector2(0, -18)  # from the hero's feet to the staff
const MIN_COOLDOWN := 0.15

var combat: Combat
var player: Player
var enemies: EnemyManager
var def: Dictionary

var _cooldown_left := 0.5
var _queued: Array[Dictionary] = []  # bolts still to fire in this volley: {delay, big}
var _overcharge_left := 0.0
var _casts := 0
var _circle_left := 0.0
var _shots: Array[Dictionary] = []  # bolts and shards in flight
var _marks: Array[Dictionary] = []  # {e, serial, left, sprite, ratio}
var _free: Dictionary = {}  # art -> Array of AnimatedSprite2D


func setup(weapon_id: String) -> void:
	def = GameData.weapon(weapon_id)
	z_index = 4
	_overcharge_left = _overcharge_every()
	enemies.enemy_released.connect(_forget)
	if GameState.has("arcane_3", 3):
		_circle_left = float(GameData.mech("arcane_3", 3)["tune_every"])


func _bolt_art() -> String:
	if GameState.has("arcane_3"):
		return "fx_rune_bolt_t3"
	if GameState.has("arcane_2"):
		return "fx_rune_bolt_t2"
	return def["art"]


func _damage() -> float:
	return float(def["tune_damage"]) * GameState.weapon_pct("damage")


func _process(delta: float) -> void:
	_tick_fire(delta)
	_tick_shots(delta)
	_tick_marks(delta)
	_tick_circle(delta)


# --- Firing -------------------------------------------------------------------------------------

func _tick_fire(delta: float) -> void:
	_cooldown_left -= delta
	if GameState.has_jackpot("overcharge"):
		_overcharge_left -= delta
	var i := _queued.size() - 1
	while i >= 0:
		_queued[i]["delay"] = float(_queued[i]["delay"]) - delta
		if float(_queued[i]["delay"]) <= 0.0:
			var big: bool = _queued[i]["big"]
			_queued.remove_at(i)
			_fire_one(big)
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
	_casts += 1
	var big := GameState.has("rune_bolt", 6) and _casts % int(GameData.mech("rune_bolt", 6)["tune_every"]) == 0
	var spread := float(def["tune_volley_spread_delay"])
	for n in count:
		_queued.append({"delay": n * spread, "big": big and n == 0})
	player.play_attack()


func _fire_one(big: bool) -> void:
	var origin := player.position + MUZZLE
	# Each bolt of a volley takes a different target when it can.
	var taken: Array = []
	for b in _shots:
		if b["kind"] == "bolt" and float(b["age"]) < 0.15 and b["target"] != null:
			taken.append(b["target"])
	var target := enemies.nearest(origin, float(def["tune_range"]), taken)
	if target == null:
		target = enemies.nearest(origin, float(def["tune_range"]))
	if target == null:
		return
	var dir := (target.center() - origin).normalized()
	var size := float(def["tune_size"]) * GameState.pct("area_pct") * GameState.weapon_pct("size")
	var damage := _damage()
	if big:
		var m := GameData.mech("rune_bolt", 6)
		size *= float(m["tune_scale"])
		damage *= float(m["tune_damage_mult"])
	_launch({
		"kind": "bolt", "art": _bolt_art(), "pos": origin, "vel": dir * float(def["tune_projectile_speed"]) * GameState.weapon_pct("speed"),
		"target": target, "serial": target.serial, "age": 0.0, "life": float(def["tune_lifetime"]),
		"pierce": int(def["tune_pierce"]) + GameState.weapon_add("pierce"), "hit": [],
		"radius": float(def["tune_hit_radius"]) * size, "scale": size, "damage": damage, "big": big, "homing": true,
	})
	combat.sfx.play(def["sfx_fire"], -10.0)


func _launch(shot: Dictionary) -> void:
	var s := _take_sprite(shot["art"])
	s.position = shot["pos"]
	s.rotation = (shot["vel"] as Vector2).angle()
	s.scale = Vector2.ONE * float(shot["scale"])
	shot["sprite"] = s
	_shots.append(shot)


# --- Flight and hits ----------------------------------------------------------------------------

func _tick_shots(delta: float) -> void:
	var turn := float(def["tune_homing_turn_rate"])
	if GameState.has("arcane_1"):
		turn *= float(GameData.mech("arcane_1", 1)["tune_homing_mult"])
	var i := _shots.size() - 1
	while i >= 0:
		var b := _shots[i]
		b["age"] = float(b["age"]) + delta
		var pos: Vector2 = b["pos"]
		var vel: Vector2 = b["vel"]
		if b["homing"]:
			var target: EnemyManager.Enemy = b["target"]
			if target == null or not target.alive() or target.serial != int(b["serial"]):
				target = enemies.nearest(pos, float(def["tune_range"]), b["hit"])
				b["target"] = target
				b["serial"] = target.serial if target else 0
			if target != null:
				var step := clampf(angle_difference(vel.angle(), (target.center() - pos).angle()), -turn * delta, turn * delta)
				vel = vel.rotated(step)
		pos += vel * delta
		b["pos"] = pos
		b["vel"] = vel
		var s: AnimatedSprite2D = b["sprite"]
		s.position = pos
		s.rotation = vel.angle()
		var spent := float(b["age"]) >= float(b["life"])
		if not spent:
			for e in enemies.query_circle(pos, float(b["radius"])):
				if (b["hit"] as Array).has(e):
					continue
				(b["hit"] as Array).append(e)
				_on_hit(b, e)
				b["pierce"] = int(b["pierce"]) - 1
				if int(b["pierce"]) < 0:
					spent = true
					if b["kind"] == "bolt" and GameState.has("arcane_2"):
						_split(pos, vel, float(b["damage"]), e)
					break
		if spent:
			_shots.remove_at(i)
			_give_sprite(b["art"], s)
		i -= 1


func _on_hit(b: Dictionary, e: EnemyManager.Enemy) -> void:
	var damage: float = b["damage"]
	if b["kind"] == "shard":
		if GameState.has("arcane_2", 6) and _mark_of(e) >= 0:
			_burst(_mark_of(e), 1.0 + float(GameData.mech("arcane_2", 6)["tune_bonus"]))
		combat.hit(e, damage, "shard", def["impact_art"])
		if GameState.has("arcane_3"):
			_mark(e)
		return
	combat.sfx.play(def["sfx_impact"], -14.0)
	if b["big"]:
		var m := GameData.mech("rune_bolt", 6)
		combat.area(e.pos, float(m["tune_area"]), damage, "bolt", def["impact_art"], float(m["tune_scale"]))
	else:
		combat.hit(e, damage, "bolt", def["impact_art"])
	if GameState.has("arcane_1"):
		_mark(e)


func _split(pos: Vector2, vel: Vector2, damage: float, from: EnemyManager.Enemy) -> void:
	var m := GameData.mech("arcane_2", 1)
	var n := int(m["tune_shards"]) + GameState.weapon_add("shards")
	var shard_damage := damage * float(m["tune_damage_ratio"]) * GameState.weapon_pct("shard_damage")
	for k in n:
		var dir := vel.normalized().rotated(TAU * k / n + randf_range(-0.2, 0.2))
		_launch({
			"kind": "shard", "art": "fx_rune_shard", "pos": pos, "vel": dir * float(m["tune_speed"]),
			"target": null, "serial": 0, "age": 0.0, "life": float(m["tune_life"]),
			"pierce": GameState.weapon_add("shard_pierce"), "hit": [from], "radius": 5.0, "scale": 1.0,
			"damage": shard_damage, "big": false, "homing": false,
		})


# --- Rune marks ---------------------------------------------------------------------------------

func _mark_of(e: EnemyManager.Enemy) -> int:
	for i in _marks.size():
		if _marks[i]["e"] == e and int(_marks[i]["serial"]) == e.serial:
			return i
	return -1


func _mark(e: EnemyManager.Enemy) -> void:
	if e.dying or _mark_of(e) >= 0:
		return
	var s := _take_sprite("fx_rune_mark")
	s.position = e.pos
	s.scale = Vector2.ONE
	s.z_index = -5  # on the ground, under the walkers
	_marks.append({"e": e, "serial": e.serial, "left": float(GameData.mech("arcane_1", 1)["tune_delay"]), "sprite": s})


func _tick_marks(delta: float) -> void:
	var slow := 0.0
	if GameState.has("arcane_1", 3):
		slow = float(GameData.mech("arcane_1", 3)["tune_slow"])
	var i := _marks.size() - 1
	while i >= 0:
		if i >= _marks.size():
			i -= 1
			continue
		var m := _marks[i]
		var e: EnemyManager.Enemy = m["e"]
		if e.dying or e.serial != int(m["serial"]):
			_drop_mark(i)
		else:
			(m["sprite"] as AnimatedSprite2D).position = e.pos
			if slow > 0.0:
				e.apply_slow(slow, 0.1)
			m["left"] = float(m["left"]) - delta
			if float(m["left"]) <= 0.0:
				_burst(i, 1.0)
		i -= 1


func _burst(index: int, mult: float) -> void:
	var m := _marks[index]
	var e: EnemyManager.Enemy = m["e"]
	var at := e.pos
	_drop_mark(index)
	var base := GameData.mech("arcane_1", 1)
	var damage := _damage() * float(base["tune_damage_ratio"]) * GameState.weapon_pct("mark_damage") * mult
	var radius := float(base["tune_area"]) * GameState.weapon_pct("mark_area") * GameState.pct("area_pct")
	var killed := combat.area(at, radius, damage, "mark", def["impact_art"], radius / 16.0)
	if not killed.is_empty() and GameState.has("arcane_1", 6):
		var next := enemies.nearest(at, float(GameData.mech("arcane_1", 6)["tune_range"]), killed)
		if next != null:
			_mark(next)
	if GameState.has("arcane_3", 6):
		# Chain reaction: marks close by burst right away, a little weaker each step.
		var link := float(GameData.mech("arcane_3", 6)["tune_link_range"])
		var ratio := float(GameData.mech("arcane_3", 6)["tune_ratio"])
		for j in range(_marks.size() - 1, -1, -1):
			if j < _marks.size():
				var other: EnemyManager.Enemy = _marks[j]["e"]
				if other.pos.distance_to(at) <= link:
					_burst(j, mult * ratio + (1.0 - ratio))


func _drop_mark(index: int) -> void:
	_give_sprite("fx_rune_mark", _marks[index]["sprite"])
	_marks.remove_at(index)


func _tick_circle(delta: float) -> void:
	if not GameState.has("arcane_3", 3):
		return
	_circle_left -= delta
	if _circle_left > 0.0:
		return
	var m := GameData.mech("arcane_3", 3)
	_circle_left = float(m["tune_every"])
	var r := float(m["tune_radius"]) * GameState.pct("area_pct")
	combat.fx.play(def["impact_art"], player.position, r / 16.0)
	for e in enemies.in_range(player.position, r):
		_mark(e)


func _forget(e: EnemyManager.Enemy) -> void:
	for i in range(_marks.size() - 1, -1, -1):
		if _marks[i]["e"] == e:
			_drop_mark(i)


# --- Sprites ------------------------------------------------------------------------------------

func _take_sprite(art: String) -> AnimatedSprite2D:
	var list: Array = _free.get(art, [])
	var s: AnimatedSprite2D
	if list.is_empty():
		s = AnimatedSprite2D.new()
		s.sprite_frames = GameData.sprite_frames(art)
		add_child(s)
	else:
		s = list.pop_back()
	s.visible = true
	s.rotation = 0.0
	s.z_index = 0
	s.play("default")
	return s


func _give_sprite(art: String, s: AnimatedSprite2D) -> void:
	s.visible = false
	if not _free.has(art):
		_free[art] = []
	_free[art].append(s)


func _overcharge_every() -> float:
	return float(GameData.file("boons")["tune_jackpots"]["overcharge"]["every_seconds"])
