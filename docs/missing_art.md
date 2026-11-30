# Missing art

Ask the user for these before building the systems that need them. Do not improvise stand-ins.

| Needed for | Art |
| --- | --- |
| Mage tree | Blood family (palette, effects, subclasses), once it is designed |
| Mage tree | Final classes (Fire final class, Lich), once they are designed |
| Later levels | Sunken crypt and Burning abbey: tiles, enemies, the Bone Abbot and the Ash Wyrm |
| Other heroes | Paladin and Butler trees, once they are designed |
| Fourth hero | The Tome hero (proposed) |
| UI text | A pixel font for text (only the damage digits in `art/font/` exist; use a free pixel font such as one under the OFL, and ask the user first) |

Everything for the vertical slice and the Mage's Fire and Necromancy families now exists: see the conventions table in `CLAUDE.md` and `art/index.json`.

## Needed for the Mage tree (30 Nov 2026)

| Needed for | Art |
| --- | --- |
| Living Sun (Fire final) | The hovering sun (idle loop, firing), its Supernova burst, the Living Sun hero redesign; Heat bar for the HUD |
| Lich King (Necromancy final) | The phylactery (idle, draining glow), the ghost-form hero, the Lich King hero redesign |
| Necromancy: Poison | The flying minion that carries the flasks (until then the flasks fall from above the screen); a red flask and red zone (purple is used for the weakening flask for now) |

## Map events (30 Nov 2026; TEMP stand-ins in use until these exist)

| Needed for | Art | TEMP stand-in now |
| --- | --- | --- |
| Point-of-interest arrows | A small arrow / marker icon per event type for the screen edge (nest, élite arena, cursed altar, shrine) | `scripts/ui/TEMP_poi_arrows.gd`: coloured triangles |
| Cursed altar | An altar (idle with a red glow, used / spent) | `scripts/run/TEMP_cursed_altar.gd`: the boon slot tinted red |
| Shrine | A shrine (idle glow, used) | a pillar tinted blue (existing art) |
| Field slot | Optional: its own look so it reads apart from the boon slot | the boon slot tinted warm |

