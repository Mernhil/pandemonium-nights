"""Preview sheet for built effects: one row per key, every frame (or every Nth) on a dark ground.

    py -3 tools/art/fx_sheet.py fx_hit_holy fx_holy_burst ... --out sheet.png [--scale 2] [--max 12]
Reads the built PNGs in art/<key>/ (run build_art.py first). A centre cross marks where the game puts it.
"""
import argparse, os, re
from PIL import Image, ImageDraw

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))


def frames(key):
    d = os.path.join(ROOT, "art", key)
    fs = [f for f in os.listdir(d) if re.fullmatch(re.escape(key) + r"_\d+\.png", f)]
    return [Image.open(os.path.join(d, f)).convert("RGBA") for f in sorted(fs, key=lambda f: int(f[len(key) + 1:-4]))]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("keys", nargs="+"); ap.add_argument("--out", required=True)
    ap.add_argument("--scale", type=int, default=2); ap.add_argument("--max", type=int, default=12)
    a = ap.parse_args(); rows = []
    for k in a.keys:
        fr = frames(k); step = max(1, -(-len(fr) // a.max)); sel = fr[::step]
        w = sum(f.width + 4 for f in sel) + 4; h = max(f.height for f in sel) + 16
        r = Image.new("RGBA", (max(w, 200), h), "#24222c"); d = ImageDraw.Draw(r)
        d.text((4, 2), f"{k}  ({len(fr)} frames{', every %d' % step if step > 1 else ''})", fill=(230, 230, 240)); x = 4
        for f in sel:
            d.rectangle([x, 14, x + f.width - 1, 14 + f.height - 1], fill="#33313d")
            d.line([x + f.width // 2, 14, x + f.width // 2, 14 + f.height - 1], fill="#44424f")
            d.line([x, 14 + f.height // 2, x + f.width - 1, 14 + f.height // 2], fill="#44424f")
            r.alpha_composite(f, (x, 14)); x += f.width + 4
        rows.append(r)
    sheet = Image.new("RGBA", (max(r.width for r in rows), sum(r.height for r in rows)), "#24222c"); y = 0
    for r in rows: sheet.alpha_composite(r, (0, y)); y += r.height
    sheet.resize((sheet.width * a.scale, sheet.height * a.scale), Image.NEAREST).save(a.out); print("saved", a.out, sheet.size)


if __name__ == "__main__":
    main()
