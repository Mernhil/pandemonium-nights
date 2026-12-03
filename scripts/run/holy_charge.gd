class_name HolyCharge
extends Node2D
## Crusader subclass (zone): every few seconds you charge through enemies in your move direction.
## L3 the charge leaves a trail of holy fire; L6 enemies you charge through take 25% more damage.
## Dawnbreaker L5: the charge ends in a huge slam (on_end is HammerSlam.charge_slam).

const PART := "crusader_charge"
const TRAIL_EVERY := 0.04  # seconds between dust puffs while charging

var combat: Combat
var ground_layer: Node2D
var _left := 2.0
var _dash: Dictionary = {}
var _trail := 0.0
var _fires: Array[Dictionary] = []
var _fire_tick := 0.0
var _drop_left := 0.0
var on_end: Callable  # called with the end point of each charge


func _m(level: int, key: String) -> float:
	return float(GameData.mech(PART, level)[key])


func _process(delta: float) -> void:
	var player := combat.player
	_left -= delta
	if _dash.is_empty() and _left <= 0.0 and player.velocity != Vector2.ZERO:
		_left = _m(1, "tune_every") * GameState.spct(PART, "cooldown") * GameState.pct("cooldown_pct")
		var dir := player.velocity.normalized()
		_dash = {"dir": dir, "left": _m(1, "tune_time"), "hit": []}
		player.ghost = true
		player.play_attack("attack", signf(dir.x) if absf(dir.x) > 0.1 else 0.0)
		combat.sfx.play("paladin_holy_cleave", -8.0)
	if not _dash.is_empty():
		var speed := _m(1, "tune_distance") * GameState.spct(PART, "distance") / _m(1, "tune_time")
		var step: Vector2 = (_dash["dir"] as Vector2) * speed * delta
		player.position = player.world_map.slide(player.position, step) if player.world_map else player.position + step
		_trail += delta
		if _trail >= TRAIL_EVERY:                                   # molten gold dust behind the charge
			_trail = 0.0
			combat.fx.play("fx_charge_trail", player.position + Vector2(0, -4))
		for e in combat.enemies.query_circle(player.position + Vector2(0, -8), _m(1, "tune_radius")):
			if not (_dash["hit"] as Array).has(e):
				(_dash["hit"] as Array).append(e)
				combat.hit(e, _m(1, "tune_damage") * GameState.spct(PART, "damage"), "charge")
				e.push = (_dash["dir"] as Vector2).orthogonal() * (60.0 if randf() < 0.5 else -60.0)
				if GameState.has(PART, 6):
					e.apply_vuln(_m(6, "tune_vuln"), _m(6, "tune_time"))
		if GameState.has(PART, 3):
			_drop_left -= delta
			if _drop_left <= 0.0:
				_drop_left = 0.05
				var s := combat.sprite("fx_holy_fire", player.position, ground_layer, 0)
				_fires.append({"pos": player.position, "left": _m(3, "tune_fire_life") * GameState.spct(PART, "duration"), "sprite": s})
		_dash["left"] = float(_dash["left"]) - delta
		if float(_dash["left"]) <= 0.0:
			_dash = {}
			player.ghost = false
			if on_end.is_valid():
				on_end.call(player.position)
	_tick_fires(delta)


func _tick_fires(delta: float) -> void:
	_fire_tick -= delta
	var tick := _fire_tick <= 0.0
	if tick:
		_fire_tick = 0.25
	for i in range(_fires.size() - 1, -1, -1):
		var f := _fires[i]
		f["left"] = float(f["left"]) - delta
		(f["sprite"] as AnimatedSprite2D).modulate.a = clampf(float(f["left"]), 0.0, 1.0)
		if float(f["left"]) <= 0.0:
			(f["sprite"] as Node).queue_free()
			_fires.remove_at(i)
		elif tick:
			for e in combat.enemies.query_circle(f["pos"], 12.0):
				combat.hit(e, _m(3, "tune_fire_dps") * 0.25, "charge", "", false, false)
