# Plan: creature art pass (added 2 Dec 2026, user's yes to add it)

Goal: every creature in the game looks good at game size. The bosses were the worst, then the summons.
The user asked for a check on **all entities**: every enemy, elite, boss and summon is redrawn, and the
heroes get a check pass. Runs right after District 1's art phase (only one art job at a time), before
the attack effects plan.

## How

- **Shared shading rules in `tools/art/common.py`:** 3 tones, light from the top left, a dark outline,
  plus an optional neon rim light for city creatures. Every generator uses them, so the cast looks like
  one style.
- **Pixel maps:** creatures drawn as text grids of colour codes (the method `heroes.py` uses), not
  shapes. Readable faces, hands that are never plain circles, silly details as their own pixel shapes
  (the tone is dark with a wink).
- **More frames:** walk 6, attacks with a clear wind-up, hit and recovery, a real death (no plain fade).
- **Bosses on a 128×128 canvas** with more detail, so they read as bosses. Anchors and offsets are
  updated in the code and in `CLAUDE.md`.
- **A preview sheet per creature for the user before it goes in;** changes on request.

## The list

| Group | Creatures |
| --- | --- |
| **Bosses** (first) | `boss_doorman` and `_p2`, `boss_scarecrow_lord` and `_p2` |
| **Elites** | `enemy_bouncer`, `enemy_scarecrow_elite` |
| **Ember Street enemies** | `enemy_gutter_ghoul`, `enemy_neon_moth`, `enemy_smog_wraith` |
| **Meadow enemies** (vaulted district) | `enemy_peasant`, `enemy_crow`, `enemy_wisp` |
| **Summons: Mage** | `minion_skeleton`, `minion_brute`, `minion_flask_carrier`, `summon_doctor_golem`, `summon_bone_colossus` |
| **Summons: Paladin** | `summon_guardian`, `summon_banner`, `summon_sun_standard` |
| **Summons: Butler** | `summon_imp`, `summon_footman` |
| **Heroes: check pass** | `mage`, `paladin`, `demon_butler`, their family colours (`_fire`, `_necro`, `_crusader`, `_bastion`, `_service`, `_time`), finals (`mage_sun`, `mage_lich` and `_ghost`, `paladin_dawnbreaker`, `paladin_saint`, `demon_butler_lord`, `demon_butler_master`) and accessory layers: fix the worst problems with the same shading rules. The full animation rework of heroes is a separate topic. |

## Phases (each ends with previews, tests and a commit)

| Phase | Work |
| --- | --- |
| 1 | Shading rules in `common.py`; **bosses**: Doorman and Scarecrow Lord, both phases, 128×128 |
| 2 | Elites and Ember Street enemies |
| 3 | Summons (Mage, Paladin, Butler) |
| 4 | Meadow enemies, then the hero check pass |

## Size

Large. Rough guess: 10 to 15% of a 5-hour limit per phase, so 40 to 60% in all. One session per phase,
Opus at medium strength, no helper agents. Each phase starts after the user's yes to its size.

## PixelLab test (3 Dec 2026)

The user tested PixelLab on the bosses and chose the PixelLab versions of `boss_doorman` and
`boss_scarecrow_lord` (both phases) over the code-drawn ones. Made from text descriptions only (no
game sprites as a base, user's rule): `create_image_pro` 96×120 → padded to 128×128 → `animate_image` per
animation → `edit_image` for the phase-2 idle; ground shadows added locally. 59 generations in all.
Source frames: `tools/art/pixellab/`; previews and the comparison video: `docs/previews/pixellab/`.
Phase 2 has its own idle only; its other animations use the phase-1 PixelLab frames for now.
Whether the rest of the cast moves to PixelLab is the user's call (asked 3 Dec).

## PixelLab phase 1: elites and enemies (3 Dec 2026)

`enemy_bouncer`, `enemy_scarecrow_elite`, `enemy_gutter_ghoul`, `enemy_neon_moth`, `enemy_smog_wraith`,
`enemy_peasant`, `enemy_crow`, `enemy_wisp` are now PixelLab art (user: "all fine"). Text descriptions only:
`create_image_pro` (one call each, 80 generations; the user then set Pro Flash, one image, one try, for later
phases) → padded to the game canvas (moth mirrored to face right) → `animate_image` per animation (17 calls,
1 generation each). Hurt = white flash of walk frame 0; ground shadows local; the ghoul's stray specks and the
wisp's fade-out done locally. The elites came out 63 px tall, so (user's choice) their canvas is now 64×70 with
the feet at (32, 64) and `ground_offset` (0, −29); `creatures.py` still draws 64×64 frames that PixelLab replaces.
Weak spots: the peasant's walk barely moves, the scarecrow does not hop, the bouncer's charge arm touches the
right edge. Sources: `tools/art/pixellab/<key>/`; previews, video and scripts: `docs/previews/pixellab/elites/`.
97 generations in this phase (1034.3 → 937.3).

## PixelLab phase 3: heroes (3 Dec 2026)

`mage`, `mage_fire`, `mage_necro`, `mage_sun`, `mage_lich`, `mage_lich_ghost`, `paladin`, `paladin_bastion`,
`paladin_crusader`, `paladin_dawnbreaker`, `paladin_saint` are PixelLab bodies (approved by the user one by one).
32×32 Pro Flash stills, one try each, placed on the 48×44 frame with the feet at (24, 39) → `animate_image`
(4 frames, one try each, 42 calls): idle 2, walk 4, attack 3 for the Mage line, plus `attack_up`/`attack_down`
for the Paladins, ghost idle + walk only. Prompts describe only the body's motion. Frames picked per animation in
`docs/previews/pixellab/heroes/work/assemble_heroes.py` (the ones with the biggest added slash arcs left out where
possible); floating extras removed, hurt = white flash of idle 0, ground shadow local. Holy Cleave still sits on the
new Paladin shoulder. The Saint's halo, bent by PixelLab, is put back from the still (`fix_saint_halo.py`); the
Mage walk was redone once with the same wording as the other walks (the first test dropped the staff). The Demon Butler line was dropped after failed tries and stays code-drawn.
Open: accessory layers (`*_acc_*`) are still the old drawings and
do not yet fit the new bodies (user to choose: redraw in code / PixelLab / hide). Review page and sheets:
`docs/previews/pixellab/heroes/`.

## PixelLab phase 2: summons (3 Dec 2026)

All ten summons are now PixelLab art (user: "All good"): `minion_skeleton`, `minion_brute`, `summon_doctor_golem`,
`summon_bone_colossus`, `summon_guardian`, `summon_imp`, `summon_footman`, `minion_flask_carrier`, `summon_banner`,
`summon_sun_standard`. Text only, `create_image_pro_flash` one image each. Pro Flash fills about 92% of the canvas
height, so each was made at its game canvas or a little shorter (brute and guardian 48×40, colossus 80×76, footman
40×36) and set with its feet on the game's ground point; no anchors changed. The flask carrier was redone once at
the user's request as a skeleton in a balloon; its canvas is now 32×32 with the shadow at (16, 29) and offset
(0, −13) in `scripts/run/poison_flasks.gd` (user's choice). Then `animate_image` (25 calls, 1 generation each):
walk 6, attack 4 → 3 picked (wind-up, hit, recovery), death 6, carrier fly 4 and drop 2, banner sway 2. Idle =
base + 1 px breathing done locally; hurt = white flash; ground shadows local; fades added to the colossus,
guardian and imp deaths (they did not vanish), colossus walk dust removed. Weak spots: the colossus does not
crumble (it loses a leg bone and fades), the imp's attack jab is small, the banner's cross blurs in its sway
frame, a little dust is left at the colossus' feet. Sources: `tools/art/pixellab/<key>/`; previews, video and
scripts: `docs/previews/pixellab/summons/`. 80 generations in this phase (55 images + 25 animations).
Follow-up (user): PixelLab's dark palettes melted into the night background, so the brute, skeleton, red banner
and flask carrier have their fill lifted (V ** 0.7-0.8) and a near-black outer edge (`work/bright.py`). The footman
is try 1 with the Butler coat ramp of `summons.py`, a near-black outline and try 1's whole head (horns, wink, eye; pixel for pixel, aligned by matching) put onto
every upright frame (animate_image had smeared it into blobs; `work/footman_fix.py`). A footman redo and an imp
redo (24×24 is too small for Pro Flash: noise) were not used; the user chose the old code-drawn imp, so `summon_imp` has no PixelLab frames. 90
generations in this phase.
