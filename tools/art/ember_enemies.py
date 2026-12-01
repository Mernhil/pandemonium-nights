"""Ember Street (District 1) enemies, boss, boss effects and event props. Side view, facing right.

enemy_gutter_ghoul  48x44, feet (24, 39)     walk 4, hurt 1, death 4      swarm chaser
enemy_neon_moth     32x32, shadow (16, 28)   walk 4 (flap), hurt, death 4 fast flyer
enemy_smog_wraith   32x32, shadow (16, 28)   walk 4 (billow), hurt, death 4  slow floater, drops smog
enemy_bouncer       64x64, feet (32, 58)     walk 4, plant 1, charge 2, hurt, death 4   elite
boss_doorman        96x96, feet (48, 90)     idle 2, walk 4, attack_lash 3, attack_slam 3, attack_toss 3,
                                             attack_summon 3, hurt 1, death 5   (boss_doorman_p2: phase 2)
fx_telegraph_line   32x12 loop (2), segment tiled along x by code, centre-left origin
fx_rope_lash        32x12 one-shot (3), segment, centre-left origin
fx_ring_piece       12x8 loop (2): one piece of the door-slam shockwave ring
fx_smog_patch       40x20 loop (3), ground centre (20, 10)
fx_neon_laser       16x8 loop (2), segment, centre-left origin
fx_sign_sparks      now from pixelfx (tools/art/pixelfx_effects.json)
prop_sewer_grate    32x20 (nest)        prop_cursed_atm / prop_neon_chapel  32x40, ground (16, 38): idle 2, used 1
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import new, put, outline, line, blob, poly, halo
from heroes import hurt

NEON_PINK = ["#ffe0f0", "#ff5fb4", "#c22a7a"]
NEON_CYAN = ["#e0ffff", "#3fe0f0", "#1a8aa0"]


def disc(img, cx, cy, r, col, a=255):
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            if (x + .5 - cx) ** 2 + (y + .5 - cy) ** 2 <= r * r: put(img, x, y, col, a)


def fist(img, cx, cy, r, col):
    """a clenched fist: blocky with a knuckle line, a thumb and a darker underside (never a plain circle)."""
    cx, cy = int(round(cx)), int(round(cy)); w = max(3, int(r * 1.6)); h = max(3, int(r * 1.4))
    x0, y0 = cx - w // 2, cy - h // 2
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            if (x in (x0, x0 + w - 1)) and (y in (y0, y0 + h - 1)): continue      # rounded corners
            put(img, x, y, col)
    for x in range(x0 + 1, x0 + w - 1):
        put(img, x, y0 + 1, "#ff9a8a" if x % 2 else col)                         # knuckles catching light
        put(img, x, y0 + h - 1, "#4a141c")
    for k in range(1, w - 1, 2): put(img, x0 + k, y0 + 2, "#4a141c")              # finger gaps
    put(img, x0 - 1, cy, col); put(img, x0 - 1, cy + 1, "#4a141c")                # thumb


def stroke(img, x0, y0, x1, y1, w, col):
    n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
    for i in range(n + 1):
        t = i / n; disc(img, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, col)


def shadow(img, cx, cy, rx, ry=None, a=90):
    ry = ry or max(2, rx // 3)
    for y in range(-ry, ry + 1):
        for x in range(-rx, rx + 1):
            if (x / rx) ** 2 + (y / ry) ** 2 <= 1: put(img, cx + x, cy + y, "k", a)


def fade(img, k):
    """death fade: drop alpha and sink."""
    out = new(*img.size); px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a and (x * 7 + y * 13) % 10 >= int(k * 10): out.putpixel((x, min(img.height - 1, y + int(k * 6))), (r, g, b, int(a * (1 - k * .5))))
    return out


# ------------------------------------------------------------------ GUTTER GHOUL
GH_SKIN = ["#b8c2b0", "#8a9686", "#5e6a5c", "#3e4840"]
GH_SUIT = ["#4a4458", "#353042", "#24202e"]


def ghoul(i):
    W, H = 48, 44; img = new(W, H); shadow(img, 24, 39, 11, 3)
    b = new(W, H)
    bob = [0, 1, 0, 1][i]; step = [3, 0, -3, 0][i]
    # legs (bent, suit trousers)
    stroke(b, 22, 30 + bob, 22 + step, 38, 3, GH_SUIT[1]); stroke(b, 27, 30 + bob, 27 - step, 38, 3, GH_SUIT[2])
    for fx in (22 + step, 27 - step): put(b, fx + 1, 38, GH_SKIN[2]); put(b, fx + 2, 38, GH_SKIN[2])   # bare clawed feet
    # hunched torso in a torn jacket
    blob(b, 25, 24 + bob, 8, 8, GH_SUIT)
    for x, y in ((20, 28), (22, 30), (29, 27)): put(b, x, y + bob, GH_SKIN[2])                    # tears showing skin
    line(b, 27, 18 + bob, 25, 28 + bob, "#a22633")                                                # loose red tie
    put(b, 26, 19 + bob, "#e43b44")
    # head pushed forward, small horns, glowing eyes
    blob(b, 33, 16 + bob, 6, 5, GH_SKIN)
    line(b, 30, 11 + bob, 28, 8 + bob, GH_SKIN[3]); line(b, 34, 11 + bob, 35, 8 + bob, GH_SKIN[3])
    put(b, 36, 15 + bob, "#fee761"); put(b, 37, 15 + bob, "#feae34")
    for x in range(34, 39): put(b, x, 19 + bob, GH_SKIN[3])                                      # jaw line
    put(b, 36, 20 + bob, "#e8edf4"); put(b, 38, 20 + bob, "#e8edf4")                             # teeth
    # long arms reaching forward
    sw = [2, 0, -2, 0][i]
    stroke(b, 28, 22 + bob, 38, 27 + bob + sw, 2.5, GH_SUIT[1]); stroke(b, 38, 27 + bob + sw, 41, 29 + bob + sw, 2, GH_SKIN[1])
    stroke(b, 23, 22 + bob, 31, 29 + bob - sw, 2.5, GH_SUIT[2]); stroke(b, 31, 29 + bob - sw, 34, 31 + bob - sw, 2, GH_SKIN[2])
    put(b, 42, 30 + bob + sw, GH_SKIN[3]); put(b, 35, 32 + bob - sw, GH_SKIN[3])                 # claws
    img.alpha_composite(outline(b))
    return img


# ------------------------------------------------------------------ NEON MOTH
def moth(i):
    W, H = 32, 32; img = new(W, H); shadow(img, 16, 28, 5, 2, 70)
    b = new(W, H)
    lift = [0, -2, -3, -1][i]; span = [8, 5, 2, 6][i]
    for side in (-1, 1):                                             # four wings, glowing pink
        poly(b, [(16, 13 + lift), (16 + side * (span + 4), 6 + lift), (16 + side * (span + 6), 12 + lift), (16 + side * 3, 16 + lift)], NEON_PINK[2])
        poly(b, [(16, 14 + lift), (16 + side * (span + 2), 9 + lift), (16 + side * (span + 3), 12 + lift), (16 + side * 2, 15 + lift)], NEON_PINK[1])
        poly(b, [(16, 16 + lift), (16 + side * (span + 1), 19 + lift), (16 + side * 3, 20 + lift)], "#8a2a6a")
        put(b, 16 + side * (span // 2 + 3), 10 + lift, NEON_CYAN[1]); put(b, 16 + side * (span // 2 + 3), 11 + lift, NEON_CYAN[0])   # eye spots
    blob(b, 16, 15 + lift, 2, 5, ["#5a3a6a", "#3a2448", "#24162e"])                                    # body
    line(b, 15, 9 + lift, 13, 6 + lift, "#3a2448"); line(b, 17, 9 + lift, 19, 6 + lift, "#3a2448")     # antennae
    put(b, 17, 12 + lift, "#fee761")
    img.alpha_composite(halo(outline(b), NEON_PINK[1], 70))
    return img


# ------------------------------------------------------------------ SMOG WRAITH
def wraith(i):
    W, H = 32, 32; img = new(W, H); shadow(img, 16, 28, 6, 2, 60)
    b = new(W, H); rnd = random.Random(i)
    for k in range(7):                                                # billowing body of smoke
        a = k / 7 * math.tau + i * .4
        disc(b, 16 + math.cos(a) * 4, 13 + math.sin(a) * 3, 4 + (k + i) % 2, ["#6a6478", "#585266", "#4a4458"][k % 3], 230)
    disc(b, 16, 11, 5, "#7a7488", 235)
    for k in range(4):                                                # trailing wisps
        disc(b, 13 - k * 1.5 + (i % 2), 18 + k * 2, 2.5 - k * .4, "#4a4458", 200 - k * 30)
    put(b, 14, 10, "#1b1626"); put(b, 15, 10, "#1b1626"); put(b, 18, 10, "#1b1626"); put(b, 19, 10, "#1b1626")
    put(b, 14, 11, "#b4ff5a"); put(b, 18, 11, "#b4ff5a")                                             # sickly eyes
    for x in range(15, 19): put(b, x, 14, "#2a2430")                                                  # mouth
    img.alpha_composite(b)
    return img


# ------------------------------------------------------------------ BOUNCER (elite)
BO_SKIN = ["#e05a4a", "#b03a34", "#7a2228", "#4a141c"]
BO_TEE = ["#3a3a44", "#26262e", "#18181e"]


def bouncer(pose, i=0):
    W, H = 64, 64; img = new(W, H); shadow(img, 32, 58, 16, 4)
    b = new(W, H)
    lean = {"walk": 0, "plant": -2, "charge": 6}[pose]
    bob = [0, 1, 0, 1][i] if pose == "walk" else 0
    step = [4, 0, -4, 0][i] if pose == "walk" else (6 if pose == "charge" else 0)
    hx = 30 + lean                                                     # hips
    # legs (dark trousers, boots)
    stroke(b, hx - 3, 42, hx - 4 + step, 56, 6, "#22222a"); stroke(b, hx + 4, 42, hx + 5 - step, 56, 6, "#18181e")
    for fx in (hx - 4 + step, hx + 5 - step):
        for x in range(fx - 3, fx + 5): put(b, x, 57, "#0e0e12"); put(b, x, 56, "#2a2a32")
    # huge torso in a black tee, gold chain
    blob(b, hx + lean // 2, 32 + bob, 13, 12, BO_TEE)
    for x in range(hx - 6 + lean // 2, hx + 8 + lean // 2):
        put(b, x, 28 + bob + abs(x - hx - lean // 2 - 1) // 4, "#feae34")
    put(b, hx + 1 + lean // 2, 31 + bob, "#fee761")
    # head: small, horned, sunglasses
    cx, cy = hx + 4 + lean * 2, 16 + bob + (4 if pose == "charge" else 0)
    blob(b, cx, cy, 7, 6, BO_SKIN)
    stroke(b, cx - 4, cy - 4, cx - 8, cy - 11, 2.5, "#e8dcc0"); stroke(b, cx + 3, cy - 4, cx + 7, cy - 11, 2.5, "#e8dcc0")   # horns
    put(b, cx - 8, cy - 12, "#c8bca0"); put(b, cx + 7, cy - 12, "#c8bca0")
    for x in range(cx - 2, cx + 7): put(b, x, cy - 1, "#0e0e12"); put(b, x, cy, "#0e0e12")             # sunglasses
    put(b, cx + 4, cy - 1, "#6a8aa8")
    for x in range(cx, cx + 5): put(b, x, cy + 4, BO_SKIN[3])
    # arms: swinging, braced or thrown back for the charge
    if pose == "charge":
        stroke(b, hx - 4, 26, hx - 14, 34, 6, BO_SKIN[1]); stroke(b, hx + 10, 26, hx + 2, 36, 6, BO_SKIN[2])
    elif pose == "plant":
        stroke(b, hx - 8, 24, hx - 12, 40, 6, BO_SKIN[1]); stroke(b, hx + 12, 24, hx + 15, 40, 6, BO_SKIN[2])
        fist(b, hx - 12, 41, 4, BO_SKIN[2]); fist(b, hx + 15, 41, 4, BO_SKIN[3])
    else:
        sw = [3, 0, -3, 0][i]
        stroke(b, hx - 8, 24 + bob, hx - 10 - sw, 40 + bob, 6, BO_SKIN[1]); stroke(b, hx + 11, 24 + bob, hx + 13 + sw, 40 + bob, 6, BO_SKIN[2])
        fist(b, hx - 10 - sw, 41 + bob, 4, BO_SKIN[2]); fist(b, hx + 13 + sw, 41 + bob, 4, BO_SKIN[3])
    img.alpha_composite(outline(b))
    return img


# ------------------------------------------------------------------ BOSS: THE DOORMAN OF HELL
COAT = ["#8a2a40", "#6a1e32", "#4a1424", "#2e0c16"]
COAT2 = ["#a8203a", "#7a1428", "#561020", "#300810"]


def doorman(pose, i=0, p2=False):
    W, H = 96, 96; img = new(W, H); shadow(img, 48, 90, 26, 6)
    b = new(W, H)
    coat = COAT2 if p2 else COAT
    bob = {"idle": [0, 1][i % 2], "walk": [0, 2, 0, 2][i % 4]}.get(pose, 0)
    step = [6, 0, -6, 0][i % 4] if pose == "walk" else 0
    # the club door strapped on his back (behind him), its neon sign on top
    for y in range(20 + bob, 66 + bob):
        for x in range(22, 40): put(b, x, y, "#3a2418" if (x + y) % 9 else "#2a1810")
    for x in range(22, 40): put(b, x, 20 + bob, "#5a3a24"); put(b, x, 42 + bob, "#24140c")
    put(b, 36, 44 + bob, "#feae34")
    sign = NEON_PINK if not p2 else ["#ffd0a0", "#ff7a2a", "#a8401c"]
    for x in range(20, 42):
        for y in range(10 + bob, 18 + bob): put(b, x, y, "#1e1822")
    for x in range(22, 40, 2): put(b, x, 13 + bob, sign[1]); put(b, x + 1, 14 + bob, sign[1])
    if p2:
        line(b, 28, 10 + bob, 33, 18 + bob, "#0e0e12")                                                     # cracked sign
        put(b, 31, 9 + bob, "#fee761"); put(b, 34, 8 + bob, "#ffffff")
    # legs
    stroke(b, 44, 64, 42 + step, 88, 9, "#22222a"); stroke(b, 54, 64, 56 - step, 88, 9, "#18181e")
    for fx in (42 + step, 56 - step):
        for x in range(fx - 5, fx + 7): put(b, x, 89, "#0e0e12"); put(b, x, 88, "#2a2a32"); put(b, x, 87, "#2a2a32")
    # long doorman coat with gold buttons and epaulettes
    poly(b, [(36, 32 + bob), (62, 32 + bob), (66, 74 + bob), (32, 74 + bob)], coat[1])
    poly(b, [(36, 32 + bob), (44, 32 + bob), (40, 74 + bob), (32, 74 + bob)], coat[2])
    poly(b, [(56, 32 + bob), (62, 32 + bob), (66, 74 + bob), (60, 74 + bob)], coat[0])
    for x in range(32, 67): put(b, x, 74 + bob, coat[3]); put(b, x, 73 + bob, "#feae34" if x % 3 == 0 else coat[2])
    for y in range(38, 70, 7): put(b, 51, y + bob, "#fee761"); put(b, 51, y + bob + 1, "#c27a1a")
    for x in range(34, 42): put(b, x, 31 + bob, "#feae34"); put(b, x + 22, 31 + bob, "#feae34")
    if p2:
        for (x, y) in ((40, 60), (58, 50), (44, 70)):                                                        # torn, glowing seams
            line(b, x, y + bob, x + 4, y + 3 + bob, "#ff7a2a")
    # head: big, horned, doorman cap, glowing eyes
    hx, hy = 52, 22 + bob
    if pose == "attack_slam" and i == 1: hy -= 4
    blob(b, hx, hy, 10, 9, ["#e05a4a", "#b03a34", "#7a2228", "#4a141c"])
    for x in range(hx - 11, hx + 11): put(b, x, hy - 7, "#1e1822"); put(b, x, hy - 8, "#2a2430")             # cap
    for x in range(hx - 8, hx + 9):
        for y in range(hy - 14, hy - 8): put(b, x, y, coat[1] if y > hy - 13 else coat[0])
    for x in range(hx - 3, hx + 4): put(b, x, hy - 11, "#feae34")                                            # cap badge
    stroke(b, hx - 7, hy - 12, hx - 13, hy - 22, 3, "#e8dcc0"); stroke(b, hx + 7, hy - 12, hx + 12, hy - 22, 3, "#e8dcc0")
    for x in range(hx, hx + 9): put(b, x, hy - 4, "#4a141c")                       # heavy brow
    put(b, hx + 9, hy + 1, "#7a2228"); put(b, hx + 10, hy + 1, "#7a2228")          # nose
    for x in range(hx - 6, hx + 8):                                                 # dark beard under the jaw
        for y in range(hy + 6, hy + 10 - abs(x - hx) // 4): put(b, x, y, "#2e0c16" if (x + y) % 3 else "#4a141c")
    eye = "#fee761" if not p2 else "#ffffff"
    for ex in (hx + 1, hx + 6): put(b, ex, hy - 2, eye); put(b, ex + 1, hy - 2, eye)
    for x in range(hx - 1, hx + 9): put(b, x, hy + 4, "#4a141c")
    put(b, hx + 2, hy + 5, "#e8edf4"); put(b, hx + 6, hy + 5, "#e8edf4")
    # arms per pose; the velvet rope in the right hand
    rope = ["#a8203a", "#7a1428"]
    if pose == "attack_lash":
        a = [-1.9, -0.6, 0.25][i]
        ex, ey = 60 + math.cos(a) * 16, 38 + bob + math.sin(a) * 16
        stroke(b, 60, 36 + bob, ex, ey, 7, coat[0]); fist(b, ex, ey, 4, "#b03a34")
        rx, ry = ex + math.cos(a) * 22, ey + math.sin(a) * 22
        stroke(b, ex, ey, rx, ry, 2, rope[0])
        stroke(b, 40, 36 + bob, 36, 56 + bob, 7, coat[2]); fist(b, 36, 58 + bob, 4, "#7a2228")
    elif pose == "attack_slam":
        up = [10, 26, 0][i]
        for sx in (40, 62):
            stroke(b, sx, 36 + bob, sx + (4 if sx > 50 else -4), 36 - up + bob + (24 if i == 2 else 0), 7, coat[1])
            fist(b, sx + (4 if sx > 50 else -4), 36 - up + bob + (24 if i == 2 else 0), 5, "#b03a34")
    elif pose == "attack_toss":
        a = [(-2.4), (-1.6), (-0.2)][i]
        ex, ey = 58 + math.cos(a) * 18, 36 + bob + math.sin(a) * 18
        stroke(b, 58, 36 + bob, ex, ey, 7, coat[0]); fist(b, ex, ey, 5, "#b03a34")
        if i < 2:                                                       # a car held overhead
            for y in range(int(ey) - 14, int(ey) - 4):
                for x in range(int(ex) - 14, int(ex) + 14): put(b, x, y, "#3a5a8a" if y > int(ey) - 10 else "#6a8aa8")
        stroke(b, 40, 36 + bob, 36, 56 + bob, 7, coat[2]); fist(b, 36, 58 + bob, 4, "#7a2228")
    elif pose == "attack_summon":
        up = [6, 14, 18][i]
        stroke(b, 62, 36 + bob, 72, 30 - up + bob, 7, coat[0]); fist(b, 72, 30 - up + bob, 5, "#b03a34")
        for k in range(i + 1): put(b, 74 + k * 2, 24 - up + bob - k, "#fee761")                             # snapping fingers
        stroke(b, 40, 36 + bob, 36, 56 + bob, 7, coat[2]); fist(b, 36, 58 + bob, 4, "#7a2228")
    else:
        sw = [2, 0, -2, 0][i % 4] if pose == "walk" else 0
        stroke(b, 62, 36 + bob, 66 + sw, 58 + bob, 7, coat[0]); fist(b, 66 + sw, 60 + bob, 5, "#b03a34")
        stroke(b, 40, 36 + bob, 36 - sw, 56 + bob, 7, coat[2]); fist(b, 36 - sw, 58 + bob, 4, "#7a2228")
        for k in range(6): put(b, 66 + sw + (k % 2), 64 + bob + k * 3, rope[k % 2]); put(b, 67 + sw, 65 + bob + k * 3, rope[1])   # coiled rope hanging
    img.alpha_composite(outline(b))
    return img


def doorman_death(i, p2):
    base = doorman("idle", 0, p2)
    return fade(base, (i + 1) / 6)


# ------------------------------------------------------------------ effects
def telegraph_line(f):
    img = new(32, 12)
    for x in range(32):
        for y in range(2, 10):
            edge = y in (2, 9)
            put(img, x, y, "#ff3b4a", 200 if edge else (90 if (x + f * 4) % 8 < 4 else 55))
    return img


def rope_lash(f):
    img = new(32, 12)
    for x in range(32):
        y = 6 + int(round(math.sin(x * .5 + f * 1.5) * (3 - f)))
        put(img, x, y, "#a8203a"); put(img, x, y + 1, "#7a1428")
        if (x + f) % 5 == 0: put(img, x, y - 1, "#fee761")
    if f < 2:
        for x in range(0, 32, 3): put(img, x, 2 + f * 3, "#ffe0f0", 160)
    return img


def ring_piece(f):
    img = new(12, 8)
    for x in range(12):
        y = 3 + int(round(abs(x - 5.5) / 5.5 * 1.5))
        put(img, x, y, NEON_PINK[1]); put(img, x, y + 1, NEON_PINK[2])
        if (x + f * 3) % 4 == 0: put(img, x, y - 1, NEON_PINK[0])
    return img


def smog_patch(f):
    img = new(40, 20); rnd = random.Random(3)
    for k in range(9):
        cx = 6 + k * 3.6 + math.sin(f + k) * 1.2; cy = 10 + math.cos(f * .8 + k * 1.7) * 2
        r = 3.5 + (k * 5) % 3
        disc(img, cx, cy, r, ["#5a5468", "#4a4458", "#6a6478"][k % 3], 150)
    for k in range(3): put(img, 10 + k * 9 + f, 8 + k % 2, "#b4ff5a", 140)
    return img


def neon_laser(f):
    img = new(16, 8)
    for x in range(16):
        w = 2 + (1 if (x + f * 3) % 6 < 3 else 0)
        for y in range(4 - w, 4 + w): put(img, x, y, NEON_PINK[0] if abs(y - 4) < w - 1 else NEON_PINK[1], 230)
    return img


def sign_sparks(f):
    img = new(32, 32); rnd = random.Random(5)
    for k in range(14):
        a = rnd.random() * math.tau; d = (f + 1) * rnd.uniform(2, 3.2)
        x, y = 16 + math.cos(a) * d, 16 + math.sin(a) * d + f * 1.5
        put(img, x, y, rnd.choice(["#ffffff", "#fee761", "#ff5fb4"]), 255 - f * 40)
    return img


# ------------------------------------------------------------------ event props
def sewer_grate():
    img = new(32, 20)
    blob(img, 16, 11, 14, 7, ["#4a4c58", "#3a3c46", "#24262c"])
    for x in range(6, 27, 3): line(img, x, 7, x, 15, "#141418")
    for k in range(4): put(img, 10 + k * 4, 11, "#b4ff5a", 160)                    # something glowing below
    return outline(img)


def cursed_atm(state, f=0):
    img = new(32, 40); shadow(img, 16, 37, 11, 2)
    b = new(32, 40)
    for y in range(6, 38):
        for x in range(6, 26): put(b, x, y, "#4a4652" if x < 22 else "#34303c")
    for y in range(9, 19):
        for x in range(9, 23):
            on = state == "idle"
            put(b, x, y, ("#a8203a" if (y + f) % 3 else "#e43b44") if on else "#1b1626")
    if state == "idle":
        for x in range(12, 20): put(b, x, 13, "#ffd6d0")                         # a grinning glyph on the screen
        put(b, 12, 11, "#ffd6d0"); put(b, 19, 11, "#ffd6d0")
    for y in range(22, 30):
        for x in range(10, 22, 3): put(b, x, y, "#6c7280" if y % 2 else "#2e323c")  # keypad
    for x in range(10, 22): put(b, x, 32, "#141418")                               # card slot
    for k in range(3): put(b, 8 + k * 7, 4 + k % 2, "#e43b44" if state == "idle" else "#4a2a30")   # devil horns on top
    img.alpha_composite(outline(b))
    return img


def neon_chapel(state, f=0):
    img = new(32, 40); shadow(img, 16, 37, 12, 2)
    b = new(32, 40)
    poly(b, [(6, 38), (6, 16), (16, 6), (26, 16), (26, 38)], "#3a3448")
    poly(b, [(6, 38), (6, 16), (16, 6), (16, 38)], "#2e2a3a")
    for y in range(26, 38):
        for x in range(12, 21): put(b, x, y, "#1b1626")
    on = state == "idle"
    cols = NEON_CYAN if on else ["#3a5a60", "#2a4a50", "#1a3a40"]
    for y in range(10, 22): put(b, 16, y, cols[1])                                    # neon cross
    for x in range(12, 21): put(b, x, 14, cols[1])
    if on:
        for y in range(10, 22, 3 - f % 2): put(b, 16, y, cols[0])
    for x in (8, 23): put(b, x, 24, NEON_PINK[1] if on else "#4a2a40")
    img.alpha_composite(outline(b))
    return img


def build_ember_enemies():
    S, A = {}, {}

    def anim(key, frames, ms, loop=True):
        names = [f"{key}_{k}" for k in range(len(frames))]
        for n, im in zip(names, frames): S[n] = im
        A[key] = dict(frames=names, ms=ms, loop=loop)

    for key, fn, dfn, wms in (("enemy_gutter_ghoul", ghoul, None, [140] * 4), ("enemy_neon_moth", moth, None, [70] * 4),
                              ("enemy_smog_wraith", wraith, None, [160] * 4)):
        walk = [fn(i) for i in range(4)]
        anim(f"{key}_walk", walk, wms)
        anim(f"{key}_hurt", [hurt(walk[0])], [100], False)
        anim(f"{key}_death", [fade(walk[0], (k + 1) / 5) for k in range(4)], [90] * 4, False)
    walk = [bouncer("walk", i) for i in range(4)]
    anim("enemy_bouncer_walk", walk, [150] * 4)
    anim("enemy_bouncer_plant", [bouncer("plant")], [100], False)
    anim("enemy_bouncer_charge", [bouncer("charge", 0), bouncer("charge", 1)], [80, 80])
    anim("enemy_bouncer_hurt", [hurt(walk[0])], [100], False)
    anim("enemy_bouncer_death", [fade(walk[0], (k + 1) / 5) for k in range(4)], [110] * 4, False)
    for key, p2 in (("boss_doorman", False), ("boss_doorman_p2", True)):
        anim(f"{key}_idle", [doorman("idle", i, p2) for i in range(2)], [400, 400])
        anim(f"{key}_walk", [doorman("walk", i, p2) for i in range(4)], [160] * 4)
        for atk in ("attack_lash", "attack_slam", "attack_toss", "attack_summon"):
            anim(f"{key}_{atk}", [doorman(atk, i, p2) for i in range(3)], [200, 160, 260], False)
        anim(f"{key}_hurt", [hurt(doorman("idle", 0, p2))], [100], False)
        anim(f"{key}_death", [doorman_death(k, p2) for k in range(5)], [140] * 5, False)
    anim("fx_telegraph_line", [telegraph_line(f) for f in range(2)], [120, 120])
    anim("fx_rope_lash", [rope_lash(f) for f in range(3)], [60, 60, 90], False)
    anim("fx_ring_piece", [ring_piece(f) for f in range(2)], [80, 80])
    anim("fx_smog_patch", [smog_patch(f) for f in range(3)], [200] * 3)
    anim("fx_neon_laser", [neon_laser(f) for f in range(2)], [70, 70])
    S["prop_sewer_grate"] = sewer_grate()
    for key, fn in (("prop_cursed_atm", cursed_atm), ("prop_neon_chapel", neon_chapel)):
        anim(f"{key}_idle", [fn("idle", 0), fn("idle", 1)], [300, 300])
        anim(f"{key}_used", [fn("used")], [100])
    return S, A


if __name__ == "__main__":
    from PIL import Image
    S, A = build_ember_enemies()
    rows = [["enemy_gutter_ghoul_walk_0", "enemy_gutter_ghoul_walk_1", "enemy_gutter_ghoul_walk_2", "enemy_neon_moth_walk_0",
             "enemy_neon_moth_walk_2", "enemy_smog_wraith_walk_0", "enemy_smog_wraith_walk_1", "prop_sewer_grate", "prop_cursed_atm_idle_0", "prop_neon_chapel_idle_0"],
            ["enemy_bouncer_walk_0", "enemy_bouncer_walk_1", "enemy_bouncer_plant_0", "enemy_bouncer_charge_0", "enemy_bouncer_death_1"],
            ["boss_doorman_idle_0", "boss_doorman_walk_1", "boss_doorman_attack_lash_2", "boss_doorman_attack_slam_1", "boss_doorman_attack_toss_1"],
            ["boss_doorman_attack_summon_2", "boss_doorman_p2_idle_0", "boss_doorman_p2_attack_lash_1", "fx_telegraph_line_0", "fx_rope_lash_0",
             "fx_ring_piece_0", "fx_smog_patch_0", "fx_neon_laser_0", "fx_sign_sparks_2"]]
    sheet = Image.new("RGBA", (640, 360), (40, 40, 52, 255))
    y = 4
    for r in rows:
        x = 4; h = max(S[k].height for k in r)
        for k in r:
            sheet.alpha_composite(S[k], (x, y + h - S[k].height)); x += S[k].width + 6
        y += h + 6
    sheet.resize((1280, 720), Image.NEAREST).save(sys.argv[1] if len(sys.argv) > 1 else "ember_enemies.png")
    print("saved")
