"""Dash art.

hud_dash_pip_full / hud_dash_pip_empty  7x7 diamonds under the health bar (one per dash charge)
fx_dash_dust  24x12 one-shot ground puff where a dash starts (4 frames), ground centre (12, 9)
The hero's own after-images are drawn in code from the hero sprite (tinted per hero).
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import new, put, outline


def pip(full):
    img = new(7, 7)
    for y in range(7):
        for x in range(7):
            d = abs(x - 3) + abs(y - 3)
            if d <= 3:
                if full:
                    col = "#fff2c8" if d <= 1 and y <= 3 else ("#f0c040" if y < 4 else "#b07818")
                else:
                    col = "#3a3550" if d < 3 else "#5a5478"
                put(img, x, y, col)
    return img


def dust(f):
    img = new(32, 20)                                       # 32x20, ground centre (16, 13): the last puffs are whole
    spread = 3 + f * 2.5
    alpha = (230, 190, 130, 70)[f]
    for k in range(6):
        a = math.pi * (0.1 + 0.8 * k / 5)
        cx = 16 + math.cos(a) * spread * (1 if k % 2 else -1)
        cy = 13 - abs(math.sin(a)) * spread * 0.35 - f * 0.5
        r = 2.4 + f * 0.6 - (k % 3) * 0.4
        for y in range(int(cy - r), int(cy + r) + 1):
            for x in range(int(cx - r), int(cx + r) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    put(img, x, y, "#d8cdb8" if y < cy else "#9a8f7c", alpha)
    return img


def build_dash():
    S, A = {}, {}
    S["hud_dash_pip_full"] = outline(pip(True), "#1b1626")
    S["hud_dash_pip_empty"] = pip(False)
    names = []
    for f in range(4):
        n = f"fx_dash_dust_{f}"; S[n] = dust(f); names.append(n)
    A["fx_dash_dust"] = dict(frames=names, ms=[50, 60, 70, 80], loop=False)
    return S, A
