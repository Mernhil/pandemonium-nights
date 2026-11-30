class_name Hud
extends CanvasLayer
## The run HUD from art/hud/: health and rank-XP bars, timer, kills, boon icons, boss bar.
## Everything is drawn in one Control at 1x so it stays pixel-sharp.

const FONT_SIZE := 8

var player: Player
var _canvas: Control
var _tex: Dictionary = {}
var _health := 1.0
var _boss_visible := false
var _boss_ratio := 1.0
var _boss_phase_two := false
var _boss_name := ""
var _banner := ""
var _banner_color := Color.WHITE
var _banner_left := 0.0


func _ready() -> void:
	layer = 10
	_canvas = Control.new()
	_canvas.set_anchors_preset(Control.PRESET_FULL_RECT)
	_canvas.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_canvas.draw.connect(_draw_hud)
	add_child(_canvas)
	for key in ["hud_bar_frame", "hud_bar_fill_health", "hud_bar_fill_xp", "hud_boss_bar_frame",
			"hud_boss_bar_fill", "hud_boss_bar_fill_p2", "hud_timer_frame", "hud_icon_kills"]:
		_tex[key] = load("res://art/hud/%s.png" % key)


func set_health(health: float, max_health: float) -> void:
	_health = clampf(health / maxf(max_health, 1.0), 0.0, 1.0)


func show_boss(boss_name: String) -> void:
	_boss_visible = true
	_boss_name = boss_name


func set_boss_health(health: float, max_health: float, phase_two: bool) -> void:
	_boss_ratio = clampf(health / maxf(max_health, 1.0), 0.0, 1.0)
	_boss_phase_two = phase_two
	if health <= 0.0:
		_boss_visible = false


## A short message under the timer (events, curses, buffs).
func show_banner(text: String, color: Color) -> void:
	_banner = text
	_banner_color = color
	_banner_left = 3.0


func _process(delta: float) -> void:
	_banner_left = maxf(0.0, _banner_left - delta)
	_canvas.queue_redraw()


func _icon(path: String) -> Texture2D:
	if not _tex.has(path):
		_tex[path] = load(path)
	return _tex[path]


func _text(pos: Vector2, text: String, color := Color.WHITE, align := HORIZONTAL_ALIGNMENT_LEFT, width := -1.0) -> void:
	var font := _canvas.get_theme_default_font()
	# One-pixel shadow keeps text readable on grass.
	_canvas.draw_string(font, pos + Vector2(1, 1), text, align, width, FONT_SIZE, Color(0, 0, 0, 0.8))
	_canvas.draw_string(font, pos, text, align, width, FONT_SIZE, color)


func _bar(pos: Vector2, fill: String, ratio: float) -> void:
	_canvas.draw_texture(_tex["hud_bar_frame"], pos)
	var w := roundf(76.0 * ratio)
	if w > 0.0:
		_canvas.draw_texture_rect_region(_tex[fill], Rect2(pos + Vector2(2, 2), Vector2(w, 4)), Rect2(0, 0, w, 4))


func _draw_hud() -> void:
	var view := _canvas.size
	# Health and this run's progress toward the next hero rank.
	_bar(Vector2(6, 6), "hud_bar_fill_health", _health)
	_bar(Vector2(6, 16), "hud_bar_fill_xp", _rank_ratio())
	_text(Vector2(90, 13), "%d" % (player.health if player else 0))
	_text(Vector2(90, 23), "R%d" % _rank_now())
	# Timer.
	var tf: Texture2D = _tex["hud_timer_frame"]
	var tpos := Vector2(floorf((view.x - tf.get_width()) / 2.0), 4)
	_canvas.draw_texture(tf, tpos)
	var t := int(GameState.time)
	_text(tpos + Vector2(0, 10), "%02d:%02d" % [t / 60, t % 60], Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER, tf.get_width())
	if _banner_left > 0.0:
		var c := _banner_color
		c.a = clampf(_banner_left, 0.0, 1.0)
		_text(Vector2(0, 32), _banner, c, HORIZONTAL_ALIGNMENT_CENTER, view.x)
	if GameState.difficulty != "normal":
		_text(Vector2(view.x - 70, 35), String(GameData.file("difficulty")["tiers"][GameState.difficulty]["name"]).to_upper(), Color(1, 0.5, 0.4))
	if GameState.cursed:
		_text(Vector2(view.x - 50, 25), "CURSED", Color(1, 0.3, 0.3))
	# Kills.
	var kills := str(GameState.kills)
	_canvas.draw_texture(_tex["hud_icon_kills"], Vector2(view.x - 50, 5))
	_text(Vector2(view.x - 38, 13), kills)
	# Boons taken: icons with stack counts.
	var x := 6.0
	for id: String in GameState.boon_stacks:
		_canvas.draw_texture(_icon("res://art/icons/icon_boon_%s.png" % id), Vector2(x, 28))
		_text(Vector2(x + 10, 46), str(GameState.boon_stacks[id]))
		x += 20.0
	for id in GameState.jackpots:
		_canvas.draw_texture(_icon("res://art/icons/icon_jackpot_%s.png" % id), Vector2(x, 28))
		x += 20.0
	# Boss bar.
	if _boss_visible:
		var bf: Texture2D = _tex["hud_boss_bar_frame"]
		var bpos := Vector2(floorf((view.x - bf.get_width()) / 2.0), view.y - 22)
		_canvas.draw_texture(bf, bpos)
		var fill: Texture2D = _tex["hud_boss_bar_fill_p2" if _boss_phase_two else "hud_boss_bar_fill"]
		var w := roundf(192.0 * _boss_ratio)
		if w > 0.0:
			_canvas.draw_texture_rect_region(fill, Rect2(bpos + Vector2(4, 4), Vector2(w, 4)), Rect2(0, 0, w, 4))
		_text(bpos + Vector2(0, -3), _boss_name, Color(1, 0.85, 0.6), HORIZONTAL_ALIGNMENT_CENTER, bf.get_width())


func _rank_now() -> int:
	return int(_rank_projection()["rank"])


func _rank_ratio() -> float:
	return float(_rank_projection()["ratio"])


## Where the hero's rank would be if the run ended now (rank cap respected).
func _rank_projection() -> Dictionary:
	var h := SaveData.hero(GameState.hero_id)
	var rank := int(h["rank"])
	var xp := float(h["xp"]) + GameState.rank_xp
	while rank < SaveData.rank_cap() and xp >= SaveData.xp_to_next(rank):
		xp -= SaveData.xp_to_next(rank)
		rank += 1
	var ratio := 1.0 if rank >= SaveData.rank_cap() else xp / SaveData.xp_to_next(rank)
	return {"rank": rank, "ratio": ratio}
