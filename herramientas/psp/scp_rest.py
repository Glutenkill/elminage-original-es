#!/usr/bin/env python3
"""Busca en SCP.BIN (ya traducido) los textos japoneses que quedan: tramos de Shift-JIS (con códigos 1Bxx)
que empiezan tras un byte 00 y terminan en 1B00. Uso: scp_rest.py SCP.BIN salida.tsv
Salida: offset longitud texto (mismo formato que elminage_text, se inserta con su 'insert')."""
import re,sys; sys.path.insert(0,__file__.rsplit('/',1)[0]); import elminage_text as e
SJ=rb'(?:[\x81-\x9f\xe0-\xef][\x40-\xfc]|[\x20-\x7e\xa1-\xdf])'
PAT=re.compile(rb'(?<=\x00)((?:'+SJ+rb'|\x1b[\x01-\x0a\x0c-\xff])+?)(?=\x1b\x00)')
JP=re.compile(rb'[\x81-\x9f\xe0-\xef][\x40-\xfc]')
b=open(sys.argv[1],'rb').read(); out=[]
for m in PAT.finditer(b):
    st=m.start(1); s=m.group(1)
    # realinear: el primer byte puede ser un código (8A, 96...). Se elige el corte con menos
    # caracteres raros (medio ancho / ASCII sueltos) en los primeros caracteres.
    def bad(x):
        try: t=x.decode('cp932',errors='replace')[:4]
        except Exception: return 9
        return sum(1 for ch in t if ('\uff61'<=ch<='\uff9f') or (ch.isascii() and ch not in ' {}') or ch=='\ufffd')
    if len(s)>3 and 0x81<=s[1]<=0xef and bad(s[1:])<bad(s): st+=1; s=s[1:]
    if len(JP.findall(s))<2: continue
    t=e.dec(s)
    if not re.search(r'[\u3040-\u30ff\u4e00-\u9fff]',t): continue
    out.append('%x\t%d\t%s'%(st,len(s),t))
open(sys.argv[2],'w',encoding='utf-8').write('offset\tlongitud\toriginal\ttraduccion\n'+'\n'.join(o+'\t' for o in out)+'\n')
u={}
for o in out: u.setdefault(o.split('\t')[2],0); u[o.split('\t')[2]]+=1
print(len(out),'apariciones,',len(u),'únicos')
