class_name UiKit
extends RefCounted
## Small builders shared by the hub screens: pixel labels, 9-slice panels, flat buttons.


static func label(text: String, rect: Rect2, color := Color.WHITE, align := HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	var l := Label.new()
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.horizontal_alignment = align
	l.add_theme_font_size_override("font_size", 8)
	l.add_theme_constant_override("line_spacing", -2)
	l.add_theme_color_override("font_color", color)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.text = text
	l.position = rect.position
	l.size = rect.size
	return l


static func panel(rect: Rect2) -> NinePatchRect:
	var p := NinePatchRect.new()
	p.texture = load("res://art/hud/hud_panel.png")
	for side in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
		p.set_patch_margin(side, 6)
	p.position = rect.position
	p.size = rect.size
	return p


static func button(text: String, rect: Rect2) -> Button:
	var b := Button.new()
	b.text = text
	b.position = rect.position
	b.size = rect.size
	b.add_theme_font_size_override("font_size", 8)
	b.clip_text = true
	b.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	var normal := StyleBoxFlat.new()
	normal.bg_color = Color(0.17, 0.14, 0.22)
	normal.border_color = Color(0.36, 0.31, 0.46)
	normal.set_border_width_all(1)
	var focus := normal.duplicate() as StyleBoxFlat
	focus.border_color = Color(0.95, 0.76, 0.36)
	focus.bg_color = Color(0.24, 0.19, 0.31)
	var disabled := normal.duplicate() as StyleBoxFlat
	disabled.bg_color = Color(0.12, 0.1, 0.15)
	b.add_theme_stylebox_override("normal", normal)
	b.add_theme_stylebox_override("hover", focus)
	b.add_theme_stylebox_override("pressed", focus)
	b.add_theme_stylebox_override("focus", focus)
	b.add_theme_stylebox_override("disabled", disabled)
	b.add_theme_color_override("font_disabled_color", Color(1, 1, 1, 0.35))
	return b


static func icon(path: String, pos: Vector2, scale := 2.0) -> TextureRect:
	var t := TextureRect.new()
	t.texture = load(path)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_SCALE
	t.position = pos
	t.size = t.texture.get_size() * scale
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t


## An icon scaled by a whole number to fit `box`, centred in it.
static func icon_fit(path: String, box: Rect2) -> TextureRect:
	var tex: Texture2D = load(path)
	var k := maxi(1, floori(minf(box.size.x / tex.get_width(), box.size.y / tex.get_height())))
	var t := icon(path, Vector2.ZERO, k)
	t.position = (box.position + (box.size - t.size) / 2.0).floor()
	return t


static func background(parent: Control) -> void:
	var bg := ColorRect.new()
	bg.color = Color(0.11, 0.09, 0.13)
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(bg)
