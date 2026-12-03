"""Footman: back to the Butler's usual colours (FM_COAT ramp of tools/art/summons.py for the suit), a near-black
outline and clear glowing eyes (yellow #fee761, orange #ff8a2a like the code-drawn footman)."""
import colorsys
from PIL import Image
COAT = [(0x22, 0x1c, 0x36), (0x3a, 0x32, 0x56), (0x5a, 0x4e, 0x78)]   # FM_COAT lo, mid, hi
OUT = (24, 14, 28); EYE = (0xfe, 0xe7, 0x61); EYE_O = (0xff, 0x8a, 0x2a)
def hsv(p): return colorsys.rgb_to_hsv(p[0] / 255, p[1] / 255, p[2] / 255)
def is_skin(p):
    h, s, v = hsv(p); return p[3] >= 128 and s > .55 and v > .5 and (h > .9 or h < .02)
def fix(im):
    o = im.copy(); p = o.load(); src = im.load(); W, H = o.size
    solid = lambda x, y: 0 <= x < W and 0 <= y < H and src[x, y][3] >= 128 and src[x, y][3] != 90
    eyes = []; hb = head_box(src, W, H)
    for y in range(H):
        for x in range(W):
            c = src[x, y]
            if c[3] < 128 or c[3] == 90: continue
            if hb and hb[0] - 2 <= x <= hb[0] + 13 and y < hb[1] + 14: continue   # head untouched
            h, s, v = hsv(c)
            edge = not all(solid(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if edge and v < .45: p[x, y] = OUT + (c[3],); continue
            if s < .3 and v < .5: p[x, y] = COAT[0 if v < .26 else 1 if v < .4 else 2] + (c[3],); continue
            if .09 < h < .15 and s > .6 and v > .85 and any(is_skin(src[x + dx, y + dy]) for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                                                         if 0 <= x + dx < W and 0 <= y + dy < H):
                eyes.append((x, y))
    for x, y in eyes:   # 2x2 glowing eye: yellow on top, orange under, grown toward the face
        for (ex, ey), col in (((x, y), EYE), ((x - 1, y), EYE), ((x, y + 1), EYE_O), ((x - 1, y + 1), EYE_O)):
            if 0 <= ex < W and 0 <= ey < H and is_skin(src[ex, ey]) or (ex, ey) == (x, y):
                p[ex, ey] = col + (src[ex, ey][3],)
    return o, len(eyes)
def eyes(im):
    """two-pixel glowing eye on the face, placed from the head's skin box (front edge, ~45% down)."""
    o = im.copy(); p = o.load(); W, H = o.size
    skin = [(x, y) for y in range(H) for x in range(W) if is_skin(p[x, y])]
    if not skin: return o
    top = min(y for _, y in skin); head = [(x, y) for x, y in skin if y < top + 9]
    ex = max(x for x, _ in head) - 1; ey = top + 4
    for (x, y), col in (((ex, ey), EYE), ((ex - 1, ey), EYE), ((ex, ey + 1), EYE_O)):
        if is_skin(p[x, y]) or p[x, y][:3] in (EYE, EYE_O): p[x, y] = col + (p[x, y][3],)
    return o
SKIN = (212, 73, 78); DARK = (24, 14, 28)
# one face for every upright frame, local to the head box (x0 = front of face - 11, y0 = top of skin - 3)
FACE = {(4, 8): EYE, (5, 8): DARK, (8, 8): EYE, (9, 8): DARK,      # two eyes, pupils looking ahead (right)
        (5, 7): DARK, (8, 7): DARK,                                   # sly inner brows
        (6, 11): DARK, (7, 11): DARK, (8, 10): DARK}                  # smug smile, corner up
def face(im):
    """clear the stray eye blobs animate_image left and stamp the same face on the head."""
    o = im.copy(); p = o.load(); W, H = o.size
    skin = [(x, y) for y in range(H) for x in range(W) if is_skin(p[x, y])]
    if not skin: return o
    top = min(y for _, y in skin); x1 = max(x for x, y in skin if y < top + 9); x0, y0 = x1 - 11, top - 3
    for y in range(y0 + 4, y0 + 13):                                  # bright blobs inside the face -> skin
        for x in range(x0 + 2, x1 + 1):
            if 0 <= x < W and 0 <= y < H and p[x, y][3] >= 128:
                h, s, v = hsv(p[x, y])
                if v > .85 and (h > .06 and h < .2 or s < .25): p[x, y] = SKIN + (p[x, y][3],)
    for (dx, dy), col in FACE.items():
        x, y = x0 + dx, y0 + dy
        if 0 <= x < W and 0 <= y < H and p[x, y][3] >= 128: p[x, y] = col + (p[x, y][3],)
    return o
def head_box(p, W, H):
    skin = [(x, y) for y in range(H) for x in range(W) if is_skin(p[x, y])]
    if not skin: return None
    top = min(y for _, y in skin); x1 = max(x for x, y in skin if y < top + 9); return x1 - 11, top - 3
def base_face(im, base):
    """put try 1's own face (the wink) on a frame: animate_image smeared it into blobs. Only skin and stray
    bright pixels of the frame's face are replaced, so horns, ears, outline and collar stay the frame's own."""
    o = im.copy(); p = o.load(); b = base.load(); W, H = o.size
    hb, ht = head_box(b, W, H), head_box(p, W, H)
    if not hb or not ht: return o
    for dy in range(4, 13):
        for dx in range(2, 12):
            x, y, bx, by = ht[0] + dx, ht[1] + dy, hb[0] + dx, hb[1] + dy
            if not (0 <= x < W and 0 <= y < H and 0 <= bx < W and 0 <= by < H): continue
            c, s = p[x, y], b[bx, by]
            if c[3] < 128 or s[3] < 128: continue
            h, sat, v = hsv(c)
            p[x, y] = s[:3] + (c[3],)   # the face exactly as in try 1
    return o
def base_head(im, base):
    """replace the frame's whole head with try 1's head (horns, face, wink), shifted to where the frame's head is.
    The shift is the one (within 3 px) where try 1's head pixels best match the frame."""
    o = im.copy(); p = o.load(); b = base.load(); W, H = o.size
    hb = head_box(b, W, H)
    if not hb: return o
    x0, y0 = hb; X0, X1, Y1 = x0 - 4, x0 + 13, y0 + 14          # head area of try 1 (collar starts at y0 + 14)
    head = [(x, y) for y in range(0, Y1) for x in range(max(0, X0), min(W, X1)) if b[x, y][3] >= 128]
    def cost(dx, dy):
        c = 0
        for x, y in head:
            X, Y = x + dx, y + dy
            q = p[X, Y] if 0 <= X < W and 0 <= Y < H else (0, 0, 0, 0)
            c += 255 if q[3] < 128 else sum(abs(q[i] - b[x, y][i]) for i in range(3)) / 3
        return c
    dx, dy = min(((dx, dy) for dx in range(-3, 4) for dy in range(-3, 4)), key=lambda d: cost(*d))
    for y in range(0, Y1 + dy):                                  # clear the frame's own head (not flames/tray)
        for x in range(max(0, X0 + dx), min(W, X1 + dx)):
            if p[x, y][3] >= 128 and not (.02 < hsv(p[x, y])[0] < .17 and hsv(p[x, y])[1] > .6): p[x, y] = (0, 0, 0, 0)
    for x, y in head:
        X, Y = x + dx, y + dy
        if 0 <= X < W and 0 <= Y < H: p[X, Y] = b[x, y]
    return o
