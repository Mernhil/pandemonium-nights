"""Ember Street (District 1): city ground, roofs, shopfronts, street props.

Drawn at normal brightness: the run darkens the map (night tint) and lights come from neon, lamps and fire.
Ground terrain uses the same corner rule as the meadow (see world.py), with asphalt as the base:
  terrain_city_<mat>  96x64 atlas (16 corner tiles + solid columns) for sidewalk, alley, plaza, lot, scorched, worn
  terrain_city_puddle 48x256 animated (row = tile index, 3 frames), walkable
  city_roof           48x48: row 0 roof top edge (left, mid, right), row 1 roof sides + middle, row 2 middle variants
Shopfronts (32x48, feet at the bottom middle) sit along the south side of each building block:
  facade_club, facade_bar, facade_shop, facade_boarded, facade_graffiti, facade_hotel, facade_pawn, facade_wall
Props (feet = bottom middle): prop_car_wreck_0..2, prop_car_burning (anim), prop_street_lamp, prop_lamp_broken,
  prop_neon_sign (anim), prop_dumpster, prop_fire_barrel (anim), prop_barrier, prop_trash_bags, prop_hydrant,
  prop_bench_city, prop_manhole, prop_bus_burnt, prop_fountain_broken, prop_velvet_rope, prop_parking_line,
  prop_ac_unit, prop_roof_vent, prop_water_tank, prop_cone, prop_newspaper, prop_crate_city, prop_puddle_glint
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import new, put, outline, line, blob, poly, rgba
from world import corner_weight
from decor import ground_shadow

NEON_PINK = ["#ffe0f0", "#ff5fb4", "#c22a7a"]
NEON_RED = ["#ffd6d0", "#ff3b4a", "#9a1830"]
NEON_CYAN = ["#e0ffff", "#3fe0f0", "#1a8aa0"]
NEON_GOLD = ["#fff4c0", "#ffc040", "#b07010"]
BRICK = ["#5a3a3e", "#4a2e33", "#3a2329", "#6b464a"]
CONCRETE = ["#6a6670", "#56525c", "#45414b", "#7c7882"]
METAL = ["#9aa0ac", "#6c7280", "#474c58", "#2e323c"]


# ---------------------------------------------------------------- ground fills (16x16, tileable)
def fill(base, specks, n, seed, extra=None):
    img = new(16, 16); rnd = random.Random(seed)
    for y in range(16):
        for x in range(16): put(img, x, y, base)
    for _ in range(n):
        put(img, rnd.randrange(16), rnd.randrange(16), rnd.choice(specks))
    if extra: extra(img, rnd)
    return img


def asphalt(s):
    def crack(img, rnd):
        if s % 4 == 1:
            x, y = rnd.randrange(3, 12), rnd.randrange(3, 12)
            for k in range(5): put(img, x + k, y + (k // 2) * (1 if s % 2 else -1), "#24262e")
        if s % 4 == 3:
            put(img, rnd.randrange(16), rnd.randrange(16), "#6a6d78")          # a stray pebble catching light
    return fill("#383b46", ["#33353f", "#40434f", "#2f313a", "#444754"], 30, 300 + s, crack)


def asphalt_worn(s):
    return fill("#2d2f38", ["#282a32", "#34363f", "#25272e"], 26, 320 + s)


def sidewalk(s):
    def slabs(img, rnd):
        for k in range(16):
            put(img, k, 7, "#55525a"); put(img, 7 if (k // 8) % 2 == 0 else 15, k, "#55525a")
            put(img, k, 8, "#8e8b92"); put(img, 0 if (k // 8) % 2 == 0 else 8, k, "#8e8b92")
        if s % 2: put(img, rnd.randrange(1, 6), rnd.randrange(10, 14), "#5e5b63"); put(img, rnd.randrange(9, 14), rnd.randrange(1, 6), "#5e5b63")
        if s == 3:                                                             # gum spot
            put(img, 11, 11, "#4a474f"); put(img, 12, 11, "#4a474f")
    return fill("#7b7880", ["#75727a", "#827f87", "#6f6c74"], 22, 340 + s, slabs)


def alley(s):
    def bricks(img, rnd):
        for y in range(16):
            for x in range(16):
                row = y // 4; off = 4 if row % 2 else 0
                if y % 4 == 3 or (x + off) % 8 == 7: put(img, x, y, "#2a1f22")
                elif y % 4 == 0: put(img, x, y, "#5a4446")
        for _ in range(3): put(img, rnd.randrange(16), rnd.randrange(16), "#6d3a2a")
    return fill("#47353a", ["#4f3b40", "#3e2e33"], 18, 360 + s, bricks)


def plaza(s):
    def tiles(img, rnd):
        for y in range(16):
            for x in range(16):
                c = ((x // 8) + (y // 8)) % 2
                put(img, x, y, "#6a5a70" if c else "#584a60")
                if x % 8 == 0 or y % 8 == 0: put(img, x, y, "#3e3346")
                elif x % 8 == 1 or y % 8 == 1: put(img, x, y, "#7c6c82" if c else "#685a6e")
        if s % 3 == 1:
            x, y = rnd.randrange(2, 14), rnd.randrange(2, 14); line(img, x, y, x + 3, y + 2, "#2e2636")
    return fill("#5e5064", [], 0, 380 + s, tiles)


def lot(s):
    def paint(img, rnd):
        for _ in range(4): put(img, rnd.randrange(16), rnd.randrange(16), "#a8a8b0")
        if s % 2 == 0:
            for _ in range(2):
                x, y = rnd.randrange(14), rnd.randrange(14); put(img, x, y, "#22242a"); put(img, x + 1, y, "#22242a")  # oil stain
    return fill("#43454f", ["#3e404a", "#4a4c57", "#393b44"], 28, 400 + s, paint)


def scorched(s):
    def embers(img, rnd):
        for _ in range(3): put(img, rnd.randrange(16), rnd.randrange(16), rnd.choice(["#7a2a18", "#a8401c"]))
        for _ in range(6): put(img, rnd.randrange(16), rnd.randrange(16), "#3a3236")
    return fill("#221d21", ["#1a1619", "#2a2428", "#141114"], 34, 420 + s, embers)


def puddle(frame, s=0):
    img = new(16, 16); rnd = random.Random(440 + s)
    for y in range(16):
        for x in range(16):
            put(img, x, y, "#1c2234" if (x + y + frame) % 7 else "#222a40")
    for k in range(3):                                                      # neon reflections drifting
        x = (rnd.randrange(16) + frame * 2) % 16; y = rnd.randrange(16)
        col = rnd.choice(["#ff5fb4", "#3fe0f0", "#ff3b4a"])
        put(img, x, y, col, 170); put(img, (x + 1) % 16, y, col, 110)
    put(img, (5 + frame * 3) % 16, (9 + frame) % 16, "#e8edf4", 160)        # rain ring
    return img


FILLS = {"asphalt": asphalt, "worn": asphalt_worn, "sidewalk": sidewalk, "alley": alley, "plaza": plaza,
         "lot": lot, "scorched": scorched}
CITY_TERRAINS = ["worn", "sidewalk", "alley", "plaza", "lot", "scorched"]
RIM = {"worn": None, "sidewalk": "#b4b0b8", "alley": "#1f1719", "plaza": "#3e3346", "lot": None, "scorched": "#141114"}


def terrain_atlas(mat):
    """96x64: 16 corner tiles in cols 0-3; col 4 = 4 solid material variants, col 5 = 4 solid asphalt variants."""
    atlas = new(96, 64)
    for i in range(4):
        atlas.alpha_composite(FILLS[mat](i), (64, i * 16)); atlas.alpha_composite(asphalt(i), (80, i * 16))
    for idx in range(16):
        g = asphalt(idx % 4); m = FILLS[mat](idx % 4); tile = new(16, 16)
        W = [[corner_weight(idx, x, y, idx * 3 + len(mat)) for x in range(16)] for y in range(16)]
        for y in range(16):
            for x in range(16):
                tile.putpixel((x, y), (m if W[y][x] > .5 else g).getpixel((x, y)))
        rim = RIM.get(mat)
        for y in range(16):
            for x in range(16):
                w = W[y][x]
                if mat in ("worn", "scorched", "lot") and .42 < w <= .58 and (x + y) % 2:   # dithered soft edge
                    tile.putpixel((x, y), m.getpixel((x, y)) if w <= .5 else g.getpixel((x, y)))
                elif rim and .5 < w <= .57:
                    put(tile, x, y, rim)                                          # curb top
                elif mat == "sidewalk" and .45 < w <= .5:
                    put(tile, x, y, "#2a2b33")                                    # curb shadow on the road
        atlas.alpha_composite(tile, ((idx % 4) * 16, (idx // 4) * 16))
    return atlas


def puddle_atlas():
    atlas = new(48, 256)
    for idx in range(16):
        for f in range(3):
            g = asphalt(idx % 4); w = puddle(f, idx); tile = new(16, 16)
            for y in range(16):
                for x in range(16):
                    k = corner_weight(idx, x, y, idx * 5)
                    if k > .55: tile.putpixel((x, y), w.getpixel((x, y)))
                    elif k > .49: put(tile, x, y, "#2a3046")
                    else: tile.putpixel((x, y), g.getpixel((x, y)))
            atlas.alpha_composite(tile, (f * 16, idx * 16))
    return atlas


# ---------------------------------------------------------------- roofs (48x48 atlas)
def roof_cell(kind, s):
    """Flat city roof (look pass 2 Dec 2026): gravel membrane with panel seams, a lit parapet on the
    edges, and centre variants (tar seam, a skylight glowing warm, a puddle catching pink neon)."""
    img = new(16, 16); rnd = random.Random(500 + s + len(kind))
    for y in range(16):
        for x in range(16):
            put(img, x, y, "#37313f" if (x * 3 + y * 5 + s) % 11 else "#302b38")
    for _ in range(14): put(img, rnd.randrange(16), rnd.randrange(16), rnd.choice(["#433c4c", "#2a2531", "#3d3646"]))
    for x in range(16): put(img, x, 15, "#322c3a")                         # membrane panel seams
    for y in range(16): put(img, 15, y, "#322c3a")
    edge_top = kind in ("tl", "t", "tr"); edge_l = kind in ("tl", "l"); edge_r = kind in ("tr", "r")
    if edge_top:
        for x in range(16): put(img, x, 0, "#9a90a8"); put(img, x, 1, "#6e6680"); put(img, x, 2, "#4a4258"); put(img, x, 3, "#221e28")
        for x in range(1, 16, 4): put(img, x, 1, "#b8aec4")                 # parapet caps catching the light
    if edge_l:
        for y in range(16): put(img, 0, y, "#867c96"); put(img, 1, y, "#5a5268"); put(img, 2, y, "#221e28")
    if edge_r:
        for y in range(16): put(img, 15, y, "#4a4256"); put(img, 14, y, "#5a5268"); put(img, 13, y, "#221e28")
    if kind == "c" and s == 0:                                              # tar seam
        for x in range(16): put(img, x, 8, "#211d27"); put(img, x, 9, "#3f3848")
    if kind == "c" and s == 1:                                              # skylight with a warm glow
        for y in range(5, 11):
            for x in range(4, 12): put(img, x, y, "#5a5268" if x in (4, 11) or y in (5, 10) else "#ffc070" if (x + y) % 3 else "#ffe0a0")
        for x in range(5, 11): put(img, x, 8, "#5a5268")
    if kind == "c" and s == 2:                                              # puddle with a pink neon glint
        for x in range(4, 12): put(img, x, 6, "#2a2f48"); put(img, x - 1, 7, "#2a2f48"); put(img, x + 1, 8, "#262a40")
        put(img, 6, 7, "#ff5fb4"); put(img, 7, 7, "#ff8ad0"); put(img, 9, 8, "#c22a7a")
    return img


def roof_atlas():
    atlas = new(48, 48)
    for col, kind in enumerate(("tl", "t", "tr")): atlas.alpha_composite(roof_cell(kind, 0), (col * 16, 0))
    for col, kind in enumerate(("l", "c", "r")): atlas.alpha_composite(roof_cell(kind, 3 if kind == "c" else 0), (col * 16, 16))
    for col in range(3): atlas.alpha_composite(roof_cell("c", col), (col * 16, 32))
    return atlas


# ---------------------------------------------------------------- shopfronts (32x48)
def wall(img, kind, seed):
    rnd = random.Random(seed)
    if kind == "brick":
        for y in range(4, 46):
            for x in range(32):
                row = y // 3; off = 3 if row % 2 else 0
                mortar = y % 3 == 2 or (x + off) % 6 == 5
                put(img, x, y, "#2a1d21" if mortar else BRICK[(x // 6 + row) % 2] if rnd.random() > .08 else BRICK[3])
    else:
        for y in range(4, 46):
            for x in range(32):
                put(img, x, y, CONCRETE[1] if (x + y * 3) % 13 else CONCRETE[2])
                if y % 12 == 0: put(img, x, y, CONCRETE[2])
    for x in range(32):                                                     # cornice and base
        put(img, x, 0, "#8a8296"); put(img, x, 1, "#6a6276"); put(img, x, 2, "#4a4456"); put(img, x, 3, "#1e1b23")
        put(img, x, 46, "#2a2730"); put(img, x, 47, "#1b1626")


def neon_text(img, x0, y0, strokes, cols, glow=True):
    """strokes: list of (x0, y0, x1, y1) segments relative to (x0, y0)."""
    pts = []
    for a, b, c, d in strokes:
        n = int(max(abs(c - a), abs(d - b))) + 1
        for i in range(n + 1):
            pts.append((round(x0 + a + (c - a) * i / n), round(y0 + b + (d - b) * i / n)))
    if glow:
        for x, y in pts:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): put(img, x + dx, y + dy, cols[1], 90)
    for x, y in pts: put(img, x, y, cols[1])
    for x, y in pts[::3]: put(img, x, y, cols[0])


def window(img, x, y, w, h, glow, seed):
    rnd = random.Random(seed)
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            edge = xx in (x, x + w - 1) or yy in (y, y + h - 1)
            put(img, xx, yy, "#1b1626" if edge else glow[2] if (xx + yy) % 5 else glow[1])
    for yy in range(y + 1, y + h - 1): put(img, x + 1, yy, glow[0], 120)
    if rnd.random() < .6:                                                   # a silhouette inside
        sx = x + rnd.randrange(2, max(3, w - 3))
        for yy in range(y + h - 5, y + h - 1): put(img, sx, yy, "#1b1626"); put(img, sx + 1, yy, "#1b1626")
        put(img, sx, y + h - 6, "#1b1626")


def door(img, x, y, w, h, col="#1e1820", handle="#ffc040"):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            put(img, xx, yy, "#120e14" if xx in (x, x + w - 1) or yy == y else col)
    put(img, x + w - 3, y + h // 2, handle)


def graffiti(img, x0, y0, seed, w=20):
    rnd = random.Random(seed)
    cols = rnd.choice([["#3fe0f0", "#1a8aa0"], ["#ff6b3d", "#a83a1a"], ["#b4ff5a", "#5a9a2a"], ["#ff5fb4", "#9a2a6a"]])
    x = x0
    while x < x0 + w:                                                       # bubbly letters
        h = rnd.randrange(5, 8)
        for yy in range(y0 + 8 - h, y0 + 8):
            put(img, x, yy, cols[1]); put(img, x + 1, yy, cols[0]); put(img, x + 2, yy, cols[1])
        put(img, x + 1, y0 + 8 - h - 1, "#ffffff")
        x += 4
    for xx in range(x0 - 1, x + 1, 2): put(img, xx, y0 + 9, cols[1], 160)    # drips


def facade(kind):
    img = new(32, 48); seed = len(kind) * 31
    wall(img, "concrete" if kind in ("shop", "pawn", "wall") else "brick", seed)
    if kind == "club":
        for x in range(4, 28): put(img, x, 22, "#3a1e30"); put(img, x, 23, "#2a1424")         # awning
        door(img, 10, 26, 12, 20, "#24141e")
        put(img, 15, 27, "#120e14"); put(img, 16, 27, "#120e14")
        for y in range(28, 46): put(img, 16, y, "#120e14")
        neon_text(img, 6, 8, [(0, 0, 0, 8), (0, 0, 3, 0), (0, 8, 3, 8), (5, 0, 5, 8), (5, 8, 8, 8),      # C L
                              (10, 0, 10, 8), (10, 8, 13, 8), (13, 0, 13, 8),                          # U
                              (15, 0, 15, 8), (15, 0, 18, 1), (18, 1, 18, 3), (15, 4, 18, 4), (18, 4, 19, 7), (15, 8, 19, 7)], NEON_PINK)  # B
        for y in range(6, 19, 3): put(img, 2, y, NEON_PINK[1]); put(img, 29, y, NEON_PINK[1])         # bulbs
    elif kind == "bar":
        window(img, 3, 22, 16, 14, NEON_RED, seed)
        door(img, 21, 26, 9, 20)
        neon_text(img, 6, 8, [(0, 0, 8, 0), (0, 0, 4, 5), (8, 0, 4, 5), (4, 5, 4, 10), (1, 10, 7, 10)], NEON_RED)  # glass
        put(img, 6, 9, NEON_GOLD[1]); put(img, 22, 10, NEON_RED[1])
    elif kind == "shop":
        for y in range(18, 46):                                             # roll-down shutter
            for x in range(3, 29): put(img, x, y, METAL[1] if y % 3 else METAL[2])
        for x in range(3, 29): put(img, x, 17, "#1b1626")
        graffiti(img, 6, 28, seed + 3)
        for x in range(6, 26): put(img, x, 8, "#d8d0a0"); put(img, x, 12, "#d8d0a0")                  # dead sign
        for y in range(8, 13): put(img, 6, y, "#d8d0a0"); put(img, 25, y, "#d8d0a0")
    elif kind == "boarded":
        for wx in (4, 18):
            window(img, wx, 14, 10, 12, ["#4a4050", "#2a2430", "#1a1620"], seed + wx)
            for k in range(3): line(img, wx, 16 + k * 4, wx + 9, 15 + k * 4 + (k % 2) * 2, "#6b4a2e")
        door(img, 12, 32, 8, 14, "#3a2a20", "#7a7a7a")
        for k in range(3): line(img, 12, 34 + k * 4, 19, 35 + k * 4, "#6b4a2e")
    elif kind == "graffiti":
        graffiti(img, 3, 14, seed + 1, 24)
        graffiti(img, 8, 28, seed + 9, 16)
        for y in range(36, 46): put(img, 26, y, METAL[2]); put(img, 27, y, METAL[1])                   # pipe
    elif kind == "hotel":
        for y in range(6, 40):                                              # vertical neon strip
            put(img, 26, y, NEON_CYAN[2]); put(img, 27, y, NEON_CYAN[1]); put(img, 28, y, NEON_CYAN[2])
        for y in (9, 15, 21, 27, 33): put(img, 27, y, NEON_CYAN[0]); put(img, 26, y + 1, NEON_CYAN[0])
        for wx, wy in ((3, 8), (13, 8), (3, 20), (13, 20)):
            window(img, wx, wy, 8, 8, NEON_GOLD if (wx + wy) % 3 else ["#4a4050", "#2a2430", "#1a1620"], seed + wx + wy)
        door(img, 6, 32, 12, 14, "#2a1e18")
    elif kind == "pawn":
        window(img, 3, 20, 14, 12, ["#fff4c0", "#c08a30", "#6a4818"], seed)
        for x in range(3, 17, 3):                                           # bars on the window
            for y in range(20, 32): put(img, x, y, "#2a2730")
        door(img, 20, 28, 9, 18, "#2a2430")
        neon_text(img, 6, 6, [(0, 3, 6, 3), (3, 0, 3, 6), (10, 0, 10, 6), (10, 0, 14, 0), (14, 0, 14, 3), (10, 3, 14, 3)], NEON_GOLD)  # +P
    else:  # plain wall with vents
        for vx in (6, 20):
            for y in range(16, 22):
                for x in range(vx, vx + 6): put(img, x, y, METAL[2] if y % 2 else METAL[1])
        for y in range(4, 46): put(img, 15, y, "#3e3a44")
    return img


FACADE_LIGHTS = {  # where each shopfront's light sits (px from the feet) and its colour / radius / energy
    "facade_club": [[0, -36, "#ff5fb4", 70, 1.2]], "facade_bar": [[-6, -18, "#ff3b4a", 56, 1.0], [-6, -38, "#ff3b4a", 40, 0.8]],
    "facade_hotel": [[11, -26, "#3fe0f0", 64, 1.0]], "facade_pawn": [[-6, -18, "#ffc040", 50, 0.8]],
}


# ---------------------------------------------------------------- props
def car(seed, burnt=False, flame=0):
    W, H = 44, 28; img = new(W, H); ground_shadow(img, 22, 24, 20, 3)
    b = new(W, H); rnd = random.Random(seed)
    body = rnd.choice([["#8a2a34", "#6a1e28", "#4a141c"], ["#3a5a8a", "#2a4268", "#1c2c48"], ["#c8c0a0", "#9a927a", "#6a6454"],
                       ["#3a3a44", "#2a2a32", "#1c1c22"]])
    if burnt: body = ["#4a3a36", "#33282a", "#221a1c"]
    for y in range(10, 22):                                                 # lower body
        for x in range(3, 41): put(b, x, y, body[0] if y < 13 else body[1] if y < 19 else body[2])
    for y in range(4, 11):                                                  # cabin
        for x in range(10 + max(0, 10 - y), 34 - max(0, 10 - y) // 2): put(b, x, y, body[1])
    for y in range(5, 10):                                                  # windows
        for x in range(13 + max(0, 9 - y), 31 - max(0, 9 - y) // 2):
            put(b, x, y, "#1b1626" if burnt else "#6a8aa8" if (x + y) % 5 else "#a8c8e0")
    if not burnt and seed % 2: line(b, 15, 6, 20, 9, "#e8edf4")             # crack in the glass
    for wx in (10, 33):                                                     # wheels
        blob(b, wx, 21, 4, 3, ["#3a3a44", "#22222a", "#141418"])
        put(b, wx, 21, "#6c7280")
    put(b, 4, 14, "#ffe8a0" if not burnt else "#3a3030"); put(b, 4, 15, "#ffe8a0" if not burnt else "#3a3030")  # headlight
    put(b, 39, 14, "#ff3b4a" if not burnt else "#3a3030")
    for x in range(3, 41, 2): put(b, x, 13, body[0] if not burnt else "#2a2022")
    if burnt:
        for _ in range(18): put(b, rnd.randrange(4, 40), rnd.randrange(6, 20), rnd.choice(["#1b1626", "#5a4030", "#7a3a20"]))
    img.alpha_composite(outline(b))
    if burnt and flame >= 0:
        fl = new(W, H)
        for k in range(5):
            fx = 12 + k * 5 + ((flame + k) % 3) - 1; top = 1 + ((flame * 3 + k * 5) % 5)
            for y in range(top, 11):
                w = max(0, (y - top) // 3)
                for x in range(fx - w, fx + w + 1):
                    put(fl, x, y, "#fff2a0" if x == fx and y > top + 2 else "#ff9a2a" if abs(x - fx) < w else "#e8401c")
        img.alpha_composite(fl)
    return img


def street_lamp(broken=False):
    W, H = 14, 44; img = new(W, H); ground_shadow(img, 7, 41, 5, 2)
    b = new(W, H)
    for y in range(6, 42): put(b, 6, y, METAL[1]); put(b, 7, y, METAL[2])
    for x in range(4, 10): put(b, x, 41, METAL[2]); put(b, x, 40, METAL[1])
    if broken:
        line(b, 7, 6, 11, 10, METAL[1])
        for x in range(9, 13): put(b, x, 10, "#3a3a44")
    else:
        for x in range(2, 12): put(b, x, 5, METAL[1]); put(b, x, 4, METAL[0])
        for x in range(3, 11): put(b, x, 6, "#ffe8a0"); put(b, x, 7, "#fff4c8")
    img.alpha_composite(outline(b))
    return img


def neon_sign(frame):
    W, H = 20, 36; img = new(W, H); ground_shadow(img, 10, 33, 6, 2)
    b = new(W, H)
    for y in range(16, 34): put(b, 9, y, METAL[2]); put(b, 10, y, METAL[1])
    for y in range(2, 16):
        for x in range(2, 18): put(b, x, y, "#1e1822")
    img.alpha_composite(outline(b))
    on = frame != 2
    cols = NEON_PINK if on else ["#6a3a50", "#5a2a44", "#3a1a2c"]
    neon_text(img, 4, 5, [(0, 0, 0, 7), (0, 0, 5, 7), (5, 0, 5, 7), (8, 0, 8, 7), (8, 0, 11, 0), (8, 7, 11, 7), (8, 3, 10, 3)], cols, on)  # NE
    return img


def dumpster():
    W, H = 28, 22; img = new(W, H); ground_shadow(img, 14, 19, 13, 3)
    b = new(W, H)
    for y in range(6, 20):
        for x in range(2, 26): put(b, x, y, "#2f5a3a" if y > 8 else "#3e7048")
    for x in range(1, 27): put(b, x, 5, "#24402c"); put(b, x, 4, "#3e7048")
    for x in range(4, 24, 5):
        for y in range(9, 19): put(b, x, y, "#24402c")
    for x in range(8, 13): put(b, x, 3, "#d8d0c0"); put(b, x + 6, 2, "#4a4a52")    # trash poking out
    img.alpha_composite(outline(b))
    return img


def fire_barrel(frame):
    W, H = 14, 24; img = new(W, H); ground_shadow(img, 7, 21, 6, 2)
    b = new(W, H)
    for y in range(11, 22):
        for x in range(2, 12): put(b, x, y, "#6a3a2a" if x < 9 else "#4a281c")
    for x in range(2, 12): put(b, x, 14, "#3a1e16"); put(b, x, 19, "#3a1e16"); put(b, x, 11, "#8a5a3a")
    img.alpha_composite(outline(b))
    for k in range(3):
        fx = 4 + k * 3; top = 2 + (frame + k * 2) % 4
        for y in range(top, 12):
            for x in range(fx - 1, fx + 2):
                put(img, x, y, "#fff2a0" if x == fx and y > top + 3 else "#ff9a2a" if y > top + 1 else "#e8401c")
    return img


def barrier():
    W, H = 28, 16; img = new(W, H); ground_shadow(img, 14, 13, 12, 2)
    b = new(W, H)
    for x in range(2, 26):
        for y in range(4, 8): put(b, x, y, "#f0f0f0" if ((x + y) // 4) % 2 else "#e83b3b")
    for lx in (4, 23):
        line(b, lx - 2, 14, lx, 4, "#c8c8d0"); line(b, lx + 2, 14, lx, 4, "#8a8a94")
    put(b, 6, 3, "#ffc040"); put(b, 21, 3, "#ffc040")
    img.alpha_composite(outline(b))
    return img


def trash_bags():
    W, H = 22, 14; img = new(W, H); ground_shadow(img, 11, 11, 10, 2)
    b = new(W, H)
    for cx, cy, r in ((6, 8, 5), (14, 8, 5), (10, 5, 4)):
        blob(b, cx, cy, r, r - 1, ["#4a4a58", "#2e2e38", "#1e1e26"])
    put(b, 10, 1, "#2e2e38"); put(b, 11, 1, "#2e2e38")
    img.alpha_composite(outline(b))
    return img


def hydrant():
    W, H = 10, 16; img = new(W, H); ground_shadow(img, 5, 14, 4, 1)
    b = new(W, H)
    for y in range(4, 14):
        for x in range(2, 8): put(b, x, y, "#e83b3b" if x < 6 else "#a22633")
    for x in range(1, 9): put(b, x, 6, "#a22633")
    for x in range(3, 7): put(b, x, 3, "#ff7a7a")
    img.alpha_composite(outline(b))
    return img


def bench():
    W, H = 28, 16; img = new(W, H); ground_shadow(img, 14, 13, 12, 2)
    b = new(W, H)
    for x in range(2, 26):
        put(b, x, 4, "#6b4a2e"); put(b, x, 5, "#5a3a22"); put(b, x, 9, "#7a5636"); put(b, x, 10, "#5a3a22")
    for lx in (4, 23):
        for y in range(4, 14): put(b, lx, y, METAL[2])
    img.alpha_composite(outline(b))
    return img


def manhole():
    W, H = 18, 10; img = new(W, H)
    blob(img, 9, 5, 8, 4, ["#4a4c58", "#3a3c46", "#2a2c34"])
    for x in range(3, 16, 3): line(img, x, 3, x, 7, "#22242a")
    return img


def bus_burnt():
    W, H = 72, 36; img = new(W, H); ground_shadow(img, 36, 32, 34, 3)
    b = new(W, H); rnd = random.Random(9)
    for y in range(4, 30):
        for x in range(3, 69): put(b, x, y, "#4a3e38" if y < 12 else "#3a302c" if y < 26 else "#2a2220")
    for wx in range(8, 64, 9):                                              # empty windows
        for y in range(7, 14):
            for x in range(wx, wx + 6): put(b, x, y, "#1b1626")
    for _ in range(40): put(b, rnd.randrange(4, 68), rnd.randrange(5, 28), rnd.choice(["#7a3a20", "#1b1626", "#5a4a40", "#a8401c"]))
    for wx in (14, 56): blob(b, wx, 29, 5, 3, ["#22222a", "#141418", "#0a0a0e"])
    img.alpha_composite(outline(b))
    return img


def fountain_broken():
    W, H = 48, 34; img = new(W, H); ground_shadow(img, 24, 29, 22, 4)
    b = new(W, H)
    blob(b, 24, 24, 22, 8, ["#8a8296", "#6a6276", "#4a4456"])
    blob(b, 24, 23, 18, 6, ["#1c2234", "#222a40", "#1c2234"])
    for y in range(6, 22): put(b, 23, y, "#6a6276"); put(b, 24, y, "#8a8296"); put(b, 25, y, "#4a4456")
    blob(b, 24, 7, 6, 3, ["#8a8296", "#6a6276", "#4a4456"])
    line(b, 30, 5, 34, 2, "#6a6276")                                        # broken top
    for x, y in ((14, 22), (30, 25), (20, 26)): put(b, x, y, "#ff5fb4"); put(b, x + 1, y, "#3fe0f0")
    img.alpha_composite(outline(b))
    return img


def velvet_rope():
    W, H = 30, 16; img = new(W, H); ground_shadow(img, 15, 14, 13, 1)
    b = new(W, H)
    for px in (3, 26):
        for y in range(3, 15): put(b, px, y, NEON_GOLD[1] if y < 5 else "#b08a3a")
        put(b, px, 2, NEON_GOLD[0])
    for x in range(3, 27):
        put(b, x, 5 + int(3 * math.sin(math.pi * (x - 3) / 23)), "#a8203a")
        put(b, x, 6 + int(3 * math.sin(math.pi * (x - 3) / 23)), "#7a1428")
    img.alpha_composite(outline(b))
    return img


def parking_line():
    img = new(4, 22)
    for y in range(22):
        for x in range(1, 3): put(img, x, y, "#d8d4dc" if (y + x) % 7 else "#a8a4ac", 220)
    return img


def ac_unit():
    W, H = 18, 16; img = new(W, H)
    b = new(W, H)
    for y in range(3, 14):
        for x in range(2, 16): put(b, x, y, METAL[1] if y > 4 else METAL[0])
    blob(b, 9, 9, 4, 3, [METAL[2], METAL[3], METAL[3]])
    line(b, 6, 9, 12, 9, METAL[1])
    img.alpha_composite(outline(b))
    return img


def roof_vent():
    W, H = 12, 14; img = new(W, H)
    b = new(W, H)
    for y in range(4, 13):
        for x in range(4, 8): put(b, x, y, METAL[1] if x < 6 else METAL[2])
    for x in range(2, 10): put(b, x, 3, METAL[0]); put(b, x, 4, METAL[2])
    img.alpha_composite(outline(b))
    return img


def water_tank():
    W, H = 26, 36; img = new(W, H)
    b = new(W, H)
    for y in range(6, 24):
        for x in range(4, 22): put(b, x, y, "#6b4a2e" if (x % 4) else "#4a3220")
    blob(b, 13, 6, 9, 4, ["#7a5636", "#5a3a22", "#3a2414"])
    for lx in (6, 19):
        for y in range(24, 35): put(b, lx, y, METAL[2])
    line(b, 6, 26, 19, 33, METAL[2]); line(b, 19, 26, 6, 33, METAL[2])
    img.alpha_composite(outline(b))
    return img


def cone():
    W, H = 10, 14; img = new(W, H); ground_shadow(img, 5, 12, 4, 1)
    b = new(W, H)
    for y in range(2, 12):
        w = 1 + (y - 2) // 3
        for x in range(5 - w, 5 + w + 1): put(b, x, y, "#f0f0f0" if y in (6, 7) else "#f77622")
    for x in range(1, 10): put(b, x, 12, "#c85a10")
    img.alpha_composite(outline(b))
    return img


def newspaper():
    img = new(12, 8)
    poly(img, [(1, 3), (9, 1), (11, 5), (3, 7)], "#c8c4b8")
    line(img, 3, 4, 8, 3, "#6a6670"); line(img, 4, 5, 9, 4, "#6a6670")
    return img


def crate():
    W, H = 18, 18; img = new(W, H); ground_shadow(img, 9, 16, 8, 2)
    b = new(W, H)
    for y in range(3, 16):
        for x in range(2, 16): put(b, x, y, "#7a5636" if (x + y) % 6 else "#6b4a2e")
    line(b, 2, 3, 15, 15, "#4a3220"); line(b, 15, 3, 2, 15, "#4a3220")
    img.alpha_composite(outline(b))
    return img


def puddle_glint():
    img = new(20, 8)
    blob(img, 10, 4, 9, 3, ["#2a3046", "#1c2234", "#222a40"])
    put(img, 6, 3, "#ff5fb4", 200); put(img, 7, 3, "#ff5fb4", 140); put(img, 13, 5, "#3fe0f0", 180)
    return img


PROPS = {
    "prop_car_wreck_0": lambda: car(1), "prop_car_wreck_1": lambda: car(2), "prop_car_wreck_2": lambda: car(3, burnt=True, flame=-1),
    "prop_street_lamp": street_lamp, "prop_lamp_broken": lambda: street_lamp(True),
    "prop_dumpster": dumpster, "prop_barrier": barrier, "prop_trash_bags": trash_bags, "prop_hydrant": hydrant,
    "prop_bench_city": bench, "prop_manhole": manhole, "prop_bus_burnt": bus_burnt, "prop_fountain_broken": fountain_broken,
    "prop_velvet_rope": velvet_rope, "prop_parking_line": parking_line, "prop_ac_unit": ac_unit, "prop_roof_vent": roof_vent,
    "prop_water_tank": water_tank, "prop_cone": cone, "prop_newspaper": newspaper, "prop_crate_city": crate,
    "prop_puddle_glint": puddle_glint,
}
FACADES = ["club", "bar", "shop", "boarded", "graffiti", "hotel", "pawn", "wall"]


# ---------------------------------------------------------------- hub: neon casino wall (640x360)
SUIT_SHAPES = {
    "heart": [".XX.XX.", "XXXXXXX", "XXXXXXX", ".XXXXX.", "..XXX..", "...X..."],
    "diamond": ["...X...", "..XXX..", ".XXXXX.", "XXXXXXX", ".XXXXX.", "..XXX..", "...X..."],
    "spade": ["...X...", "..XXX..", ".XXXXX.", "XXXXXXX", "XXXXXXX", "..X.X..", ".XXXXX."],
    "club": ["..XXX..", "..XXX..", "XX.X.XX", "XXXXXXX", "XX.X.XX", "...X...", "..XXX.."],
}


def neon_shape(img, rows, x0, y0, k, cols):
    """outline of a pixel shape drawn as a neon tube, scaled k times."""
    H, W = len(rows), len(rows[0])
    filled = lambda x, y: 0 <= y < H and 0 <= x < W and rows[y][x] == "X"
    for y in range(H * k):
        for x in range(W * k):
            if not filled(x // k, y // k): continue
            edge = any(not filled((x + dx) // k if 0 <= x + dx < W * k else -1, (y + dy) // k if 0 <= y + dy < H * k else -1)
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if edge:
                put(img, x0 + x, y0 + y, cols[1])
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): put(img, x0 + x + dx, y0 + y + dy, cols[1], 60)
            elif (x + y) % 9 == 0: put(img, x0 + x, y0 + y, cols[2], 90)
    for y in range(0, H * k, 3):
        for x in range(0, W * k, 5):
            if filled(x // k, y // k): put(img, x0 + x, y0 + y, cols[0], 140)


def hub_bg():
    img = new(640, 360); rnd = random.Random(77)
    for y in range(360):
        for x in range(640):
            if y < 296:                                                        # dark violet brick wall
                row = y // 6; off = 6 if row % 2 else 0
                mortar = y % 6 == 5 or (x + off) % 12 == 11
                base = (0x1e, 0x17, 0x26) if not mortar else (0x12, 0x0e, 0x18)
                v = rnd.randint(-3, 3)
                img.putpixel((x, y), (base[0] + v, base[1] + v, base[2] + v, 255))
            else:                                                              # glossy floor
                t = (y - 296) / 64
                img.putpixel((x, y), (int(0x16 + 10 * t), int(0x12 + 6 * t), int(0x1e + 12 * t), 255))
    for x in range(640): put(img, x, 296, "#3a2e48"); put(img, x, 297, "#2a2236")
    # neon frame round the slot machine (machine at 220..420 x 44..284)
    for (x0, y0, x1, y1, cols) in ((206, 30, 434, 292, NEON_PINK), (212, 36, 428, 286, NEON_CYAN)):
        for x in range(x0, x1 + 1):
            for y in (y0, y1):
                put(img, x, y, cols[1]); put(img, x, y - 1, cols[1], 70); put(img, x, y + 1, cols[1], 70)
                if (x // 4) % 3 == 0: put(img, x, y, cols[0])
        for y in range(y0, y1 + 1):
            for x in (x0, x1):
                put(img, x, y, cols[1]); put(img, x - 1, y, cols[1], 70); put(img, x + 1, y, cols[1], 70)
                if (y // 4) % 3 == 0: put(img, x, y, cols[0])
    for x0, y0, x1, y1, cols in ((206, 30, 434, 292, NEON_PINK),):            # reflections on the floor
        for x in range(x0, x1 + 1, 2): put(img, x, 300 + (x % 7 == 0), cols[1], 70)
    # card suits in neon on the wall, both sides
    for (name, x, y, cols) in (("heart", 60, 40, NEON_RED), ("spade", 120, 60, NEON_CYAN), ("diamond", 520, 40, NEON_PINK),
                               ("club", 570, 66, NEON_GOLD)):
        neon_shape(img, SUIT_SHAPES[name], x, y, 4, cols)
    # light pools under the signs and a few stray lights
    for cx, cy, col in ((74, 300, NEON_RED[1]), (134, 312, NEON_CYAN[1]), (534, 300, NEON_PINK[1]), (584, 312, NEON_GOLD[1]), (320, 304, NEON_PINK[1])):
        for y in range(-4, 5):
            for x in range(-40, 41):
                if (x / 40) ** 2 + (y / 4) ** 2 <= 1 and (x + y) % 2 == 0: put(img, cx + x, cy + y, col, 50)
    return img


# ---------------------------------------------------------------- cloud border (192x96, 2 Dec 2026)
CLOUD_BODY = ["#120a1a", "#1a1024", "#22142e", "#2c1a3a"]


def cloud_bank(seed):
    """A dark cloud bank for the map border, lit pink and dark red from below (the city's neon).
    Many round puffs; each puff's underside catches the light, so the bank reads as lobes.
    Centred sprite; the run rings the map with them and drifts them slowly."""
    W, H = 192, 96; img = new(W, H); rnd = random.Random(900 + seed)
    puffs = []
    for _ in range(26):
        x = rnd.uniform(18, W - 18); edge = min(x - 10, W - 10 - x) / (W / 2)      # taller in the middle
        r = rnd.uniform(9, 15) + 10 * edge
        puffs.append((x, rnd.uniform(H * .62 - 26 * edge, H * .7), r))
    BAY = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
    owner = [[None] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            best = None
            for cx, cy, r in puffs:
                d = ((x - cx) ** 2 + ((y - cy) * 1.2) ** 2) ** .5 / r
                if d <= 1 and (best is None or cy + r * .3 > best[1] + best[2] * .3):   # lower puffs in front
                    best = (cx, cy, r, d)
            owner[y][x] = best
    inside = lambda x, y: 0 <= x < W and 0 <= y < H and owner[y][x] is not None
    hue = rnd.random() * 6.28
    for y in range(H):
        for x in range(W):
            o = owner[y][x]
            if o is None: continue
            cx, cy, r, d = o
            pink = math.sin(x / 21 + hue) > -.15
            below = next((k for k in range(1, 5) if not inside(x, y + k)), 0)
            if below:                                                    # bank's underside: bright neon rim
                col = [None, "#ff8ad0" if pink else "#ff4a5a", "#d0308a" if pink else "#a01a30",
                       "#701650" if pink else "#600e26", "#36123c"][below]
            else:
                t = (y - cy) / r                                         # -1 top .. 1 bottom of the puff
                lit = t + (BAY[y % 4][x % 4] / 16 - .5) * .5
                if d > .86 and t > .2: col = "#5a1846" if pink else "#4a1022"   # each lobe's lower rim
                elif lit > .45: col = "#2e1838"
                elif lit > -.1: col = "#221430"
                elif lit > -.6: col = "#1a1026"
                else: col = "#140c1e"
            put(img, x, y, col)
    for y in range(H):                                                   # dithered soft top edge
        for x in range(W):
            if owner[y][x] is None and inside(x, y + 1) and BAY[y % 4][x % 4] < 8: put(img, x, y, "#140c1e", 180)
    return img


def build_city():
    S, A = {}, {}
    for mat in CITY_TERRAINS: S[f"terrain_city_{mat}"] = terrain_atlas(mat)
    S["terrain_city_puddle"] = puddle_atlas()
    S["tile_city_roof"] = roof_atlas()
    S["hub_bg_neon"] = hub_bg()
    for k in range(4): S[f"prop_cloud_{k}"] = cloud_bank(k)
    for k in FACADES: S[f"facade_{k}"] = facade(k)
    for k, fn in PROPS.items(): S[k] = fn()
    for key, fn, n, ms in (("prop_car_burning", lambda f: car(4, burnt=True, flame=f), 3, [110, 110, 110]),
                           ("prop_fire_barrel", fire_barrel, 4, [100] * 4),
                           ("prop_neon_sign", neon_sign, 4, [400, 900, 70, 500])):
        names = [f"{key}_{f}" for f in range(n)]
        for f, nm in enumerate(names): S[nm] = fn(f)
        A[key] = dict(frames=names, ms=ms, loop=True)
    return S, A


if __name__ == "__main__":
    from PIL import Image
    S, A = build_city()
    bg = Image.new("RGBA", (640, 360), (30, 30, 40, 255))
    # a little street: asphalt, a sidewalk strip with a block of shopfronts and roof above it
    for y in range(0, 360, 16):
        for x in range(0, 640, 16): bg.alpha_composite(asphalt((x // 16 + y // 16) % 4), (x, y))
    roof = S["tile_city_roof"]
    for c in range(12):
        for r in range(3):
            col = 0 if c == 0 else 2 if c == 11 else 1
            src = (col * 16, 0 if r == 0 else 16 if r == 1 else 32)
            bg.alpha_composite(roof.crop((src[0], src[1], src[0] + 16, src[1] + 16)), (16 + c * 16, 16 + r * 16))
    for i, k in enumerate(["club", "bar", "shop", "hotel", "boarded", "pawn"]):
        bg.alpha_composite(S[f"facade_{k}"], (16 + i * 32, 64))
    for x in range(0, 640, 16): bg.alpha_composite(S["terrain_city_sidewalk"].crop((64, 0, 80, 16)), (x, 112))
    x = 220
    for k in ["prop_car_wreck_0", "prop_car_wreck_1", "prop_car_wreck_2", "prop_street_lamp", "prop_dumpster", "prop_barrier",
              "prop_trash_bags", "prop_hydrant", "prop_bench_city", "prop_cone", "prop_velvet_rope"]:
        im = S[k]
        if x + im.width > 636: x = 220
        bg.alpha_composite(im, (x, 120 - im.height)); x += im.width + 4
    x = 8
    for k in ["prop_bus_burnt", "prop_fountain_broken", "prop_water_tank", "prop_ac_unit", "prop_crate_city", "prop_car_burning_0",
              "prop_fire_barrel_0", "prop_neon_sign_0", "prop_lamp_broken", "prop_manhole", "prop_puddle_glint"]:
        im = S[k]; bg.alpha_composite(im, (x, 200 - im.height)); x += im.width + 6
    x = 8
    for m in CITY_TERRAINS: bg.alpha_composite(S[f"terrain_city_{m}"], (x, 220)); x += 100
    bg.alpha_composite(S["terrain_city_puddle"].crop((0, 0, 48, 128)), (604 - 48, 220))
    out = sys.argv[1] if len(sys.argv) > 1 else "city_preview.png"
    bg.resize((1280, 720), Image.NEAREST).save(out)
    print("saved", out)
