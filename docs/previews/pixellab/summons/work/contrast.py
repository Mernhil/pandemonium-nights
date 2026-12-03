"""How well each summon stands off the dark preview/night background: mean luminance and the share of body pixels
whose luminance is within 25 of the background (58, 56, 68). Run from the repo root: contrast.py [art dir]"""
import sys
from PIL import Image
A = sys.argv[1] if len(sys.argv) > 1 else 'art'
BG = (58, 56, 68); L = lambda c: .299 * c[0] + .587 * c[1] + .114 * c[2]; Lb = L(BG)
for k in 'minion_skeleton minion_brute summon_doctor_golem summon_bone_colossus summon_guardian summon_imp summon_footman minion_flask_carrier summon_banner summon_sun_standard'.split():
    out = []
    for src in (f'docs/previews/pixellab/summons/work/old/{k}', f'{A}/{k}'):
        an = 'fly' if 'carrier' in k else 'idle'
        im = Image.open(f'{src}/{k}_{an}_0.png').convert('RGBA')
        ls = [L(p) for p in im.get_flattened_data() if p[3] >= 128 and p[3] != 90]
        out.append(f'L {sum(ls) / len(ls):5.1f} near-bg {sum(abs(l - Lb) < 25 for l in ls) / len(ls):4.0%}')
    print(f'{k:22s} old {out[0]} | new {out[1]}')
