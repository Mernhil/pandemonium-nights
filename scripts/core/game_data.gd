class_name GameData
extends RefCounted
## Read-only access to data/*.json. Files are parsed once and cached.


static var _cache: Dictionary = {}
static var district := ""  # set when a run starts: its own data files replace the defaults


static func file(name: String) -> Dictionary:
	if district != "" and name != "districts":
		name = String(file("districts")["districts"].get(district, {}).get("files", {}).get(name, name))
	if not _cache.has(name):
		var text := FileAccess.get_file_as_string("res://data/%s.json" % name)
		var parsed: Variant = JSON.parse_string(text)
		if not parsed is Dictionary:
			push_error("data/%s.json is missing or not a JSON object" % name)
			parsed = {}
		_cache[name] = parsed
	return _cache[name]


## The district being played (data/districts.json).
static func district_def() -> Dictionary:
	return file("districts")["districts"].get(district if district != "" else "ember_street", {})


static func hero(id: String) -> Dictionary:
	return file("heroes")["heroes"][id]


static func weapon(id: String) -> Dictionary:
	return file("weapons")["weapons"][id]


static func enemy(id: String) -> Dictionary:
	return file("enemies")["enemies"][id]


static func progression() -> Dictionary:
	return file("progression")


static func horde() -> Dictionary:
	return file("horde")


static func boss(id: String) -> Dictionary:
	return file("bosses")["bosses"][id]


static func pickups() -> Dictionary:
	return file("pickups")


static func decor() -> Dictionary:
	return file("decor")


## Numbers for a tree mechanic: mech("arcane_1", 3) -> {"display": ..., "tune_slow": 0.3}.
static func mech(part: String, level: int) -> Dictionary:
	return file("mechanics").get(part, {}).get(str(level), {})


static func jackpot(id: String) -> Dictionary:
	for j: Dictionary in jackpots():
		if j["id"] == id:
			return j
	return {}


static func boons() -> Array:
	return file("boons")["boons"]


static func boon(id: String) -> Dictionary:
	for b: Dictionary in boons():
		if b["id"] == id:
			return b
	return {}


static func jackpots() -> Array:
	return file("boons")["jackpots"]


static func sprite_frames(art_key: String) -> SpriteFrames:
	return load("res://art/%s/%s.tres" % [art_key, art_key]) as SpriteFrames


static func vec2(value: Variant) -> Vector2:
	var a: Array = value
	return Vector2(float(a[0]), float(a[1]))
