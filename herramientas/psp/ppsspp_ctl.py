#!/usr/bin/env python3
"""Control mínimo de PPSSPPHeadless por su depurador websocket (--debugger=PUERTO).
Uso: ppsspp_ctl.py PUERTO cmd [args]
  resume | screenshot archivo.png | press boton [segundos] | wait seg
Botones: cross circle triangle square start select up down left right ltrigger rtrigger"""
import sys, json, time, base64, websocket
port = sys.argv[1]
ws = websocket.create_connection('ws://127.0.0.1:%s/debugger' % port, timeout=60)
def call(ev, **kw):
    ws.send(json.dumps(dict(event=ev, **kw)))
    while True:
        r = json.loads(ws.recv())
        if r.get('event') in (ev, 'error'): return r
def run(args):
    c = args[0]
    if c == 'resume': print(call('cpu.resume'))
    elif c == 'screenshot':
        call('cpu.stepping'); r = call('gpu.buffer.screenshot', type='uri')
        if 'uri' not in r: r = call('gpu.buffer.renderColor', type='uri'); call('cpu.resume')
        if 'uri' in r: open(args[1], 'wb').write(base64.b64decode(r['uri'].split(',', 1)[1])); print('ok')
        else: print(r)
    elif c == 'press':
        b = args[1]; t = float(args[2]) if len(args) > 2 else 0.15
        call('input.buttons.press', button=b, duration=max(1, int(t * 60)))
        time.sleep(t + 0.1); print('ok')
    elif c == 'wait': time.sleep(float(args[1]))
    elif c == 'vram':  # vram salida.png [direccion_hex] [8888|5650] : captura leyendo la VRAM
        from PIL import Image
        addr = int(args[2], 16) if len(args) > 2 else 0x04000000
        fmt = args[3] if len(args) > 3 else '8888'
        bpp = 4 if fmt == '8888' else 2
        r = call('memory.read', address=addr, size=512 * 272 * bpp)
        d = base64.b64decode(r['base64'])
        if bpp == 4: im = Image.frombytes('RGBA', (512, 272), d).convert('RGB')
        else: im = Image.frombytes('RGB', (512, 272), d, 'raw', 'BGR;16')
        im.crop((0, 0, 480, 272)).save(args[1]); print('ok')
for chunk in ' '.join(sys.argv[2:]).split(';'):
    if chunk.strip(): run(chunk.split())
