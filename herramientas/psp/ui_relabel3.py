#!/usr/bin/env python3
"""Reescribe etiquetas de botones en imágenes GIM de ANIME.BIN (Elminage Gothic PSP).
Config TSV (una línea por fila de botones):
  offset_hex  y_borde_inferior  columnas(0,1,2 o *)  texto  [alto=16] [margen_izq=11]
Para cada botón: borra el interior (color de fondo dominante de cada fila) y dibuja el texto
con antialias, usando sólo colores que ya hay en ese botón (así sirve para normal/activo/apagado).
Uso: ui_relabel.py ANIME_entrada.BIN config.tsv ANIME_salida.BIN [carpeta_previas]"""
import sys,os,numpy as np
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,__file__.rsplit('/',1)[0]); import gimraw_lib as g
MAXS=int(os.environ.get('MAXS',15))
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
b=bytearray(open(sys.argv[1],'rb').read())
cache={}
def get(p):
    if p not in cache: cache[p]=[g.read(b,p),g.pal_before(b,p)]
    return cache[p]
def runs(lum,y,T=40,minl=30):
    r=[];x=0;row=lum[y]>T;W=len(row)
    while x<W:
        if row[x]:
            x0=x
            while x<W and row[x]: x+=1
            if x-x0>=minl: r.append((x0,x-1))
        else: x+=1
    return r
def fit_font(text,w,h):
    for s in range(MAXS,6,-1):
        f=ImageFont.truetype(FONT,s); bb=f.getbbox(text); hb=f.getbbox('Hg')
        if bb[2]-bb[0]<=w and hb[3]-hb[1]<=h+1: return f
    return ImageFont.truetype(FONT,8)
TPL=[]
def tpl_for(p,xa,ya,xz,yz):
    for (pp,x0,x1,y0,pitch,n,h,T) in TPL:
        if pp==p and xa>=x0 and xz<=x1:
            k=round((ya-y0)/pitch)
            if 0<=k<n and abs(ya-(y0+k*pitch))<=3: return T[ya-(y0+k*pitch)+0:,xa-x0:xz-x0+1][:yz-ya+1] if False else T[:, xa-x0:xz-x0+1], y0+k*pitch
    return None
def draw_box(idx,rgb,lum,xa,ya,xz,yz,text,al='l',p=None,force=None,lerp=False):
    reg=idx[ya:yz+1,xa:xz+1]
    tp=tpl_for(p,xa,ya,xz,yz) if p is not None else None
    if os.environ.get('BGNPY') and (p==0x4a8480 or (p==0x365c80 and ya>=60) or p in (0x610c80,0x651480,0x3a6480,0x467c80) or (p==0x4e8c80 and 255<=ya<=380) or p==0x7d7480):
        nm={0x4a8480:'4a',0x365c80:'365'}.get(p,'%x'%p)
        tp=(np.load('/home/claude/work/clean%s.npy'%nm)[ya:yz+1,xa:xz+1],ya)
    vals,cnt=np.unique(reg,return_counts=True)
    # fondo por fila (respeta degradados): color más común de los bordes izq/der de cada fila
    rowbg=[]
    allv=reg.flatten(); dk=allv[lum[allv]<90]
    gmin=lum[np.unique(dk)].min() if len(dk) else 0
    for r in reg:
        d=r[lum[r]<max(45,gmin+30)]
        if len(d)==0: rowbg.append(rowbg[-1] if rowbg else r[0]); continue
        ev,ec=np.unique(d,return_counts=True); rowbg.append(ev[ec.argmax()])
    rowbg=np.array(rowbg)
    bset=set(rowbg.tolist())
    if tp is not None:
        T,ys=tp; bgimg=T[ya-ys:ya-ys+(yz-ya+1)]; bset=set(np.unique(bgimg).tolist())
    bright=[v for v,n in zip(vals,cnt) if n>=3 and v not in bset]
    grays=[v for v in bright if np.ptp(rgb[v])<40] or bright or [rowbg[0]]
    tx=max(grays,key=lambda v:lum[v])
    if force and tp is not None and lum[bgimg].mean()>172 and not os.environ.get('BGNPY'): force='18283a'
    if force:
        fc=np.array([int(force[i:i+2],16) for i in (0,2,4)]); tx=int(((rgb-fc)**2).sum(1).argmin())
    usable=np.array(sorted(set([v for v in vals if np.ptp(rgb[v])<40])|bset|{tx}))
    W,H=xz-xa+1,yz-ya+1
    if isinstance(lerp,str) and lerp.startswith('R:'):
        sx,sy=map(int,lerp[2:].split(','))
        col=idx[sy:sy+reg.shape[0],sx].copy(); bgimg=np.repeat(col[:,None],reg.shape[1],1); tp=(None,None); bset=set(np.unique(bgimg).tolist()); lerp=False
    if lerp and tp is None:
        Hh,Ww=reg.shape; l=rgb[idx[ya:yz+1,xa-1]].astype(float); r=rgb[idx[ya:yz+1,xz+1]].astype(float)
        t=np.linspace(0,1,Ww)[None,:,None]; tgt=l[:,None,:]*(1-t)+r[:,None,:]*t
        bgimg=((tgt[:,:,None,:]-rgb[None,None,:,:])**2).sum(3).argmin(2); tp=(None,None); bset=set(np.unique(bgimg).tolist())
    if tp is not None: reg[:]=bgimg
    else: reg[:]=rowbg[:,None]
    f=fit_font(text,W-2,H)
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); bb=f.getbbox(text); hb=f.getbbox('H')
    if al=='l': x=1-bb[0]
    elif al=='r': x=W-1-bb[2]
    else: x=(W-(bb[2]-bb[0]))//2-bb[0]
    d.text((x,(H-(hb[3]-hb[1]))//2-hb[1]),text,font=f,fill=255)
    a=np.asarray(im)/255.0
    bgc=rgb[bgimg] if tp is not None else rgb[rowbg][:,None,:]
    target=bgc*(1-a[...,None])+rgb[tx][None,None,:]*a[...,None]
    dist=((target[:,:,None,:]-rgb[usable][None,None,:,:])**2).sum(3)
    out=usable[dist.argmin(2)]
    m=a<0.15; out[m]=(bgimg if tp is not None else np.broadcast_to(rowbg[:,None],out.shape))[m]
    reg[:]=out
for line in open(sys.argv[2],encoding='utf-8'):
    if not line.strip() or line.startswith('#'): continue
    c=line.rstrip('\n').split('\t')
    if c[0]=='T':  # T off x0 x1 y0 pitch n h : plantilla de fondo (moda por píxel)
        p=int(c[1],16); x0,x1,y0,pitch,n,h=map(int,c[2:8]); idx,pal=get(p); lum=pal[:,:3].astype(int).mean(1)
        st=np.stack([idx[y0+k*pitch:y0+k*pitch+h,x0:x1+1] for k in range(n)]); T=np.zeros(st.shape[1:],int)
        for i in range(T.shape[0]):
            for j in range(T.shape[1]): v=st[:,i,j]; o=np.argsort(lum[v],kind='stable'); lo=v[o[:max(2,int(len(v)*0.6+0.5))]]; T[i,j]=np.bincount(lo).argmax()
        TPL.append((p,x0,x1,y0,pitch,n,h,T)); continue
    if c[0]=='B':  # B offset x0 y0 x1 y1 texto [c|l]  (interior exacto a borrar)
        p=int(c[1],16); xa,ya,xz,yz=map(int,c[2:6]); text=c[6]; al=c[7] if len(c)>7 else 'c'
        idx,pal=get(p); rgb=pal[:,:3].astype(int); lum=rgb.mean(1)
        draw_box(idx,rgb,lum,xa,ya,xz,yz,text,al,p,c[8] if len(c)>8 else None, (c[9] if len(c)>9 and c[9].startswith('R:') else len(c)>9)); continue
    p=int(c[0],16); yb=int(c[1]); cols=c[2]; text=c[3]
    hgt=int(c[4]) if len(c)>4 and c[4] else 16; ml=int(c[5]) if len(c)>5 and c[5] else 11
    idx,pal=get(p); rgb=pal[:,:3].astype(int); lum=rgb.mean(1)
    rr=runs(lum[idx],yb)
    sel=range(len(rr)) if cols=='*' else [int(k) for k in cols.split(',')]
    for k in sel:
        x0,x1=rr[k]; ya,yz=yb-hgt+2,yb-1; xa,xz=x0+ml,x1-2
        draw_box(idx,rgb,lum,xa,ya,xz,yz,text,'l')
        # limpiar restos del japonés en el hueco entre botones (filas yb+1..yb+4)
        for yy in range(yb+1,min(yb+5,idx.shape[0])):
            seg=idx[yy,x0:x1+1]; v,n=np.unique(seg,return_counts=True); m=v[n.argmax()]
            if lum[m]<60: seg[lum[seg]>lum[m]+30]=m
        # margen izquierdo: si no hay flecha (pocos píxeles claros), limpiarlo
        mg=idx[ya:yz+1,x0+2:xa]
        if mg.size and (lum[mg]>100).sum()<12:
            ev,ec=np.unique(idx[ya:yz+1,xa],return_counts=True); mg[:]=ev[ec.argmax()]
        # el marco superior (yb-hgt+1) tiene trozos de letras: copiar el inferior, que está limpio
        yt=yb-hgt+1
        idx[yt,x0+4:x1-3]=idx[yb,x0+4:x1-3]
for p,(idx,pal) in cache.items():
    g.write(b,p,idx)
    if len(sys.argv)>4:
        os.makedirs(sys.argv[4],exist_ok=True)
        Image.fromarray(pal[idx][:,:,:3].astype(np.uint8)).resize((idx.shape[1]*2,idx.shape[0]*2),Image.NEAREST).save('%s/%07x.png'%(sys.argv[4],p))
open(sys.argv[3],'wb').write(b); print('ok',len(cache),'imagenes')
