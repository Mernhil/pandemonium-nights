class_name Combat
extends Node
## Shared damage helpers for everything the hero fights with: one place for damage numbers,
## impact effects, boon damage and the Scorch fire bonus.

var enemies: EnemyManager
var fx: FxPool
var numbers: DamageNumbers
var sfx: SfxPlayer
var player: Player
var scorch: Node  # ScorchTrail; set when the Scorch subclass is working (fire bonus on scorched ground)
var _burns: Array[Dictionary] = []  # {e, serial, dps, left, source}
var _burn_tick := 0.0


## Hits one enemy. amount is before boons. Returns true when it died from this hit.
func hit(e: EnemyManager.Enemy, amount: float, source: String, impact_art := "", fire := false, show_number := true) -> bool:
	if e == null or e.dying:
		return false
	amount *= GameState.pct("damage_pct")
	if fire and scorch != null and scorch.call("is_scorched", e.pos):
		amount *= 1.0 + float(scorch.call("vulnerable"))
	if show_number:
		numbers.show_number(e.center() + Vector2(0, -8), amount)
	if impact_art != "":
		fx.play(impact_art, e.center())
	enemies.damage(e, amount, source)
	return e.dying


## Hits every enemy in a circle (centre = ground point). Returns the ones that died.
func area(center: Vector2, radius: float, amount: float, source: String, art := "", art_scale := 1.0, fire := false) -> Array[EnemyManager.Enemy]:
	if art != "":
		fx.play(art, center, art_scale)
	var killed: Array[EnemyManager.Enemy] = []
	for e in enemies.query_circle(center, radius):
		if hit(e, amount, source, "", fire):
			killed.append(e)
	return killed


## A pooled one-shot sprite that is not an effect from FxPool (rotated or flipped things).
func sprite(art: String, pos: Vector2, parent: Node, z := 5) -> AnimatedSprite2D:
	var s := AnimatedSprite2D.new()
	s.sprite_frames = GameData.sprite_frames(art)
	s.position = pos
	s.z_index = z
	parent.add_child(s)
	s.play("default")
	return s


## Sets an enemy on fire: damage over time (the strongest burn wins, the longest time is kept).
func burn(e: EnemyManager.Enemy, dps: float, time: float, source := "burn") -> void:
	if e == null or e.dying:
		return
	for b in _burns:
		if b["e"] == e and int(b["serial"]) == e.serial:
			b["dps"] = maxf(float(b["dps"]), dps)
			b["left"] = maxf(float(b["left"]), time)
			return
	_burns.append({"e": e, "serial": e.serial, "dps": dps, "left": time, "source": source})


func _process(delta: float) -> void:
	if _burns.is_empty():
		return
	_burn_tick -= delta
	var tick := _burn_tick <= 0.0
	if tick:
		_burn_tick = 0.25
	for i in range(_burns.size() - 1, -1, -1):
		var b := _burns[i]
		var e: EnemyManager.Enemy = b["e"]
		b["left"] = float(b["left"]) - delta
		if e.dying or e.serial != int(b["serial"]) or float(b["left"]) <= 0.0:
			_burns.remove_at(i)
		elif tick:
			hit(e, float(b["dps"]) * 0.25, b["source"], "", true, false)
