extends Node2D
## Asset preview: proves the generated art loads and lines up.
## Replace with the real game once the vertical slice starts.
##   1 / 2 / 3  toggle the Fire Mage's subclass accessories (companion, zone, barrage)
##   A / W      switch every hero between attack and walk

const FEET := Vector2(0, -17)  # frames are 48x44 with the feet at (24, 39); centred sprite -> shift up 17
const HEROES: Array[String] = ["paladin", "mage", "demon_butler"]
const ACCESSORIES: Array[String] = ["companion_feather", "zone_hem", "barrage_meteor"]

var _all: Array[AnimatedSprite2D] = []
var _accessories: Array[AnimatedSprite2D] = []


func _ready() -> void:
	var x := 90.0
	for hero in HEROES:
		_add_sprite(hero, Vector2(x, 200))
		x += 110.0
	# Fire Mage: family palette as the base layer, subclass accessories stacked on top in sync.
	_add_sprite("mage_fire", Vector2(x, 200))
	for acc in ACCESSORIES:
		_accessories.append(_add_sprite("mage_fire_acc_" + acc, Vector2(x, 200)))
	var label := Label.new()
	label.text = "1/2/3: Fire Mage accessories   A: attack   W: walk"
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
			sprite.frame = 0  # layers restart together so accessories stay aligned


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_1, KEY_2, KEY_3:
				var layer := _accessories[event.keycode - KEY_1]
				layer.visible = not layer.visible
			KEY_A:
				_play_all("attack")
			KEY_W:
				_play_all("walk")
