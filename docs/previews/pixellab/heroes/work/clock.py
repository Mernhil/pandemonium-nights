"""Time Master: erase PixelLab's ring and put the code-drawn clock_halo (tools/art/butler_tree.py) behind the head."""
import sys, os
sys.path.insert(0, os.path.abspath('../../../../../tools/art'))
from PIL import Image
import butler_tree as bt
from heroes import OX, OY

def halo():
    im = bt.clock_halo('idle', 0); cx, cy = OX + 9, OY + 3 + bt.drop_of('idle', 0)
    return im, int(cx), int(cy)

def erase_ring(im):
    """the 36x36 PixelLab base: the ring sits at x<=12, y<=8, apart from the head."""
    o = im.copy(); p = o.load()
    for y in range(0, 9):
        for x in range(0, 13): p[x, y] = (0, 0, 0, 0)
    return o

def with_clock(frame48, head_c):
    """frame48: 48x44 frame; head_c: (x, y) of the head centre in that frame."""
    h, cx, cy = halo()
    tmp = Image.new('RGBA', (frame48.width + 64, frame48.height + 64))
    tmp.alpha_composite(h, (32 + head_c[0] - 1 - cx, 32 + head_c[1] - 1 - cy))
    out = tmp.crop((32, 32, 32 + frame48.width, 32 + frame48.height)); out.alpha_composite(frame48); return out

if __name__ == '__main__':
    b = erase_ring(Image.open('raw/demon_butler_master_base.png').convert('RGBA'))
    bb = b.getbbox(); f = Image.new('RGBA', (48, 44)); ox, oy = 6, 40 - bb[3]; f.alpha_composite(b, (ox, oy))
    res = with_clock(f, (18 + ox, 8 + oy)); res.save('raw/demon_butler_master_clock48.png')
    cur = Image.open('../../../../../art/demon_butler_master/demon_butler_master_idle_0.png').convert('RGBA')
    sh = Image.new('RGBA', (48 * 3 * 6, 44 * 6), (52, 50, 62, 255))
    old = Image.new('RGBA', (48, 44)); ob = Image.open('raw/demon_butler_master_base.png').convert('RGBA'); old.alpha_composite(ob, (ox, oy))
    for i, im in enumerate((cur, old, res)): sh.alpha_composite(im.resize((288, 264), 0), (i * 288, 0))
    sh.save('../review_master_clock.png')
