"""One look for every creature (user, 3 Dec 2026): same colours, but lit up like the PixelLab sprites with full colour.

Run by build_art.py on every creature after the PixelLab swap:
- pixels are solid: soft fringe pixels (alpha < 110) go, the rest become fully opaque. Soft ground shadows stay.
- edge pixels that are already dark become near-black ink, so every creature has the same dark outline.
- creatures whose colours are dull (mean saturation under TARGET) get more saturation and contrast, the same
  factor on every frame of that creature; creatures that are already vivid keep their colours.
Ghosts and accessory overlays are left alone (SKIP).
"""
import colorsys

TARGET, MAX_SAT, CONTRAST = 0.55, 1.4, 1.15
SKIP = ("mage_lich_ghost", "mage_necro_acc_ghost_spirits")
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def _is_shadow(r, g, b, a):
    return a < 250 and (r + g + b) / 3 < 60 and max(r, g, b) - min(r, g, b) < 30


def _mean_sat(frames):
    tot = n = 0
    for im in frames:
        for r, g, b, a in im.getdata():
            if a >= 250: tot += colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)[1]; n += 1
    return tot / n if n else TARGET


def _frame(im, sat, con):
    im = im.copy(); W, H = im.size; p = im.load()
    for y in range(H):
        for x in range(W):
            r, g, b, a = p[x, y]
            if a == 0 or _is_shadow(r, g, b, a): continue
            if a < 110: p[x, y] = (0, 0, 0, 0); continue
            if sat > 1.0:
                h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
                s = min(1.0, s * sat); v = min(1.0, max(0.0, (v - .5) * con + .5))
                r, g, b = (round(c * 255) for c in colorsys.hsv_to_rgb(h, s, v))
            p[x, y] = (r, g, b, 255)
    solid = lambda x, y: 0 <= x < W and 0 <= y < H and p[x, y][3] == 255
    ink = []
    for y in range(H):
        for x in range(W):
            if solid(x, y) and not all(solid(x + dx, y + dy) for dx, dy in N4):
                r, g, b, _ = p[x, y]
                if (r + g + b) / 3 < 110: ink.append((x, y, (r // 3, g // 3, b // 3, 255)))
    for x, y, c in ink: p[x, y] = c
    return im


def apply(S, keys):
    """S: frame name -> Image (changed in place); keys: creature keys, longest prefixes first. Returns {key: factor}."""
    groups = {}
    for name in S:
        for k in keys:
            if name.startswith(k + "_"): groups.setdefault(k, []).append(name); break
    done = {}
    for k, names in groups.items():
        if k in SKIP or "_acc_" in k: continue
        sat = max(1.0, min(MAX_SAT, TARGET / max(_mean_sat([S[n].convert("RGBA") for n in names]), 0.01)))
        con = CONTRAST if sat > 1.05 else 1.0
        for n in names: S[n] = _frame(S[n].convert("RGBA"), sat, con)
        done[k] = round(sat, 2)
    return done
