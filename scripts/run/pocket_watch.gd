class_name PocketWatch
extends Node2D
## The Demon Butler's Timekeeping line (form: beam + control). A pocket-watch beam is the weapon.
##   Time I     the beam ticks damage and slows; L3 the slow grows while the beam holds; L6 crawling enemies take more
##   Time II    every 8 s time stops for nearby enemies; L3 stopped enemies take more; L6 you move faster meanwhile
##   Time III   part of the beam damage is stored and released at once later; L3 a release spreads; L6 a killing
##              release stores damage on the next enemy
##   Chime      bells stun enemies around you; L3 each chime stuns longer; L6 every 4th chime tolls screen-wide
##   Rewind     badly hurt, you rewind to your health of a few seconds ago; L3 untouchable 1 s; L6 fire burst
##   Hourglass  hourglasses drop on groups, enemies inside crawl; L5 they take more; L6 the glass shatters and burns
##   Master of the House (final) L1 stops come more often, stored damage doubles; L3 the beam freezes enemies;
##              L6 when time resumes every stopped enemy burns at once
## Chain stats: count/rays -> rays, range -> beam length, tick_rate -> tick speed, size -> time stop area.

const SEGMENT := 16.0
const HISTORY_STEP := 0.25

var combat: Combat
var player: Player
var enemies: EnemyManager
var ground_layer: Node2D
var def: Dictionary
var _rays: Array[Dictionary] = []  # {target, serial, hold, root, segments, hit}
var _tick_left := 0.0
var _anim_left := 0.0
var _freeze_left := 3.0
var _stored: Dictionary = {}  # Enemy -> {serial, amount, left}
var _stop_left := 4.0
var _stopped: Array[Dictionary] = []  # {e, serial}
var _stop_time := 0.0
var _speed_bonus := 0.0
var _chime_left := 2.0
var _chimes := 0
var _history: Array[float] = []
var _history_left := 0.0
var _rewind_left := 0.0
var _glass_left := 2.0
var _glasses: Array[Dictionary] = []  # {pos, r, left, zone, glass}
var _glass_tick := 0.0


func setup(weapon_id: String) -> void:
	def = GameData.weapon(weapon_id)
	z_index = 4


func _m(part: String, level: int, key: String) -> float:
	return float(GameData.mech(part, level)[key])


func _ray_count() -> int:
	return 1 + GameState.weapon_add("rays") + GameState.weapon_add("count") + int(GameState.mod("count"))


func _range() -> float:
	return _m("time_1", 1, "tune_range") * GameState.weapon_pct("range")


func _process(delta: float) -> void:
	_retarget(delta)
	_draw_rays()
	_tick_beam(delta)
	if GameState.has("time_3"):
		_tick_stored(delta)
	if GameState.has("time_2"):
		_tick_stop(delta)
	if GameState.has("time_chime"):
		_chime_left -= delta
		if _chime_left <= 0.0:
			_chime_left = _m("time_chime", 1, "tune_every") * GameState.spct("time_chime", "cooldown") * GameState.pct("cooldown_pct")
			_chime()
	if GameState.has("time_rewind"):
		_tick_rewind(delta)
	if GameState.has("time_hourglass"):
		_tick_glasses(delta)


# --- Beam (Time I) --------------------------------------------------------------------------

func _retarget(delta: float) -> void:
	var want := _ray_count()
	var origin := player.staff_tip()  # the rays leave the cane, not the face
	var taken: Array = []
	for r in _rays:
		var e: EnemyManager.Enemy = r["target"]
		if e == null or e.dying or e.serial != int(r["serial"]) or origin.distance_to(e.center()) > _range() * 1.1:
			r["target"] = null
			r["hold"] = 0.0
		else:
			r["hold"] = float(r["hold"]) + delta
			taken.append(e)
	while _rays.size() < want:
		_rays.append(_new_ray())
	while _rays.size() > want:
		var r: Dictionary = _rays.pop_back()
		(r["root"] as Node).queue_free()
		(r["hit"] as Node).queue_free()
	for r in _rays:
		if r["target"] == null:
			var e := enemies.nearest(origin, _range(), taken, true)  # the boss first: summons cannot soak the beam
			r["target"] = e
			r["serial"] = e.serial if e else 0
			if e:
				taken.append(e)


func _new_ray() -> Dictionary:
	var root := Node2D.new()
	add_child(root)
	var hit := AnimatedSprite2D.new()
	hit.sprite_frames = GameData.sprite_frames("fx_watch_hit")
	hit.play("default")
	add_child(hit)
	return {"target": null, "serial": 0, "hold": 0.0, "root": root, "segments": [], "hit": hit}


func _draw_rays() -> void:
	var origin := player.staff_tip()  # the rays leave the cane, not the face
	for r in _rays:
		var root: Node2D = r["root"]
		var hit: AnimatedSprite2D = r["hit"]
		var e: EnemyManager.Enemy = r["target"]
		if e == null:
			root.visible = false
			hit.visible = false
			continue
		var to := e.center() - origin
		var n := maxi(1, int(ceil(to.length() / SEGMENT)))
		var segs: Array = r["segments"]
		while segs.size() < n:
			var s := AnimatedSprite2D.new()
			s.sprite_frames = GameData.sprite_frames(GameData.sized("fx_watch_beam", 1.0))
			s.centered = false
			s.offset = Vector2(0, -6)  # 16x12, centre-left origin
			s.play("default")
			root.add_child(s)
			segs.append(s)
		for i in segs.size():
			var s: AnimatedSprite2D = segs[i]
			s.visible = i < n
			s.position = Vector2(minf(i * SEGMENT, maxf(0.0, to.length() - SEGMENT)), 0)  # never stretched
		root.visible = true
		root.position = origin
		root.rotation = to.angle()
		root.scale = Vector2.ONE  # segments end at the target, never stretched
		hit.visible = true
		hit.position = e.center()


func _tick_beam(delta: float) -> void:
	_tick_left -= delta
	var tick := _m("time_1", 1, "tune_tick") / GameState.weapon_pct("tick_rate") * GameState.pct("cooldown_pct") * GameState.weapon_pct("cooldown")
	var freeze := false
	if GameState.has("time_final", 3):
		_freeze_left -= delta
		if _freeze_left <= 0.0:
			_freeze_left = _m("time_final", 3, "tune_every")
			freeze = true
	if _tick_left <= 0.0:
		_tick_left = tick
		var dmg := _m("time_1", 1, "tune_dps") * GameState.weapon_pct("damage") * tick
		for r in _rays:
			var e: EnemyManager.Enemy = r["target"]
			if e == null or e.dying:
				continue
			var slow := _m("time_1", 1, "tune_slow") * GameState.weapon_pct("slow")
			if GameState.has("time_1", 3):
				slow = minf(_m("time_1", 3, "tune_max"), slow + _m("time_1", 3, "tune_growth") * float(r["hold"]))
			e.apply_slow(slow, 0.4)
			if GameState.has("time_1", 6) and e.slow >= _m("time_1", 6, "tune_threshold"):
				e.apply_vuln(_m("time_1", 6, "tune_vuln"), 0.4)
			combat.hit(e, dmg, "watch", "", false, false)
			if GameState.has("time_3") and not e.dying:
				_store(e, dmg * _m("time_3", 1, "tune_ratio"))
	if freeze:
		for r in _rays:
			var e: EnemyManager.Enemy = r["target"]
			if e != null and not e.dying:
				e.stun_left = maxf(e.stun_left, _m("time_final", 3, "tune_freeze"))
	_anim_left -= delta
	if _anim_left <= 0.0 and _rays.any(func(r: Dictionary) -> bool: return r["target"] != null):
		_anim_left = 0.6
		player.play_attack()


# --- Stored damage (Time III) ---------------------------------------------------------------

func _store(e: EnemyManager.Enemy, amount: float) -> void:
	var s: Dictionary = _stored.get(e, {})
	if s.is_empty() or int(s["serial"]) != e.serial:
		s = {"serial": e.serial, "amount": 0.0, "left": _m("time_3", 1, "tune_delay") * GameState.weapon_pct("storage_time")}
		_stored[e] = s
	s["amount"] = float(s["amount"]) + amount


func _tick_stored(delta: float) -> void:
	for e: EnemyManager.Enemy in _stored.keys():
		var s: Dictionary = _stored[e]
		if e.dying or e.serial != int(s["serial"]):
			_stored.erase(e)
			continue
		s["left"] = float(s["left"]) - delta
		if float(s["left"]) > 0.0:
			continue
		_stored.erase(e)
		_release(e, float(s["amount"]), true)


func _release(e: EnemyManager.Enemy, amount: float, chain: bool) -> void:
	amount *= GameState.weapon_pct("stored_damage")
	if GameState.has("time_final"):
		amount *= _m("time_final", 1, "tune_stored_mult")
	var at := e.pos
	combat.fx.play("fx_time_burst", e.center())
	var killed := combat.hit(e, amount, "stored", "", true)
	if GameState.has("time_3", 3):
		for o in enemies.query_circle(at, _m("time_3", 3, "tune_radius") * GameState.pct("area_pct")):
			if o != e:
				combat.hit(o, amount * 0.5, "stored", "", true, false)
	if killed and chain and GameState.has("time_3", 6):
		var next := enemies.nearest(at, _m("time_3", 6, "tune_range"), [e])
		if next:
			_stored[next] = {"serial": next.serial, "amount": amount * 0.5, "left": 0.6}


# --- Time stop (Time II) --------------------------------------------------------------------

func _tick_stop(delta: float) -> void:
	if _stop_time > 0.0:
		_stop_time -= delta
		if _stop_time <= 0.0:
			_resume()
		return
	_stop_left -= delta
	if _stop_left > 0.0:
		return
	var every := _m("time_2", 1, "tune_every") * GameState.weapon_pct("cooldown") * GameState.pct("cooldown_pct")
	if GameState.has("time_final"):
		every *= _m("time_final", 1, "tune_every_mult")
	_stop_left = every
	var r := _m("time_2", 1, "tune_radius") * GameState.weapon_pct("size") * GameState.pct("area_pct")
	var near := enemies.query_circle(player.position, r)
	if near.is_empty():
		_stop_left = 1.0
		return
	_stop_time = _m("time_2", 1, "tune_time") * GameState.weapon_pct("stop_time")
	var ring := combat.sprite("fx_time_stop", player.position, ground_layer, 1)
	ring.scale = Vector2.ONE * (r / 96.0)  # fx_time_stop is drawn at 2x: last ring 92 px each side
	ring.animation_finished.connect(ring.queue_free)
	_stopped.clear()
	for e in near:
		e.stun_left = maxf(e.stun_left, _stop_time)
		if GameState.has("time_2", 3):
			e.apply_vuln(_m("time_2", 3, "tune_vuln"), _stop_time)
		_stopped.append({"e": e, "serial": e.serial})
	if GameState.has("time_2", 6):
		_speed_bonus = _m("time_2", 6, "tune_speed")
		GameState.add_mods({"move_speed_pct": _speed_bonus})


func _resume() -> void:
	if _speed_bonus != 0.0:
		GameState.add_mods({"move_speed_pct": -_speed_bonus})
		_speed_bonus = 0.0
	if GameState.has("time_final", 6):
		var dmg := _m("time_final", 6, "tune_damage") * GameState.spct("time_final", "damage") * GameState.weapon_pct("damage")
		for s in _stopped:
			var e: EnemyManager.Enemy = s["e"]
			if not e.dying and e.serial == int(s["serial"]):
				combat.hit(e, dmg, "resume", "fx_hit_time", true)
	_stopped.clear()


# --- Chime ----------------------------------------------------------------------------------

func _chime() -> void:
	var p := "time_chime"
	_chimes += 1
	var r := _m(p, 1, "tune_radius") * GameState.spct(p, "size") * GameState.pct("area_pct")
	var screen := GameState.has(p, 6) and _chimes % int(_m(p, 6, "tune_every")) == 0
	if screen:
		r = 420.0
	var stun := _m(p, 1, "tune_stun") * GameState.spct(p, "stun")
	if GameState.has(p, 3):
		stun += minf(_m(p, 3, "tune_max"), _m(p, 3, "tune_growth") * (_chimes - 1))
	var near := enemies.query_circle(player.position, r)
	if near.is_empty() and not screen:
		_chime_left = 0.5
		_chimes -= 1
		return
	combat.fx.play("fx_chime_burst", player.position + Vector2(0, -8), r / 40.0 if not screen else 3.0)
	var ring := combat.sprite("fx_chime_ring", player.position, ground_layer, 1)
	ring.scale = Vector2.ONE * (minf(r, 160.0) / 64.0)  # fx_chime_ring is drawn at 2x
	ring.animation_finished.connect(ring.queue_free)
	var bell := combat.sprite("fx_bell", player.position + Vector2(0, -40), self, 3)
	get_tree().create_timer(0.6).timeout.connect(bell.queue_free)
	for e in near:
		e.stun_left = maxf(e.stun_left, stun)
		combat.hit(e, _m(p, 1, "tune_damage") * GameState.spct(p, "damage"), "chime", "", false, false)


# --- Rewind ---------------------------------------------------------------------------------

func _tick_rewind(delta: float) -> void:
	var p := "time_rewind"
	_history_left -= delta
	if _history_left <= 0.0:
		_history_left = HISTORY_STEP
		_history.append(player.health)
		var keep := int(_m(p, 1, "tune_seconds") / HISTORY_STEP) + 1
		while _history.size() > keep:
			_history.pop_front()
	_rewind_left -= delta
	if _rewind_left > 0.0 or player.health <= 0.0 or player.health > player.max_health * _m(p, 1, "tune_threshold"):
		return
	var back: float = _history[0] if not _history.is_empty() else player.health
	if back <= player.health:
		return
	_rewind_left = _m(p, 1, "tune_cooldown") * GameState.spct(p, "cooldown")
	player.heal((back - player.health) * GameState.spct(p, "heal"))
	_history.clear()
	combat.fx.play("fx_rewind", player.position + Vector2(0, -16))
	if GameState.has(p, 3):
		player.ghost = true
		get_tree().create_timer(_m(p, 3, "tune_time")).timeout.connect(func() -> void: player.ghost = false)
	if GameState.has(p, 6):
		var r := _m(p, 6, "tune_radius") * GameState.pct("area_pct")
		combat.area(player.position, r, _m(p, 6, "tune_damage"), "rewind", "fx_rewind_burst", combat.fx.fit("fx_rewind_burst", r), true)


# --- Hourglass ------------------------------------------------------------------------------

func _tick_glasses(delta: float) -> void:
	var p := "time_hourglass"
	_glass_left -= delta
	if _glass_left <= 0.0:
		_glass_left = _m(p, 1, "tune_every") * GameState.spct(p, "cooldown") * GameState.pct("cooldown_pct")
		var spots: Array[Vector2] = []
		var first := enemies.densest(player.position, 200.0, 30.0)
		if first != Vector2.INF:
			spots.append(first)
			var near := enemies.in_range(player.position, 200.0)
			near.shuffle()
			for e in near:
				if spots.size() >= int(_m(p, 1, "tune_count")) + int(GameState.sstat(p, "count")):
					break
				if spots.all(func(s: Vector2) -> bool: return s.distance_to(e.pos) > 50.0):
					spots.append(e.pos)
		for at in spots:
			_drop_glass(at)
	_glass_tick -= delta
	var tick := _glass_tick <= 0.0
	if tick:
		_glass_tick = 0.25
	for i in range(_glasses.size() - 1, -1, -1):
		var g := _glasses[i]
		g["left"] = float(g["left"]) - delta
		if float(g["left"]) <= 0.0:
			if GameState.has(p, 6):
				combat.area(g["pos"], float(g["r"]), _m(p, 6, "tune_damage") * GameState.spct(p, "damage"), "hourglass", "fx_hourglass_shatter", combat.fx.fit("fx_hourglass_shatter", float(g["r"])), true)
			(g["zone"] as Node).queue_free()
			(g["glass"] as Node).queue_free()
			_glasses.remove_at(i)
			continue
		if not tick:
			continue
		for e in enemies.query_circle(g["pos"], float(g["r"])):
			e.apply_slow(_m(p, 1, "tune_slow") * GameState.spct(p, "slow"), 0.4)
			if GameState.has(p, 5):
				e.apply_vuln(_m(p, 5, "tune_vuln"), 0.4)


func _drop_glass(at: Vector2) -> void:
	var p := "time_hourglass"
	var r := _m(p, 1, "tune_radius") * GameState.spct(p, "size") * GameState.pct("area_pct")
	var zone := combat.sprite("fx_hourglass_zone", at, ground_layer, 0)
	zone.scale = Vector2.ONE * (r / 28.0)
	var glass := combat.sprite("fx_hourglass", at + Vector2(0, -12), self, 2)
	_glasses.append({"pos": at, "r": r, "left": _m(p, 1, "tune_life") * GameState.spct(p, "duration"), "zone": zone, "glass": glass})
