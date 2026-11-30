extends Control
## Heroes: pick who you play next. Each hero has its own rank, skill points and weapon tree; locked
## heroes are won on the hero slot machine. Left/Right choose, Enter pick, Esc back.

const HUB_SCENE := "res://scenes/hub.tscn"

var _cards: Array[Button] = []
var _sfx: SfxPlayer


func _ready() -> void:
	Controls.ensure()
	set_anchors_preset(Control.PRESET_FULL_RECT)
	_sfx = SfxPlayer.new()
	add_child(_sfx)
	UiKit.background(self)
	add_child(UiKit.label("HEROES", Rect2(16, 12, 300, 10), Color(1, 0.85, 0.5)))
	add_child(UiKit.label("Left/Right choose   Enter pick   Esc back", Rect2(0, 344, 640, 10), Color(1, 1, 1, 0.4), HORIZONTAL_ALIGNMENT_CENTER))
	_build()


func _build() -> void:
	for c in _cards:
		c.queue_free()
	_cards.clear()
	var order: Array = GameData.file("heroes")["order"]
	var w := 180.0
	var x0 := (640.0 - order.size() * w - (order.size() - 1) * 16.0) / 2.0
	for i in order.size():
		var id: String = order[i]
		var owned := SaveData.owned_heroes.has(id)
		var b := Button.new()
		b.flat = true
		b.position = Vector2(x0 + i * (w + 16.0), 60)
		b.size = Vector2(w, 240)
		for st in ["normal", "hover", "pressed", "focus", "disabled"]:
			b.add_theme_stylebox_override(st, StyleBoxEmpty.new())
		var panel := UiKit.panel(Rect2(Vector2.ZERO, b.size))
		panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
		b.add_child(panel)
		var sprite := AnimatedSprite2D.new()
		sprite.sprite_frames = GameData.sprite_frames(GameData.hero(id)["art"])
		sprite.offset = Vector2(0, -17)
		sprite.scale = Vector2(3, 3)
		sprite.position = Vector2(w / 2.0, 140)
		sprite.play("idle")
		if not owned:
			sprite.modulate = Color(0.1, 0.08, 0.14)  # a silhouette until it is won
		b.add_child(sprite)
		var name_col := Color(1, 0.85, 0.5) if owned else Color(1, 1, 1, 0.5)
		b.add_child(UiKit.label(String(GameData.hero(id)["name"]).to_upper(), Rect2(0, 12, w, 10), name_col, HORIZONTAL_ALIGNMENT_CENTER))
		var info := "Win it on the hero machine"
		if owned:
			var h := SaveData.hero(id)
			info = "Rank %d\nSkill points %d\nWeapon: %s" % [h["rank"], h["skill_points"], Upgrades.part(id, Upgrades.current_part(id))["name"]]
		b.add_child(UiKit.label(info, Rect2(8, 160, w - 16, 40), Color(1, 1, 1, 0.75), HORIZONTAL_ALIGNMENT_CENTER))
		var tag := UiKit.label("PLAYING" if id == SaveData.selected_hero else "", Rect2(0, 212, w, 10), Color(0.6, 1, 0.6), HORIZONTAL_ALIGNMENT_CENTER)
		b.add_child(tag)
		var ring := ReferenceRect.new()
		ring.name = "Ring"
		ring.border_color = Color(0.95, 0.76, 0.36)
		ring.border_width = 2
		ring.editor_only = false
		ring.size = b.size
		ring.mouse_filter = Control.MOUSE_FILTER_IGNORE
		ring.visible = false
		b.add_child(ring)
		b.focus_entered.connect(func() -> void:
			for c in _cards:
				(c.get_node("Ring") as Control).visible = c == b)
		b.mouse_entered.connect(b.grab_focus)
		b.pressed.connect(_pick.bind(id))
		add_child(b)
		_cards.append(b)
	var sel := order.find(SaveData.selected_hero)
	_cards[maxi(0, sel)].grab_focus.call_deferred()


func _pick(id: String) -> void:
	if not SaveData.owned_heroes.has(id):
		_sfx.play("hero_slot_lose", -10.0)
		return
	SaveData.selected_hero = id
	GameState.hero_id = id
	SaveData.save()
	_sfx.play("ui_confirm")
	_build()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		get_tree().change_scene_to_file(HUB_SCENE)
