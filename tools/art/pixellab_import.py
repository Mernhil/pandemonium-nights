"""Creature frames drawn with PixelLab (pixellab.ai, the user's subscription), kept as source PNGs.

tools/art/pixellab/<key>/<key>_<anim>_<i>.png replace the frames of the same name that our generators make, so
frame lists, timings and anchors stay those of the generator (e.g. boss.py, doorman_art.py). A phase-2 key
(<key>_p2) without its own frame uses the phase-1 PixelLab frame, and its hurt frame is a white flash of its own
idle. Ground shadows were added locally (same look as common.ground_shadow). How the frames were made and what
they cost: docs/previews/pixellab/ and the PixelLab notes in docs/plan_entity_art.md.
"""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "pixellab")


def _flash(im):
    px = im.copy(); p = px.load()
    for y in range(px.height):
        for x in range(px.width):
            r, g, b, a = p[x, y]
            if a: p[x, y] = ((r + 510) // 3, (g + 510) // 3, (b + 510) // 3, a)
    return px


def override(S):
    """swap PixelLab frames into the sprite dict S (frame name -> Image) in place; returns how many."""
    n = 0
    if not os.path.isdir(SRC): return 0
    for key in sorted(os.listdir(SRC)):
        base = key[:-3] if key.endswith("_p2") else None
        for name in [s for s in S if s.startswith(key + "_")]:
            sub = name[len(key) + 1:]
            if key.endswith("_p2") is False and sub.startswith("p2_"): continue   # boss_x_p2_* belongs to the _p2 key
            path = os.path.join(SRC, key, name + ".png")
            if os.path.exists(path):
                S[name] = Image.open(path).convert("RGBA"); n += 1
            elif base and sub == "hurt_0" and os.path.exists(os.path.join(SRC, key, f"{key}_idle_0.png")):
                S[name] = _flash(Image.open(os.path.join(SRC, key, f"{key}_idle_0.png")).convert("RGBA")); n += 1
            elif base and os.path.exists(os.path.join(SRC, base, f"{base}_{sub}.png")):
                S[name] = Image.open(os.path.join(SRC, base, f"{base}_{sub}.png")).convert("RGBA"); n += 1
    return n
