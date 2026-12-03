"""The Doorman of Hell, Ember Street's boss, 128x128 (creature art pass, Dec 2026). Side view, faces right.

boss_doorman / boss_doorman_p2   128x128, feet at (64, 120), offset (0, -56)
  idle 4, walk 6, attack_lash / attack_slam / attack_toss / attack_summon 5 each
  (0 wind-up, 1 wind-up peak, 2 hit, 3 recovery, 4 settle), hurt 1, death 8
Phase 2: the VIP sign on his back is cracked and sparking, the coat is torn with glowing seams, white eyes.
Built from pixel maps (head, cap, fists, shoes, sign, epaulettes, clipboard) on a rigged body, shaded with
the shared rules in common.py (3 tones, light from the top left, dark outline, neon rim from the street).
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import new, put, rgba, Ramp, finish, pmap, limb, ell, poly, line, ground_shadow, OUTLINE
from PIL import Image

W = H = 128
GX, GY = 64, 120                       # feet / ground point

SKIN = Ramp("#ec6a52", "#b8392f", "#7a2026")
SKIN_B = Ramp("#a8342c", "#86262a", "#561418")
THUMB = Ramp("#f47a60", "#c8443a", "#7a2026")
THUMB_B = Ramp("#b03c32", "#94302e", "#561418")
COAT = Ramp("#943050", "#6a1e34", "#3e0e1e")
COAT_P2 = Ramp("#c03a52", "#8e1c32", "#520c1c")
COAT_B = Ramp("#6a1e34", "#4c1426", "#2a0812")
PANTS = Ramp("#44404e", "#2a2732", "#17151c")
PANTS_B = Ramp("#2e2b36", "#1e1c24", "#100e14")
SHOE = Ramp("#6a6478", "#24222c", "#0e0d12")
GOLD = Ramp("#fff2a8", "#f0b232", "#a4661a")
HORN = Ramp("#f6eedc", "#cbbd98", "#857654")
CAP = Ramp("#54446a", "#2e2440", "#1a1426")
BEARD = Ramp("#5a2030", "#30101a", "#18060c")
DOOR = Ramp("#7a5030", "#4c301c", "#28180c")
SIGNBOX = Ramp("#3e3448", "#241c2c", "#120e18")
ROPE = Ramp("#f04a66", "#ac2040", "#5e0e22")
PAPER = Ramp("#ffffff", "#e8e0cc", "#a89c84")
CAR = Ramp("#7a9cc0", "#3e5a86", "#22304a")
RAMPS = [SKIN, SKIN_B, THUMB, THUMB_B, COAT, COAT_P2, COAT_B, PANTS, PANTS_B, SHOE, GOLD, HORN, CAP, BEARD, DOOR, SIGNBOX, ROPE, PAPER, CAR]
NEON_P1, NEON_P2 = "#5fe8f0", "#ff4fa8"     # rim light from the street signs


def grid(rows, w):
    for i, r in enumerate(rows):
        if len(r) != w: print(f"  doorman map row {i} len {len(r)}: {r!r}")
    return [r.ljust(w, ".")[:w] for r in rows]


# ------------------------------------------------------------------ pixel maps
HEAD = grid([
    "....H.........................H.",
    "....HH.......................HH.",
    ".....HH.....................HH..",
    ".....HHH.....CCCCCCCC.....HHH...",
    "......HHH..CCCCCCCCCCCC..HHH....",
    ".......HHHCCCCCCCCCCCCCCHHH.....",
    "........HCCCCCCCGGGGCCCCCH......",
    ".........CCCCCCGGGGGGCCCC.......",
    ".........CCCCCCCGGGGCCCCC.......",
    ".........CCCCCCCCCCCCCCCC.......",
    "........VVVVVVVVVVVVVVVVVVVVVv..",
    ".........SSSSSSSSSSSSSSSSSSSS...",
    "........SSSSSSSSSSbbbbbbSbbbbb..",
    ".......rSSSSSSSSSSSoEESSSSoEESS.",
    "......rrSSSSSSSSSSSoEESSSSoEESS.",
    ".......rrSSSSSSSSSSSSSSSSSSSSSSS",
    "........rSSSSSSSSSSSSSSSSSSSSSnS",
    ".........SSSSSSSSSSSSSSSSSSSSSSS",
    ".........SSSSSSSSSSMMMMMMMMMMMS.",
    ".........SSSSSSSSSMTTgTTTTTTTM..",
    ".........SSSSSSSSSMTTTTTTTTTTM..",
    ".........SSSSSSSSSSMMMMMMMMMMS..",
    "..........BBBBBBBBBBBBBBBBBBBB..",
    "...........BBBBBBBBBBBBBBBBBB...",
    "............BBBBBBBBBBBBBBBB....",
    ".............BBBBBBBBBBBBB......",
    "...............BBBBBBBBB........",
    "..................BBBB..........",
], 32)
HEAD_NECK = (19, 24)                    # map point that sits on the neck
CAP_ROWS = HEAD[3:11]
CAP_CODES = "CGVv"

FIST = grid([                           # side view: palm block, four curled fingers, thumb across, brass tips
    "..SSSSSS.....",
    ".SSSSSSSFFFa.",
    "SSSSSSSSFFFFa",
    "SSSSSSSdddddd",
    "SSSSSSSSFFFFa",
    "SSSSSSSdddddd",
    "SSSSSSSSFFFFa",
    "SSSSSSSdddddd",
    "STTTTTTTTFFa.",
    "SSSSSSSTTdd..",
    ".SSSSSSSS....",
    "..SSSSSS.....",
], 13)


def rot_map(rows, cw=True):
    w = len(rows[0])
    if cw: return ["".join(rows[len(rows) - 1 - y][x] for y in range(len(rows))) for x in range(w)]
    return ["".join(rows[y][w - 1 - x] for y in range(len(rows))) for x in range(w)]


FIST_UP = rot_map(FIST, cw=False)        # knuckles up
FIST_DOWN = rot_map(FIST, cw=True)       # knuckles down (hammer)
THUMB_UP = grid([
    "....tt......",
    "...tSSt.....",
    "...tSSt.....",
    "..SSSSSSS...",
    ".SSSSSSSSS..",
    "SSSSSSSSSSS.",
    "SSSSSdSSdSS.",
    "SSSSSdSSdSS.",
    ".SSSSSSSSS..",
    "..SSSSSSS...",
], 12)
SHOE_MAP = grid([
    "..XXXXXX......",
    ".XXXXXXXXX....",
    "XXXXXXXXXXXXw.",
    "XXXXXXXXXXXXXX",
    "XXXXXXXXXXXXXX",
    "zzzzzzzzzzzzz.",
], 14)
EPAULETTE = grid([
    ".GGGGGGGGGG.",
    "GGGGGGGGGGGG",
    "fGfGfGfGfGfG",
    "f.f.f.f.f.f.",
    "f...f...f...",
], 12)
BOWTIE = grid([
    "PP...PP",
    "PPPqPPP",
    "PPPqPPP",
    "PP...PP",
], 7)
CLIPBOARD = grid([
    "...GGG.....",
    "XXXGGGXXXX.",
    "XWWWWWWWWX.",
    "XWuuuuuWWX.",
    "XWWWWWWWWX.",
    "XWuuuuWWWX.",
    "XWWWWWWWWX.",
    "XWuuuuuuWX.",
    "XWWWWWWWWX.",
    "XWuuxWWWWX.",
    "XWWWWWWWWX.",
    "XXXXXXXXXX.",
], 11)
SPARK = grid([
    "...y...",
    "...y...",
    "..yWy..",
    "yyWWWyy",
    "..yWy..",
    "...y...",
    "...y...",
], 7)
DUST = grid([
    "...ddd.....",
    ".ddDDDdd...",
    "dDDDDDDDd.d",
    "ddDDDDDDdd.",
    ".dddddddd..",
], 11)
LETTERS = {"V": ["N...N", "N...N", "N...N", ".N.N.", ".N.N.", "..N.."],
           "I": ["NNN", ".N.", ".N.", ".N.", ".N.", "NNN"],
           "P": ["NNNN.", "N...N", "NNNN.", "N....", "N....", "N...."]}


def head_cmap(p2, eyes="open"):
    eye = "#ffffff" if p2 else "#fee761"
    return dict(H=HORN.mid, C=CAP.mid, G=GOLD.mid, V="#18121e", v="#3a2e48", S=SKIN.mid, r="#7a2026",
                b="#4a1016", E=eye if eyes == "open" else "#4a1016", o="#ff8a2a" if eyes == "open" else SKIN.mid,
                n="#5a141a", M="#2a0810", T="#f0ead8", g="#ffd040", B=BEARD.mid)


# ------------------------------------------------------------------ rig helpers
def knee(hip, ankle, thigh=17, shin=16):
    """2-bone leg: the knee bends forward (to +x)."""
    dx, dy = ankle[0] - hip[0], ankle[1] - hip[1]; d = max(1e-3, math.hypot(dx, dy))
    if d >= thigh + shin: return ((hip[0] + ankle[0]) / 2, (hip[1] + ankle[1]) / 2)
    a = (thigh * thigh - shin * shin + d * d) / (2 * d); h = math.sqrt(max(0, thigh * thigh - a * a))
    mx, my = hip[0] + dx * a / d, hip[1] + dy * a / d
    nx, ny = -dy / d, dx / d                       # perpendicular; pick the side in front (+x)
    if nx < 0: nx, ny = -nx, -ny
    return (mx + nx * h, my + ny * h)


def leg(img, hip, ankle, ramp, lift=0):
    ankle = (ankle[0], ankle[1] - lift)
    k = knee(hip, ankle)
    limb(img, [hip, k, ankle], [13, 12, 10], ramp.mid)
    pmap(img, SHOE_MAP, dict(X=SHOE.mid, w="#8a8498", z="#0a090c"), int(ankle[0]) - 5, int(ankle[1]) - 2)


def fist(img, hand, kind, skin, brass=True):
    m = dict(side=FIST, up=FIST_UP, down=FIST_DOWN, thumb=THUMB_UP)[kind]
    cm = dict(S=skin.mid, F=skin.mid, d="#4a1016", t=skin.mid, T=THUMB_B.mid if skin is SKIN_B else THUMB.mid,
              a=GOLD.mid if brass else skin.mid)
    pmap(img, m, cm, int(hand[0]) - len(m[0]) // 2, int(hand[1]) - len(m) // 2)


def arm(img, sh, el, hand, coat, skin, kind="side", brass=True):
    limb(img, [sh, el], [14, 12], coat.mid)
    # sleeve to the wrist, gold cuff, then the fist
    wx, wy = el[0] + (hand[0] - el[0]) * .72, el[1] + (hand[1] - el[1]) * .72
    limb(img, [el, (wx, wy)], [12, 11], coat.mid)
    limb(img, [(wx - (hand[0] - el[0]) * .06, wy - (hand[1] - el[1]) * .06), (wx, wy)], [12, 12], GOLD.mid)
    limb(img, [(wx, wy), hand], [8, 8], skin.mid)
    fist(img, hand, kind, skin, brass)


def rope(img, pts, end=True):
    for a, b in zip(pts, pts[1:]): limb(img, [a, b], [3, 3], ROPE.mid)
    if end:
        x, y = pts[-1]
        for k in range(-1, 2): put(img, x + k, y + 2, GOLD.mid); put(img, x + k, y + 3, GOLD.mid)


def sign(img, x0, y0, p2, f):
    """the club's VIP sign on two posts above the door; phase 2: cracked, half dark, sparking."""
    for x in (x0 + 6, x0 + 24):
        for y in range(y0 + 13, y0 + 20): put(img, x, y, "#3a3040"); put(img, x + 1, y, "#3a3040")
    for y in range(y0, y0 + 14):
        for x in range(x0, x0 + 31): put(img, x, y, SIGNBOX.mid)
    tube = ("#ffe0f0", "#ff5fb4", "#7a2058")
    lx = x0 + 5
    lit = [True, True, True]
    if p2: lit = [f % 2 == 0, False, True]
    for li, ch in enumerate("VIP"):
        rows = LETTERS[ch]
        for yy, row in enumerate(rows):
            for xx, c in enumerate(row):
                if c == "N":
                    on = lit[li]
                    put(img, lx + xx, y0 + 4 + yy, tube[1] if on else "#4a3044")
                    if on:
                        for gx, gy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                            px, py = lx + xx + gx, y0 + 4 + yy + gy
                            if x0 < px < x0 + 30 and y0 < py < y0 + 13 and img.getpixel((px, py))[:3] == rgba(SIGNBOX.mid)[:3]:
                                put(img, px, py, tube[2])
        lx += len(rows[0]) + 3
    for x in range(x0 + 2, x0 + 29):                          # a thin neon underline with a devil-tail tip
        put(img, x, y0 + 11, tube[1] if not p2 or x < x0 + 14 else "#4a3044")
    if not p2: put(img, x0 + 29, y0 + 10, tube[1]); put(img, x0 + 29, y0 + 12, tube[1])
    if p2:
        line(img, x0 + 13, y0, x0 + 18, y0 + 13, "#0a080c"); line(img, x0 + 14, y0, x0 + 19, y0 + 13, "#0a080c")
        for k, (sx, sy) in enumerate(((x0 + 15, y0 - 2), (x0 + 19, y0 - 4), (x0 + 12, y0 - 5), (x0 + 22, y0 - 1))):
            if (k + f) % 2 == 0: put(img, sx, sy, "#fee761"); put(img, sx + 1, sy - 1, "#ffffff")


def door(img, x0, y0, f, peek=False):
    for y in range(y0, y0 + 64):
        for x in range(x0, x0 + 24): put(img, x, y, DOOR.mid)
    for (px, py, pw, ph) in ((x0 + 3, y0 + 14, 18, 20), (x0 + 3, y0 + 38, 18, 22)):   # inset panels
        for x in range(px, px + pw): put(img, x, py, DOOR.lo); put(img, x, py + ph, DOOR.hi)
        for y in range(py, py + ph): put(img, px, y, DOOR.lo); put(img, px + pw, y, DOOR.hi)
    for x in range(x0 + 5, x0 + 15):                                                  # the peephole slot
        put(img, x, y0 + 6, "#0e0a10"); put(img, x, y0 + 7, "#0e0a10"); put(img, x, y0 + 8, "#0e0a10")
    if peek:                                                                          # someone is checking you out
        put(img, x0 + 8, y0 + 7, "#fee761"); put(img, x0 + 11, y0 + 7, "#fee761")
    for y in range(y0 + 34, y0 + 38): put(img, x0 + 20, y, GOLD.mid)                  # handle
    for y in (y0 + 10, y0 + 52):                                                      # hinges
        for x in range(x0, x0 + 4): put(img, x, y, "#3a3640")


# ------------------------------------------------------------------ the body
def layers(P, p2=False, f=0):
    """P: pose dict. Returns flat (back, body, front) layers."""
    back, body, front = new(W, H), new(W, H), new(W, H)
    lx, by = P.get("lean", 0), P.get("bob", 0)
    coat = COAT_P2 if p2 else COAT
    T = lambda x, y: (x + lx, y + by)                                   # upper-body transform
    # ---- back layer: door + sign, back arm, back leg
    if P.get("door", True):
        dx, dy = T(30, 34)
        door(back, int(dx), int(dy), f, P.get("peek", False))
        for y in range(int(dy) + 20, int(dy) + 24):                     # strap across his back
            for x in range(int(dx) + 22, int(dx) + 30): put(back, x, y, "#2a1a10")
        sign(back, int(dx) - 4, int(dy) - 22, p2, f)
    hip = T(62, 88)
    lb, lf = P.get("feet", (-6, 6)); kb, kf = P.get("lift", (0, 0))
    leg(back, (hip[0] - 5, hip[1]), (GX - 4 + lb, GY - 3), PANTS_B, kb)
    ba = P.get("back", ((46, 70), (44, 84), "side"))
    arm(back, T(48, 54), T(*ba[0]), T(*ba[1]), COAT_B, SKIN_B, ba[2] if len(ba) > 2 else "side", brass=False)
    # ---- body layer: front leg, coat, head
    leg(body, (hip[0] + 5, hip[1]), (GX + 4 + lf, GY - 3), PANTS, kf)
    ell(body, *T(64, 57), 21, 11, coat.mid)
    poly(body, [T(43, 57), T(85, 57), T(89, 100), T(39, 100)], coat.mid)
    for x in range(int(T(39, 0)[0]), int(T(90, 0)[0])):                 # gold hem
        put(body, x, T(0, 99)[1], GOLD.mid); put(body, x, T(0, 100)[1], GOLD.mid)
    for (ax, ay), (bx, b2) in (((70, 48), (66, 68)), ((79, 49), (75, 68))):   # lapels
        line(body, *T(ax, ay), *T(bx, b2), coat.lo); line(body, *T(ax + 1, ay), *T(bx + 1, b2), coat.lo)
    line(body, *T(64, 68), *T(64, 98), coat.lo)                         # coat seam
    for cx in (69, 77):                                                 # double row of gold buttons
        for y in (70, 77, 84, 91):
            for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)): put(body, *T(cx + a, y + b), GOLD.mid)
    for y in range(int(T(0, 50)[1]), int(T(0, 76)[1])):                # door strap over the shoulder, buckle
        for k in range(3): put(body, T(57 + k, 0)[0] + (y - by - 50) // 8, y, "#2a1a10")
    for a in range(4):
        for b in range(3): put(body, T(59 + a, 64 + b)[0] + 1, T(0, 64 + b)[1], GOLD.mid if a in (0, 3) or b in (0, 2) else "#2a1a10")
    if p2:                                                              # torn coat, seams glowing
        for (sx, sy, ex, ey) in ((46, 66, 52, 74), (82, 62, 86, 70), (50, 88, 56, 94), (72, 92, 76, 98)):
            line(body, *T(sx, sy), *T(ex, ey), "#ff8a2a"); line(body, *T(sx + 1, sy), *T(ex + 1, ey), "#fee761")
    hd = P.get("head", (0, 0)); eyes = P.get("eyes", "open")
    hx, hy = T(70 + hd[0], 46 + hd[1])
    cm = head_cmap(p2, eyes)
    if not P.get("cap", True): cm.update({c: None for c in CAP_CODES})
    pmap(body, HEAD, cm, int(hx) - HEAD_NECK[0], int(hy) - HEAD_NECK[1])
    pmap(body, BOWTIE, dict(P="#ff5fb4", q="#7a2058"), *map(int, T(70, 49)))
    if P.get("cap_at"):                                                 # the cap knocked off
        cx, cy = P["cap_at"]
        rows = CAP_ROWS
        pmap(front, rows, dict(C=CAP.mid, G=GOLD.mid, V="#18121e", v="#3a2e48"), cx, cy)
    # ---- front layer: epaulette, front arm, held things
    pmap(front, EPAULETTE, dict(G=GOLD.mid, f="#c88a22"), *map(int, T(74, 46)))
    fa = P.get("front", ((84, 70), (86, 84), "side"))
    arm(front, T(80, 54), T(*fa[0]), T(*fa[1]), coat, SKIN, fa[2] if len(fa) > 2 else "side")
    if P.get("rope"): rope(front, [T(*fa[1])] + [T(*p) if i < P.get("rope_fixed", 99) else p for i, p in enumerate(P["rope"])])
    if P.get("clip"):
        cx, cy = T(*fa[1]); pmap(front, CLIPBOARD, dict(G=GOLD.mid, X="#4a301c", W=PAPER.mid, u="#5a5a70", x="#c22a3a"), int(cx) - 2, int(cy) - 16)
    for (mp, at, cmx) in P.get("extra", ()):
        pmap(front, mp, cmx, *at)
    return back, body, front


DUSTC = dict(d="#7a6a7a", D="#a898a8")
CARMAP_C = None


def car_overhead(img, cx, by):
    """a wrecked car held upside down (pixel map, flat colours for the shading)."""
    rows = grid([
        "..wwwwwwwwwwwwwwwwwwwwwwwwwww...",
        ".BBBBBBBBBBBBBBBBBBBBBBBBBBBBB..",
        "BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB",
        "BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBRR",
        ".BBBBBBBBBBBBBBBBBBBBBBBBBBBBBB.",
        "...BBBBGGGGGGGBBBBGGGGGGGGBBBB..",
        "....BBBGGGGGGGBBBBGGGGGGGGBBB...",
        ".....BBBBBBBBBBBBBBBBBBBBBBB....",
        "..oo...............oo...........",
        ".oOOo.............oOOo..........",
        ".oOOo.............oOOo..........",
        "..oo...............oo...........",
    ], 32)
    pmap(img, rows, dict(w="#22304a", B=CAR.mid, R="#ff4a4a", G="#9ad0e8", o="#101014", O="#3a3a44"), cx - 16, by - 12, flip=True)


def render(P, p2=False, f=0, rot=None):
    back, body, front = layers(P, p2, f)
    if rot:                                                             # tilt the flat layers, then shade
        deg, piv = rot
        def pad(L):
            big = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0)); big.paste(L, (W // 2, H // 2), L)
            return big.rotate(deg, resample=Image.NEAREST, center=(piv[0] + W // 2, piv[1] + H // 2))
        back, body, front = (pad(L) for L in (back, body, front))
        ox, oy = W // 2, H // 2
        if P.get("settle"):                                             # lying: move the body back into the frame
            bb = [L.getbbox() for L in (back, body, front) if L.getbbox()]
            l = min(b[0] for b in bb); r = max(b[2] for b in bb); bot = max(b[3] for b in bb)
            ox, oy = l - (W - (r - l)) // 2, bot - 121
        back, body, front = (L.crop((ox, oy, ox + W, oy + H)) for L in (back, body, front))
        LAST['to'] = lambda x, y, d=deg, p=piv, o=(ox, oy): _rot_pt(x, y, d, p, o)
    if P.get("car"): car_overhead(front, *P["car"])
    img = new(W, H)
    sh = P.get("shadow", (64, 120, 30, 6)); ground_shadow(img, *sh)
    img.alpha_composite(finish([back, body, front], RAMPS, NEON_P2 if p2 else NEON_P1))
    for (mp, at, cmx) in P.get("over", ()): pmap(img, mp, cmx, *at)
    return img


LAST = {}


def _rot_pt(x, y, deg, piv, o):
    """where a standing-pose point ends up in a tilted frame (rotation is counter-clockwise)."""
    a = math.radians(deg); dx, dy = x - piv[0], y - piv[1]
    rx, ry = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
    return (piv[0] + rx + W // 2 - o[0], piv[1] + ry + H // 2 - o[1])


# ------------------------------------------------------------------ poses
def rope_hang(sway): return [(90 + sway, 100), (94 + sway, 108), (98 + sway, 104)]


def idle(i):
    b = [0, 0, 1, 1][i]
    return dict(bob=b, front=((85, 70), (86, 84 - b)), back=((46, 70), (44, 84 - b)), rope=rope_hang([0, 1, 1, 0][i]),
                peek=i == 2)


WALK_F = [8, 3, -3, -8, -3, 3]
WALK_L = [0, 0, 0, 0, 4, 4]


def walk(i):
    j = (i + 3) % 6
    fb, ff = WALK_F[j], WALK_F[i]
    sw = -ff * .7
    return dict(bob=[1, 0, -1, 1, 0, -1][i], lean=1, feet=(fb, ff), lift=(WALK_L[j], WALK_L[i]),
                front=((84 + sw * .4, 70), (86 + sw, 83)), back=((46 - sw * .4, 70), (44 - sw, 83)),
                rope=rope_hang(int(-sw * .6)))


def lash(i):
    return [
        dict(lean=-2, feet=(-8, 6), front=((82, 40), (72, 30), "up"), rope=[(62, 40), (56, 56), (60, 66)]),
        dict(lean=-4, bob=-1, feet=(-9, 7), front=((78, 36), (64, 24), "up"), rope=[(50, 16), (42, 28), (48, 40), (56, 36)]),
        dict(lean=5, bob=1, feet=(-10, 10), front=((98, 52), (112, 52)), back=((42, 64), (34, 74)),
             rope=[(127, 53)], extra=[(SPARK, (118, 46), dict(y="#ff5fb4", W="#ffffff"))]),
        dict(lean=3, feet=(-8, 9), front=((94, 64), (102, 74)), back=((44, 66), (38, 78)),
             rope=[(112, 92), (118, 110), (126, 116)]),
        dict(lean=1, feet=(-7, 7), front=((88, 68), (92, 80)), rope=[(98, 98), (104, 110), (108, 106)]),
    ][i]


def slam(i):
    crack = (DUST, (92, 110), DUSTC)
    return [
        dict(lean=-1, front=((88, 44), (86, 30), "up"), back=((52, 42), (56, 30), "up")),
        dict(lean=-3, bob=-3, front=((82, 30), (76, 16), "up"), back=((58, 30), (66, 16), "up"), eyes="open"),
        dict(lean=6, bob=12, feet=(-10, 8), front=((96, 78), (102, 106), "down"), back=((82, 80), (92, 106), "down"),
             over=[(DUST, (100, 112), DUSTC), (DUST, (80, 113), DUSTC)]),
        dict(lean=5, bob=10, feet=(-10, 8), front=((96, 80), (102, 106), "down"), back=((82, 82), (92, 106), "down"),
             over=[(DUST, (106, 110), DUSTC), (DUST, (74, 111), DUSTC), (DUST, (90, 106), DUSTC)]),
        dict(lean=2, bob=4, feet=(-8, 7), front=((90, 72), (94, 88)), back=((52, 72), (50, 88))),
    ][i]


def toss(i):
    return [
        dict(lean=4, bob=8, feet=(-9, 8), front=((94, 74), (100, 96), "down"), back=((80, 76), (88, 96), "down"),
             car=(98, 118)),
        dict(lean=-4, bob=-2, feet=(-9, 6), front=((82, 32), (76, 18), "up"), back=((56, 32), (58, 18), "up"), car=(64, 16)),
        dict(lean=6, bob=1, feet=(-10, 10), front=((98, 44), (112, 38)), back=((80, 50), (96, 44)),
             over=[((["wwwwwwww"]), (100, 30), dict(w="#e8edf4")), ((["wwwwww"]), (104, 50), dict(w="#e8edf4"))]),
        dict(lean=4, feet=(-9, 9), front=((94, 62), (102, 70)), back=((60, 60), (70, 68))),
        dict(lean=1, feet=(-7, 7), front=((88, 68), (90, 82)), back=((48, 68), (46, 82))),
    ][i]


def summon(i):
    return [
        dict(lean=-1, front=((90, 70), (92, 60)), clip=True),
        dict(lean=-2, front=((90, 70), (92, 58)), back=((46, 42), (44, 28), "up"), clip=True, head=(-1, 0)),
        dict(lean=-2, bob=-1, front=((90, 70), (92, 58)), back=((44, 34), (40, 18), "thumb"), clip=True,
             extra=[(SPARK, (34, 4), dict(y="#fee761", W="#ffffff")), (SPARK, (28, 14), dict(y="#ff5fb4", W="#ffffff"))]),
        dict(lean=0, front=((88, 70), (90, 80)), back=((46, 56), (44, 70)), clip=True),
        dict(front=((85, 70), (86, 84)), back=((46, 70), (44, 84)), rope=rope_hang(0)),
    ][i]


HURT = dict(lean=-4, bob=1, front=((90, 62), (96, 70)), back=((44, 62), (38, 70)), eyes="shut", head=(-2, 1))
LIE = dict(front=((84, 72), (84, 88)), back=((46, 72), (44, 88)), feet=(-2, 2))


def death(i, p2):
    """stagger (cap flies), knees, topple back, flat on his back with dust, cap lands on his face,
    a cheeky thumbs-up, the arm flops and the sign goes dark."""
    if i == 0:
        P = dict(lean=-5, bob=1, front=((92, 54), (102, 46), "up"), back=((42, 56), (32, 48), "up"), cap=False,
                 cap_at=(58, 6), eyes="shut", head=(-2, 0))
        return render(P, p2, i)
    if i == 1:
        P = dict(lean=-2, bob=16, feet=(-6, 8), front=((84, 74), (84, 90)), back=((46, 74), (44, 90)), cap=False,
                 cap_at=(46, 2), eyes="shut", head=(0, 2), shadow=(64, 120, 30, 6))
        return render(P, p2, i)
    if i in (2, 3):
        P = dict(bob=16, feet=(-6, 8), front=((84, 74), (84, 90)), back=((46, 74), (44, 90)), cap=False, eyes="shut")
        img = render(P, p2, i, rot=([25, 60][i - 2], (64, 112)))
        capx, capy = [(34, 18), (24, 40)][i - 2]
        cap = new(W, H); pmap(cap, CAP_ROWS, dict(C=CAP.mid, G=GOLD.mid, V="#18121e", v="#3a2e48"), capx, capy)
        img.alpha_composite(finish([cap], RAMPS)); return img
    P = dict(LIE, cap=i < 5, eyes="shut", settle=True, shadow=(64, 119, 48, 5), door=True)
    img = render(P, p2, i, rot=(90, (GX, GY)))
    bb = img.getbbox()
    if i == 4:
        for at in ((bb[0] - 6, 113), (bb[2] - 6, 113), (60, 115)): pmap(img, DUST, DUSTC, *at)
    if i >= 5:                                                          # the cap lands on his face
        fx_, fy_ = LAST["to"](82, 36)
        cap = new(W, H); pmap(cap, CAP_ROWS, dict(C=CAP.mid, G=GOLD.mid, V="#18121e", v="#3a2e48"), int(fx_) - 14, int(fy_) - 6)
        img.alpha_composite(finish([cap], RAMPS))
    if i == 6:                                                          # a thumbs-up from the floor
        a = new(W, H); limb(a, [(70, 100), (72, 84)], [10, 9], (COAT_P2 if p2 else COAT).mid)
        limb(a, [(72, 84), (72, 76)], [8, 8], SKIN.mid); fist(a, (72, 72), "thumb", SKIN)
        img.alpha_composite(finish([a], RAMPS))
    if i == 7:                                                          # it flops; out go the lights
        sx = bb[0] - 2
        for k in range(3): pmap(img, ["w"], dict(w="#8a8a9a"), sx + k * 3, 96 - k * 2)
    return img


ATTACKS = dict(attack_lash=lash, attack_slam=slam, attack_toss=toss, attack_summon=summon)
ATTACK_MS = [220, 200, 120, 160, 180]


def flash(img):
    """hurt frame: lighten everything except the outline."""
    out = img.copy(); px = out.load(); lc = rgba(OUTLINE)[:3]
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a > 200 and (r, g, b) != lc: px[x, y] = ((r * 3 + 255 * 2) // 5, (g * 3 + 255 * 2) // 5, (b * 3 + 255 * 2) // 5, a)
    return out


def build_doorman(anim):
    """anim(key, frames, ms, loop) from ember_enemies.build_ember_enemies."""
    for key, p2 in (("boss_doorman", False), ("boss_doorman_p2", True)):
        anim(f"{key}_idle", [render(idle(i), p2, i) for i in range(4)], [380, 300, 380, 300])
        anim(f"{key}_walk", [render(walk(i), p2, i) for i in range(6)], [120] * 6)
        for name, fn in ATTACKS.items():
            anim(f"{key}_{name}", [render(fn(i), p2, i) for i in range(5)], ATTACK_MS, False)
        anim(f"{key}_hurt", [flash(render(HURT, p2))], [100], False)
        anim(f"{key}_death", [death(k, p2) for k in range(8)], [160, 200, 110, 110, 260, 300, 420, 700], False)
