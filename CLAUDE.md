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
| Boss | `boss_scarecrow_lord` (phase 1) and `boss_scarecrow_lord_p2` (phase 2, on fire, swap at 50% health): 96×96, **feet at (48, 90)**, offset (0, −42). Animations `idle` (2), `walk` (4), `attack_sweep` (4: wind-up, wind-up, hit, follow-through), `attack_summon` (3: spawn `enemy_crow` on the last frame), `hurt` (1), `death` (5). |
| Boss effects | `fx_telegraph_sweep` (128×80, the boss feet sit at (40, 56); show it during the wind-up, flip with the boss), then `fx_boss_sweep` on the hit frame, same origin. `fx_telegraph_circle` (48×28, centre (24, 14)) marks crow dives or any area. `fx_boss_fire_patch` (32×20, loop) is left behind in phase 2. |
| Enemy anchors | `enemy_peasant` 48×44, feet (24, 39), offset (0, −17). `enemy_crow`, `enemy_wisp` 32×32, ground shadow (16, 28), offset (0, −12). `enemy_scarecrow_elite` 64×64, feet (32, 58), offset (0, −26). Animations `walk` (4), `hurt` (1), `death` (4). |
| Pickups | `pickup_xp_small` / `_medium` / `_large`, `pickup_coin`, `pickup_boss_coin`, `pickup_material`, `pickup_heal`: small looping SpriteFrames, centred. |
| Decor | `art/props/prop_*.png` stand on their **bottom-centre pixel** (Y-sort by that point): oak, dead tree, bush, rocks, pillars, ruin wall, fence, haystack, pumpkins, graves, flowers. Tiles: `tile_grass_*`, `tile_path_*`, `tile_path_edge_*` (grass on top; rotate for other sides). |
| Boon slot | `slot_drop` (40×80, ground point (20, 76)) plays once when the slot lands, then switch to `slot_idle` / `slot_spin` / `slot_jackpot`; `art/props/slot_used.png` once used. Reel symbols: `art/icons/icon_boon_<id>.png` (ids as in `data/boons.json`) and `icon_jackpot_<id>.png`, 16×16 (draw at 2× on cards). |
| HUD | `art/hud/`: `hud_bar_frame` (80×8) with `hud_bar_fill_health` / `hud_bar_fill_xp` (76×4, inset (2, 2), crop or scale x for the value); `hud_boss_bar_frame` (200×12) with `hud_boss_bar_fill` / `_p2` (192×4, inset (4, 4)); `hud_card_normal` / `_enhanced` / `_jackpot` (72×96: icon well at (18, 10)-(53, 37), title under it, divider at y 44, description below); `hud_timer_frame` (48×14), `hud_icon_kills` (10×10), `hud_panel` (24×24, 9-slice margins 6). |
| Mage tree | Families recolour the Mage like `mage_fire`: `mage_necro`. Necromancy subclass layers: `mage_necro_acc_doctor_apron`, `mage_necro_acc_poison_flasks`, `mage_necro_acc_ghost_spirits` (stack like the Fire ones). Arcane: `fx_rune_bolt` / `_t2` / `_t3`, `fx_rune_shard`, `fx_rune_mark` (16×12 on the ground). Fire: `fx_fireball`, `fx_fire_explosion` (48×48), `fx_phoenix` (32×28, loop), `fx_scorch` (24×12 loop, on the ground), `fx_meteor_fall` (20×40, falls from top-left, the rock at (13, 31)) then `fx_meteor_impact` (64×40, ground centre (32, 28)). |
| Necromancy | `fx_necro_beam` is a 16×12 **segment**: tile it along x for the beam length and rotate the node to aim (centre-left origin); `fx_necro_beam_hit` at the end. Circle (64×32, centre (32, 16)): `fx_necro_circle_open` → `fx_necro_circle` (loop) → `fx_necro_circle_pop` (64×48, ground centre (32, 32)). An eaten enemy: hide it and play `fx_necro_eat` (32×48, ground (16, 40)) at its feet. Minions: `minion_skeleton` (32×32, feet (16, 29)), `minion_brute` (48×44, feet (24, 39)); Doctor: `summon_doctor_golem` (64×64, feet (32, 58)); each has `walk` (4), `attack` (3), `hurt`, `death` (4). Poison: `fx_flask_green` / `_purple` / `_yellow` (14×14, spinning) and `fx_poison_zone_<colour>` (48×24 loop). Ghost: `fx_ghost_portal` (32×40 loop), `fx_ghost` (16×18 loop). Icons: `icon_family_*`, `icon_sub_*`. |
| Hub | `hub_machine` (200×240): `idle`, `pull` (play on every menu move), `jackpot`. The reel window (x 56–143, y 72–175) is **transparent**: draw a vertical strip of `art/hub/hub_option_<id>.png` (32×32, 34 px apart) **behind** the machine, scroll it, and put `hub_reel_glass` (88×104) on top at (56, 72); the selected option sits in the middle band (glass y 36–67). Options: play, tree, buffs, heroes, hero_slot, settings, quit. `hero_machine` (96×112): `idle`, `spin`, `win`, `lose` (window x 30–65, y 38–61 transparent); `icon_hero_fragment`. |
| Family palettes | A family recolours the hero: e.g. `mage_fire` is the Mage in the Fire family. |
| Subclass accessories | Separate layers on the same grid, e.g. `mage_fire_acc_companion_feather`, `mage_fire_acc_zone_hem`, `mage_fire_acc_barrage_meteor`. Stack them as child AnimatedSprite2D nodes with the **same offset**, play the **same animation** and keep the **same frame** as the base (see `scripts/asset_preview.gd`). |
| Effects | One SpriteFrames per effect with animation `default` (e.g. `fx_rune_bolt`, `fx_hellfire_pool`, `evo_banquet_ring`). Tiered versions end in `_t2`, `_t3`. |
| Static sprites | `art/icons/`, `art/props/`, `art/tiles/` (16×16), `art/font/` (damage digits). |
| Sounds | `art/sfx/*.wav` (generated by `python tools/art/sfx.py`, needs numpy): hero attacks, `enemy_hit`, `enemy_death`, `crow_caw`, `boss_telegraph`, `boss_sweep`, `boss_summon`, `boss_death`, Mage tree (`mage_fireball_cast`, `mage_fire_explosion`, `mage_necro_beam_loop`, `mage_necro_summon`, `mage_necro_eat`, `mage_flask_shatter`, `mage_ghost_wail`), `pickup_xp`, `pickup_coin`, `slot_drop`, `reel_tick`, `lever_pull`, `slot_win`, `slot_jackpot`, `hero_slot_lose`, `ui_select`, `ui_confirm`, `rank_up`. |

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
5. The Scarecrow Lord at 10:00 with telegraphed attacks (`boss_scarecrow_lord`, phase 2 `_p2` at 50% health).
6. Back to a plain hub screen that shows earned XP / skill points (the slot-machine hub comes later).
