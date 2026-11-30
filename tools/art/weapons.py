"""Hand-drawn weapon sprites, used only at 45-degree steps.

Each weapon is drawn twice by hand (pointing up, pointing up-right); the other six
directions are exact 90-degree rotations, so the shape never deforms between frames.
A grip point marks where the hand holds it.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import new, put, rgba
from PIL import Image

SWORD_COL = dict(w="w", A="s0", s="s3", G="y2", g="y1", o="#c27a1a", p="#68386c", P="#8b4a9c")
SWORD_UP = ["..w..", ".wAs.", ".wAs.", ".wAs.", ".wAs.", ".wAs.", ".wAs.", ".wAs.", ".wAs.", ".wAs.", ".wAs.",
            "oGGgo", "..P..", "..p..", "..p..", ".gGg."]
SWORD_UP_GRIP = (2, 13)

STAFF_COL = dict(w="w", u="b1", U="b2", b="b3", l="d3", L="d4", k="#5a3a2a")
STAFF_UP = ["..w..", ".uwu.", ".uUU.", ".UUb.", "..b..", ".L.L.", ".LlL.", "..lL.", "..lL.", "..lL.", ".llL.",
            "..lL.", "..lL.", "..lL.", "..lL.", "..lL.", ".llL.", "..lL.", "..lL.", "..lL.", "..lL.", "..lL.",
            ".llL.", "..lL.", "..lL.", "..lL."]
STAFF_UP_GRIP = (2, 13)


def from_rows(rows, cmap):
    img = new(len(rows[0]), len(rows))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in cmap: put(img, x, y, cmap[ch])
    return img


def sword_diag():
    """Up-right sword on a clean 45-degree staircase."""
    img = new(15, 15); c = SWORD_COL
    for i in range(10):
        cx, cy = 4 + i, 10 - i
        if i == 9: put(img, cx, cy, c["w"]); continue
        put(img, cx, cy - 1, c["w"]); put(img, cx, cy, c["A"]); put(img, cx + 1, cy, c["s"])
    for k, col in zip(range(-2, 3), ("o", "G", "G", "g", "o")):       # crossguard, perpendicular
        put(img, 3 + k, 11 + k, c[col])
    put(img, 2, 12, c["P"]); put(img, 1, 13, c["p"]); put(img, 0, 14, c["G"])
    return img, (2, 12)


def staff_diag():
    img = new(24, 24); c = STAFF_COL
    for i in range(19):                                               # shaft along the diagonal
        cx, cy = 1 + i, 22 - i
        put(img, cx, cy, c["l"]); put(img, cx + 1, cy, c["L"])
        if i in (6, 13): put(img, cx - 1, cy, c["l"])                 # knots
    for x, y, col in ((20, 2, "L"), (22, 4, "L")):                    # claws
        put(img, x, y, c[col])
    for x, y, col in ((22, 0, "w"), (21, 1, "u"), (22, 1, "w"), (23, 1, "u"), (21, 2, "u"), (22, 2, "U"), (23, 2, "U"), (22, 3, "b")):
        put(img, x, y, c[col])
    return img, (10, 13)


def rot_cw(img, grip):
    w, h = img.size
    return img.transpose(Image.ROTATE_270), (h - 1 - grip[1], grip[0])


def make_set(up, up_grip, diag, diag_grip):
    out = {}
    a, g = up, up_grip
    for ang in (-90, 0, 90, 180):
        out[ang] = (a, g); a, g = rot_cw(a, g)
    a, g = diag, diag_grip
    for ang in (-45, 45, 135, -135):
        out[ang] = (a, g); a, g = rot_cw(a, g)
    return out


SWORD = make_set(from_rows(SWORD_UP, SWORD_COL), SWORD_UP_GRIP, *sword_diag())
STAFF = make_set(from_rows(STAFF_UP, STAFF_COL), STAFF_UP_GRIP, *staff_diag())


def stamp(dst, weapon_set, ang, hx, hy):
    img, (gx, gy) = weapon_set[ang]; px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            if px[x, y][3]:
                c = px[x, y]
                put(dst, hx - gx + x, hy - gy + y, "#%02x%02x%02x" % c[:3])
