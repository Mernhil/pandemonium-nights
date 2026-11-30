extends SceneTree
## Headless sanity check:  godot --headless --path . -s tools/validate.gd
## Loads every SpriteFrames listed in art/index.json, checks frame sizes and the
## pixel-art project settings, then instantiates the main scene. Exit code 1 on failure.

func _init() -> void:
	var errors := 0
	var index: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://art/index.json"))
	var frames_checked := 0
	for key in index:
		var sf := load(index[key]["tres"]) as SpriteFrames
		if sf == null:
			push_error("cannot load %s" % key)
			errors += 1
			continue
		for anim in index[key]["animations"]:
			if not sf.has_animation(anim):
				push_error("%s missing animation %s" % [key, anim])
				errors += 1
				continue
			for i in sf.get_frame_count(anim):
				if sf.get_frame_texture(anim, i) == null:
					push_error("%s/%s frame %d has no texture" % [key, anim, i])
					errors += 1
				frames_checked += 1
	for hero in ["paladin", "mage", "demon_butler", "mage_fire"]:
		var tex := (load("res://art/%s/%s.tres" % [hero, hero]) as SpriteFrames).get_frame_texture("idle", 0)
		if tex.get_size() != Vector2(48, 44):
			push_error("%s frame size %s, expected 48x44" % [hero, tex.get_size()])
			errors += 1
	var settings := {
		"rendering/textures/canvas_textures/default_texture_filter": 0,
		"display/window/stretch/mode": "viewport",
		"display/window/stretch/scale_mode": "integer",
		"rendering/2d/snap/snap_2d_transforms_to_pixel": true,
	}
	for s in settings:
		if ProjectSettings.get_setting(s) != settings[s]:
			push_error("setting %s = %s, expected %s" % [s, ProjectSettings.get_setting(s), settings[s]])
			errors += 1
	var main := (load("res://scenes/main.tscn") as PackedScene).instantiate()
	if main == null:
		push_error("main scene failed to instantiate")
		errors += 1
	else:
		main.free()
	print("validate: %d SpriteFrames, %d frames checked, %d errors" % [index.size(), frames_checked, errors])
	quit(1 if errors else 0)
