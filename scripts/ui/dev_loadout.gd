extends Control
## Dev loadout (only with `-- --dev`, see Play Dev.bat): pick the line, the weapon part, its level
## and each subclass's level, then start a run. Writes the dev save's tree, never the real save.
## Up/Down choose a row, Left/Right change it, Enter on "Start run", Esc back.

const HUB_SCENE := "res://scenes/hub.tscn"
const RUN_SCENE := "res://scenes/run.tscn"

var hero := "mage"
var _line := "arcane"
var _part := ""
var _level := 6
var _subs: Dictionary = {}  # subclass id -> level (0 = off)
var _rows: Array[Dictionary] = []  # {label, get, change}
var _buttons: Array[Button] = []
var _box: Control
var _focus := 0


func _ready() -> void:
	Controls.ensure()
	set_anchors_preset(Control.PRESET_FULL_RECT)
	hero = GameState.hero_id
	UiKit.background(self)
	add_child(UiKit.label("DEV LOADOUT", Rect2(16, 12, 300, 10), Color(1, 0.4, 0.8)))
	add_child(UiKit.label("Dev save only: everything unlocked. Left/Right change, Enter on Start run, Esc back.",
		Rect2(16, 24, 600, 10), Color(1, 1, 1, 0.6)))
	_box = Control.new()
	add_child(_box)
	_read_current()
	_build()


func _read_current() -> void:
	_line = Upgrades.active_line(hero)
	_part = Upgrades.current_part(hero)
	_level = maxi(1, Upgrades.level(hero, _part))
	for p: Dictionary in Upgrades.parts(hero):
		if p.has("subclass_of"):
			_subs[p["id"]] = Upgrades.level(hero, p["id"]) if Upgrades.owned(hero, p["id"]) else 0


func _line_parts(line: String) -> Array[String]:
	var out: Array[String] = []
	# Parts the weapon can be on this line: the starting part, the trunk up to where the family opens, the family.
	for p: Dictionary in Upgrades.parts(hero):
		if p.get("line", "") == line and not p.has("locked"):
			out.append(p["id"])
	if line != Upgrades.parts(hero)[0]["line"]:
		return out
	return out


func _lines() -> Array[String]:
	var out: Array[String] = []
	for l: String in Upgrades.all_lines(hero):  # a root's own line ("deck") first: the bare base weapon
		if not _line_parts(l).is_empty():
			out.append(l)
	return out


func _build() -> void:
	for c in _box.get_children():
		c.queue_free()
	_rows.clear()
	_buttons.clear()
	_rows.append({"label": func() -> String: return "Hero:  < %s >" % GameData.hero(hero)["name"],
		"change": func(d: int) -> void:
			_apply()
			var order: Array = GameData.file("heroes")["order"]
			hero = order[(order.find(hero) + d + order.size()) % order.size()]
			SaveData.selected_hero = hero
			GameState.hero_id = hero
			_subs.clear()
			_read_current()})
	_rows.append({"label": func() -> String: return "Line:  < %s >" % _line.capitalize(),
		"change": func(d: int) -> void:
			var ls := _lines()
			_line = ls[(ls.find(_line) + d + ls.size()) % ls.size()]
			var ps := _line_parts(_line)
			_part = ps[ps.size() - 1]})
	_rows.append({"label": func() -> String: return "Weapon:  < %s >" % Upgrades.part(hero, _part)["name"],
		"change": func(d: int) -> void:
			var ps := _line_parts(_line)
			_part = ps[(ps.find(_part) + d + ps.size()) % ps.size()]})
	_rows.append({"label": func() -> String: return "Weapon level (every part on the way):  < %d >" % _level,
		"change": func(d: int) -> void: _level = clampi(_level + d, 1, Upgrades.max_level())})
	for p: Dictionary in Upgrades.parts(hero):
		if p.get("subclass_of", "") == _line and not p.has("locked"):
			var id: String = p["id"]
			_rows.append({"label": func() -> String: return "%s:  < %s >" % [p["name"], "off" if int(_subs[id]) == 0 else "level %d" % _subs[id]],
				"change": func(d: int) -> void: _subs[id] = clampi(int(_subs[id]) + d, 0, Upgrades.max_level())})
	_rows.append({"label": func() -> String: return "Difficulty:  < %s >" % GameData.file("difficulty")["tiers"][SaveData.difficulty]["name"],
		"change": func(d: int) -> void:
			var order: Array = GameData.file("difficulty")["order"]
			SaveData.difficulty = order[(order.find(SaveData.difficulty) + d + order.size()) % order.size()]})
	_rows.append({"label": func() -> String: return "District:  < %s >" % GameData.file("districts")["districts"][SaveData.dev_district]["name"],
		"change": func(d: int) -> void:
			var all: Array = GameData.file("districts")["order"] + GameData.file("districts")["vault"]
			SaveData.dev_district = all[(all.find(SaveData.dev_district) + d + all.size()) % all.size()]})
	_rows.append({"label": func() -> String: return "Start run", "change": func(_d: int) -> void: pass, "start": true})
	_rows.append({"label": func() -> String: return "Back to hub", "change": func(_d: int) -> void: pass, "back": true})
	var y := 48.0
	for i in _rows.size():
		var b := UiKit.button("", Rect2(16, y, 400, 18))
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.focus_entered.connect(func() -> void: _focus = i)
		b.pressed.connect(_press.bind(i))
		b.gui_input.connect(_row_input.bind(i))
		_box.add_child(b)
		_buttons.append(b)
		y += 22.0
	_refresh()
	_buttons[clampi(_focus, 0, _buttons.size() - 1)].grab_focus.call_deferred()


func _refresh() -> void:
	for i in _rows.size():
		_buttons[i].text = (_rows[i]["label"] as Callable).call()


func _row_input(event: InputEvent, i: int) -> void:
	var d := 0
	if event.is_action_pressed("ui_left") or event.is_action_pressed("move_left"):
		d = -1
	elif event.is_action_pressed("ui_right") or event.is_action_pressed("move_right"):
		d = 1
	if d == 0:
		return
	get_viewport().set_input_as_handled()
	var rows_before := _rows.size()
	(_rows[i]["change"] as Callable).call(d)
	if i <= 1:
		_build()  # another hero or line has other subclasses
	else:
		_refresh()
	if rows_before != _rows.size():
		_focus = 0


func _press(i: int) -> void:
	if _rows[i].get("start", false):
		_apply()
		get_tree().change_scene_to_file(RUN_SCENE)
	elif _rows[i].get("back", false):
		_apply()
		get_tree().change_scene_to_file(HUB_SCENE)
	else:
		_row_input(_fake_right(), i)


func _fake_right() -> InputEvent:
	var e := InputEventAction.new()
	e.action = "ui_right"
	e.pressed = true
	return e


## Rewrites the dev save's tree: the chain to the chosen part at the chosen level, the chosen subclasses.
func _apply() -> void:
	var t := Upgrades.tree(hero)
	var parts := {}
	var id := _part
	while id != "":
		parts[id] = {"level": _level, "cap": Upgrades.max_level()}
		id = Upgrades.part(hero, id).get("after", "")
	for sub: String in _subs:
		if int(_subs[sub]) > 0 and Upgrades.part(hero, sub).get("subclass_of", "") == _line:
			parts[sub] = {"level": int(_subs[sub]), "cap": Upgrades.max_level()}
	t["parts"] = parts
	t["active_line"] = _line
	SaveData.save()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		_apply()
		get_tree().change_scene_to_file(HUB_SCENE)
