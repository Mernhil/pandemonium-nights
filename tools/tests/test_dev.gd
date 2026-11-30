extends Node
## Dev version check (uses the dev save):
##   godot --headless --path . res://tools/tests/test_dev.tscn -- --dev
## Switches the loadout to the Fire line with two subclasses and checks what a run would use.

var errors := 0


func check(cond: bool, what: String) -> void:
	if cond:
		print("ok   ", what)
	else:
		errors += 1
		push_error("FAIL: " + what)


func _ready() -> void:
	check(SaveData.is_dev() and SaveData.coins >= 99999, "dev save has everything")
	var screen: Node = (load("res://scenes/dev_loadout.tscn") as PackedScene).instantiate()
	add_child(screen)
	await get_tree().process_frame
	screen.set("_line", "fire")
	screen.set("_part", "fire_2")
	screen.set("_level", 4)
	var subs: Dictionary = screen.get("_subs")
	subs["fire_companion"] = 6
	subs["fire_barrage"] = 2
	subs["fire_zone"] = 0
	screen.call("_apply")
	GameState.start_run("mage")
	check(GameState.weapon_part == "fire_2", "fights with Fire II")
	check(GameState.lv("fire_2") == 4 and GameState.lv("fire_1") == 4 and GameState.lv("rune_bolt") == 4, "chain at level 4")
	check(GameState.lv("fire_companion") == 6 and GameState.lv("fire_barrage") == 2, "Phoenix 6, Meteors 2")
	check(GameState.lv("fire_zone") == 0, "Scorch off")
	check(Upgrades.look("mage") == "mage_fire", "Fire look")
	screen.set("_line", "necromancy")
	screen.set("_part", "necro_3")
	screen.set("_level", 6)
	subs["necro_doctor"] = 6
	screen.call("_apply")
	GameState.start_run("mage")
	check(GameState.weapon_part == "necro_3" and GameState.lv("necro_doctor") == 6 and GameState.lv("fire_companion") == 0, "switch to Necromancy III + Doctor")
	print("test_dev: %d errors" % errors)
	get_tree().quit(1 if errors else 0)
