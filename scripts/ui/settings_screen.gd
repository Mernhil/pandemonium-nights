extends Control
## Settings: volume per kind of sound (0-100%, steps of 10) and fullscreen. Saved to
## user://settings.json (shared by the normal and the dev version). Up/Down choose, Left/Right change,
## Enter on a volume row plays a sample, Esc back.

const HUB_SCENE := "res://scenes/hub.tscn"
const ROWS := [
	{"key": "master", "name": "Master volume", "sample": "slot_win"},
	{"key": "frequent", "name": "Shots, hits and pickups", "sample": "mage_rune_bolt"},
	{"key": "combat", "name": "Explosions, summons, flasks", "sample": "mage_fire_explosion"},
	{"key": "boss", "name": "Boss attacks", "sample": "boss_sweep"},
	{"key": "moments", "name": "Slots, rank up, lever", "sample": "slot_jackpot"},
	{"key": "ui", "name": "Menus", "sample": "ui_confirm"},
	{"key": "fullscreen", "name": "Fullscreen"},
]

var _buttons: Array[Button] = []
var _sfx: SfxPlayer
var overlay := false  # opened from the pause menu: Esc closes it instead of going to the hub


func _ready() -> void:
	Controls.ensure()
	set_anchors_preset(Control.PRESET_FULL_RECT)
	_sfx = SfxPlayer.new()
	add_child(_sfx)
	UiKit.background(self)
	add_child(UiKit.label("SETTINGS", Rect2(16, 12, 300, 10), Color(1, 0.85, 0.5)))
	add_child(UiKit.label("Left/Right change   Enter plays a sample   Esc back (saves)", Rect2(16, 24, 600, 10), Color(1, 1, 1, 0.6)))
	var y := 48.0
	for i in ROWS.size():
		var b := UiKit.button("", Rect2(16, y, 420, 18))
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.gui_input.connect(_row_input.bind(i))
		b.pressed.connect(_press.bind(i))
		add_child(b)
		_buttons.append(b)
		y += 22.0
	_refresh()
	_buttons[0].grab_focus.call_deferred()


func _text(i: int) -> String:
	var row: Dictionary = ROWS[i]
	var v: Variant = SaveData.settings.get(row["key"])
	if row["key"] == "fullscreen":
		return "%s:  < %s >" % [row["name"], "on" if bool(v) else "off"]
	var pct := roundi(float(v) * 100.0)
	var bar := "#".repeat(pct / 10) + "-".repeat(10 - pct / 10)
	return "%s:  < %3d%% >   %s" % [row["name"], pct, bar]


func _refresh() -> void:
	for i in ROWS.size():
		_buttons[i].text = _text(i)


func _row_input(event: InputEvent, i: int) -> void:
	var d := 0
	if event.is_action_pressed("ui_left") or event.is_action_pressed("move_left"):
		d = -1
	elif event.is_action_pressed("ui_right") or event.is_action_pressed("move_right"):
		d = 1
	if d == 0:
		return
	get_viewport().set_input_as_handled()
	_change(i, d)


func _change(i: int, d: int) -> void:
	var key: String = ROWS[i]["key"]
	if key == "fullscreen":
		SaveData.settings[key] = not bool(SaveData.settings[key])
	else:
		SaveData.settings[key] = clampf(snappedf(float(SaveData.settings[key]) + 0.1 * d, 0.1), 0.0, 1.0)
	SaveData.save_settings()
	_refresh()


func _press(i: int) -> void:
	var row: Dictionary = ROWS[i]
	if row.has("sample"):
		_sfx.play(row["sample"])
	else:
		_change(i, 1)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		SaveData.save_settings()
		if overlay:
			queue_free()
		else:
			get_tree().change_scene_to_file(HUB_SCENE)
