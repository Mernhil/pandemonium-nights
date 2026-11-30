class_name HellfirePool
extends Node2D
## The Demon Butler's starting weapon (form: area, damage over time). Burning puddles open under
## enemies (the first on the densest group) and hurt everything standing in them until they fade.
## Tree stats on the way: damage, cooldown, size (pool radius), duration, count (pools per cast).

var combat: Combat
var player: Player
var enemies: EnemyManager
var ground_layer: Node2D
var def: Dictionary
var pools: Array[Dictionary] = []  # {pos, left, life, sprite, scale}; the tree reads and changes these
var _cooldown_left := 0.5
var _tick_left := 0.0
var _overcharge_left := 0.0


func setup(weapon_id: String) -> void:
	def = GameData.weapon(weapon_id)
	_overcharge_left = _overcharge_every()


func radii(scale_k := 1.0) -> Vector2:
	return GameData.vec2(def["tune_radii"]) * GameState.weapon_pct("size") * GameState.pct("area_pct") * scale_k


func dps() -> float:
	return float(def["tune_damage_per_sec"]) * GameState.weapon_pct("damage")


func _process(delta: float) -> void:
	_cooldown_left -= delta
	if GameState.has_jackpot("overcharge"):
		_overcharge_left -= delta
	if _cooldown_left <= 0.0 and enemies.nearest(player.position, float(def["tune_range"])) != null:
		_cooldown_left = maxf(0.3, float(def["tune_cooldown"]) * GameState.pct("cooldown_pct") * GameState.weapon_pct("cooldown"))
		var count := int(def["tune_count"]) + int(GameState.mod("count")) + GameState.weapon_add("count")
		if GameState.has_jackpot("overcharge") and _overcharge_left <= 0.0:
			_overcharge_left = _overcharge_every()
			count *= 2
		cast(count)
	_tick_left -= delta
	var tick := _tick_left <= 0.0
	if tick:
		_tick_left = float(def["tune_tick"])
	for i in range(pools.size() - 1, -1, -1):
		var p := pools[i]
		p["left"] = float(p["left"]) - delta
		var s: AnimatedSprite2D = p["sprite"]
		s.modulate.a = clampf(float(p["left"]) * 2.0, 0.0, 1.0)
		if float(p["left"]) <= 0.0:
			pools.remove_at(i)
			s.queue_free()
			continue
		if tick:
			burn(p, dps() * float(def["tune_tick"]))


func cast(count: int) -> void:
	var range_px := float(def["tune_range"])
	var first := enemies.densest(player.position, range_px, 30.0)
	if first == Vector2.INF:
		return
	open_pool(first)
	var near := enemies.in_range(player.position, range_px)
	near.shuffle()
	for i in mini(count - 1, near.size()):
		open_pool(near[i].pos)
	player.play_attack()
	combat.sfx.play(def["sfx_fire"], -8.0)


## Opens a pool at a ground point. scale_k makes it bigger (infernos, spreads).
func open_pool(at: Vector2, scale_k := 1.0, life := -1.0) -> Dictionary:
	var s := combat.sprite(def["art"], at, ground_layer, 0)
	var r := radii(scale_k)
	s.scale = Vector2.ONE * (r.x / 22.0)
	if life < 0.0:
		life = float(def["tune_duration"]) * GameState.weapon_pct("duration")
	var p := {"pos": at, "left": life, "life": life, "sprite": s, "scale": scale_k}
	pools.append(p)
	return p


## Damage to everything standing in a pool. Returns the enemies it killed.
func burn(p: Dictionary, amount: float) -> Array[EnemyManager.Enemy]:
	var r := radii(float(p["scale"]))
	var killed: Array[EnemyManager.Enemy] = []
	for e in enemies.query_circle(p["pos"], r.x):
		var d := e.pos - (p["pos"] as Vector2)
		if (d.x * d.x) / (r.x * r.x) + (d.y * d.y) / (r.y * r.y) <= 1.0:
			if combat.hit(e, amount, "hellfire", "", true, false):
				killed.append(e)
	return killed


func _overcharge_every() -> float:
	return float(GameData.file("boons")["tune_jackpots"]["overcharge"]["every_seconds"])
