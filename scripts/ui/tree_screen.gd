extends Control
## Weapon tree: the hero's parts as a map (lines left to right, subclasses under their family).
## Pick a part to see its levels and act on it: level up (skill point), raise the level cap
## (materials), evolve into it, unlock a subclass (token), or make its line the one you fight with.
## Esc goes back (from the actions to the map, from the map to the hub).

const HUB_SCENE := "res://scenes/hub.tscn"
const NODE := Vector2(36, 36)
const COL := 62.0
const ORIGIN := Vector2(34, 74)
const ROW := 50.0

var hero := "mage"
var _nodes: Dictionary = {}  # part id -> Button
var _pos: Dictionary = {}  # part id -> centre
var _selected := ""
var _map: Control
var _detail: Control
var _currencies: Label
var _sfx: SfxPlayer


func _ready() -> void:
	Controls.ensure()
	set_anchors_preset(Control.PRESET_FULL_RECT)
	hero = GameState.hero_id
	_sfx = SfxPlayer.new()
	add_child(_sfx)
	UiKit.background(self)
	add_child(UiKit.label("WEAPON TREE", Rect2(16, 12, 300, 10), Color(1, 0.85, 0.5)))
	add_child(UiKit.label(hero.to_upper(), Rect2(16, 24, 300, 10), Color(1, 1, 1, 0.6)))
	_currencies = UiKit.label("", Rect2(320, 12, 304, 24), Color.WHITE, HORIZONTAL_ALIGNMENT_RIGHT)
	add_child(_currencies)
	add_child(UiKit.label("Arrows choose   Enter open   Esc back", Rect2(0, 344, 640, 10), Color(1, 1, 1, 0.4), HORIZONTAL_ALIGNMENT_CENTER))
	_map = Control.new()
	_map.draw.connect(_draw_wires)
	add_child(_map)
	_detail = UiKit.panel(Rect2(392, 44, 232, 292))
	add_child(_detail)
	_layout()
	_build_nodes()
	_select(Upgrades.current_part(hero))
	(_nodes[_selected] as Button).grab_focus()
	if OS.get_cmdline_user_args().has("--shot-screens"):
		for i in 3:
			await get_tree().process_frame
		await Shots.take(self, "screen_tree")
		get_tree().change_scene_to_file("res://scenes/upgrades.tscn")


func _layout() -> void:
	var parts := Upgrades.parts(hero)
	var col := {}
	for p: Dictionary in parts:
		if p.has("line"):
			col[p["id"]] = _col_of(p, parts, col)
	# Rows: one per line in the order the hero lists them, a subclass row under each family.
	var row := 0
	for line: String in Upgrades.data()["heroes"][hero]["lines"]:
		var first_col := 99
		for p: Dictionary in parts:
			if p.get("line", "") == line:
				_pos[p["id"]] = ORIGIN + Vector2(col[p["id"]] * COL, row * ROW)
				first_col = mini(first_col, col[p["id"]])
		row += 1
		var i := 0
		for p: Dictionary in parts:
			if p.get("subclass_of", "") == line:
				_pos[p["id"]] = ORIGIN + Vector2((first_col + i) * COL + COL / 2.0, row * ROW)
				i += 1
		if i > 0:
			row += 1


func _col_of(p: Dictionary, parts: Array, col: Dictionary) -> int:
	if col.has(p["id"]):
		return col[p["id"]]
	if not p.has("after"):
		return 0
	for q: Dictionary in parts:
		if q["id"] == p["after"]:
			return _col_of(q, parts, col) + 1
	return 0


func _build_nodes() -> void:
	for p: Dictionary in Upgrades.parts(hero):
		var id: String = p["id"]
		if not _pos.has(id):
			continue
		var b := Button.new()
		b.flat = true
		b.position = _pos[id] - NODE / 2.0
		b.size = NODE
		b.focus_mode = Control.FOCUS_ALL
		for st in ["normal", "hover", "pressed", "focus", "disabled"]:
			b.add_theme_stylebox_override(st, StyleBoxEmpty.new())
		var frame := TextureRect.new()
		frame.name = "Frame"
		frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
		b.add_child(frame)
		b.add_child(UiKit.icon_fit("res://art/icons/%s.png" % p["icon"], Rect2(Vector2(2, 2), NODE - Vector2(4, 4))))
		var lvl := UiKit.label("", Rect2(-8, 37, 52, 10), Color(1, 1, 1, 0.7), HORIZONTAL_ALIGNMENT_CENTER)
		lvl.name = "Level"
		b.add_child(lvl)
		var ring := ReferenceRect.new()
		ring.name = "Ring"
		ring.border_color = Color(0.95, 0.76, 0.36)
		ring.border_width = 2
		ring.editor_only = false
		ring.position = Vector2(-2, -2)
		ring.size = NODE + Vector2(4, 4)
		ring.mouse_filter = Control.MOUSE_FILTER_IGNORE
		ring.visible = false
		b.add_child(ring)
		var lock := UiKit.icon("res://art/icons/icon_lock.png", Vector2(20, 20), 1.0)
		lock.name = "Lock"
		b.add_child(lock)
		b.focus_entered.connect(_select.bind(id))
		b.mouse_entered.connect(b.grab_focus)
		b.pressed.connect(_open_actions)
		_map.add_child(b)
		_nodes[id] = b
	_refresh_nodes()


func _refresh_nodes() -> void:
	for id: String in _nodes:
		var b: Button = _nodes[id]
		var p := Upgrades.part(hero, id)
		var lvl: Label = b.get_node("Level")
		if Upgrades.owned(hero, id):
			b.modulate = Color.WHITE
			var s := Upgrades.state(hero, id)
			lvl.text = "%d/%d" % [s["level"], s["cap"]]
		else:
			b.modulate = Color(0.45, 0.42, 0.5) if not p.has("locked") else Color(0.3, 0.28, 0.33)
			lvl.text = "LOCKED" if p.has("locked") else ""
		var state := "normal"
		if p.has("locked"):
			state = "locked"
		elif id == _selected:
			state = "selected"
		elif Upgrades.owned(hero, id):
			state = "owned"
		(b.get_node("Frame") as TextureRect).texture = load("res://art/hud/tree_node_frame_%s.png" % state)
		(b.get_node("Lock") as Control).visible = p.has("locked")
	var t := Upgrades.tree(hero)
	var tokens: PackedStringArray = []
	for fam: String in t["tokens"]:
		if int(t["tokens"][fam]) > 0:
			tokens.append("%s tokens %d" % [fam, t["tokens"][fam]])
	_currencies.text = "Skill points %d   Materials %d\nFighting with: %s%s" % [
		Upgrades.skill_points(hero), SaveData.materials,
		Upgrades.part(hero, Upgrades.current_part(hero))["name"],
		("   " + "  ".join(tokens)) if tokens.size() > 0 else ""]
	_map.queue_redraw()


func _draw_wires() -> void:
	for p: Dictionary in Upgrades.parts(hero):
		var id: String = p["id"]
		if not _pos.has(id):
			continue
		var from := ""
		var dashed := false
		if p.has("after"):
			from = p["after"]
		elif p.has("subclass_of"):
			# Subclasses hang off the first part of their family's line.
			for q: Dictionary in Upgrades.parts(hero):
				if q.get("line", "") == p["subclass_of"] and int(q.get("step", 0)) == 1:
					from = q["id"]
			dashed = true
		if from == "" or not _pos.has(from):
			continue
		var c := Color(0.36, 0.31, 0.46) if not Upgrades.owned(hero, id) else Color(0.95, 0.76, 0.36, 0.7)
		if dashed:
			_map.draw_dashed_line(_pos[from], _pos[id], c, 1.0, 3.0)
		else:
			_map.draw_line(_pos[from], _pos[id], c, 1.0)


func _select(id: String) -> void:
	_selected = id
	_refresh_nodes()
	_build_detail()


func _build_detail() -> void:
	for c in _detail.get_children():
		c.queue_free()
	var id := _selected
	var p := Upgrades.part(hero, id)
	var owned := Upgrades.owned(hero, id)
	var x := 10.0
	var y := 10.0
	_detail.add_child(UiKit.icon_fit("res://art/icons/%s.png" % p["icon"], Rect2(x, y, 32, 32)))
	_detail.add_child(UiKit.label(String(p["name"]).to_upper(), Rect2(x + 40, y + 2, 170, 10), Color(1, 0.85, 0.5)))
	var kind := "Subclass of %s" % p["subclass_of"] if p.has("subclass_of") else "%s line" % String(p["line"]).capitalize()
	var state := "Not unlocked"
	if p.has("locked"):
		state = p["locked"]
	elif owned:
		var s := Upgrades.state(hero, id)
		state = "Level %d / %d  (cap %d)" % [s["level"], Upgrades.max_level(), s["cap"]]
	_detail.add_child(UiKit.label("%s\n%s" % [kind, state], Rect2(x + 40, y + 14, 170, 20), Color(1, 1, 1, 0.7)))
	y += 42.0
	# Level effects: reached ones bright, the rest dim.
	var lvl := Upgrades.level(hero, id)
	var placeholder := false
	for n in range(2, Upgrades.max_level() + 1):
		var text := Upgrades.level_display(hero, id, n)
		if text.ends_with(" (placeholder)"):
			text = text.trim_suffix(" (placeholder)")
			placeholder = true
		var reached := n <= lvl
		var line := UiKit.label("L%d  %s" % [n, text], Rect2(x, y, 212, 20), Color(0.6, 1, 0.6) if reached else Color(1, 1, 1, 0.5))
		_detail.add_child(line)
		y += 11.0 if text.length() < 34 else 20.0
	if placeholder:
		_detail.add_child(UiKit.label("Placeholder levels", Rect2(x, y + 2, 212, 10), Color(1, 0.85, 0.5, 0.6)))
	y += 18.0
	var reason := UiKit.label("", Rect2(x, 238, 212, 40), Color(1, 0.6, 0.5))
	reason.name = "Reason"
	_detail.add_child(reason)
	var actions: Array[Dictionary] = []
	if owned:
		actions.append({"text": "Level up: 1 skill pt", "check": Upgrades.can_level(hero, id), "do": Upgrades.level_up.bind(hero, id)})
		actions.append({"text": "Cap to %d: %d mats" % [Upgrades.max_level(), int(p.get("tune_cap_materials", 0))],
			"check": Upgrades.can_raise_cap(hero, id), "do": Upgrades.raise_cap.bind(hero, id)})
		if p.has("line") and Upgrades.active_line(hero) != p["line"]:
			actions.append({"text": "Use %s line" % p["line"], "check": "", "do": Upgrades.set_active_line.bind(hero, p["line"])})
	elif p.has("after"):
		actions.append({"text": "Evolve: %d pts, %d mats" % [int(p.get("tune_evolve_sp", 0)), int(p.get("tune_evolve_materials", 0))],
			"check": Upgrades.can_evolve(hero, id), "do": Upgrades.evolve.bind(hero, id)})
	elif p.has("subclass_of"):
		actions.append({"text": "Unlock: 1 token", "check": Upgrades.can_unlock_subclass(hero, id),
			"do": Upgrades.unlock_subclass.bind(hero, id)})
	for a in actions:
		var b := UiKit.button(a["text"], Rect2(x, y, 212, 18))
		var why: String = a["check"]
		b.disabled = why != ""
		b.focus_entered.connect(func() -> void: reason.text = why)
		b.mouse_entered.connect(func() -> void: reason.text = why)
		b.pressed.connect(_act.bind(a["do"]))
		_detail.add_child(b)
		y += 22.0
	if actions.is_empty():
		reason.text = state


func _act(action: Callable) -> void:
	action.call()
	_sfx.play("ui_confirm", -4.0)
	var keep := _selected
	_refresh_nodes()
	_build_detail()
	await get_tree().process_frame
	_open_actions()
	if not _detail_has_focus():
		(_nodes[keep] as Button).grab_focus()


func _open_actions() -> void:
	for c in _detail.get_children():
		if c is Button and not (c as Button).disabled:
			(c as Button).grab_focus()
			return


func _detail_has_focus() -> bool:
	var f := get_viewport().gui_get_focus_owner()
	return f != null and _detail.is_ancestor_of(f)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()  # first: going back changes the scene
		if _detail_has_focus():
			(_nodes[_selected] as Button).grab_focus()
		else:
			get_tree().change_scene_to_file(HUB_SCENE)
