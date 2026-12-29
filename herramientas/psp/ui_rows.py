#!/usr/bin/env python3
"""Lista filas de borde inferior de botones (tramos claros largos) de una imagen GIM de ANIME.BIN.
Uso: ui_rows.py ANIME.BIN offset_hex"""
import sys,numpy as np; sys.path.insert(0,__file__.rsplit('/',1)[0]); import gimraw_lib as g
b=open(sys.argv[1],'rb').read(); p=int(sys.argv[2],16)
idx=g.read(b,p); pal=g.pal_before(b,p); lum=pal[idx][:,:,:3].astype(int).mean(2)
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
for y in range(H):
    r=runs(y)
    if r and (y+1>=H or not runs(y+1)) and y>=12: print(y,r)
