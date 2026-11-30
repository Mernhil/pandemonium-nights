extends Control
## Hero slot machine (design: one boss coin per spin, data/progression.json "hero_slot_machine").
## The reels only roll heroes you do not own yet. A win unlocks the hero shown; a loss gives a hero
## fragment, and with enough fragments you pick any locked hero yourself.
## Enter spin (or pick with fragments), Esc back.

const HUB_SCENE := "res://scenes/hub.tscn"
const MACHINE_SCALE := 2.0
const WINDOW := Rect2(30, 38, 36, 24)  # transparent reel window in the 96x112 machine

var _machine: AnimatedSprite2D
var _reel: TextureRect
var _status: Label
var _buttons: VBoxContainer
var _sfx: SfxPlayer
var _spinning := false
var _faces: Dictionary = {}  # hero id -> AtlasTexture of the head


func _ready() -> void:
	Controls.ensure()
	set_anchors_preset(Control.PRESET_FULL_RECT)
	_sfx = SfxPlayer.new()
	add_child(_sfx)
	UiKit.background(self)
	add_child(UiKit.label("HERO MACHINE", Rect2(16, 12, 300, 10), Color(1, 0.85, 0.5)))
	var origin := Vector2(320 - 48 * MACHINE_SCALE, 50)
	var clip := Control.new()
	clip.clip_contents = true
	clip.position = origin + WINDOW.position * MACHINE_SCALE
	clip.size = WINDOW.size * MACHINE_SCALE
	add_child(clip)
	_reel = TextureRect.new()
	_reel.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_reel.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_reel.size = clip.size
	clip.add_child(_reel)
	_machine = AnimatedSprite2D.new()
	_machine.sprite_frames = GameData.sprite_frames("hero_machine")
	_machine.centered = false
	_machine.scale = Vector2.ONE * MACHINE_SCALE
	_machine.position = origin
	_machine.play("idle")
	add_child(_machine)
	_status = UiKit.label("", Rect2(0, 286, 640, 20), Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER)
	add_child(_status)
	_buttons = VBoxContainer.new()
	_buttons.position = Vector2(220, 308)
	_buttons.size = Vector2(200, 40)
	add_child(_buttons)
	add_child(UiKit.label("Esc back", Rect2(0, 346, 640, 10), Color(1, 1, 1, 0.4), HORIZONTAL_ALIGNMENT_CENTER))
	var locked := _locked()
	if not locked.is_empty():
		_reel.texture = _face(locked[0])
	_refresh()


func _locked() -> Array[String]:
	var out: Array[String] = []
	for id: String in GameData.file("heroes")["order"]:
		if not SaveData.owned_heroes.has(id):
			out.append(id)
	return out


func _rule() -> Dictionary:
	return GameData.progression()["hero_slot_machine"]


func _face(id: String) -> Texture2D:
	if not _faces.has(id):
		var frames := GameData.sprite_frames(GameData.hero(id)["art"])
		var at := AtlasTexture.new()
		at.atlas = frames.get_frame_texture("idle", 0)
		at.region = Rect2(12, 4, 24, 18)  # the head and shoulders of the 48x44 frame
		_faces[id] = at
	return _faces[id]


func _refresh() -> void:
	for c in _buttons.get_children():
		c.queue_free()
	var locked := _locked()
	var need := int(_rule()["fragments_to_pick_any_hero"])
	_status.text = "Boss coins %d    Hero fragments %d / %d" % [SaveData.boss_coins, SaveData.fragments, need]
	if locked.is_empty():
		_status.text = "Every hero is yours."
		return
	var spin := UiKit.button("Spin: 1 boss coin", Rect2(0, 0, 200, 16))
	spin.custom_minimum_size = Vector2(200, 16)
	spin.disabled = SaveData.boss_coins < int(_rule()["cost_boss_coins"])
	spin.pressed.connect(_spin)
	_buttons.add_child(spin)
	if SaveData.fragments >= need:
		for id in locked:
			var pick := UiKit.button("Use fragments: %s" % GameData.hero(id)["name"], Rect2(0, 0, 200, 16))
			pick.custom_minimum_size = Vector2(200, 16)
			pick.pressed.connect(_pick_with_fragments.bind(id))
			_buttons.add_child(pick)
	(_buttons.get_child(0) as Button).grab_focus.call_deferred()


func _spin() -> void:
	if _spinning or SaveData.boss_coins < int(_rule()["cost_boss_coins"]):
		return
	var locked := _locked()
	if locked.is_empty():
		return
	_spinning = true
	SaveData.boss_coins -= int(_rule()["cost_boss_coins"])
	_machine.play("spin")
	_sfx.play("lever_pull")
	for i in 14:  # the reel rolls through the locked heroes
		_reel.texture = _face(locked[i % locked.size()])
		_sfx.play("reel_tick", -10.0)
		await get_tree().create_timer(0.08 + i * 0.01).timeout
	var won := randf() < float(_rule()["tune_win_chance"])
	var id: String = locked.pick_random()
	_reel.texture = _face(id)
	if won:
		SaveData.owned_heroes.append(id)
		_machine.play("win")
		_sfx.play("slot_jackpot")
		_status.text = "%s joins you!" % GameData.hero(id)["name"]
	else:
		SaveData.fragments += 1
		_machine.play("lose")
		_sfx.play("hero_slot_lose")
	SaveData.save()
	await get_tree().create_timer(1.4).timeout
	_machine.play("idle")
	_spinning = false
	_refresh()
	if won:
		_status.text = "%s joins you! Pick them in Heroes." % GameData.hero(id)["name"]


func _pick_with_fragments(id: String) -> void:
	SaveData.fragments -= int(_rule()["fragments_to_pick_any_hero"])
	SaveData.owned_heroes.append(id)
	SaveData.save()
	_reel.texture = _face(id)
	_machine.play("win")
	_sfx.play("slot_jackpot")
	_refresh()
	_status.text = "%s joins you! Pick them in Heroes." % GameData.hero(id)["name"]


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel") and not _spinning:
		get_viewport().set_input_as_handled()
		get_tree().change_scene_to_file(HUB_SCENE)
