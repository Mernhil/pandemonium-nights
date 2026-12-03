"""PixelLab base images -> game canvas (feet on the game's ground point). Run from this folder."""
from PIL import Image
# key: (raw prefix, canvas, ground point; carrier: y offset instead of feet)
K = {'minion_skeleton': ('skel', (32, 32), (16, 29)), 'minion_brute': ('brute', (48, 44), (24, 39)),
     'summon_doctor_golem': ('golem', (64, 64), (32, 58)), 'summon_bone_colossus': ('colossus', (80, 80), (40, 74)),
     'summon_guardian': ('guardian', (48, 44), (24, 39)), 'summon_imp': ('imp', (24, 24), (12, 22)),
     'summon_footman': ('footman', (40, 40), (20, 37)), 'minion_flask_carrier': ('carrier', (24, 24), (12, None)),
     'summon_banner': ('banner', (20, 44), (10, 42)), 'summon_sun_standard': ('sun', (20, 44), (10, 42))}
def place(im, key):
    _, (W, H), (gx, gy) = K[key]
    out = Image.new('RGBA', (W, H)); bb = im.getbbox()
    dx = gx - im.width // 2; dy = 0 if gy is None else gy - (bb[3] - 1)
    out.alpha_composite(im, (0, 0), (max(0, -dx), max(0, -dy))) if False else None
    tmp = Image.new('RGBA', (W + 200, H + 200)); tmp.alpha_composite(im, (100 + dx, 100 + dy))
    return tmp.crop((100, 100, 100 + W, 100 + H))
if __name__ == '__main__':
    for key, (p, *_ ) in K.items():
        im = Image.open(f'raw/{p}_base.png').convert('RGBA'); o = place(im, key)
        lost = im.getbbox() and (sum(1 for a in im.getchannel('A').getdata() if a) - sum(1 for a in o.getchannel('A').getdata() if a))
        o.save(f'raw/{p}_placed.png'); print(key, o.getbbox(), 'pixels cut:', lost)
