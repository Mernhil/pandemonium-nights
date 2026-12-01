extends Node
## Persistent progression: hero ranks, rank XP, skill points, coins. Saved to user://save.json
## (Steam Cloud later, through the Platform wrapper).

var path: String = "user://save.json"

var heroes: Dictionary = {}  # hero id -> {"rank": int, "xp": float, "skill_points": int}
var coins: int = 0
var materials: int = 0
var boss_coins: int = 0
var levels_beaten: Array = []
var buffs: Dictionary = {}  # boon id -> tier bought with coins
var difficulty: String = "normal"
var owned_heroes: Array = []  # heroes you can play (others are won on the hero slot machine)
var selected_hero: String = "mage"
var fragments: int = 0  # hero fragments from losing hero spins
var dev_district: String = "ember_street"  # dev version only: which district a run plays (vaulted ones too)
# Settings are shared by every save (real, dev) and kept in their own file.
const SETTINGS_PATH := "user://settings.json"
var settings: Dictionary = {"master": 1.0, "frequent": 1.0, "combat": 1.0, "boss": 1.0, "moments": 1.0, "ui": 1.0, "fullscreen": false}


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.has("--dev"):
		path = "user://save_dev.json"  # the dev version: its own save, everything unlocked
	elif args.has("--smoke") or args.has("--test"):
		path = "user://save_smoke.json"  # smoke runs and tests never touch the real save
		if FileAccess.file_exists(path):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	load_save()
	for h: String in GameData.file("heroes")["tune_starting_heroes"]:
		if not owned_heroes.has(h):
			owned_heroes.append(h)
	if not owned_heroes.has(selected_hero):
		selected_hero = owned_heroes[0]
	_load_settings()
	if args.has("--dev"):
		_unlock_everything()


func is_dev() -> bool:
	return OS.get_cmdline_user_args().has("--dev")


## Dev version: plenty of everything, every level beaten, every part owned at max level
## (the dev loadout screen then picks what a run uses).
func _unlock_everything() -> void:
	coins = maxi(coins, 99999)
	materials = maxi(materials, 9999)
	boss_coins = maxi(boss_coins, 99)
	for lv in ["haunted_meadow", "ember_street"]:
		if not levels_beaten.has(lv):
			levels_beaten.append(lv)
	for id: String in GameData.file("heroes")["order"]:
		if not owned_heroes.has(id):
			owned_heroes.append(id)
		var h := hero(id)
		h["rank"] = maxi(int(h["rank"]), rank_cap())
		h["skill_points"] = maxi(int(h["skill_points"]), 999)
		var first_time := not h.has("tree")
		var t := Upgrades.tree(id)
		if first_time:
			var trunk: String = Upgrades.parts(id)[0]["line"]
			for p: Dictionary in Upgrades.parts(id):
				if not p.has("locked") and p.get("line", "") == trunk and not p.has("final_of"):
					t["parts"][p["id"]] = {"level": Upgrades.max_level(), "cap": Upgrades.max_level()}
	save()


func hero(id: String) -> Dictionary:
	if not heroes.has(id):
		heroes[id] = {"rank": 1, "xp": 0.0, "skill_points": 0}
	return heroes[id]


func rank_cap() -> int:
	var rule: Dictionary = GameData.progression()["hero_rank"]
	return int(rule["rank_cap_start"]) + int(rule["tune_rank_cap_per_new_level_beaten"]) * levels_beaten.size()


func xp_to_next(rank: int) -> float:
	var curve: Dictionary = GameData.progression()["hero_rank"]["tune_xp_to_next_rank"]
	return roundf(float(curve["base"]) * pow(float(curve["growth"]), rank - 1))


func highest_rank() -> int:
	var best := 1
	for id: String in heroes:
		best = maxi(best, int(heroes[id]["rank"]))
	return best


## Adds a finished run's rewards. r: hero, level, won, rank_xp, coins, materials, boss_coins.
## Returns what was gained, for the hub to show.
func add_run_result(r: Dictionary) -> Dictionary:
	var prog := GameData.progression()
	var rule: Dictionary = prog["hero_rank"]
	var h := hero(r["hero"])
	var xp := float(r["rank_xp"])
	var catch_up := int(h["rank"]) < highest_rank()
	if catch_up:
		xp *= float(rule["catch_up_xp_multiplier"])
	var first_win := bool(r["won"]) and not levels_beaten.has(r["level"])
	if first_win:
		levels_beaten.append(r["level"])  # raises the rank cap for every hero
	h["xp"] = float(h["xp"]) + xp
	var ranks := 0
	while int(h["rank"]) < rank_cap() and float(h["xp"]) >= xp_to_next(int(h["rank"])):
		h["xp"] = float(h["xp"]) - xp_to_next(int(h["rank"]))
		h["rank"] = int(h["rank"]) + 1
		ranks += 1
	var points := ranks * int(rule["skill_points_per_rank"])
	var mats := int(r["materials"])
	points += int(r.get("field_slots", 0)) * int(prog["field_slots"]["reward"]["skill_points"])
	if bool(r["won"]):
		# The boss's guaranteed field slot.
		var slot: Dictionary = prog["field_slots"]["reward"]
		points += int(slot["skill_points"])
		mats += int(slot["tune_materials"])
	h["skill_points"] = int(h["skill_points"]) + points
	coins += int(r["coins"])
	materials += mats
	boss_coins += int(r["boss_coins"])
	save()
	return {"xp": xp, "catch_up": catch_up, "ranks": ranks, "skill_points": points, "coins": int(r["coins"]),
		"materials": mats, "boss_coins": int(r["boss_coins"]), "first_win": first_win}


func save() -> void:
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f == null:
		push_error("cannot write %s" % path)
		return
	f.store_string(JSON.stringify({"heroes": heroes, "coins": coins, "materials": materials, "boss_coins": boss_coins, "levels_beaten": levels_beaten, "buffs": buffs, "difficulty": difficulty, "owned_heroes": owned_heroes, "selected_hero": selected_hero, "fragments": fragments, "dev_district": dev_district}, "\t"))


func load_save() -> void:
	if not FileAccess.file_exists(path):
		return
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if parsed is Dictionary:
		heroes = parsed.get("heroes", {})
		coins = int(parsed.get("coins", 0))
		materials = int(parsed.get("materials", 0))
		boss_coins = int(parsed.get("boss_coins", 0))
		levels_beaten = parsed.get("levels_beaten", [])
		buffs = parsed.get("buffs", {})
		difficulty = parsed.get("difficulty", "normal")
		owned_heroes = parsed.get("owned_heroes", [])
		selected_hero = parsed.get("selected_hero", "mage")
		dev_district = parsed.get("dev_district", "ember_street")
		fragments = int(parsed.get("fragments", 0))


func _load_settings() -> void:
	if FileAccess.file_exists(SETTINGS_PATH):
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(SETTINGS_PATH))
		if parsed is Dictionary:
			for k: String in parsed:
				settings[k] = parsed[k]
	apply_settings()


func save_settings() -> void:
	var f := FileAccess.open(SETTINGS_PATH, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(settings, "	"))
	apply_settings()


func apply_settings() -> void:
	if DisplayServer.get_name() == "headless":
		return
	var mode := DisplayServer.WINDOW_MODE_FULLSCREEN if bool(settings.get("fullscreen", false)) else DisplayServer.WINDOW_MODE_WINDOWED
	if DisplayServer.window_get_mode() != mode:
		DisplayServer.window_set_mode(mode)


## Volume factor 0..1 for a sound category, master included.
func volume(category: String) -> float:
	return float(settings.get("master", 1.0)) * float(settings.get(category, 1.0))
