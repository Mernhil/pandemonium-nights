"""The Scarecrow Lord, boss of the Haunted Meadow (side view, faces right, flip for left).

boss_scarecrow_lord     96x96, feet at (48, 90). idle 2, walk 4, attack_sweep 4, attack_summon 3, hurt 1, death 5
boss_scarecrow_lord_p2  the same animations in phase 2 (on fire)
fx_boss_sweep           128x80 scythe crescent in front of the boss, origin = boss feet at (40, 56). 3 frames
fx_telegraph_sweep      128x80 red half-ellipse on the ground, same origin. 3 frames (outline, filling, flash)
fx_telegraph_circle     48x28 red ground circle, centre (24, 14). 3 frames
fx_boss_fire_patch      32x20 burning straw left on the ground in phase 2, centre (16, 12). 4 frames, loop
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import P, rgba, new, put, outline, line, blob, poly
from heroes import thick, hurt

BURLAP = ["#e0c08a", "#c9a26b", "#a8824f", "#7d5c34", "#57401f"]
COAT = {"hi": "#5e5a36", "mid": "#47442a", "lo": "#33311e", "edge": "#22200f"}
STRAW = ["y2", "y1", "#c28a3a", "#8a5a24"]
FIRE = ["#fff2a0", "#fee761", "#feae34", "#f77622", "#c4501a"]


def flame(img, x, y, h, phase):
    """a small flame tongue standing on (x, y), height h."""
    for k in range(h):
        t = k / max(1, h - 1); w = max(0, round((1 - t) * 2.2))
        dx = round(math.sin(phase + k * 0.9) * (t * 1.5))
        for a in range(-w, w + 1):
            c = FIRE[min(4, int(abs(a) * 1.4 + t * 2.2))]
            put(img, x + a + dx, y - k, c)


def scythe(img, hx, hy, ang):
    """shaft through the hand at angle ang (deg, 0 = right, -90 = up), blade at the far end."""
    r = math.radians(ang); dx, dy = math.cos(r), math.sin(r)
    a = (hx - dx * 12, hy - dy * 12); b = (hx + dx * 28, hy + dy * 28)
    line(img, a[0], a[1], b[0], b[1], "#4f3218"); line(img, a[0] + .7, a[1] + .7, b[0] + .7, b[1] + .7, "#7a4f24")
    # blade: curve sweeping back from the tip, perpendicular to the shaft
    px, py = -dy, dx                                  # perpendicular (blade side)
    for k in range(20):
        t = k / 19
        bx = b[0] + px * 16 * t - dx * (6 * t * t) ; by = b[1] + py * 16 * t - dy * (6 * t * t)
        w = 3.2 * (1 - t) + .6
        for j in range(int(w) + 1):
            col = "s0" if j == 0 else "s1" if j < w - 1 else "s3"
            put(img, bx + dx * j, by + dy * j, col)
    put(img, b[0], b[1], "s3"); put(img, b[0] + 1, b[1], "s2")


def crow_perch(img, x, y, f):
    blob(img, x, y, 3.2, 2.2, ["#5a5478", "#3a3550", "#24203a"])
    blob(img, x + 2, y - 2, 1.8, 1.6, ["#3a3550", "#24203a"])
    put(img, x + 3, y - 2, "#ff4a4a"); put(img, x + 4, y - 2 + f, "#e8c25a")
    line(img, x - 3, y, x - 5, y + 1, "#24203a")


def body(pose, fire=False, f=0):
    """pose: dict(bob, legs=(back, front), hand=(x, y), ang, back_hand=(x, y), crow=True)."""
    S = new(96, 96); bob = pose.get("bob", 0)
    bl, fl = pose.get("legs", (0, 0))
    # legs: tied straw bundles
    for hx, fx, cols in ((44, 44 + bl, ["#8a5a24", "#a8824f", "#8a5a24"]), (51, 51 + fl, ["#c28a3a", "y1", "#c28a3a"])):
        for y in range(68 + bob, 89):
            t = (y - 68 - bob) / (88 - 68 - bob); x = hx + (fx - hx) * t
            for k, c in enumerate(cols): put(S, x + k, y, c)
            if y % 6 == 0: put(S, x, y, "#57401f"); put(S, x + 1, y, "#57401f"); put(S, x + 2, y, "#57401f")   # rope ties
        for k in range(-1, 5): put(S, fx + k, 89, "#c28a3a"); put(S, fx + k, 90, "#8a5a24")
    # back arm (thin sleeve + straw hand)
    sx, sy = 40, 40 + bob; bhx, bhy = pose.get("back_hand", (30, 50))
    thick(S, sx, sy, bhx, bhy + bob, [COAT["lo"], COAT["edge"]])
    for k in range(4): line(S, bhx, bhy + bob, bhx - 2 + k, bhy + bob + 4, STRAW[k % 4])
    # coat
    for y in range(34, 71):
        t = (y - 34) / 36; xl = round(37 - t * 8); xr = round(61 + t * 6)
        for x in range(xl, xr + 1):
            c = COAT["mid"]
            if x <= xl + 1: c = COAT["edge"]
            elif x >= xr - 2: c = COAT["hi"]
            elif (x * 3 + y * 5) % 23 == 0: c = COAT["lo"]
            if y > 66 and (x * 7 + y) % 5 < 2: continue                      # torn hem
            put(S, x, y + bob, c)
    for x0, y0, c in ((41, 44, "#6b3a3a"), (54, 56, "#3a4a6b")):                # patches with stitches
        for y in range(y0, y0 + 6):
            for x in range(x0, x0 + 6): put(S, x, y + bob, c)
        for k in range(0, 6, 2): put(S, x0 + k, y0 - 1 + bob, "#c9a26b"); put(S, x0 + k, y0 + 6 + bob, "#c9a26b")
    for k in range(9):                                                         # straw under the hem
        x = 32 + k * 4; line(S, x, 66 + bob, x + (k % 3) - 1, 72 + bob, STRAW[k % 3])
    # rope belt
    for x in range(34, 66): put(S, x, 52 + bob, "#8a5a24" if x % 3 else "#57401f")
    # neck straw and head
    for k in range(7): line(S, 46 + k, 34 + bob, 44 + k * 1.5, 30 + bob, STRAW[k % 3])
    blob(S, 50, 23 + bob, 10, 9, BURLAP)
    for x in range(41, 60): put(S, x, 32 + bob, "#57401f")                    # rope at the neck
    eye = "w" if fire else ("#feae34" if f % 2 == 0 else "#fee761")
    for ex in (46, 54):
        for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)): put(S, ex + a, 21 + b + bob, eye)
        put(S, ex - 1, 20 + bob, "#57401f"); put(S, ex + 2, 20 + bob, "#57401f")
    for x in range(44, 59):                                                    # stitched mouth
        put(S, x, 28 + bob, "#3a2a14")
        if x % 2 == 0: put(S, x, 27 + bob, "#3a2a14"); put(S, x, 29 + bob, "#3a2a14")
    # hat: wide brim + bent, torn crown
    for x in range(30, 72): put(S, x, 15 + bob, "#2a1e14"); put(S, x, 16 + bob, "#3a2a1e" if 33 < x < 69 else "#2a1e14")
    for y in range(3, 15):
        t = (y - 3) / 11; xl = round(40 + (1 - t) * 6); xr = round(58 - (1 - t) * 2)
        for x in range(xl, xr + 1): put(S, x + round((1 - t) * 4), y + bob, "#3a2a1e" if (x + y) % 6 else "#2a1e14")
    for x in range(41, 60): put(S, x, 13 + bob, "#6b3a3a")                    # hat band
    # crow on the back shoulder
    if pose.get("crow", True): crow_perch(S, 37, 32 + bob, f % 2)
    # front arm + scythe
    hx, hy = pose["hand"]; hy += bob
    scythe(S, hx, hy, pose["ang"])
    thick(S, 58, 40 + bob, hx, hy, [COAT["hi"], COAT["mid"], COAT["edge"]])
    for k in range(4): line(S, hx, hy, hx + 3, hy - 2 + k, STRAW[k % 4])
    if fire:
        for x, y, h in ((44, 4, 7), (52, 6, 5), (38, 36, 6), (62, 37, 5), (33, 70, 6), (47, 71, 7), (60, 70, 5), (66, 62, 4)):
            flame(S, x, y + bob, h, f * 1.3 + x)
        for y in range(36, 70, 3):                                             # glowing embers in the coat
            put(S, 40 + (y * 7) % 20, y + bob, "#feae34")
    return outline(S)


POSES = {
    "idle": [dict(bob=0, hand=(64, 50), ang=-80, back_hand=(32, 52)), dict(bob=1, hand=(64, 51), ang=-80, back_hand=(32, 53))],
    "walk": [dict(bob=0, legs=(-4, 3), hand=(65, 50), ang=-75, back_hand=(33, 50)),
             dict(bob=-1, legs=(0, 0), hand=(64, 49), ang=-80, back_hand=(32, 51)),
             dict(bob=0, legs=(3, -4), hand=(63, 50), ang=-85, back_hand=(31, 53)),
             dict(bob=-1, legs=(0, 0), hand=(64, 49), ang=-80, back_hand=(32, 51))],
    "attack_sweep": [dict(bob=0, legs=(-2, 2), hand=(46, 30), ang=-150, back_hand=(30, 46)),      # wind-up behind the head
                     dict(bob=1, legs=(-4, 5), hand=(52, 26), ang=-120, back_hand=(30, 44)),
                     dict(bob=2, legs=(-5, 6), hand=(72, 56), ang=10, back_hand=(36, 54)),         # the sweep, low and wide
                     dict(bob=1, legs=(-3, 4), hand=(68, 60), ang=60, back_hand=(34, 54))],
    "attack_summon": [dict(bob=0, hand=(66, 40), ang=-80, back_hand=(28, 38), crow=True),        # arms raised, crow leaves
                      dict(bob=-1, hand=(68, 32), ang=-85, back_hand=(26, 30), crow=False),
                      dict(bob=-2, hand=(69, 28), ang=-88, back_hand=(25, 26), crow=False)],
}
MS = {"idle": [500, 500], "walk": [180] * 4, "attack_sweep": [300, 200, 90, 220], "attack_summon": [220, 160, 400]}


def summon_burst(img, f):
    """crows bursting out of the raised arms (drawn on the summon frames)."""
    for k in range(2 + f * 2):
        x = 22 + (k * 13) % 50; y = 10 + (k * 7) % 22
        for a, b in ((0, 0), (-1, 0), (1, -1), (-2, -1), (2, -1)): put(img, x + a, y + b, "#24203a")
        put(img, x + 1, y, "#ff4a4a")


def death(i, fire):
    base = body(POSES["idle"][0], fire)
    if i == 0: return hurt(base)
    sq = [1, 0.75, 0.5, 0.28, 0.15][i]
    h = max(1, int(96 * sq)); part = base.resize((96, h), 0)
    out = new(96, 96); out.alpha_composite(part, (0, 91 - h))
    if i >= 3: out.putalpha(out.split()[3].point(lambda p: int(p * (0.7 if i == 3 else 0.5))))
    for k in range(10 + i * 8):                                       # straw pile and scatter
        x = 30 + (k * 17) % 38; y = 84 + (k * 5) % 7
        line(out, x, y, x + 3 - (k % 3), y - 1 - (k % 2), STRAW[k % 4])
    hat_x, hat_y = [0, 54, 60, 64, 66][i], [0, 74, 82, 86, 87][i]   # the hat falls last
    if i:
        for x in range(hat_x - 8, hat_x + 9): put(out, x, hat_y, "#2a1e14")
        for y in range(hat_y - 5, hat_y):
            for x in range(hat_x - 4, hat_x + 5): put(out, x, y, "#3a2a1e")
    if fire:
        for k in range(3 + i): flame(out, 36 + k * 7, 88, 4 + (k + i) % 4, i + k)
    return out


def boss_frames(fire):
    S, A = {}, {}
    key = "boss_scarecrow_lord" + ("_p2" if fire else "")
    for anim, poses in POSES.items():
        names = []
        for i, p in enumerate(poses):
            im = body(p, fire, i)
            if anim == "attack_summon" and i: summon_burst(im, i)
            n = f"{key}_{anim}_{i}"; S[n] = im; names.append(n)
        A[f"{key}_{anim}"] = dict(frames=names, ms=MS[anim], loop=anim in ("idle", "walk"))
    S[f"{key}_hurt_0"] = hurt(S[f"{key}_idle_0"]); A[f"{key}_hurt"] = dict(frames=[f"{key}_hurt_0"], ms=[100], loop=False)
    names = []
    for i in range(5):
        n = f"{key}_death_{i}"; S[n] = death(i, fire); names.append(n)
    A[f"{key}_death"] = dict(frames=names, ms=[120, 160, 180, 220, 600], loop=False)
    return S, A


# ------------------------------------------------------------------ attack effects and telegraphs
def sweep_fx(f):
    """crescent travelling along the same ground ellipse as fx_telegraph_sweep (behind -> front -> below)."""
    img = new(128, 80); cx, cy, rx, ry = 40, 56, 76, 24
    lead = -math.pi / 2 + (f + 1) * (math.pi / 3)                  # leading edge angle on the ground
    for y in range(80):
        for x in range(cx, 128):
            nx, ny = (x + .5 - cx) / rx, (y + .5 - cy) / ry
            r = math.hypot(nx, ny); a = math.atan2(ny, nx)
            if not (0.5 < r < 1.0) or a > lead: continue
            t = (lead - a) / 1.4                                    # fades behind the leading edge
            if t > 1: continue
            edge = (r - 0.5) / 0.5
            c = "w" if edge > .85 else "s0" if edge > .62 else "s1" if edge > .38 else "s2"
            put(img, x, y, c, int(255 * (1 - t) * (1 - f * 0.2)))
    return img


def ellipse_marks(img, cx, cy, rx, ry, fill, flash, half=False):
    for y in range(img.height):
        for x in range(img.width):
            if half and x < cx: continue
            d = ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2
            if d > 1: continue
            if d > 0.86: put(img, x, y, "w" if flash else "r2", 230)                       # rim
            elif d < fill ** 2: put(img, x, y, "r1" if flash else "r2", 150 if flash else 110)
            elif (x + y) % 4 == 0: put(img, x, y, "r3", 120)                              # hatching
    return img


def telegraph_sweep(f):
    return ellipse_marks(new(128, 80), 40, 56, 76, 24, [0, .6, 1][f], f == 2, half=True)


def telegraph_circle(f):
    return ellipse_marks(new(48, 28), 24, 14, 22, 11, [0, .6, 1][f], f == 2)


def fire_patch(f):
    img = new(32, 20)
    for k in range(9):
        x = 7 + (k * 11) % 18; line(img, x, 15 + k % 3, x + 3, 14 + k % 3, STRAW[(k + 1) % 4])
    for k in range(4):
        flame(img, 9 + k * 5, 15, 4 + (k + f) % 4, f * 1.6 + k)
    return img


def build_boss():
    S, A = {}, {}
    for fire in (False, True):
        s, a = boss_frames(fire); S.update(s); A.update(a)
    for key, fn, n, ms, loop in (("fx_boss_sweep", sweep_fx, 3, [60, 60, 90], False),
                                  ("fx_telegraph_sweep", telegraph_sweep, 3, [300, 300, 120], False),
                                  ("fx_telegraph_circle", telegraph_circle, 3, [300, 300, 120], False),
                                  ("fx_boss_fire_patch", fire_patch, 4, [110] * 4, True)):
        names = []
        for i in range(n):
            nm = f"{key}_{i}"; S[nm] = fn(i); names.append(nm)
        A[key] = dict(frames=names, ms=ms, loop=loop)
    return S, A


if __name__ == "__main__":
    from PIL import Image
    S, A = build_boss()
    rows = [["idle_0", "walk_0", "walk_2", "attack_sweep_0", "attack_sweep_1", "attack_sweep_2", "attack_sweep_3"],
            ["attack_summon_0", "attack_summon_1", "attack_summon_2", "hurt_0", "death_1", "death_2", "death_4"]]
    sheet = Image.new("RGBA", (98 * 7, 98 * 4 + 90), (74, 120, 70, 255))
    for p, key in enumerate(("boss_scarecrow_lord", "boss_scarecrow_lord_p2")):
        for r, row in enumerate(rows):
            for c, n in enumerate(row): sheet.alpha_composite(S[f"{key}_{n}"], (c * 98, (p * 2 + r) * 98))
    y = 98 * 4
    for i in range(3): sheet.alpha_composite(S[f"fx_telegraph_sweep_{i}"], (i * 130, y)); sheet.alpha_composite(S[f"fx_boss_sweep_{i}"], (i * 130, y))
    for i in range(3): sheet.alpha_composite(S[f"fx_telegraph_circle_{i}"], (400 + i * 50, y + 10))
    for i in range(4): sheet.alpha_composite(S[f"fx_boss_fire_patch_{i}"], (400 + i * 36, y + 50))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/boss.png")
