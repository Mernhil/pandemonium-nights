class_name FieldSlot
extends Node2D
## A field slot (design: dropped by elites, bosses and map events): walk into it, it spins and pays
## out materials now and a skill point when the run ends. Node position = its ground point.

signal paid

const TOUCH_RADIUS := 16.0
const OFFSET_STAND := Vector2(0, -20)

var player: Player
var sfx: SfxPlayer
var _sprite: AnimatedSprite2D
var _state := "drop"
var _spin_left := 0.0


func _ready() -> void:
	_sprite = AnimatedSprite2D.new()
	_sprite.sprite_frames = GameData.sprite_frames("slot_drop")
	_sprite.offset = Vector2(0, -36)
	_sprite.modulate = Color(1.0, 0.9, 0.6)  # warmer than the boon slot so the two read apart
	_sprite.animation_finished.connect(_on_landed)
	add_child(_sprite)
	_sprite.play("default")


func _on_landed() -> void:
	if _state != "drop":
		return
	_state = "idle"
	sfx.play("slot_drop", -4.0)
	_show("slot_idle")


func _show(key: String) -> void:
	_sprite.sprite_frames = GameData.sprite_frames(key)
	_sprite.offset = OFFSET_STAND
	_sprite.play("default")


func _process(delta: float) -> void:
	match _state:
		"idle":
			if player.position.distance_to(position) <= TOUCH_RADIUS or GameState.autopilot:
				_state = "spin"
				_spin_left = float(GameData.file("events")["field_slot"]["tune_spin"])
				_show("slot_spin")
				sfx.play("reel_tick", -6.0)
		"spin":
			_spin_left -= delta
			if _spin_left <= 0.0:
				_state = "used"
				_show("slot_jackpot")
				sfx.play("slot_win", -4.0)
				var reward: Dictionary = GameData.progression()["field_slots"]["reward"]
				GameState.field_slots += 1
				GameState.add_materials(float(reward["tune_materials"]))
				paid.emit()
				await get_tree().create_timer(0.8, false).timeout
				_sprite.queue_free()
				var used := Sprite2D.new()
				used.texture = load("res://art/props/slot_used.png")
				used.offset = OFFSET_STAND
				add_child(used)
