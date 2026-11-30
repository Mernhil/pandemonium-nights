"""Mage final classes.

Living Sun (Fire final): mage_sun (48x44, feet (24, 39)), fx_living_sun (32x32: idle 4, fire 3),
  fx_supernova (160x160, 8 one-shot), fx_solar_flare (24x12 loop), fx_comet (32x16 loop, faces right),
  hud_bar_fill_heat (76x4).
Lich King (Necromancy final): mage_lich, mage_lich_ghost (48x44), prop_phylactery (24x32, ground (12, 30):
  idle 4, drain 4, revive 6), summon_bone_colossus (80x80, feet (40, 74): idle, walk, attack, hurt, death).
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from common import P, rgba, new, put, outline, line, blob, Off
from heroes import MAGE, MAGE_PAL, frame, hurt, FW, FH, OX, OY
from variants import remap, pose
from mage_tree import creature, limb, BONE, NEC, FIREC
from hud import bar_fill

SUN = ["#fffbe8", "#fff2a0", "#fee761", "#feae34", "#f77622"]
SUN_MAP = {"b1": "y2", "b2": "y1", "b3": "o1",                     # white robe, gold trim and runes
           MAGE_PAL["1"]: "#ffffff", MAGE_PAL["2"]: "#e4e8f0", MAGE_PAL["3"]: "#b8bfd0",
           MAGE_PAL["4"]: "#c27a1a", MAGE_PAL["5"]: "#6a3e10"}
LICH_MAP = {"b1": NEC[1], "b2": NEC[2], "b3": NEC[3],
            MAGE_PAL["1"]: "#5a4a6a", MAGE_PAL["2"]: "#3e3050", MAGE_PAL["3"]: "#2a2038",
            MAGE_PAL["4"]: "#1c1428", MAGE_PAL["5"]: "#0e0a16",
            "d1": "#d8cfb4", "#c98e6b": "#a89c80"}                     # skin becomes bone
MS = {"idle": [500, 500], "walk": [130] * 4, "attack": [160, 90, 200]}


def halo(kind, i):
    drop, _, _ = pose(kind, i)
    img = new(FW, FH); v = Off(img, OX, OY)
    for a in range(0, 360, 12):                                     # sun ring behind the hood, with short rays
        r = math.radians(a + i * 6)
        put(v, 10 + math.cos(r) * 7, 6 + drop + math.sin(r) * 7, "y1")
        if a % 36 == 0: put(v, 10 + math.cos(r) * 9, 6 + drop + math.sin(r) * 9, "y2")
    return img


def crown(kind, i):
    drop, _, _ = pose(kind, i)
    img = new(FW, FH); v = Off(img, OX, OY)
    for x in range(6, 15): put(v, x, 3 + drop, BONE[1])           # band
    for k, h in enumerate((3, 2, 4, 2, 3)):                         # bone spikes
        x = 6 + k * 2
        for y in range(h): put(v, x, 2 + drop - y, BONE[0] if y else BONE[1])
    put(v, 10, 3 + drop, NEC[1])                                    # green gem
    return outline(img)


def eyes(kind, i):
    """two green points glowing under the hood."""
    drop, _, _ = pose(kind, i)
    img = new(FW, FH); v = Off(img, OX, OY)
    put(v, 12, 8 + drop, NEC[1]); put(v, 14, 8 + drop, NEC[1])
    return img


def hero_variant(S, A, key, mapping, under=None, over=(), ghost=False):
    for kind in ("idle", "walk", "attack"):
        if ghost and kind == "attack": continue
        names = []
        for i in range(len(MAGE[kind])):
            im = remap(frame(MAGE, kind, i), mapping)
            if under: im = Image.alpha_composite(under(kind, i), im)
            for o in over: im = Image.alpha_composite(im, o(kind, i))
            if ghost:
                px = im.load()
                for y in range(FH):
                    for x in range(FW):
                        r, g, b, a = px[x, y]
                        if a: l = (r + g + b) // 3; px[x, y] = (min(255, l // 2 + 110), min(255, l // 2 + 150), 230, int(a * .55))
            nm = f"{key}_{kind}_{i}"; S[nm] = im; names.append(nm)
        A[f"{key}_{kind}"] = dict(frames=names, ms=MS[kind], loop=kind != "attack")
    if not ghost:
        S[f"{key}_hurt_0"] = hurt(S[f"{key}_idle_0"]); A[f"{key}_hurt"] = dict(frames=[f"{key}_hurt_0"], ms=[100], loop=False)


# ---------------------------------------------------------------- Living Sun effects
def sun_disc(img, cx, cy, r, rays, spin, flare=0):
    """a clean glowing disc: soft corona that breathes, the disc lit from the top left, a few hot spots.
    (rays is kept for old callers and ignored: no spikes.)"""
    glow = 2.5 + flare * .6 + math.sin(math.radians(spin) * 4) * .6
    for y in range(int(cy - r - glow - 2), int(cy + r + glow + 3)):
        for x in range(int(cx - r - glow - 2), int(cx + r + glow + 3)):
            d = math.hypot(x + .5 - cx, y + .5 - cy)
            if r <= d <= r + glow:
                t = (d - r) / glow
                put(img, x, y, SUN[2] if t < .45 else SUN[3], int(170 * (1 - t)) + 30)
    blob(img, cx, cy, r, r, SUN[:5], light=(-.4, -.6))
    k = int(spin) % 3
    for hx, hy in ((-2, -2), (1, -3), (-3, 1))[k:] + ((-2, -2), (1, -3), (-3, 1))[:k]:
        put(img, cx + hx * r / 6.5, cy + hy * r / 6.5, SUN[0], 200)


def living_sun(kind, f):
    img = new(32, 32)
    if kind == "idle":
        sun_disc(img, 16, 16, 6.5, 12, f * 7.5)
    else:
        sun_disc(img, 16, 16, 7 + f, 12, f * 15, flare=[2, 5, 3][f])
        if f == 1: blob(img, 16, 16, 3, 3, ["w"])
    return img


def supernova(f):
    S = 160; img = new(S, S); c = S / 2
    if f <= 2:
        R = [10, 30, 50][f]
        for y in range(S):
            for x in range(S):
                d = math.hypot(x + .5 - c, y + .5 - c) / R
                if d <= 1: put(img, x, y, "w" if d < .5 else SUN[1] if d < .8 else SUN[3], 255 if f < 2 else 220)
    else:
        R = [0, 0, 0, 58, 66, 72, 76, 78][f]; th = [0, 0, 0, 14, 10, 7, 4, 2][f]
        a = [0, 0, 0, 230, 200, 160, 110, 60][f]
        for y in range(S):
            for x in range(S):
                d = math.hypot(x + .5 - c, y + .5 - c)
                if R - th <= d <= R:
                    t = (R - d) / th; put(img, x, y, "w" if t < .3 else SUN[2] if t < .7 else SUN[4], a)
                elif d < R - th and f == 3 and (x + y) % 3 == 0:
                    put(img, x, y, SUN[1], 90)
        rnd = random.Random(f)
        for _ in range(30):                                          # sparks thrown out with the ring
            ang = rnd.uniform(0, math.tau); r = R + rnd.uniform(-4, 4)
            put(img, c + math.cos(ang) * r, c + math.sin(ang) * r, rnd.choice(["w", SUN[1], SUN[3]]))
    return img


def solar_flare(f):
    img = new(24, 12)
    for y in range(12):
        for x in range(24):
            d = ((x + .5 - 12) / 11) ** 2 + ((y + .5 - 7) / 4.5) ** 2
            if d <= 1: put(img, x, y, SUN[4] if d > .6 else SUN[2] if d > .25 else "w", 220)
    for k in range(2):                                              # looping plasma arcs
        for a in range(0, 181, 15):
            r = math.radians(a); x = 12 + (k * 2 - 1) * 4 + math.cos(r) * 4; y = 6 - math.sin(r) * (3 + (f + k) % 3)
            put(img, x, y, SUN[1] if a % 30 else SUN[3])
    return img


def comet(f):
    img = new(32, 16); rnd = random.Random(f)
    for k in range(22):                                             # long tail to the left
        x = 24 - k; spread = k * .25
        for d in range(int(-spread), int(spread) + 1):
            if rnd.random() < .7 - k * .02: put(img, x, 8 + d + math.sin((k + f * 3) * .7) * .8, FIREC[min(5, k // 4 + abs(d) // 2)])
    blob(img, 26, 8, 3.6, 3.2, ["w", SUN[1], SUN[3]])
    for x, y in ((28, 6), (29, 7)): put(img, x, y, "w")              # phoenix beak glint
    return img


# ---------------------------------------------------------------- Lich King props and colossus
def phylactery(state, f):
    img = new(24, 32)
    for y in range(22, 31):                                         # dark pedestal
        w = 6 if y < 28 else 8
        for x in range(12 - w, 12 + w): put(img, x, y, "#3e3050" if x < 12 else "#2a2038")
    for x in range(4, 20): put(img, x, 22, "#5a4a6a")
    bob = {"idle": [0, -1, -1, 0], "drain": [0, 0, 0, 0], "revive": [0, -2, -4, -5, -3, 0]}[state][f]
    cy = 12 + bob
    blob(img, 12, cy, 5, 6.5, ["#c8ffd8", NEC[1], NEC[2], NEC[3]])  # soul gem
    for x in range(9, 16): put(img, x, cy - 6, BONE[2]); put(img, x, cy + 6, BONE[2])   # bone caps
    put(img, 11, cy - 2, "w")
    img = outline(img)
    if state == "drain":                                            # streaks of green pulled in from the sides
        for k in range(4):
            a = k / 4 * math.tau + .4; r = 11 - f * 2.5
            for d in range(3): put(img, 12 + math.cos(a) * (r + d), cy + math.sin(a) * (r + d) * .8, NEC[1], 230 - d * 60)
    if state == "revive" and f >= 2:
        R = (f - 1) * 4
        for k in range(16): a = k / 16 * math.tau; put(img, 12 + math.cos(a) * R, cy + math.sin(a) * R, "w" if f < 4 else NEC[1])
    if state == "idle":
        put(img, 12 + (f - 1.5) * 2, cy - 9, NEC[1], 180)
    return img


DARK = "#1b1626"


def bone(img, a, b, r=1.6):
    """a long bone: shaft with a lit top edge and knobs at both ends."""
    limb(img, a, b, r, [BONE[0], BONE[1], BONE[2]])
    for p in (a, b):
        blob(img, p[0], p[1], r + 1.1, r + 1.1, [BONE[0], BONE[1], BONE[2]])


def colossus_frame(kind, f):
    """Bone colossus (80x80, feet (40, 74)): a real skeleton. Two-part legs with knees, pelvis,
    segmented spine, ribcage with the green soul fire, two-part arms, a bone club, spiked skull."""
    W, H, fx, fy = 80, 80, 40, 74
    img = new(W, H)
    if kind == "idle":
        bob, step = [0, 1][f], [(0, 0), (0, 0)][f]
    elif kind == "walk":
        bob, step = [0, -1, 0, -1][f], [(-5, 5), (0, 0), (5, -5), (0, 0)][f]
    else:
        bob, step = [0, -1, 1][f], [(-2, 3), (-4, 5), (-3, 4)][f]
    hip = (fx - 4, fy - 27 + bob)
    lean = [0, -2, 3][f] if kind == "attack" else 0
    # Legs: back leg darker, front leg lit. Thigh to knee, shin to foot, flat foot bones.
    for side, off in ((-1, step[0]), (1, step[1])):
        hx = hip[0] + side * 5
        foot = (fx + side * 6 + off, fy - 2)
        knee = ((hx + foot[0]) / 2 + 3, (hip[1] + foot[1]) / 2 - 1)
        layer = new(W, H)
        bone(layer, (hx, hip[1] + 2), knee, 1.8)
        bone(layer, knee, foot, 1.6)
        for k in range(-3, 6): put(layer, foot[0] + k, fy, BONE[2]); put(layer, foot[0] + k, fy - 1, BONE[1] if k % 3 else BONE[3])
        if side < 0:
            layer = Image.eval(layer, lambda v: v)  # back leg: drawn first, shaded below
            px = layer.load()
            for y in range(H):
                for x in range(W):
                    r, g, b, a = px[x, y]
                    if a: px[x, y] = (int(r * .78), int(g * .78), int(b * .8), a)
        img.alpha_composite(layer)
    x, y = hip[0] + lean, hip[1]
    # Pelvis: a wide bony bowl with two holes.
    for yy in range(y - 3, y + 4):
        w = 9 - abs(yy - y) * 1.2
        for xx in range(int(x - w), int(x + w + 1)):
            put(img, xx, yy, BONE[1] if yy < y else BONE[2])
    put(img, x - 4, y, DARK); put(img, x + 4, y, DARK)
    # Spine: stacked vertebrae.
    for k in range(8):
        vy = y - 4 - k * 3
        put(img, x - 1, vy, BONE[2]); put(img, x, vy, BONE[1]); put(img, x + 1, vy, BONE[2])
        put(img, x, vy - 1, BONE[3]); put(img, x - 2, vy, BONE[3]); put(img, x + 2, vy, BONE[3])
    # Ribcage: ribs curving forward around the soul fire.
    blob(img, x + 2, y - 17, 5, 5.5, ["#d8ffe0", NEC[0], NEC[1], NEC[2]])
    for k in range(4):
        ry = y - 11 - k * 3
        w = 10 - abs(k - 1.8) * 1.4
        for xx in range(int(x - w + 1), int(x + w + 3)):
            t = (xx - x - 1) / w
            yy = ry + round(t * t * 3)
            put(img, xx, yy, BONE[0] if xx < x + 2 else BONE[1])
            if abs(t) > .55: put(img, xx, yy + 1, BONE[2])
    # Shoulder girdle.
    sy = y - 27
    for xx in range(x - 11, x + 13): put(img, xx, sy, BONE[1]); put(img, xx, sy + 1, BONE[2])
    # Skull: big, with a jaw, glowing eye sockets and a crown of short bone spikes.
    hx, hy = x + 4, sy - 7 + (1 if kind == "attack" and f == 2 else 0)
    blob(img, hx, hy, 6.5, 6, [BONE[0], BONE[1], BONE[2]])
    for xx in range(hx - 3, hx + 6): put(img, xx, hy + 5, BONE[2]); put(img, xx, hy + 6, BONE[1] if xx % 2 else DARK)   # jaw and teeth
    for ex in (hx, hx + 4):
        put(img, ex, hy, DARK); put(img, ex, hy + 1, DARK); put(img, ex + 1, hy, NEC[0]); put(img, ex + 1, hy + 1, NEC[1])
    put(img, hx + 2, hy + 3, DARK)                                     # nose hole
    for k, sx in enumerate((-4, -1, 2, 5)):                             # bone crown spikes
        tall = 4 if k in (1, 2) else 3
        for d in range(tall): put(img, hx + sx, hy - 6 - d, BONE[1] if d < tall - 1 else BONE[0])
    # Arms: back arm hangs, front arm swings the club.
    back_sh, front_sh = (x - 10, sy + 1), (x + 11, sy + 1)
    sway = [0, 1, 0, -1][f] if kind == "walk" else 0
    b_elbow, b_hand = (back_sh[0] - 2 + sway, back_sh[1] + 10), (back_sh[0] + sway, back_sh[1] + 19)
    arm = new(W, H)
    bone(arm, back_sh, b_elbow, 1.4); limb(arm, b_elbow, b_hand, 1.3, [BONE[0], BONE[1], BONE[2]])
    from mage_tree import fingers
    fingers(arm, b_elbow, b_hand, BONE[1])
    px = arm.load()
    for yy in range(H):
        for xx in range(W):
            r, g, b, a = px[xx, yy]
            if a: px[xx, yy] = (int(r * .78), int(g * .78), int(b * .8), a)
    img.alpha_composite(arm)
    if kind == "attack":
        elbow, hand = [((front_sh[0] - 3, front_sh[1] - 4), (front_sh[0] - 8, front_sh[1] - 6)),
                       ((front_sh[0] + 7, front_sh[1] - 2), (front_sh[0] + 13, front_sh[1] - 5)),
                       ((front_sh[0] + 6, front_sh[1] + 6), (front_sh[0] + 11, front_sh[1] + 14))][f]
    else:
        elbow, hand = (front_sh[0] + 3 - sway, front_sh[1] + 10), (front_sh[0] + 7 - sway, front_sh[1] + 18)
    bone(img, front_sh, elbow, 1.6); bone(img, elbow, hand, 1.5)
    # The club: a huge femur held at one end.
    dx, dy = hand[0] - elbow[0], hand[1] - elbow[1]
    n = math.hypot(dx, dy) or 1
    tip = (hand[0] + dx / n * 12, hand[1] + dy / n * 12)
    limb(img, hand, tip, 2.2, [BONE[0], BONE[1], BONE[2], BONE[3]])
    blob(img, tip[0], tip[1], 4.2, 4.2, [BONE[0], BONE[1], BONE[2]])
    blob(img, hand[0], hand[1], 2.2, 2.2, [BONE[1], BONE[2]])
    if kind == "attack" and f == 2:                                      # slam dust
        for k in range(5): put(img, tip[0] - 7 + k * 3, fy - (k % 2), "#d8cfb4", 200)
    return outline(img)


def build_colossus(S, A):
    frames = {k: [colossus_frame(k, f) for f in range(n)] for k, n in (("idle", 2), ("walk", 4), ("attack", 3))}
    from mage_tree import death_of
    for name, imgs, ms, loop in (("idle", frames["idle"], [500, 500], True), ("walk", frames["walk"], [240] * 4, True),
                                 ("attack", frames["attack"], [200, 90, 220], False),
                                 ("death", [death_of(frames["walk"][1], 80, 80, (40, 74), f, NEC[1]) for f in range(4)], [120, 140, 160, 200], False),
                                 ("hurt", [hurt(frames["walk"][0])], [100], False)):
        names = []
        for i, im in enumerate(imgs): n = f"summon_bone_colossus_{name}_{i}"; S[n] = im; names.append(n)
        A[f"summon_bone_colossus_{name}"] = dict(frames=names, ms=ms, loop=loop)


def build_final_classes():
    S, A = {}, {}
    hero_variant(S, A, "mage_sun", SUN_MAP, under=halo)
    hero_variant(S, A, "mage_lich", LICH_MAP, over=(crown, eyes))
    hero_variant(S, A, "mage_lich_ghost", LICH_MAP, over=(crown, eyes), ghost=True)
    for kind, n, ms, loop in (("idle", 4, [120] * 4, True), ("fire", 3, [60, 80, 120], False)):
        names = []
        for f in range(n): nm = f"fx_living_sun_{kind}_{f}"; S[nm] = living_sun(kind, f); names.append(nm)
        A[f"fx_living_sun_{kind}"] = dict(frames=names, ms=ms, loop=loop)
    for key, fn, n, ms, loop in (("fx_supernova", supernova, 8, [40, 50, 60, 70, 80, 90, 110, 140], False),
                                  ("fx_solar_flare", solar_flare, 4, [120] * 4, True),
                                  ("fx_comet", comet, 4, [70] * 4, True)):
        names = []
        for f in range(n): nm = f"{key}_{f}"; S[nm] = fn(f); names.append(nm)
        A[key] = dict(frames=names, ms=ms, loop=loop)
    S["hud_bar_fill_heat"] = bar_fill(76, ["y2", "o1", "r2"])
    for state, n, ms, loop in (("idle", 4, [200] * 4, True), ("drain", 4, [90] * 4, True), ("revive", 6, [60, 60, 70, 80, 100, 160], False)):
        names = []
        for f in range(n): nm = f"prop_phylactery_{state}_{f}"; S[nm] = phylactery(state, f); names.append(nm)
        A[f"prop_phylactery_{state}"] = dict(frames=names, ms=ms, loop=loop)
    build_colossus(S, A)
    return S, A


if __name__ == "__main__":
    S, A = build_final_classes()
    bg = Image.new("RGBA", (500, 270), (40, 46, 52, 255))
    for c, (k, i) in enumerate((("idle", 0), ("walk", 1), ("attack", 1), ("hurt", 0))):
        bg.alpha_composite(S[f"mage_sun_{k}_{i}"], (c * 48, 0)); bg.alpha_composite(S[f"mage_lich_{k}_{i}"], (200 + c * 48, 0))
    for c, (k, i) in enumerate((("idle", 0), ("walk", 2))): bg.alpha_composite(S[f"mage_lich_ghost_{k}_{i}"], (400 + c * 48, 0))
    for f in range(4): bg.alpha_composite(S[f"fx_living_sun_idle_{f}"], (f * 34, 48))
    for f in range(3): bg.alpha_composite(S[f"fx_living_sun_fire_{f}"], (140 + f * 34, 48))
    for f in range(4): bg.alpha_composite(S[f"fx_solar_flare_{f}"], (250 + f * 26, 56)); bg.alpha_composite(S[f"fx_comet_{f}"], (360 + (f % 2) * 34, 50 + (f // 2) * 16))
    bg.alpha_composite(S["hud_bar_fill_heat"], (250, 74))
    for i, f in enumerate((1, 3, 5)): bg.alpha_composite(S[f"fx_supernova_{f}"].resize((80, 80), 0), (i * 82, 86))
    for i, (st, f) in enumerate((("idle", 0), ("drain", 1), ("revive", 3))): bg.alpha_composite(S[f"prop_phylactery_{st}_{f}"], (250 + i * 28, 90))
    for i, k in enumerate(("idle_0", "walk_1", "attack_1", "death_1")): bg.alpha_composite(S[f"summon_bone_colossus_{k}"], (250 + (i % 3) * 82 if i < 3 else 250, 130 if i < 3 else 190) if i < 3 else (420, 130))
    bg.resize((bg.width * 2, bg.height * 2), Image.NEAREST).save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/final.png")
