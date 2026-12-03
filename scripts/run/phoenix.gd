class_name Phoenix
extends Node2D
## Fire subclass (companion): a phoenix circles the hero and dives at enemies.
##   L3 each dive ends in a small explosion; L5 +1 dive per attack; L6 every 12 s it bursts and is reborn.

const PART := "fire_companion"
const FLY_HEIGHT := Vector2(0, -22)

var combat: Combat
var sun: LivingSun  # Living Sun L3: dives start from the sun as a comet
var _sprite: AnimatedSprite2D
var _angle := 0.0
var _trail_left := 0.0
var _squash: Tween
var _attack_left := 1.0
var _burst_left := 0.0
var _dives: Array[EnemyManager.Enemy] = []  # targets still to dive at this attack
var _diving := false


func _m(level: int, key: String) -> float:
	return float(GameData.mech(PART, level)[key])


func _ready() -> void:
	z_index = 6
	_sprite = combat.sprite("fx_phoenix", combat.player.position, self, 0)
	_burst_left = _m(6, "tune_every")


func _process(delta: float) -> void:
	var player := combat.player
	var speed := _m(1, "tune_speed") * GameState.spct(PART, "speed")
	if _diving and not _dives.is_empty():
		var target := _dives[0]
		if target.dying:
			_dives.pop_front()
		else:
			var to := target.center() - _sprite.position
			if _sprite.sprite_frames.has_animation("default") and _sprite.sprite_frames.resource_path.contains("comet"):
				_sprite.flip_h = false
				_sprite.rotation = to.angle()
			else:  # the bird dives head first: tilted toward the target, stretched by the speed
				_sprite.flip_h = to.x < 0.0
				var tilt := wrapf(to.angle() - (PI if _sprite.flip_h else 0.0), -PI, PI)
				_sprite.rotation = clampf(tilt, -1.0, 1.0)
				if _squash == null or not _squash.is_running():
					_sprite.scale = Vector2(1.2, 0.85)
			_sprite.position += to.limit_length(speed * 1.6 * delta)
			_trail_left -= delta
			if _trail_left <= 0.0:  # a fire trail, so the dive reads on screen
				_trail_left = 0.05
				combat.fx.play("fx_fire_trail", _sprite.position, 0.5)
			if to.length() <= _m(1, "tune_hit_radius"):
				_strike(target)
				_dives.pop_front()
		if _dives.is_empty():
			_diving = false
			_back_to_bird()
	else:
		_diving = false
		_back_to_bird()  # never orbit as a comet
		_sprite.rotation = lerpf(_sprite.rotation, 0.0, minf(1.0, delta * 10.0))
		if _squash == null or not _squash.is_running():
			_sprite.scale = _sprite.scale.lerp(Vector2.ONE, minf(1.0, delta * 10.0))
		_angle += delta * 2.2
		var home := player.position + FLY_HEIGHT + Vector2.from_angle(_angle) * _m(1, "tune_orbit")
		var to_home := home - _sprite.position
		_sprite.flip_h = to_home.x < 0.0
		_sprite.position += to_home.limit_length(speed * delta)
		_attack_left -= delta
		if _attack_left <= 0.0:
			_attack_left = _m(1, "tune_every") / GameState.spct(PART, "attack_speed")
			_start_dives()
	if GameState.has(PART, 6):
		_burst_left -= delta
		if _burst_left <= 0.0:
			_burst_left = _m(6, "tune_every")
			_rebirth()


## Living Sun: a fireball leaves the phoenix's beak; it flashes as it shoots.
func shoot_origin() -> Vector2:
	if _squash == null or not _squash.is_running():
		_sprite.modulate = Color(2.0, 1.6, 1.1)
		create_tween().tween_property(_sprite, "modulate", Color.WHITE, 0.15)
	return _sprite.position


func _start_dives() -> void:
	var from := combat.player.position
	var n := int(_m(1, "tune_dives")) + int(GameState.sstat(PART, "dives"))
	var skip: Array = []
	for i in n:
		var e := combat.enemies.nearest(from, _m(1, "tune_range"), skip)
		if e == null:
			break
		_dives.append(e)
		skip.append(e)
		from = e.pos
	_diving = not _dives.is_empty()
	if _diving and sun != null and GameState.has("fire_final", 3):  # a comet only while it really dives
		_sprite.position = sun.sun_origin()
		_sprite.sprite_frames = GameData.sprite_frames("fx_comet")
		_sprite.play("default")


func _back_to_bird() -> void:
	if _sprite.sprite_frames.resource_path.contains("comet"):
		_sprite.sprite_frames = GameData.sprite_frames("fx_phoenix")
		_sprite.rotation = 0.0
		_sprite.play("default")


func _strike(e: EnemyManager.Enemy) -> void:
	var damage := _m(1, "tune_damage") * GameState.spct(PART, "damage")
	# the slam: the bird squashes on the enemy and flashes white-hot, then springs back
	if _squash != null:
		_squash.kill()
	_sprite.scale = Vector2(1.45, 0.6)
	_sprite.modulate = Color(2.6, 1.9, 1.2)
	_squash = create_tween().set_parallel()
	_squash.tween_property(_sprite, "scale", Vector2.ONE, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_squash.tween_property(_sprite, "modulate", Color.WHITE, 0.22)
	if GameState.has(PART, 3):
		var r := _m(3, "tune_area") * GameState.spct(PART, "size") * GameState.pct("area_pct")
		combat.hit(e, damage, "phoenix", "", true)
		combat.area(e.pos, r, damage * _m(3, "tune_ratio"), "phoenix", "fx_mage_fire_explosion", combat.fx.fit("fx_mage_fire_explosion", r), true)
	else:
		combat.hit(e, damage, "phoenix", "fx_hit_fire", true)


func _rebirth() -> void:
	var r := _m(6, "tune_area") * GameState.spct(PART, "size") * GameState.pct("area_pct")
	combat.area(_sprite.position - FLY_HEIGHT, r, _m(6, "tune_damage") * GameState.spct(PART, "damage"), "phoenix", "fx_mage_fire_explosion", combat.fx.fit("fx_mage_fire_explosion", r), true)
	combat.sfx.play("mage_fire_explosion", -6.0)
	# Reborn from the ashes: a short flash.
	_sprite.modulate = Color(3, 2, 1)
	create_tween().tween_property(_sprite, "modulate", Color.WHITE, 0.5)
