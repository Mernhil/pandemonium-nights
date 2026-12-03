"""Comparison sheets (current vs PixelLab) and a side-by-side video at game scale. Run from the repo root.
Summons phase. Old frames: work/old/<key>/ (exported from git HEAD before the swap); new: art/<key>/."""
import os, re, subprocess
from PIL import Image, ImageDraw
P = 'docs/previews/pixellab/summons/'; OLD = P + 'work/old/'; A = 'art/'
KEYS = {  # key: (old ground point, new ground point, animations)
    'minion_skeleton': ((16, 29), (16, 29), ['idle', 'walk', 'attack', 'hurt', 'death']),
    'minion_brute': ((24, 39), (24, 39), ['idle', 'walk', 'attack', 'hurt', 'death']),
    'summon_doctor_golem': ((32, 58), (32, 58), ['idle', 'walk', 'attack', 'hurt', 'death']),
    'summon_bone_colossus': ((40, 74), (40, 74), ['idle', 'walk', 'attack', 'hurt', 'death']),
    'summon_guardian': ((24, 39), (24, 39), ['idle', 'walk', 'attack', 'hurt', 'death']),
    'summon_imp': ((12, 22), (12, 22), ['idle', 'walk', 'attack', 'hurt', 'death']),
    'summon_footman': ((20, 37), (20, 37), ['idle', 'walk', 'attack', 'hurt', 'death']),
    'minion_flask_carrier': ((12, 21), (16, 29), ['fly', 'drop']),
    'summon_banner': ((10, 42), (10, 42), ['idle']),
    'summon_sun_standard': ((10, 42), (10, 42), ['idle'])}
def frames(d, key, an):
    out, i = [], 0
    while os.path.exists(f'{d}{key}/{key}_{an}_{i}.png'):
        out.append(Image.open(f'{d}{key}/{key}_{an}_{i}.png').convert('RGBA')); i += 1
    return out
BG = (58, 56, 68, 255)
for key, (go, gn, anims) in KEYS.items():
    S = 3 if key == 'summon_bone_colossus' else 4
    cw, ch = 80 * S + 8, 80 * S + 8
    rows = [(an, frames(OLD, key, an), frames(A, key, an)) for an in anims]
    W = 90 + max(len(n) for _, _, n in rows) * cw; H = 30 + len(rows) * (2 * ch + 20)
    sh = Image.new('RGBA', (W, H), BG); d = ImageDraw.Draw(sh)
    d.text((8, 8), f'{key}: top = current (code-drawn), bottom = PixelLab. {S}x, both stood on the same ground line.', fill=(230, 230, 230))
    y = 30
    for an, old, new in rows:
        d.text((8, y), f'{an} ({len(new)})', fill=(255, 210, 120)); y += 16
        for lab, fs, g in (('current', old, go), ('PixelLab', new, gn)):
            d.text((8, y + ch // 2), lab, fill=(200, 200, 200))
            for i, f in enumerate(fs):
                x = 90 + i * cw; base_y = y + ch - 4 * S   # ground line
                big = f.resize((f.width * S, f.height * S), Image.NEAREST)
                sh.alpha_composite(big, (x + 40 * S - g[0] * S, base_y - g[1] * S))
            y += ch
        y += 4
    sh.save(P + f'compare_{key}.png'); print(key, sh.size)

# video: 640x360 sidewalk view shown at 2x, game timing from the .tres
def durations(key):
    t = open(f'{A}{key}/{key}.tres').read(); out = {}
    for blk in re.findall(r'"frames": \[(.*?)\],\s*"loop": (\w+),\s*"name": &"(\w+)",\s*"speed": ([\d.]+)', t, re.S):
        ds = [float(x) for x in re.findall(r'"duration": ([\d.]+)', blk[0])]
        out[blk[2]] = ([d / float(blk[3]) for d in ds], blk[1] == 'true')
    return out
FPS = 50
tile = Image.open(A + 'tiles/terrain_city_sidewalk.png').convert('RGBA')
bg = Image.new('RGBA', (640, 360)); tiles = [tile.crop((64, r * 16, 80, r * 16 + 16)) for r in range(4)]
for y in range(0, 360, 16):
    for x in range(0, 640, 16): bg.alpha_composite(tiles[(x * 7 + y * 3) // 16 % 4], (x, y))
hero = Image.open(A + 'mage/mage_idle_0.png').convert('RGBA')
ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1280x720', '-r', str(FPS), '-i', '-',
                       '-pix_fmt', 'yuv420p', '-crf', '18', P + 'compare_ingame.mp4'], stdin=subprocess.PIPE)
for key, (go, gn, anims) in KEYS.items():
    dur = durations(key)
    for an in anims:
        ds, loop = dur[an]; old, new = frames(OLD, key, an), frames(A, key, an)
        seq = []
        for r in range(3 if loop else 1):
            for i, t in enumerate(ds): seq += [i] * max(1, round(t * FPS))
        seq += [len(ds) - 1] * int(0.6 * FPS)
        for i in seq:
            im = bg.copy(); dr = ImageDraw.Draw(im)
            for x, fs, g, lab in ((200, old, go, 'current'), (440, new, gn, 'PixelLab')):
                im.alpha_composite(fs[i], (x - g[0], 230 - g[1])); dr.text((x - 22, 250), lab, fill=(255, 255, 255, 255))
            im.alpha_composite(hero, (320 - 24, 230 - 39))
            dr.text((10, 8), f'{key}  {an}  ({len(ds)} frames)  - game scale, sidewalk tiles, no night lighting', fill=(255, 230, 150, 255))
            ff.stdin.write(im.resize((1280, 720), Image.NEAREST).tobytes())
ff.stdin.close(); ff.wait(); print('video', ff.returncode)
