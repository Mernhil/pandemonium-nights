"""review sheet: current idle_0 vs new PixelLab base placed on 48x44 with the feet at (24, 39)."""
from PIL import Image, ImageDraw
ks = [l.split()[0] for l in open('jobs.txt')]
def place(k):
    im = Image.open(f'raw/{k}_base.png').convert('RGBA'); bb = im.getbbox()
    c = Image.new('RGBA', (48, 44)); c.alpha_composite(im, (8, 40 - bb[3])); return c, bb
S = 4; W, H = 48 * S, 44 * S
sh = Image.new('RGBA', (W * 2 * 4 + 40, (H + 16) * 4), (52, 50, 62, 255)); d = ImageDraw.Draw(sh)
for i, k in enumerate(ks):
    x = (i % 4) * (W * 2 + 10); y = (i // 4) * (H + 16)
    cur = Image.open(f'../../../../../art/{k}/{k}_idle_0.png').convert('RGBA')
    new, bb = place(k)
    for j, im in enumerate((cur, new)):
        sh.alpha_composite(im.resize((W, H), 0), (x + j * W, y + 16))
    d.line([(x, y + 16 + 39 * S + S), (x + 2 * W, y + 16 + 39 * S + S)], fill=(90, 90, 110))
    d.text((x + 2, y + 2), f'{i+1}. {k}  (current | new {bb[2]-bb[0]}x{bb[3]-bb[1]})', fill='white')
sh.save('../review_bodies.png'); print(sh.size)
