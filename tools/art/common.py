"""Shared palette + pixel helpers for the top-down survivor kit."""
import math
from PIL import Image, ImageDraw

P = dict(
    k="#1b1626",
    g1="#a2e05a", g2="#63c74d", g3="#3e8948", g4="#265c42", g5="#1d4535",
    d1="#f2c48a", d2="#e4a672", d3="#b86f50", d4="#733e39",
    s0="#e8edf4", s1="#c0cbdc", s2="#8b9bb4", s3="#5a6988", s4="#3a4466", s5="#262b44",
    r1="#ff7a7a", r2="#e43b44", r3="#a22633",
    o1="#f77622", y1="#feae34", y2="#fee761", w="#ffffff",
    b1="#2ce8f5", b2="#0099db", b3="#124e89",
    m1="#f5a3c7", m2="#b55088", m3="#68386c",
)


def rgba(h, a=255):
    h = P.get(h, h).lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def new(w, h): return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def put(img, x, y, col, a=255):
    x, y = int(round(x)), int(round(y))
    if col and getattr(img, 'x0', 0) <= x < img.width and getattr(img, 'y0', 0) <= y < img.height: img.putpixel((x, y), rgba(col, a))


def norm(rows, w=16): return [r.ljust(w, ".")[:w] for r in rows]


def paint(img, rows, cmap, ox=0, oy=0):
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in cmap and cmap[ch]: put(img, ox + x, oy + y, cmap[ch])


def outline(img, col="k"):
    src = img.load(); out = img.copy(); o = out.load(); W, H = img.size
    for y in range(H):
        for x in range(W):
            if src[x, y][3] == 0 and any(0 <= x + a < W and 0 <= y + b < H and src[x + a, y + b][3] > 40
                                         for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                o[x, y] = rgba(col)
    return out


def halo(img, col, alpha=120):
    """soft 1px glow outside the silhouette (used for mythic gear)."""
    src = img.load(); g = new(*img.size); W, H = img.size
    for y in range(H):
        for x in range(W):
            if src[x, y][3] == 0 and any(0 <= x + a < W and 0 <= y + b < H and src[x + a, y + b][3]
                                         for a in (-1, 0, 1) for b in (-1, 0, 1)):
                put(g, x, y, col, alpha)
    return Image.alpha_composite(g, img)


BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def blob(img, cx, cy, rx, ry, ramp, light=(-0.6, -0.8)):
    for y in range(img.height):
        for x in range(img.width):
            nx, ny = (x + .5 - cx) / rx, (y + .5 - cy) / ry
            if nx * nx + ny * ny <= 1:
                t = nx * light[0] + ny * light[1]
                v = (1 - t) / 2 * len(ramp) + (BAYER[y % 4][x % 4] / 16 - .5) * .8
                put(img, x, y, ramp[len(ramp) - 1 - int(max(0, min(len(ramp) - 1, v)))])


def line(img, x0, y0, x1, y1, col):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n + 1):
        t = i / n; put(img, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, col)


def poly(img, pts, col):
    ImageDraw.Draw(img).polygon(pts, fill=rgba(col))


def crop_center(img, size=16):
    bb = img.getbbox(); out = new(size, size)
    if not bb: return out
    part = img.crop(bb); out.paste(part, ((size - part.width) // 2, (size - part.height) // 2), part)
    return out


class Off:
    """Draw into a padded canvas using the original (unpadded) coordinates."""
    def __init__(self, im, ox, oy):
        self.im, self.ox, self.oy = im, ox, oy
        self.x0, self.y0, self.width, self.height = -ox, -oy, im.width - ox, im.height - oy
    def putpixel(self, xy, c): self.im.putpixel((xy[0] + self.ox, xy[1] + self.oy), c)


# ================================================================== shared creature shading (creature art pass, Dec 2026)
# Every creature uses these rules so the cast looks like one style:
#   * 3 tones per material (hi, mid, lo); parts are drawn FLAT in the mid colour and shade() lights them,
#   * light from the TOP LEFT: top and left edges of a material turn hi, bottom and right edges turn lo
#     (plus a dithered second lo band one pixel further in, so big forms read as round),
#   * a dark outline round every layer (so a front arm reads over the body),
#   * an optional neon RIM light on the right-hand silhouette edge for city creatures (light from the signs).
OUTLINE = "#140e1c"


class Ramp(tuple):
    """(hi, mid, lo); draw with ramp.mid, shade() does the rest."""
    def __new__(cls, hi, mid, lo): return super().__new__(cls, (hi, mid, lo))
    hi = property(lambda s: s[0]); mid = property(lambda s: s[1]); lo = property(lambda s: s[2])


def shade(img, ramps):
    """3-tone shading, light from the top left. Only pixels in a ramp's mid colour change; details in other
    colours (eyes, teeth, stitches) stay as drawn."""
    src = img.load(); out = img.copy(); o = out.load(); W, H = img.size
    table = {rgba(r.mid)[:3]: (rgba(r.hi), rgba(r.lo)) for r in ramps}
    def same(x, y, c): return 0 <= x < W and 0 <= y < H and src[x, y][3] > 0 and src[x, y][:3] == c
    for y in range(H):
        for x in range(W):
            p = src[x, y]
            if p[3] == 0 or p[:3] not in table: continue
            c = p[:3]; hi, lo = table[c]
            lit = not same(x - 1, y, c) or not same(x, y - 1, c)
            dark = not same(x + 1, y, c) or not same(x, y + 1, c) or not same(x + 1, y + 1, c)
            if lit and not dark: o[x, y] = hi[:3] + (p[3],)
            elif dark and not lit: o[x, y] = lo[:3] + (p[3],)
            elif not lit and not dark and (x + y) % 2 == 0 and (not same(x + 2, y + 1, c) or not same(x + 1, y + 2, c)):
                o[x, y] = lo[:3] + (p[3],)
    return out


def rim(img, col, line_col=OUTLINE):
    """neon rim light: the outermost right-hand pixels of the silhouette take the neon colour."""
    src = img.load(); out = img.copy(); o = out.load(); W, H = img.size; lc = rgba(line_col)[:3]
    def empty(x, y): return not (0 <= x < W and 0 <= y < H) or src[x, y][3] == 0
    for y in range(H):
        for x in range(W):
            p = src[x, y]
            if p[3] == 0 or p[:3] == lc: continue
            for dx, dy in ((1, 0), (1, 1)):
                nx, ny = x + dx, y + dy
                if empty(nx, ny) or (src[nx, ny][:3] == lc and empty(nx + dx, ny + dy)):
                    o[x, y] = rgba(col, p[3]); break
    return out


def finish(layers, ramps, rim_col=None):
    """layers back to front, each drawn flat: shade each, outline each (so it reads over the one behind),
    stack them, then add the rim light on the outer right edge."""
    out = new(*layers[0].size)
    for L in layers:
        if L.getbbox(): out.alpha_composite(outline(shade(L, ramps), OUTLINE))
    return rim(out, rim_col) if rim_col else out


def pmap(img, rows, cmap, ox, oy, flip=False):
    """stamp a pixel map (text grid of colour codes) with its top-left at (ox, oy); '.' is empty."""
    w = max(len(r) for r in rows)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            c = cmap.get(ch)
            if c: put(img, ox + (w - 1 - x if flip else x), oy + y, c)


def limb(img, pts, widths, col):
    """a tapered limb through points pts with widths (one per point), drawn flat in col."""
    for (x0, y0), (x1, y1), w0, w1 in zip(pts, pts[1:], widths, widths[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for i in range(n + 1):
            t = i / n; cx, cy, r = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, (w0 + (w1 - w0) * t) / 2
            for yy in range(int(cy - r - 1), int(cy + r + 2)):
                for xx in range(int(cx - r - 1), int(cx + r + 2)):
                    if (xx + .5 - cx) ** 2 + (yy + .5 - cy) ** 2 <= r * r: put(img, xx, yy, col)


def ell(img, cx, cy, rx, ry, col):
    """flat filled ellipse."""
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1: put(img, x, y, col)


def ground_shadow(img, cx, cy, rx, ry, a=90):
    for y in range(-ry, ry + 1):
        for x in range(-rx, rx + 1):
            if (x / rx) ** 2 + (y / ry) ** 2 <= 1: put(img, cx + x, cy + y, "k", a)


def tilt(img, deg, pivot):
    """rotate a finished frame round pivot (nearest neighbour, so it stays pixel art)."""
    return img.rotate(deg, resample=Image.NEAREST, center=pivot)
