"""Import a tree from the Skill Tree Designer into data/upgrades.json.

Usage (after saving the designer's parts with the ArtifactData tool, out_dir=<dump>):
    py -3 tools/design/import_tree.py <dump>/trees/mage/parts mage
Adding new parts (and new heroes) from a designer export in tools/design/designer/*.json:
    py -3 tools/design/import_tree.py --add tools/design/designer/poker_demon.json
    py -3 tools/design/import_tree.py --add tools/design/designer/rework_3dec.json
--add never changes a part that is already in data/upgrades.json, so old parts keep their behaviour. New parts
are marked "locked": "Not built yet" until their code exists (remove the flag when the code lands). A tree can
have a root part (type "start" in a family that is not one of its "lines", e.g. the Poker Demon's card_throw in
"deck") and any number of lines (each: 3 steps, subclasses, a final).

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
    # Paladin
    "holy_cleave": {2: {"damage": 20, "cooldown": -10}, 3: {}, 4: {"size": 20}, 5: {"count": 1}, 6: {}},
    "radiance_1": {2: {"damage": 15, "band_damage": 25}, 3: {}, 4: {"cooldown": -10}, 5: {"band_size": 25}, 6: {}},
    "radiance_2": {2: {"wave_damage": 30}, 3: {}, 4: {"cooldown": -10, "size": 15}, 5: {}, 6: {}},
    "radiance_3": {2: {"damage": 15}, 3: {}, 4: {"heal": 30}, 5: {"spin_area": 25}, 6: {}},
    "crusader_1": {2: {"damage": 20, "size": 15}, 3: {}, 4: {"cooldown": -12}, 5: {"count": 1}, 6: {}},
    "crusader_2": {2: {"crack_damage": 25}, 3: {}, 4: {"duration": 25}, 5: {"size": 15}, 6: {}},
    "crusader_3": {2: {"second_damage": 30}, 3: {}, 4: {"cooldown": -10}, 5: {"size": 15}, 6: {}},
    "crusader_banner": {2: {"damage": 20, "attack_speed": 15}, 3: {}, 4: {"health": 25, "size": 20}, 5: {"count": 1}, 6: {}},
    "crusader_hammers": {2: {"damage": 20, "size": 15}, 3: {"count": 1}, 4: {"cooldown": -15}, 5: {}, 6: {}},
    "crusader_charge": {2: {"damage": 20, "distance": 20}, 3: {}, 4: {"cooldown": -15}, 5: {"duration": 25}, 6: {}},
    "crusader_final": {2: {"damage": 20, "size": 15}, 3: {}, 4: {"cooldown": -10, "duration": 20}, 5: {}, 6: {}},
    "bastion_1": {2: {"damage": 20, "speed": 15}, 3: {}, 4: {"size": 20}, 5: {"count": 1}, 6: {}},
    "bastion_2": {2: {"damage": 15}, 3: {}, 4: {"speed": 15}, 5: {"count": 1}, 6: {}},
    "bastion_3": {2: {"damage": 15, "range": 20}, 3: {}, 4: {"speed": 15}, 5: {"count": 1}, 6: {}},
    "bastion_guardian": {2: {"damage": 20, "attack_speed": 15}, 3: {}, 4: {"health": 30, "defense": 2}, 5: {}, 6: {}},
    "bastion_aura": {2: {"damage": 25}, 3: {}, 4: {"size": 25}, 5: {"reduction": 10}, 6: {}},
    "bastion_judgment": {2: {"damage": 20, "size": 15}, 3: {"count": 1}, 4: {"cooldown": -15}, 5: {}, 6: {}},
    "bastion_final": {2: {"damage": 20}, 3: {}, 4: {"size": 25}, 5: {}, 6: {}},
    # Demon Butler
    "hellfire_pool": {2: {"damage": 20, "size": 15}, 3: {}, 4: {"duration": 25}, 5: {"count": 1}, 6: {}},
    "hellfire_1": {2: {"damage": 15, "spread_range": 25}, 3: {}, 4: {"duration": 20}, 5: {"cooldown": -10}, 6: {}},
    "hellfire_2": {2: {"smoke_slow": 25}, 3: {}, 4: {"smoke_size": 25}, 5: {"damage": 15}, 6: {}},
    "hellfire_3": {2: {"inferno_damage": 25}, 3: {}, 4: {"size": 20}, 5: {"duration": 20}, 6: {}},
    "service_1": {2: {"minion_damage": 20, "minion_speed": 15}, 3: {}, 4: {"minion_health": 25}, 5: {"count": 1}, 6: {}},
    "service_2": {2: {"plate_damage": 25}, 3: {}, 4: {"speed": 20}, 5: {"count": 1}, 6: {}},
    "service_3": {2: {"ring_damage": 25}, 3: {}, 4: {"size": 20}, 5: {"cooldown": -12}, 6: {}},
    "service_footman": {2: {"damage": 20, "attack_speed": 15}, 3: {}, 4: {"health": 30, "defense": 2}, 5: {}, 6: {}},
    "service_sommelier": {2: {"damage": 20, "size": 15}, 3: {"count": 1}, 4: {"cooldown": -15}, 5: {}, 6: {}},
    "service_valet": {2: {"damage": 25}, 3: {}, 4: {"cooldown": -15}, 5: {"distance": 25}, 6: {}},
    "service_final": {2: {"damage": 20}, 3: {}, 4: {"minion_health": 25}, 5: {}, 6: {}},
    "time_1": {2: {"damage": 20, "tick_rate": 15}, 3: {}, 4: {"range": 20}, 5: {"rays": 1}, 6: {}},
    "time_2": {2: {"stop_time": 25}, 3: {}, 4: {"size": 25}, 5: {"cooldown": -15}, 6: {}},
    "time_3": {2: {"stored_damage": 25}, 3: {}, 4: {"storage_time": 25}, 5: {"damage": 15}, 6: {}},
    "time_chime": {2: {"damage": 20, "size": 15}, 3: {}, 4: {"cooldown": -15}, 5: {"stun": 25}, 6: {}},
    "time_rewind": {2: {"heal": 25}, 3: {}, 4: {"cooldown": -15}, 5: {}, 6: {}},
    "time_hourglass": {2: {"slow": 20, "size": 15}, 3: {"count": 1}, 4: {"duration": 25}, 5: {}, 6: {}},
    "time_final": {2: {"damage": 20}, 3: {}, 4: {"size": 25}, 5: {}, 6: {}},
    "necro_ghost": {2: {"beams": 1}, 3: {"duration": 20, "damage": 20}, 4: {"beams": 1}, 5: {"cooldown": -15}, 6: {"duration": 40}},
    # Rework 3 Dec 2026: base-line subclasses and finals (data only until phase E builds them)
    "arcane_runesmith": {2: {"rune_damage": 25}, 3: {}, 4: {"rune_area": 20}, 5: {"runes": 2}, 6: {}},
    "arcane_tomes": {2: {"damage": 20, "attack_speed": 15}, 3: {}, 4: {"orbit_size": 20}, 5: {"count": 1}, 6: {}},
    "arcane_blink": {2: {"echo_damage": 25}, 3: {}, 4: {"dash_recharge": 20}, 5: {"dash_charges": 1}, 6: {}},
    "arcane_final": {2: {"damage": 20}, 3: {}, 4: {"storm_bolts": -2}, 5: {}, 6: {"reduction": 15}},
    "radiance_lantern": {2: {"damage": 20, "speed": 15}, 3: {"lit_damage": 15}, 4: {"orbit_size": 20}, 5: {"count": 1}, 6: {}},
    "radiance_sunblade": {2: {"crescent_damage": 25}, 3: {}, 4: {"size": 20}, 5: {"count": 1}, 6: {}},
    "radiance_mirror": {2: {"echo_damage": 25}, 3: {}, 4: {"size": 20}, 5: {}, 6: {}},
    "radiance_final": {2: {"wall_damage": 25}, 3: {}, 4: {"duration": 25}, 5: {"cross_time": 3}, 6: {"attack_speed": 20}},
    "hellfire_flambe": {2: {"pan_damage": 25}, 3: {}, 4: {"speed": 20}, 5: {"count": 1}, 6: {}},
    "hellfire_cigar": {2: {"smoke_damage": 25}, 3: {}, 4: {"duration": 25}, 5: {}, 6: {}},
    "hellfire_stoker": {2: {"pool_speed": 20}, 3: {}, 4: {"pool_growth": 25}, 5: {}, 6: {"erupt_time": 4}},
    "hellfire_final": {2: {"line_damage": 25}, 3: {}, 4: {"line_length": 25}, 5: {}, 6: {"fire_damage": 20}},
    # Poker Demon (3 Dec 2026; data only until phase B builds him)
    "card_throw": {2: {"damage": 20, "speed": 15}, 3: {"count": 1}, 4: {"hand_damage": 25}, 5: {"pierce": 1}, 6: {}},
    "spades_1": {2: {"damage": 15, "crit_chance": 10}, 3: {}, 4: {"pierce": 1}, 5: {"crit_damage": 30}, 6: {}},
    "spades_2": {2: {"slash_damage": 25}, 3: {}, 4: {"slash_size": 20}, 5: {"slashes": 1}, 6: {}},
    "spades_3": {2: {"rain_damage": 25}, 3: {}, 4: {"rain_area": 20}, 5: {"blades": 3}, 6: {}},
    "spades_cardsharp": {2: {"crit_damage": 30}, 3: {}, 4: {"sure_crit_every": -1}, 5: {"crit_chance": 10}, 6: {}},
    "spades_executioner": {2: {"execute_threshold": 25}, 3: {}, 4: {"boss_damage": 25}, 5: {"execute_heal": 2}, 6: {}},
    "spades_shadow": {2: {"damage": 20, "attack_speed": 10}, 3: {}, 4: {"attack_speed": 20}, 5: {"count": 1}, 6: {}},
    "spades_final": {2: {"damage": 20}, 3: {}, 4: {"rain_area": 20, "cooldown": -15}, 5: {}, 6: {}},
    "hearts_1": {2: {"heal": 20, "damage": 15}, 3: {}, 4: {"hearts_dealt": 20}, 5: {"pierce": 1}, 6: {"heal_drop_chance": 10}},
    "hearts_2": {2: {"charm_time": 25}, 3: {}, 4: {"charm_chance": 20}, 5: {}, 6: {}},
    "hearts_3": {2: {"heal": 20, "charm_area": 20}, 3: {"flush_speed": 20}, 4: {"charm_time": 25}, 5: {"charmed_damage": 20}, 6: {}},
    "hearts_heartbreaker": {2: {"burst_damage": 25}, 3: {}, 4: {"burst_area": 20}, 5: {}, 6: {"boss_damage": 20}},
    "hearts_luck": {2: {"shield_cap": 25}, 3: {}, 4: {"heal": 20}, 5: {"shield_damage": 15}, 6: {}},
    "hearts_suicide_king": {2: {"boost": 25}, 3: {}, 4: {"boost_time": 25}, 5: {"kill_heal": 1}, 6: {}},
    "hearts_final": {2: {"heal": 20, "charm_strength": 20}, 3: {}, 4: {"court_size": 25}, 5: {"card_heal": 1}, 6: {}},
    "diamonds_1": {2: {"damage": 20}, 3: {}, 4: {"ricochets": 1}, 5: {"ricochet_range": 25}, 6: {}},
    "diamonds_2": {2: {"coin_chance": 25}, 3: {"coin_damage": 15}, 4: {"pickup_range": 25}, 5: {}, 6: {}},
    "diamonds_3": {2: {"shard_damage": 25}, 3: {}, 4: {"shards": 2}, 5: {"size": 20}, 6: {}},
    "diamonds_high_roller": {2: {"coin_bonus": 25}, 3: {}, 4: {"bonus_cap": 25}, 5: {}, 6: {"all_in_coins": 20}},
    "diamonds_jeweller": {2: {"shard_damage": 25}, 3: {}, 4: {"bounces": 1}, 5: {"bounce_growth": 15}, 6: {}},
    "diamonds_loan_shark": {2: {"debt_damage": 20}, 3: {}, 4: {"duration": 25}, 5: {}, 6: {"interest": 10}},
    "diamonds_final": {2: {"damage": 20}, 3: {}, 4: {"vault_area": 25}, 5: {}, 6: {}},
    "clubs_1": {2: {"damage": 15, "knockback": 20}, 3: {}, 4: {"size": 20}, 5: {"pierce": 1}, 6: {}},
    "clubs_2": {2: {"stun": 25}, 3: {"stunned_damage": 20}, 4: {"stun_chance": 15}, 5: {}, 6: {}},
    "clubs_3": {2: {"slam_damage": 25}, 3: {}, 4: {"slam_area": 20}, 5: {"aftershocks": 1}, 6: {}},
    "clubs_soldiers": {2: {"minion_damage": 20, "minion_health": 20}, 3: {}, 4: {"soldiers": 25}, 5: {}, 6: {}},
    "clubs_bouncer": {2: {"knock_damage": 25}, 3: {}, 4: {"knockback": 25}, 5: {}, 6: {}},
    "clubs_night": {2: {"pulse_damage": 25}, 3: {"floor_speed": 15}, 4: {"floor_area": 20}, 5: {"cooldown": -15}, 6: {}},
    "clubs_final": {2: {"damage": 20}, 3: {}, 4: {"minion_health": 25}, 5: {"house_cut": 5}, 6: {}},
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
             "circle_area": "circle area", "health": "health", "defense": "defense", "beams": "beam", "heat": "Heat per kill", "minion_cap": "minions at once", "band_damage": "light band damage", "band_size": "light band width", "wave_damage": "Dawn Wave damage", "spin_area": "spin area", "heal": "healing", "crack_damage": "crack damage", "second_damage": "second shockwave damage", "distance": "distance", "range": "range", "reduction": "damage reduction", "spread_range": "spread range", "smoke_slow": "smoke slow", "smoke_size": "smoke size", "inferno_damage": "inferno damage", "minion_speed": "imp speed", "plate_damage": "plate damage", "ring_damage": "ring damage", "stop_time": "time stop length", "stored_damage": "stored damage", "storage_time": "storage time", "stun": "stun length", "slow": "slow",
             "rune_damage": "rune damage", "rune_area": "rune area", "runes": "runes", "orbit_size": "orbit size",
             "echo_damage": "echo damage", "dash_recharge": "dash recharge speed", "dash_charges": "dash charge",
             "storm_bolts": "bolts needed", "lit_damage": "damage to lit enemies", "crescent_damage": "crescent damage",
             "wall_damage": "wall damage", "cross_time": "s sun cross", "pan_damage": "pan damage",
             "smoke_damage": "smoke damage", "pool_speed": "speed in pools", "pool_growth": "pool growth",
             "erupt_time": "s to erupt", "line_damage": "fire line damage", "line_length": "fire line length",
             "fire_damage": "fire damage", "hand_damage": "hand pay-out damage", "crit_chance": "crit chance",
             "crit_damage": "crit damage", "slash_damage": "slash damage", "slash_size": "slash size",
             "slashes": "slash", "rain_damage": "blade rain damage", "rain_area": "rain area", "blades": "blades",
             "sure_crit_every": "card between sure crits", "execute_threshold": "kill threshold",
             "boss_damage": "damage on bosses", "execute_heal": "health per execution",
             "hearts_dealt": "hearts dealt", "heal_drop_chance": "heal drop chance", "charm_time": "charm duration",
             "charm_chance": "charm chance", "charm_area": "charm area", "flush_speed": "move speed after a flush",
             "charmed_damage": "damage to charmed enemies", "burst_damage": "burst damage", "burst_area": "burst area",
             "shield_cap": "shield cap", "shield_damage": "damage while shielded", "boost": "damage boost",
             "boost_time": "boost duration", "kill_heal": "health per kill", "charm_strength": "charm strength",
             "court_size": "court size", "card_heal": "health per heart card", "ricochets": "ricochet",
             "ricochet_range": "ricochet range", "coin_chance": "coin chance", "coin_damage": "damage after a coin",
             "pickup_range": "coin pick-up range", "coin_bonus": "bet bonus", "bonus_cap": "bonus cap",
             "all_in_coins": "coins per All in", "bounces": "bounce", "bounce_growth": "growth per bounce",
             "debt_damage": "damage to debtors", "interest": "interest every 5 s", "vault_area": "vault burst area",
             "knockback": "knockback", "stun_chance": "stun chance", "stunned_damage": "damage to stunned enemies",
             "slam_damage": "slam damage", "slam_area": "slam area", "aftershocks": "aftershock",
             "soldiers": "soldiers per pair", "knock_damage": "knock damage", "pulse_damage": "pulse damage",
             "floor_speed": "speed on the floor", "floor_area": "floor area", "house_cut": "of damage as coins"}
    flat = {"count", "pierce", "shards", "shard_pierce", "small_count", "dives", "rays", "minions_per_kill",
            "minion_defense", "defense", "beams", "minion_cap", "rays",
            "runes", "dash_charges", "storm_bolts", "cross_time", "erupt_time", "slashes", "blades", "sure_crit_every",
            "execute_heal", "kill_heal", "card_heal", "ricochets", "shards", "bounces", "aftershocks", "all_in_coins"}
    out = []
    for k, v in stats.items():
        sign = "+" if v > 0 else ""
        name = names.get(k, k)
        sep = "" if name.startswith("s ") else " "  # "+3s sun cross"
        out.append(f"{sign}{v}{'' if k in flat else '%'}{sep}{name}")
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
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("imported", len(parts), "parts for", hero)


# --- --add: new parts and new heroes from a designer export (tools/design/designer/*.json) -------------

LINE_TUNE = {"tune_evolve_sp": 3, "tune_evolve_materials": 6, "tune_cap_materials": 5}
SUB_TUNE = {"tune_cap_materials": 6}
FINAL_TUNE = {"tune_evolve_sp": 5, "tune_evolve_materials": 12, "tune_cap_materials": 8}
NOT_BUILT = "Not built yet"


def _levels(doc, max_level):
    texts = doc.get("levelText", [])
    if isinstance(texts, dict):
        texts = [texts.get(str(n), "") for n in range(2, max_level + 1)]
    stats = STATS.get(doc["id"], {})
    out = []
    for n in range(2, max_level + 1):
        text = (texts[n - 2] if n - 2 < len(texts) else "").strip() or FILL.get((doc["id"], n), "")
        st = stats.get(n, {})
        out.append({"text": text, "stats": st, "stats_text": pct_text(st)})
    return out


def _icon(doc):
    if doc["type"] == "start":
        return "icon_" + doc["id"]
    if doc["type"] == "final":
        return "icon_family_" + doc["family"]
    if doc["type"] == "subclass":
        return "icon_sub_" + doc["id"]
    return "icon_line_%s_%s" % (doc["family"], doc["id"].rsplit("_", 1)[1])


def _new_part(doc, by_id, max_level):
    p = {"id": doc["id"], "name": doc["name"], "icon": _icon(doc), "locked": NOT_BUILT}
    fam = doc["family"]
    if doc["type"] == "start":
        p.update({"line": fam, "step": 0, "tune_cap_materials": 3})
    elif doc["type"] == "line":
        p.update({"line": fam, "step": int(doc["id"].rsplit("_", 1)[1]), "after": doc["from"]})
        p.update(LINE_TUNE)
        if p["step"] == 3:
            p["gives_token"] = fam
    elif doc["type"] == "subclass":
        p["subclass_of"] = fam
        p.update(SUB_TUNE)
        p["gives_token"] = fam
    elif doc["type"] == "final":
        p.update({"line": fam, "step": 4, "after": doc["from"], "final_of": fam})
        p.update(FINAL_TUNE)
    p["summary"] = (doc.get("summary") or "").strip() or doc.get("proposal", "")
    if doc.get("tag"):
        p["tag"] = doc["tag"]
    p["levels"] = _levels(doc, max_level)
    return p


def _insert(parts, p):
    """Keep the file readable: a subclass or final goes after the last part of its family."""
    fam = p.get("subclass_of") or p.get("line")
    at = len(parts)
    for i, q in enumerate(parts):
        if q.get("line") == fam or q.get("subclass_of") == fam:
            at = i + 1
    parts.insert(at, p)


def add(export):
    src = json.loads(pathlib.Path(export).read_text(encoding="utf-8"))
    path = ROOT / "data" / "upgrades.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    max_level = data["max_level"]
    trees = {src["hero"]: src} if "hero" in src else src
    for hero, tree in trees.items():
        if hero not in data["heroes"]:
            data["heroes"][hero] = {"lines": tree["lines"], "line_looks": {}, "parts": []}
        h = data["heroes"][hero]
        if tree.get("root_line"):
            h["root_line"] = tree["root_line"]
        if tree.get("hook"):
            h["hook"] = tree["hook"]  # data only until the hook's code exists
        have = {p["id"] for p in h["parts"]}
        added = 0
        for doc in tree["parts"]:
            if doc["id"] in have:
                continue  # old parts keep exactly what they have
            p = _new_part(doc, have, max_level)
            if doc["type"] == "start":
                p.pop("locked")  # the root is the part every save starts with; the hero itself is not playable yet
                h["parts"].insert(0, p)
            else:
                _insert(h["parts"], p)
            have.add(doc["id"])
            added += 1
        print("added", added, "parts to", hero)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    if sys.argv[1] == "--add":
        add(sys.argv[2])
    else:
        main(sys.argv[1], sys.argv[2])
