"""Effects from pixelfx (github.com/patch-gg/pixelfx, MIT, see CREDITS.md), recoloured and trimmed for the game.

Only visual effects come from pixelfx (characters, enemies, tiles and props stay in our own generators).
tools/art/pixelfx_effects.json lists them: our key -> pixelfx id, options (palette, seed...), fps and frame range;
"half": true shows the whole effect at half size (they are far bigger than our sprites; cropping cut them); "recolor": [dark .. bright] maps every pixel by brightness.
Exported sheets are cached in tools/art/pixelfx_cache/ (committed), so build_art works without Node or the
pixelfx checkout. To (re)export after changing the list:
    py -3 tools/art/pixelfx_import.py --refresh        (needs Node and a checkout at ../_vendor/pixelfx,
                                                         or set PIXELFX_DIR)
Every frame is cropped to the union of what any frame draws, padded so the effect's pivot sits at the
frame centre (so FxPool.play(pos) puts the pivot on pos).
"""
import json, os, shutil, subprocess, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "pixelfx_cache")
LIST = os.path.join(HERE, "pixelfx_effects.json")
PFX = os.environ.get("PIXELFX_DIR", os.path.normpath(os.path.join(HERE, "..", "..", "..", "_vendor", "pixelfx")))


def export(key, cfg):
    out = os.path.join(CACHE, "_tmp")
    args = ["node", "tools/render.mjs", cfg["id"], "--sheet", "--no-actor", "--fps", str(cfg.get("fps", 15)), "--out", out]
    if cfg.get("opts"): args += ["--opts", json.dumps(cfg["opts"])]
    subprocess.run(args, cwd=PFX, check=True, capture_output=True)
    name = cfg["id"].split("/")[1]
    src = os.path.join(out, cfg["id"].replace("/", os.sep))
    shutil.copy(os.path.join(src, name + ".png"), os.path.join(CACHE, key + ".png"))
    shutil.copy(os.path.join(src, name + ".json"), os.path.join(CACHE, key + ".json"))
    shutil.rmtree(out, ignore_errors=True)


def frames_of(key, cfg):
    sheet = Image.open(os.path.join(CACHE, key + ".png")).convert("RGBA")
    meta = json.load(open(os.path.join(CACHE, key + ".json"), encoding="utf-8"))
    fr = meta["frames"]
    a, b = cfg.get("from", 0), cfg.get("to", len(fr))
    fr = fr[a:b:cfg.get("step", 1)]
    imgs = [sheet.crop((f["frame"]["x"], f["frame"]["y"], f["frame"]["x"] + f["frame"]["w"], f["frame"]["y"] + f["frame"]["h"])) for f in fr]
    px, py = meta["meta"]["pixelfx"]["pivot"]
    box = None
    for im in imgs:
        bb = im.getbbox()
        if bb: box = bb if box is None else (min(box[0], bb[0]), min(box[1], bb[1]), max(box[2], bb[2]), max(box[3], bb[3]))
    if box is None: box = (px - 1, py - 1, px + 1, py + 1)
    hw = int(max(px - box[0], box[2] - px)) + 1                       # symmetric round the pivot
    hh = int(max(py - box[1], box[3] - py)) + 1
    out = []
    for im in imgs:
        c = Image.new("RGBA", (hw * 2, hh * 2), (0, 0, 0, 0))
        c.alpha_composite(im.crop((px - hw, py - hh, px + hw, py + hh)) if px - hw >= 0 and py - hh >= 0 else _safe_crop(im, px, py, hw, hh))
        out.append(c)
    if cfg.get("recolor"):                                           # some effects draw fixed fire colours: map by brightness
        out = [recolor(c, cfg["recolor"]) for c in out]
    if cfg.get("half"):                                              # whole effect at half size, nothing cut (user, 3 Dec 2026)
        out = _trim([_half(c) for c in out])
    ms = [max(30, int(f["duration"] * cfg.get("step", 1))) for f in fr]
    return out, ms


def recolor(im, ramp):
    """every pixel takes the ramp colour (dark to bright) at its brightness; alpha is kept."""
    cols = [tuple(int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)) for h in ramp]
    out = im.copy(); px = out.load(); n = len(cols) - 1
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a: px[x, y] = cols[min(n, int((0.3 * r + 0.55 * g + 0.15 * b) / 256 * (n + 1)))] + (a,)
    return out


def _half(im):
    """2x2 -> 1 px, keeping the most opaque (then brightest) pixel, so thin sparks and rings survive."""
    W, H = im.width // 2, im.height // 2; src = im.load(); out = Image.new("RGBA", (W, H)); o = out.load()
    for y in range(H):
        for x in range(W):
            px = [src[2 * x + dx, 2 * y + dy] for dx in (0, 1) for dy in (0, 1)]
            o[x, y] = max(px, key=lambda c: (c[3], c[0] + c[1] + c[2]))
    return out


def _reduce(im, s):
    """Smaller copy at size s (< 1) with the _half rule: each new pixel keeps the most opaque, then brightest,
    source pixel of its block, so the effect keeps 1-pixel sparks and its pixels stay 1:1 in the game."""
    W, H = max(1, round(im.width * s)), max(1, round(im.height * s))
    src = im.load(); out = Image.new("RGBA", (W, H)); o = out.load(); k = 1 / s
    for y in range(H):
        for x in range(W):
            px = [src[min(im.width - 1, int(x * k + dx)), min(im.height - 1, int(y * k + dy))]
                  for dx in range(max(1, int(k + .5))) for dy in range(max(1, int(k + .5)))]
            o[x, y] = max(px, key=lambda c: (c[3], c[0] + c[1] + c[2]))
    return out


SIZES = {}   # key -> sizes drawn ("sizes" in the list), merged into art/fx_sizes.json by build_art.py


def _trim(frames):
    """crop every frame to the union of what they draw, symmetric round the centre (the pivot stays centred)."""
    W, H = frames[0].size; cx, cy = W // 2, H // 2; hw = hh = 1
    for im in frames:
        bb = im.getbbox()
        if bb: hw = max(hw, cx - bb[0], bb[2] - cx); hh = max(hh, cy - bb[1], bb[3] - cy)
    return [_safe_crop(im, cx, cy, hw, hh) for im in frames]


def _safe_crop(im, px, py, hw, hh):
    c = Image.new("RGBA", (hw * 2, hh * 2), (0, 0, 0, 0))
    c.paste(im, (hw - px, hh - py))
    return c


def build_pixelfx(refresh=False):
    S, A = {}, {}
    cfgs = json.load(open(LIST, encoding="utf-8"))["effects"]
    os.makedirs(CACHE, exist_ok=True)
    for key, cfg in cfgs.items():
        if refresh or not os.path.exists(os.path.join(CACHE, key + ".png")):
            if not os.path.isdir(PFX):
                print(f"pixelfx: no checkout at {PFX}, skipping {key}"); continue
            export(key, cfg)
        frames, ms = frames_of(key, cfg)
        names = [f"{key}_{i}" for i in range(len(frames))]
        for n, im in zip(names, frames): S[n] = im
        A[key] = dict(frames=names, ms=ms, loop=bool(cfg.get("loop", False)))
        for s in cfg.get("sizes", []):                               # shown smaller in the game: drawn at that size
            if abs(s - 1) < 1e-6: continue
            k = f"{key}_s{round(s * 100)}"
            small = _trim([_reduce(im, s) for im in frames])
            A[k] = dict(frames=[f"{k}_{i}" for i in range(len(small))], ms=ms, loop=A[key]["loop"])
            for n, im in zip(A[k]["frames"], small): S[n] = im
        if cfg.get("sizes"): SIZES[key] = sorted(set([1.0] + cfg["sizes"]))
    return S, A


if __name__ == "__main__":
    S, A = build_pixelfx(refresh="--refresh" in sys.argv)
    for k, a in A.items():
        im = S[a["frames"][0]]
        print(f"{k}: {len(a['frames'])} frames {im.width}x{im.height}")
