class_name FxPool
extends Node2D
## One-shot effects (animation "default", not looping), pooled per art key.

var _free: Dictionary = {}  # art key -> Array of AnimatedSprite2D


func _ready() -> void:
	z_index = 5


func play(art_key: String, pos: Vector2, scale_by: float = 1.0) -> void:
	var list: Array = _free.get(art_key, [])
	var s: AnimatedSprite2D
	if list.is_empty():
		s = AnimatedSprite2D.new()
		s.sprite_frames = GameData.sprite_frames(art_key)
		s.animation_finished.connect(_on_finished.bind(s, art_key))
		add_child(s)
	else:
		s = list.pop_back()
	s.position = pos
	s.scale = Vector2.ONE * scale_by
	s.visible = true
	s.play("default")
	s.frame = 0


func _on_finished(s: AnimatedSprite2D, art_key: String) -> void:
	s.visible = false
	if not _free.has(art_key):
		_free[art_key] = []
	_free[art_key].append(s)
