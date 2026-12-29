#!/usr/bin/env python3
"""Elminage Gothic PSP: dibuja tildes en la fuente ASCII de ANIME.BIN.
Fuente 4bpp swizzled 256x128, celdas 10x16, 25 por fila, desde el código 0x20.
Los glifos 0xA6.. (katakana medio ancho) pasan a ser: á é í ó ú ñ ¡ ¿ Á É Í Ó Ú Ñ ü
Uso: font_accents.py ANIME.BIN salida.BIN [png_previa]"""
import sys
OFF=0x401910; P=128; H=128
src,dst=sys.argv[1],sys.argv[2]
b=bytearray(open(src,'rb').read())
d=b[OFF:OFF+P*H]
def unsw(d):
    out=bytearray(len(d));i=0
    for by in range(H//8):
        for bx in range(P//16):
            for r in range(8):
                o=(by*8+r)*P+bx*16;out[o:o+16]=d[i:i+16];i+=16
    return out
def sw(u):
    out=bytearray(len(u));i=0
    for by in range(H//8):
        for bx in range(P//16):
            for r in range(8):
                o=(by*8+r)*P+bx*16;out[i:i+16]=u[o:o+16];i+=16
    return out
u=unsw(d)
px=[[(u[y*P+x//2]>>(4*(x&1)))&15 for x in range(256)] for y in range(H)]
def cell(c): i=c-0x20; return (i%25)*10,(i//25)*16
def get(ch):
    x0,y0=cell(ord(ch)); return [row[x0:x0+10] for row in px[y0:y0+16]]
def put(code,g):
    x0,y0=cell(code)
    for y in range(16): px[y0+y][x0:x0+10]=g[y]
AG=['....##....'.replace('#','F'),'...#......'] # placeholder
def mark(g,kind,top):
    g=[r[:] for r in g]
    pats={'agudo':['.....#','....#.'],'dier':['.#..#.','......'],'tilde':['.##.#.','#..##.']}
    pat=pats[kind]
    for dy,line in enumerate(pat):
        for dx,c in enumerate(line):
            if c=='#': g[top+dy][2+dx]=15
    return g
def down(g,n): return [[0]*10]*n+[r[:] for r in g[:16-n]]
out=[]
def sin_punto(g): return [[0]*10]*5+[r[:] for r in g[5:]]
for ch in 'aeiou': out.append(mark(sin_punto(get(ch)) if ch=='i' else get(ch),'agudo',2))
out.append(mark(get('n'),'tilde',2))
ex=get('!'); out.append([[0]*10]+[r[:] for r in ex[1:14][::-1]]+[[0]*10]*2)
q=get('?'); out.append([[0]*10]+[r[::-1] for r in q[1:14][::-1]]+[[0]*10]*2)
for ch in 'AEIOU': out.append(mark(down(get(ch),2),'agudo',0))
out.append(mark(down(get('N'),2),'tilde',0))
out.append(mark(get('u'),'dier',3))
for i,g in enumerate(out): put(0xA6+i,g)
u2=bytearray(P*H)
for y in range(H):
    for x in range(0,256,2): u2[y*P+x//2]=px[y][x]|(px[y][x+1]<<4)
b[OFF:OFF+P*H]=sw(u2)
open(dst,'wb').write(b)
if len(sys.argv)>3:
    from PIL import Image
    im=Image.new('L',(256,H)); im.putdata([v*17 for r in px for v in r]); im.resize((1024,512),Image.NEAREST).save(sys.argv[3])
print('ok')
