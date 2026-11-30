# Missing art

Ask the user for these before building the systems that need them. Do not improvise stand-ins.

| Needed for | Art |
| --- | --- |
| Vertical slice | The Scarecrow Lord: idle, move, attacks, telegraph markings, phase 2, death |
| Vertical slice | Meadow tiles and decor beyond `art/tiles/` (trees, rocks, ruins) |
| Vertical slice | Boon slot dropping onto the field, reel symbols for the 12 boons |
| Vertical slice | HUD: health bar, kill counter, timer, boon choice cards |
| Mage tree | Arcane I–III looks; Fire family line effects, phoenix companion, scorched ground, meteor shower |
| Mage tree | Necromancy palette + accessories, summoning circle with eating flash, minions, Doctor's Frankenstein summon, poison flasks and zones, ghost portal and ghosts |
| Mage tree | Blood family (palette, effects, subclasses) once designed |
| Hub | Pseudo-3D slot-machine menu with lever animation; hero slot machine |

Done: meadow enemies `enemy_peasant`, `enemy_crow`, `enemy_wisp`, `enemy_scarecrow_elite` (walk, hurt, death).

TEMP stand-ins in use (plain Godot UI, agreed 30 Nov 2026; replace when the art arrives): `scripts/ui/TEMP_hud.gd` (health bar, timer, kills), `scripts/ui/TEMP_boon_picker.gd` (boon slot and cards), `scenes/TEMP_hub.tscn` + `scripts/ui/TEMP_hub.gd` (hub).
