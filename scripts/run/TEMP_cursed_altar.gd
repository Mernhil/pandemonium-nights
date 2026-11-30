class_name TEMPCursedAltar
extends RefCounted
## TEMP stand-in (agreed 30 Nov 2026) until the chat draws a cursed altar: the boon slot's idle
## machine tinted blood red; once used, the used machine tinted dark. Listed in docs/missing_art.md.


static func make(parent: Node2D, at: Vector2) -> Node2D:
	var s := AnimatedSprite2D.new()
	s.sprite_frames = GameData.sprite_frames("slot_idle")
	s.offset = Vector2(0, -20)
	s.position = at
	s.modulate = Color(1.4, 0.35, 0.35)
	parent.add_child(s)
	s.play("default")
	return s


static func use(node: Node2D) -> void:
	var s := node as AnimatedSprite2D
	s.stop()
	s.modulate = Color(0.45, 0.15, 0.15)
