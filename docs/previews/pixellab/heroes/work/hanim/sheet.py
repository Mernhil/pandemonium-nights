from PIL import Image, ImageDraw
import sys
jobs=[l.split() for l in open('jobs_heroes_anim.txt')]
keys=[]; 
for k,a,j in jobs:
    if k not in keys: keys.append(k)
order=['idle','walk','attack','attack_up','attack_down']
S=3; FW=48*S; FH=44*S
for name,ks in (('mage',[k for k in keys if k.startswith('mage')]),('paladin',[k for k in keys if k.startswith('paladin')])):
    an=[a for a in order if any(a==x[1] and x[0] in ks for x in jobs)]
    W=len(an)*(5*FW+20); H=len(ks)*(FH+14)
    sh=Image.new('RGBA',(W,H),(52,50,62,255)); d=ImageDraw.Draw(sh)
    for r,k in enumerate(ks):
        for c,a in enumerate(an):
            x0=c*(5*FW+20); y0=r*(FH+14)
            d.text((x0+2,y0),f'{k} {a}',fill='white')
            for i in range(5):
                try: im=Image.open(f'hanim/{k}_{a}_{i}.png').convert('RGBA')
                except FileNotFoundError: continue
                sh.alpha_composite(im.resize((FW,FH),0),(x0+i*FW,y0+12))
    sh.save(f'hanim/sheet_{name}.png'); print(name,sh.size)
