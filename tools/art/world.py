"""World: ground fills, Godot corner-terrain sets, water, zone props, blockers.

Terrain sets (one 96x64 atlas per transition: 4x4 corner tiles + 2 columns of solid variants):
  tile index = NW + 2*NE + 4*SW + 8*SE, where a bit is 1 when that corner is the material (not grass).
  tile (col, row) = (index % 4, index // 4). build_art writes art/tiles/world_tileset.tres with the
  terrain peering bits already set (Godot TileSet, terrain mode "Match Corners").
Water is animated: atlas 48x256, one row per tile index, 3 frames per row.
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import P, rgba, new, put, outline, line, blob, poly
from fx import grass
from decor import ground_shadow, finish, LEAF, BARK, STONE, MOSS, rock, dead_tree

# ---------------------------------------------------------------- ground fills (16x16, tileable)
def speckle(base, cols, n, seed, size=1):
    img = new(16, 16); rnd = random.Random(seed)
    for y in range(16):
        for x in range(16): put(img, x, y, base)
    for _ in range(n):
        x, y = rnd.randrange(16), rnd.randrange(16); c = rnd.choice(cols)
        for dx in range(size): put(img, (x + dx) % 16, y, c)
    return img


def grass_dark(s):
    img = speckle("#24452e", ["#2f5d3a", "#1a3322", "#2a5034"], 26, 100 + s)
    rnd = random.Random(s)
    for _ in range(4):
        x, y = rnd.randrange(16), rnd.randrange(16); put(img, x, y, "#3a6e42"); put(img, (x + 1) % 16, (y - 1) % 16, "#3a6e42")
    if s == 2: put(img, 9, 9, "#c4501a"); put(img, 10, 9, "#c4501a"); put(img, 9, 10, "#d8cfb4")   # a tiny mushroom
    return img


def grass_dry(s):
    img = speckle("#7d7a3e", ["#958f4a", "#64602e", "#a8a058"], 30, 200 + s)
    rnd = random.Random(s + 9)
    for _ in range(5):
        x, y = rnd.randrange(16), rnd.randrange(16); put(img, x, y, "#b8ae62"); put(img, x, (y + 1) % 16, "#958f4a")
    return img


def dirt(s):
    img = speckle("#6e5238", ["#5a4230", "#7e6046", "#836548"], 34, 300 + s)
    rnd = random.Random(s + 3)
    for _ in range(2):
        x, y = rnd.randrange(15), rnd.randrange(15); put(img, x, y, "#8b9bb4"); put(img, x + 1, y, "#5a6988")
    return img


def path(s):
    img = speckle("#8a6a4a", ["#7a5a3c", "#a8856a", "#7a5a3c"], 40, 400 + s)
    rnd = random.Random(s + 4)
    for _ in range(3): x, y = rnd.randrange(15), rnd.randrange(15); put(img, x, y, "#5a6988"); put(img, x + 1, y, "#8b9bb4")
    return img


def field(s):
    img = new(16, 16); rnd = random.Random(500 + s)
    for y in range(16):
        r = y % 4
        for x in range(16):
            c = ["#7a5a3a", "#6a4c30", "#4f3822", "#5e4428"][r]
            if rnd.random() < .08: c = "#8a6a46"
            put(img, x, y, c)
    if s in (1, 3):                                            # a few sprouts on the ridges
        for x in (3, 10): put(img, x + s, 0, "#63c74d"); put(img, x + s, 4, "#3e8948")
    return img


# Ruin floor: worn flagstones, darker and warmer than the blue-grey stone props that stand on them,
# with low contrast inside the tile, so the floor reads as ground and the props pop.


FLOOR = ["#5c5a56", "#54524e", "#4a4844", "#36342f", "#2a2925"]    # old flagstones: dark, warm, low contrast


def stone(s):
    """ruin floor: big worn flagstones, darker and warmer than the ruin props so those read on top;
    moss and grass in the joints, a few pebbles and cracks."""
    img = new(16, 16); rnd = random.Random(600 + s)
    for y in range(16):
        for x in range(16): put(img, x, y, FLOOR[3])                # joints
    off = 5 if s % 2 else 0
    slabs = ((0, 0, 9, 7), (9, 0, 7, 7), (0, 7, 6, 9), (6, 7, 10, 9))
    for i, (bx, by, w, h) in enumerate(slabs):
        shade = rnd.choice([FLOOR[0], FLOOR[1], FLOOR[1], FLOOR[2]])
        for y in range(by + 1, by + h):
            for x in range(bx + 1, bx + w):
                put(img, (x + off) % 16, y, shade)
        for x in range(bx + 1, bx + w): put(img, (x + off) % 16, by + h - 1, FLOOR[2])   # soft lower edge
        if rnd.random() < .6:
            cx, cy = bx + rnd.randint(2, max(2, w - 3)), by + rnd.randint(2, max(2, h - 3))
            put(img, (cx + off) % 16, cy, FLOOR[3]); put(img, (cx + 1 + off) % 16, cy + 1, FLOOR[3])
    if s == 3:                                                      # moss creeping over one slab
        for y in range(9, 14):
            for x in range(2, 6 + (y % 2)):
                if (x * 3 + y) % 4: put(img, (x + off) % 16, y, MOSS[1] if (x + y) % 3 else "#2f5d3a")
    for _ in range(6):                                              # moss and grass in the joints
        x, y = rnd.randrange(16), rnd.choice([0, 7, 6, 15])
        put(img, x, y, MOSS[1]); put(img, (x + 1) % 16, y, "#2f5d3a")
    for _ in range(2):
        x, y = rnd.randrange(16), rnd.randrange(16); put(img, x, y, "#2f5d3a")
    return img


WATER = ["#1f3d6b", "#2b5a8a", "#3a72a8", "#7ab8e0", "#d8f0ff"]


def water(frame, s=0):
    img = new(16, 16)
    for y in range(16):
        for x in range(16):
            v = math.sin((x + frame * 5.33) * .785 + y * .4) + math.sin((y - frame * 5.33) * .785 + x * .3)
            put(img, x, y, WATER[1] if v > .6 else WATER[0] if v < -.9 else WATER[1] if v > -.2 else "#244c7a")
    for k in range(3):                                         # glints drifting
        x = (k * 6 + frame * 5 + s) % 16; y = (k * 5 + 3) % 16
        put(img, x, y, WATER[3]); put(img, (x + 1) % 16, y, WATER[2])
    return img


FILLS = {"grass": grass, "grass_dark": grass_dark, "grass_dry": grass_dry, "dirt": dirt, "path": path,
         "field": field, "stone": stone}

# rim colour drawn on the grass side of each transition (one pixel wide)
RIM = {"grass_dark": None, "grass_dry": None, "dirt": "#3a2c1e", "path": "#4a3a28", "field": "#3a2a18",
       "stone": "#2a2925"}


def smooth_noise(x, y, seed):
    """periodic (16 px) noise that fades to 0 at tile edges, so neighbouring tiles meet exactly."""
    fade = math.sin(math.pi * (x + .5) / 16) * math.sin(math.pi * (y + .5) / 16)
    v = (math.sin((x * .9 + seed) * 1.3) + math.sin((y * 1.1 + seed * 2) * 1.1) + math.sin((x + y + seed) * .7)) / 3
    return v * fade


def corner_weight(idx, x, y, seed):
    """how much a pixel belongs to the material (> .5 = material). Each corner pulls with a soft round
    falloff that reaches 0 one tile away, so: one corner = a quarter-round bump, three = a smooth
    concave bite, two side by side = a straight edge, and a tile's border depends only on the two
    corners on that border (tiles meet seamlessly)."""
    corners = ((idx & 1, 0, 0), ((idx >> 1) & 1, 1, 0), ((idx >> 2) & 1, 0, 1), ((idx >> 3) & 1, 1, 1))
    u, v = (x + .5) / 16, (y + .5) / 16
    f = 0.0
    for m, cx, cy in corners:
        d = math.hypot(u - cx, v - cy)
        k = max(0.0, 1 - d)
        f += (1 if m else -1) * k
    return .5 + f * .55 + smooth_noise(x, y, seed) * .16


def terrain_atlas(mat):
    """96x64: 16 corner tiles in cols 0-3; col 4 = 4 solid material variants, col 5 = 4 solid grass variants."""
    atlas = new(96, 64)
    for i in range(4):
        atlas.alpha_composite(FILLS[mat](i), (64, i * 16)); atlas.alpha_composite(grass(i), (80, i * 16))
    for idx in range(16):
        g = grass(idx % 4); m = FILLS[mat](idx % 4); tile = new(16, 16)
        W = [[corner_weight(idx, x, y, idx * 3 + len(mat)) for x in range(16)] for y in range(16)]
        for y in range(16):
            for x in range(16):
                inside = W[y][x] > .5
                tile.putpixel((x, y), (m if inside else g).getpixel((x, y)))
        rim = RIM.get(mat)
        soft = mat in ("grass_dark", "grass_dry")
        for y in range(16):
            for x in range(16):
                w = W[y][x]
                if soft and .42 < w <= .58 and (x + y) % 2:              # dithered blend for grass-on-grass
                    tile.putpixel((x, y), m.getpixel((x, y)) if w <= .5 else g.getpixel((x, y)))
                elif rim and .5 < w <= .58:
                    put(tile, x, y, rim)
                elif rim and .44 < w <= .5 and mat in ("dirt", "path", "field"):
                    put(tile, x, y, "#3e7a45")                          # grass tufts overhanging the edge
        atlas.alpha_composite(tile, ((idx % 4) * 16, (idx // 4) * 16))
    return atlas


def water_atlas():
    """48x256: row = tile index (same corner rule, 1 = water), columns = 3 animation frames."""
    atlas = new(48, 256)
    for idx in range(16):
        for f in range(3):
            g = grass(idx % 4); w = water(f, idx); tile = new(16, 16)
            for y in range(16):
                for x in range(16):
                    k = corner_weight(idx, x, y, idx * 5)
                    if k > .58: tile.putpixel((x, y), w.getpixel((x, y)))
                    elif k > .52: put(tile, x, y, WATER[3] if (x + y + f) % 3 else WATER[4])     # foam line
                    elif k > .46: put(tile, x, y, "#6e5238" if (x + y) % 2 else "#5a4230")       # muddy bank
                    else: tile.putpixel((x, y), g.getpixel((x, y)))
            atlas.alpha_composite(tile, (f * 16, idx * 16))
    return atlas


TERRAINS = ["grass_dark", "grass_dry", "dirt", "path", "field", "stone"]   # each paired with grass

# ---------------------------------------------------------------- props
def tall_grass(seed, f):
    img = new(16, 14); rnd = random.Random(seed)
    for k in range(6):
        x = 2 + k * 2 + rnd.randint(0, 1); h = rnd.randint(6, 11); lean = (1 if f else -1) * (h > 8)
        line(img, x, 13, x + lean, 13 - h, ["#3e7a45", "#4f9450", "#2f5d3a"][k % 3])
        put(img, x + lean, 13 - h, "#63c74d")
    return img


def bridge(vertical=False):
    W, H = (32, 48) if vertical else (48, 32); img = new(W, H)
    b = new(W, H)
    n = (H if vertical else W) // 4
    for k in range(n):
        for j in range(4, (W if vertical else H) - 4):
            x, y = (j, k * 4) if vertical else (k * 4, j)
            for d in range(3):
                xx, yy = (x, y + d) if vertical else (x + d, y)
                put(b, xx, yy, BARK[0] if d == 0 else BARK[1] if (k * 7 + j) % 11 else BARK[2])
    for side in (3, (W if vertical else H) - 4):                 # rails
        for k in range(H if vertical else W):
            x, y = (side, k) if vertical else (k, side)
            put(b, x, y, BARK[2])
        for k in range(2, (H if vertical else W), 12):
            x, y = (side, k) if vertical else (k, side - 2)
            for d in range(3): put(b, x if vertical else x, (y + d) if vertical else y + d, BARK[3])
    return finish(img, b)


def farmhouse():
    W, H = 96, 84; img = new(W, H); ground_shadow(img, 48, 80, 42, 4)
    b = new(W, H)
    for y in range(36, 80):                                       # stone ground floor
        for x in range(10, 86):
            row = (y - 36) // 5; off = 3 if row % 2 else 0
            c = STONE[2] if ((x + off) % 9 == 0 or (y - 36) % 5 == 0) else STONE[1]
            if x > 70 and y < 50 + (x - 70) * 1.2: continue        # collapsed corner
            put(b, x, y, c)
    for y in range(52, 80):                                       # doorway
        for x in range(40, 54): put(b, x, y, "#1b1626")
    for x in (40, 53):
        for y in range(52, 80): put(b, x, y, BARK[2])
    for wx in (18, 62):                                           # windows (one broken)
        for y in range(46, 56):
            for x in range(wx, wx + 10): put(b, x, y, "#1b1626" if wx == 62 or (x + y) % 5 else "#3a4466")
        for x in range(wx - 1, wx + 11): put(b, x, 56, BARK[1])
    for y in range(8, 37):                                        # broken thatched roof
        t = (y - 8) / 28; xl = int(48 - 44 * t); xr = int(48 + 44 * t)
        for x in range(xl, xr):
            if x > 56 and y < 26 + (x - 56) * .3: continue        # hole in the roof
            put(b, x, y, "#a8824f" if (x + y * 2) % 5 else "#7d5c34")
    for x in range(56, 70):                                       # exposed rafters
        put(b, x, 26 + (x - 56) // 3, BARK[2])
    for x in range(26, 70, 2): put(b, x, 36, "#57401f")
    for k in range(10):                                           # rubble
        x = 72 + (k * 5) % 16; y = 72 + (k * 3) % 8; put(b, x, y, STONE[1]); put(b, x + 1, y, STONE[2])
    return finish(img, b)


def fence_segment():
    """32x20 tileable rail segment (posts at x 0 and 31 overlap with the next)."""
    img = new(32, 20); b = new(32, 20)
    for px in (1, 30):
        for y in range(3, 18): put(b, px, y, BARK[1])
    for ry in (7, 12):
        for x in range(0, 32): put(b, x, ry, BARK[0] if x % 9 else BARK[2])
    return finish(img, b)


def fence_post():
    img = new(8, 22); b = new(8, 22)
    for y in range(2, 20): put(b, 3, y, BARK[1]); put(b, 4, y, BARK[2])
    put(b, 3, 2, BARK[0])
    return finish(img, b)


def cart():
    W, H = 52, 34; img = new(W, H); ground_shadow(img, 26, 30, 22, 3)
    b = new(W, H)
    for y in range(10, 22):                                       # tilted bed
        for x in range(6, 42):
            yy = y + (x - 6) // 9
            put(b, x, yy, BARK[1] if (y - 10) % 4 else BARK[2])
    for x in range(6, 42): put(b, x, 10 + (x - 6) // 9, BARK[0])
    blob(b, 14, 25, 6, 6, [BARK[2], BARK[3]])                    # wheel
    blob(b, 14, 25, 2, 2, [BARK[1]])
    for k in range(4): a = k * math.pi / 4; line(b, 14, 25, 14 + math.cos(a) * 5, 25 + math.sin(a) * 5, BARK[1])
    for k in range(5): put(b, 38 + k, 29 - k % 2, BARK[3])        # the broken wheel lying flat
    line(b, 42, 18, 51, 22, BARK[1])                              # shaft
    return finish(img, b)


def well():
    W, H = 34, 44; img = new(W, H); ground_shadow(img, 17, 40, 14, 3)
    b = new(W, H)
    for y in range(24, 40):
        for x in range(5, 29):
            put(b, x, y, STONE[2] if ((x + (2 if (y // 4) % 2 else 0)) % 6 == 0 or y % 4 == 0) else STONE[1])
    for x in range(6, 28): put(b, x, 24, "#1b1626"); put(b, x, 25, "#1f3d6b")
    for px in (6, 26):
        for y in range(6, 24): put(b, px, y, BARK[1]); put(b, px + 1, y, BARK[2])
    for y in range(4, 10):                                        # little roof
        t = (y - 4) / 5
        for x in range(int(17 - 14 * t), int(17 + 14 * t)): put(b, x, y, "#7d5c34" if (x + y) % 4 else "#57401f")
    line(b, 8, 12, 26, 12, BARK[0]); line(b, 17, 12, 17, 20, "s2")
    put(b, 16, 20, BARK[1]); put(b, 17, 20, BARK[1]); put(b, 18, 20, BARK[1])
    return finish(img, b)


def hay_pile():
    img = new(30, 18); ground_shadow(img, 15, 15, 13, 2); b = new(30, 18)
    blob(b, 15, 11, 13, 5, ["y2", "y1", "#c28a3a", "#8a5a24"])
    for k in range(10): x = 4 + k * 2.2; line(b, x, 8 + k % 3, x + 2, 6 + k % 2, "y2" if k % 2 else "#c28a3a")
    return finish(img, b)


def scarecrow_decor():
    W, H = 32, 50; img = new(W, H); ground_shadow(img, 16, 47, 5, 2); b = new(W, H)
    for y in range(14, 47): put(b, 15, y, BARK[1]); put(b, 16, y, BARK[2])
    for x in range(4, 28): put(b, x, 18, BARK[1])
    for y in range(17, 32):
        for x in range(10, 22): put(b, x, y, "#3a4a6b" if (x + y) % 6 else "#2a3450")
    for k in range(4): line(b, 4, 18, 2 + k, 21 + k % 2, "y1"); line(b, 27, 18, 28 + k % 2, 21 + k, "y1")
    blob(b, 16, 11, 5, 5, ["#e0c08a", "#c9a26b", "#a8824f"])
    put(b, 14, 10, "#3a2a14"); put(b, 18, 10, "#3a2a14"); line(b, 13, 13, 19, 13, "#3a2a14")
    for x in range(8, 25): put(b, x, 6, "#3a2a1e")
    for y in range(1, 6):
        for x in range(12, 21): put(b, x, y, "#57401f")
    return finish(img, b)


def cemetery_gate():
    W, H = 56, 52; img = new(W, H); ground_shadow(img, 28, 49, 26, 2); b = new(W, H)
    for px in (2, 46):                                            # stone pillars
        for y in range(8, 50):
            for x in range(px, px + 8): put(b, x, y, STONE[1] if x < px + 5 else STONE[2])
        for x in range(px - 1, px + 9): put(b, x, 8, STONE[0]); put(b, x, 7, STONE[1])
        blob(b, px + 4, 4, 3, 3, STONE[:3])                       # stone orb on top
    for x in range(10, 46, 3):                                    # iron bars, one gate half ajar
        top = 14 + abs(x - 28) // 4
        for y in range(top, 49): put(b, x, y, "s3" if x < 28 else "s4")
        put(b, x, top - 1, "s2")
    for x in range(10, 46): put(b, x, 22, "s3"); put(b, x, 40, "s3")
    return finish(img, b)


def cemetery_wall():
    """32x24 tileable wall segment."""
    img = new(32, 24); b = new(32, 24)
    for y in range(6, 23):
        for x in range(32):
            off = 4 if ((y - 6) // 4) % 2 else 0
            put(b, x, y, STONE[3] if ((x + off) % 8 == 0 or (y - 6) % 4 == 0) else STONE[2])
    for x in range(32): put(b, x, 5, STONE[1]); put(b, x, 6, STONE[0] if x % 7 else STONE[1])
    for k in range(4): put(b, 3 + k * 8, 10 + k % 3 * 3, MOSS[k % 2])
    return finish(img, b)


def crypt():
    W, H = 64, 64; img = new(W, H); ground_shadow(img, 32, 60, 28, 3); b = new(W, H)
    for y in range(26, 61):
        for x in range(8, 56):
            put(b, x, y, STONE[2] if ((x + (3 if ((y - 26) // 5) % 2 else 0)) % 8 == 0 or (y - 26) % 5 == 0) else STONE[1])
    for y in range(10, 27):                                       # pediment
        t = (y - 10) / 16
        for x in range(int(32 - 27 * t), int(32 + 27 * t)): put(b, x, y, STONE[1] if x < 32 else STONE[2])
    for x in range(4, 60): put(b, x, 26, STONE[0]); put(b, x, 27, STONE[3])
    for y in range(36, 61):                                       # dark doorway with a skull keystone
        for x in range(24, 40): put(b, x, y, "#1b1626")
    blob(b, 32, 33, 3, 2.6, ["s0", "s1"]); put(b, 31, 33, "k"); put(b, 33, 33, "k")
    for y in range(12, 20): put(b, 32, y, STONE[3])
    for x in range(29, 36): put(b, x, 15, STONE[3])               # cross on the pediment
    for k in range(8): put(b, 10 + k * 6, 58 - k % 3 * 6, MOSS[k % 2])
    return finish(img, b)


def bare_tree():
    img = dead_tree()
    return img


def lantern():
    W, H = 14, 30; img = new(W, H); ground_shadow(img, 7, 28, 4, 1); b = new(W, H)
    for y in range(10, 28): put(b, 6, y, "s3"); put(b, 7, y, "s4")
    for y in range(3, 11):
        for x in range(3, 11): put(b, x, y, "s3" if x in (3, 10) or y in (3, 10) else "#fee761" if 4 < y < 9 else "#feae34")
    for x in range(2, 12): put(b, x, 2, "s3")
    img = finish(img, b)
    for y in range(1, 13):                                        # soft glow
        for x in range(0, 14):
            if (x - 6.5) ** 2 + (y - 6.5) ** 2 < 36 and img.getpixel((x, y))[3] == 0: put(img, x, y, "#fee761", 40)
    return img


def pine(big=True):
    W, H = (36, 60) if big else (26, 40); img = new(W, H); ground_shadow(img, W // 2, H - 4, W // 2 - 6, 3); b = new(W, H)
    cx = W // 2
    for y in range(H - 12, H - 3): put(b, cx, y, BARK[1]); put(b, cx - 1, y, BARK[2])
    tiers = 4 if big else 3
    for t in range(tiers):
        top = 2 + t * (H - 14) // (tiers + 1); bot = top + (H - 14) // tiers + 4
        for y in range(top, bot):
            w = (y - top + 1) * (W // 2 - 3) / (bot - top)
            for x in range(int(cx - w), int(cx + w) + 1):
                c = "#265c42" if x < cx - w / 3 else "#1d4535" if x > cx + w / 3 else "#2f6b48"
                if y == bot - 1 and (x % 3 == 0): c = "#1d4535"
                put(b, x, y, c)
    return finish(img, b)


def big_bush():
    img = new(44, 26); ground_shadow(img, 22, 23, 18, 3); b = new(44, 26)
    for cx, cy, r in ((10, 15, 8), (22, 12, 10), (34, 15, 8), (16, 18, 7), (28, 18, 7)):
        blob(b, cx, cy, r, r * .8, LEAF[1:])
    for k in range(12): put(b, 8 + k * 3, 6 + (k * 5) % 9, LEAF[0])
    return finish(img, b)


def fallen_log():
    img = new(52, 22); ground_shadow(img, 26, 19, 23, 2); b = new(52, 22)
    for y in range(8, 18):
        for x in range(6, 46): put(b, x, y, BARK[1] if y < 11 else BARK[2] if y < 15 else BARK[3])
    blob(b, 46, 13, 3.5, 5, ["#c9a26b", "#a8824f", BARK[2]])      # cut end with rings
    put(b, 46, 13, "#7d5c34")
    for k in range(6): put(b, 10 + k * 6, 8, MOSS[k % 2]); put(b, 11 + k * 6, 8, MOSS[0])
    line(b, 18, 8, 15, 3, BARK[2])                                # snapped branch
    return finish(img, b)


def mushrooms():
    img = new(18, 14); b = new(18, 14)
    for cx, cy, r, cap in ((5, 8, 3, "r2"), (11, 6, 4, "r2"), (15, 10, 2, "#c27a1a")):
        for y in range(cy, 13): put(b, cx, y, "#e0d8c0")
        blob(b, cx, cy, r, r * .6, [cap, "r3"])
        put(b, cx - 1, cy - 1, "w")
    return finish(img, b)


def mossy_rock():
    img = rock(True)
    for x in range(4, 30, 2):
        for y in range(3, 9):
            if img.getpixel((x, y))[3] and img.getpixel((x, y))[:3] != (27, 22, 38): put(img, x, y, MOSS[(x + y) % 2])
    return img


def arch():
    W, H = 64, 68; img = new(W, H); ground_shadow(img, 32, 65, 28, 2); b = new(W, H)
    for px in (6, 46):
        for y in range(18, 65):
            for x in range(px, px + 12): put(b, x, y, STONE[1] if x < px + 7 else STONE[2])
            if (y - 18) % 8 == 0:
                for x in range(px, px + 12): put(b, x, y, STONE[3])
    for a in range(0, 181, 2):                                    # arch stones (right side broken)
        if 30 < a < 60: continue
        r = math.radians(180 - a)
        for d in range(10):
            x = 32 + math.cos(r) * (20 + d); y = 24 - math.sin(r) * (20 + d) * .8
            put(b, x, y, STONE[3] if (a // 18) % 2 and d in (0, 9) else STONE[1] if d < 6 else STONE[2])
    for y in range(30, 60, 6): put(b, 8, y, MOSS[0]); put(b, 9, y + 1, MOSS[1])
    return finish(img, b)


def fallen_column():
    img = new(52, 22); ground_shadow(img, 26, 19, 23, 2); b = new(52, 22)
    for y in range(8, 18):
        for x in range(4, 44):
            put(b, x, y, STONE[0] if y < 10 else STONE[1] if y < 14 else STONE[2])
        for x in range(8, 44, 8): put(b, x, y, STONE[3])
    blob(b, 46, 13, 4, 5, STONE[1:4])
    for k in range(5): put(b, 47 + k % 2, 17 + k % 3, STONE[2])
    return finish(img, b)


def statue():
    """a knight statue, head broken off and lying at its feet, sword arm raised."""
    W, H = 34, 54; img = new(W, H); ground_shadow(img, 17, 51, 13, 2); b = new(W, H)
    for y in range(42, 52):                                       # plinth
        for x in range(5, 29): put(b, x, y, STONE[2] if y > 46 else STONE[1])
    for x in range(5, 29): put(b, x, 42, STONE[0])
    prof = {20: 8, 21: 8, 22: 7, 23: 7, 24: 6, 25: 6, 26: 5, 27: 5, 28: 5, 29: 6, 30: 6, 31: 7, 32: 7, 33: 8,
            34: 8, 35: 9, 36: 9, 37: 9, 38: 9, 39: 9, 40: 9, 41: 9}    # shoulders, waist, then a flared tabard
    for y, w in prof.items():
        for x in range(16 - w, 16 + w): put(b, x, y, STONE[0] if x < 13 else STONE[1] if x < 19 else STONE[2])
    for x in range(10, 22): put(b, x, 28, STONE[3])               # belt
    for x in range(12, 20): put(b, x, 19 - (x % 3 == 0), STONE[3])     # jagged broken neck
    line(b, 22, 21, 27, 12, STONE[1]); line(b, 23, 21, 28, 12, STONE[2])    # raised arm
    for y in range(2, 13): put(b, 28, y, "s1"); put(b, 29, y, "s2")       # sword blade, tip snapped
    for x in range(25, 32): put(b, x, 12, STONE[3])                       # crossguard
    line(b, 10, 21, 7, 30, STONE[1]); line(b, 9, 21, 6, 30, STONE[2])     # lowered arm
    blob(b, 9, 48, 3.2, 2.6, STONE[:3]); put(b, 8, 48, STONE[3])          # the head on the plinth step
    for k in range(4): put(b, 11 + k * 3, 35 + k % 2 * 3, MOSS[k % 2])
    return finish(img, b)


def stairs():
    W, H = 48, 34; img = new(W, H); b = new(W, H)
    for k in range(5):
        y0 = 4 + k * 6; x0 = 4 + k; x1 = 44 - k
        for y in range(y0, y0 + 6):
            for x in range(x0, x1): put(b, x, y, STONE[0] if y == y0 else STONE[1] if y < y0 + 3 else STONE[2])
    for k in range(4): put(b, 10 + k * 9, 14 + k * 4, STONE[3]); put(b, 11 + k * 9, 15 + k * 4, MOSS[1])
    return finish(img, b)


def boulder():
    W, H = 72, 52; img = new(W, H); ground_shadow(img, 36, 47, 32, 4); b = new(W, H)
    blob(b, 36, 28, 32, 20, STONE[1:])
    blob(b, 28, 20, 14, 10, STONE[:3])
    for x in range(14, 50): put(b, x, 30 + int(math.sin(x * .4) * 2), STONE[4])
    for k in range(10): put(b, 18 + k * 4, 12 + k % 3, MOSS[k % 2])
    return finish(img, b)


def huge_tree():
    W, H = 88, 104; img = new(W, H); ground_shadow(img, 44, 99, 34, 5); b = new(W, H)
    for y in range(52, 100):
        w = 7 + (3 if y > 94 else 0) + (3 if y > 97 else 0)
        for x in range(44 - w, 44 + w): put(b, x, y, BARK[0] if x > 44 + w - 3 else BARK[1] if x > 44 - w + 2 else BARK[2])
    for r in (-1, 1): line(b, 44 + r * 8, 98, 44 + r * 20, 101, BARK[2])        # roots
    for cx, cy, rx, ry in ((24, 44, 22, 18), (64, 42, 22, 18), (44, 26, 28, 22), (44, 52, 26, 12), (30, 24, 14, 12), (60, 24, 14, 12)):
        blob(b, cx, cy, rx, ry, LEAF[1:])
    rnd = random.Random(5)
    for _ in range(90):
        x, y = rnd.randint(10, 78), rnd.randint(6, 56)
        if b.getpixel((x, y))[3]: put(b, x, y, LEAF[0])
    return finish(img, b)


def thicket():
    W, H = 64, 40; img = new(W, H); ground_shadow(img, 32, 36, 28, 3); b = new(W, H)
    for cx, cy, r in ((10, 26, 9), (24, 20, 12), (40, 20, 12), (54, 26, 9), (32, 28, 10)):
        blob(b, cx, cy, r, r * .85, ["#3e8948", "#265c42", "#1d4535", "#14302a"])
    for k in range(14):                                           # thorny branches
        x = 6 + k * 4; line(b, x, 30, x + (2 if k % 2 else -2), 14 + k % 4 * 3, BARK[2])
    return finish(img, b)


PROPS = {
    "prop_bridge_h": lambda: bridge(False), "prop_bridge_v": lambda: bridge(True),
    "prop_farmhouse": farmhouse, "prop_fence_segment": fence_segment, "prop_fence_post": fence_post, "prop_cart": cart,
    "prop_well": well, "prop_hay_pile": hay_pile, "prop_scarecrow_decor": scarecrow_decor,
    "prop_cemetery_gate": cemetery_gate, "prop_cemetery_wall": cemetery_wall, "prop_crypt": crypt,
    "prop_bare_tree": bare_tree, "prop_lantern": lantern,
    "prop_pine": lambda: pine(True), "prop_pine_small": lambda: pine(False), "prop_bush_large": big_bush,
    "prop_fallen_log": fallen_log, "prop_mushrooms": mushrooms, "prop_rock_mossy": mossy_rock,
    "prop_arch": arch, "prop_column_fallen": fallen_column, "prop_statue_broken": statue, "prop_stairs": stairs,
    "prop_blocker_boulder": boulder, "prop_blocker_tree": huge_tree, "prop_blocker_thicket": thicket,
}


def build_world():
    S, A = {}, {}
    for name, fn in FILLS.items():
        if name == "grass": continue
        for i in range(4): S[f"tile_{name}_{i}"] = fn(i)
    for i in range(3): S[f"tile_water_{i}"] = water(i)
    for mat in TERRAINS: S[f"terrain_grass_{mat}"] = terrain_atlas(mat)
    S["terrain_grass_water"] = water_atlas()
    for k, fn in PROPS.items(): S[k] = fn()
    for s in range(3):
        names = [f"prop_tall_grass_{s}_{f}" for f in range(2)]
        for f, n in enumerate(names): S[n] = tall_grass(s, f)
        A[f"prop_tall_grass_{s}"] = dict(frames=names, ms=[500, 500], loop=True)
    return S, A


if __name__ == "__main__":
    from PIL import Image
    S, A = build_world()
    bg = Image.new("RGBA", (520, 330), (40, 40, 50, 255))
    x = 2
    for k in [f"terrain_grass_{m}" for m in TERRAINS]: bg.alpha_composite(S[k], (x, 2)); x += 68
    bg.alpha_composite(S["terrain_grass_water"].crop((0, 0, 48, 128)), (x, 2))
    # a little painted scene: grass with a pond of water and a dirt patch, using the corner rule
    def paint(grid_mat, atlas, ox, oy, rows, cols):
        for r in range(rows):
            for c in range(cols):
                corners = [grid_mat(c, r), grid_mat(c + 1, r), grid_mat(c, r + 1), grid_mat(c + 1, r + 1)]
                idx = corners[0] + 2 * corners[1] + 4 * corners[2] + 8 * corners[3]
                if atlas == "water": tile = S["terrain_grass_water"].crop((0, idx * 16, 16, idx * 16 + 16))
                else: tile = S[atlas].crop(((idx % 4) * 16, (idx // 4) * 16, (idx % 4) * 16 + 16, (idx // 4) * 16 + 16))
                bg.alpha_composite(tile, (ox + c * 16, oy + r * 16))
    blob_ = lambda cx, cy, rx, ry: (lambda c, r: int(((c - cx) / rx) ** 2 + ((r - cy) / ry) ** 2 < 1))
    paint(blob_(4, 3, 3, 2.2), "water", 2, 74, 6, 8)
    paint(blob_(4, 3, 3.5, 2.5), "terrain_grass_dirt", 132, 74, 6, 8)
    paint(blob_(4, 3, 3.5, 2.5), "terrain_grass_stone", 262, 74, 6, 8)
    paint(blob_(4, 3, 3.5, 2.5), "terrain_grass_grass_dark", 392, 74, 6, 8)
    x, base = 2, 240
    for k in PROPS:
        im = S[k]
        if x + im.width > 516: x, base = 2, base + 90
        if base > 330: break
        bg.alpha_composite(im, (x, base - im.height)); x += im.width + 2
    bg.resize((bg.width * 2, bg.height * 2), Image.NEAREST).save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/world.png")
