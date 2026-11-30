"""Haunted-meadow decor (static props + extra tiles) and pickups (animated).

Props are drawn standing on their bottom-centre pixel (the ground point); each has a soft shadow.
Pickups are small, centred, with a 4-frame shimmer or spin.
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import P, rgba, new, put, outline, line, blob, poly

LEAF = ["#a2e05a", "#63c74d", "#3e8948", "#265c42", "#1d4535"]
BARK = ["#a8754a", "#7a4f24", "#4f3218", "#33200f"]
STONE = ["#c0cbdc", "#8b9bb4", "#5a6988", "#3a4466", "#262b44"]
MOSS = ["#63c74d", "#3e8948"]


def ground_shadow(img, cx, cy, rx, ry=None, a=110):
    ry = ry or max(2, rx // 3)
    for y in range(-ry, ry + 1):
        for x in range(-rx, rx + 1):
            if (x / rx) ** 2 + (y / ry) ** 2 <= 1: put(img, cx + x, cy + y, "k", a)


def finish(shadow_img, body):
    body = outline(body); shadow_img.alpha_composite(body); return shadow_img


def oak():
    W, H = 56, 64; img = new(W, H); ground_shadow(img, 28, 60, 16, 4)
    b = new(W, H)
    for y in range(36, 61):                                         # trunk with root flare
        w = 3 + (1 if y > 56 else 0) + (1 if y > 58 else 0)
        for x in range(28 - w, 28 + w): put(b, x, y, BARK[0] if x == 28 + w - 1 else BARK[1] if x > 28 - w + 1 else BARK[2])
    line(b, 28, 44, 20, 36, BARK[1]); line(b, 29, 42, 36, 34, BARK[1])
    for cx, cy, rx, ry in ((18, 28, 12, 10), (38, 27, 13, 11), (28, 18, 15, 12), (28, 32, 14, 8)):
        blob(b, cx, cy, rx, ry, LEAF[1:])
    rnd = random.Random(3)
    for _ in range(40):                                             # leaf clusters catching light
        x, y = rnd.randint(14, 42), rnd.randint(8, 30)
        if b.getpixel((x, y))[3]: put(b, x, y, LEAF[0])
    return finish(img, b)


def dead_tree():
    W, H = 44, 56; img = new(W, H); ground_shadow(img, 22, 52, 9, 3)
    b = new(W, H)
    for y in range(20, 53):
        w = 2 + (y > 48)
        for x in range(22 - w, 22 + w): put(b, x, y, "#6b5a4a" if x == 22 + w - 1 else "#4a3e34")
    for (x0, y0, x1, y1) in ((22, 30, 10, 18), (10, 18, 6, 10), (10, 18, 14, 9), (22, 26, 34, 14), (34, 14, 38, 6),
                             (34, 14, 30, 8), (22, 22, 22, 8), (22, 8, 18, 3), (22, 8, 26, 2)):
        line(b, x0, y0, x1, y1, "#4a3e34"); line(b, x0 + 1, y0, x1 + 1, y1, "#33291f")
    for x, y in ((24, 36), (21, 42)): put(b, x, y, "k")             # knots
    return finish(img, b)


def bush():
    img = new(28, 18); ground_shadow(img, 14, 15, 10, 2)
    b = new(28, 18)
    for cx, cy, r in ((9, 10, 6), (18, 10, 6), (14, 7, 6)): blob(b, cx, cy, r, r * .8, LEAF[1:])
    for x, y in ((8, 6), (16, 4), (20, 8)): put(b, x, y, "r1"); put(b, x + 1, y, "r2")   # berries
    return finish(img, b)


def rock(big):
    W, H = (34, 26) if big else (18, 14); img = new(W, H); ground_shadow(img, W // 2, H - 3, W // 2 - 3, 2)
    b = new(W, H)
    blob(b, W / 2, H / 2 + 1, W / 2 - 3, H / 2 - 3, STONE[1:])
    if big:
        blob(b, W / 2 + 6, H / 2 - 2, 6, 5, STONE[:4])
        for x in range(8, 18): put(b, x, 9 + (x % 3 == 0), "s4")           # crack
    for x in range(4, W - 4, 3):                                          # moss on top
        if b.getpixel((x, 4 if big else 3))[3]: put(b, x, 4 if big else 3, MOSS[x % 2]); put(b, x + 1, 5 if big else 4, MOSS[1])
    return finish(img, b)


def pillar(broken):
    W, H = 24, 52; img = new(W, H); ground_shadow(img, 12, 49, 9, 3)
    b = new(W, H); top = 18 if broken else 6
    for y in range(top, 49):
        for x in range(6, 18):
            c = STONE[1] if x < 9 else STONE[2] if x < 15 else STONE[3]
            if (y - top) % 9 == 0: c = STONE[3]
            put(b, x, y, c)
    for x in range(4, 20): put(b, x, 49, STONE[2]); put(b, x, 48, STONE[1])     # base
    if broken:
        for x in range(6, 18): put(b, x, top + (x * 5) % 4 - 2, STONE[0])         # jagged top
        for x, y in ((3, 47), (20, 46), (21, 47)): put(b, x, y, STONE[2])
    else:
        for x in range(4, 20): put(b, x, top, STONE[0]); put(b, x, top + 1, STONE[1])
    for y in range(top + 6, 48, 5): put(b, 7 + y % 3, y, MOSS[0]); put(b, 8, y + 1, MOSS[1])  # ivy
    return finish(img, b)


def ruin_wall():
    W, H = 56, 34; img = new(W, H); ground_shadow(img, 28, 31, 24, 3)
    b = new(W, H); rnd = random.Random(7)
    heights = [8, 6, 4, 4, 6, 10, 14, 12, 16, 18, 16, 20, 22, 18]
    for i, hgt in enumerate(heights):                     # stone courses, crumbling to the left
        x0 = 2 + i * 4
        for y in range(31 - hgt - 6, 31):
            for x in range(x0, x0 + 4):
                row = (31 - y) // 5; off = 2 if row % 2 else 0
                c = STONE[2] if ((x + off) % 8 in (0,) or (31 - y) % 5 == 0) else STONE[1] if y < 31 - hgt else STONE[2]
                if (x + off) % 8 == 0 or (31 - y) % 5 == 0: c = STONE[3]
                put(b, x, y, c)
    for _ in range(14):
        x = rnd.randint(4, 54); y = rnd.randint(8, 28)
        if b.getpixel((x, y))[3]: put(b, x, y, MOSS[rnd.randint(0, 1)])
    return finish(img, b)


def fence():
    img = new(36, 22); ground_shadow(img, 18, 19, 15, 2)
    b = new(36, 22)
    for px in (4, 17, 30):
        for y in range(5, 20): put(b, px, y, BARK[1]); put(b, px + 1, y, BARK[2])
    for ry in (8, 14):
        for x in range(2, 34): put(b, x, ry + (x > 20), BARK[0] if x % 7 else BARK[2])
    line(b, 30, 14, 34, 18, BARK[1])                       # a broken rail end
    return finish(img, b)


def haystack():
    img = new(34, 28); ground_shadow(img, 17, 25, 15, 3)
    b = new(34, 28)
    blob(b, 17, 16, 14, 10, ["y2", "y1", "#c28a3a", "#8a5a24"])
    for k in range(14):
        x = 5 + k * 2; line(b, x, 12 + k % 4, x + 1, 20 + k % 3, "#c28a3a" if k % 2 else "y1")
    for x in range(4, 31, 2): put(b, x, 25, "#8a5a24")
    return finish(img, b)


def pumpkins():
    img = new(30, 18); ground_shadow(img, 15, 15, 12, 2)
    b = new(30, 18)
    for cx, cy, r in ((9, 11, 5), (20, 12, 4), (15, 9, 3)):
        blob(b, cx, cy, r, r * .8, ["#ffb347", "#f77622", "#c4501a", "#8a3412"]); put(b, cx, cy - r, "#3e8948")
    for x in range(3, 27, 3): put(b, x, 15, LEAF[2]); put(b, x + 1, 14, LEAF[1])
    return finish(img, b)


def gravestone(cross):
    img = new(18, 24); ground_shadow(img, 9, 21, 7, 2)
    b = new(18, 24)
    if cross:
        for y in range(4, 21): put(b, 8, y, STONE[1]); put(b, 9, y, STONE[2])
        for x in range(4, 14): put(b, x, 8, STONE[1]); put(b, x, 9, STONE[2])
    else:
        for y in range(6, 21):
            for x in range(4, 14):
                if y < 9 and (x - 9) ** 2 + (y - 9) ** 2 > 22: continue
                put(b, x, y, STONE[1] if x < 7 else STONE[2])
        for x in range(6, 12): put(b, x, 11, STONE[3])
        line(b, 7, 14, 11, 14, STONE[3])
    for x in range(3, 15): put(b, x, 21, LEAF[2]); put(b, x, 20, LEAF[1] if x % 2 else None)
    return finish(img, b)


def flowers(seed):
    img = new(16, 10); rnd = random.Random(seed)
    for _ in range(5):
        x, y = rnd.randint(2, 13), rnd.randint(3, 8); c = rnd.choice(["m1", "w", "y2", "b1"])
        put(img, x, y + 1, LEAF[2]); put(img, x, y, c)
    return img


def tile_path(seed):
    img = new(16, 16); rnd = random.Random(seed)
    for y in range(16):
        for x in range(16):
            v = rnd.random(); put(img, x, y, "#8a6a4a" if v < .55 else "#7a5a3c" if v < .85 else "#a8856a")
    for _ in range(3): x, y = rnd.randint(1, 14), rnd.randint(1, 14); put(img, x, y, "#5a6988"); put(img, x + 1, y, "#8b9bb4")
    return img


def tile_path_edge(seed):
    """grass top half fading into dirt bottom half (rotate in TileMap for the other sides)."""
    img = tile_path(seed); rnd = random.Random(seed + 9)
    for x in range(16):
        h = 6 + rnd.randint(-1, 2)
        for y in range(h): put(img, x, y, ["#3e8948", "#63c74d", "#265c42"][(x + y + seed) % 3])
    return img


# ------------------------------------------------------------------ pickups
def gem(size, f):
    """XP gem: small (blue), medium (green), large (red)."""
    col = {8: ["#e8f8ff", "#2ce8f5", "#0099db", "#124e89"], 10: ["#eaffd8", "#a2e05a", "#3e8948", "#1d4535"],
           12: ["#ffe0e0", "#ff7a7a", "#e43b44", "#a22633"]}[size]
    S = size; img = new(S + 4, S + 6); cx = (S + 4) / 2; top = 1 + [0, -1, -1, 0][f]
    for y in range(S):
        w = (y + 1) * .5 if y < S / 2 else (S - y) * .5
        for x in range(int(cx - w), int(cx + w) + 1):
            c = col[1] if x < cx - .5 else col[2]
            if y < S / 2 and x < cx: c = col[0] if x < cx - w / 2 else col[1]
            put(img, x, y + top, c)
    if f == 1: put(img, cx - 1, top + 2, "w")                       # twinkle
    img = outline(img, col[3])
    for x in range(int(cx - 2), int(cx + 2)): put(img, x, S + 4, "k", 60)
    return img


def coin(f, big=False):
    S = 12 if big else 8; img = new(S + 2, S + 4)
    w = [S / 2, S / 3, 1, S / 3][f]
    ramp = ["#fee761", "#feae34", "#c27a1a"] if not big else ["#f5a3c7", "#b55088", "#68386c"]
    for y in range(S):
        for x in range(S + 2):
            if ((x + .5 - (S + 2) / 2) / max(w, .6)) ** 2 + ((y + .5 - S / 2) / (S / 2)) ** 2 <= 1:
                put(img, x, y + 1, ramp[0] if x < (S + 2) / 2 - w / 3 else ramp[1])
    if f == 0:
        if big:                                                     # boss coin: skull mark
            for x, y in ((5, 4), (8, 4), (6, 7), (7, 7)): put(img, x, y + 1, ramp[2])
        else:
            put(img, (S + 2) // 2, S // 2, ramp[2]); put(img, (S + 2) // 2, S // 2 + 1, ramp[2])
    return outline(img, "#5a3a10" if not big else "#3c2147")


def material(f):
    """crafting material: a glowing rune-stone chunk."""
    img = new(12, 12)
    poly(img, [(2, 8), (4, 3), (8, 2), (10, 6), (8, 10), (4, 10)], "s3")
    poly(img, [(4, 4), (8, 3), (9, 6), (6, 6)], "s2")
    glow = ["b1", "w", "b1", "b2"][f]
    for x, y in ((5, 6), (6, 7), (7, 6), (6, 5)): put(img, x, y, glow)
    return outline(img)


def heal(f):
    """a roast leg: classic survivor-genre healing pickup."""
    img = new(14, 12); bob = [0, -1, -1, 0][f]
    blob(img, 8, 6 + bob, 4.5, 3.5, ["#f2c48a", "#c27a3a", "#8a4a1a"])
    for x, y in ((3, 8), (2, 9), (1, 9), (1, 10), (2, 10)): put(img, x, y + bob, "s0")
    put(img, 7, 4 + bob, "#fff2c8")
    return outline(img)


PROPS = {"prop_oak": oak, "prop_dead_tree": dead_tree, "prop_bush": bush, "prop_rock_large": lambda: rock(True),
         "prop_rock_small": lambda: rock(False), "prop_pillar": lambda: pillar(False), "prop_pillar_broken": lambda: pillar(True),
         "prop_ruin_wall": ruin_wall, "prop_fence": fence, "prop_haystack": haystack, "prop_pumpkins": pumpkins,
         "prop_grave": lambda: gravestone(False), "prop_grave_cross": lambda: gravestone(True),
         "prop_flowers_0": lambda: flowers(1), "prop_flowers_1": lambda: flowers(2)}
PICKUPS = {"pickup_xp_small": lambda f: gem(8, f), "pickup_xp_medium": lambda f: gem(10, f), "pickup_xp_large": lambda f: gem(12, f),
           "pickup_coin": lambda f: coin(f), "pickup_boss_coin": lambda f: coin(f, True), "pickup_material": material, "pickup_heal": heal}


def build_decor():
    S, A = {}, {}
    for k, fn in PROPS.items(): S[k] = fn()
    for i in range(4): S[f"tile_path_{i}"] = tile_path(i); S[f"tile_path_edge_{i}"] = tile_path_edge(i)
    for k, fn in PICKUPS.items():
        names = []
        for f in range(4): n = f"{k}_{f}"; S[n] = fn(f); names.append(n)
        A[k] = dict(frames=names, ms=[140, 120, 120, 140], loop=True)
    return S, A


if __name__ == "__main__":
    from PIL import Image
    S, A = build_decor()
    bg = Image.new("RGBA", (300, 200), (74, 120, 70, 255))
    x, base = 4, 66
    for k in PROPS:
        im = S[k]
        if x + im.width > 296: x, base = 4, base + 60
        bg.alpha_composite(im, (x, base - im.height)); x += im.width + 3
    for i in range(4): bg.alpha_composite(S[f"tile_path_{i}"], (4 + i * 16, 140)); bg.alpha_composite(S[f"tile_path_edge_{i}"], (4 + i * 16, 156))
    for r, k in enumerate(PICKUPS):
        for f in range(4): bg.alpha_composite(S[f"{k}_{f}"], (80 + f * 16 + (r % 3) * 72, 140 + (r // 3) * 18))
    bg.resize((bg.width * 3, bg.height * 3), Image.NEAREST).save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/decor.png")
