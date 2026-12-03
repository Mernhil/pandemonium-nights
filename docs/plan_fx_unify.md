# Plan: one method for every effect (draft, 3 Dec 2026)

**Problem (the user, 3 Dec 2026):** the effects look good or bad for no reason. The sheet
`docs/previews/fx_all_by_source.png` shows why:

1. **Two makers.** 56 effects come from pixelfx (particles, glow, many frames) and look good. 81 are flat
   shapes drawn by our Python scripts (rings, ellipses, bars, no light) and look bad. These are the
   **red-bordered** ones in the sheet, and the user confirmed they are the problem.
2. **One pixelfx template recoloured for many attacks.** The "spark dome" is the same in
   `arcane_impact`, `flask_shatter_*`, `holy_flash`, `plate_shatter`, `shield_block`, `wine_explosion`
   and others, so different attacks look alike.
3. **Mixed pixel size.** Ours are small (12–48 px) and get enlarged in game; pixelfx ones are large
   (60–400 px) and get shrunk. On screen the pixels end up different sizes.

## Changes to things already decided

- `docs/plan_attack_fx.md` said "our generators stay for the effects that are shapes of our own (beams,
  ground pools, telegraphs)". **Changed:** every effect, ours included, is now made with one method
  (below). pixelfx stays the source for impacts and explosions, and stays effects only.
- `FxPool.fit` sizes blasts to their hit area by scaling (up to 1.25×). **Changed:** each effect is
  drawn at the size it shows in the game, so it is never scaled. Where one effect is needed at several
  sizes, it is rendered once per size.

## The method (one rule for all)

- **Same build for every effect:** a palette ramp from dark to white, particles and shapes in colour,
  plus a separate additive glow layer (pixelfx's own method), with wind-up, hit, a short hold and a fade.
  Where pixelfx has a fitting effect, it is exported with `tools/art/pixelfx_import.py`. Otherwise, a
  new shared renderer in `tools/art/fx_render.py` builds it the same way.
- **One pixel size:** every effect is drawn at its real game size, taken from the code (the hit
  radius, beam length, projectile size), and never scaled.
- **Own shape per attack:** no template is recoloured for a different attack. The spark-dome copies get
  their own shapes (a shard burst for arcane, a glass splash for flasks, a cross flare for holy, porcelain
  shards for plates, a shield ripple for blocks, a wine splash).
- **Level looks stay:** level 3 and 6 looks, as in `plan_attack_fx.md`.

## The 81 red-bordered effects, by group

| Group | Effects |
| --- | --- |
| Projectiles | `rune_bolt`, `_t2`, `_t3`, `rune_shard`, `fireball`, `comet`, `meteor_fall`, `flask_green/purple/red/yellow`, `plate`, `wine_bottle`, `holy_hammer`, `phoenix` |
| Beams and pillars | `necro_beam`, `watch_beam`, `neon_laser`, `light_pillar`, `rope_lash` |
| Ground zones and rings | `hellfire_pool`, `_t2`, `_t3`, `poison_zone_*` (4), `smog_patch`, `scorch`, `boss_fire_patch`, `sunrise_crater`, `hourglass_zone`, `necro_circle`, `_open`, `_pop`, `rune_circle`, `aegis_aura`, `light_ring`, `chime_ring`, `ring_piece`, `time_stop` |
| Bursts and impacts | `fire_explosion`, `mark_burst`, `rune_impact`, `meteor_impact`, `necro_beam_hit`, `necro_eat`, `watch_hit`, `time_burst`, `supernova`, `shockwave`, `crack`, `crack_erupt`, `crater_flare`, `solar_flare`, `holy_fire`, `burn`, `blink`, `rewind`, `spin_cleave`, `boss_sweep`, `nest_awaken` |
| Objects and icons | `bell`, `hourglass`, `halo`, `ghost`, `ghost_portal`, `living_sun`, `orbit_shield`, `rune_mark`, `elite_*` (5), `dash_dust`, `smoke` |
| Telegraphs | `telegraph_circle`, `_big`, `telegraph_line`, `telegraph_sweep`: readability first; they get a glow and a pulse, but stay clear shapes |

Plus the spark-dome copies from pixelfx (problem 2).

## Phases (each ends with a before/after sheet sent to the user, the full checks and a commit)

| Phase | Work |
| --- | --- |
| 1 | `fx_render.py` (shared renderer) and a size table read from the code; remove scaling in `FxPool.fit`. Redo the projectiles and beams. |
| 2 | Ground zones and rings. |
| 3 | Bursts and impacts, plus splitting the spark-dome copies. |
| 4 | Objects, icons and telegraphs; a final sheet of all effects, which must look like one set. |

## Size and order

- Large: about 90 effects. Rough guess 10–15% of a 5-hour limit per phase, so 40–60% in all.
- One session runs the 4 phases one after another, Opus at medium, no helper agents.
- It starts when the `fx-uncut` session has finished, because only one art job may run at a time.
