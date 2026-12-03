"""Creature art pass, phase 3: every summon redrawn with the shared creature shading (common.py) on one
rigged biped (legs with knees, arms with elbows, pixel-map heads and hands). Anchors and animation names
did not change; walks have 6 frames, deaths 6, attacks keep 3 (wind-up, hit on frame 1, recovery: the code
uses frame 1 as the hit for the Guardian).

minion_skeleton        32x32, feet (16, 29)     idle 2, walk 6, attack 3, hurt, death 6 (falls into a bone pile)
minion_brute           48x44, feet (24, 39)     same (overhead smash)
summon_doctor_golem    64x64, feet (32, 58)     same (haymaker)
summon_bone_colossus   80x80, feet (40, 74)     same (two-hand slam)
summon_guardian        48x44, feet (24, 39)     same (sword cut), spectral knight; dies into light motes
summon_imp             24x24, feet (12, 22)     same (fork jab)
summon_footman         40x40, feet (20, 37)     same (burning tray slam)
minion_flask_carrier   24x24, shadow (12, 21)   fly 4 (loop), drop 2 (flask leaves on the last frame)
summon_banner / summon_sun_standard  20x44, ground (10, 42): idle 2
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import new, put, line, poly, halo, rgba, Ramp, finish, pmap, limb, ell, ground_shadow, OUTLINE
from creatures import grid, knee, lay, flash, fadeout, crumble, move

TAU = math.tau
NECRO = "#7dff9a"


# =================================================================== the rig
def biped(sp, P):
    """sp: creature spec, P: pose. Positions are in base units relative to the feet (y up is negative),
    multiplied by sp['s']; a 48x44 creature uses s = 1."""
    W, H = sp["size"]; fx, fy = sp["foot"]; s = sp["s"]
    back, body, front = new(W, H), new(W, H), new(W, H)
    bob, lean = P.get("bob", 0), P.get("lean", 0)
    U = lambda x, y: (fx + x * s, fy + y * s)                                   # lower body
    T = lambda x, y: (fx + (x + lean) * s, fy + (y + bob) * s)                  # upper body (leans, bobs)
    T.s = s                                                                      # torso drawers scale their sizes
    hip = T(*sp.get("hip", (0, -10)))
    if sp.get("legs", True):
        fb, ff = P.get("feet", (-2, 2)); lb, lf = P.get("lift", (0, 0)); th, sh, lw = sp["leg"]
        for img, fxo, lift, ramp, side in ((back, fb, lb, sp["leg_b"], -1), (body, ff, lf, sp["leg_f"], 1)):
            hp = (hip[0] + side * s * sp.get("hip_w", 1.5), hip[1])
            ank = U(fxo, -lift - sp.get("ankle", 1.5))
            k = knee(hp, ank, th * s, sh * s)
            limb(img, [hp, k, ank], [lw[0] * s, lw[1] * s, lw[2] * s], ramp.mid)
            if sp.get("foot_map"):
                m, cm = sp["foot_map"](ramp is sp["leg_b"]); pmap(img, m, cm, int(ank[0]) - 1, int(ank[1]) - 1)
    sp["torso"](body, T, P)
    for key, img, sh_at, sleeve, skin in (("barm", back, sp["sh_b"], sp["arm_b"], sp["skin_b"]),
                                         ("farm", front, sp["sh_f"], sp["arm_f"], sp["skin_f"])):
        el, hd = P.get(key, sp["rest"][key])
        a, b, c = T(*sh_at), T(*el), T(*hd)
        uw, fw = sp["arm"]
        limb(img, [a, b], [uw * s, (uw + fw) / 2 * s], sleeve.mid)
        limb(img, [b, c], [fw * s, fw * s * .9], (sp.get("fore_f", skin) if img is front else sp.get("fore_b", skin)).mid)
        hm, hcm = sp["hand"](img is back, P.get(key + "_hand", "open"))
        pmap(img, hm, hcm, int(c[0]) - len(hm[0]) // 2, int(c[1]) - len(hm) // 2, flip=P.get(key + "_flip", False))
        if img is front and sp.get("weapon"): sp["weapon"](front, c, P)
        if img is back and sp.get("weapon_b"): sp["weapon_b"](back, c, P)
    hx, hy = T(*sp["head_at"]); hd = P.get("head", (0, 0))
    hm, hcm, neck = sp["head"](P)
    pmap(body, hm, hcm, int(hx + hd[0] * s) - neck[0], int(hy + hd[1] * s) - neck[1])
    for extra in P.get("extra", ()): extra(front, T)
    return [back, body, front]


def pose(sp, P, shadow=True):
    img = new(*sp["size"])
    if shadow and sp.get("shadow"): ground_shadow(img, *sp["shadow"])
    f = finish(biped(sp, P), sp["ramps"], sp.get("rim"))
    if sp.get("alpha"): f = fadeout(f, 1 - sp["alpha"] / 255)
    if sp.get("glow"): f = halo(f, sp["glow"], 90)
    img.alpha_composite(f)
    return img


def walk_pose(sp, i):
    t = i / 6 * TAU; sn, c = math.sin(t), math.cos(t); st = sp.get("stride", 4); sw = sn * sp.get("swing", 2.5)
    rb, rf = sp["rest"]["barm"], sp["rest"]["farm"]
    return dict(bob=round(abs(sn) * sp.get("bounce", 1)) / sp["s"] if sp["s"] < 1 else round(abs(sn) * sp.get("bounce", 1)),
                feet=(-st * sn, st * sn), lift=(max(0, -c) * 2, max(0, c) * 2),
                barm=((rb[0][0] + sw * .4, rb[0][1]), (rb[1][0] + sw, rb[1][1])),
                farm=((rf[0][0] - sw * .4, rf[0][1]), (rf[1][0] - sw, rf[1][1])))


def idle_pose(sp, i):
    return dict(bob=i * (1 / sp["s"] if sp["s"] < 1 else 1))


def death_frames(sp, ground_col, final=None):
    """0 recoil, 1 knees buckle, 2 topple, 3 down, 4 settle (+ the creature's own joke), 5 crumble."""
    W, H = sp["size"]; fx, fy = sp["foot"]
    out = [pose(sp, dict(sp.get("recoil", {}), eyes="shut", lean=-2, head=(-1, -1)))]
    base = pose(sp, dict(sp.get("slump", {}), eyes="shut", bob=3, lean=1, head=(1, 2)), shadow=False)
    out.append(_on_shadow(sp, base))
    out.append(_on_shadow(sp, lay(base, 40, fy, fx + 2)))
    flat = lay(base, 90, fy, fx + 2)
    out.append(_on_shadow(sp, flat))
    f4 = _on_shadow(sp, flat)
    if final: final(f4, 4)
    out.append(f4)
    f5 = _on_shadow(sp, crumble(flat, .55, 5, ground_col), a=50)
    if final: final(f5, 5)
    out.append(f5)
    return out


def _on_shadow(sp, img, a=90):
    out = new(*sp["size"])
    if sp.get("shadow"): ground_shadow(out, *sp["shadow"][:4], a=a)
    out.alpha_composite(img); return out


def add(S, A, key, frames, ms, loop):
    names = [f"{key}_{k}" for k in range(len(frames))]
    for n, im in zip(names, frames): S[n] = im
    A[key] = dict(frames=names, ms=ms, loop=loop)


def build_biped(S, A, key, sp, ms_walk, ms_atk, deaths=None, death_ms=(90, 110, 100, 130, 200, 220)):
    walk = [pose(sp, walk_pose(sp, i)) for i in range(6)]
    add(S, A, f"{key}_idle", [pose(sp, idle_pose(sp, i)) for i in range(2)], [500, 500], True)
    add(S, A, f"{key}_walk", walk, ms_walk, True)
    add(S, A, f"{key}_attack", [pose(sp, P) for P in sp["attack"]], ms_atk, False)
    add(S, A, f"{key}_hurt", [flash(walk[0])], [100], False)
    add(S, A, f"{key}_death", deaths or death_frames(sp, sp.get("dust", "#8a7e64"), sp.get("final")), list(death_ms), False)


# =================================================================== SKELETON (32x32, feet (16, 29))
BONE = Ramp("#fffbe8", "#d8cfb4", "#8a7e64")
BONE_B = Ramp("#c8bea2", "#a89c80", "#6a5e48")
RUST = Ramp("#e0a070", "#a86a3a", "#6a3a1a")
SKULL = grid([
    "..WWWW.",
    ".WWWWWW",
    "WWWWWWW",
    "WWWWkgW",
    "WWWWWWk",
    ".WWtttt",
    "..Wtt..",
])
BONY_HAND = grid(["bb.", "bbb", ".b."])


def skull_cmap(P, ramp=BONE):
    shut = P.get("eyes") == "shut"
    return dict(W=ramp.mid, k="#2a2030", g="#2a2030" if shut else NECRO, t="#f4efe0")


def skeleton_torso(img, T, P):
    for y in range(-19, -10): put(img, *T(0, y), BONE.mid)                     # spine
    for k, y in enumerate((-18, -16, -14)):                                      # ribs
        w = 3 - k // 2
        line(img, *T(-w, y), *T(w, y + 1), BONE.mid)
    limb(img, [T(-2, -10), T(2, -10)], [2 * T.s, 2 * T.s], BONE.mid)                         # pelvis
    for x in (-1, 1): put(img, *T(x, -12), "#5a4e3a")                            # loincloth rag
    line(img, *T(-1, -9), *T(1, -7), "#5a4e3a")


def sword(img, hand, P, length=8, col=RUST):
    a = math.radians(P.get("blade", -60)); x0, y0 = hand
    x1, y1 = x0 + math.cos(a) * length, y0 + math.sin(a) * length
    limb(img, [(x0, y0), (x1, y1)], [1.6, 1.1], col.mid)
    line(img, x0 - math.sin(a) * 1.5, y0 + math.cos(a) * 1.5, x0 + math.sin(a) * 1.5, y0 - math.cos(a) * 1.5, "#5a4632")


SKEL = dict(
    size=(32, 32), foot=(16, 29), s=.7, shadow=(16, 29, 6, 2), ramps=[BONE, BONE_B, RUST], rim=None,
    leg=(6.5, 6.5, (2.2, 2, 1.8)), leg_f=BONE, leg_b=BONE_B, arm=(2.2, 2), arm_f=BONE, arm_b=BONE_B, skin_f=BONE, skin_b=BONE_B,
    foot_map=lambda b: (grid(["bbb"]), dict(b=(BONE_B if b else BONE).mid)),
    sh_b=(-2, -18), sh_f=(2, -18), head_at=(2, -21), torso=skeleton_torso,
    head=lambda P: (SKULL, skull_cmap(P), (3, 6)),
    hand=lambda b, k: (BONY_HAND, dict(b=(BONE_B if b else BONE).mid)),
    rest=dict(barm=((-4, -13), (-2, -8)), farm=((4, -13), (7, -11))),
    weapon=lambda img, h, P: sword(img, h, P), stride=4,
    attack=[dict(farm=((0, -22), (-4, -26)), blade=-120, lean=-1),
            dict(farm=((6, -17), (11, -13)), blade=10, lean=2),
            dict(farm=((5, -12), (8, -8)), blade=60, lean=1)],
)


def skeleton_deaths():
    sp = SKEL; out = [pose(sp, dict(eyes="shut", lean=-2, head=(-1, -2), farm=((2, -22), (0, -27)), blade=-100))]
    for i in range(1, 6):                                       # collapses into a heap of bones, the skull rolls off
        img = new(32, 32); ground_shadow(img, 16, 29, 7, 2, 80)
        b = new(32, 32); h = new(32, 32)
        drop = min(1, i / 2)
        for k, (x0, y0, x1, y1) in enumerate(((10, 28, 15, 27), (17, 28, 22, 28), (12, 26, 19, 27), (14, 25, 18, 26), (20, 27, 23, 25), (9, 27, 11, 25))):
            if i == 1 and k > 2: continue
            ty = int((1 - drop) * -8)
            limb(b, [(x0, y0 + ty), (x1, y1 + ty)], [1.8, 1.8], BONE.mid)
        if i == 1: limb(b, [(15, 24), (15, 16)], [1.5, 1.5], BONE.mid)               # spine still standing
        sx, sy = [(14, 10), (17, 19), (21, 21), (23, 21), (23, 21)][i - 1]
        pmap(h, SKULL, skull_cmap(dict(eyes="open" if i == 5 else "shut")), sx, sy)
        f = finish([b, h], [BONE, BONE_B])
        if i == 5: f = fadeout(f, .3); put(f, sx + 5, sy + 3, NECRO)        # one eye still glowing: a wink
        line(f, 6, 28, 8, 28, "#a86a3a"); img.alpha_composite(f)            # the rusty sword on the ground
        out.append(img)
    return out


# =================================================================== BRUTE (48x44, feet (24, 39))
BR_SKIN = Ramp("#b4cca2", "#7e9a72", "#4e644a")
BR_SKIN_B = Ramp("#7e9470", "#5e7456", "#3a4a36")
BR_APRON = Ramp("#e8dcc8", "#b4a68e", "#6e624e")
BR_PANT = Ramp("#8a7458", "#5e4c38", "#3a2e20")
BR_PANT_B = Ramp("#4a3e32", "#322a22", "#1c1712")
BRUTE_HEAD = grid([
    "..SSSSS..",
    ".SSxSxSS.",
    "SSSSSSSSS",
    "SSSSSbbbS",
    "SSSSSgSkS",
    "SSSSSSSSn",
    "SSSSMMMMM",
    ".SSSMTMTM",
    "..SSSSSS.",
])
BIG_FIST = grid([
    ".SSSS.",
    "SSSSFa",
    "SSdddd",
    "SSSSFa",
    "STTTd.",
    ".SSS..",
])


def brute_head(P):
    shut = P.get("eyes") == "shut"
    return BRUTE_HEAD, dict(S=BR_SKIN.mid, x="#2a1a20", b="#3a4a36", g="#3a4a36" if shut else NECRO,
                            k="#3a4a36" if shut else "#fee761", n="#3a4a36", M="#2a0e14", T="#f0ead8"), (4, 8)


def fist_cmap(skin, back):
    r = skin
    return dict(S=r.mid, F=r.mid, d=r.lo, a=r.hi, T=r.mid)


def brute_torso(img, T, P):
    ell(img, *T(0, -17), 7 * T.s, 6 * T.s, BR_SKIN.mid)
    poly(img, [T(-7, -16), T(7, -16), T(6, -9), T(-6, -9)], BR_SKIN.mid)
    poly(img, [T(-3, -17), T(6, -17), T(7, -6), T(-4, -6)], BR_APRON.mid)              # butcher's apron
    for x, y in ((1, -14), (3, -11), (-1, -9)): put(img, *T(x, y), "#a22633")         # stains
    for k in range(-4, 5, 2): put(img, *T(-6, -16 + k), "#2a1a20"); put(img, *T(-5, -15 + k), "#2a1a20")   # stitches
    line(img, *T(-6, -20), *T(-3, -21), "#2a1a20")


BRUTE = dict(
    size=(48, 44), foot=(24, 39), s=1, shadow=(24, 39, 11, 3), ramps=[BR_SKIN, BR_SKIN_B, BR_APRON, BR_PANT, BR_PANT_B],
    leg=(5.5, 5.5, (5, 4.5, 4)), leg_f=BR_PANT, leg_b=BR_PANT_B, arm=(4.5, 4), arm_f=BR_SKIN, arm_b=BR_SKIN_B,
    skin_f=BR_SKIN, skin_b=BR_SKIN_B, hip_w=2.5,
    foot_map=lambda b: (grid(["SSSS.", "SSSSS"]), dict(S=(BR_SKIN_B if b else BR_SKIN).mid)),
    sh_b=(-5, -20), sh_f=(4, -20), head_at=(6, -21), torso=brute_torso, hip=(0, -11), head=brute_head,
    hand=lambda b, k: (BIG_FIST, fist_cmap(BR_SKIN_B if b else BR_SKIN, b)),
    rest=dict(barm=((-8, -14), (-7, -7)), farm=((8, -14), (9, -7))), stride=4, swing=2,
    attack=[dict(farm=((5, -27), (0, -32)), barm=((-2, -27), (-5, -31)), lean=-2, head=(-1, -1)),
            dict(farm=((10, -18), (14, -8)), barm=((5, -18), (10, -7)), lean=3, bob=2),
            dict(farm=((9, -14), (12, -6)), barm=((2, -14), (6, -5)), lean=2, bob=1)],
)


def brute_final(img, i):
    if i == 4:                                                   # a fly circles the body
        put(img, 30, 30, "#1b1626"); put(img, 31, 29, "#e8edf4")


# =================================================================== DOCTOR GOLEM (64x64, feet (32, 58))
GO_SKIN = Ramp("#d8b4a0", "#a8806e", "#6a4a40")
GO_SKIN2 = Ramp("#b4c8a8", "#86a07e", "#56684e")
GO_SKIN_B = Ramp("#987060", "#7a5a4c", "#4a3430")
GO_COAT = Ramp("#ffffff", "#d8dce4", "#8a90a0")
GO_COAT_B = Ramp("#c0c4cc", "#9aa0ac", "#5e6470")
GO_PANT = Ramp("#5a6478", "#3a4254", "#222838")
GO_PANT_B = Ramp("#3e4658", "#2a3040", "#181c28")
GO_METAL = Ramp("#e8edf4", "#a8b0c0", "#5a6070")
GOLEM_HEAD = grid([
    "....MMMMM...",
    "...MmmmmMM..",
    "...MmmwmM...",
    "..SSMMMMSS..",
    ".SSSSSSSSSS.",
    "BSSSSSxSSSS.",
    "BSSSSSxGGGGG",
    "SSSSSSxGgSkG",
    "SSSSSSxSSSSS",
    ".SSSSSxSSSSn",
    ".SSSSSMMMMMM",
    "..SSSSMTMTM.",
    "...SSSSSSS..",
], 12)
GOLEM_FIST = grid([
    "..SSSSS..",
    ".SSSSSSFa",
    "SSSSSSddd",
    "SSSSSSSFa",
    "SSSSSSddd",
    "STTTTTSFa",
    ".SSSSSdd.",
    "..SSSS...",
], 9)


def golem_head(P):
    shut = P.get("eyes") == "shut"
    return GOLEM_HEAD, dict(M=GO_METAL.mid, m="#c8d0e0", w="#ffffff", S=GO_SKIN.mid, B=GO_METAL.mid, x="#2a1a20",
                            G="#2a2430", g="#2a2430" if shut else "#c8f0ff", k="#2a2430" if shut else NECRO,
                            n="#4a3430", T="#f0ead8"), (6, 12)


def golem_torso(img, T, P):
    ell(img, *T(0, -16), 9 * T.s, 8 * T.s, GO_SKIN2.mid)
    poly(img, [T(-8, -18), T(8, -18), T(8.5, -7), T(-8.5, -7)], GO_COAT.mid)                  # doctor's coat
    poly(img, [T(-9, -9), T(9, -9), T(10, -4), T(-10, -4)], GO_COAT.mid)
    line(img, *T(1, -18), *T(0, -4), GO_COAT.lo)
    for y in (-15, -12, -9): put(img, *T(2, y), GO_METAL.mid)                                   # buttons
    for k in range(3): put(img, *T(-5 + k, -14), "#c22a3a"); put(img, *T(-4, -15 + k), "#c22a3a")   # red cross badge
    poly(img, [T(-2, -20), T(3, -20), T(2, -17), T(-1, -17)], GO_SKIN2.mid)                    # neck
    for x in (-3, 4): limb(img, [T(x, -19), T(x + (1 if x > 0 else -1) * 1.5, -19)], [2 * T.s, 2 * T.s], GO_METAL.mid)   # neck bolts
    for k in range(4): put(img, *T(-6 + k * 2, -19 + (k % 2)), "#2a1a20")                       # stitched collar


GOLEM = dict(
    size=(64, 64), foot=(32, 58), s=1.5, shadow=(32, 58, 15, 4),
    ramps=[GO_SKIN, GO_SKIN2, GO_SKIN_B, GO_COAT, GO_COAT_B, GO_PANT, GO_PANT_B, GO_METAL],
    leg=(5, 5, (4.5, 4, 3.5)), leg_f=GO_PANT, leg_b=GO_PANT_B, arm=(4, 3.5), arm_f=GO_COAT, arm_b=GO_COAT_B,
    skin_f=GO_SKIN2, skin_b=GO_SKIN_B, hip_w=2.5, ankle=1,
    foot_map=lambda b: (grid([".XXXXX..", "XXXXXXXX", "zzzzzzzz"]), dict(X=(GO_PANT_B if b else GO_PANT).lo, z="#0a090c")),
    sh_b=(-6, -18), sh_f=(5, -18), head_at=(1, -20), torso=golem_torso, head=golem_head,
    hand=lambda b, k: (GOLEM_FIST, fist_cmap(GO_SKIN_B if b else GO_SKIN2, b)),
    rest=dict(barm=((-9, -12), (-9, -5)), farm=((9, -12), (10, -5))), stride=3.5, swing=2,
    attack=[dict(farm=((2, -16), (-4, -18)), lean=-2, head=(-1, 0), barm=((-4, -12), (2, -10))),
            dict(farm=((12, -18), (19, -17)), lean=3, barm=((-10, -15), (-13, -10))),
            dict(farm=((10, -14), (14, -10)), lean=1, barm=((-9, -12), (-10, -6)))],
)


def golem_final(img, i):
    if i == 4:                                                    # the head mirror rolls away
        ell(img, 54, 56, 2.5, 2.5, "#a8b0c0"); put(img, 54, 55, "#ffffff")


# =================================================================== BONE COLOSSUS (80x80, feet (40, 74))
COL_HEAD = grid([
    "H...........H.",
    "HH....HH...HH.",
    ".HH..HHHH.HH..",
    "..HWWWWWWWWH..",
    ".WWWWWWWWWWWW.",
    "WWWWWWWWWWWWWW",
    "WWWWWWWkkWWkkW",
    "WWWWWWWkgWWkgW",
    "WWWWWWWWWWWWkW",
    ".WWWWWWWWWWkkW",
    "..WWWtttttttt.",
    "..WWWt.t.t.t..",
    "...WWtttttt...",
    "....WWWWWW....",
], 14)
COL_HAND = grid([
    ".bb.b.b",
    "bbbbbbb",
    "bbbbbb.",
    ".bbb.b.",
    "..b....",
])


def colossus_head(P):
    shut = P.get("eyes") == "shut"
    return COL_HEAD, dict(H="#4a3a5a", W=BONE.mid, k="#1b1626", g="#1b1626" if shut else NECRO, t="#f4efe0"), (7, 13)


def colossus_torso(img, T, P):
    for y in range(-22, -8): limb(img, [T(0, y), T(0, y + 1)], [2.4 * T.s, 2.4 * T.s], BONE.mid)            # spine
    for k in range(5):                                                                            # rib cage
        y = -21 + k * 2.4; w = 7 - abs(k - 1.5) * .9
        limb(img, [T(-w, y + 1.5), T(0, y), T(w, y + 1.5)], [1.3 * T.s, 1.3 * T.s, 1.3 * T.s], BONE.mid)
    ell(img, *T(0, -16), 3 * T.s, 3 * T.s, "#3cc46a"); put(img, *T(0, -17), "#c8ffd0")                       # soul fire inside the ribs
    limb(img, [T(-4, -8), T(0, -9.5), T(4, -8)], [2.5 * T.s, 2.5 * T.s, 2.5 * T.s], BONE.mid)                      # pelvis
    limb(img, [T(-9, -22), T(9, -22)], [2.2 * T.s, 2.2 * T.s], BONE.mid)                                      # collarbone


COLOSSUS = dict(
    size=(80, 80), foot=(40, 74), s=1.9, shadow=(40, 74, 18, 4), ramps=[BONE, BONE_B], glow=NECRO,
    leg=(5.5, 5.5, (2.4, 2.2, 2)), leg_f=BONE, leg_b=BONE_B, arm=(2.4, 2.1), arm_f=BONE, arm_b=BONE_B, skin_f=BONE, skin_b=BONE_B,
    hip=(0, -9), hip_w=2.5,
    foot_map=lambda b: (grid([".bbbb.", "bbbbbbb"]), dict(b=(BONE_B if b else BONE).mid)),
    sh_b=(-7, -22), sh_f=(7, -22), head_at=(2, -24), torso=colossus_torso, head=colossus_head,
    hand=lambda b, k: (COL_HAND, dict(b=(BONE_B if b else BONE).mid)),
    rest=dict(barm=((-10, -15), (-10, -8)), farm=((10, -15), (11, -8))), stride=3, swing=1.5,
    attack=[dict(farm=((9, -28), (4, -33)), barm=((-5, -28), (-1, -33)), lean=-2, head=(0, -1)),
            dict(farm=((12, -18), (15, -5)), barm=((4, -18), (8, -4)), lean=3, bob=2),
            dict(farm=((11, -14), (13, -6)), barm=((2, -14), (5, -5)), lean=2, bob=1)],
)


def colossus_final(img, i):
    if i >= 4:
        ell(img, 58, 70, 3, 2, NECRO); put(img, 58, 69, "#c8ffd0")      # the soul flame flickers on the ground


# =================================================================== SPECTRAL GUARDIAN (48x44, feet (24, 39))
GU_ARMOR = Ramp("#f0f8ff", "#a8c8e8", "#5878a8")
GU_ARMOR_B = Ramp("#a8c0dc", "#7894bc", "#40587e")
GU_CLOTH = Ramp("#c8e0ff", "#6a90d0", "#3a5490")
GU_GOLD = Ramp("#fff6c0", "#f0c848", "#a07a1a")
HELM = grid([
    "...ppp...",
    "..AAAAA..",
    ".AAAAAAA.",
    "AAAAAAAAA",
    "AAAAgggAA",
    "AAAAAAAAA",
    "AAAAAAAA.",
    ".AAAAAA..",
], 9)
GAUNTLET = grid(["AAA.", "AAAa", ".AA."])
SHIELD = grid([
    "AAAAAA",
    "AGGGGA",
    "AGAAGA",
    "AGGGGA",
    ".AGGA.",
    "..AA..",
])


def guardian_head(P):
    shut = P.get("eyes") == "shut"
    return HELM, dict(p=GU_CLOTH.mid, A=GU_ARMOR.mid, g="#5878a8" if shut else "#ffffff"), (4, 7)


def guardian_torso(img, T, P):
    ell(img, *T(0, -16), 6 * T.s, 6 * T.s, GU_ARMOR.mid)
    poly(img, [T(-5, -16), T(5, -16), T(6, -6), T(-6, -6)], GU_CLOTH.mid)                     # tabard
    for y in range(-14, -7): put(img, *T(0, y), GU_GOLD.mid)
    for x in range(-2, 3): put(img, *T(x, -12), GU_GOLD.mid)                                    # gold cross
    limb(img, [T(-5, -19), T(-6, -14)], [3.5 * T.s, 3 * T.s], GU_ARMOR.mid)                                 # pauldron


def guardian_shield(img, hand, P):
    pmap(img, SHIELD, dict(A=GU_ARMOR.mid, G=GU_GOLD.mid), int(hand[0]) - 3, int(hand[1]) - 3)


GUARDIAN = dict(
    size=(48, 44), foot=(24, 39), s=1, shadow=(24, 39, 9, 3), ramps=[GU_ARMOR, GU_ARMOR_B, GU_CLOTH, GU_GOLD],
    alpha=215, glow="#c8e0ff",
    leg=(5.5, 5.5, (3.5, 3, 2.8)), leg_f=GU_ARMOR, leg_b=GU_ARMOR_B, arm=(3, 2.6), arm_f=GU_ARMOR, arm_b=GU_ARMOR_B,
    skin_f=GU_ARMOR, skin_b=GU_ARMOR_B,
    foot_map=lambda b: (grid(["AAAA"]), dict(A=(GU_ARMOR_B if b else GU_ARMOR).mid)),
    sh_b=(-3, -19), sh_f=(3, -19), head_at=(1, -21), torso=guardian_torso, head=guardian_head,
    hand=lambda b, k: (GAUNTLET, dict(A=(GU_ARMOR_B if b else GU_ARMOR).mid, a=GU_ARMOR.hi)),
    weapon=lambda img, h, P: sword(img, h, P, 11, GU_ARMOR), weapon_b=guardian_shield,
    rest=dict(barm=((-2, -13), (3, -10)), farm=((5, -14), (7, -10))), stride=3.5, swing=1.5,
    attack=[dict(farm=((2, -24), (-2, -27)), blade=-130, lean=-1),
            dict(farm=((7, -18), (12, -15)), blade=5, lean=2),
            dict(farm=((6, -13), (9, -9)), blade=55, lean=1)],
)


def guardian_deaths():
    """the knight kneels, then rises as light and is gone: a salute on the way."""
    sp = GUARDIAN; out = [pose(sp, dict(eyes="shut", lean=-2, head=(-1, -1)))]
    kneel = pose(sp, dict(bob=4, feet=(-5, 4), lift=(0, 3), eyes="shut", farm=((5, -20), (4, -25)), blade=-90))
    out.append(kneel)
    for i, (up, k) in enumerate(((3, .2), (7, .45), (11, .7), (15, .9))):
        img = new(48, 44); ground_shadow(img, 24, 39, 9 - i * 2, 3, 80 - i * 18)
        f = crumble(move(kneel, dy=-up), k, 11 + i, "#ffffff", fall=1)
        img.alpha_composite(fadeout(f, k * .6))
        rnd = random.Random(i)
        for _ in range(4 + i * 3): put(img, 24 + rnd.randint(-10, 10), 39 - up - rnd.randint(0, 28), "#ffffff", 220)
        out.append(img)
    return out


# =================================================================== IMP (24x24, feet (12, 22))
IMP_SKIN = Ramp("#ff7a5e", "#d8443a", "#8a2030")
IMP_SKIN_B = Ramp("#c0403a", "#a03034", "#5e1420")
IMP_VEST = Ramp("#4a4458", "#2e2a3d", "#1a1824")
IMP_HEAD = grid([
    "h.....h.",
    ".hSSSSh.",
    ".SSSSSSS",
    "SSSSSyoS",
    "SSSSSSSS",
    "SSSSMMMS",
    ".SSSSSS.",
], 8)


def imp_head(P):
    shut = P.get("eyes") == "shut"
    return IMP_HEAD, dict(h="#f4ecd8", S=IMP_SKIN.mid, y="#5e1420" if shut else "#fee761",
                          o="#5e1420" if shut else "#ff8a2a", M="#5e1420"), (3, 6)


def imp_torso(img, T, P):
    ell(img, *T(0, -13), 7 * T.s, 7 * T.s, IMP_SKIN.mid)
    poly(img, [T(-5, -16), T(5, -16), T(6, -8), T(-6, -8)], IMP_VEST.mid)                       # waistcoat
    put(img, *T(1, -14), "#fee761"); put(img, *T(1, -11), "#fee761")
    limb(img, [T(-6, -10), T(-10, -12), T(-11, -16)], [1.6, 1.4, 1.2], IMP_SKIN.mid)            # tail
    put(img, *T(-11, -18), "#f77622"); put(img, *T(-12, -17), "#f77622")                         # tail tip (flame)


def fork(img, hand, P):
    a = math.radians(P.get("blade", -20)); x0, y0 = hand
    x1, y1 = x0 + math.cos(a) * 6, y0 + math.sin(a) * 6
    line(img, x0, y0, x1, y1, "#c0cbdc")
    for d in (-1, 1): put(img, x1 + math.sin(a) * d, y1 - math.cos(a) * d, "#c0cbdc")
    put(img, x1 + math.cos(a), y1 + math.sin(a), "#e8edf4")


IMP = dict(
    size=(24, 24), foot=(12, 22), s=.55, shadow=(12, 22, 5, 1), ramps=[IMP_SKIN, IMP_SKIN_B, IMP_VEST],
    leg=(5, 5, (2.8, 2.6, 2.4)), leg_f=IMP_SKIN, leg_b=IMP_SKIN_B, arm=(2.8, 2.6), arm_f=IMP_SKIN, arm_b=IMP_SKIN_B,
    skin_f=IMP_SKIN, skin_b=IMP_SKIN_B, hip=(0, -8),
    sh_b=(-4, -16), sh_f=(4, -16), head_at=(2, -20), torso=imp_torso, head=imp_head,
    hand=lambda b, k: (grid(["SS", "S."]), dict(S=(IMP_SKIN_B if b else IMP_SKIN).mid)),
    weapon=fork, rest=dict(barm=((-7, -13), (-7, -9)), farm=((7, -13), (10, -11))), stride=4, swing=2, bounce=2,
    attack=[dict(farm=((3, -14), (0, -14)), blade=-10, lean=-2),
            dict(farm=((9, -14), (15, -13)), blade=0, lean=3),
            dict(farm=((7, -12), (11, -10)), blade=20, lean=1)],
)


def imp_final(img, i):
    if i == 4: put(img, 4, 21, "#c0cbdc"); put(img, 5, 21, "#c0cbdc"); put(img, 6, 20, "#c0cbdc")   # dropped fork


# =================================================================== FOOTMAN (40x40, feet (20, 37))
FM_SKIN = Ramp("#ff7a5e", "#c8403a", "#7a2030")
FM_COAT = Ramp("#5a4e78", "#3a3256", "#221c36")
FM_COAT_B = Ramp("#40385a", "#2a2440", "#161226")
FM_PANT = Ramp("#4a4458", "#2a2632", "#16141c")
FM_GLOVE = Ramp("#ffffff", "#e0e4ec", "#9aa0b0")
FM_GOLD = Ramp("#fff2a8", "#f0b232", "#a4661a")
FM_TRAY = Ramp("#f4f8ff", "#c0cbdc", "#6a7488")
FOOTMAN_HEAD = grid([
    ".h.....h.",
    ".hh...hh.",
    "..hSSSSh.",
    "..SSSSSSS",
    ".SSSSSbbS",
    ".SSSSSyoS",
    ".SSSSSSSn",
    "..SSSSMMS",
    "..SSSSSS.",
    "..wwwwww.",
], 9)
GLOVE_HAND = grid(["GGG.", "GGGG", ".GG."])


def footman_head(P):
    shut = P.get("eyes") == "shut"
    return FOOTMAN_HEAD, dict(h="#f4ecd8", S=FM_SKIN.mid, b="#4a141c", y="#4a141c" if shut else "#fee761",
                              o="#4a141c" if shut else "#ff8a2a", n="#4a141c", M="#4a141c", w="#ffffff"), (5, 9)


def footman_torso(img, T, P):
    ell(img, *T(0, -16), 5.5 * T.s, 6 * T.s, FM_COAT.mid)
    poly(img, [T(-5, -16), T(5, -16), T(5, -8), T(-5, -8)], FM_COAT.mid)
    poly(img, [T(-5, -9), T(-2, -9), T(-8, -2), T(-10, -3)], FM_COAT.mid)                        # coat tails
    poly(img, [T(1, -21), T(4, -21), T(3, -13), T(1, -13)], "#e8e0cc")                         # shirt front
    for y in (-18, -15, -12, -9): put(img, *T(-1, y), FM_GOLD.mid)                              # brass buttons
    put(img, *T(2, -20), "#a22633"); put(img, *T(3, -20), "#a22633")                            # bow tie


def tray(img, hand, P):
    x, y = int(hand[0]), int(hand[1]) - 2
    limb(img, [(x - 6, y), (x + 6, y)], [2, 2], FM_TRAY.mid)
    if P.get("tray_fire", True):
        for k in range(3): put(img, x - 3 + k * 3, y - 2 - (k + P.get("t", 0)) % 2, "#feae34"); put(img, x - 3 + k * 3, y - 1, "#f77622")


FOOTMAN = dict(
    size=(40, 40), foot=(20, 37), s=.9, shadow=(20, 37, 8, 2), ramps=[FM_SKIN, FM_COAT, FM_COAT_B, FM_PANT, FM_GLOVE, FM_GOLD, FM_TRAY],
    rim="#ff7a3a",
    leg=(5.5, 5.5, (3, 2.8, 2.5)), leg_f=FM_PANT, leg_b=FM_PANT, arm=(2.8, 2.5), arm_f=FM_COAT, arm_b=FM_COAT_B,
    skin_f=FM_COAT, skin_b=FM_COAT_B,
    foot_map=lambda b: (grid(["XXXX."]), dict(X="#16141c")),
    sh_b=(-3, -19), sh_f=(3, -19), head_at=(1, -21), torso=footman_torso, head=footman_head,
    hand=lambda b, k: (GLOVE_HAND, dict(G=FM_GLOVE.mid)), weapon=tray,
    rest=dict(barm=((-4, -13), (-3, -8)), farm=((7, -18), (11, -20))), stride=3.5, swing=1.5,
    attack=[dict(farm=((6, -26), (4, -32)), lean=-2, head=(-1, -1)),
            dict(farm=((11, -20), (16, -12)), lean=3, bob=1),
            dict(farm=((10, -16), (13, -12)), lean=1, tray_fire=False)],
)


def footman_final(img, i):
    if i == 4: line(img, 4, 36, 12, 36, "#c0cbdc"); put(img, 8, 35, "#f77622")     # the tray, still smouldering


# =================================================================== FLASK CARRIER (24x24, shadow (12, 21))
FC_SKULL = grid([
    "..WWWW..",
    ".WWWWWW.",
    "WWWWWWWW",
    "WkgWWkgW",
    "WWWWWWWW",
    ".WWkkWW.",
    "..tttt..",
], 8)
FC_WING = Ramp("#7a6a8a", "#4e3e60", "#2a1e38")


def carrier(state, f):
    from mage_tree import flask, FLASKS
    img = new(24, 24); ground_shadow(img, 12, 21, 4, 1, 80)
    wings, body = new(24, 24), new(24, 24)
    bob = [0, -1, 0, 1][f] if state == "fly" else [0, -2][f]
    cy = 7 + bob
    up = [-5, -2, 2, -2][f] if state == "fly" else [-6, -5][f]
    for sd in (-1, 1):
        x = lambda d: 12 + sd * d
        poly(wings, [(x(2), cy + 1), (x(7), cy + up - 1), (x(11), cy + up + 2), (x(9), cy + up + 4), (x(7), cy + up + 3), (x(5), cy + 4)], FC_WING.mid)
        line(wings, x(3), cy + 1, x(10), cy + up + 2, "#2a1e38")                                 # wing bone
    pmap(body, FC_SKULL, dict(W=BONE.mid, k="#1b1626", g=NECRO, t="#f4efe0"), 8, cy - 3)
    out = finish([wings, body], [BONE, FC_WING])
    if state == "fly" or f == 0:
        line(out, 12, cy + 4, 12, cy + 6, "#8a5a3c")
        fl = flask(FLASKS["green"], f % 2).resize((10, 10), 0); out.alpha_composite(fl, (7, cy + 6))
    else:
        fl = flask(FLASKS["green"], 1).resize((10, 10), 0); out.alpha_composite(fl, (7, cy + 10))
        line(out, 12, cy + 4, 13, cy + 6, "#8a5a3c")
    img.alpha_composite(out)
    return img


# =================================================================== BANNERS (20x44, ground (10, 42))
BA_POLE = Ramp("#fff2a8", "#d8a03a", "#7a4a10")
BA_RED = Ramp("#ff7a7a", "#c22a3a", "#6a1424")
BA_WHITE = Ramp("#ffffff", "#ece4d0", "#a89c84")
BA_GOLD = Ramp("#fff6c0", "#f0c848", "#a07a1a")


def banner(f, sun=False):
    img = new(20, 44); ground_shadow(img, 8, 42, 5, 1, 90)
    pole, cloth = new(20, 44), new(20, 44)
    limb(pole, [(4.5, 5), (4.5, 42)], [2, 2], BA_POLE.mid)
    if sun:
        ell(pole, 4.5, 3.5, 2.5, 2.5, BA_GOLD.mid)
        for k in range(8):
            a = k / 8 * TAU + f * .4; put(pole, 4.5 + math.cos(a) * 4, 3.5 + math.sin(a) * 4, BA_GOLD.hi)
    else:
        pmap(pole, grid([".G.", "GGG", ".G."]), dict(G=BA_GOLD.mid), 3, 1)                     # cross finial
    limb(pole, [(4, 6), (17, 6)], [1.5, 1.5], BA_POLE.mid)                                    # crossbar
    col = BA_WHITE if sun else BA_RED
    for x in range(6, 18):
        off = round(math.sin((x - 6) * .55 + f * 2.2) * (1 if f else .5))
        bottom = 25 + (2 if x in (8, 9, 14, 15) else 0)                                         # swallowtail hem
        for y in range(7, bottom): put(cloth, x, y + off, col.mid)
    emb = new(20, 44)
    if sun:
        ell(emb, 11.5, 15, 2.6, 2.6, BA_GOLD.mid)
        for k in range(8):
            a = k / 8 * TAU + f * .4; line(emb, 11.5 + math.cos(a) * 3.5, 15 + math.sin(a) * 3.5, 11.5 + math.cos(a) * 5, 15 + math.sin(a) * 5, BA_GOLD.mid)
    else:
        for y in range(10, 22): put(emb, 11, y + f % 2 * 0, BA_GOLD.mid); put(emb, 12, y, BA_GOLD.mid)
        for x in range(8, 16): put(emb, x, 14, BA_GOLD.mid); put(emb, x, 15, BA_GOLD.mid)
    out = finish([pole, cloth], [BA_POLE, BA_RED, BA_WHITE, BA_GOLD])
    out.alpha_composite(finish([emb], [BA_GOLD]))
    for x in range(1, 9): put(out, x, 43, "#4a3a28")
    img.alpha_composite(halo(out, "#fff2a8", 60) if sun else out)
    return img


# =================================================================== build
def build_summons():
    S, A = {}, {}
    build_biped(S, A, "minion_skeleton", SKEL, [120] * 6, [160, 90, 200], skeleton_deaths(), (90, 110, 120, 140, 200, 260))
    BRUTE["final"] = brute_final; GOLEM["final"] = golem_final; COLOSSUS["final"] = colossus_final
    IMP["final"] = imp_final; FOOTMAN["final"] = footman_final
    COLOSSUS["dust"] = NECRO; GUARDIAN["dust"] = "#ffffff"; IMP["dust"] = "#f77622"; FOOTMAN["dust"] = "#f77622"
    build_biped(S, A, "minion_brute", BRUTE, [150] * 6, [200, 90, 220])
    build_biped(S, A, "summon_doctor_golem", GOLEM, [160] * 6, [220, 90, 220])
    build_biped(S, A, "summon_bone_colossus", COLOSSUS, [180] * 6, [220, 90, 240])
    build_biped(S, A, "summon_guardian", GUARDIAN, [110] * 6, [160, 90, 200], guardian_deaths())
    build_biped(S, A, "summon_imp", IMP, [80] * 6, [140, 80, 180])
    build_biped(S, A, "summon_footman", FOOTMAN, [95] * 6, [140, 80, 180])
    for state, n, ms, loop in (("fly", 4, [90] * 4, True), ("drop", 2, [100, 160], False)):
        add(S, A, f"minion_flask_carrier_{state}", [carrier(state, k) for k in range(n)], ms, loop)
    add(S, A, "summon_banner_idle", [banner(k) for k in range(2)], [300, 300], True)
    add(S, A, "summon_sun_standard_idle", [banner(k, True) for k in range(2)], [300, 300], True)
    return S, A
