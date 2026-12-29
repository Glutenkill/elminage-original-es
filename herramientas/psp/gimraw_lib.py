"""Lectura/escritura de imágenes GIM sin cabecera (ANIME.BIN Elminage). Índices como numpy."""
import struct,numpy as np
def info(b,p):
    fmt,order,w,h=struct.unpack_from('<4H',b,p+0x14); return fmt,order,w,h
def pal_before(b,p):
    import re
    best=None
    for m in re.finditer(rb'\x05\x00\x00\x00(....)\1\x10\x00\x00\x00\x30\x00\x00\x00',b[max(0,p-0x2000):p],re.S): best=max(0,p-0x2000)+m.start()
    q=best; n=struct.unpack_from('<H',b,q+0x18)[0]; raw=b[q+0x50:q+0x50+n*4]
    return np.frombuffer(raw,np.uint8).reshape(-1,4)
def geom(b,p):
    fmt,order,w,h=info(b,p); bpp=4 if fmt==4 else 8
    pitch=((w*bpp//8)+15)//16*16; hh=(h+7)//8*8; return fmt,order,w,h,bpp,pitch,hh
def read(b,p):
    fmt,order,w,h,bpp,pitch,hh=geom(b,p); d=np.frombuffer(b[p+0x50:p+0x50+pitch*hh],np.uint8)
    if order==1: d=d.reshape(hh//8,pitch//16,8,16).transpose(0,2,1,3).reshape(hh,pitch)
    else: d=d.reshape(hh,pitch)
    if bpp==4: d=np.stack([d&15,d>>4],2).reshape(hh,pitch*2)
    return d[:h,:w].copy()
def write(b,p,idx):
    fmt,order,w,h,bpp,pitch,hh=geom(b,p)
    full=np.zeros((hh,pitch*(2 if bpp==4 else 1)),np.uint8)
    old=read(bytes(b),p) if False else None
    d=np.frombuffer(bytes(b[p+0x50:p+0x50+pitch*hh]),np.uint8)
    if order==1: d=d.reshape(hh//8,pitch//16,8,16).transpose(0,2,1,3).reshape(hh,pitch)
    else: d=d.reshape(hh,pitch)
    d=d.copy()
    if bpp==8: d[:h,:w]=idx
    else:
        e=np.stack([d&15,d>>4],2).reshape(hh,pitch*2); e[:h,:w]=idx; d=(e[:,0::2]|(e[:,1::2]<<4)).astype(np.uint8)
    if order==1: d=d.reshape(hh//8,8,pitch//16,16).transpose(0,2,1,3).reshape(-1)
    else: d=d.reshape(-1)
    b[p+0x50:p+0x50+pitch*hh]=d.tobytes()
