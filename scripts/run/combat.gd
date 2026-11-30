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
