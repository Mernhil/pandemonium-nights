class_name PauseMenu
extends CanvasLayer
## Esc during a run: the run pauses and this menu opens. Resume, Settings (volumes, fullscreen, on top
## of the paused run), Restart, Quit to the hub. Quitting or restarting ends the run like a death
## (you keep what a death keeps). Shows the run so far and the controls.

signal quit_requested(restart: bool)

var run: Node  # Run
var _root: Control
var _buttons: Array[Button] = []
var _info: Label
var _settings: Control


func _ready() -> void:
	layer = 30
	process_mode = Node.PROCESS_MODE_ALWAYS
	_root = Control.new()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_root)
	var dim := ColorRect.new()
	dim.color = Color(0.04, 0.02, 0.07, 0.72)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.add_child(dim)
	_root.add_child(UiKit.panel(Rect2(200, 60, 240, 232)))
	_root.add_child(UiKit.label("PAUSED", Rect2(200, 72, 240, 10), Color(1, 0.45, 0.75), HORIZONTAL_ALIGNMENT_CENTER))
	var y := 92.0
	for item in [["Resume", _resume], ["Settings", _open_settings], ["Restart run", _quit.bind(true)], ["Quit to hub", _quit.bind(false)]]:
		var b := UiKit.button(item[0], Rect2(240, y, 160, 18))
		b.pressed.connect(item[1])
		_root.add_child(b)
		_buttons.append(b)
		y += 22.0
	_info = UiKit.label("", Rect2(216, y + 6, 208, 80), Color(1, 1, 1, 0.75))
	_root.add_child(_info)
	_root.add_child(UiKit.label("Move WASD / stick   Dash Space, Shift / shoulder   Esc resume", Rect2(0, 300, 640, 10),
		Color(1, 1, 1, 0.5), HORIZONTAL_ALIGNMENT_CENTER))
	for i in _buttons.size():
		_buttons[i].focus_neighbor_top = _buttons[(i - 1 + _buttons.size()) % _buttons.size()].get_path()
		_buttons[i].focus_neighbor_bottom = _buttons[(i + 1) % _buttons.size()].get_path()
	visible = false


func open() -> void:
	if visible or get_tree().paused:
		return  # a boon pick (or something else) already holds the pause
	get_tree().paused = true
	visible = true
	var t := int(GameState.time)
	var boons := ""
	for id: String in GameState.boon_stacks:
		boons += "%s %d  " % [GameData.boon(id).get("name", id), GameState.boon_stacks[id]]
	_info.text = "%s  -  %s  (%s)\nTime %02d:%02d   Kills %d   Coins %d\n%s" % [
		GameData.hero(GameState.hero_id)["name"], GameData.district_def()["name"],
		GameData.file("difficulty")["tiers"][GameState.difficulty]["name"], t / 60, t % 60, GameState.kills,
		int(GameState.coins), boons if boons != "" else "No boons yet"]
	_buttons[0].grab_focus()


func _resume() -> void:
	if _settings != null:
		return
	visible = false
	get_tree().paused = false


func _open_settings() -> void:
	_settings = (load("res://scenes/settings.tscn") as PackedScene).instantiate()
	_settings.set("overlay", true)
	_settings.process_mode = Node.PROCESS_MODE_ALWAYS
	_settings.tree_exited.connect(func() -> void:
		_settings = null
		_root.visible = true
		_buttons[1].grab_focus())
	_root.visible = false
	add_child(_settings)


func _quit(restart: bool) -> void:
	visible = false
	get_tree().paused = false
	quit_requested.emit(restart)


func _unhandled_input(event: InputEvent) -> void:
	if not event.is_action_pressed("ui_cancel") or _settings != null:
		return
	get_viewport().set_input_as_handled()
	if visible:
		_resume()
	else:
		open()
