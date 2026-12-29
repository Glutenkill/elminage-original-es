#!/usr/bin/env python3
"""Vuelca texturas usadas (log /tmp/texlog.txt del PPSSPP parcheado) leyendo la RAM por el depurador.
Uso: tex_dump.py PUERTO carpeta_salida  (CLUT4/CLUT8 en gris, sin paleta)"""
import sys,json,base64,websocket,re,os
from PIL import Image
port,out=sys.argv[1],sys.argv[2]; os.makedirs(out,exist_ok=True)
ws=websocket.create_connection('ws://127.0.0.1:%s/debugger'%port,timeout=60)
def call(ev,**k):
    ws.send(json.dumps(dict(event=ev,**k)))
    while True:
        r=json.loads(ws.recv())
        if r.get('event') in (ev,'error'): return r
def unswizzle(d,pitch,h):
    # PSP: bloques de 16 bytes x 8 filas
    out=bytearray(len(d)); bpr=pitch//16; i=0
    for by in range(h//8):
        for bx in range(bpr):
            for r in range(8):
                o=(by*8+r)*pitch+bx*16
                out[o:o+16]=d[i:i+16]; i+=16
    return bytes(out)
for l in open('/tmp/texlog.txt'):
    m=re.match(r'(\w+) fmt=(\d+) w=(\d+) h=(\d+) bw=(\d+)',l)
    a,f,w,h,bw=int(m[1],16),int(m[2]),int(m[3]),int(m[4]),int(m[5])
    bpp={4:4,5:8}.get(f)
    if not bpp: continue
    size=bw*h*bpp//8
    d=base64.b64decode(call('memory.read',address=a,size=size)['base64'])
    d=unswizzle(d,bw*bpp//8,h)
    if bpp==4:
        px=bytearray()
        for b in d: px+=bytes([(b&15)*17,(b>>4)*17])
    else: px=d
    Image.frombytes('L',(bw,h),bytes(px[:bw*h])).save('%s/%08x_f%d_%dx%d.png'%(out,a,f,bw,h))
print('ok')
