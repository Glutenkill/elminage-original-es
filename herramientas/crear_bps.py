#!/usr/bin/env python3
"""Crea un parche BPS (compatible con Flips / beat) para dos ficheros del mismo tamaño.
Uso: crear_bps.py original.iso traducido.iso salida.bps"""
import sys, zlib
def enc(n):
    o=bytearray()
    while True:
        x=n&0x7f; n>>=7
        if n: o.append(x); n-=1
        else: o.append(0x80|x); break
    return bytes(o)
a=open(sys.argv[1],'rb').read(); b=open(sys.argv[2],'rb').read()
assert len(a)==len(b), 'deben tener el mismo tamaño'
out=bytearray(b'BPS1'); out+=enc(len(a))+enc(len(b))+enc(0)
i=0; n=len(a); CH=1<<16
# tramos iguales -> SourceRead; distintos -> TargetRead
import numpy as np
A=np.frombuffer(a,np.uint8); B=np.frombuffer(b,np.uint8)
diff=np.nonzero(A!=B)[0]
pos=0
if len(diff):
    # agrupar diferencias separadas menos de 16 bytes
    gaps=np.nonzero(np.diff(diff)>16)[0]
    starts=np.concatenate(([diff[0]],diff[gaps+1])); ends=np.concatenate((diff[gaps]+1,[diff[-1]+1]))
    for s,e in zip(starts,ends):
        s=int(s); e=int(e)
        if s>pos: out+=enc(((s-pos-1)<<2)|0)      # SourceRead
        out+=enc(((e-s-1)<<2)|1); out+=b[s:e]     # TargetRead
        pos=e
if pos<n: out+=enc(((n-pos-1)<<2)|0)
out+=(zlib.crc32(a)&0xffffffff).to_bytes(4,'little')+(zlib.crc32(b)&0xffffffff).to_bytes(4,'little')
out+=(zlib.crc32(bytes(out))&0xffffffff).to_bytes(4,'little')
open(sys.argv[3],'wb').write(out); print('ok',len(out),'bytes')
