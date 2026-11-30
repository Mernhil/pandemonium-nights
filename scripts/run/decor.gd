class_name Decor
extends Node2D
## Scatters meadow props per chunk around the hero (data/decor.json). The layout comes from a hash of
## the chunk, so a place always looks the same. Props stand on their bottom-centre pixel and are
## Y-sorted with the walkers; far chunks are freed.

const KEEP := 2  # chunks around the hero that exist

var follow: Node2D
var parent_for_props: Node2D  # the Y-sorted world
var def: Dictionary
var _chunk_size := 256.0
var _chunks: Dictionary = {}  # Vector2i -> Array of Sprite2D
var _textures: Dictionary = {}
var _weights_total := 0.0
var _center := Vector2i(1 << 30, 0)


func _ready() -> void:
	def = GameData.decor()
	_chunk_size = float(def["tune_chunk"])
	for p: Dictionary in def["props"]:
		_weights_total += float(p["weight"])


func _process(_delta: float) -> void:
	if follow == null:
		return
	var c := Vector2i(floori(follow.position.x / _chunk_size), floori(follow.position.y / _chunk_size))
	if c == _center:
		return
	_center = c
	for y in range(c.y - KEEP, c.y + KEEP + 1):
		for x in range(c.x - KEEP, c.x + KEEP + 1):
			var key := Vector2i(x, y)
			if not _chunks.has(key):
				_chunks[key] = _build(key)
	for key: Vector2i in _chunks.keys():
		if absi(key.x - c.x) > KEEP + 1 or absi(key.y - c.y) > KEEP + 1:
			for s: Sprite2D in _chunks[key]:
				s.queue_free()
			_chunks.erase(key)


## Places a prop standing at `feet` (used for the boss arena ring too).
func place(art: String, feet: Vector2) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = _texture(art)
	s.offset = Vector2(0, -s.texture.get_height() / 2.0)
	s.position = feet
	parent_for_props.add_child(s)
	return s


func _build(key: Vector2i) -> Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(key)
	var out: Array = []
	var count_range: Array = def["tune_props_per_chunk"]
	var origin := Vector2(key) * _chunk_size
	var clear := float(def["tune_keep_clear_of_start"])
	for i in rng.randi_range(int(count_range[0]), int(count_range[1])):
		var feet := origin + Vector2(rng.randf() * _chunk_size, rng.randf() * _chunk_size)
		if feet.length() < clear:
			continue  # the hero starts on open grass
		out.append(place(_pick(rng), feet.round()))
	return out


func _pick(rng: RandomNumberGenerator) -> String:
	var r := rng.randf() * _weights_total
	for p: Dictionary in def["props"]:
		r -= float(p["weight"])
		if r <= 0.0:
			return p["art"]
	return def["props"][0]["art"]


func _texture(art: String) -> Texture2D:
	if not _textures.has(art):
		_textures[art] = load("res://art/props/%s.png" % art)
	return _textures[art]
