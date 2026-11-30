class_name TempHud
extends CanvasLayer
## TEMP stand-in HUD with Godot's default UI (agreed with the user) until the HUD art exists:
## health bar, timer, kills and the next boon slot, boons taken.

var _health: ProgressBar
var _timer: Label
var _kills: Label
var _boons: Label


func _ready() -> void:
	layer = 10
	_health = ProgressBar.new()
	_health.position = Vector2(8, 8)
	_health.size = Vector2(120, 10)
	_health.show_percentage = false
	var bg := StyleBoxFlat.new()
	bg.bg_color = Color(0.1, 0.05, 0.05, 0.8)
	var fill := StyleBoxFlat.new()
	fill.bg_color = Color(0.8, 0.15, 0.15)
	_health.add_theme_stylebox_override("background", bg)
	_health.add_theme_stylebox_override("fill", fill)
	add_child(_health)
	_timer = _label(Vector2(0, 4), HORIZONTAL_ALIGNMENT_CENTER)
	_kills = _label(Vector2(0, 4), HORIZONTAL_ALIGNMENT_RIGHT)
	_boons = _label(Vector2(8, 22), HORIZONTAL_ALIGNMENT_LEFT)
	_boons.add_theme_font_size_override("font_size", 8)
	GameState.kills_changed.connect(func(_k: int) -> void: _refresh_kills())
	GameState.boons_changed.connect(_refresh_boons)
	_refresh_kills()
	_refresh_boons()


func _label(pos: Vector2, align: HorizontalAlignment) -> Label:
	var l := Label.new()
	l.position = pos
	l.size = Vector2(632, 14)
	l.horizontal_alignment = align
	l.add_theme_font_size_override("font_size", 10)
	l.add_theme_color_override("font_outline_color", Color.BLACK)
	l.add_theme_constant_override("outline_size", 3)
	add_child(l)
	return l


func set_health(health: float, max_health: float) -> void:
	_health.max_value = max_health
	_health.value = health


func _process(_delta: float) -> void:
	var t := int(GameState.time)
	_timer.text = "%02d:%02d" % [t / 60, t % 60]


func _refresh_kills() -> void:
	_kills.text = "Kills %d   next slot %d" % [GameState.kills, GameState.next_boon_at]


func _refresh_boons() -> void:
	var parts: PackedStringArray = []
	for id: String in GameState.boon_stacks:
		parts.append("%s x%d" % [id, GameState.boon_stacks[id]])
	for id in GameState.jackpots:
		parts.append(id.to_upper())
	_boons.text = "  ".join(parts)
