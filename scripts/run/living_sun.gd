class_name LivingSun
extends Node2D
## Fire final class. A sun hovers over the hero and charges up as kills build Heat (grey when empty, its own
## colours when full); the phoenix shoots the fireballs. At full
## Heat the sun goes Supernova: a burst around the hero and a meteor storm, then Heat resets.
##   L3 the Phoenix dives out of the sun as a comet (Phoenix asks for sun_origin())
##   L5 explosions light a ring of solar flares (Fireball asks flares())
##   L6 Supernova leaves a second sun for 10 s (the Fireball casts from both)

const PART := "fire_final"
const CHARGE_SHADER := preload("res://scripts/run/sun_charge.gdshader")

var combat: Combat
var heat := 0.0
var _sun: AnimatedSprite2D
var _second: AnimatedSprite2D
var _second_left := 0.0
var _bob := 0.0
var _storm: Array[Dictionary] = []  # {target, t, sprite}


func _m(level: int, key: String) -> float:
	return float(GameData.mech(PART, level)[key])


func _ready() -> void:
	z_index = 8
	_sun = _make_sun()
	combat.enemies.enemy_killed.connect(_on_killed)


func _make_sun() -> AnimatedSprite2D:
	var s := AnimatedSprite2D.new()
	s.sprite_frames = GameData.sprite_frames("fx_living_sun")
	var mat := ShaderMaterial.new()
	mat.shader = CHARGE_SHADER
	s.material = mat
	s.play("idle")
	s.animation_finished.connect(func() -> void: s.play("idle"))
	add_child(s)
	return s


func heat_ratio() -> float:
	return clampf(heat / _m(1, "tune_heat_max"), 0.0, 1.0)


## Where fireballs (and the comet) leave from: the sun, or the second sun every other time.
func sun_origin(alternate := false) -> Vector2:
	if alternate and _second != null:
		_second.play("fire")
		return _second.position
	_sun.play("fire")
	return _sun.position


func has_second_sun() -> bool:
	return _second != null


func flares() -> bool:
	return GameState.has(PART, 5)


func _process(delta: float) -> void:
	_bob += delta * 2.0
	var player := combat.player
	_sun.position = player.position + Vector2(0, _m(1, "tune_height") + sin(_bob) * 2.0)
	# the sun shows its charge only by colour: grey when empty, its own colours when full (user, 3 Dec 2026)
	(_sun.material as ShaderMaterial).set_shader_parameter("charge", heat_ratio())
	if _second != null:
		_second.position = player.position + Vector2(14, _m(1, "tune_height") - 6.0 + cos(_bob) * 2.0)
		_second_left -= delta
		if _second_left <= 0.0:
			_second.queue_free()
			_second = null
	_tick_storm(delta)


func _on_killed(e: EnemyManager.Enemy) -> void:
	if e.controlled:
		return
	heat += _m(1, "tune_heat_per_kill") * GameState.weapon_pct("heat")
	if heat >= _m(1, "tune_heat_max"):
		heat = 0.0
		_supernova.call_deferred()


func _supernova() -> void:
	var player := combat.player
	var r := _m(1, "tune_supernova_radius") * GameState.pct("area_pct")
	var nova := combat.sprite("fx_supernova", player.position + Vector2(0, -8), get_parent(), 9)
	nova.scale = Vector2.ONE * (r * 2.0 / 160.0)
	nova.animation_finished.connect(nova.queue_free)
	combat.sfx.play("mage_fire_explosion", -2.0)
	var base := float(GameData.weapon("rune_bolt")["tune_damage"]) * GameState.weapon_pct("damage")
	combat.area(player.position, r, base * _m(1, "tune_supernova_damage_mult"), "supernova", "", 1.0, true)
	# Meteor storm on enemies around.
	var near := combat.enemies.in_range(player.position, _m(1, "tune_storm_range"))
	near.shuffle()
	for i in mini(int(_m(1, "tune_storm_meteors")), near.size()):
		var at := near[i].pos
		var s := combat.sprite("fx_meteor_fall", at + Vector2(-60, -120), get_parent(), 7)
		_storm.append({"target": at, "t": -0.12 * i, "sprite": s})
	if GameState.has(PART, 6):
		if _second == null:
			_second = _make_sun()
		_second_left = _m(6, "tune_duration")


func _tick_storm(delta: float) -> void:
	for i in range(_storm.size() - 1, -1, -1):
		var f := _storm[i]
		f["t"] = float(f["t"]) + delta / 0.45
		var s: AnimatedSprite2D = f["sprite"]
		var k := clampf(float(f["t"]), 0.0, 1.0)
		s.position = (f["target"] as Vector2) + Vector2(-60, -120) * (1.0 - k) + Vector2(3, 11)
		if float(f["t"]) >= 1.0:
			_storm.remove_at(i)
			s.queue_free()
			var hit := combat.sprite("fx_meteor_blast", f["target"], get_parent(), -1)
			var storm_r := 26.0 * GameState.pct("area_pct")
			hit.scale = Vector2.ONE * combat.fx.fit("fx_meteor_blast", storm_r)
			hit.animation_finished.connect(hit.queue_free)
			combat.area(f["target"], storm_r, _m(1, "tune_storm_damage") * GameState.weapon_pct("damage"), "meteor", "", 1.0, true)
