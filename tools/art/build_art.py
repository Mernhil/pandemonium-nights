"""Regenerate every asset into ../../art and write Godot SpriteFrames (.tres).

    python tools/art/build_art.py

Never edit the PNGs by hand: change the generator scripts and run this again.
"""
import json, os, shutil, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from heroes import build_all
from fx import build_fx
from tiers import build_tiers
from variants import build_variants
from enemies import build_enemies
from boss import build_boss
from decor import build_decor
from hud import build_hud
from mage_tree import build_mage_tree
from hub import build_hub
from world import build_world
from events import build_events
from final_classes import build_final_classes
from extras import build_extras
from details import build_details
from paladin_tree import build_paladin_tree
from butler_tree import build_butler_tree
from dash import build_dash
from city import build_city
from ember_enemies import build_ember_enemies
from pixelfx_import import build_pixelfx
from summons import build_summons
from pixellab_import import override as pixellab_override
from vivid import apply as vivid_apply
from fx_unify import build_fx_unify

ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
ART = os.path.join(ROOT, "art")
HERO_KEYS = [  # multi-animation keys; longer prefixes first
    "paladin_crusader",
    "paladin_bastion",
    "paladin_dawnbreaker", "paladin_saint", "summon_guardian", "summon_sun_standard", "summon_banner",
    "demon_butler_service",
    "demon_butler_time",
    "demon_butler_lord", "demon_butler_master", "summon_imp", "summon_footman",
    "mage_lich_ghost", "mage_lich", "mage_sun", "fx_living_sun", "prop_phylactery", "summon_bone_colossus",
    "minion_flask_carrier", "field_slot", "prop_cursed_altar", "prop_shrine",
    "mage_necro",
    "mage_fire",
    "paladin", "mage", "demon_butler", "skeleton",
    "enemy_peasant", "enemy_crow", "enemy_wisp", "enemy_scarecrow_elite",
    "boss_scarecrow_lord_p2", "boss_scarecrow_lord",
    "enemy_gutter_ghoul", "enemy_neon_moth", "enemy_smog_wraith", "enemy_bouncer", "boss_doorman_p2", "boss_doorman",
    "prop_cursed_atm", "prop_neon_chapel",
    "minion_skeleton", "minion_brute", "summon_doctor_golem", "hub_machine", "hero_machine"]
# animated props named <key>_<frame> without an animation name are handled as single-animation keys


def split(anim):
    """animation name -> (sprite-frames key, animation name inside it)"""
    for h in HERO_KEYS:
        if anim.startswith(h + "_"): return h, anim[len(h) + 1:]
    for prefix, key in (("fx_slash_t2_d", "holy_cleave_t2"), ("fx_slash_t3_d", "holy_cleave_t3"),
                        ("fx_slash_d", "holy_cleave"), ("evo_dawn_wave_d", "dawn_wave")):
        if anim.startswith(prefix): return key, "d" + anim[len(prefix):]
    return anim, "default"


def tres(key, anims, files):
    """anims: {anim: (frame_names, ms_list, loop)}; files: frame name -> res:// path."""
    ids, lines = {}, []
    for name in sorted({f for fr, _, _ in anims.values() for f in fr}):
        ids[name] = f"{len(ids) + 1}_{zlib.crc32(name.encode()) % 99999:05d}"
        lines.append(f'[ext_resource type="Texture2D" path="{files[name]}" id="{ids[name]}"]')
    blocks = []
    for anim, (frames, ms, loop) in sorted(anims.items()):
        fr = ",\n".join('{\n"duration": %.2f,\n"texture": ExtResource("%s")\n}' % (m / 100, ids[f]) for f, m in zip(frames, ms))
        blocks.append('{\n"frames": [%s],\n"loop": %s,\n"name": &"%s",\n"speed": 10.0\n}' % (fr, "true" if loop else "false", anim))
    return (f'[gd_resource type="SpriteFrames" load_steps={len(ids) + 1} format=3]\n\n' + "\n".join(lines) +
            "\n\n[resource]\nanimations = [" + ", ".join(blocks) + "]\n")


def main():
    S, A = {}, {}
    for fn in (build_all, build_fx, build_tiers, build_variants, build_enemies, build_boss, build_decor, build_hud, build_mage_tree, build_hub, build_world, build_events, build_final_classes, build_extras, build_details, build_paladin_tree, build_butler_tree, build_dash, build_city, build_ember_enemies, build_pixelfx, build_summons):
        s, a = fn(); S.update(s); A.update(a)
    s, a, fx_sizes = build_fx_unify()                      # one method for every effect: replaces the old versions
    for k in a:
        for fr in A.pop(k, {}).get("frames", []): S.pop(fr, None)
    S.update(s); A.update(a)
    S = {k: v for k, v in S.items() if "_acc_" not in k}   # subclass accessory layers removed (user, 3 Dec 2026)
    A = {k: v for k, v in A.items() if "_acc_" not in k}
    print(f"{pixellab_override(S)} frames from PixelLab (tools/art/pixellab/)")
    creatures = [k for k in HERO_KEYS if not k.startswith(("fx_", "prop_", "hub_", "hero_machine", "field_slot"))]
    print(f"vivid pass on {len(vivid_apply(S, creatures))} creatures (tools/art/vivid.py)")
    for hero in ("paladin", "mage", "demon_butler"):          # single-frame hurt flash as an animation
        A[f"{hero}_hurt"] = dict(frames=[f"{hero}_hurt"], ms=[100], loop=False)
    if os.path.isdir(ART):
        for d in os.listdir(ART):
            if d not in ("sfx",) and os.path.isdir(os.path.join(ART, d)): shutil.rmtree(os.path.join(ART, d))
    groups, owner = {}, {}
    for anim, meta in A.items():
        key, sub = split(anim)
        groups.setdefault(key, {})[sub] = (meta["frames"], meta["ms"], meta["loop"])
        for f in meta["frames"]: owner.setdefault(f, key)
    files = {}
    for name, img in S.items():
        key = owner.get(name)
        folder = key if key else ("icons" if name.startswith("icon_") else "font" if name.startswith("font_")
                                  else "tiles" if name.startswith(("tile_", "terrain_")) else "hud" if name.startswith(("hud_", "tree_node_", "poi_arrow"))
                                  else "hub" if name.startswith("hub_") else "props")
        d = os.path.join(ART, folder); os.makedirs(d, exist_ok=True)
        img.save(os.path.join(d, name + ".png")); files[name] = f"res://art/{folder}/{name}.png"
    for key, anims in groups.items():
        with open(os.path.join(ART, key, key + ".tres"), "w") as fh: fh.write(tres(key, anims, files))
    index = {k: {"tres": f"res://art/{k}/{k}.tres", "animations": sorted(v)} for k, v in sorted(groups.items())}
    with open(os.path.join(ART, "index.json"), "w") as fh: json.dump(index, fh, indent=1)
    from pixelfx_import import SIZES as pixelfx_sizes
    fx_sizes = {k: v for k, v in sorted({**pixelfx_sizes, **fx_sizes}.items())}
    with open(os.path.join(ART, "fx_sizes.json"), "w") as fh: json.dump(fx_sizes, fh, indent=1)
    print(f"{len(S)} sprites, {len(groups)} SpriteFrames -> {ART}")


if __name__ == "__main__":
    main()
