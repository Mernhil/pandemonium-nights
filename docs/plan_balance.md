# Plan: balance curve per district

Draft, 2 Dec 2026. Needs your yes before anything is built.

## Changes to things already decided

- `docs/NEXT.md` puts the balance pass after the Poker demon. This plan adds a **District 1 pass now**
  (steps 1 to 5); the full pass for later districts stays where it is (step 6).
- Base weapons will **prefer the boss when he is in range** (new rule for every hero's starting weapon).
- The Doorman's `tune_max_alive` (now 10) may move again in step 5.

## The idea

Each district has a bar to clear, and the bar rises district by district. The bar has two parts:
**how strong the hero is** (rank, tree, boons) and **how well you play** (moving, dashing, picking fights).
District 1 is beaten by a new player in a few runs; later districts need a stronger tree *and* better play.

## Targets per district

| District | Hero strength it expects | Skill it expects | Target |
| --- | --- | --- | --- |
| 1. Ember Street | Rank 1–5, base weapon level 3, a few buffs | New player: keeps moving, uses the dash sometimes | First run lasts 4+ min; a win within about 3–5 runs; boss fight 2–3 min |
| 2. Casino Row | A family line started (rank about 10) | Kites the crowd, dashes through attacks | A rank-5 hero dies mid-run; a family-line hero wins about half the time |
| 3 and on | A subclass, then a final | Few mistakes, uses every tool | Set when the district is designed |

## How it is measured

The smoke autopilot stands in for a player. Today it walks in a slow circle and only dashes when hit, which
is weaker than a real new player, so part of the "dies at 1:00" may be the bot, not the game.

1. **Two bot skill levels**: `novice` (today's circling bot) and `decent` (keeps away from the densest
   crowd, picks up XP, dashes through gaps and out of telegraphs). The `decent` bot is the stand-in for "new
   player who plays sensibly"; `novice` is the floor.
2. **Hero profiles** for smoke runs (`--smoke-profile=`): `p0` fresh (rank 1, base weapon level 1), `p1`
   (rank 5, base weapon level 3, a few buffs), `p2` (a family line started), later `p3` (subclass) and
   `p4` (final).
3. **A batch runner** (headless, muted, closes itself) that plays N short-cut runs per hero × profile × bot
   and prints one table: win rate, average time of death, boss fight length, and how often the hero dies to
   the boss. Only the table comes back, not the logs.

## Steps (District 1 pass)

1. `decent` bot and `--smoke-profile`.
2. Base weapons prefer the boss in range.
3. Batch runner and a first table for District 1 (Mage, Paladin, Butler × p0, p1 × both bots).
4. Tune District 1 in data only (horde growth, enemy health and damage, boss health, summon cap) until the
   table meets the District 1 targets. Each change goes in the data files with its reason in `_doc`.
5. Full checks (full Ember Street run, meadow, tests, validator, muted off-screen screenshots), then
   `docs/NEXT.md` updated, commit and push on a branch.
6. Later, after the Poker demon: the same table for each new district against its row above.

## Size

District 1 pass (steps 1 to 5) in this session, no helper agents. Rough guess: 15–25% of the 5-hour limit,
mostly batch runs (short runs, only the summary table read back). I check the meter after step 3 and stop
and ask if it is running over.

## Progress (3 Dec 2026)

Steps 1 to 3 are done on branch `district1-finish` (pushed as `district1-finish-rebased`):
- `--smoke-bot=novice|decent` (`player.gd` `_bot_move`) and `--smoke-profile=p0|p1` (`hub.gd` `_smoke_profile`;
  p2 = p1 + `--smoke-line=<line>`).
- Base weapons prefer the boss in range: `EnemyManager.nearest(..., prefer_boss)` and `boss_in_range()`, used by
  Rune Bolt, Holy Cleave and Hellfire Pool.
- `py -3 tools/balance_runs.py` prints the table (24 full runs take about 70 s). The log prints
  `smoke boss_start` / `smoke boss_end`.

First District 1 table (before any tuning; death time in seconds, 2 runs each, no wins anywhere):

| Hero | p0 novice | p0 decent | p1 novice | p1 decent |
| --- | --- | --- | --- | --- |
| Mage | 74 | 135 | 167 | 305 |
| Paladin | 70 | 178 | 84 | 219 |
| Demon Butler | 39 | 141 | 30 | 132 |

Steps 4 and 5 are done (3 Dec 2026). Final District 1 table (average death time in seconds, 4 runs each):

| Hero | p0 novice | p0 decent | p1 novice | p1 decent |
| --- | --- | --- | --- | --- |
| Mage | 236 | 298 | 552 | 666, 1/4 wins |
| Paladin | 191 | 560 | 489, 1/4 wins | 440 |
| Demon Butler | 96 | 425 | 127 | 564 |

What changed (reasons in each file's `_doc`): Ember waves slower and the alive cap 160 (`horde_ember.json`);
ghoul, moth, wraith and Bouncer lighter, moths slower (`enemies.json`); Fight pit Bouncer x1.5 health
(`events_ember.json`); Doorman 5000 hp with softer hits and rarer summons/slams (`bosses.json`); hero
invulnerability after a hit 0.55 s (`heroes.json`); Rune Bolt cooldown 0.65 and Hellfire Pool radius 28x14
(`weapons.json`); heal drop chance 1.2% (`pickups.json`). Code: smoke bots close in on the boss
(`player.gd`), the pocket watch beam prefers the boss (`pocket_watch.gd`).

Result against the targets: p0 decent lasts 4+ min for every hero (met on average; about one Mage run in
four dies near 2:00). p1 decent wins only some Mage runs; the others reach the boss and lose to telegraphs
the bot cannot read. Boss fight 1 to 3 min with god mode.

Old note (before step 4): tune District 1 data until p0 decent lasts 4+ min and p1 decent wins some runs with a 2–3 min
boss fight. Candidates: contact damage of ghoul / moth / wraith / Bouncer, `tune_health_growth_per_minute`
(0.16; the meadow has 0.12), the per-wave counts from 2:00 on. The Butler is weakest (slow pool), so check
him separately before changing shared numbers.
