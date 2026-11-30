# Medieval Survivor — rules for Claude Code

A medieval-fantasy survivor game (Vampire Survivors-like) in **Godot 4.7 + GDScript**, aimed at Steam.
Read `docs/design.md` before designing any system. Numbers live in `data/*.json`, not in code.

## Art: use what exists, never invent it

- **All sprites come from `art/`.** Load them through the generated SpriteFrames: `res://art/<key>/<key>.tres`. The list of keys and their animations is in `art/index.json`.
- **Never draw, generate or download placeholder art** (no coloured rectangles, no Godot icon, no stock assets). If an asset is missing, stop and ask for it, and list it in `docs/missing_art.md`. A temporary stand-in is allowed only when the user agrees, and its file name must start with `TEMP_`.
- **Never edit PNGs or `.tres` files in `art/` by hand.** They are generated. To change art, edit the Python generators in `tools/art/` and run `python tools/art/build_art.py` (needs Python 3 + Pillow). Then run the validator (below).
- Keep the pixel-art settings in `project.godot` (640×360 base, integer scaling, nearest filtering, pixel snapping). Never enable smoothing or fractional scaling.

### Sprite conventions

| Thing | Convention |
| --- | --- |
| Hero frames | 48×44 canvas; **feet at pixel (24, 39)**. AnimatedSprite2D is centred, so set `offset = Vector2(0, -17)` and the node position is the feet. |
| Facing | Every character faces **right**. For left, set `flip_h = true`. |
| Hero animations | `idle` (2), `walk` (4), `attack` (3, not looping), `hurt` (1). The Paladin also has `attack_up` and `attack_down`. |
| Holy Cleave | `art/holy_cleave/holy_cleave.tres` has animations `d0`…`d15` = 16 directions, angle = k × 22.5° clockwise from right. Frames are 64×64; centre them on the shoulder (≈16 px above the feet). Pick `k = round(angle / 22.5) mod 16`. Choose the Paladin pose closest to the angle: `attack`, `attack_up` or `attack_down`. Tier versions: `holy_cleave_t2`, `holy_cleave_t3`; evolution wave: `dawn_wave`. |
| Enemies | `enemy_peasant` (48×44, feet at (24, 39), offset (0, −17)); `enemy_crow` and `enemy_wisp` (32×32, flying: the drawn shadow at (16, 28) is the ground point, offset (0, −12)); `enemy_scarecrow_elite` (64×64, feet at (32, 58), offset (0, −26)). Animations: `walk` (4, loop), `hurt` (1), `death` (4, no loop). Face right; flip for left. |
| Family palettes | A family recolours the hero: e.g. `mage_fire` is the Mage in the Fire family. |
| Subclass accessories | Separate layers on the same grid, e.g. `mage_fire_acc_companion_feather`, `mage_fire_acc_zone_hem`, `mage_fire_acc_barrage_meteor`. Stack them as child AnimatedSprite2D nodes with the **same offset**, play the **same animation** and keep the **same frame** as the base (see `scripts/asset_preview.gd`). |
| Effects | One SpriteFrames per effect with animation `default` (e.g. `fx_rune_bolt`, `fx_hellfire_pool`, `evo_banquet_ring`). Tiered versions end in `_t2`, `_t3`. |
| Static sprites | `art/icons/`, `art/props/`, `art/tiles/` (16×16), `art/font/` (damage digits). |
| Sounds | `art/sfx/*.wav`. |

## Code

- GDScript with static types. Small scenes, one responsibility each. Signals over polling.
- Autoloads for global state only: `GameState` (current run), `SaveData` (persistent progression, Steam Cloud later).
- **Names are placeholders.** Use the ids from `data/` everywhere in code; display names come from data so a naming pass never touches code.
- **Open design questions** are listed in `docs/design.md` (e.g. three for the Necromancy subclasses). Ask the user before implementing anything that depends on them.
- **Data-driven:** weapons, levels, evolutions, boons and progression read from `data/*.json`. Adding a boon or changing a cost must not need a code change.
- **Performance:** hordes of hundreds of enemies. Pool enemies, projectiles, effects and damage numbers. No `CharacterBody2D`/physics body per enemy: move them with simple steering and use a spatial grid or `Area2D` sparingly for hits. Profile the horde early.
- Steam comes later through the GodotSteam GDExtension; keep Steam calls behind one `Platform` wrapper so the game runs without Steam.

## Checks (run before saying something works)

```
python tools/art/build_art.py                 # only if art generators changed
godot --headless --path . --import
godot --headless --path . -s tools/validate.gd  # must print 0 errors
```
Then run the game and look at it. Commit in small steps with clear messages.

## First milestone: vertical slice

Prove the loop is fun before building wide:
1. The Mage walks (WASD / arrows / gamepad) on a tiled meadow; camera follows.
2. Rune Bolt fires at the nearest enemy automatically; damage numbers; enemy death.
3. A horde that ramps up for 10 minutes using the meadow enemies in `art/enemy_*` (peasant = basic, crow = fast swarm, wisp = erratic zigzag, scarecrow elite = tough mini-boss).
4. The boon slot drops by kill count and offers 3 boons from `data/boons.json`.
5. The Scarecrow Lord at 10:00 with telegraphed attacks (needs boss art: ask for it).
6. Back to a plain hub screen that shows earned XP / skill points (the slot-machine hub comes later).
