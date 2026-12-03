"""Lift the colours of dark PixelLab sprites so they stand off the night background; the darkest outline stays."""
import colorsys
from PIL import Image
GAMMA = {'minion_brute': .7, 'minion_skeleton': .8,
         'summon_banner': .6, 'minion_flask_carrier': .7}
OUT = (24, 14, 28)   # outline colour, close to the game's OUTLINE
def lift(im, g, outline=.14):
    """lift the fill (V ** g, hue and saturation kept) and redraw the outer edge as a near-black outline."""
    o = im.copy(); p = o.load(); src = im.load(); W, H = o.size
    solid = lambda x, y: 0 <= x < W and 0 <= y < H and src[x, y][3] >= 128 and src[x, y][3] != 90
    for y in range(o.height):
        for x in range(o.width):
            r, gg, b, a = p[x, y]
            if a < 128 or a == 90: continue
            if not all(solid(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                h, s, v = colorsys.rgb_to_hsv(r / 255, gg / 255, b / 255)
                if v < .45: p[x, y] = OUT + (a,); continue
            h, s, v = colorsys.rgb_to_hsv(r / 255, gg / 255, b / 255)
            if v <= outline: continue
            v2 = v ** g; s2 = s
            r2, g2, b2 = colorsys.hsv_to_rgb(h, s2, v2)
            p[x, y] = (round(r2 * 255), round(g2 * 255), round(b2 * 255), a)
    return o
if __name__ == '__main__':
    from PIL import ImageDraw
    S = 4; BG = (58, 56, 68, 255); A = '../../../../../art/'
    rows = []
    for k, g in GAMMA.items():
        an = 'fly' if 'carrier' in k else 'idle' if 'banner' in k else 'walk'
        im = Image.open(f'{A}{k}/{k}_{an}_0.png').convert('RGBA'); rows.append((k, im, lift(im, g)))
    W = 2 * (40 * S + 20) + 3 * 50 + 200; sh = Image.new('RGBA', (W, len(rows) * (44 * S + 20) + 20), BG); d = ImageDraw.Draw(sh)
    for i, (k, a, b) in enumerate(rows):
        y = 20 + i * (44 * S + 20); d.text((4, y - 14), f'{k}: now | brightened (4x) | game size', fill=(255, 210, 120))
        for j, im in enumerate((a, b)):
            sh.alpha_composite(im.resize((im.width * S, im.height * S), 0), (4 + j * (40 * S + 20), y))
            sh.alpha_composite(im, (2 * (40 * S + 20) + 40 + j * 50, y + 60))
    sh.save('_bright_test.png')
