class_name HordeDirector
extends Node
## Spawns the level's horde from data/horde.json: phases by time, weighted enemy mix, fixed elites.

var enemies: EnemyManager
var player: Player
var def: Dictionary

var _wave_left := 0.0
var _next_elite := 0


func setup() -> void:
	def = GameData.horde()
	enemies.spawn_distance = float(def["tune_spawn_distance"])
	enemies.despawn_distance = float(def["tune_despawn_distance"])


func _process(delta: float) -> void:
	var t := GameState.time
	var elites: Array = def["elites"]
	while _next_elite < elites.size() and t >= float(elites[_next_elite]["at_second"]):
		_spawn_one(elites[_next_elite]["enemy"])
		_next_elite += 1
	var phase := _phase(t)
	_wave_left -= delta
	if _wave_left > 0.0:
		return
	var spawn := GameState.diff("tune_spawn")
	_wave_left = float(phase["spawn_every"]) / spawn
	var room := int(float(def["tune_max_alive"]) * GameState.diff("tune_max_alive")) - enemies.alive_count()
	var count := mini(ceili(int(phase["per_wave"]) * sqrt(spawn)), room)
	var n := 0
	while n < count:
		var id := _pick(phase["weights"])
		if id == String(GameData.district_def()["flock"]):
			n += _spawn_flock()
		else:
			_spawn_one(id)
			n += 1


func _phase(t: float) -> Dictionary:
	var current: Dictionary = def["phases"][0]
	for p: Dictionary in def["phases"]:
		if t >= float(p["from_second"]):
			current = p
	return current


func _pick(weights: Dictionary) -> String:
	var total := 0.0
	for id: String in weights:
		total += float(weights[id])
	var r := randf() * total
	for id: String in weights:
		r -= float(weights[id])
		if r <= 0.0:
			return id
	return weights.keys()[0]


func health_multiplier() -> float:
	return (1.0 + float(def["tune_health_growth_per_minute"]) * GameState.time / 60.0) * GameState.enemy_health_mult()


func _ring_point(angle: float) -> Vector2:
	return player.position + Vector2.from_angle(angle) * enemies.spawn_distance


func _spawn_one(id: String) -> void:
	enemies.spawn(id, _ring_point(randf() * TAU), health_multiplier())


func _spawn_flock() -> int:
	return spawn_flock_at(randf() * TAU)


## A crow flock coming from one direction (angle from the hero).
func spawn_flock_at(angle: float) -> int:
	var flock := String(GameData.district_def()["flock"])
	var size: Array = GameData.enemy(flock)["tune_flock_size"]
	var count := randi_range(int(size[0]), int(size[1]))
	var center := _ring_point(angle)
	for i in count:
		enemies.spawn(flock, center + Vector2(randf_range(-14, 14), randf_range(-10, 10)), health_multiplier())
	return count
