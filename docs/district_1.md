# District 1 proposal: Ember Street

Phase 2a of `docs/plan_city.md`. Your yes (or changes) comes before I build anything.
Numbers are starting `tune_` values; balancing comes last.

## Look

The downtown nightlife strip on a rainy night. Asphalt streets in a grid, sidewalks with curbs,
crossings, puddles that catch the neon. Closed clubs and bars with pink and dark-red neon signs, broken
street lamps, abandoned cars (some burning), graffiti walls, dumpsters, police barriers, a burnt-out bus.
Night lighting: the whole map is tinted dark blue-violet, and light comes only from neon signs (pink/red),
street lamps (warm), fires (flickering orange) and a small glow around the hero. Spell effects and the
dash trail glow.

## Map (replaces the meadow's zones)

Street grid with city blocks; buildings are solid, so streets and alleys are the paths.

| Meadow zone | Ember Street landmark |
| --- | --- |
| Farm | **Parking lot**: rows of wrecked cars (cover and blockers), open lanes between them |
| Graveyard | **Club row**: club fronts, velvet-rope queues, the brightest neon, light pools |
| Forest | **Back alleys**: narrow, dumpsters, fire barrels, graffiti; easy to get cornered, dash out |
| Ruins | **Burnt plaza**: a broken fountain, a burnt-out bus, scorched ground |

## Enemies (fewer than the meadow, tougher)

| Role (meadow) | Ember Street | What it does |
| --- | --- | --- |
| Swarm chaser (peasant) | **Gutter Ghoul** | Hunched grey demons in torn suits, come in crowds. |
| Fast flyer (crow) | **Neon Moth** | Moths with glowing pink wings, fly in flocks, dart in fast. |
| Floater (wisp) | **Smog Wraith** | Slow; leaves smog patches that slow you; dash through them. |
| Elite (scarecrow) | **Bouncer** | Big horned demon. Plants its feet (wind-up), then charges in a straight line: dash sideways. |

Hordes: about a third fewer enemies than the meadow at the same minute, each with more health.

## Boss: the Doorman of Hell (at 10:00)

A giant horned doorman with a velvet rope and a club door on his back. Every attack shows its area
before it hits, and each one is meant to be beaten by dashing.

1. **Rope lash**: a long line in front of him (shown first), then the rope snaps along it. Dash out sideways.
2. **Door slam**: shockwave rings spread from him with a gap in each ring. Dash through the gap.
3. **Car toss**: he throws wrecked cars along marked lanes. Step out of the lane or dash across.
4. **Guest list** (summon): Bouncers and Ghouls pour from club doors.
5. **Phase 2 (half health)**: the neon sign above the club breaks; laser lines from the sign sweep the
   arena. Attacks come faster.

## Map events in the city

| Event | Meadow | Ember Street |
| --- | --- | --- |
| Nest | burrow spawning enemies | **Sewer grate**: Ghouls climb out until you break it |
| Elite arena | ring of stones | **Fight pit** in the parking lot, fenced in |
| Cursed altar | altar | **Cursed ATM**: risk for reward, same rules |
| Shrine | shrine | **Neon chapel**: same blessing |
| Field slot | slot machine | stays a slot machine, with a neon frame |

## What else changes in phase 2

- The hub's slot machine gets the neon casino look.
- The game is renamed **Pandemonium Nights** (window title, save folder with your saves copied, shortcut).
- The meadow is vaulted: the dev version can still start a meadow run.
