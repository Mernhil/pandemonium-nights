class_name ServiceStaff
extends Node2D
## The Demon Butler's Service line (form: companions). Imp servants are the weapon; the pool host
## (a HellfirePool with auto_cast off) keeps the fire they leave behind.
##   Service I    imps run to enemies and every 3rd hit leaves a small pool; L3 hits burn; L6 fallen imps leave a pool
##   Service II   imps throw burning plates; L3 plates bounce once; L6 a killing plate shatters into shards
##   Service III  the Infernal Banquet: a fire ring round a table, imps inside hit harder; L6 the table explodes
##   Footman      a big imp blocks and burns; L3 taunts; L5 stuns; L6 enemies it passes catch fire
##   Sommelier    bottles of burning wine lobbed in arcs; L5 puddles; L6 every 4th throw is a vintage
##   Valet        you blink away from the crowd leaving fire; L3 fire at both ends; L6 1 s untouchable
##   Lord of the Manor (final) L1 +2 imps; L3 imps carry bottles; L5 the footman lays the banquet; L6 dinner bell

const IMP_POOL_EVERY := 3  # every 3rd imp hit leaves a small pool ("carry your fire")

var combat: Combat
var minions: Minions
var pools: HellfirePool
var ground_layer: Node2D
var _imp_hits: Dictionary = {}  # Minion -> hits
var _imp_respawns: Array[float] = []
var _plate_left: Dictionary = {}  # Minion -> seconds to next plate
var _bottle_left: Dictionary = {}  # Minion -> seconds to next bottle (Lord L3)
var _plates: Array[Dictionary] = []  # {pos, vel, sprite, left, bounced, mult}
var _bottles: Array[Dictionary] = []  # {from, to, t, sprite, mult, r}
var _banquet: Dictionary = {}
var _banquet_left := 3.0
var _banquet_tick := 0.0
var _footman: Minions.Minion
var _footman_left := 0.5
var _footman_tick := 0.0
var _somm_left := 1.5
var _somm_throws := 0
var _valet_left := 3.0
var _bell_left := 6.0
var _bell_time := 0.0


func _m(part: String, level: int, key: String) -> float:
	return float(GameData.mech(part, level)[key])


func _ready() -> void:
	z_index = 6
	minions.minion_died.connect(_on_minion_died)
	minions.minion_hit.connect(_on_minion_hit)
	for i in _imp_target():
		_summon_imp(combat.player.position + Vector2.from_angle(TAU * i / 3.0) * 20.0)


func _process(delta: float) -> void:
	_tick_imps(delta)
	if GameState.has("service_2"):
		_tick_plates(delta)
	if GameState.has("service_3"):
		_tick_banquet(delta)
	if GameState.has("service_footman"):
		_tick_footman(delta)
	if GameState.has("service_sommelier"):
		_somm_left -= delta
		if _somm_left <= 0.0:
			_somm_left = _m("service_sommelier", 1, "tune_every") * GameState.spct("service_sommelier", "cooldown") * GameState.pct("cooldown_pct")
			_sommelier_throw()
	_tick_bottles(delta)
	if GameState.has("service_valet"):
		_valet_left -= delta
		if _valet_left <= 0.0 and combat.enemies.query_circle(combat.player.position, 40.0).size() >= 2:
			_valet_left = _m("service_valet", 1, "tune_every") * GameState.spct("service_valet", "cooldown") * GameState.pct("cooldown_pct")
			_blink()
	if GameState.has("service_final", 6):
		_tick_bell(delta)


# --- Imps (Service I) -----------------------------------------------------------------------

func _imp_target() -> int:
	var n := int(_m("service_1", 1, "tune_imps")) + GameState.weapon_add("count")
	if GameState.has("service_final"):
		n += int(_m("service_final", 1, "tune_extra_imps"))
	return n


func _imp_damage() -> float:
	var d := _m("service_1", 1, "tune_damage") * GameState.weapon_pct("damage") * GameState.weapon_pct("minion_damage")
	if GameState.has("service_final"):
		d *= GameState.spct("service_final", "damage")
	return d


func _summon_imp(at: Vector2) -> void:
	var p := "service_1"
	var def := {"art": "summon_imp", "ground_offset": [0, -10], "tune_speed": _m(p, 1, "tune_speed") * GameState.weapon_pct("minion_speed"),
		"tune_radius": _m(p, 1, "tune_radius"), "tune_reach": _m(p, 1, "tune_reach")}
	var hp := _m(p, 1, "tune_health") * GameState.weapon_pct("minion_health")
	if GameState.has("service_final"):
		hp *= GameState.spct("service_final", "minion_health")
	var m := minions.summon_custom("imp", def, combat.enemies.free_spot(at, true), hp, _imp_damage(), _m(p, 1, "tune_attack_every"), 0.0)
	_imp_hits[m] = 0
	_plate_left[m] = randf() * _m("service_2", 1, "tune_every")
	_bottle_left[m] = randf() * _m("service_final", 3, "tune_every")


func _imps() -> Array[Minions.Minion]:
	var out: Array[Minions.Minion] = []
	for m in minions.active:
		if m.kind == "imp" and not m.dying:
			out.append(m)
	return out


func _tick_imps(delta: float) -> void:
	for i in range(_imp_respawns.size() - 1, -1, -1):
		_imp_respawns[i] -= delta
		if _imp_respawns[i] <= 0.0:
			_imp_respawns.remove_at(i)
			_summon_imp(combat.player.position + Vector2(randf_range(-20, 20), randf_range(-12, 12)))
	# A dinner bell or a banquet changes what an imp hits for; recompute every frame (cheap: a few imps).
	var base := _imp_damage()
	for m in _imps():
		var k := 1.0
		if not _banquet.is_empty() and m.pos.distance_to(_banquet["pos"]) <= float(_banquet["r"]):
			k += _m("service_3", 1, "tune_imp_bonus")
		if _bell_time > 0.0:
			k += _m("service_final", 6, "tune_bonus")
		m.damage = base * k
		if GameState.has("service_2"):
			_plate_left[m] = float(_plate_left.get(m, 0.0)) - delta
			if float(_plate_left[m]) <= 0.0:
				_plate_left[m] = _m("service_2", 1, "tune_every") * GameState.pct("cooldown_pct")
				_throw_plate(m)
		if GameState.has("service_final", 3):
			_bottle_left[m] = float(_bottle_left.get(m, 0.0)) - delta
			if float(_bottle_left[m]) <= 0.0:
				_bottle_left[m] = _m("service_final", 3, "tune_every")
				var t := combat.enemies.nearest(m.pos, _m("service_sommelier", 1, "tune_range"))
				if t:
					_lob(m.pos, t.pos, 1.0)


func _on_minion_hit(m: Minions.Minion, e: EnemyManager.Enemy) -> void:
	if m.kind == "imp":
		if GameState.has("service_1", 3):
			combat.burn(e, _m("service_1", 3, "tune_burn_dps") * GameState.weapon_pct("damage"), _m("service_1", 3, "tune_burn_time"), "imp")
		_imp_hits[m] = int(_imp_hits.get(m, 0)) + 1
		if int(_imp_hits[m]) % IMP_POOL_EVERY == 0:
			pools.open_pool(e.pos, 0.5, 1.5, 0.8, 0)
	elif m == _footman and GameState.has("service_footman", 5) and not e.dying:
		e.stun_left = maxf(e.stun_left, _m("service_footman", 5, "tune_stun"))


func _on_minion_died(m: Minions.Minion) -> void:
	if m.kind == "imp":
		_imp_hits.erase(m)
		_plate_left.erase(m)
		_bottle_left.erase(m)
		_imp_respawns.append(_m("service_1", 1, "tune_respawn"))
		if GameState.has("service_1", 6):
			pools.open_pool(m.pos, _m("service_1", 6, "tune_scale"), _m("service_1", 6, "tune_life"), 1.0, 0)
	elif m == _footman:
		_drop_taunt(m)
		_footman = null
		_footman_left = _m("service_footman", 1, "tune_revive")


# --- Plates (Service II) --------------------------------------------------------------------

func _throw_plate(m: Minions.Minion) -> void:
	var t := combat.enemies.nearest(m.pos, _m("service_2", 1, "tune_range"))
	if t:
		_plate(m.pos + Vector2(0, -10), t.center(), 1.0, false)


func _plate(from: Vector2, to: Vector2, mult: float, bounced: bool) -> void:
	var s := combat.sprite(GameData.sized("fx_plate", 0.6 if mult < 1.0 else 1.0), from, self, 0)  # drawn at that size
	var speed := _m("service_2", 1, "tune_speed") * GameState.weapon_pct("speed")
	_plates.append({"pos": from, "vel": (to - from).normalized() * speed, "sprite": s, "left": 1.2, "bounced": bounced, "mult": mult})


func _tick_plates(delta: float) -> void:
	for i in range(_plates.size() - 1, -1, -1):
		var p := _plates[i]
		p["pos"] = (p["pos"] as Vector2) + (p["vel"] as Vector2) * delta
		p["left"] = float(p["left"]) - delta
		var s: AnimatedSprite2D = p["sprite"]
		s.position = p["pos"]
		var hit_one: EnemyManager.Enemy = null
		for e in combat.enemies.query_circle((p["pos"] as Vector2) + Vector2(0, 8), 9.0):
			hit_one = e
			break
		if hit_one == null and float(p["left"]) > 0.0:
			continue
		_plates.remove_at(i)
		s.queue_free()
		if hit_one == null:
			continue
		var dmg := _m("service_2", 1, "tune_damage") * GameState.weapon_pct("plate_damage") * GameState.weapon_pct("damage") * float(p["mult"])
		var killed := combat.hit(hit_one, dmg, "plate", "fx_plate_shatter", true)
		if GameState.has("service_2", 3) and not p["bounced"] and float(p["mult"]) >= 1.0:
			var next := combat.enemies.nearest(hit_one.pos, 80.0, [hit_one])
			if next:
				_plate(p["pos"], next.center(), 1.0, true)
		if killed and GameState.has("service_2", 6) and float(p["mult"]) >= 1.0:
			var n := int(_m("service_2", 6, "tune_shards"))
			for k in n:
				var dir := Vector2.from_angle(TAU * k / n + randf() * 0.5)
				_plate(p["pos"], (p["pos"] as Vector2) + dir * 50.0, _m("service_2", 6, "tune_ratio"), true)


# --- The Infernal Banquet (Service III) -----------------------------------------------------

func _tick_banquet(delta: float) -> void:
	if _banquet.is_empty():
		_banquet_left -= delta
		if _banquet_left <= 0.0:
			_banquet_left = _m("service_3", 1, "tune_every") * GameState.weapon_pct("cooldown") * GameState.pct("cooldown_pct")
			var at := combat.enemies.densest(combat.player.position, 160.0, 40.0)
			if GameState.has("service_final", 5) and _footman != null:
				at = _footman.pos
			if at != Vector2.INF:
				_lay_banquet(at)
		return
	_banquet["left"] = float(_banquet["left"]) - delta
	var ring: AnimatedSprite2D = _banquet["ring"]
	ring.modulate.a = clampf(float(_banquet["left"]) * 2.0, 0.0, 1.0)
	if float(_banquet["left"]) <= 0.0:
		if GameState.has("service_3", 6):
			var r := float(_banquet["r"])
			combat.area(_banquet["pos"], r, _m("service_3", 6, "tune_damage") * GameState.weapon_pct("damage"), "banquet", "fx_wine_explosion", combat.fx.fit("fx_wine_explosion", r), true)
			combat.sfx.play("mage_fire_explosion", -10.0)
		ring.queue_free()
		(_banquet["table"] as Node).queue_free()
		_banquet = {}
		return
	_banquet_tick -= delta
	if _banquet_tick <= 0.0:
		_banquet_tick = 0.25
		var dps := _m("service_3", 1, "tune_dps") * GameState.weapon_pct("ring_damage") * GameState.weapon_pct("damage")
		for e in combat.enemies.query_circle(_banquet["pos"], float(_banquet["r"])):
			combat.hit(e, dps * 0.25, "banquet", "", true, false)


func _lay_banquet(at: Vector2) -> void:
	var r := _m("service_3", 1, "tune_radius") * GameState.weapon_pct("size") * GameState.pct("area_pct")
	var ring := combat.sprite(GameData.sized("evo_banquet_ring", r / 48.0), at, ground_layer, 0)  # drawn at that size
	var table := Sprite2D.new()
	table.texture = load("res://art/props/fx_banquet_table.png")
	table.offset = Vector2(0, -11)  # 40x26, ground (20, 24)
	table.position = at
	add_child(table)
	_banquet = {"pos": at, "r": r, "left": _m("service_3", 1, "tune_life"), "ring": ring, "table": table}
	combat.sfx.play("demon_hellfire", -8.0)


# --- Footman --------------------------------------------------------------------------------

func _tick_footman(delta: float) -> void:
	var p := "service_footman"
	if _footman == null:
		_footman_left -= delta
		if _footman_left <= 0.0:
			var def := {"art": "summon_footman", "ground_offset": [0, -17], "tune_speed": _m(p, 1, "tune_speed"),
				"tune_radius": _m(p, 1, "tune_radius"), "tune_reach": _m(p, 1, "tune_reach")}
			_footman = minions.summon_custom("footman", def, combat.enemies.free_spot(combat.player.position + Vector2(-24, 0)),
				_m(p, 1, "tune_health") * GameState.spct(p, "health"), _m(p, 1, "tune_damage") * GameState.spct(p, "damage"),
				_m(p, 1, "tune_attack_every") / GameState.spct(p, "attack_speed"), GameState.sstat(p, "defense"))
			if GameState.has(p, 3):
				combat.enemies.taunts.append({"node": _footman.sprite, "radius": _m(p, 3, "tune_taunt")})
		return
	if GameState.has(p, 6):
		_footman_tick -= delta
		if _footman_tick <= 0.0:
			_footman_tick = 0.25
			for e in combat.enemies.query_circle(_footman.pos, _footman.radius + 8.0):
				combat.burn(e, _m(p, 6, "tune_burn_dps") * GameState.spct(p, "damage"), _m(p, 6, "tune_burn_time"), "footman")


func _drop_taunt(m: Minions.Minion) -> void:
	for i in range(combat.enemies.taunts.size() - 1, -1, -1):
		if combat.enemies.taunts[i]["node"] == m.sprite:
			combat.enemies.taunts.remove_at(i)


# --- Sommelier ------------------------------------------------------------------------------

func _sommelier_throw() -> void:
	var p := "service_sommelier"
	var near := combat.enemies.in_range(combat.player.position, _m(p, 1, "tune_range"))
	if near.is_empty():
		return
	near.shuffle()
	_somm_throws += 1
	var vintage := GameState.has(p, 6) and _somm_throws % int(_m(p, 6, "tune_every")) == 0
	for i in mini(int(_m(p, 1, "tune_count")) + int(GameState.sstat(p, "count")), near.size()):
		_lob(combat.player.position + Vector2(0, -16), near[i].pos, _m(p, 6, "tune_mult") if vintage and i == 0 else 1.0)
	combat.player.play_attack()


func _lob(from: Vector2, to: Vector2, mult: float) -> void:
	var s := combat.sprite(GameData.sized("fx_wine_bottle", 1.5 if mult > 1.0 else 1.0), from, self, 2)  # drawn at that size
	_bottles.append({"from": from, "to": to, "t": 0.0, "sprite": s, "mult": mult})


func _tick_bottles(delta: float) -> void:
	var p := "service_sommelier"
	for i in range(_bottles.size() - 1, -1, -1):
		var b := _bottles[i]
		b["t"] = float(b["t"]) + delta / _m(p, 1, "tune_flight")
		var t := clampf(float(b["t"]), 0.0, 1.0)
		var s: AnimatedSprite2D = b["sprite"]
		s.position = (b["from"] as Vector2).lerp(b["to"], t) + Vector2(0, -60.0 * 4.0 * t * (1.0 - t))
		if t < 1.0:
			continue
		_bottles.remove_at(i)
		s.queue_free()
		var mult := float(b["mult"])
		var r := _m(p, 1, "tune_radius") * GameState.spct(p, "size") * GameState.pct("area_pct") * (1.5 if mult > 1.0 else 1.0)
		combat.area(b["to"], r, _m(p, 1, "tune_damage") * GameState.spct(p, "damage") * mult, "bottle", "fx_wine_explosion", combat.fx.fit("fx_wine_explosion", r), true)
		combat.sfx.play("mage_flask_shatter", -12.0)
		if GameState.has(p, 5):
			pools.open_pool(b["to"], _m(p, 5, "tune_scale") * (1.5 if mult > 1.0 else 1.0), _m(p, 5, "tune_life"), 1.0, 0)


# --- Valet ----------------------------------------------------------------------------------

func _blink() -> void:
	var p := "service_valet"
	var player := combat.player
	var from := player.position
	var crowd := combat.enemies.densest(from, 80.0, 30.0)
	var away := (from - crowd).normalized() if crowd != Vector2.INF and crowd != from else Vector2.from_angle(randf() * TAU)
	var dist := _m(p, 1, "tune_distance") * GameState.spct(p, "distance")
	var to := from
	for step in 8:  # short steps so walls stop the blink like they stop walking
		to = player.world_map.slide(to, away * dist / 8.0) if player.world_map else to + away * dist / 8.0
	combat.fx.play("fx_valet_blink", from + Vector2(0, -12))
	player.position = to
	combat.fx.play("fx_valet_blink", to + Vector2(0, -12))
	combat.fx.play("fx_blink", from + Vector2(0, -16))
	combat.fx.play("fx_blink", to + Vector2(0, -16))
	var dmg := GameState.spct(p, "damage")
	pools.open_pool(from, _m(p, 1, "tune_scale"), _m(p, 1, "tune_life"), dmg, 0)
	if GameState.has(p, 3):
		pools.open_pool(to, _m(p, 1, "tune_scale"), _m(p, 1, "tune_life"), dmg, 0)
	if GameState.has(p, 6):
		player.ghost = true
		get_tree().create_timer(_m(p, 6, "tune_time")).timeout.connect(func() -> void: player.ghost = false)


# --- Lord of the Manor: dinner bell ---------------------------------------------------------

func _tick_bell(delta: float) -> void:
	_bell_time = maxf(0.0, _bell_time - delta)
	_bell_left -= delta
	if _bell_left > 0.0:
		return
	_bell_left = _m("service_final", 6, "tune_every")
	var target := combat.enemies.nearest(combat.player.position, 200.0)
	if target == null:
		return
	# Prefer the toughest enemy in reach: élites and bosses first.
	for e in combat.enemies.in_range(combat.player.position, 200.0):
		if e.max_hp > target.max_hp:
			target = e
	_bell_time = _m("service_final", 6, "tune_time")
	combat.fx.play("fx_bell_strike", target.center())
	var bell := combat.sprite("fx_bell", combat.player.position + Vector2(0, -40), self, 3)
	get_tree().create_timer(1.2).timeout.connect(bell.queue_free)
	for m in minions.active:
		if not m.dying:
			m.target = target
			m.target_serial = target.serial
			m.retarget_left = _bell_time
