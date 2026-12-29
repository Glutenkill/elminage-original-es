#!/usr/bin/env python3
"""Traduce los nombres de quien habla (bloque 8A nombre 1B00 8B texto 1B01 1B00) en SCP.BIN ya traducido.
Si el nombre nuevo es más largo, usa los espacios de relleno del final del mensaje: el bloque
entero mide lo mismo y empieza/acaba en el mismo sitio. Uso: scp_names.py SCP_in SCP_out nombres.tsv
nombres.tsv: japonés<TAB>castellano[|alternativa más corta|...]"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0]); import elminage_text as e
b=bytearray(open(sys.argv[1],'rb').read())
N={}
for l in open(sys.argv[3],encoding='utf-8').read().splitlines():
    if '\t' in l: j,s=l.split('\t'); N[j.encode('cp932')]=[e.enc(x) for x in s.split('|')]
ok=fail=0; falt={}
for m in list(e.PAT.finditer(bytes(b))):
    name,text=m.group(1),m.group(2)
    if name not in N: continue
    t=text.rstrip(b' '); slack=len(text)-len(t)
    new=next((x for x in N[name] if len(x)-len(name)<=slack),None)
    if new is None:
        fail+=1; falt[name.decode('cp932')]=falt.get(name.decode('cp932'),0)+1; continue
    d=len(new)-len(name); a=m.start(1)
    blk=new+b'\x1b\x00\x8b'+t+b' '*(slack-d)
    assert len(blk)==m.end(2)-a
    b[a:m.end(2)]=blk; ok+=1
open(sys.argv[2],'wb').write(b); print('nombres cambiados',ok,'sin sitio',fail,falt)
