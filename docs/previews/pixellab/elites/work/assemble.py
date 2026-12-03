"""Elites/enemies phase: map PixelLab animate_image frames onto the game's frame names (run from this folder)."""
import os
from PIL import Image
R = 'raw/'; OUT = '../../../../../tools/art/pixellab/'
def ld(n): return Image.open(R + n + '.png').convert('RGBA')
def flash(im):
    o = im.copy(); px = o.load()
    for y in range(o.height):
        for x in range(o.width):
            r, g, b, a = px[x, y]
            if a: px[x, y] = ((r + 510) // 3, (g + 510) // 3, (b + 510) // 3, a)
    return o
def fade(im, k):
    o = im.copy(); a = o.getchannel('A').point(lambda v: int(v * k)); o.putalpha(a); return o
def despeck(im, minsize=12):
    """drop detached blobs smaller than minsize (animate_image leaves stray specks)."""
    o = im.copy(); p = o.load(); W, H = o.size; seen = set()
    for y in range(H):
        for x in range(W):
            if p[x, y][3] and (x, y) not in seen:
                comp, st = [], [(x, y)]; seen.add((x, y))
                while st:
                    cx, cy = st.pop(); comp.append((cx, cy))
                    for nx, ny in ((cx+1,cy),(cx-1,cy),(cx,cy+1),(cx,cy-1),(cx+1,cy+1),(cx-1,cy-1),(cx+1,cy-1),(cx-1,cy+1)):
                        if 0 <= nx < W and 0 <= ny < H and (nx, ny) not in seen and p[nx, ny][3]:
                            seen.add((nx, ny)); st.append((nx, ny))
                if len(comp) < minsize:
                    for q in comp: p[q] = (0, 0, 0, 0)
    return o
def shadow(im, cx, cy, rx, ry, a):
    # same look as tools/art/common.ground_shadow: colour (27,22,38), ellipse
    sh = Image.new('RGBA', im.size); p = sh.load()
    for y in range(-ry, ry + 1):
        for x in range(-rx, rx + 1):
            if (x / rx) ** 2 + (y / ry) ** 2 <= 1 and 0 <= cx + x < im.width and 0 <= cy + y < im.height:
                p[cx + x, cy + y] = (27, 22, 38, a)
    sh.alpha_composite(im); return sh
# key: (prefix, walk count, death count, shadow, post)
C = {'enemy_gutter_ghoul': ('gh', 6, 6, (24, 40, 10, 2, 90), despeck),
     'enemy_peasant':      ('pe', 4, 4, (24, 40, 9, 2, 90), None),
     'enemy_neon_moth':    ('mo', 6, 6, (16, 28, 6, 2, 70), None),
     'enemy_smog_wraith':  ('sm', 6, 6, (16, 28, 6, 2, 70), None),
     'enemy_crow':         ('cr', 4, 4, (16, 28, 4, 1, 90), None),
     'enemy_wisp':         ('wi', 4, 4, (16, 28, 6, 2, 70), None)}
for key, (p, nw, nd, sh, post) in C.items():
    os.makedirs(OUT + key, exist_ok=True)
    fr = {'walk': [ld(f'{p}_walk_{i}') for i in range(1, nw + 1)],
          'death': [ld(f'{p}_death_{i}') for i in range(1, nd + 1)]}
    if key == 'enemy_wisp':   # its death did not fizzle out: fade it locally
        fr['death'] = [fade(f, k) for f, k in zip(fr['death'], (1, .75, .5, .25))]
    if post: fr = {a: [post(f) for f in fs] for a, fs in fr.items()}
    fr['hurt'] = [flash(fr['walk'][0])]
    for an, fs in fr.items():
        for i, f in enumerate(fs): shadow(f, *sh).save(f'{OUT}{key}/{key}_{an}_{i}.png')
    print(key, {a: len(f) for a, f in fr.items()})
# elites on a 64x70 canvas, feet (32, 64) (ground_offset (0, -29) in data/enemies.json; the user's choice: full size)
E = {'enemy_bouncer': ('bo', {'walk': [f'bo_walk_{i}' for i in range(1, 7)], 'plant': ['bo_pc_1', 'bo_pc_2'],
                              'charge': ['bo_pc_3', 'bo_pc_4'], 'death': [f'bo_death_{i}' for i in range(1, 7)]}, (30, 64, 15, 4, 90)),
     'enemy_scarecrow_elite': ('sc', {'walk': [f'sc_walk_{i}' for i in range(1, 7)],
                                      'death': [f'sc_death_{i}' for i in range(1, 7)]}, (32, 64, 8, 2, 90))}
for key, (p, anims, sh) in E.items():
    os.makedirs(OUT + key, exist_ok=True)
    fr = {a: [ld(n) for n in ns] for a, ns in anims.items()}
    fr['hurt'] = [flash(fr['walk'][0])]
    for an, fs in fr.items():
        for i, f in enumerate(fs): shadow(f, *sh).save(f'{OUT}{key}/{key}_{an}_{i}.png')
    print(key, {a: len(f) for a, f in fr.items()})
