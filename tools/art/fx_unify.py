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
    return tuple(s for s in (0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.15, 1.3, 1.5, 1.75, 2.0, 2.3, 2.65, 3.0) if lo - 1e-6 <= s <= hi + 1e-6)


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
