# Plan: upgrade system (Mage)

Scope: the hub's **Weapon tree** (skill points + materials) and **Upgrades** (permanent buffs for coins), and the Mage's tree working in runs. All numbers are `tune_` starting values in `data/`. Built by Claude in this chat, no helper agents.

## Changes to things already decided (need your yes)

1. **Rune Bolt already homes** (design: "a homing bolt"), so Arcane I cannot "add homing". Proposed: Arcane I = stronger homing + rune marks.
2. **Level stats:** the design lists six stats for levels 2–6 (five level-ups). Proposed: at each level-up **you pick** one of the six, each once (so one stat stays unpicked per part).
3. **Subclass evolutions and final classes** are not designed yet. Proposed: subclasses get levels 1–6 now; their evolutions and the final classes come later.
4. **Necromancy** is shown in the tree but locked until phase D.
5. **Blood** family is not shown (only proposed in the design).

## Rules as built

| Thing | Rule (proposed numbers) |
| --- | --- |
| Parts | Rune Bolt, Arcane I–III, Fire I–III, Fire companion / zone / barrage. Each part has levels 1–6. |
| Level-up | 1 skill point; pick one stat: speed +25%, size +25%, count +1, pierce +1, damage +25%, cooldown −15%. |
| Level cap | Each part starts capped at level 3. Raising the cap to 6 costs materials (trunk 3, Fire line 5, subclass 6). |
| Evolution | Needs the current part at level 6; costs 3 skill points + materials (Arcane 4, Fire 6). Level goes back to 1; all picked stats carry over into the new part (baked in). |
| Line choice | Arcane I unlocks Fire I. You switch the active line by hand in the tree (Arcane or Fire); progress on both is kept. |
| Form change | Fire turns the bolt into an exploding fireball (area form). Your stats convert by the design's table: speed → explosion speed, size → radius, count → extra fireballs, pierce → burn-free blast duration (explosion lingers), damage and cooldown unchanged. |
| Tokens | Fire III at level 6 gives 1 subclass token; each subclass at level 6 gives another. A token unlocks any Fire subclass. |
| Looks | On the Fire line the Mage uses `mage_fire`; each owned Fire subclass adds its accessory layer. |
| Upgrades (coins) | The 9 boons with a hub value (might, haste, reach, swiftness, vigor, mending, lodestone, scholar, greed): 5 tiers each, costs 50 / 100 / 200 / 400 / 800 coins, + the boon's `hub_per_tier` per tier. |

## What each part does in a run

| Part | Adds (keeps everything before) | Art |
| --- | --- | --- |
| Rune Bolt | Homing bolt (as now) | `fx_rune_bolt` |
| Arcane I | Sharper homing; hits leave a rune mark that bursts after 1 s for 50% damage | `fx_rune_mark`, `fx_rune_impact` |
| Arcane II | Bolts split into 3 shards on their last hit | `fx_rune_bolt_t2`, `fx_rune_shard` |
| Arcane III | Shards also leave rune marks; marks chain to a nearby enemy | `fx_rune_bolt_t3` |
| Fire I | Fireball that explodes on impact (burst) | `fx_fireball`, `fx_fire_explosion` |
| Fire II | A second, delayed blast in the same spot | same |
| Fire III | Each explosion throws 3 small fireballs outward | same |
| Fire companion | A phoenix circles you and dives at enemies | `fx_phoenix` |
| Fire zone | You leave a trail of scorched ground that burns | `fx_scorch` |
| Fire barrage | Every few seconds a meteor falls on the densest group | `fx_meteor_fall`, `fx_meteor_impact` |

## Phases (each ends committed and tested)

| Phase | Work |
| --- | --- |
| A | Tree and buff data, save format, **Weapon tree** and **Upgrades** hub screens, level / cap / evolve / line choice, buffs and level stats applied in runs. Debug key in the hub: F6 gives 10 skill points, 30 materials, 1000 coins. |
| B | Arcane I–III mechanics in runs. |
| C | Fire line (fireball form + stat conversion), the three Fire subclasses, palette and accessory layers. |
| D | Necromancy (after C): beam line with minions, Doctor summon beside the minions, flying minions dropping poison flasks, ghost portal that spawns on enemies and later hops between them. Flask types: decided in the Skill Tree Designer (slow glass, then poison pool, then a weakening red flask). |

Rough size: A is the biggest (about as much as the boss + HUD + hub work together), B is small, C is medium. Necromancy answers recorded in `docs/design.md`.
