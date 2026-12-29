#!/usr/bin/env python3
"""Escribe texto con contorno sobre una imagen GIM con fondo transparente (logo de título).
Uso: logo_text.py ANIME_in ANIME_out offset_hex config.tsv [previa.png]
config: borrar x0 y0 x1 y1   |   texto x y tamaño alineación(l/c/r) R,G,B texto"""
import sys,numpy as np; sys.path.insert(0,__file__.rsplit('/',1)[0]); import gimraw_lib as g
from PIL import Image,ImageDraw,ImageFont
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
b=bytearray(open(sys.argv[1],'rb').read()); p=int(sys.argv[3],16)
idx=g.read(b,p); pal=g.pal_before(b,p).astype(int); H,W=idx.shape
transp=int(np.where(pal[:,3]==0)[0][0])
op=np.where(pal[:,3]==255)[0]
def near(c):
    d=((pal[op,:3]-np.array(c))**2).sum(1); return int(op[d.argmin()])
for line in open(sys.argv[4],encoding='utf-8'):
    c=line.rstrip('\n').split('\t')
    if c[0]=='borrar':
        x0,y0,x1,y1=map(int,c[1:5]); idx[y0:y1+1,x0:x1+1]=transp; continue
    x,y,s=int(c[1]),int(c[2]),int(c[3]); al=c[4]; rgb=tuple(map(int,c[5].split(','))); text=c[6]
    f=ImageFont.truetype(FONT,s); bb=f.getbbox(text); tw=bb[2]-bb[0]
    if al=='r': x-=tw
    elif al=='c': x-=tw//2
    im=Image.new('L',(W,H),0); ImageDraw.Draw(im).text((x-bb[0],y-bb[1]),text,font=f,fill=255)
    a=np.asarray(im)>100
    ol=np.zeros_like(a)
    for dy in (-1,0,1):
        for dx in (-1,0,1): ol|=np.roll(np.roll(a,dy,0),dx,1)
    idx[ol&~a]=near((15,10,5)); idx[a]=near(rgb)
g.write(b,p,idx); open(sys.argv[2],'wb').write(b)
if len(sys.argv)>5:
    im=Image.fromarray(pal[idx].astype(np.uint8)); bg=Image.new('RGBA',im.size,(70,90,120,255)); bg.alpha_composite(im); bg.save(sys.argv[5])
print('ok')
