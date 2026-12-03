"""The Scarecrow Lord, boss of the Haunted Meadow (side view, faces right, flip for left).

boss_scarecrow_lord     128x128, feet at (64, 120), offset (0, -56). idle 4, walk 6, attack_sweep 5, attack_summon 5
                        (0 wind-up, 1 wind-up peak, 2 hit / crows released, 3 recovery, 4 settle), hurt 1, death 8
boss_scarecrow_lord_p2  the same animations in phase 2 (on fire)
fx_boss_sweep           128x88 scythe crescent in front of the boss, origin = boss feet at (40, 60). 3 frames
fx_telegraph_sweep      128x88 red half-ellipse on the ground, same origin. 3 frames (outline, filling, flash)
fx_telegraph_circle     48x28 red ground circle, centre (24, 14). 3 frames
fx_telegraph_circle_big 100x56 the same circle at radius 48 (the doorman's slam), centre (50, 28). 3 frames
fx_boss_fire_patch      32x20 burning straw left on the ground in phase 2, centre (16, 12). 4 frames, loop
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import P, rgba, new, put, outline, line, blob, poly, Ramp, finish, pmap, limb, ell, ground_shadow, OUTLINE
from heroes import thick, hurt

BURLAP = ["#e0c08a", "#c9a26b", "#a8824f", "#7d5c34", "#57401f"]
COAT = {"hi": "#5e5a36", "mid": "#47442a", "lo": "#33311e", "edge": "#22200f"}
STRAW = ["y2", "y1", "#c28a3a", "#8a5a24"]
FIRE = ["#fff2a0", "#fee761", "#feae34", "#f77622", "#c4501a"]


def flame(img, x, y, h, phase):
    """a small flame tongue standing on (x, y), height h."""
    for k in range(h):
        t = k / max(1, h - 1); w = max(0, round((1 - t) * 2.2))
        dx = round(math.sin(phase + k * 0.9) * (t * 1.5))
        for a in range(-w, w + 1):
            c = FIRE[min(4, int(abs(a) * 1.4 + t * 2.2))]
            put(img, x + a + dx, y - k, c)


# ------------------------------------------------------------------ THE SCARECROW LORD (128x128, creature art pass Dec 2026)
# Pixel maps (sack head, hat, gloves, boots, crow) on a rigged body, shaded with the shared rules in common.py:
# 3 tones, light from the top left, dark outline. Phase 2 is on fire, with an orange fire rim light.
W = H = 128
GX, GY = 64, 120

SACK = Ramp("#e6c894", "#c49c64", "#86643a")
HATC = Ramp("#4e4034", "#342a22", "#1c1612")
BRIM = Ramp("#3e3228", "#2a2019", "#140f0b")
BAND = Ramp("#a84a3a", "#7a2e26", "#4a1a14")
CLOTH = Ramp("#6e6a40", "#4c4a2c", "#2c2a18")          # the long coat
CLOTH_B = Ramp("#4c4a2c", "#383620", "#201e10")
TROUS = Ramp("#6a5a44", "#4a3e2e", "#2a2218")
TROUS_B = Ramp("#4a3e2e", "#352c20", "#1c1610")
GLOVE = Ramp("#9a8a6a", "#6e6248", "#3e3628")
GLOVE_B = Ramp("#6e6248", "#544a36", "#2e281c")
PATCH_R = Ramp("#b0584a", "#86403a", "#542624")
PATCH_B = Ramp("#5a72a0", "#3e5480", "#28344e")
ROPE_C = Ramp("#c8a060", "#96703c", "#5a4020")
BOOT = Ramp("#5a4636", "#3a2c22", "#1e1610")
WOOD = Ramp("#a07040", "#6e4a26", "#3e2812")
STEEL = Ramp("#f0f4fa", "#a8b4c8", "#5a6680")
CROWC = Ramp("#5a5478", "#3a3550", "#1e1a2c")
S_RAMPS = [SACK, HATC, BRIM, BAND, CLOTH, CLOTH_B, TROUS, TROUS_B, GLOVE, GLOVE_B, PATCH_R, PATCH_B, ROPE_C, BOOT, WOOD, STEEL, CROWC]
FIRE_RIM = "#ff9a3a"


def grid(rows, w):
    for i, r in enumerate(rows):
        if len(r) != w: print(f"  scarecrow map row {i} len {len(r)}: {r!r}")
    return [r.ljust(w, ".")[:w] for r in rows]


SACK_MAP = grid([
    "........KKKKKKKKKKKK..........",
    ".....KKKKKKKKKKKKKKKKKK.......",
    "...KKKKKKKKKKKKKKKKKKKKKK.....",
    "..KKKKKKKKKKKKKKKKKKKKKKKK....",
    ".KKKKKKsKKKKKKKKKKKKKKKKKKK...",
    ".KKKKKKsKKKKKKKKKKKKKKKKKKKK..",
    "KKKKKKKsKKKKKKKbbbbKKKKKKKKK..",
    "KKKKKKKsKKKKKKbEEEEbKKKXKKKXK.",
    "KKKKKKKsKKKKKKbEoEobKKKKXKXKK.",
    "KKKKKKKsKKKKKKbEEEEbKKKKKXKKK.",
    "KKKKKKKsKKKKKKbEoEobKKKKXKXKK.",
    "KKKKKKKsKKKKKKKbbbbKKKKXKKKXK.",
    "KKKKKKKsKKKKKKKKKKKKKKKKKKKKK.",
    "KKKKKKKsKKKKKKKKKKKKKKKKKKKKKK",
    ".KKKKKKsKKKKKKKKKKKKKKKKKKKKKK",
    ".KKKKKKsKKKKKMtMtMtMtMtMtMKKK.",
    ".KKKKKKsKKKKKKMMMMMMMMMMMMKKK.",
    "..KKKKKsKKKKKKtMtMtMtMtMtKKK..",
    "...KKKKsKKKKKKKKKKKKKKKKKKK...",
    "....KKKKKKKKKKKKKKKKKKKKKK....",
    ".....KKKKKKKKKKKKKKKKKKKK.....",
    "......rrrrrrrrrrrrrrrrrr......",
    "......rrrrrrrrrrrrrrrrrr......",
], 30)
SACK_NECK = (15, 22)
HAT_MAP = grid([
    "..............hh........................",
    ".............hhhh.......................",
    "..............hhhh......................",
    "...............hhhh.....................",
    "................hhhh....................",
    "................hhhhh...................",
    "...............hhhhhh...................",
    "..............hhhhhhhh..................",
    ".............hhhhhhhhhh.................",
    "............hhhhhhhhhhhh................",
    "............hhhhPPPhhhhhh...............",
    "...........hhhhhPPPhhhhhhh..............",
    "...........hhhhhhhhhhhhhhhh.............",
    "..........hhhhhhhhhhhhhhhhhh............",
    "..........RRRRRRRRRRRRRRRfRR............",
    "..........RRRRRRRRRRRRRRffRR............",
    "..BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB.....",
    "BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB..",
    ".BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB",
    "....BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB....",
], 40)
HAT_CM = dict(h=HATC.mid, P=PATCH_B.mid, R=BAND.mid, f="#1e1a2c", B=BRIM.mid)
GRIP = grid([
    "..GGGGG...",
    ".GGGGGGGG.",
    "GGGGGGGGGa",
    "GGGGGdGdGa",
    "GGGGGdGdGa",
    "GGGGGdGdGa",
    "GGGGGGGGG.",
    ".GGGGGGG..",
], 10)
CLAW = grid([                          # an open glove, long fingers up
    ".G..G..G..",
    ".G..G..G..",
    ".GG.G.GG..",
    "..GGGGG..G",
    "..GGGGGGG.",
    "..GGGGGGG.",
    "...GGGGG..",
    "....GGG...",
], 10)
CLAW_DOWN = list(reversed(CLAW))
BOOT_MAP = grid([
    "..XXXXX.......",
    ".XXXXXXX......",
    "XXXXXXXXXXX...",
    "XXXXXXXXXXXXo.",
    "XXXXXXXXXXXoyy",
    "zzzzzzzzzzzz..",
], 14)
CROW_SIT = grid([
    "........KKK...",
    ".......KKKKe..",
    "......KKKKKbb.",
    "..KKKKKKKKK...",
    ".KKKKKKKKKK...",
    "KKKKKKKKKKK...",
    "KK.KKKKKKK....",
    "K....LL.L.....",
    ".....L..L.....",
], 14)
CROW_FLY = grid([
    "KK............KK",
    ".KKK........KKK.",
    "..KKKK....KKKK..",
    "...KKKKKKKKKKKe.",
    "....KKKKKKKKKKbb",
    "......KKKKK.....",
], 16)
CROW_CM = dict(K=CROWC.mid, e="#ff4a4a", b="#e8c25a", L="#e8c25a")
STRAWC = ["#fee761", "#feae34", "#c28a3a", "#8a5a24"]


def sack_cm(fire, eyes="open"):
    glow = "#ffffff" if fire else "#feae34"
    return dict(K=SACK.mid, s="#7a5a30", b="#6a3a14", E=glow if eyes == "open" else "#6a3a14", o="#3a2010",
                X="#fff2a0" if fire else "#fee761", M="#2a1a0c", t="#e8d0a0", r=ROPE_C.mid)


def knee(hip, ankle, thigh=17, shin=16):
    dx, dy = ankle[0] - hip[0], ankle[1] - hip[1]; d = max(1e-3, math.hypot(dx, dy))
    if d >= thigh + shin: return ((hip[0] + ankle[0]) / 2, (hip[1] + ankle[1]) / 2)
    a = (thigh * thigh - shin * shin + d * d) / (2 * d); h = math.sqrt(max(0, thigh * thigh - a * a))
    mx, my = hip[0] + dx * a / d, hip[1] + dy * a / d; nx, ny = -dy / d, dx / d
    if nx < 0: nx, ny = -nx, -ny
    return (mx + nx * h, my + ny * h)


def s_leg(img, hip, ankle, ramp, lift=0):
    ankle = (ankle[0], ankle[1] - lift); k = knee(hip, ankle)
    limb(img, [hip, k, ankle], [9, 8, 7], ramp.mid)
    for j in range(3): put(img, k[0] - 2 + j * 2, k[1] + 1, PATCH_R.mid)           # a knee patch
    pmap(img, BOOT_MAP, dict(X=BOOT.mid, o="#0e0a08", y="#fee761", z="#0a0806"), int(ankle[0]) - 5, int(ankle[1]) - 2)


def straw_tuft(img, x, y, n=5, dx=0, dy=1, seed=0):
    for k in range(n):
        a = (k - n / 2) * .45 + math.atan2(dy, dx); L = 3 + (k * 7 + seed) % 3
        line(img, x, y, x + math.cos(a) * L, y + math.sin(a) * L, STRAWC[(k + seed) % 4])


def s_arm(img, sh, el, hand, cloth, glove, kind="grip", flip=False):
    limb(img, [sh, el, hand], [8, 7, 6], cloth.mid)
    straw_tuft(img, hand[0], hand[1], 4, hand[0] - el[0], hand[1] - el[1], int(sh[0]))
    m = dict(grip=GRIP, claw=CLAW, down=CLAW_DOWN)[kind]
    pmap(img, m, dict(G=glove.mid, d="#2e281c", a="#9a8a6a"), int(hand[0]) - 5, int(hand[1]) - 4, flip)


def scythe(img, hx, hy, ang, fire=False):
    """shaft through the hand at ang (deg, 0 = right, -90 = up); the blade at the far end curls back."""
    r = math.radians(ang); dx, dy = math.cos(r), math.sin(r)
    a = (hx - dx * 22, hy - dy * 22); b = (hx + dx * 40, hy + dy * 40)
    limb(img, [a, b], [3, 3], WOOD.mid)
    px, py = -dy, dx                                    # blade side
    if px < 0 and abs(dy) > .3: px, py = dy, -dx       # blade curls forward-down when held up
    pts_out, pts_in = [], []
    for k in range(13):
        t = k / 12
        cx = b[0] + px * 30 * t - dx * 9 * t * t; cy = b[1] + py * 30 * t - dy * 9 * t * t
        w = 6.5 * (1 - t) + .8
        pts_out.append((cx - dx * w * .3, cy - dy * w * .3)); pts_in.append((cx + dx * w, cy + dy * w))
    poly(img, pts_out + pts_in[::-1], STEEL.mid)
    for (x0, y0), (x1, y1) in zip(pts_out, pts_out[1:]): line(img, x0, y0, x1, y1, "#ffffff")   # the honed edge
    for k in range(3): put(img, b[0] + dx * (k - 1), b[1] + dy * (k - 1), "#5a6680")           # collar
    if fire: line(img, pts_in[3][0], pts_in[3][1], pts_in[9][0], pts_in[9][1], "#feae34")


def s_layers(P, fire=False, f=0):
    back, body, front = new(W, H), new(W, H), new(W, H)
    lx, by = P.get("lean", 0), P.get("bob", 0)
    T = lambda x, y: (x + lx, y + by)
    hip = T(62, 86)
    fb, ff = P.get("feet", (-5, 5)); kb, kf = P.get("lift", (0, 0))
    s_leg(back, (hip[0] - 4, hip[1]), (GX - 3 + fb, GY - 3), TROUS_B, kb)
    ba = P.get("back", ((48, 72), (44, 86), "down"))
    s_arm(back, T(50, 56), T(*ba[0]), T(*ba[1]), CLOTH_B, GLOVE_B, ba[2])
    if P.get("scythe_back"): scythe(back, *T(*P["hand"]), P["ang"], fire)
    s_leg(body, (hip[0] + 4, hip[1]), (GX + 3 + ff, GY - 3), TROUS, kf)
    # the long coat: narrow bony shoulders, wide ragged hem
    ell(body, *T(61, 56), 15, 7, CLOTH.mid)
    poly(body, [T(46, 56), T(76, 56), T(86, 98), T(36, 98)], CLOTH.mid)
    for x in range(int(T(36, 0)[0]), int(T(87, 0)[0])):             # torn hem: uneven tatters
        L = (x * 7 + 3) % 6
        for y in range(int(T(0, 98)[1]), int(T(0, 98)[1]) + L): put(body, x, y, CLOTH.mid)
        if L == 0: erase(body, x, T(0, 97)[1])
    for (x0, y0, w, h, rp) in ((44, 64, 8, 7, PATCH_R), (66, 82, 9, 8, PATCH_B)):  # patches with big stitches
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w): put(body, *T(x, y), rp.mid)
        for k in range(0, w, 2): put(body, *T(x0 + k, y0 - 1), "#e8d0a0"); put(body, *T(x0 + k, y0 + h), "#e8d0a0")
    for x in range(46, 80):                                           # rope belt with a knot and loose ends
        put(body, *T(x, 74), ROPE_C.mid); put(body, *T(x, 75), ROPE_C.mid)
    for k in range(6): put(body, *T(70 + (k % 2), 76 + k), ROPE_C.mid); put(body, *T(73, 76 + k), ROPE_C.mid)
    line(body, *T(58, 58), *T(60, 96), CLOTH.lo)                      # coat fold
    for k in range(9): straw_tuft(body, *T(38 + k * 6, 100 + (k * 5) % 4), 3, 0, 1, k)      # straw under the hem
    # head + hat
    hd = P.get("head", (0, 0))
    nx, ny = T(64 + hd[0], 50 + hd[1])
    sx, sy = int(nx) - SACK_NECK[0], int(ny) - SACK_NECK[1]
    straw_tuft(body, nx - 4, ny + 1, 7, 0, 1, 3)
    pmap(body, SACK_MAP, sack_cm(fire, P.get("eyes", "open")), sx, sy)
    if P.get("hat", True):
        pmap(body, HAT_MAP, HAT_CM, sx - 4 + P.get("hat_dx", 0), sy - 16 + P.get("hat_dy", 0))
    if P.get("crow", "sit") == "sit":
        pmap(body, CROW_SIT, CROW_CM, *map(int, T(40, 42 - (f % 2))))
    # front arm + scythe
    if P.get("hand") and not P.get("scythe_back") and P.get("scythe", True): scythe(front, *T(*P["hand"]), P["ang"], fire)
    if P.get("hand"):
        el = P.get("elbow") or ((72 + P["hand"][0]) / 2 + 3, (56 + P["hand"][1]) / 2 + 4)
        s_arm(front, T(72, 56), T(*el), T(*P["hand"]), CLOTH, GLOVE, P.get("kind", "grip"))
    for (mp, at, cm) in P.get("extra", ()): pmap(front, mp, cm, *at)
    return back, body, front


FIRE_SPOTS = ((50, 16, 7), (60, 22, 5), (46, 56, 6), (76, 58, 5), (40, 100, 6), (54, 102, 7), (70, 102, 5), (82, 96, 4), (62, 76, 4))


def s_render(P, fire=False, f=0):
    back, body, front = s_layers(P, fire, f)
    img = new(W, H); ground_shadow(img, 64, 120, 26, 5)
    img.alpha_composite(finish([back, body, front], S_RAMPS, FIRE_RIM if fire else None))
    if fire:
        lx, by = P.get("lean", 0), P.get("bob", 0)
        for k, (x, y, h) in enumerate(FIRE_SPOTS):
            flame(img, x + lx, y + by, h, f * 1.3 + x)
        for y in range(60, 96, 4): put(img, 44 + lx + (y * 7) % 30, y + by, "#feae34")
    for (mp, at, cm) in P.get("over", ()): pmap(img, mp, cm, *at)
    return img


WALK_F = [7, 3, -3, -7, -3, 3]
WALK_L = [0, 0, 0, 0, 4, 4]
CROWS_BURST = [(CROW_FLY, (14, 8), CROW_CM), (CROW_FLY, (92, 4), CROW_CM), (CROW_FLY, (30, 26), CROW_CM),
               (CROW_FLY, (100, 30), CROW_CM), (CROW_FLY, (58, 0), CROW_CM)]


def s_pose(anim, i):
    if anim == "idle":
        b = [0, 0, 1, 1][i]
        return dict(bob=b, hand=(80, 74), ang=-82, head=(0, [0, 0, 1, 1][i]), hat_dx=[0, 0, 0, 1][i])
    if anim == "walk":
        j = (i + 3) % 6; sw = -WALK_F[i] * .6
        return dict(bob=[1, 0, -1, 1, 0, -1][i], lean=1, feet=(WALK_F[j], WALK_F[i]), lift=(WALK_L[j], WALK_L[i]),
                    hand=(80 + sw, 74), ang=-78 + sw, back=((48 - sw * .4, 72), (44 - sw, 85), "down"),
                    head=(0, [0, 1, 0, 0, 1, 0][i]))
    if anim == "attack_sweep":
        return [
            dict(lean=-2, feet=(-7, 6), hand=(70, 42), ang=-130, scythe_back=True, back=((46, 70), (40, 80), "down")),
            dict(lean=-4, bob=-1, feet=(-8, 7), hand=(60, 32), ang=-165, scythe_back=True, elbow=(70, 40),
                 back=((44, 66), (36, 74), "down"), head=(-1, 0)),
            dict(lean=6, bob=2, feet=(-10, 10), hand=(78, 74), ang=40, elbow=(80, 62), back=((46, 64), (36, 60), "claw")),
            dict(lean=4, bob=2, feet=(-9, 9), hand=(80, 78), ang=35, elbow=(80, 66), back=((46, 66), (38, 66), "claw")),
            dict(lean=1, feet=(-6, 6), hand=(84, 74), ang=-60),
        ][i]
    if anim == "attack_summon":
        return [
            dict(lean=-1, hand=(88, 58), ang=-80, back=((40, 56), (30, 50), "claw")),
            dict(lean=-2, bob=-1, hand=(90, 36), ang=-86, elbow=(86, 48), back=((40, 42), (32, 28), "claw"), crow="gone",
                 extra=[(CROW_FLY, (30, 2), CROW_CM)]),
            dict(lean=-2, bob=-2, hand=(90, 32), ang=-88, elbow=(86, 44), back=((40, 38), (32, 22), "claw"), crow="gone",
                 eyes="open", over=CROWS_BURST),
            dict(lean=-1, hand=(88, 56), ang=-82, back=((42, 58), (34, 62), "claw"), crow="gone"),
            dict(hand=(80, 74), ang=-82, crow="gone"),
        ][i]
    raise KeyError(anim)


S_MS = {"idle": [420, 340, 420, 340], "walk": [130] * 6, "attack_sweep": [240, 220, 110, 170, 200],
        "attack_summon": [220, 220, 160, 180, 200]}


def s_death(i, fire):
    """straw bursts, he buckles, folds into an empty coat on a heap of straw; the crow lands and flies off
    with his hat."""
    if i == 0:
        P = dict(lean=-5, bob=1, hand=(88, 60), ang=-40, back=((42, 58), (34, 50), "claw"), crow="gone",
                 head=(-2, 0), extra=[(CROW_FLY, (36, 0), CROW_CM)])
        img = s_render(P, fire, i)
        for k in range(8): straw_tuft(img, 62 + (k % 4) * 4, 66 + (k // 4) * 6, 4, 1 - (k % 3), -1, k)
        return img
    if i == 1:
        P = dict(lean=-2, bob=14, feet=(-6, 8), hand=(86, 84), ang=30, back=((46, 76), (42, 92), "down"), crow="gone",
                 head=(2, 3), eyes="open")
        img = s_render(P, fire, i)
        for k in range(10): straw_tuft(img, 48 + k * 3, 92 + (k % 3) * 3, 3, (k % 3) - 1, 1, k)
        return img
    if i == 2:
        P = dict(lean=2, bob=20, feet=(-4, 10), hand=None, scythe=False, back=((48, 82), (46, 96), "down"), crow="gone",
                 head=(6, 8), eyes="shut", hat_dx=2, hat_dy=1)
        img = s_render(P, fire, i)
        heap(img, i, fire, scythe_at=(96, 112))
        return img
    img = new(W, H); ground_shadow(img, 64, 120, 30, 5)
    L = new(W, H)
    poly(L, [(34, 120), (40, 106), (56, 100), (74, 102), (90, 110), (96, 120)], CLOTH.mid)    # the empty coat
    for x in range(36, 95):
        if (x * 7) % 6 < 2: erase(L, x, 119)
    for x0, y0, rp in ((46, 108, PATCH_R), (76, 110, PATCH_B)):
        for y in range(y0, y0 + 4):
            for x in range(x0, x0 + 6): put(L, x, y, rp.mid)
    for k in range(5): limb(L, [(40 + k, 112), (30 + k * 2, 117)], [5, 5], CLOTH.mid) if k == 0 else None   # an empty sleeve
    limb(L, [(88, 112), (100, 118)], [5, 5], CLOTH.mid)
    pmap(L, SACK_MAP, sack_cm(fire, "shut"), 50, 80)                   # the head sits on top of the heap
    hat = new(W, H)
    hx, hy = [(65, 46), (65, 82), (65, 82), (65, 82), (0, 0)][i - 3]   # the hat drops back onto the head
    if i < 7:
        pmap(hat, HAT_MAP, HAT_CM, hx - 20, hy - 18)
    sc = new(W, H); scythe(sc, 98, 114, -8)
    img.alpha_composite(finish([sc, L, hat], S_RAMPS))
    heap(img, i, fire)
    if i == 5: pmap(img, CROW_FLY, CROW_CM, 70, 34)                    # the crow comes back...
    if i == 6: pmap(img, CROW_SIT, CROW_CM, 60, 50)                    # ...lands on the hat...
    if i == 7:                                                          # ...and makes off with it
        flying = new(W, H); pmap(flying, HAT_MAP, HAT_CM, 70, 22); img.alpha_composite(finish([flying], S_RAMPS))
        pmap(img, CROW_FLY, CROW_CM, 84, 12)
    if fire:
        for k in range(4 + i % 3): flame(img, 40 + k * 9, 116 - (k % 2) * 4, 5 + (k + i) % 5, i + k)
    return img


def erase(img, x, y):
    x, y = int(x), int(y)
    if 0 <= x < img.width and 0 <= y < img.height: img.putpixel((x, y), (0, 0, 0, 0))


def rot_cw(rows):
    w = len(rows[0]); return ["".join(rows[len(rows) - 1 - y][x] for y in range(len(rows))) for x in range(w)]


def heap(img, i, fire, scythe_at=None):
    """loose straw piling up on the ground."""
    n = 10 + i * 6
    for k in range(n):
        x = 34 + (k * 17) % 60; y = 114 + (k * 5) % 6
        line(img, x, y, x + 3 - (k % 4), y - 1 - (k % 2), STRAWC[k % 4])
    if scythe_at:
        sc = new(W, H); scythe(sc, scythe_at[0], scythe_at[1], -20); img.alpha_composite(finish([sc], S_RAMPS))


def s_flash(img):
    out = img.copy(); px = out.load(); lc = rgba(OUTLINE)[:3]
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a > 200 and (r, g, b) != lc: px[x, y] = ((r * 3 + 510) // 5, (g * 3 + 510) // 5, (b * 3 + 510) // 5, a)
    return out


def boss_frames(fire):
    S, A = {}, {}
    key = "boss_scarecrow_lord" + ("_p2" if fire else "")
    for anim, n in (("idle", 4), ("walk", 6), ("attack_sweep", 5), ("attack_summon", 5)):
        names = []
        for i in range(n):
            nm = f"{key}_{anim}_{i}"; S[nm] = s_render(s_pose(anim, i), fire, i); names.append(nm)
        A[f"{key}_{anim}"] = dict(frames=names, ms=S_MS[anim], loop=anim in ("idle", "walk"))
    hp = dict(lean=-4, bob=1, hand=(86, 66), ang=-50, back=((44, 62), (36, 66), "claw"), head=(-2, 1), eyes="shut")
    S[f"{key}_hurt_0"] = s_flash(s_render(hp, fire)); A[f"{key}_hurt"] = dict(frames=[f"{key}_hurt_0"], ms=[100], loop=False)
    names = []
    for i in range(8):
        n = f"{key}_death_{i}"; S[n] = s_death(i, fire); names.append(n)
    A[f"{key}_death"] = dict(frames=names, ms=[160, 200, 220, 260, 300, 260, 360, 700], loop=False)
    return S, A


# ------------------------------------------------------------------ attack effects and telegraphs
def sweep_fx(f):
    """crescent travelling along the same ground ellipse as fx_telegraph_sweep (behind -> front -> below)."""
    img = new(128, 88); cx, cy, rx, ry = 40, 60, 76, 24             # 88 tall (4 above and below) so the crescent's low tip is whole
    lead = -math.pi / 2 + (f + 1) * (math.pi / 3)                  # leading edge angle on the ground
    for y in range(88):
        for x in range(cx, 128):
            nx, ny = (x + .5 - cx) / rx, (y + .5 - cy) / ry
            r = math.hypot(nx, ny); a = math.atan2(ny, nx)
            if not (0.5 < r < 1.0) or a > lead: continue
            t = (lead - a) / 1.4                                    # fades behind the leading edge
            if t > 1: continue
            edge = (r - 0.5) / 0.5
            c = "w" if edge > .85 else "s0" if edge > .62 else "s1" if edge > .38 else "s2"
            put(img, x, y, c, int(255 * (1 - t) * (1 - f * 0.2)))
    return img


def ellipse_marks(img, cx, cy, rx, ry, fill, flash, half=False):
    for y in range(img.height):
        for x in range(img.width):
            if half and x < cx: continue
            d = ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2
            if d > 1: continue
            if d > 0.86: put(img, x, y, "w" if flash else "r2", 230)                       # rim
            elif d < fill ** 2: put(img, x, y, "r1" if flash else "r2", 150 if flash else 110)
            elif (x + y) % 4 == 0: put(img, x, y, "r3", 120)                              # hatching
    return img


def telegraph_sweep(f):
    return ellipse_marks(new(128, 88), 40, 60, 76, 24, [0, .6, 1][f], f == 2, half=True)


def telegraph_circle(f):
    return ellipse_marks(new(48, 28), 24, 14, 22, 11, [0, .6, 1][f], f == 2)


def telegraph_circle_big(f):
    """the same circle drawn at the size the doorman's slam shows it (radius 48), so it is not enlarged."""
    return ellipse_marks(new(100, 56), 50, 28, 48, 24, [0, .6, 1][f], f == 2)


def fire_patch(f):
    img = new(32, 20)
    for k in range(9):
        x = 7 + (k * 11) % 18; line(img, x, 15 + k % 3, x + 3, 14 + k % 3, STRAW[(k + 1) % 4])
    for k in range(4):
        flame(img, 9 + k * 5, 15, 4 + (k + f) % 4, f * 1.6 + k)
    return img


def build_boss():
    S, A = {}, {}
    for fire in (False, True):
        s, a = boss_frames(fire); S.update(s); A.update(a)
    for key, fn, n, ms, loop in (("fx_boss_sweep", sweep_fx, 3, [60, 60, 90], False),
                                  ("fx_telegraph_sweep", telegraph_sweep, 3, [300, 300, 120], False),
                                  ("fx_telegraph_circle", telegraph_circle, 3, [300, 300, 120], False),
                                  ("fx_telegraph_circle_big", telegraph_circle_big, 3, [300, 300, 120], False),
                                  ("fx_boss_fire_patch", fire_patch, 4, [110] * 4, True)):
        names = []
        for i in range(n):
            nm = f"{key}_{i}"; S[nm] = fn(i); names.append(nm)
        A[key] = dict(frames=names, ms=ms, loop=loop)
    return S, A


if __name__ == "__main__":
    from PIL import Image
    S, A = build_boss()
    rows = [["idle_0", "walk_0", "walk_2", "attack_sweep_0", "attack_sweep_1", "attack_sweep_2", "attack_sweep_3"],
            ["attack_summon_0", "attack_summon_1", "attack_summon_2", "hurt_0", "death_1", "death_2", "death_4"]]
    sheet = Image.new("RGBA", (98 * 7, 98 * 4 + 90), (74, 120, 70, 255))
    for p, key in enumerate(("boss_scarecrow_lord", "boss_scarecrow_lord_p2")):
        for r, row in enumerate(rows):
            for c, n in enumerate(row): sheet.alpha_composite(S[f"{key}_{n}"], (c * 98, (p * 2 + r) * 98))
    y = 98 * 4
    for i in range(3): sheet.alpha_composite(S[f"fx_telegraph_sweep_{i}"], (i * 130, y)); sheet.alpha_composite(S[f"fx_boss_sweep_{i}"], (i * 130, y))
    for i in range(3): sheet.alpha_composite(S[f"fx_telegraph_circle_{i}"], (400 + i * 50, y + 10))
    for i in range(4): sheet.alpha_composite(S[f"fx_boss_fire_patch_{i}"], (400 + i * 36, y + 50))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/boss.png")
