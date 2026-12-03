extends Node
## Headless check of the weapon tree and Upgrades rules on a throwaway save:
##   godot --headless --path . res://tools/tests/test_upgrades.tscn -- --test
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
	_test_four_lines_and_root()
	_test_not_built_parts()
	print("test_upgrades: %d errors" % errors)
	get_tree().quit(1 if errors else 0)


## Fixture: the Poker Demon's tree (a root part in its own line + 4 full lines) with every part buildable.
func _test_four_lines_and_root() -> void:
	var heroes: Dictionary = Upgrades.data()["heroes"]
	var fx: Dictionary = (heroes["poker_demon"] as Dictionary).duplicate(true)
	for p: Dictionary in fx["parts"]:
		p.erase("locked")
	heroes["test_four"] = fx
	var h: Dictionary = SaveData.hero("test_four")
	h["skill_points"] = 200
	SaveData.materials = 500
	check(Array(Upgrades.all_lines("test_four")) == ["deck", "spades", "hearts", "diamonds", "clubs"], "root line + 4 lines")
	check(Upgrades.current_part("test_four") == "card_throw" and Upgrades.active_line("test_four") == "deck", "starts with the root")
	_max_part("test_four", "card_throw")
	check(Upgrades.can_evolve("test_four", "spades_1") == "" and Upgrades.can_evolve("test_four", "hearts_1") == "", "root opens Spades and Hearts")
	Upgrades.evolve("test_four", "hearts_1")
	check(Upgrades.active_line("test_four") == "hearts" and Array(Upgrades.chain("test_four")) == ["hearts_1", "card_throw"], "Hearts chain keeps the root")
	_max_part("test_four", "hearts_1")
	check(Upgrades.can_evolve("test_four", "clubs_1") == "", "Hearts I opens Clubs")
	Upgrades.evolve("test_four", "clubs_1")
	check(Array(Upgrades.chain("test_four")) == ["clubs_1", "hearts_1", "card_throw"], "Clubs chain through Hearts")
	Upgrades.set_active_line("test_four", "deck")
	check(Upgrades.current_part("test_four") == "card_throw", "back to the bare root")
	Upgrades.debug_max_line("test_four", "spades")
	check(Upgrades.current_part("test_four") == "spades_final" and Upgrades.level("test_four", "spades_shadow") == 6
		and Array(Upgrades.chain("test_four")) == ["spades_final", "spades_3", "spades_2", "spades_1", "card_throw"],
		"max Spades line: final, subclasses, chain to the root")
	Upgrades.tree("test_four")["parts"].erase("spades_final")
	check(Upgrades.can_evolve("test_four", "spades_final") == "", "Spades final opens with line + subclasses at max")
	Upgrades.tree("test_four")["parts"].erase("spades_cardsharp")
	check(Upgrades.can_evolve("test_four", "spades_final") != "", "Spades final needs every subclass")
	SaveData.heroes.erase("test_four")
	heroes.erase("test_four")


## Parts imported before their code exists can never be owned, and the old trees play as before.
func _test_not_built_parts() -> void:
	check(Upgrades.part("poker_demon", "spades_1").get("locked", "") == "Not built yet", "Poker suits are not built yet")
	check(Upgrades.can_evolve("poker_demon", "spades_1") == "Not built yet", "cannot evolve into an unbuilt part")
	for id in ["arcane_runesmith", "arcane_final"]:
		check(Upgrades.part("mage", id).has("locked"), "%s not built yet" % id)
	check(Upgrades.can_unlock_subclass("mage", "arcane_tomes") == "Not built yet", "cannot unlock an unbuilt subclass")
	check(Array(Upgrades.all_lines("mage")) == ["arcane", "fire", "necromancy"], "Mage lines unchanged")
	Upgrades.debug_max_line("mage", "arcane")
	check(Upgrades.current_part("mage") == "arcane_3" and not Upgrades.owned("mage", "arcane_final")
		and not Upgrades.owned("mage", "arcane_blink"), "maxing Arcane skips unbuilt parts")
	check(Upgrades.data()["heroes"]["paladin"]["hook"]["name"] == "Faith", "hooks are data")


func _max_part(hero: String, id: String) -> void:
	Upgrades.tree(hero)["parts"][id] = {"level": Upgrades.max_level(), "cap": Upgrades.max_level()}
