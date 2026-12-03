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
