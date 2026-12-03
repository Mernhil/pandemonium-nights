"""Effects from pixelfx (github.com/patch-gg/pixelfx, MIT, see CREDITS.md), recoloured and trimmed for the game.

Only visual effects come from pixelfx (characters, enemies, tiles and props stay in our own generators).
tools/art/pixelfx_effects.json lists them: our key -> pixelfx id, options (palette, seed...), fps and frame range;
"crop": [w, h] keeps only that box round the pivot; "recolor": [dark .. bright] maps every pixel by brightness.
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
    if cfg.get("crop"):                                              # keep only the middle (pivot stays centred)
        cw, ch = cfg["crop"]; out = [_safe_crop(c, c.width // 2, c.height // 2, cw // 2, ch // 2) for c in out]
        out = [_fade_edges(c) for c in out]                             # no hard box edge where the crop cuts a glow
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


def _fade_edges(im, band=0.3):
    """alpha fades to 0 towards the crop box (rounded-rectangle falloff over the outer `band` of the half size),
    so a glow cut by the crop ends softly instead of showing the box as a bright square (user, 3 Dec 2026)."""
    out = im.copy(); px = out.load(); hw, hh = im.width / 2, im.height / 2
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if not a: continue
            d = ((abs(x + 0.5 - hw) / hw) ** 4 + (abs(y + 0.5 - hh) / hh) ** 4) ** 0.25
            k = min(1.0, max(0.0, (1.0 - d) / band))
            px[x, y] = (r, g, b, int(a * k))
    return out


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
    return S, A


if __name__ == "__main__":
    S, A = build_pixelfx(refresh="--refresh" in sys.argv)
    for k, a in A.items():
        im = S[a["frames"][0]]
        print(f"{k}: {len(a['frames'])} frames {im.width}x{im.height}")
