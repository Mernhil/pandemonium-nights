class_name Night
extends RefCounted
## Night districts: the run's CanvasModulate darkens the world, lights (CityMap props, the hero's
## glow) brighten it again. Spell effects, pickups, slot machines and damage numbers ignore the
## darkness (unshaded), so they glow like neon.

const GLOW_PREFIXES := ["res://art/fx_", "res://art/evo_", "res://art/holy_cleave", "res://art/dawn_wave",
	"res://art/pickup_", "res://art/slot_", "res://art/field_slot", "res://art/poi_icon"]

static var _unshaded: CanvasItemMaterial


static func unshaded() -> CanvasItemMaterial:
	if _unshaded == null:
		_unshaded = CanvasItemMaterial.new()
		_unshaded.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	return _unshaded


## Every effect sprite added to the run from now on glows.
static func add_glow_rule(run: Node) -> void:
	run.get_tree().node_added.connect(_on_node_added)
	run.tree_exiting.connect(func() -> void:
		if run.get_tree().node_added.is_connected(_on_node_added):
			run.get_tree().node_added.disconnect(_on_node_added))


static func _on_node_added(n: Node) -> void:
	if not n is CanvasItem or (n as CanvasItem).material != null:
		return
	var path := ""
	if n is AnimatedSprite2D and (n as AnimatedSprite2D).sprite_frames != null:
		path = (n as AnimatedSprite2D).sprite_frames.resource_path
	elif n is Sprite2D and (n as Sprite2D).texture != null:
		path = (n as Sprite2D).texture.resource_path
	elif n is DamageNumbers:
		(n as CanvasItem).material = unshaded()
		return
	if path == "":
		return
	for p: String in GLOW_PREFIXES:
		if path.begins_with(p):
			(n as CanvasItem).material = unshaded()
			return


## A soft light that follows the hero, so the street right around them is readable.
static func add_hero_light(player: Node2D) -> void:
	var cfg: Array = GameData.file("world")["tune_hero_light"]
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 1))
	g.set_color(1, Color(1, 1, 1, 0))
	var t := GradientTexture2D.new()
	t.gradient = g
	t.fill = GradientTexture2D.FILL_RADIAL
	t.fill_from = Vector2(0.5, 0.5)
	t.fill_to = Vector2(1.0, 0.5)
	t.width = 256
	t.height = 256
	var light := PointLight2D.new()
	light.texture = t
	light.color = Color(String(cfg[0]))
	light.texture_scale = float(cfg[1]) / 128.0
	light.energy = float(cfg[2])
	light.position = Vector2(0, -10)
	player.add_child(light)
