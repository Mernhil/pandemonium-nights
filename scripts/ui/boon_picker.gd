class_name BoonPicker
extends CanvasLayer
## The boon slot's screen: pauses the run, spins three reels of boon icons, then deals the choices
## as cards (art/hud/hud_card_*). Arrows / stick / mouse to choose, Enter / A / click to take.

signal picked(jackpot: bool)

const REEL_STOPS: Array[float] = [0.6, 0.9, 1.2]
const TICK := 0.06
const CARD := Vector2(72, 96)
const CARD_GAP := 16
const CARDS_Y := 132

var sfx: SfxPlayer
var _root: Control
var _reel_icons: Array[TextureRect] = []
var _cards_box: Control
var _hint: Label
var _roll: Dictionary
var _spin_time := -1.0
var _tick_left := 0.0
var _stopped := 0
var _icons: Dictionary = {}
var _cards: Array[Button] = []
var _busy := false


func _ready() -> void:
	layer = 20
	process_mode = Node.PROCESS_MODE_ALWAYS
	visible = false
	_root = Control.new()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_root)
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.55)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.add_child(dim)

	var panel := _panel(Rect2(254, 62, 132, 52))
	for i in 3:
		var well := _panel(Rect2(6 + i * 42, 10, 36, 36))
		panel.add_child(well)
		var icon := TextureRect.new()
		icon.position = Vector2(2, 2)
		icon.size = Vector2(32, 32)
		icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		icon.stretch_mode = TextureRect.STRETCH_SCALE
		well.add_child(icon)
		_reel_icons.append(icon)
	_root.add_child(panel)

	_cards_box = Control.new()
	_root.add_child(_cards_box)

	_hint = Label.new()
	_hint.position = Vector2(0, 244)
	_hint.size = Vector2(640, 12)
	_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_hint.add_theme_font_size_override("font_size", 8)
	_hint.text = "< > choose    Enter take"
	_root.add_child(_hint)


func _panel(rect: Rect2) -> NinePatchRect:
	var p := NinePatchRect.new()
	p.texture = load("res://art/hud/hud_panel.png")
	p.patch_margin_left = 6
	p.patch_margin_top = 6
	p.patch_margin_right = 6
	p.patch_margin_bottom = 6
	p.position = rect.position
	p.size = rect.size
	return p


func _icon(path: String) -> Texture2D:
	if not _icons.has(path):
		_icons[path] = load(path)
	return _icons[path]


func open() -> void:
	_roll = BoonSlot.roll()
	if (_roll["choices"] as Array).is_empty():
		picked.emit(false)
		return
	get_tree().paused = true
	visible = true
	_busy = true
	_hint.visible = false
	for c in _cards:
		c.queue_free()
	_cards.clear()
	_spin_time = 0.0
	_stopped = 0
	_tick_left = 0.0


func _process(delta: float) -> void:
	if _spin_time < 0.0:
		return
	_spin_time += delta
	_tick_left -= delta
	var reels: Array = _roll["reels"]
	while _stopped < 3 and _spin_time >= REEL_STOPS[_stopped]:
		_reel_icons[_stopped].texture = _icon(BoonSlot.reel_icon(reels[mini(_stopped, reels.size() - 1)]))
		_stopped += 1
		if sfx:
			sfx.play("reel_tick", -8.0)
	if _tick_left <= 0.0:
		_tick_left = TICK
		for i in range(_stopped, 3):
			var b: Dictionary = GameData.boons().pick_random()
			_reel_icons[i].texture = _icon(BoonSlot.reel_icon(b["id"]))
	if _stopped >= 3:
		_spin_time = -1.0
		_deal()


func _deal() -> void:
	var choices: Array = _roll["choices"]
	var jackpot := false
	var matched := false
	for c: Dictionary in choices:
		jackpot = jackpot or c["kind"] == "jackpot"
		matched = matched or (c["kind"] == "boon" and float(c["multiplier"]) > 1.0)
	if sfx:
		sfx.play("slot_jackpot" if jackpot else ("slot_win" if matched else "ui_select"), -4.0)
	var total := choices.size() * CARD.x + (choices.size() - 1) * CARD_GAP
	var x := floorf((640.0 - total) / 2.0)
	for c: Dictionary in choices:
		var card := _make_card(c)
		card.position = Vector2(x, CARDS_Y)
		_cards_box.add_child(card)
		_cards.append(card)
		x += CARD.x + CARD_GAP
	for i in _cards.size():
		var left := _cards[(i - 1 + _cards.size()) % _cards.size()]
		var right := _cards[(i + 1) % _cards.size()]
		_cards[i].focus_neighbor_left = _cards[i].get_path_to(left)
		_cards[i].focus_neighbor_right = _cards[i].get_path_to(right)
	_hint.visible = true
	_cards[0].grab_focus()
	_busy = false
	if GameState.autopilot:
		if Shots.enabled() and GameState.boon_slots_opened == 1:
			await Shots.take(self, "boon_picker")
		_choose(choices[0])


func _make_card(choice: Dictionary) -> Button:
	var info := BoonSlot.card_info(choice)
	var b := Button.new()
	b.flat = true
	b.size = CARD
	b.custom_minimum_size = CARD
	b.focus_mode = Control.FOCUS_ALL
	for style in ["normal", "hover", "pressed", "focus", "disabled"]:
		b.add_theme_stylebox_override(style, StyleBoxEmpty.new())
	var bg := TextureRect.new()
	bg.texture = load("res://art/hud/hud_card_%s.png" % info["style"])
	b.add_child(bg)
	var icon := TextureRect.new()
	icon.texture = _icon(info["icon"])
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode = TextureRect.STRETCH_SCALE
	icon.size = Vector2(32, 32)
	icon.position = Vector2(20, 8)  # centred on the icon well (18, 10)-(53, 37)
	b.add_child(icon)
	var colors := {"normal": Color(0.85, 0.85, 0.9), "enhanced": Color(0.45, 0.8, 1.0), "jackpot": Color(1.0, 0.8, 0.3)}
	b.add_child(_card_label(info["name"], Rect2(2, 38, 68, 8), colors[info["style"]]))
	b.add_child(_card_label(info["text"], Rect2(4, 48, 64, 36), Color.WHITE))
	if info["stacks"] != "":
		b.add_child(_card_label(info["stacks"], Rect2(2, 84, 68, 8), Color(1, 1, 1, 0.55)))
	for child in b.get_children():
		(child as Control).mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.focus_entered.connect(_on_card_focus.bind(b))
	b.mouse_entered.connect(b.grab_focus)
	b.pressed.connect(_choose.bind(choice))
	return b


func _card_label(text: String, rect: Rect2, color: Color) -> Label:
	var l := Label.new()
	# Wrap first: a Label sized before wrapping is on grows to its one-line width and stays there.
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size", 8)
	l.add_theme_constant_override("line_spacing", -3)
	l.add_theme_color_override("font_color", color)
	l.text = text
	l.position = rect.position
	l.size = rect.size
	return l


func _on_card_focus(card: Button) -> void:
	for c in _cards:
		var focused := c == card
		c.position.y = CARDS_Y - (4 if focused else 0)
		c.modulate = Color.WHITE if focused else Color(0.7, 0.7, 0.75)
	if sfx and not _busy:
		sfx.play("reel_tick", -14.0)


func _choose(choice: Dictionary) -> void:
	if not visible:
		return
	BoonSlot.apply(choice)
	if sfx:
		sfx.play("ui_confirm", -4.0)
	visible = false
	get_tree().paused = false
	picked.emit(choice["kind"] == "jackpot")
