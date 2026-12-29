#!/usr/bin/env python3
"""Elminage Gothic: traduce la descripcion del evento 1 de ETC.BIN (campos con bytes corruptos que extract no ve).
Uso: etc_fix_evento1.py ETC.BIN"""
import sys; sys.path.insert(0, __file__.rsplit('/',1)[0]); import elminage_text as e
p=sys.argv[1]; d=bytearray(open(p,'rb').read())
k='国境の洞窟'.encode('cp932'); a=d.find(k)
if a<0: sys.exit('ya traducido')
b=d.find(k,a+1); c=d.find(k,b+1); end=d.find(b',1000,',c)
t='Corre el rumor de que en la cueva fronteriza hay monstruos, y dan recompensa a quien lo compruebe. Es la cueva de Tun Kuun. ¿Qué estará pasando allí?'
for s,f in [(a,b-1),(b,c-1),(c,end)]:
    x=e.enc(t); assert len(x)<=f-s; d[s:f]=x+b' '*(f-s-len(x))
open(p,'wb').write(d); print('evento 1 ok')
