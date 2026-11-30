extends Control
## Upgrades: permanent buffs bought with coins (data/upgrades.json "buffs"). Each buff has tiers;
## every tier adds the boon's hub_per_tier to every run. Esc goes back to the hub.

const HUB_SCENE := "res://scenes/hub.tscn"
const ROW_H := 30.0

var _coins: Label
var _rows: Control
var _sfx: SfxPlayer
var _focus_index := 0


func _ready() -> void:
	Controls.ensure()
	set_anchors_preset(Control.PRESET_FULL_RECT)
	_sfx = SfxPlayer.new()
	add_child(_sfx)
	UiKit.background(self)
	add_child(UiKit.label("UPGRADES", Rect2(16, 12, 300, 10), Color(1, 0.85, 0.5)))
	add_child(UiKit.label("Small permanent buffs for every run", Rect2(16, 24, 400, 10), Color(1, 1, 1, 0.6)))
	_coins = UiKit.label("", Rect2(400, 12, 224, 10), Color.WHITE, HORIZONTAL_ALIGNMENT_RIGHT)
	add_child(_coins)
	add_child(UiKit.label("Arrows choose   Enter buy   Esc back", Rect2(0, 344, 640, 10), Color(1, 1, 1, 0.4), HORIZONTAL_ALIGNMENT_CENTER))
	_rows = Control.new()
	add_child(_rows)
	_build()
	if OS.get_cmdline_user_args().has("--shot-screens"):
		for i in 3:
			await get_tree().process_frame
		await Shots.take(self, "screen_upgrades")
		get_tree().quit()


func _build() -> void:
	for c in _rows.get_children():
		c.queue_free()
	_coins.text = "Coins %d" % SaveData.coins
	var ids: Array = Upgrades.data()["buffs"]["boons"]
	var tiers := int(Upgrades.data()["buffs"]["tune_tiers"])
	var buttons: Array[Button] = []
	for i in ids.size():
		var id: String = ids[i]
		var b := GameData.boon(id)
		var col := i % 2
		var row := i / 2
		var origin := Vector2(16 + col * 308, 44 + row * 58)
		var panel := UiKit.panel(Rect2(origin, Vector2(300, 54)))
		_rows.add_child(panel)
		panel.add_child(UiKit.icon_fit("res://art/icons/icon_boon_%s.png" % id, Rect2(8, 11, 32, 32)))
		var t := Upgrades.buff_tier(id)
		var per := float(b["hub_per_tier"])
		var now := String(b["text"]).replace("{v}", _num(per * t)) if t > 0 else "Nothing yet"
		var next := String(b["text"]).replace("{v}", _num(per * (t + 1)))
		panel.add_child(UiKit.label(String(b["name"]).to_upper(), Rect2(48, 8, 150, 10), Color(1, 0.85, 0.5)))
		panel.add_child(UiKit.label("%s%s" % ["■".repeat(t), "□".repeat(tiers - t)], Rect2(48, 20, 80, 10), Color(0.95, 0.76, 0.36)))
		panel.add_child(UiKit.label("Now: %s" % now, Rect2(48, 31, 150, 10), Color(1, 1, 1, 0.7)))
		var why := Upgrades.can_buy_buff(id)
		var label := "Max" if t >= tiers else "Buy %d" % Upgrades.buff_cost(id)
		var btn := UiKit.button(label, Rect2(204, 10, 86, 16))
		btn.disabled = why != "" and t >= tiers
		btn.tooltip_text = "Next: %s" % next
		var hint := UiKit.label("" if t >= tiers else "Next: " + next, Rect2(48, 41, 240, 10), Color(1, 1, 1, 0.45))
		panel.add_child(hint)
		btn.pressed.connect(_buy.bind(id, i, hint))
		btn.focus_entered.connect(func() -> void: _focus_index = i)
		btn.mouse_entered.connect(btn.grab_focus)
		panel.add_child(btn)
		buttons.append(btn)
	if not buttons.is_empty():
		buttons[clampi(_focus_index, 0, buttons.size() - 1)].grab_focus.call_deferred()


func _num(v: float) -> String:
	var r := snappedf(v, 0.01)
	return str(int(r)) if is_equal_approx(r, roundf(r)) else str(r)


func _buy(id: String, index: int, hint: Label) -> void:
	var why := Upgrades.can_buy_buff(id)
	if why != "":
		hint.text = why
		hint.add_theme_color_override("font_color", Color(1, 0.6, 0.5))
		return
	Upgrades.buy_buff(id)
	_sfx.play("ui_confirm", -4.0)
	_focus_index = index
	_build()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()  # first: going back changes the scene
		get_tree().change_scene_to_file(HUB_SCENE)
