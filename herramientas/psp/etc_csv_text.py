#!/usr/bin/env python3
"""Textos de las tablas CSV de ETC.BIN (Elminage Gothic PSP).
extract ETC.BIN ram.bin unicos_etc.tsv   -> textos únicos que el juego carga (aparecen en un volcado de RAM)
extract_all ETC.BIN unicos_etc.tsv  -> añade todos los campos japoneses restantes (ids 10000+)
insert  ETC.BIN unicos_etc.tsv salida.BIN tr_*.tsv  -> sustituye cada campo en su sitio, rellenando con espacios
Formato unicos: id<TAB>longitud_bytes<TAB>texto ; tr: id<TAB>texto ('@JP' = dejar)."""
import re, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0]); import elminage_text as e
JP = re.compile(rb'[\x81-\x9f\xe0-\xef][\x40-\xfc]')
LETTER = re.compile(r'[\u3040-\u30ff\u4e00-\u9fff\uff66-\uff9f]')
def fields(a):
    for m in re.finditer(rb'[^,\r\n"\x00]+', a):
        s = m.group()
        if JP.search(s): yield m.start(), s
def extract(etc, ram, out):
    a = open(etc, 'rb').read(); d = open(ram, 'rb').read(); seen = {}
    for p, s in fields(a):
        try: t = s.decode('cp932')
        except UnicodeDecodeError: continue
        if not LETTER.search(t): continue
        if not ((b'\x00' + s + b'\x00') in d or (len(s) >= 8 and s in d)): continue
        seen[t] = min(seen.get(t, 10**9), len(s))
    with open(out, 'w', encoding='utf-8') as f:
        for i, (t, n) in enumerate(seen.items()): f.write('%d\t%d\t%s\n' % (i, n, t))
def extract_all(etc, uni):
    # añade a unicos TODOS los campos japoneses que aún no estén (ids desde 10000)
    a = open(etc, 'rb').read(); old = open(uni, encoding='utf-8').read().split('\n')
    have = {l.split('\t', 2)[2] for l in old if l.count('\t') >= 2}; new = {}; first = {}
    for p, s in fields(a):
        try: t = s.decode('cp932')
        except UnicodeDecodeError: continue
        if not LETTER.search(t) or t in have: continue
        new[t] = min(new.get(t, 10**9), len(s)); first.setdefault(t, p)
    with open(uni, 'a', encoding='utf-8') as f:
        for k, t in enumerate(sorted(new, key=lambda t: first[t])): f.write('%d\t%d\t%s\n' % (10000 + k, new[t], t))
    print('nuevos', len(new))
def insert(etc, uni, out, trs):
    a = bytearray(open(etc, 'rb').read())
    ids = {}
    for l in open(uni, encoding='utf-8').read().split('\n'):
        if l.count('\t') < 2: continue
        i, n, t = l.split('\t', 2)
        try: ids[t.encode('cp932')] = i
        except UnicodeEncodeError: pass
    tr = {}
    for f in trs:
        for l in open(f, encoding='utf-8').read().splitlines():
            if '\t' in l:
                i, t = l.split('\t', 1)
                if t == '@JP': tr.pop(i, None)
                else: tr[i] = t
    n = 0
    for p, s in list(fields(bytes(a))):
        i = ids.get(s)
        if i is None or i not in tr: continue
        b = e.enc(tr[i])
        if len(b) > len(s): print('NO CABE', i, tr[i]); continue
        a[p:p+len(s)] = b + b' ' * (len(s) - len(b)); n += 1
    open(out, 'wb').write(a); print('campos sustituidos', n)
if __name__ == '__main__':
    if sys.argv[1] == 'extract': extract(*sys.argv[2:5])
    elif sys.argv[1] == 'extract_all': extract_all(*sys.argv[2:4])
    else: insert(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:])
