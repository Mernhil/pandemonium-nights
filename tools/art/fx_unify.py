"""Every effect with one method (docs/plan_fx_unify.md, 3 Dec 2026): fx_render.py's colour + additive light,
palette ramps and particles, drawn at the size it shows in the game and never scaled. Runs last in
build_art.py and replaces the flat code-drawn versions of the same keys.

Sizes: an effect the game shows at several sizes is drawn once per size; the base key is size 1.0 and
the others are `<key>_s<percent>` (fx_render.size_key). art/fx_sizes.json lists them for GameData.sized().
"""
import math
from fx_render import Fx, PAL, at, mix, Rng, size_key

TAU = math.tau
EFFECTS = {}   # key -> dict(fn, w, h, n, ms, loop, sizes)


def fx(key, w, h, n, ms, loop=True, sizes=(1.0,)):
    def deco(fn):
        EFFECTS[key] = dict(fn=fn, w=w, h=h, n=n, ms=ms, loop=loop, sizes=sizes)
        return fn
    return deco


def rot(x, y, a):
    c, s = math.cos(a), math.sin(a)
    return x * c - y * s, x * s + y * c


# ---------------------------------------------------------------- projectiles (face right, centred)

def _rune_bolt(f, i, n, s, tier):
    pal = PAL["rune"] if tier == 1 else PAL["arcane"]
    cx, cy = f.w / 2 + 3 * s, f.h / 2
    r = Rng(7 + tier)
    tail = (11 + 3 * tier) * s
    f.glow_line(cx - tail, cy, cx, cy, 3 * s, at(pal, .6), .28)
    f.glow(cx, cy, 6 * s + tier, at(pal, .7), .75)
    # trail motes scroll back: each frame they move one step, so the loop reads as travel
    m = int((9 + 3 * tier) * s)
    for k in range(m):
        u = ((k + i / n) / m)
        x = cx - 3 * s - u * tail
        y = cy + math.sin(u * 9 + k * 1.7) * (1.2 * s) * u
        c = at(pal, .95 - u * .75)
        f.px(x, y, c)
        if u < .35 and s >= 1.2: f.px(x, y + 1, at(pal, .7 - u))
    if tier >= 2:   # two motes winding round the trail
        for side in (-1, 1):
            for k in range(6):
                u = k / 6
                ph = u * 8 - i / n * TAU
                f.px(cx - 2 * s - u * tail * .8, cy + side * math.sin(ph) * 3 * s, at(pal, .9 - u * .5))
    # the head: a rune crystal, glint turning
    L, H = 4.5 * s, 2.6 * s
    f.poly([(cx + L, cy), (cx, cy - H), (cx - L * .9, cy), (cx, cy + H)], at(pal, .55))
    f.poly([(cx + L * .8, cy), (cx + .5, cy - H * .55), (cx - L * .4, cy), (cx + .5, cy + H * .55)], at(pal, .8))
    f.px(cx + 1, cy - 1 + (i % 2), (255, 255, 255)); f.px(cx, cy, (255, 255, 255))
    if tier == 3:   # a thin rune ring pulses round the head
        rr = (5 + (i % n) * .8) * s
        f.ring(cx, cy, rr * .55, rr, 1, at(pal, .85), .9)
        f.glow_ring(cx, cy, rr * .55, rr, 2, at(pal, .7), .25)
    for k in range(tier):   # glints
        a = r.random() * TAU + i
        d = (5 + r.random() * 3) * s
        f.px(cx + math.cos(a) * d * .6, cy + math.sin(a) * d * .6, at(pal, .97))


BOLT_SIZES = (1.0, 1.25, 1.5, 1.8, 2.25, 2.75, 3.4)
for _t, _key in ((1, "fx_rune_bolt"), (2, "fx_rune_bolt_t2"), (3, "fx_rune_bolt_t3")):
    fx(_key, 26 if _t == 1 else 32, 18 if _t == 1 else 22, 4, 70, sizes=BOLT_SIZES)(
        lambda f, i, n, s, _t=_t: _rune_bolt(f, i, n, s, _t))


@fx("fx_rune_shard", 16, 10, 3, 70)
def rune_shard(f, i, n, s):
    pal = PAL["arcane"]; cx, cy = 10, 5
    f.glow_line(cx - 7, cy, cx, cy, 2, at(pal, .6), .25); f.glow(cx, cy, 4, at(pal, .7), .5)
    for k in range(5): f.px(cx - 3 - k * 1.3, cy + (1 if (k + i) % 3 == 0 else 0), at(pal, .85 - k * .12))
    f.poly([(cx + 4, cy), (cx, cy - 2), (cx - 3, cy), (cx, cy + 2)], at(pal, .6))
    f.line(cx - 2, cy, cx + 3, cy, at(pal, .85)); f.px(cx + 1 - i, cy - 1 if i else cy, (255, 255, 255))


def _flames(f, cx, cy, s, i, n, pal, length, width, seed, tongues=7):
    """Flame tongues trailing left from (cx, cy): blobs that shrink and walk down the ramp."""
    r = Rng(seed)
    for k in range(tongues):
        ph = r.random()
        u = ((k / tongues) + i / n / tongues + ph * .1) % 1
        x = cx - u * length
        y = cy + math.sin(ph * TAU + i * 1.9 + k) * width * .45 * u
        rad = max(.6, width * (1 - u) * (.55 + .25 * r.random()))
        f.disc(x, y, rad, at(pal, .9 - u * .8))


@fx("fx_fireball", 26, 16, 4, 70, sizes=(0.6, 0.75, 0.9, 1.0, 1.2, 1.5, 1.8))
def fireball(f, i, n, s):
    pal = PAL["fire"]; cx, cy = f.w / 2 + 3 * s, f.h / 2
    f.glow(cx, cy, 9 * s, at(pal, .6), .55); f.glow_line(cx - 12 * s, cy, cx, cy, 4 * s, at(pal, .45), .25)
    _flames(f, cx - 1, cy, s, i, n, pal, 13 * s, 4.2 * s, 31)
    f.disc(cx, cy, 4.2 * s, at(pal, .62)); f.disc(cx + .5 * s, cy - .3 * s, 3 * s, at(pal, .8))
    f.disc(cx + 1 * s, cy - .6 * s, 1.6 * s, at(pal, .97))
    r = Rng(50 + i)
    for k in range(3):   # embers shed behind
        f.px(cx - (6 + r.random() * 9) * s, cy + (r.random() - .5) * 7 * s, at(pal, .5 + r.random() * .4))


@fx("fx_comet", 34, 16, 4, 60)
def comet(f, i, n, s):
    pal = PAL["fire"]; gold = PAL["gold"]; cx, cy = 25, 8
    f.glow_line(cx - 22, cy, cx, cy, 4, at(gold, .6), .3); f.glow(cx, cy, 8, at(gold, .8), .7)
    _flames(f, cx - 1, cy, 1, i, n, pal, 23, 3.6, 77, tongues=10)
    r = Rng(90 + i)
    for k in range(5):
        x = cx - 4 - r.random() * 22
        f.spark(x, cy + (r.random() - .5) * 8, 2, 0, gold, .3)
    f.disc(cx, cy, 3.4, at(gold, .7)); f.disc(cx + .5, cy - .3, 2.2, at(gold, .95)); f.px(cx + 1, cy - 1, (255, 255, 255))


@fx("fx_meteor_fall", 20, 40, 4, 70, sizes=(1.0, 1.6))
def meteor_fall(f, i, n, s):
    """Falls from the top left; the rock sits at (13, 31) * size (meteor_shower.gd ROCK_OFFSET)."""
    pal, rock = PAL["fire"], PAL["stone"]
    rx, ry = 13 * s, 31 * s
    dx, dy = -0.447, -0.894                      # back toward FALL_FROM (-60, -120)
    L = 30 * s
    f.glow_line(rx + dx * L, ry + dy * L, rx, ry, 4 * s, at(pal, .5), .3); f.glow(rx, ry, 8 * s, at(pal, .6), .6)
    r = Rng(11)
    for k in range(11):
        u = ((k + i / n) / 11)
        w = 3.6 * s * (1 - u)
        x = rx + dx * u * L + math.sin(k * 2.1 + i) * u * 1.5 * s
        y = ry + dy * u * L
        f.disc(x, y, max(.6, w), at(pal, .92 - u * .8))
    f.disc(rx, ry, 3.6 * s, at(rock, .35)); f.disc(rx + .6 * s, ry - .6 * s, 2.6 * s, at(rock, .5))
    for k in range(3):   # glowing cracks in the rock
        a = k * 2.1 + i * .3
        f.line(rx, ry, rx + math.cos(a) * 2.6 * s, ry + math.sin(a) * 2.6 * s, at(pal, .75))
    f.px(rx + 1, ry - 2 * s, at(pal, .97))
    for k in range(3):
        u = r.random()
        f.px(rx + dx * u * L + (r.random() - .5) * 6 * s, ry + dy * u * L, at(pal, .8))


def _flask(f, i, n, s, liquid):
    pal_g = PAL["glass"]; cx, cy = f.w / 2, f.h / 2
    a = i / n * TAU                                 # it spins while thrown
    f.glow(cx, cy + 1, 7, at(liquid, .6), .45)
    body = [(0, 1.8, 4.4)]
    for (x, y, r) in body:
        px, py = rot(x, y, a)
        f.disc(cx + px, cy + py, r, at(pal_g, .3))
        f.disc(cx + px, cy + py, r - .8, at(liquid, .55))
        lx, ly = rot(x - 1, y - .6, a)
        f.disc(cx + lx, cy + ly, 1.3, at(liquid, .8))
    for k in range(4):                              # neck and cork, 2 px wide
        for side in (-.5, .5):
            nx, ny = rot(side, -2.6 - k, a)
            f.px(cx + nx, cy + ny, at(PAL["rope"], .7) if k == 3 else at(pal_g, .6 if side < 0 else .8))
    hx, hy = rot(1.5, .5, a)
    f.px(cx + hx, cy + hy, (255, 255, 255))
    b = Rng(i)                                      # a drop sloshing out
    dx, dy = rot(0, -6, a)
    if i % 2: f.px(cx + dx, cy + dy, at(liquid, .85))


for _c, _p in (("green", "poison"), ("purple", "toxic_purple"), ("red", "blood"), ("yellow", "volt")):
    fx(f"fx_flask_{_c}", 16, 16, 4, 70)(lambda f, i, n, s, _p=_p: _flask(f, i, n, s, PAL[_p]))


@fx("fx_plate", 14, 10, 4, 60, sizes=(0.6, 1.0))
def plate(f, i, n, s):
    """A spinning porcelain plate with a gold rim, flipping as it flies."""
    pal, gold = PAL["porcelain"], PAL["gold"]; cx, cy = f.w / 2 + 1 * s, f.h / 2
    k = abs(math.cos(i / n * math.pi))
    rx, ry = 5 * s, max(.8, 3.4 * s * (0.35 + 0.65 * k))
    f.glow_line(cx - 7 * s, cy, cx, cy, 2.5 * s, at(pal, .7), .22)
    for d in (3, 5):
        f.px(cx - rx - d * s, cy + (1 if d == 5 else 0), at(pal, .45))
    f.ell(cx, cy, rx, ry, at(gold, .6))
    f.ell(cx, cy, rx - .9, max(.5, ry - .9), at(pal, .75))
    f.ell(cx - .3, cy - .2, rx * .5, max(.4, ry * .45), at(pal, .95))
    f.px(cx + rx * .5, cy - ry * .5, (255, 255, 255))


@fx("fx_wine_bottle", 12, 16, 4, 70, sizes=(1.0, 1.5))
def wine_bottle(f, i, n, s):
    wine, glass = PAL["wine"], PAL["smoke"]; cx, cy = f.w / 2, f.h / 2
    a = i / n * TAU
    f.glow(cx, cy, 7 * s, at(wine, .55), .45)
    for k in range(9):                              # body: a thick line from the base to the shoulder
        y = 4.5 - k * .9
        px, py = rot(0, y * s, a)
        f.disc(cx + px, cy + py, 2.6 * s if k < 6 else 1.1 * s, at(glass, .35))
    for k in range(5):
        px, py = rot(0, (4 - k) * s, a)
        f.disc(cx + px, cy + py, 1.6 * s, at(wine, .55))   # wine glowing through the glass
    lx, ly = rot(0, 1.5 * s, a)
    f.disc(cx + lx, cy + ly, 1.3 * s, at(PAL["gold"], .75))  # gold label
    tx, ty = rot(0, -4.5 * s, a)
    f.disc(cx + tx, cy + ty, .9 * s, at(PAL["gold"], .55))   # foil cap
    hx, hy = rot(-1.2 * s, 1 * s, a)
    f.px(cx + hx, cy + hy, at(wine, .95))


@fx("fx_holy_hammer", 18, 28, 3, 80, sizes=(1.0, 1.8))
def holy_hammer(f, i, n, s):
    """Falls straight down: gold head at the bottom, light streaks trailing upward."""
    holy, gold, steel = PAL["holy"], PAL["gold"], PAL["steel"]
    cx, hy = f.w / 2, f.h - 7 * s
    f.glow_line(cx, 2, cx, hy - 4 * s, 4 * s, at(holy, .6), .3); f.glow(cx, hy, 9 * s, at(holy, .6), .22)
    r = Rng(3 + i)
    for k in range(5):
        x = cx + (r.random() - .5) * 10 * s
        f.spark(x, hy - 4 * s - r.random() * 10 * s, 0, 4 + r.random() * 6 * s, holy, .2, 0)
    f.line(cx, hy - 14 * s, cx, hy, at(PAL["rope"], .4), max(2, 2.5 * s))     # the haft, wrapped in gold
    f.line(cx, hy - 14 * s, cx, hy, at(PAL["rope"], .75), max(1, 1 * s))
    f.disc(cx, hy - 14 * s, 1.3 * s, at(gold, .8))
    st = PAL["steel"]                               # a steel war hammer head with gold bands
    f.poly([(cx - 7 * s, hy - 3.5 * s), (cx + 7 * s, hy - 3.5 * s), (cx + 7 * s, hy + 3.5 * s), (cx - 7 * s, hy + 3.5 * s)], at(st, .2))
    f.poly([(cx - 6 * s, hy - 2.5 * s), (cx + 6 * s, hy - 2.5 * s), (cx + 6 * s, hy + 2.5 * s), (cx - 6 * s, hy + 2.5 * s)], at(st, .55))
    f.line(cx - 6 * s, hy - 2.5 * s, cx + 6 * s, hy - 2.5 * s, at(st, .85))
    for bx in (-4, 4):
        f.line(cx + bx * s, hy - 2.5 * s, cx + bx * s, hy + 2.5 * s, at(gold, .75), max(1, s))
    f.disc(cx, hy, .9 * s, at(gold, .9)); f.px(cx, hy, at(holy, .99))   # the holy sigil
    f.px(cx - 4 * s + (i % 3) * 3 * s, hy - 2 * s, (255, 255, 255))


@fx("fx_phoenix", 48, 28, 4, 110)
def phoenix(f, i, n, s):
    """The fire bird, facing right: big wings beat over 4 frames, three streamer tail feathers, embers."""
    pal, gold = PAL["fire"], PAL["gold"]; cx, cy = 29, 15
    wing = [-1.0, -0.4, 0.55, -0.05][i]             # wing tip height (up -, down +)
    f.glow(cx, cy, 12, at(pal, .6), .35)
    for q, (dy, ln) in enumerate(((-2, 20), (0, 25), (2, 18))):   # streamer tail feathers
        for x in range(ln):
            u = x / ln
            y = cy + 1 + dy * (1 + u) + math.sin(u * 5 + i * 1.6 + q) * 1.4 * u
            f.px(cx - 6 - x, y, at(pal, .92 - u * .75))
            if u < .4: f.px(cx - 6 - x, y + 1, at(pal, .6 - u))
    for side in (-1, 1):                            # far wing (dark) then near wing (bright)
        k = .7 if side == -1 else 1.0
        sh = .5 if side == -1 else .72
        tipx, tipy = cx - 9 + side, cy - 1 + wing * 13 * k
        pts = [(cx + 3, cy - 1), (tipx + 3, tipy), (tipx - 3, tipy + (2 if wing < 0 else -2)), (cx - 6, cy + 1)]
        f.poly(pts, at(pal, sh))
        f.line(cx + 3, cy - 1, tipx + 3, tipy, at(gold, .85 if side == 1 else .6))
        for q in range(4):                          # feather tips
            u = (q + 1) / 5
            x, y = cx - 6 + (tipx - 3 - cx + 6) * u, cy + 1 + (tipy - cy - 1) * u
            f.px(x - 1, y + (1 if wing < 0 else -1), at(pal, sh + .2))
    f.ell(cx, cy + 1, 6.5, 2.8, at(pal, .55)); f.ell(cx + 1, cy, 4.5, 1.8, at(pal, .78))
    f.line(cx + 4, cy, cx + 7, cy - 3, at(pal, .7), 2)        # neck
    f.disc(cx + 8, cy - 3.5, 2.2, at(pal, .8)); f.px(cx + 9, cy - 4, (255, 255, 255))
    f.poly([(cx + 10, cy - 4.5), (cx + 13, cy - 3), (cx + 10, cy - 2.5)], at(gold, .85))  # beak
    for q in range(3):                              # crest
        f.px(cx + 7 - q, cy - 6 - q + (i % 2), at(gold, .9 - q * .15))
    r = Rng(40 + i)
    for q in range(4):
        f.px(cx - 12 - r.random() * 14, cy + (r.random() - .5) * 12, at(pal, .6 + r.random() * .35))


# ---------------------------------------------------------------- beams (segments that tile along x)

def _beam(f, i, n, pal, half, core, wave, motes, seed):
    cy = f.h / 2
    f.glow_band(cy, half + 2, at(pal, .6), .35)
    W = f.w
    for x in range(W):
        ph = (x / W + i / n) * TAU
        e = half * .75 + math.sin(ph * 2) * wave       # period divides the segment: tiles seamlessly
        f.line(x, cy - e, x, cy + e, at(pal, .45))
        f.line(x, cy - e * .55, x, cy + e * .55, at(pal, .7))
        f.line(x, cy - core, x, cy + core - 1, at(pal, .97))
    r = Rng(seed)
    for k in range(motes):
        x = (r.random() * W + i / n * W) % W
        y = cy + (r.random() - .5) * half * 2.1
        f.px(x, y, at(pal, .85))


@fx("fx_necro_beam", 16, 12, 4, 70, sizes=(1.0, 1.2, 1.4))
def necro_beam(f, i, n, s):
    _beam(f, i, n, PAL["necro"], 3.2 * s, max(1, int(round(.8 * s))), .8 * s, 3, 5)


@fx("fx_watch_beam", 16, 12, 4, 80)
def watch_beam(f, i, n, s):
    teal, brass = PAL["teal"], PAL["brass"]
    _beam(f, i, n, teal, 3, 1, .5, 2, 9)
    for t in (0, 8):                                 # clock ticks marching along the beam
        x = (t + i * 2) % 16
        f.line(x, 2, x, 3, at(brass, .8)); f.line(x, 8, x, 9, at(brass, .8))


@fx("fx_neon_laser", 16, 8, 3, 60)
def neon_laser(f, i, n, s):
    pal = PAL["neon"]
    _beam(f, i, n, pal, 2.2, 1, .4 + .3 * (i == 1), 2, 13)


@fx("fx_rope_lash", 32, 12, 3, (60, 60, 90), loop=False)
def rope_lash(f, i, n, s):
    """The Doorman's velvet rope, 7 px thick (the old art was shown at 0.6): snap, hold, slack."""
    red, gold = PAL["wine"], PAL["gold"]; cy = 6
    amp = [2.2, .6, 1.4][i]
    if i == 0: f.glow_band(cy, 4, at(red, .7), .3)
    for x in range(32):
        y = cy + math.sin(x / 32 * TAU * 2 + i) * amp
        f.line(x, y - 2, x, y + 2, at(red, .4))
        f.line(x, y - 1, x, y + 1, at(red, .6))
        if (x + i) % 4 == 0: f.px(x, y - 1, at(red, .85))    # the twist of the rope
        if (x + i) % 4 == 2: f.px(x, y + 1, at(red, .25))
    if i == 1:
        for x in (5, 17, 29): f.px(x, cy - 3, at(gold, .9))  # the crack glints


@fx("fx_light_pillar", 40, 80, 5, (40, 60, 80, 80, 100), loop=False)
def light_pillar(f, i, n, s):
    """Judgment: a column of holy light from the sky onto the ground at y 76."""
    holy = PAL["holy"]; cx, gy = 20, 76
    w = [3, 9, 11, 8, 4][i]; k = [.7, 1, 1, .75, .45][i]
    f.glow_ell(cx, gy, 18, 5, at(holy, .7), .6 * k)
    f.glow_line(cx, 0, cx, gy, w + 5, at(holy, .7), .45 * k)
    for y in range(gy + 1):
        fade = min(1, (y / gy) * 1.6 + .15) * k     # strongest at the ground, thin toward the sky
        wob = math.sin(y * .4 + i * 2) * .6
        f.line(cx - w + wob, y, cx + w + wob, y, at(holy, .5), 1, .55 * fade)
        f.line(cx - w * .6 + wob, y, cx + w * .6 + wob, y, at(holy, .72), 1, .8 * fade)
        f.line(cx - max(1, w * .22), y, cx + max(1, w * .22), y, at(holy, .97), 1, fade)
    f.ring(cx, gy, w + 6, 2.5, 1, at(holy, .8), k)
    f.ell(cx, gy, w + 2, 1.5, at(holy, .95), k)
    r = Rng(60 + i)
    for k2 in range(8 if i < 4 else 4):          # motes rising inside the light
        x = cx + (r.random() - .5) * (w * 2 + 8); y = gy - r.random() * 70
        f.spark(x, y, 0, -3, holy, .1, 0)


# ---------------------------------------------------------------- build

def build_fx_unify():
    """-> sprites, animations, sizes ({key: [sizes]} for art/fx_sizes.json)."""
    S, A, Z = {}, {}, {}
    for key, e in EFFECTS.items():
        ms = e["ms"] if isinstance(e["ms"], (list, tuple)) else [e["ms"]] * e["n"]
        for sz in e["sizes"]:
            k = size_key(key, sz)
            w, h = max(4, int(round(e["w"] * sz))), max(4, int(round(e["h"] * sz)))
            names = []
            for i in range(e["n"]):
                f = Fx(w, h); e["fn"](f, i, e["n"], sz)
                S[f"{k}_{i}"] = f.image(); names.append(f"{k}_{i}")
            A[k] = dict(frames=names, ms=list(ms), loop=e["loop"])
        if len(e["sizes"]) > 1 or e["sizes"][0] != 1.0: Z[key] = sorted(e["sizes"])
    return S, A, Z
