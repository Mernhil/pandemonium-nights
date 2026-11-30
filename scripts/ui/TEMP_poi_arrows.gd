class_name TEMPPoiArrows
extends Control
## TEMP stand-in (agreed 30 Nov 2026) until the chat draws the arrow art: small coloured triangles at
## the screen edge pointing to points of interest that are off screen. Listed in docs/missing_art.md.

const MARGIN := 14.0
const SIZE := 6.0

var events: EventDirector
var player: Player


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _process(_delta: float) -> void:
	queue_redraw()


func _draw() -> void:
	if events == null or player == null:
		return
	var view := size
	var center := view / 2.0
	for p in events.pois:
		if p["state"] != "waiting":
			continue
		var rel: Vector2 = (p["pos"] as Vector2) - player.position
		if absf(rel.x) < center.x - MARGIN and absf(rel.y) < center.y - MARGIN:
			continue  # on screen
		var dir := rel.normalized()
		# Where the ray from the centre leaves the screen, pulled in by the margin.
		var k := minf((center.x - MARGIN) / maxf(absf(dir.x), 0.001), (center.y - MARGIN) / maxf(absf(dir.y), 0.001))
		var tip := (center + dir * k).round()
		var side := dir.orthogonal() * SIZE * 0.7
		var back := tip - dir * SIZE * 1.6
		var c: Color = p["color"]
		draw_colored_polygon(PackedVector2Array([tip, back + side, back - side]), c)
		draw_polyline(PackedVector2Array([tip, back + side, back - side, tip]), Color(0, 0, 0, 0.7), 1.0)
