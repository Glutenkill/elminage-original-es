#!/usr/bin/env python3
"""Detecta celdas (cajas de relleno oscuro con texto claro) en una imagen GIM de ANIME.BIN.
Uso: cell_detect.py ANIME.BIN offset_hex salida.tsv vista.png
TSV: id x0 y0 x1 y1 alineación(l/c/r)  -> rellena la traducción como 8ª columna para ui_relabel (modo B)"""
import sys,numpy as np,cv2; sys.path.insert(0,__file__.rsplit('/',1)[0]); import gimraw_lib as g
b=open(sys.argv[1],'rb').read(); p=int(sys.argv[2],16)
idx=g.read(b,p); pal=g.pal_before(b,p); rgb=pal[:,:3].astype(int); lum=rgb.mean(1); al=pal[:,3]
L=lum[idx]; H,W=idx.shape
# celdas = islas de píxeles opacos separadas por píxeles transparentes
op=(al[idx]>0).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(op,4)
cells=[]
for i in range(1,n):
    x,y,w,h,a=st[i]
    if 8<=h<=24 and w>=12:
        sub=L[y:y+h,x:x+w]
        if (sub>110).sum()>=8: cells.append((x,y,x+w-1,y+h-1))
# quitar duplicados/solapados (quedarse con el mayor)
cells.sort(key=lambda c:-(c[2]-c[0])*(c[3]-c[1]))
keep=[]
for c in cells:
    if not any(c[0]>=k[0]-1 and c[2]<=k[2]+1 and c[1]>=k[1]-1 and c[3]<=k[3]+1 for k in keep): keep.append(c)
keep.sort(key=lambda c:(c[1]//6,c[0]))
img=pal[idx][:,:,:3].astype(np.uint8); v=cv2.cvtColor(img,cv2.COLOR_RGB2BGR); v=cv2.resize(v,None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST)
with open(sys.argv[3],'w') as f:
    for k,(x0,y0,x1,y1) in enumerate(keep):
        sub=L[y0:y1+1,x0:x1+1]>110; xs=np.where(sub.any(0))[0]
        lm,rm=xs[0],(x1-x0)-xs[-1]
        a='c' if abs(lm-rm)<=4 else ('l' if lm<rm else 'r')
        f.write('%d\t%d\t%d\t%d\t%d\t%s\n'%(k,x0,y0,x1,y1,a))
        cv2.rectangle(v,(2*x0,2*y0),(2*x1+1,2*y1+1),(0,255,0),1)
        cv2.putText(v,str(k),(2*x0+1,2*y0+9),cv2.FONT_HERSHEY_PLAIN,0.7,(0,255,255),1)
for i in range(0,2*H,512):
    for j in range(0,2*W,512): cv2.imwrite(sys.argv[4].replace('.png','_%d%d.png'%(i//512,j//512)),v[i:i+512,j:j+512])
print(len(keep))
