#!/usr/bin/env python3
"""Busca en los archivos del juego las texturas del log de PPSSPP (leídas de la RAM por el depurador).
Uso: tex_find.py PUERTO archivo1 [archivo2...]  -> dirección RAM, archivo, offset"""
import sys,json,base64,websocket,re
port=sys.argv[1]; files={f:open(f,'rb').read() for f in sys.argv[2:]}
ws=websocket.create_connection('ws://127.0.0.1:%s/debugger'%port,timeout=60)
def rd(a,n):
    ws.send(json.dumps(dict(event='memory.read',address=a,size=n)))
    while True:
        r=json.loads(ws.recv())
        if r.get('event') in ('memory.read','error'): return base64.b64decode(r.get('base64',''))
seen=set()
for l in open('/tmp/texlog.txt'):
    m=re.match(r'(\w+) fmt=(\d+) w=(\d+) h=(\d+) bw=(\d+)',l)
    a,f,w,h,bw=int(m[1],16),int(m[2]),int(m[3]),int(m[4]),int(m[5])
    if a in seen: continue
    seen.add(a); size=bw*h*(4 if f==4 else 8)//8
    d=rd(a,size)
    for off in range(size//4,size,size//8):
        c=d[off:off+64]
        if len(set(c))<6: continue
        for fn,b in files.items():
            p=b.find(c)
            if p>=0: print('%08x f%d %dx%d -> %s 0x%x'%(a,f,bw,h,fn.split('/')[-1],p-off)); break
        else: continue
        break
    else: print('%08x f%d %dx%d -> ?'%(a,f,bw,h))
