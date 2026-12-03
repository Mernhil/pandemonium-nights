class_name HellfirePool
extends Node2D
## The Demon Butler's starting weapon (form: area, damage over time). Burning puddles open under
## enemies and hurt everything standing in them until they fade. With auto_cast off it only hosts
## pools that other things open (imps, bottles, the valet's blink).
##   Hellfire Pool  L3 every pool opens on a dense group; L6 pools burst when they end
##   Hellfire I     an enemy that dies in a pool spreads it; L3 spread pools full size; L6 chains jump twice
##   Hellfire II    pools leave smoke that slows; L3 smoke weakens; L6 smoke drifts toward enemies
##   Hellfire III   pools that touch merge into an inferno; L3 infernos pull; L6 a burnt-out inferno erupts

var combat: Combat
var player: Player
var enemies: EnemyManager
var ground_layer: Node2D
var def: Dictionary
var auto_cast := true
var pools: Array[Dictionary] = []  # {pos, left, life, sprite, scale, mult, jumps, inferno}
var _cooldown_left := 0.5
var _tick_left := 0.0
var _merge_left := 0.5
var _overcharge_left := 0.0
var _smokes: Array[Dictionary] = []  # {pos, left, sprite}


func setup(weapon_id: String) -> void:
	def = GameData.weapon(weapon_id)
	_overcharge_left = _overcharge_every()


func _m(part: String, level: int, key: String) -> float:
	return float(GameData.mech(part, level)[key])


func radii(scale_k := 1.0) -> Vector2:
	return GameData.vec2(def["tune_radii"]) * GameState.weapon_pct("size") * GameState.pct("area_pct") * scale_k


func dps() -> float:
	return float(def["tune_damage_per_sec"]) * GameState.weapon_pct("damage")


func _process(delta: float) -> void:
	_cooldown_left -= delta
	if GameState.has_jackpot("overcharge"):
		_overcharge_left -= delta
	if auto_cast and _cooldown_left <= 0.0 and enemies.nearest(player.position, float(def["tune_range"])) != null:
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
		if p["inferno"] and GameState.has("hellfire_3", 3):
			for e in enemies.query_circle(p["pos"], radii(float(p["scale"])).x * 1.5):
				e.push = ((p["pos"] as Vector2) - e.pos).normalized() * _m("hellfire_3", 3, "tune_pull")
		if float(p["left"]) <= 0.0:
			pools.remove_at(i)
			s.queue_free()
			_on_pool_end(p)
			continue
		if tick:
			var killed := burn(p, dps() * float(def["tune_tick"]) * float(p["mult"]))
			if GameState.has("hellfire_1") and int(p["jumps"]) > 0:
				for e in killed:
					_spread(p, e)
	if GameState.has("hellfire_3"):
		_merge_left -= delta
		if _merge_left <= 0.0:
			_merge_left = 0.4
			_merge()
	_tick_smoke(delta)


func cast(count: int) -> void:
	var range_px := float(def["tune_range"])
	var spots: Array[Vector2] = []
	var boss := enemies.boss_in_range(player.position, range_px)  # the boss first: summons cannot shield him
	var first := boss.pos if boss != null else enemies.densest(player.position, range_px, 30.0)
	if first == Vector2.INF:
		return
	spots.append(first)
	var near := enemies.in_range(player.position, range_px)
	near.shuffle()
	if GameState.has("hellfire_pool", 3):
		near = near.slice(0, 16)
		# Every pool goes to a dense spot: rank a few candidates by how many enemies are close.
		near.sort_custom(func(a: EnemyManager.Enemy, b: EnemyManager.Enemy) -> bool:
			return enemies.query_circle(a.center(), 28.0).size() > enemies.query_circle(b.center(), 28.0).size())
	for e in near:
		if spots.size() >= count:
			break
		var far := true
		for sp in spots:
			if sp.distance_to(e.pos) < 30.0:
				far = false
		if far:
			spots.append(e.pos)
	for sp in spots:
		open_pool(sp)
	player.play_attack()
	combat.sfx.play(def["sfx_fire"], -8.0)


## Opens a pool at a ground point. scale_k makes it bigger (infernos), jumps = how often it may spread.
func open_pool(at: Vector2, scale_k := 1.0, life := -1.0, mult := 1.0, jumps := -1, inferno := false) -> Dictionary:
	combat.fx.play("fx_hellfire_open", at + Vector2(0, -6), scale_k)
	var r := radii(scale_k)
	var s := combat.sprite(GameData.sized(def["art"], r.x / 22.0), at, ground_layer, 0)  # drawn at that size
	if inferno:
		s.modulate = Color(1.4, 1.1, 0.8)
	if life < 0.0:
		life = float(def["tune_duration"]) * GameState.weapon_pct("duration")
	if jumps < 0:
		jumps = int(_m("hellfire_1", 6, "tune_jumps")) if GameState.has("hellfire_1", 6) else 1
	var p := {"pos": at, "left": life, "life": life, "sprite": s, "scale": scale_k, "mult": mult, "jumps": jumps, "inferno": inferno}
	pools.append(p)
	if GameState.has("hellfire_2"):
		_smoke_at(at)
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


func _spread(p: Dictionary, dead: EnemyManager.Enemy) -> void:
	var next := enemies.nearest(dead.pos, _m("hellfire_1", 1, "tune_range") * GameState.weapon_pct("spread_range"), [dead])
	if next == null:
		return
	p["jumps"] = int(p["jumps"]) - 1
	var k := _m("hellfire_1", 3, "tune_scale") if GameState.has("hellfire_1", 3) else _m("hellfire_1", 1, "tune_scale")
	var life := float(def["tune_duration"]) * GameState.weapon_pct("duration") * _m("hellfire_1", 1, "tune_life")
	open_pool(next.pos, k, life, 1.0, int(p["jumps"]))


func _on_pool_end(p: Dictionary) -> void:
	var r := radii(float(p["scale"])).x
	if GameState.has("hellfire_pool", 6):
		combat.area(p["pos"], r * _m("hellfire_pool", 6, "tune_radius_mult"), _m("hellfire_pool", 6, "tune_damage") * GameState.weapon_pct("damage"),
			"hellfire", "fx_hellfire_explosion", combat.fx.fit("fx_hellfire_explosion", r * _m("hellfire_pool", 6, "tune_radius_mult")), true)
	if p["inferno"] and GameState.has("hellfire_3", 6):
		combat.area(p["pos"], r * 1.3, _m("hellfire_3", 6, "tune_damage") * GameState.weapon_pct("inferno_damage") * GameState.weapon_pct("damage"),
			"hellfire", "fx_hellfire_explosion", combat.fx.fit("fx_hellfire_explosion", r * 1.3), true)


func _merge() -> void:
	for i in pools.size():
		for j in range(i + 1, pools.size()):
			var a := pools[i]
			var b := pools[j]
			if a["inferno"] or b["inferno"]:
				continue
			var reach := (radii(float(a["scale"])).x + radii(float(b["scale"])).x) * 0.6
			if (a["pos"] as Vector2).distance_to(b["pos"]) < reach:
				var mid: Vector2 = ((a["pos"] as Vector2) + (b["pos"] as Vector2)) / 2.0
				a["left"] = 0.0
				b["left"] = 0.0
				open_pool(mid, _m("hellfire_3", 1, "tune_scale"), float(def["tune_duration"]) * GameState.weapon_pct("duration"),
					_m("hellfire_3", 1, "tune_damage_mult") * GameState.weapon_pct("inferno_damage"), 0, true)
				return


func _smoke_at(at: Vector2) -> void:
	var r := _m("hellfire_2", 1, "tune_radius") * GameState.weapon_pct("smoke_size")
	var s := combat.sprite(GameData.sized("fx_smoke", r / 24.0), at, ground_layer, 1)  # drawn at that size
	s.modulate.a = 0.85
	_smokes.append({"pos": at, "left": _m("hellfire_2", 1, "tune_life"), "sprite": s, "r": r})


func _tick_smoke(delta: float) -> void:
	for i in range(_smokes.size() - 1, -1, -1):
		var sm := _smokes[i]
		sm["left"] = float(sm["left"]) - delta
		var s: AnimatedSprite2D = sm["sprite"]
		s.modulate.a = clampf(float(sm["left"]), 0.0, 0.85)
		if float(sm["left"]) <= 0.0:
			s.queue_free()
			_smokes.remove_at(i)
			continue
		if GameState.has("hellfire_2", 6):
			var t := enemies.nearest(sm["pos"], 120.0)
			if t:
				sm["pos"] = (sm["pos"] as Vector2).move_toward(t.pos, _m("hellfire_2", 6, "tune_speed") * delta)
				s.position = sm["pos"]
		var slow := _m("hellfire_2", 1, "tune_slow") * GameState.weapon_pct("smoke_slow")
		for e in enemies.query_circle(sm["pos"], float(sm["r"])):
			e.apply_slow(slow, 0.3)
			if GameState.has("hellfire_2", 3):
				e.apply_weak(_m("hellfire_2", 3, "tune_weaken"), 0.3)


func _overcharge_every() -> float:
	return float(GameData.file("boons")["tune_jackpots"]["overcharge"]["every_seconds"])
