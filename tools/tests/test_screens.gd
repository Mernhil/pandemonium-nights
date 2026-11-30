extends Node
## Walks the hub with simulated keys like a player and presses every button on its screens:
##   godot --headless --path . res://tools/tests/test_screens.tscn -- --test
## Prints "test_screens: N errors"; script errors also show in the output.

var errors := 0


func _ready() -> void:
	SaveData.coins = 5000
	SaveData.materials = 50
	SaveData.hero("mage")["skill_points"] = 30
	# Stay alive across scene changes: hang off the root instead of being the current scene.
	_start.call_deferred()


func _start() -> void:
	reparent(get_tree().root)
	get_tree().current_scene = null
	get_tree().change_scene_to_file("res://scenes/hub.tscn")
	await _wait(0.3)
	await _open_from_hub(2, "Upgrades")  # play, tree, buffs
	await _press_all()
	await _key("ui_cancel")
	_expect("Hub")
	await _open_from_hub(1, "Tree")  # the hub opens on Play again; one down is the tree
	await _press_all()
	await _key("ui_cancel")
	await _key("ui_cancel")
	_expect("Hub")
	print("test_screens: %d errors" % errors)
	get_tree().quit(1 if errors else 0)


func _open_from_hub(steps: int, want: String) -> void:
	for i in absi(steps):
		await _key("ui_down" if steps > 0 else "ui_up")
		await _wait(0.35)
	await _key("ui_accept")
	await _wait(0.2)
	_expect(want)


func _expect(scene_name: String) -> void:
	var cur := get_tree().current_scene
	var got := String(cur.name) if cur else "none"
	if got != scene_name:
		errors += 1
		push_error("expected scene %s, got %s" % [scene_name, got])
	else:
		print("ok   on ", got)


func _key(action: String) -> void:
	var ev := InputEventAction.new()
	ev.action = action
	ev.pressed = true
	Input.parse_input_event(ev)
	await _wait(0.05)
	var up := InputEventAction.new()
	up.action = action
	up.pressed = false
	Input.parse_input_event(up)
	await _wait(0.05)


func _press_all() -> void:
	var screen := get_tree().current_scene
	var pressed := 0
	for round in 3:
		for b in screen.find_children("*", "Button", true, false):
			if not is_instance_valid(b):
				continue
			var btn := b as Button
			if not btn.disabled and btn.is_visible_in_tree():
				btn.grab_focus()
				btn.pressed.emit()
				pressed += 1
				await get_tree().process_frame
	print("ok   pressed %d buttons on %s" % [pressed, screen.name])


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
