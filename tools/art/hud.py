"""Boon symbols (16x16, also used on the reels and the boon cards), boon-slot drop, HUD pieces.

icon_boon_<id>      16x16 for the 12 boons in data/boons.json
icon_jackpot_<id>   16x16 for the 4 jackpots
slot_drop           40x80, the field slot falling in (4 frames), ground point (20, 76)
hud_*               static UI pieces (see CLAUDE.md for 9-slice margins)
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import P, rgba, new, put, outline, line, blob, poly
from tiers import slot_machine

CM = {"w": "w", "a": "s0", "b": "s1", "c": "s2", "d": "s3", "y": "y2", "Y": "y1", "o": "#c27a1a",
      "r": "r1", "R": "r2", "q": "r3", "g": "g1", "G": "g2", "h": "g3", "B": "b1", "n": "b2", "N": "b3",
      "t": "#a8754a", "T": "#7a4f24", "u": "#4f3218", "p": "m1", "P": "m2", "v": "m3", "e": "#f2e2b8", "E": "#c9a26b"}

ICONS = {
    "might": [
        "...............w", "..............wa", ".............wab", "............wab.", "...........wab..",
        "..........wab...", ".........wab....", "...YY...wab.....", "....YYwab.......", ".....YYb........",
        "....uoYY........", "...uo...Y.......", "..uo............", ".uo.............", "YY..............", "YY.............."],
    "haste": [
        "..TTTTTTTTTTTT..", "..uuuuuuuuuuuu..", "...a........a...", "...a.yyyyyy.a...", "....a.yyyy.a....",
        ".....a.yy.a.....", "......a..a......", ".......aa.......", "......a.ya......", ".....a..y.a.....",
        "....a..yy..a....", "...a.yyyyyy.a...", "...ayyyyyyyya...", "..uuuuuuuuuuuu..", "..TTTTTTTTTTTT..", "................"],
    "reach": [
        "................", "..EEEEEEEEEEE...", ".EeeeeeeeeeeeE..", ".EeEEEEEEEEEeE..", "..EeeeeeeeeeE...",
        "..Ee.cccc..eE...", "..EeeeeeeeeeE...", "..Ee.cccccc.E...", "..EeeeeeeeeeE...", "..Ee.ccc...eE...",
        "..EeeeeeeeeeE...", "..Ee.ccccc..E...", ".EeEEEEEEEEEeE..", ".EeeeeeeeeeeeE..", "..EEEEEEEEEEE...", "................"],
    "volley": [
        ".aa..........aa.", ".aaa........aaa.", "..aT........Ta..", "...T........T...", "....T......T....",
        ".....T....T.....", "......T..T......", ".......TT.......", ".......TT.......", "......T..T......",
        ".....T....T.....", "....T......T....", "..RT........TR..", ".RRT........TRR.", ".RR..........RR.", "................"],
    "swiftness": [
        "................", "...TTTTT........", "...TtttT........", "aa.TtttT........", ".aaTtttT........",
        "aa.TtttT........", ".a.TuuuT........", "...TtttT........", "...TtttT........", "...TtttTTTT.....",
        "...TtttttttTT...", "...TttttttttTT..", "...TtttttttttT..", "...uuuuuuuuuuu..", "...ddddddddddd..", "................"],
    "vigor": [
        "................", "................", "...RRR....RRR...", "..RrrRR..RRrRR..", ".RrwrRRRRRRrRRq.",
        ".RrrRRRRRRRRRRq.", ".RRRRRRRRRRRRRq.", ".RRRRRRRRRRRRRq.", "..RRRRRRRRRRRq..", "...RRRRRRRRRq...",
        "....RRRRRRRq....", ".....RRRRRq.....", "......RRRq......", ".......Rq.......", "................", "................"],
    "mending": [
        "................", ".......h........", "......hGh.......", ".....hGgGh......", ".....hGgGh..hh..",
        "......hGh..hGGh.", "...hh..h..hGgGh.", "..hGGh.h.hGgGh..", "..hGgGhh.hGGh...", "...hGgGh..hh....",
        "....hhGh.h......", ".......hh.......", ".......h........", ".......h........", ".......h........", "................"],
    "bulwark": [
        "................", "..ddddddddddd...", "..dccccYccccd...", "..dcaaaYaaacd...", "..dcaaaYaaacd...",
        "..dcYYYYYYYcd...", "..dcaaaYaaacd...", "..dcaaaYaaacd...", "...dcaaYaacd....", "...dcaaYaacd....",
        "....dcaYacd.....", ".....dcYcd......", "......dcd.......", ".......d........", "................", "................"],
    "lodestone": [
        "................", "....RRRRRRRR....", "...RRrrrrrRRR...", "..RRrRRRRRRqRR..", "..RRrRq..qRqRR..",
        "..RRRq....qRRR..", "..RRRq....qRRR..", "..RRRq....qRRR..", "..RRRq....qRRR..", "..aaaa....aaaa..",
        "..abba....abba..", "..aaaa....aaaa..", ".....B....B.....", "....B.B..B.B....", "................", "................"],
    "scholar": [
        "................", "...PPPPPPPPPP...", "..PppppppppppPv.", "..PpPPPPPPPpPv..", "..PpPPPBPPPpPv..",
        "..PpPPBBBPPpPv..", "..PpPPPBPPPpPv..", "..PpPPPPPPPpPv..", "..PpPPPPPPPpPv..", "..PppppppppppPv.",
        "..PPPPPPPPPPPv..", "..eeeeeeeeeeev..", "..vvvvvvvvvvvv..", "................", "................", "................"],
    "greed": [
        "................", "................", "..Y....Y....Y...", "..YY..YYY..YY...", "..YyY.YyY.YyY...",
        "..YyyYYyYYyyY...", "..YyyyyyyyyyY...", "..YyRyyByyRyY...", "..YyyyyyyyyyY...", "..YYYYYYYYYYY...",
        "..ooooooooooo...", "................", "................", "................", "................", "................"],
    "overcharge": [
        ".........YYYY...", "........YyyY....", ".......YyyY.....", "......YyyY......", ".....YyyYYYYY...",
        "....YyyyyyyyY...", "...YYYYYyyyY....", ".......YyyY.....", "......YyyY......", ".....YyY........",
        "....YyY.........", "...YY...........", "................", "................", "................", "................"],
    "blood_price": [
        ".......R........", ".......R........", "......RRR.......", "......RrR.......", ".....RRrRR......",
        "....RRwrRRR.....", "....RrwRRRRq....", "...RRrRRRRRRq...", "...RRRRRRRRRq...", "...RRRRRRRRRq...",
        "...qRRRRRRRqq...", "....qRRRRRqq....", ".....qqqqqq.....", "................", "................", "................"],
    "second_wind": [
        "................", "..........wwww..", "........wwwwwa..", "......wwwwwaa...", "....wwwwwwaa....",
        "...wwwwaaawwww..", "..wwwaaa.wwwwa..", ".wwwaa..wwwwa...", ".wwa...wwwaa....", ".wa...wwaa......",
        "..a..waa........", "....wa..........", "................", "................", "................", "................"],
    "glass_cannon": [
        "................", "...........dd...", "..........dccd..", ".........dcaacd.", "........dcwacd..",
        ".......dcawcd...", "......dcaacd....", ".....dcwacd.....", "....dcawcd......", "...dcaacd.......",
        "..TTcacd........", ".TuuTcd.........", ".TuTuT..........", ".TTuT...........", "..TT............", "................"],
}


def glass_cannon():
    img = new(16, 16)
    for k in range(11):                                   # thick glass barrel pointing up-right
        cx, cy = 3 + k, 12 - k * .8
        for j in range(-2, 3):
            put(img, cx - j * .6, cy - j * .9 + 1, ["b3", "b2", "b1", "b2", "b3"][j + 2])
    blob(img, 14, 3.5, 2, 2, ["#1b1626"])                 # muzzle
    for x, y in ((7, 8), (8, 7), (8, 9), (10, 6)): put(img, x, y, "w")   # cracks
    blob(img, 5, 12, 3.2, 3.2, ["#7a4f24", "#4f3218"])    # wheel
    put(img, 5, 12, "y1")
    return outline(img)


def clover():
    img = new(16, 16)
    for cx, cy in ((5, 5), (10, 5), (5, 10), (10, 10)): blob(img, cx, cy, 3.4, 3.4, ["g1", "g2", "g3"])
    line(img, 8, 9, 11, 15, "g3")
    put(img, 4, 4, "w")
    return outline(img)


def icon(rows):
    img = new(16, 16)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in CM: put(img, x, y, CM[ch])
    return outline(img)


BOONS = ["might", "haste", "reach", "volley", "swiftness", "vigor", "mending", "bulwark", "lodestone", "scholar", "greed", "fortune"]
JACKPOTS = ["glass_cannon", "second_wind", "overcharge", "blood_price"]


# ------------------------------------------------------------------ slot drop
def slot_drop(f):
    base = slot_machine("idle", 0)                          # 40x48 canvas
    img = new(40, 80)
    if f == 0: img.alpha_composite(base, (0, 2)); return img        # high in the air
    if f == 1: img.alpha_composite(base, (0, 24)); return img
    if f == 2:                                                       # impact squash
        sq = base.resize((44, 40), 0); img.alpha_composite(sq.crop((2, 0, 42, 40)), (0, 38))
    else:
        img.alpha_composite(base, (0, 30))
    for k in range(10 if f == 2 else 6):                             # dust ring
        a = k / (10 if f == 2 else 6) * math.pi * 2; r = 14 if f == 2 else 18
        put(img, 20 + math.cos(a) * r, 76 + math.sin(a) * r * .35, "#c2b49a", 200 if f == 2 else 120)
    return img


# ------------------------------------------------------------------ HUD
def frame_box(w, h, fill, rim, hi, corner):
    img = new(w, h)
    for y in range(h):
        for x in range(w):
            edge = x in (0, w - 1) or y in (0, h - 1)
            if edge and (x, y) in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)): continue
            put(img, x, y, "k" if edge else rim if x in (1, w - 2) or y in (1, h - 2) else fill)
    for x in range(2, w - 2): put(img, x, 2, hi)
    if corner:
        for cx, cy in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3)): put(img, cx, cy, corner)
    return img


def bar_frame(w):
    img = frame_box(w, 8, "#1b1626", "s3", "s4", None)
    return img


def bar_fill(w, ramp):
    img = new(w, 4)
    for x in range(w):
        put(img, x, 0, ramp[0]); put(img, x, 1, ramp[1]); put(img, x, 2, ramp[1]); put(img, x, 3, ramp[2])
    return img


def boss_bar_frame():
    img = frame_box(200, 12, "#1b1626", "#68386c", "#8b4a9c", "y1")
    for x, y in ((3, 3), (4, 3), (3, 4), (196, 3), (195, 3), (196, 4)): put(img, x, y, "y1")
    return img


def card(kind):
    rim, hi, corner = {"normal": ("s2", "s1", "s0"), "enhanced": ("b2", "b1", "w"), "jackpot": ("y1", "y2", "w")}[kind]
    img = frame_box(72, 96, "#2a2438", rim, hi, corner)
    for y in range(10, 38):                                          # icon well (icon drawn 2x at 20..52, 12..44)
        for x in range(18, 54): put(img, x, y, "#1b1626" if (x in (18, 53) or y in (10, 37)) else "#3a3550")
    for x in range(8, 64): put(img, x, 44, rim)                     # divider under the title line
    if kind == "jackpot":
        for k in range(0, 72, 6): put(img, k, 0, "w"); put(img, k + 3, 95, "w")
    return img


def timer_frame():
    img = frame_box(48, 14, "#1b1626", "s3", "s4", None)
    return img


def skull_icon():
    rows = ["..aaaaaa..", ".aaaaaaaa.", "aaaaaaaaaa", "ak.aaak.aa", "akkaaakkaa", "aaaa.aaaaa", ".aaaaaaaa.",
            "..a.a.a...", "..aaaaa...", "..........",]
    img = new(10, 10)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch == "a": put(img, x, y, "s0")
            elif ch == "k": put(img, x, y, "k")
    return outline(img)


def panel():
    """24x24 9-slice panel (margins 6 px) for menus and the level-up screen."""
    img = frame_box(24, 24, "#2a2438", "#4a4560", "#5a5478", "y1")
    return img


def build_hud():
    S, A = {}, {}
    for b in BOONS: S[f"icon_boon_{b}"] = clover() if b == "fortune" else icon(ICONS[b])
    for j in JACKPOTS: S[f"icon_jackpot_{j}"] = glass_cannon() if j == "glass_cannon" else icon(ICONS[j])
    names = []
    for f in range(4): n = f"slot_drop_{f}"; S[n] = slot_drop(f); names.append(n)
    A["slot_drop"] = dict(frames=names, ms=[80, 60, 90, 160], loop=False)
    S["hud_bar_frame"] = bar_frame(80)
    S["hud_bar_fill_health"] = bar_fill(76, ["r1", "r2", "r3"])
    S["hud_bar_fill_xp"] = bar_fill(76, ["b1", "b2", "b3"])
    S["hud_boss_bar_frame"] = boss_bar_frame()
    S["hud_boss_bar_fill"] = bar_fill(192, ["#f5a3c7", "#b55088", "#68386c"])
    S["hud_boss_bar_fill_p2"] = bar_fill(192, ["y2", "o1", "r3"])
    for k in ("normal", "enhanced", "jackpot"): S[f"hud_card_{k}"] = card(k)
    S["hud_timer_frame"] = timer_frame()
    S["hud_icon_kills"] = skull_icon()
    S["hud_panel"] = panel()
    return S, A


if __name__ == "__main__":
    from PIL import Image
    S, A = build_hud()
    bg = Image.new("RGBA", (330, 210), (40, 52, 46, 255))
    for i, b in enumerate(BOONS + JACKPOTS):
        bg.alpha_composite(S[f"icon_boon_{b}"] if b in BOONS else S[f"icon_jackpot_{b}"], (4 + i * 20, 4))
    for f in range(4): bg.alpha_composite(S[f"slot_drop_{f}"], (4 + f * 44, 26))
    for i, k in enumerate(("normal", "enhanced", "jackpot")):
        c = S[f"hud_card_{k}"].copy()
        ic = S[["icon_boon_might", "icon_boon_vigor", "icon_jackpot_overcharge"][i]].resize((32, 32), 0)
        c.alpha_composite(ic, (20, 8)); bg.alpha_composite(c, (184 + (i % 2) * 74 if i < 2 else 184, 26 if i < 2 else 112))
    bg.alpha_composite(S["hud_bar_frame"], (4, 112)); bg.alpha_composite(S["hud_bar_fill_health"].crop((0, 0, 50, 4)), (6, 114))
    bg.alpha_composite(S["hud_bar_frame"], (4, 124)); bg.alpha_composite(S["hud_bar_fill_xp"].crop((0, 0, 30, 4)), (6, 126))
    bg.alpha_composite(S["hud_timer_frame"], (90, 112)); bg.alpha_composite(S["hud_icon_kills"], (90, 128))
    bg.alpha_composite(S["hud_panel"], (150, 112))
    bg.alpha_composite(S["hud_boss_bar_frame"], (4, 196 - 50)); bg.alpha_composite(S["hud_boss_bar_fill"].crop((0, 0, 130, 4)), (8, 150))
    bg.alpha_composite(S["hud_boss_bar_frame"], (4, 166)); bg.alpha_composite(S["hud_boss_bar_fill_p2"].crop((0, 0, 70, 4)), (8, 170))
    bg.resize((bg.width * 3, bg.height * 3), Image.NEAREST).save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/hud.png")
