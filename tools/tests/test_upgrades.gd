extends Node
## Headless check of the weapon tree and Upgrades rules on a throwaway save:
##   godot --headless --path . res://tools/tests/test_upgrades.tscn -- --smoke
## (--smoke makes SaveData use user://save_smoke.json.) Exit code 1 on failure.

var errors := 0


func check(cond: bool, what: String) -> void:
	if not cond:
		errors += 1
		push_error("FAIL: " + what)
	else:
		print("ok   ", what)


func _ready() -> void:
	var save: Node = SaveData
	var h: Dictionary = save.hero("mage")
	h["skill_points"] = 40
	save.materials = 60
	save.coins = 2000
	check(Upgrades.current_part("mage") == "rune_bolt", "starts with Rune Bolt")
	check(Upgrades.can_level("mage", "rune_bolt") == "", "can level Rune Bolt")
	Upgrades.level_up("mage", "rune_bolt")
	Upgrades.level_up("mage", "rune_bolt")
	check(Upgrades.level("mage", "rune_bolt") == 3, "Rune Bolt level 3")
	check(Upgrades.can_level("mage", "rune_bolt") != "", "level cap 3 blocks level 4")
	check(Upgrades.can_evolve("mage", "arcane_1") != "", "cannot evolve before level 6")
	Upgrades.raise_cap("mage", "rune_bolt")
	for i in 3:
		Upgrades.level_up("mage", "rune_bolt")
	check(Upgrades.level("mage", "rune_bolt") == 6, "Rune Bolt level 6 after cap raise")
	var bonus := Upgrades.weapon_bonus("mage")
	check(float(bonus.get("damage", 0)) > 0.0, "level stats reach the weapon bonus %s" % bonus)
	check(Upgrades.can_evolve("mage", "arcane_1") == "", "can evolve into Arcane I")
	Upgrades.evolve("mage", "arcane_1")
	check(Upgrades.current_part("mage") == "arcane_1", "fights with Arcane I")
	check(Array(Upgrades.chain("mage")) == ["arcane_1", "rune_bolt"], "chain keeps Rune Bolt stats")
	Upgrades.raise_cap("mage", "arcane_1")
	for i in 5:
		Upgrades.level_up("mage", "arcane_1")
	check(Upgrades.can_evolve("mage", "fire_1") == "", "Arcane I at 6 opens Fire I")
	Upgrades.evolve("mage", "fire_1")
	check(Upgrades.active_line("mage") == "fire" and Upgrades.current_part("mage") == "fire_1", "Fire I is the active line")
	check(Upgrades.look("mage") == "mage_fire", "Fire looks like mage_fire")
	Upgrades.set_active_line("mage", "arcane")
	check(Upgrades.current_part("mage") == "arcane_1", "switch back to the Arcane line")
	check(Upgrades.can_unlock_subclass("mage", "fire_companion") != "", "no token yet")
	check(Upgrades.can_evolve("mage", "necro_1") != "", "Necromancy locked")
	var before: int = save.coins
	Upgrades.buy_buff("might")
	check(Upgrades.buff_tier("might") == 1 and save.coins == before - 50, "buy Might tier 1 for 50")
	check(float(Upgrades.buff_mods().get("damage_pct", 0)) > 0.0, "buff reaches run mods")
	print("test_upgrades: %d errors" % errors)
	get_tree().quit(1 if errors else 0)
