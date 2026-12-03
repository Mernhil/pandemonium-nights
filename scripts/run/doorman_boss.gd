class_name DoormanBoss
extends Boss
## The Doorman of Hell, Ember Street's boss (data/bosses.json "doorman"). Every attack shows its area
## first and is meant to be beaten with a dash:
##   Rope lash   a long line toward the hero, then the rope snaps along it (dash out sideways)
##   Door slam   shockwave rings spread from him, each with a gap (dash through the gap)
##   Car toss    wrecked cars fly along marked lanes (step out or dash across)
##   Guest list  Ghouls and a Bouncer pour in
## Phase 2 (half health): the neon sign on his back breaks; laser lines sweep round him, attacks come faster.

const SEG := 32.0  # fx_telegraph_line / fx_rope_lash segment length
const RING_RY := 0.55  # rings are flat ellipses on the ground

var _act := "chase"
var _cd := {"lash": 1.5, "slam": 4.0, "toss": 6.0, "summon": 10.0}
var _lines: Array[Node2D] = []  # telegraphs of the current attack
var _lash_dir := Vector2.RIGHT
var _rings: Array[Dictionary] = []  # {center, r, gap, nodes, hit, left}
var _rings_to_spawn := 0
var _ring_left := 0.0
var _cars: Array[Dictionary] = []  # {pos, dir, left, sprite, hit}
var _lanes: Array[Dictionary] = []  # {from, dir, length}
var _lasers: Array[Dictionary] = []  # {angle, root}
var _laser_tick := 0.0


func setup(id: String, at: Vector2) -> void:
	super.setup(id, at)
	e.sprite.play("walk")


func _a(name: String, key: String) -> float:
	return float(def["attacks"][name][key])


func _process(delta: float) -> void:
	if e == null or _state == State.DEAD:
		return
	_tick_flash(delta)
	_tick_rings(delta)
	_tick_cars(delta)
	if _state == State.DYING:
		_clear_lines()
		_clear_lasers()
		if not e.sprite.is_playing():
			_finish_death()
		return
	if phase_two:
		_tick_lasers(delta)
	for k: String in _cd:
		_cd[k] = float(_cd[k]) - delta
	_t -= delta
	var to := player.position - e.pos
	match _act:
		"chase":
			if absf(to.x) > 2.0:
				_facing = signf(to.x)
			e.sprite.flip_h = _facing < 0.0
			if float(_cd["summon"]) <= 0.0 and enemies.alive_count() < int(_a("summon", "tune_max_alive")):
				_start("summon")
			elif float(_cd["toss"]) <= 0.0:
				_start("toss")
			elif float(_cd["slam"]) <= 0.0 and to.length() <= _a("slam", "tune_range"):
				_start("slam")
			elif float(_cd["lash"]) <= 0.0 and to.length() <= _a("lash", "tune_range"):
				_start("lash")
			elif to.length() > 30.0:
				e.pos += to.normalized() * e.speed * _p2("tune_speed_multiplier") * delta
				if player.arena_radius > 0.0:  # he stays in his (cleared) arena, never over the roofs
					e.pos = player.arena_center + (e.pos - player.arena_center).limit_length(player.arena_radius)
				if e.sprite.animation != "walk":
					e.sprite.play("walk")
			elif e.sprite.animation != "idle":
				e.sprite.play("idle")
		"lash", "slam", "toss", "summon":
			e.sprite.frame = 0 if _t > _windup / 2.0 else 1
			if _t <= 0.0:
				_release(_act)
		"recover":
			e.sprite.frame = _recover_frame()
			if _t <= 0.0:
				_act = "chase"


func _start(attack: String) -> void:
	_act = attack
	_windup = _a(attack, "tune_windup") * _p2("tune_windup_multiplier")
	_t = _windup
	e.sprite.play("attack_" + attack)
	e.sprite.pause()
	e.sprite.frame = 0
	sfx.play("boss_telegraph", -6.0)
	match attack:
		"lash":
			_lash_dir = (player.position - e.pos).normalized()
			_facing = signf(_lash_dir.x) if absf(_lash_dir.x) > 0.01 else _facing
			e.sprite.flip_h = _facing < 0.0
			_lines.append(_line("fx_telegraph_line", e.pos, _lash_dir, _a("lash", "tune_length"), _a("lash", "tune_width")))
		"slam":
			var s := AnimatedSprite2D.new()
			s.sprite_frames = GameData.sprite_frames("fx_telegraph_circle_big")  # drawn at radius 48, shown 1:1
			s.position = e.pos
			s.scale = Vector2.ONE * 1.01
			ground_layer.add_child(s)
			s.play("default")
			_lines.append(s)
		"toss":
			_lanes.clear()
			var arena := float(def["tune_arena_radius"])
			var n := int(_a("toss", "tune_lanes"))
			for i in n:
				var target := player.position + Vector2(randf_range(-40, 40), randf_range(-30, 30)) * (0.0 if i == 0 else 1.0)
				var side := Vector2.from_angle(randf() * TAU)
				var from := player.arena_center + side * arena
				var dir := (target - from).normalized()
				var length := _a("toss", "tune_lane_length") + from.distance_to(target)
				_lanes.append({"from": from, "dir": dir, "length": length})
				_lines.append(_line("fx_telegraph_line", from, dir, length, _a("toss", "tune_lane_width") / 2.0))


func _release(attack: String) -> void:
	_clear_lines()
	e.sprite.frame = 2
	var cool := float(def["attacks"][attack]["tune_cooldown"]) * _p2("tune_cooldown_multiplier")
	_cd[attack] = cool
	var dmg_k := GameState.diff("tune_boss_damage")
	match attack:
		"lash":
			var rope := _line("fx_rope_lash", e.pos, _lash_dir, _a("lash", "tune_length"), 6.0)
			get_tree().create_timer(0.3, false).timeout.connect(rope.queue_free)
			sfx.play("doorman_lash")
			var rel := player.position - e.pos
			var along := rel.dot(_lash_dir)
			var side := absf(rel.dot(_lash_dir.orthogonal()))
			if along > -8.0 and along < _a("lash", "tune_length") and side < _a("lash", "tune_width") + player.hit_radius:
				player.take_damage(_a("lash", "tune_damage") * dmg_k)
		"slam":
			fx.play("fx_door_slam", e.pos, 0.7)
			_rings_to_spawn = int(_a("slam", "tune_rings"))
			_ring_left = 0.0
			sfx.play("doorman_slam")
		"toss":
			for l in _lanes:
				var art: String = ["prop_car_wreck_0", "prop_car_wreck_1", "prop_car_wreck_2"][randi() % 3]
				var s := Sprite2D.new()
				s.texture = load("res://art/props/%s.png" % art)
				s.offset = Vector2(0, -14)
				s.position = l["from"]
				s.flip_h = (l["dir"] as Vector2).x < 0.0
				s.z_index = 5
				get_parent().add_child(s)
				_cars.append({"pos": l["from"], "dir": l["dir"], "left": float(l["length"]) / _a("toss", "tune_car_speed"), "sprite": s, "hit": false})
			sfx.play("doorman_toss")
		"summon":
			sfx.play("doorman_summon")
			var ghoul := "gutter_ghoul"
			for i in int(_a("summon", "tune_ghouls")):
				var at := e.pos + Vector2.from_angle(TAU * i / _a("summon", "tune_ghouls")) * 50.0
				enemies.spawn(ghoul, at, 1.0)
				if i % 2 == 0:
					fx.play("fx_guest_smoke", at, 0.35)
			for i in int(_a("summon", "tune_bouncers")):
				enemies.spawn(String(GameData.district_def()["elite"]), e.pos + Vector2(randf_range(-60, 60), 50), 0.5)
	_act = "recover"
	_recover = 0.45
	_t = _recover


# --- Rings (door slam) ----------------------------------------------------------------------

func _tick_rings(delta: float) -> void:
	if _rings_to_spawn > 0:
		_ring_left -= delta
		if _ring_left <= 0.0:
			_ring_left = _a("slam", "tune_ring_every")
			_rings_to_spawn -= 1
			_rings.append({"center": e.pos, "r": 12.0, "gap": randf() * TAU, "nodes": [], "hit": false, "left": _a("slam", "tune_ring_life")})
	for i in range(_rings.size() - 1, -1, -1):
		var ring := _rings[i]
		ring["r"] = float(ring["r"]) + _a("slam", "tune_ring_speed") * delta
		ring["left"] = float(ring["left"]) - delta
		_draw_ring(ring)
		if float(ring["left"]) <= 0.0:
			for n in ring["nodes"]:
				(n as Node).queue_free()
			_rings.remove_at(i)
			continue
		if ring["hit"]:
			continue
		var d := player.position - (ring["center"] as Vector2)
		var q := Vector2(d.x, d.y / RING_RY)
		var gap := absf(angle_difference(q.angle(), float(ring["gap"]))) < _a("slam", "tune_gap") * 0.5
		if not gap and absf(q.length() - float(ring["r"])) < _a("slam", "tune_ring_width") + player.hit_radius:
			ring["hit"] = true
			player.take_damage(_a("slam", "tune_damage") * GameState.diff("tune_boss_damage"))


func _draw_ring(ring: Dictionary) -> void:
	var r := float(ring["r"])
	var count := clampi(int(TAU * r / 12.0), 8, 90)
	var nodes: Array = ring["nodes"]
	while nodes.size() < count:
		var s := AnimatedSprite2D.new()
		s.sprite_frames = GameData.sprite_frames("fx_ring_piece")
		s.play("default")
		ground_layer.add_child(s)
		nodes.append(s)
	for k in nodes.size():
		var s: AnimatedSprite2D = nodes[k]
		var a := TAU * k / count
		s.visible = k < count and absf(angle_difference(a, float(ring["gap"]))) >= _a("slam", "tune_gap") * 0.5
		s.position = (ring["center"] as Vector2) + Vector2(cos(a) * r, sin(a) * r * RING_RY)
		s.rotation = a + PI / 2.0
		s.modulate.a = clampf(float(ring["left"]) * 2.0, 0.0, 1.0)


# --- Cars (toss) ----------------------------------------------------------------------------

func _tick_cars(delta: float) -> void:
	for i in range(_cars.size() - 1, -1, -1):
		var c := _cars[i]
		c["pos"] = (c["pos"] as Vector2) + (c["dir"] as Vector2) * _a("toss", "tune_car_speed") * delta
		c["left"] = float(c["left"]) - delta
		var s: Sprite2D = c["sprite"]
		s.position = c["pos"]
		s.rotation = sin(float(c["left"]) * 9.0) * 0.15
		if not c["hit"] and player.position.distance_to(c["pos"]) < _a("toss", "tune_lane_width") * 0.5 + player.hit_radius:
			c["hit"] = true
			player.take_damage(_a("toss", "tune_damage") * GameState.diff("tune_boss_damage"))
		if float(c["left"]) <= 0.0:
			fx.play("fx_car_crash", c["pos"], 0.45)
			sfx.play("car_crash")
			s.queue_free()
			_cars.remove_at(i)


# --- Phase 2: neon lasers -------------------------------------------------------------------

func _enter_phase_two() -> void:
	super._enter_phase_two()
	fx.play("fx_sign_sparks", e.pos + Vector2(-23 * _facing, -100), 2.0)  # the VIP sign above his back
	sfx.play("doorman_sign_break")
	var n := int(def["phase_two"]["tune_laser_count"])
	for i in n:
		_lasers.append({"angle": TAU * i / n, "root": null})


func _tick_lasers(delta: float) -> void:
	var p2: Dictionary = def["phase_two"]
	var length := float(p2["tune_laser_length"])
	_laser_tick -= delta
	var tick := _laser_tick <= 0.0
	if tick:
		_laser_tick = float(p2["tune_laser_tick"])
	for l in _lasers:
		l["angle"] = float(l["angle"]) + float(p2["tune_laser_turn"]) * delta
		var dir := Vector2.from_angle(float(l["angle"]))
		dir.y *= RING_RY
		dir = dir.normalized()
		if l["root"] == null:
			l["root"] = _line("fx_neon_laser", e.pos, dir, length, 4.0, 16.0)
		var root: Node2D = l["root"]
		root.position = e.pos + Vector2(0, -6)
		root.rotation = dir.angle()
		if tick:
			sfx.play("doorman_laser")
			var rel := player.position - e.pos
			var along := rel.dot(dir)
			if along > 0.0 and along < length and absf(rel.dot(dir.orthogonal())) < float(p2["tune_laser_width"]) + player.hit_radius:
				player.take_damage(float(p2["tune_laser_damage"]) * GameState.diff("tune_boss_damage"))


func _clear_lasers() -> void:
	for l in _lasers:
		if l["root"] != null:
			(l["root"] as Node).queue_free()
	_lasers.clear()


# --- Helpers --------------------------------------------------------------------------------

## A line of segments from `from` along `dir`; the art is drawn at the width it shows (rope 7 px, laser 8 px).
func _line(art: String, from: Vector2, dir: Vector2, length: float, _half_width: float, seg := SEG) -> Node2D:
	var root := Node2D.new()
	root.position = from
	root.rotation = dir.angle()
	ground_layer.add_child(root)
	var tall := 12.0 if seg == SEG else 8.0
	for k in int(ceil(length / seg)):
		var s := AnimatedSprite2D.new()
		s.sprite_frames = GameData.sprite_frames(art)
		s.centered = false
		s.offset = Vector2(0, -tall / 2.0)
		s.position = Vector2(k * seg, 0)
		s.position.x = minf(k * seg, maxf(0.0, length - seg))  # drawn at its width (half_width), never stretched
		s.play("default")
		root.add_child(s)
	return root


func _clear_lines() -> void:
	for n in _lines:
		if is_instance_valid(n):
			n.queue_free()
	_lines.clear()


func _on_killed(target: EnemyManager.Enemy) -> void:
	if target != e:
		return
	super._on_killed(target)
	_clear_lines()
	_clear_lasers()
	for c in _cars:
		(c["sprite"] as Node).queue_free()
	_cars.clear()
	for ring in _rings:
		for n in ring["nodes"]:
			(n as Node).queue_free()
	_rings.clear()
	_rings_to_spawn = 0
