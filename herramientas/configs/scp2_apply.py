import pickle,re,sys
items=pickle.load(open('/tmp/items.pk','rb'))
T={}
for f in ('tr2a.txt','tr2b.txt','tr2c.txt','tr2d.txt'):
    for l in open(f,encoding='utf-8').read().split('\n'):
        if '|' in l:
            i,t=l.split('|',1); T[int(i)]=t
ACC='áéíóúñ¡¿ÁÉÍÓÚÑü'
FIX=str.maketrans({'“':'"','”':'"','’':"'",'…':'...','—':'-','–':'-'})
def box(m): return '*   '+m.group(1).ljust(38)+'*'
def enc(t):
    t=re.sub(r'\{B\|(.*?)\}',box,t).translate(FIX)
    t=''.join(chr(0xA6+ACC.index(c)) if c in ACC else c for c in t)
    return re.sub(r'\{1B([0-9A-F]{2})\}',lambda m:'\x1b'+chr(int(m.group(1),16)),t).encode('latin-1')
d=bytearray(open(sys.argv[1],'rb').read()); n=0
for i,(o,v) in enumerate(items):
    if i not in T: print('falta',i); continue
    t=enc(T[i]); tl=re.search(rb'(?:\x1b.)*$',t).group(); body=t[:len(t)-len(tl)]
    ol=re.search(rb'(?:\x1b.)*$',o).group()
    if len(t)>len(o):
        T2=T[i].replace('¡','').replace('¿','')
        t=enc(T2); tl=re.search(rb'(?:\x1b.)*$',t).group(); body=t[:len(t)-len(tl)]
    if len(t)>len(o):
        # intentar quitar ¡¿
        print('LARGO',i,len(t)-len(o),T[i][:50]); continue
    new=body+b' '*(len(o)-len(t))+tl
    p=0;c=0
    while True:
        p=d.find(o,p)
        if p<0: break
        d[p:p+len(o)]=new; p+=len(o); c+=1
    n+=c
open(sys.argv[2],'wb').write(d); print('aplicados',n)
