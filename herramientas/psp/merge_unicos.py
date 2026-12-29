#!/usr/bin/env python3
"""Aplica traducciones de textos únicos (id<TAB>texto, ficheros tr_*.tsv) a todas las apariciones.
Uso: merge_unicos.py unicos.tsv extraido.tsv salida.tsv tr_*.tsv"""
import sys
uni={}
for l in open(sys.argv[1],encoding='utf-8').read().splitlines():
    i,n,t=l.split('\t',2); uni[t]=i
tr={}
for f in sys.argv[4:]:
    for l in open(f,encoding='utf-8').read().splitlines():
        if '\t' in l:
            i,t=l.split('\t',1)
            if t=='@JP': tr.pop(i,None)
            else: tr[i]=t
L=open(sys.argv[2],encoding='utf-8').read().splitlines()
out=[L[0]]; n=0
for l in L[1:]:
    p=l.split('\t')
    i=uni.get(p[2])
    if i in tr: p[3]=tr[i]; n+=1
    out.append('\t'.join(p))
open(sys.argv[3],'w',encoding='utf-8').write('\n'.join(out)+'\n'); print('traducidas',n,'de',len(L)-1)
