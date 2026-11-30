extends Node
## Screenshot of one scene: godot --path . res://tools/tests/shot_scene.tscn -- --shots --scene=res://scenes/x.tscn [--dev]


func _ready() -> void:
	var path := "res://scenes/hub.tscn"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--scene="):
			path = a.trim_prefix("--scene=")
	add_child((load(path) as PackedScene).instantiate())
	for i in 5:
		await get_tree().process_frame
	await Shots.take(self, "scene_" + path.get_file().get_basename())
	get_tree().quit()
