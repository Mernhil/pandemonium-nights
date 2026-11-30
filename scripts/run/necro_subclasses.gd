class_name NecroSubclasses
extends RefCounted
## Builds the Necromancy subclasses the hero owns this run (they add to the beam, never replace it).


static func add_all(run: Node, combat: Combat, minions: Minions, ground_layer: Node2D) -> void:
	if GameState.has("necro_doctor"):
		var d := DoctorGolem.new()
		d.combat = combat
		d.minions = minions
		d.ground_layer = ground_layer
		run.add_child(d)
	if GameState.has("necro_poison"):
		var p := PoisonFlasks.new()
		p.combat = combat
		p.ground_layer = ground_layer
		run.add_child(p)
	if GameState.has("necro_ghost"):
		var g := GhostPortals.new()
		g.combat = combat
		run.add_child(g)
