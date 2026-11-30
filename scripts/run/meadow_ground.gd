class_name MeadowGround
extends Node2D
## Endless grass: draws only the 16x16 tiles around the camera, redrawn when the camera crosses a tile.
## The tile for each cell is picked from a hash of its coordinates, so the ground never changes under you.

const TILE := 16
const VARIANTS: Array[String] = ["tile_grass_0", "tile_grass_1", "tile_grass_2", "tile_grass_3"]
const WEIGHTS: Array[int] = [70, 15, 10, 5]  # percent per variant
const MARGIN := 2

var follow: Node2D
var _textures: Array[Texture2D] = []
var _cell := Vector2i(1 << 30, 0)


func _ready() -> void:
	z_index = -100
	for key in VARIANTS:
		_textures.append(load("res://art/tiles/%s.png" % key) as Texture2D)


func _process(_delta: float) -> void:
	if follow == null:
		return
	var cell := Vector2i(floori(follow.global_position.x / TILE), floori(follow.global_position.y / TILE))
	if cell != _cell:
		_cell = cell
		queue_redraw()


func _draw() -> void:
	var view := get_viewport_rect().size
	var half := Vector2i(ceili(view.x / TILE / 2.0) + MARGIN, ceili(view.y / TILE / 2.0) + MARGIN)
	for y in range(_cell.y - half.y, _cell.y + half.y + 1):
		for x in range(_cell.x - half.x, _cell.x + half.x + 1):
			draw_texture(_textures[_variant(x, y)], Vector2(x * TILE, y * TILE))


func _variant(x: int, y: int) -> int:
	var h := absi((x * 73856093) ^ (y * 19349663)) % 100
	for i in WEIGHTS.size():
		h -= WEIGHTS[i]
		if h < 0:
			return i
	return 0
