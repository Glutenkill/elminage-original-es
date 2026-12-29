#!/usr/bin/env python3
"""Reajusta los saltos de linea de los dialogos ya traducidos dentro de SCP.BIN (Elminage Gothic PSP)
sin cambiar el tamano del archivo. Cada mensaje es 0x8B texto ... 1B00; 1B0D = salto, 1B01 = pagina.
Usa los espacios de relleno del final del mensaje. Si no cabe, deja el mensaje como estaba.
Uso: scp_wrap.py entrada.BIN salida.BIN [ancho=36] [lineas=3]"""
import sys
src, out = sys.argv[1], sys.argv[2]
W = int(sys.argv[3]) if len(sys.argv) > 3 else 36
H = int(sys.argv[4]) if len(sys.argv) > 4 else 3
d = bytearray(open(src, 'rb').read())

def ok_byte(b):  # ASCII imprimible o glifos de acentos (0xA6-0xB4)
    return 0x20 <= b < 0x7f or 0xa6 <= b <= 0xb4

def parse(seg):
    """devuelve lista de paginas; pagina = (prefijo_codigos, palabras)"""
    pages = []; i = 0; cur = bytearray(); pre = b''; texts = []
    for page in seg.split(b'\x1b\x01'):
        pre = b''
        while page.startswith(b'\x1b\x04'): pre += b'\x1b\x04'; page = page[2:]
        if b'\x1b' in page.replace(b'\x1b\x0d', b''): return None
        if any(not ok_byte(c) for c in page.replace(b'\x1b\x0d', b'')): return None
        words = page.replace(b'\x1b\x0d', b' ').split(b' ')
        pages.append((pre, [w for w in words if w]))
    return pages

def wrap(words):
    lines = []; cur = b''
    for w in words:
        if not cur: cur = w
        elif len(cur) + 1 + len(w) <= W: cur += b' ' + w
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def build(pages):
    outp = []
    for pre, words in pages:
        lines = wrap(words)
        if any(len(l) > W for l in lines): return None
        chunks = [lines[k:k+H] for k in range(0, len(lines), H)] or [[]]
        for j, ch in enumerate(chunks):
            outp.append((pre if j == 0 else b'') + b'\x1b\x0d'.join(ch))
    return b'\x1b\x01'.join(outp)

def too_wide(seg):
    for page in seg.split(b'\x1b\x01'):
        for l in page.split(b'\x1b\x0d'):
            if len(l.replace(b'\x1b\x04', b'')) > W: return True
    return False

n = done = 0; i = 0
while True:
    i = d.find(b'\x8b', i)
    if i < 0: break
    e = d.find(b'\x1b\x00', i + 1)
    if e < 0 or e - i > 1200: i += 1; continue
    seg = bytes(d[i+1:e])
    if not seg or not too_wide(seg): i += 1; continue
    pages = parse(seg)
    if pages is None: i += 1; continue
    n += 1
    body = seg.rstrip(b' ')
    room = len(seg)
    new = build(pages)
    if new is None or len(new) > room: i = e; continue
    # conserva el 1B01 final si el original terminaba en pagina
    d[i+1:e] = new + b' ' * (room - len(new)); done += 1; i = e
open(out, 'wb').write(d)
print('mensajes demasiado anchos', n, 'reajustados', done, 'sin sitio', n - done)
