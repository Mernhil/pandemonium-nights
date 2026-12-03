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
	await _test_pause_menu()
	await _test_poker_tree()
	print("test_screens: %d errors" % errors)
	get_tree().quit(1 if errors else 0)


func _test_pause_menu() -> void:
	## A run: Esc pauses, Esc resumes; Esc during a boon pick does nothing; Settings opens on top of the
	## paused run and Esc closes it; Restart starts the same hero again; Quit goes to the hub.
	var hero := GameState.hero_id
	get_tree().change_scene_to_file("res://scenes/run.tscn")
	await _wait(0.6)
	_expect("Run")
	var run := get_tree().current_scene
	var pause := _pause_menu(run)
	_check(pause != null, "the run has a pause menu")
	if pause == null:
		return
	await _key("ui_cancel")
	_check(pause.visible and get_tree().paused, "Esc opens the pause menu and pauses")
	await _key("ui_cancel")
	_check(not pause.visible and not get_tree().paused, "Esc again resumes")
	# A boon pick holds the pause: Esc must not open the menu over it.
	var picker: BoonPicker = run.get("picker")
	picker.open()
	await _wait(0.1)
	if get_tree().paused:
		await _key("ui_cancel")
		_check(not pause.visible and picker.visible and get_tree().paused, "Esc during a boon pick does nothing")
		picker.visible = false
		get_tree().paused = false
	else:
		print("skip boon-pick check: no boon to offer")
	# Settings on top of the paused run.
	await _key("ui_cancel")
	_pause_button(pause, "Settings").pressed.emit()
	await _wait(0.1)
	_check(pause.get_child_count() > 1 and get_tree().paused and get_tree().current_scene == run,
		"Settings opens on top of the paused run")
	await _key("ui_cancel")
	await _wait(0.1)
	_check(pause.visible and get_tree().paused and pause.get("_settings") == null, "Esc closes Settings back to the menu")
	# Restart: a new run with the same hero.
	GameState.time = 30.0
	_pause_button(pause, "Restart run").pressed.emit()
	await _wait(0.6)
	var run2 := get_tree().current_scene
	_check(run2 != null and run2.name == "Run" and run2 != run and GameState.hero_id == hero
		and GameState.time < 5.0 and not get_tree().paused, "Restart starts the same hero again")
	# Quit to the hub.
	var pause2 := _pause_menu(run2)
	await _key("ui_cancel")
	_pause_button(pause2, "Quit to hub").pressed.emit()
	await _wait(0.6)
	_expect("Hub")
	_check(not get_tree().paused, "Quit leaves the game unpaused")


func _pause_menu(run: Node) -> PauseMenu:
	for c in run.get_children():
		if c is PauseMenu:
			return c
	return null


func _pause_button(pause: Node, text: String) -> Button:
	for b in pause.find_children("*", "Button", true, false):
		if (b as Button).text == text:
			return b
	push_error("no pause button " + text)
	return Button.new()


func _check(ok: bool, what: String) -> void:
	if ok:
		print("ok   ", what)
	else:
		errors += 1
		push_error("FAIL " + what)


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


## The Poker Demon's tree (root + 4 lines + subclass rows) is taller than the screen: the view follows focus.
func _test_poker_tree() -> void:
	var keep := GameState.hero_id
	GameState.hero_id = "poker_demon"
	get_tree().change_scene_to_file("res://scenes/tree.tscn")
	await _wait(0.3)
	_expect("Tree")
	var screen := get_tree().current_scene
	var map: Control = screen.get("_map")
	_check((screen.get("_nodes") as Dictionary).size() == 29, "Poker tree shows all 29 parts")
	var top := map.position.y
	if Shots.enabled():  # needs a real window: run with --shots on a hidden desktop (headless never draws)
		await Shots.take(screen, "screen_tree_poker")
	for i in 8:
		await _key("ui_down")
	await _wait(0.1)
	_check(map.position.y < top, "the view scrolls down with the focus (%s -> %s)" % [top, map.position.y])
	if Shots.enabled():
		await Shots.take(screen, "screen_tree_poker_scrolled")
	((screen.get("_nodes") as Dictionary)["card_throw"] as Button).grab_focus()
	await _wait(0.1)
	_check(is_equal_approx(map.position.y, top), "and back up to the root")
	await _key("ui_cancel")
	await _wait(0.2)
	_expect("Hub")
	GameState.hero_id = keep
