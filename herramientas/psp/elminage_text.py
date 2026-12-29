#!/usr/bin/env python3
"""Herramienta de texto para Elminage Gothic (PSP) - SCP.BIN.
Formato de los guiones: 0x8A <nombre> 1B00 = hablante; 0x8B <texto> 1B01 1B00 = mensaje;
1B0D = salto de línea; opciones tras A6 02 separadas por 1B00. Texto Shift-JIS en claro.
Uso:
  extraer:  elminage_text.py extract SCP.BIN salida.tsv
  insertar: elminage_text.py insert SCP.BIN traduccion.tsv SCP_nuevo.BIN
La inserción es en el mismo sitio: si la traducción es más corta se rellena con espacios;
si es más larga se rechaza (no se mueve nada, así no hay que tocar punteros)."""
import re, sys
SJ = rb'(?:[\x81-\x9f\xe0-\xef][\x40-\xfc]|[\x20-\x7e\xa1-\xdf])'
PAT = re.compile(rb'\x8a(' + SJ + rb'*)\x1b\x00\x8b((?:' + SJ + rb'|\x1b[\x01-\xff])*?)\x1b\x01\x1b\x00')
# códigos: {NL}=1B0D salto de línea, {P}=1B01 espera/pasar página, {1B04}... resto tal cual
def dec(b):
    out = ''; i = 0
    while i < len(b):
        if b[i] == 0x1b:
            c = b[i+1]; out += {0x0d: '{NL}', 0x01: '{P}'}.get(c, '{1B%02X}' % c); i += 2
        elif 0x81 <= b[i] <= 0x9f or 0xe0 <= b[i] <= 0xef:
            try: out += b[i:i+2].decode('cp932')
            except UnicodeDecodeError: out += '{%02X%02X}' % (b[i], b[i+1])
            i += 2
        else:
            try: out += b[i:i+1].decode('cp932')
            except UnicodeDecodeError: out += '{%02X}' % b[i]
            i += 1
    return out
# Tildes: glifos dibujados sobre katakana de medio ancho 0xA6-0xB4 (ver font_accents.py)
ACENTOS = 'áéíóúñ¡¿ÁÉÍÓÚÑü'
FALLBACK = str.maketrans({**{c: chr(0xFF66+i) for i, c in enumerate(ACENTOS)},
                          **dict(zip('Üºªōāūöæ«»“”', 'UoaoauoE""""'))})
def enc(s):
    s = s.translate(FALLBACK)
    out = b''
    for tok in re.split(r'(\{[^}]+\})', s):
        if tok == '{NL}': out += b'\x1b\x0d'
        elif tok == '{P}': out += b'\x1b\x01'
        elif re.fullmatch(r'\{1B[0-9A-F]{2}\}', tok): out += bytes([0x1b, int(tok[3:5], 16)])
        elif re.fullmatch(r'\{([0-9A-F]{2})+\}', tok): out += bytes.fromhex(tok[1:-1])
        else: out += tok.encode('cp932')
    return out
def extract(src, out):
    a = open(src, 'rb').read()
    with open(out, 'w', encoding='utf-8') as f:
        f.write('offset\tlongitud\toriginal\ttraduccion\n')
        for m in PAT.finditer(a):
            for g in (1, 2):
                s = m.group(g)
                if s: f.write('%06X\t%d\t%s\t\n' % (m.start(g), len(s), dec(s)))
def insert(src, tsv, out):
    a = bytearray(open(src, 'rb').read()); n = 0
    for line in open(tsv, encoding='utf-8').read().splitlines()[1:]:
        p = line.split('\t')
        if len(p) < 4 or not p[3].strip(): continue
        off, ln = int(p[0], 16), int(p[1]); t = enc(p[3])
        if len(t) > ln: print('DEMASIADO LARGO', p[0], len(t), '>', ln); continue
        a[off:off+ln] = t + b' ' * (ln - len(t)); n += 1
    open(out, 'wb').write(a); print('insertados', n)
if __name__ == '__main__':
    {'extract': lambda: extract(sys.argv[2], sys.argv[3]),
     'insert': lambda: insert(sys.argv[2], sys.argv[3], sys.argv[4])}[sys.argv[1]]()
