"""PixelLab main-menu slot machine (raw.png, Pro Flash 200x240, 1 try) -> game frames, the sprite as drawn.
User (3 Dec 2026): only add the lever animation, touch nothing else. The only other change is the dark inside of
the screen (x 58..126, y 72..123 = 69x52) made transparent, because the menu reel scrolls behind it.
pull = the lever, pixel for pixel, moved down and back. Run from this folder."""
import os
from PIL import Image

OUT = '../../../../../tools/art/pixellab/hub_machine/'
raw = Image.open('raw.png').convert('RGBA')
LEVER_X = 140                                  # cabinet ends at x 139, the lever is right of it
SX0, SY0, SX1, SY1 = 58, 72, 126, 123           # screen inside (inclusive)

body = raw.copy(); lever = Image.new('RGBA', raw.size)
for y in range(raw.height):
    for x in range(raw.width):
        if x >= LEVER_X: lever.putpixel((x, y), raw.getpixel((x, y))); body.putpixel((x, y), (0, 0, 0, 0))
        elif SX0 <= x <= SX1 and SY0 <= y <= SY1: body.putpixel((x, y), (0, 0, 0, 0))

HINGE_Y = 108                                   # lever rows from here down (the hinge) stay put
arm = lever.crop((0, 0, raw.width, HINGE_Y)); hinge = lever.crop((0, HINGE_Y, raw.width, raw.height))

def frame(drop=0):
    """the arm (knob + shaft) slides down `drop` px behind the fixed hinge."""
    c = body.copy(); c.alpha_composite(arm, (-round(drop / 8), drop)); c.alpha_composite(hinge, (0, HINGE_Y)); return c  # along the shaft (1 px left per 8 down)

os.makedirs(OUT, exist_ok=True)
seq = {'idle': [frame(), frame()], 'pull': [frame(), frame(8), frame(16), frame(8), frame()],
       'jackpot': [frame(), frame(), frame(), frame()]}
for an, fs in seq.items():
    for i, f in enumerate(fs): f.save(f'{OUT}hub_machine_{an}_{i}.png')
print('reel window', (SX0, SY0, SX1 - SX0 + 1, SY1 - SY0 + 1))
