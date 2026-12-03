extends Control
## The hub: a slot machine whose reel shows the menu options (data/hub.json). Up/down pulls the lever
## and spins the reel to the next option; Enter / A / click picks it. Side panels show the hero's
## rank and currencies and the last run.
## Headless smoke test: godot --headless --path . --fixed-fps 60 -- --smoke [--smoke-short] [--smoke-god] [--shots]

const RUN_SCENE := "res://scenes/run.tscn"
const MACHINE := Vector2(220, 44)  # top-left of the 200x240 machine (PixelLab, 3 Dec 2026)
const WINDOW := Rect2(58, 72, 69, 52)  # reel window inside the machine
const ICON_STEP := 34.0
const SELECTED_Y := 10.0  # icon top inside the window when it sits in the clear band
const SPIN_TIME := 0.22

var _options: Array = []
var _selected := 0
var _strip: Control
var _machine: AnimatedSprite2D
var _name_label: Label
var _message: Label
var _message_left := 0.0
var _spinning := false
var _sfx: SfxPlayer


func _ready() -> void:
	Controls.ensure()
	GameState.hero_id = SaveData.selected_hero
	set_anchors_preset(Control.PRESET_FULL_RECT)
	var args := OS.get_cmdline_user_args()
	if args.has("--shot-screens"):
		# Screenshot tour of the hub screens on the smoke save: hub, tree, upgrades.
		var h := SaveData.hero(GameState.hero_id)
		h["skill_points"] = 12
		SaveData.materials = 20
		SaveData.coins = 600
		Upgrades.level_up(GameState.hero_id, "rune_bolt")
		Upgrades.buy_buff("might")
		_options = _visible_options()
		_build()
		for i in 3:
			await get_tree().process_frame
		await Shots.take(self, "screen_hub")
		get_tree().change_scene_to_file("res://scenes/tree.tscn")
		return
	if args.has("--smoke") and GameState.last_result.is_empty():
		GameState.autopilot = true
		GameState.god_mode = args.has("--smoke-god")
		for a in args:
			if a.begins_with("--smoke-hero="):
				SaveData.selected_hero = a.trim_prefix("--smoke-hero=")
				if not SaveData.owned_heroes.has(SaveData.selected_hero):
					SaveData.owned_heroes.append(SaveData.selected_hero)
				GameState.hero_id = SaveData.selected_hero
			if a.begins_with("--smoke-diff="):
				SaveData.difficulty = a.trim_prefix("--smoke-diff=")
				SaveData.levels_beaten = ["haunted_meadow", "haunted_meadow_hard", "ember_street", "ember_street_hard"]
			if a.begins_with("--smoke-line="):
				Upgrades.debug_max_line(GameState.hero_id, a.trim_prefix("--smoke-line="))
			if a.begins_with("--smoke-bot="):
				GameState.autopilot_skill = a.trim_prefix("--smoke-bot=")
		for a in args:
			if a.begins_with("--smoke-profile="):
				_smoke_profile(a.trim_prefix("--smoke-profile="))
		_play.call_deferred()
		return
	_options = _visible_options()
	_build()
	if args.has("--smoke"):
		_print_result()
		if Shots.enabled():
			for i in 3:
				await get_tree().process_frame
			await Shots.take(self, "hub_after_run")
		get_tree().quit()
		return
	_celebrate()


## Options for this version: the dev loadout only shows in the dev version.
func _visible_options() -> Array:
	var out: Array = []
	for o: Dictionary in GameData.file("hub")["options"]:
		if not o.get("dev_only", false) or SaveData.is_dev():
			out.append(o)
	return out


func _build() -> void:
	_sfx = SfxPlayer.new()
	add_child(_sfx)
	var bg := TextureRect.new()
	bg.texture = load("res://art/hub/hub_bg_neon.png")  # neon casino wall (tools/art/city.py)
	add_child(bg)
	add_child(_label("PANDEMONIUM NIGHTS" + ("   [DEV VERSION]" if SaveData.is_dev() else ""), Rect2(0, 14, 640, 10),
		Color(0.5, 1, 1) if SaveData.is_dev() else Color(1, 0.45, 0.75)))

	# Reel strip behind the machine: three copies of the options so it can wrap.
	var clip := Control.new()
	clip.clip_contents = true
	clip.position = MACHINE + WINDOW.position
	clip.size = WINDOW.size
	add_child(clip)
	_strip = Control.new()
	clip.add_child(_strip)
	for copy in 3:
		for i in _options.size():
			var icon := TextureRect.new()
			icon.texture = load("res://art/hub/hub_option_%s.png" % _options[i].get("icon", _options[i]["id"]))
			icon.position = Vector2((WINDOW.size.x - 32.0) / 2.0, (copy * _options.size() + i) * ICON_STEP)
			_strip.add_child(icon)
	_place_strip()

	_machine = AnimatedSprite2D.new()
	_machine.sprite_frames = GameData.sprite_frames("hub_machine")
	_machine.position = MACHINE + Vector2(100, 120)
	_machine.animation_finished.connect(func() -> void: _machine.play("idle"))
	add_child(_machine)
	_machine.play("idle")
	var glass := TextureRect.new()
	var glass_art := AtlasTexture.new()  # the 88x104 glass, cut to the PixelLab screen around its selection band
	glass_art.atlas = load("res://art/hub/hub_reel_glass.png")
	glass_art.region = Rect2(9, 26, WINDOW.size.x, WINDOW.size.y)
	glass.texture = glass_art
	glass.position = MACHINE + WINDOW.position
	glass.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(glass)
	clip.gui_input.connect(_on_reel_input)

	_name_label = _label("", Rect2(0, 290, 640, 10), Color.WHITE)
	add_child(_name_label)
	add_child(_label("Up/Down choose   Left/Right difficulty   Enter select", Rect2(0, 306, 640, 10), Color(1, 1, 1, 0.5)))
	_message = _label("", Rect2(0, 322, 640, 10), Color(1, 0.8, 0.4))
	add_child(_message)
	if OS.is_debug_build():
		add_child(_label("Test keys - hub: F6 +points, mats, coins.  Run: F1 boss F2 slot F3 god F4 +1 min F5 hub",
			Rect2(0, 344, 640, 10), Color(1, 1, 1, 0.3)))
	_build_hero_panel()
	_build_last_run_panel()
	_update_name()


func _label(text: String, rect: Rect2, color: Color, align := HORIZONTAL_ALIGNMENT_CENTER) -> Label:
	var l := Label.new()
	l.text = text
	l.position = rect.position
	l.size = rect.size
	l.horizontal_alignment = align
	l.add_theme_font_size_override("font_size", 8)
	l.add_theme_constant_override("line_spacing", -2)
	l.add_theme_color_override("font_color", color)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


func _panel(rect: Rect2) -> NinePatchRect:
	var p := NinePatchRect.new()
	p.texture = load("res://art/hud/hud_panel.png")
	for side in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
		p.set_patch_margin(side, 6)
	p.position = rect.position
	p.size = rect.size
	add_child(p)
	return p


func _build_hero_panel() -> void:
	var p := _panel(Rect2(24, 70, 176, 150))
	var hero_id := GameState.hero_id
	var hero := SaveData.hero(hero_id)
	var sprite := AnimatedSprite2D.new()
	sprite.sprite_frames = GameData.sprite_frames(GameData.hero(hero_id)["art"])
	sprite.offset = Vector2(0, -17)
	sprite.scale = Vector2(2, 2)
	sprite.position = Vector2(40, 72)
	sprite.play("idle")
	p.add_child(sprite)
	var rank := int(hero["rank"])
	var cap := SaveData.rank_cap()
	p.add_child(_label(hero_id.to_upper(), Rect2(78, 12, 90, 10), Color(1, 0.85, 0.5), HORIZONTAL_ALIGNMENT_LEFT))
	p.add_child(_label("Rank %d / %d" % [rank, cap], Rect2(78, 26, 90, 10), Color.WHITE, HORIZONTAL_ALIGNMENT_LEFT))
	var ratio := 1.0 if rank >= cap else float(hero["xp"]) / SaveData.xp_to_next(rank)
	p.add_child(_xp_bar(Vector2(78, 40), ratio))
	var lines := "Skill points %d\nCoins %d\nMaterials %d\nBoss coins %d" % [
		hero["skill_points"], SaveData.coins, SaveData.materials, SaveData.boss_coins]
	p.add_child(_label(lines, Rect2(12, 92, 160, 50), Color.WHITE, HORIZONTAL_ALIGNMENT_LEFT))


func _xp_bar(pos: Vector2, ratio: float) -> Control:
	var frame := TextureRect.new()
	frame.texture = load("res://art/hud/hud_bar_frame.png")
	frame.position = pos
	var w := roundf(76.0 * clampf(ratio, 0.0, 1.0))
	if w > 0.0:
		var fill := TextureRect.new()
		var atlas := AtlasTexture.new()
		atlas.atlas = load("res://art/hud/hud_bar_fill_xp.png")
		atlas.region = Rect2(0, 0, w, 4)
		fill.texture = atlas
		fill.position = Vector2(2, 2)
		frame.add_child(fill)
	return frame


func _build_last_run_panel() -> void:
	var p := _panel(Rect2(440, 70, 176, 150))
	p.add_child(_label("LAST RUN", Rect2(0, 12, 176, 10), Color(1, 0.85, 0.5)))
	var text := "No runs yet.\nPick Play."
	if not GameState.last_result.is_empty():
		var r := GameState.last_result
		var g: Dictionary = r["gained"]
		text = "%s at %02d:%02d\n%d kills\n\n+%d rank XP%s\n+%d ranks  +%d skill pts\n+%d coins  +%d mats\n+%d boss coins" % [
			"Boss beaten" if r["won"] else "Fallen",
			int(r["time"]) / 60, int(r["time"]) % 60, r["kills"],
			g["xp"], " x2" if g["catch_up"] else "", g["ranks"], g["skill_points"],
			g["coins"], g["materials"], g["boss_coins"]]
		if g.get("first_win", false):
			text += "\nRank cap raised!"
	p.add_child(_label(text, Rect2(10, 28, 156, 116), Color.WHITE))


func _celebrate() -> void:
	if GameState.last_result.is_empty():
		return
	var g: Dictionary = GameState.last_result["gained"]
	if int(g["ranks"]) > 0:
		_machine.play("jackpot")
		_sfx.play("rank_up", -4.0)
		_show_message("Rank up! +%d skill points" % int(g["skill_points"]))
		await get_tree().create_timer(1.6).timeout
		_machine.play("idle")


func _place_strip() -> void:
	_strip.position.y = SELECTED_Y - (_options.size() + _selected) * ICON_STEP


func _update_name() -> void:
	var text := String(_options[_selected]["name"]).to_upper()
	if _options[_selected]["id"] == "play" and GameState.available_difficulties().size() > 1:
		var tier: String = SaveData.difficulty if GameState.available_difficulties().has(SaveData.difficulty) else "normal"
		text += "    < %s >" % String(GameData.file("difficulty")["tiers"][tier]["name"]).to_upper()
	_name_label.text = text


## Left/Right on Play picks the difficulty (once unlocked).
func _cycle_difficulty(d: int) -> void:
	var tiers := GameState.available_difficulties()
	if _options[_selected]["id"] != "play" or tiers.size() < 2:
		return
	var i := maxi(0, tiers.find(SaveData.difficulty))
	SaveData.difficulty = tiers[(i + d + tiers.size()) % tiers.size()]
	SaveData.save()
	_sfx.play("reel_tick")
	_update_name()


func _show_message(text: String) -> void:
	_message.text = text
	_message_left = 1.8


func _process(delta: float) -> void:
	if _message_left > 0.0:
		_message_left -= delta
		if _message_left <= 0.0:
			_message.text = ""


func _unhandled_input(event: InputEvent) -> void:
	if _options.is_empty():
		return
	if OS.is_debug_build() and event is InputEventKey and event.pressed and (event as InputEventKey).keycode == KEY_F6:
		# Test grant: skill points, materials and coins to try the tree and Upgrades.
		var h := SaveData.hero(GameState.hero_id)
		h["skill_points"] = int(h["skill_points"]) + 10
		SaveData.materials += 30
		SaveData.coins += 1000
		SaveData.save()
		get_tree().reload_current_scene()
		return
	# Mark the key handled first: picking an option can change the scene, after which this hub
	# has no viewport any more.
	if event.is_action_pressed("ui_up") or event.is_action_pressed("move_up"):
		get_viewport().set_input_as_handled()
		_move(-1)
	elif event.is_action_pressed("ui_down") or event.is_action_pressed("move_down"):
		get_viewport().set_input_as_handled()
		_move(1)
	elif event.is_action_pressed("ui_left") or event.is_action_pressed("move_left"):
		get_viewport().set_input_as_handled()
		_cycle_difficulty(-1)
	elif event.is_action_pressed("ui_right") or event.is_action_pressed("move_right"):
		get_viewport().set_input_as_handled()
		_cycle_difficulty(1)
	elif event.is_action_pressed("ui_accept"):
		get_viewport().set_input_as_handled()
		_select()


func _on_reel_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed:
		match (event as InputEventMouseButton).button_index:
			MOUSE_BUTTON_LEFT:
				_select()
			MOUSE_BUTTON_WHEEL_UP:
				_move(-1)
			MOUSE_BUTTON_WHEEL_DOWN:
				_move(1)


func _move(step: int) -> void:
	if _spinning:
		return
	_spinning = true
	_machine.play("pull")
	_sfx.play("lever_pull", -6.0)
	var n := _options.size()
	var target_y := _strip.position.y - step * ICON_STEP
	var tween := create_tween()
	tween.tween_property(_strip, "position:y", target_y, SPIN_TIME).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	await tween.finished
	_sfx.play("reel_tick", -8.0)
	_selected = (_selected + step + n) % n
	_place_strip()  # snap back to the middle copy so the strip never runs out
	_update_name()
	_spinning = false


func _select() -> void:
	if _spinning:
		return
	var option: Dictionary = _options[_selected]
	_sfx.play("ui_confirm", -4.0)
	match option["id"]:
		"play":
			_play()
		"quit":
			get_tree().quit()
		_ when option.has("scene"):
			get_tree().change_scene_to_file(option["scene"])
		_:
			_show_message("%s: coming later" % option["name"])


func _play() -> void:
	GameState.hero_id = SaveData.selected_hero
	get_tree().change_scene_to_file(RUN_SCENE)


func _print_result() -> void:
	var r := GameState.last_result
	print("smoke result: won=%s time=%d kills=%d boons=%s jackpots=%s gained=%s save=%s" % [
		r["won"], r["time"], r["kills"], r["boons"], r["jackpots"], r["gained"],
		SaveData.hero(GameState.hero_id)])


## Balance runs (docs/plan_balance.md): the hero's strength for a smoke run. p0 = fresh (the smoke save
## starts empty); p1 = base weapon level 3 and Might + Vigor bought once (a few runs in);
## p2 = p1 plus a family line: add --smoke-line=<line> (the line is maxed; stand-in for "a family line").
func _smoke_profile(p: String) -> void:
	var hero := GameState.hero_id
	var weapon := String(GameData.hero(hero)["weapon"])
	if p == "p1" or p == "p2":
		SaveData.hero(hero)["skill_points"] = 30
		SaveData.coins = 1000
		for i in 2:
			Upgrades.level_up(hero, weapon)
		Upgrades.buy_buff("might")
		Upgrades.buy_buff("vigor")
	print("smoke profile=%s hero=%s %s level=%d bot=%s" % [p, hero, weapon, Upgrades.level(hero, weapon), GameState.autopilot_skill])
