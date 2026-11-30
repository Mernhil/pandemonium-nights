# Plan: dash, the demon city, the Poker demon

Agreed 1 Dec 2026: the setting becomes a demon night city split into districts (no open world); every
hero gets a dash first; the Poker demon is the next hero. Built by Claude in this chat, no helper agents.
Numbers are `tune_` values I choose (balancing comes last). Art from the generators in `tools/art/`, with previews.

## Changes to things already decided (need your yes)

1. **Order:** was Level 2 → polish → balance. Now **dash → District 1 → Poker demon → polish → balance**.
2. **Sunken crypt dropped.** Level 2 is replaced by the first city district.
3. **The meadow is retired.** The generated meadow, its enemies (peasants, crows, wisps, scarecrows) and
   the Scarecrow Lord leave the game when District 1 is in. They stay in git history; nothing is lost.
4. **Hordes:** fewer, tougher enemies, and every boss attack gets a clear wind-up you can dash through.
5. **Heroes stay as they are.** Mage and Paladin get at most a small colour tweak so they read under neon light
   (previews first; nothing changes without your yes on the preview).
6. **The hub's slot machine stays** and gets a neon casino look in phase 2.

## Phases (each ends tested and committed)

| Phase | Work |
| --- | --- |
| 1 | **Dash + stamina.** Dash key (Space / pad shoulder): a short burst in the move direction, about 0.15 s untouchable, walls stop it. Charges per hero in `heroes.json`: Mage 2 (fast recovery), Butler 2, Paladin 1 (slow recovery, longer dash). Stamina pips under the health bar. Dash trail art per hero. Autopilot learns to dash so the smoke tests cover it. Settings: rebind not included. |
| 2a | **District 1 proposal (you approve before I build).** A short doc: district name and look, 3 enemies + 1 elite, a boss whose attacks are built around dashing, the landmarks that replace farm / graveyard / forest / ruins, and how the map events (nest, elite arena, altar, shrine, field slots) look in the city. |
| 2b | **District 1 build.** Night lighting (dark tint + neon / street-lamp / burning-car lights, with a light budget for performance). Tiles: asphalt, sidewalk, alley, puddles, curbs with round corners. Props: abandoned cars, neon signs, lamps, graffiti walls, dumpsters, barriers. Map generator from zones to city blocks (street grid, buildings as blockers, plazas). New enemies, elite and boss with their art and sounds; events reskinned; neon hub. Meadow retired. |
| 3 | **Poker demon.** First the tree skeleton in the Skill Tree Designer (permanent rule) for you to fill; then base weapon (card throws that build a poker hand: pair, flush, full house… set off bigger effects), lines, subclasses, finals and all art, the same way as the Paladin and the Butler. |

Then: polish (collision feel, performance, details), balance pass with everything in (including the Valet's
blink, Rewind and the Paladin's block, which the dash makes weaker).

## Size

Phase 1 medium. Phase 2 large: bigger than the Butler phase, since the whole world, enemies, boss and lighting
are new. Phase 3 large, about the size of the Butler phase.
