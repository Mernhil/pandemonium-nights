"""Demon Butler tree art.

Families recolour the Butler (idle / walk / attack / hurt): demon_butler_service (crimson livery, gold trim),
demon_butler_time (deep teal coat, brass). Subclass accessory layers on the same 48x44 grid (feet (24, 39)):
  demon_butler_service_acc_footman (silver tray), _acc_sommelier (wine bottle), _acc_valet (key ring);
  demon_butler_time_acc_chime (hand bell), _acc_rewind (gear on the shoulder), _acc_hourglass (hourglass at the hip).
Final classes: demon_butler_lord (Service colours + top hat + gold chain, no tray), demon_butler_master (Time colours + clock
  halo behind the head).
Summons: summon_imp (24x24, feet (12, 22), offset (0, -10): idle 2, walk 4, attack 3, hurt, death 4),
  summon_footman (40x40, feet (20, 37), offset (0, -17): same animations).
Effects: fx_plate (12x8 loop, spins), fx_banquet_table (40x26, ground (20, 24)), fx_wine_bottle (10x14 loop, spins),
  fx_blink (32x32 one-shot), fx_smoke (48x24 loop, ground), fx_watch_beam (16x12 loop segment, centre-left origin),
  fx_watch_hit (16x16 loop), fx_time_stop (96x48 one-shot, ground), fx_time_burst (32x32 one-shot),
  fx_bell (16x18 loop), fx_chime_ring (64x32 one-shot, ground), fx_rewind (48x48 one-shot), fx_hourglass (16x24 loop),
  fx_hourglass_zone (56x28 loop, ground).
Icons (16x16): icon_line_hellfire_1..3, icon_line_service_1..3, icon_line_timekeeping_1..3,
  icon_sub_service_footman / _sommelier / _valet, icon_sub_time_chime / _rewind / _hourglass.
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from common import P, rgba, new, put, outline, line, blob
from heroes import BUTLER, LEGS_IDLE, LEGS_WALK, LEGS_ATK, frame, hurt, FW, FH, OX, OY
from variants import remap
from mage_tree import death_of

KINDS = ("idle", "walk", "attack")
LEGS = {"idle": LEGS_IDLE, "walk": LEGS_WALK, "attack": LEGS_ATK}
MS = {"idle": [500, 500], "walk": [130] * 4, "attack": [160, 90, 200]}
GOLD = ["#fff2a0", "#fee761", "#feae34", "#c27a1a", "#7a4a10"]
BRASS = ["#f4e0a0", "#d8b060", "#a07a30", "#6a4a18"]
TEAL = ["#9af0e0", "#4ac0b0", "#2a8a88", "#1a5a60", "#103a40"]
CRIM = ["#ff8a7a", "#c8324a", "#8e1e34", "#5a1022"]
FIRE = ["#fff6c0", "#fee761", "#feae34", "#f77622", "#b83a1a"]
IMP = ["#e85a4a", "#b83a3a", "#7a2030", "#4a1020"]

COAT = ["#5a5470", "#4a4560", "#3a3550", "#2e2a3d", "#1d1a28"]
WINE = ["#8a3a5a", "#6a2444", "#4e1832", "#3a1024", "#240814"]       # dark wine livery: red family, but far from the red skin
SERVICE = {COAT[0]: WINE[0], COAT[1]: WINE[1], COAT[2]: WINE[2], COAT[3]: WINE[3], COAT[4]: WINE[4], "#6d6386": GOLD[2], "#2a2438": GOLD[3]}
TIME = {COAT[0]: TEAL[1], COAT[1]: TEAL[2], COAT[2]: TEAL[3], COAT[3]: TEAL[3], COAT[4]: TEAL[4], "#6d6386": BRASS[1], "#2a2438": BRASS[3]}


def drop_of(kind, i):
    return LEGS[kind][i][1]


def variant(S, A, key, mapping, over=(), behind=()):
    for kind in KINDS:
        names = []
        for i in range(len(BUTLER[kind])):
            im = remap(frame(BUTLER, kind, i), mapping)
            for b in behind: im = Image.alpha_composite(b(kind, i), im)
            for o in over: im = Image.alpha_composite(im, o(kind, i))
            nm = f"{key}_{kind}_{i}"; S[nm] = im; names.append(nm)
        A[f"{key}_{kind}"] = dict(frames=names, ms=MS[kind], loop=kind != "attack")
    S[f"{key}_hurt_0"] = hurt(S[f"{key}_idle_0"]); A[f"{key}_hurt"] = dict(frames=[f"{key}_hurt_0"], ms=[100], loop=False)


def layer(S, A, key, fn):
    for kind in KINDS:
        names = []
        for i in range(len(BUTLER[kind])):
            nm = f"{key}_{kind}_{i}"; S[nm] = outline(fn(kind, i)); names.append(nm)
        A[f"{key}_{kind}"] = dict(frames=names, ms=MS[kind], loop=kind != "attack")
    S[f"{key}_hurt_0"] = hurt(S[f"{key}_idle_0"]); A[f"{key}_hurt"] = dict(frames=[f"{key}_hurt_0"], ms=[100], loop=False)


# ---------------------------------------------------------------- accessory layers
def acc_tray(kind, i):
    """a silver serving tray balanced on the back hand, held up."""
    img = new(FW, FH); d = drop_of(kind, i); x, y = OX + 4, OY + 11 + d
    for xx in range(x - 4, x + 5): put(img, xx, y, "s0"); put(img, xx, y + 1, "s2")
    blob(img, x, y - 2, 3, 1.6, ["s0", "s1", "s2"])                    # cloche
    put(img, x, y - 4, GOLD[1])
    return img


def acc_bottle(kind, i):
    img = new(FW, FH); d = drop_of(kind, i); x, y = OX + 8, OY + 18 + d
    for yy in range(y, y + 6):
        for xx in range(x, x + 3): put(img, xx, yy, "#3a1a2a" if xx > x else "#6a2a4a")
    for yy in range(y - 3, y): put(img, x + 1, yy, "#3a1a2a")
    put(img, x + 1, y - 4, GOLD[2]); put(img, x, y + 2, FIRE[1])
    return img


def acc_keys(kind, i):
    img = new(FW, FH); d = drop_of(kind, i); cx, cy = OX + 12, OY + 21 + d
    for a in range(0, 360, 45): put(img, cx + math.cos(math.radians(a)) * 2, cy + math.sin(math.radians(a)) * 2, GOLD[1])
    for k, dx in enumerate((-1, 1)):
        line(img, cx + dx, cy + 2, cx + dx * 2, cy + 5, GOLD[2]); put(img, cx + dx * 2, cy + 5, GOLD[1])
    return img


def acc_bell(kind, i):
    img = new(FW, FH); d = drop_of(kind, i); x, y = OX + 3, OY + 19 + d
    swing = (i % 2) if kind == "walk" else 0
    for yy in range(4):
        w = 1 + yy // 2
        for xx in range(-w, w + 1): put(img, x + xx + swing, y + yy, BRASS[1] if xx < 0 else BRASS[2])
    put(img, x + swing, y + 4, BRASS[3]); put(img, x + swing, y - 1, BRASS[0])
    return img


def acc_gear(kind, i):
    img = new(FW, FH); d = drop_of(kind, i); cx, cy = OX + 10, OY + 13 + d
    rot = i * 22
    for a in range(0, 360, 45):
        put(img, cx + math.cos(math.radians(a + rot)) * 3.4, cy + math.sin(math.radians(a + rot)) * 3.4, BRASS[2])
    blob(img, cx, cy, 2.4, 2.4, [BRASS[0], BRASS[1], BRASS[2]]); put(img, cx, cy, BRASS[3])
    return img


def acc_hourglass(kind, i):
    img = new(FW, FH); d = drop_of(kind, i); x, y = OX + 14, OY + 18 + d
    for xx in range(x - 2, x + 3): put(img, xx, y, BRASS[2]); put(img, xx, y + 6, BRASS[2])
    for k in range(1, 6):
        w = abs(3 - k) * .7
        for xx in range(int(x - w), int(x + w) + 1): put(img, xx, y + k, "#e8d8a0" if k > 3 else "#bfe8f0")
    return img


def top_hat(kind, i):
    img = new(FW, FH); d = drop_of(kind, i); x, y = OX + 11, OY + 1 + d
    for yy in range(y - 6, y):
        for xx in range(x - 3, x + 4): put(img, xx, yy, "#1d1a28" if xx < x + 2 else "#2e2a3d")
    for xx in range(x - 3, x + 4): put(img, xx, y - 2, CRIM[1])
    for xx in range(x - 5, x + 6): put(img, xx, y, "#1d1a28")
    put(img, x - 2, y - 5, "#4a4560")
    return img


def gold_chain(kind, i):
    img = new(FW, FH); d = drop_of(kind, i)
    for k in range(6): put(img, OX + 9 + k, OY + 17 + d + abs(k - 2.5) * .5, GOLD[1] if k % 2 else GOLD[2])
    return img


def clock_halo(kind, i):
    img = new(FW, FH); d = drop_of(kind, i); cx, cy = OX + 9, OY + 3 + d
    for y in range(int(cy - 8), int(cy + 9)):
        for x in range(int(cx - 8), int(cx + 9)):
            r = math.hypot(x - cx, y - cy)
            if r <= 7.5: put(img, x, y, BRASS[1] if r > 6.4 else "#e8f0e8", 230 if r > 6.4 else 160)
    for k in range(12):
        a = math.radians(k * 30); put(img, cx + math.cos(a) * 5.4, cy + math.sin(a) * 5.4, BRASS[3])
    h = math.radians(-90 + i * 30)
    line(img, cx, cy, cx + math.cos(h) * 4, cy + math.sin(h) * 4, "#1d1a28")
    line(img, cx, cy, cx + 3, cy, BRASS[3])
    return outline(img, BRASS[3])


# ---------------------------------------------------------------- summons
def imp_frame(kind, f, big=False):
    W, H = (40, 40) if big else (24, 24)
    fx, fy = (20, 37) if big else (12, 22)
    s = 1.7 if big else 1.0
    img = new(W, H)
    bob = [0, -1, 0, -1][f] if kind == "walk" else ([0, 1][f] if kind == "idle" else [0, -1, 1][f])
    step = [(-2, 2), (0, 0), (2, -2), (0, 0)][f] if kind == "walk" else (-1, 1)
    for k, off in enumerate(step):                                          # little legs
        x = fx - 2 * s + k * 4 * s + off
        line(img, x, fy - 5 * s + bob, x, fy, IMP[2] if k == 0 else IMP[1])
        put(img, x + 1, fy, IMP[3])
    blob(img, fx, fy - 9 * s + bob, 5 * s, 5 * s, [IMP[0], IMP[1], IMP[2]])   # round body
    for k in range(int(5 * s)): put(img, fx - 2 * s + k, fy - 6 * s + bob, "#2e2a3d")    # tiny waistcoat
    hy = fy - 15 * s + bob
    blob(img, fx + 1, hy, 3.6 * s, 3.4 * s, [IMP[0], IMP[1], IMP[2]])
    for dx in (-2, 2):                                                        # horns
        put(img, fx + 1 + dx * s, hy - 3.4 * s, "#f4ecd8"); put(img, fx + 1 + dx * s * 1.3, hy - 4.4 * s, "#d8cfb4")
    put(img, fx + 2 * s, hy, FIRE[1]); put(img, fx + 3 * s, hy, FIRE[1])     # glowing eyes
    reach = [(3, -2), (7, -1), (6, 2)][f] if kind == "attack" else (4, 1)
    hx, hy2 = fx + 4 * s + reach[0] * s * .4, fy - 9 * s + bob + reach[1]
    line(img, fx + 3 * s, fy - 9 * s + bob, hx, hy2, IMP[1])
    if big:                                                                  # the footman carries a burning tray
        for xx in range(int(hx - 5), int(hx + 6)): put(img, xx, hy2 - 1, "s1"); put(img, xx, hy2, "s2")
        for k in range(3): put(img, hx - 3 + k * 3, hy2 - 2 - (f + k) % 2, FIRE[1])
    else:
        put(img, hx, hy2, FIRE[2])
    put(img, fx - 5 * s, fy - 8 * s + bob, IMP[2]); put(img, fx - 6 * s, fy - 9 * s + bob, IMP[1])   # tail
    return outline(img)


def summon(S, A, key, big):
    W, H, foot = (40, 40, (20, 37)) if big else (24, 24, (12, 22))
    walk = [imp_frame("walk", f, big) for f in range(4)]
    for name, frames, ms, loop in (("idle", [imp_frame("idle", f, big) for f in range(2)], [400, 400], True),
                                   ("walk", walk, [110] * 4, True), ("attack", [imp_frame("attack", f, big) for f in range(3)], [140, 80, 180], False),
                                   ("death", [death_of(walk[1], W, H, foot, f, FIRE[2]) for f in range(4)], [120, 140, 160, 200], False),
                                   ("hurt", [hurt(walk[0])], [100], False)):
        names = []
        for i, im in enumerate(frames): n = f"{key}_{name}_{i}"; S[n] = im; names.append(n)
        A[f"{key}_{name}"] = dict(frames=names, ms=ms, loop=loop)


# ---------------------------------------------------------------- effects
def ring(img, cx, cy, rx, ry, cols, thick=2, a=255):
    for y in range(int(cy - ry - thick - 1), int(cy + ry + thick + 2)):
        for x in range(int(cx - rx - thick - 1), int(cx + rx + thick + 2)):
            d = math.hypot((x + .5 - cx) / rx, (y + .5 - cy) / ry)
            e = abs(d - 1) * min(rx, ry)
            if e < thick: put(img, x, y, cols[min(len(cols) - 1, int(e / thick * len(cols)))], a)


def plate(f):
    img = new(12, 8)
    w = [5, 3, 1, 3][f]
    for y in range(8):
        for x in range(12):
            if ((x + .5 - 6) / max(w, 1)) ** 2 + ((y + .5 - 4) / 3) ** 2 <= 1: put(img, x, y, "s0" if x < 6 else "s1")
    put(img, 6, 4, FIRE[2]); put(img, 5, 3, FIRE[1])
    return outline(img)


def banquet_table():
    img = new(40, 26)
    for y in range(8, 14):
        for x in range(2, 38): put(img, x, y, "#e8e0d0" if y < 10 else "#c8c0b0")         # tablecloth
    for x in range(2, 38, 3): put(img, x, 14, "#c8c0b0")
    for x in (5, 34): line(img, x, 14, x, 24, "#5a3a1a")
    for k, x in enumerate((8, 15, 22, 29)):                                                # dishes and candles
        blob(img, x, 7, 2.6, 1.4, ["s0", "s2"])
        if k % 2: line(img, x, 2, x, 6, "#efe0b0"); put(img, x, 1, FIRE[1])
    return outline(img)


def wine_bottle(f):
    img = new(10, 14)
    b = new(10, 14)
    for y in range(5, 13):
        for x in range(3, 7): put(b, x, y, "#6a2a4a" if x < 5 else "#3a1a2a")
    for y in range(1, 5): put(b, 4, y, "#3a1a2a"); put(b, 5, y, "#3a1a2a")
    put(b, 4, 0, FIRE[1]); put(b, 3, 8, FIRE[2])
    b = outline(b).rotate(-f * 90, center=(5, 7), resample=0)
    img.alpha_composite(b)
    return img


def blink(f):
    img = new(32, 32); R = [4, 9, 13, 15][f]; a = [255, 220, 160, 90][f]
    rnd = random.Random(f)
    for _ in range(40 + f * 10):
        ang = rnd.uniform(0, math.tau); r = rnd.uniform(0, R)
        put(img, 16 + math.cos(ang) * r, 16 + math.sin(ang) * r, rnd.choice(["#b04aff", "#7a2ac8", FIRE[2]]), a)
    return img


def smoke(f):
    img = new(60, 28); rnd = random.Random(7)                                       # 48x24 drawing padded 6/2 so no puff is cut; centre unchanged
    for k in range(9):
        cx = 12 + k * 4.5 + math.sin(f + k) * 1.5; cy = 15 + math.cos(f * .7 + k) * 2
        r = 4 + (k * 3) % 4
        for y in range(int(cy - r), int(cy + r) + 1):
            for x in range(int(cx - r), int(cx + r) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r: put(img, x, y, "#6a6474" if y < cy else "#4a4458", 140)
    return img


def watch_beam(f):
    img = new(16, 12)
    for x in range(16):
        w = 2 + (1 if (x + f * 2) % 6 < 3 else 0)
        for y in range(6 - w, 6 + w):
            put(img, x, y, "#e8f0e8" if abs(y - 6) < w - 1 else TEAL[1], 220)
        if (x + f * 3) % 8 == 0: put(img, x, 6 - w - 1, BRASS[1])
    return img


def watch_hit(f):
    img = new(16, 16)
    ring(img, 8, 8, 5 + f % 2, 5 + f % 2, [TEAL[0], TEAL[1]], 1.5)
    h = math.radians(f * 90); line(img, 8, 8, 8 + math.cos(h) * 4, 8 + math.sin(h) * 4, BRASS[1])
    return img


def time_stop(f):
    """drawn at 2x (216x104, centre (108, 52)): the last ring is 92 px wide each side, so pocket_watch scales it r / 96."""
    Z = 2; img = new(216, 104); R = (14 + f * 8) * Z; a = [255, 230, 190, 140, 80][f]
    ring(img, 108, 52, R, R * .45, [TEAL[0], TEAL[1], TEAL[2]], 3 * Z, a)
    for k in range(24):
        ang = math.radians(k * 15)
        for dx in range(Z):
            for dy in range(Z): put(img, 108 + math.cos(ang) * (R - 5 * Z) + dx, 52 + math.sin(ang) * (R - 5 * Z) * .45 + dy, BRASS[1], a)
    return img


def time_burst(f):
    img = new(40, 40); R = [4, 8, 12, 14, 15][f]; a = [255, 240, 200, 140, 70][f]   # 40x40 so the last ring is whole
    ring(img, 20, 20, R, R, [FIRE[0], FIRE[2], TEAL[1]], 2.5, a)
    if f < 2: blob(img, 20, 20, 3, 3, ["#ffffff", FIRE[1]])
    return img


def bell(f):
    img = new(16, 18); sw = [-1, 0, 1, 0][f]
    for y in range(3, 13):
        w = 2 + (y - 3) * .45
        for x in range(int(8 - w), int(8 + w) + 1): put(img, x + sw * (y - 3) // 6, y, BRASS[1] if x < 8 else BRASS[2])
    for x in range(3, 14): put(img, x + sw, 13, BRASS[3])
    put(img, 8 + sw, 14, BRASS[0]); put(img, 8, 2, BRASS[3])
    return outline(img)


def chime_ring(f):
    """drawn at 2x (128x64, centre (64, 32)): pocket_watch scales it min(r, 160) / 64."""
    Z = 2; img = new(128, 64); R = (8 + f * 6) * Z; a = [255, 210, 160, 100][f]
    ring(img, 64, 32, R, R * .5, [BRASS[0], BRASS[1], BRASS[2]], 2 * Z, a)
    return img


def rewind(f):
    img = new(48, 48); a = [255, 230, 190, 140, 80][f]
    for k in range(80):
        t = k / 80; ang = t * math.tau * 1.5 - f * .8; r = 6 + t * 16
        put(img, 24 + math.cos(ang) * r, 24 + math.sin(ang) * r, TEAL[0] if k % 3 else BRASS[1], int(a * (1 - t * .6)))
    return img


def hourglass(f):
    img = new(16, 24)
    for x in range(3, 13): put(img, x, 1, BRASS[2]); put(img, x, 22, BRASS[2])
    for y in range(2, 22):
        w = abs(11.5 - y) * .45 + .6
        for x in range(int(8 - w), int(8 + w) + 1):
            top = y < 12
            sand = (top and y > 4 + f) or (not top and y > 19 - f)
            put(img, x, y, "#e8c870" if sand else "#bfe8f0", 230)
    put(img, 8, 12, "#e8c870")
    return outline(img, BRASS[3])


def hourglass_zone(f):
    img = new(64, 32)                                                               # 56x28 drawing padded 4/2 so the rim is whole; centre unchanged
    for y in range(32):
        for x in range(64):
            d = math.hypot((x + .5 - 32) / 26, (y + .5 - 16) / 12)
            if d <= 1: put(img, x, y, "#bfe8f0", int(40 + 50 * d))
    ring(img, 32, 16, 25, 11, [BRASS[1], BRASS[2]], 1.4, 200)
    for k in range(8):
        ang = k / 8 * math.tau + f * .3
        put(img, 32 + math.cos(ang) * 18, 16 + math.sin(ang) * 8, "#e8c870")
    return img


# ---------------------------------------------------------------- icons
def emblem(kind):
    img = new(16, 16)
    if kind == "hellfire":
        for y in range(16):
            for x in range(16):
                if ((x + .5 - 8) / 7) ** 2 + ((y + .5 - 11) / 3.5) ** 2 <= 1: put(img, x, y, FIRE[3])
        for k in range(4):
            x = 4 + k * 3
            for y in range(4 + k % 2, 11): put(img, x, y, FIRE[1] if y < 7 else FIRE[2])
    elif kind == "service":
        for x in range(2, 14): put(img, x, 11, "s0"); put(img, x, 12, "s2")
        blob(img, 8, 8, 5, 3.4, ["s0", "s1", "s2"]); put(img, 8, 4, GOLD[1])
    elif kind == "timekeeping":
        blob(img, 8, 8, 6.4, 6.4, [BRASS[0], BRASS[1], BRASS[2]])
        blob(img, 8, 8, 4.6, 4.6, ["#ffffff", "#e8f0e8"])
        line(img, 8, 8, 8, 4, "#1d1a28"); line(img, 8, 8, 11, 8, BRASS[3])
    return outline(img)


def pips(img, n):
    for k in range(n):
        x = 15 - (n - k) * 3
        for y in range(11, 15): put(img, x, y, GOLD[1]); put(img, x + 1, y, GOLD[3])
    return img


def sub_icon(kind):
    img = new(16, 16)
    pics = {"footman": imp_frame("idle", 0, True).resize((16, 16)), "sommelier": wine_bottle(0), "valet": blink(1).resize((16, 16)),
            "chime": bell(0), "rewind": rewind(1).resize((16, 16)), "hourglass": hourglass(2).resize((11, 16))}
    p = pics[kind]
    img.alpha_composite(p, ((16 - p.size[0]) // 2, (16 - p.size[1]) // 2))
    return outline(img) if kind in ("valet", "rewind") else img


def build_butler_tree():
    S, A = {}, {}
    variant(S, A, "demon_butler_service", SERVICE)
    variant(S, A, "demon_butler_time", TIME)
    for key, fn in (("demon_butler_service_acc_footman", acc_tray), ("demon_butler_service_acc_sommelier", acc_bottle),
                    ("demon_butler_service_acc_valet", acc_keys), ("demon_butler_time_acc_chime", acc_bell),
                    ("demon_butler_time_acc_rewind", acc_gear), ("demon_butler_time_acc_hourglass", acc_hourglass)):
        layer(S, A, key, fn)
    variant(S, A, "demon_butler_lord", SERVICE, over=(top_hat, gold_chain))  # no tray behind the neck (user, 3 Dec 2026)
    variant(S, A, "demon_butler_master", TIME, over=(acc_gear,), behind=(clock_halo,))
    summon(S, A, "summon_imp", False)
    summon(S, A, "summon_footman", True)
    S["fx_banquet_table"] = banquet_table()
    for key, fn, n, ms, loop in (("fx_plate", plate, 4, [60] * 4, True), ("fx_wine_bottle", wine_bottle, 4, [70] * 4, True),
                                  ("fx_blink", blink, 4, [50, 60, 70, 90], False), ("fx_smoke", smoke, 4, [180] * 4, True),
                                  ("fx_watch_beam", watch_beam, 3, [80] * 3, True), ("fx_watch_hit", watch_hit, 4, [80] * 4, True),
                                  ("fx_time_stop", time_stop, 5, [40, 50, 60, 70, 90], False), ("fx_time_burst", time_burst, 5, [40, 50, 60, 70, 90], False),
                                  ("fx_bell", bell, 4, [120] * 4, True), ("fx_chime_ring", chime_ring, 4, [50, 60, 70, 90], False),
                                  ("fx_rewind", rewind, 5, [50, 60, 70, 80, 100], False), ("fx_hourglass", hourglass, 4, [250] * 4, True),
                                  ("fx_hourglass_zone", hourglass_zone, 4, [200] * 4, True)):
        names = []
        for f in range(n): nm = f"{key}_{f}"; S[nm] = fn(f); names.append(nm)
        A[key] = dict(frames=names, ms=ms, loop=loop)
    for fam in ("hellfire", "service", "timekeeping"):
        for n in (1, 2, 3): S[f"icon_line_{fam}_{n}"] = pips(emblem(fam).copy(), n)
    for k in ("footman", "sommelier", "valet"): S[f"icon_sub_service_{k}"] = sub_icon(k)
    for k in ("chime", "rewind", "hourglass"): S[f"icon_sub_time_{k}"] = sub_icon(k)
    return S, A
