"""Import a tree from the Skill Tree Designer into data/upgrades.json.

Usage (after saving the designer's parts with the ArtifactData tool, out_dir=<dump>):
    py -3 tools/design/import_tree.py <dump>/trees/mage/parts mage

Copies each part's text (level 1 = the user's level 1, else the summary, else the proposal; levels 2+ =
the user's text, else Claude's fill-in text below) into the part's "summary" and "levels", and attaches the
stats Claude chose for each level (STATS below; "x" in the user's text means Claude picks the number).
Mechanics are named by "feature" and implemented in code; numbers for them live in data/mechanics.json.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]

# (part, level) -> stats added at that level. Percent stats are summed (damage 20 = +20%).
# A level with only a mechanic has {} here; the code checks the level reached.
STATS = {
    "rune_bolt": {2: {"damage": 20, "speed": 15}, 3: {"count": 1}, 4: {"cooldown": -12}, 5: {"pierce": 1}, 6: {}},
    "arcane_1": {2: {"damage": 15, "mark_damage": 25}, 3: {}, 4: {"cooldown": -10, "speed": 15}, 5: {"count": 1}, 6: {}},
    "arcane_2": {2: {"shard_damage": 30}, 3: {"shards": 2}, 4: {"cooldown": -10, "speed": 15}, 5: {"shard_pierce": 1}, 6: {}},
    "arcane_3": {2: {"damage": 15, "mark_area": 25}, 3: {}, 4: {"count": 1, "cooldown": -10}, 5: {"mark_damage": 30}, 6: {}},
    "fire_1": {2: {"size": 20, "damage": 15}, 3: {}, 4: {"cooldown": -12}, 5: {"count": 1}, 6: {}},
    "fire_2": {2: {"size": 15, "damage": 15}, 3: {}, 4: {"cooldown": -10, "speed": 15}, 5: {"count": 1}, 6: {}},
    "fire_3": {2: {"small_damage": 30}, 3: {}, 4: {"size": 15, "cooldown": -10}, 5: {"small_count": 2}, 6: {}},
    "fire_companion": {2: {"damage": 20, "attack_speed": 15}, 3: {}, 4: {"speed": 20, "size": 20}, 5: {"dives": 1}, 6: {}},
    "fire_zone": {2: {"damage": 20, "duration": 20}, 3: {}, 4: {"size": 25}, 5: {"duration": 25}, 6: {}},
    "fire_barrage": {2: {"damage": 20, "size": 15}, 3: {"count": 1}, 4: {"cooldown": -15}, 5: {"size": 20}, 6: {}},
    "necro_1": {2: {"damage": 20}, 3: {}, 4: {"damage": 15, "tick_rate": 15}, 5: {"rays": 2},
                6: {"minions_per_kill": 1, "minion_damage": 20, "minion_attack_speed": 15, "minion_health": 20, "minion_defense": 1}},
    "necro_2": {2: {"minion_damage": 15, "circle_cooldown": -10}, 3: {"rays": 2}, 4: {"minion_health": 20}, 5: {"damage": 15}, 6: {}},
    "necro_3": {2: {"circle_area": 20}, 3: {}, 4: {"minion_damage": 15}, 5: {"circle_cooldown": -15}, 6: {}},
    "necro_doctor": {2: {"damage": 25, "attack_speed": 15}, 3: {}, 4: {"health": 30, "defense": 2}, 5: {}, 6: {}},
    "necro_poison": {2: {"size": 20, "damage": 20}, 3: {}, 4: {"attack_speed": 20}, 5: {"count": 1}, 6: {"count": 1}},
    "fire_final": {2: {"damage": 20, "size": 15}, 3: {}, 4: {"heat": 25}, 5: {}, 6: {}},
    "lich": {2: {"minion_damage": 20, "damage": 20}, 3: {}, 4: {"minion_cap": 4, "minion_health": 20}, 5: {}, 6: {}},
    "necro_ghost": {2: {"beams": 1}, 3: {"duration": 20, "damage": 20}, 4: {"beams": 1}, 5: {"cooldown": -15}, 6: {"duration": 40}},
}

# Text for empty levels 2+ (the user's rule: a fitting stat boost, written in their style).
FILL = {
    ("necro_1", 2): "x% beam damage",
    ("necro_1", 4): "x% beam damage and tick rate",
    ("necro_2", 2): "x% minion damage and circle cooldown reduction",
    ("necro_2", 4): "x% minion health",
    ("necro_2", 5): "x% beam damage",
    ("necro_3", 2): "x% circle area",
    ("necro_3", 4): "x% minion damage",
    ("necro_3", 5): "x% circle cooldown reduction",
}


def pct_text(stats):
    names = {"damage": "damage", "speed": "speed", "cooldown": "cooldown", "size": "area", "count": "projectile",
             "pierce": "pierce", "mark_damage": "mark damage", "mark_area": "mark area", "shard_damage": "shard damage",
             "shards": "shards", "shard_pierce": "shard pierce", "small_damage": "small fireball damage",
             "small_count": "small fireballs", "attack_speed": "attack speed", "dives": "dive", "duration": "duration",
             "tick_rate": "tick rate", "rays": "rays", "minions_per_kill": "minion per kill",
             "minion_damage": "minion damage", "minion_attack_speed": "minion attack speed",
             "minion_health": "minion health", "minion_defense": "minion defense", "circle_cooldown": "circle cooldown",
             "circle_area": "circle area", "health": "health", "defense": "defense", "beams": "beam", "heat": "Heat per kill", "minion_cap": "minions at once"}
    flat = {"count", "pierce", "shards", "shard_pierce", "small_count", "dives", "rays", "minions_per_kill",
            "minion_defense", "defense", "beams", "minion_cap"}
    out = []
    for k, v in stats.items():
        sign = "+" if v > 0 else ""
        out.append(f"{sign}{v}{'' if k in flat else '%'} {names.get(k, k)}")
    return ", ".join(out)


def main(dump_dir, hero):
    dump = pathlib.Path(dump_dir)
    path = ROOT / "data" / "upgrades.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    parts = data["heroes"][hero]["parts"]
    for p in parts:
        f = dump / (p["id"] + ".json")
        if not f.exists():
            continue
        doc = json.loads(f.read_text(encoding="utf-8"))
        doc = doc.get("data", doc)
        texts = doc.get("levelText", {}) or {}
        first = (texts.get("1") or "").strip() or (doc.get("summary") or "").strip() or doc.get("proposal", "")
        p["summary"] = first
        stats = STATS.get(p["id"], {})
        levels = []
        for n in range(2, data["max_level"] + 1):
            text = (texts.get(str(n)) or "").strip() or FILL.get((p["id"], n), "")
            st = stats.get(n, {})
            levels.append({"text": text, "stats": st, "stats_text": pct_text(st)})
        p["levels"] = levels
        p.pop("locked", None) if p["id"].startswith("necro") else None
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("imported", len(parts), "parts for", hero)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
