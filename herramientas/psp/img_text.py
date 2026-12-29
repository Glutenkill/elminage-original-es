#!/usr/bin/env python3
"""Sustituye un texto pintado en una imagen GIM (ANIME/BTL): borra la zona (color de fondo por fila,
transparencia incluida) y escribe el texto nuevo con antialias en el color del texto original.
Uso: img_text.py ARCH_in ARCH_out config.tsv [carpeta_previas]
config: offset_hex x0 y0 x1 y1 texto alineación(l/c/r) [tamaño] [fuente: serif|sans] [fondo: fila|izq]
  fondo=izq copia la textura del bloque de la izquierda (para fondos con textura)"""
import sys,os,numpy as np; sys.path.insert(0,__file__.rsplit('/',1)[0]); import gimraw_lib as g
from PIL import Image,ImageDraw,ImageFont
F={'serif':'/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf','sans':'/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'}
b=bytearray(open(sys.argv[1],'rb').read()); cache={}
for line in open(sys.argv[3],encoding='utf-8'):
    if not line.strip() or line[0]=='#': continue
    c=line.rstrip('\n').split('\t'); p=int(c[0],16); x0,y0,x1,y1=map(int,c[1:5]); text=c[5]; al=c[6]
    size=int(c[7]) if len(c)>7 and c[7] else None; font=F[c[8] if len(c)>8 and c[8] else 'serif']
    if p not in cache: cache[p]=[g.read(b,p),g.pal_before(b,p).astype(int)]
    idx,pal=cache[p]; reg=idx[y0:y1+1,x0:x1+1]; P=pal[reg]
    lum=P[...,:3].mean(2)*(P[...,3]/255.0)
    # color de texto: media de los píxeles más claros
    th=np.percentile(lum,92); tc=P[lum>=th].mean(0)
    # fondo por fila: valor más común entre los píxeles oscuros
    rowbg=[]
    for r,l in zip(reg,lum):
        d=r[l<max(40,np.percentile(lum,40)+10)]
        v,n=np.unique(d if len(d) else r,return_counts=True); rowbg.append(v[n.argmax()])
    rowbg=np.array(rowbg)
    W0=x1-x0+1
    if len(c)>9 and c[9]=='izq': src=idx[y0:y1+1,x0-W0:x0].copy()
    else: src=np.broadcast_to(rowbg[:,None],reg.shape).copy()
    reg[:]=src
    W,H=x1-x0+1,y1-y0+1
    s=size or H
    while s>6:
        f=ImageFont.truetype(font,s); bb=f.getbbox(text)
        if bb[2]-bb[0]<=W-1 and bb[3]-bb[1]<=H: break
        s-=1
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); bb=f.getbbox(text)
    x={'l':-bb[0],'r':W-1-bb[2],'c':(W-(bb[2]-bb[0]))//2-bb[0]}[al]
    d.text((x,(H-(bb[3]-bb[1]))//2-bb[1]),text,font=f,fill=255)
    a=(np.asarray(im)/255.0)[...,None]
    tgt=pal[src]*(1-a)+tc[None,None,:]*a
    cand=np.unique(idx)
    dist=((tgt[:,:,None,:]-pal[cand][None,None,:,:])**2*np.array([1,1,1,2])).sum(3)
    out=cand[dist.argmin(2)]; m=a[...,0]<0.12; out[m]=src[m]; reg[:]=out
for p,(idx,pal) in cache.items():
    g.write(b,p,idx)
    if len(sys.argv)>4:
        os.makedirs(sys.argv[4],exist_ok=True); im=Image.fromarray(pal[idx].astype(np.uint8)); bg=Image.new('RGBA',im.size,(60,0,60,255)); bg.alpha_composite(im); bg.save('%s/%07x.png'%(sys.argv[4],p))
open(sys.argv[2],'wb').write(b); print('ok',len(cache))
