"""Small ground details that make zones read as places (no collision, scattered by the world map).

Ruins:     prop_rubble (26x12), prop_bricks (18x10), prop_moss_tuft (14x8), prop_ivy_stone (20x14)
Graveyard: prop_bones (20x10), prop_skull (10x9), prop_candles (14x16), prop_dead_flowers (14x10), prop_coffin_lid (22x12)
Farm:      prop_sack (14x16), prop_bucket (10x11), prop_crate (18x18), prop_wheat (16x14)
Forest:    prop_leaves (20x10), prop_fern (22x16), prop_stump (20x16), prop_twigs (16x8)
Meadow:    prop_pebbles (12x7), prop_daisies (14x8)
All stand on their bottom-centre pixel, with a soft contact shadow.
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import new, put, outline, line, blob
from decor import ground_shadow, finish, LEAF, BARK, STONE, MOSS

BONE = ["#f4ecd8", "#d8cfb4", "#a89c80", "#6e6450"]
WOOD = ["#c28a55", "#9a6436", "#6e4320", "#4a2c14"]
CLOTH = ["#d8c49a", "#b8a070", "#8a7448", "#5a4a2c"]
WAX = ["#fff6dc", "#efe0b0", "#c8b480"]
FLAME = ["#fff6c0", "#fee761", "#feae34"]


def rubble():
    img = new(26, 12); ground_shadow(img, 13, 10, 12, 2, 110); b = new(26, 12); rnd = random.Random(1)
    for k, (cx, cy, r) in enumerate(((7, 7, 3.6), (14, 6, 4.2), (20, 8, 3), (11, 9, 2.4), (17, 9, 2.2))):
        blob(b, cx, cy, r, r * .8, STONE[:4])
        put(b, cx - 1, cy - 1, STONE[0])
    return finish(img, b)


def bricks():
    img = new(18, 10); ground_shadow(img, 9, 8, 8, 2, 110); b = new(18, 10)
    for x0, y0, w in ((1, 5, 7), (9, 6, 7), (5, 2, 7)):
        for y in range(y0, y0 + 3):
            for x in range(x0, x0 + w): put(b, x, y, "#b06a4a" if y == y0 else "#8a4a32")
        put(b, x0 + 2, y0 + 1, "#5a2e20")
    return finish(img, b)


def moss_tuft():
    img = new(14, 8); b = new(14, 8)
    for k in range(9):
        x = 2 + k * 1.2
        for d in range(2 + k % 3): put(b, x, 7 - d, MOSS[0] if d else MOSS[1])
    blob(b, 7, 6, 5, 1.6, ["#3e8948", "#2a5d34"])
    return finish(img, b)


def ivy_stone():
    img = new(20, 14); ground_shadow(img, 10, 12, 9, 2, 110); b = new(20, 14)
    blob(b, 10, 8, 8, 5, STONE[:4])
    for k in range(7): put(b, 4 + k * 2, 4 + (k * 3) % 5, LEAF[1 + k % 2]); put(b, 5 + k * 2, 5 + (k * 3) % 5, LEAF[3])
    return finish(img, b)


def bones():
    img = new(20, 10); b = new(20, 10)
    for (x0, y0, x1, y1) in ((2, 7, 11, 5), (8, 8, 17, 8)):
        line(b, x0, y0, x1, y1, BONE[1]); line(b, x0, y0 + 1, x1, y1 + 1, BONE[2])
        for (x, y) in ((x0, y0), (x1, y1)): blob(b, x, y, 1.6, 1.4, BONE[:3])
    blob(b, 15, 4, 2.6, 2.2, BONE[:3]); put(b, 14, 4, "#1b1626"); put(b, 16, 4, "#1b1626")
    return finish(img, b)


def skull():
    img = new(10, 9); ground_shadow(img, 5, 7, 4, 1, 110); b = new(10, 9)
    blob(b, 5, 4, 3.6, 3.2, BONE[:3])
    put(b, 4, 4, "#1b1626"); put(b, 6, 4, "#1b1626"); put(b, 5, 6, "#1b1626")
    for x in (4, 5, 6): put(b, x, 7, BONE[2] if x % 2 else BONE[1])
    return finish(img, b)


def candles():
    img = new(14, 16); ground_shadow(img, 7, 14, 6, 1, 110); b = new(14, 16)
    for x0, h in ((3, 7), (7, 10), (10, 5)):
        for y in range(15 - h, 15):
            put(b, x0, y, WAX[0] if y < 15 - h + 2 else WAX[1]); put(b, x0 + 1, y, WAX[2])
        put(b, x0, 15 - h - 1, "#3a2c1e")
        put(b, x0, 15 - h - 2, FLAME[1]); put(b, x0, 15 - h - 3, FLAME[0])
    out = finish(img, b)
    for x0, h in ((3, 7), (7, 10), (10, 5)):                       # glow on top of the outline
        put(out, x0 + 1, 15 - h - 3, FLAME[2], 140)
    return out


def dead_flowers():
    img = new(14, 10); b = new(14, 10)
    for k, x in enumerate((3, 6, 9, 11)):
        line(b, 7, 9, x, 3 + k % 2, "#6a5a3a")
        put(b, x, 2 + k % 2, "#8a4a5a"); put(b, x + 1, 3 + k % 2, "#6a3048")
    for x in range(5, 10): put(b, x, 9, "#5a4a2c")
    return finish(img, b)


def coffin_lid():
    img = new(22, 12); ground_shadow(img, 11, 10, 10, 2, 110); b = new(22, 12)
    for x in range(2, 20):
        w = 3 if x < 6 or x > 16 else 4
        for y in range(6 - w, 6 + w): put(b, x, y, WOOD[2] if y < 6 else WOOD[3])
    line(b, 8, 3, 8, 8, WOOD[1]); line(b, 6, 5, 10, 5, WOOD[1])
    return finish(img, b)


def sack():
    img = new(14, 16); ground_shadow(img, 7, 14, 6, 2, 110); b = new(14, 16)
    blob(b, 7, 10, 5.5, 5, CLOTH[:4])
    for y in range(2, 6):
        for x in range(5, 9): put(b, x, y, CLOTH[1] if x < 7 else CLOTH[2])
    for x in range(4, 10): put(b, x, 5, "#6a4a2a")                   # tied rope
    put(b, 5, 10, CLOTH[0]); put(b, 6, 9, CLOTH[0])
    return finish(img, b)


def bucket():
    img = new(10, 11); ground_shadow(img, 5, 9, 4, 1, 110); b = new(10, 11)
    for y in range(3, 10):
        w = 3 if y < 6 else 2.6
        for x in range(int(5 - w), int(5 + w) + 1): put(b, x, y, WOOD[1] if x < 5 else WOOD[2])
    for x in range(2, 9): put(b, x, 4, "s2"); put(b, x, 8, "s2")
    for x in range(3, 8): put(b, x, 3, "#3a72a8")                    # water inside
    line(b, 2, 3, 5, 0, "s1"); line(b, 5, 0, 8, 3, "s1")             # handle
    return finish(img, b)


def crate():
    img = new(18, 18); ground_shadow(img, 9, 16, 8, 2, 110); b = new(18, 18)
    for y in range(4, 16):
        for x in range(2, 16): put(b, x, y, WOOD[1] if y > 5 else WOOD[0])
    for x in range(2, 16): put(b, x, 4, WOOD[0]); put(b, x, 9, WOOD[2]); put(b, x, 15, WOOD[3])
    line(b, 3, 6, 14, 14, WOOD[2]); line(b, 3, 14, 14, 6, WOOD[2])
    return finish(img, b)


def wheat():
    img = new(16, 14); b = new(16, 14)
    for k, x in enumerate(range(2, 15, 2)):
        h = 8 + k % 3
        line(b, x, 13, x + (k % 2), 13 - h, "#c4a23c")
        put(b, x + (k % 2), 13 - h, "#fee761"); put(b, x + (k % 2), 14 - h, "#e8c450")
    return finish(img, b)


def leaves():
    img = new(20, 10); b = new(20, 10); rnd = random.Random(3)
    for k in range(9):
        x, y = rnd.randint(2, 17), rnd.randint(3, 8)
        c = rnd.choice(["#c86a2a", "#a84a24", "#d8a040", "#7a5a2a"])
        put(b, x, y, c); put(b, x + 1, y, c); put(b, x, y - 1, "#5a3a1a")
    return b


def fern():
    """five arching fronds from one base, small leaflets along each."""
    img = new(22, 16); ground_shadow(img, 11, 14, 8, 2, 90); b = new(22, 16)
    for tip_x, tip_y in ((1, 9), (4, 3), (11, 1), (18, 3), (21, 9)):
        bx, by = 11, 15
        cx, cy = (bx + tip_x) / 2, min(by, tip_y) - 2                  # control point lifts the arch
        for i in range(13):
            t = i / 12
            x = (1 - t) ** 2 * bx + 2 * (1 - t) * t * cx + t * t * tip_x
            y = (1 - t) ** 2 * by + 2 * (1 - t) * t * cy + t * t * tip_y
            put(b, x, y, LEAF[2] if t < .6 else LEAF[1])
            if 2 < i < 12 and i % 2 == 0:                              # leaflets either side
                put(b, x, y - 1, LEAF[1]); put(b, x + (1 if tip_x > bx else -1), y + 1, LEAF[3])
    return finish(img, b)


def stump():
    img = new(20, 16); ground_shadow(img, 10, 14, 9, 2, 110); b = new(20, 16)
    for y in range(6, 15):
        for x in range(4, 16): put(b, x, y, BARK[1] if x < 9 else BARK[2])
    blob(b, 10, 6, 6, 2.6, ["#e0c08a", "#c4a070", "#a07a4a"])            # cut top with rings
    for a in range(0, 360, 30):
        put(b, 10 + math.cos(math.radians(a)) * 3, 6 + math.sin(math.radians(a)) * 1.2, "#8a6a3a")
    put(b, 3, 14, BARK[1]); put(b, 16, 14, BARK[2])                      # roots
    for k in range(3): put(b, 5 + k * 4, 11 + k % 2, MOSS[1])
    return finish(img, b)


def twigs():
    img = new(16, 8); b = new(16, 8)
    line(b, 1, 6, 12, 4, BARK[1]); line(b, 6, 5, 9, 2, BARK[2]); line(b, 4, 7, 14, 7, BARK[2])
    return b


def pebbles():
    img = new(12, 7); b = new(12, 7)
    for cx, cy, r in ((3, 4, 1.8), (7, 5, 1.4), (9, 3, 1.2)):
        blob(b, cx, cy, r, r * .8, STONE[:3])
    return finish(img, b)


def daisies():
    img = new(14, 8); b = new(14, 8)
    for x, y in ((3, 4), (7, 2), (10, 5)):
        line(b, x, 7, x, y + 1, LEAF[2])
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)): put(b, x + dx, y + dy, "#f4f4f4")
        put(b, x, y, "#fee761")
    return b


DETAILS = {
    "prop_rubble": rubble, "prop_bricks": bricks, "prop_moss_tuft": moss_tuft, "prop_ivy_stone": ivy_stone,
    "prop_bones": bones, "prop_skull": skull, "prop_candles": candles, "prop_dead_flowers": dead_flowers, "prop_coffin_lid": coffin_lid,
    "prop_sack": sack, "prop_bucket": bucket, "prop_crate": crate, "prop_wheat": wheat,
    "prop_leaves": leaves, "prop_fern": fern, "prop_stump": stump, "prop_twigs": twigs,
    "prop_pebbles": pebbles, "prop_daisies": daisies,
}


def build_details():
    return {k: fn() for k, fn in DETAILS.items()}, {}
