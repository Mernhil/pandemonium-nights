"""Map events: POI markers, cursed altar, shrine, field slot, nest awakening, elite modifier auras.

poi_arrow             10x10 chevron pointing right; rotate it toward the event, place it next to the icon
poi_icon_<type>       14x14 upright badge (2 frames, pulsing): nest, elite_arena, cursed_altar, shrine
prop_cursed_altar     32x40, ground (16, 38): idle (4 loop), used (1)
prop_shrine           32x40, ground (16, 38): idle (4 loop), used (1)
field_slot            same layout as the boon slot: drop 40x80 (ground (20, 76)); idle/spin/jackpot/used 40x48
fx_nest_awaken        64x32 one-shot (7 frames), ground centre (32, 22)
fx_elite_<modifier>   16x16 loop (4) above the elite's head: swift, armored, splits, summoner, burning
"""
import colorsys, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import P, rgba, new, put, outline, line, blob, poly
from decor import ground_shadow, STONE, MOSS
from tiers import slot_machine
from hud import slot_drop

# ---------------------------------------------------------------- POI markers
def poi_arrow():
    img = new(10, 10)
    for k in range(5):                                          # widest at the back, tip at the right
        for y in range(1 + k, 9 - k): put(img, 2 + k, y, "s0" if k < 2 else "w")
    return outline(img)


BADGE = {"nest": ("#8b4a9c", "#c86bff"), "elite_arena": ("r3", "r1"), "cursed_altar": ("#6a1420", "r2"), "shrine": ("b3", "b1")}


def poi_icon(kind, f):
    img = new(14, 14); dark, light = BADGE[kind]
    blob(img, 7, 7, 6.2 + (.5 if f else 0), 6.2 + (.5 if f else 0), [light if f else dark, dark, "#1b1626"])
    blob(img, 7, 7, 5, 5, ["#2a2438"])
    if kind == "nest":                                                 # egg in twigs
        blob(img, 7, 6, 2.2, 2.8, ["w", "#d8cfb4"])
        for x in range(3, 12): put(img, x, 9 + (x % 2), "#8a5a3c")
    elif kind == "elite_arena":                                         # crossed swords
        for k in range(7): put(img, 4 + k, 4 + k, "s0"); put(img, 10 - k, 4 + k, "s0")
        put(img, 5, 9, "y1"); put(img, 9, 9, "y1")
    elif kind == "cursed_altar":                                        # red eye
        for x in range(4, 11): put(img, x, 7, "r1"); put(img, x, 6 if 5 < x < 9 else 7, "r1")
        put(img, 7, 7, "k"); put(img, 7, 6, "r2"); put(img, 4, 7, "r3"); put(img, 10, 7, "r3")
    elif kind == "shrine":                                              # blue star
        for k in range(4):
            a = k * math.pi / 2
            for r in range(4): put(img, 7 + math.cos(a) * r, 7 + math.sin(a) * r, "w" if r < 2 else "b1")
        put(img, 7, 7, "w")
    return img


# City versions (Ember Street): sewer grate, fight pit, cursed ATM, neon chapel.
CITY_BADGE = {"nest": ("#2a5a3a", "#7dff9a"), "elite_arena": ("r3", "#ff8a3a"), "cursed_altar": ("#6a1420", "r1"),
              "shrine": ("#9a2468", "#ff5fb4")}


def poi_icon_city(kind, f):
    img = new(14, 14); dark, light = CITY_BADGE[kind]
    blob(img, 7, 7, 6.2 + (.5 if f else 0), 6.2 + (.5 if f else 0), [light if f else dark, dark, "#1b1626"])
    blob(img, 7, 7, 5, 5, ["#221c2e"])
    if kind == "nest":                                                 # round sewer grate, green glow between the bars
        blob(img, 7, 7, 4.2, 3.4, ["s2", "s3"])
        for x in range(4, 11, 2):
            for y in range(5, 10): put(img, x, y, "#7dff9a" if f else "#3a9a5a")
        for x in range(4, 11): put(img, x, 4, "s1"); put(img, x, 10, "s3")
    elif kind == "elite_arena":                                         # chain-link fence with a fist
        for k in range(-6, 14, 3):
            for d in range(10):
                for x, y in ((2 + k + d, 2 + d), (12 + k - d, 2 + d)):
                    if (x - 7) ** 2 + (y - 7) ** 2 <= 20: put(img, x, y, "s2")
        blob(img, 7, 8, 2.6, 2.2, ["#ffd0a0", "#e0a070", "#a06a40"])
        for x in range(5, 10): put(img, x, 6, "#a06a40")
    elif kind == "cursed_altar":                                        # ATM: screen with a red eye, card slot
        for y in range(3, 12):
            for x in range(3, 11): put(img, x, y, "s2" if x in (3, 10) or y in (3, 11) else "s3")
        for y in range(4, 8):
            for x in range(4, 10): put(img, x, y, "#3a0a14")
        for x in range(5, 9): put(img, x, 6, "r1")
        put(img, 6, 5, "r1"); put(img, 7, 5, "r1"); put(img, 6, 6, "k" if f else "r2"); put(img, 7, 6, "k" if f else "r2")
        for x in range(5, 9): put(img, x, 9, "k")
    elif kind == "shrine":                                              # neon cross with a halo
        col = "#ffe6f6" if f else "#ff8ad0"
        for y in range(3, 12): put(img, 7, y, col)
        for x in range(4, 11): put(img, x, 6, col)
        for k in range(10):
            a = k / 10 * 6.28; put(img, 7 + math.cos(a) * 5.5, 6 + math.sin(a) * 2, "#ff3fa4", 160)
    return img


# ---------------------------------------------------------------- altar and shrine
def altar(state, f):
    img = new(32, 40); ground_shadow(img, 16, 37, 13, 2); b = new(32, 40)
    for y in range(22, 38):                                             # slab on two legs
        for x in range(4, 28):
            if y > 28 and 9 < x < 23: continue
            put(b, x, y, STONE[2] if y > 25 else STONE[1])
    for x in range(3, 29): put(b, x, 21, STONE[0]); put(b, x, 22, STONE[1])
    on = state == "idle"
    glow = ["r1", "r2", "r1", "#ff9a9a"][f] if on else "r3"
    for x, y in ((12, 25), (13, 26), (14, 25), (15, 26), (16, 25), (17, 26), (18, 25), (19, 26)): put(b, x, y, glow if on else STONE[3])
    for cx in (7, 24):                                                  # black candles
        for y in range(14, 21): put(b, cx, y, "#2a2438"); put(b, cx + 1, y, "#1b1626")
        if on:
            put(b, cx, 13 - (f % 2), "y2"); put(b, cx + 1, 12 - (f % 2), "o1"); put(b, cx, 12, "r1")
    for k in range(3): put(b, 12 + k * 4, 20, "#6a1420")                # dried blood on top
    img = finish_glow(img, b, "r2" if on else None, f, (16, 24))
    if on:
        for k in range(3): put(img, 9 + k * 7, 18 - (f + k) % 4 * 3, "r1", 200)   # rising red motes
    return img


def shrine(state, f):
    img = new(32, 40); ground_shadow(img, 16, 37, 12, 2); b = new(32, 40)
    for y in range(28, 38):
        for x in range(5, 27): put(b, x, y, STONE[2] if y > 32 else STONE[1])
    for y in range(8, 29):                                              # stone frame
        for x in (8, 9, 22, 23): put(b, x, y, STONE[1] if x in (8, 22) else STONE[2])
    for y in range(4, 9):
        t = (y - 4) / 4
        for x in range(int(16 - 10 * t), int(16 + 10 * t) + 1): put(b, x, y, STONE[1])
    on = state == "idle"
    cy = 18 + ([0, -1, -1, 0][f] if on else 2)
    poly(b, [(16, cy - 6), (20, cy), (16, cy + 6), (12, cy)], "b2" if on else "s3")   # crystal
    poly(b, [(16, cy - 6), (20, cy), (16, cy)], "b1" if on else "s2")
    if on: put(b, 15, cy - 3, "w")
    for k in range(4): put(b, 10 + k * 4, 36, MOSS[k % 2])
    img = finish_glow(img, b, "b1" if on else None, f, (16, cy))
    if on:
        for k in range(3): put(img, 11 + k * 5, 10 - (f + k) % 4 * 2, "b1", 200)
    return img


def finish_glow(img, body, col, f, c):
    body = outline(body); img.alpha_composite(body)
    if col:
        R = 11 + (f % 2)
        for y in range(img.height):
            for x in range(img.width):
                d = math.hypot(x - c[0], (y - c[1]) * 1.2)
                if d < R and img.getpixel((x, y))[3] == 0 and (x + y + f) % 2 == 0: put(img, x, y, col, int(70 * (1 - d / R)))
    return img


# ---------------------------------------------------------------- field slot: the boon slot recoloured (silver + teal)
def hue_shift(img, shift=.47, sat=.75):
    out = img.copy(); px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if not a: continue
            h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
            if s > .2: h = (h + shift) % 1; s *= sat
            r, g, b = colorsys.hls_to_rgb(h, l, s); px[x, y] = (int(r * 255), int(g * 255), int(b * 255), a)
    return out


# ---------------------------------------------------------------- nest awakening
def nest_awaken(f):
    img = new(64, 32); cx, cy = 32, 22; rnd = random.Random(f)
    for k in range(6):                                                  # ground cracks spreading out
        a = k / 6 * math.tau + .3; L = min(f, 4) * 5
        x, y = cx, cy
        for s in range(L):
            x += math.cos(a + math.sin(s) * .4); y += math.sin(a + math.sin(s) * .4) * .45
            put(img, x, y, "#c86bff" if s > L - 3 and f < 5 else "#3c2147")
    if 2 <= f <= 5:                                                     # purple burst
        R = [0, 0, 8, 14, 18, 20][f]
        for k in range(18):
            a = k / 18 * math.tau; put(img, cx + math.cos(a) * R, cy + math.sin(a) * R * .45 - (f - 2) * 2, "#c86bff", 230 - (f - 2) * 40)
        blob(img, cx, cy - 2, 6 - (f - 2), 4 - (f - 2) * .6, ["w", "#c86bff", "#8b4a9c"]) if f < 5 else None
    for _ in range(f * 2):                                              # dust and eggshell
        put(img, cx + rnd.randint(-18, 18), cy - rnd.randint(0, 10), rnd.choice(["#d8cfb4", "#8a7f9a"]), 200)
    return img


# ---------------------------------------------------------------- elite modifier auras
def aura(kind, f):
    img = new(16, 16)
    if kind == "swift":                                                 # wind streaks
        for k in range(3):
            y = 4 + k * 4; x0 = (f * 4 + k * 5) % 16
            for d in range(5): put(img, (x0 - d) % 16, y, "w", 230 - d * 40)
    elif kind == "armored":                                             # small shield with a glint
        for y in range(4, 13):
            w = 4 if y < 9 else 4 - (y - 8)
            for x in range(8 - w, 8 + w): put(img, x, y, "s1" if x < 8 else "s2")
        put(img, 5 + f, 5 + f, "w")
    elif kind == "splits":                                              # two arrows pulling apart
        d = f % 4
        for k in range(4): put(img, 7 - k - d // 2, 8, "g1"); put(img, 8 + k + d // 2, 8, "g1")
        for s in (-1, 1): put(img, 7 - 4 - d // 2 + (0 if s < 0 else 0), 8 + s, "g2"); put(img, 8 + 4 + d // 2, 8 + s, "g2")
    elif kind == "summoner":                                            # three glyph motes orbiting
        for k in range(3):
            a = k / 3 * math.tau + f * .8; put(img, 8 + math.cos(a) * 5, 8 + math.sin(a) * 3, "#c86bff")
            put(img, 8 + math.cos(a) * 5 + 1, 8 + math.sin(a) * 3, "#8b4a9c")
    elif kind == "burning":                                             # small flame tongues
        for k in range(3):
            x = 4 + k * 4; h = 4 + (f + k) % 3 * 2
            for i in range(h): put(img, x + (1 if (i + f) % 3 == 0 else 0), 14 - i, ["y2", "y1", "o1", "r2"][min(3, i * 4 // h)])
    return outline(img) if kind == "armored" else img


MODS = ["swift", "armored", "splits", "summoner", "burning"]


def build_events():
    S, A = {}, {}
    S["poi_arrow"] = poi_arrow()
    for kind in BADGE:
        names = [f"poi_icon_{kind}_{f}" for f in range(2)]
        for f, n in enumerate(names): S[n] = poi_icon(kind, f)
        A[f"poi_icon_{kind}"] = dict(frames=names, ms=[450, 450], loop=True)
        names = [f"poi_icon_city_{kind}_{f}" for f in range(2)]
        for f, n in enumerate(names): S[n] = poi_icon_city(kind, f)
        A[f"poi_icon_city_{kind}"] = dict(frames=names, ms=[450, 450], loop=True)
    for key, fn in (("prop_cursed_altar", altar), ("prop_shrine", shrine)):
        names = [f"{key}_idle_{f}" for f in range(4)]
        for f, n in enumerate(names): S[n] = fn("idle", f)
        A[f"{key}_idle"] = dict(frames=names, ms=[160] * 4, loop=True)
        S[f"{key}_used_0"] = fn("used", 0); A[f"{key}_used"] = dict(frames=[f"{key}_used_0"], ms=[100], loop=False)
    for state, n, ms, loop in (("idle", 2, [400, 400], True), ("spin", 3, [60] * 3, True), ("jackpot", 2, [120, 120], True), ("used", 1, [100], False)):
        names = []
        for f in range(n): nm = f"field_slot_{state}_{f}"; S[nm] = hue_shift(slot_machine(state, f)); names.append(nm)
        A[f"field_slot_{state}"] = dict(frames=names, ms=ms, loop=loop)
    names = []
    for f in range(4): nm = f"field_slot_drop_{f}"; S[nm] = hue_shift(slot_drop(f)); names.append(nm)
    A["field_slot_drop"] = dict(frames=names, ms=[80, 60, 90, 160], loop=False)
    names = []
    for f in range(7): nm = f"fx_nest_awaken_{f}"; S[nm] = nest_awaken(f); names.append(nm)
    A["fx_nest_awaken"] = dict(frames=names, ms=[60, 60, 70, 80, 90, 110, 140], loop=False)
    for m in MODS:
        names = []
        for f in range(4): nm = f"fx_elite_{m}_{f}"; S[nm] = aura(m, f); names.append(nm)
        A[f"fx_elite_{m}"] = dict(frames=names, ms=[110] * 4, loop=True)
    return S, A


if __name__ == "__main__":
    from PIL import Image
    S, A = build_events()
    bg = Image.new("RGBA", (360, 150), (47, 93, 58, 255))
    bg.alpha_composite(S["poi_arrow"], (4, 4))
    for i, k in enumerate(BADGE):
        for f in range(2): bg.alpha_composite(S[f"poi_icon_{k}_{f}"], (20 + i * 36 + f * 16, 2))
    for f in range(4): bg.alpha_composite(S[f"prop_cursed_altar_idle_{f}"], (4 + f * 34, 24)); bg.alpha_composite(S[f"prop_shrine_idle_{f}"], (4 + f * 34, 66))
    bg.alpha_composite(S["prop_cursed_altar_used_0"], (140, 24)); bg.alpha_composite(S["prop_shrine_used_0"], (140, 66))
    for i, (st, f) in enumerate((("idle", 0), ("spin", 1), ("jackpot", 1), ("used", 0))): bg.alpha_composite(S[f"field_slot_{st}_{f}"], (180 + i * 44, 24))
    for f in range(7): bg.alpha_composite(S[f"fx_nest_awaken_{f}"], (4 + (f % 4) * 66, 108 if f < 4 else 108))  if f < 4 else bg.alpha_composite(S[f"fx_nest_awaken_{f}"], (270, 70 + (f - 4) * 0))
    for i, m in enumerate(MODS):
        for f in range(2): bg.alpha_composite(S[f"fx_elite_{m}_{f}"], (180 + i * 34 + f * 16, 80))
    bg.resize((bg.width * 3, bg.height * 3), Image.NEAREST).save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/events.png")
