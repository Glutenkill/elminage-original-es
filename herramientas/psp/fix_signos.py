#!/usr/bin/env python3
"""Para las traducciones que no caben, quita ¡ y ¿ y escribe un fichero de arreglo.
Uso: fix_signos.py unicos.tsv salida_fix.tsv tr_*.tsv"""
import sys; sys.path.insert(0, __file__.rsplit('/',1)[0]); import elminage_text as e
lim={l.split('\t')[0]:int(l.split('\t')[1]) for l in open(sys.argv[1],encoding='utf-8').read().splitlines()}
tr={}
for f in sys.argv[3:]:
    for l in open(f,encoding='utf-8').read().splitlines():
        if '\t' in l: i,t=l.split('\t',1); tr[i]=t
out=[]
for i,t in tr.items():
    if t!='@JP' and len(e.enc(t))>lim[i]:
        t2=t.replace('¡','').replace('¿','')
        while len(e.enc(t2))>lim[i]: t2=t2.rstrip()[:-1]
        out.append(i+'\t'+t2)
open(sys.argv[2],'w',encoding='utf-8').write('\n'.join(out)+'\n'); print(len(out))
