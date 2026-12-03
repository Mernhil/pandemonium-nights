from PIL import Image, ImageDraw
from place import K
A = '../../../../../art/'; S = 4; BG = (58, 56, 68, 255)
cells = []
for key, (p, (W, H), g) in K.items():
    cur = Image.open(f'{A}{key}/{key}_{"fly" if "carrier" in key else "idle"}_0.png').convert('RGBA')
    new = Image.open(f'raw/{p}_placed.png').convert('RGBA'); cells.append((key, cur, new))
cw, ch = 2 * 80 * S + 40, 80 * S + 40
sh = Image.new('RGBA', (cw * 2, ch * 5 + 30), BG); d = ImageDraw.Draw(sh)
d.text((8, 8), 'Summons: left = current (code-drawn), right = PixelLab (one try each). 4x, same canvas and ground line (yellow).', fill=(230, 230, 230))
for n, (key, cur, new) in enumerate(cells):
    x0, y0 = (n % 2) * cw, 30 + (n // 2) * ch
    d.text((x0 + 8, y0 + 4), f'{n + 1}. {key}  ({cur.width}x{cur.height})', fill=(255, 210, 120))
    gy = y0 + 20 + 80 * S - (80 - cur.height) * S   # canvas bottom aligned
    for i, im in enumerate((cur, new)):
        x = x0 + 8 + i * (80 * S + 16); y = y0 + 20 + (80 - im.height) * S
        d.rectangle((x - 1, y - 1, x + im.width * S, y + im.height * S), outline=(90, 88, 104))
        sh.alpha_composite(im.resize((im.width * S, im.height * S), 0), (x, y))
        g = K[key][2][1]
        if g is not None: d.line((x, y + g * S + S, x + im.width * S, y + g * S + S), fill=(255, 220, 80))
sh.save('../review_images.png'); print(sh.size)
