class_name BoonSlot
extends RefCounted
## Rolls the boon slot's reels and turns them into choices (rules in data/boons.json "tune_reels").
## A choice is {"kind": "boon", "id": String, "multiplier": float} or {"kind": "jackpot", "id": String}.


## Returns {"reels": Array[String] of boon ids, "choices": Array[Dictionary]}.
static func roll() -> Dictionary:
	var data := GameData.file("boons")
	var tune: Dictionary = data["tune_reels"]
	var enhanced := float(data["reel_multipliers"]["two_matching"])
	var eligible: Array[String] = []
	for b: Dictionary in GameData.boons():
		if not GameState.boon_maxed(b["id"]):
			eligible.append(b["id"])
	var jackpots_left: Array[String] = []
	for j: Dictionary in GameData.jackpots():
		if not GameState.has_jackpot(j["id"]):
			jackpots_left.append(j["id"])
	if eligible.is_empty():
		return {"reels": [], "choices": []}

	var match_chance := float(tune["match_chance_per_luck"]) * GameState.mod("slot_luck")
	var reels: Array[String] = [eligible.pick_random()]
	for r in range(1, int(tune["reels"])):
		reels.append(reels[r - 1] if randf() < match_chance else eligible.pick_random())

	var counts: Dictionary = {}
	for id in reels:
		counts[id] = int(counts.get(id, 0)) + 1
	var choices: Array[Dictionary] = []
	var used: Array[String] = []
	for id: String in counts:
		var c: int = counts[id]
		if c >= 3 and not jackpots_left.is_empty():
			choices.append({"kind": "jackpot", "id": jackpots_left.pick_random()})
		else:
			choices.append({"kind": "boon", "id": id, "multiplier": enhanced if c >= 2 else 1.0})
		used.append(id)
	# Always offer 3 when enough boons are left: fill with random normal boons.
	var pool := eligible.filter(func(id: String) -> bool: return not used.has(id))
	pool.shuffle()
	var wanted := int(GameData.progression()["boon_slot"]["choices"])
	while choices.size() < wanted and not pool.is_empty():
		choices.append({"kind": "boon", "id": pool.pop_back(), "multiplier": 1.0})
	return {"reels": reels, "choices": choices}


static func apply(choice: Dictionary) -> void:
	if choice["kind"] == "jackpot":
		GameState.add_jackpot(choice["id"])
	else:
		GameState.add_boon(choice["id"], float(choice["multiplier"]))


## A short line for the TEMP picker until the boon cards are drawn.
static func describe(choice: Dictionary) -> String:
	if choice["kind"] == "jackpot":
		for j: Dictionary in GameData.jackpots():
			if j["id"] == choice["id"]:
				return "JACKPOT %s: %s" % [choice["id"], j["effect"]]
	var b := GameData.boon(choice["id"])
	var value := float(b["per_stack"]) * float(choice["multiplier"])
	var tag := " (enhanced x%s)" % choice["multiplier"] if float(choice["multiplier"]) > 1.0 else ""
	return "%s: %s %s%s  [%d/%d]" % [choice["id"], b["stat"], ("+" if value > 0.0 else "") + str(snappedf(value, 0.01)), tag,
		int(GameState.boon_stacks.get(choice["id"], 0)), int(b["max_stacks"])]
