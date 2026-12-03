"""Paladin Saint: PixelLab bent the halo in the animations. Put the approved still's halo back on every frame,
moved with the helmet (found by matching the still's helmet, ±5 px). Halo = yellow/orange pixels above the
helmet. Tiny loose specks (≤8 px) are dropped. Used by assemble_heroes.py."""
from PIL import Image
from assemble import comps
def yel(c): return c[3] and c[0] > 150 and c[2] < 130 and c[0] - c[2] > 80
still = Image.open('b48/paladin_saint.png').convert('RGBA'); sp = still.load()
T0 = min(y for y in range(44) for x in range(48) if sp[x, y][3] and not yel(sp[x, y]))
HALO = [(x, y, sp[x, y]) for y in range(T0 + 1) for x in range(48) if yel(sp[x, y])]
HELM = [(x, y, sp[x, y]) for y in range(T0, T0 + 9) for x in range(48) if sp[x, y][3] and not yel(sp[x, y])]
def find(f):
    p = f.load(); best = None
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            e = 0
            for x, y, c in HELM:
                X, Y = x + dx, y + dy
                q = p[X, Y] if 0 <= X < 48 and 0 <= Y < 44 else (0, 0, 0, 0)
                e += 255 * 3 if not q[3] else sum(abs(q[i] - c[i]) for i in range(3))
            if best is None or e < best[0]: best = (e, dx, dy)
    return best[1], best[2]
def fix(f):
    o = f.copy(); p = o.load(); dx, dy = find(o)
    for y in range(T0 + dy + 2):
        for x in range(48):
            if yel(p[x, y]): p[x, y] = (0, 0, 0, 0)
    for c in comps(o):
        if len(c) <= 8:
            for q in c: p[q] = (0, 0, 0, 0)
    for x, y, c in HALO:
        if 0 <= x + dx < 48 and 0 <= y + dy < 44: p[x + dx, y + dy] = c
    return o
