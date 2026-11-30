class_name FireSubclasses
extends RefCounted
## Builds the Fire subclasses the hero owns this run (they add to the weapon, never replace it).


static func add_all(run: Node, combat: Combat, ground_layer: Node2D) -> void:
	if GameState.has("fire_companion"):
		var p := Phoenix.new()
		p.combat = combat
		run.add_child(p)
	if GameState.has("fire_zone"):
		var s := ScorchTrail.new()
		s.combat = combat
		s.ground_layer = ground_layer
		run.add_child(s)
		combat.scorch = s
	if GameState.has("fire_barrage"):
		var m := MeteorShower.new()
		m.combat = combat
		run.add_child(m)
