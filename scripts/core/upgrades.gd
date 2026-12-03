class_name Upgrades
extends RefCounted
## Rules of the weapon tree and the permanent Upgrades (data/upgrades.json), on top of SaveData.
## Every "can_*" returns "" when allowed, otherwise the reason to show the player.


static func data() -> Dictionary:
	return GameData.file("upgrades")


static func parts(hero: String) -> Array:
	return data()["heroes"][hero]["parts"]


static func part(hero: String, id: String) -> Dictionary:
	for p: Dictionary in parts(hero):
		if p["id"] == id:
			return p
	return {}


## The hero's lines in order. A tree with a root part (the Poker Demon's card_throw in "deck") lists the
## root's line first; any number of lines works.
static func all_lines(hero: String) -> Array[String]:
	var h: Dictionary = data()["heroes"][hero]
	var out: Array[String] = []
	var root: String = h.get("root_line", "")
	if root != "" and not (h["lines"] as Array).has(root):
		out.append(root)
	for l: String in h["lines"]:
		out.append(l)
	return out


## The root's line ("" when the base weapon belongs to the first line, as in the first three heroes).
static func root_line(hero: String) -> String:
	return data()["heroes"][hero].get("root_line", "")


static func max_level() -> int:
	return int(data()["max_level"])


## The hero's saved tree, created on first use: every hero owns its starting part.
static func tree(hero: String) -> Dictionary:
	var h := SaveData.hero(hero)
	if not h.has("tree"):
		var first: String = parts(hero)[0]["id"]
		h["tree"] = {"parts": {first: _new_part()}, "active_line": parts(hero)[0]["line"], "tokens": {}, "tokens_given": []}
	return h["tree"]


static func _new_part() -> Dictionary:
	return {"level": 1, "cap": int(data()["start_cap"])}


static func owned(hero: String, id: String) -> bool:
	return tree(hero)["parts"].has(id)


static func state(hero: String, id: String) -> Dictionary:
	return tree(hero)["parts"].get(id, {})


static func level(hero: String, id: String) -> int:
	return int(state(hero, id).get("level", 0))


static func skill_points(hero: String) -> int:
	return int(SaveData.hero(hero)["skill_points"])


static func tokens(hero: String, family: String) -> int:
	return int(tree(hero)["tokens"].get(family, 0))


# --- Levels -------------------------------------------------------------------------------------

## What reaching level n (2..max) of a part adds: {"text": String, "stats": {stat: value}}.
static func level_effect(hero: String, id: String, n: int) -> Dictionary:
	var levels: Array = part(hero, id).get("levels", data()["default_levels"])
	var i := n - 2
	return levels[i] if i >= 0 and i < levels.size() else {"text": "", "stats": {}}


## What the game shows for reaching level n: the mechanic's name, or the stats with real numbers.
static func level_display(hero: String, id: String, n: int) -> String:
	var mech := GameData.mech(id, n)
	var fx := level_effect(hero, id, n)
	var stats_text := String(fx.get("stats_text", ""))
	if mech.has("display"):
		return mech["display"] + ("; " + stats_text if stats_text != "" else "")
	if stats_text != "":
		return stats_text
	return String(fx.get("text", ""))


static func can_level(hero: String, id: String) -> String:
	if not owned(hero, id):
		return "Not unlocked"
	var s := state(hero, id)
	if int(s["level"]) >= max_level():
		return "Max level"
	if int(s["level"]) >= int(s["cap"]):
		return "Level cap: raise it with materials"
	if skill_points(hero) < int(data()["tune_level_cost_sp"]):
		return "Needs a skill point"
	return ""


static func level_up(hero: String, id: String) -> void:
	if can_level(hero, id) != "":
		return
	var s := state(hero, id)
	SaveData.hero(hero)["skill_points"] = skill_points(hero) - int(data()["tune_level_cost_sp"])
	s["level"] = int(s["level"]) + 1
	_check_token(hero, id)
	SaveData.save()


static func can_raise_cap(hero: String, id: String) -> String:
	if not owned(hero, id):
		return "Not unlocked"
	if int(state(hero, id)["cap"]) >= max_level():
		return "Cap already raised"
	if SaveData.materials < int(part(hero, id)["tune_cap_materials"]):
		return "Needs %d materials" % int(part(hero, id)["tune_cap_materials"])
	return ""


static func raise_cap(hero: String, id: String) -> void:
	if can_raise_cap(hero, id) != "":
		return
	SaveData.materials -= int(part(hero, id)["tune_cap_materials"])
	state(hero, id)["cap"] = max_level()
	SaveData.save()


# --- Evolutions, subclasses, lines --------------------------------------------------------------

static func can_evolve(hero: String, id: String) -> String:
	var p := part(hero, id)
	if p.has("locked"):
		return p["locked"]
	if owned(hero, id):
		return "Owned"
	if not p.has("after"):
		return ""
	var before := part(hero, p["after"])
	if not owned(hero, p["after"]):
		return "Needs %s first" % before["name"]
	if level(hero, p["after"]) < max_level():
		return "Needs %s at level %d" % [before["name"], max_level()]
	if p.has("final_of"):
		# A final class: the family line and every subclass of the family at max level.
		for q: Dictionary in parts(hero):
			if q.get("subclass_of", "") == p["final_of"] and level(hero, q["id"]) < max_level():
				return "Needs %s at level %d" % [q["name"], max_level()]
	if skill_points(hero) < int(p["tune_evolve_sp"]):
		return "Needs %d skill points" % int(p["tune_evolve_sp"])
	if SaveData.materials < int(p["tune_evolve_materials"]):
		return "Needs %d materials" % int(p["tune_evolve_materials"])
	return ""


static func evolve(hero: String, id: String) -> void:
	if not part(hero, id).has("after") or can_evolve(hero, id) != "":
		return
	var p := part(hero, id)
	SaveData.hero(hero)["skill_points"] = skill_points(hero) - int(p["tune_evolve_sp"])
	SaveData.materials -= int(p["tune_evolve_materials"])
	tree(hero)["parts"][id] = _new_part()
	# Moving on along the line you are using keeps you on it; a new family becomes the active line.
	tree(hero)["active_line"] = p["line"]
	SaveData.save()


static func can_unlock_subclass(hero: String, id: String) -> String:
	var p := part(hero, id)
	if p.has("locked"):
		return p["locked"]
	if owned(hero, id):
		return "Owned"
	if tokens(hero, p["subclass_of"]) <= 0:
		return "Needs a %s token: max the %s line or a subclass" % [p["subclass_of"], p["subclass_of"]]
	return ""


static func unlock_subclass(hero: String, id: String) -> void:
	if can_unlock_subclass(hero, id) != "":
		return
	var family: String = part(hero, id)["subclass_of"]
	tree(hero)["tokens"][family] = tokens(hero, family) - 1
	tree(hero)["parts"][id] = _new_part()
	SaveData.save()


static func _check_token(hero: String, id: String) -> void:
	var p := part(hero, id)
	var given: Array = tree(hero)["tokens_given"]
	if p.has("gives_token") and level(hero, id) >= max_level() and not given.has(id):
		given.append(id)
		var family: String = p["gives_token"]
		tree(hero)["tokens"][family] = tokens(hero, family) + 1


static func lines_owned(hero: String) -> Array[String]:
	var out: Array[String] = []
	for p: Dictionary in parts(hero):
		if p.has("line") and owned(hero, p["id"]) and not out.has(p["line"]):
			out.append(p["line"])
	return out


static func active_line(hero: String) -> String:
	return tree(hero)["active_line"]


static func set_active_line(hero: String, line: String) -> void:
	if lines_owned(hero).has(line):
		tree(hero)["active_line"] = line
		SaveData.save()


# --- What a run uses ---------------------------------------------------------------------------

## The part the hero fights with: the furthest owned part of the active line.
static func current_part(hero: String) -> String:
	var line := active_line(hero)
	var best := ""
	var best_step := -1
	for p: Dictionary in parts(hero):
		if p.get("line", "") == line and owned(hero, p["id"]) and int(p["step"]) > best_step:
			best = p["id"]
			best_step = int(p["step"])
	return best


## The current part and every part it evolved from (their picked stats are baked in).
static func chain(hero: String) -> Array[String]:
	var out: Array[String] = []
	var id := current_part(hero)
	while id != "":
		out.append(id)
		id = part(hero, id).get("after", "")
	return out


static func has_part(hero: String, id: String) -> bool:
	return chain(hero).has(id)


## Summed level stats along the chain (levels reached in every part the weapon evolved through):
## {"damage": pct, "cooldown": pct, "size": pct, "speed": pct, "count": n, "pierce": n}.
static func weapon_bonus(hero: String) -> Dictionary:
	var out := {}
	for id in chain(hero):
		for n in range(2, level(hero, id) + 1):
			var stats: Dictionary = level_effect(hero, id, n)["stats"]
			for k: String in stats:
				out[k] = float(out.get(k, 0.0)) + float(stats[k])
	return out


## Stats one part gives at its current level.
static func part_stats(hero: String, id: String) -> Dictionary:
	var out := {}
	for n in range(2, level(hero, id) + 1):
		var stats: Dictionary = level_effect(hero, id, n)["stats"]
		for k: String in stats:
			out[k] = float(out.get(k, 0.0)) + float(stats[k])
	return out


## Every part that works in a run with its level: the weapon chain and the active family's subclasses.
static func run_levels(hero: String) -> Dictionary:
	var out := {}
	for id in chain(hero):
		out[id] = level(hero, id)
	for id: String in subclasses(hero):
		out[id] = level(hero, id)
	return out


## Owned subclasses of the active line's family, with their levels.
static func subclasses(hero: String) -> Dictionary:
	var out := {}
	var line := active_line(hero)
	for p: Dictionary in parts(hero):
		if p.get("subclass_of", "") == line and owned(hero, p["id"]):
			out[p["id"]] = level(hero, p["id"])
	return out


static func look(hero: String) -> String:
	var current := part(hero, current_part(hero))
	if current.has("look"):
		return current["look"]  # a final class has its own redesign
	return data()["heroes"][hero]["line_looks"].get(active_line(hero), hero)


# --- Permanent Upgrades (coins) ----------------------------------------------------------------

static func buff_tier(boon_id: String) -> int:
	return int(SaveData.buffs.get(boon_id, 0))


static func buff_cost(boon_id: String) -> int:
	var costs: Array = data()["buffs"]["tune_costs"]
	var t := buff_tier(boon_id)
	return int(costs[t]) if t < costs.size() else -1


static func can_buy_buff(boon_id: String) -> String:
	if buff_tier(boon_id) >= int(data()["buffs"]["tune_tiers"]):
		return "Max tier"
	if SaveData.coins < buff_cost(boon_id):
		return "Needs %d coins" % buff_cost(boon_id)
	return ""


static func buy_buff(boon_id: String) -> void:
	if can_buy_buff(boon_id) != "":
		return
	SaveData.coins -= buff_cost(boon_id)
	SaveData.buffs[boon_id] = buff_tier(boon_id) + 1
	SaveData.save()


## Stat mods from bought buffs, added at the start of every run.
static func buff_mods() -> Dictionary:
	var out := {}
	for id: String in data()["buffs"]["boons"]:
		var t := buff_tier(id)
		if t <= 0:
			continue
		var b := GameData.boon(id)
		out[b["stat"]] = float(out.get(b["stat"], 0.0)) + float(b["hub_per_tier"]) * t
	return out


## Test only: owns a line up to its end with every part (and the family's subclasses) at max level.
static func debug_max_line(hero: String, line: String) -> void:
	var t := tree(hero)
	var want: Array[String] = []
	var id := ""
	for p: Dictionary in parts(hero):
		if p.get("line", "") == line and not p.has("locked"):
			id = p["id"] if id == "" or int(p["step"]) > int(part(hero, id)["step"]) else id
	while id != "":
		want.append(id)
		id = part(hero, id).get("after", "")
	for p: Dictionary in parts(hero):
		if p.get("subclass_of", "") == line and not p.has("locked"):
			want.append(p["id"])
	for pid in want:
		t["parts"][pid] = {"level": max_level(), "cap": max_level()}
	t["active_line"] = line
