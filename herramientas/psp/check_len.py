#!/usr/bin/env python3
"""Lista traducciones que no caben (los ficheros posteriores sustituyen a los anteriores; '@JP' = dejar original).
Uso: check_len.py unicos.tsv tr_*.tsv"""
import sys; sys.path.insert(0, __file__.rsplit('/',1)[0]); import elminage_text as e
lim = {}
for l in open(sys.argv[1], encoding='utf-8').read().split('\n'):
    if l.count('\t') < 2: continue
    i, n, t = l.split('\t', 2); lim[i] = int(n)
tr = {}
for f in sys.argv[2:]:
    for l in open(f, encoding='utf-8').read().splitlines():
        if '\t' in l: i, t = l.split('\t', 1); tr[i] = t
bad = 0
for i, t in sorted(tr.items(), key=lambda x: int(x[0])):
    if t == '@JP': continue
    try: n = len(e.enc(t))
    except Exception as ex: print('ERROR', i, ex); bad += 1; continue
    if n > lim[i]: print('%s\t%d>%d\t%s' % (i, n, lim[i], t)); bad += 1
print('hechos', len(tr), 'no caben', bad)
