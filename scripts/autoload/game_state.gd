extends Node
## The current run: time, kills, loot and the boons taken. Reset by start_run().

signal kills_changed(kills: int)
signal boons_changed
signal xp_changed

var hero_id: String = "mage"  # set from SaveData.selected_hero when a run starts
var time: float = 0.0
var kills: int = 0
var rank_xp: float = 0.0
var coins: float = 0.0
var materials: float = 0.0
var boss_coins: int = 0
var field_slots: int = 0  # field slots opened this run: +1 skill point each when the run ends
var difficulty: String = "normal"
var district: String = "ember_street"  # data/districts.json; the dev version can pick a vaulted one
var cursed: bool = false  # cursed altar taken: tougher enemies, double materials
var boon_stacks: Dictionary = {}  # boon id -> stacks taken
var jackpots: Array[String] = []
var mods: Dictionary = {}  # stat id -> summed value (e.g. "damage_pct" -> 20.0)
var next_boon_at: int = 0
var boon_slots_opened: int = 0
var last_result: Dictionary = {}  # filled when a run ends, read by the hub
var weapon_part: String = ""  # tree part the hero fights with this run
var weapon_bonus: Dictionary = {}  # level stats baked along the tree
var subclasses: Dictionary = {}  # owned subclasses of the active family -> level
var levels: Dictionary = {}  # every tree part working this run -> level
var part_stats: Dictionary = {}  # part id -> its own summed level stats
var autopilot: bool = false  # headless smoke test: the hero moves and picks boons by itself
var autopilot_skill := "novice"  # smoke bot: "novice" circles; "decent" keeps away from crowds (docs/plan_balance.md)
var god_mode: bool = false  # smoke test only: the hero takes no damage


func start_run(hero: String) -> void:
	hero_id = hero
	time = 0.0
	kills = 0
	rank_xp = 0.0
	coins = 0.0
	materials = 0.0
	boss_coins = 0
	field_slots = 0
	cursed = false
	difficulty = SaveData.difficulty if available_difficulties().has(SaveData.difficulty) else "normal"
	district = _pick_district()
	GameData.district = district
	boon_stacks = {}
	jackpots = []
	mods = Upgrades.buff_mods()  # permanent Upgrades bought with coins
	weapon_part = Upgrades.current_part(hero)
	weapon_bonus = Upgrades.weapon_bonus(hero)
	subclasses = Upgrades.subclasses(hero)
	levels = Upgrades.run_levels(hero)
	part_stats = {}
	for id: String in levels:
		part_stats[id] = Upgrades.part_stats(hero, id)
	boon_slots_opened = 0
	next_boon_at = int(GameData.progression()["boon_slot"]["first_after_kills"])


func mod(stat: String) -> float:
	return float(mods.get(stat, 0.0))


## Weapon multiplier from tree level stats: weapon_pct("damage") -> 1.25 after one damage pick.
func weapon_pct(stat: String) -> float:
	return 1.0 + float(weapon_bonus.get(stat, 0.0)) / 100.0


## Tree level reached by a part this run (0 = not working this run).
func lv(part: String) -> int:
	return int(levels.get(part, 0))


func has(part: String, level := 1) -> bool:
	return lv(part) >= level


## A subclass's own stat: sstat("necro_doctor", "health") -> summed percent / count.
func sstat(part: String, key: String) -> float:
	return float(part_stats.get(part, {}).get(key, 0.0))


func spct(part: String, key: String) -> float:
	return 1.0 + sstat(part, key) / 100.0


func weapon_add(stat: String) -> int:
	return int(weapon_bonus.get(stat, 0.0))


func pct(stat: String) -> float:
	## Multiplier for a percentage stat: 20 -> 1.2.
	return 1.0 + mod(stat) / 100.0


func has_jackpot(id: String) -> bool:
	return jackpots.has(id)


func boon_maxed(id: String) -> bool:
	return int(boon_stacks.get(id, 0)) >= int(GameData.boon(id)["max_stacks"])


func add_boon(id: String, multiplier: float) -> void:
	var b := GameData.boon(id)
	boon_stacks[id] = int(boon_stacks.get(id, 0)) + 1
	var stat: String = b["stat"]
	mods[stat] = mod(stat) + float(b["per_stack"]) * multiplier
	boons_changed.emit()


func add_jackpot(id: String) -> void:
	jackpots.append(id)
	var tune: Dictionary = GameData.file("boons")["tune_jackpots"].get(id, {})
	if id == "glass_cannon":
		mods["damage_pct"] = mod("damage_pct") + float(tune["damage_pct"])
		mods["max_health_pct"] = mod("max_health_pct") + float(tune["max_health_pct"])
	boons_changed.emit()


func register_kill() -> void:
	kills += 1
	kills_changed.emit(kills)


## Pickups call these; boons scale what is collected.
func add_rank_xp(value: float) -> void:
	rank_xp += value * pct("rank_xp_pct") * diff("tune_rewards")
	xp_changed.emit()


func add_coins(value: float) -> void:
	coins += value * pct("loot_pct") * diff("tune_rewards")


func add_materials(value: float) -> void:
	var curse := float(GameData.file("events")["pois"]["cursed_altar"]["tune_materials_mult"]) if cursed else 1.0
	materials += value * pct("loot_pct") * curse * diff("tune_rewards")


## Adds stat mods for a while (shrine buffs); the run removes them with remove_mods.
func add_mods(extra: Dictionary) -> void:
	for k: String in extra:
		mods[k] = mod(k) + float(extra[k])
	boons_changed.emit()


func remove_mods(extra: Dictionary) -> void:
	for k: String in extra:
		mods[k] = mod(k) - float(extra[k])
	boons_changed.emit()


func enemy_health_mult() -> float:
	var curse := float(GameData.file("events")["pois"]["cursed_altar"]["tune_enemy_health_mult"]) if cursed else 1.0
	return curse * diff("tune_health")


## A number of this run's difficulty tier (data/difficulty.json): diff("tune_health") -> 2.5 on Hard.
func diff(key: String) -> float:
	return float(GameData.file("difficulty")["tiers"][difficulty].get(key, 1.0))


## Tiers the player may pick: unlocked by beating the level on the tier before (dev: all).
func available_difficulties() -> Array[String]:
	var out: Array[String] = []
	var d := GameData.file("difficulty")
	for id: String in d["order"]:
		var level := String(GameData.file("districts")["districts"][_pick_district()]["level"])
		var unlock: String = String(d["tiers"][id]["unlock"]).replace("{level}", level)
		if unlock == "" or SaveData.levels_beaten.has(unlock) or SaveData.is_dev():
			out.append(id)
	return out


func boon_slot_due() -> bool:
	return kills >= next_boon_at


func open_boon_slot() -> void:
	boon_slots_opened += 1
	var rule: Dictionary = GameData.progression()["boon_slot"]
	# Gaps grow: 50, then 75, 100, ... (each gap is 25 more than the last).
	next_boon_at += int(rule["first_after_kills"]) + int(rule["each_next_adds_kills"]) * boon_slots_opened


## Ember Street unless the dev version (or a smoke test: --smoke-district=meadow) picks another.
func _pick_district() -> String:
	var all: Dictionary = GameData.file("districts")["districts"]
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--smoke-district=") and all.has(a.get_slice("=", 1)):
			return a.get_slice("=", 1)
	if SaveData.is_dev() and all.has(SaveData.dev_district):
		return SaveData.dev_district
	return String(GameData.file("districts")["order"][0])
