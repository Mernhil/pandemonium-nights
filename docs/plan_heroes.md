# Plan: Paladin and Demon Butler

Source of truth for the trees: the Skill Tree Designer (trees `paladin`, `butler`), read 30 Nov 2026.
Built by Claude in this chat, no helper agents. Numbers are `tune_` values I choose (balancing comes last).

## Changes to things already decided (need your yes)

1. **Unlocking heroes:** as in the design, the Paladin and the Butler are won on the **hero slot machine**
   in the hub (1 boss coin per spin, 25% win, 4 fragments to pick one). The dev version has both unlocked.
2. **Hero choice:** the hub's **Heroes** option opens a screen to pick the hero for the next run; rank,
   skill points and tree are per hero (coins, materials and Upgrades are shared).
3. **Art by me:** every new sprite comes from the generators in `tools/art/`; I show you previews.

## Phases (each ends tested and committed)

| Phase | Work |
| --- | --- |
| 1 | **Playable heroes.** Heroes screen; hero slot machine (spin, win, lose, fragments); Paladin's Holy Cleave (16-direction arcs with the attack, attack_up and attack_down poses); Butler's Hellfire Pool (burning puddles); each hero's tree in the Weapon tree screen, with placeholders until phase 2/3. |
| 2 | **Paladin tree**: Radiance I–III (light bands, Dawn Wave, spin cleave); Crusader (hammer slams, cracks, double shockwave; War Banner, Holy Hammers, Charge; Avenging Angel, since 2 Dec 2026 Dawnbreaker); Bastion (orbiting shields, blocks, throws; Guardian, Aegis, Judgment; Saint). Art: Crusader and Bastion colour schemes, 6 accessory layers, 2 final heroes, slam / shockwave / crack / banner / hammer / charge trail / shield / guardian / aura / pillar effects, icons. |
| 3 | **Butler tree**: Hellfire I–III (spreading pools, smoke, infernos); Service (imps, plates, Banquet; Footman, Sommelier, Valet; Lord of the Manor); Timekeeping (watch beam, time stop, stored damage; Chime, Rewind, Hourglass; Master of the House). Art: Service and Timekeeping colour schemes, 6 accessory layers, 2 final heroes, imp / plate / table / footman / bottle / blink / watch beam / clock / bell / hourglass effects, icons. |

Then (already agreed order): level 2 (Sunken crypt), polish, balance pass.

## Size

Large: each of phases 2 and 3 is about the size of the whole Mage tree (Arcane + Fire + Necromancy + finals) plus its art; phase 1 is medium.
