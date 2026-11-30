class_name Player
extends Node2D
## The hero. The node position is the feet. Moves with the move_* actions; takes contact damage.

signal health_changed(health: float, max_health: float)
signal died

var hero_id: String
var def: Dictionary
var sprite: AnimatedSprite2D
var health: float
var max_health: float
var hit_radius: float
var velocity := Vector2.ZERO
var _invulnerable := 0.0
var _busy_anim := ""  # attack or hurt playing; walk/idle wait for it
var _revived := false
var _autopilot_angle := 0.0
var arena_center := Vector2.ZERO
var arena_radius := 0.0  # > 0 while the boss arena is closed


func setup(id: String) -> void:
	hero_id = id
	def = GameData.hero(id)
	hit_radius = float(def["tune_hit_radius"])
	sprite = AnimatedSprite2D.new()
	sprite.sprite_frames = GameData.sprite_frames(def["art"])
	sprite.offset = Vector2(0, -17)
	sprite.animation_finished.connect(_on_animation_finished)
	add_child(sprite)
	max_health = _max_health()
	health = max_health
	sprite.play("idle")
	GameState.boons_changed.connect(_on_boons_changed)


func _process(delta: float) -> void:
	var dir := Input.get_vector("move_left", "move_right", "move_up", "move_down")
	if GameState.autopilot:
		_autopilot_angle += delta * 0.35
		dir = Vector2.from_angle(_autopilot_angle)
	velocity = dir * float(def["tune_move_speed"]) * GameState.pct("move_speed_pct")
	position += velocity * delta
	if arena_radius > 0.0 and position.distance_to(arena_center) > arena_radius:
		position = arena_center + (position - arena_center).limit_length(arena_radius)
	if absf(dir.x) > 0.01:
		sprite.flip_h = dir.x < 0.0
	if _busy_anim == "":
		var anim := "walk" if dir != Vector2.ZERO else "idle"
		if sprite.animation != anim:
			sprite.play(anim)
	_invulnerable = maxf(_invulnerable - delta, 0.0)
	if not GameState.has_jackpot("blood_price"):
		heal(GameState.mod("regen_per_sec") * delta)


func play_attack() -> void:
	if _busy_anim == "hurt":
		return
	_busy_anim = "attack"
	sprite.play("attack")


func take_damage(amount: float) -> void:
	if _invulnerable > 0.0 or health <= 0.0 or GameState.god_mode:
		return
	amount = maxf(1.0, amount + GameState.mod("flat_damage_taken"))
	health -= amount
	_invulnerable = float(def["tune_invulnerable_after_hit"])
	_busy_anim = "hurt"
	sprite.play("hurt")
	if health <= 0.0:
		if GameState.has_jackpot("second_wind") and not _revived:
			_revived = true
			health = max_health * float(GameData.file("boons")["tune_jackpots"]["second_wind"]["revive_health"])
		else:
			health = 0.0
			health_changed.emit(health, max_health)
			died.emit()
			return
	health_changed.emit(health, max_health)


func heal(amount: float) -> void:
	if amount <= 0.0 or health <= 0.0 or health >= max_health:
		return
	health = minf(health + amount, max_health)
	health_changed.emit(health, max_health)


func _max_health() -> float:
	return maxf(1.0, float(def["tune_max_health"]) * GameState.pct("max_health_pct"))


func _on_boons_changed() -> void:
	var new_max := _max_health()
	health = clampf(health + (new_max - max_health), 1.0, new_max)
	max_health = new_max
	health_changed.emit(health, max_health)


func _on_animation_finished() -> void:
	_busy_anim = ""
