#!/usr/bin/env python3
"""Extrae imágenes de bloques GIM sin cabecera MIG (ANIME.BIN de Elminage Gothic PSP).
Bloque imagen: id=4, tamaño, siguiente, 0x10 | cab 0x30: fmt(u16) orden(u16) ancho alto bpp ...
Bloque paleta: id=5, igual, colores RGBA8888 (fmt 3). Orden 1 = swizzled.
Uso: gimraw_extract.py ANIME.BIN carpeta [lista.tsv]"""
import sys,struct,os,re
from PIL import Image
src,out=sys.argv[1],sys.argv[2]; os.makedirs(out,exist_ok=True)
b=open(src,'rb').read()
def unsw(d,pitch,h):
    o=bytearray(len(d));i=0
    for by in range((h+7)//8):
        for bx in range(pitch//16):
            for r in range(8):
                p=(by*8+r)*pitch+bx*16
                if p+16<=len(o) and i+16<=len(d): o[p:p+16]=d[i:i+16]
                i+=16
    return bytes(o)
def blocks():
    for m in re.finditer(rb'[\x04\x05]\x00\x00\x00(....)\1\x10\x00\x00\x00\x30\x00\x00\x00',b,re.S):
        p=m.start(); bid=b[p]; size=struct.unpack_from('<I',b,p+4)[0]
        fmt,order,w,h=struct.unpack_from('<4H',b,p+0x14)
        yield p,bid,size,fmt,order,w,h
pal=None; n=0; lst=[]
for p,bid,size,fmt,order,w,h in blocks():
    data=p+0x50
    if bid==5:
        cnt=w; raw=b[data:data+cnt*4]; pal=[tuple(raw[i:i+4]) for i in range(0,len(raw),4)]; continue
    if fmt not in (4,5) or not pal: continue
    bpp=4 if fmt==4 else 8
    pitch=((w*bpp//8)+15)//16*16; hh=(h+7)//8*8
    d=b[data:data+pitch*hh]
    if order==1: d=unsw(d,pitch,hh)
    px=[]
    for y in range(h):
        row=d[y*pitch:(y+1)*pitch]
        if bpp==8: px+=row[:w]
        else:
            for x in range(w): px.append((row[x//2]>>(4*(x&1)))&15)
    im=Image.new('RGBA',(w,h)); P=pal+[(0,0,0,0)]*256
    im.putdata([P[v] for v in px])
    name='%07x_%dx%d_f%d.png'%(p,w,h,fmt); im.save(os.path.join(out,name)); n+=1
    lst.append('%x\t%d\t%d\t%d\t%d'%(p,w,h,fmt,order))
if len(sys.argv)>3: open(sys.argv[3],'w').write('\n'.join(lst)+'\n')
print('imagenes',n)
