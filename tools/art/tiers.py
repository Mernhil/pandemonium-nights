"""Weapon visual tiers (Lv1-3 / Lv4-7 / Lv8), evolutions, icons and the slot machine."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import P, rgba, new, put, outline, line, blob, Off
from fx import GLYPHS, SLASH_DIRS
from weapons import sword_diag
from PIL import Image

PURPLE, DPURPLE, GOLD_D = "#8b4a9c", "#3c2147", "#c27a1a"


# ====================================================================== Holy Cleave tiers
def crescent(img, S, ang, ocx, orx, ory, shift, f, ramp, clip=None):
    c = S / 2; ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    for y in range(S):
        for x in range(S):
            dx, dy = x + .5 - c, y + .5 - c
            u, v = dx * ca + dy * sa, -dx * sa + dy * ca
            mo = ((u - ocx) / orx) ** 2 + (v / ory) ** 2
            mi = ((u - ocx + shift) / (orx - 1)) ** 2 + (v / (ory - 1)) ** 2
            if mo > 1 or mi <= 1 or u < -2: continue
            if clip and not clip(u, v): continue
            col = next(col for t, col in ramp if mo > t)
            put(img, x, y, col)


def slash(f, ang, tier):
    S = 64 if tier == 1 else 80; img = new(S, S); rnd = random.Random(f * 31 + int(ang) + tier * 7)
    k = 1.0 if tier == 1 else 1.2
    ocx, orx, ory = [(0, 20, 19), (1, 24, 21), (3, 25, 21), (5, 25, 20)][f]
    shift = [7, 9, 6, 3][f] * (1.15 if tier > 1 else 1)
    clip = (lambda u, v: v <= 6) if f == 0 else ((lambda u, v: abs(v) <= 14 * k) if f == 3 else None)
    if tier == 1:
        ramp = [(.9, "w"), (.76, "y2"), (.55, "y1"), (-9, GOLD_D)]
    else:   # Lv4+: thicker white edge, purple holy core
        ramp = [(.86, "w"), (.72, "y2"), (.56, "y1"), (.42, GOLD_D), (-9, PURPLE)]
    if f == 3: ramp = [(t, {"w": "y2", "y2": "y1", "y1": GOLD_D}.get(c, c)) for t, c in ramp]
    if tier == 3 and f in (1, 2, 3):   # Lv8: a second, smaller crescent trailing just behind
        crescent(img, S, ang, ocx - 8, orx * k * .72, ory * k * .72, shift * .8, f,
                 [(.85, "y2"), (.6, "y1"), (-9, GOLD_D)], clip)
    crescent(img, S, ang, ocx, orx * k, ory * k, shift, f, ramp, clip)
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    for _ in (range(8 + 4 * (tier - 1)) if f in (1, 2) else range(3 if f == 3 else 0)):
        t = rnd.uniform(-1.2, 1.2); r = 1.06 + rnd.uniform(0, .1)
        lu, lv = ocx + math.cos(t) * orx * k * r, math.sin(t) * ory * k * r
        px_, py_ = S / 2 + lu * ca - lv * sa, S / 2 + lu * sa + lv * ca
        if 1 <= px_ < S - 2 and 1 <= py_ < S - 2: put(img, px_, py_, rnd.choice(["w", "y2", PURPLE]))
    return img


# ====================================================================== Rune Bolt tiers
def bolt(f, tier):
    W, H = (22, 18) if tier == 1 else (32, 26)
    canvas = new(W, H); img = Off(canvas, W - 20, (H - 16) // 2); rnd = random.Random(10 + f + tier * 5)
    r = {1: 4.2, 2: 5.0, 3: 5.4}[tier]
    trail = 7 if tier == 1 else 12
    for i in range(trail):
        x = 9 - (trail - i) * 1.15 + rnd.uniform(-.4, .4); y = 8 + rnd.uniform(-1.6, 1.6)
        put(img, x, y, ["b3", "b2", "b2", "b1"][min(3, i * 4 // trail)])
    if tier >= 2:   # little glyph motes left in the trail
        g = GLYPHS[f % 5]
        for yy in range(3):
            for xx in range(3):
                if g[yy][xx] == "#": put(img, -6 + xx, 4 + yy + (f % 2) * 4, "b2")
    blob(img, 10.5, 8, r, r, ["w", "b1", "b2", "b3"], light=(.8, -.3))
    g = GLYPHS[f % len(GLYPHS)]
    for yy in range(3):
        for xx in range(3):
            if g[yy][xx] == "#": put(img, 9 + xx, 7 + yy, "w")
    if tier == 3:   # Lv8: three sparks orbiting the orb
        for k in range(3):
            a = math.radians(f * 40 + k * 120)
            put(img, 10.5 + math.cos(a) * (r + 2), 8 + math.sin(a) * (r + 2), "w")
    return outline(canvas, "b3")


def shard(f):
    canvas = new(15, 10); img = Off(canvas, 2, 2)
    for i, x in enumerate(range(0, 6)): put(img, x, 3, ["b3", "b2", "b2", "b1", "b1", "b1"][i])
    for x, y, c in ((7, 3, "w"), (8, 3, "w"), (9, 3, "b1"), (7, 2, "b1"), (7, 4, "b2"), (8, 2, "b1"), (8, 4, "b2"), (10, 3, "b1")):
        put(img, x, y, c)
    if f: put(img, 6, 2 if f == 1 else 4, "w")
    return outline(canvas, "b3")


# ====================================================================== Hellfire Pool tiers
def pool(f, tier):
    W, H = (48, 24) if tier == 1 else (60, 34)
    rx, ry = (22, 6) if tier == 1 else (27, 7.5)
    img = new(W, H); rnd = random.Random(30 + f + tier * 11); cx, cy = W / 2, H - (7 if tier == 1 else 9)
    core = "o1" if tier == 1 else "#2a0f2e"
    for y in range(H):
        for x in range(W):
            nx, ny = (x + .5 - cx) / rx, (y + .5 - cy) / ry; d = nx * nx + ny * ny
            if d > 1: continue
            n = rnd.random() * .25
            if tier == 1: col = "#3a0f1c" if d > .8 else ("r3" if d > .5 - n else ("r2" if d > .22 - n else "o1"))
            else: col = "#3a0f1c" if d > .82 else ("r3" if d > .58 - n else ("r2" if d > .4 - n else ("o1" if d > .26 - n else (PURPLE if d > .12 else core))))
            if d > .9 and (x + y + f) % 2: continue
            put(img, x, y, col)
    tongues = 9 if tier == 1 else 12
    for k in range(tongues):
        bx = cx - rx + 2 + k * (2 * rx - 4) / (tongues - 1) + rnd.uniform(-1, 1)
        h = rnd.choice([5, 7, 9, 11]) + (5 if tier == 3 else 0) - (f + k) % 3 * 2
        base = cy - 1 + rnd.uniform(-1.5, 1.5) + abs(bx - cx) / 9
        for i in range(max(2, h)):
            w_ = max(0, 2 - i // 3); x = bx + math.sin((i + f * 2 + k) * .9) * .8
            col = "y2" if i < 2 else ("y1" if i < 4 else ("o1" if i < 7 else "r2"))
            if tier >= 2 and i >= h - 3 and k % 2 == 0: col = PURPLE if i < h - 1 else "m1"   # cursed purple tips
            for dx in range(-w_ // 2, w_ // 2 + 1):
                if 0 <= base - i < H: put(img, x + dx, base - i, col)
    if tier == 3:   # Lv8: lava bubbles popping in the pool
        for k in range(4):
            bx, by = cx + rnd.uniform(-rx * .6, rx * .6), cy + rnd.uniform(-ry * .4, ry * .4)
            s = (f + k) % 4 + 1
            if s < 4:
                for a in range(0, 360, 45 if s else 90):
                    put(img, bx + math.cos(math.radians(a)) * (s + 1) * .8, by + math.sin(math.radians(a)) * (s + 1) * .5, "y2" if s < 2 else "o1")
    for _ in range(5 + tier * 2): put(img, rnd.uniform(4, W - 4), rnd.uniform(1, H * .35), rnd.choice(["y2", "o1"] + ([PURPLE] if tier > 1 else [])))
    return img


# ====================================================================== Evolutions
def dawn_wave(f, ang):
    """Judgement of Dawn: a travelling, piercing wave of light (projectile)."""
    S = 64; img = new(S, S); rnd = random.Random(f * 13 + int(ang))
    ramp = [[(.88, "w"), (.7, "w"), (.5, "y2"), (.3, "y1"), (-9, PURPLE)],
            [(.88, "w"), (.68, "y2"), (.48, "w"), (.3, "y1"), (-9, PURPLE)],
            [(.88, "w"), (.7, "y2"), (.5, "y1"), (.3, "w"), (-9, PURPLE)],
            [(.88, "w"), (.7, "w"), (.52, "y2"), (.32, "y2"), (-9, PURPLE)]][f]
    # soft purple glow behind the wave
    c = S / 2; ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    for y in range(S):
        for x in range(S):
            dx, dy = x + .5 - c, y + .5 - c; u, v = dx * ca + dy * sa, -dx * sa + dy * ca
            m = ((u - 2) / 17) ** 2 + (v / 26) ** 2; mi = ((u + 6) / 17) ** 2 + (v / 26) ** 2
            if m <= 1 and mi > 1 and (x + y) % 2 == 0: put(img, x, y, PURPLE, 140)
    crescent(img, S, ang, 0, 15, 24, 7, f, ramp)
    for _ in range(10):   # motes streaming behind
        lu, lv = rnd.uniform(-22, -6), rnd.uniform(-16, 16)
        put(img, c + lu * ca - lv * sa, c + lu * sa + lv * ca, rnd.choice(["w", "y2", "y1", PURPLE]))
    return img


def dawn_burst(f):
    S = 96; img = new(S, S); c = S / 2; R = [12, 24, 34, 41][f]
    for a in range(0, 360, 2):
        r = math.radians(a)
        for t, col in ((0, "w"), (1, "y2"), (2, "y1"), (3, GOLD_D)):
            if f == 3 and t < 2: continue
            put(img, c + math.cos(r) * (R - t), c + math.sin(r) * (R - t), col)
    for k in range(12):   # rays
        r = math.radians(k * 30 + 15 * (f % 2))
        for d in range(R + 2, R + 2 + [3, 5, 4, 2][f]):
            if d < c - 1: put(img, c + math.cos(r) * d, c + math.sin(r) * d, "y2" if k % 2 else "w")
    if f < 2: blob(img, c, c, 6 - f * 2, 6 - f * 2, ["w", "y2"])
    return img


def sigil(f):
    """Runestorm: a rune sigil drawn on the ground (squashed circle), slowly turning."""
    W, H = 44, 28; img = new(W, H); cx, cy = W / 2, H / 2
    for R, col in ((19, "b1"), (15, "b2")):
        for a in range(0, 360, 3):
            r = math.radians(a); put(img, cx + math.cos(r) * R, cy + math.sin(r) * R * .55, col)
    for k in range(6):
        r = math.radians(k * 60 + f * 15); g = GLYPHS[k % 5]
        gx, gy = cx + math.cos(r) * 17 - 1, cy + math.sin(r) * 17 * .55 - 1
        for yy in range(3):
            for xx in range(3):
                if g[yy][xx] == "#": put(img, gx + xx, gy + yy, "w" if f % 2 == k % 2 else "b1")
    for k in range(3):   # inner triangle
        a1, a2 = math.radians(k * 120 - 90 + f * 15), math.radians((k + 1) * 120 - 90 + f * 15)
        line(img, cx + math.cos(a1) * 12, cy + math.sin(a1) * 6.6, cx + math.cos(a2) * 12, cy + math.sin(a2) * 6.6, "b2")
    put(img, cx, cy, "w")
    return img


def sigil_blast(f):
    W, H = 44, 60; img = new(W, H); cx, base = W / 2, H - 14; rnd = random.Random(f + 70)
    width = [3, 7, 9, 5][f]; top = [base - 20, base - 40, base - 42, base - 30][f]
    for y in range(int(top), int(base) + 1):
        hw = width * (0.6 + 0.4 * (y - top) / max(1, base - top))
        for x in range(int(cx - hw), int(cx + hw) + 1):
            e = abs(x + .5 - cx) / max(hw, 1)
            col = "w" if e < .35 else ("b1" if e < .7 else "b2")
            if f == 3 and (x + y) % 2: continue
            put(img, x, y, col)
    for a in range(0, 360, 4):   # ground ring
        r = math.radians(a); R = [8, 14, 18, 20][f]
        put(img, cx + math.cos(r) * R, base + math.sin(r) * R * .5, "b1" if f < 3 else "b2")
    for _ in range(10):
        g = GLYPHS[rnd.randrange(5)]; gx, gy = cx + rnd.uniform(-14, 12), rnd.uniform(top, base - 4)
        if f >= 1:
            for yy in range(3):
                for xx in range(3):
                    if g[yy][xx] == "#" and rnd.random() < .8: put(img, gx + xx, gy + yy, "b1")
    return img


def banquet_ring(f):
    """Infernal Banquet: a ring of hellfire that circles the butler permanently."""
    W, H = 104, 64; img = new(W, H); cx, cy = W / 2, 40; rx, ry = 44, 20; rnd = random.Random(f + 90)
    for a in range(0, 360, 2):
        r = math.radians(a); x, y = cx + math.cos(r) * rx, cy + math.sin(r) * ry
        for t, col in ((0, "r2"), (1, "r3"), (-1, "o1")): put(img, x, y + t, col)
    for k in range(20):
        a = math.radians(k * 18 + f * 9); bx, by = cx + math.cos(a) * rx, cy + math.sin(a) * ry
        h = [6, 9, 12, 8][(k + f) % 4] - (0 if math.sin(a) > 0 else 2)
        for i in range(h):
            w_ = max(0, 2 - i // 3); x = bx + math.sin((i + f * 2 + k) * .9) * .8
            col = "y2" if i < 2 else ("y1" if i < 4 else ("o1" if i < 7 else ("r2" if k % 3 else PURPLE)))
            for dx in range(-w_ // 2, w_ // 2 + 1): put(img, x + dx, by - i, col)
    for _ in range(12): put(img, rnd.uniform(6, W - 6), rnd.uniform(0, 22), rnd.choice(["y2", "o1", PURPLE]))
    return img


def hex_burst(f):
    S = 36; img = new(S, S); c = S / 2; rnd = random.Random(f + 120); R = [4, 9, 13, 15, 16][f]
    if f < 3: blob(img, c, c, R * .7, R * .7, ["w", "y2", "o1", "r2", "m2"][f:] or ["m2"])
    for k in range(14):
        a = rnd.uniform(0, 6.28); d = R * rnd.uniform(.6, 1.05)
        col = ["y2", "o1", "r2", PURPLE, "m3"][min(4, f + rnd.randrange(2))]
        put(img, c + math.cos(a) * d, c + math.sin(a) * d, col)
        if f < 3: put(img, c + math.cos(a) * (d - 1), c + math.sin(a) * (d - 1), col)
    if f >= 2:
        for a in range(0, 360, 10):
            if (a // 10 + f) % 3: put(img, c + math.cos(math.radians(a)) * R, c + math.sin(math.radians(a)) * R, PURPLE)
    return img


# ====================================================================== Icons (content 24x24, exported 28x28 with outline)
def fin(img):
    out = new(28, 28); out.alpha_composite(img, (2, 2)); return outline(out)


def raw_holy_cleave():
    img = new(24, 24); hx, hy = 4, 19
    for a in range(-112, 24, 3):          # thin golden motion arc sweeping around the blade
        if -62 < a < -28: continue
        r = math.radians(a)
        put(img, hx + math.cos(r) * 17, hy + math.sin(r) * 17, "w")
        put(img, hx + math.cos(r) * 16, hy + math.sin(r) * 16, "y2" if a % 2 else "y1")
    sw, _ = sword_diag(); img.alpha_composite(sw, (2, 6))
    return img


def raw_rune_bolt():
    img = new(24, 24); b = bolt(1, 2); img.alpha_composite(b, (-4, 0)); return img


def raw_hellfire():
    img = new(24, 24)
    for y in range(24):
        for x in range(24):
            nx, ny = (x + .5 - 12) / 10, (y + .5 - 20) / 3
            if nx * nx + ny * ny <= 1: put(img, x, y, "r3" if nx * nx + ny * ny > .45 else "r2")
    flame = ["....r.....", "...rr.....", "...rro....", "..rroo....", "..roooo...", ".rrooyoo..", ".rooyyyoo.",
             "rrooyYyoor", "rooyyYYyor", "rooyYYYyor", ".rooyYYor.", "..rooyoor.", "...rooor.."]
    cm = dict(r="r2", o="o1", y="y1", Y="y2")
    for y, row in enumerate(flame):
        for x, ch in enumerate(row):
            if ch in cm: put(img, x + 7, y + 6, cm[ch])
    return img


def raw_oath():
    img = new(24, 24); c = 11.5
    for k in range(8):
        a = math.radians(k * 45)
        for d in range(7, 11 if k % 2 == 0 else 9): put(img, c + math.cos(a) * d, c + math.sin(a) * d, "y2" if d < 9 else "y1")
    blob(img, c + .5, c + .5, 6, 6, ["w", "y2", "y1", GOLD_D])
    blob(img, c + .5, c + .5, 2.6, 2.6, [PURPLE, "m3"])
    put(img, c - 1, c - 1, "m1")
    return img


def raw_ink():
    rows = ["...............ww...", "..............wsw...", ".............wsw....", "............wsw.....",
            "...........wsw......", "..........dsw.......", ".........dd.........", ".....LLLLd...........",
            ".....LLLL...........", "....kKKKKk..........", "...kKbbbbKk.........", "..kKbbbbbbKk........",
            "..kKbbubbbKk........", "..kKbuuubbKk........", "..kKbbubbbKk........", "..kKbbbbbbKk........",
            "..kKbbbbbbKk........", "...kKKKKKKk........."]
    cm = dict(w="w", s="s1", d="s3", L="d3", k="#2a2438", K="#6d6386", b="b3", u="b1")
    img = new(24, 24)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in cm: put(img, x + 2, y + 3, cm[ch])
    put(img, 6, 13, "w")
    return img


def raw_watch():
    img = new(24, 24); c = 12
    for a in range(0, 360, 3):
        r = math.radians(a)
        for d, col in ((8, "y1"), (7.2, "y2")): put(img, c + math.cos(r) * d, c + 1 + math.sin(r) * d, col)
    blob(img, c + .5, c + 1.5, 6.4, 6.4, ["w", "s0", "s1"])
    line(img, c, c + 1, c, c - 3, "k"); line(img, c, c + 1, c + 3, c + 2, "k")
    for k in range(4): put(img, c + math.cos(k * 1.5708) * 5, c + 1 + math.sin(k * 1.5708) * 5, "s3")
    for x, y in ((11, 2), (12, 2), (13, 2), (10, 3), (14, 3), (12, 4)): put(img, x, y, "y1")
    return img


def raw_dawn():
    img = raw_oath(); sw, _ = sword_diag(); img.alpha_composite(sw, (5, 4)); return img


def raw_runestorm():
    img = new(24, 24); s = sigil(1).resize((24, 15), Image.NEAREST); img.alpha_composite(s, (0, 9))
    for x, y in ((14, 0), (13, 1), (12, 2), (12, 3), (11, 4), (13, 4), (12, 5), (11, 6), (10, 7), (10, 8)): put(img, x, y, "w")
    for x, y in ((15, 0), (14, 1), (13, 2), (13, 3), (14, 4), (13, 5), (12, 6), (11, 7), (11, 8)): put(img, x, y, "b1")
    return img


def raw_banquet():
    """A silver serving cloche with hellfire escaping from under the lid."""
    img = new(24, 24)
    blob(img, 12, 15, 9, 8, ["w", "s0", "s1", "s2", "s3"])
    for y in range(15, 24):
        for x in range(24): img.putpixel((x, y), (0, 0, 0, 0))
    for x in range(2, 22): put(img, x, 16, "s3"); put(img, x, 17, "s2")
    for x in range(1, 23): put(img, x, 18, "s1")
    for x, y in ((11, 5), (12, 5), (11, 6), (12, 6)): put(img, x, y, "y1")
    rnd = random.Random(4)
    for k in range(7):   # flames licking out from under the rim
        bx = 3 + k * 3; h = rnd.choice([2, 3, 4])
        for i in range(h): put(img, bx + (i % 2), 19 + i, ["y2", "o1", "r2", PURPLE][min(3, i)])
    return img


# ====================================================================== Slot machine (40x48)
SLOT_ROWS = [
    "..............GG..............",
    ".............GrrG.............",
    "............GrRRrG............",
    "...........GGGGGGGG...........",
    "......gGGGGGGGGGGGGGGGGg......",
    ".....gGyyyyyyyyyyyyyyyyGg.....",
    ".....gG.WWWW.WWWW.WWWW.Gg.....",
    ".....gG.WWWW.WWWW.WWWW.Gg.....",
    ".....gG.WWWW.WWWW.WWWW.Gg.....",
    ".....gG.WWWW.WWWW.WWWW.Gg.....",
    ".....gG.WWWW.WWWW.WWWW.Gg.....",
    ".....gG.WWWW.WWWW.WWWW.Gg.....",
    ".....gGyyyyyyyyyyyyyyyyGg.....",
    ".....gGGGGGGGGGGGGGGGGGGg.....",
    ".....dwwwwwwwwwwwwwwwwwwd.....",
    ".....dwWWWWWWWWWWWWWWWWwd.....",
    ".....dwWWWWWWWGGWWWWWWWwd.....",
    ".....dwWWWWWWGrrGWWWWWWwd.....",
    ".....dwWWWWWWWGGWWWWWWWwd.....",
    ".....dwWWWWWWWWWWWWWWWWwd.....",
    ".....dwwwwwwwwwwwwwwwwwwd.....",
    "....gGGGGGGGGGGGGGGGGGGGGg....",
    "....dddddddddddddddddddddd....",
]


def slot_machine(state, f):
    """state: idle (2 frames) | spin (3) | jackpot (2) | used (1)."""
    W, H = 40, 48; canvas = new(W, H); img = Off(canvas, 5, 20)
    cm = dict(G="y1", g=GOLD_D, y="y2", r="r2", R="r1", W="#5a3a2a", w="#8a5a3c", d="#3a2418")
    if state == "used": cm.update(G=GOLD_D, y="y1", r="r3", R="r3")
    if state == "jackpot" and f == 1: cm.update(y="w", R="w", r="y2")
    for y, row in enumerate(SLOT_ROWS):
        for x, ch in enumerate(row):
            if ch in cm: put(img, x, y, cm[ch])
    # reel windows
    rnd = random.Random(f + {"idle": 0, "spin": 10, "jackpot": 20, "used": 30}[state])
    for wx in (8, 13, 18):
        for y in range(6, 12):
            for x in range(wx, wx + 4):
                if state == "spin": col = ["s0", "s1", "s2"][(y + f + x) % 3]               # motion blur stripes
                elif state == "used": col = "s3"
                else: col = "s0" if y in (6, 11) else "w"
                put(img, x, y, col)
        if state in ("idle", "jackpot"):
            sym = {"idle": ["y1", "b1", "r2"], "jackpot": ["y1", "y1", "y1"]}[state][(wx - 8) // 5]
            for x, y in ((wx + 1, 8), (wx + 2, 8), (wx + 1, 9), (wx + 2, 9)): put(img, x, y, sym)
    # lever on the right side
    lever_up = not (state == "spin" and f == 0)
    for y in (range(4, 12) if lever_up else range(10, 16)): put(img, 26, y, "s1")
    for x, y in ((25, 3 if lever_up else 15), (26, 3 if lever_up else 15), (27, 3 if lever_up else 15),
                 (25, 2 if lever_up else 16), (26, 2 if lever_up else 16), (27, 2 if lever_up else 16)):
        put(img, x, y, "r2" if state != "used" else "r3")
    put(img, 26, 2 if lever_up else 15, "r1")
    # marquee lights
    for i, x in enumerate(range(7, 23, 2)):
        on = state == "jackpot" and (i + f) % 2 == 0 or state == "idle" and (i + f) % 4 == 0 or state == "spin" and (i + f) % 3 == 0
        put(img, x, 5, "w" if on else ("y2" if state != "used" else "y1"))
    if state == "idle" and f == 1: put(img, 15, 2, "w")
    return outline(canvas)


def build_tiers():
    S, A = {}, {}
    def anim(name, imgs, ms, loop):
        names = []
        for i, im in enumerate(imgs): n = f"{name}_{i}"; S[n] = im; names.append(n)
        A[name] = dict(frames=names, ms=ms if isinstance(ms, list) else [ms] * len(imgs), loop=loop)
    for tier in (2, 3):
        for k in range(SLASH_DIRS):
            anim(f"fx_slash_t{tier}_d{k}", [slash(fr, k * 360 / SLASH_DIRS, tier) for fr in range(4)], [45, 55, 70, 80], False)
        anim(f"fx_rune_bolt_t{tier}", [bolt(fr, tier) for fr in range(3)], 80, True)
        anim(f"fx_hellfire_pool_t{tier}", [pool(fr, tier) for fr in range(4)], 110, True)
    anim("fx_rune_shard", [shard(fr) for fr in range(3)], 70, True)
    for k in range(SLASH_DIRS):
        anim(f"evo_dawn_wave_d{k}", [dawn_wave(fr, k * 360 / SLASH_DIRS) for fr in range(4)], 70, True)
    anim("evo_dawn_burst", [dawn_burst(fr) for fr in range(4)], [50, 60, 70, 90], False)
    anim("evo_runestorm_sigil", [sigil(fr) for fr in range(4)], 110, True)
    anim("evo_runestorm_blast", [sigil_blast(fr) for fr in range(4)], [50, 60, 70, 90], False)
    anim("evo_banquet_ring", [banquet_ring(fr) for fr in range(4)], 110, True)
    anim("evo_hex_burst", [hex_burst(fr) for fr in range(5)], 60, False)
    for n, fn in (("holy_cleave", raw_holy_cleave), ("rune_bolt", raw_rune_bolt), ("hellfire_pool", raw_hellfire),
                  ("oath_of_light", raw_oath), ("runic_ink", raw_ink), ("pocket_watch", raw_watch),
                  ("judgement_of_dawn", raw_dawn), ("runestorm", raw_runestorm), ("infernal_banquet", raw_banquet)):
        S[f"icon_{n}"] = fin(fn())
    anim("slot_idle", [slot_machine("idle", fr) for fr in range(2)], 400, True)
    anim("slot_spin", [slot_machine("spin", fr) for fr in range(3)], 70, True)
    anim("slot_jackpot", [slot_machine("jackpot", fr) for fr in range(2)], 120, True)
    S["slot_used"] = slot_machine("used", 0)
    return S, A


if __name__ == "__main__":
    S, A = build_tiers()
    edge = [n for n, im in S.items() if any(im.getpixel((x, y))[3] for x in range(im.width) for y in (0, im.height - 1))
            or any(im.getpixel((x, y))[3] for y in range(im.height) for x in (0, im.width - 1))]
    print(len(S), "sprites; touching edges:", edge[:20], len(edge))
