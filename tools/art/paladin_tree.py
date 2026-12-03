"""Paladin tree art.

Families recolour the Paladin (same frames, all five animations): paladin_crusader (crimson cape, darker steel,
heavy gold), paladin_bastion (sky-blue cape, bright steel). Subclass accessory layers on the same 48x44 grid
(feet (24, 39)), stackable, with idle / walk / attack / attack_up / attack_down / hurt:
  paladin_crusader_acc_banner, _acc_hammers, _acc_charge; paladin_bastion_acc_guardian, _acc_aura, _acc_judgment.
Final classes: paladin_dawnbreaker (gold and white armour, a molten-light hammer instead of the sword, no wings),
  paladin_saint (Bastion colours + halo).
Effects: fx_spin_cleave (96x96 one-shot), fx_light_ring (136x68 loop, ground, drawn at 2x), fx_shockwave (112x56 one-shot, ground),
  fx_crack (32x12 loop, ground), fx_crack_erupt (32x40 one-shot, ground (16, 36)), summon_banner (20x44 idle 2,
  ground (10, 42)), fx_holy_hammer (16x24 loop, falls), fx_holy_fire (28x20 loop, ground), fx_orbit_shield (14x16 loop),
  fx_aegis_aura (80x40 loop, ground), fx_light_pillar (40x80 one-shot, ground (20, 72)), fx_halo (24x10 loop).
Dawnbreaker: fx_sunrise_crater (144x96 loop, drawn at 3x, ground centre (72, 60), dish 66 px each side: offset (0, -12)),
  fx_crater_flare (128x128 one-shot, drawn at 2x, ground centre (64, 96): offset (0, -32)), summon_sun_standard (20x44 idle 2,
  ground (10, 42), like summon_banner). The charge's huge slam is fx_dawn_slam from pixelfx (pixelfx_effects.json).
Summon: summon_guardian (48x44, feet (24, 39), offset (0, -17): idle, walk, attack, hurt, death): a spectral knight.
Icons (16x16): icon_line_radiance_1..3, icon_line_crusader_1..3, icon_line_bastion_1..3,
  icon_sub_crusader_banner / _hammers / _charge, icon_sub_bastion_guardian / _aura / _judgment.
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from common import P, rgba, new, put, outline, line, blob
from heroes import PALADIN, LEGS_IDLE, LEGS_WALK, LEGS_ATK, frame, hurt, thick, FW, FH, OX, OY
from weapons import make_set, from_rows, stamp
from variants import remap
from mage_tree import death_of

KINDS = ("idle", "walk", "attack", "attack_up", "attack_down")
LEGS = {"idle": LEGS_IDLE, "walk": LEGS_WALK, "attack": LEGS_ATK, "attack_up": LEGS_ATK, "attack_down": LEGS_ATK}
MS = {"idle": [500, 500], "walk": [130] * 4, "attack": [160, 90, 200], "attack_up": [160, 90, 200], "attack_down": [160, 90, 200]}
GOLD = ["#fff2a0", "#fee761", "#feae34", "#c27a1a", "#7a4a10"]
LIGHT = ["#ffffff", "#fff6c8", "#fee761", "#feae34"]
SKY = ["#e8f4ff", "#9ad0ff", "#4a90d8", "#2a5a9a", "#183a6a"]
CRIMSON = ["#ff8a7a", "#d83a3a", "#a42430", "#6a1420"]

CAPE = {"#8b4a9c": 0, "#68386c": 1, "#3c2147": 2}
CRUSADER = {"#8b4a9c": CRIMSON[1], "#68386c": CRIMSON[2], "#3c2147": CRIMSON[3],
            P["s0"]: "#c8ccd8", P["s1"]: "#9aa0b4", P["s2"]: "#6a7088", P["s3"]: "#454a60", P["y1"]: "#feae34"}
# Dawnbreaker: white-and-gold armour, a sunrise-red cape and plume, brighter trim
DAWN = {"#8b4a9c": "#f2802a", "#68386c": "#c24a1a", "#3c2147": "#7a2a10", P["s0"]: "#f0e2c0", P["s1"]: "#d4b474",
        P["s2"]: "#a87a34", P["s3"]: "#6e4818", P["s4"]: "#4a2e10", P["y1"]: "#fee761"}
BASTION = {"#8b4a9c": SKY[2], "#68386c": SKY[3], "#3c2147": SKY[4], P["s0"]: "#ffffff", P["s1"]: "#d8e4f4",
           P["s2"]: "#a8b8d0", P["s3"]: "#6a7c98"}


def drop_of(kind, i):
    return LEGS[kind][i][1]


def variant(S, A, key, mapping, over=(), ch=PALADIN):
    for kind in KINDS:
        names = []
        for i in range(len(PALADIN[kind])):
            im = remap(frame(ch, kind, i), mapping)
            for o in over: im = Image.alpha_composite(o(kind, i, under=True), im) if getattr(o, "behind", False) else Image.alpha_composite(im, o(kind, i))
            nm = f"{key}_{kind}_{i}"; S[nm] = im; names.append(nm)
        A[f"{key}_{kind}"] = dict(frames=names, ms=MS[kind], loop=not kind.startswith("attack"))
    S[f"{key}_hurt_0"] = hurt(S[f"{key}_idle_0"]); A[f"{key}_hurt"] = dict(frames=[f"{key}_hurt_0"], ms=[100], loop=False)


def layer(S, A, key, fn):
    """an accessory layer for every Paladin frame (transparent elsewhere)."""
    for kind in KINDS:
        names = []
        for i in range(len(PALADIN[kind])):
            nm = f"{key}_{kind}_{i}"; S[nm] = outline(fn(kind, i)); names.append(nm)
        A[f"{key}_{kind}"] = dict(frames=names, ms=MS[kind], loop=not kind.startswith("attack"))
    S[f"{key}_hurt_0"] = hurt(S[f"{key}_idle_0"]); A[f"{key}_hurt"] = dict(frames=[f"{key}_hurt_0"], ms=[100], loop=False)


# ---------------------------------------------------------------- accessory layers (frame coords: body at OX, OY)
def acc_banner(kind, i):
    """a small crimson pennant on a pole strapped to the back."""
    img = new(FW, FH); d = drop_of(kind, i); x = OX + 6; top = OY + 2 + d
    for y in range(top, OY + 20 + d): put(img, x, y, GOLD[3])
    wave = (i % 2) if kind == "walk" else 0
    for y in range(4):
        for k in range(6 - y):
            put(img, x - 1 - k, top + 1 + y + (k * wave) // 4, CRIMSON[1] if y < 2 else CRIMSON[2])
    put(img, x - 3, top + 2, GOLD[1]); put(img, x, top - 1, GOLD[1])
    return img


def acc_hammers(kind, i):
    """a war hammer hanging at the belt."""
    img = new(FW, FH); d = drop_of(kind, i); x, y = OX + 8, OY + 19 + d
    for k in range(6): put(img, x, y + k, "#7a4f24")
    for yy in range(y + 5, y + 8):
        for xx in range(x - 2, x + 3): put(img, xx, yy, "#9aa0b4" if yy < y + 7 else "#6a7088")
    put(img, x - 2, y + 5, GOLD[1])
    return img


def acc_charge(kind, i):
    """golden spurs and a glow at the heels."""
    img = new(FW, FH); legs = LEGS[kind][i][0]
    for fx in (OX + 10 + legs[0], OX + 12 + legs[1]):
        put(img, fx - 2, OY + 29, GOLD[1]); put(img, fx - 3, OY + 29, GOLD[2])
        put(img, fx - 1, OY + 30, LIGHT[2], 180); put(img, fx + 1, OY + 30, LIGHT[3], 140)
    return img


def acc_guardian(kind, i):
    """a ghostly blue pauldron on the front shoulder."""
    img = new(FW, FH); d = drop_of(kind, i); x, y = OX + 13, OY + 13 + d
    blob(img, x, y, 3.5, 2.6, [SKY[0], SKY[1], SKY[2]])
    for k in range(3): put(img, x - 2 + k * 2, y + 2, SKY[3])
    return img


def acc_aura(kind, i):
    """a glowing golden sun sigil on the tabard."""
    img = new(FW, FH); d = drop_of(kind, i); x, y = OX + 12, OY + 16 + d
    blob(img, x, y, 1.6, 1.6, [LIGHT[0], LIGHT[2]])
    for a in range(0, 360, 90): put(img, x + round(math.cos(math.radians(a)) * 3), y + round(math.sin(math.radians(a)) * 3), GOLD[1])
    return img


def acc_judgment(kind, i):
    """a thin halo floating over the helm."""
    img = new(FW, FH); d = drop_of(kind, i); cx, cy = OX + 11, OY - 1 + d
    for a in range(0, 360, 20):
        put(img, cx + math.cos(math.radians(a)) * 5, cy + math.sin(math.radians(a)) * 1.6, LIGHT[1] if a < 180 else GOLD[1])
    return img


# Dawnbreaker's hammer: molten light (colours outside every remap table, so they stay hot)
HAMMER_COL = dict(W="#ffffff", h="#fff6c8", y="#fee761", g="#ffc23d", o="#f2802a", l="#a8742a", L="#7a4a10")
HAMMER_UP = ["ogyyygo", "yhWWWhy", "yhWWWhy", "yhhWhhy", "oggyggo", "..olo..", "...lL..", "...lL..", "...lL..",
             "...lL..", "...lL..", "...lL..", "..gyg.."]
HAMMER_UP_GRIP = (3, 10)


def hammer_diag(up, grip):
    """the upright hammer turned 45 degrees clockwise (nearest pixel), grip kept."""
    W = 17; img = new(W, W); g = (5, 11); src = up.load(); c = math.cos(math.radians(45))
    for y in range(W):
        for x in range(W):
            dx, dy = x - g[0], y - g[1]
            u, v = dx * c + dy * c, -dx * c + dy * c          # rotate back 45 degrees counter-clockwise
            sx, sy = round(u + grip[0]), round(v + grip[1])
            if 0 <= sx < up.width and 0 <= sy < up.height and src[sx, sy][3]: img.putpixel((x, y), src[sx, sy])
    return img, g


_HUP = from_rows(HAMMER_UP, HAMMER_COL)
HAMMER = make_set(_HUP, HAMMER_UP_GRIP, *hammer_diag(_HUP, HAMMER_UP_GRIP))


def dawn_arm(img, sx, sy, hand, ang, drop):
    hx, hy = sx + hand[0], sy + hand[1] + drop
    stamp(img, HAMMER, ang, hx, hy)
    thick(img, sx, sy + drop, hx, hy, ["s0", "s1", "s2"])                               # armoured arm
    put(img, (sx + hx) / 2, (sy + drop + hy) / 2, "y1")                                  # gold elbow
    for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)): put(img, hx + a - .5, hy + b - .5, "s2" if b else "s1")


DAWNBREAKER = dict(PALADIN, arm=dawn_arm)


def hammer_glow(kind, i):
    """a soft ring of light round the hammer head, and sparks coming off it."""
    img = new(FW, FH); spec = PALADIN[kind][i]; d = drop_of(kind, i)
    a = math.radians(spec["ang"]); hx = OX + 13 + spec["hand"][0]; hy = OY + 14 + spec["hand"][1] + d
    cx, cy = hx + math.cos(a) * 8, hy + math.sin(a) * 8
    rnd = random.Random(sum(map(ord, kind)) * 7 + i)
    for _ in range(4):                                                     # sparks rising off the molten head
        put(img, cx + rnd.randint(-5, 5), cy - rnd.randint(4, 9), GOLD[1] if rnd.random() < .5 else GOLD[2], 220)
    return img


def saint_halo(kind, i):
    img = new(FW, FH); d = drop_of(kind, i); cx, cy = OX + 11, OY - 2 + d
    for a in range(0, 360, 12):
        put(img, cx + math.cos(math.radians(a)) * 7, cy + math.sin(math.radians(a)) * 2.2, LIGHT[0] if a < 180 else GOLD[1])
    for a in range(0, 360, 60):                                          # rays inside the halo, soft
        put(img, cx + math.cos(math.radians(a)) * 4, cy + math.sin(math.radians(a)) * 1.2, LIGHT[1], 150)
    return img


# ---------------------------------------------------------------- effects
def ring(img, cx, cy, rx, ry, cols, thick=2, a=255):
    for y in range(int(cy - ry - thick - 1), int(cy + ry + thick + 2)):
        for x in range(int(cx - rx - thick - 1), int(cx + rx + thick + 2)):
            d = math.hypot((x + .5 - cx) / rx, (y + .5 - cy) / ry)
            e = abs(d - 1) * min(rx, ry)
            if e < thick:
                put(img, x, y, cols[min(len(cols) - 1, int(e / thick * len(cols)))], a)


def spin_cleave(f):
    """a full swoosh around the hero: each pixel is placed by its angle along the swing, so no gaps."""
    img = new(96, 96); a0 = math.radians(f * 110)
    for y in range(96):
        for x in range(96):
            dx, dy = x + .5 - 48, (y + .5 - 48) / .7
            r = math.hypot(dx, dy)
            ang = (math.atan2(dy, dx) - a0) % math.tau
            k = ang / math.radians(360)                                      # 0 = tail, 1 = blade edge
            width = 4 + k * 10
            if 44 - width <= r <= 44:
                t = (44 - r) / width
                put(img, x, y, LIGHT[0] if t < .3 else LIGHT[1] if t < .65 else GOLD[1], int(255 * k ** .6))
    return img


def light_ring(f):
    """drawn at 2x (136x68, centre (68, 34), ring 56 px each side): holy_cleave scales it reach / 56."""
    Z = 2; img = new(136, 68); ring(img, 68, 34, (28 - f % 2) * Z, 13 * Z, [LIGHT[1], GOLD[1], GOLD[2]], 2.2 * Z, 200)
    rnd = random.Random(f)
    for _ in range(6):
        x, y = 68 + (rnd.randint(8, 56) - 32) * Z, 34 + (rnd.randint(4, 28) - 16) * Z
        put(img, x, y, LIGHT[0], 220); put(img, x + 1, y, LIGHT[0], 150)
    return img


def shockwave(f):
    img = new(112, 56); R = 12 + f * 9; a = [255, 230, 190, 140, 80][f]           # 112x56 so the last ring is whole; centre (56, 28)
    ring(img, 56, 28, R, R * .45, [LIGHT[0], GOLD[1], GOLD[3]], 3, a)
    if f < 2:
        for k in range(10):
            ang = k / 10 * math.tau
            put(img, 56 + math.cos(ang) * (R - 4), 28 + math.sin(ang) * (R - 4) * .45, "#c8b48a", a)
    return img


def crack(f):
    img = new(32, 12); rnd = random.Random(4)
    x, y = 2, 6
    while x < 30:
        nx, ny = x + rnd.randint(2, 4), max(2, min(9, y + rnd.randint(-2, 2)))
        line(img, x, y, nx, ny, "#2a1e14"); line(img, x, y - 1, nx, ny - 1, GOLD[1] if (f + x) % 3 else LIGHT[1])
        x, y = nx, ny
    return img


def crack_erupt(f):
    img = new(32, 40); h = [10, 26, 34, 30, 18][f]; a = [255, 255, 230, 170, 90][f]
    for y in range(36 - h, 37):
        w = 3 + (36 - y) / max(1, h) * 5
        for x in range(int(16 - w), int(16 + w)):
            put(img, x, y, LIGHT[0] if abs(x - 16) < w * .4 else GOLD[1], a)
    rnd = random.Random(f)
    for _ in range(6): put(img, 16 + rnd.randint(-10, 10), 36 - rnd.randint(0, h), "#a07a4a", a)
    return img


def banner_prop(f):
    img = new(20, 44)
    for y in range(4, 43): put(img, 4, y, GOLD[3]); put(img, 5, y, GOLD[4])
    blob(img, 4.5, 3, 1.6, 1.6, [GOLD[0], GOLD[1]])
    wave = [0, 1][f]
    for y in range(6, 24):
        for x in range(6, 18):
            off = round(math.sin((x - 6) * .6 + f * 2) * wave)
            c = CRIMSON[1] if (x + y) % 7 else CRIMSON[2]
            if 10 <= x <= 13 and 9 <= y <= 20 or 8 <= x <= 15 and 13 <= y <= 15: c = GOLD[1]   # gold cross
            put(img, x, y + off, c)
    for x in range(6, 18, 2): put(img, x, 24 + (x // 2 + f) % 2, CRIMSON[3])
    for x in range(1, 9): put(img, x, 43, "#4a3a28")
    return outline(img)


def holy_hammer(f):
    img = new(16, 24)
    for y in range(9, 23): put(img, 7, y, "#7a4f24"); put(img, 8, y, "#5a3a18")
    for y in range(2, 10):
        for x in range(2, 14): put(img, x, y, "#d8e4f4" if y < 5 else "#a8b8d0" if y < 8 else "#6a7c98")
    put(img, 3 + f % 2, 3, LIGHT[0])
    out = outline(img)
    for y in range(0, 4): put(out, 8, y, LIGHT[1], 120)
    return out


def holy_fire(f):
    img = new(28, 20); rnd = random.Random(f + 3)                                   # 24x12 drawing padded 2/4 so the patch is whole; centre (14, 10)
    for y in range(20):
        for x in range(28):
            d = ((x + .5 - 14) / 11) ** 2 + ((y + .5 - 12) / 4) ** 2
            if d <= 1: put(img, x, y, GOLD[3] if d > .7 else GOLD[2], 150)
    for k in range(5):
        x = 5 + k * 4 + rnd.randint(-1, 1); h = 3 + (k + f) % 3
        for y in range(12 - h, 13): put(img, x, y, LIGHT[1] if y < 12 - h + 2 else GOLD[1])
    return img


def orbit_shield(f):
    img = new(14, 16)
    for y in range(1, 15):
        w = 6 if y < 9 else 6 - (y - 8)
        for x in range(7 - w, 7 + w): put(img, x, y, SKY[1] if x < 7 else SKY[2])
    for y in range(3, 12): put(img, 7, y, GOLD[1])
    for x in range(4, 11): put(img, x, 6, GOLD[1])
    out = outline(img, SKY[4])
    if f == 1: put(out, 4, 3, "w"); put(out, 5, 2, "w")
    return out


def aegis_aura(f):
    img = new(80, 40)                                                               # 72x36 drawing padded 4/2 so the rim is whole; centre (40, 20)
    for y in range(40):
        for x in range(80):
            d = math.hypot((x + .5 - 40) / 34, (y + .5 - 20) / 16)
            if d <= 1: put(img, x, y, GOLD[1], int(60 * d) + 10)
    ring(img, 40, 20, 33, 15, [LIGHT[1], GOLD[1]], 1.5, 200)
    for k in range(6):
        ang = k / 6 * math.tau + f * .5
        put(img, 40 + math.cos(ang) * 30, 20 + math.sin(ang) * 13, LIGHT[0])
    return img


def light_pillar(f):
    """40x80, ground (20, 72): the base ring is whole; the beam runs off the top on purpose (it falls from the sky)."""
    img = new(40, 80); w = [3, 9, 10, 7, 3][f]; a = [200, 255, 240, 180, 110][f]
    for y in range(0, 73):
        for x in range(20 - w, 20 + w):
            t = abs(x + .5 - 20) / w
            put(img, x, y, LIGHT[0] if t < .35 else LIGHT[1] if t < .7 else GOLD[1], a)
    ring(img, 20, 72, w + 3, 3, [LIGHT[1], GOLD[2]], 1.5, a)
    return img


def halo_fx(f):
    img = new(24, 10)
    for a in range(0, 360, 10):
        put(img, 12 + math.cos(math.radians(a + f * 20)) * 10, 5 + math.sin(math.radians(a + f * 20)) * 3, LIGHT[0] if a % 40 else GOLD[1])
    return img


# ---------------------------------------------------------------- the spectral guardian (minion-style animations)
GHOST = {P["s0"]: "#e8f4ff", P["s1"]: "#9ad0ff", P["s2"]: "#4a90d8", P["s3"]: "#2a5a9a", "#8b4a9c": "#9ad0ff",
         "#68386c": "#4a90d8", "#3c2147": "#2a5a9a", P["y1"]: "#e8f4ff", P["y2"]: "#ffffff"}


def ghostly(im):
    out = remap(im, GHOST); px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a: px[x, y] = (r, g, b, int(a * .8))
    return out


def guardian(S, A):
    walk = [ghostly(frame(PALADIN, "walk", i)) for i in range(4)]
    atk = [ghostly(frame(PALADIN, "attack", i)) for i in range(3)]
    idle = [ghostly(frame(PALADIN, "idle", i)) for i in range(2)]
    for name, frames, ms, loop in (("idle", idle, [500, 500], True), ("walk", walk, [130] * 4, True), ("attack", atk, [160, 90, 200], False),
                                   ("death", [death_of(walk[1], FW, FH, (24, 39), f, SKY[1]) for f in range(4)], [120, 140, 160, 200], False),
                                   ("hurt", [hurt(walk[0])], [100], False)):
        names = []
        for i, im in enumerate(frames): n = f"summon_guardian_{name}_{i}"; S[n] = im; names.append(n)
        A[f"summon_guardian_{name}"] = dict(frames=names, ms=ms, loop=loop)


# ---------------------------------------------------------------- icons
def emblem(kind):
    img = new(16, 16)
    if kind == "radiance":
        blob(img, 8, 8, 3.5, 3.5, [LIGHT[0], GOLD[1], GOLD[2]])
        for a in range(0, 360, 45): line(img, 8 + math.cos(math.radians(a)) * 4.5, 8 + math.sin(math.radians(a)) * 4.5, 8 + math.cos(math.radians(a)) * 7, 8 + math.sin(math.radians(a)) * 7, GOLD[1])
    elif kind == "crusader":
        for y in range(8, 15): put(img, 8, y, "#7a4f24")
        for y in range(2, 8):
            for x in range(3, 13): put(img, x, y, CRIMSON[1] if y < 5 else CRIMSON[2])
        put(img, 4, 3, GOLD[1])
    elif kind == "bastion":
        for y in range(1, 15):
            w = 6 if y < 9 else 6 - (y - 8)
            for x in range(8 - w, 8 + w): put(img, x, y, SKY[1] if x < 8 else SKY[2])
        for y in range(3, 12): put(img, 8, y, GOLD[1])
        for x in range(5, 11): put(img, x, 6, GOLD[1])
    return outline(img)


def pips(img, n):
    for k in range(n):
        x = 15 - (n - k) * 3
        for y in range(11, 15): put(img, x, y, GOLD[1]); put(img, x + 1, y, GOLD[3])
    return img


def sub_icon(kind):
    img = new(16, 16)
    if kind == "banner": img.alpha_composite(banner_prop(0).resize((10, 22)).crop((0, 0, 10, 16)), (3, 0))
    elif kind == "hammers": img.alpha_composite(holy_hammer(0).crop((0, 0, 16, 16)), (0, 0))
    elif kind == "charge":
        for k in range(4): line(img, 1 + k, 12 - k * 2, 9 + k, 12 - k * 2, GOLD[k % 2 + 1])
        blob(img, 12, 8, 2.5, 2.5, [LIGHT[0], GOLD[1]])
    elif kind == "guardian": img.alpha_composite(ghostly(frame(PALADIN, "idle", 0)).crop((14, 8, 30, 24)), (0, 0))
    elif kind == "aura":
        ring(img, 8, 9, 6, 4, [LIGHT[1], GOLD[1]], 1.5); blob(img, 8, 8, 2, 2, [LIGHT[0], GOLD[1]])
    elif kind == "judgment":
        for y in range(0, 15):
            for x in range(6, 10): put(img, x, y, LIGHT[0] if 7 <= x <= 8 else GOLD[1])
        ring(img, 8, 14, 5, 1.5, [GOLD[1]], 1)
    return outline(img)


# ---------------------------------------------------------------- Dawnbreaker effects
MOLTEN = ["#ffffff", "#fff6c8", "#fee761", "#feae34", "#f2802a", "#c24a1a"]


CRATER_Z = 3   # drawn at 3x so the big Dawnbreaker craters are not blown-up blocks (user, 3 Dec 2026)


def sunrise_crater(f):
    """a burning dish in the ground, white-hot in the middle, with the sun's rays rising out of it.
    144x96, ground centre (72, 60), dish 66 px wide each side (hammer_slam.gd scales by r / 66)."""
    Z = CRATER_Z; img = new(48 * Z, 32 * Z); cx, cy = 24 * Z, 20 * Z; rnd = random.Random(11)
    ring(img, cx, cy, 21 * Z, 9.5 * Z, ["#3a1d14", "#5e2c1c", "#8a4a24"], 2 * Z)   # scorched lip
    for y in range(32 * Z):
        for x in range(48 * Z):
            d = math.hypot((x + .5 - cx) / (19.5 * Z), (y + .5 - cy) / (8.5 * Z))
            if d > 1: continue
            n = (math.sin(x / Z * 1.7 + y / Z * 2.3) + math.sin(x / Z * .6 - y / Z * 1.9 + f * 1.6)) * .08
            k = min(len(MOLTEN) - 1, max(0, int((d + n) * 5.2)))
            put(img, x, y, MOLTEN[k], 235)
    for _ in range(9):                                                              # dark crust cracks in the molten floor
        a = rnd.uniform(0, math.tau); r0 = rnd.uniform(.4, .7)
        for t in range(4 * Z):
            put(img, cx + math.cos(a + t * .01) * (r0 + t * .1 / Z) * 19 * Z, cy + math.sin(a + t * .01) * (r0 + t * .1 / Z) * 8 * Z, "#7a2a10", 220)
    for k in range(5):                                                              # rays rising, breathing per frame
        x0 = cx + (-8 + k * 4) * Z; h = (6 + ((k * 3 + f) % 4) * 2) * Z
        for y in range(cy - h, cy - Z):
            t = (cy - y) / h
            for dx in range(Z - 1):
                put(img, x0 + dx, y, LIGHT[1] if t < .3 else GOLD[1] if t < .7 else GOLD[2], int(200 * (1 - t)) + 50)
    for k in range(3):                                                              # embers floating up
        ex, ey = cx + (-10 + k * 9 + (f % 2)) * Z, cy - (3 + ((f * 3 + k * 4) % 10)) * Z
        for dx in range(Z - 1):
            for dy in range(Z - 1): put(img, ex + dx, ey + dy, GOLD[1], 210)
    return img


def crater_flare(f):
    """the crater flares: a white sun bursts up out of it in a column of light."""
    """drawn at 2x: 128x128, ground centre (64, 96) -> offset (0, -32); hammer_slam scales it r / 44."""
    Z = 2; img = new(64 * Z, 64 * Z); cx, gy = 32 * Z, 48 * Z; a = [255, 255, 235, 170, 90][f]
    h = [10, 26, 34, 32, 24][f] * Z; w = [5, 7, 6, 5, 3][f] * Z
    for y in range(gy - h, gy + 1):                                                 # the column
        t = (gy - y) / max(1, h); ww = w * (1 - t * .5)
        for x in range(int(cx - ww - 1), int(cx + ww + 2)):
            e = abs(x + .5 - cx) / max(.5, ww)
            if e <= 1: put(img, x, y, (LIGHT[0] if f < 3 else LIGHT[2]) if e < .45 else GOLD[1] if e < .8 else GOLD[2], a)
    R = [3, 6, 7, 6, 4][f] * Z                                                      # the sun at its head
    blob(img, cx, gy - h, R, R, [LIGHT[0], LIGHT[1], GOLD[1]] if f < 3 else [LIGHT[2], GOLD[1], GOLD[2]])
    ring(img, cx, gy, (8 + f * 4) * Z, (3 + f * 1.6) * Z, [LIGHT[1], GOLD[1], GOLD[3]], 2 * Z, a)  # ground ring
    for k in range(12):                                                             # rays round the sun
        ang = k / 12 * math.tau + f * .2; r1 = R + (2 + f) * Z
        for dx in range(Z):
            for dy in range(Z): put(img, cx + math.cos(ang) * r1 + dx, gy - h + math.sin(ang) * r1 + dy, GOLD[0], a)
    return img


def sun_standard(f):
    """the war banner turned sun standard: white cloth with a gold sun, a sun finial."""
    img = new(20, 44)
    for y in range(5, 43): put(img, 4, y, GOLD[2]); put(img, 5, y, GOLD[3])
    blob(img, 4.5, 3, 2.2, 2.2, [LIGHT[0], LIGHT[1], GOLD[1]])                     # sun finial
    wave = [0, 1][f]
    for y in range(6, 25):
        for x in range(6, 18):
            off = round(math.sin((x - 6) * .6 + f * 2) * wave)
            c = "#ffffff" if (x + y) % 9 else "#f4ecd8"
            dd = math.hypot(x - 11.5, y - 14.5)
            if dd < 3.2: c = GOLD[1] if dd < 2 else GOLD[2]                          # the sun
            elif dd < 5.5 and (round(math.degrees(math.atan2(y - 14.5, x - 11.5))) // 45) % 2 == 0: c = GOLD[1]
            put(img, x, y + off, c)
    for x in range(6, 18, 2): put(img, x, 25 + (x // 2 + f) % 2, GOLD[2])
    for x in range(1, 9): put(img, x, 43, "#4a3a28")
    out = outline(img)
    for k in range(0, 360, 45):                                                     # glow round the finial
        put(out, 4.5 + math.cos(math.radians(k)) * 4, 3 + math.sin(math.radians(k)) * 4, LIGHT[1], 110 if (k // 45 + f) % 2 else 60)
    return out


def build_paladin_tree():
    S, A = {}, {}
    variant(S, A, "paladin_crusader", CRUSADER)
    variant(S, A, "paladin_bastion", BASTION)
    for key, fn in (("paladin_crusader_acc_banner", acc_banner), ("paladin_crusader_acc_hammers", acc_hammers),
                    ("paladin_crusader_acc_charge", acc_charge), ("paladin_bastion_acc_guardian", acc_guardian),
                    ("paladin_bastion_acc_aura", acc_aura), ("paladin_bastion_acc_judgment", acc_judgment)):
        layer(S, A, key, fn)
    variant(S, A, "paladin_dawnbreaker", DAWN, over=(hammer_glow,), ch=DAWNBREAKER)
    variant(S, A, "paladin_saint", BASTION, over=(saint_halo, acc_guardian, acc_aura))
    for key, fn, n, ms, loop in (("fx_spin_cleave", spin_cleave, 4, [40, 50, 60, 80], False), ("fx_light_ring", light_ring, 2, [200, 200], True),
                                  ("fx_shockwave", shockwave, 5, [40, 50, 60, 70, 90], False), ("fx_crack", crack, 2, [200, 200], True),
                                  ("fx_crack_erupt", crack_erupt, 5, [40, 50, 70, 80, 100], False), ("fx_holy_hammer", holy_hammer, 2, [120, 120], True),
                                  ("fx_holy_fire", holy_fire, 3, [110] * 3, True), ("fx_orbit_shield", orbit_shield, 2, [300, 120], True),
                                  ("fx_aegis_aura", aegis_aura, 4, [150] * 4, True), ("fx_light_pillar", light_pillar, 5, [40, 60, 80, 90, 110], False),
                                  ("fx_halo", halo_fx, 4, [120] * 4, True),
                                  ("fx_sunrise_crater", sunrise_crater, 4, [140] * 4, True),
                                  ("fx_crater_flare", crater_flare, 5, [40, 50, 70, 80, 100], False)):
        names = []
        for f in range(n): nm = f"{key}_{f}"; S[nm] = fn(f); names.append(nm)
        A[key] = dict(frames=names, ms=ms, loop=loop)
    names = []
    for f in range(2): nm = f"summon_banner_idle_{f}"; S[nm] = banner_prop(f); names.append(nm)
    A["summon_banner_idle"] = dict(frames=names, ms=[300, 300], loop=True)
    names = []
    for f in range(2): nm = f"summon_sun_standard_idle_{f}"; S[nm] = sun_standard(f); names.append(nm)
    A["summon_sun_standard_idle"] = dict(frames=names, ms=[300, 300], loop=True)
    guardian(S, A)
    for fam in ("radiance", "crusader", "bastion"):
        for n in (1, 2, 3): S[f"icon_line_{fam}_{n}"] = pips(emblem(fam).copy(), n)
    for k in ("banner", "hammers", "charge"): S[f"icon_sub_crusader_{k}"] = sub_icon(k)
    for k in ("guardian", "aura", "judgment"): S[f"icon_sub_bastion_{k}"] = sub_icon(k)
    return S, A
