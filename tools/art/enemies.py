"""Haunted-meadow enemies, side view (face right, flip for left).

enemy_peasant          48x44, feet at (24, 39)   walk 4, hurt 1, death 4
enemy_crow             32x32, shadow at (16, 28)  walk 4 (flap), hurt 1, death 4
enemy_wisp             32x32, shadow at (16, 28)  walk 4 (flicker), hurt 1, death 4
enemy_scarecrow_elite  64x64, feet at (32, 58)    walk 4 (hop), hurt 1, death 4
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import P, rgba, new, put, outline, line, blob, Off
from heroes import paint, thick, leg, hurt

# ------------------------------------------------------------------ RISEN PEASANT
PEA = {"y": "#c28a3a", "Y": "y1", "Z": "y2", "o": "#7a4f24",                    # straw hat
       "s": "#5d7a5e", "S": "#8fae8a", "T": "#b5cfa6", "e": "#e8f27a", "m": "#2b3a2e",  # dead skin, glowing eye
       "c": "#8a6a52", "C": "#a8856a",                                            # shirt
       "b": "#36435e", "B": "#4a5a7a", "n": "#5d6f94", "k": "#2a2238", "x": "#6e5a44"}
PEA_UP = [
    "........................",
    "........................",
    "..........yYYy..........",
    ".........yYZZYy.........",
    "......yyyYYYYYYyyy......",
    ".......ooooooooooo......",
    ".........sSSSTTS........",
    ".........sSSSSeT........",
    ".........sSSSSSS........",
    ".........ssSSmmS........",
    "..........ssSSs.........",
    "...........sSs..........",
    ".........cCCCCCc........",
    "........cbnnBBnbc.......",
    "........cbBBBBBbc.......",
    "........cbBkkBBbc.......",
    "........cbBBBBBbc.......",
    "........cbBBBBnbc.......",
    ".........bBBBBBb........",
    ".........bBxxBBb........",
    ".........bBBBBBb........",
    ".........bbbbbbb........",
]


def peasant(i, death=None):
    img = new(48, 44); v = Off(img, 12, 8)
    if death is not None: return peasant_death(death)
    walk = [((-3, 2), 1), ((0, 0), 0), ((2, -3), 1), ((0, 0), 0)][i]
    (bf, ff), drop = walk
    leg(v, 11, 11 + bf, ["#26304a", "#36435e"], foot=("#4a3626", "#33241a"))
    leg(v, 13, 13 + ff, ["#36435e", "#4a5a7a"], foot=("#5a4230", "#33241a"))
    paint(v, PEA_UP, PEA, drop)
    # pitchfork held forward (both arms reach out, zombie style)
    sway = [0, 1, 0, -1][i]
    hy = 16 + drop + sway
    line(v, 6, hy + 3, 24, hy - 1, "#7a4f24"); line(v, 6, hy + 4, 24, hy, "#4f3218")      # handle
    for t in (-2, 0, 2):                                                                 # three tines
        line(v, 24, hy - 1 + t, 28, hy - 2 + t, "s2")
    line(v, 24, hy - 3, 24, hy + 1, "s3")
    thick(v, 13, 13 + drop, 19, hy, ["#8fae8a", "#5d7a5e"])                              # front arm (rotten)
    put(v, 19, hy - 1, "#b5cfa6"); put(v, 20, hy, "#8fae8a")
    return outline(img)


def peasant_death(i):
    """topples forward and sinks into a dust puff."""
    base = peasant(1)
    ang = [15, 45, 80, 90][i]
    rot = base.rotate(-ang, center=(24, 39), resample=0)
    if i >= 2:                                                       # sink / fade
        a = rot.split()[3].point(lambda p: int(p * (0.6 if i == 2 else 0.25))); rot.putalpha(a)
    out = new(48, 44); out.alpha_composite(rot)
    for k in range(i * 3 + 2):                                       # dust
        x = 24 + (k * 7 % 17) - 4 + i; y = 39 - (k * 5 % 5)
        put(out, x, y, "#c2b49a", 200 - i * 40)
    return out


# ------------------------------------------------------------------ CROW
def shadow(img, cx, cy, rx, a=90):
    for x in range(-rx, rx + 1):
        for y in (-1, 0, 1):
            if (x / rx) ** 2 + (y / 1.6) ** 2 <= 1: put(img, cx + x, cy + y, "k", a)


def crow(i, dy=0, alpha=255):
    img = new(32, 32)
    shadow(img, 16, 28, 4)
    body = new(32, 32)
    by = 13 + [0, -1, 0, 1][i] + dy
    blob(body, 15, by, 5, 3.2, ["#5a5478", "#3a3550", "#24203a", "#15121f"])         # body
    blob(body, 20, by - 2, 2.6, 2.4, ["#5a5478", "#3a3550", "#24203a"])               # head
    put(body, 21, by - 3, "#ff4a4a"); put(body, 22, by - 3, "#ffb0b0")                 # red eye
    for k, c in ((23, "#e8c25a"), (24, "#c28a3a"), (25, "#8a5a24")): put(body, k, by - 2 + (k > 24), c)  # beak
    line(body, 8, by, 5, by - 1, "#24203a"); line(body, 8, by + 1, 5, by + 2, "#15121f")  # tail
    wing = [(-6, -5), (-2, -1), (3, 4), (-2, 0)][i]                                     # wing tip offsets
    tip = (13 + wing[0] // 2, by + wing[1])
    for j in range(3):
        line(body, 14 - j, by - 1, tip[0] - j * 2, tip[1] + (j if wing[1] < 0 else -j), ["#3a3550", "#24203a", "#15121f"][j])
    feet = 1 if i % 2 else 0
    put(body, 15, by + 3 + feet, "#c28a3a"); put(body, 16, by + 3, "#c28a3a")
    body = outline(body)
    if alpha < 255: body.putalpha(body.split()[3].point(lambda p: p * alpha // 255))
    img.alpha_composite(body)
    return img


def crow_death(i):
    img = crow(1, dy=[1, 5, 9, 12][i], alpha=[255, 230, 160, 80][i]) if i < 3 else new(32, 32)
    for k in range(3 + i * 2):                                       # loose feathers drifting
        x = 10 + (k * 9 % 13) + i; y = 10 + (k * 4 % 9) + i * 2
        put(img, x, y, "#3a3550"); put(img, x + 1, y + 1, "#24203a")
    return img


# ------------------------------------------------------------------ WILL-O'-WISP
WISP = ["#f4fff8", "#b8ffe0", "#5ef0b0", "#22b07a", "#127a5a"]


def wisp(i, scale=1.0, alpha=255):
    """a teardrop flame: round body below, tongue leaning back (it moves right)."""
    img = new(32, 32)
    shadow(img, 16, 28, 3, 60)
    f = new(32, 32)
    bob = [0, -1, -2, -1][i]
    base_y = 19 + bob                      # centre of the round body
    tip_h = [11, 12, 11, 10][i] * scale    # flame height above the body centre
    lean = [3, 4, 3, 2][i] * scale         # how far the tip trails behind
    r0 = 5 * scale
    for y in range(32):
        for x in range(32):
            dy = base_y - (y + .5)
            if dy < 0:                                  # lower half: round
                w = math.sqrt(max(0, r0 * r0 - dy * dy)); axis = 16
            else:                                       # upper half: tapering tongue
                t = dy / tip_h
                if t > 1: continue
                w = r0 * (1 - t) ** 0.8; axis = 16 - lean * t * t
                w += 0.6 * math.sin(t * 9 + i * 1.7) * (1 - t)   # flicker wobble
            d = abs(x + .5 - axis)
            if d > w: continue
            k = d / max(w, .01)
            c = 4 if k > .82 else 3 if k > .6 else 2 if k > .38 else 1 if k > .18 else 0
            if dy > tip_h * .55 and c < 2: c = 2        # no white core in the upper tongue
            put(f, x, y, WISP[c])
    put(f, 15, base_y - 1, "#0d3b2c"); put(f, 18, base_y - 1, "#0d3b2c")   # two hollow eyes
    put(f, 15, base_y, "#0d3b2c"); put(f, 18, base_y, "#0d3b2c")
    if alpha < 255: f.putalpha(f.split()[3].point(lambda p: p * alpha // 255))
    img.alpha_composite(f)
    for k in range(2):                                   # sparks
        put(img, 10 + (i * 5 + k * 9) % 12, 9 + (i * 3 + k * 7) % 10, WISP[2], 180)
    return img


def wisp_death(i):
    img = wisp(0, scale=[1.2, 0.8, 0.5, 0.2][i], alpha=[255, 220, 150, 70][i])
    for k in range(6 + i * 2):                                       # embers scattering
        a = k * 2.4; r = 3 + i * 3
        put(img, 16 + math.cos(a) * r, 14 + math.sin(a) * r, WISP[1 + k % 3], 230 - i * 50)
    return img


# ------------------------------------------------------------------ PUMPKIN SCARECROW (elite)
def scarecrow(i, tilt=0, head=True):
    img = new(64, 64); hop = [0, 4, 6, 3][i] if tilt == 0 else 0
    if tilt == 0: shadow(img, 32, 58, 7 - hop // 3, 100)
    s = new(64, 64); y0 = -hop
    # pole and the crossbar arms
    for y in range(28, 58): put(s, 31, y + y0, "#7a4f24"); put(s, 32, y + y0, "#4f3218")
    line(s, 18, 30 + y0, 46, 30 + y0, "#7a4f24"); line(s, 18, 31 + y0, 46, 31 + y0, "#4f3218")
    # ragged coat
    for y in range(26, 46):
        w = 7 + (y - 26) // 3
        for x in range(32 - w, 32 + w):
            c = "#5a3e5e" if (x + y) % 7 else "#3e2a42"
            if x in (32 - w, 32 + w - 1): c = "#2e1e32"
            if y > 41 and (x * 3 + y) % 4 == 0: continue          # torn hem
            put(s, x, y + y0, c)
    for x in (27, 36): put(s, x, 33 + y0, "#c28a3a"); put(s, x + 1, 34 + y0, "#c28a3a")  # patch stitches
    # straw bursting from sleeves and hem
    flap = [0, -1, -2, -1][i]
    for side in (-1, 1):
        for k in range(5):
            x = 32 + side * (14 + k % 3); yy = 29 + k + flap * (k % 2)
            line(s, 32 + side * 13, 30 + y0, x + side, yy + y0, ["y1", "y2", "#c28a3a"][k % 3])
    for k in range(7):
        x = 25 + k * 2; line(s, x, 44 + y0, x + (k % 3) - 1, 48 + y0 + k % 2, ["y1", "#c28a3a", "y2"][k % 3])
    if head:
        # pumpkin head with carved glowing face
        blob(s, 32, 20 + y0, 8, 6.5, ["#ffb347", "#f77622", "#c4501a", "#8a3412"])
        for x in (28, 32, 36):                                           # ribs
            for y in range(15, 26):
                if (s.getpixel((x, y + y0))[3]): put(s, x, y + y0, "#c4501a")
        put(s, 32, 12 + y0, "#4a7a2a"); put(s, 33, 11 + y0, "#3e8948"); put(s, 33, 13 + y0, "#4a7a2a")  # stem
        glow = ["#fff2a0", "#fee761", "#feae34"][i % 3]
        for x, y in ((29, 18), (30, 18), (29, 19), (35, 18), (36, 18), (36, 19)): put(s, x, y + y0, glow)   # eyes
        for x in range(28, 38):                                          # jagged grin
            put(s, x, 23 + y0 + (x % 2), glow)
        # torn hat
        for y in range(8, 13):
            w = 3 + (y - 8)
            for x in range(32 - w + 1, 32 + w - 1): put(s, x, y + y0, "#3a2a1e" if (x + y) % 5 else "#2a1e14")
        for x in range(20, 45): put(s, x, 13 + y0, "#2a1e14")
    s = outline(s)
    if tilt:                                    # fall over to the left, slide right so it stays in frame
        s = s.rotate(-tilt, center=(32, 58), resample=0, expand=False, translate=(int(24 * math.sin(math.radians(-tilt))), 0))
    img.alpha_composite(s)
    return img


def pumpkin_roll(img, i):
    px, py = [0, 44, 52, 57][i], 54
    blob(img, px, py, 4.5, 3.8, ["#ffb347", "#f77622", "#c4501a", "#8a3412"])
    glow = "#feae34" if i < 3 else "#8a3412"
    put(img, px - 1 + i % 2, py - 1, glow); put(img, px + 1 + i % 2, py - 1, glow)
    put(img, px + (i % 2), py - 4, "#4a7a2a")
    return img


def scarecrow_death(i):
    """the pole snaps, the scarecrow falls back and the pumpkin rolls off."""
    img = scarecrow(0, tilt=[-15, -50, -80, -90][i], head=i == 0)
    if i >= 1:                                                       # the pumpkin rolls away to the right
        img = pumpkin_roll(img, i)
    if i >= 2:
        a = img.split()[3].point(lambda p: int(p * (0.7 if i == 2 else 0.35))); img.putalpha(a)
    for k in range(4 + i * 3):                                       # straw scattering
        x = 20 + (k * 11 % 26); y = 50 + (k * 3 % 7)
        line(img, x, y, x + 2, y - 1, ["y1", "y2", "#c28a3a"][k % 3])
    return img


ENEMIES = {
    "enemy_peasant": (peasant, peasant_death, [180] * 4, [120, 120, 140, 200]),
    "enemy_crow": (crow, crow_death, [90] * 4, [90, 110, 130, 160]),
    "enemy_wisp": (wisp, wisp_death, [110] * 4, [70, 80, 90, 110]),
    "enemy_scarecrow_elite": (scarecrow, scarecrow_death, [120, 140, 140, 120], [140, 160, 180, 260]),
}


def build_enemies():
    sprites, anims = {}, {}
    for key, (walk, death, wms, dms) in ENEMIES.items():
        wn = [f"{key}_walk_{i}" for i in range(4)]; dn = [f"{key}_death_{i}" for i in range(4)]
        for i in range(4):
            sprites[wn[i]] = walk(i); sprites[dn[i]] = death(i)
        sprites[f"{key}_hurt_0"] = hurt(sprites[wn[0]])
        anims[f"{key}_walk"] = dict(frames=wn, ms=wms, loop=True)
        anims[f"{key}_death"] = dict(frames=dn, ms=dms, loop=False)
        anims[f"{key}_hurt"] = dict(frames=[f"{key}_hurt_0"], ms=[100], loop=False)
    return sprites, anims


if __name__ == "__main__":
    from PIL import Image
    S, _ = build_enemies()
    cols = ["walk_0", "walk_1", "walk_2", "walk_3", "hurt_0", "death_0", "death_1", "death_2", "death_3"]
    keys = list(ENEMIES)
    cw, ch = 66, 66
    sheet = Image.new("RGBA", (cw * len(cols), ch * len(keys)), (74, 120, 70, 255))
    for r, k in enumerate(keys):
        for c, col in enumerate(cols):
            im = S[f"{k}_{col}"]
            sheet.alpha_composite(im, (c * cw + (cw - im.width) // 2, r * ch + (ch - im.height)))
    sheet.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST).save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/enemies.png")
