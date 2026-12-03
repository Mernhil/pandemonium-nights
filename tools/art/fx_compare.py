"""Before/after sheet for effects: each key gets a 'before' row (old frames) and an 'after' row (built art/).

    py -3 tools/art/fx_compare.py <before_dir> fx_a fx_b ... --out sheet.png [--scale 3] [--sizes]
<before_dir> holds old art folders (<before_dir>/<key>/<key>_<n>.png), e.g. a copy of art/ taken before.
--sizes adds a row with every drawn size of the key (art/fx_sizes.json), frame 1 of each, all at the same
pixel scale: that is how they show in the game.
"""
import argparse, json, os, re
from PIL import Image, ImageDraw

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
BG, CELL = "#1b1822", "#26222f"


def frames(d, key):
    d = os.path.join(d, key)
    if not os.path.isdir(d): return []
    fs = [f for f in os.listdir(d) if re.fullmatch(re.escape(key) + r"_\d+\.png", f)]
    return [Image.open(os.path.join(d, f)).convert("RGBA") for f in sorted(fs, key=lambda f: int(f[len(key) + 1:-4]))]


def row(label, imgs, maxn=8):
    sel = imgs[::max(1, -(-len(imgs) // maxn))] if imgs else []
    w = max(160, sum(f.width + 3 for f in sel) + 70); h = max([f.height for f in sel] + [10]) + 4
    r = Image.new("RGBA", (w, h), BG); d = ImageDraw.Draw(r); d.text((2, 2), label, fill=(200, 196, 214)); x = 64
    for f in sel:
        d.rectangle([x, 2, x + f.width - 1, 2 + f.height - 1], fill=CELL); r.alpha_composite(f, (x, 2)); x += f.width + 3
    return r


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("before"); ap.add_argument("keys", nargs="+")
    ap.add_argument("--out", required=True); ap.add_argument("--scale", type=int, default=3); ap.add_argument("--sizes", action="store_true")
    a = ap.parse_args()
    sizes = json.load(open(os.path.join(ROOT, "art", "fx_sizes.json"))) if os.path.exists(os.path.join(ROOT, "art", "fx_sizes.json")) else {}
    rows = []
    for k in a.keys:
        title = Image.new("RGBA", (160, 12), BG); ImageDraw.Draw(title).text((2, 0), k, fill=(255, 214, 120)); rows.append(title)
        rows.append(row("before", frames(a.before, k)))
        rows.append(row("after", frames(os.path.join(ROOT, "art"), k)))
        if a.sizes and k in sizes:
            imgs = []
            for s in sizes[k]:
                kk = k if abs(s - 1) < 1e-6 else f"{k}_s{round(s * 100)}"
                fr = frames(os.path.join(ROOT, "art"), kk)
                if fr: imgs.append(fr[min(1, len(fr) - 1)])
            rows.append(row("sizes", imgs, 12))
    sheet = Image.new("RGBA", (max(r.width for r in rows), sum(r.height for r in rows) + 4), BG); y = 2
    for r in rows: sheet.alpha_composite(r, (0, y)); y += r.height
    sheet.resize((sheet.width * a.scale, sheet.height * a.scale), Image.NEAREST).save(a.out); print("saved", a.out, sheet.size)


if __name__ == "__main__":
    main()
