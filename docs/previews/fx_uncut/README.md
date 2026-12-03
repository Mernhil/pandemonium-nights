# Code-drawn effects: not cut, not enlarged (3 Dec 2026)

Sheets: each effect BEFORE and AFTER, every frame at 3x, red line = the frame edge.
Clips: in-game smoke runs (`--smoke --smoke-god --smoke-hero=<hero> --smoke-line=<line>`), 30 fps.

| Effect | Was | Now |
|---|---|---|
| fx_time_stop | cut at the edge, shown 2.3x | 216x104 drawn at 2x, pocket_watch scales r / 96 |
| fx_chime_ring | shown 1.6x (5x on the screen-wide chime) | 128x64 drawn at 2x, scale min(r, 160) / 64 |
| fx_light_ring | rim cut left/right, shown 2.2x | 136x68 drawn at 2x, holy_cleave scales reach / 56 |
| fx_crater_flare | sun cut at the top, ring at the sides, shown up to 2x | 128x128 drawn at 2x, offset (0, -32), scale clamp(r / 44, 0.35, 1) |
| fx_telegraph_circle (doorman slam) | shown 2.2x | new fx_telegraph_circle_big, radius 48, shown 1:1 |
| fx_time_burst | last rings cut | 40x40 |
| fx_hourglass_zone, fx_aegis_aura | rim flattened at the sides | 64x32, 80x40 |
| fx_holy_fire | patch cut at the bottom | 28x20 |
| fx_light_pillar | base ring cut | 40x80, ground (20, 72), same offset; the beam leaves the top on purpose |
| fx_smoke, fx_smog_patch, fx_dash_dust | end puffs cut | 60x28, 44x20, 32x20 |
| fx_fireball, fx_phoenix | trail tip / raised wing cut | 26x16, 48x28 (centre unchanged) |
| fx_necro_circle_pop, fx_necro_eat | rising light cut at the top | 64x80, 32x64 (same offsets) |
| fx_boss_sweep, fx_telegraph_sweep | low edge cut | 128x88, same offset |
| fx_shockwave | last ring cut (not used in game) | 112x56 |

Every pad keeps the old centre, so script offsets stay the same unless listed.
