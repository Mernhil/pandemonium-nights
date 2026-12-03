extends Node2D
## Asset preview: proves the generated art loads and lines up.
## Replace with the real game once the vertical slice starts.
##   A / W      switch every hero between attack and walk

const FEET := Vector2(0, -17)  # frames are 48x44 with the feet at (24, 39); centred sprite -> shift up 17
const HEROES: Array[String] = ["paladin", "mage", "demon_butler"]

var _all: Array[AnimatedSprite2D] = []


func _ready() -> void:
	var x := 90.0
	for hero in HEROES:
		_add_sprite(hero, Vector2(x, 200))
		x += 110.0
	# Fire Mage: family palette.
	_add_sprite("mage_fire", Vector2(x, 200))
	var label := Label.new()
	label.text = "A: attack   W: walk"
	label.position = Vector2(16, 16)
	add_child(label)
	_play_all("walk")


func _add_sprite(key: String, pos: Vector2) -> AnimatedSprite2D:
	var sprite := AnimatedSprite2D.new()
	sprite.sprite_frames = load("res://art/%s/%s.tres" % [key, key])
	sprite.position = pos
	sprite.offset = FEET
	add_child(sprite)
	_all.append(sprite)
	return sprite


func _play_all(anim: String) -> void:
	for sprite in _all:
		if sprite.sprite_frames.has_animation(anim):
			sprite.play(anim)
			sprite.frame = 0


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_A:
				_play_all("attack")
			KEY_W:
				_play_all("walk")
