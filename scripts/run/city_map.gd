class_name CityMap
extends WorldMap
## Ember Street (District 1), generated each run from data/world_ember.json: a street grid with
## city blocks. Each block has a sidewalk ring and either a building (solid: roof tiles on top,
## shopfronts along its south side) or a landmark (parking lot, club row, back alley, burnt plaza).
## Lamps, neon and fires carry PointLight2D lights; the run tints everything else dark.
## Walkers follow a flow field toward the hero so they go round buildings instead of piling up.

const ASPHALT := 0
const WORN := 1
const SIDEWALK := 2
const ALLEY := 3
const PLAZA := 4
const LOT := 5
const SCORCHED := 6
const PUDDLE := 7
const ROOF_SOURCE := 8
const FLOW_CELL := 32
const FLOW_RADIUS := 36  # flow cells around the hero
const FLOW_EVERY := 0.35

var blocks: Array[Dictionary] = []  # {rect: Rect2i (cells, with sidewalk), inner: Rect2i, kind, edge}
var _solid: PackedByteArray
var _roofs: TileMapLayer
var _light_tex: Texture2D
var _flickers: Array[PointLight2D] = []
var _flow: Dictionary = {}  # Vector2i flow cell -> distance (steps) from the hero
var _flow_left := 0.0
var _flow_origin := Vector2i(1 << 20, 0)
var hero: Node2D  # set by the run: the flow field follows it
var _clouds: Array[Dictionary] = []  # {node, base, along, phase}: the drifting cloud border
var _placed: Array[Node2D] = []  # every prop this map placed (lights hang off them as meta "lights")


func generate(seed_value: int) -> void:
	def = GameData.file("world")
	size = int(def["tune_size"])
	half = size / 2
	bounds = Rect2(Vector2(-half, -half) * TILE, Vector2(size, size) * TILE)
	_rng.seed = seed_value
	_mat = PackedByteArray()
	_mat.resize(size * size)
	_solid = PackedByteArray()
	_solid.resize(size * size)
	_light_tex = _make_light_texture()
	_layout_blocks()
	_pick_landmarks()
	for b in blocks:
		_paint_block(b)
	_street_patches(seed_value)
	_paint_tiles_from("res://art/tiles/city_tileset.tres")
	_roofs = TileMapLayer.new()
	_roofs.tile_set = load("res://art/tiles/city_tileset.tres")
	_roofs.z_index = -99
	_roofs.modulate = Color(1.4, 1.32, 1.6)  # roofs catch the city glow, so blocks never read as black holes
	add_child(_roofs)
	for b in blocks:
		_build_block(b)
	_street_furniture()
	_cars()
	_cloud_border()


# --- Layout ---------------------------------------------------------------------------------

## Cell intervals [start, end) of blocks along one axis; a street is centred on 0.
func _axis_blocks() -> Array[Vector2i]:
	var street := int(def["tune_street"])
	var lo := int(def["tune_block_min"])
	var hi := int(def["tune_block_max"])
	var out: Array[Vector2i] = []
	var s := street - street / 2
	while s < half - 1:
		var w := _rng.randi_range(lo, hi)
		var e := s + w
		if half - 1 - e < lo:
			e = half - 1  # the last block runs to the map edge
		out.append(Vector2i(s, e))
		s = e + street
	var e2 := -street / 2
	while e2 > -half + 1:
		var w := _rng.randi_range(lo, hi)
		var s2 := e2 - w
		if s2 - (-half + 1) < lo:
			s2 = -half + 1
		out.append(Vector2i(s2, e2))
		e2 = s2 - street
	return out


func _layout_blocks() -> void:
	var xs := _axis_blocks()
	var ys := _axis_blocks()
	for bx in xs:
		for by in ys:
			var r := Rect2i(bx.x, by.x, bx.y - bx.x, by.y - by.x)
			var sw := int(def["tune_sidewalk"])
			var inner := r.grow(-sw)
			var edge := bx.x <= -half + 1 or bx.y >= half - 1 or by.x <= -half + 1 or by.y >= half - 1
			blocks.append({"rect": r, "inner": inner, "kind": "building", "edge": edge})


func _pick_landmarks() -> void:
	var kinds: Array[String] = []
	for k: String in def["landmarks"]:
		for i in int(def["landmarks"][k]):
			kinds.append(k)
	kinds.shuffle()
	var free := blocks.filter(func(b: Dictionary) -> bool:
		return not b["edge"] and Vector2(b["rect"].get_center()).length() > 18.0 and (b["inner"] as Rect2i).size.x >= 8 and (b["inner"] as Rect2i).size.y >= 8)
	free.shuffle()
	for k in kinds:
		for b: Dictionary in free:
			if b["kind"] != "building":
				continue
			var near := false
			for o in zones:
				if Vector2(b["rect"].get_center()).distance_to(Vector2(o["cell"])) < 26.0:
					near = true
			if near:
				continue
			b["kind"] = k
			var c: Vector2i = (b["rect"] as Rect2i).get_center()
			zones.append({"kind": k, "center": _px(c), "cell": c, "radius": 8 * TILE, "used": false, "block": b})
			break


# --- Ground ---------------------------------------------------------------------------------

func _fill(r: Rect2i, m: int) -> void:
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			_put_mat(Vector2i(x, y), m)


func _set_solid(r: Rect2i) -> void:
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			var c := Vector2i(x, y)
			if _inside(c):
				_solid[_i(c)] = 1


func _paint_block(b: Dictionary) -> void:
	var r: Rect2i = b["rect"]
	match b["kind"]:
		"parking_lot":
			_fill(r, LOT)
		"burnt_plaza":
			_fill(r, PLAZA)
		"back_alley":
			_fill(r, ALLEY)
		_:
			_fill(r, SIDEWALK)


## Puddles and worn patches on open street only (never touching another material).
func _street_patches(seed_value: int) -> void:
	var a := FastNoiseLite.new()
	a.seed = seed_value + 3
	a.frequency = 0.09
	var w := FastNoiseLite.new()
	w.seed = seed_value + 11
	w.frequency = 0.05
	var marks := {}
	for y in range(-half + 2, half - 2):
		for x in range(-half + 2, half - 2):
			var c := Vector2i(x, y)
			var all_asphalt := true
			for dy in range(-2, 3):
				for dx in range(-2, 3):
					if mat_at(c + Vector2i(dx, dy)) != ASPHALT:
						all_asphalt = false
			if not all_asphalt:
				continue
			if a.get_noise_2d(x, y) > float(def["tune_puddle_noise"]):
				marks[c] = PUDDLE
			elif w.get_noise_2d(x, y) > float(def["tune_worn_noise"]):
				marks[c] = WORN
	for c: Vector2i in marks:
		_put_mat(c, marks[c])
	# Lone cells would show as specks: drop them.
	for c: Vector2i in marks:
		var same := 0
		for dy in range(-1, 2):
			for dx in range(-1, 2):
				if (dx != 0 or dy != 0) and mat_at(c + Vector2i(dx, dy)) == marks[c]:
					same += 1
		if same < 3:
			_put_mat(c, ASPHALT)


func _paint_tiles_from(path: String) -> void:
	_layer = TileMapLayer.new()
	_layer.tile_set = load(path)
	_layer.z_index = -100
	add_child(_layer)
	for y in range(-half, half - 1):
		for x in range(-half, half - 1):
			var corners := [mat_at(Vector2i(x, y)), mat_at(Vector2i(x + 1, y)), mat_at(Vector2i(x, y + 1)), mat_at(Vector2i(x + 1, y + 1))]
			var m := 0
			for k in corners:
				if k != ASPHALT:
					m = k
			var mask := 0
			for bit in 4:
				if corners[bit] == m and m != ASPHALT:
					mask |= 1 << bit
			var cell := Vector2i(x, y)
			var h := absi(hash(cell)) % 4
			if m == ASPHALT or mask == 0:
				_layer.set_cell(cell, 1, Vector2i(5, h))
			elif m == PUDDLE:
				_layer.set_cell(cell, PUDDLE, Vector2i(0, mask))
			elif mask == 15:
				_layer.set_cell(cell, m, Vector2i(4, h))
			else:
				_layer.set_cell(cell, m, Vector2i(mask % 4, mask / 4))
	_layer.position = Vector2(TILE, TILE) * 0.5


# --- Buildings and landmarks ----------------------------------------------------------------

## A building on rect r (cells): roof on all but the last 3 rows, shopfronts along the bottom.
func _building(r: Rect2i, facade_set: String) -> void:
	if r.size.x % 2 == 1:
		r.size.x -= 1
	if r.size.x < 2 or r.size.y < 5:
		return
	_set_solid(r)
	var roof_end := r.end.y - 3
	for y in range(r.position.y, roof_end):
		for x in range(r.position.x, r.end.x):
			var col := 0 if x == r.position.x else 2 if x == r.end.x - 1 else 1
			var row := 0 if y == r.position.y else 1
			var at := Vector2i(col, row)
			if row == 1 and col == 1 and absi(hash(Vector2i(x, y))) % 5 == 0:
				at = Vector2i(absi(hash(Vector2i(y, x))) % 3, 2)
			_roofs.set_cell(Vector2i(x, y), ROOF_SOURCE, at)
	var weights: Dictionary = def["facades"].get(facade_set, def["facades"]["default"])
	for k in r.size.x / 2:
		place(_weighted(weights), Vector2((r.position.x + k * 2 + 1) * TILE, r.end.y * TILE))
	# Rooftop clutter, kept away from the roof's top edge so it never overlaps the street behind.
	var roof_rows := roof_end - r.position.y
	if roof_rows >= 5:
		for i in maxi(1, r.size.x * roof_rows / 40):
			var p := Vector2(_rng.randf_range(r.position.x + 1.5, r.end.x - 1.5) * TILE, _rng.randf_range(r.position.y + 3.0, roof_end - 0.5) * TILE)
			place(_weighted(def["roof_props"]), p)


func _build_block(b: Dictionary) -> void:
	var inner: Rect2i = b["inner"]
	var r: Rect2i = b["rect"]
	match b["kind"]:
		"building":
			_building(inner, "default")
		"club_row":
			_building(inner, "club_row")
			var y := float(inner.end.y * TILE + 10)
			for k in range(1, inner.size.x / 2, 2):
				place("prop_velvet_rope", Vector2((inner.position.x + k * 2 + 1) * TILE, y))
			place("prop_neon_sign", Vector2(inner.position.x * TILE - 4, y + 6))
			place("prop_neon_sign", Vector2(inner.end.x * TILE + 4, y + 6))
		"back_alley":
			# Two buildings with a 3-cell alley between them; the alley is full of junk and fire.
			var mid := inner.position.x + inner.size.x / 2
			_building(Rect2i(inner.position.x, inner.position.y, mid - 1 - inner.position.x, inner.size.y), "default")
			_building(Rect2i(mid + 2, inner.position.y, inner.end.x - mid - 2, inner.size.y), "default")
			var ax := float(mid + 0.5) * TILE
			for k in 4:
				var y := float(inner.position.y + 2 + k * (inner.size.y - 3) / 4.0) * TILE
				place(["prop_dumpster", "prop_fire_barrel", "prop_trash_bags", "prop_crate_city"][k % 4], Vector2(ax + _rng.randf_range(-8, 8), y))
		"parking_lot":
			var cols := maxi(2, r.size.x / 3 - 1)
			for row in [r.position.y + 3, r.position.y + r.size.y / 2 + 2]:
				for k in cols:
					var x := float(r.position.x + 2 + k * 3) * TILE
					place("prop_parking_line", Vector2(x, row * TILE + 12))
					if _rng.randf() < 0.35 and k < cols - 1:
						place(["prop_car_wreck_0", "prop_car_wreck_1", "prop_car_wreck_2"][_rng.randi() % 3], Vector2(x + 24, row * TILE + 10))
			place("prop_street_lamp", _px(r.position + Vector2i(1, 1)))
			place("prop_street_lamp", _px(r.end - Vector2i(2, 2)))
		"burnt_plaza":
			var c := _px(r.get_center())
			place("prop_fountain_broken", c)
			place("prop_bus_burnt", c + Vector2(0, -float(r.size.y) * TILE * 0.32))
			place("prop_bench_city", c + Vector2(-70, 40))
			place("prop_bench_city", c + Vector2(70, 40))
			place("prop_fire_barrel", c + Vector2(-60, -10))
			place("prop_car_burning", c + Vector2(64, -14))
			place("prop_lamp_broken", c + Vector2(-90, 60))


## Lamps along the sidewalks (outer edge, facing the street), signs and street junk near shopfronts.
func _street_furniture() -> void:
	var every := int(def["tune_lamp_every"])
	for b in blocks:
		if b["kind"] in ["parking_lot", "burnt_plaza"]:
			continue
		var r: Rect2i = b["rect"]
		var k := 0
		for x in range(r.position.x + 2, r.end.x - 1, every):
			var south := Vector2((x + 0.5) * TILE, r.end.y * TILE - 2)
			if not is_blocked(south):
				place("prop_street_lamp" if (k + x) % 5 else "prop_lamp_broken", south)
			k += 1
		for x in range(r.position.x + 1, r.end.x - 1, 3):
			if _rng.randf() < 0.22:
				var p := Vector2((x + 0.5) * TILE + _rng.randf_range(-4, 4), (r.end.y - 1) * TILE + _rng.randf_range(-2, 6))
				if not is_blocked(p):
					place(_weighted(def["street_props"]), p)
		if not b["edge"] and _rng.randf() < 0.18:
			var p := Vector2((r.position.x + 0.5) * TILE, (r.get_center().y + 0.5) * TILE)
			if not is_blocked(p):
				place("prop_neon_sign", p)


func _cars() -> void:
	var n := int(size * size / 100.0 * float(def["tune_cars_per_100_cells"]))
	for i in n:
		var c := Vector2i(_rng.randi_range(-half + 3, half - 4), _rng.randi_range(-half + 3, half - 4))
		if Vector2(c).length() < 10.0 or mat_at(c) == SIDEWALK or _solid[_i(c)] == 1:
			continue
		var on_street := mat_at(c) == ASPHALT or mat_at(c) == WORN or mat_at(c) == PUDDLE
		if not on_street:
			continue
		var p := _px(c)
		if is_blocked(p) or is_blocked(p + Vector2(20, 0)) or is_blocked(p - Vector2(20, 0)):
			continue
		var art: String = "prop_car_burning" if _rng.randf() < float(def["tune_burning_car_chance"]) else ["prop_car_wreck_0", "prop_car_wreck_1", "prop_car_wreck_2"][_rng.randi() % 3]
		var node := place(art, p)
		if _rng.randf() < 0.5:
			(node as Node2D).scale.x = -1.0


func _weighted(weights: Dictionary) -> String:
	var total := 0.0
	for k: String in weights:
		total += float(weights[k])
	var r := _rng.randf() * total
	for k: String in weights:
		r -= float(weights[k])
		if r <= 0.0:
			return k
	return weights.keys()[0]


# --- Props, lights, collision ---------------------------------------------------------------

func place(art: String, feet: Vector2) -> Node2D:
	var node := super.place(art, feet)
	node.set_meta("art", art)
	_placed.append(node)
	var lights: Array[PointLight2D] = []
	for l: Array in def["lights"].get(art, []):
		var light := PointLight2D.new()
		light.texture = _light_tex
		light.color = Color(String(l[2]))
		light.texture_scale = float(l[3]) / 128.0
		light.energy = float(l[4])
		light.position = feet.round() + Vector2(float(l[0]), float(l[1]))
		props_parent.add_child(light)
		lights.append(light)
		if l.size() > 5 and bool(l[5]):
			light.set_meta("base", light.energy)
			_flickers.append(light)
	if not lights.is_empty():
		node.set_meta("lights", lights)
	return node


## Lights within `rect` (the smoke report prints how many lights the camera sees: the GPU budget).
func lights_in(rect: Rect2) -> int:
	var n := 0
	for node in _placed:
		if is_instance_valid(node) and rect.grow(64).has_point(node.position):
			n += (node.get_meta("lights", []) as Array).size()
	return n


# --- Boss arena -----------------------------------------------------------------------------

## Where the boss arena closes: the centre of the parking lot or burnt plaza nearest `near`. Those
## blocks are open ground with a street all round, so a ring up to about 200 px never reaches a
## building. Falls back to `near` when the map has neither.
func arena_spot(near: Vector2) -> Vector2:
	var best := near
	var best_d := INF
	for z in zones:
		if not (z["kind"] in ["parking_lot", "burnt_plaza"]):
			continue
		var d := near.distance_to(z["center"])
		if d < best_d:
			best_d = d
			best = z["center"]
	return best


## Clears the arena ring: props and their blockers and lights go (parking lines stay), and any building
## cell inside it loses its roof and its collision, so neither the hero nor the boss is ever on a roof.
func clear_arena(center: Vector2, radius: float) -> void:
	var keep: Array[Node2D] = []
	for node in _placed:
		if not is_instance_valid(node):
			continue
		if node.position.distance_to(center) > radius or String(node.get_meta("art", "")) == "prop_parking_line":
			keep.append(node)
			continue
		for light: PointLight2D in node.get_meta("lights", []):
			_flickers.erase(light)
			light.queue_free()
		node.queue_free()
	_placed = keep
	for c: Vector2i in _blockers.keys():
		var list: Array = (_blockers[c] as Array).filter(func(b: Array) -> bool:
			return (b[0] as Vector2).distance_to(center) > radius)
		if list.is_empty():
			_blockers.erase(c)
		else:
			_blockers[c] = list
	var r_cells := ceili(radius / TILE) + 1
	var mid := Vector2i(floori(center.x / TILE), floori(center.y / TILE))
	for y in range(mid.y - r_cells, mid.y + r_cells + 1):
		for x in range(mid.x - r_cells, mid.x + r_cells + 1):
			var cell := Vector2i(x, y)
			if not _inside(cell) or _px(cell).distance_to(center) > radius:
				continue
			_solid[_i(cell)] = 0
			_roofs.erase_cell(cell)
	_flow.clear()
	_flow_origin = Vector2i(1 << 20, 0)


func _make_light_texture() -> Texture2D:
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 1))
	g.set_color(1, Color(1, 1, 1, 0))
	g.add_point(0.45, Color(1, 1, 1, 0.45))
	var t := GradientTexture2D.new()
	t.gradient = g
	t.fill = GradientTexture2D.FILL_RADIAL
	t.fill_from = Vector2(0.5, 0.5)
	t.fill_to = Vector2(1.0, 0.5)
	t.width = 256
	t.height = 256
	return t


func is_blocked(pos: Vector2) -> bool:
	if not bounds.grow(-float(def["tune_cloud_block_px"])).has_point(pos):  # nobody walks into the cloud wall
		return true
	var cell := Vector2i(floori(pos.x / TILE), floori(pos.y / TILE))
	if _inside(cell) and _solid[_i(cell)] == 1:
		return true
	var c := Vector2i(floori(pos.x / 32.0), floori(pos.y / 32.0))
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			for b: Array in _blockers.get(c + Vector2i(dx, dy), []):
				var d := pos - (b[0] as Vector2)
				d.y *= 1.6
				if d.length() < float(b[1]):
					return true
	return false


## Events go to the open part of their landmark: the lot, the plaza, the alley, the club's sidewalk.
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
		var b: Dictionary = best["block"]
		var inner: Rect2i = b["inner"]
		match best["kind"]:
			"club_row":
				return Vector2(_px(inner.get_center()).x, (inner.end.y + 1) * TILE)
			"back_alley":
				return Vector2((inner.position.x + inner.size.x / 2 + 0.5) * TILE, _px(inner.get_center()).y)
			"burnt_plaza":
				return (best["center"] as Vector2) + Vector2(0, 48)
			_:
				return best["center"]
	return super.spot_for(event_kind, near, min_d, max_d)


## A thin border of dark cloud banks rings the map, so its edge never shows as a straight line; lit pink and dark red
## from below, unshaded so the night tint does not swallow the neon, drifting slowly back and forth.
func _cloud_border() -> void:
	var depth := float(def["tune_cloud_depth_px"])
	var every := float(def["tune_cloud_every_px"])
	var texs: Array[Texture2D] = []
	for k in 4:
		texs.append(load("res://art/props/prop_cloud_%d.png" % k))
	# A thin border, not a wall: two rows of smaller banks (inward px, scale, alpha); the walk-in limit
	# (tune_cloud_block_px) keeps the hero at the fringe, so nobody can hide in them.
	var rows := [[depth, 0.65, 1.0], [2.0, 0.85, 1.0]]
	for side in 4:
		var vertical := side >= 2
		var length := bounds.size.y if vertical else bounds.size.x
		var step := every * (0.6 if vertical else 1.0)  # the banks are wide and low: closer on the sides
		for row in rows.size():
			var layer := Node2D.new()
			layer.z_index = 40 + row  # the outer row on top, so the very edge is solid cloud
			add_child(layer)
			var n := int(length / step) + 2
			for i in n:
				var t := (float(i) + (0.5 if row % 2 == 1 else 0.0)) * step - step * 0.5 + _rng.randf_range(-12, 12)
				var inward := float(rows[row][0]) + _rng.randf_range(-10, 10)
				var p: Vector2
				match side:
					0: p = Vector2(bounds.position.x + t, bounds.position.y + inward)
					1: p = Vector2(bounds.position.x + t, bounds.end.y - inward - 14.0)
					# the banks are wide: on the sides their centre sits outside, so the band is as thin as on top
					2: p = Vector2(bounds.position.x + inward - 44.0, bounds.position.y + t)
					_: p = Vector2(bounds.end.x - inward + 44.0, bounds.position.y + t)
				var c := Sprite2D.new()
				c.texture = texs[_rng.randi() % texs.size()]
				c.material = Night.unshaded()
				c.flip_h = _rng.randf() < 0.5
				c.scale = Vector2.ONE * float(rows[row][1]) * _rng.randf_range(0.9, 1.15)
				c.modulate.a = float(rows[row][2])
				c.position = p
				layer.add_child(c)
				_clouds.append({"node": c, "base": p, "along": Vector2(0, 1) if vertical else Vector2(1, 0),
					"phase": _rng.randf() * TAU, "speed": _rng.randf_range(0.6, 1.4)})


func _process(delta: float) -> void:
	var now := Time.get_ticks_msec() / 1000.0
	var drift := float(def["tune_cloud_drift_px"])
	var rate := float(def["tune_cloud_drift_speed"])
	for c in _clouds:
		(c["node"] as Node2D).position = (c["base"] as Vector2) + (c["along"] as Vector2) * sin(now * rate * float(c["speed"]) + float(c["phase"])) * drift
	for l in _flickers:
		l.energy = float(l.get_meta("base")) * (0.8 + 0.25 * sin(Time.get_ticks_msec() * 0.013 + l.position.x) + randf() * 0.1)
	if hero == null:
		return
	_flow_left -= delta
	if _flow_left <= 0.0:
		_flow_left = FLOW_EVERY
		_build_flow(hero.position)


# --- Flow field -----------------------------------------------------------------------------

func _flow_cell(p: Vector2) -> Vector2i:
	return Vector2i(floori(p.x / FLOW_CELL), floori(p.y / FLOW_CELL))


func _flow_walkable(c: Vector2i) -> bool:
	var fine := Vector2i(c.x * 2, c.y * 2)
	var open := 0
	for o in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)]:
		var f: Vector2i = fine + o
		if _inside(f) and _solid[_i(f)] == 0:
			open += 1
	return open >= 2


func _build_flow(at: Vector2) -> void:
	var start := _flow_cell(at)
	if start == _flow_origin and not _flow.is_empty():
		return
	_flow_origin = start
	_flow = {start: 0}
	var queue: Array[Vector2i] = [start]
	var head := 0
	var dirs := [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]
	while head < queue.size():
		var c := queue[head]
		head += 1
		var d: int = _flow[c]
		for o: Vector2i in dirs:
			var n := c + o
			if _flow.has(n) or absi(n.x - start.x) > FLOW_RADIUS or absi(n.y - start.y) > FLOW_RADIUS:
				continue
			if not _flow_walkable(n):
				continue
			_flow[n] = d + 1
			queue.append(n)


## Direction a walker at pos should take toward the hero (ZERO: no field here, steer straight).
func flow_dir(pos: Vector2) -> Vector2:
	var c := _flow_cell(pos)
	if not _flow.has(c):
		return Vector2.ZERO
	var here: int = _flow[c]
	if here <= 1:
		return Vector2.ZERO
	var best := c
	var best_d := here
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			var n := c + Vector2i(dx, dy)
			if (dx == 0 and dy == 0) or not _flow.has(n):
				continue
			# Diagonals only when both sides are open, so walkers do not cut building corners.
			if dx != 0 and dy != 0 and (not _flow.has(c + Vector2i(dx, 0)) or not _flow.has(c + Vector2i(0, dy))):
				continue
			if int(_flow[n]) < best_d:
				best_d = _flow[n]
				best = n
	if best == c:
		return Vector2.ZERO
	var goal := (Vector2(best) + Vector2(0.5, 0.5)) * FLOW_CELL
	return (goal - pos).normalized()
