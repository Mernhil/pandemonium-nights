import sys,os
from PIL import Image, ImageDraw
p=sys.argv[1]; n=int(sys.argv[2]); s=int(sys.argv[3]); cols=int(sys.argv[4])
ims=[Image.open(f'raw/{p}_c{i}.png').convert('RGBA') for i in range(n)]
w,h=ims[0].size; W,H=w*s+4,h*s+12
sh=Image.new('RGBA',(cols*W,((n+cols-1)//cols)*H),(70,68,80,255)); d=ImageDraw.Draw(sh)
for i,im in enumerate(ims):
    x,y=(i%cols)*W,(i//cols)*H
    sh.alpha_composite(im.resize((w*s,h*s),0),(x,y+10)); d.text((x+2,y),str(i),fill=(255,230,120))
sh.save(f'{p}_cands.png'); print(p,sh.size)
