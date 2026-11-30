class_name NecroSubclasses
extends RefCounted
## Builds the Necromancy subclasses the hero owns this run (they add to the beam, never replace it).


static func add_all(run: Node, combat: Combat, minions: Minions, ground_layer: Node2D, beam: NecroBeam) -> void:
	var lich: LichKing = null
	if GameState.has("lich"):
		lich = LichKing.new()
		lich.combat = combat
		lich.minions = minions
		run.add_child(lich)
		beam.lich = lich
		run.set("lich_king", lich)
	if GameState.has("necro_doctor"):
		var d := DoctorGolem.new()
		d.combat = combat
		d.minions = minions
		d.ground_layer = ground_layer
		d.lich = lich
		run.add_child(d)
	if GameState.has("necro_poison"):
		var p := PoisonFlasks.new()
		p.combat = combat
		p.ground_layer = ground_layer
		run.add_child(p)
	if GameState.has("necro_ghost") or (lich != null and GameState.has("lich", 5)):
		var g := GhostPortals.new()
		g.combat = combat
		g.passive = GameState.has("necro_ghost")  # without the subclass it only opens portals on circle pops
		run.add_child(g)
		if lich != null:
			lich.ghosts = g
