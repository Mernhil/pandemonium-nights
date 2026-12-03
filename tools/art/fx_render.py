"""Shared effect renderer: one method for every effect (docs/plan_fx_unify.md, 3 Dec 2026).

pixelfx's method (github.com/patch-gg/pixelfx, MIT, see CREDITS.md), in Python:
  - a colour buffer (pixels picked from a palette ramp, dark to white: no blending between ramp steps),
  - a separate light buffer (additive glow), composited on top: over transparency the light becomes
    colour with alpha (its brightest channel), so it reads as additive on the dark city ground,
  - particles that walk down a ramp as they age.
Every effect is drawn at the size it shows in the game and never scaled. An effect needed at several
sizes is drawn once per size (`sizes` below); the game picks the nearest one (GameData.sized()).
"""
import math, random
TAU = math.tau
import numpy as np
from PIL import Image


def hexc(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


# Hue-shifted ramps, dark to bright (pixelfx palettes, plus the game's family colours).
PAL = {k: [hexc(c) for c in v] for k, v in dict(
    fire=["#1f0b10", "#4a1118", "#8c1d1c", "#cc3a1a", "#f2701f", "#ffae35", "#ffe27a", "#fff8d6"],
    ember=["#1a0a0e", "#3d1012", "#701a14", "#a8301a", "#e0561e", "#ff8a2a", "#ffc46a"],
    hell=["#0c0408", "#2a0810", "#520c18", "#8a1020", "#c41a26", "#ff3a2e", "#ff8a5a", "#ffd0b0"],
    smoke=["#0e0c12", "#1d1a22", "#2e2a35", "#433e4b", "#5c5664", "#7b7484", "#a39cab"],
    arcane=["#140a26", "#2b1252", "#481c88", "#6b2cc0", "#9a48ec", "#c684ff", "#ecc8ff", "#ffffff"],
    rune=["#0a0c2a", "#161e5c", "#2a3494", "#4a52d0", "#7a74f4", "#aca4ff", "#e0dcff", "#ffffff"],
    holy=["#2a1c08", "#5a3e10", "#9a6c18", "#d8a428", "#ffd84a", "#fff09a", "#fffbe6", "#ffffff"],
    gold=["#1e1206", "#4a2c08", "#86520c", "#c48412", "#f0b424", "#ffe066", "#fff6c4", "#ffffff"],
    steel=["#0c0e14", "#1c2230", "#2e3648", "#4a5468", "#6e7a90", "#9aa6ba", "#d0d8e6", "#ffffff"],
    poison=["#0d1a0c", "#173a14", "#265e18", "#3f8a1e", "#6cb82a", "#a8e04a", "#e0ff8a", "#ffffff"],
    necro=["#04120c", "#0a2a1a", "#0f4a28", "#167a3a", "#22b04a", "#5ae070", "#b4ffb4", "#ffffff"],
    toxic_purple=["#12061a", "#2c0c3a", "#4c1462", "#741e8e", "#a032bc", "#cc6ae0", "#f0b4ff", "#ffffff"],
    blood=["#14040a", "#3a0a14", "#6a101c", "#a01824", "#d42a30", "#ff5a50", "#ff9a8a", "#ffe0d8"],
    volt=["#24160a", "#5e3a0c", "#a8680f", "#e8a218", "#ffd23c", "#fff08a", "#ffffff"],
    wine=["#12040c", "#300818", "#560c26", "#80123a", "#ae1e4c", "#d84a6a", "#f49aa8", "#ffe4e8"],
    porcelain=["#1a1c26", "#3a3e50", "#626a80", "#9098ae", "#bcc4d6", "#e2e8f2", "#ffffff"],
    teal=["#04141a", "#082e36", "#0c5058", "#127a7e", "#1aa8a2", "#4cd8c8", "#b4fff0", "#ffffff"],
    brass=["#1a1006", "#3a240a", "#664010", "#946018", "#c08a2a", "#e8b84a", "#fff0a0", "#ffffff"],
    neon=["#1a0516", "#3d0a33", "#701560", "#b0228f", "#f53cd1", "#ff86e6", "#ffd2f6", "#ffffff"],
    rope=["#140c08", "#2e1c10", "#4c3018", "#6e4a26", "#946838", "#b88c54", "#dcb87c"],
    stone=["#0e0e12", "#1c1c24", "#2c2c38", "#42424f", "#5c5c6b", "#7d7d8c", "#a4a4b2", "#d0d0da"],
    dust=["#1c1610", "#33281c", "#4f3f2c", "#6e5a40", "#927a58", "#b89f78", "#dcc8a2"],
    ice=["#0c1430", "#162c5c", "#1f4f94", "#2f7fcc", "#58b4ec", "#9bdcff", "#d8f4ff", "#ffffff"],
    glass=["#0c1418", "#1a2c34", "#2c4a56", "#467080", "#6c9cae", "#a4ccdc", "#e0f6ff", "#ffffff"],
).items()}


def at(ramp, t):
    """The ramp step for t in 0..1, no blending (pixel art picks a colour)."""
    return ramp[max(0, min(len(ramp) - 1, int(t * len(ramp))))]


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Fx:
    """One frame: colour (RGBA, painted over) + light (additive RGB)."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.col = np.zeros((h, w, 4), np.float32)   # premultiplied-free RGBA, 0..255
        self.lit = np.zeros((h, w, 3), np.float32)

    # ---- colour
    def px(self, x, y, c, a=1.0):
        x, y = int(math.floor(x)), int(math.floor(y))
        if 0 <= x < self.w and 0 <= y < self.h and a > 0:
            p = self.col[y, x]
            if a >= 1 or p[3] == 0:
                p[:3] = c; p[3] = 255 * min(1, a)
                return
            na = p[3] / 255
            k = a / (a + na * (1 - a))
            p[:3] = [p[i] * (1 - k) + c[i] * k for i in range(3)]
            p[3] = 255 * (a + na * (1 - a))

    # vectorised: paint an alpha map A (0..1) over a box of the colour buffer
    def _box(self, x0, y0, x1, y1):
        x0, y0 = max(0, int(math.floor(x0))), max(0, int(math.floor(y0)))
        x1, y1 = min(self.w, int(math.ceil(x1)) + 1), min(self.h, int(math.ceil(y1)) + 1)
        if x1 <= x0 or y1 <= y0: return None
        ys, xs = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        return (slice(y0, y1), slice(x0, x1)), xs + .5, ys + .5

    def _over(self, sl, A, c):
        A = np.clip(A, 0, 1)
        if not A.any(): return
        reg = self.col[sl]; na = reg[..., 3] / 255
        k = np.where(A > 0, A / np.maximum(A + na * (1 - A), 1e-6), 0)[..., None]
        reg[..., :3] = reg[..., :3] * (1 - k) + np.array(c, np.float32) * k
        reg[..., 3] = np.where(A > 0, 255 * (A + na * (1 - A)), reg[..., 3])

    def _light(self, sl, K, c):
        self.lit[sl] += np.clip(K, 0, None)[..., None] * np.array(c, np.float32)

    def disc(self, cx, cy, r, c, a=1.0):
        self.ell(cx, cy, r, r, c, a)

    def ell(self, cx, cy, rx, ry, c, a=1.0, rot=0.0):
        rx, ry = max(rx, 0.5), max(ry, 0.5); R = max(rx, ry)
        b = self._box(cx - R - 1, cy - R - 1, cx + R + 1, cy + R + 1)
        if not b: return
        sl, xs, ys = b; dx, dy = xs - cx, ys - cy
        cs, sn = math.cos(rot), math.sin(rot)
        u, v = dx * cs + dy * sn, -dx * sn + dy * cs
        self._over(sl, ((u / rx) ** 2 + (v / ry) ** 2 <= 1) * a, c)

    def blob(self, cx, cy, rx, ry, c, a=1.0, wob=0.0, seed=0.0):
        """Ellipse with a ragged edge (puddles, scorch marks): the edge wobbles by `wob` of the radius."""
        R = max(rx, ry) * (1 + 2 * wob) + 1
        b = self._box(cx - R, cy - R, cx + R, cy + R)
        if not b: return
        sl, xs, ys = b; u, v = (xs - cx) / max(rx, .5), (ys - cy) / max(ry, .5)
        ang = np.arctan2(v, u)
        edge = 1 + wob * (np.sin(3 * ang + seed) + .6 * np.sin(7 * ang + 2.3 * seed) + .3 * np.sin(13 * ang + seed * 4))
        self._over(sl, (np.hypot(u, v) <= edge) * a, c)

    def ring(self, cx, cy, rx, ry, width, c, a=1.0, arc=None):
        """Elliptical band of `width` px; arc=(a0, a1) radians limits it."""
        R = max(rx, ry) + width
        b = self._box(cx - R - 1, cy - R - 1, cx + R + 1, cy + R + 1)
        if not b: return
        sl, xs, ys = b; dx, dy = xs - cx, ys - cy
        d = np.hypot(dx / max(rx, .5), dy / max(ry, .5))
        m = np.abs(d - 1) * min(rx, ry) <= width / 2
        if arc:
            ang = (np.arctan2(dy, dx) - arc[0]) % TAU
            span = (arc[1] - arc[0]) % TAU
            if arc[1] - arc[0] < TAU: m &= ang <= span
        self._over(sl, m * a, c)

    def line(self, x0, y0, x1, y1, c, w=1, a=1.0):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for i in range(n + 1):
            t = i / n; x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            if w <= 1: self.px(x, y, c, a)
            else: self.disc(x, y, w / 2, c, a)

    def poly(self, pts, c, a=1.0):
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            for x in range(int(min(xs)), int(max(xs)) + 1):
                if _inside(x + 0.5, y + 0.5, pts): self.px(x, y, c, a)

    def sprite(self, rows, cmap, ox, oy):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in cmap: self.px(ox + i, oy + j, cmap[ch])

    # ---- light (additive)
    def add(self, x, y, c, k):
        if 0 <= x < self.w and 0 <= y < self.h: self.lit[y, x] += np.array(c, np.float32) * k

    def glow(self, x, y, r, c, k=0.5):
        self.glow_ell(x, y, r, r, c, k)

    def glow_ell(self, x, y, rx, ry, c, k=0.5):
        if min(rx, ry) < 0.5 or k <= 0.004: return
        b = self._box(x - rx, y - ry, x + rx, y + ry)
        if not b: return
        sl, xs, ys = b; d = np.hypot((xs - x) / rx, (ys - y) / ry)
        self._light(sl, np.where(d < 1, (1 - d) ** 2 * k, 0), c)

    def glow_line(self, x0, y0, x1, y1, r, c, k=0.5):
        b = self._box(min(x0, x1) - r, min(y0, y1) - r, max(x0, x1) + r, max(y0, y1) + r)
        if not b or r < .5: return
        sl, xs, ys = b; dx, dy = x1 - x0, y1 - y0; L2 = dx * dx + dy * dy or 1e-9
        u = np.clip(((xs - x0) * dx + (ys - y0) * dy) / L2, 0, 1)
        d = np.hypot(x0 + dx * u - xs, y0 + dy * u - ys) / r
        self._light(sl, np.where(d < 1, (1 - d) ** 2 * k, 0), c)

    def glow_ring(self, x, y, rx, ry, r, c, k=0.5):
        E = max(rx, ry) + r
        b = self._box(x - E, y - E, x + E, y + E)
        if not b: return
        sl, xs, ys = b
        d = np.abs(np.hypot((xs - x) / max(rx, .5), (ys - y) / max(ry, .5)) - 1) * min(rx, ry) / r
        self._light(sl, np.where(d < 1, (1 - d) ** 2 * k, 0), c)

    def glow_band(self, y, half, c, k=0.5, x0=0, x1=None):
        """A horizontal band of light (beam segments): tiles seamlessly along x."""
        b = self._box(x0, y - half, (self.w if x1 is None else x1) - 1, y + half)
        if not b: return
        sl, xs, ys = b; d = np.abs(ys - y) / half
        self._light(sl, np.where(d < 1, (1 - d) ** 2 * k, 0), c)

    # ---- particles
    def spark(self, x, y, dx, dy, ramp, t=0.0, head_glow=0.35):
        """A streak from (x, y) back along (dx, dy): bright head, tail walking down the ramp."""
        n = max(1, int(math.hypot(dx, dy)))
        for i in range(n + 1):
            u = i / max(1, n)
            self.px(x - dx * u, y - dy * u, at(ramp, (1 - t) * (1 - u * 0.75) * 0.999))
        if head_glow: self.glow(x + .5, y + .5, 3, at(ramp, 0.8), head_glow * (1 - t))

    def image(self, light_k=1.0):
        c, l = self.col, self.lit * light_k
        a = c[..., 3:4] / 255
        rgb = c[..., :3] * a + l
        la = np.max(l, axis=2, keepdims=True) / 255
        na = np.clip(np.maximum(a, la), 0, 1)
        out = np.where(na > 0, np.clip(rgb / np.maximum(na, 1e-6), 0, 255), 0)
        img = np.concatenate([out, na * 255], axis=2)
        img[..., 3] = np.where(img[..., 3] < 10, 0, img[..., 3])     # drop dust-faint light
        return Image.fromarray(img.round().astype(np.uint8), "RGBA")


def _in_arc(ang, arc):
    a0, a1 = arc
    ang = (ang - a0) % (2 * math.pi)
    return ang <= (a1 - a0) % (2 * math.pi) or (a1 - a0) >= 2 * math.pi


def _inside(x, y, pts):
    ins, j = False, len(pts) - 1
    for i in range(len(pts)):
        xi, yi = pts[i]; xj, yj = pts[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi: ins = not ins
        j = i
    return ins


class Rng(random.Random):
    pass


def size_key(key, s):
    """The art key of an effect drawn at size s (1.0 = the base key)."""
    return key if abs(s - 1.0) < 1e-6 else f"{key}_s{int(round(s * 100))}"
