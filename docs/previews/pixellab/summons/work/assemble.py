"""Summons phase: map PixelLab animate_image frames (raw/<p>_<anim>_<i>.png, 0 = input) onto the game's frame names.
Run from this folder. Local fixes: idle breathing, hurt flash, fades, colossus walk dust, ground shadows."""
import os
from PIL import Image
from bright import GAMMA, lift
from footman_fix import fix as fm_fix, base_face as fm_face   # footman: Butler coat colours, outline, try 1's face on every frame (user, 3 Dec)   # dark sprites lifted for the night background (user, 3 Dec)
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
    o = im.copy(); o.putalpha(o.getchannel('A').point(lambda v: int(v * k))); return o
def breathe(im):
    """idle frame 2: everything above the hips 1 px lower (feet stay)."""
    bb = im.getbbox(); cut = bb[1] + (bb[3] - bb[1]) * 55 // 100
    o = Image.new('RGBA', im.size); o.alpha_composite(im.crop((0, cut, im.width, im.height)), (0, cut))
    o.alpha_composite(im.crop((0, 0, im.width, cut)), (0, 1)); return o
def undust(im, y0):
    """drop the grey dust puffs animate_image added at the colossus' feet (neutral greys, r~g~b)."""
    o = im.copy(); p = o.load()
    for y in range(y0, o.height):
        for x in range(o.width):
            r, g, b, a = p[x, y]
            if a and max(r, g, b) - min(r, g, b) <= 4 and r >= 140: p[x, y] = (0, 0, 0, 0)
    return despeck(o, 10)
def despeck(im, minsize):
    """drop detached blobs smaller than minsize (dust leftovers)."""
    o = im.copy(); p = o.load(); W, H = o.size; seen = set()
    for y in range(H):
        for x in range(W):
            if p[x, y][3] and (x, y) not in seen:
                comp, st = [], [(x, y)]; seen.add((x, y))
                while st:
                    cx, cy = st.pop(); comp.append((cx, cy))
                    for nx in (cx - 1, cx, cx + 1):
                        for ny in (cy - 1, cy, cy + 1):
                            if 0 <= nx < W and 0 <= ny < H and (nx, ny) not in seen and p[nx, ny][3]:
                                seen.add((nx, ny)); st.append((nx, ny))
                if len(comp) < minsize:
                    for q in comp: p[q] = (0, 0, 0, 0)
    return o
def shadow(im, cx, cy, rx, ry, a=90, key=None):
    if key in GAMMA: im = lift(im, GAMMA[key])
    # same look as tools/art/common.ground_shadow: colour (27,22,38), ellipse
    sh = Image.new('RGBA', im.size); p = sh.load()
    for y in range(-ry, ry + 1):
        for x in range(-rx, rx + 1):
            if (x / rx) ** 2 + (y / ry) ** 2 <= 1 and 0 <= cx + x < im.width and 0 <= cy + y < im.height:
                p[cx + x, cy + y] = (27, 22, 38, a)
    sh.alpha_composite(im); return sh
# key: (prefix, attack frames (wind-up, hit, recovery), death fades, shadow)
B = {'minion_skeleton':      ('sk', (1, 4, 0), None, (16, 29, 5, 1)),
     'minion_brute':         ('br', (1, 2, 3), None, (24, 39, 10, 2)),
     'summon_doctor_golem':  ('go', (3, 4, 0), None, (32, 58, 14, 3)),
     'summon_bone_colossus': ('co', (1, 4, 3), (1, 1, 1, .7, .4, .15), (40, 74, 16, 3)),
     'summon_guardian':      ('gu', (1, 2, 3), (1, 1, .8, .55, .3, .1), (24, 39, 8, 2)),
     'summon_imp':           ('imv1', (1, 2, 3), (1, 1, 1, .6, .3, .1), (12, 22, 5, 1)),
     'summon_footman':       ('fo', (2, 3, 4), None, (20, 37, 7, 1))}
for key, (p, atk, fades, sh) in B.items():
    os.makedirs(OUT + key, exist_ok=True)
    walk = [ld(f'{p}_walk_{i}') for i in range(1, 7)]
    if p == 'co': walk = [undust(f, 60) for f in walk]
    base = ld(f'{p}_walk_0')
    fr = {'idle': [base, breathe(base)], 'walk': walk,
          'attack': [ld(f'{p}_attack_{i}') for i in atk],
          'death': [ld(f'{p}_death_{i}') for i in range(1, 7)]}
    if fades: fr['death'] = [fade(f, k) for f, k in zip(fr['death'], fades)]
    if key == 'summon_footman':
        fm_base = fm_fix(ld('footman_placed'))[0]
        fr = {a: [fm_fix(f)[0] for f in fs] for a, fs in fr.items()}
        fr = {a: [fm_face(f, fm_base) if a != 'death' or i < 2 else f for i, f in enumerate(fs)] for a, fs in fr.items()}
    fr['hurt'] = [flash(fr['walk'][0])]
    for an, fs in fr.items():
        for i, f in enumerate(fs): shadow(f, *sh, key=key).save(f'{OUT}{key}/{key}_{an}_{i}.png')
    print(key, {a: len(f) for a, f in fr.items()})
# flask carrier: 32x32 balloon, shadow (16, 29) = node position (offset (0, -13) in poison_flasks.gd)
key = 'minion_flask_carrier'; os.makedirs(OUT + key, exist_ok=True)
fr = {'fly': [ld(f'ca_fly_{i}') for i in range(1, 5)], 'drop': [ld('ca_drop_1'), ld('ca_drop_2')]}
for an, fs in fr.items():
    for i, f in enumerate(fs): shadow(f, 16, 29, 5, 1, 80, key).save(f'{OUT}{key}/{key}_{an}_{i}.png')
# banners 20x44, ground (10, 42)
for key, p, idx in (('summon_banner', 'ba', (0, 1)), ('summon_sun_standard', 'su', (0, 2))):
    os.makedirs(OUT + key, exist_ok=True)
    for i, n in enumerate(idx): shadow(ld(f'{p}_idle_{n}'), 9, 42, 5, 1, key=key).save(f'{OUT}{key}/{key}_idle_{i}.png')
print('done')
