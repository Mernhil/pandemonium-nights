"""Preview sheet for one creature key: every animation in a row, frames side by side, scaled up.

    py -3 tools/art/preview_sheet.py <key> [<key> ...] --out sheet.png [--scale 2] [--bg #2a2834]
Uses the generators directly (no build), so it can run before build_art.
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw


def collect():
    S, A = {}, {}
    from boss import build_boss
    from ember_enemies import build_ember_enemies
    from summons import build_summons
    for fn in (build_boss, build_ember_enemies, build_summons):
        s, a = fn(); S.update(s); A.update(a)
    return S, A


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("keys", nargs="+"); ap.add_argument("--out", required=True)
    ap.add_argument("--scale", type=int, default=2); ap.add_argument("--bg", default="#3a3846")
    ap.add_argument("--hero", help="built hero frame (feet at its bottom-centre row 39) shown next to the idle frames for scale")
    ap.add_argument("--fx", nargs=2, metavar=("FRAME", "FX"), help="overlay effect FX on FRAME (fx_boss_sweep origin: boss feet at (40, 56))")
    a = ap.parse_args()
    S, A = collect()
    rows = [(k, n) for k in a.keys for n in sorted(A) if n.startswith(k + "_") and not any(
        n.startswith(o + "_") and len(o) > len(k) for o in a.keys)]
    rows = [(k, n) for k, n in rows if "_p2_" not in n[len(k):] or k.endswith("_p2")]
    cw = max(S[f].width for _, n in rows for f in A[n]["frames"]); ch = max(S[f].height for _, n in rows for f in A[n]["frames"])
    cols = max(len(A[n]["frames"]) for _, n in rows)
    pad, lab = 4, 12
    sheet = Image.new("RGBA", (cols * (cw + pad) + pad, len(rows) * (ch + pad + lab) + pad), a.bg)
    d = ImageDraw.Draw(sheet)
    for r, (k, n) in enumerate(rows):
        y = pad + r * (ch + pad + lab)
        d.text((pad, y), f"{n}  ({len(A[n]['frames'])} frames, {sum(A[n]['ms'])} ms{', loop' if A[n]['loop'] else ''})", fill=(230, 230, 240))
        for c, f in enumerate(A[n]["frames"]):
            x = pad + c * (cw + pad)
            d.rectangle([x, y + lab, x + cw - 1, y + lab + ch - 1], fill="#4a4858")
            d.line([x, y + lab + ch - 8, x + cw - 1, y + lab + ch - 8], fill="#5a586a")
            sheet.alpha_composite(S[f], (x, y + lab))
    extra = []
    if a.hero:
        hero = Image.open(a.hero).convert("RGBA"); p = Image.new("RGBA", (cw * 2 + 70, ch), "#4a4858")
        for i, k in enumerate(a.keys[:2]): p.alpha_composite(S[f"{k}_idle_0"], (i * (cw + 4), 0))
        p.alpha_composite(hero, (cw * 2 + 10, ch - 8 - 39)); extra.append(("game size, next to a hero", p))
    if a.fx:
        fr, fx = a.fx; f = S[fr]; e = S[fx]; p = Image.new("RGBA", (f.width + 40, f.height), "#4a4858")
        p.alpha_composite(f, (0, 0)); p.alpha_composite(e, (64 - 40, 120 - 56)); extra.append((f"{fr} + {fx}", p))
    if extra:
        hh = max(p.height for _, p in extra) + lab + pad
        big = Image.new("RGBA", (max(sheet.width, sum(p.width + pad for _, p in extra) + pad), sheet.height + hh), a.bg)
        big.alpha_composite(sheet, (0, hh)); d = ImageDraw.Draw(big); x = pad
        for t, p in extra:
            d.text((x, pad), t, fill=(230, 230, 240)); big.alpha_composite(p, (x, pad + lab)); x += p.width + pad
        sheet = big
    sheet = sheet.resize((sheet.width * a.scale, sheet.height * a.scale), Image.NEAREST)
    sheet.save(a.out); print("saved", a.out, sheet.size)


if __name__ == "__main__":
    main()
