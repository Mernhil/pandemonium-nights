class_name WorldMap
extends Node2D
## The haunted meadow, generated each run (data/world.json): grass with darker and drier patches, a
## stream with bridges, paths from the start to themed zones (farm, graveyard, forest, ruins), zone
## props, blockers with collision, a wooded border. Tiles from art/tiles/world_tileset.tres.
##
## Painting: every cell has one material. Materials never touch each other (a cleanup pass leaves grass
## between them), so each tile's four corners hold at most one material and the tile is picked
## directly from the atlas by its corner mask (bit 0 top-left, 1 top-right, 2 bottom-left,
## 3 bottom-right), the same layout the tileset's terrain uses. Fast and seam-free.

const TILE := 16
const GRASS := 0
const DARK := 1
const DRY := 2
const DIRT := 3
const PATH := 4
const FIELD := 5
const STONE := 6
const WATER := 7
const PRIORITY := {WATER: 6, PATH: 5, FIELD: 4, DIRT: 4, STONE: 4, DARK: 1, DRY: 1}

var props_parent: Node2D  # the Y-sorted world
var def: Dictionary
var size := 160
var half := 80
var zones: Array[Dictionary] = []  # {kind, center (px), radius (px), used}
var bounds: Rect2
var _mat: PackedByteArray
var _rng := RandomNumberGenerator.new()
var _layer: TileMapLayer
var _blockers: Dictionary = {}  # Vector2i (32 px cell) -> Array of [pos, radius]
var _bridge_cells: Dictionary = {}  # tile cells walkable over water
var _textures: Dictionary = {}


func generate(seed_value: int) -> void:
	def = GameData.file("world")
	size = int(def["tune_size"])
	half = size / 2
	bounds = Rect2(Vector2(-half, -half) * TILE, Vector2(size, size) * TILE)
	_rng.seed = seed_value
	_mat = PackedByteArray()
	_mat.resize(size * size)
	_noise_patches(seed_value)
	var stream := _stream()
	_place_zones(stream)
	for z in zones:
		_paint_zone(z)
	_road_network()
	_clear_start()
	_separate()
	_paint_tiles()
	for z in zones:
		_zone_props(z)
		_zone_details(z)
	_bridges(stream)
	_border()
	_scatter()


# --- Material grid --------------------------------------------------------------------------

func _i(c: Vector2i) -> int:
	return (c.y + half) * size + (c.x + half)


func _inside(c: Vector2i) -> bool:
	return c.x >= -half and c.y >= -half and c.x < half and c.y < half


func mat_at(c: Vector2i) -> int:
	return _mat[_i(c)] if _inside(c) else GRASS


func _put_mat(c: Vector2i, m: int) -> void:
	if _inside(c) and c.x > -half and c.y > -half and c.x < half - 1 and c.y < half - 1:
		_mat[_i(c)] = m


func _noise_patches(seed_value: int) -> void:
	var a := FastNoiseLite.new()
	a.seed = seed_value
	a.frequency = 0.045
	var b := FastNoiseLite.new()
	b.seed = seed_value + 7
	b.frequency = 0.05
	for y in range(-half, half):
		for x in range(-half, half):
			if a.get_noise_2d(x, y) > float(def["tune_noise_dark"]):
				_put_mat(Vector2i(x, y), DARK)
			elif b.get_noise_2d(x, y) < float(def["tune_noise_dry"]):
				_put_mat(Vector2i(x, y), DRY)


## A stream across the map, away from the start. Returns its centre line: x -> y (cells).
func _stream() -> Dictionary:
	var side := 1 if _rng.randf() < 0.5 else -1
	var y0 := side * _rng.randi_range(26, half - 22)
	var ph := _rng.randf() * TAU
	var w := int(def["tune_stream_width"])
	var line := {}
	for x in range(-half, half):
		var yc := int(round(y0 + 7.0 * sin(x * 0.055 + ph) + 3.0 * sin(x * 0.13 + ph * 2.0)))
		line[x] = yc
		for d in range(-w / 2, w - w / 2):
			_put_mat(Vector2i(x, yc + d), WATER)
	return line


func _place_zones(stream: Dictionary) -> void:
	var kinds: Array[String] = []
	for k: String in def["zones"]:
		for i in int(def["zones"][k]):
			kinds.append(k)
	kinds.shuffle()
	var min_start := float(def["tune_zone_min_from_start"])
	var spacing := float(def["tune_zone_spacing"])
	for k in kinds:
		for attempt in 60:
			var c := Vector2(_rng.randi_range(-half + 16, half - 16), _rng.randi_range(-half + 16, half - 16))
			if c.length() < min_start:
				continue
			var ok := absf(c.y - float(stream.get(int(c.x), 9999))) > 14.0
			for z in zones:
				if c.distance_to((z["center"] as Vector2) / TILE) < spacing:
					ok = false
			if ok:
				zones.append({"kind": k, "center": c * TILE, "cell": Vector2i(c), "radius": 10 * TILE, "used": false})
				break


func _paint_zone(z: Dictionary) -> void:
	var c: Vector2i = z["cell"]
	match z["kind"]:
		"forest":
			_blob(c, 10.0, DARK)
		"ruins":
			_blob(c, 7.0, STONE)
		"graveyard":
			_rect(c - Vector2i(6, 4), Vector2i(13, 9), DIRT)
		"farm":
			_rect(c + Vector2i(-7, -3), Vector2i(10, 7), FIELD)
			_blob(c + Vector2i(7, 2), 3.5, DIRT)


func _blob(c: Vector2i, r: float, m: int) -> void:
	var n := FastNoiseLite.new()
	n.seed = _rng.randi()
	n.frequency = 0.25
	for y in range(-int(r) - 3, int(r) + 4):
		for x in range(-int(r) - 3, int(r) + 4):
			var d := Vector2(x, y * 1.15).length() + n.get_noise_2d(x, y) * 2.0
			if d <= r:
				_put_mat(c + Vector2i(x, y), m)


func _rect(origin: Vector2i, sz: Vector2i, m: int) -> void:
	for y in sz.y:
		for x in sz.x:
			_put_mat(origin + Vector2i(x, y), m)


## Roads: a minimum spanning tree over the start and the zones, so each zone hangs off its nearest
## neighbour and the roads branch instead of all meeting at the start.
func _road_network() -> void:
	var nodes: Array[Vector2] = [Vector2.ZERO]
	for z in zones:
		nodes.append(Vector2(z["cell"]))
	var in_tree := [0]
	while in_tree.size() < nodes.size():
		var best := Vector2i(-1, -1)
		var best_d := INF
		for i: int in in_tree:
			for j in nodes.size():
				if in_tree.has(j):
					continue
				var d := nodes[i].distance_to(nodes[j])
				if d < best_d:
					best_d = d
					best = Vector2i(i, j)
		in_tree.append(best.y)
		_road(nodes[best.x], nodes[best.y])


## A 2-wide winding road between two points (cells), stopping short of zone grounds and water.
func _road(from: Vector2, goal: Vector2) -> void:
	var pos := from
	var wob := FastNoiseLite.new()
	wob.seed = _rng.randi()
	wob.frequency = 0.08
	var steps := 0
	while pos.distance_to(goal) > 6.0 and steps < 400:
		steps += 1
		var dir := (goal - pos).normalized()
		dir = dir.rotated(wob.get_noise_1d(steps) * 0.9)
		pos += dir
		var c := Vector2i(round(pos.x), round(pos.y))
		for o in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)]:
			var cc: Vector2i = c + o
			var m := mat_at(cc)
			if m == WATER or m == FIELD or m == STONE or m == DIRT:
				continue
			_put_mat(cc, PATH)


func _clear_start() -> void:
	var r := int(def["tune_start_clear"])
	for y in range(-r, r + 1):
		for x in range(-r, r + 1):
			var c := Vector2i(x, y)
			if Vector2(x, y).length() <= r and (mat_at(c) == DARK or mat_at(c) == DRY):
				_put_mat(c, GRASS)


## Different materials never touch: the weaker one gives way to grass. Lone cells are dropped.
func _separate() -> void:
	for pass_i in 3:
		var changed := false
		for y in range(-half, half):
			for x in range(-half, half):
				var c := Vector2i(x, y)
				var m := mat_at(c)
				if m == GRASS:
					continue
				var same := 0
				for dy in range(-1, 2):
					for dx in range(-1, 2):
						if dx == 0 and dy == 0:
							continue
						var o := mat_at(c + Vector2i(dx, dy))
						if o == m:
							same += 1
						elif o != GRASS and int(PRIORITY.get(o, 0)) >= int(PRIORITY.get(m, 0)):
							_put_mat(c, GRASS)
							changed = true
				if mat_at(c) != GRASS and same < 2:
					_put_mat(c, GRASS)
					changed = true
		if not changed:
			break


# --- Tiles ----------------------------------------------------------------------------------

func _paint_tiles() -> void:
	_layer = TileMapLayer.new()
	_layer.tile_set = load("res://art/tiles/world_tileset.tres")
	_layer.z_index = -100
	add_child(_layer)
	for y in range(-half, half - 1):
		for x in range(-half, half - 1):
			# The tile at (x, y) takes its four corners from the cells (x, y) .. (x + 1, y + 1).
			var corners := [mat_at(Vector2i(x, y)), mat_at(Vector2i(x + 1, y)), mat_at(Vector2i(x, y + 1)), mat_at(Vector2i(x + 1, y + 1))]
			var m := 0
			for k in corners:
				if k != GRASS:
					m = k
			var mask := 0
			for b in 4:
				if corners[b] == m and m != GRASS:
					mask |= 1 << b
			var cell := Vector2i(x, y)
			var h := absi(hash(cell)) % 4
			if m == GRASS or mask == 0:
				_layer.set_cell(cell, 1, Vector2i(5, h))
			elif m == WATER:
				_layer.set_cell(cell, WATER, Vector2i(0, mask))
			elif mask == 15:
				_layer.set_cell(cell, m, Vector2i(4, h))
			else:
				_layer.set_cell(cell, m, Vector2i(mask % 4, mask / 4))
	# Tile (x, y) is drawn at cell (x, y) but shows the corners between cells: shift by half a tile so
	# material cells sit under their own centres.
	_layer.position = Vector2(TILE, TILE) * 0.5


# --- Props and collision --------------------------------------------------------------------

func place(art: String, feet: Vector2) -> Node2D:
	var node: Node2D
	if ResourceLoader.exists("res://art/%s/%s.tres" % [art, art]):
		var s := AnimatedSprite2D.new()
		s.sprite_frames = GameData.sprite_frames(art)
		s.play(s.sprite_frames.get_animation_names()[0])
		s.frame = randi() % s.sprite_frames.get_frame_count(s.animation)
		var tex := s.sprite_frames.get_frame_texture(s.animation, 0)
		s.offset = Vector2(0, -tex.get_height() / 2.0)
		node = s
	else:
		if not _textures.has(art):
			_textures[art] = load("res://art/props/%s.png" % art)
		var sp := Sprite2D.new()
		sp.texture = _textures[art]
		sp.offset = Vector2(0, -sp.texture.get_height() / 2.0)
		node = sp
	node.position = feet.round()
	props_parent.add_child(node)
	var r := float(def["blockers"].get(art, 0))
	if r > 0.0:
		_add_blocker(feet, r)
	return node


func _add_blocker(at: Vector2, r: float) -> void:
	var c := Vector2i(floori(at.x / 32.0), floori(at.y / 32.0))
	if not _blockers.has(c):
		_blockers[c] = []
	_blockers[c].append([at, r])


## Water (unless bridged) and blocker props stop walkers.
func is_blocked(pos: Vector2) -> bool:
	if not bounds.grow(-8).has_point(pos):
		return true
	var cell := Vector2i(floori(pos.x / TILE), floori(pos.y / TILE))
	if mat_at(cell) == WATER and not _bridge_cells.has(cell):
		return true
	var c := Vector2i(floori(pos.x / 32.0), floori(pos.y / 32.0))
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			for b: Array in _blockers.get(c + Vector2i(dx, dy), []):
				var d := pos - (b[0] as Vector2)
				d.y *= 1.6  # footprints are flatter than they are wide
				if d.length() < float(b[1]):
					return true
	return false


## Moves from `from` by `step`, sliding along walls. Returns the new position.
func slide(from: Vector2, step: Vector2) -> Vector2:
	var to := from + step
	if not is_blocked(to):
		return to
	var x_only := from + Vector2(step.x, 0)
	if not is_blocked(x_only):
		return x_only
	var y_only := from + Vector2(0, step.y)
	if not is_blocked(y_only):
		return y_only
	return from if not is_blocked(from) else to


func _px(c: Vector2i) -> Vector2:
	return Vector2(c) * TILE + Vector2(TILE, TILE) * 0.5


func _zone_props(z: Dictionary) -> void:
	var c: Vector2i = z["cell"]
	var at: Vector2 = z["center"]
	match z["kind"]:
		"farm":
			var f0 := _px(c + Vector2i(-7, -3))
			for k in 5:  # fences along the top and bottom of the field
				place("prop_fence_segment", f0 + Vector2(16 + k * 32, -10))
				place("prop_fence_segment", f0 + Vector2(16 + k * 32, 7 * TILE + 8))
			place("prop_farmhouse", _px(c + Vector2i(9, -3)))
			place("prop_well", _px(c + Vector2i(6, 4)))
			place("prop_cart", _px(c + Vector2i(10, 4)))
			for k in 3:
				place(["prop_haystack", "prop_hay_pile", "prop_pumpkins"][k], f0 + Vector2(_rng.randf_range(10, 150), _rng.randf_range(14, 100)))
			place("prop_scarecrow_decor", f0 + Vector2(80, 56))
		"graveyard":
			var g0 := _px(c - Vector2i(6, 4))
			for k in 6:  # walls on three sides, a gate in the front
				place("prop_cemetery_wall", g0 + Vector2(16 + k * 32, -6))
			for k in 3:
				place("prop_cemetery_wall", g0 + Vector2(k * 32 + 16, 9 * TILE))
				place("prop_cemetery_wall", g0 + Vector2(13 * TILE - k * 32 - 16, 9 * TILE))
			place("prop_cemetery_gate", g0 + Vector2(6.5 * TILE, 9 * TILE + 2))
			place("prop_crypt", g0 + Vector2(10.5 * TILE, 3 * TILE))
			for row in 3:
				for col in 4:
					place("prop_grave" if (row + col) % 3 else "prop_grave_cross", g0 + Vector2(24 + col * 30 + _rng.randf_range(-3, 3), 44 + row * 30))
			place("prop_bare_tree", g0 + Vector2(-14, 40))
			place("prop_lantern", g0 + Vector2(5.5 * TILE, 9 * TILE + 10))
			place("prop_lantern", g0 + Vector2(7.5 * TILE, 9 * TILE + 10))
		"forest":
			for k in 16:
				var p := at + Vector2.from_angle(_rng.randf() * TAU) * _rng.randf_range(20, 150)
				var art: String = ["prop_pine", "prop_pine", "prop_pine_small", "prop_bush_large", "prop_fallen_log", "prop_mushrooms", "prop_rock_mossy", "prop_tall_grass_1"][k % 8]
				if not is_blocked(p):
					place(art, p)
			for k in 2:
				place("prop_blocker_tree", at + Vector2.from_angle(_rng.randf() * TAU) * _rng.randf_range(60, 130))
		"ruins":
			place("prop_arch", at + Vector2(0, -30))
			place("prop_statue_broken", at + Vector2(-50, 10))
			place("prop_column_fallen", at + Vector2(40, 30))
			for k in 6:
				var a := TAU * k / 6.0 + 0.3
				place(["prop_pillar", "prop_pillar_broken", "prop_ruin_wall"][k % 3], at + Vector2(cos(a) * 95, sin(a) * 60))
			place("prop_blocker_boulder", at + Vector2(-110, -50))


## Small details scattered inside a zone (data/world.json zone_details), on free ground.
func _zone_details(z: Dictionary) -> void:
	var d: Dictionary = def.get("zone_details", {}).get(z["kind"], {})
	if d.is_empty():
		return
	var weights: Dictionary = d["props"]
	var total := 0.0
	for k: String in weights:
		total += float(weights[k])
	for i in int(d["count"]):
		var p: Vector2 = (z["center"] as Vector2) + Vector2.from_angle(_rng.randf() * TAU) * sqrt(_rng.randf()) * float(d["radius"])
		var c := Vector2i(floori(p.x / TILE), floori(p.y / TILE))
		if mat_at(c) == WATER or mat_at(c) == PATH or is_blocked(p):
			continue
		var r := _rng.randf() * total
		for k: String in weights:
			r -= float(weights[k])
			if r <= 0.0:
				place(k, p)
				break


func _bridges(stream: Dictionary) -> void:
	# Wherever a path ran into the stream, a bridge carries it across.
	var done := {}
	for x in range(-half + 2, half - 2):
		var yc: int = stream[x]
		var near_path := false
		for dy in [-3, -2, 2, 3]:
			if mat_at(Vector2i(x, yc + dy)) == PATH:
				near_path = true
		if not near_path or done.has(x / 6):
			continue
		done[x / 6] = true
		place("prop_bridge_v", _px(Vector2i(x, yc)) + Vector2(8, 24))
		for dy in range(-3, 4):
			for dx in range(-1, 2):
				_bridge_cells[Vector2i(x + dx, yc + dy)] = true


func _border() -> void:
	var every := int(def["tune_border_blocker_every"])
	var arts := ["prop_blocker_tree", "prop_blocker_thicket", "prop_blocker_tree", "prop_pine"]
	for k in range(-half + 1, half - 1, every):
		for p in [Vector2i(k, -half + 1), Vector2i(k, half - 2), Vector2i(-half + 1, k), Vector2i(half - 2, k)]:
			place(arts[_rng.randi() % arts.size()], _px(p) + Vector2(_rng.randf_range(-6, 6), _rng.randf_range(-4, 4)))


func _scatter() -> void:
	var weights: Dictionary = def["scatter"]
	var total := 0.0
	for k: String in weights:
		total += float(weights[k])
	var n := int(size * size / 100.0 * float(def["tune_scatter_per_100_cells"]))
	for i in n:
		var c := Vector2i(_rng.randi_range(-half + 3, half - 4), _rng.randi_range(-half + 3, half - 4))
		var m := mat_at(c)
		if m == WATER or m == PATH or m == FIELD or m == STONE or m == DIRT:
			continue
		if Vector2(c).length() < 4.0:
			continue
		var r := _rng.randf() * total
		var pick := ""
		for k: String in weights:
			r -= float(weights[k])
			if r <= 0.0:
				pick = k
				break
		var p := _px(c) + Vector2(_rng.randf_range(-6, 6), _rng.randf_range(-6, 6))
		if pick != "" and not is_blocked(p):
			place(pick, p)


## A spot for a map event: the nearest unused zone of the fitting kind within reach, else open grass.
func spot_for(event_kind: String, near: Vector2, min_d: float, max_d: float) -> Vector2:
	var want: String = def["events_by_zone"].get(event_kind, "")
	var best: Dictionary = {}
	var best_d := INF
	for z in zones:
		if z["kind"] != want or z["used"]:
			continue
		var d := near.distance_to(z["center"])
		if d >= min_d and d <= max_d and d < best_d:
			best_d = d
			best = z
	if not best.is_empty():
		best["used"] = true
		return (best["center"] as Vector2) + Vector2(0, 40)
	for attempt in 30:
		var p := near + Vector2.from_angle(_rng.randf() * TAU) * _rng.randf_range(min_d, max_d)
		p = p.clamp(bounds.position + Vector2(64, 64), bounds.end - Vector2(64, 64))
		if not is_blocked(p) and not is_blocked(p + Vector2(30, 0)) and not is_blocked(p - Vector2(30, 0)):
			return p
	return near + Vector2(min_d, 0)


## Direction a walker should take toward the hero; ZERO = steer straight (the meadow is open ground).
func flow_dir(_pos: Vector2) -> Vector2:
	return Vector2.ZERO
