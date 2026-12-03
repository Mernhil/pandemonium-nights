# Pandemonium Nights: core design

Exported from the design doc on 30 Nov 2026; updated 2 Dec 2026 for the city (the game started as "Medieval Survivor" on a meadow). The doc on claude.ai is the source of truth; update this file when it changes. The city plan (`docs/plan_city.md`), the districts (`docs/district_1.md`) and the world draft (`docs/world.md`) win over anything older here.

## Overview

A survivor game set in **Pandemonium**, a demon night city split into districts: short runs against hordes in one district that end with its boss, then back to a slot-machine hub to spend skill points, coins and materials on a branching weapon-evolution tree. Three pillars:

- **Runs**: an auto-attacking hero with a dash, boon slots, map events and a district boss.
- **Hub**: the main menu is a pseudo-3D pixel-art slot machine in a neon casino, with small capped quality-of-life buffs and a hero slot machine paid with boss coins.
- **Evolution tree**: each hero's weapon grows along a persistent tree of lines, families, subclasses and final classes.

Art direction: pixel art, side-view sprites mirrored for left and right, 24×32 characters on 48×44 frames, 3 to 4 tones per material. Rainy night streets tinted dark blue-violet; light comes only from neon (pink and dark red), street lamps, fires and a glow around the hero. Spell effects stay bright.

## Core loop

Run in a district (hordes, boon slots by kill count, map events, dash out of trouble) → timer ends → Boss (telegraphed attacks, phase 2 at 50% health) → boss beaten → Slot-machine hub (coins: capped buffs; materials and skill points: weapon tree) → start the next run. A death also returns to the hub and keeps 50% of the run's coins.

## Hub and economy

The hub is a pseudo-3D pixel-art slot machine on the floor of a neon casino. Its reel windows show the selected option (Play, Upgrades, Heroes, Settings); every move up or down pulls the lever and spins the reels to the next option.

| Currency | Where it comes from | Spent on |
| --- | --- | --- |
| Skill points | 1 per hero rank, plus field slots | The hero's persistent tree |
| Coins | Every run: enemies and pickups | Permanent quality-of-life buffs |
| Materials | Elites, bosses, field slots | Unlocking tree nodes and level caps |
| Boss coins | One per boss beaten (proposed) | Spins on the hero slot machine |
| Hero fragments | Every losing hero spin | Unlocking a hero of your choice |

Permanent buffs stay few and low-capped, mostly quality of life. Real power comes from the weapon tree.

**Hero slot machine.** One boss coin buys one spin. A win unlocks the hero shown on the reels; the reels only roll heroes you don't own yet, so there are no duplicates. A loss gives 1 hero fragment; collect enough and you unlock any hero you pick, so bad luck always ends.

## Weapons, levels and evolutions

Levels add raw stats; evolutions change what the weapon is.

1. **Persistent hero rank.** There is no run level: XP from runs raises the hero's rank, and each rank gives 1 skill point, spent in the hub on the tree. Materials unlock which nodes and level caps exist.
2. **Rank cap.** It starts at 15 and rises for all heroes with every level beaten for the first time. Heroes below your highest-ranked hero gain double XP. Target: a full tree in about 25 runs.
3. **Levels 1 to 6.** Each weapon level costs 1 skill point and adds one simple stat: projectile speed, size, count, pierce, damage or cooldown. Early on, weapons cap at level 3.
4. **Evolutions add mechanics, not just numbers.** An evolution costs 3 skill points, keeps what came before and layers a new behaviour on top. After it the level goes back to 1 and its bonuses bake into the new move's base stats.
5. **Lines.** The trunk has three evolutions; at one of them you switch by hand to a family. Maxing the family line earns a subclass token, spent on any subclass of that family. A subclass adds to what you have (a new effect or a companion weapon) and has its own levels and evolutions; maxing it earns another token, so the order is free. With the family line and all its subclasses at max, they merge into a final class: a designed mash-up, not a random stack.
6. **Boon slot.** A slot machine drops onto the field after a number of kills that grows each time (50, then 25 more each time); spin it for 3 boons and keep one for the run.
7. **Field slots.** Elites and bosses drop slots that give a bonus skill point and materials. A cursed slot offers a curse (for example enemies +25% health) in exchange for double materials until the run ends.

## Boons

Boons are the hub's permanent buffs, stronger and only for one run. One reel symbol gives the normal boon, two matching symbols an enhanced one (×1.5), three a jackpot boon. Full list with numbers: `data/boons.json`.

Might (damage), Haste (cooldown), Reach (area), Volley (+1 projectile or count), Swiftness (move speed), Vigor (max health), Mending (regeneration), Bulwark (flat damage reduction), Lodestone (pickup radius), Scholar (rank XP), Greed (coins and materials), Fortune (slot odds).

Jackpot boons: Glass Cannon (+50% damage, −40% health), Second Wind (revive once at 50%), Overcharge (every 10 s the weapon fires twice), Blood Price (kills heal, no regeneration).

Boon stats follow the forms table, so no boon is useless for any weapon.

## Forms and stat conversion

Every move has a form: bullet, beam, area, summon or melee arc. On a line change, stats that exist in the new form carry over; the rest convert at equal value. The evolution screen shows each conversion, for example "Bullet speed +30% → Ray tick rate +30%".

| Level stat | → Beam | → Area | → Summon | → Melee arc |
| --- | --- | --- | --- | --- |
| Speed | Tick rate (damage per second) | Expansion speed | Minion speed | Swing speed |
| Size | Ray width | Radius | Minion health | Arc width |
| Count | Extra rays or bounces | Extra zones | Max minions | Extra slashes |
| Pierce | Ray length | Duration | Minion damage | Knockback |

Damage and cooldown exist in every form and always carry over unchanged.

## Heroes and starting weapons

| Hero | Look | Starting weapon | Form |
| --- | --- | --- | --- |
| Paladin | White and gold plate, dark purple cape and plume | Holy Cleave: an arc aimed at the nearest enemy, 16 directions | Melee arc |
| Mage | Hooded wanderer, dark grey robe with glowing runes, white beard, crystal staff | Rune Bolt: a homing bolt | Bullet |
| Demon Butler | Old upright demon, black tailcoat, monocle, bone horns, white handlebar moustache, cane | Hellfire Pool: a burning puddle that damages over time | Area |

Families recolour the hero (subclass accessory layers were removed by the user, 3 Dec 2026). The final class gets a full redesign.

## Mage prototype tree

The Mage starts on the Arcane trunk (Rune Bolt → Arcane I → Arcane II → Arcane III). Arcane I opens the Fire family and Arcane II the Necromancy family. Each family has a main line and three subclasses that add to it, unlocked with tokens in any order; with all four at max they merge into a final class. Machine-readable version: `data/mage_tree.json`.

| Part | Unlocked by | Adds (proposed) |
| --- | --- | --- |
| Arcane I–III (trunk) | Rune Bolt at level 6 | Homing bolts, rune marks, splitting shards |
| Fire I–III (family line) | Arcane I | Fireballs and explosions: burst, not damage over time |
| Fire subclass: companion | A token | A phoenix that flies around and attacks on its own |
| Fire subclass: zone | A token | A trail of scorched ground that burns |
| Fire subclass: barrage | A token | A meteor shower on the densest group |
| Living Sun (Fire final class) | Line and all subclasses at max | Chosen 30 Nov: a hovering sun charges with kills (Heat) and at full Heat goes Supernova (screen burst + meteor storm). 3 Dec: the phoenix shoots the fireballs, not the sun; the sun shows its charge by colour (grey empty, full colour charged) |
| Necromancy I–III (family line) | Arcane II | Kills raise minions |
| Necromancy subclasses: Doctor, Poison, Ghost | A token each | A big stitched summon (Frankenstein style); thrown poison flasks that leave debuffing zones; a wandering portal whose ghosts swarm enemies for tick damage |
| Lich King (final class) | Line and all subclasses at max | Chosen 30 Nov: a phylactery stores life drained by the beams; on death you become a ghost commanding the army and revive if they kill enough in time |

**Rule: classes change the form, subclasses add.** A family line changes the base projectile into a new form, with its levels carried over through the stat conversion (the Necromancy Mage's projectile becomes a constant beam, and a kill by the beam summons a minion). Subclasses add effects on top without replacing anything.

**Proposed: Tome class (a future fourth hero, later; the Butler keeps his own design).** Books orbit the hero; the class is about shielding yourself. Its odd class merges in projectiles: books orbit a few seconds, launch one by one at enemies, and a new circle forms once all have hit. Subclasses: Support (shield that explodes after absorbing a set amount, then cooldown) and From Above (beams on random enemies that wander and leave a trail when upgraded). The third subclass is still open. Not part of the first milestone.

**Third family (proposed): Blood.** Opens at Arcane III (proposed), with the subclasses Bones, Big Blood and Lifesteal.

**All names are placeholders** (heroes excepted) until a naming pass; code must use the ids in `data/`, never display names, so renaming is a data change.

**Necromancy visuals.** The summoning circle is a perspective ellipse with runes on its rim and its own summoning animation; an enemy it eats sinks in with a flash of light. Ghosts swarm onto an enemy and deal tick damage.

**Necromancy answers (30 Nov 2026):** (1) the Doctor's big summon fights **beside** the small minions; (2) the poison flasks are carried by **flying minions** that drop them on targets ; flask types differ and are added by level: a slowing glass flask first, then a poison flask that leaves a pool, then a red flask that weakens the damage of whoever it hits; all flasks deal small/medium area damage; (3) the ghost portal **spawns on enemies**, and as it is upgraded it starts **moving from enemy to enemy**.

**How the Necromancy line grows.** Each evolution keeps what came before and adds a mechanic:

| Evolution | What it adds |
| --- | --- |
| Necromancy I | A projectile that spawns a minion when it kills |
| Necromancy II | A kill opens a magic circle that summons 2 minions and one stronger zombie |
| Necromancy III | When the circle pops it consumes the enemies inside and spawns minions based on what it ate; an enemy with too much health is damaged instead and spawns fewer minions, based on the damage dealt |

Minions need a cap on how many exist at once.

## The city, districts and bosses

The city is split into **districts**, each a generated map with its own enemies, events and boss
(`data/districts.json`; `GameData.file()` swaps in each district's data files). Streets run in a grid
between solid city blocks; the walkers follow a flow field round the buildings, so the streets and alleys
are the paths. Landmark blocks give each district its places to fight: in District 1, Ember Street, the
parking lot, club row, back alleys and the burnt plaza. A dash (charges per hero, stamina pips) gets the
hero out of a crowd; every boss attack is meant to be beaten by dashing.

After the timer (10 minutes) the boss arena closes on the nearest open landmark (a parking lot or the
burnt plaza, cleared of cars), the hero is pulled in if outside it, and the boss appears with its health
bar. Every boss attack is telegraphed on the ground first; a second phase starts at 50% health. A win drops
the boss loot and returns to the hub.

| District | Boss | Signature attacks | State |
| --- | --- | --- | --- |
| 1. Ember Street (nightlife strip) | The Doorman of Hell | Rope lash, door-slam rings with a gap, car toss along lanes, Guest list summons (only while few enemies are alive); phase 2 laser lines | Built |
| 2. Casino Row (the Houses' casinos) | A dealer | To be designed (proposal doc first) | Decided, not designed |
| Vaulted: the haunted meadow | The Scarecrow Lord | Summons crows, scythe sweep; burns once set on fire | Kept in the dev version only |

Map events per district (District 1 names): **sewer grate** (enemies climb out until it is broken),
**fight pit** (elite arena), **cursed ATM** (risk for reward), **neon chapel** (blessing) and **field slots**.

## Technical stack

Godot 4 (4.7 stable; move to 4.8 once stable) with GDScript, shipped on Steam through the GodotSteam GDExtension (Godot 4.4+, MIT). Art comes from Python generators in `tools/art/`. Game data lives in `data/` as JSON. Git from day one. Hordes need object pooling and simple movement instead of a physics body per enemy.

## Decisions (30 Nov 2026)

| Topic | Decision |
| --- | --- |
| Progression | Persistent hero rank and tree; no run level; variety from heroes, their development and boons |
| Skill points | 1 per hero rank; cap starts at 15 and rises with each level beaten; double XP for heroes behind |
| Boon slot | After 50 kills, then every 25 more than the last; 3 boons, keep one |
| Choosing a line | Manual, among unlocked lines |
| Subclass tokens | 1 per maxed part; any subclass of the family, any order; family line first |
| Coins kept on death | 50% |
| Mage fire vs Butler fire | Mage = burst; Butler = damage over time |
| Run length | 10 minutes before the boss |
| Field slots | A bonus skill point and materials; cursed slots for double materials |
| Hero slot machine | 25% win per boss coin, 4 fragments to pick a hero (to tune) |
| Paladin and Butler trees | Designed after the Mage prototype is tested |
| Names | Placeholders until a naming pass; code uses ids |
