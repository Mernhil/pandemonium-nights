"""Heroes phase 3: map PixelLab animate_image frames (hanim/<key>_<anim>_<i>.png, 0 = approved still) onto the
game's frame names. idle 2, walk 4 (frames 1-4), attack 3 (+ attack_up/attack_down for Paladins). Floating
extras are dropped by clean(); ground shadow and hurt flash are local. Run from this folder."""
import os
from PIL import Image
from assemble import clean, flash, shadow
from fix_saint_halo import fix as saint_halo
OUT = '../../../../../tools/art/pixellab/'
W = [1, 2, 3, 4]
# key: {anim: frame indices}; hurt name
C = {
 'mage':                ({'idle': [0, 2], 'walk': W, 'attack': [0, 3, 4]}, 'mage_hurt'),
 'mage_fire':           ({'idle': [0, 2], 'walk': W, 'attack': [1, 2, 4]}, None),
 'mage_necro':          ({'idle': [0, 1], 'walk': W, 'attack': [1, 2, 3]}, None),
 'mage_sun':            ({'idle': [0, 2], 'walk': W, 'attack': [1, 2, 3]}, None),
 'mage_lich':           ({'idle': [0, 2], 'walk': W, 'attack': [1, 3, 4]}, None),
 'mage_lich_ghost':     ({'idle': [0, 2], 'walk': W}, False),
 'paladin':             ({'idle': [0, 2], 'walk': W, 'attack': [1, 2, 4], 'attack_up': [1, 2, 3], 'attack_down': [2, 3, 4]}, 'paladin_hurt'),
 'paladin_bastion':     ({'idle': [0, 2], 'walk': W, 'attack': [1, 3, 4], 'attack_up': [1, 3, 4], 'attack_down': [1, 2, 3]}, None),
 'paladin_crusader':    ({'idle': [0, 2], 'walk': W, 'attack': [1, 2, 3], 'attack_up': [1, 2, 4], 'attack_down': [2, 3, 4]}, None),
 'paladin_dawnbreaker': ({'idle': [0, 2], 'walk': W, 'attack': [1, 3, 4], 'attack_up': [1, 2, 3], 'attack_down': [2, 3, 4]}, None),
 'paladin_saint':       ({'idle': [0, 2], 'walk': W, 'attack': [1, 3, 4], 'attack_up': [1, 2, 3], 'attack_down': [1, 2, 3]}, None),
}
for key, (anims, hn) in C.items():
    os.makedirs(OUT + key, exist_ok=True); fr = {}
    for an, idx in anims.items():
        fr[an] = [clean(Image.open(f'hanim/{key}_{an}_{i}.png').convert('RGBA')) for i in idx]
        if key == 'paladin_saint': fr[an] = [saint_halo(f) for f in fr[an]]
        for j, f in enumerate(fr[an]): shadow(f).save(f'{OUT}{key}/{key}_{an}_{j}.png')
    if hn is not False: shadow(flash(fr['idle'][0])).save(f'{OUT}{key}/{hn or key + "_hurt_0"}.png')
    print(key, {a: len(f) for a, f in fr.items()})
