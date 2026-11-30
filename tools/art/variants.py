"""Family palettes and stackable subclass accessories for heroes.

A family recolours the hero (same frames). Each subclass adds one accessory
layer drawn on the same 48x44 grid, so layers stack in any combination and stay
aligned in every frame. Proof: the Mage's Fire family.
"""
import math, random
from PIL import Image
from common import P, rgba, new, put, outline, Off
from heroes import MAGE, LEGS_IDLE, LEGS_WALK, LEGS_ATK, frame, FW, FH, OX, OY

KINDS = ("idle", "walk", "attack")
LEGS = {"idle": LEGS_IDLE, "walk": LEGS_WALK, "attack": LEGS_ATK}

# ---------------------------------------------------------------- family palettes (exact colour swaps)
FIRE = {"b1": "y1", "b2": "o1", "b3": "r3"}       # cyan runes + crystal -> embers


def remap(img, mapping):
    table = {rgba(a)[:3]: rgba(b)[:3] for a, b in mapping.items()}
    out = img.copy(); px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            c = px[x, y]
            if c[3] and c[:3] in table: px[x, y] = (*table[c[:3]], c[3])
    return out


# ---------------------------------------------------------------- where things are on a given frame
def pose(kind, i):
    legs, drop, sway = LEGS[kind][i]
    spec = MAGE[kind][i]
    sx, sy = MAGE["shoulder"]
    hx, hy = sx + spec["hand"][0], sy + spec["hand"][1] + drop
    if spec["ang"] == -90: crystal = (hx, hy - 11)            # staff upright
    else: crystal = (hx + 12, hy - 11.5)                      # staff tilted forward (-45)
    return drop, sway, crystal


# ---------------------------------------------------------------- accessory layers
def feather(kind, i):
    """Companion subclass: a phoenix feather stuck in the back of the hood."""
    drop, _, _ = pose(kind, i)
    img = new(FW, FH); v = Off(img, OX, OY)
    flutter = (i % 2) if kind == "walk" else 0
    for k in range(9):                                         # spine runs up and back from the hood
        cx, cy = 10 - k, 8 - k + drop
        if k == 8: cx -= flutter
        put(v, cx, cy, "y2" if k < 7 else "w")
        if 1 <= k <= 6:                                        # vanes on both sides of the spine
            put(v, cx + 1, cy - 1, "o1" if k % 2 else "y1")
            put(v, cx - 1, cy + 1, "r2")
        if 3 <= k <= 5: put(v, cx - 2, cy + 2, "r3")
    return outline(img)


def hem(kind, i):
    """Zone subclass: a scorched, smouldering hem."""
    drop, sway, _ = pose(kind, i)
    img = new(FW, FH); v = Off(img, OX, OY); rnd = random.Random(hash((kind, i)) & 0xffff)
    for y in (28, 29):
        k = y - 22; xl = 3 - k // 3 - (sway if k > 3 else 0); xr = 18 + k // 3 + (sway if k > 4 else 0)
        for x in range(xl, xr + 1):
            if y == 29 or (x + i) % 3 == 0: put(v, x, y, "#2a1414")
        for _ in range(3):
            put(v, rnd.randint(xl + 1, xr - 1), y, rnd.choice(["o1", "y1", "y2"]))
    for _ in range(2):                                         # sparks rising off the hem
        put(v, rnd.randint(5, 17), rnd.randint(24, 26), rnd.choice(["y2", "o1"]))
    return img                                                 # no outline: it sits on the robe


ORBIT = {"idle": [20, 200], "walk": [0, 90, 180, 270], "attack": [150, 210, 260]}


def meteor(kind, i):
    """Barrage subclass: a small flaming meteor orbiting the staff's crystal."""
    _, _, (cx, cy) = pose(kind, i)
    img = new(FW, FH); v = Off(img, OX, OY)
    a = math.radians(ORBIT[kind][i]); r = 6
    for k, c in enumerate(("o1", "o1", "r2", "r3")):           # trail along the orbit
        b = a - .32 * (k + 1)
        put(v, cx + math.cos(b) * r, cy + math.sin(b) * r * .8, c)
    mx, my = round(cx + math.cos(a) * r), round(cy + math.sin(a) * r * .8)
    for dx, dy, c in ((0, 0, "w"), (1, 0, "y2"), (0, 1, "y2"), (1, 1, "y1"), (-1, 0, "o1"), (0, -1, "o1"), (2, 1, "o1"), (1, 2, "o1")):
        put(v, mx + dx, my + dy, c)
    return outline(img, "r3")


ACCESSORIES = {"companion_feather": feather, "zone_hem": hem, "barrage_meteor": meteor}


def build_variants():
    """mage_fire_<kind>_<i> + mage_fire_acc_<name>_<kind>_<i>; animations mirror the base mage's."""
    S, A = {}, {}
    ms = {"idle": [500, 500], "walk": [130] * 4, "attack": [160, 90, 200]}
    for kind in KINDS:
        n = len(MAGE[kind])
        names = []
        for i in range(n):
            nm = f"mage_fire_{kind}_{i}"; S[nm] = remap(frame(MAGE, kind, i), FIRE); names.append(nm)
        A[f"mage_fire_{kind}"] = dict(frames=names, ms=ms[kind], loop=kind != "attack")
        for acc, fn in ACCESSORIES.items():
            names = []
            for i in range(n):
                nm = f"mage_fire_acc_{acc}_{kind}_{i}"; S[nm] = fn(kind, i); names.append(nm)
            A[f"mage_fire_acc_{acc}_{kind}"] = dict(frames=names, ms=ms[kind], loop=kind != "attack")
    from heroes import hurt
    for key in ["mage_fire"] + [f"mage_fire_acc_{a}" for a in ACCESSORIES]:      # 1-frame hurt flash, layers flash too
        S[f"{key}_hurt_0"] = hurt(S[f"{key}_idle_0"]); A[f"{key}_hurt"] = dict(frames=[f"{key}_hurt_0"], ms=[100], loop=False)
    return S, A


if __name__ == "__main__":
    from heroes import build_all
    S0, _ = build_all(); S, A = build_variants()
    cols = [("idle", 0), ("walk", 0), ("walk", 2), ("attack", 1)]
    stacks = [[], ["companion_feather"], ["zone_hem"], ["barrage_meteor"], ["companion_feather", "zone_hem", "barrage_meteor"]]
    sheet = Image.new("RGBA", (FW * len(cols), FH * (len(stacks) + 1)), (52, 86, 60, 255))
    for c, (k, i) in enumerate(cols):
        sheet.alpha_composite(S0[f"mage_{k}_{i}"], (c * FW, 0))
        for r, st in enumerate(stacks):
            img = S[f"mage_fire_{k}_{i}"]
            for acc in st: img = Image.alpha_composite(img, S[f"mage_fire_acc_{acc}_{k}_{i}"])
            sheet.alpha_composite(img, (c * FW, (r + 1) * FH))
    sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST).save("/tmp/fire_mage.png")
    edge = [n for n, im in S.items() if any(im.getpixel((x, y))[3] for x in range(FW) for y in (0, FH - 1))
            or any(im.getpixel((x, y))[3] for y in range(FH) for x in (0, FW - 1))]
    print(len(S), "sprites; touching edges:", edge)
