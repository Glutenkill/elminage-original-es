#!/usr/bin/env python3
"""Detecta cajas de texto (claro, poco saturado) en una hoja de interfaz PNG.
Uso: label_detect.py hoja.png salida_cajas.tsv vista.png"""
import sys,cv2,numpy as np
im=cv2.imread(sys.argv[1],cv2.IMREAD_UNCHANGED)
rgb=im[:,:,:3].astype(int); a=im[:,:,3]
l=rgb.mean(2); sat=rgb.max(2)-rgb.min(2)
m=((l>120)&(sat<70)&(a>100)).astype(np.uint8)
# quitar líneas largas (marcos)
hl=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_RECT,(25,1)))
vl=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_RECT,(1,18)))
m2=m&~hl&~vl
c=cv2.morphologyEx(m2,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_RECT,(7,5)))
n,lab,st,_=cv2.connectedComponentsWithStats(c,8)
boxes=[]
for i in range(1,n):
    x,y,w,h,ar=st[i]
    if 7<=h<=22 and w>=9 and ar>=30: boxes.append((x,y,w,h))
boxes.sort(key=lambda b:(b[1]//6,b[0]))
v=cv2.cvtColor(im,cv2.COLOR_BGRA2BGR); v=cv2.resize(v,None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST)
with open(sys.argv[2],'w') as f:
    for k,(x,y,w,h) in enumerate(boxes):
        f.write('%d\t%d\t%d\t%d\t%d\n'%(k,x,y,w,h))
        cv2.rectangle(v,(2*x,2*y),(2*(x+w),2*(y+h)),(0,255,0),1)
        cv2.putText(v,str(k),(2*x,2*y+10),cv2.FONT_HERSHEY_PLAIN,0.8,(0,255,255),1)
cv2.imwrite(sys.argv[3],v); print(len(boxes))
