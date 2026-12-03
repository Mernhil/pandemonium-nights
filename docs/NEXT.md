# What is left: Pandemonium Nights

State on 1 Dec 2026. The plan is `docs/plan_city.md` (approved). District 1 is described in
`docs/district_1.md` (approved). Order: **dash → District 1 → Poker demon → polish → balance**.

## Done

- **Heroes plan** (`docs/plan_heroes.md`): Mage, Paladin and Demon Butler trees complete, with all lines,
  subclasses, finals and art.
- **Phase 1, dash + stamina:**
  - Space, Shift or a pad shoulder; the hero is untouchable for a moment.
  - Charges per hero in `data/heroes.json`.
  - After-images in the hero's colour, a dust puff, and stamina pips in the HUD.
  - The autopilot dashes in smoke tests.
- **Phase 2, District 1 "Ember Street"** (the bulk of it):
  - Renamed to **Pandemonium Nights**: window title, save folder (old saves copied) and docs.
  - Districts system:
    - `data/districts.json` defines each district.
    - `GameData.file()` swaps in each district's own data files (`world_ember`, `horde_ember`,
      `events_ember`, `decor_ember`).
    - The meadow is **vaulted**: not played, but the dev version's District row can still start it.
  - City map (`scripts/run/city_map.gd`):
    - A street grid with city blocks, sidewalks, roofs and shopfronts.
    - Landmarks: parking lot, club row, back alley, burnt plaza.
    - Cars, lamps, neon, puddles.
    - A flow field so walkers go round buildings.
  - Night (`scripts/run/night.gd`):
    - The map is tinted dark; PointLight2D lights on lamps, neon and fires, plus a glow around the hero.
    - Effects, pickups, slots and damage numbers stay bright (unshaded).
  - Enemies:
    - Gutter Ghoul (swarm), Neon Moth (flock), Smog Wraith (leaves smog that slows the hero).
    - Bouncer elite (plants its feet with a warning line, then charges).
  - Boss (`scripts/run/doorman_boss.gd`), the Doorman of Hell:
    - Rope lash, door-slam rings with a gap, car toss along marked lanes, and summons.
    - Phase 2: laser lines.
  - Events reskinned: sewer grate, fight pit, cursed ATM, neon chapel.
  - Neon casino background in the hub.
  - **pixelfx** (MIT, github.com/patch-gg/pixelfx):
    - Some effects are exported from it by `tools/art/pixelfx_import.py` (list in
      `tools/art/pixelfx_effects.json`, cache in `tools/art/pixelfx_cache/`, credit in `CREDITS.md`).
    - Rule: pixelfx is for **effects only**; characters, enemies, tiles and props come from our own
      generators in `tools/art/`.
  - **Pause menu** (Esc): Resume, Settings, Restart run, Quit to hub. Quitting counts as a death.
  - **Dawnbreaker** (2 Dec 2026) replaces the Paladin's Crusader final "Avenging Angel" (angels stay Aeliel's):
    - L1 molten hammer: every slam leaves a burning sunrise crater (damage over time).
    - L3 each slam plants the banner as a sun standard; craters near a standard flare.
    - L5 the charge ends in a huge slam with a great crater. L6 standing in a crater: 30% less damage taken.
    - Code in `scripts/run/hammer_slam.gd`; numbers in `data/mechanics.json` under `crusader_final`.
    - Art: `paladin_dawnbreaker` (ivory-and-gold armour, sunrise cape, molten hammer, no wings),
      `fx_sunrise_crater`, `fx_crater_flare`, `summon_sun_standard`; `fx_dawn_slam` from pixelfx.

## District 1 finish (2 Dec 2026, branch `district1-finish`)

Items 1 to 11 of the old "Still to do in Phase 2" list are done:

1. **Pause menu** has an automated check in `test_screens`: Esc pauses and resumes, Esc during a boon pick does
   nothing, Settings opens over the paused run, Restart keeps the hero, Quit goes to the hub.
2. **Boss arena**: closes on the nearest parking lot or burnt plaza (`CityMap.arena_spot`), cleared of cars,
   roofs and blockers (`CityMap.clear_arena`). The hero is pulled in (pixelfx poof); the Doorman stays inside it.
3. **Doorman summons**: with the base weapon, 30 summons kept him out of reach (the bolt hits the nearest
   enemy). `tune_max_alive` is now 10.
4. **Walkers vs buildings**: spacing moves walkers through `slide()`, and any walker inside a building is
   moved out 4 times a second. The smoke report prints `inside=` (always 0) and `lights_on_screen=` (3 to 6).
5. **City look**: brighter roofs with texture, skylights and neon puddles; roof brightness lift lowered to
   suit. Only the south side shows a shopfront, which is right for the 3/4 view. The light count is fine
   (about 3 to 6 lights on screen).
6. **Hub slot machine** in neon: black lacquer, pink and red tubes, cyan bulbs, a 777.
7. **City event badges** `poi_icon_city_*` (sewer grate, fight pit, cursed ATM, neon chapel); a district
   picks its set with `poi_icons` in `data/districts.json`.
8. **Sounds**: ghoul/moth deaths, wraith smog, Bouncer plant and charge, Doorman lash, slam, toss, car crash,
   summon, sign break, laser, death (`tools/art/sfx.py`; names in `data/enemies.json` / `bosses.json`;
   volumes in `data/audio.json`).
9. **Docs**: `docs/design.md` describes the city.
10. **pixelfx**: `fx_bouncer_stomp`, `fx_doorman_death`, `fx_arena_warp`.
11. **Cloud border**: a thin ring of dark cloud banks lit pink and dark red from below, drifting slowly
    (`tune_cloud_*` in `data/world_ember.json`); nobody can walk into it (`tune_cloud_block_px`).

Still open from this pass: without god mode every hero dies at about 1:00 to 1:20 on Ember Street
(also before this pass); that belongs to the balance pass. **Done in the balance pass, District 1 (3 Dec 2026):**
see below.

## Balance pass, District 1 (3 Dec 2026, branch `district1-finish`)

Plan: `docs/plan_balance.md` (steps 1 to 5 done). Average seconds until death, 4 runs each
(`py -3 tools/balance_runs.py --runs 4`):

| Hero | p0 novice | p0 decent | p1 novice | p1 decent |
| --- | --- | --- | --- | --- |
| Mage | 236 | 298 | 552 | 666, 1/4 wins |
| Paladin | 191 | 560 | 489, 1/4 wins | 440 |
| Demon Butler | 96 | 425 | 127 | 564 |

- A fresh hero (p0) played by the decent bot now lasts 5:00 to 9:20 on average (target 4+ min); one
  Mage run in four still dies early (about 2:00).
- p1 heroes reach the Doorman in about half of their runs; the Mage wins some, the Paladin and Butler mostly
  lose the fight. The bots never read telegraphs (slam rings, toss), which is the margin a real player adds.
- Boss fight with god mode: about 1 to 3 min for a p1 hero (Doorman 5000 hp).
- Smoke bots now close in on the boss to their base weapon's reach (`Player._bot_reach`); before, the
  Paladin never hit the Doorman. The pocket watch beam prefers the boss, like the base weapons.
- Not changed: boon slot pacing (`data/progression.json`, 50 kills then +25 each); heroes get only about
  4 boons by 5:00. Worth a look in the full balance pass.

## District 2: Casino Row (decided 2 Dec 2026)

The heart of the city: the Houses' own casinos; the Poker demon's former House; a final dealer boss.
It comes after the Poker demon phase. Design it the same way as District 1: a proposal doc first,
approved before building.

## Creature art pass (added 2 Dec 2026)

Right after District 1's art phase: redraw every enemy, elite, boss and summon, plus a check pass on the
heroes. Bosses first. The plan is in `docs/plan_entity_art.md`.

- Phase 2 done (3 Dec 2026): Bouncer, Pumpkin Scarecrow, Gutter Ghoul, Neon Moth and Smog Wraith redrawn in
  `tools/art/creatures.py` (walk 6, death 6, Bouncer plant 2). `keep_changed.py` now keeps changed `.tres`
  files, which also put Phase 1's new boss frames into the boss SpriteFrames. Previews: `docs/previews/creature_p2_*.png`.
- Phase 3 done (3 Dec 2026): every summon redrawn on one rigged biped in `tools/art/summons.py` (Skeleton,
  Brute, Doctor Golem, Bone Colossus, Flask Carrier, Guardian, Banner, Sun Standard, Imp, Footman): walk 6,
  death 6, attacks still 3 frames (hit on frame 1). Previews: `docs/previews/creature_p3_*.png`.

## Attack effects pass

After the creature art pass: every attack gets its own effects. The plan is in `docs/plan_attack_fx.md`.

- Phase 1 done (3 Dec 2026): shared effects split. Mage fire uses `fx_mage_fire_explosion`; Hellfire pools use
  `fx_hellfire_explosion` (crimson and black); banquet and bottles use `fx_wine_explosion`; Rewind uses
  `fx_rewind_burst`; the hourglass uses `fx_hourglass_shatter`; plates use `fx_plate_shatter`; Bastion shields
  and the Guardian use `fx_holy_burst`; the hammer slam uses `fx_slam_shockwave`; Holy Hammers use `fx_hammer_impact`.
  Every hit without its own impact art now plays its line's spark (`fx_hit_<holy / crusader / bastion / necro /
  fire / hellfire / service / time>`), chosen by damage source in `data/hit_sparks.json` (one spark per enemy
  every 0.15 s). All come from pixelfx; `pixelfx_effects.json` gained `crop` and `recolor` (by brightness).
  Preview sheets: `tools/art/fx_sheet.py`, `docs/previews/fx_p1_*.png`.
- Phase 2 done (3 Dec 2026): Mage. Arcane: `fx_arcane_cast` at the staff on every bolt, `fx_arcane_impact`
  (violet, `weapons.json` impact_art), its own mark burst `fx_arcane_mark`. Fire: `fx_fire_cast`, a fire
  trail behind every fireball (`fx_fire_trail`, every 0.05 s), `fx_meteor_blast` for Meteor Shower and the
  Living Sun's meteors. Poison: a flask shatter per colour (`fx_flask_shatter_<green / yellow / red>`).
  Necromancy hits use `fx_hit_necro` (phase 1). Not redone: Living Sun supernova, Lich soul pull, rune circle,
  scorch, phoenix trail, the necro beam and circle art (left as they are). Preview: `docs/previews/fx_p2_mage.png`.
- Phase 3 done (3 Dec 2026): Paladin. Radiance: `fx_holy_flash` on every cleave swing (hits use `fx_hit_holy`).
  Crusader: molten-gold dust trail while charging (`fx_charge_trail`), `fx_banner_plant` when a banner lands, own
  slam and hammer impacts (phase 1). Bastion: shield hits flash `fx_shield_block`; Judgment strikes with
  `fx_judgment_strike` under the light pillar; `fx_holy_burst` is now a silver-blue ring burst. Not redone: the
  cleave arcs and their t2/t3 sizes, dawn wave, light band, aegis aura. Preview: `docs/previews/fx_p3_paladin.png`.
- Phase 4 done (3 Dec 2026): Butler. Hellfire: every pool opens with a crimson burst (`fx_hellfire_open`), explosions
  `fx_hellfire_explosion` (phase 1). Service: the Valet's blink leaves a wine-red flash where he leaves and lands
  (`fx_valet_blink`); the dinner bell strikes its target with `fx_bell_strike`; banquet, bottles and plates use phase 1's
  own effects. Timekeeping: every chime sends out a teal-and-brass ring burst (`fx_chime_burst`); Rewind and the hourglass
  use phase 1's effects. Not redone: pool merge (inferno), the stored-time release, the bell and chime sprites. Preview:
  `docs/previews/fx_p4_butler.png`.
- Phase 5 done (3 Dec 2026): level growth and enemy reactions. Each line's main effect (arcane impact, fire explosion,
  necro spark, holy flash, slam shockwave, shield block, hellfire explosion, wine explosion, chime burst) is 15% bigger
  with 2 extra line sparks at level 3, and at level 6 plays its brighter `_l6` art 35% bigger with 3 sparks
  (`data/fx_levels.json`, read by `FxPool.play`; the level is the highest level among the line's parts this run; the
  necro spark gets no extra sparks). Enemies (`data/enemy_fx.json`): families flesh, flyer and spirit, each with a hurt
  tint while the hurt frame shows and a death puff (`fx_death_flesh / flyer / spirit`). Previews:
  `docs/previews/fx_p5_levels.png`, `docs/previews/fx_p5_enemies.png`.

## Phase 3: Poker demon (next hero, becomes the starting hero)

Plan: `docs/plan_poker_demon.md` (build phases A–E, approved 3 Dec 2026).

1. **Phase A done (3 Dec 2026): trees with a root part and any number of lines; all 4 trees imported.**
   - Data: a hero may have `root_line` (the Poker Demon: `card_throw` in `deck`, not one of his 4 `lines`);
     `Upgrades.all_lines()` lists the root's line first. `poker_demon` has 29 parts in `data/upgrades.json`
     (he is not in `heroes.json` yet, so he is not playable). Mage, Paladin and Butler each gained 3 base-line
     subclasses and a final (`arcane_*`, `radiance_*`, `hellfire_*`). Each has a `hook` (Sigil, Faith, Tab).
   - Every new part except `card_throw` has `"locked": "Not built yet"`: it shows in the tree but can never be
     owned, so old parts and saves behave exactly as before. Remove the flag when a part's code lands (B, E).
     Phase E also gives `arcane_3` / `radiance_3` / `hellfire_3` their `gives_token` (left out now: it would
     hand out tokens for subclasses that cannot be unlocked yet).
   - Tree screen: a root part sits at the start of the first row; taller trees scroll and follow the focus.
     The Mage, Paladin and Butler trees now have one more (locked) row and scroll a little at the bottom.
   - Icons of the new parts are missing (`docs/missing_art.md`); the tree shows an empty frame until then.
   - Tests: `test_upgrades` has a 4-line + root fixture; `test_screens` checks the Poker tree scroll (with
     `--shots` on a hidden desktop it saves `screen_tree_poker*.png`).
2. **Phase B next:** the Poker Demon's code (card throw, poker hand, HUD hand row, the 4 suits).
3. **Build:**
   - Base weapon: card throws that build a poker hand; a pair, flush or full house sets off a bigger effect.
   - 4 suit lines, subclasses, finals, and all the art, the same way as the Paladin and the Butler.
4. **Make him the starting hero.** The Mage moves to the hero slot machine.

## After that

- **Polish:** collision feel, performance, details.
- **Balance pass** with everything in:
  - **Boss fights: 10 minutes at most, for a hero at the right level for that district and difficulty** (user, 2 Dec 2026). Under-levelled heroes may take longer; that is the push to upgrade. The balance pass defines "the right level" per district and difficulty (rank and tree progress) and tests boss times at that level. Ideas: a stagger window after each big attack (takes more damage), weapons prefer the boss, lower boss health.
  - Fire is strongest.
  - The Mage without god mode dies early in smoke runs (better after the District 1 pass).
  - The Paladin and Butler base weapons are slow against bosses.
  - The dash weakens the Valet's blink, Rewind and the Paladin's block.
- **Later ideas** (`docs/ideas.md` and the roadmap): more districts, MonKee (a monkey whose staff is a
  "key"), Gun Brodie (revolver trunk; SMG, explosive and mechanic lines; turrets that stay put and aim).

## How to work on it

- **Godot 4.7.** `Play.bat` plays; `Play Dev.bat` is the dev version (everything unlocked, Dev loadout with
  hero, line, weapon, subclasses, difficulty and district).
- **Smoke test (headless):**
  `godot --headless --path . --fixed-fps 60 -- --smoke [--smoke-short] [--smoke-god] [--smoke-hero=X] [--smoke-line=X] [--smoke-diff=X] [--smoke-district=meadow] [--shots]`
- **Tests:**
  - `godot --headless --path . res://tools/tests/test_upgrades.tscn -- --test` (also `test_screens`)
  - `test_dev.tscn -- --dev`
  - `godot --headless --path . -s tools/validate.gd`
- **Art pipeline, in this order:**
  1. `py -3 tools/art/build_art.py`
  2. `py -3 tools/art/keep_changed.py`
  3. `godot --headless --path . --import`
  4. `godot --headless --path . -s tools/art/make_tileset.gd` (always after build_art: the build wipes
     `art/tiles/*_tileset.tres`)
  5. The validator.
- **pixelfx re-export** (needs Node and a checkout at `../_vendor/pixelfx`):
  `py -3 tools/art/pixelfx_import.py --refresh`
