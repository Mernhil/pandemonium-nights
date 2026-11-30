"""Signature attack effects + test-field props for the three heroes."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import P, rgba, new, put, outline, line, blob, Off
from heroes import paint
from PIL import Image

GLYPHS = [["#.#", "##.", "#.#"], [".#.", "###", ".#."], ["##.", "#.#", "##."], ["#..", "###", "..#"], [".##", "#..", ".##"]]


# ---------------------------------------------------------------- Paladin: Holy Cleave (48x32, faces right)
SLASH_DIRS = 16          # every 22.5 degrees; 0 = right, clockwise (screen y points down)
SLASH_SIZE = 64          # square canvas, pivot (the swinging shoulder) at the centre


def cleave(f, ang=0.0):
    """Crescent = outer ellipse minus a shifted inner ellipse, computed directly at
    the requested angle (no bitmap rotation, so every direction stays crisp)."""
    S = SLASH_SIZE; c = S / 2; img = new(S, S); rnd = random.Random(f * 31 + int(ang))
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    ocx, orx, ory = [(0, 20, 19), (1, 24, 21), (3, 25, 21), (5, 25, 20)][f]
    shift = [7, 9, 6, 3][f]
    for y in range(S):
        for x in range(S):
            dx, dy = x + .5 - c, y + .5 - c
            u, v = dx * ca + dy * sa, -dx * sa + dy * ca          # local coords: u forward, v sideways
            mo = ((u - ocx) / orx) ** 2 + (v / ory) ** 2
            mi = ((u - ocx + shift) / (orx - 1)) ** 2 + (v / (ory - 1)) ** 2
            if mo > 1 or mi <= 1 or u < -2: continue
            if f == 0 and v > 6: continue                         # first frame: start of the swing only
            if f == 3 and abs(v) > 14: continue                   # last frame: shrinking remnant
            col = "w" if mo > .9 else ("y2" if mo > .76 else ("y1" if mo > .55 else "#c27a1a"))
            if f == 2 and col == "w" and mo < .95: col = "y2"
            if f == 3: col = {"w": "y2", "y2": "y1", "y1": "#c27a1a", "#c27a1a": "#c27a1a"}[col]
            put(img, x, y, col)
    for _ in (range(8) if f in (1, 2) else range(3 if f == 3 else 0)):      # holy sparks just past the edge
        t = rnd.uniform(-1.2, 1.2); r = 1.06 + rnd.uniform(0, .1)
        lu, lv = ocx + math.cos(t) * orx * r, math.sin(t) * ory * r
        px_, py_ = c + lu * ca - lv * sa, c + lu * sa + lv * ca
        if 1 <= px_ < S - 2 and 1 <= py_ < S - 2: put(img, px_, py_, rnd.choice(["w", "y2", "#8b4a9c"]))
    return img


# ---------------------------------------------------------------- Mage: Rune Bolt (16x16) + impact (24x24)
def bolt(f):
    canvas = new(22, 18); img = Off(canvas, 2, 1); rnd = random.Random(10 + f)
    for i in range(7):                                            # trail of fading motes
        x = 1 + i * 1.2 + rnd.uniform(-.4, .4); y = 8 + rnd.uniform(-1.5, 1.5)
        put(img, x, y, ["b3", "b2", "b2", "b1"][min(3, i // 2)])
    blob(img, 10.5, 8, 4.2, 4.2, ["w", "b1", "b2", "b3"], light=(.8, -.3))
    g = GLYPHS[f % len(GLYPHS)]                                   # glyph spinning inside the orb
    for yy in range(3):
        for xx in range(3):
            if g[yy][xx] == "#": put(img, 9 + xx, 7 + yy, "w")
    return outline(canvas, "b3")


def rune_impact(f):
    img = new(32, 32); c = 15.5; R = [4, 7, 9.5, 10.5][f]
    for a in range(0, 360, 4):                                   # ring
        rr = math.radians(a)
        put(img, c + math.cos(rr) * R, c + math.sin(rr) * R, "b1" if f < 3 else "b2")
        if f < 2: put(img, c + math.cos(rr) * (R - 1), c + math.sin(rr) * (R - 1), "w")
    if f >= 1:                                                   # glyph ticks around the circle
        for k in range(6):
            rr = math.radians(k * 60 + f * 15); g = GLYPHS[k % 5]
            gx, gy = c + math.cos(rr) * (R + 2.5) - 1, c + math.sin(rr) * (R + 2.5) - 1
            for yy in range(3):
                for xx in range(3):
                    if g[yy][xx] == "#" and (f < 3 or (xx + yy) % 2): put(img, gx + xx, gy + yy, "b1")
    if f == 0: blob(img, c + .5, c + .5, 3, 3, ["w", "b1"])
    return img


# ---------------------------------------------------------------- Demon: Hellfire pool (48x24 loop) + burn status (8x10)
def hellfire(f):
    img = new(48, 24); rnd = random.Random(30 + f); cx, cy = 24, 17
    for y in range(24):
        for x in range(48):
            nx, ny = (x + .5 - cx) / 22, (y + .5 - cy) / 6
            d = nx * nx + ny * ny
            if d <= 1:
                n = rnd.random() * .25
                col = "#3a0f1c" if d > .8 else ("r3" if d > .5 - n else ("r2" if d > .22 - n else "o1"))
                if d > .9 and (x + y + f) % 2: continue
                put(img, x, y, col)
    for k in range(9):                                            # licking flame tongues
        bx = 6 + k * 4.4 + rnd.uniform(-1, 1); h = rnd.choice([5, 7, 9, 11]) - (f + k) % 3 * 2
        base = cy - 1 + rnd.uniform(-1.5, 1.5) + abs(bx - cx) / 9
        for i in range(max(2, h)):
            w_ = max(0, 2 - i // 3); x = bx + math.sin((i + f * 2 + k) * .9) * .8
            col = "y2" if i < 2 else ("y1" if i < 4 else ("o1" if i < 7 else "r2"))
            for dx in range(-w_ // 2, w_ // 2 + 1): put(img, x + dx, base - i, col)
    for _ in range(5):                                            # embers
        put(img, rnd.uniform(6, 42), rnd.uniform(0, 8), rnd.choice(["y2", "o1"]))
    return img


def burn(f):
    canvas = new(12, 12); img = Off(canvas, 2, 1)
    shapes = [["...#....", "..##....", "..###...", ".####...", ".#####..", "######..", "######..", ".####..."],
              ["....#...", "...##...", "..###...", "..####..", ".#####..", ".######.", ".######.", "..####.."],
              ["...#....", "...##...", "..###...", ".####...", ".#####..", "..#####.", ".######.", "..####.."]][f]
    for y, row in enumerate(shapes):
        for x, ch in enumerate(row):
            if ch == "#":
                col = "r2" if y < 2 else ("o1" if y < 4 else ("y1" if y < 6 else "y2"))
                inner = 0 < x < 7 and row[x - 1] == "#" and x + 1 < 8 and row[x + 1] == "#" and y > 3
                put(img, x, y + 1, "y2" if inner else col)
    return outline(canvas, "r3")


# ---------------------------------------------------------------- props: training dummy (16x24), grass tile (16x16)
DUMMY = ["......YYYY......", ".....YyYYYY.....", ".....YxYYxY.....", ".....YYYYYY.....", "......YyYY......",
         ".......rr.......", ".LLLLLLLLLLLLLL.", ".yD..YYYYYY.Dy..", ".y...YYyYYY..y..", ".....YYYYyY.....",
         ".....rrrrrr.....", ".....YyYYYY.....", "......YYyY......", ".......LD.......", ".......LD.......",
         ".......LD.......", ".......LD.......", ".......LD.......", ".......LD.......", ".......LD.......",
         ".......LD.......", ".....LLLLDD.....", "....LLDDDDDD...."]
DCOL = dict(D="d4", L="d3", Y="d2", y="d3", x="d4", r="#8a5a3c")


def dummy(lean=0):
    canvas = new(20, 27); img = Off(canvas, 2, 1)
    for y, row in enumerate(DUMMY):
        off = round(lean * (13 - y) / 13) if y < 13 else 0
        for x, ch in enumerate(row):
            if ch in DCOL: put(img, x + off, y + 1, DCOL[ch])
    return outline(canvas)


def grass(seed):
    img = new(16, 16); rnd = random.Random(seed)
    for y in range(16):
        for x in range(16): put(img, x, y, "#2f5d3a")
    for _ in range(10):
        x, y = rnd.randrange(16), rnd.randrange(16)
        put(img, x, y, "#3e7a45"); put(img, x - 1, y - 1, "#3e7a45"); put(img, x + 1, y - 1, "#4f9450")
    for _ in range(6): put(img, rnd.randrange(16), rnd.randrange(16), "#244a30")
    if seed % 3 == 0:
        x, y = rnd.randrange(2, 14), rnd.randrange(2, 14); put(img, x, y, rnd.choice(["y2", "s0", "m1"]))
    return img


def damage_font():
    F = {"0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111",
         "4": "101101111001001", "5": "111100111001111", "6": "111100111101111", "7": "111001010010010",
         "8": "111101111101111", "9": "111101111001111"}
    out = {}
    for ch, bits in F.items():
        g = new(5, 7)
        for i, b in enumerate(bits):
            if b == "1": put(g, 1 + i % 3, 1 + i // 3, "w")
        out[ch] = outline(g)
    return out


def build_fx():
    S, A = {}, {}
    def anim(name, imgs, ms, loop):
        names = []
        for i, im in enumerate(imgs): n = f"{name}_{i}"; S[n] = im; names.append(n)
        A[name] = dict(frames=names, ms=ms if isinstance(ms, list) else [ms] * len(imgs), loop=loop)
    for k in range(SLASH_DIRS):
        anim(f"fx_slash_d{k}", [cleave(fr, k * 360 / SLASH_DIRS) for fr in range(4)], [45, 55, 70, 80], False)
    anim("fx_rune_bolt", [bolt(f) for f in range(3)], 80, True)
    anim("fx_rune_impact", [rune_impact(f) for f in range(4)], 60, False)
    anim("fx_hellfire_pool", [hellfire(f) for f in range(4)], 110, True)
    anim("fx_burn", [burn(f) for f in range(3)], 100, True)
    anim("dummy_hit", [dummy(2), dummy(-1), dummy(0)], [80, 90, 100], False)
    S["dummy"] = dummy(0)
    for i in range(4): S[f"tile_grass_{i}"] = grass(i)
    for ch, im in damage_font().items(): S[f"font_{ch}"] = im
    return S, A


if __name__ == "__main__":
    from PIL import Image
    S, A = build_fx()
    wheel = new(64 * 8, 64 * 2)
    for k in range(16): wheel.alpha_composite(S[f"fx_slash_d{k}_1"], ((k % 8) * 64, (k // 8) * 64))
    bg = Image.new("RGBA", wheel.size, (40, 44, 60, 255)); bg.alpha_composite(wheel)
    bg.resize((bg.width * 2, bg.height * 2), Image.NEAREST).save("/tmp/fx.png")
