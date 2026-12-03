"""Hub art: the big pseudo-3D slot-machine menu and the hero slot machine.

hub_machine        drawn here 200x240, but replaced by the PixelLab machine (tools/art/pixellab/hub_machine, 200x240,
                   reel window at x 58..126, y 72..123). idle (2), pull (5, lever down and back), jackpot (4).
                   The reel window at x 56..143, y 72..175 (88x104) is transparent: put the reel
                   (option icons scrolling vertically) BEHIND the machine sprite, then hub_reel_glass on top.
hub_reel_glass     88x104, glass shine + the selection band (middle row y 36..67).
hub_option_<id>    32x32 reel symbols: play, tree, buffs, heroes, hero_slot, settings, quit.
hero_machine       96x112. idle (2), spin (3), win (4), lose (3). Reel window x 30..65, y 38..61 transparent.
icon_hero_fragment 16x16.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import P, rgba, new, put, outline, line, blob, poly
from hud import ICONS as BOON_ICONS, icon as boon_icon

GOLD = ["#fff2a0", "#fee761", "#feae34", "#c27a1a", "#7a4a10"]
WOOD = ["#a8754a", "#7a4f24", "#5a3a18", "#3a2410"]
RED = ["#ff7a7a", "#e43b44", "#a22633", "#6a1420"]


def rect(img, x0, y0, x1, y1, col, a=255):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1): put(img, x, y, col, a)


# Neon casino look (2 Dec 2026): black lacquer cabinet, pink and dark-red neon tubes, chrome trim.
CAB = ["#4a3858", "#2a1e36", "#1c1426", "#100a18"]
NEON = ["#ffe6f6", "#ff8ad0", "#ff3fa4", "#9a2468", "#4c1036"]
NRED = ["#ffb0b0", "#ff3b4a", "#a01830", "#4a0a18"]
CYAN = ["#e0ffff", "#3fe0f0", "#1a7a90"]


def neon_tube(img, pts, cols, glow_a=70):
    """A neon tube along a polyline: a soft glow two pixels round it, then the bright core."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for k in range(n):
            x = round(x0 + (x1 - x0) * k / max(n - 1, 1)); y = round(y0 + (y1 - y0) * k / max(n - 1, 1))
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    if abs(dx) + abs(dy) >= 2: put(img, x + dx, y + dy, cols[2], glow_a)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        line(img, x0, y0, x1, y1, cols[1])
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if abs(x1 - x0) >= abs(y1 - y0): line(img, x0, y0 - 1 if y0 > 0 else y0, x1, y1 - 1 if y1 > 0 else y1, cols[0])


def machine(state, f):
    W, H = 200, 240; img = new(W, H)
    WOOD, GOLD, RED = CAB, NEON, NRED
    # side face (pseudo-3D depth on the right), drawn first
    for y in range(40, 226):
        for x in range(160, 178):
            dy = (x - 160) * .45
            if y - dy < 40 + (x - 160) * .2 or y > 225 - (x - 160) * .35: continue
            put(img, x, y - dy + 8, WOOD[2] if (x + y) % 9 else WOOD[3])
    # cabinet body
    rect(img, 22, 60, 160, 226, WOOD[1])
    for y in range(60, 227, 6): rect(img, 22, y, 160, y, WOOD[2])                   # planks
    rect(img, 22, 60, 25, 226, WOOD[0]); rect(img, 157, 60, 160, 226, WOOD[3])
    # gold trim frame
    for x in range(22, 161): put(img, x, 60, GOLD[1]); put(img, x, 61, GOLD[2]); put(img, x, 226, GOLD[3])
    # arched marquee on top
    for y in range(8, 61):
        for x in range(30, 153):
            dx = (x - 91.5) / 61.5; dy = (y - 60) / 52
            if dx * dx + dy * dy <= 1:
                rim = dx * dx + dy * dy > .8
                put(img, x, y, "#1a0e24" if not rim else GOLD[2])
    for y in range(20, 52):                                                           # sign panel
        for x in range(54, 130):
            put(img, x, y, "#2a1430" if 22 < y < 50 and 56 < x < 128 else GOLD[3])
    for i, x in enumerate(range(60, 125, 8)):                                          # marquee stars (letters go here in UI)
        on = (state == "jackpot" and (i + f) % 2 == 0) or (state == "idle" and (i + f) % 3 == 0) or (state == "pull" and i == f)
        cx, cy = x + 2, 36
        for a, b in ((0, 0), (1, 0), (0, 1), (1, 1), (-1, 0), (2, 1), (0, -1), (1, 2)): put(img, cx + a, cy + b, "w" if on else GOLD[1])
    for k in range(18):                                                               # bulbs around the arch
        a = math.pi + k / 17 * math.pi; x = 91.5 + math.cos(a) * 58; y = 60 + math.sin(a) * 49
        on = (k + f) % 2 == 0 if state != "pull" else k % 4 == f % 4
        bulb = (GOLD if k % 3 else CYAN + [CYAN[2]])
        blob(img, x, y, 2.2, 2.2, ["w", bulb[0], bulb[1]] if on else [bulb[2], GOLD[3], GOLD[4]])
    # reel bezel and transparent window
    rect(img, 50, 66, 149, 181, GOLD[3]); rect(img, 52, 68, 147, 179, GOLD[1]); rect(img, 54, 70, 145, 177, "#1b1626")
    for y in range(72, 176):
        for x in range(56, 144): img.putpixel((x, y), (0, 0, 0, 0))
    for side in (48, 150):                                                            # selector arrows beside the middle row
        for k in range(5):
            xs = side - k if side == 48 else side + k
            for yy in range(124 - (4 - k), 124 + (4 - k) + 1): put(img, xs + (2 if side == 48 else -2), yy, RED[1] if k else "w")
    # coin tray and slot
    rect(img, 50, 196, 133, 214, WOOD[3]); rect(img, 52, 198, 131, 202, "k"); rect(img, 52, 203, 131, 212, GOLD[3])
    for k in range(6): put(img, 58 + k * 12, 206 - (k % 2), GOLD[1]); put(img, 59 + k * 12, 206 - (k % 2), GOLD[0])
    # base
    rect(img, 16, 226, 166, 236, WOOD[3]); rect(img, 16, 226, 166, 227, GOLD[2])
    # neon tubes: pink up the left edge and round the top, dark red down the right, flicker per frame
    lit = not (state == "idle" and f == 1)
    neon_tube(img, [(24, 224), (24, 63), (158, 63)], GOLD if lit else [GOLD[2], GOLD[3], GOLD[4]])
    neon_tube(img, [(158, 66), (158, 224)], RED, 60)
    for k, x0 in enumerate((60, 84, 108)):                                         # 777 in neon over the tray
        col = (GOLD if (state != "pull" or k <= f) else [GOLD[3], GOLD[4], GOLD[4]])
        neon_tube(img, [(x0, 184), (x0 + 12, 184), (x0 + 5, 194)], col, 50)
    # lever on the side face: pivot at (176, 120)
    # the lever swings toward the viewer: 0 deg = up, 90 = pointing at the camera, 160 = down
    th = {"idle": [10, 10], "jackpot": [10] * 4, "pull": [10, 70, 150, 110, 40]}[state][f]
    r = math.radians(th); L = 58
    tip = (178 + 6 * math.sin(r), 120 - L * math.cos(r))
    near = math.sin(r)                                        # 0..1, how close the ball is to the camera
    if th < 90:
        for k in range(3): line(img, 177 + k - 1, 120, tip[0] + k - 1, tip[1], ["s0", "s1", "s3"][k])
    rect(img, 172, 114, 182, 128, GOLD[3]); rect(img, 173, 115, 181, 127, GOLD[2])
    if th >= 90:
        for k in range(3): line(img, 177 + k - 1, 120, tip[0] + k - 1, tip[1], ["s0", "s1", "s3"][k])
    rb = 6.5 * (1 + .45 * near)
    blob(img, tip[0], tip[1], rb, rb, RED, light=(-.6, -.8))
    put(img, tip[0] - 2, tip[1] - 3, "w")
    if state == "jackpot":                                                             # coins spilling from the tray
        for k in range(4 + f * 3):
            x = 56 + (k * 13) % 72; y = 214 + (k * 5 + f * 3) % 12
            blob(img, x, y, 2.4, 1.8, [GOLD[0], GOLD[2]])
    return outline(img)


def reel_glass():
    img = new(88, 104); GOLD = NEON
    for y in range(104):
        for x in range(88):
            if 36 <= y <= 67: continue
            put(img, x, y, "#1b1626", 110)                               # dims rows above/below the selection
    for y in range(34, 70):
        if y in (34, 35, 68, 69):
            for x in range(88): put(img, x, y, GOLD[1] if y in (35, 68) else GOLD[3])
    for k in range(10): put(img, 6 + k, 3 + k, "w", 70); put(img, 7 + k, 3 + k, "w", 40)   # shine
    return img


def option(kind):
    img = new(32, 32)
    if kind == "play":                                       # crossed sword over a portal
        for y in range(32):
            for x in range(32):
                d = ((x + .5 - 16) / 12) ** 2 + ((y + .5 - 17) / 14) ** 2
                if d <= 1: put(img, x, y, "#2a1448" if d < .7 else "#8b4a9c" if d < .88 else "#c86bff")
        for k in range(18): put(img, 8 + k, 25 - k, "s0"); put(img, 9 + k, 25 - k, "s2")
        for k in range(-3, 4): put(img, 11 + k, 22 + k, GOLD[2])
    elif kind == "tree":
        for y in range(16, 29): put(img, 15, y, WOOD[1]); put(img, 16, y, WOOD[2])
        line(img, 15, 20, 9, 14, WOOD[1]); line(img, 16, 19, 23, 12, WOOD[1])
        for cx, cy, c in ((9, 11, "b1"), (23, 10, "y1"), (16, 7, "#7dff9a")):
            blob(img, cx, cy, 4.2, 4.2, ["w", c, "s3"])
    elif kind == "buffs":                                     # coin sack
        blob(img, 16, 19, 10, 9, ["#c9a26b", "#a8824f", "#7d5c34", "#57401f"])
        for x in range(12, 21): put(img, x, 10, "#57401f")
        for k in range(3): blob(img, 9 + k * 7, 27, 3, 2, [GOLD[0], GOLD[2]])
        put(img, 15, 18, GOLD[1]); put(img, 16, 18, GOLD[1]); put(img, 16, 19, GOLD[2])
    elif kind == "heroes":                                    # knight helmet
        for y in range(6, 26):
            w = 9 if y > 10 else 9 - (11 - y)
            for x in range(16 - w, 16 + w): put(img, x, y, "s0" if x < 14 else "s1" if x < 20 else "s2")
        for x in range(10, 23): put(img, x, 15, "k"); put(img, x, 16, "s3")
        for y in range(2, 8): put(img, 16, y, RED[1]); put(img, 17, y + 1, RED[2])
        for x in range(9, 24): put(img, x, 26, GOLD[2])
    elif kind == "hero_slot":                                 # boss coin with a skull
        blob(img, 16, 16, 12, 12, ["#f5a3c7", "#b55088", "#68386c"])
        blob(img, 16, 14, 5, 4.5, ["w", "s0", "s1"])
        for x, y in ((14, 14), (18, 14)): put(img, x, y, "k"); put(img, x, y + 1, "k")
        for x in range(13, 20, 2): put(img, x, 19, "s0")
    elif kind == "settings":                                  # gear
        for k in range(8):
            a = k / 8 * 6.28; rect(img, int(16 + math.cos(a) * 11) - 2, int(16 + math.sin(a) * 11) - 2, int(16 + math.cos(a) * 11) + 1, int(16 + math.sin(a) * 11) + 1, "s2")
        blob(img, 16, 16, 9, 9, ["s0", "s1", "s2", "s3"]); blob(img, 16, 16, 3.5, 3.5, ["#1b1626"])
    elif kind == "quit":                                      # wooden door
        rect(img, 8, 4, 23, 28, WOOD[1])
        for x in (11, 15, 19): line(img, x, 5, x, 27, WOOD[2])
        rect(img, 8, 4, 23, 5, WOOD[3]); put(img, 21, 17, GOLD[1]); put(img, 21, 18, GOLD[2])
    return outline(img)


OPTIONS = ["play", "tree", "buffs", "heroes", "hero_slot", "settings", "quit"]


def hero_machine(state, f):
    img = new(96, 112); PUR = ["#c86bff", "#8b4a9c", "#68386c", "#3c2147", "#24142c"]
    rect(img, 14, 26, 81, 104, PUR[2]); rect(img, 14, 26, 16, 104, PUR[1]); rect(img, 79, 26, 81, 104, PUR[3])
    for y in range(4, 27):                                   # skull crest
        for x in range(28, 68):
            d = ((x + .5 - 48) / 20) ** 2 + ((y + .5 - 26) / 22) ** 2
            if d <= 1: put(img, x, y, "s0" if d < .8 else "s2")
    for x, y in ((38, 12), (52, 12)):
        rect(img, x, y, x + 5, y + 6, "#1b1626")
        glow = {"win": "#7dff9a", "lose": "r2", "spin": "#c86bff", "idle": "#c86bff"}[state]
        if state != "idle" or f == 0: rect(img, x + 2, y + 2, x + 3, y + 4, glow)
    rect(img, 47, 19, 48, 21, "#1b1626")
    for x in range(39, 58): put(img, x, 23, "#1b1626")
    for x in range(40, 57, 3): rect(img, x, 24, x + 1, 26, "s0")
    rect(img, 26, 34, 69, 65, GOLD[3]); rect(img, 28, 36, 67, 63, "#1b1626")
    for y in range(38, 62):
        for x in range(30, 66): img.putpixel((x, y), (0, 0, 0, 0))
    if state == "spin":                                      # blur streaks drawn over the window
        for y in range(38, 62, 3): rect(img, 30, y, 65, y, "s2", 90 + (y + f * 5) % 9 * 10)
    rect(img, 30, 74, 65, 84, "#1b1626"); rect(img, 44, 77, 51, 80, PUR[0] if state != "lose" else PUR[3])   # coin slot
    rect(img, 10, 104, 85, 110, PUR[4]); rect(img, 10, 104, 85, 104, GOLD[3])
    th = {"idle": [10, 10], "spin": [80, 150, 60], "win": [10] * 4, "lose": [10] * 3}[state][f]
    r = math.radians(th); tip = (86 + 3 * math.sin(r), 60 - 26 * math.cos(r))
    line(img, 85, 60, tip[0], tip[1], "s1"); line(img, 86, 60, tip[0] + 1, tip[1], "s3")
    rb = 4 * (1 + .45 * math.sin(r))
    blob(img, tip[0], tip[1], rb, rb, ["#c86bff", "#8b4a9c", "#3c2147"])
    if state == "win":
        for k in range(6 + f * 2):
            a = k / (6 + f * 2) * 6.28 + f; rr = 30 + f * 6
            put(img, 48 + math.cos(a) * rr * .8, 50 + math.sin(a) * rr * .6, ["w", "#7dff9a", "y2"][k % 3])
    if state == "lose" and f >= 1:                           # a fragment pops out of the tray
        fr = fragment(); img.alpha_composite(fr, (40, 86 - f * 4))
    return outline(img)


def fragment():
    img = new(16, 16)
    poly(img, [(3, 10), (6, 3), (12, 2), (13, 8), (9, 13), (5, 13)], "#8b4a9c")
    poly(img, [(6, 4), (11, 3), (12, 7), (8, 7)], "#c86bff")
    put(img, 8, 5, "w"); line(img, 5, 11, 10, 6, "#3c2147")
    return outline(img)


def build_hub():
    S, A = {}, {}
    for state, n, ms, loop in (("idle", 2, [500, 500], True), ("pull", 5, [50, 60, 80, 70, 90], False), ("jackpot", 4, [120] * 4, True)):
        names = []
        for f in range(n): nm = f"hub_machine_{state}_{f}"; S[nm] = machine(state, f); names.append(nm)
        A[f"hub_machine_{state}"] = dict(frames=names, ms=ms, loop=loop)
    for state, n, ms, loop in (("idle", 2, [600, 600], True), ("spin", 3, [70] * 3, True), ("win", 4, [120] * 4, True), ("lose", 3, [120, 140, 400], False)):
        names = []
        for f in range(n): nm = f"hero_machine_{state}_{f}"; S[nm] = hero_machine(state, f); names.append(nm)
        A[f"hero_machine_{state}"] = dict(frames=names, ms=ms, loop=loop)
    S["hub_reel_glass"] = reel_glass()
    for o in OPTIONS: S[f"hub_option_{o}"] = option(o)
    S["icon_hero_fragment"] = fragment()
    return S, A


if __name__ == "__main__":
    from PIL import Image
    S, A = build_hub()
    bg = Image.new("RGBA", (640, 250), (34, 30, 44, 255))
    for i, (st, f) in enumerate((("idle", 0), ("pull", 2), ("jackpot", 1))):
        x = i * 210
        reel = new(88, 104)
        for k, o in enumerate(("tree", "play", "buffs")): reel.alpha_composite(S[f"hub_option_{o}"], (28, 2 + k * 34))
        bg.alpha_composite(reel, (x + 56, 72 + 4)); bg.alpha_composite(S[f"hub_machine_{st}_{f}"], (x, 4))
        bg.alpha_composite(S["hub_reel_glass"], (x + 56, 76))
    small = Image.new("RGBA", (420, 130), (34, 30, 44, 255))
    for i, (st, f) in enumerate((("idle", 0), ("spin", 1), ("win", 2), ("lose", 2))): small.alpha_composite(S[f"hero_machine_{st}_{f}"], (i * 100, 8))
    for j, o in enumerate(OPTIONS): small.alpha_composite(S[f"hub_option_{o}"], (0 + j * 34, 0)) if False else None
    out = Image.new("RGBA", (640, 400), (34, 30, 44, 255)); out.alpha_composite(bg, (0, 0)); out.alpha_composite(small, (0, 252))
    for j, o in enumerate(OPTIONS): out.alpha_composite(S[f"hub_option_{o}"], (410 + (j % 4) * 36, 262 + (j // 4) * 36))
    out.alpha_composite(S["icon_hero_fragment"], (560, 340))
    out.resize((out.width * 2, out.height * 2), Image.NEAREST).save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/hub.png")
