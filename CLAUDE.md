# Pandemonium Nights — rules for Claude Code

A survivors-style game (Vampire Survivors-like) set in a **demon night city split into districts**, in
**Godot 4.7 + GDScript**, aimed at Steam. (It started as "Medieval Survivor"; the meadow is now a vaulted
district.) Numbers live in `data/*.json`, not in code.

## Start here: current state and what is next

- **`docs/NEXT.md`**: what is done, the numbered list of what is left, and how to run, test and build the art.
  Read it first; pick up from "Still to do in Phase 2".
- `docs/plan_city.md`: the approved plan (dash, then District 1, then the Poker demon, then polish, then balance).
- `docs/district_1.md`: the approved District 1 (Ember Street) design.
- `docs/world.md`: world-building draft (factions, where each hero and district belongs); not decided yet.
- `docs/plan_heroes.md`: the finished Paladin and Demon Butler plan.
- `docs/design.md`: the original core design (parts still describe the meadow; the city docs above win).
- Districts: `data/districts.json`; `GameData.file()` swaps in each district's own data files.

## Art: use what exists, never invent it

Art is made by Claude Code with the Python generators in `tools/art/` (since 30 Nov 2026). Visual
**effects only** may also come from pixelfx (MIT, github.com/patch-gg/pixelfx) through
`tools/art/pixelfx_import.py` and `tools/art/pixelfx_effects.json` (credited in `CREDITS.md`); characters,
enemies, tiles and props come from our own generators, except creatures the user chose to draw with
**PixelLab** (pixellab.ai, the user's paid subscription; since 3 Dec 2026: the two bosses and both their phases,
the two elites, the six Ember Street and meadow enemies, nine summons and the 11 Mage and Paladin hero bodies;
`summon_imp` and the Demon Butlers stay code-drawn, the user's choice): their frames are source PNGs in `tools/art/pixellab/<key>/`, named like the generator's frames, and
`tools/art/pixellab_import.py` swaps them in during `build_art.py` (the generator still sets frame lists and
timings). PixelLab calls cost the user money: only on the user's yes, within the cap they set, and report the
balance after each try. Images: `create_image_pro_flash` (one image, 5 generations), one try per creature; the
user decides on a redo, never retry on your own. Text descriptions only, never a picture as base or reference
(animating a PixelLab-made sprite with `animate_image` is fine). Show the user previews of new art.
**One look for all creatures** (user, 3 Dec 2026): `tools/art/vivid.py` runs in `build_art.py` on every creature frame, new animations included: solid pixels (no half-see-through fringe), dark ink outline, and dull creatures get more saturation and contrast so they match the vivid PixelLab ones. Ghosts and `_acc_` overlays are skipped. Do not undo it per sprite; tune it there.

- **All sprites come from `art/`.** Load them through the generated SpriteFrames: `res://art/<key>/<key>.tres`. The list of keys and their animations is in `art/index.json`.
- **Never draw, generate or download placeholder art** (no coloured rectangles, no Godot icon, no stock assets). If an asset is missing, stop and ask for it, and list it in `docs/missing_art.md`. A temporary stand-in is allowed only when the user agrees, and its file name must start with `TEMP_`.
- **Never edit PNGs or `.tres` files in `art/` by hand.** They are generated. To change art, edit the Python generators in `tools/art/` and run `python tools/art/build_art.py` (needs Python 3 + Pillow), then `godot --headless --path . --import` and `godot --headless --path . -s tools/art/make_tileset.gd` (the build wipes `art/tiles/world_tileset.tres`; this script rebuilds it). Then run the validator (below).
- **Creature shading rules** (`tools/art/common.py`, since 2 Dec 2026): draw parts flat in a `Ramp`'s mid colour, then `finish()` shades them in 3 tones with the light from the top left, outlines each layer in dark `OUTLINE` and adds an optional neon rim light on the right edge (city creatures). Creatures are pixel maps (text grids) on a rigged body; hands are never plain circles. `py -3 tools/art/preview_sheet.py <key> --out sheet.png` makes a preview sheet without a build.
- Keep the pixel-art settings in `project.godot` (640×360 base, integer scaling, nearest filtering, pixel snapping). Never enable smoothing or fractional scaling.

### Sprite conventions

| Thing | Convention |
| --- | --- |
| Hero frames | 48×44 canvas; **feet at pixel (24, 39)**. AnimatedSprite2D is centred, so set `offset = Vector2(0, -17)` and the node position is the feet. |
| Facing | Every character faces **right**. For left, set `flip_h = true`. |
| Hero animations | `idle` (2), `walk` (4), `attack` (3, not looping), `hurt` (1). The Paladin also has `attack_up` and `attack_down`. |
| Holy Cleave | `art/holy_cleave/holy_cleave.tres` has animations `d0`…`d15` = 16 directions, angle = k × 22.5° clockwise from right. Frames are 64×64; centre them on the shoulder (≈16 px above the feet). Pick `k = round(angle / 22.5) mod 16`. Choose the Paladin pose closest to the angle: `attack`, `attack_up` or `attack_down`. Tier versions: `holy_cleave_t2`, `holy_cleave_t3`; evolution wave: `dawn_wave`. |
| Boss | 128×128, **feet at (64, 120)**, offset (0, −56) (`ground_offset` in `data/bosses.json`). Attacks have 5 frames: 0–1 wind-up (0, then 1 for the second half of the wind-up), 2 hit, 3 recovery, 4 settle (`Boss._recover_frame()`). `boss_scarecrow_lord` / `_p2` (phase 2 on fire, swap at 50% health; `tools/art/boss.py`): `idle` (4), `walk` (6), `attack_sweep` (5), `attack_summon` (5: crows released on frame 2), `hurt` (1), `death` (8: folds into a straw heap, the crow flies off with his hat). `boss_doorman` / `_p2` (`tools/art/doorman_art.py`): `idle` (4), `walk` (6), `attack_lash` / `attack_slam` / `attack_toss` / `attack_summon` (5 each), `hurt` (1), `death` (8: falls on his back, cap on his face, thumbs-up); the VIP sign on his back is at ≈(−23, −100) from the feet. |
| Boss effects | `fx_telegraph_sweep` (128×80, the boss feet sit at (40, 56); show it during the wind-up, flip with the boss), then `fx_boss_sweep` on the hit frame, same origin. `fx_telegraph_circle` (48×28, centre (24, 14)) marks crow dives or any area. `fx_boss_fire_patch` (32×20, loop) is left behind in phase 2. |
| Enemy anchors | `enemy_peasant` 48×44, feet (24, 39), offset (0, −17). `enemy_crow`, `enemy_wisp` 32×32, ground shadow (16, 28), offset (0, −12). `enemy_scarecrow_elite` and `enemy_bouncer` (PixelLab, full size) 64×70, feet (32, 64), offset (0, −29) (`ground_offset` in `data/enemies.json`). Animations `walk` (4), `hurt` (1), `death` (4). Since the creature art pass the Ember Street enemies, the Bouncer (`plant` 2, `charge` 2) and the Pumpkin Scarecrow have `walk` (6) and `death` (6) (`tools/art/creatures.py`). |
| Pickups | `pickup_xp_small` / `_medium` / `_large`, `pickup_coin`, `pickup_boss_coin`, `pickup_material`, `pickup_heal`: small looping SpriteFrames, centred. |
| Decor | `art/props/prop_*.png` stand on their **bottom-centre pixel** (Y-sort by that point): oak, dead tree, bush, rocks, pillars, ruin wall, fence, haystack, pumpkins, graves, flowers. Tiles: `tile_grass_*`, `tile_path_*`, `tile_path_edge_*` (grass on top; rotate for other sides). |
| Boon slot | `slot_drop` (40×80, ground point (20, 76)) plays once when the slot lands, then switch to `slot_idle` / `slot_spin` / `slot_jackpot`; `art/props/slot_used.png` once used. Reel symbols: `art/icons/icon_boon_<id>.png` (ids as in `data/boons.json`) and `icon_jackpot_<id>.png`, 16×16 (draw at 2× on cards). |
| HUD | `art/hud/`: `hud_bar_frame` (80×8) with `hud_bar_fill_health` / `hud_bar_fill_xp` (76×4, inset (2, 2), crop or scale x for the value); `hud_boss_bar_frame` (200×12) with `hud_boss_bar_fill` / `_p2` (192×4, inset (4, 4)); `hud_card_normal` / `_enhanced` / `_jackpot` (72×96: icon well at (18, 10)-(53, 37), title under it, divider at y 44, description below); `hud_timer_frame` (48×14), `hud_icon_kills` (10×10), `hud_panel` (24×24, 9-slice margins 6). |
| Mage tree | Families recolour the Mage like `mage_fire`: `mage_necro`. Necromancy subclass layers: `mage_necro_acc_doctor_apron`, `mage_necro_acc_poison_flasks`, `mage_necro_acc_ghost_spirits` (stack like the Fire ones). Arcane: `fx_rune_bolt` / `_t2` / `_t3`, `fx_rune_shard`, `fx_rune_mark` (16×12 on the ground). Fire: `fx_fireball`, `fx_fire_explosion` (48×48), `fx_phoenix` (32×28, loop), `fx_scorch` (24×12 loop, on the ground), `fx_meteor_fall` (20×40, falls from top-left, the rock at (13, 31)) then `fx_meteor_impact` (64×40, ground centre (32, 28)). |
| Necromancy | `fx_necro_beam` is a 16×12 **segment**: tile it along x for the beam length and rotate the node to aim (centre-left origin); `fx_necro_beam_hit` at the end. Circle (64×32, centre (32, 16)): `fx_necro_circle_open` → `fx_necro_circle` (loop) → `fx_necro_circle_pop` (64×48, ground centre (32, 32)). An eaten enemy: hide it and play `fx_necro_eat` (32×48, ground (16, 40)) at its feet. Minions: `minion_skeleton` (32×32, feet (16, 29)), `minion_brute` (48×44, feet (24, 39)); Doctor: `summon_doctor_golem` (64×64, feet (32, 58)); each has `walk` (6), `attack` (3, hit on frame 1), `hurt`, `death` (6) (all summons: `tools/art/summons.py`). Poison: `fx_flask_green` / `_purple` / `_yellow` (14×14, spinning) and `fx_poison_zone_<colour>` (48×24 loop). Ghost: `fx_ghost_portal` (32×40 loop), `fx_ghost` (16×18 loop). Icons: `icon_family_*`, `icon_sub_*`. |
| Hub | `hub_machine` (200×240): `idle`, `pull` (play on every menu move), `jackpot`. The reel window (x 56–143, y 72–175) is **transparent**: draw a vertical strip of `art/hub/hub_option_<id>.png` (32×32, 34 px apart) **behind** the machine, scroll it, and put `hub_reel_glass` (88×104) on top at (56, 72); the selected option sits in the middle band (glass y 36–67). Options: play, tree, buffs, heroes, hero_slot, settings, quit. `hero_machine` (96×112): `idle`, `spin`, `win`, `lose` (window x 30–65, y 38–61 transparent); `icon_hero_fragment`. |
| World tiles | **Use `art/tiles/world_tileset.tres`** (Godot TileSet, terrain set 0, mode Match Corners). Terrains: 0 grass, 1 grass_dark, 2 grass_dry, 3 dirt, 4 path, 5 field, 6 stone, 7 water (animated, 3 frames). Fill the base with grass **directly** (`set_cell(c, 1, Vector2i(5, 0..3))`, the four solid grass variants), then paint zones and paths with `set_cells_terrain_connect(cells, 0, terrain)`: Godot picks every edge and inner/outer corner by itself, including path curves and crossings. Do not paint the outermost ring of the map with the terrain brush (Godot cannot resolve corners beyond the map). Single cells sticking out of a shape become small rounded bumps, so paint smooth shapes or paths at least 2 cells wide. Each material atlas (`terrain_grass_<material>.png`, 96×64) has 4 extra solid variants in column 4. Every material borders grass; materials do not border each other directly (separate zones with grass). The loose fills `tile_<material>_0..3` and `tile_water_0..2` are there for other uses. Water is not walkable: give those tiles collision in code or use a separate layer. |
| Zone props | All in `art/props/`, standing on their **bottom-centre pixel**. Farm: `prop_farmhouse`, `prop_fence_segment` (32×20, tiles horizontally; posts at the ends) + `prop_fence_post`, `prop_cart`, `prop_well`, `prop_hay_pile`, `prop_haystack`, `prop_scarecrow_decor`, `prop_pumpkins`. Graveyard: `prop_cemetery_gate`, `prop_cemetery_wall` (32×24, tiles horizontally), `prop_crypt`, `prop_bare_tree`, `prop_lantern`, `prop_grave`, `prop_grave_cross`. Forest: `prop_pine`, `prop_pine_small`, `prop_bush_large`, `prop_fallen_log`, `prop_mushrooms`, `prop_rock_mossy`. Ruins: `prop_arch`, `prop_column_fallen`, `prop_statue_broken`, `prop_stairs`, `prop_pillar`, `prop_pillar_broken`, `prop_ruin_wall`. Blockers (give them collision): `prop_blocker_boulder` (72×52), `prop_blocker_tree` (88×104), `prop_blocker_thicket` (64×40). Bridges over the stream: `prop_bridge_h` (48×32), `prop_bridge_v` (32×48). `prop_tall_grass_0..2`: SpriteFrames, 2-frame sway. |
| Map events | `art/hud/poi_arrow.png` (10×10, points right: rotate it toward the event) + `poi_icon_<type>` (14×14 badge, 2-frame pulse, keep upright): nest, elite_arena, cursed_altar, shrine. `prop_cursed_altar`, `prop_shrine`: 32×40, ground (16, 38), animations `idle` (4, glowing) and `used`. `field_slot` (silver and teal, so it differs from the gold boon slot): `drop` (40×80, ground (20, 76)), then `idle` / `spin` / `jackpot` / `used` (40×48, same layout as the boon slot). `fx_nest_awaken`: 64×32 one-shot, ground centre (32, 22). Elite modifier auras `fx_elite_<swift / armored / splits / summoner / burning>`: 16×16 loop, draw above the elite's head. |
| Living Sun | `mage_sun` (Mage frames + `hurt`), `fx_living_sun` (32×32, centred: `idle` loop, `fire` 3), `fx_supernova` (160×160, 8 frames, centred; scale the node for bigger rings), `fx_solar_flare` (24×12 loop, ground), `fx_comet` (32×16 loop, faces right: rotate to the travel direction), `art/hud/hud_bar_fill_heat.png` (76×4). |
| Lich King | `mage_lich` (Mage frames + `hurt`), `mage_lich_ghost` (`idle`, `walk`; already semi-transparent), `prop_phylactery` (24×32, ground (12, 30): `idle`, `drain` loop, `revive` one-shot), `summon_bone_colossus` (80×80, feet (40, 74), offset (0, −34): `idle`, `walk`, `attack`, `hurt`, `death`). |
| Family extras | `mage_fire` and `mage_necro` and all their accessory layers now have `hurt` (1 frame): play it on every layer. `minion_skeleton`, `minion_brute`, `summon_doctor_golem` have `idle` (2). `minion_flask_carrier` (PixelLab skeleton in a balloon, 32×32, shadow (16, 29), offset (0, −13); `summons.py` still draws 24×24 frames that PixelLab replaces: `fly` loop, `drop` 2; release the flask on the last `drop` frame). `fx_flask_red` + `fx_poison_zone_red`. `fx_mark_burst` (32×32 one-shot). `fx_rune_circle` (140×70 one-shot, ground centre (70, 35)). |
| Tree UI | `icon_line_<arcane / fire / necromancy>_<1-3>` (one per line step), `icon_lock`, `icon_token_<fire / necromancy>` (16×16); `icon_skill_point`, `icon_material`, `icon_coin`, `icon_boss_coin` (12×12); `art/hud/hud_event_banner.png` (120×14, 9-slice margins 5); `art/hud/tree_node_frame_<normal / owned / selected / locked>.png` (36×36, put a 16×16 icon at 2× in the centre). |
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
godot --headless --path . --import && godot --headless --path . -s tools/art/make_tileset.gd   # after build_art
godot --headless --path . --import
godot --headless --path . -s tools/validate.gd  # must print 0 errors
```
Then run the game and look at it. Commit in small steps with clear messages.

## First milestone: vertical slice (done, kept for history)

Proved the loop was fun before building wide:
1. The Mage walks (WASD / arrows / gamepad) on a tiled meadow; camera follows.
2. Rune Bolt fires at the nearest enemy automatically; damage numbers; enemy death.
3. A horde that ramps up for 10 minutes using the meadow enemies in `art/enemy_*` (peasant = basic, crow = fast swarm, wisp = erratic zigzag, scarecrow elite = tough mini-boss).
4. The boon slot drops by kill count and offers 3 boons from `data/boons.json`.
5. The Scarecrow Lord at 10:00 with telegraphed attacks (`boss_scarecrow_lord`, phase 2 `_p2` at 50% health).
6. Back to a plain hub screen that shows earned XP / skill points (the slot-machine hub comes later).
