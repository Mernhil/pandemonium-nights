extends Node2D
## Screenshot of a whole generated map and a close-up of each zone kind:
##   godot --path . res://tools/tests/map_overview.tscn -- --shots [--seed=N] [--city]


func _ready() -> void:
	var seed_value := 7
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--seed="):
			seed_value = int(a.trim_prefix("--seed="))
	var world := Node2D.new()
	world.y_sort_enabled = true
	var city := OS.get_cmdline_user_args().has("--city")  # Ember Street with its night tint and cloud border
	if city:
		GameData.district = "ember_street"
	var map: WorldMap = CityMap.new() if city else WorldMap.new()
	add_child(map)
	add_child(world)
	map.props_parent = world
	map.generate(seed_value)
	var cam := Camera2D.new()
	add_child(cam)
	if city:
		var n: Array = GameData.file("world")["tune_night"]
		var night := CanvasModulate.new()
		night.color = Color(n[0], n[1], n[2])
		add_child(night)
		cam.limit_left = int(map.bounds.position.x)
		cam.limit_top = int(map.bounds.position.y)
		cam.limit_right = int(map.bounds.end.x)
		cam.limit_bottom = int(map.bounds.end.y)
		for spot: Array in [["edge_corner", map.bounds.position], ["edge_top", Vector2(0, map.bounds.position.y)],
				["edge_right", Vector2(map.bounds.end.x, 0)], ["edge_bottom", Vector2(0, map.bounds.end.y)]]:
			cam.position = spot[1]
			for i in 4:
				await get_tree().process_frame
			await Shots.take(self, "city_" + String(spot[0]))
	cam.zoom = Vector2.ONE * (360.0 / map.bounds.size.y)
	cam.position = map.bounds.get_center()
	for i in 4:
		await get_tree().process_frame
	await Shots.take(self, "map_overview")
	cam.zoom = Vector2.ONE
	var seen := {}
	for z in map.zones:
		if seen.has(z["kind"]):
			continue
		seen[z["kind"]] = true
		cam.position = z["center"]
		for i in 3:
			await get_tree().process_frame
		await Shots.take(self, "zone_" + String(z["kind"]))
	cam.position = Vector2.ZERO
	for i in 3:
		await get_tree().process_frame
	await Shots.take(self, "zone_start")
	get_tree().quit()
