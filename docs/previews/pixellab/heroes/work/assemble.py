"""Heroes phase: map PixelLab animate_image frames onto the game's frame names (run from this folder).
Frame 0 of each animation is the approved still. Floating extras PixelLab adds (puffs, rings, a duplicate head)
are removed: only the main body and pieces that overlap its box are kept. Ground shadow like common.ground_shadow."""
import os
from PIL import Image
from clock import with_clock
OUT = '../../../../../tools/art/pixellab/'
def ld(p, a, i): return Image.open(f'anim/{p}_{a}_{i}.png').convert('RGBA')
def comps(im):
    p = im.load(); W, H = im.size; seen = set(); out = []
    for y in range(H):
        for x in range(W):
            if p[x, y][3] and (x, y) not in seen:
                c, st = [], [(x, y)]; seen.add((x, y))
                while st:
                    cx, cy = st.pop(); c.append((cx, cy))
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            nx, ny = cx + dx, cy + dy
                            if 0 <= nx < W and 0 <= ny < H and (nx, ny) not in seen and p[nx, ny][3]:
                                seen.add((nx, ny)); st.append((nx, ny))
                out.append(c)
    return out
def clean(im):
    cs = sorted(comps(im), key=len, reverse=True)
    if not cs: return im
    main = cs[0]; x0 = min(q[0] for q in main); x1 = max(q[0] for q in main)
    y0 = min(q[1] for q in main); y1 = max(q[1] for q in main)
    o = im.copy(); p = o.load()
    for c in cs[1:]:
        cx0 = min(q[0] for q in c); cx1 = max(q[0] for q in c); cy0 = min(q[1] for q in c); cy1 = max(q[1] for q in c)
        inside = cx1 >= x0 - 1 and cx0 <= x1 + 1 and cy1 >= y0 + 2 and cy0 <= y1 + 1
        if not inside or len(c) < 3:
            for q in c: p[q] = (0, 0, 0, 0)
    return o
def flash(im):
    o = im.copy(); px = o.load()
    for y in range(o.height):
        for x in range(o.width):
            r, g, b, a = px[x, y]
            if a: px[x, y] = ((r + 510) // 3, (g + 510) // 3, (b + 510) // 3, a)
    return o
def shadow(im, cx=24, cy=40, rx=7, ry=2, a=90):
    sh = Image.new('RGBA', im.size); p = sh.load()
    for y in range(-ry, ry + 1):
        for x in range(-rx, rx + 1):
            if (x / rx) ** 2 + (y / ry) ** 2 <= 1: p[cx + x, cy + y] = (27, 22, 38, a)
    sh.alpha_composite(im); return sh
def head(im):
    """(x, top) of the head: top opaque row and the mean x of the 6 rows below it."""
    p = im.load(); W, H = im.size
    top = min(y for y in range(H) for x in range(W) if p[x, y][3])
    xs = [x for y in range(top, top + 6) for x in range(W) if p[x, y][3]]
    return sum(xs) / len(xs), top
if __name__ == '__main__':
    # key: (prefix, idle, attack, hurt name)   walk = frames 1..4
    C = {'demon_butler':         ('bu', [0, 2], [1, 3, 4], 'demon_butler_hurt'),
         'demon_butler_service': ('se', [0, 4], [0, 1, 4], None),
         'demon_butler_time':    ('ti', [0, 2], [1, 2, 4], None),
         'demon_butler_lord':    ('lo', [0, 2], [1, 3, 4], None),
         'demon_butler_master':  ('ma', [0, 1], [1, 3, 4], None)}
    for key, (p, idle, atk, hn) in C.items():
        fr = {'idle': [ld(p, 'idle', i) for i in idle], 'walk': [ld(p, 'walk', i) for i in range(1, 5)],
              'attack': [ld(p, 'attack', i) for i in atk]}
        top0 = head(ld(p, 'idle', 0))[1] - 1     # nothing grows above the still's head: PixelLab extras up there go
        def cut(f):
            o = f.copy(); px = o.load()
            for y in range(top0):
                for x in range(o.width): px[x, y] = (0, 0, 0, 0)
            return o
        fr = {a: [clean(cut(f)) for f in fs] for a, fs in fr.items()}
        if key.endswith('master'):
            hx0, ht0 = head(ld(p, 'idle', 0)); base_c = (24, 15)
            def clk(f):
                hx, ht = head(f); return with_clock(f, (round(base_c[0] + hx - hx0), base_c[1] + ht - ht0))
            fr = {a: [clk(f) for f in fs] for a, fs in fr.items()}
        os.makedirs(OUT + key, exist_ok=True)
        for an, fs in fr.items():
            for i, f in enumerate(fs): shadow(f).save(f'{OUT}{key}/{key}_{an}_{i}.png')
        shadow(flash(fr['idle'][0])).save(f'{OUT}{key}/{hn or key + "_hurt_0"}.png')
        print(key, {a: len(f) for a, f in fr.items()})
