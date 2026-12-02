class_name PoiArrows
extends Control
## Screen-edge markers for points of interest that are off screen: art/hud/poi_arrow.png rotated
## toward the event, with the event's pulsing badge (poi_icon_<type>) kept upright beside it.

const MARGIN := 16.0

var events: EventDirector
var player: Player
var _arrow: Texture2D
var _badges: Dictionary = {}  # poi id -> {arrow: Sprite2D, badge: AnimatedSprite2D}


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_arrow = load("res://art/hud/poi_arrow.png")


func _process(_delta: float) -> void:
	if events == null or player == null:
		return
	var center := size / 2.0
	var seen := {}
	for p in events.pois:
		if p["state"] != "waiting":
			continue
		var rel: Vector2 = (p["pos"] as Vector2) - player.position
		var on_screen := absf(rel.x) < center.x - MARGIN and absf(rel.y) < center.y - MARGIN
		var m := _marker(p)
		seen[int(p["id"])] = true
		m["arrow"].visible = not on_screen
		m["badge"].visible = not on_screen
		if on_screen:
			continue
		var dir := rel.normalized()
		var k := minf((center.x - MARGIN) / maxf(absf(dir.x), 0.001), (center.y - MARGIN) / maxf(absf(dir.y), 0.001))
		var tip := (center + dir * k).round()
		(m["arrow"] as Sprite2D).position = tip
		(m["arrow"] as Sprite2D).rotation = dir.angle()
		(m["badge"] as AnimatedSprite2D).position = (tip - dir * 14.0).round()
	for id: int in _badges.keys():
		if not seen.has(id):
			(_badges[id]["arrow"] as Node).queue_free()
			(_badges[id]["badge"] as Node).queue_free()
			_badges.erase(id)


func _marker(p: Dictionary) -> Dictionary:
	var id := int(p["id"])
	if _badges.has(id):
		return _badges[id]
	var arrow := Sprite2D.new()
	arrow.texture = _arrow
	add_child(arrow)
	var badge := AnimatedSprite2D.new()
	# A district can have its own badges (Ember Street: poi_icon_city_<kind>); data/districts.json "poi_icons".
	badge.sprite_frames = GameData.sprite_frames(String(GameData.district_def().get("poi_icons", "poi_icon_")) + String(p["kind"]))
	badge.play("default")
	add_child(badge)
	_badges[id] = {"arrow": arrow, "badge": badge}
	return _badges[id]
