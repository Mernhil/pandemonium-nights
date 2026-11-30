class_name TempBoonPicker
extends CanvasLayer
## TEMP stand-in for the boon slot (agreed with the user) until its art exists:
## pauses the run, spins three text reels, then offers the choices as buttons.

signal picked

const SPIN_TIME := 0.9

var sfx: SfxPlayer
var _panel: PanelContainer
var _reels: Label
var _list: VBoxContainer
var _roll: Dictionary
var _spin_left := 0.0


func _ready() -> void:
	layer = 20
	process_mode = Node.PROCESS_MODE_ALWAYS
	visible = false
	_panel = PanelContainer.new()
	_panel.position = Vector2(120, 70)
	_panel.size = Vector2(400, 200)
	add_child(_panel)
	var box := VBoxContainer.new()
	_panel.add_child(box)
	var title := Label.new()
	title.text = "Boon slot (TEMP)"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	box.add_child(title)
	_reels = Label.new()
	_reels.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	box.add_child(_reels)
	_list = VBoxContainer.new()
	box.add_child(_list)


func open() -> void:
	_roll = BoonSlot.roll()
	if (_roll["choices"] as Array).is_empty():
		picked.emit()
		return
	get_tree().paused = true
	visible = true
	_spin_left = SPIN_TIME
	for c in _list.get_children():
		c.queue_free()


func _process(delta: float) -> void:
	if not visible or _spin_left <= 0.0:
		return
	_spin_left -= delta
	if _spin_left > 0.0:
		var symbols: Array[String] = []
		for i in 3:
			symbols.append((GameData.boons().pick_random() as Dictionary)["symbol"])
		_reels.text = "[ %s ]" % " | ".join(symbols)
		return
	var shown: Array[String] = []
	for id: String in _roll["reels"]:
		shown.append(GameData.boon(id)["symbol"])
	_reels.text = "[ %s ]" % " | ".join(shown)
	for choice: Dictionary in _roll["choices"]:
		var b := Button.new()
		b.text = BoonSlot.describe(choice)
		b.pressed.connect(_choose.bind(choice))
		_list.add_child(b)
	(_list.get_child(0) as Button).grab_focus()
	if GameState.autopilot:
		if Shots.enabled() and GameState.boon_slots_opened == 1:
			await Shots.take(self, "boon_picker")
		_choose(_roll["choices"][0])


func _choose(choice: Dictionary) -> void:
	BoonSlot.apply(choice)
	if sfx:
		sfx.play("ui_select")
	visible = false
	get_tree().paused = false
	picked.emit()
