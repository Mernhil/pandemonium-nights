"""Three survivor-style heroes, side view (face right, flip for left), 24x32 frames.

Paladin (white/gold plate, dark purple cape), Wandering Mage (dark grey rune robe),
Demon Butler (old, tailcoat, monocle). Each = hand-drawn upper body + procedural
legs/robe + procedural front arm & weapon, so walk/attack frames stay consistent.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import P, rgba, new, put, outline, line, blob, Off
from PIL import Image
from weapons import SWORD, STAFF, stamp

W, H = 24, 32            # character design grid
FW, FH, OX, OY = 48, 44, 12, 8   # exported frame: padded so nothing is clipped; feet at (24, 39)


def rows24(rows):
    out = []
    for i, r in enumerate(rows):
        if len(r) != 24: print(f"  row {i} len {len(r)}: {r!r}")
        out.append(r.ljust(24, ".")[:24])
    return out


def paint(img, rows, cmap, dy=0):
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            c = cmap.get(ch)
            if c: put(img, x, y + dy, c)


def thick(img, x0, y0, x1, y1, cols):
    """line with a 2-3px body: cols = [left/top, centre, right/bottom]."""
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n + 1):
        t = i / n; x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t
        for k, c in enumerate(cols): put(img, x + k - (len(cols) - 1) / 2, y, c)


def leg(img, hx, fx, cols, knee=None, foot=("s2", "s3"), top=22, bot=29, toe=2):
    for y in range(top, bot + 1):
        t = (y - top) / (bot - top); x = round(hx + (fx - hx) * t)
        for k, c in enumerate(cols): put(img, x + k, y, c)
        if knee and y == top + 3: put(img, x + 1, y, knee)
    x = round(fx)
    for k in range(len(cols) + toe): put(img, x + k, bot + 1, foot[0]); put(img, x + k, bot + 2, foot[1]) if k else None
    put(img, x + len(cols) + toe - 1, bot + 2, foot[1])


# ============================================================ PALADIN
PAL = dict(W="w", A="s0", B="s1", C="s2", D="s3", G="y2", g="y1", o="#c27a1a",
           P="#8b4a9c", p="#68386c", q="#3c2147", v="k")
PAL_UP = rows24([
    "........................",
    "........pPP.............",
    "......qpPPPP............",
    "....qqppPPABBA..........",
    "...qq.pp.WAABBC.........",
    "..q....pWAAAAgBC........",
    "........AAAAAgBBC.......",
    "........AAAvvvvvC.......",
    "........AAAAGgGBC.......",
    "........BAAAAgBBC.......",
    "........CBBBBgBCD.......",
    ".........DCCCCCD........",
    "......qpqBAWWWAB........",
    "......qPqAAWAAABC.......",
    "......qPqBAAAAABC.......",
    "......qPqCBgGGGgo.......",
    "......qPqCBAAWAB........",
    ".....qqPqCBAAAABC.......",
    ".....qpPqCBBAAABC.......",
    ".....qpPqDggGGGgo.......",
    ".....qpPqCBAAABBC.......",
    ".....qpPqDCBBBCCD.......",
])


def paladin_lower(img, legs, drop, sway):
    (bf, ff) = legs
    leg(img, 10, 10 + bf, ["s2", "s3", "s4"], knee="#c27a1a", foot=("s3", "s4"))          # back leg
    # cape hem swings behind
    for y in range(22, 28):
        x0 = 5 - (y - 22) // 2 - sway; x1 = 9 - (y - 22) // 4
        for x in range(x0, x1): put(img, x, y + drop - 1, "#3c2147" if x in (x0, x1 - 1) or y == 27 else ("#68386c" if (x + y) % 5 else "#8b4a9c"))
    leg(img, 12, 12 + ff, ["s0", "s1", "s2"], knee="y1", foot=("s1", "s3"))         # front leg


def paladin_arm(img, sx, sy, hand, ang, drop):
    hx, hy = sx + hand[0], sy + hand[1] + drop
    stamp(img, SWORD, ang, hx, hy)
    thick(img, sx, sy + drop, hx, hy, ["s0", "s1", "s2"])                               # armoured arm
    put(img, (sx + hx) / 2, (sy + drop + hy) / 2, "y1")                                  # gold elbow
    for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)): put(img, hx + a - .5, hy + b - .5, "s2" if b else "s1")


PALADIN = dict(
    name="paladin", up=PAL_UP, pal=PAL, shoulder=(13, 14), lower=paladin_lower, arm=paladin_arm,
    idle=[dict(hand=(5, 5), ang=-45), dict(hand=(5, 5), ang=-45)],
    walk=[dict(hand=(6, 4), ang=-45), dict(hand=(5, 5), ang=-45), dict(hand=(4, 6), ang=-45), dict(hand=(5, 5), ang=-45)],
    attack=[dict(hand=(-1, -6), ang=-135), dict(hand=(7, 1), ang=0), dict(hand=(5, 6), ang=45)],
    attack_up=[dict(hand=(6, 5), ang=45), dict(hand=(3, -7), ang=-90), dict(hand=(0, -6), ang=-135)],
    attack_down=[dict(hand=(1, -7), ang=-90), dict(hand=(6, 4), ang=90), dict(hand=(3, 6), ang=135)],
)

# ============================================================ MAGE
MAGE_PAL = {"1": "#9a9fb3", "2": "#6b6f82", "3": "#4b4e60", "4": "#33354a", "5": "#1f2030",
            "u": "b1", "U": "b2", "s": "d1", "S": "#c98e6b", "e": "s0", "E": "s1", "l": "d3", "L": "d4", "p": "#8a5a3c"}
MAGE_UP = rows24([
    "........................",
    "........................",
    "....43..................",
    "...4432.................",
    "....43322...............",
    ".....43322211...........",
    "......43222221..........",
    "......4322222211........",
    "......433222255551......",
    "......4332225SSsss......",
    "......4332225SuSs.......",
    "......433222Sssss.......",
    ".....433222222221.......",
    ".....4332222222221......",
    ".....43u2222222221......",
    "....4433u222222221......",
    "....4433u222222221......",
    "....44332222222221......",
    "....443322222222u1......",
    "...4433222222222u21.....",
    "...4433222222222u21.....",
    "...44332222222222u1.....",
])
GLYPHS = [["#.#", "##.", "#.#"], [".#.", "###", ".#."], ["##.", "#.#", "##."], ["#..", "###", "..#"], [".##", "#..", ".##"]]


def mage_lower(img, legs, drop, sway):
    bf, ff = legs
    # boots peeking under the hem
    for fx, col in ((10 + bf, "d4"), (13 + ff, "d3")):
        for k in range(4): put(img, fx + k, 30, col); put(img, fx + k + (1 if k == 3 else 0), 31, "d4" if k else None)
    for y in range(22, 30):
        k = y - 22; xl = 3 - k // 3 - (sway if k > 3 else 0); xr = 18 + k // 3 + (sway if k > 4 else 0)
        for x in range(xl, xr + 1):
            if x <= xl + 1: c = "5" if x == xl else "4"
            elif x >= xr: c = "1"
            elif x in (8, 13): c = "3"
            else: c = "2" if x < xr - 2 else "3"
            if y == 29: c = "5" if x < xr else "3"
            if 25 <= y <= 27 and xl + 2 <= x <= xr - 1:     # band of 3x3 glyphs
                g = GLYPHS[(x // 4) % len(GLYPHS)]; gx = x % 4
                c = "u" if gx < 3 and g[y - 25][gx] == "#" else "4"
            if y == 24 and (x - xl) % 5 == 2 and x < xr - 1: c = "4"          # fold shadows
            put(img, x, y, MAGE_PAL[c])


BEARD = {11: [(14, "e"), (15, "e"), (16, "e"), (17, "e"), (18, "E")],          # moustache under the nose
         12: [(13, "E"), (14, "e"), (15, "e"), (16, "e"), (17, "e"), (18, "E")],
         13: [(14, "E"), (15, "e"), (16, "e"), (17, "e"), (18, "E")],
         14: [(14, "E"), (15, "e"), (16, "e"), (17, "E")],
         15: [(15, "E"), (16, "e"), (17, "E")],
         16: [(15, "E"), (16, "e")],
         17: [(16, "E")]}


def beard(img, drop):
    for y, px in BEARD.items():
        for x, c in px: put(img, x, y + drop, MAGE_PAL[c])


def mage_arm(img, sx, sy, hand, ang, drop, glow=False):
    hx, hy = sx + hand[0], sy + hand[1] + drop
    stamp(img, STAFF, ang, hx, hy)
    thick(img, sx - 1, sy + drop, hx, hy - 1, [MAGE_PAL["2"], MAGE_PAL["3"], MAGE_PAL["4"]])   # wide sleeve
    thick(img, sx, sy + 1 + drop, hx - .5, hy, [MAGE_PAL["3"], MAGE_PAL["4"]])
    put(img, (sx + hx) / 2, (sy + drop + hy) / 2, "b1")                                  # rune on the sleeve
    put(img, hx, hy, "d1"); put(img, hx + 1, hy, "#c98e6b"); put(img, hx, hy + 1, "#c98e6b")


MAGE = dict(
    name="mage", up=MAGE_UP, pal=MAGE_PAL, shoulder=(12, 18), lower=mage_lower, arm=mage_arm,
    idle=[dict(hand=(6, 1), ang=-90), dict(hand=(6, 1), ang=-90)],
    walk=[dict(hand=(7, 0), ang=-90), dict(hand=(6, 1), ang=-90), dict(hand=(5, 1), ang=-90), dict(hand=(6, 1), ang=-90)],
    attack=[dict(hand=(4, -4), ang=-90), dict(hand=(7, -1), ang=-45), dict(hand=(6, 0), ang=-90)],
)

# ============================================================ DEMON BUTLER
BUT_PAL = {"^": "#d6464f", "B": "s0", "W": "s0", "w": "s1"}
BUT_PAL.update(h="#a8977a", H="#e3d6bd", a="s2", A="s1", R="#d6464f", r="#a02a3a", d="#6e1a2c", m="y1", M="y2", Y="y2",
               s="s0", S="s1", k="k", K="#3a3550", C="#4a4560", c="#2e2a3d", x="#1d1a28", L="#5a5470", y="y1")
BUT_UP = rows24([
    "........................",
    "........hHH.............",
    ".......h...HH...........",
    "...........hH...........",
    "........aAAAhRR.........",
    ".......aAAarRBBBR.......",
    ".......aa^rRRmmmR.......",
    ".......ar^rRRmYmRR......",
    "........arrRRmmmRR......",
    "........ardRRWWWWW......",
    ".........rrRRwrR.W......",
    "..........rRRWW.........",
    "...........rRW..........",
    ".........ssSkK..........",
    ".......xcCcLsS..........",
    ".......xcCcLsS..........",
    ".......xcCcLsSc.........",
    ".......xcccLLSc.........",
    ".......xccccLLc.........",
    ".......xcccccyc.........",
    ".......xccccccc.........",
    ".......xccccccc.........",
])


def butler_lower(img, legs, drop, sway):
    bf, ff = legs
    # tail: from the lower back, curling behind to a spade tip
    pts = [(7, 21), (5, 23), (3, 24), (2, 22), (2, 20)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]): line(img, x0 - sway, y0 + drop, x1 - sway, y1 + drop, "#8e2234")
    tx, ty = 2 - sway, 19 + drop
    for a, b in ((0, 0), (-1, 0), (1, 0), (0, -1), (-1, 1), (1, 1)): put(img, tx + a, ty + b, "#5a1528" if b > 0 else "#c83a45")
    # coat tails swing behind the legs
    for y in range(22, 28):
        k = y - 22; x0 = 8 - k // 2 - sway; x1 = 10 - k // 4
        for x in range(x0, x1): put(img, x, y + drop - 1, "#1d1a28" if x == x0 or y == 27 else "#2e2a3d")
    for hx, fx, cols in ((9, 9 + bf, ["#1d1a28", "#2e2a3d"]), (11, 11 + ff, ["#2e2a3d", "#4a4560"])):
        leg(img, hx, fx, cols, foot=("k", "k"), top=22, bot=29, toe=2)
        put(img, round(fx) + 2, 30, "#7a6f86")                                              # polished shoe glint


def butler_arm(img, sx, sy, hand, ang, drop, flame=False):
    hx, hy = sx + hand[0], sy + hand[1] + drop
    r = math.radians(ang); dx, dy = math.cos(r), math.sin(r)
    end = (hx + dx * 13, hy + dy * 13)
    line(img, hx, hy, end[0], end[1], "#2a2438"); line(img, hx + 1, hy, end[0] + 1, end[1], "#6d6386")
    put(img, end[0], end[1], "s2")                                                          # ferrule
    for a, b, c in ((0, -1, "y2"), (-1, 0, "y1"), (0, 0, "y1"), (1, 0, "o1"), (0, 1, "o1")): put(img, hx - dx * 2 + a, hy - dy * 2 + b, c)
    thick(img, sx, sy + drop, hx, hy, ["#4a4560", "#2e2a3d", "#1d1a28"])                     # coat sleeve
    put(img, hx - dx * 1.2, hy - dy * 1.2, "s1")                                             # shirt cuff
    for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)): put(img, hx + a - .5, hy + b - .5, "s0" if a == 0 else "s1")  # white glove


BUTLER = dict(
    name="demon_butler", up=BUT_UP, pal=BUT_PAL, shoulder=(11, 15), lower=butler_lower, arm=butler_arm,
    idle=[dict(hand=(6, 3), ang=78), dict(hand=(6, 4), ang=78)],
    walk=[dict(hand=(7, 3), ang=65), dict(hand=(6, 3), ang=78), dict(hand=(5, 4), ang=90), dict(hand=(6, 3), ang=78)],
    attack=[dict(hand=(1, -6), ang=-110), dict(hand=(6, -3), ang=-40), dict(hand=(5, 3), ang=60)],
)

LEGS_WALK = [((-3, 3), 1, 1), ((0, 0), 0, 0), ((3, -3), 1, -1), ((0, 0), 0, 0)]   # (back,front foot dx), drop, sway
LEGS_IDLE = [((-1, 1), 0, 0), ((-1, 1), 1, 0)]
LEGS_ATK = [((-1, 1), 0, 0), ((-4, 4), 1, 1), ((-2, 2), 1, 0)]


def monocle_chain(img, drop):
    for x, y in ((13, 9), (12, 10), (12, 11), (11, 12)): put(img, x, y + drop, "y1")
    put(img, 13, 6 + drop, "w")


def frame(ch, kind, i):
    legs, drop, sway = {"idle": LEGS_IDLE, "walk": LEGS_WALK}.get(kind, LEGS_ATK)[i]
    spec = ch[kind][i]
    img = new(FW, FH); v = Off(img, OX, OY)
    ch["lower"](v, legs, drop, sway)
    paint(v, ch["up"], ch["pal"], drop)
    if ch["name"] == "mage": beard(v, drop)
    if ch["name"] == "demon_butler": monocle_chain(v, drop)
    sx, sy = ch["shoulder"]
    ch["arm"](v, sx, sy, spec["hand"], spec["ang"], drop)
    return outline(img)


def hurt(img):
    out = img.copy(); px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            if px[x, y][3] and px[x, y][:3] != rgba("k")[:3]: px[x, y] = (255, 255, 255, 255)
    return out


CHARS = [PALADIN, MAGE, BUTLER]
DUR = {"idle": [500, 500], "walk": [130] * 4, "attack": [160, 90, 200], "attack_up": [160, 90, 200], "attack_down": [160, 90, 200]}


def build_all():
    sprites, anims = {}, {}
    for ch in CHARS:
        for kind in ("idle", "walk", "attack", "attack_up", "attack_down"):
            if kind not in ch: continue
            names = []
            for i in range(len(ch[kind])):
                n = f"{ch['name']}_{kind}_{i}"; sprites[n] = frame(ch, kind, i); names.append(n)
            anims[f"{ch['name']}_{kind}"] = dict(frames=names, ms=DUR[kind], loop=not kind.startswith("attack"))
        sprites[f"{ch['name']}_hurt"] = hurt(sprites[f"{ch['name']}_idle_0"])
    return sprites, anims


if __name__ == "__main__":
    S, A = build_all()
    order = ["idle_0", "idle_1", "walk_0", "walk_1", "walk_2", "walk_3", "attack_0", "attack_1", "attack_2", "hurt"]
    sheet = new(26 * len(order), 34 * 3)
    for r, ch in enumerate(CHARS):
        for c, o in enumerate(order): sheet.alpha_composite(S[f"{ch['name']}_{o}"], (c * 26 + 1, r * 34 + 1))
    bg = Image.new("RGBA", sheet.size, (74, 120, 70, 255)); bg.alpha_composite(sheet)
    bg.resize((bg.width * 4, bg.height * 4), Image.NEAREST).save("/tmp/heroes.png")
