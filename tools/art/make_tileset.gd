# Builds art/tiles/world_tileset.tres from the terrain atlases made by build_art.py.
# Run after build_art.py + an import:  godot --headless --path . -s tools/art/make_tileset.gd
extends SceneTree

const NAMES := ["grass", "grass_dark", "grass_dry", "dirt", "path", "field", "stone", "water"]
const COLORS := [Color("#3e7a45"), Color("#24452e"), Color("#958f4a"), Color("#6e5238"), Color("#8a6a4a"),
	Color("#5e4428"), Color("#8b9bb4"), Color("#2b5a8a")]
const CORNERS := [TileSet.CELL_NEIGHBOR_TOP_LEFT_CORNER, TileSet.CELL_NEIGHBOR_TOP_RIGHT_CORNER,
	TileSet.CELL_NEIGHBOR_BOTTOM_LEFT_CORNER, TileSet.CELL_NEIGHBOR_BOTTOM_RIGHT_CORNER]


func _set_tile(src: TileSetAtlasSource, at: Vector2i, mask: int, mat: int, prob := 1.0) -> void:
	src.create_tile(at)
	var td: TileData = src.get_tile_data(at, 0)
	td.terrain_set = 0
	var n := 0
	for b in 4:
		var t: int = mat if mask & (1 << b) else 0
		td.set_terrain_peering_bit(CORNERS[b], t)
		n += 1 if mask & (1 << b) else 0
	td.terrain = mat if n >= 2 else 0
	td.probability = prob


func _init() -> void:
	var ts := TileSet.new()
	ts.tile_size = Vector2i(16, 16)
	ts.add_terrain_set()
	ts.set_terrain_set_mode(0, TileSet.TERRAIN_MODE_MATCH_CORNERS)
	for i in NAMES.size():
		ts.add_terrain(0)
		ts.set_terrain_name(0, i, NAMES[i])
		ts.set_terrain_color(0, i, COLORS[i])
	for mat in range(1, NAMES.size() - 1):
		var src := TileSetAtlasSource.new()
		src.texture = load("res://art/tiles/terrain_grass_%s.png" % NAMES[mat])
		src.texture_region_size = Vector2i(16, 16)
		ts.add_source(src, mat)
		for idx in 16:
			# solid tiles live in their own columns, so give the corner-set duplicates a low weight
			var p := 0.05 if idx == 0 or idx == 15 else 1.0
			_set_tile(src, Vector2i(idx % 4, idx / 4), idx, mat, p)
		for v in 4:
			_set_tile(src, Vector2i(4, v), 15, mat, 1.0)
			_set_tile(src, Vector2i(5, v), 0, mat, 1.0 if mat == 1 else 0.0)  # grass variants counted once
	var w := TileSetAtlasSource.new()
	w.texture = load("res://art/tiles/terrain_grass_water.png")
	w.texture_region_size = Vector2i(16, 16)
	var wm := NAMES.size() - 1
	ts.add_source(w, wm)
	for idx in 16:
		var at := Vector2i(0, idx)
		_set_tile(w, at, idx, wm, 0.05 if idx == 0 else 1.0)
		w.set_tile_animation_columns(at, 3)
		w.set_tile_animation_frames_count(at, 3)
		for f in 3:
			w.set_tile_animation_frame_duration(at, f, 0.35)
	var err := ResourceSaver.save(ts, "res://art/tiles/world_tileset.tres")
	print("make_tileset: saved, err=", err)
	quit(0 if err == OK else 1)
