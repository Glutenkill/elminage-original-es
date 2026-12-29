#!/usr/bin/env python3
"""Busca en un archivo registros de recorte de sprites de 7 int32: (tex, x, y, w, h, 0, 0).
Uso: layout_rects.py ANIME.BIN salida.tsv"""
import sys,struct,numpy as np
b=open(sys.argv[1],'rb').read()
a=np.frombuffer(b[:len(b)//4*4],dtype='<i4')
out=[]
for sh in range(1):
    t=a
    n=len(t)-7
    for i in range(0,n):
        tex,x,y,w,h,z1,z2=t[i:i+7]
        if 0<=tex<=16 and 0<=x<512 and 0<=y<512 and 4<=w<=512 and 6<=h<=40 and z1==0 and z2==0 and x+w<=512 and y+h<=512:
            # vecino: el siguiente registro también debe parecer válido o el anterior
            nx=t[i+7:i+14] if i+14<=len(t) else None
            pv=t[i-7:i] if i>=7 else None
            ok=lambda r: r is not None and len(r)==7 and 0<=r[0]<=16 and r[5]==0 and r[6]==0 and 0<=r[1]<512 and 0<=r[2]<512 and 0<r[3]<=512 and 0<r[4]<=512
            if ok(nx) or ok(pv): out.append((i*4,tex,x,y,w,h))
with open(sys.argv[2],'w') as f:
    for r in out: f.write('%x\t%d\t%d\t%d\t%d\t%d\n'%r)
print(len(out))
