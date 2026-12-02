# Plan: attack effects pass (answers in, 2 Dec 2026)

Goal: every attack has its own effects (cast, projectile or area, impact), none is shared with another
hero or line, and the old ones get a retouch. This is about the **effects** (bolts, explosions, pools,
slashes, beams, rings), not the character poses.

## Changes to things already decided

1. **pixelfx is used much more:** it becomes the main source for impact and explosion effects,
   recoloured per hero and line. This stays inside the rule "pixelfx for effects only". Our own
   generators stay for the effects that are shapes of our own (beams as segments, ground pools,
   telegraphs) and are retouched with pixelfx's method: separate colour and glow, wind-up, hit with a
   freeze, fade.
2. **Effects grow with the tree:** a part's level 3 and level 6 change its look (brighter, bigger,
   extra sparks), not only its numbers.

## What is shared today (from the code)

| Effect | Used by | Problem |
| --- | --- | --- |
| `fx_fire_explosion` | Mage fireball, Phoenix, Scorch, Butler pool bursts and infernos, sommelier bottles, banquet table, Rewind burst, hourglass shatter (11 uses) | Fire for the Mage and the Butler looks the same |
| `fx_mark_burst` | Mage Arcane marks, Paladin shields, Guardian death | Arcane and holy share one burst |
| `fx_shockwave` | Paladin hammer slam and Holy Hammers | Same ring for two different attacks |
| `fx_burn` | Imp hits, plates, Time stop release | Generic for three attacks |
| `fx_time_burst` | Stored damage release and hourglass shatter | Same |
| No impact effect at all | Many hits (`combat.hit` without impact art): Paladin cleave hits, Butler beam ticks, imps, footman, plates, minions | Hits feel weightless |

## New effects per hero and line

Each needs its own colours (palette per family): Mage Arcane violet and blue, Mage Fire orange and
yellow, Necromancy green, Paladin gold and white (Crusader molten gold, Bastion silver blue), Butler
Hellfire crimson and black fire, Service wine and gold, Timekeeping teal and brass.

| Hero / line | Effects to make (cast · travel · impact · special) |
| --- | --- |
| **Mage, Arcane** | rune flick cast · bolt trail · rune impact (violet) · mark burst (own) · rune circle retouch · shard spray |
| **Mage, Fire** | cast flare · fireball trail · **own fire explosion** (orange) · scorch ground retouch · phoenix dive trail · meteor impact retouch |
| **Mage, Necromancy** | beam retouch (green) · beam hit sparks · circle open/pop retouch · eat effect · flask shatters (one per colour) · ghost portal retouch |
| **Mage finals** | Living Sun heat flares and supernova retouch · Lich King soul pull |
| **Paladin, Radiance** | cleave arcs retouch (tiers t2 and t3 visibly bigger) · **cleave hit sparks** · light band · dawn wave retouch · spin cleave |
| **Paladin, Crusader** | **own slam shockwave** · ground cracks · holy hammer fall trail and impact · banner plant flash · charge trail · Dawnbreaker craters (coming from the Dawnbreaker session) |
| **Paladin, Bastion** | shield orbit glint · **shield block flash** · shield throw trail and hit · guardian bash · aegis aura retouch · judgment pillar retouch |
| **Butler, Hellfire** | pool open burst · **own hellfire explosion** (crimson and black, not the Mage's orange) · spread jump · smoke retouch · inferno merge flare |
| **Butler, Service** | imp hit sparks · plate trail and **plate shatter** · banquet ring retouch · **bottle shatter and wine fire** · footman slam · valet blink retouch · dinner bell ring |
| **Butler, Timekeeping** | watch beam retouch · tick hits (clock hands) · time stop wave retouch · **stored damage release** (own) · chime ring · rewind spiral · **hourglass shatter** (own) |
| **Enemies and bosses** | enemy hit flash per type · death puffs per enemy family · Doorman attacks already new (rope, rings, cars) |

## Phases (each ends with preview sheets for the user, then tests and a commit)

| Phase | Work |
| --- | --- |
| 1 | **Shared ones split, plus hit sparks.** Own explosions for Mage Fire and Butler Hellfire, own bursts for Arcane and holy, own slam and hammer shockwaves, impact effects for every hit that has none. Biggest change in feel. |
| 2 | **Mage** effects per line (Arcane, Fire, Necromancy, finals): new plus retouch. |
| 3 | **Paladin** effects per line (Radiance, Crusader, Bastion). |
| 4 | **Butler** effects per line (Hellfire, Service, Timekeeping). |
| 5 | **Level growth:** level 3 and 6 looks for the main effect of each line; enemy hit flashes and deaths. |

## Size and order

- **Large:** about 80 to 100 effects, made or retouched. Each phase is about the size of one tree's art job.
- **Rough guess:** 10 to 15% of a 5-hour limit per phase, so 50 to 70% in all, split by phase.
- **Order:** start after the Dawnbreaker session and District 1's art phase are done. The art build
  rewrites `art/`, so no two art jobs can run at once. Before the Poker demon, so his effects follow
  the new rules from the start.
- **Model:** Opus 5.5 at medium strength, one session per phase, no helper agents.

## Decided (2 Dec 2026)

The user said OK to:
- the effect list;
- pixelfx as the main source for impacts and explosions, with our generators for the rest;
- the phase order (shared effects and hit sparks, Mage, Paladin, Butler, level looks).

Each phase starts in its own session after the user's yes to its size, and only when no other art job
is running (District 1's art phase first).
