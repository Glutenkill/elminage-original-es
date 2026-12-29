#!/usr/bin/env python3
"""Redibuja la carta 'おみくじ' (BTL.BIN, imagen 4bpp 0x324480) con 'AUGURIO' en vertical.
Paleta: 1=rojo oscuro ... 15=blanco (degradado), ideal para antialias.
Uso: omikuji_card.py BTL_in BTL_out [previa.png]"""
import sys,numpy as np; sys.path.insert(0,__file__.rsplit('/',1)[0]); import gimraw_lib as g
from PIL import Image,ImageDraw,ImageFont
b=bytearray(open(sys.argv[1],'rb').read()); p=0x324480
idx=g.read(b,p); pal=g.pal_before(b,p)
reg=np.zeros(idx.shape,bool); reg[8:93,24:50]=True; reg[30:116,31:60]=True
idx[reg]=15
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',11)
im=Image.new('L',(128,128),0); d=ImageDraw.Draw(im)
word='AUGURIO'; y=13
for ch in word:
    bb=f.getbbox(ch); d.text((37-(bb[2]-bb[0])//2-bb[0],y-bb[1]),ch,font=f,fill=255); y+=13
a=np.asarray(im)/255.0
lvl=np.clip(np.rint(15-a*14),1,15).astype(np.uint8)
m=reg&(a>0.08); idx[m]=lvl[m]
g.write(b,p,idx); open(sys.argv[2],'wb').write(b)
if len(sys.argv)>3: Image.fromarray(pal[idx].astype(np.uint8)).resize((384,384),Image.NEAREST).save(sys.argv[3])
print('ok')
