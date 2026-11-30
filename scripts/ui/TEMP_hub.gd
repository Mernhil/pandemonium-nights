extends Control
## TEMP stand-in hub (agreed with the user) until the slot-machine hub art exists:
## shows the hero, rank, XP, skill points, coins and the last run; Play starts a run.
## Headless smoke test: godot --headless --path . --fixed-fps 60 -- --smoke [--smoke-short] [--smoke-god]

const RUN_SCENE := "res://scenes/run.tscn"


func _ready() -> void:
	Controls.ensure()
	set_anchors_preset(Control.PRESET_FULL_RECT)
	var args := OS.get_cmdline_user_args()
	if args.has("--smoke"):
		if not GameState.last_result.is_empty():
			_print_result()
			if Shots.enabled():
				_build()
				for i in 3:
					await get_tree().process_frame
				await Shots.take(self, "hub_after_run")
			get_tree().quit()
			return
		GameState.autopilot = true
		GameState.god_mode = args.has("--smoke-god")
		_play.call_deferred()
		return
	_build()


func _build() -> void:
	var box := VBoxContainer.new()
	box.position = Vector2(220, 40)
	box.size = Vector2(300, 280)
	add_child(box)

	var title := Label.new()
	title.text = "Medieval Survivor (TEMP hub)"
	box.add_child(title)

	var hero := SaveData.hero(GameState.hero_id)
	var info := Label.new()
	info.add_theme_font_size_override("font_size", 8)
	var cap := SaveData.rank_cap()
	var rank := int(hero["rank"])
	var xp_line := "max rank" if rank >= cap else "XP %d / %d" % [hero["xp"], SaveData.xp_to_next(rank)]
	info.text = "%s  rank %d / %d\n%s\nSkill points %d\nCoins %d" % [
		GameState.hero_id, rank, cap, xp_line, hero["skill_points"], SaveData.coins]
	box.add_child(info)

	if not GameState.last_result.is_empty():
		var r := GameState.last_result
		var g: Dictionary = r["gained"]
		var last := Label.new()
		last.add_theme_font_size_override("font_size", 8)
		last.text = "Last run: %s at %02d:%02d, %d kills
+%d rank XP%s, +%d ranks, +%d skill points
+%d coins, +%d materials, +%d boss coins" % [
			"boss beaten" if r["won"] else "died",
			int(r["time"]) / 60, int(r["time"]) % 60, r["kills"],
			g["xp"], " (catch-up x2)" if g["catch_up"] else "", g["ranks"], g["skill_points"],
			g["coins"], g["materials"], g["boss_coins"]]
		box.add_child(last)

	var play := Button.new()
	play.text = "Play"
	play.pressed.connect(_play)
	box.add_child(play)
	if OS.is_debug_build():
		var keys := Label.new()
		keys.add_theme_font_size_override("font_size", 8)
		keys.modulate = Color(1, 1, 1, 0.6)
		keys.text = "Test keys in a run:
F1 boss now  F2 boon slot  F3 god mode
F4 +1 minute  F5 back to hub"
		box.add_child(keys)

	var quit := Button.new()
	quit.text = "Quit"
	quit.pressed.connect(get_tree().quit)
	box.add_child(quit)
	play.grab_focus()

	var sprite := AnimatedSprite2D.new()
	sprite.sprite_frames = GameData.sprite_frames(GameData.hero(GameState.hero_id)["art"])
	sprite.offset = Vector2(0, -17)
	sprite.position = Vector2(160, 120)
	sprite.scale = Vector2(2, 2)
	sprite.play("idle")
	add_child(sprite)


func _play() -> void:
	get_tree().change_scene_to_file(RUN_SCENE)


func _print_result() -> void:
	var r := GameState.last_result
	print("smoke result: won=%s time=%d kills=%d boons=%s jackpots=%s gained=%s save=%s" % [
		r["won"], r["time"], r["kills"], r["boons"], r["jackpots"], r["gained"],
		SaveData.hero(GameState.hero_id)])
