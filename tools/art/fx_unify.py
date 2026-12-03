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


# ---------------------------------------------------------------- ground zones and rings (ground centre = canvas centre)

def ZB(lo, hi):
    """The drawn sizes between lo and hi: about 15% apart, so the nearest is within 8% of the real size."""
    return tuple(s for s in (0.35, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.15, 1.3, 1.5, 1.75, 2.0, 2.3, 2.65, 3.0, 3.5, 4.0, 5.0, 6.0) if lo - 1e-6 <= s <= hi + 1e-6)


def _tongue(f, x, y, h, w, pal, t):
    """One flame tongue standing on (x, y): narrows upward, walks down the ramp toward its tip."""
    h = max(1, int(h))
    for k in range(h):
        u = k / h
        half = w * (1 - u) * .5
        f.line(x - half, y - k, x + half, y - k, at(pal, .95 - u * .6 - t * .2))


def _fire_pool(f, i, n, s, pal, tier):
    cx, cy = f.w / 2, f.h / 2
    rx, ry = 22 * s * (1 + .25 * (tier > 1)), 11 * s * (1 + .25 * (tier > 1))
    f.glow_ell(cx, cy, rx + 6, ry + 4, at(pal, .6), .4 + .1 * tier)
    f.blob(cx, cy, rx, ry, at(pal, .1), .9, .07, 1.3)
    f.blob(cx, cy, rx * .8, ry * .75, at(pal, .25), 1, .08, 2.1 + i * .3)
    f.blob(cx + math.sin(i) * 2 * s, cy, rx * .45, ry * .4, at(pal, .5), 1, .12, 3.7 + i * .5)
    r = Rng(17 + tier)
    flames = []
    for k in range(int((9 + 4 * tier) * s)):    # flames licking up at their own pace, back ones first
        a, d = r.random() * TAU, r.random() ** .5 * .9
        x, y = cx + math.cos(a) * rx * d, cy + math.sin(a) * ry * d
        ph = (r.random() + i / n) % 1
        h = (4 + r.random() * (6 + 3 * tier)) * s * (.35 + .65 * math.sin(ph * math.pi))
        flames.append((y, x, h, (2 + r.random() * 2) * s, ph))
    for y, x, h, w, ph in sorted(flames):
        _tongue(f, x, y, h, w, pal, ph * .5)
        f.px(x, y - h, (24, 6, 12))                 # black-fire tips: Hellfire, not the Mage's orange
    if tier == 3:                                   # black fire spikes in the Inferno
        for k in range(5):
            a = k / 5 * TAU + i * .4
            x, y = cx + math.cos(a) * rx * .6, cy + math.sin(a) * ry * .6
            f.line(x, y, x, y - (4 + (k + i) % 3) * s, (20, 6, 12))
    for k in range(int(4 * s) + tier):              # embers rising
        x = cx + (r.random() - .5) * rx * 1.6
        y = cy - ((r.random() + i / n) % 1) * (ry + 6 * s)
        f.px(x, y, at(pal, .85))


for _t, _k in ((1, "fx_hellfire_pool"), (2, "fx_hellfire_pool_t2"), (3, "fx_hellfire_pool_t3")):
    fx(_k, 50 if _t == 1 else 62, 32 if _t == 1 else 40, 4, 110, sizes=ZB(.6, 3.0))(
        lambda f, i, n, s, _t=_t: _fire_pool(f, i, n, s, PAL["hell"], _t))


def _poison(f, i, n, s, pal):
    cx, cy = f.w / 2, f.h / 2; rx, ry = 22 * s, 10 * s
    f.glow_ell(cx, cy, rx + 4, ry + 3, at(pal, .6), .3)
    f.blob(cx, cy, rx, ry, at(pal, .25), .8, .09, 4.2)
    f.blob(cx, cy, rx * .8, ry * .75, at(pal, .45), .9, .1, 5.1 + i * .2)
    f.blob(cx - 2 * s, cy - 1 * s, rx * .4, ry * .35, at(pal, .62), 1, .15, 6 + i * .4)
    r = Rng(23)
    for k in range(int(8 * s)):                     # bubbles swell and pop
        a, d = r.random() * TAU, r.random() ** .5 * .8
        x, y = cx + math.cos(a) * rx * d, cy + math.sin(a) * ry * d
        ph = (r.random() * n + i) % n
        if ph < n - 1: f.disc(x, y, .6 + ph * .5, at(pal, .75 + ph * .05))
        else: f.ring(x, y, 2, 1, 1, at(pal, .9))
    for k in range(int(3 * s) + 1):                 # fumes rising
        x = cx + (r.random() - .5) * rx * 1.4
        u = ((r.random() + i / n) % 1)
        f.px(x + math.sin(u * 6) * 1.5, cy - u * (ry + 7 * s), at(pal, .7 - u * .4))


for _c, _p in (("green", "poison"), ("purple", "toxic_purple"), ("red", "blood"), ("yellow", "volt")):
    fx(f"fx_poison_zone_{_c}", 48, 32, 4, 150, sizes=ZB(.6, 3.0))(lambda f, i, n, s, _p=_p: _poison(f, i, n, s, PAL[_p]))


@fx("fx_smog_patch", 46, 26, 3, 200)
def smog_patch(f, i, n, s):
    """The Smog Wraith's slowing smog (radii 20 x 10): soot-grey clouds rolling, a sickly green glint."""
    pal = PAL["smoke"]; cx, cy = f.w / 2, f.h / 2
    r = Rng(31)
    for k in range(9):
        a = k / 9 * TAU + i * .35
        d = .55 + .25 * r.random()
        x, y = cx + math.cos(a) * 20 * d, cy + math.sin(a) * 10 * d
        f.blob(x, y, 6 + r.random() * 3, 3.5 + r.random() * 1.5, at(pal, .3 + .15 * ((k + i) % 2)), .85, .1, k)
    f.blob(cx, cy, 11, 5, at(pal, .5), .9, .12, i)
    for k in range(4):
        f.px(cx + (r.random() - .5) * 30, cy + (r.random() - .5) * 12, at(PAL["poison"], .6))


@fx("fx_scorch", 26, 16, 4, 140, sizes=ZB(1.0, 2.65))
def scorch(f, i, n, s):
    """Fire left on the ground by the Fire line: a charred mark with low flames."""
    pal = PAL["fire"]; cx, cy = f.w / 2, f.h / 2 + 2 * s; rx, ry = 11 * s, 5 * s
    f.glow_ell(cx, cy, rx + 3, ry + 3, at(pal, .6), .3)
    f.blob(cx, cy, rx, ry, at(PAL["smoke"], .15), .85, .12, 7)
    f.blob(cx, cy, rx * .65, ry * .6, at(pal, .3), 1, .15, 8 + i * .3)
    r = Rng(41)
    for k in range(int(5 * s)):
        x = cx + (r.random() - .5) * rx * 1.5; y = cy + (r.random() - .5) * ry * 1.2
        ph = (r.random() + i / n) % 1
        _tongue(f, x, y, (2 + 3 * r.random()) * s * math.sin(ph * math.pi), 1.6 * s, pal, ph)


@fx("fx_boss_fire_patch", 32, 24, 4, 110)
def boss_fire_patch(f, i, n, s):
    """Left behind by the burning Scarecrow Lord: burning straw on the ground."""
    pal, straw = PAL["fire"], PAL["volt"]; cx, cy = 16, 14
    f.glow_ell(cx, cy, 14, 7, at(pal, .6), .35)
    f.blob(cx, cy, 10, 4.5, at(PAL["smoke"], .2), .85, .1, 3)
    r = Rng(55)
    for k in range(7):                              # straw bits
        x = cx + (r.random() - .5) * 18; y = cy + (r.random() - .5) * 7
        f.line(x, y, x + 2, y - 1 + (k % 2) * 2, at(straw, .45))
    for k in range(6):
        x = cx + (r.random() - .5) * 16; y = cy + (r.random() - .5) * 5
        ph = (r.random() + i / n) % 1
        _tongue(f, x, y, (3 + 5 * r.random()) * math.sin(ph * math.pi), 2.2, pal, ph)


@fx("fx_sunrise_crater", 144, 84, 4, 140, sizes=ZB(.5, 2.0))
def sunrise_crater(f, i, n, s):
    """The Dawnbreaker's crater, dish radius 66: molten gold rim, cooling cracks, sunlight welling up."""
    sun, rock = PAL["gold"], PAL["stone"]; cx, cy = f.w / 2, f.h / 2; rx, ry = 66 * s, 33 * s
    f.glow_ell(cx, cy, rx * .9, ry * .9, at(sun, .6), .35 + .05 * (i % 2))
    f.blob(cx, cy, rx, ry, at(rock, .15), .9, .04, 2)
    f.blob(cx, cy - 1 * s, rx * .86, ry * .82, at(rock, .28), 1, .05, 3)
    f.ring(cx, cy, rx * .93, ry * .93, max(1, 2 * s), at(sun, .55), .9)
    f.ring(cx, cy, rx * .93, ry * .93, 1, at(sun, .85), 1, (math.pi * .1, math.pi * .9))   # lit front lip
    r = Rng(66)
    for k in range(9):                              # cracks glowing toward the centre
        a = r.random() * TAU; L = .3 + r.random() * .5
        x0, y0 = cx + math.cos(a) * rx * .15, cy + math.sin(a) * ry * .15
        x1, y1 = cx + math.cos(a + .2) * rx * L, cy + math.sin(a + .2) * ry * L
        f.line(x0, y0, x1, y1, at(sun, .65 + .1 * ((k + i) % 2)), max(1, s * .8))
    f.blob(cx, cy, rx * .55, ry * .5, at(sun, .45), .85, .1, 5)
    f.blob(cx, cy, rx * .32, ry * .3, at(sun, .65), 1, .12, 6 + i * .3)
    f.blob(cx, cy, rx * .15, ry * .15, at(sun, .9), 1, .15, i)
    f.glow_ell(cx, cy, rx * .45, ry * .45, at(sun, .9), .55)
    for k in range(int(10 * s)):
        x = cx + (r.random() - .5) * rx * 1.4; y = cy + (r.random() - .5) * ry * 1.2 - ((r.random() + i / n) % 1) * 8 * s
        f.px(x, y, at(sun, .9))


@fx("fx_hourglass_zone", 64, 36, 4, 200, sizes=ZB(.6, 3.0))
def hourglass_zone(f, i, n, s):
    """Timekeeping: a clock face of teal light on the ground, a brass hand sweeping, sand drifting in."""
    teal, brass = PAL["teal"], PAL["brass"]; cx, cy = f.w / 2, f.h / 2; rx, ry = 28 * s, 14 * s
    f.glow_ell(cx, cy, rx + 3, ry + 3, at(teal, .5), .3)
    f.ell(cx, cy, rx, ry, at(teal, .2), .45)
    f.ring(cx, cy, rx, ry, max(1, 1.5 * s), at(teal, .7))
    f.ring(cx, cy, rx * .72, ry * .72, 1, at(teal, .5), .8)
    for k in range(12):                             # hour ticks
        a = k / 12 * TAU
        x0, y0 = cx + math.cos(a) * rx * .82, cy + math.sin(a) * ry * .82
        x1, y1 = cx + math.cos(a) * rx * .95, cy + math.sin(a) * ry * .95
        f.line(x0, y0, x1, y1, at(brass, .8 if k % 3 == 0 else .55))
    a = i / n * TAU - math.pi / 2                   # the hand
    f.line(cx, cy, cx + math.cos(a) * rx * .7, cy + math.sin(a) * ry * .7, at(brass, .85), max(1, s))
    f.disc(cx, cy, 1.2 * s, at(brass, .95))
    r = Rng(77)
    for k in range(int(10 * s)):                    # sand drifting to the centre
        a = r.random() * TAU; u = 1 - ((r.random() + i / n) % 1)
        f.px(cx + math.cos(a) * rx * u, cy + math.sin(a) * ry * u, at(brass, .7 + .25 * (1 - u)))


def _necro_ring(f, cx, cy, rx, ry, s, i, n, k):
    """The summoning circle at strength k (0..1 while it opens)."""
    pal = PAL["necro"]
    f.glow_ell(cx, cy, rx + 3, ry + 3, at(pal, .55), .35 * k)
    f.ell(cx, cy, rx, ry, at(pal, .1), .5 * k)
    f.ring(cx, cy, rx, ry, max(1, 1.5 * s), at(pal, .65), k)
    f.ring(cx, cy, rx * .78, ry * .78, 1, at(pal, .5), k)
    pts = []
    for q in range(5):                              # a five-point star of bone-green lines
        a = q / 5 * TAU * 2 + i / n * TAU / 5 - math.pi / 2
        pts.append((cx + math.cos(a) * rx * .78, cy + math.sin(a) * ry * .78))
    for q in range(5): f.line(*pts[q], *pts[(q + 1) % 5], at(pal, .6), 1, .8 * k)
    for q in range(8):                              # runes riding the ring
        a = q / 8 * TAU - i / n * TAU / 8
        x, y = cx + math.cos(a) * rx * .89, cy + math.sin(a) * ry * .89
        f.px(x, y, at(pal, .9), k); f.px(x + 1, y, at(pal, .75), k)


@fx("fx_necro_circle", 66, 36, 4, 130, sizes=ZB(.6, 3.0))
def necro_circle(f, i, n, s):
    cx, cy = f.w / 2, f.h / 2
    _necro_ring(f, cx, cy, 30 * s, 15 * s, s, i, n, 1)
    r = Rng(88)
    for k in range(int(6 * s)):                     # green soul-flames at the edge
        a = r.random() * TAU; ph = (r.random() + i / n) % 1
        x, y = cx + math.cos(a) * 30 * s, cy + math.sin(a) * 15 * s
        _tongue(f, x, y, 4 * s * math.sin(ph * math.pi), 1.5 * s, PAL["necro"], ph)


@fx("fx_necro_circle_open", 66, 36, 4, 70, loop=False, sizes=ZB(.6, 3.0))
def necro_circle_open(f, i, n, s):
    cx, cy = f.w / 2, f.h / 2; k = (i + 1) / n
    rx, ry = 30 * s * (.5 + .5 * k), 15 * s * (.5 + .5 * k)
    _necro_ring(f, cx, cy, rx, ry, s, i, n, k)
    f.glow_ring(cx, cy, rx * 1.05, ry * 1.05, 3 * s, at(PAL["necro"], .55), .7 * (1 - k * .6))


@fx("fx_necro_circle_pop", 66, 90, 5, (70, 70, 60, 80, 120), loop=False, sizes=ZB(.6, 3.0))
def necro_circle_pop(f, i, n, s):
    """The circle bursts: a column of green souls erupts from it (ground centre = canvas centre)."""
    pal = PAL["necro"]; cx, cy = f.w / 2, f.h / 2; rx, ry = 30 * s, 15 * s
    k = [1, 1, .8, .5, .2][i]; h = [10, 34, 42, 40, 30][i] * s
    _necro_ring(f, cx, cy, rx * (1 + .1 * i), ry * (1 + .1 * i), s, i, n, k)
    f.glow_line(cx, cy, cx, cy - h, 10 * s, at(pal, .7), .5 * k)
    w = [6, 10, 8, 5, 3][i] * s
    for y in range(int(h)):
        u = y / max(1, h)
        wob = math.sin(y * .35 + i * 1.7) * 1.5 * s
        hw = w * (1 - u * .7) * (1 + .25 * math.sin(y * .5 - i))
        f.line(cx - hw + wob, cy - y, cx + hw + wob, cy - y, at(pal, .5 + .2 * (1 - u)), 1, (.7 - u * .4) * k + .2)
        f.line(cx - hw * .35 + wob, cy - y, cx + hw * .35 + wob, cy - y, at(pal, .9), 1, (.8 - u * .5) * k)
    r = Rng(99 + i)
    for q in range(int(8 * s)):                     # souls flying out
        a = r.random() * TAU; d = (.3 + i * .25) * rx * r.random()
        x, y = cx + math.cos(a) * d, cy - r.random() * h
        f.disc(x, y, 1.2 * s, at(pal, .85)); f.px(x, y - 1, at(pal, .98))


@fx("fx_rune_circle", 144, 76, 6, (50, 60, 90, 90, 110, 130), loop=False, sizes=ZB(.5, 2.3))
def rune_circle(f, i, n, s):
    """Arcane: a circle draws itself on the ground, flashes, fades. Radius 70 at size 1."""
    pal = PAL["arcane"]; cx, cy = f.w / 2, f.h / 2; rx, ry = 70 * s, 35 * s
    draw = min(1, (i + 1) / 3); k = [.7, .9, 1, 1, .7, .4][i]
    f.glow_ell(cx, cy, rx, ry, at(pal, .55), [.15, .25, .55, .4, .25, .1][i])
    f.ring(cx, cy, rx, ry, max(1, 1.5 * s), at(pal, .7), k, (-math.pi / 2, -math.pi / 2 + TAU * draw))
    f.ring(cx, cy, rx * .86, ry * .86, 1, at(pal, .55), k, (math.pi / 2, math.pi / 2 + TAU * draw))
    if i >= 1:                                      # hexagram
        pts = [(cx + math.cos(q / 6 * TAU) * rx * .86, cy + math.sin(q / 6 * TAU) * ry * .86) for q in range(6)]
        for q in range(6): f.line(*pts[q], *pts[(q + 2) % 6], at(pal, .65), 1, k * .8)
    for q in range(12):                             # glyphs round the rim
        if q / 12 > draw: break
        a = q / 12 * TAU - math.pi / 2
        x, y = cx + math.cos(a) * rx * .93, cy + math.sin(a) * ry * .93
        f.line(x - 1, y, x + 1, y, at(pal, .9), 1, k); f.px(x, y - 1, at(pal, .95), k)
    if i == 2:                                      # the flash
        f.ring(cx, cy, rx * 1.02, ry * 1.02, 2, at(pal, .98))
        f.glow_ring(cx, cy, rx, ry, 5 * s, at(pal, .8), .5)


@fx("fx_aegis_aura", 82, 44, 4, 150, sizes=ZB(.7, 3.0))
def aegis_aura(f, i, n, s):
    """Bastion: a silver-blue shield ring round the hero, hex plates shimmering in turn, motes rising."""
    pal = PAL["steel"]; blue = PAL["ice"]
    cx, cy = f.w / 2, f.h / 2; rx, ry = 34 * s, 17 * s
    f.glow_ring(cx, cy, rx, ry, 4 * s, at(blue, .6), .35)
    f.ell(cx, cy, rx, ry, at(blue, .3), .2)
    f.ring(cx, cy, rx, ry, max(1, 1.5 * s), at(pal, .7))
    m = 16
    for q in range(m):                              # hex plates; one lights up each frame round the ring
        a = q / m * TAU
        x, y = cx + math.cos(a) * rx, cy + math.sin(a) * ry
        lit = (q - i * 4) % m < 3
        f.disc(x, y, 1.2 * s, at(pal, .95 if lit else .55))
        if lit: f.glow(x, y, 4 * s, at(blue, .8), .3)
    r = Rng(12)
    for q in range(int(6 * s)):
        a = r.random() * TAU; u = (r.random() + i / n) % 1
        f.px(cx + math.cos(a) * rx, cy + math.sin(a) * ry - u * 8 * s, at(blue, .9 - u * .4))


@fx("fx_light_ring", 128, 72, 2, 200, sizes=ZB(.6, 2.3))
def light_ring(f, i, n, s):
    """Radiance: a band of holy light at reach 56 round the Paladin, rays flickering along it."""
    pal = PAL["holy"]; cx, cy = f.w / 2, f.h / 2; rx, ry = 56 * s, 28 * s
    f.glow_ring(cx, cy, rx, ry, 5 * s, at(pal, .6), .4)
    f.ring(cx, cy, rx, ry, max(2, 3 * s), at(pal, .55), .7)
    f.ring(cx, cy, rx, ry, 1, at(pal, .9))
    for q in range(24):
        a = q / 24 * TAU
        if (q + i) % 2: continue
        x, y = cx + math.cos(a) * rx, cy + math.sin(a) * ry
        f.line(x, y, x, y - 3 * s, at(pal, .95), 1, .8)


@fx("fx_chime_ring", 136, 72, 4, (50, 60, 70, 90), loop=False, sizes=ZB(.5, 2.65))
def chime_ring(f, i, n, s):
    """Timekeeping bells: a brass sound ring rings out to radius 64, with echo rings behind it."""
    brass, teal = PAL["brass"], PAL["teal"]; cx, cy = f.w / 2, f.h / 2
    k = (i + 1) / n; R = 64 * s * (.35 + .65 * k); fade = 1 - k * .4
    f.glow_ring(cx, cy, R, R / 2, 5 * s, at(brass, .75), .5 * fade)
    f.ring(cx, cy, R, R / 2, max(2, 2.5 * s), at(brass, .7), fade)
    f.ring(cx, cy, R, R / 2, 1, at(brass, .95), fade)
    for e in (.2, .38):                             # echoes in teal behind it
        rr = R * (1 - e)
        f.ring(cx, cy, rr, rr / 2, 1, at(teal, .8 - e), fade * (1 - e))
    for q in range(8):                              # notes of light on the ring
        a = q / 8 * TAU + i * .2
        f.disc(cx + math.cos(a) * R, cy + math.sin(a) * R / 2, max(1, s), at(teal, .95), fade)


@fx("fx_ring_piece", 12, 8, 2, 80)
def ring_piece(f, i, n, s):
    """A piece of the Doorman's slam ring (many are laid round a circle): a neon tube shard on the ground."""
    pal = PAL["neon"]
    f.glow_band(4, 3, at(pal, .6), .35)
    f.line(0, 4, 11, 4, at(pal, .6 + .1 * i), 2)
    f.line(0, 4, 11, 4, at(pal, .95))
    f.px(2 + i * 6, 3, (255, 255, 255))


@fx("fx_time_stop", 216, 112, 5, (40, 50, 60, 70, 90), loop=False, sizes=ZB(.5, 2.3))
def time_stop(f, i, n, s):
    """Time stops: a teal clock wave sweeps out to radius 96, its ticks freezing in place."""
    teal, brass = PAL["teal"], PAL["brass"]; cx, cy = f.w / 2, f.h / 2
    k = (i + 1) / n; R = 96 * s * (.25 + .75 * k); fade = 1 - max(0, k - .6) * 1.5
    f.ell(cx, cy, R, R / 2, at(teal, .2), .25 * fade)
    f.glow_ring(cx, cy, R, R / 2, 6 * s, at(teal, .65), .45 * fade)
    f.ring(cx, cy, R, R / 2, max(1, 2 * s), at(teal, .8), fade)
    f.ring(cx, cy, R * .8, R * .4, 1, at(teal, .55), fade * .7)
    for q in range(12):
        a = q / 12 * TAU
        x0, y0 = cx + math.cos(a) * R * .88, cy + math.sin(a) * R * .44
        x1, y1 = cx + math.cos(a) * R, cy + math.sin(a) * R / 2
        f.line(x0, y0, x1, y1, at(brass, .85 if q % 3 == 0 else .6), 1, fade)


# ---------------------------------------------------------------- bursts and impacts

def _parts(seed, n, spread=TAU, a0=0.0, sp=(.5, 1.0), up=0.0):
    """n particles: (angle, speed 0..1, size jitter, phase)."""
    r = Rng(seed)
    return [(a0 + (r.random() - .5) * spread, sp[0] + r.random() * (sp[1] - sp[0]), r.random(), r.random()) for _ in range(n)]


def _debris(f, cx, cy, R, t, parts, pal, flat=.5, grav=0.0, streak=True, size=1.0):
    """Particles flying out to R by t=1 (eased), fading down the ramp; flat squashes y for the ground."""
    e = 1 - (1 - t) ** 2
    for a, v, j, ph in parts:
        d = R * v * e
        x, y = cx + math.cos(a) * d, cy + math.sin(a) * d * flat + grav * t * t * R
        life = t + ph * .25
        if life > 1: continue
        c = at(pal, .98 - life * .8)
        if streak and t < .7:
            bx, by = math.cos(a) * R * v * .12 * (1 - t), math.sin(a) * R * v * .12 * (1 - t) * flat
            f.line(x - bx, y - by, x, y, c)
        if size > 1 and j > .5: f.disc(x, y, size * (1 - t * .6), c)
        else: f.px(x, y, c)


def _flash(f, cx, cy, r, pal, k):
    if k <= 0: return
    f.glow(cx, cy, r * 2.2, at(pal, .8), .8 * k)
    f.disc(cx, cy, r * k, at(pal, .97))


def _puffs(f, cx, cy, R, t, pal, seed, n=8, flat=.6, rise=.4, smoke=None):
    """Fire puffs: swell out, rise a little, burn down the ramp; the last part turns to smoke."""
    r = Rng(seed)
    for k in range(n):
        a = r.random() * TAU; v = .35 + r.random() * .6; sz = .22 + r.random() * .18
        d = R * v * (1 - (1 - t) ** 2)
        x, y = cx + math.cos(a) * d, cy + math.sin(a) * d * flat - rise * R * t
        rad = R * sz * (.6 + t * .7) * (1 - max(0, t - .75) * 2)
        if rad < .6: continue
        heat = 1 - t * 1.05 - r.random() * .15
        if heat < .12 and smoke: f.disc(x, y, rad, at(smoke, .35 + heat), .8)
        else:
            f.disc(x, y, rad, at(pal, max(.1, heat * .9)))
            f.disc(x - rad * .2, y - rad * .25, rad * .55, at(pal, max(.15, heat)))


AREA = ZB(.35, 6.0)          # area bursts: drawn at every size an area can have (FxPool.fit picks one)


def area(key, n, ms, pal_name=None):
    """An area burst: base radius 32 (frame half width 39 = 1.2 x the radius it hits), every size in AREA."""
    return fx(key, 78, 78, n, ms, loop=False, sizes=AREA)


def _fire_burst(f, i, n, s, pal, smoke, seed, black=False, l6=False):
    cx, cy = f.w / 2, f.h / 2 + 4 * s; R = 32 * s; t = (i + .5) / n
    f.glow(cx, cy, R * (1.1 - t * .5), at(pal, .6), .55 * (1 - t))
    _flash(f, cx, cy, 7 * s, pal, 1 - i * .5)
    f.ring(cx, cy, R * (.3 + .8 * t), R * (.3 + .8 * t) * .5, max(1, 2 * s * (1 - t)), at(pal, .85 - t * .5), 1 - t)
    _puffs(f, cx, cy, R * .85, t, pal, seed, int(9 + 4 * s), smoke=smoke)
    _debris(f, cx, cy, R * 1.1, t, _parts(seed + 1, int(10 * s + (6 if l6 else 0))), pal, .7, .25)
    if black:                                       # black fire licking out of the crimson
        r = Rng(seed + 5)
        for k in range(7):
            a = r.random() * TAU; d = R * (.3 + .5 * t) * (.6 + .4 * r.random())
            x, y = cx + math.cos(a) * d, cy + math.sin(a) * d * .6
            if t < .85: f.line(x, y, x + math.cos(a) * 3 * s, y - (4 + 3 * r.random()) * s * (1 - t), (22, 4, 10), max(1, s))


area("fx_mage_fire_explosion", 9, 50)(lambda f, i, n, s: _fire_burst(f, i, n, s, PAL["fire"], PAL["smoke"], 3))
area("fx_mage_fire_explosion_l6", 9, 50)(lambda f, i, n, s: _fire_burst(f, i, n, s, PAL["fire"], PAL["smoke"], 3, l6=True))
area("fx_hellfire_explosion", 9, 50)(lambda f, i, n, s: _fire_burst(f, i, n, s, PAL["hell"], PAL["smoke"], 8, black=True))
area("fx_hellfire_explosion_l6", 9, 50)(lambda f, i, n, s: _fire_burst(f, i, n, s, PAL["hell"], PAL["smoke"], 8, black=True, l6=True))


def _wine_splash(f, i, n, s, l6=False):
    """Service: a bottle bursts. Wine splashes out in arcs, glass glints, gold sparks of the label."""
    wine, gold, glass = PAL["wine"], PAL["gold"], PAL["glass"]
    cx, cy = f.w / 2, f.h / 2 + 6 * s; R = 32 * s; t = (i + .5) / n
    f.glow(cx, cy, R * .8, at(wine, .6), .45 * (1 - t))
    _flash(f, cx, cy, 5 * s, wine, 1 - i * .6)
    for a, v, j, ph in _parts(21, int(18 * s) + (8 if l6 else 0), math.pi * 1.6, -math.pi / 2, (.45, 1.15)):
        d = R * v * (1 - (1 - t) ** 2)              # droplets on arcs: out and up, then falling
        x, y = cx + math.cos(a) * d, cy + math.sin(a) * d * .8 + R * .7 * t * t
        if t + ph * .2 < 1:
            f.disc(x, y, max(.6, (2.4 - t * 1.4) * s * (.5 + j)), at(wine, .82 - t * .4))
            f.px(x - .5 * s, y - .5 * s, at(wine, .97))
    f.blob(cx, cy + R * .15, R * .85 * min(1, t * 2), R * .32 * min(1, t * 2), at(wine, .4), .85 * (1 - t * .5), .15, 3)
    _debris(f, cx, cy, R * .9, t, _parts(22, 6), glass, .6, .3)
    _debris(f, cx, cy, R * .7, t, _parts(23, 5 + (4 if l6 else 0)), gold, .6, -.1, size=1.5)


area("fx_wine_explosion", 9, 50)(lambda f, i, n, s: _wine_splash(f, i, n, s))
area("fx_wine_explosion_l6", 9, 50)(lambda f, i, n, s: _wine_splash(f, i, n, s, True))


@area("fx_meteor_blast", 11, 50)
def meteor_blast(f, i, n, s):
    """A meteor lands: white flash, fire column, rock chunks flung out, a dust ring rolling over the ground."""
    pal, rock, dust = PAL["fire"], PAL["stone"], PAL["smoke"]
    cx, cy = f.w / 2, f.h / 2 + 8 * s; R = 32 * s; t = (i + .5) / n
    f.glow(cx, cy, R * 1.2 * (1 - t * .4), at(pal, .65), .6 * (1 - t))
    _flash(f, cx, cy, 9 * s, pal, 1 - i * .4)
    f.blob(cx, cy, R * (.5 + .6 * t), R * (.5 + .6 * t) * .45, at(dust, .4), .75 * (1 - t), .12, i * .4)
    _puffs(f, cx, cy, R * .7, t, pal, 33, int(10 + 5 * s), rise=.7, smoke=dust)
    _debris(f, cx, cy, R * 1.15, t, _parts(34, int(8 * s)), rock, .55, .5, streak=False, size=1.6)
    _debris(f, cx, cy, R * 1.2, t, _parts(35, int(10 * s)), pal, .6, .2)


def _slam(f, i, n, s, pal, seed, rays=False, l6=False):
    """A slam on the ground: the shock ring rolls out over the radius, the ground cracks, dust and sparks."""
    cx, cy = f.w / 2, f.h / 2; R = 32 * s; t = (i + .5) / n
    rr = R * (.2 + .85 * (1 - (1 - t) ** 2))
    f.glow_ring(cx, cy, rr, rr * .5, 4 * s, at(pal, .7), .5 * (1 - t))
    f.ring(cx, cy, rr, rr * .5, max(1, 3 * s * (1 - t)), at(pal, .8 - t * .4), 1 - t * .7)
    f.ring(cx, cy, rr * .8, rr * .4, 1, at(PAL["smoke"], .5), .8 * (1 - t))
    _flash(f, cx, cy, 6 * s, pal, 1 - i * .5)
    r = Rng(seed)
    for k in range(6 + (3 if l6 else 0)):           # cracks
        a = r.random() * TAU; L = R * (.35 + .35 * r.random()) * min(1, t * 3)
        x1, y1 = cx + math.cos(a) * L, cy + math.sin(a) * L * .5
        f.line(cx, cy, x1, y1, at(pal, .7 - t * .4), 1, 1 - t * .5)
    if rays:                                        # sunrise rays standing up out of the ring
        for k in range(9):
            a = k / 9 * TAU
            x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr * .5
            f.line(x, y, x, y - R * .5 * (1 - t), at(pal, .95), 1, 1 - t)
    _debris(f, cx, cy, R, t, _parts(seed + 1, int(9 * s)), PAL["dust"] if "dust" in PAL else PAL["rope"], .5, -.15, streak=False)
    _debris(f, cx, cy, R * .9, t, _parts(seed + 2, int(6 * s) + (5 if l6 else 0)), pal, .5, -.3)


area("fx_slam_shockwave", 8, 50)(lambda f, i, n, s: _slam(f, i, n, s, PAL["gold"], 41))
area("fx_slam_shockwave_l6", 8, 50)(lambda f, i, n, s: _slam(f, i, n, s, PAL["gold"], 41, l6=True))
area("fx_dawn_slam", 9, 55)(lambda f, i, n, s: _slam(f, i, n, s, PAL["holy"], 44, rays=True))


@area("fx_arcane_mark", 9, 50)
def arcane_mark(f, i, n, s):
    """A mark collapses: violet runes are pulled in to the centre, then it pops in a shard ring."""
    pal = PAL["arcane"]; cx, cy = f.w / 2, f.h / 2; R = 32 * s; t = (i + .5) / n
    if t < .45:                                     # pulled in
        u = t / .45
        for a, v, j, ph in _parts(51, int(16 * s)):
            d = R * v * (1 - u); d2 = d + 4 * s * (1 - u)
            f.line(cx + math.cos(a) * d2, cy + math.sin(a) * d2 * .7, cx + math.cos(a) * d, cy + math.sin(a) * d * .7, at(pal, .6 + u * .35))
        f.ring(cx, cy, R * (1 - u), R * (1 - u) * .7, 1, at(pal, .7), .8)
        f.glow(cx, cy, 4 * s + 6 * s * u, at(pal, .8), .4 + .4 * u)
        f.disc(cx, cy, 2 * s * u + 1, at(pal, .9))
    else:
        u = (t - .45) / .55
        f.ell(cx, cy, R * u, R * u * .7, at(pal, .4), .3 * (1 - u))
        f.ring(cx, cy, R * u, R * u * .7, max(1, 4 * s * (1 - u)), at(pal, .8 - u * .3), 1 - u * .6)
        f.ring(cx, cy, R * u, R * u * .7, 1, at(pal, .97), 1 - u * .6)
        f.glow_ring(cx, cy, R * u, R * u * .7, 4 * s, at(pal, .7), .5 * (1 - u))
        _flash(f, cx, cy, 6 * s, pal, 1 - u * 2.5)
        _debris(f, cx, cy, R * 1.1, u, _parts(52, int(10 * s)), pal, .7)


def _ring_burst(f, i, n, s, pal, seed, spokes=8, spiral=0.0, R0=32):
    """A ring of light bursting out with tapered rays (holy) or turning blades (rewind)."""
    cx, cy = f.w / 2, f.h / 2; R = R0 * s; t = (i + .5) / n; e = 1 - (1 - t) ** 2; k = 1 - t
    f.glow(cx, cy, R * (.4 + .7 * e), at(pal, .65), .6 * k)
    f.ell(cx, cy, R * e * .9, R * e * .9, at(pal, .35), .35 * k)
    f.glow_ring(cx, cy, R * e, R * e, 4 * s, at(pal, .75), .55 * k)
    f.ring(cx, cy, R * e, R * e, max(1, 4 * s * k), at(pal, .7), k + .2)
    f.ring(cx, cy, R * e, R * e, max(1, 1.5 * s * k), at(pal, .95), k + .2)
    for q in range(spokes):
        a = q / spokes * TAU + spiral * t * TAU
        a2 = a + spiral * .5
        r0, r1 = R * e * .2, R * e * 1.05
        w = 2.2 * s * k + .4
        x1, y1 = cx + math.cos(a2) * r1, cy + math.sin(a2) * r1
        f.poly([(cx + math.cos(a + 1.5) * w, cy + math.sin(a + 1.5) * w), (x1, y1), (cx + math.cos(a - 1.5) * w, cy + math.sin(a - 1.5) * w)], at(pal, .6), k * .8 + .2)
        f.glow_line(cx, cy, x1, y1, 2.5 * s, at(pal, .6), .35 * k)
    _flash(f, cx, cy, 7 * s, pal, 1 - i * .4)
    _debris(f, cx, cy, R * 1.15, t, _parts(seed, int(10 * s)), pal, 1, size=1.6)


area("fx_holy_burst", 8, 50)(lambda f, i, n, s: _ring_burst(f, i, n, s, PAL["holy"], 61, 8))
area("fx_rewind_burst", 9, 50)(lambda f, i, n, s: _ring_burst(f, i, n, s, PAL["teal"], 62, 12, -1.2))


@area("fx_hourglass_shatter", 9, 50)
def hourglass_shatter(f, i, n, s):
    """The hourglass breaks: glass shards and a gust of brass sand, the time it held let out as a teal ring."""
    brass, glass, teal = PAL["brass"], PAL["glass"], PAL["teal"]
    cx, cy = f.w / 2, f.h / 2; R = 32 * s; t = (i + .5) / n
    f.glow(cx, cy, R * .9, at(teal, .6), .4 * (1 - t))
    f.ring(cx, cy, R * t, R * t * .55, max(1, 2 * s * (1 - t)), at(teal, .85), 1 - t)
    _flash(f, cx, cy, 5 * s, glass, 1 - i * .6)
    _debris(f, cx, cy, R, t, _parts(71, int(16 * s), sp=(.3, 1)), brass, .6, .2, streak=False)
    for a, v, j, ph in _parts(72, int(7 * s)):     # glass shards: little slivers turning
        d = R * v * (1 - (1 - t) ** 2); x, y = cx + math.cos(a) * d, cy + math.sin(a) * d * .7
        b = a + t * 6 + j * 3
        if t + ph * .2 < 1: f.line(x, y, x + math.cos(b) * 2 * s, y + math.sin(b) * 2 * s, at(glass, .9 - t * .3))


@area("fx_hammer_impact", 8, 55)
def hammer_impact(f, i, n, s):
    """A Holy Hammer lands: a column of light on the spot, a gold ring, sparks thrown up."""
    holy, gold = PAL["holy"], PAL["gold"]; cx, cy = f.w / 2, f.h / 2 + 6 * s; R = 32 * s; t = (i + .5) / n
    f.glow_line(cx, cy, cx, cy - R, 6 * s, at(holy, .8), .6 * (1 - t))
    w = 4 * s * (1 - t)
    if w > .5: f.line(cx, cy - R * (1 - t * .5), cx, cy, at(holy, .95), max(1, w * 2))
    rr = R * (1 - (1 - t) ** 2)
    f.ring(cx, cy, rr, rr * .5, max(1, 2 * s * (1 - t)), at(gold, .85), 1 - t * .6)
    _flash(f, cx, cy, 6 * s, holy, 1 - i * .5)
    _debris(f, cx, cy - 4 * s, R * .9, t, _parts(81, int(9 * s), math.pi, -math.pi / 2), holy, 1, .4)


@fx("fx_necro_beam_hit", 16, 16, 3, 70, sizes=ZB(1.0, 6.0))
def necro_beam_hit(f, i, n, s):
    """Where the necro beam bites (loop), also the Doctor's pulse (size r/8): green motes swirling in."""
    pal = PAL["necro"]; cx, cy = f.w / 2, f.h / 2; R = 7 * s
    f.glow(cx, cy, R, at(pal, .7), .55)
    f.disc(cx, cy, max(1, 2 * s * (1 + .2 * (i % 2))), at(pal, .85)); f.px(cx, cy, (255, 255, 255))
    for k in range(int(5 * s) + 3):
        a = k / (5 * s + 3) * TAU + i * .7; d = R * (.4 + .5 * ((k * .37 + i / n) % 1))
        f.px(cx + math.cos(a) * d, cy + math.sin(a) * d, at(pal, .75))


# --- the spark-dome copies, each with its own shape (sizes 1.15 / 1.35 for the level 3 / 6 growth)
GROW = (1.0, 1.15, 1.35)


def _shard_burst(f, i, n, s, pal, seed, l6=False):
    """Arcane: crystal shards burst out of a rune flash."""
    cx, cy = f.w / 2, f.h / 2; R = 14 * s; t = (i + .5) / n
    f.glow(cx, cy, R * 1.2, at(pal, .65), .55 * (1 - t))
    _flash(f, cx, cy, 4 * s, pal, 1 - i * .5)
    for a, v, j, ph in _parts(seed, 7 + (4 if l6 else 0), sp=(.6, 1)):
        d = R * v * (1 - (1 - t) ** 2); x, y = cx + math.cos(a) * d, cy + math.sin(a) * d
        L = (3 + 2 * j) * s * (1 - t * .5)
        if t + ph * .3 < 1:
            f.poly([(x + math.cos(a) * L, y + math.sin(a) * L), (x + math.cos(a + 1.6) * 1.1 * s, y + math.sin(a + 1.6) * 1.1 * s),
                    (x - math.cos(a) * L * .4, y - math.sin(a) * L * .4), (x + math.cos(a - 1.6) * 1.1 * s, y + math.sin(a - 1.6) * 1.1 * s)], at(pal, .75 - t * .3))
            f.px(x, y, at(pal, .97))
    if i == 1: f.ring(cx, cy, R * .6, R * .6, 1, at(pal, .9))


for _k, _l6 in (("fx_arcane_impact", False), ("fx_arcane_impact_l6", True)):
    fx(_k, 34, 34, 6, 50, loop=False, sizes=GROW + (1.8, 2.1, 2.45))(lambda f, i, n, s, _l6=_l6: _shard_burst(f, i, n, s, PAL["arcane"], 91, _l6))


def _glass_splash(f, i, n, s, liquid):
    """A flask breaks: a splash of its liquid, glass slivers and a puff of fumes."""
    glass = PAL["glass"]; cx, cy = f.w / 2, f.h / 2 + 2 * s; R = 14 * s; t = (i + .5) / n
    f.glow(cx, cy, R, at(liquid, .6), .45 * (1 - t))
    _flash(f, cx, cy, 3 * s, glass, 1 - i * .6)
    for a, v, j, ph in _parts(101, 10, math.pi * 1.3, -math.pi / 2, (.5, 1)):
        d = R * v * (1 - (1 - t) ** 2); x, y = cx + math.cos(a) * d, cy + math.sin(a) * d * .8 + R * .8 * t * t
        if t + ph * .2 < 1: f.disc(x, y, max(.6, 1.3 * s * (1 - t)), at(liquid, .8 - t * .3))
    for a, v, j, ph in _parts(102, 6):
        d = R * 1.1 * v * (1 - (1 - t) ** 2); x, y = cx + math.cos(a) * d, cy + math.sin(a) * d * .7
        b = a + t * 5 + j * 3
        if t + ph * .3 < 1: f.line(x, y, x + math.cos(b) * 1.5 * s, y + math.sin(b) * 1.5 * s, at(glass, .9))
    if t > .4: f.blob(cx, cy - R * .4 * t, R * .5 * t, R * .3 * t, at(liquid, .35), .6 * (1 - t), .2, i)


for _c, _p in (("green", "poison"), ("yellow", "volt"), ("red", "blood")):
    fx(f"fx_flask_shatter_{_c}", 34, 30, 7, 50, loop=False)(lambda f, i, n, s, _p=_p: _glass_splash(f, i, n, s, PAL[_p]))


def _cross_flare(f, i, n, s, l6=False):
    """Holy: a four-point cross flare, long arms that shrink, a small ring of light."""
    pal = PAL["holy"]; cx, cy = f.w / 2, f.h / 2; t = (i + .5) / n; k = 1 - t
    L = (14 + (4 if l6 else 0)) * s * (1 - t * .6)
    f.glow(cx, cy, 12 * s, at(pal, .7), .6 * k)
    for a in (0, math.pi / 2, math.pi, -math.pi / 2):
        f.poly([(cx + math.cos(a) * L, cy + math.sin(a) * L), (cx + math.cos(a + .5) * 2 * s, cy + math.sin(a + .5) * 2 * s),
                (cx + math.cos(a - .5) * 2 * s, cy + math.sin(a - .5) * 2 * s)], at(pal, .85), k + .2)
    for a in (math.pi / 4, 3 * math.pi / 4, -math.pi / 4, -3 * math.pi / 4):
        f.line(cx, cy, cx + math.cos(a) * L * .4, cy + math.sin(a) * L * .4, at(pal, .75), 1, k)
    f.disc(cx, cy, 2 * s * k + .5, at(pal, .99))
    f.ring(cx, cy, 6 * s * (.5 + t), 6 * s * (.5 + t), 1, at(pal, .8), k)


for _k, _l6 in (("fx_holy_flash", False), ("fx_holy_flash_l6", True)):
    fx(_k, 40, 40, 6, 45, loop=False, sizes=GROW)(lambda f, i, n, s, _l6=_l6: _cross_flare(f, i, n, s, _l6))


@fx("fx_plate_shatter", 34, 30, 7, 50, loop=False)
def plate_shatter(f, i, n, s):
    """A plate breaks on a foe: porcelain shards with gold rim bits spin out and drop."""
    pal, gold = PAL["porcelain"], PAL["gold"]; cx, cy = f.w / 2, f.h / 2; R = 13 * s; t = (i + .5) / n
    _flash(f, cx, cy, 3 * s, pal, 1 - i * .6)
    for a, v, j, ph in _parts(111, 9, sp=(.5, 1)):
        d = R * v * (1 - (1 - t) ** 2); x, y = cx + math.cos(a) * d, cy + math.sin(a) * d * .7 + R * .7 * t * t
        b = a + t * 7 + j * 4; L = 1.5 + j * 1.5
        if t + ph * .2 < 1:
            f.poly([(x + math.cos(b) * L, y + math.sin(b) * L), (x + math.cos(b + 2.2) * L, y + math.sin(b + 2.2) * L),
                    (x + math.cos(b + 4) * L * .7, y + math.sin(b + 4) * L * .7)], at(pal, .85 - t * .2))
            if j > .6: f.px(x, y, at(gold, .85))


def _shield_ripple(f, i, n, s, l6=False):
    """Bastion: a blow stopped by a shield of light, a hex-plated arc that ripples and fades."""
    st, ice = PAL["steel"], PAL["ice"]; cx, cy = f.w / 2, f.h / 2; t = (i + .5) / n; k = 1 - t
    R = (12 + 6 * t) * s
    f.glow_ring(cx, cy, R, R, 3 * s, at(ice, .7), .5 * k)
    f.ring(cx, cy, R, R, max(1, 2 * s * k), at(ice, .8), k + .2, (-2.2, 2.2))
    for q in range(-3, 4):                          # hex studs along the arc
        a = q * .55
        x, y = cx + math.cos(a) * R, cy + math.sin(a) * R
        f.disc(x, y, 1.2 * s, at(st, .95 if (q + i) % 3 == 0 else .7), k + .2)
    if l6: f.ring(cx, cy, R * 1.25, R * 1.25, 1, at(ice, .9), k, (-1.8, 1.8))
    _flash(f, cx + R * .9, cy, 3 * s, ice, 1 - i * .6)
    _debris(f, cx + R, cy, 10 * s, t, _parts(121, 6, math.pi, 0), st, 1)


for _k, _l6 in (("fx_shield_block", False), ("fx_shield_block_l6", True)):
    fx(_k, 44, 44, 6, 50, loop=False, sizes=GROW)(lambda f, i, n, s, _l6=_l6: _shield_ripple(f, i, n, s, _l6))


def _bell_burst(f, i, n, s, l6=False):
    """Timekeeping chime: a bell-shaped ring of brass sound, teal notes flying off."""
    brass, teal = PAL["brass"], PAL["teal"]; cx, cy = f.w / 2, f.h / 2; t = (i + .5) / n; k = 1 - t
    R = (6 + 16 * (1 - (1 - t) ** 2)) * s
    f.glow_ring(cx, cy, R, R * .8, 3 * s, at(brass, .7), .45 * k)
    f.ring(cx, cy, R, R * .8, max(1, 2 * s * k), at(brass, .85), k + .2)
    if l6: f.ring(cx, cy, R * .7, R * .56, 1, at(teal, .85), k)
    for a, v, j, ph in _parts(131, 6 + (3 if l6 else 0)):
        d = R * (1.05 + .2 * v); x, y = cx + math.cos(a) * d, cy + math.sin(a) * d * .8 - t * 6 * s
        f.px(x, y, at(teal, .95), k + .2); f.px(x + 1, y - 1, at(teal, .8), k)   # a note: head and flag
    _flash(f, cx, cy, 3 * s, brass, 1 - i * .5)


for _k, _l6 in (("fx_chime_burst", False), ("fx_chime_burst_l6", True)):
    fx(_k, 52, 44, 7, 50, loop=False, sizes=GROW)(lambda f, i, n, s, _l6=_l6: _bell_burst(f, i, n, s, _l6))


@fx("fx_hellfire_open", 40, 56, 6, 60, loop=False, sizes=ZB(.6, 1.75))
def hellfire_open(f, i, n, s):
    """A hellfire pool opens: a crimson flare of flame bursts straight up, black at the tips."""
    pal = PAL["hell"]; cx, cy = f.w / 2, f.h / 2 + 14 * s; t = (i + .5) / n; k = 1 - t
    H = 26 * s * (.5 + .5 * math.sin(min(1, t * 1.6) * math.pi / 2)) * (1 - max(0, t - .6))
    f.glow_line(cx, cy, cx, cy - H, 7 * s, at(pal, .65), .55 * k)
    r = Rng(141)
    for q in range(6):
        x = cx + (r.random() - .5) * 12 * s
        h = H * (.5 + .5 * r.random())
        _tongue(f, x, cy, h, (3 + 2 * r.random()) * s, pal, t * .6)
        f.px(x, cy - h, (24, 6, 12))
    f.blob(cx, cy, 10 * s, 4 * s, at(pal, .35), k, .15, i)


@fx("fx_charge_trail", 24, 18, 5, 70, loop=False)
def charge_trail(f, i, n, s):
    """The Crusader's charge: puffs of gold-lit dust kicked up behind."""
    dust, gold = PAL["dust"] if "dust" in PAL else PAL["rope"], PAL["gold"]
    cx, cy = f.w / 2, f.h / 2 + 3; t = (i + .5) / n
    r = Rng(151)
    for q in range(4):
        x = cx + (r.random() - .5) * 12; y = cy - t * 6 * r.random()
        f.disc(x, y, (2 + 3 * t) * (.7 + .3 * r.random()), at(dust, .55 - t * .3), .9 - t * .6)
    for q in range(3):
        f.px(cx + (r.random() - .5) * 14, cy - 2 - t * 8 * r.random(), at(gold, .9), 1 - t)


# --- the code-drawn bursts (same frame and anchor as before)

fx("fx_fire_explosion", 48, 48, 6, 55, loop=False)(lambda f, i, n, s: _fire_burst(f, i, n, .6, PAL["fire"], PAL["smoke"], 4))
fx("fx_mark_burst", 32, 32, 5, 55, loop=False)(lambda f, i, n, s: _ring_burst(f, i, n, s, PAL["arcane"], 161, 6, .5, 12))
fx("fx_rune_impact", 32, 32, 4, 60, loop=False)(lambda f, i, n, s: _shard_burst(f, i, n, 1.0, PAL["rune"], 162))
fx("fx_meteor_impact", 64, 40, 5, 70, loop=False)(lambda f, i, n, s: meteor_blast(f, i, n, .55))
fx("fx_shockwave", 112, 56, 5, 60, loop=False)(lambda f, i, n, s: _slam(f, i, n, 1.6, PAL["steel"], 163))


@fx("fx_necro_eat", 32, 64, 5, (80, 80, 60, 80, 120), loop=False)
def necro_eat(f, i, n, s):
    """An enemy eaten by the circle: green jaws of light rise round it and snap shut, its soul pulled down."""
    pal = PAL["necro"]; cx, gy = 16, 48; t = (i + .5) / n
    f.glow_ell(cx, gy, 12, 5, at(pal, .6), .5)
    f.ell(cx, gy, 10, 3.5, at(pal, .15), .9); f.ring(cx, gy, 10, 3.5, 1, at(pal, .7))
    h = [10, 26, 30, 18, 6][i]; close = [0, .3, 1, 1, 1][i]
    for side in (-1, 1):                            # the jaws: two curved fangs of light
        x0 = cx + side * 9 * (1 - close * .8)
        pts = [(x0, gy), (x0 + side * 3, gy - h * .5), (cx + side * 2 * (1 - close), gy - h), (x0 - side * 2, gy - h * .4)]
        f.poly(pts, at(pal, .6), .9); f.line(x0, gy, cx + side * 2 * (1 - close), gy - h, at(pal, .9))
    if i >= 2:                                      # the soul sucked down into the ground
        for k in range(5):
            y = gy - 4 - ((k * 6 + i * 5) % 26)
            f.disc(cx + math.sin(y * .5) * 2, y, 1.5 - k * .2, at(pal, .9 - k * .1))
    f.glow_line(cx, gy, cx, gy - h, 5, at(pal, .7), .4)


@fx("fx_watch_hit", 16, 16, 4, 80)
def watch_hit(f, i, n, s):
    """Where the watch beam ticks a foe (loop): a little clock face, its hands turning."""
    teal, brass = PAL["teal"], PAL["brass"]; cx, cy = 8, 8
    f.glow(cx, cy, 7, at(teal, .7), .5)
    f.ring(cx, cy, 5, 5, 1, at(teal, .8))
    a = i / n * TAU - math.pi / 2
    f.line(cx, cy, cx + math.cos(a) * 4, cy + math.sin(a) * 4, at(brass, .9))
    f.line(cx, cy, cx + math.cos(a * .25) * 2.5, cy + math.sin(a * .25) * 2.5, at(brass, .7))
    f.px(cx, cy, (255, 255, 255))


@fx("fx_time_burst", 40, 40, 5, (40, 50, 60, 70, 90), loop=False)
def time_burst(f, i, n, s):
    """Stored damage let out: a clock face cracks open and its ticks fly off."""
    teal, brass = PAL["teal"], PAL["brass"]; cx, cy = 20, 20; t = (i + .5) / n; k = 1 - t
    R = 6 + 12 * (1 - (1 - t) ** 2)
    f.glow(cx, cy, R + 4, at(teal, .65), .5 * k)
    f.ring(cx, cy, R, R, max(1, 2 * k), at(teal, .85), k + .2)
    for q in range(12):
        a = q / 12 * TAU; d = R * (1 + t * .6)
        f.line(cx + math.cos(a) * d, cy + math.sin(a) * d, cx + math.cos(a) * (d + 2), cy + math.sin(a) * (d + 2), at(brass, .85), 1, k + .1)
    _flash(f, cx, cy, 4, teal, 1 - i * .5)


@fx("fx_supernova", 160, 160, 8, (40, 50, 60, 70, 80, 90, 110, 140), loop=False, sizes=ZB(.35, 3.0))
def supernova(f, i, n, s):
    """The Living Sun goes off: a white core, a gold shock ring out to radius 80, flares and embers."""
    sun, fire = PAL["gold"], PAL["fire"]; cx, cy = f.w / 2, f.h / 2; R = 78 * s; t = (i + .5) / n; k = 1 - t
    e = 1 - (1 - t) ** 2
    f.glow(cx, cy, R * (.5 + .6 * e), at(sun, .7), .7 * k)
    f.ring(cx, cy, R * e, R * e, max(1, 4 * s * k), at(sun, .9), k + .2)
    f.ring(cx, cy, R * e * .82, R * e * .82, max(1, 2 * s * k), at(fire, .7), k)
    for q in range(12):
        a = q / 12 * TAU + .1
        f.line(cx + math.cos(a) * R * e * .3, cy + math.sin(a) * R * e * .3, cx + math.cos(a) * R * e * .95,
               cy + math.sin(a) * R * e * .95, at(sun, .6), max(1, 2 * s * k), k * .8 + .2)
    if t < .5: f.disc(cx, cy, R * .3 * (1 - t * 2), at(sun, .98))
    _debris(f, cx, cy, R * 1.05, t, _parts(171, int(20 * s)), fire, 1)


@fx("fx_crack", 32, 12, 2, 200)
def crack(f, i, n, s):
    """A crack running along the ground (loop, rotated toward its line), molten gold showing through."""
    gold, rock = PAL["gold"], PAL["stone"]; cy = 6
    f.glow_band(cy, 3, at(gold, .6), .25 + .1 * i)
    y = cy
    r = Rng(181)
    pts = []
    for x in range(0, 33, 3):
        pts.append((x, cy + (r.random() - .5) * 4))
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        f.line(x0, y0 + 1, x1, y1 + 1, at(rock, .2))
        f.line(x0, y0, x1, y1, at(gold, .6 + .15 * i))
    for k in range(3):
        x, yy = pts[2 + k * 3]
        f.line(x, yy, x + 3, yy + (2 if k % 2 else -2), at(gold, .5))


@fx("fx_crack_erupt", 32, 40, 5, (40, 50, 70, 80, 100), loop=False)
def crack_erupt(f, i, n, s):
    """The crack bursts: a spike of molten rock and gold light shoots up, chunks thrown off (ground y 36)."""
    gold, rock, fire = PAL["gold"], PAL["stone"], PAL["fire"]; cx, gy = 16, 36; t = (i + .5) / n; k = 1 - t
    H = 30 * min(1, t * 2.2) * (1 - max(0, t - .7) * 2)
    f.glow_line(cx, gy, cx, gy - H, 6, at(gold, .7), .55 * k)
    f.poly([(cx - 7, gy), (cx - 1, gy - H), (cx + 1, gy - H), (cx + 7, gy)], at(rock, .4), 1)
    f.poly([(cx - 4, gy), (cx, gy - H * .95), (cx + 4, gy)], at(gold, .6), 1)
    f.line(cx, gy, cx, gy - H * .85, at(gold, .92), 2)
    _debris(f, cx, gy - 6, 14, t, _parts(191, 8, math.pi, -math.pi / 2), rock, 1, .6, streak=False, size=1.5)
    _debris(f, cx, gy - 6, 14, t, _parts(192, 6, math.pi, -math.pi / 2), fire, 1, .4)
    f.ell(cx, gy, 8 * (1 + t), 2.5, at(PAL["dust"], .4), .8 * k)


@fx("fx_crater_flare", 128, 128, 5, (40, 50, 70, 80, 100), loop=False, sizes=(.35, .45, .55, .7, .85, 1.0))
def crater_flare(f, i, n, s):
    """The Dawnbreaker's crater flares: a little sun rises out of it on a column of light, rays fanning out
    (ground centre = frame centre, radius 44)."""
    sun, gold = PAL["holy"], PAL["gold"]; cx, cy = f.w / 2, f.h / 2; R = 44 * s; t = (i + .5) / n; k = 1 - t
    H = R * 1.1 * min(1, t * 2.2)
    f.glow_ell(cx, cy, R, R * .5, at(gold, .6), .55 * k)
    f.ring(cx, cy, R * .55, R * .25, max(1, 3 * s * k), at(gold, .6), k + .2)
    f.glow_line(cx, cy, cx, cy - H, 7 * s, at(gold, .65), .5 * k)
    f.line(cx, cy, cx, cy - H, at(gold, .7), max(1, 6 * s * k))
    f.line(cx, cy, cx, cy - H, at(sun, .95), max(1, 2 * s * k))
    sy = cy - H                                     # the sun at the top of the column
    f.glow(cx, sy, 12 * s, at(gold, .75), .6 * k)
    f.disc(cx, sy, 7 * s * (.6 + .4 * k), at(gold, .65)); f.disc(cx - 1 * s, sy - 1 * s, 4.5 * s * (.6 + .4 * k), at(sun, .9))
    for q in range(10):
        a = q / 10 * TAU + t
        r0, r1 = 9 * s, (13 + 4 * (q % 2)) * s
        f.line(cx + math.cos(a) * r0, sy + math.sin(a) * r0, cx + math.cos(a) * r1, sy + math.sin(a) * r1, at(gold, .8), 1, k + .1)
    _debris(f, cx, cy, R, t, _parts(271, int(10 * s), math.pi, -math.pi / 2), gold, .8, .3)


@fx("fx_solar_flare", 26, 16, 4, 120, sizes=ZB(1.0, 2.65))
def solar_flare(f, i, n, s):
    """Sun fire left on the ground by the Living Sun's fireballs: white-gold flames (loop)."""
    pal = PAL["gold"]; cx, cy = f.w / 2, f.h / 2 + 2 * s; rx, ry = 11 * s, 5 * s
    f.glow_ell(cx, cy, rx + 3, ry + 3, at(pal, .7), .4)
    f.blob(cx, cy, rx, ry, at(PAL["fire"], .3), .85, .12, 9)
    f.blob(cx, cy, rx * .6, ry * .55, at(pal, .6), 1, .15, 10 + i * .3)
    r = Rng(201)
    for k in range(int(5 * s)):
        x = cx + (r.random() - .5) * rx * 1.5; y = cy + (r.random() - .5) * ry * 1.2
        ph = (r.random() + i / n) % 1
        _tongue(f, x, y, (2 + 3 * r.random()) * s * math.sin(ph * math.pi), 1.6 * s, pal, ph * .4)


@fx("fx_holy_fire", 28, 22, 3, 110, sizes=ZB(.5, 3.0))
def holy_fire(f, i, n, s):
    """Holy fire on the ground (loop): pale gold flames with white hearts."""
    pal = PAL["holy"]; cx, cy = f.w / 2, f.h / 2 + 3 * s; rx, ry = 11 * s, 4.5 * s
    f.glow_ell(cx, cy, rx + 3, ry + 4, at(pal, .7), .4)
    f.blob(cx, cy, rx, ry, at(pal, .35), .7, .12, 12)
    r = Rng(211)
    for k in range(int(6 * s) + 1):
        x = cx + (r.random() - .5) * rx * 1.6; y = cy + (r.random() - .5) * ry
        ph = (r.random() + i / n) % 1
        _tongue(f, x, y, (3 + 4 * r.random()) * s * (.4 + .6 * math.sin(ph * math.pi)), (1.5 + r.random()) * s, pal, ph * .3)


@fx("fx_burn", 12, 12, 3, 100)
def burn(f, i, n, s):
    """A foe on fire (loop): small flames licking up its middle."""
    pal = PAL["fire"]; cx, cy = 6, 10
    f.glow(cx, cy - 2, 6, at(pal, .6), .4)
    r = Rng(221)
    for k in range(4):
        x = cx + (r.random() - .5) * 7; ph = (r.random() + i / n) % 1
        _tongue(f, x, cy, (3 + 4 * r.random()) * (.4 + .6 * math.sin(ph * math.pi)), 2, pal, ph * .3)


@fx("fx_blink", 32, 32, 5, (50, 60, 70, 80, 100), loop=False)
def blink(f, i, n, s):
    """The Valet blinks: a wine-red swirl closes on the spot, gold motes left hanging."""
    wine, gold = PAL["wine"], PAL["gold"]; cx, cy = 16, 16; t = (i + .5) / n; k = 1 - t
    for q in range(3):
        a0 = q / 3 * TAU + t * 5
        f.ring(cx, cy, 11 * (1 - t * .6), 6 * (1 - t * .6), 1, at(wine, .8), k + .1, (a0, a0 + 1.6))
    f.glow(cx, cy, 10, at(wine, .6), .5 * k)
    _flash(f, cx, cy, 3, wine, 1 - abs(i - 1) * .6)
    _debris(f, cx, cy, 13, t, _parts(231, 7), gold, .7, -.2, streak=False)


@fx("fx_rewind", 48, 48, 5, (50, 60, 70, 80, 100), loop=False)
def rewind(f, i, n, s):
    """Rewind: a teal spiral winds backward round the Butler, clock ticks spinning in it."""
    teal, brass = PAL["teal"], PAL["brass"]; cx, cy = 24, 26; t = (i + .5) / n; k = 1 - t
    for q in range(40):
        u = q / 40; a = -u * TAU * 1.5 - t * 4
        r = 4 + u * 18 * (1 - t * .3)
        f.px(cx + math.cos(a) * r, cy + math.sin(a) * r * .7, at(teal, .5 + u * .45), k + .2)
    for q in range(4):
        a = -q / 4 * TAU - t * 6; r = 16
        f.line(cx + math.cos(a) * r, cy + math.sin(a) * r * .7, cx + math.cos(a) * (r + 3), cy + math.sin(a) * (r + 3) * .7, at(brass, .85), 1, k)
    f.glow(cx, cy, 16, at(teal, .6), .4 * k)


@fx("fx_spin_cleave", 96, 96, 4, (40, 50, 60, 80), loop=False, sizes=ZB(.6, 2.65))
def spin_cleave(f, i, n, s):
    """Radiance spin: a full circle of holy blade light sweeps round the Paladin (reach 44 at size 1)."""
    pal = PAL["holy"]; cx, cy = f.w / 2, f.h / 2; R = 44 * s; t = (i + .5) / n; k = 1 - t
    a1 = -math.pi / 2 + TAU * min(1, t * 1.4)
    a0 = a1 - TAU * .75
    f.glow_ring(cx, cy, R, R * .55, 5 * s, at(pal, .7), .45 * k)
    for w, c, sh in ((5, .55, 1), (3, .8, 1), (1, .98, 1)):
        f.ring(cx, cy, R, R * .55, max(1, w * s * (1 - t * .5)), at(pal, c), k + .2, (a0, a1))
    _debris(f, cx, cy, R * 1.1, t, _parts(241, int(8 * s)), pal, .55)


@fx("fx_boss_sweep", 128, 88, 3, (60, 60, 90), loop=False)
def boss_sweep(f, i, n, s):
    """The Scarecrow Lord's scythe sweep (feet at (40, 56), flipped with him): a steel crescent, straw flying."""
    st, straw = PAL["steel"], PAL["volt"]; cx, cy = 40, 56; k = [1, .8, .45][i]
    a0, a1 = -1.3 + i * .25, 1.0 + i * .25
    f.glow_ring(cx, cy, 64, 26, 5, at(st, .7), .35 * k)
    for w, c in ((8, .35), (5, .6), (2, .85), (1, 1.0)):
        f.ring(cx, cy, 64 - (8 - w) * .5, 26 - (8 - w) * .2, w * (1 - i * .25), at(st, c), k, (a0, a1))
    _debris(f, cx + 50, cy, 20, (i + .5) / n, _parts(251, 9, math.pi, 0), straw, .6, .3, streak=False)


@fx("fx_nest_awaken", 64, 32, 7, (60, 60, 70, 80, 90, 110, 140), loop=False)
def nest_awaken(f, i, n, s):
    """A nest wakes (ground centre (32, 22)): a crimson ring bursts out of the ground, debris and red eyes."""
    blood, dust = PAL["blood"], PAL["dust"]; cx, cy = 32, 22; t = (i + .5) / n; k = 1 - t
    e = 1 - (1 - t) ** 2
    f.glow_ell(cx, cy, 26 * e + 4, 10 * e + 3, at(blood, .6), .45 * k)
    f.ring(cx, cy, 26 * e, 9 * e, max(1, 2 * k), at(blood, .8), k + .1)
    f.ell(cx, cy, 14 * e, 4.5 * e, at(dust, .25), .8 * k)
    _debris(f, cx, cy, 24, t, _parts(261, 10, math.pi, -math.pi / 2), dust, .6, .5, streak=False)
    if 1 <= i <= 4:
        for q in range(3):                          # eyes opening in the dark
            x = cx - 10 + q * 10; y = cy - 2 + (q % 2)
            f.px(x, y, at(blood, .95)); f.px(x + 2, y, at(blood, .95))


# ---------------------------------------------------------------- phase 4: objects and icons (same frame and anchor as before)

@fx("fx_bell", 16, 18, 4, 120)
def bell(f, i, n, s):
    """The service bell over the Butler (loop): a brass bell swinging from its knob, clapper swinging back."""
    br = PAL["brass"]; px_, py_ = 8, 1; a = math.sin(i / n * TAU) * .22
    P = lambda x, y: (px_ + rot(x, y, a)[0], py_ + rot(x, y, a)[1])
    f.glow(8, 10, 9, at(PAL["gold"], .7), .3)
    f.line(*P(0, 0), *P(0, 2), at(br, .45))
    body = [(-3, 3), (3, 3), (4.4, 9), (6.5, 12.5), (6.5, 14), (-6.5, 14), (-6.5, 12.5), (-4.4, 9)]
    cl = P(-math.sin(a) * 9, 15.5)
    f.disc(*cl, 1.2, at(br, .35))
    f.poly([P(x, y) for x, y in body], at(br, .5))
    f.poly([P(x, y) for x, y in [(-2.4, 3.5), (1, 3.5), (1.5, 9), (2, 12.5), (-5.5, 12.5), (-3.6, 9)]], at(br, .62))
    f.line(*P(-1.6, 4.5), *P(-3.6, 11.5), at(br, .85))
    f.line(*P(-6, 13.3), *P(6, 13.3), at(br, .35))
    f.px(*P(-2, 5), (255, 255, 255))


@fx("fx_hourglass", 16, 24, 4, 250)
def hourglass(f, i, n, s):
    """The pocket-watch hourglass (loop): brass frame, glass bulbs, gold sand running down."""
    br, gl, sand = PAL["brass"], PAL["glass"], PAL["gold"]; t = i / n
    f.glow(8, 12, 11, at(PAL["teal"], .6), .3)
    top = [(4, 4), (12, 4), (8.5, 11.5), (7.5, 11.5)]; bot = [(7.5, 12.5), (8.5, 12.5), (12, 20), (4, 20)]
    f.poly(top, at(gl, .4), .55); f.poly(bot, at(gl, .4), .55)
    lv = 5 + t * 4.5                                    # top sand sinks
    w = (11.5 - lv) / 7.5 * 4
    if w > .4: f.poly([(8 - w, lv), (8 + w, lv), (8.3, 11.4), (7.7, 11.4)], at(sand, .6))
    h = 2 + t * 3                                       # bottom pile grows
    f.poly([(4.5, 19.5), (11.5, 19.5), (8, 19.5 - h)], at(sand, .55))
    f.line(8, 19.5 - h, 8, 19.5, at(sand, .75))
    for y in range(12, int(19.5 - h)):                  # the running stream
        if (y + i) % 2 == 0: f.px(8, y, at(sand, .85))
    f.line(5, 5, 7.3, 10.5, at(gl, .9), 1, .7); f.line(5, 19, 7.3, 13.5, at(gl, .8), 1, .5)
    for y0 in (1, 20):
        f.ell(8, y0 + 1.5, 6.5, 1.6, at(br, .45)); f.line(2.5, y0 + 1, 13.5, y0 + 1, at(br, .7))
    for x in (2.5, 13.5): f.line(x, 3, x, 20, at(br, .55))
    f.px(2.5, 6 + i * 3, at(br, .9))


@fx("fx_halo", 24, 10, 4, 120)
def halo(f, i, n, s):
    """A holy halo (loop): a gold ring of light, two glints travelling round it."""
    pal = PAL["holy"]; cx, cy = 12, 5
    f.glow_ring(cx, cy, 9, 3, 2, at(pal, .7), .5)
    f.ring(cx, cy, 9, 3, 1.6, at(pal, .6)); f.ring(cx, cy, 9, 3, .8, at(pal, .85), 1, (math.pi, TAU))
    for q in range(2):
        a = i / n * TAU + q * math.pi
        f.px(cx + math.cos(a) * 9, cy + math.sin(a) * 3, (255, 255, 255))
        f.glow(cx + math.cos(a) * 9, cy + math.sin(a) * 3, 3, at(pal, .9), .5)


@fx("fx_ghost", 16, 18, 4, 120)
def ghost(f, i, n, s):
    """A mage's ghost (loop): a pale wisp bobbing, wavy tail, hollow eyes."""
    pal = PAL["ice"]; oy = math.sin(i / n * TAU) * 1
    f.glow(8, 9 + oy, 8, at(pal, .6), .45)
    tail = [(3, 7 + oy), (13, 7 + oy)]
    for k in range(11):
        x = 13 - k
        tail.append((x, 14 + oy + math.sin(x * 1.3 + i / n * TAU) * 1.5 + k * .1))
    f.poly(tail, at(pal, .7), .85)
    f.disc(8, 7 + oy, 5, at(pal, .7), .9)
    f.disc(7, 6 + oy, 3, at(pal, .85), .9)
    for x in (6, 10): f.px(x, 7 + oy, at(PAL["rune"], .05)); f.px(x, 8 + oy, at(PAL["rune"], .15))
    f.px(8, 10 + oy, at(PAL["rune"], .15))


@fx("fx_ghost_portal", 32, 40, 4, 110)
def ghost_portal(f, i, n, s):
    """A ghost portal (loop): an upright dark oval, its rim of pale spirit fire turning, motes drawn in."""
    ice, deep = PAL["ice"], PAL["rune"]; cx, cy = 16, 20; rx, ry = 10, 16; t = i / n
    f.glow_ell(cx, cy, rx + 3, ry + 3, at(ice, .6), .45)
    f.ell(cx, cy, rx, ry, at(deep, .05), .95)
    for q in range(30):                                  # inward spiral
        u = q / 30; a = u * TAU * 1.6 + t * TAU
        f.px(cx + math.cos(a) * rx * (1 - u) * .85, cy + math.sin(a) * ry * (1 - u) * .85, at(deep, .25 + u * .4), .9)
    f.ring(cx, cy, rx, ry, 1.6, at(ice, .55))
    for q in range(3):
        a0 = q / 3 * TAU + t * TAU / 3
        f.ring(cx, cy, rx, ry, 1, at(ice, .9), 1, (a0, a0 + 1.1))
    r = Rng(301)
    for q in range(5):
        a = r.random() * TAU; u = (r.random() + t) % 1
        f.px(cx + math.cos(a) * (rx + 4) * (1 - u), cy + math.sin(a) * (ry + 4) * (1 - u), at(ice, .9 - u * .4))


def _living_sun(f, i, n, kind):
    gold, fire = PAL["gold"], PAL["fire"]; cx, cy = 16, 16
    k = 1.0 if kind == "idle" else (1.6, 1.3, 1.1)[i]
    R = 6.5 * (1 if kind == "idle" else (1.15, 1.05, 1.0)[i])
    f.glow(cx, cy, 13 * k, at(fire, .6), .55 * k)
    for q in range(12):                                  # corona flames
        a = q / 12 * TAU + i * .14
        L = (3 + 2 * math.sin(q * 2.3 + i * 1.7)) * k
        x0, y0 = cx + math.cos(a) * (R - 1), cy + math.sin(a) * (R - 1)
        x1, y1 = cx + math.cos(a) * (R + L), cy + math.sin(a) * (R + L)
        f.line(x0, y0, x1, y1, at(fire, .6), 2); f.line(x0, y0, (x0 + x1) / 2, (y0 + y1) / 2, at(gold, .7))
    f.disc(cx, cy, R, at(fire, .62)); f.disc(cx - .5, cy - .5, R - 1.5, at(gold, .6))
    f.disc(cx - 1.5, cy - 1.5, R * .45, at(gold, .85)); f.px(cx - 2, cy - 2, (255, 255, 255))
    if kind == "fire":
        f.glow(cx, cy, 7, (255, 255, 230), (.9, .5, .2)[i])
        if i < 2: f.glow_ring(cx, cy, R + 3 + i * 4, R + 3 + i * 4, 2, at(gold, .8), .7 - i * .3)


fx("fx_living_sun_idle", 32, 32, 4, 120)(lambda f, i, n, s: _living_sun(f, i, n, "idle"))
fx("fx_living_sun_fire", 32, 32, 3, (60, 80, 120), loop=False)(lambda f, i, n, s: _living_sun(f, i, n, "fire"))


@fx("fx_orbit_shield", 14, 16, 2, (300, 120))
def orbit_shield(f, i, n, s):
    """An orbiting holy shield (loop): steel-blue face, gold rim and cross; a glint passes on frame 2."""
    gold, face = PAL["holy"], PAL["ice"]
    f.glow(7, 7, 7, at(gold, .7), .3 + .3 * i)
    f.poly([(1, 1), (13, 1), (13, 8), (7, 15), (1, 8)], at(gold, .45))
    f.poly([(2, 2), (12, 2), (12, 7.6), (7, 13.6), (2, 7.6)], at(face, .45))
    f.poly([(2, 2), (7, 2), (7, 13.6), (2, 7.6)], at(face, .6))
    f.line(7, 3, 7, 11, at(gold, .8)); f.line(4, 5.5, 10, 5.5, at(gold, .8)); f.px(7, 5.5, at(gold, .95))
    if i == 1:
        f.line(3, 9, 10, 2, (255, 255, 255), 1, .85); f.glow(7, 6, 5, (255, 255, 240), .5)


@fx("fx_rune_mark", 16, 12, 4, (80, 300, 300, 120), loop=False)
def rune_mark(f, i, n, s):
    """A rune mark on a foe (one-shot): a violet circle draws, the rune burns bright, then fades."""
    pal = PAL["rune"]; cx, cy = 8, 6; k = (.5, 1, .85, .4)[i]; rr = (.7, 1, 1, 1.05)[i]
    f.glow_ell(cx, cy, 8, 5, at(pal, .7), .4 * k)
    f.ring(cx, cy, 6.5 * rr, 4 * rr, 1, at(pal, .55 + .3 * k), .5 + .5 * k)
    if i:                                                # the glyph: a diamond and a stroke
        c = at(pal, .97 if i in (1, 2) else .7)
        f.line(cx, cy - 3, cx + 2.5, cy, c, 1, k); f.line(cx + 2.5, cy, cx, cy + 3, c, 1, k)
        f.line(cx, cy + 3, cx - 2.5, cy, c, 1, k); f.line(cx - 2.5, cy, cx, cy - 3, c, 1, k)
        f.line(cx, cy - 1, cx, cy + 1, c, 1, k)
        f.glow(cx, cy, 3, at(pal, .9), .5 * k)
    if i == 1: f.px(cx, 0, (255, 255, 255)); f.px(cx, 1, at(pal, .9))


def _elite(f, i, n, kind):
    t = i / n; cx, cy = 8, 8
    if kind == "swift":
        pal = PAL["ice"]
        for q, y in enumerate((4, 8, 12)):
            x = 14 - ((t + q * .37) % 1) * 12
            f.line(x, y, x + 5, y, at(pal, .55), 1, .8); f.px(x, y, at(pal, .95))
            f.glow(x + 1, y, 2.5, at(pal, .7), .35)
    elif kind == "armored":
        pal = PAL["steel"]
        f.glow(cx, cy, 7, at(pal, .7), .35)
        f.poly([(3, 3), (13, 3), (13, 8), (8, 14), (3, 8)], at(pal, .4))
        f.poly([(4, 4), (12, 4), (12, 7.6), (8, 12.6), (4, 7.6)], at(pal, .6))
        f.poly([(4, 4), (8, 4), (8, 12.6), (4, 7.6)], at(pal, .72))
        gx = 3 + t * 12
        f.line(gx, 4, gx - 3, 11, (255, 255, 255), 1, .7)
    elif kind == "splits":
        pal = PAL["poison"]; d = 1 + 2.5 * (.5 - .5 * math.cos(t * TAU))
        f.glow(cx, cy, 6, at(pal, .7), .4)
        for sx in (-1, 1):
            f.disc(cx + sx * d, cy, 2.6, at(pal, .5)); f.disc(cx + sx * d - .5, cy - .5, 1.4, at(pal, .8))
        if d < 1.6: f.disc(cx, cy, 2.6, at(pal, .55))
    elif kind == "summoner":
        pal = PAL["toxic_purple"]
        f.ring(cx, cy + 2, 6, 2.5, 1, at(pal, .45), .8)
        for q in range(3):
            a = t * TAU + q / 3 * TAU
            for b in range(3):
                aa = a - b * .35
                f.px(cx + math.cos(aa) * 6, cy + 2 + math.sin(aa) * 2.5 - 3, at(pal, .95 - b * .25))
            f.glow(cx + math.cos(a) * 6, cy - 1 + math.sin(a) * 2.5, 2.5, at(pal, .8), .5)
    else:                                                # burning
        pal = PAL["fire"]; r = Rng(311)
        f.glow(cx, cy + 3, 6, at(pal, .6), .5)
        for q in range(3):
            ph = (r.random() + t) % 1
            _tongue(f, 4 + q * 4, 14, (5 + 3 * r.random()) * (.5 + .5 * math.sin(ph * math.pi)), 2, pal, ph * .3)


for _m in ("swift", "armored", "splits", "summoner", "burning"):
    fx(f"fx_elite_{_m}", 16, 16, 4, 110)(lambda f, i, n, s, _m=_m: _elite(f, i, n, _m))


@fx("fx_dash_dust", 32, 20, 4, (50, 60, 70, 80), loop=False)
def dash_dust(f, i, n, s):
    """Dash start (ground centre (16, 13), flipped with the dash): dust kicked back, pebbles flying."""
    dust = PAL["dust"]; cx, cy = 16, 13; t = (i + .5) / n; k = 1 - t
    r = Rng(321)
    for q in range(5):
        u = r.random(); x = cx + 2 - (4 + u * 10) * (.4 + .6 * t); y = cy - u * 2 * t
        rr = (2 + u * 2.5) * (.6 + .6 * t)
        f.disc(x, y, rr, at(dust, .5 + .2 * k), .4 + .5 * k)
        f.disc(x - .5, y - .7, rr * .55, at(dust, .7 + .25 * k), .4 + .5 * k)
    _debris(f, cx, cy, 13, t, _parts(322, 5, .9, math.pi - .45), dust, .5, .3, streak=False)


@fx("fx_smoke", 60, 28, 4, 180, sizes=ZB(.5, 3.0))
def smoke(f, i, n, s):
    """Hellfire smoke on the ground (loop; radius 24 at size 1): dark billows rolling round."""
    pal = PAL["smoke"]; cx, cy = f.w / 2, f.h / 2; rx, ry = 26 * s, 10 * s; t = i / n
    r = Rng(331)
    f.blob(cx, cy, rx * .85, ry * .75, at(pal, .3), .55, .15, 3 + t * 2)
    for q in range(max(5, int(7 * s))):
        a = r.random() * TAU + t * TAU / 4 * (1 if q % 2 else -1)
        d = r.random() ** .5
        x, y = cx + math.cos(a) * rx * d * .7, cy + math.sin(a) * ry * d * .5
        rr = (6 + r.random() * 4) * s
        f.ell(x, y, rr, rr * .7, at(pal, .4), .75)
        f.ell(x - rr * .2, y - rr * .25, rr * .65, rr * .45, at(pal, .6), .75)
        f.ell(x - rr * .35, y - rr * .4, rr * .3, rr * .2, at(pal, .8), .6)
    f.glow_ell(cx, cy + 2 * s, rx * .5, ry * .4, at(PAL["hell"], .5), .18)


@fx("evo_banquet_ring", 104, 80, 4, 110, sizes=ZB(.6, 2.65))
def banquet_ring(f, i, n, s):
    """Infernal Banquet (loop; radius 48 at size 1, ground centre at the frame centre): a ring of hellfire."""
    hell, fire = PAL["hell"], PAL["fire"]; cx, cy = f.w / 2, f.h / 2; rx, ry = 44 * s, 20 * s
    f.glow_ring(cx, cy, rx, ry, 4 * s, at(hell, .6), .45)
    f.ring(cx, cy, rx, ry, max(1, 2 * s), at(hell, .45))
    f.ring(cx, cy, rx, ry, 1, at(fire, .6), 1, (math.pi, TAU))
    m = int(22 * s)
    for q in range(m):
        a = q / m * TAU + i / n * TAU / m * 2
        x, y = cx + math.cos(a) * rx, cy + math.sin(a) * ry
        ph = (q * .37 + i / n) % 1
        _tongue(f, x, y, (8 + 8 * ((q * 7) % 5) / 5) * s * (.5 + .5 * math.sin(ph * math.pi)) * (1 if math.sin(a) > 0 else .7),
                max(2.5, 3 * s), fire if q % 3 else hell, ph * .3)


# ---------------------------------------------------------------- phase 4: telegraphs (readable first: clear red shapes, a glow, a pulse)

TELE_MS = (150, 150, 150, 150, 120)                      # outline, pulse, filling, filling, flash: 720 ms as before


def _tele(f, i, cx, cy, rx, ry, half=False):
    pal = PAL["blood"]; fill = (0, .15, .45, .8, 1)[i]; pulse = (.5, 1, .6, 1, 1.4)[i]
    f.glow_ring(cx, cy, rx, ry, 3, at(pal, .7), .35 * pulse)
    f.ell(cx, cy, rx, ry, at(pal, .3), .3)
    for y in range(int(cy - ry), int(cy + ry) + 1):      # hatching drifting outward
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= .96 and (x + y + i) % 6 == 0:
                f.px(x, y, at(pal, .55), .55)
    if fill:
        if i == 4:
            f.ell(cx, cy, rx, ry, at(pal, .75), .7)
        else:
            f.ell(cx, cy, rx * fill, ry * fill, at(pal, .45), .65)
            f.ring(cx, cy, rx * fill, ry * fill, 1, at(pal, .7), .8)
    f.ring(cx, cy, rx, ry, 2, at(pal, .7) if i < 4 else (255, 255, 255))
    f.ring(cx, cy, rx, ry, 1, at(pal, .9) if i < 4 else (255, 255, 255), .9)
    if half:
        x0 = int(cx); f.col[:, :x0] = 0; f.lit[:, :x0] = 0


fx("fx_telegraph_circle", 48, 28, 5, TELE_MS, loop=False)(lambda f, i, n, s: _tele(f, i, 24, 14, 22, 11))
fx("fx_telegraph_circle_big", 100, 56, 5, TELE_MS, loop=False)(lambda f, i, n, s: _tele(f, i, 50, 28, 48, 24))
fx("fx_telegraph_sweep", 128, 88, 5, TELE_MS, loop=False)(lambda f, i, n, s: _tele(f, i, 40, 60, 76, 24, True))


def _tele_lane(f, i, n, half):
    """A lane segment (tiles every 32 px along x): red edges, chevrons running forward, a soft glow."""
    pal = PAL["blood"]; cy = f.h / 2
    f.glow_band(cy, half + 2, at(pal, .6), .3)
    f.col[int(cy - half):int(cy + half) + 1, :, :3] = at(pal, .3); f.col[int(cy - half):int(cy + half) + 1, :, 3] = 70
    P = 8 if half < 8 else 16                           # chevrons point forward (+x) and run forward
    for x in range(32):
        for side in (-1, 1):
            f.px(x, cy + side * half, at(pal, .85))
        ph = (i * P // n - x) % P
        for y in range(int(cy - half) + 1, int(cy + half)):
            if abs(ph - abs(y - cy) * (P / 2) / max(half, 1)) < 1: f.px(x, y, at(pal, .7), .8)


fx("fx_telegraph_line", 32, 12, 4, 60)(lambda f, i, n, s: _tele_lane(f, i, n, 4))
fx("fx_telegraph_lane", 32, 56, 4, 60)(lambda f, i, n, s: _tele_lane(f, i, n, 26))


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
