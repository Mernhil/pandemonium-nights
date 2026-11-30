# Plan: dash, the demon city, the Poker demon

Agreed 1 Dec 2026: the setting becomes a demon night city split into districts (no open world); every
hero gets a dash first; the Poker demon is the next hero. Built by Claude in this chat, no helper agents.
Numbers are `tune_` values I choose (balancing comes last). Art from the generators in `tools/art/`, with previews.

## Changes to things already decided (need your yes)

1. **Order:** was Level 2 → polish → balance. Now **dash → District 1 → Poker demon → polish → balance**.
2. **Sunken crypt dropped.** Level 2 is replaced by the first city district.
3. **The meadow is vaulted.** When District 1 is in, the generated meadow, its enemies (peasants, crows,
   wisps, scarecrows) and the Scarecrow Lord stop being played, but their code, data and art stay in the
   project (the dev version can still start a meadow run), so they can come back later.
4. **Hordes:** fewer, tougher enemies, and every boss attack gets a clear wind-up you can dash through.
5. **Heroes stay as they are.** Mage and Paladin get at most a small colour tweak so they read under neon light
   (previews first; nothing changes without your yes on the preview).
6. **The hub's slot machine stays** and gets a neon casino look in phase 2.
7. **The Poker demon becomes the starting hero** (the poster child) once he is built; the Mage moves to the
   hero slot machine like the Paladin and the Butler. Until phase 3 the Mage stays the starting hero.
8. **Trees can have 4 lines.** The Poker demon gets one line per suit. The tree screen, the Skill Tree
   Designer and the tree data learn to handle 4 lines; Mage, Paladin and Butler keep 3 for now (they may
   grow later).
9. **New game name: Pandemonium Nights** (picked 1 Dec 2026), applied in phase 2; the window title, save folder and Start Menu shortcut follow it. The
   save folder moves, so I copy the old saves across.

## Phases (each ends tested and committed)

| Phase | Work |
| --- | --- |
| 1 | **Dash + stamina.** Dash key (Space / pad shoulder): a short burst in the move direction, about 0.15 s untouchable, walls stop it. Charges per hero in `heroes.json`: Mage 2 (fast recovery), Butler 2, Paladin 1 (slow recovery, longer dash). Stamina pips under the health bar. Dash trail art per hero. Autopilot learns to dash so the smoke tests cover it. Settings: rebind not included. |
| 2a | **District 1 proposal (you approve before I build).** A short doc: district name and look, 3 enemies + 1 elite, a boss whose attacks are built around dashing, the landmarks that replace farm / graveyard / forest / ruins, and how the map events (nest, elite arena, altar, shrine, field slots) look in the city. |
| 2b | **District 1 build.** Night lighting (dark tint + neon / street-lamp / burning-car lights, with a light budget for performance). Tiles: asphalt, sidewalk, alley, puddles, curbs with round corners. Props: abandoned cars, neon signs, lamps, graffiti walls, dumpsters, barriers. Map generator from zones to city blocks (street grid, buildings as blockers, plazas). New enemies, elite and boss with their art and sounds; events reskinned; neon hub. Meadow vaulted. |
| 3 | **Poker demon.** 4-line support in the tree screen, designer and data. First the tree skeleton in the Skill Tree Designer (permanent rule) for you to fill; then base weapon (card throws that build a poker hand: pair, flush, full house… set off bigger effects), lines, subclasses, finals and all art, the same way as the Paladin and the Butler. He becomes the starting hero. |

Then: polish (collision feel, performance, details), balance pass with everything in (including the Valet's
blink, Rewind and the Paladin's block, which the dash makes weaker).

## Size

Phase 1 medium. Phase 2 large: bigger than the Butler phase, since the whole world, enemies, boss and lighting
are new. Phase 3 large, about the size of the Butler phase.
