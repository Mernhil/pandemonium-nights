class_name FireSubclasses
extends RefCounted
## Builds the Fire subclasses the hero owns this run (they add to the weapon, never replace it).


static func add_all(run: Node, combat: Combat, ground_layer: Node2D, fireball: Fireball) -> void:
	var sun: LivingSun = null
	if GameState.has("fire_final"):
		sun = LivingSun.new()
		sun.combat = combat
		run.add_child(sun)
		fireball.sun = sun
		run.set("living_sun", sun)
	if GameState.has("fire_companion"):
		var p := Phoenix.new()
		p.combat = combat
		p.sun = sun
		run.add_child(p)
		if sun != null:
			fireball.phoenix = p  # Living Sun: the phoenix shoots the fireballs, the sun only charges (user, 3 Dec 2026)
	if GameState.has("fire_zone"):
		var s := ScorchTrail.new()
		s.combat = combat
		s.ground_layer = ground_layer
		run.add_child(s)
		combat.scorch = s
		fireball.scorch = s
	if GameState.has("fire_barrage"):
		var m := MeteorShower.new()
		m.combat = combat
		run.add_child(m)
