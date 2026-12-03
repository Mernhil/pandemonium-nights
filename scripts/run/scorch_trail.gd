class_name ScorchTrail
extends Node
## Fire subclass (zone): the hero leaves scorched ground that burns enemies standing on it.
##   L3 enemies on it take more fire damage (Combat asks is_scorched); L6 it explodes when it fades.

const PART := "fire_zone"
const MAX_PATCHES := 40
const TICK := 0.25

var combat: Combat
var ground_layer: Node2D
var _patches: Array[Dictionary] = []  # {pos, left, sprite}
var _drop_left := 0.0
var _tick_left := 0.0
var _last_drop := Vector2.INF


func _m(level: int, key: String) -> Variant:
	return GameData.mech(PART, level)[key]


func _radii() -> Vector2:
	return GameData.vec2(_m(1, "tune_radii")) * GameState.spct(PART, "size") * GameState.pct("area_pct")


func is_scorched(pos: Vector2) -> bool:
	if not GameState.has(PART, 3):
		return false
	var r := _radii()
	for p in _patches:
		var d := pos - (p["pos"] as Vector2)
		if (d.x * d.x) / (r.x * r.x) + (d.y * d.y) / (r.y * r.y) <= 1.0:
			return true
	return false


func vulnerable() -> float:
	return float(_m(3, "tune_vulnerable"))


func _process(delta: float) -> void:
	var player := combat.player
	_drop_left -= delta
	if _drop_left <= 0.0 and player.velocity != Vector2.ZERO and player.position.distance_to(_last_drop) > 6.0:
		_drop_left = float(_m(1, "tune_every"))
		_drop(player.position)
	for i in range(_patches.size() - 1, -1, -1):
		var p := _patches[i]
		p["left"] = float(p["left"]) - delta
		var s: AnimatedSprite2D = p["sprite"]
		s.modulate.a = clampf(float(p["left"]) * 2.0, 0.0, 1.0)
		if float(p["left"]) <= 0.0:
			_patches.remove_at(i)
			s.queue_free()
			if GameState.has(PART, 6):
				var r := float(_m(6, "tune_area")) * GameState.spct(PART, "size")
				combat.area(p["pos"], r, float(_m(6, "tune_damage")) * GameState.spct(PART, "damage"), "scorch", "fx_mage_fire_explosion", combat.fx.fit("fx_mage_fire_explosion", r), true)
	_tick_left -= delta
	if _tick_left <= 0.0:
		_tick_left = TICK
		_burn()


func _drop(at: Vector2) -> void:
	_last_drop = at
	add_patch(at, "fx_scorch")


## A burning patch (the trail, or the Living Sun's solar flares).
func add_patch(at: Vector2, art: String) -> void:
	if _patches.size() >= MAX_PATCHES:
		var old: Dictionary = _patches.pop_front()
		(old["sprite"] as Node).queue_free()
	var k := GameState.spct(PART, "size") * GameState.pct("area_pct")
	var s := combat.sprite(GameData.sized(art, k), at, ground_layer, 0)  # drawn at that size
	var life := float(_m(1, "tune_duration")) * GameState.spct(PART, "duration")
	_patches.append({"pos": at, "left": life, "sprite": s})


func _burn() -> void:
	if _patches.is_empty():
		return
	var r := _radii()
	var damage := float(_m(1, "tune_damage_per_sec")) * GameState.spct(PART, "damage") * TICK
	var burned := {}
	for p in _patches:
		for e in combat.enemies.query_circle(p["pos"], r.x):
			if burned.has(e):
				continue
			var d := e.pos - (p["pos"] as Vector2)
			if (d.x * d.x) / (r.x * r.x) + (d.y * d.y) / (r.y * r.y) <= 1.0:
				burned[e] = true
				combat.hit(e, damage, "scorch", "", false, false)
