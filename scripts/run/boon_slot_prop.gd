class_name BoonSlotProp
extends Node2D
## The boon slot on the field: drops in (slot_drop), idles until the hero walks into it, spins while
## the picker is open, then stays behind as a used machine. Node position = its ground point.

signal activated

enum State { DROPPING, IDLE, SPINNING, USED }

const TOUCH_RADIUS := 16.0
const OFFSET_DROP := Vector2(0, -36)  # 40x80 frame, ground at (20, 76)
const OFFSET_STAND := Vector2(0, -20)  # 40x48 frames, ground at (20, 44)

var player: Player
var sfx: SfxPlayer
var state := State.DROPPING
var _sprite: AnimatedSprite2D
var _idle_time := 0.0


func _ready() -> void:
	_sprite = AnimatedSprite2D.new()
	_sprite.sprite_frames = GameData.sprite_frames("slot_drop")
	_sprite.offset = OFFSET_DROP
	_sprite.animation_finished.connect(_on_landed)
	add_child(_sprite)
	_sprite.play("default")


func _on_landed() -> void:
	if state != State.DROPPING:
		return
	state = State.IDLE
	if sfx:
		sfx.play("slot_drop", -4.0)
	_set_frames("slot_idle")


func _set_frames(key: String) -> void:
	_sprite.sprite_frames = GameData.sprite_frames(key)
	_sprite.offset = OFFSET_STAND
	_sprite.play("default")


func _process(delta: float) -> void:
	if state != State.IDLE:
		return
	_idle_time += delta
	var touched := player.position.distance_to(position) <= TOUCH_RADIUS
	if touched or (GameState.autopilot and _idle_time > 1.0):
		state = State.SPINNING
		_set_frames("slot_spin")
		process_mode = Node.PROCESS_MODE_ALWAYS  # keeps spinning while the run is paused
		activated.emit()


func show_result(jackpot: bool) -> void:
	if jackpot:
		_set_frames("slot_jackpot")


func finish() -> void:
	state = State.USED
	process_mode = Node.PROCESS_MODE_INHERIT
	_sprite.queue_free()
	var used := Sprite2D.new()
	used.texture = load("res://art/props/slot_used.png")
	used.offset = OFFSET_STAND
	add_child(used)
