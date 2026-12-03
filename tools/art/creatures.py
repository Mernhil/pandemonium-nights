"""Creature art pass, phases 2 and 4: elites, Ember Street enemies and meadow enemies, all drawn with the
shared creature shading in common.py (flat mid colours -> finish(): 3 tones, light top left, dark outline,
neon rim light on the right for the city creatures). Heads and hands are pixel maps.

Anchors did not change:
enemy_gutter_ghoul      48x44, feet (24, 39)       walk 6, hurt 1, death 6
enemy_neon_moth         32x32, shadow (16, 28)     walk 6 (flap), hurt 1, death 6
enemy_smog_wraith       32x32, shadow (16, 28)     walk 6 (billow), hurt 1, death 6
enemy_bouncer           64x64, feet (32, 58)       walk 6, plant 2 (wind-up), charge 2 (loop), hurt 1, death 6
enemy_scarecrow_elite   64x64, feet (32, 58)       walk 6 (hop), hurt 1, death 6
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from common import new, put, line, poly, halo, rgba, Ramp, finish, pmap, limb, ell, ground_shadow, OUTLINE

NEON_CYAN, NEON_PINK, NEON_AMBER = "#5fe8f0", "#ff4fa8", "#ffb347"
TAU = math.tau


def grid(rows, w=None):
    w = w or max(len(r) for r in rows)
    return [r.ljust(w, ".")[:w] for r in rows]


def knee(hip, ankle, thigh, shin, fwd=1):
    """2-bone leg, the knee bends to +x (fwd=1) or -x (fwd=-1)."""
    dx, dy = ankle[0] - hip[0], ankle[1] - hip[1]; d = max(1e-3, math.hypot(dx, dy))
    if d >= thigh + shin: return ((hip[0] + ankle[0]) / 2, (hip[1] + ankle[1]) / 2)
    a = (thigh * thigh - shin * shin + d * d) / (2 * d); h = math.sqrt(max(0, thigh * thigh - a * a))
    mx, my = hip[0] + dx * a / d, hip[1] + dy * a / d
    nx, ny = -dy / d, dx / d
    if nx * fwd < 0: nx, ny = -nx, -ny
    return (mx + nx * h, my + ny * h)


def frame(size, layers, ramps, rim=None, shadow=None):
    img = new(*size)
    if shadow: ground_shadow(img, *shadow)
    img.alpha_composite(finish(layers, ramps, rim))
    return img


def move(img, deg=0, pivot=(0, 0), dx=0, dy=0, sy=1.0):
    """rotate round pivot (nearest neighbour), squash vertically to the pivot row, then shift."""
    out = img.rotate(deg, resample=Image.NEAREST, center=pivot) if deg else img.copy()
    if sy != 1.0:
        h = max(1, int(out.height * sy)); sq = out.resize((out.width, h), Image.NEAREST)
        out = new(*img.size); out.alpha_composite(sq, (0, int(pivot[1] - pivot[1] * sy)))
    if dx or dy:
        o2 = new(*img.size); o2.paste(out, (int(dx), int(dy)), out); out = o2
    return out


def lay(img, deg, ground, cx):
    """rotate the whole figure (round its own box) and stand the result on the ground row, centred on cx."""
    bb = img.getbbox()
    if not bb: return img.copy()
    part = img.crop(bb).rotate(deg, resample=Image.NEAREST, expand=True); part = part.crop(part.getbbox())
    out = new(*img.size); out.paste(part, (int(cx - part.width / 2), int(ground - part.height + 1)), part)
    return out


def flash(img):
    """hurt flash: every pixel white except the dark outline."""
    out = img.copy(); px = out.load(); o = rgba(OUTLINE)[:3]
    for y in range(out.height):
        for x in range(out.width):
            if px[x, y][3] > 100 and px[x, y][:3] != o: px[x, y] = (255, 255, 255, 255)
    return out


def fadeout(img, k):
    """multiply alpha by (1 - k)."""
    out = img.copy(); a = out.split()[3].point(lambda p: int(p * (1 - k))); out.putalpha(a); return out


def crumble(img, k, seed=1, col=None, fall=3):
    """embers/ash: a share k of the pixels drops out; some of them fall a few pixels as specks."""
    rnd = random.Random(seed); src = img.load(); out = new(*img.size)
    for y in range(img.height):
        for x in range(img.width):
            p = src[x, y]
            if not p[3]: continue
            r = rnd.random()
            if r >= k: out.putpixel((x, y), p)
            elif r < k * .25:
                ny = y + rnd.randint(1, fall)
                if ny < img.height: out.putpixel((x, ny), rgba(col, 200) if col else p[:3] + (150,))
    return out


def puff(img, cx, cy, r, col, a=200, n=5, seed=0):
    rnd = random.Random(seed)
    for k in range(n):
        ang = k / n * TAU + rnd.random(); d = r * .6
        ell(img, cx + math.cos(ang) * d, cy + math.sin(ang) * d * .6, r * .5, r * .4, col)


# =================================================================== GUTTER GHOUL (48x44, feet (24, 39))
GH_SKIN = Ramp("#bcd0ac", "#8aa07e", "#586a50")
GH_SKIN_B = Ramp("#7e9070", "#62725a", "#3e4a38")
GH_SUIT = Ramp("#7a6e94", "#544a6c", "#322a46")
GH_SUIT_B = Ramp("#463f5a", "#302a40", "#1c1828")
GH_TIE = Ramp("#ff6a70", "#c8283c", "#7a1424")
GH_HORN = Ramp("#f0e4c8", "#bcac8a", "#7a6c50")
GH_GOO = Ramp("#c8ff7a", "#7ac84a", "#3e7a2e")
GH_RAMPS = [GH_SKIN, GH_SKIN_B, GH_SUIT, GH_SUIT_B, GH_TIE, GH_HORN, GH_GOO]

GHOUL_HEAD = grid([
    "...h......h..",
    "...hh....hh..",
    "....SSSSSS...",
    "...SSSSSSSS..",
    "..SSSSSSbbbS.",
    "..SSSSSSyoSSS",
    "..SSSSSSSSSSn",
    "...SSSSMMMMMM",
    "...SSSMTMTMTM",
    "....SSSMMMMM.",
    ".....SSSS....",
], 13)
GHOUL_NECK = (6, 10)
GHOUL_CLAW = grid([
    "SSc..",
    "SSSSc",
    "SSSc.",
    ".Sc..",
])
GHOUL_FOOT = grid(["SSS..", "SSSSc"])


def ghoul_head_cmap(eyes="open", skin=GH_SKIN):
    return dict(h=GH_HORN.mid, S=skin.mid, b="#3e4a38", y="#fee761" if eyes == "open" else "#3e4a38",
                o="#ff8a2a" if eyes == "open" else skin.mid, n="#3e4a38", M="#2a0e14", T="#f0ead8",
                x="#2a0e14")


def ghoul_layers(P):
    W, H = 48, 44; back, body, front = new(W, H), new(W, H), new(W, H)
    bob, lean = P.get("bob", 0), P.get("lean", 0)
    hip = (22 + lean * .3, 29 + bob)
    fb, ff = P.get("feet", (20, 26)); lb, lf = P.get("lift", (0, 0))
    for img, fx, lift, suit, skin in ((back, fb, lb, GH_SUIT_B, GH_SKIN_B), (body, ff, lf, GH_SUIT, GH_SKIN)):
        ank = (fx, 38 - lift); k = knee(hip, ank, 6, 6)
        limb(img, [hip, k, ank], [4, 3.5, 3], suit.mid)
        pmap(img, GHOUL_FOOT, dict(S=skin.mid, c="#e8dcc0"), int(ank[0]) - 1, int(ank[1]))
    # back arm (reaching)
    sh = (25 + lean, 20 + bob)
    be, bh = P.get("barm", ((31, 25), (37, 28)))
    limb(back, [sh, (be[0] + lean, be[1] + bob)], [3.5, 3], GH_SUIT_B.mid)
    limb(back, [(be[0] + lean, be[1] + bob), (bh[0] + lean, bh[1] + bob)], [2.5, 2], GH_SKIN_B.mid)
    pmap(back, GHOUL_CLAW, dict(S=GH_SKIN_B.mid, c="#d8ccb0"), int(bh[0] + lean) - 1, int(bh[1] + bob) - 1)
    # hunched torso in a torn jacket, loose tie
    cx, cy = 23 + lean * .6, 23 + bob
    ell(body, cx, cy, 7.5, 7, GH_SUIT.mid)
    poly(body, [(cx - 6, cy), (cx + 6, cy + 1), (cx + 4, cy + 8), (cx - 5, cy + 8)], GH_SUIT.mid)
    for x, y in ((cx - 4, cy + 3), (cx - 3, cy + 6), (cx + 3, cy + 5)): put(body, x, y, GH_SKIN.lo)   # tears
    put(body, cx - 2, cy + 6, GH_SKIN.mid); put(body, cx - 5, cy + 2, "#e8dcc0")                     # rib through a tear
    limb(body, [(cx + 5, cy - 4), (cx + 4, cy + 3), (cx + 6, cy + 6)], [2, 2, 1.5], GH_TIE.mid)       # tie
    # head pushed forward
    hd = P.get("head", (0, 0))
    hx, hy = 30 + lean + hd[0], 18 + bob + hd[1]
    pmap(body, GHOUL_HEAD, ghoul_head_cmap(P.get("eyes", "open")), int(hx) - GHOUL_NECK[0], int(hy) - GHOUL_NECK[1])
    # front arm
    fe, fh = P.get("farm", ((33, 24), (40, 27)))
    limb(front, [(sh[0] + 2, sh[1] + 1), (fe[0] + lean, fe[1] + bob)], [3.5, 3], GH_SUIT.mid)
    limb(front, [(fe[0] + lean, fe[1] + bob), (fh[0] + lean, fh[1] + bob)], [2.5, 2], GH_SKIN.mid)
    pmap(front, GHOUL_CLAW, dict(S=GH_SKIN.mid, c="#f0e4c8"), int(fh[0] + lean) - 1, int(fh[1] + bob) - 1)
    return [back, body, front]


def ghoul_frame(P, shadow=True):
    return frame((48, 44), ghoul_layers(P), GH_RAMPS, NEON_CYAN, (24, 39, 10, 3) if shadow else None)


def ghoul_walk(i):
    t = i / 6 * TAU; s = math.sin(t); c = math.cos(t)
    sw = s * 3
    return ghoul_frame(dict(bob=int(round(abs(s))), feet=(23 - 4 * s, 23 + 4 * s), lift=(max(0, -c) * 2, max(0, c) * 2),
                            lean=int(round(c)), barm=((31, 25 - sw * .3), (37 - sw, 28 - sw * .3)),
                            farm=((33, 24 + sw * .3), (40 + sw, 27 + sw * .3))))


def ghoul_death(i):
    if i == 0:   # hit: head snaps back, arms fly up
        return ghoul_frame(dict(lean=-2, head=(-1, -1), eyes="shut", farm=((32, 16), (36, 10)), barm=((28, 17), (30, 11))))
    base = ghoul_frame(dict(bob=4, lean=2, head=(1, 2), eyes="shut", feet=(19, 27),
                            farm=((33, 30), (36, 35)), barm=((30, 30), (32, 35))), shadow=False)
    sh = new(48, 44); ground_shadow(sh, 24, 39, 10, 3)
    if i == 1: sh.alpha_composite(base); return sh                                   # knees buckle
    if i == 2: sh.alpha_composite(lay(base, -40, 39, 26)); return sh                  # topples forward
    flat = lay(base, -85, 39, 25)
    if i == 3: sh.alpha_composite(flat); return sh
    # melts into a gutter puddle; the tie is the last thing left
    out = new(48, 44); pud = new(48, 44)
    ell(pud, 25, 39, 13 - (i - 4) * 2, 2.5, GH_GOO.mid)
    for x in (16, 22, 31): put(pud, x, 37, GH_GOO.mid)
    pud = finish([pud], GH_RAMPS)
    out.alpha_composite(pud if i == 4 else fadeout(pud, .45))
    if i == 4: out.alpha_composite(move(flat, sy=.5, pivot=(24, 39)))
    tie = new(48, 44); limb(tie, [(26, 38), (29, 37), (32, 38)], [2, 2, 1.5], GH_TIE.mid)
    out.alpha_composite(finish([tie], GH_RAMPS))
    return out


# =================================================================== NEON MOTH (32x32, shadow (16, 28))
MO_WING = Ramp("#ffc8e8", "#ff5fb4", "#b02a78")
MO_WING2 = Ramp("#c85a9e", "#8a2a6a", "#4e1240")
MO_FUR = Ramp("#a88ab8", "#6e5288", "#3e2a52")
MO_BODY = Ramp("#6a4a7a", "#46305a", "#28183a")
MO_RAMPS = [MO_WING, MO_WING2, MO_FUR, MO_BODY]
MOTH_BODY = grid([
    "a.....a",
    ".a...a.",
    "..FFF..",
    ".EFFFE.",
    ".EFFFE.",
    "..FFF..",
    "..BBB..",
    ".BbBbB.",
    "..BBB..",
    "..BbB..",
    "...B...",
])


def moth_cmap(eyes="open"):
    return dict(a="#c8a8d8", F=MO_FUR.mid, E="#3fe0f0" if eyes == "open" else "#2a1438", B=MO_BODY.mid, b="#fee761")


def moth_layers(span, lift, eyes="open", droop=0):
    W = 32; wings, body = new(W, W), new(W, W); cy = 13 + lift
    tip_up = (9 - span) // 2
    for sd in (-1, 1):
        x = lambda d: 16 + sd * d
        poly(wings, [(x(1), cy - 1), (x(span + 5), cy - 8 - tip_up + droop), (x(span + 7), cy - 2 + droop), (x(2), cy + 2)], MO_WING.mid)
        poly(wings, [(x(1), cy + 2), (x(span + 3), cy + 5 + droop), (x(span + 1), cy + 8 + droop), (x(3), cy + 6)], MO_WING2.mid)
        ex = int(x(span // 2 + 4)); ey = cy - 4 - tip_up // 2 + droop // 2
        put(wings, ex, ey, "#3fe0f0"); put(wings, ex, ey + 1, "#e0ffff"); put(wings, ex - sd, ey, "#1a8aa0")   # eye spots
    pmap(body, MOTH_BODY, moth_cmap(eyes), 13, cy - 4)
    return [wings, body]


MOTH_FLAP = [(9, 0), (7, -1), (4, -2), (1, -3), (4, -2), (8, -1)]


def moth_walk(i):
    span, lift = MOTH_FLAP[i]
    img = new(32, 32); ground_shadow(img, 16, 28, 5, 2, 70)
    img.alpha_composite(halo(finish(moth_layers(span, lift), MO_RAMPS), NEON_PINK, 80))
    return img


def moth_down(eyes="shut"):
    """lying on its back, legs up, wings flat: the bulb went out."""
    img = new(32, 32); b = new(32, 32)
    poly(b, [(9, 27), (23, 27), (21, 25), (11, 25)], MO_WING2.mid)
    ell(b, 16, 25, 4, 2, MO_BODY.mid)
    for x in (13, 16, 19): line(b, x, 23, x + (x - 16) // 3, 20, "#2a1438")
    put(b, 20, 25, "#2a1438"); put(b, 21, 24, "#c8a8d8")
    img.alpha_composite(finish([b], MO_RAMPS))
    return img


def moth_death(i):
    img = new(32, 32)
    if i == 0:                                           # the bulb pops: white-hot flash
        f = finish(moth_layers(9, 0, "shut"), MO_RAMPS); px = f.load()
        for y in range(32):
            for x in range(32):
                if px[x, y][3] and px[x, y][:3] != rgba(OUTLINE)[:3]: px[x, y] = (255, 240, 250, 255)
        ground_shadow(img, 16, 28, 5, 2, 70); img.alpha_composite(halo(f, "#ffffff", 140)); return img
    if i in (1, 2, 3):                                   # wings fold, spiral down
        f = finish(moth_layers([5, 2, 1][i - 1], 0, "shut", droop=[3, 5, 6][i - 1]), MO_RAMPS)
        f = move(f, [30, 110, 170][i - 1], (16, 14), dy=[3, 7, 10][i - 1])
        ground_shadow(img, 16, 28, [4, 5, 6][i - 1], 2, 70 + i * 10); img.alpha_composite(fadeout(f, 0) if i < 3 else f)
        if i == 3:
            for (x, y) in ((10, 24), (22, 23), (16, 21)): put(img, x, y, "#fee761"); put(img, x + 1, y, NEON_PINK)
        return img
    d = moth_down()
    if i == 4:
        img.alpha_composite(d); put(img, 16, 19, "#c8a8d8"); put(img, 17, 18, "#c8a8d8"); return img   # a last twitch
    img.alpha_composite(fadeout(d, .55))
    for k in range(3): put(img, 15 + k, 20 - k * 2, "#8a8498", 140)           # wisp of smoke
    return img


# =================================================================== SMOG WRAITH (32x32, shadow (16, 28))
SM_A = Ramp("#a29cb2", "#6e6880", "#45405a")
SM_B = Ramp("#8a8498", "#57526a", "#35314a")
SM_HAT = Ramp("#4a4458", "#26222f", "#121018")
SM_RAMPS = [SM_A, SM_B, SM_HAT]
WRAITH_HAT = grid([
    "...HHHHH...",
    "..HHHHHHH..",
    "..HHHHHHH..",
    "..RRRRRRR..",
    "HHHHHHHHHHH",
])
WRAITH_HAND = grid([      # a smoke hand with three long fingers
    ".S.S.",
    ".SSS.S",
    "SSSSS.",
    ".SSS..",
])


def wraith_layers(i, spread=0.0, eyes="open", hat=True, cough=False):
    W = 32; back, body, front = new(W, W), new(W, W), new(W, W); t = i / 6 * TAU
    # trailing tail of smoke behind (left) and below
    for k in range(5):
        r = 2.6 - k * .35
        ell(back, 12 - k * 1.6 + math.sin(t + k) * .8 - spread * k, 19 + k * 1.6 + spread * k * .5, r, r * .8, SM_B.mid)
    # lumpy body: a ring of puffs round the core
    for k in range(7):
        a = k / 7 * TAU + t * .5
        d = 5 + spread * 6
        ell(body, 16 + math.cos(a) * d, 14 + math.sin(a) * d * .7, 4 - spread * 1.8, 3.5 - spread * 1.4, SM_A.mid if k % 2 else SM_B.mid)
    if spread < .5:
        ell(body, 16, 12 + (1 if cough else 0), 6.5, 6, SM_A.mid)
        # face
        if eyes == "open":
            for x in (14, 18): put(body, x, 11, "#d4ff7a"); put(body, x + 1, 11, "#b4ff5a"); put(body, x, 10, "#1b1626")
        else:
            for x in (14, 18): put(body, x, 11, "#1b1626"); put(body, x + 1, 10, "#1b1626")
        if cough:
            ell(body, 17, 15, 1.5, 1.5, "#1b1626")
        else:
            for x in range(15, 19): put(body, x, 14, "#2a2430")
            line(body, 19, 14, 22, 14, "#e8e0cc"); put(body, 23, 14, "#ff8a2a"); put(body, 23, 13, "#fee761")   # cigar, lit
        # arms with smoke hands
        sw = math.sin(t) * 1.5
        limb(front, [(20, 15), (24, 17 + sw)], [2.5, 2], SM_B.mid)
        pmap(front, WRAITH_HAND, dict(S=SM_B.mid), 23, 15 + int(sw))
        limb(back, [(12, 15), (9, 18 - sw)], [2.5, 2], SM_B.mid)
        pmap(back, WRAITH_HAND, dict(S=SM_B.mid), 5, 17 - int(sw), flip=True)
    if hat:
        pmap(front, WRAITH_HAT, dict(H=SM_HAT.mid, R="#a22633"), 11, 3 + (1 if cough else 0) + int(round(math.sin(t) * .6)))
    return [back, body, front]


def wraith_walk(i):
    img = new(32, 32); ground_shadow(img, 16, 28, 6, 2, 60)
    img.alpha_composite(finish(wraith_layers(i), SM_RAMPS, NEON_CYAN))
    return img


def hat_on_ground(img, a=255):
    h = new(32, 32); pmap(h, WRAITH_HAT, dict(H=SM_HAT.mid, R="#a22633"), 11, 23)
    h = finish([h], SM_RAMPS); img.alpha_composite(fadeout(h, 1 - a / 255) if a < 255 else h)


def wraith_death(i):
    img = new(32, 32)
    if i == 0:
        ground_shadow(img, 16, 28, 6, 2, 60); img.alpha_composite(finish(wraith_layers(0, eyes="shut", cough=True), SM_RAMPS, NEON_CYAN)); return img
    if i in (1, 2, 3):          # blows apart into drifting puffs; the hat drops
        f = finish(wraith_layers(i, spread=[.35, .7, 1.0][i - 1], eyes="shut", hat=False), SM_RAMPS)
        img.alpha_composite(fadeout(f, [.15, .4, .7][i - 1]))
        h = new(32, 32); pmap(h, WRAITH_HAT, dict(H=SM_HAT.mid, R="#a22633"), 11, [7, 14, 23][i - 1])
        img.alpha_composite(finish([h], SM_RAMPS)); return img
    hat_on_ground(img, 255 if i == 4 else 140)
    if i == 4: put(img, 22, 26, "#ff8a2a"); line(img, 19, 26, 21, 26, "#e8e0cc")         # cigar still smoking
    for k in range(2): put(img, 22 + k, 24 - k * 2, "#8a8498", 120)
    return img


# =================================================================== BOUNCER (elite, 64x64, feet (32, 58))
BO_SKIN = Ramp("#f07a5e", "#c2443a", "#7e2228")
BO_SKIN_B = Ramp("#b0423a", "#8e2e2e", "#561418")
BO_TEE = Ramp("#4a4a58", "#2c2c36", "#18181e")
BO_PANT = Ramp("#3a3a48", "#22222c", "#111118")
BO_PANT_B = Ramp("#2a2a36", "#18181f", "#0c0c10")
BO_BOOT = Ramp("#5a5468", "#2a2632", "#100e14")
BO_GOLD = Ramp("#fff2a8", "#f0b232", "#a4661a")
BO_HORN = Ramp("#f6eedc", "#cbbd98", "#857654")
BO_RAMPS = [BO_SKIN, BO_SKIN_B, BO_TEE, BO_PANT, BO_PANT_B, BO_BOOT, BO_GOLD, BO_HORN]
BOUNCER_HEAD = grid([
    "..H..........H..",
    "..HH........HH..",
    "...HH.SSSS.HH...",
    "....HSSSSSSH....",
    "...SSSSSSSSSS...",
    "..SSSSSSSSSSSS..",
    "..SSSGGGGGGGGGG.",
    "..eSSGGgGGGGgGG.",
    "..eSSSGGG..GGG..",
    "..SSSSSSSSSSSSS.",
    "..SSSSSSSSSSSnS.",
    "...SSSSSSMMMMSpp",
    "...SSSSSSSSSSSS.",
    "....SSSSSSSSSS..",
    ".....SSSSSSSS...",
], 16)
BOUNCER_NECK = (8, 14)
BO_FIST = grid([
    ".SSSS..",
    "SSSSFFa",
    "SSSdddd",
    "SSSSFFa",
    "STTTTd.",
    ".SSSS..",
], 7)
BO_BOOTMAP = grid(["XXXXXX..", "XXXXXXXX", "zzzzzzzz"])


def bouncer_head_cmap(skin=BO_SKIN, glasses=True, eyes="open"):
    g = "#0e0e14" if glasses else skin.mid
    eye = "#fee761" if eyes == "open" else "#4a141c"
    return dict(H=BO_HORN.mid, S=skin.mid, G=g, g="#8ab0d0" if glasses else (eye if eyes == "open" else skin.mid),
                e="#3a3a44", n="#4a141c", M="#4a141c", p="#c89a5a")


def bo_arm(img, sh, el, hand, skin, sleeve):
    limb(img, [sh, el], [8, 7], skin.mid)
    limb(img, [sh, ((sh[0] * 2 + el[0]) / 3, (sh[1] * 2 + el[1]) / 3)], [9, 8], sleeve.mid)   # tee sleeve
    limb(img, [el, hand], [7, 6], skin.mid)
    pmap(img, BO_FIST, dict(S=skin.mid, F=skin.mid, d="#4a141c", a="#ff9a8a", T=skin.hi), int(hand[0]) - 3, int(hand[1]) - 3)


def bouncer_layers(P):
    W = 64; back, body, front = new(W, W), new(W, W), new(W, W)
    lean, bob = P.get("lean", 0), P.get("bob", 0)
    T = lambda x, y: (x + lean, y + bob)
    hip = T(31, 42)
    fb, ff = P.get("feet", (27, 36)); lb, lf = P.get("lift", (0, 0))
    for img, fx, lift, pant in ((back, fb, lb, BO_PANT_B), (body, ff, lf, BO_PANT)):
        ank = (fx, 55 - lift); k = knee(hip, ank, 8, 8)
        limb(img, [hip, k, ank], [8, 7, 6], pant.mid)
        pmap(img, BO_BOOTMAP, dict(X=BO_BOOT.mid, z="#0a090c"), int(ank[0]) - 3, int(ank[1]))
    ba = P.get("barm", ((22, 36), (20, 44)))
    bo_arm(back, T(24, 25), T(*ba[0]), T(*ba[1]), BO_SKIN_B, BO_PANT_B)
    # huge torso in a black tee, gold chain, SECURITY over the chest
    ell(body, *T(32, 30), 13, 9, BO_TEE.mid)
    poly(body, [T(20, 30), T(44, 30), T(40, 44), T(23, 44)], BO_TEE.mid)
    for x in range(23, 41):
        put(body, *T(x, 24 + abs(x - 32) // 3 + 4), BO_GOLD.mid)
    put(body, *T(32, 33), BO_GOLD.hi); put(body, *T(33, 33), BO_GOLD.mid); put(body, *T(32, 34), BO_GOLD.mid)
    for k, x in enumerate(range(27, 39, 2)): put(body, *T(x, 37), "#e8e0cc" if k % 2 == 0 else "#b8b0a0")
    for x in range(22, 42): put(body, *T(x, 43), "#0e0e12")                    # belt
    put(body, *T(34, 43), BO_GOLD.mid); put(body, *T(35, 43), BO_GOLD.mid)
    hd = P.get("head", (0, 0)); hx, hy = T(37 + hd[0], 22 + hd[1])
    pmap(body, BOUNCER_HEAD, bouncer_head_cmap(glasses=P.get("glasses", True), eyes=P.get("eyes", "open")),
         int(hx) - BOUNCER_NECK[0], int(hy) - BOUNCER_NECK[1])
    fa = P.get("farm", ((44, 36), (46, 44)))
    bo_arm(front, T(40, 25), T(*fa[0]), T(*fa[1]), BO_SKIN, BO_TEE)
    for extra in P.get("extra", ()): extra(front)
    return [back, body, front]


def bouncer_frame(P, shadow=True):
    return frame((64, 64), bouncer_layers(P), BO_RAMPS, NEON_PINK, (32, 58, 15, 4) if shadow else None)


def bouncer_walk(i):
    t = i / 6 * TAU; s, c = math.sin(t), math.cos(t); sw = s * 4
    return bouncer_frame(dict(bob=int(round(abs(s))), lean=int(round(c * .6)), feet=(31 - 5 * s, 31 + 5 * s),
                              lift=(max(0, -c) * 3, max(0, c) * 3), head=(0, int(round(abs(s)))),
                              barm=((22 + sw * .5, 36), (21 + sw, 44)), farm=((44 - sw * .5, 36), (45 - sw, 44))))


def bo_steam(img, x, y, k):
    for j in range(3): ell(img, x - j * 2 - k, y - j * 1.5, 1.2 + j * .3, 1, "#e8e0f0")


def bouncer_plant(i):
    if i == 0:      # knuckle crack: fists together in front of the chest, a bit lower
        return bouncer_frame(dict(bob=2, feet=(24, 40), head=(0, 1), barm=((30, 34), (38, 31)), farm=((45, 34), (40, 31))))
    # head down like a bull, steam from the nose, back foot scraping
    return bouncer_frame(dict(bob=4, lean=-2, feet=(20, 40), lift=(2, 0), head=(2, 4),
                              barm=((24, 38), (18, 44)), farm=((44, 38), (48, 44)),
                              extra=[lambda im: bo_steam(im, 50, 33, 0)]))


def bouncer_charge(i):
    return bouncer_frame(dict(lean=6, bob=2 - i, feet=(24 + i * 10, 38 - i * 10), lift=(i * 3, (1 - i) * 3), head=(3, 5),
                              barm=((16, 32), (12, 38)), farm=((40, 32), (48, 26))))


def bouncer_death(i):
    if i == 0:      # rocked back, glasses knocked askew
        return bouncer_frame(dict(lean=-3, head=(-2, -1), glasses=False, eyes="shut", barm=((18, 22), (16, 14)), farm=((44, 22), (48, 14)),
                                  extra=[lambda im: _glasses(im, 44, 8)]))
    if i == 1:      # stagger, glasses fly off
        return bouncer_frame(dict(lean=-5, bob=1, feet=(22, 34), head=(-3, 0), glasses=False, eyes="shut",
                                  barm=((16, 30), (12, 26)), farm=((44, 28), (50, 22)), extra=[lambda im: _glasses(im, 50, 2)]))
    base = bouncer_frame(dict(bob=1, head=(0, 0), glasses=False, eyes="shut", barm=((22, 36), (18, 40)), farm=((44, 34), (50, 32))), shadow=False)
    img = new(64, 64); ground_shadow(img, 30, 58, 18, 4)
    if i == 2:
        img.alpha_composite(lay(base, 40, 58, 30)); _glasses(img, 52, 54); return img
    flat = lay(base, 90, 58, 30)
    if i == 3: img.alpha_composite(flat); _glasses(img, 52, 55); return img
    if i == 4:      # flat on his back, one thumb raised: "I'm fine"
        img.alpha_composite(flat)
        th = new(64, 64); limb(th, [(34, 50), (35, 43)], [4, 3], BO_SKIN.mid); ell(th, 35, 42, 2.5, 2, BO_SKIN.mid)
        line(th, 35, 38, 35, 40, BO_SKIN.mid); line(th, 36, 38, 36, 40, BO_SKIN.mid); img.alpha_composite(finish([th], BO_RAMPS)); _glasses(img, 52, 55); return img
    img.alpha_composite(crumble(flat, .55, 3, "#ff8a2a")); _glasses(img, 52, 55)
    return img


def _glasses(img, x, y):
    g = new(64, 64)
    for k in range(7): put(g, x + k, y, "#0e0e14")
    for k in (0, 1, 4, 5): put(g, x + k, y + 1, "#0e0e14")
    put(g, x + 1, y, "#8ab0d0"); put(g, x + 5, y, "#8ab0d0")
    img.alpha_composite(g)


# =================================================================== PUMPKIN SCARECROW (elite, 64x64, feet (32, 58))
SC_PUMP = Ramp("#ffb347", "#f07622", "#a8401a")
SC_COAT = Ramp("#7a5a80", "#523a5a", "#30203a")
SC_STRAW = Ramp("#fee79a", "#e0b04a", "#9a6a24")
SC_WOOD = Ramp("#a8784a", "#6e4a28", "#3e2812")
SC_HAT = Ramp("#5a4632", "#3a2c1e", "#20160e")
SC_GLOVE = Ramp("#d8c098", "#a88a62", "#6a5236")
SC_RAMPS = [SC_PUMP, SC_COAT, SC_STRAW, SC_WOOD, SC_HAT, SC_GLOVE]
PUMPKIN = grid([
    "......Ss.......",
    "......sS.......",
    "...PPPPrPPPP...",
    "..PPPPPrPPPPP..",
    ".PPPrPPPPPrPPP.",
    ".PPPrPPPPPrPPP.",
    "PPPEErPPPPEEPPP",
    "PPPEEEPPPPEEEPP",
    "PPPPrPPPPPrPPPP",
    "PPMrPPMPMPrPMPP",
    "PPMMMMMMMMMMMPP",
    ".PPMMPMMMPMMPP.",
    ".PPPrPPPPPrPPP.",
    "..PPPPrPPPPPP..",
    "...PPPPPPPPP...",
], 15)
SCARE_HAT = grid([
    "......HHHH.......",
    ".....HHHHHH......",
    ".....HHHHHHH.....",
    ".....HpHHHHH.....",
    "....HHHHHHHHH....",
    "HHHHHHHHHHHHHHHH.",
    "..HH.HHHHHH.HHHHH",
], 17)
GLOVE = grid([            # a stuffed work glove: palm, three fat fingers, a thumb, straw poking out of the cuff
    "y.cc....",
    ".ycGGGG.",
    "ycGGGGGG",
    ".cGGGGg.",
    "..GGGGGG",
    "...GG.g.",
], 8)


def pumpkin_cmap(glow="#fee761"):
    return dict(S="#4a7a2a", s="#3e8948", P=SC_PUMP.mid, r=SC_PUMP.lo, E=glow, M=glow)


def scarecrow_layers(P):
    W = 64; back, body, front = new(W, W), new(W, W), new(W, W); y0 = -P.get("hop", 0)
    sq = P.get("squash", 0)
    # pole
    for y in range(28 + sq, 58):
        for x in (31, 32): put(back, x, y + y0 if y < 57 else y, SC_WOOD.mid)
    limb(back, [(16, 31 + y0 + sq), (48, 31 + y0 + sq)], [3, 3], SC_WOOD.mid)            # crossbar
    flap = P.get("flap", 0)
    # straw bursting from sleeves
    for sd in (-1, 1):
        for k in range(5):
            line(back, 32 + sd * 14, 31 + y0 + sq, 32 + sd * (17 + k % 3), 28 + k + flap * (k % 2) + y0 + sq, SC_STRAW.mid)
    # ragged coat (a bell shape with a torn hem)
    for y in range(26, 47):
        w = 7 + (y - 26) // 3
        for x in range(32 - w, 32 + w):
            if y > 42 and (x * 3 + y) % 4 == 0: continue
            put(body, x, y + y0 + sq, SC_COAT.mid)
    for x in range(26, 39): put(body, x, 36 + y0 + sq, "#2a1a14")                          # rope belt
    for (x, y) in ((27, 30), (28, 31), (27, 32)): put(body, x, y + y0 + sq, "#c28a3a")    # stitches on a patch
    for x, y in ((34, 39), (35, 39), (34, 40), (35, 40), (36, 40)): put(body, x, y + y0 + sq, SC_HAT.mid)
    for k in range(7):                                                                       # straw out of the hem
        x = 25 + k * 2; line(body, x, 46 + y0 + sq, x + (k % 3) - 1, 50 + y0 + sq + k % 2, SC_STRAW.mid)
    # gloves on the crossbar ends
    pmap(front, GLOVE, dict(G=SC_GLOVE.mid, g=SC_GLOVE.lo, c="#5a3a20", y=SC_STRAW.mid), 45, 28 + y0 + sq + flap)
    pmap(front, GLOVE, dict(G=SC_GLOVE.mid, g=SC_GLOVE.lo, c="#5a3a20", y=SC_STRAW.mid), 11, 28 + y0 + sq - flap, flip=True)
    if P.get("head", True):
        hx, hy = P.get("head_at", (25, 11))
        pmap(body, PUMPKIN, pumpkin_cmap(P.get("glow", "#fee761")), hx, hy + y0 + sq)
        if P.get("hat", True): pmap(body, SCARE_HAT, dict(H=SC_HAT.mid, p="#a22633"), hx - 1, hy - 6 + y0 + sq)
    return [back, body, front]


def scarecrow_frame(P, shadow=(32, 58, 7, 2)):
    return frame((64, 64), scarecrow_layers(P), SC_RAMPS, None, shadow)


SC_HOP = [(0, 2), (3, 0), (6, -1), (7, -2), (5, -1), (2, 0)]   # (height, squash) across the hop


def scarecrow_walk(i):
    h, sq = SC_HOP[i]
    glow = ["#fff2a0", "#fee761", "#feae34"][i % 3]
    return scarecrow_frame(dict(hop=h, squash=max(0, sq), flap=[0, -1, -2, -1, 0, 1][i], glow=glow),
                           shadow=(32, 58, 7 - h // 3, 2))


def pumpkin_alone(img, x, y, glow, a=255):
    p = new(64, 64); pmap(p, PUMPKIN, pumpkin_cmap(glow), x, y)
    p = finish([p], SC_RAMPS); img.alpha_composite(fadeout(p, 1 - a / 255) if a < 255 else p)


def scarecrow_death(i):
    if i == 0:
        return scarecrow_frame(dict(glow="#ffffff", head_at=(24, 9), flap=-3))
    body = scarecrow_frame(dict(head=False), shadow=None)
    img = new(64, 64); ground_shadow(img, 32, 58, 9, 2)
    ang = [0, 25, 65, 90, 90, 90][i]
    fallen = lay(body, ang, 58, [32, 30, 27, 24, 24, 24][i]) if ang else body
    img.alpha_composite(fallen if i < 5 else crumble(fallen, .5, 7))
    px = [25, 30, 38, 44, 46, 46][i]; py = [11, 14, 30, 44, 44, 44][i]
    glow = ["#fee761", "#feae34", "#fee761", "#feae34", "#8a3412", "#8a3412"][i]
    pumpkin_alone(img, px, py, glow)
    if i == 5:                                                       # one last wink
        put(img, px + 3, py + 6, "#fee761"); put(img, px + 4, py + 6, "#fee761")
    for k in range(3 + i * 2):                                       # straw scattering
        x = 18 + (k * 11 % 30); y = 52 + (k * 3 % 6)
        line(img, x, y, x + 2, y - 1, ["#fee79a", "#e0b04a", "#9a6a24"][k % 3])
    return img


# =================================================================== build
def anim6(S, A, key, walk, death, wms, dms, hurt):
    def add(name, frames, ms, loop):
        names = [f"{name}_{k}" for k in range(len(frames))]
        for n, im in zip(names, frames): S[n] = im
        A[name] = dict(frames=names, ms=ms, loop=loop)
    w = [walk(i) for i in range(6)]
    add(f"{key}_walk", w, wms, True)
    add(f"{key}_hurt", [hurt(w[0])], [100], False)
    add(f"{key}_death", [death(i) for i in range(6)], dms, False)
    return add


def build_elites_street(S, A, hurt=flash):
    anim6(S, A, "enemy_gutter_ghoul", ghoul_walk, ghoul_death, [110] * 6, [80, 100, 90, 120, 160, 200], hurt)
    anim6(S, A, "enemy_neon_moth", moth_walk, moth_death, [55] * 6, [70, 80, 80, 90, 160, 200], hurt)
    anim6(S, A, "enemy_smog_wraith", wraith_walk, wraith_death, [130] * 6, [120, 100, 110, 120, 200, 220], hurt)
    add = anim6(S, A, "enemy_bouncer", bouncer_walk, bouncer_death, [115] * 6, [90, 110, 100, 140, 260, 220], hurt)
    add("enemy_bouncer_plant", [bouncer_plant(0), bouncer_plant(1)], [160, 200], False)
    add("enemy_bouncer_charge", [bouncer_charge(0), bouncer_charge(1)], [80, 80], True)
    anim6(S, A, "enemy_scarecrow_elite", scarecrow_walk, scarecrow_death, [110, 110, 120, 120, 110, 110], [120, 120, 140, 160, 200, 260], hurt)
