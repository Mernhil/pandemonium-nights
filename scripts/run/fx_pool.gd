class_name FxPool
extends Node2D
## One-shot effects (animation "default", not looping), pooled per art key.

var _free: Dictionary = {}  # art key -> Array of AnimatedSprite2D
var _lv_hash := -1
var _line_lv: Dictionary = {}  # line -> highest level of its parts this run
var _half_w: Dictionary = {}  # art key -> half the frame width (fit)


func _ready() -> void:
	z_index = 5


## A line's main effect grows with the tree (data/fx_levels.json): bigger at level 3, its brighter
## _l6 art at level 6, with extra sparks of the line around it.
func play(art_key: String, pos: Vector2, scale_by: float = 1.0) -> void:
	var cfg := GameData.file("fx_levels")
	var grow: Dictionary = cfg.get("effects", {}).get(art_key, {})
	if grow.is_empty():
		_play(art_key, pos, scale_by)
		return
	var lv := _line_level(String(grow["line"]))
	if lv < 3:
		_play(art_key, pos, scale_by)
		return
	var step: Dictionary = cfg["l6"] if lv >= 6 else cfg["l3"]
	_play(art_key + "_l6" if lv >= 6 else art_key, pos, scale_by * float(step["scale"]))
	if String(grow["spark"]) == "":
		return
	for i in int(step["sparks"]):
		var off := Vector2.from_angle(randf() * TAU) * randf_range(6.0, 12.0) * scale_by
		_play(String(grow["spark"]), pos + off)


func _line_level(line: String) -> int:
	var lv: Dictionary = GameState.levels
	var h := lv.hash()
	if h != _lv_hash:
		_lv_hash = h
		_line_lv.clear()
		for id: String in lv:
			var l := String(Upgrades.part(GameState.hero_id, id).get("line", ""))
			_line_lv[l] = maxi(int(_line_lv.get(l, 0)), int(lv[id]))
	return int(_line_lv.get(line, 0))


## Size that makes an area effect as big as the area it damages: its frame (whole effect, half width)
## covers `radius` * 1.2, so the blast you see is the blast that hits (user, 3 Dec 2026). play() turns
## it into the nearest pre-drawn size (GameData.sized), so nothing is scaled.
func fit(art_key: String, radius: float) -> float:
	if not _half_w.has(art_key):
		var tex := GameData.sprite_frames(art_key).get_frame_texture("default", 0)
		_half_w[art_key] = maxf(4.0, tex.get_width() / 2.0) if tex != null else 24.0
	return radius * 1.2 / float(_half_w[art_key])


func _play(art_key: String, pos: Vector2, scale_by: float = 1.0) -> void:
	art_key = GameData.sized(art_key, scale_by)  # drawn at that size, never scaled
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
	s.scale = Vector2.ONE
	s.visible = true
	s.play("default")
	s.frame = 0


func _on_finished(s: AnimatedSprite2D, art_key: String) -> void:
	s.visible = false
	if not _free.has(art_key):
		_free[art_key] = []
	_free[art_key].append(s)
