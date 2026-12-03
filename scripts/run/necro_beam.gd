class_name NecroBeam
extends Node2D
## The Necromancy line weapon (form: beam). Green rays lock onto enemies and tick damage.
##   Necro I    L3 enemies the beam kills rise as minions; L5 +2 rays; L6 more minions per kill
##   Necro II   a kill opens a magic circle that summons 2 skeletons and a brute; L3 +2 rays;
##              L6 enemies in the circle are slowed and weakened
##   Necro III  the circle pops: eats weak enemies (minions from what it ate), hurts strong ones;
##              L3 adds a bigger minion; L6 a pop that eats 5+ pops again (up to 3 times)
## Chain stats convert: count -> rays, pierce -> ray length, speed -> tick rate, size -> ray width.

const MUZZLE := Vector2(0, -18)
const SEGMENT := 16.0
const CIRCLE_OFFSET_POP := Vector2(0, -8)  # fx_necro_circle_pop: 64x80, ground centre (32, 48)
const EAT_OFFSET := Vector2(0, -16)  # fx_necro_eat: 32x64, ground (16, 48)

var combat: Combat
var player: Player
var enemies: EnemyManager
var minions: Minions
var ground_layer: Node2D
var def: Dictionary
var lich: LichKing

var _rays: Array[Dictionary] = []  # {target, serial, root: Node2D, segments: Array, hit: AnimatedSprite2D}
var _tick_left := 0.0
var _beaming := false  # a ray was on last frame
var _circle_left := 0.0
var _circles: Array[Dictionary] = []  # {pos, left, sprite, pops}
var _eaten_bank := 0.0


func setup(weapon_id: String) -> void:
	def = GameData.weapon(weapon_id)
	z_index = 4
	enemies.enemy_killed.connect(_on_killed)


func _m(part: String, level: int, key: String) -> float:
	return float(GameData.mech(part, level)[key])


func _ray_count() -> int:
	return 1 + GameState.weapon_add("rays") + GameState.weapon_add("count") + int(GameState.mod("count"))


func _range() -> float:
	return _m("necro_1", 1, "tune_range") * (1.0 + 0.2 * GameState.weapon_add("pierce"))


func _process(delta: float) -> void:
	_retarget()
	_draw_rays()
	_tick_left -= delta
	var tick := _m("necro_1", 1, "tune_tick") / (GameState.weapon_pct("speed") * GameState.weapon_pct("tick_rate"))
	tick *= GameState.pct("cooldown_pct") * GameState.weapon_pct("cooldown")
	if _tick_left <= 0.0:
		_tick_left = tick
		var dps := _m("necro_1", 1, "tune_dps") * GameState.weapon_pct("damage")
		for r in _rays:
			var e: EnemyManager.Enemy = r["target"]
			if e != null and not e.dying:
				combat.hit(e, dps * tick, "beam", "", false, false)
	# The beam is continuous: raise the staff once when it starts, then walk/idle as usual (user, 3 Dec 2026).
	if not _rays.is_empty() and not _beaming:
		player.play_attack()
	_beaming = not _rays.is_empty()
	_circle_left -= delta
	_tick_circles(delta)


# --- Rays -----------------------------------------------------------------------------------

func _retarget() -> void:
	var want := _ray_count()
	var origin := player.staff_tip()
	var taken: Array = []
	for r in _rays:
		var e: EnemyManager.Enemy = r["target"]
		if e == null or e.dying or e.serial != int(r["serial"]) or origin.distance_to(e.center()) > _range() * 1.1:
			r["target"] = null
		else:
			taken.append(e)
	while _rays.size() < want:
		_rays.append(_new_ray())
	while _rays.size() > want:
		var r: Dictionary = _rays.pop_back()
		(r["root"] as Node).queue_free()
	for r in _rays:
		if r["target"] == null:
			var e := enemies.nearest(origin, _range(), taken)
			r["target"] = e
			r["serial"] = e.serial if e else 0
			if e:
				taken.append(e)


func _new_ray() -> Dictionary:
	var root := Node2D.new()
	add_child(root)
	var hit := AnimatedSprite2D.new()
	hit.sprite_frames = GameData.sprite_frames("fx_necro_beam_hit")
	hit.play("default")
	add_child(hit)
	return {"target": null, "serial": 0, "root": root, "segments": [], "hit": hit}


func _draw_rays() -> void:
	var origin := player.staff_tip()
	var width := sqrt(GameState.weapon_pct("size"))
	for r in _rays:
		var root: Node2D = r["root"]
		var hit: AnimatedSprite2D = r["hit"]
		var e: EnemyManager.Enemy = r["target"]
		if e == null:
			root.visible = false
			hit.visible = false
			continue
		var to := e.center() - origin
		var n := int(ceil(to.length() / SEGMENT))
		var segs: Array = r["segments"]
		var frames := GameData.sprite_frames(GameData.sized("fx_necro_beam", width))  # drawn at that width
		while segs.size() < n:
			var s := AnimatedSprite2D.new()
			s.sprite_frames = frames
			s.centered = false
			s.offset = Vector2(0, -6)  # centre-left origin
			s.play("default")
			root.add_child(s)
			segs.append(s)
		for i in segs.size():
			var s: AnimatedSprite2D = segs[i]
			s.visible = i < n
			if s.sprite_frames != frames:
				s.sprite_frames = frames
				s.play("default")
			s.position = Vector2(minf(i * SEGMENT, maxf(0.0, to.length() - SEGMENT)), 0)  # never stretched
		root.visible = true
		root.position = origin
		root.rotation = to.angle()
		root.scale = Vector2.ONE  # drawn at its width (GameData.sized), segments end at the target
		hit.visible = true
		hit.position = e.center()


# --- Kills: minions and circles -------------------------------------------------------------

func _on_killed(e: EnemyManager.Enemy) -> void:
	if e.controlled:
		return
	if e.last_source == "beam" and GameState.has("necro_1", 3):
		var n := int(_m("necro_1", 3, "tune_minions_per_kill")) + GameState.weapon_add("minions_per_kill")
		for i in n:
			minions.summon("skeleton", e.pos + Vector2(randf_range(-6, 6), randf_range(-4, 4)))
	if GameState.has("necro_2") and _circle_left <= 0.0 and e.last_source != "eaten":
		_circle_left = _m("necro_2", 1, "tune_cooldown") * GameState.weapon_pct("circle_cooldown")
		_open_circle(e.pos, 0)


func _circle_radius() -> float:
	return _m("necro_2", 1, "tune_radius") * GameState.weapon_pct("circle_area") * GameState.pct("area_pct")


func _open_circle(at: Vector2, pops: int) -> void:
	var k := _circle_radius() / 32.0
	var s := combat.sprite("fx_necro_circle_open", at, ground_layer, 0)
	s.scale = Vector2.ONE * k
	s.animation_finished.connect(func() -> void:
		s.sprite_frames = GameData.sprite_frames("fx_necro_circle")
		s.play("default"))
	_circles.append({"pos": at, "left": _m("necro_2", 1, "tune_life"), "sprite": s, "pops": pops})
	combat.sfx.play("mage_necro_summon", -8.0)
	if pops == 0:
		for i in int(_m("necro_2", 1, "tune_minions")):
			minions.summon("skeleton", at + Vector2.from_angle(TAU * i / 2.0) * 10.0)
		for i in int(_m("necro_2", 1, "tune_brutes")):
			minions.summon("brute", at)


func _tick_circles(delta: float) -> void:
	for i in range(_circles.size() - 1, -1, -1):
		var c := _circles[i]
		c["left"] = float(c["left"]) - delta
		if GameState.has("necro_2", 6):
			for e in enemies.query_circle(c["pos"], _circle_radius()):
				e.apply_slow(_m("necro_2", 6, "tune_slow"), 0.2)
				e.apply_weak(_m("necro_2", 6, "tune_weaken"), 0.2)
		if float(c["left"]) <= 0.0:
			_circles.remove_at(i)
			(c["sprite"] as Node).queue_free()
			if GameState.has("necro_3"):
				_pop(c["pos"], int(c["pops"]))


func _pop(at: Vector2, pops: int) -> void:
	var r := _circle_radius()
	if lich != null:
		lich.on_circle_popped(at)
	var pop := combat.sprite("fx_necro_circle_pop", at, get_parent(), -1)
	pop.offset = CIRCLE_OFFSET_POP
	pop.scale = Vector2.ONE * (r / 32.0)
	pop.animation_finished.connect(pop.queue_free)
	combat.sfx.play("mage_necro_eat", -6.0)
	var eat_limit := _m("necro_3", 1, "tune_eat_health")
	var eaten := 0
	for e in enemies.query_circle(at, r):
		if e.hp <= eat_limit and not e.controlled and not e.def.get("elite", false):
			eaten += 1
			var fx := combat.sprite("fx_necro_eat", e.pos, get_parent(), -1)
			fx.offset = EAT_OFFSET
			fx.animation_finished.connect(fx.queue_free)
			e.sprite.visible = false
			combat.hit(e, e.hp + 1.0, "eaten", "", false, false)
		else:
			combat.hit(e, _m("necro_3", 1, "tune_damage") * GameState.weapon_pct("damage"), "circle")
	# Minions from what it ate.
	_eaten_bank += eaten * _m("necro_3", 1, "tune_minions_per_eaten")
	while _eaten_bank >= 1.0:
		_eaten_bank -= 1.0
		minions.summon("skeleton", at + Vector2(randf_range(-r, r), randf_range(-r, r) * 0.5) * 0.5)
	if GameState.has("necro_3", 3) and eaten > 0:
		minions.summon("brute", at, 1.6)
	if GameState.has("necro_3", 6) and eaten >= int(_m("necro_3", 6, "tune_threshold")) and pops + 1 < int(_m("necro_3", 6, "tune_max")):
		_open_circle(at, pops + 1)
