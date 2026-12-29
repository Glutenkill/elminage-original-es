#!/usr/bin/env python3
"""Vista ampliada x2 de una imagen GIM con las filas de borde inferior de botones numeradas.
Uso: ui_view.py ANIME.BIN offset_hex salida_prefijo"""
import sys,numpy as np,cv2; sys.path.insert(0,__file__.rsplit('/',1)[0]); import gimraw_lib as g
b=open(sys.argv[1],'rb').read(); p=int(sys.argv[2],16)
idx=g.read(b,p); pal=g.pal_before(b,p); img=pal[idx]; lum=img[:,:,:3].astype(int).mean(2)
H,W=idx.shape
def runs(y,T=40,minl=30):
    r=[];x=0;row=lum[y]>T
    while x<W:
        if row[x]:
            x0=x
            while x<W and row[x]: x+=1
            if x-x0>=minl: r.append((x0,x-1))
        else: x+=1
    return r
v=cv2.cvtColor(img[:,:,:3].astype(np.uint8),cv2.COLOR_RGB2BGR)
v=cv2.resize(v,None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST)
for y in range(12,H):
    r=runs(y)
    if len(r)>=1 and (y+1>=H or not runs(y+1)):
        for k,(x0,x1) in enumerate(r):
            cv2.putText(v,'%d.%d'%(y,k),(2*x1-50,2*y-4),cv2.FONT_HERSHEY_PLAIN,0.8,(0,255,0),1)
for i in range(0,2*H,512):
    cv2.imwrite('%s_%d.png'%(sys.argv[3],i//512),v[i:i+512])
