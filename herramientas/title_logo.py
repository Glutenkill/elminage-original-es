import sys,numpy as np; sys.path.insert(0,'tools_elm/psp'); import gimraw_lib as g
from PIL import Image,ImageDraw,ImageFont
src,out=sys.argv[1:3]
b=bytearray(open(src,'rb').read()); P=0x8ec480
idx=g.read(b,P); pal=g.pal_before(b,P).astype(float)
rgba=pal[idx]
new=np.zeros_like(rgba)
S=0.80; font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',11)
for i in range(6):
    y0=50*i; reg=Image.fromarray(rgba[y0:y0+50].astype(np.uint8),'RGBA')
    w,h=reg.size; nw,nh=int(w*S),int(h*S)
    # premultiplicado para no ensuciar bordes
    pm=np.array(reg).astype(float); pm[...,:3]*=pm[...,3:]/255
    rs=[Image.fromarray(pm[...,k].astype(np.uint8)).resize((nw,nh),Image.LANCZOS) for k in range(4)]
    a=np.stack([np.array(r).astype(float) for r in rs],-1)
    al=a[...,3:]; col=np.where(al>0,a[...,:3]/np.maximum(al,1)*255,0).clip(0,255)
    sm=np.concatenate([col,al],-1)
    ox=(w-nw)//2; oy=1
    new[y0+oy:y0+oy+nh,ox:ox+nw]=sm
    # texto
    tx="Traducción: Glutenkill"
    im=Image.new('L',(w,50),0); d=ImageDraw.Draw(im); bb=font.getbbox(tx); x=(w-(bb[2]-bb[0]))//2-bb[0]
    d.text((x,33),tx,font=font,fill=255)
    m=np.array(im)/255.0
    sh=np.zeros_like(m); sh[1:,1:]=m[:-1,:-1]
    L=new[y0:y0+50]
    cs=np.array([20,12,10.]); ct=np.array([236,228,210.])
    for mm,c in((sh,cs),(m,ct)):
        aa=mm[...,None]; L[...,:3]=L[...,:3]*(1-aa)+c*aa; L[...,3:]=np.maximum(L[...,3:],aa*255)
    new[y0:y0+50]=L
# cuantizar sólo las filas tocadas (0..299)
H=300; flat=new[:H].reshape(-1,4)
pc=pal.copy(); 
def q(p):
    d=((pc[:,:3]-p[:3])**2).sum(1)*(pc[:,3]/255.0*p[3]/255.0+0.02)+((pc[:,3]-p[3])**2)*3
    return d.argmin()
cache={}
res=np.empty(len(flat),dtype=idx.dtype)
for k,p in enumerate(flat):
    t=tuple(np.round(p/4).astype(int))
    if t not in cache: cache[t]=q(p)
    res[k]=cache[t]
idx[:H]=res.reshape(H,-1)
g.write(b,P,idx); open(out,'wb').write(b); print('ok')
