"""Mage tree art: Arcane marks, Fire line + subclasses, Necromancy family (palette, accessories,
beam, summoning circle, minions, Doctor's golem, Poison flasks, Ghost portal) and tree icons.
Sizes and anchors are listed in CLAUDE.md.
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import P, rgba, new, put, outline, line, blob, poly, Off
from heroes import MAGE, MAGE_PAL, frame, thick, hurt, GLYPHS, FW, FH, OX, OY
from variants import remap, pose

FIREC = ["#fff2a0", "#fee761", "#feae34", "#f77622", "#c4501a", "#8a3412"]
NEC = ["#e8ffe8", "#7dff9a", "#3cc46a", "#1d6a3c", "#0f3a22"]
BONE = ["#f4efe0", "#d8cfb4", "#a89c80", "#6e6450"]
ZOMB = ["#b5cfa6", "#8fae8a", "#5d7a5e", "#3a4f3c"]


def anim(S, A, key, fn, n, ms, loop):
    names = []
    for i in range(n):
        nm = f"{key}_{i}"; S[nm] = fn(i); names.append(nm)
    A[key] = dict(frames=names, ms=ms if isinstance(ms, list) else [ms] * n, loop=loop)


# ====================================================================== Arcane
def rune_mark(f):
    img = new(16, 12); g = GLYPHS[2]; a = [120, 255, 255, 110][f]
    for k in range(0, 360, 20):                                     # ground ring (perspective)
        r = math.radians(k); put(img, 8 + math.cos(r) * 6.5, 6 + math.sin(r) * 4, "b2", a)
    for yy in range(3):
        for xx in range(3):
            if g[yy][xx] == "#":
                for d in (0, 1): put(img, 5 + xx * 2 + d, 4 + yy * 1.4, "w" if f in (1, 2) else "b1", a)
    if f == 1: put(img, 8, 0, "b1"); put(img, 8, 1, "w")
    return img


# ====================================================================== Fire
def fireball(f):
    img = new(22, 16); rnd = random.Random(f)
    for k in range(9):                                              # trailing flames behind (left)
        x = 9 - k * 1.1; y = 8 + rnd.uniform(-2, 2) * (k / 9)
        put(img, x, y, FIREC[min(5, 2 + k // 2)]); put(img, x, y + (1 if k % 2 else -1), FIREC[min(5, 3 + k // 3)])
    blob(img, 13, 8, 4.6, 4.2, FIREC[:5], light=(.8, -.3))
    put(img, 15, 7, "w")
    return outline(img, "#8a3412")


def explosion(f):
    """ragged fireball that blooms, then breaks into smoke puffs."""
    img = new(48, 48); R = [6, 12, 17, 19, 20, 20][f]; rnd = random.Random(40 + f)
    if f < 4:
        for y in range(48):
            for x in range(48):
                dx, dy = x + .5 - 24, (y + .5 - 24) / .9
                a = math.atan2(dy, dx); r = math.hypot(dx, dy)
                edge = R * (1 + .22 * math.sin(5 * a + f * 1.7) + .12 * math.sin(11 * a - f))
                if r > edge: continue
                t = r / edge + (BAYER_N(x, y) - .5) * .25 + f * .12
                c = FIREC[min(5, max(0, int(t * 5)))]
                if f == 3 and t > .9: c = "#4a4060"
                put(img, x, y, c)
    if f >= 3:                                                      # smoke puffs drifting outwards
        for k in range(7):
            a = k / 7 * 6.28 + .4; r = R * (.7 + (f - 3) * .25)
            blob(img, 24 + math.cos(a) * r, 24 + math.sin(a) * r * .9, 3.5 - (f - 3), 3 - (f - 3), ["#8a8098", "#5a5470", "#3a3550"])
    for k in range(6 + f * 2):                                      # embers
        a = rnd.uniform(0, 6.28); r = R * rnd.uniform(1.0, 1.3)
        put(img, 24 + math.cos(a) * r, 24 + math.sin(a) * r * .9, rnd.choice(FIREC[:3]))
    if f == 0: blob(img, 24, 24, 4, 4, ["w", FIREC[0]])
    return img


def BAYER_N(x, y):
    return [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]][y % 4][x % 4] / 16


def phoenix(f):
    img = new(32, 28); bob = [0, -1, 0, 1][f]
    blob(img, 16, 15 + bob, 5, 3.5, FIREC[1:5])                     # body
    blob(img, 22, 12 + bob, 2.6, 2.4, FIREC[:4])                    # head
    put(img, 23, 11 + bob, "k"); put(img, 25, 12 + bob, "y2"); put(img, 26, 13 + bob, "#c27a1a")
    for k in range(3): line(img, 22 - k, 10 + bob, 20 - k * 2, 6 + bob - k, FIREC[k + 1])          # crest
    wing = [(-8, -9), (-4, -4), (2, 4), (-4, -2)][f]
    for j in range(5):                                              # flame wing, layered feathers
        line(img, 15 - j, 13 + bob, 12 + wing[0] - j * 2, 13 + bob + wing[1] + (j if wing[1] < 0 else -j), FIREC[min(5, 1 + j)])
    for k in range(6):                                              # long tail flames
        line(img, 11, 16 + bob, 2 + k, 18 + bob + k % 3 + (f + k) % 2, FIREC[min(5, 2 + k // 2)])
    return outline(img, "#8a3412")


def scorch(f):
    img = new(24, 12)
    for y in range(12):
        for x in range(24):
            d = ((x + .5 - 12) / 11) ** 2 + ((y + .5 - 6) / 5) ** 2
            if d <= 1: put(img, x, y, "#2a1414" if d > .4 else "#3a1a14", 200)
    rnd = random.Random(f)
    for _ in range(5):                                              # smouldering spots
        x, y = rnd.randint(4, 19), rnd.randint(3, 8); put(img, x, y, rnd.choice(FIREC[1:4]))
    for k in range(2): put(img, 6 + k * 9 + f, 3 - (f + k) % 3, FIREC[2], 200)
    return img


def meteor_fall(f):
    img = new(20, 40)
    for k in range(26):                                             # long trail coming from the top-left
        x = 4 + k * .35; y = 2 + k
        w = 1 + k // 9
        for d in range(-w, w + 1): put(img, x + d, y, FIREC[min(5, 5 - k // 6 + (d != 0))], 160 + k * 3)
    blob(img, 13, 31, 5, 5, ["#fff2a0", "#feae34", "#8a5a3c", "#4f3218"], light=(.4, -.9))
    put(img, 12, 29 + f % 2, "w")
    return outline(img, "#4f3218")


def meteor_impact(f):
    img = new(64, 40); R = [8, 18, 26, 29, 30][f]; rnd = random.Random(70 + f)
    for y in range(40):
        for x in range(64):
            d = ((x + .5 - 32) / R) ** 2 + ((y + .5 - 28) / (R * .4)) ** 2
            if d <= 1 and f < 4: put(img, x, y, FIREC[min(5, int(d * 4) + (1 if f > 1 else 0))])
    for k in range(12):                                             # rock debris flying
        a = rnd.uniform(3.4, 6.0); r = R * rnd.uniform(.5, 1.1)
        put(img, 32 + math.cos(a) * r, 28 + math.sin(a) * r * .9 - f * 2, rnd.choice(["#8a5a3c", "#4f3218", FIREC[2]]))
    if f >= 3:
        for k in range(16): a = k / 16 * 6.28; put(img, 32 + math.cos(a) * R, 28 + math.sin(a) * R * .4, "#2a1414", 220)
    return img


# ====================================================================== Necromancy: palette + accessories
NECRO_MAP = {"b1": NEC[1], "b2": NEC[2], "b3": NEC[3],
             MAGE_PAL["1"]: "#8a7f9a", MAGE_PAL["2"]: "#5e5470", MAGE_PAL["3"]: "#43394f",
             MAGE_PAL["4"]: "#2e2638", MAGE_PAL["5"]: "#1a1520"}


def acc_doctor(kind, i):
    """Doctor subclass: a stained leather apron with stitches over the robe front."""
    drop, sway, _ = pose(kind, i)
    img = new(FW, FH); v = Off(img, OX, OY)
    for y in range(15, 29):
        xl = 11 + (1 if y < 17 else 0); xr = 17 + (y - 15) // 5
        for x in range(xl, xr + 1):
            c = "#7a4a3a" if x > xl else "#5a3428"
            if (x * 5 + y * 3) % 17 == 0: c = "#6e1a2c"             # stains
            put(v, x, y + drop, c)
        if y % 3 == 0: put(v, xl + 2, y + drop, "#c9a26b"); put(v, xl + 3, y + drop - 1 if y > 15 else y + drop, "#c9a26b")
    line(v, 12, 15 + drop, 15, 11 + drop, "#5a3428")                 # neck strap
    return img


def acc_poison(kind, i):
    """Poison subclass: a bandolier of three flasks across the chest."""
    drop, _, _ = pose(kind, i)
    img = new(FW, FH); v = Off(img, OX, OY)
    line(v, 10, 13 + drop, 18, 21 + drop, "#5a3428"); line(v, 10, 14 + drop, 18, 22 + drop, "#3a2418")
    for k, col in enumerate(("#7dff9a", "#c86bff", "#fee761")):
        x, y = 11 + k * 3, 15 + k * 3 + drop
        for a, b in ((0, 0), (1, 0), (0, 1), (1, 1), (0, 2), (1, 2)): put(v, x + a, y + b, col if b else "w")
        put(v, x, y - 1, "#8a5a3c")
    return outline(img)


GH_ORBIT = {"idle": [30, 210], "walk": [0, 90, 180, 270], "attack": [120, 200, 280]}


def acc_ghost(kind, i):
    """Ghost subclass: two small spirits circling the hood."""
    drop, _, _ = pose(kind, i)
    img = new(FW, FH); v = Off(img, OX, OY)
    for k in range(2):
        a = math.radians(GH_ORBIT[kind][i] + k * 180)
        cx, cy = 10 + math.cos(a) * 8, 6 + drop + math.sin(a) * 3
        for dx, dy, c in ((0, 0, "#e8f4ff"), (1, 0, "#e8f4ff"), (0, 1, "#b8d4f0"), (1, 1, "#b8d4f0"), (-1, 2, "#8aa8d0"), (0, 2, "#b8d4f0")):
            put(v, cx + dx, cy + dy, c, 220)
        put(v, cx, cy, "k")
    return img


NECRO_ACC = {"doctor_apron": acc_doctor, "poison_flasks": acc_poison, "ghost_spirits": acc_ghost}


# ====================================================================== Necromancy effects
def necro_beam(f):
    """16x12 segment, tile it along the beam (repeat in x) and rotate the node to aim."""
    img = new(16, 12)
    for x in range(16):
        w = 2.5 + math.sin((x + f * 4) * .8) * 1.2
        for y in range(12):
            d = abs(y + .5 - 6)
            if d <= w + 1.5: put(img, x, y, NEC[3] if d > w else NEC[2] if d > w * .5 else NEC[1] if d > .8 else NEC[0])
    for k in range(2): put(img, (f * 4 + k * 8) % 16, 2 + k * 7, NEC[1])
    return img


def beam_hit(f):
    img = new(16, 16)
    for k in range(6 + f * 2):
        a = k / (6 + f * 2) * 6.28 + f; r = 3 + f * 1.6
        put(img, 8 + math.cos(a) * r, 8 + math.sin(a) * r, NEC[1 + f % 2])
    blob(img, 8, 8, 2.5 - f * .5, 2.5 - f * .5, [NEC[0], NEC[1]])
    return img


def circle(img, cx, cy, rx, ry, progress, glow, spin):
    for k in range(0, int(360 * progress), 3):                      # rim
        r = math.radians(k - 90)
        put(img, cx + math.cos(r) * rx, cy + math.sin(r) * ry, NEC[1] if glow else NEC[2])
        put(img, cx + math.cos(r) * (rx - 2), cy + math.sin(r) * (ry - 1.2), NEC[3])
    if progress >= 1:
        for k in range(8):                                          # runes on the rim, slowly turning
            r = math.radians(k * 45 + spin); g = GLYPHS[k % 5]
            gx, gy = cx + math.cos(r) * (rx - 5) - 1, cy + math.sin(r) * (ry - 3) - 1
            for yy in range(3):
                for xx in range(3):
                    if g[yy][xx] == "#": put(img, gx + xx, gy + yy * .7, NEC[0] if glow else NEC[1])
        for k in range(3):                                          # inner star
            a = math.radians(k * 120 + spin * 2); b = math.radians(k * 120 + 120 + spin * 2)
            line(img, cx + math.cos(a) * rx * .55, cy + math.sin(a) * ry * .55, cx + math.cos(b) * rx * .55, cy + math.sin(b) * ry * .55, NEC[3])


def circle_open(f):
    img = new(64, 32); circle(img, 32, 16, 30, 14, [.25, .5, .8, 1][f], f == 3, 0); return img


def circle_loop(f):
    img = new(64, 32)
    for y in range(32):
        for x in range(64):
            if ((x + .5 - 32) / 28) ** 2 + ((y + .5 - 16) / 12.5) ** 2 <= 1: put(img, x, y, NEC[4], 90)
    circle(img, 32, 16, 30, 14, 1, f % 2 == 0, f * 11)
    for k in range(3): put(img, 20 + k * 12, 14 - (f + k) % 4 * 2, NEC[1])
    return img


def circle_pop(f):
    """the circle closes: dark centre collapses, then a burst of green light rises."""
    img = new(64, 48); oy = 32
    if f < 2:
        for y in range(48):
            for x in range(64):
                if ((x + .5 - 32) / (28 - f * 10)) ** 2 + ((y + .5 - oy) / (12.5 - f * 4)) ** 2 <= 1: put(img, x, y, NEC[4], 200)
        circle(img, 32, oy, 30 - f * 10, 14 - f * 4, 1, True, f * 20)
    else:
        h = [30, 40, 20][f - 2]; w = [10, 6, 3][f - 2]
        for y in range(oy - h, oy + 2):
            for x in range(32 - w, 32 + w + 1):
                d = abs(x - 32) / max(1, w)
                put(img, x, y, NEC[0] if d < .3 else NEC[1] if d < .7 else NEC[2], 255 - (f - 2) * 70)
        for k in range(10):
            a = k / 10 * 6.28; r = 10 + (f - 2) * 8
            put(img, 32 + math.cos(a) * r, oy + math.sin(a) * r * .45, NEC[1], 200)
    return img


def eat(f):
    """an enemy being eaten: dark hands pull down, a flash of light shoots up (32x48, ground at y 40)."""
    img = new(32, 48)
    if f < 3:
        for k in range(4):                                          # grasping shadow hands
            x = 8 + k * 5; top = 40 - (8 + f * 4) + (k % 2) * 2
            line(img, x, 40, x + (1 if k < 2 else -1), top, NEC[4]); put(img, x - 1, top, NEC[4]); put(img, x + 1, top, NEC[4])
    if f >= 2:
        h = [16, 36, 44, 30][f - 2] if f - 2 < 4 else 20; w = [2, 5, 3, 1][min(3, f - 2)]
        for y in range(40 - h, 41):
            for x in range(16 - w, 16 + w + 1):
                d = abs(x - 16) / max(1, w); put(img, x, y, "w" if d < .35 else NEC[0] if d < .7 else NEC[1])
    for k in range(5 + f):
        a = k * 1.3 + f; put(img, 16 + math.cos(a) * (6 + f * 2), 40 + math.sin(a) * 2.5, NEC[1 + k % 2])
    return img


# ---------------------------------------------------------------- minions and the Doctor's golem
def humanoid(W, H, foot, f, kind, cfg):
    """generic side-view body. kind: walk (4) | attack (3)."""
    img = new(W, H); fx, fy = foot
    if kind == "idle":
        bob, legs = [0, 1][f], (0, 0)
    else:
        bob = [0, -1, 0, -1][f] if kind == "walk" else [0, 0, 1][f]
        legs = [(-3, 3), (0, 0), (3, -3), (0, 0)][f] if kind == "walk" else [(-1, 1), (-3, 3), (-2, 2)][f]
    hip = (fx, fy - cfg["leg"] + bob)
    for off, col in ((legs[0], cfg["leg_c"][1]), (legs[1], cfg["leg_c"][0])):
        if cfg.get("leg_r"):
            st = cfg.get("stance", 0) * (1 if col == cfg["leg_c"][0] else -1)
            limb(img, (hip[0] + st * .6, hip[1]), (fx + off + st, fy - 2), cfg["leg_r"], [col, col, cfg["foot"]])
            for k in range(-3, 4): put(img, fx + off + st + k, fy, cfg["foot"]); put(img, fx + off + st + k, fy - 1, cfg["foot"])
            continue
        else:
            thick(img, hip[0] + (1 if col == cfg["leg_c"][0] else -1), hip[1], fx + off, fy - 1, [col] * cfg["leg_w"])
        for k in range(cfg["leg_w"] + 2): put(img, fx + off - 1 + k, fy, cfg["foot"])
    cfg["torso"](img, hip, bob, f, kind)
    sh = (hip[0] + cfg["shoulder"][0], hip[1] + cfg["shoulder"][1])
    reach = ([(3, 6), (3, 6)][f] if kind == "idle" else [(5, 4), (6, 3), (5, 5), (6, 3)][f] if kind == "walk"
             else [(-2, -4), (9, -2), (8, 3)][f])
    hand = (sh[0] + reach[0] * cfg["arm"], sh[1] + reach[1] * cfg["arm"])
    limb(img, sh, hand, cfg["arm_r"], cfg["arm_c"])
    if cfg.get("bony"):
        fingers(img, sh, hand, cfg["hand"])
    else:
        fist(img, sh, hand, cfg["arm_r"], cfg["hand"], cfg["arm_c"][-1])
    return outline(img)


def fist(img, sh, hand, r, skin, dark):
    """a closed hand at the end of the arm: a blocky fist, knuckles on the leading edge, thumb on top."""
    dx, dy = hand[0] - sh[0], hand[1] - sh[1]
    n = math.hypot(dx, dy) or 1
    ux, uy = dx / n, dy / n
    w, h = max(2, round(r + 1.5)), max(2, round(r + 1))
    cx, cy = hand[0] + ux * 1.5, hand[1] + uy * 1.5
    for yy in range(-h // 2, h - h // 2):
        for xx in range(-w // 2, w - w // 2):
            if abs(xx) == w // 2 and abs(yy) == h // 2 and w > 3:
                continue                                              # round off the corners a little
            put(img, cx + xx, cy + yy, skin)
    for k in range(-h // 2, h - h // 2):                               # knuckle line where the fist leads
        put(img, cx + ux * (w // 2) - (uy * k if abs(ux) < .5 else 0), cy + uy * (h // 2) + (k if abs(ux) >= .5 else 0), dark)
    put(img, cx - ux, cy - h // 2 - 1, skin)                           # thumb


def fingers(img, sh, hand, col):
    """a bony hand: three short finger bones splayed from the wrist."""
    dx, dy = hand[0] - sh[0], hand[1] - sh[1]
    a = math.atan2(dy, dx)
    for k in (-0.45, 0.0, 0.45):
        for d in range(1, 4):
            put(img, hand[0] + math.cos(a + k) * d, hand[1] + math.sin(a + k) * d, col)


def limb(img, a, b, r, cols):
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
    for i in range(n + 1):
        t = i / n; cx, cy = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        for dy in range(-int(r) - 1, int(r) + 2):
            for dx in range(-int(r) - 1, int(r) + 2):
                if dx * dx + dy * dy <= r * r + .5:
                    put(img, cx + dx, cy + dy, cols[min(len(cols) - 1, max(0, int((dy + r) / (2 * r + .01) * len(cols))))])


def skel_torso(img, hip, bob, f, kind):
    x, y = hip
    for k in range(4): line(img, x - 3, y - 4 - k * 2, x + 3, y - 4 - k * 2, BONE[1]); put(img, x, y - 4 - k * 2, BONE[3])   # ribs
    line(img, x, y, x, y - 12, BONE[2])
    blob(img, x + 1, y - 16, 4, 3.6, BONE[:3])                       # skull
    put(img, x + 2, y - 17, NEC[1]); put(img, x + 4, y - 17, NEC[1])  # glowing eyes
    for k in range(3): put(img, x + 2 + k, y - 13, BONE[3] if k % 2 else BONE[1])


SKEL = dict(bony=True, leg=9, leg_c=(BONE[1], BONE[2]), leg_w=1, foot=BONE[2], torso=skel_torso, shoulder=(1, -11), arm=0.9,
            arm_c=[BONE[1]], arm_r=0.5, hand=BONE[0])


def brute_torso(img, hip, bob, f, kind):
    """a hulking zombie: barrel chest leaning forward, small head sunk between the shoulders."""
    x, y = hip
    for yy in range(y - 17, y + 1):                                  # torso: wider at the shoulders
        t = (y - yy) / 17; w = 6 + t * 4; lean = t * 3
        for xx in range(int(x - w + lean), int(x + w + lean)):
            c = ZOMB[1] if xx < x + lean else ZOMB[2]
            if xx <= x - w + lean + 1: c = ZOMB[3]
            if yy > y - 6: c = "#6b5a8a" if xx % 3 else "#4e4166"    # torn shirt hem / belt
            put(img, xx, yy, c)
    for k in range(4): put(img, x - 2 + k * 2, y - 12 + k % 2, "#c9a26b")      # stitches
    for k in range(3): put(img, x + 2 + k, y - 9, ZOMB[3])                      # rib shadow
    hx, hy = x + 7, y - 19                                           # head forward, low
    blob(img, hx, hy, 4, 3.8, ZOMB[:3])
    put(img, hx + 2, hy - 1, "#e8f27a"); put(img, hx + 2, hy + 2, "#2b3a2e"); put(img, hx + 3, hy + 2, "#2b3a2e")
    put(img, hx - 1, hy - 4, "#3a4f3c"); put(img, hx + 1, hy - 4, "#3a4f3c")  # tufts of hair


BRUTE = dict(leg=10, leg_c=("#5a3e5e", "#3e2a42"), leg_w=3, foot="#33241a", torso=brute_torso, shoulder=(6, -15), arm=1.5,
             arm_c=[ZOMB[0], ZOMB[1], ZOMB[2], ZOMB[3]], arm_r=2.2, hand=ZOMB[1])


def golem_torso(img, hip, bob, f, kind):
    x, y = hip
    for yy in range(y - 24, y + 1):                                  # dark long coat
        w = 9 + (yy - (y - 24)) // 6
        for xx in range(x - w, x + w - 1):
            put(img, xx, yy, "#2e2a3d" if xx > x - w + 1 else "#1d1a28")
    for xx in range(x - 6, x + 8): put(img, xx, y - 24, "#4a4560")
    hx, hy = x + 2, y - 30                                           # flat-topped square head
    for yy in range(hy - 7, hy + 6):
        for xx in range(hx - 6, hx + 6): put(img, xx, yy, ZOMB[1] if xx < hx + 3 else ZOMB[2])
    for xx in range(hx - 6, hx + 6): put(img, xx, hy - 7, "k"); put(img, xx, hy - 6, "#1d1a28")   # black hair fringe
    for xx in range(hx - 5, hx + 6, 2): put(img, xx, hy - 5, "#1d1a28")
    for k in range(-4, 5, 2): put(img, hx + k, hy - 2, "#3a4f3c"); put(img, hx + k + 1, hy - 3, "#3a4f3c")   # forehead stitch
    put(img, hx + 2, hy, "#e8f27a"); put(img, hx + 4, hy, "#e8f27a")
    for xx in range(hx, hx + 5): put(img, xx, hy + 3, "#2b3a2e")
    for s in (-1, 1):                                                # neck bolts
        for k in range(3): put(img, hx + s * (7 + k) - (2 if s > 0 else 0), hy + 5, "s1" if k < 2 else "s3")
    flash = kind == "attack" and f == 1
    if flash:                                                        # sparks from the bolts on the slam
        for k in range(5): put(img, hx - 10 + k * 5, hy + 1 - k % 2 * 3, "#fee761")


GOLEM = dict(leg=16, leg_c=("#3a3550", "#2a2438"), leg_w=4, foot="#1b1626", torso=golem_torso, shoulder=(5, -21), arm=2.2,
             arm_c=["#4a4560", "#2e2a3d", "#2e2a3d", "#1d1a28"], arm_r=2.6, hand=ZOMB[1])


def death_of(base, W, H, foot, f, tint):
    """falls back and dissolves into green motes."""
    rot = base.rotate([10, 40, 80, 90][f], center=foot, resample=0)
    a = [1, .8, .5, .2][f]
    rot.putalpha(rot.split()[3].point(lambda p: int(p * a)))
    out = new(W, H); out.alpha_composite(rot)
    rnd = random.Random(f)
    for _ in range(4 + f * 4):
        put(out, foot[0] + rnd.randint(-W // 3, W // 3), foot[1] - rnd.randint(0, H // 2), tint, 220)
    return out


def creature(S, A, key, W, H, foot, cfg, ms_walk):
    walk = [humanoid(W, H, foot, f, "walk", cfg) for f in range(4)]
    atk = [humanoid(W, H, foot, f, "attack", cfg) for f in range(3)]
    idle = [humanoid(W, H, foot, f, "idle", cfg) for f in range(2)]
    for name, frames, ms, loop in (("idle", idle, [500, 500], True), ("walk", walk, ms_walk, True), ("attack", atk, [180, 90, 200], False),
                                   ("death", [death_of(walk[1], W, H, foot, f, NEC[1]) for f in range(4)], [120, 140, 160, 200], False),
                                   ("hurt", [hurt(walk[0])], [100], False)):
        names = []
        for i, im in enumerate(frames): n = f"{key}_{name}_{i}"; S[n] = im; names.append(n)
        A[f"{key}_{name}"] = dict(frames=names, ms=ms, loop=loop)


# ---------------------------------------------------------------- Poison and Ghost
FLASKS = {"green": ["#e8ffe8", "#7dff9a", "#3cc46a", "#1d6a3c"], "purple": ["#f4e0ff", "#c86bff", "#8a3cc4", "#4a1d6a"],
          "yellow": ["#fffbe0", "#fee761", "#c4a23c", "#6a5a1d"], "red": ["#ffe0e0", "#ff6a6a", "#c42c3c", "#6a1420"]}


def flask(cols, f):
    img = new(14, 14); a = f * 90
    body = new(14, 14)
    blob(body, 7, 8, 3.8, 3.8, cols[:3])
    for y in range(2, 5): put(body, 6, y, "s1"); put(body, 7, y, "s2")
    put(body, 6, 1, "#8a5a3c"); put(body, 7, 1, "#8a5a3c")
    put(body, 6, 7, "w")
    body = outline(body, cols[3]).rotate(-a, center=(7, 7), resample=0)
    img.alpha_composite(body)
    return img


def poison_zone(cols, f):
    img = new(48, 24); rnd = random.Random(f)
    for y in range(24):
        for x in range(48):
            d = ((x + .5 - 24) / 22) ** 2 + ((y + .5 - 12) / 9) ** 2
            if d <= 1: put(img, x, y, cols[3] if d > .75 else cols[2], 170 if d > .75 else 130)
    for k in range(5):                                              # bubbles rising and popping
        x = 8 + (k * 9) % 32; y = 12 + (k * 5) % 6 - (f + k) % 4 * 2
        put(img, x, y, cols[1]); put(img, x + 1, y, cols[0]) if (f + k) % 4 != 3 else None
    for k in range(3): put(img, 12 + k * 12, 3 + (f + k) % 3, cols[1], 150)     # fumes
    return img


def portal(f):
    img = new(32, 40)
    for y in range(40):
        for x in range(32):
            d = ((x + .5 - 16) / 11) ** 2 + ((y + .5 - 20) / 17) ** 2
            if d <= 1:
                sw = math.sin(math.atan2(y - 20, x - 16) * 3 + d * 6 - f * 1.5)
                c = "#1a1530" if d < .3 else "#3a3a6a" if sw > .3 else "#2a2448"
                if d > .82: c = "#b8d4f0" if (x + y + f) % 3 else "#e8f4ff"
                put(img, x, y, c)
    for k in range(3): put(img, 16 + math.cos(f + k * 2) * 6, 20 + math.sin(f + k * 2) * 10, "#e8f4ff")
    return img


def ghost(f):
    img = new(16, 18); bob = [0, -1, -1, 0][f]
    for y in range(3, 16):
        for x in range(16):
            dy = y - 8 - bob
            w = 5 if dy > 0 else math.sqrt(max(0, 25 - dy * dy))
            if abs(x + .5 - 8) <= w and not (y >= 14 + bob and (x + f) % 4 < 2):     # wavy tail
                put(img, x, y, "#e8f4ff" if x < 8 else "#b8d4f0", 220)
    for x, y in ((6, 7), (10, 7)): put(img, x, y + bob, "#1a1530"); put(img, x, y + 1 + bob, "#1a1530")
    put(img, 8, 11 + bob, "#3a3a6a")
    return outline(img, "#5a6aa0")


# ---------------------------------------------------------------- tree icons (16x16)
def tree_icon(kind):
    img = new(16, 16)
    if kind == "family_arcane":
        blob(img, 8, 8, 6, 6, ["w", "b1", "b2", "b3"]); g = GLYPHS[1]
        for y in range(3):
            for x in range(3):
                if g[y][x] == "#": put(img, 7 + x, 7 + y, "w")
    elif kind == "family_fire":
        for k in range(12):
            t = k / 11; w = (1 - t) * 5
            for x in range(int(8 - w), int(8 + w) + 1): put(img, x + math.sin(t * 4) * t, 14 - k, FIREC[min(5, int(abs(x - 8) + t * 3))])
    elif kind == "family_necromancy":
        blob(img, 8, 7, 5.5, 5, BONE[:3])
        for x, y in ((6, 7), (10, 7)): put(img, x, y, NEC[1]); put(img, x, y + 1, NEC[2])
        for x in range(5, 12, 2): put(img, x, 12, BONE[1]); put(img, x, 13, BONE[2])
    elif kind == "sub_fire_companion":
        img = phoenix(0).resize((16, 14), 0); out = new(16, 16); out.alpha_composite(img, (0, 1)); return outline(out, "#8a3412")
    elif kind == "sub_fire_zone":
        for x in range(2, 14): put(img, x, 12, "#2a1414"); put(img, x, 13, "#3a1a14")
        for k in range(4): line(img, 3 + k * 3, 11, 3 + k * 3 + (k % 2), 6 + k % 3, FIREC[1 + k % 3])
    elif kind == "sub_fire_barrage":
        img = meteor_fall(0).resize((10, 20), 0).crop((0, 4, 10, 20)); out = new(16, 16); out.alpha_composite(img, (3, 0)); return out
    elif kind == "sub_necro_doctor":
        for y in range(3, 14):
            for x in range(4, 12): put(img, x, y, ZOMB[1] if x < 9 else ZOMB[2])
        for x in range(4, 12): put(img, x, 3, "k"); put(img, x, 4, "#1d1a28")
        put(img, 6, 8, "#e8f27a"); put(img, 9, 8, "#e8f27a")
        for x in (2, 3, 12, 13): put(img, x, 12, "s1")
        for k in range(4, 12, 2): put(img, k, 6, "#3a4f3c")
    elif kind == "sub_necro_poison":
        f = flask(FLASKS["green"], 0); img.alpha_composite(f.resize((16, 16), 0)); return img
    elif kind == "sub_necro_ghost":
        img = ghost(0).resize((16, 16), 0); return img
    return outline(img)


ICONS = ["family_arcane", "family_fire", "family_necromancy", "sub_fire_companion", "sub_fire_zone", "sub_fire_barrage",
         "sub_necro_doctor", "sub_necro_poison", "sub_necro_ghost"]


def build_mage_tree():
    S, A = {}, {}
    ms = {"idle": [500, 500], "walk": [130] * 4, "attack": [160, 90, 200]}
    for kind in ("idle", "walk", "attack"):
        n = len(MAGE[kind]); names = []
        for i in range(n): nm = f"mage_necro_{kind}_{i}"; S[nm] = remap(frame(MAGE, kind, i), NECRO_MAP); names.append(nm)
        A[f"mage_necro_{kind}"] = dict(frames=names, ms=ms[kind], loop=kind != "attack")
        for acc, fn in NECRO_ACC.items():
            names = []
            for i in range(n): nm = f"mage_necro_acc_{acc}_{kind}_{i}"; S[nm] = fn(kind, i); names.append(nm)
            A[f"mage_necro_acc_{acc}_{kind}"] = dict(frames=names, ms=ms[kind], loop=kind != "attack")
    for key in ["mage_necro"] + [f"mage_necro_acc_{a}" for a in NECRO_ACC]:
        S[f"{key}_hurt_0"] = hurt(S[f"{key}_idle_0"]); A[f"{key}_hurt"] = dict(frames=[f"{key}_hurt_0"], ms=[100], loop=False)
    anim(S, A, "fx_rune_mark", rune_mark, 4, [80, 300, 300, 120], False)
    anim(S, A, "fx_fireball", fireball, 4, 80, True)
    anim(S, A, "fx_fire_explosion", explosion, 6, [40, 50, 60, 70, 80, 90], False)
    anim(S, A, "fx_phoenix", phoenix, 4, 110, True)
    anim(S, A, "fx_scorch", scorch, 4, 140, True)
    anim(S, A, "fx_meteor_fall", meteor_fall, 2, 70, True)
    anim(S, A, "fx_meteor_impact", meteor_impact, 5, [50, 60, 70, 90, 120], False)
    anim(S, A, "fx_necro_beam", necro_beam, 4, 70, True)
    anim(S, A, "fx_necro_beam_hit", beam_hit, 3, 70, True)
    anim(S, A, "fx_necro_circle_open", circle_open, 4, 70, False)
    anim(S, A, "fx_necro_circle", circle_loop, 4, 130, True)
    anim(S, A, "fx_necro_circle_pop", circle_pop, 5, [70, 70, 60, 80, 120], False)
    anim(S, A, "fx_necro_eat", eat, 5, [80, 80, 60, 80, 120], False)
    for name, cols in FLASKS.items():
        anim(S, A, f"fx_flask_{name}", lambda f, c=cols: flask(c, f), 4, 70, True)
        anim(S, A, f"fx_poison_zone_{name}", lambda f, c=cols: poison_zone(c, f), 4, 150, True)
    anim(S, A, "fx_ghost_portal", portal, 4, 110, True)
    anim(S, A, "fx_ghost", ghost, 4, 120, True)
    creature(S, A, "minion_skeleton", 32, 32, (16, 29), SKEL, [150] * 4)
    creature(S, A, "minion_brute", 48, 44, (24, 39), BRUTE, [200] * 4)
    creature(S, A, "summon_doctor_golem", 64, 64, (32, 58), GOLEM, [220] * 4)
    for k in ICONS: S[f"icon_{k}"] = tree_icon(k)
    return S, A


if __name__ == "__main__":
    from PIL import Image
    S, A = build_mage_tree()
    bg = Image.new("RGBA", (420, 300), (52, 70, 60, 255))
    for c, (k, i) in enumerate((("idle", 0), ("walk", 1), ("attack", 1))):
        im = S[f"mage_necro_{k}_{i}"]; bg.alpha_composite(im, (c * 48, 0))
        st = im.copy()
        for acc in NECRO_ACC: st = Image.alpha_composite(st, S[f"mage_necro_acc_{acc}_{k}_{i}"])
        bg.alpha_composite(st, (150 + c * 48, 0))
        for j, acc in enumerate(NECRO_ACC):
            bg.alpha_composite(Image.alpha_composite(im, S[f"mage_necro_acc_{acc}_{k}_{i}"]), (300 + j * 40, 0)) if c == 0 else None
    row = [("fx_rune_mark", 4), ("fx_fireball", 4), ("fx_scorch", 4), ("fx_meteor_fall", 2)]
    x = 0
    for key, n in row:
        for i in range(n): im = S[f"{key}_{i}"]; bg.alpha_composite(im, (x, 50)); x += im.width + 2
    x = 0
    for key, n in (("fx_fire_explosion", 6), ("fx_phoenix", 2)):
        for i in range(n): im = S[f"{key}_{i}"]; bg.alpha_composite(im, (x, 92)); x += im.width
    x = 0
    for key, n in (("fx_meteor_impact", 3), ("fx_necro_circle_open", 2), ("fx_necro_circle", 1)):
        for i in range(n): im = S[f"{key}_{i}"]; bg.alpha_composite(im, (x, 142)); x += im.width
    x = 0
    for key, n in (("fx_necro_circle_pop", 3), ("fx_necro_eat", 5)):
        for i in range(n): im = S[f"{key}_{i}"]; bg.alpha_composite(im, (x, 184)); x += im.width
    x = 0
    for key in ("minion_skeleton_walk_0", "minion_skeleton_attack_1", "minion_brute_walk_0", "minion_brute_attack_1",
                "summon_doctor_golem_walk_0", "summon_doctor_golem_attack_1"):
        im = S[key]; bg.alpha_composite(im, (x, 296 - im.height)); x += im.width
    x = 290
    for key in ("fx_necro_beam_0", "fx_necro_beam_1", "fx_necro_beam_hit_1", "fx_flask_green_0", "fx_flask_purple_1", "fx_flask_yellow_2"):
        im = S[key]; bg.alpha_composite(im, (x, 236)); x += im.width + 2
    bg.alpha_composite(S["fx_poison_zone_purple_0"], (290, 254)); bg.alpha_composite(S["fx_ghost_portal_0"], (340, 236)); bg.alpha_composite(S["fx_ghost_0"], (374, 250))
    for j, k in enumerate(ICONS): bg.alpha_composite(S[f"icon_{k}"], (250 + j * 18, 280))
    bg.resize((bg.width * 3, bg.height * 3), Image.NEAREST).save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/mage_tree.png")
