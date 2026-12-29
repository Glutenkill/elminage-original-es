#!/usr/bin/env python3
"""Detecta botones (rectángulos con marco) en una hoja de interfaz PNG.
Uso: button_detect.py hoja.png cajas.tsv vista.png [umbral]"""
import sys,cv2,numpy as np
im=cv2.imread(sys.argv[1],cv2.IMREAD_UNCHANGED)
T=int(sys.argv[4]) if len(sys.argv)>4 else 60
l=im[:,:,:3].astype(int).mean(2)
m=((l>T)&(im[:,:,3]>100)).astype(np.uint8)
H,W=m.shape; boxes=[]
# marcos: tramos horizontales largos en una fila, emparejados con otro 12-17 filas más abajo
segs=[]
for y in range(H):
    row=m[y]; x=0
    while x<W:
        if row[x]:
            x0=x
            while x<W and row[x]: x+=1
            if x-x0>=30: segs.append((x0,y,x-x0))
        else: x+=1
cand=[]
for (x,y,w) in segs:
    best=None
    for (x2,y2,w2) in segs:
        d=y2-y
        if 12<=d<=17:
            ov=min(x+w,x2+w2)-max(x,x2)
            if ov>=0.85*max(w,w2) and (best is None or d<best[0]): best=(d,x2,w2)
    if best:
        d,x2,w2=best; cand.append((min(x,x2),y,max(x+w,x2+w2)-min(x,x2),d+1))
# quitar solapados (quedarse con el primero de arriba)
for c in cand:
    if not any(abs(c[1]-o[1])<6 and min(c[0]+c[2],o[0]+o[2])-max(c[0],o[0])>0.5*c[2] for o in boxes):
        # descartar si esta fila es fondo de otro botón (otro empieza 12-17 arriba y solapa)
        boxes.append(c)
boxes.sort(key=lambda b:(b[1],b[0]))
v=cv2.cvtColor(im,cv2.COLOR_BGRA2BGR); v=cv2.resize(v,None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST)
with open(sys.argv[2],'w') as f:
    for k,(x,y,w,h) in enumerate(boxes):
        f.write('%d\t%d\t%d\t%d\t%d\n'%(k,x,y,w,h))
        cv2.rectangle(v,(2*x,2*y),(2*(x+w),2*(y+h)),(0,255,0),1)
        cv2.putText(v,str(k),(2*x+2,2*y+12),cv2.FONT_HERSHEY_PLAIN,0.9,(0,255,255),1)
cv2.imwrite(sys.argv[3],v); print(len(boxes))
