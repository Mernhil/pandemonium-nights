class_name DamageNumbers
extends Node2D
## Floating damage numbers drawn with the digit sprites in art/font/. One node draws them all.

const RISE := 14.0
const LIFE := 0.6
const FADE := 0.25
const MAX_ACTIVE := 120
const DIGIT_W := 5
const GAP := 1

var _digits: Array[Texture2D] = []
var _items: Array[Dictionary] = []  # {pos, text, age}


func _ready() -> void:
	z_index = 10
	for i in 10:
		_digits.append(load("res://art/font/font_%d.png" % i) as Texture2D)


func show_number(pos: Vector2, amount: float) -> void:
	if _items.size() >= MAX_ACTIVE:
		_items.pop_front()
	var text := str(maxi(1, roundi(amount)))
	var jitter := Vector2(randf_range(-4.0, 4.0), randf_range(-2.0, 2.0))
	_items.append({"pos": pos + jitter, "text": text, "age": 0.0})


func _process(delta: float) -> void:
	if _items.is_empty():
		return
	var i := _items.size() - 1
	while i >= 0:
		_items[i]["age"] = float(_items[i]["age"]) + delta
		if float(_items[i]["age"]) >= LIFE:
			_items.remove_at(i)
		i -= 1
	queue_redraw()


func _draw() -> void:
	for item in _items:
		var age: float = item["age"]
		var text: String = item["text"]
		var alpha := clampf((LIFE - age) / FADE, 0.0, 1.0)
		var width := text.length() * (DIGIT_W + GAP) - GAP
		var origin: Vector2 = item["pos"] + Vector2(-width / 2.0, -RISE * (age / LIFE))
		origin = origin.round()
		for c in text.length():
			draw_texture(_digits[text.unicode_at(c) - 48], origin + Vector2(c * (DIGIT_W + GAP), 0), Color(1, 1, 1, alpha))
