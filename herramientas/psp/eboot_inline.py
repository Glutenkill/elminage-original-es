#!/usr/bin/env python3
"""Textos 'escondidos' en el código MIPS del EBOOT: cadenas copiadas a memoria con instrucciones
(lui/ori/addiu + sw/sh/sb), con los bytes del texto metidos en los inmediatos.
extract EBOOT.ELF inline.tsv
insert  EBOOT.ELF inline.tsv EBOOT_out tr.tsv   (misma longitud; relleno con ceros)
inline.tsv: id  dir  longitud  texto  piezas(json)"""
import sys,struct,re,json
sys.path.insert(0,__file__.rsplit('/',1)[0]); import elminage_text as e
BASE=0xC0; CODE_END=0x14c974
def s16(x): return x-0x10000 if x&0x8000 else x
def branch_luis(b):
    # destino de salto -> (reg, dir_lui) cuando el hueco de retardo del salto es un 'lui'
    m={}
    for off in range(BASE, CODE_END, 4):
        w=struct.unpack_from('<I',b,off)[0]; op=w>>26
        if op in (4,5,6,7,20,21,22,23) or (op==1):
            tgt=off+4+(s16(w&0xffff)<<2)
            d=struct.unpack_from('<I',b,off+4)[0]
            if d>>26==15: m.setdefault(tgt,[]).append(((d>>16)&31,off+4,d&0xffff))
    return m
def scan(b):
    BL=branch_luis(b)
    val={}   # reg -> dict(v=valor, src=[(dir_instr, tipo)])  tipos: 'lui','lo_or','lo_add','imm_or','imm_add'
    stores=[]
    for off in range(BASE, CODE_END, 4):
        w=struct.unpack_from('<I',b,off)[0]; op=w>>26
        rs=(w>>21)&31; rt=(w>>16)&31; imm=w&0xffff
        if op==15:   # lui
            val[rt]={'v':imm<<16,'src':[(off,'lui')]}; continue
        if op in (9,13):  # addiu/ori
            if rs==0: val[rt]={'v':(s16(imm) if op==9 else imm)&0xffffffff,'src':[(off,'imm_add' if op==9 else 'imm_or')]}; continue
            if rs==rt and off in BL:
                c=[x for x in BL[off] if x[0]==rt]
                if len(c)==1: val[rt]={'v':c[0][2]<<16,'src':[(c[0][1],'lui')]}
            if rs==rt and rt in val and len(val[rt]['src'])==1 and val[rt]['src'][0][1]=='lui':
                v=val[rt]['v']; v=(v+s16(imm))&0xffffffff if op==9 else v|imm
                val[rt]={'v':v,'src':val[rt]['src']+[(off,'lo_add' if op==9 else 'lo_or')]}; continue
            val.pop(rt,None); continue
        if op in (43,41,40) and rt in val:   # sw sh sb
            size={43:4,41:2,40:1}[op]; v=val[rt]['v']
            stores.append(dict(at=off,base=rs,o=s16(imm),size=size,bytes=struct.pack('<I',v)[:size],src=val[rt]['src'],reg=rt)); continue
        if op in (8,10,11,12,14,32,33,34,35,36,37,38,39): val.pop(rt,None)
        if op==0: val.pop((w>>11)&31,None)
        if op==3 or (op==0 and (w&0x3f)==9): 
            for r in (2,3,4,5,6,7,8,9,10,11,12,13,14,15,24,25,31): val.pop(r,None)
    return stores
def groups(st):
    out=[];cur=[]
    for s in st:
        if cur:
            p=cur[-1]
            if s['base']!=p['base'] or s['o']!=p['o']+p['size'] or s['at']-p['at']>48:
                out.append(cur); cur=[]
        cur.append(s)
    if cur: out.append(cur)
    return out
JP=re.compile(rb'[\x81-\x9f\xe0-\xef][\x40-\xfc]')
def extract(src,dst):
    b=open(src,'rb').read(); rows=[]
    for g in groups(scan(b)):
        data=b''.join(s['bytes'] for s in g)
        t0=data.split(b'\x00')[0]
        if len(JP.findall(t0))<2: continue
        try: t=t0.decode('cp932')
        except: continue
        if not re.search(r'[\u3040-\u30ff\u4e00-\u9fff]',t): continue
        pieces=[[s['size'],[[a-BASE,k] for a,k in s['src']]] for s in g]
        rows.append((g[0]['at']-BASE,len(data),t.replace('\n','{N}'),json.dumps(pieces)))
    with open(dst,'w',encoding='utf-8') as f:
        for i,r in enumerate(rows): f.write('%d\t%x\t%d\t%s\t%s\n'%(i,*r))
    print('cadenas',len(rows))
def put(b,a,imm):
    w=struct.unpack_from('<I',b,a)[0]; struct.pack_into('<I',b,a,(w&0xffff0000)|(imm&0xffff))
def insert(src,uni,dst,trf):
    b=bytearray(open(src,'rb').read()); tr={}
    for l in open(trf,encoding='utf-8').read().splitlines():
        if '\t' in l: i,t=l.split('\t',1); tr[i]=t
    n=0
    for l in open(uni,encoding='utf-8').read().splitlines():
        i,addr,L,t,pj=l.split('\t'); L=int(L)
        if i not in tr: continue
        nb=b'\n'.join(e.enc(x) for x in tr[i].split('{N}'))
        orig_len=len(t.replace('{N}','\n').encode('cp932'))
        if len(nb)>orig_len: print('NO CABE',i,len(nb),orig_len,tr[i]); continue
        data=bytearray(nb+b'\x00'*(L-len(nb))); pos=0; ok=True; plan=[]
        for size,src in json.loads(pj):
            chunk=bytes(data[pos:pos+size])+b'\x00'*(4-size); v=struct.unpack('<I',chunk)[0]
            kinds=[k for _,k in src]
            if kinds==['lui']:
                if v&0xffff: ok=False; break
                plan.append((src[0][0],v>>16))
            elif kinds[0]=='lui':
                lo=v&0xffff
                if kinds[1]=='lo_or': hi=v>>16
                else: hi=((v-s16(lo))>>16)&0xffff
                plan+= [(src[0][0],hi),(src[1][0],lo)]
            elif kinds==['imm_or']:
                if v>>16: ok=False; break
                plan.append((src[0][0],v))
            elif kinds==['imm_add']:
                if size==4 and not (v<0x8000 or v>=0xffff8000): ok=False; break
                plan.append((src[0][0],v&0xffff))
            pos+=size
        if not ok: print('NO CODIFICABLE',i,tr[i]); continue
        # ojo: un mismo registro/instrucción puede servir a varias piezas -> comprobar conflictos
        seen={}
        for a,imm in plan:
            if a in seen and seen[a]!=imm: ok=False
            seen[a]=imm
        if not ok: print('CONFLICTO',i,tr[i]); continue
        for a,imm in plan: put(b,a+BASE,imm)
        n+=1
    open(dst,'wb').write(b); print('cadenas reescritas',n)
if __name__=='__main__':
    if sys.argv[1]=='extract': extract(sys.argv[2],sys.argv[3])
    else: insert(sys.argv[2],sys.argv[3],sys.argv[4],sys.argv[5])
