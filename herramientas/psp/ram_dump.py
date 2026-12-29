#!/usr/bin/env python3
"""Vuelca la RAM de usuario de la PSP (0x08800000-0x0A000000) desde PPSSPPHeadless --debugger=PUERTO.
El EBOOT ya está descifrado en memoria. Uso: ram_dump.py PUERTO salida.bin"""
import sys,json,base64,websocket
ws=websocket.create_connection('ws://127.0.0.1:%s/debugger'%sys.argv[1],timeout=120)
def call(ev,**k):
    ws.send(json.dumps(dict(event=ev,**k)))
    while True:
        r=json.loads(ws.recv())
        if r.get('event') in (ev,'error'): return r
out=b''
for a in range(0x08800000,0x0A000000,0x400000):
    out+=base64.b64decode(call('memory.read',address=a,size=0x400000)['base64'])
open(sys.argv[2],'wb').write(out); print(len(out))
