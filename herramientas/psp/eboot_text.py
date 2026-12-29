#!/usr/bin/env python3
"""Textos Shift-JIS de un EBOOT PSP descifrado (ELF). Cadenas C terminadas en 0.
extract EBOOT.ELF unicos_eboot.tsv ; extract_nl EBOOT.ELF unicos_eboot.tsv (añade multilínea) ; insert EBOOT.ELF unicos_eboot.tsv salida tr_*.tsv
La traducción se rellena con ceros hasta la longitud original (no se mueve nada)."""
import re, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0]); import elminage_text as e
PAT = re.compile(rb'(?<=\x00)((?:[\x81-\x9f\xe0-\xef][\x40-\xfc]|[\x20-\x7e\n])+)(?=\x00)')
KANA = re.compile(r'[\u3040-\u30ff\u4e00-\u9fff]')
def strings(a):
    for m in PAT.finditer(a):
        s = m.group(1)
        try: t = s.decode('cp932').replace('\n', '{N}')
        except UnicodeDecodeError: continue
        if len(re.findall(r'[\u3040-\u30ff\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]', t)) >= 2 and KANA.search(t):
            yield m.start(1), s, t
def extract(src, out):
    a = open(src, 'rb').read(); seen = {}
    for p, s, t in strings(a):
        seen[t] = min(seen.get(t, 10**9), len(s))
    with open(out, 'w', encoding='utf-8') as f:
        for i, (t, n) in enumerate(seen.items()): f.write('%d\t%d\t%s\n' % (i, n, t))
def extract_nl(src, uni):
    # añade al final de unicos las cadenas multilínea ({N} = salto), con ids desde 5000
    a = open(src, 'rb').read(); old = open(uni, encoding='utf-8').read().splitlines()
    have = {l.split('\t', 2)[2] for l in old}; new = {}
    for p, s, t in strings(a):
        if '{N}' in t and t not in have: new[t] = min(new.get(t, 10**9), len(s))
    with open(uni, 'a', encoding='utf-8') as f:
        for k, (t, n) in enumerate(new.items()): f.write('%d\t%d\t%s\n' % (5000 + k, n, t))
    print('nuevas', len(new))
def insert(src, uni, out, trs):
    a = bytearray(open(src, 'rb').read()); ids = {}
    for l in open(uni, encoding='utf-8').read().splitlines():
        i, n, t = l.split('\t', 2); ids[t] = i
    tr = {}
    for f in trs:
        for l in open(f, encoding='utf-8').read().splitlines():
            if '\t' in l:
                i, t = l.split('\t', 1)
                if t == '@JP': tr.pop(i, None)
                else: tr[i] = t
    n = 0
    for p, s, t in list(strings(bytes(a))):
        i = ids.get(t)
        if i is None or i not in tr: continue
        b = b'\n'.join(e.enc(x) for x in tr[i].split('{N}'))
        if len(b) > len(s): print('NO CABE', i); continue
        a[p:p+len(s)] = b + b'\x00' * (len(s) - len(b)); n += 1
    open(out, 'wb').write(a); print('cadenas sustituidas', n)
if __name__ == '__main__':
    if sys.argv[1] == 'extract': extract(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == 'extract_nl': extract_nl(sys.argv[2], sys.argv[3])
    else: insert(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:])
