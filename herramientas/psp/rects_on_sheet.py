#!/usr/bin/env python3
"""Dibuja sobre una hoja los recortes de layout_rects que encajan con su texto (bordes sin texto).
Uso: rects_on_sheet.py ANIME.BIN offset_hex rects.tsv y0 y1 salida.png salida.txt"""
import sys,numpy as np,cv2; sys.path.insert(0,__file__.rsplit('/',1)[0]); import gimraw_lib as g
b=open(sys.argv[1],'rb').read(); p=int(sys.argv[2],16); y0,y1=int(sys.argv[4]),int(sys.argv[5])
idx=g.read(b,p); pal=g.pal_before(b,p); L=pal[idx][:,:,:3].astype(int).mean(2); br=L>120; H,W=idx.shape
R=set()
for l in open(sys.argv[3]):
    o,t,x,y,w,h=l.split(); R.add((int(x),int(y),int(w),int(h)))
good=[]
for (x,y,w,h) in R:
    if y<y0 or y>y1 or x+w>W or y+h>H: continue
    if br[y:y+h,x:x+w].sum()<12: continue
    lc=br[y:y+h,x-1].sum() if x>0 else 0; rc=br[y:y+h,x+w].sum() if x+w<W else 0
    if lc+rc<=2: good.append((x,y,w,h))
good.sort(key=lambda r:(r[1],r[0]))
v=cv2.cvtColor(pal[idx][:,:,:3].astype(np.uint8),cv2.COLOR_RGB2BGR); v=cv2.resize(v,None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST)
for k,(x,y,w,h) in enumerate(good):
    cv2.rectangle(v,(2*x,2*y),(2*(x+w)-1,2*(y+h)-1),(0,255,0),1); cv2.putText(v,str(k),(2*x+1,2*y+8),cv2.FONT_HERSHEY_PLAIN,0.6,(0,255,255),1)
cv2.imwrite(sys.argv[6],v[2*y0:2*y1+40]); open(sys.argv[7],'w').write('\n'.join('%d %d %d %d %d'%((k,)+r) for k,r in enumerate(good))); print(len(good))
