class_name EventDirector
extends Node
## Map events (data/events.json, all five decided 30 Nov 2026):
##   points of interest that appear around the hero: Nest (survive a mega horde), Elite arena
##   (an élite with modifiers), Cursed altar (tougher enemies, double materials), Shrine (a strong
##   buff that wakes a wave); timed events every ~90 s (crow storm, closing ring, élite pack);
##   élite modifiers (fast, armored, splitting, summoner, burning); field slots as rewards.

signal banner(text: String, color: Color)

const POI_KINDS := ["nest", "elite_arena", "cursed_altar", "shrine"]

var run: Node
var player: Player
var enemies: EnemyManager
var director: HordeDirector
var decor: Decor
var pickups: Pickups
var sfx: SfxPlayer
var world: Node2D
var ground_layer: Node2D
var world_map: WorldMap
var def: Dictionary
var pois: Array[Dictionary] = []  # {kind, pos, state, ...}; read by the HUD arrows
var _poi_left := 0.0
var _timed_left := 0.0
var _affixed: Dictionary = {}  # Enemy -> {serial, affixes: Array[String], summon_left, burn_left, no_slot}
var _patches: Array[Dictionary] = []  # burning élite trail
var _buff: Dictionary = {}  # {mods, left}
var _next_id := 0


func setup() -> void:
	def = GameData.file("events")
	_poi_left = float(def["pois"]["tune_first_after"])
	_timed_left = float(def["timed"]["tune_first_after"])
	enemies.enemy_killed.connect(_on_killed)
	enemies.enemy_released.connect(_on_released)


func stop() -> void:
	set_process(false)
	for p in pois:
		p["state"] = "done"


func _process(delta: float) -> void:
	_poi_left -= delta
	if _poi_left <= 0.0:
		_poi_left = float(def["pois"]["tune_every"])
		if _active_pois() < int(def["pois"]["tune_max_active"]):
			_place_poi()
	_timed_left -= delta
	if _timed_left <= 0.0:
		_timed_left = float(def["timed"]["tune_every"])
		_timed_event()
	for p in pois:
		_tick_poi(p, delta)
	_tick_affixes(delta)
	_tick_patches(delta)
	if not _buff.is_empty():
		_buff["left"] = float(_buff["left"]) - delta
		if float(_buff["left"]) <= 0.0:
			GameState.remove_mods(_buff["mods"])
			_buff = {}
			banner.emit("The shrine's blessing fades", Color(0.7, 0.9, 1.0))


func _on_released(e: EnemyManager.Enemy) -> void:
	if _affixed.has(e):
		for a: Node in _affixed[e].get("auras", []):
			a.queue_free()
		_affixed.erase(e)


func _active_pois() -> int:
	var n := 0
	for p in pois:
		if p["state"] == "waiting":
			n += 1
	return n


func _color(kind: String) -> Color:
	var c: Array = def["pois"][kind]["color"]
	return Color(c[0], c[1], c[2])


# --- Points of interest ---------------------------------------------------------------------

func _place_poi() -> void:
	var kind := _pick(def["pois"]["weights"])
	var dist: Array = def["pois"]["tune_distance"]
	var at := Vector2.ZERO
	if world_map != null:
		at = world_map.spot_for(kind, player.position, float(dist[0]), float(dist[1]) + 250.0)
	for attempt in (0 if world_map != null else 12):
		var ahead := player.velocity.normalized() if player.velocity != Vector2.ZERO else Vector2.from_angle(randf() * TAU)
		at = player.position + ahead.rotated(randf_range(-1.4, 1.4)) * randf_range(float(dist[0]), float(dist[1]))
		var clear := true
		for p in pois:
			if (p["pos"] as Vector2).distance_to(at) < 220.0:
				clear = false
		if clear:
			break
	at = at.round()
	_next_id += 1
	var p := {"id": _next_id, "kind": kind, "pos": at, "state": "waiting", "color": _color(kind), "name": def["pois"][kind]["name"]}
	match kind:
		"nest":
			var props: Array = def["pois"]["nest"]["decor"]
			if def["pois"]["nest"].has("center"):
				decor.place(def["pois"]["nest"]["center"], at)
			for i in 9:
				decor.place(props[i % props.size()], (at + Vector2.from_angle(TAU * i / 9.0 + randf()) * randf_range(20, 56)).round())
		"elite_arena":
			var a: Dictionary = def["pois"]["elite_arena"]
			var ring: Array = a["ring"]
			var n := int(a["tune_stones"])
			for i in n:
				decor.place(ring[i % ring.size()], (at + Vector2.from_angle(TAU * i / n) * float(a["tune_ring_radius"])).round())
		"cursed_altar", "shrine":
			var s := AnimatedSprite2D.new()
			s.sprite_frames = GameData.sprite_frames(String(def["pois"][kind].get("art", "prop_" + kind)))
			s.offset = Vector2(0, -18)  # 32x40, ground (16, 38)
			s.position = at
			world.add_child(s)
			s.play("idle")
			p["node"] = s
	pois.append(p)
	banner.emit("%s nearby" % p["name"], p["color"])


func _tick_poi(p: Dictionary, delta: float) -> void:
	var near := player.position.distance_to(p["pos"]) <= float(def["pois"]["tune_trigger_radius"])
	match p["state"]:
		"waiting":
			if player.position.distance_to(p["pos"]) > 1100.0:
				p["state"] = "done"  # left far behind: let it go
			elif near or (GameState.autopilot and player.position.distance_to(p["pos"]) < 400.0):
				_start_poi(p)
		"running":
			if p["kind"] == "nest":
				p["left"] = float(p["left"]) - delta
				p["wave_left"] = float(p["wave_left"]) - delta
				if float(p["wave_left"]) <= 0.0:
					var n: Dictionary = def["pois"]["nest"]
					p["wave_left"] = float(n["tune_survive"]) / float(n["tune_waves"])
					_ring_wave(p["pos"], _scaled(n, int(n["tune_wave_size_max"])), float(n["tune_ring_radius"]), n["weights"])
				if float(p["left"]) <= 0.0:
					p["state"] = "done"
					banner.emit("Nest cleared!", p["color"])
					_drop_field_slot(p["pos"])


func _start_poi(p: Dictionary) -> void:
	p["state"] = "running"
	match p["kind"]:
		"nest":
			var n: Dictionary = def["pois"]["nest"]
			p["left"] = float(n["tune_survive"])
			p["wave_left"] = 0.0
			var fx := AnimatedSprite2D.new()
			fx.sprite_frames = GameData.sprite_frames("fx_nest_awaken")
			fx.offset = Vector2(0, -6)  # 64x32, ground centre (32, 22)
			fx.position = p["pos"]
			ground_layer.add_child(fx)
			fx.animation_finished.connect(fx.queue_free)
			fx.play("default")
			banner.emit("Nest awakened: survive %d s!" % int(n["tune_survive"]), p["color"])
		"elite_arena":
			var a: Dictionary = def["pois"]["elite_arena"]
			var count: Array = a["tune_affixes"]
			var e := spawn_elite(p["pos"], float(a["tune_health_mult"]), randi_range(int(count[0]), int(count[1])), false)
			_affixed[e]["arena"] = p
			banner.emit("Elite arena: %s" % _affix_names(e), p["color"])
		"cursed_altar":
			p["state"] = "done"
			GameState.cursed = true
			(p["node"] as AnimatedSprite2D).play("used")
			sfx.play("boss_telegraph", -4.0)
			banner.emit("Cursed! Enemies +25% health, materials x2", p["color"])
		"shrine":
			p["state"] = "done"
			var s: Dictionary = def["pois"]["shrine"]
			var buffs: Dictionary = s["buffs"]
			var id: String = buffs.keys().pick_random()
			_buff = {"mods": buffs[id]["mods"], "left": float(s["tune_duration"])}
			GameState.add_mods(_buff["mods"])
			(p["node"] as AnimatedSprite2D).play("used")
			sfx.play("slot_jackpot", -6.0)
			_ring_wave(p["pos"], _scaled(s, 40), 220.0, GameData.district_def()["altar_wave"])
			banner.emit("%s for %d s" % [buffs[id]["name"], int(s["tune_duration"])], p["color"])


func _drop_field_slot(at: Vector2) -> void:
	var slot := FieldSlot.new()
	slot.player = player
	slot.sfx = sfx
	slot.position = at
	world.add_child(slot)


# --- Élites and modifiers -------------------------------------------------------------------

## An élite with random modifiers. no_slot: it does not drop a field slot (packs, split children).
func spawn_elite(at: Vector2, health_mult: float, n_affixes: int, no_slot: bool) -> EnemyManager.Enemy:
	var e := enemies.spawn(String(GameData.district_def()["elite"]), at, director.health_multiplier() * health_mult)
	var all: Array = def["affixes"].keys()
	all.shuffle()
	var chosen: Array[String] = []
	for i in mini(n_affixes, all.size()):
		chosen.append(all[i])
	_affixed[e] = {"serial": e.serial, "affixes": chosen, "summon_left": 2.0, "burn_left": 0.0, "no_slot": no_slot, "auras": []}
	_apply_affixes(e, chosen)
	# Modifier auras above the head, side by side.
	for i in chosen.size():
		var aura := AnimatedSprite2D.new()
		aura.sprite_frames = GameData.sprite_frames("fx_elite_" + String(def["affixes"][chosen[i]]["aura"]))
		aura.z_index = 9
		aura.play("default")
		run.add_child(aura)
		(_affixed[e]["auras"] as Array).append(aura)
	return e


func _apply_affixes(e: EnemyManager.Enemy, affixes: Array[String]) -> void:
	var tint := Color.WHITE
	for id in affixes:
		var a: Dictionary = def["affixes"][id]
		var c: Array = a["tint"]
		tint = tint * Color(c[0], c[1], c[2])
		match id:
			"fast":
				e.speed *= float(a["tune_speed_mult"])
			"armored":
				e.damage_taken = float(a["tune_damage_taken"])
	e.tint = tint


func _affix_names(e: EnemyManager.Enemy) -> String:
	var names: PackedStringArray = []
	for id: String in _affixed[e]["affixes"]:
		names.append(def["affixes"][id]["name"])
	return ", ".join(names)


func _tick_affixes(delta: float) -> void:
	for e: EnemyManager.Enemy in _affixed.keys():
		var info: Dictionary = _affixed[e]
		var auras: Array = info.get("auras", [])
		if e.dying or e.serial != int(info["serial"]):
			for a: Node in auras:
				a.queue_free()
			auras.clear()
			continue
		for i in auras.size():
			(auras[i] as Node2D).position = e.pos + Vector2((i - (auras.size() - 1) / 2.0) * 16.0, -60.0)
		var affixes: Array = info["affixes"]
		if affixes.has("summoner"):
			info["summon_left"] = float(info["summon_left"]) - delta
			if float(info["summon_left"]) <= 0.0:
				var a: Dictionary = def["affixes"]["summoner"]
				info["summon_left"] = float(a["tune_every"])
				for i in int(a["tune_crows"]):
					enemies.spawn(String(GameData.district_def()["flock"]), e.pos + Vector2(randf_range(-12, 12), randf_range(-8, 8)), director.health_multiplier())
		if affixes.has("burning"):
			info["burn_left"] = float(info["burn_left"]) - delta
			if float(info["burn_left"]) <= 0.0:
				var b: Dictionary = def["affixes"]["burning"]
				info["burn_left"] = float(b["tune_every"])
				var s := AnimatedSprite2D.new()
				s.sprite_frames = GameData.sprite_frames("fx_boss_fire_patch")
				s.position = e.pos
				ground_layer.add_child(s)
				s.play("default")
				_patches.append({"pos": e.pos, "left": float(b["tune_life"]), "sprite": s})


func _tick_patches(delta: float) -> void:
	if _patches.is_empty():
		return
	var b: Dictionary = def["affixes"]["burning"]
	var r := GameData.vec2(b["tune_radii"])
	for i in range(_patches.size() - 1, -1, -1):
		var p := _patches[i]
		p["left"] = float(p["left"]) - delta
		var s: AnimatedSprite2D = p["sprite"]
		s.modulate.a = clampf(float(p["left"]), 0.0, 1.0)
		if float(p["left"]) <= 0.0:
			s.queue_free()
			_patches.remove_at(i)
			continue
		var d := player.position - (p["pos"] as Vector2)
		if (d.x * d.x) / (r.x * r.x) + (d.y * d.y) / (r.y * r.y) <= 1.0:
			player.take_damage(float(b["tune_damage"]))


func _on_killed(e: EnemyManager.Enemy) -> void:
	if e.controlled or not e.def.get("elite", false):
		return
	var info: Dictionary = _affixed.get(e, {})
	if not info.is_empty() and info["affixes"].has("splitting"):
		var a: Dictionary = def["affixes"]["splitting"]
		for i in int(a["tune_children"]):
			var child := enemies.spawn(String(GameData.district_def()["elite"]), e.pos + Vector2(randf_range(-16, 16), randf_range(-8, 8)), 1.0)
			child.max_hp = e.max_hp * float(a["tune_child_health"])
			child.hp = child.max_hp
			child.sprite.scale = Vector2.ONE * 0.75
			child.tint = e.tint
			_affixed[child] = {"serial": child.serial, "affixes": [] as Array[String], "summon_left": 99.0, "burn_left": 99.0, "no_slot": true}
	if not info.is_empty() and info.has("arena"):
		var p: Dictionary = info["arena"]
		p["state"] = "done"
		banner.emit("Arena cleared!", p["color"])
		pickups.spawn("coin", float(def["pois"]["elite_arena"]["tune_coins"]), e.pos)
	# Élites drop field slots (design), except pack members and split children.
	if info.is_empty() or not info["no_slot"]:
		_drop_field_slot(e.pos.round())


# --- Timed events ---------------------------------------------------------------------------

func _timed_event() -> void:
	var events: Dictionary = def["timed"]["events"]
	var id: String = events.keys().pick_random()
	var ev: Dictionary = events[id]
	banner.emit(ev["name"] + "!", Color(1, 0.8, 0.4))
	sfx.play("boss_telegraph", -8.0)
	match id:
		"crow_storm":
			for i in int(ev["tune_flocks"]):
				director.spawn_flock_at(randf() * TAU)
		"closing_ring":
			_ring_wave(player.position, int(ev["tune_count"]), float(ev["tune_radius"]), {ev["enemy"]: 1})
		"elite_pack":
			for i in int(ev["tune_count"]):
				spawn_elite(player.position + Vector2.from_angle(randf() * TAU) * enemies.spawn_distance, 1.0, 1, true)


## Wave size that grows with the run: start + per_minute x minutes, up to cap.
func _scaled(d: Dictionary, cap: int) -> int:
	return mini(cap, int(d["tune_wave_size_start"]) + int(float(d["tune_wave_size_per_minute"]) * GameState.time / 60.0))


## Enemies spaced evenly on a ring around a point (they close in on the hero).
func _ring_wave(center: Vector2, count: int, radius: float, weights: Dictionary) -> void:
	var start := randf() * TAU
	for i in count:
		var id := _pick(weights)
		enemies.spawn(id, center + Vector2.from_angle(start + TAU * i / count) * radius, director.health_multiplier())


func _pick(weights: Dictionary) -> String:
	var total := 0.0
	for k: String in weights:
		total += float(weights[k])
	var r := randf() * total
	for k: String in weights:
		r -= float(weights[k])
		if r <= 0.0:
			return k
	return weights.keys()[0]
