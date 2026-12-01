# Pandemonium Nights (starter repo)

Godot 4.7 project with the art, data and design ready for Claude Code.

## Start

1. Install [Godot 4.7](https://godotengine.org/download) (standard build, not .NET) and Python 3 with Pillow (`pip install pillow`).
2. Unzip, then in this folder: `git init && git add -A && git commit -m "Starter repo"`.
3. Open the folder in Godot once (Project Manager → Import → `project.godot`) and press F5: the asset preview shows the three heroes and the Fire Mage. Keys 1/2/3 toggle its accessories, A/W switch attack and walk.
4. Open the folder with Claude Code. It reads `CLAUDE.md` automatically; ask it to start the vertical slice described there.

## Layout

| Folder | What |
| --- | --- |
| `docs/design.md` | The game design (exported from the design doc) |
| `art/` | Generated sprites, Godot SpriteFrames (`.tres`), sounds. Do not edit by hand |
| `art/index.json` | Every animation set and its animations |
| `tools/art/` | The Python generators; `build_art.py` rebuilds `art/` |
| `tools/validate.gd` | Headless check that every asset loads and the pixel settings are right |
| `data/` | Progression rules, boons, the Mage tree, stat conversion |
| `scenes/`, `scripts/` | Godot scenes and scripts (currently the asset preview) |

## Smoke test

Headless run with an autopilot hero (circles, picks the first boon, its own save file), prints a line per minute:

```
godot --headless --path . --fixed-fps 60 -- --smoke                 # full 10-minute run, the hero can die
godot --headless --path . --fixed-fps 60 -- --smoke --smoke-god     # hero takes no damage (horde/performance check)
godot --headless --path . --fixed-fps 60 -- --smoke --smoke-short   # 2-minute run
```

## Play and test

Double-click `Play.bat` (finds the winget Godot 4.7). Test keys during a run: **F1** boss now, **F2** boon slot, **F3** god mode, **F4** +1 minute, **F5** back to the hub.

## Designing skill trees

Every skill tree starts in the Skill Tree Designer: see `docs/skill_tree_designer.md`.

## Dev version

Double-click `Play Dev.bat`: its own save (`user://save_dev.json`) with everything unlocked, and **Dev loadout** in the hub to pick the line, the weapon part, its level and each subclass's level. `Play.bat` keeps the real save for balance tests.

## Tests

```
godot --headless --path . res://tools/tests/test_upgrades.tscn -- --test
godot --headless --path . res://tools/tests/test_screens.tscn -- --test
godot --headless --path . res://tools/tests/test_dev.tscn -- --dev
```
