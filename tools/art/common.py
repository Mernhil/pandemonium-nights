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
