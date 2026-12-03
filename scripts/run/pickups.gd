class_name Pickups
extends Node2D
## Drops on the ground (rank XP gems, coins, materials, heals, boss coins), pooled.
## Inside the pickup radius they fly to the hero; Lodestone widens the radius.

signal collected(kind: String, value: float)

var player: Player
var sfx: SfxPlayer
var world_map: WorldMap  # drops that land on a roof or blocker are pushed to the nearest open ground
var def: Dictionary
var _items: Array[Dictionary] = []  # {kind, value, pos, sprite, pulled}
var _free: Dictionary = {}  # art key -> Array of AnimatedSprite2D


func _ready() -> void:
	def = GameData.pickups()
	z_index = -1  # under walkers, above the grass


func drop_for_enemy(enemy_def: Dictionary, at: Vector2) -> void:
	var xp := float(enemy_def["tune_rank_xp"])
	if xp > 0.0:
		spawn("xp", xp, at)
	var coins := float(enemy_def["tune_coins"])
	if coins >= 1.0 or randf() < coins:
		spawn("coin", maxf(coins, 1.0), at + _scatter())
	var mats := float(enemy_def.get("tune_materials", 0))
	for i in int(mats):
		spawn("material", 1.0, at + _scatter() * 2.0)
	if randf() < float(def["tune_heal_chance"]):
		spawn("heal", float(def["tune_heal_amount"]), at + _scatter())


func spawn(kind: String, value: float, at: Vector2) -> void:
	if _items.size() >= int(def["tune_max_active"]) and kind == "xp":
		# Too many on the ground: fold the value into the oldest gem instead of adding a node.
		for item in _items:
			if item["kind"] == "xp":
				item["value"] = float(item["value"]) + value
				return
	at = _reachable(at)
	var art := _art(kind, value)
	var s := _take(art)
	s.position = at
	_items.append({"kind": kind, "value": value, "pos": at, "sprite": s, "art": art, "pulled": false})


func collect_all() -> void:
	for item in _items:
		item["pulled"] = true


func _art(kind: String, value: float) -> String:
	if kind == "xp":
		var art := ""
		for gem: Dictionary in def["xp_gems"]:
			if value >= float(gem["min_value"]):
				art = gem["art"]
		return art
	return def[kind]["art"]


func _sound(kind: String) -> String:
	if kind == "xp":
		return def["xp_gems"][0]["sound"]
	return def[kind]["sound"]


## The nearest spot the hero can walk to, searched in rings of 8 px out to 320 px.
func _reachable(at: Vector2) -> Vector2:
	if world_map == null or not world_map.is_blocked(at):
		return at
	for r in range(8, 321, 8):
		var n := maxi(8, int(TAU * r / 8.0))
		for i in n:
			var p := at + Vector2.from_angle(TAU * i / n) * float(r)
			if not world_map.is_blocked(p):
				return p
	return at


func _scatter() -> Vector2:
	return Vector2(randf_range(-6, 6), randf_range(-4, 4))


func _take(art: String) -> AnimatedSprite2D:
	var list: Array = _free.get(art, [])
	var s: AnimatedSprite2D
	if list.is_empty():
		s = AnimatedSprite2D.new()
		s.sprite_frames = GameData.sprite_frames(art)
		add_child(s)
	else:
		s = list.pop_back()
	s.visible = true
	s.play("default")
	return s


func _process(delta: float) -> void:
	if player == null:
		return
	var radius := float(def["tune_pickup_radius"]) * GameState.pct("pickup_radius_pct")
	var grab := float(def["tune_collect_radius"])
	var speed := float(def["tune_pull_speed"])
	var target := player.position + Vector2(0, -8)
	var i := _items.size() - 1
	while i >= 0:
		var item := _items[i]
		var pos: Vector2 = item["pos"]
		var d := pos.distance_to(target)
		if not item["pulled"] and d <= radius:
			item["pulled"] = true
		if item["pulled"]:
			pos = pos.move_toward(target, speed * delta)
			item["pos"] = pos
			(item["sprite"] as AnimatedSprite2D).position = pos
		if d <= grab:
			_collect(item)
			_items.remove_at(i)
		i -= 1


func _collect(item: Dictionary) -> void:
	var kind: String = item["kind"]
	var value: float = item["value"]
	match kind:
		"xp":
			GameState.add_rank_xp(value)
		"coin":
			GameState.add_coins(value)
		"material":
			GameState.add_materials(value)
		"heal":
			player.heal(value)
		"boss_coin":
			GameState.boss_coins += int(value)
	if sfx:
		sfx.play(_sound(kind), -16.0)
	var s: AnimatedSprite2D = item["sprite"]
	s.visible = false
	var art: String = item["art"]
	if not _free.has(art):
		_free[art] = []
	_free[art].append(s)
	collected.emit(kind, value)
