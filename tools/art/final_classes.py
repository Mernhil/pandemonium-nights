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
    for k in range(rays):
        a = math.radians(k * 360 / rays + spin); L = r + 3 + (2 if k % 2 else 0) + flare
        for d in range(int(r), int(L)): put(img, cx + math.cos(a) * d, cy + math.sin(a) * d, SUN[2] if d < L - 1 else SUN[3])
    blob(img, cx, cy, r, r, SUN[:5], light=(-.4, -.6))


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


def colossus_torso(img, hip, bob, f, kind):
    x, y = hip
    for yy in range(y - 27, y + 1):                                 # thick spine
        put(img, x + 1, yy, BONE[2]); put(img, x + 2, yy, BONE[3])
    for k in range(6):                                              # solid curved ribs with gaps between
        yy = y - 9 - k * 3; w = 12 - abs(k - 2.5) * 1.3
        for xx in range(int(x - w + 2), int(x + w + 2)):
            t = abs(xx - x - 2) / w
            put(img, xx, yy + round(t * t * 2), BONE[1] if xx < x + 3 else BONE[2])
            put(img, xx, yy + 1 + round(t * t * 2), BONE[3])
    blob(img, x + 2, y - 16, 4, 6, [NEC[0], NEC[1], NEC[2]])        # green soul fire inside the ribs
    for xx in range(x - 7, x + 11): put(img, xx, y - 1, BONE[1]); put(img, xx, y, BONE[2])   # pelvis
    for sx in (x - 11, x + 14):                                     # skull pauldrons on the shoulders
        blob(img, sx, y - 27, 4.5, 4, BONE[:3])
        put(img, sx - 1, y - 27, "#1b1626"); put(img, sx + 1, y - 27, "#1b1626")
    for xx in range(x - 9, x + 13): put(img, xx, y - 26, BONE[1]); put(img, xx, y - 25, BONE[2])
    hx, hy = x + 5, y - 34                                          # horned skull
    blob(img, hx, hy, 6, 5.5, BONE[:3])
    for sgn in (-1, 1):
        for k in range(6): put(img, hx + sgn * (5 + k), hy - 2 - k * 1.2, BONE[1]); put(img, hx + sgn * (5 + k), hy - 1 - k * 1.2, BONE[2])
    for ex in (hx + 1, hx + 4): put(img, ex, hy, NEC[1]); put(img, ex, hy + 1, NEC[0])
    for xx in range(hx - 1, hx + 6): put(img, xx, hy + 4, BONE[3] if xx % 2 else BONE[1])


COLOSSUS = dict(leg=26, leg_r=3.4, stance=6, leg_c=(BONE[1], BONE[2]), leg_w=6, foot=BONE[3], torso=colossus_torso, shoulder=(10, -25), arm=2.6,
                arm_c=[BONE[0], BONE[1], BONE[2], BONE[3]], arm_r=3.2, hand=BONE[1])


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
    creature(S, A, "summon_bone_colossus", 80, 80, (40, 74), COLOSSUS, [240] * 4)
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
