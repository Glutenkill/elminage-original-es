import sys; sys.path.insert(0,'tools_elm/psp'); import gimraw_lib as g, numpy as np
from PIL import Image,ImageDraw,ImageFont
inp,sheet,cfg,out=sys.argv[1:5]; p=int(sheet,16)
b=bytearray(open(inp,'rb').read()); idx=g.read(b,p).copy(); pal=g.pal_before(b,p)
import os
FONT=os.environ.get('FONTFILE') or '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed%s.ttf'%os.environ.get('FW','-Bold')
tr=np.nonzero(pal[:,3]==0)[0]; T=int(os.environ['BG']) if 'BG' in os.environ else int(np.bincount(idx[np.isin(idx,tr)]).argmax())
op=np.nonzero(pal[:,3]>=int(os.environ.get('ALPHAMIN',1)))[0]
def near(c): return int(op[np.argmin(((pal[op,:3].astype(int)-c)**2).sum(1))])
for ln in open(cfg):
    ln=ln.rstrip('\n')
    if not ln or ln[0]=='#': continue
    q=ln.split('\t'); x0,y0,x1,y1=map(int,q[:4]); text=q[4]; al=q[5] if len(q)>5 and q[5] in ('l','c','r','v') else 'c'
    sub=idx[y0:y1,x0:x1]; m=pal[sub][:,:,3]>0
    if len(q)>6: col=bytes.fromhex(q[6])
    elif m.any():
        cc=pal[sub[m]][:,:3]; lu=cc.astype(int).sum(1); cc=cc[lu>=np.percentile(lu,60)]; col=bytes(np.median(cc,0).astype(np.uint8))
    else: col=bytes.fromhex('dfedc6')
    col=bytes.fromhex('fff69a' if text.upper()==text and len(q)<=6 else 'dfedc6') if len(q)<=6 else col
    ci=near(np.frombuffer(col,np.uint8).astype(int))
    W,H=x1-x0,y1-y0
    VERT=(al=='v')
    if VERT: W,H=H,W; al='l'
    hmax=min(H-1,int(os.environ.get('HMAX',10))) if H<14 else min(H-2,12)
    for sz in range(max(7,hmax),6,-1):
        f=ImageFont.truetype(FONT,sz); bb=f.getbbox(text)
        if bb[2]-bb[0]<=W*1.15: break
    hb=f.getbbox('Hg')
    tw=bb[2]-bb[0]
    big=Image.new('L',(tw+2,H),0); ImageDraw.Draw(big).text((1-bb[0],(H-(hb[3]-hb[1]))//2-hb[1]),text,font=f,fill=255)
    if tw>W: big=big.resize((W,H),Image.LANCZOS); tw=W
    im=Image.new('L',(W,H),0)
    ox={'l':0,'c':(W-tw)//2,'r':W-tw}[al]; im.paste(big.crop((0,0,min(big.width,W-ox if ox>0 else big.width),H)),(max(ox,0),0))
    if VERT: im=im.rotate(-90,expand=True); W,H=H,W
    if 'NOCLEAR' not in os.environ: sub[:]=T
    if len(sys.argv)>5:
        gi=[i for i in op if pal[i,0]==pal[i,1]==pal[i,2] and pal[i,3]==255]; gl=np.array([pal[i,0] for i in gi]).astype(int)
        am=np.array(im).astype(int); sh=np.zeros_like(am); sh[1:,1:]=am[:-1,:-1]
        for yy in range(H):
            for xx in range(W):
                if sh[yy,xx]>=80: sub[yy,xx]=1
                v=am[yy,xx]
                if v>=24: sub[yy,xx]=gi[int(np.argmin(abs(gl-min(255,int(v*1.3)))))]
        idx[y0:y1,x0:x1]=sub; continue
    cc=np.frombuffer(col,np.uint8).astype(int); fam=[i for i in op if ((pal[i,:3].astype(int)-cc)**2).sum()<40]
    if not fam: fam=[ci]
    fa=np.array([pal[i,3] for i in fam]); am=np.array(im)
    if os.environ.get('THRESH'): am=((am>=int(os.environ['THRESH']))*255).astype(am.dtype)
    for yy in range(H):
        for xx in range(W):
            v=am[yy,xx]
            if v>=24: sub[yy,xx]=fam[int(np.argmin(abs(fa.astype(int)-min(255,int(v*1.25)))))]
    idx[y0:y1,x0:x1]=sub
g.write(b,p,idx); open(out,'wb').write(b)
