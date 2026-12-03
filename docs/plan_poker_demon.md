# Plan: the Poker demon (and the hero template)

Status: **approved 3 Dec 2026.** Decided by the user: tree shape A (Card Throw is a root in a `deck` family,
plus 4 full suit lines); the tree text in the Skill Tree Designer (tree `poker_demon`) wins over the tables
below; the placeholder name is "Poker Demon"; Mage, Paladin and Butler are reworked the same way: each base
line gets 3 subclasses and a final, plus a hook (Mage Sigil, Paladin Faith, Butler Tab). All of it is in the
designer. Build phases A–E are in the "Build phases" section at the end. Built by Claude Code in one session,
Opus 5.5 at medium strength, no helper agents. Numbers are `tune_` values Claude picks; the user reports
balance problems from playtests.

This file has two jobs:
1. the full plan for the Poker demon, the poster boy and starting hero;
2. **the hero template** (last section): the checklist every later hero (Aeliel, Gun Brodie, Nomad knight,
   MonKee) follows, in the same order and with the same deliverables.

## Changes to things already decided (need your yes)

1. **Starting hero.** `poker_demon` becomes the only entry in `tune_starting_heroes` and the first in
   `order`; the Mage moves to the hero slot machine (as in `plan_city.md` point 7). **Existing saves keep the
   Mage**: a save that already owns the Mage keeps him (a one-time save migration), so nobody loses a hero.
2. **A new tree shape (question 1).** Earlier trees are a base line (weapon + 3 steps, no subclasses, no
   final) plus 2 family lines. My proposal for the Poker demon: the card throw is a **root on its own** and
   **all 4 suits are full lines** (3 steps + 3 subclasses + 1 final each). That is 29 parts and 4 finals, the
   biggest tree in the game. The smaller option keeps the old shape: Spades is the base line (card throw +
   3 steps), Hearts, Diamonds and Clubs are families: 22 parts, 3 finals.
3. **One more hero animation: `cash`** (3 frames, not looping): the flourish when a big hand pays out. It joins
   `idle` (2), `walk` (4), `attack` (3), `hurt` (1) for his body, his 4 suit looks and his finals. It becomes
   part of the template (every later hero gets one "signature" animation for its big moment).
4. **The tree screen scrolls.** 4 lines + 4 subclass rows do not fit in 360 px with today's spacing (row
   50 px). For trees taller than the screen, the view follows the selected node up and down; 3-line trees look
   as they do today.
5. **Hand display in the HUD.** A small row of the last cards thrown (up to 5, 8×10 mini cards) sits above the
   XP bar while he is played; the hand's name flashes (PAIR, FLUSH, FULL HOUSE…) when it pays out.
6. **PixelLab cap for this hero: 120 generations** (see Art). The yes to this plan is the yes to that cap.
   Every body is still judged by the user before it goes in; a redo needs a separate yes.
7. **Template rule:** after this hero, `CLAUDE.md` points to this file's template section, and every new hero
   starts with a `docs/plan_<hero>.md` written from it.

## Identity

| | |
| --- | --- |
| Id | `poker_demon` (display name from data; placeholder "Poker Demon", question 2) |
| Faction | The Houses: a **dealer who walked out of his own House** (Casino Row's House, District 2's boss) |
| Why he fights | He bets on himself every night, against the House that owns his contract |
| Play niche | Cards and poker hands: build a hand, cash it in. Nobody else throws cards or counts hands |
| Look (PixelLab text) | Slim, grinning demon dealer: deep violet skin, small horns through an emerald dealer's visor, white shirt with sleeve garters, black waistcoat with gold trim, loose red bow tie, a fan of cards in one hand, a gold tooth, a thin tail ending in a spade. Must not read like the Butler (crimson, livery) |
| Stats (start, `heroes.json`) | health 90, speed 74, hit radius 6, 2 dash charges, recharge 2.2 s, dash 60 px, tint `#ff4fa8` (a little faster and frailer than the Mage: he is the nimble one) |

## Base weapon: Card Throw (`card_throw`)

- Every `tune_cooldown` (0.55 s) he flicks one card at the nearest enemy (pierce 0, spins in flight). Each
  card is dealt from **his deck**: a suit (♠ ♥ ♦ ♣) and a rank (2–A). Higher ranks hit a little harder
  (rank bonus `tune_rank_damage`).
- The last cards thrown form his **hand**. When the 5th card lands, the hand is scored and **pays out**, then
  a new hand starts:

| Hand | Pay-out (base) |
| --- | --- |
| High card | nothing (the cards already hit) |
| Pair | a fan of 5 cards bursts from the hero |
| Two pair | two fans, one after the other |
| Three of a kind | a ring of 8 cards spins out |
| Straight | a chain of cards ricochets through 5 enemies |
| **Flush** | **the suit's own big effect** (each suit line makes its flush stronger, see lines) |
| **Full house** | "The House pays": a chip explosion around the hero, coins scatter |
| Four of a kind | 4 giant cards slam down around the hero |
| Straight / royal flush | **Jackpot**: screen-wide card storm, a slot jingle |

- **The deck is small on purpose** (`tune_deck_ranks`: 8 ranks per suit at the start) so pairs come often and
  flushes now and then. Investing in a suit line **weights the deck to that suit** (more of its cards are
  dealt), so flushes of your favourite suit come more often. This is the core synergy: the line you level is
  the flush you get.
- Base levels 2–6 (Claude's fill-ins, user can rewrite in the designer): damage and cooldown; +1 card per
  throw (both count toward the hand); hand pay-outs +damage; pierce 1; level 6: the 5-card hand becomes a
  6-card hand scored as its best 5 (more big hands).
- Numbers in `data/weapons.json` (`card_throw`) and `data/mechanics.json` (hand table, deck weights).
  Code: `scripts/run/card_throw.gd` (weapon) + `scripts/run/poker_hand.gd` (deck, hand scoring, pay-outs;
  pure functions with unit tests).

## Lines (proposal; the user fills the designer, what they write wins)

Each suit has its own palette, its own flush, 3 steps, 3 subclasses and a final (option A of question 1).
Names are proposals shown in grey in the designer.

| Suit line | Theme | Palette (not used by any line yet) | Flush | Subclass ideas | Final idea |
| --- | --- | --- | --- | --- | --- |
| ♠ **Spades** | Blades and death: sharp cards, pierce, crits | ink black, bone white, a cold red edge | a black blade rain on the densest crowd | Cardsharp (crits), Executioner (finishes low enemies), Shadow Dealer (a clone that throws) | **Ace of Spades** |
| ♥ **Hearts** | Luck and life: heals, charm, lifesteal | neon rose pink and hot red | hearts heal him and charm enemies for 4 s (they fight for him) | Heartbreaker (charm), Lover's Luck (heals), Suicide King (pays health for damage, with a wink) | **King of Hearts** |
| ♦ **Diamonds** | Money: chips, coins, ricochets, more drops | ice cyan, gem white, a gold glint | a diamond that bursts into ricocheting shards | High Roller (bets coins for damage), Jeweller (shard bounces), Loan Shark (enemies drop more) | **Diamond Tycoon** |
| ♣ **Clubs** | Muscle: big cards, knockback, card soldiers | casino-felt green and chip orange | a giant club card slams and knocks back | Card Soldiers (walking card summons), Bouncer's Friend (knockback), Club Night (area pulses) | **The House** |

Unlocks: Spades and Hearts open after `card_throw` level 2, Diamonds and Clubs after any suit's step 1
(same idea as the old trees: choices widen as you grow). Every line gets the usual `line_looks` recolour.

## Tree work (step 2)

1. **Data:** `upgrades.json` accepts any number of `lines` and a part with no line (the root). `test_upgrades`
   gets a 4-line fixture.
2. **Tree screen:** layout for 4 lines + root, vertical scroll that follows focus, line colours for 4 suits.
   `test_screens` shot of the Poker tree.
3. **Skill Tree Designer:** 4 families render and edit side by side; the import (`tools/design/import_tree.py`)
   handles a root part and 4 lines. `docs/skill_tree_designer.md` updated.
4. **Skeleton** in the designer: tree `poker_demon`, families spades / hearts / diamonds / clubs (+ base),
   every part with its id, type, `from`, 6 levels and my grey proposal text from the table above.
5. **Stop.** The user fills the designer. Then import and build.

## Build (step 3, after the import)

Order, each with its own commit: base weapon and hand system → HUD hand row → Spades → Hearts → Diamonds →
Clubs (steps, subclasses, final each) → starting hero switch + save migration → art (as each body is approved)
→ effects and sounds per line → balance check.

## Art list

**Bodies (PixelLab, text only, Pro Flash, one image, one try, user judges each):** 32×32 still placed on the
48×44 frame, feet (24, 39), then `animate_image` per animation, as in the hero pass of `plan_entity_art.md`.

| Body | Still | Animations (`animate_image`, 1 call each) |
| --- | --- | --- |
| `poker_demon` | 1 | idle, walk, attack, cash (4) |
| `poker_demon_spades` / `_hearts` / `_diamonds` / `_clubs` | 4 | 4 each (16) |
| 4 finals (`poker_demon_ace`, `_king`, `_tycoon`, `_house`, ids follow the designer) | 4 | 4 each (16) |
| Summons from subclasses (e.g. card soldier, shadow dealer), only if the filled tree has them | ≈2–3 | walk, attack, death (≈6–9) |

Rough total: 11 stills (≈55 generations) + ≈45 animations ≈ **100 generations**, cap 120. Hurt = white flash of
idle 0, ground shadow local, frames picked by a script in `docs/previews/pixellab/poker/work/`. Balance
reported after each try.

**Effects (code generators + pixelfx, not PixelLab):** cards per suit (`fx_card_<suit>`, 10×12, 4-frame spin
loop), mini HUD cards (`hud_card_mini_<suit>` + rank digits), card trail, cast flick at the hand, card hit
spark per suit (`fx_hit_<suit>`, pixelfx recoloured), pair fan, three-of-a-kind ring, straight chain link,
4 flush effects (one per suit), full house chip explosion (`fx_chip_burst`), four-of-a-kind slam, jackpot card
storm, hand name banner (`hud_hand_banner`), suit icons (`icon_suit_<suit>`, `icon_line_<suit>_1-3`,
`icon_sub_*`, `icon_family_*`), and per subclass / final what its mechanic needs. Each line's main effect gets
its **level 3 and level 6 look** in `data/fx_levels.json`. Preview sheets with `tools/art/fx_sheet.py`.

**Sounds (`tools/art/sfx.py`):** `poker_card_throw`, `poker_card_hit`, `poker_shuffle` (new hand),
`poker_hand_pair`, `poker_hand_flush`, `poker_full_house` (chips), `poker_jackpot`, one cue per suit's flush,
plus what the finals need.

## Balance targets (District 1, `docs/plan_balance.md`)

As the starting hero he must be the friendliest first run. `py -3 tools/balance_runs.py` with him:

| Profile × bot | Target |
| --- | --- |
| p0 novice | lasts 3:30+ on average (better than the Butler's 96 s, near the Mage's 236 s) |
| p0 decent | lasts 4+ min, no run under 2:30 |
| p1 decent | wins at least 1 in 4; boss fight 2–3 min |
| Hand pay-outs | 30–45% of his total damage at p1 (the hand matters, the throws still count) |

Tuned in data only, reasons in each file's `_doc`.

## Tests and checks

- `godot --headless --audio-driver Dummy --path . -s tools/validate.gd` (0 errors)
- `test_upgrades` (+ new hand-scoring cases: every hand type, 6-card best-of-5, deck weights), `test_screens`
  (tree, heroes screen with him first, HUD hand row), `test_dev`
- smoke runs: `--smoke --smoke-hero=poker_demon` for the base and each `--smoke-line=<suit>`, plus `--smoke-god`
  to reach the boss; `balance_runs.py` table in this file
- every new animation looked at in motion before its commit (preview video), art committed right after it
  passes (because `keep_changed.py` resets uncommitted `art/`)

## Size

Large, the biggest hero so far. Rough guess, split into phases that each end saved:

| Phase | Work | Share of a 5-hour limit (rough) |
| --- | --- | --- |
| A | 4-line support + skeleton, then stop for the user | 10–15% |
| B | weapon, hand system, HUD, 4 lines with subclasses and finals | 50–70% (one phase per 2 suits) |
| C | PixelLab bodies (user judges), effects, sounds | 25–35% |
| D | starting hero switch, balance check, full tests | 10–15% |

I read the meter after each phase and stop if a phase does not fit what is left.

---

## The hero template (every hero from now on)

A new hero's plan (`docs/plan_<hero>.md`) has these sections, in this order, and the hero is done only when
every box is ticked.

1. **Changes to earlier decisions** at the top, numbered, each needing the user's yes.
2. **Identity:** id, faction and why they fight (`docs/world.md`), play niche no other hero has, PixelLab look
   text (and what it must not look like), starting stats and dash.
3. **Base weapon:** what it does, its hook (the one thing that makes it this hero), levels 2–6, data files,
   code files, pure logic split out so it can be unit tested.
4. **Lines:** per line its theme, **own palette** (checked against every palette in use), its signature
   effect, subclass and final ideas, unlock rules.
5. **Tree:** skeleton in the Skill Tree Designer → **stop for the user** → import with
   `tools/design/import_tree.py` → build in this order: weapon, lines one by one, finals.
6. **Art list with frames:** every body (base, line looks, finals, summons) with its canvas, anchor and
   animations (`idle` 2, `walk` 4, `attack` 3, `hurt` 1, plus one signature animation); PixelLab by text only,
   one try, the user judges each; a generation cap in the plan.
7. **Effects per line** (`docs/plan_attack_fx.md` rules): cast · travel · impact · special, pixelfx for
   impacts, line palette, a level 3 and a level 6 look for the main effect, hit sparks in `hit_sparks.json`.
8. **Sounds:** one per attack, hit, special and final, made with `tools/art/sfx.py`.
9. **Balance targets:** the current district's targets from `docs/plan_balance.md`, measured with
   `tools/balance_runs.py`, tuned in data with reasons in `_doc`.
10. **Tests:** validator, `test_upgrades` (new mechanics covered), `test_screens`, `test_dev`, smoke runs per
    line with `--smoke-hero`, every animation watched in motion before commit.
11. **Docs:** `CLAUDE.md` sprite table, `docs/NEXT.md` status, `art/index.json` keys, `CREDITS.md` if pixelfx
    is used.
12. **Size:** phases with a rough share of the 5-hour limit each, and where the user must step in.

---

## Build phases (approved 3 Dec 2026; one fresh session per phase, in order)

| Phase | Work | Rough share of a 5-hour limit |
| --- | --- | --- |
| A | Trees with 4 lines plus a root part (data, tree screen with scrolling, `import_tree.py`); import all 4 trees from the designer (game behaviour of old parts unchanged; new parts only as data) | 10–15% |
| B | Poker Demon: `card_throw`, the poker hand (`poker_hand.gd`, unit tested), the HUD hand row, the 4 suits and their 29 parts (2 sessions) | 60–90% |
| C | Poker Demon art (PixelLab bodies, cap 120 generations, the user judges each one), effects per suit at level 3 and 6, sounds | 30–40% |
| D | He becomes the starting hero (the Mage goes to the hero slot; existing saves keep the Mage), balance check with `balance_runs.py`, all tests | 10–15% |
| E | Mage, then Paladin, then Butler: hook + 3 new subclasses + final, the final's PixelLab body (about 15 generations), effects; one session per hero | 25–35% each |
