import sys
from PIL import Image, ImageDraw
out=sys.argv[1]; rows=sys.argv[2:]   # each row: name:n
ims=[[Image.open(f'raw/{r.split(":")[0]}_{i}.png').convert('RGBA') for i in range(int(r.split(":")[1]))] for r in rows]
s=4; W=max(im[0].width for im in ims)*s+4; H=max(im[0].height for im in ims)*s+14
sh=Image.new('RGBA',(W*max(len(r) for r in ims),H*len(ims)),(70,68,80,255)); d=ImageDraw.Draw(sh)
for y,(r,row) in enumerate(zip(rows,ims)):
    for x,im in enumerate(row):
        sh.alpha_composite(im.resize((im.width*s,im.height*s),0),(x*W,y*H+12)); d.text((x*W+2,y*H),f'{r.split(":")[0]} {x}',fill=(255,220,120))
sh.save(out)
