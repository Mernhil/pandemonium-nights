"""Gaps in the existing Mage families + tree/hub UI.

minion_flask_carrier   24x24, ground shadow (12, 21): fly (4 loop), drop (2)
fx_mark_burst          32x32 one-shot (5), centred
fx_rune_circle         140x70 one-shot (6), ground centre (70, 35)
icon_line_<family>_<n> 16x16 per line step (arcane / fire / necromancy, 1-3)
icon_lock, icon_token_<family> 16x16;  icon_skill_point, icon_material, icon_coin, icon_boss_coin 12x12
hud_event_banner       120x14, 9-slice margins 5
tree_node_frame_<state> 36x36: normal, owned, selected, locked (icon goes in the 16x16 or 32x32 centre)
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from common import P, rgba, new, put, outline, line, blob, poly
from heroes import GLYPHS
from mage_tree import tree_icon, flask, FLASKS, NEC, FIREC
from hud import frame_box
from decor import coin, material

GOLD = ["#fff2a0", "#fee761", "#feae34", "#c27a1a", "#7a4a10"]


# ---------------------------------------------------------------- Poison: flask carrier
def shadow(img, cx, cy, rx):
    for x in range(-rx, rx + 1):
        for y in (-1, 0, 1):
            if (x / rx) ** 2 + (y / 1.6) ** 2 <= 1: put(img, cx + x, cy + y, "k", 80)


def carrier(state, f):
    """a small winged imp skull hauling a flask under it."""
    img = new(24, 24); shadow(img, 12, 21, 4)
    b = new(24, 24); bob = [0, -1, 0, 1][f] if state == "fly" else [0, -2][f]
    cy = 8 + bob
    blob(b, 12, cy, 4, 3.6, ["#f4efe0", "#d8cfb4", "#a89c80"])            # little skull
    put(b, 11, cy, NEC[1]); put(b, 14, cy, NEC[1])
    wing = [(-5, -4), (-2, -1), (1, 2), (-2, -1)][f] if state == "fly" else [(-5, -5), (-6, -4)][f]
    for s in (-1, 1):                                                      # bat wings
        for j in range(3): line(b, 12 + s * 3, cy, 12 + s * (8 - j), cy + wing[0] + j * 2 + (wing[1] if j == 2 else 0), "#3e3050" if j else "#5a4a6a")
    if state == "fly" or f == 0:                                           # the flask hangs on a cord
        line(b, 12, cy + 4, 12, cy + 6, "#8a5a3c")
        fl = flask(FLASKS["green"], 0).resize((10, 10), 0); b.alpha_composite(fl, (7, cy + 5))
    else:                                                                  # just released: flask falling below
        fl = flask(FLASKS["green"], 1).resize((10, 10), 0); b.alpha_composite(fl, (7, cy + 9))
    img.alpha_composite(outline(b))
    return img


# ---------------------------------------------------------------- Arcane extras
def mark_burst(f):
    img = new(32, 32); c = 16; R = [3, 7, 11, 14, 15][f]
    for k in range(0, 360, 8):
        r = math.radians(k); put(img, c + math.cos(r) * R, c + math.sin(r) * R, "w" if f < 2 else "b1" if f < 4 else "b2")
    for k in range(6):                                                     # glyph shards flying out
        r = math.radians(k * 60 + 30); g = GLYPHS[k % 5]; d = R * .7
        gx, gy = c + math.cos(r) * d - 1, c + math.sin(r) * d - 1
        for yy in range(3):
            for xx in range(3):
                if g[yy][xx] == "#" and f < 4: put(img, gx + xx, gy + yy, "b1" if f < 3 else "b2")
    if f < 2: blob(img, c, c, 4 - f, 4 - f, ["w", "b1"])
    return img


def rune_circle(f):
    W, H = 140, 70; img = new(W, H); cx, cy, rx, ry = 70, 35, 66, 31
    prog = [.3, .7, 1, 1, 1, 1][f]; a = [255, 255, 255, 230, 150, 70][f]
    for k in range(0, int(360 * prog), 2):
        r = math.radians(k - 90)
        put(img, cx + math.cos(r) * rx, cy + math.sin(r) * ry, "b1" if f < 4 else "b2", a)
        put(img, cx + math.cos(r) * (rx - 3), cy + math.sin(r) * (ry - 1.5), "b3", a)
    if prog >= 1:
        for k in range(16):                                                # runes on the rim
            r = math.radians(k * 22.5 + f * 4); g = GLYPHS[k % 5]
            gx, gy = cx + math.cos(r) * (rx - 7) - 2, cy + math.sin(r) * (ry - 4) - 1
            for yy in range(3):
                for xx in range(3):
                    if g[yy][xx] == "#":
                        put(img, gx + xx * 1.5, gy + yy, "w" if f == 2 else "b1", a)
        if f == 2:                                                         # the pulse that hits
            for k in range(0, 360, 3):
                r = math.radians(k); put(img, cx + math.cos(r) * rx * .6, cy + math.sin(r) * ry * .6, "w", 200)
    return img


# ---------------------------------------------------------------- tree icons per line step
def line_icon(family, n):
    base = tree_icon(f"family_{family}").copy()
    img = new(16, 16); img.alpha_composite(base)
    for k in range(n):                                                     # roman-numeral pips, bottom-right
        x = 15 - (n - k) * 3
        for y in range(11, 15): put(img, x, y, GOLD[1]); put(img, x + 1, y, GOLD[3])
    if n == 3:                                                             # a gold frame corner on the last step
        for k in range(4): put(img, k, 0, GOLD[1]); put(img, 0, k, GOLD[1])
    if n >= 2:                                                             # a glint on later steps
        put(img, 3, 3, "w")
    return img


def lock():
    img = new(16, 16)
    for a in range(0, 181, 10):                                            # shackle
        r = math.radians(180 + a); put(img, 8 + math.cos(r) * 4, 7 + math.sin(r) * 4, "s1"); put(img, 8 + math.cos(r) * 3, 7 + math.sin(r) * 3, "s2")
    for y in range(7, 15):
        for x in range(3, 13): put(img, x, y, GOLD[2] if x < 8 else GOLD[3])
    put(img, 7, 10, "k"); put(img, 8, 10, "k"); put(img, 7, 11, "k"); put(img, 7, 12, "k")
    return outline(img)


def token(family):
    img = new(16, 16)
    blob(img, 8, 8, 7, 7, [GOLD[1], GOLD[2], GOLD[3], GOLD[4]])
    blob(img, 8, 8, 5, 5, ["#2a2438"])
    emb = tree_icon(f"family_{family}").resize((10, 10), 0)
    img.alpha_composite(emb, (3, 3))
    return outline(img)


def skill_point():
    img = new(12, 12)
    pts = []
    for k in range(10):
        r = math.radians(-90 + k * 36); d = 5.5 if k % 2 == 0 else 2.4
        pts.append((6 + math.cos(r) * d, 6 + math.sin(r) * d))
    poly(img, pts, "b1"); put(img, 5, 4, "w"); put(img, 6, 5, "w")
    return outline(img, "b3")


def small(im):
    out = new(12, 12)
    s = im.resize((min(12, im.width), min(12, im.height)), 0) if max(im.size) > 12 else im
    out.alpha_composite(s, ((12 - s.width) // 2, (12 - s.height) // 2)); return out


# ---------------------------------------------------------------- banner and node frames
def event_banner():
    img = frame_box(120, 14, "#2a2438", "#4a4560", "#5a5478", "y1")
    for x in (0, 119):
        for y in range(4, 10): put(img, x, y, "k")
    return img


def node_frame(state):
    rim, inner, glow = {"normal": ("s3", "#2a2438", None), "owned": (GOLD[2], "#3a3040", GOLD[1]),
                        "selected": ("w", "#3a3550", "b1"), "locked": ("#3a3550", "#1b1626", None)}[state]
    img = frame_box(36, 36, inner, rim, rim, glow)
    if state == "locked":
        for k in range(0, 36, 4): put(img, k, k, "#4a4560", 120)          # hatched diagonal
    if state == "selected":
        for k in range(36): put(img, k, 0, "b1"); put(img, k, 35, "b1"); put(img, 0, k, "b1"); put(img, 35, k, "b1")
    return img


def build_extras():
    S, A = {}, {}
    for state, n, ms, loop in (("fly", 4, [90] * 4, True), ("drop", 2, [100, 160], False)):
        names = []
        for f in range(n): nm = f"minion_flask_carrier_{state}_{f}"; S[nm] = carrier(state, f); names.append(nm)
        A[f"minion_flask_carrier_{state}"] = dict(frames=names, ms=ms, loop=loop)
    for key, fn, n, ms in (("fx_mark_burst", mark_burst, 5, [40, 50, 60, 70, 90]), ("fx_rune_circle", rune_circle, 6, [50, 60, 90, 90, 110, 130])):
        names = []
        for f in range(n): nm = f"{key}_{f}"; S[nm] = fn(f); names.append(nm)
        A[key] = dict(frames=names, ms=ms, loop=False)
    for fam in ("arcane", "fire", "necromancy"):
        for n in (1, 2, 3): S[f"icon_line_{fam}_{n}"] = line_icon(fam, n)
    S["icon_lock"] = lock()
    for fam in ("fire", "necromancy"): S[f"icon_token_{fam}"] = token(fam)
    S["icon_skill_point"] = skill_point()
    S["icon_material"] = small(material(0)); S["icon_coin"] = small(coin(0)); S["icon_boss_coin"] = small(coin(0, True))
    S["hud_event_banner"] = event_banner()
    for st in ("normal", "owned", "selected", "locked"): S[f"tree_node_frame_{st}"] = node_frame(st)
    return S, A


if __name__ == "__main__":
    S, A = build_extras()
    bg = Image.new("RGBA", (360, 170), (40, 46, 52, 255))
    for i, (st, f) in enumerate((("fly", 0), ("fly", 2), ("drop", 0), ("drop", 1))): bg.alpha_composite(S[f"minion_flask_carrier_{st}_{f}"], (4 + i * 26, 4))
    for f in range(5): bg.alpha_composite(S[f"fx_mark_burst_{f}"], (110 + f * 34, 0))
    for f in (0, 2, 4): bg.alpha_composite(S[f"fx_rune_circle_{f}"].resize((70, 35), 0), (4 + (f // 2) * 74, 36))
    x = 4
    for fam in ("arcane", "fire", "necromancy"):
        for n in (1, 2, 3): bg.alpha_composite(S[f"icon_line_{fam}_{n}"], (x, 80)); x += 18
    for k in ("icon_lock", "icon_token_fire", "icon_token_necromancy"): bg.alpha_composite(S[k], (x, 80)); x += 18
    for k in ("icon_skill_point", "icon_material", "icon_coin", "icon_boss_coin"): bg.alpha_composite(S[k], (x, 82)); x += 14
    bg.alpha_composite(S["hud_event_banner"], (4, 104))
    for i, st in enumerate(("normal", "owned", "selected", "locked")):
        bg.alpha_composite(S[f"tree_node_frame_{st}"], (140 + i * 40, 104))
        bg.alpha_composite(S["icon_line_fire_2"].resize((32, 32), 0) if st != "locked" else S["icon_lock"].resize((32, 32), 0), (142 + i * 40, 106))
    # family hurt check is done in the full build
    bg.resize((bg.width * 3, bg.height * 3), Image.NEAREST).save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/extras.png")
