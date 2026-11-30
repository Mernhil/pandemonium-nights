extends Node
## Persistent progression: hero ranks, rank XP, skill points, coins. Saved to user://save.json
## (Steam Cloud later, through the Platform wrapper).

var path: String = "user://save.json"

var heroes: Dictionary = {}  # hero id -> {"rank": int, "xp": float, "skill_points": int}
var coins: int = 0
var levels_beaten: Array = []


func _ready() -> void:
	if OS.get_cmdline_user_args().has("--smoke"):
		path = "user://save_smoke.json"  # the smoke test never touches the real save
		if FileAccess.file_exists(path):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	load_save()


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


## Adds a finished run's rewards. Returns what was gained, for the hub to show.
func add_run_result(hero_id: String, rank_xp: float, run_coins: int) -> Dictionary:
	var rule: Dictionary = GameData.progression()["hero_rank"]
	var h := hero(hero_id)
	var xp := rank_xp
	var catch_up := int(h["rank"]) < highest_rank()
	if catch_up:
		xp *= float(rule["catch_up_xp_multiplier"])
	h["xp"] = float(h["xp"]) + xp
	var ranks := 0
	while int(h["rank"]) < rank_cap() and float(h["xp"]) >= xp_to_next(int(h["rank"])):
		h["xp"] = float(h["xp"]) - xp_to_next(int(h["rank"]))
		h["rank"] = int(h["rank"]) + 1
		ranks += 1
	var points := ranks * int(rule["skill_points_per_rank"])
	h["skill_points"] = int(h["skill_points"]) + points
	coins += run_coins
	save()
	return {"xp": xp, "catch_up": catch_up, "ranks": ranks, "skill_points": points, "coins": run_coins}


func save() -> void:
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f == null:
		push_error("cannot write %s" % path)
		return
	f.store_string(JSON.stringify({"heroes": heroes, "coins": coins, "levels_beaten": levels_beaten}, "\t"))


func load_save() -> void:
	if not FileAccess.file_exists(path):
		return
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if parsed is Dictionary:
		heroes = parsed.get("heroes", {})
		coins = int(parsed.get("coins", 0))
		levels_beaten = parsed.get("levels_beaten", [])
