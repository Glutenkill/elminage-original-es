import sys,numpy as np
sys.path.insert(0,'tools_elm/psp'); import gimraw_lib as g
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage
FR='/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'; FB='/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
def run(inf,outf,p,lines,region,redrows=None):
    b=bytearray(open(inf,'rb').read()); idx=g.read(b,p).copy(); pal=g.pal_before(b,p)[:,:3].astype(int)
    rgb=pal[idx]; mx=rgb.max(2); mn=rgb.min(2); lum=rgb.mean(2)
    white=(lum>185)&(mx-mn<60)
    red=(rgb[...,0]>190)&(rgb[...,1]<70)&(rgb[...,2]<70)
    m=np.zeros(idx.shape,bool)
    for (y0,y1,kind) in region:
        sel=white if kind=='w' else red
        m[y0:y1,:]|=sel[y0:y1,:]
    m=ndimage.binary_dilation(m,np.ones((3,3)),iterations=1)
    for (y0,y1,kind) in region: pass
    # solo en las bandas de texto
    band=np.zeros_like(m)
    for (y0,y1,kind) in region: band[y0:y1,:]=True
    m&=band
    d,(iy,ix)=ndimage.distance_transform_edt(m,return_indices=True)
    idx2=idx.copy(); idx2[m]=idx[iy[m],ix[m]]
    rgb2=pal[idx2].astype(float)
    for (txt,x,y,font,size,col,al) in lines:
        f=ImageFont.truetype(font,size)
        im=Image.new('L',(480,272),0); dr=ImageDraw.Draw(im)
        bb=f.getbbox(txt); w=bb[2]-bb[0]
        xx=x if al=='l' else (480-w)//2-bb[0]
        dr.text((xx,y),txt,font=f,fill=255)
        a=np.asarray(im)/255.0
        c=np.array(col,float)
        tgt=rgb2*(1-a[...,None])+c*a[...,None]
        yy,xs=np.nonzero(a>0.02)
        sel=np.zeros(a.shape,bool); sel[yy,xs]=True
        # cuantizar al color de paleta más cercano
        t=tgt[sel]
        dist=((t[:,None,:]-pal[None,:,:])**2).sum(2)
        idx2[sel]=dist.argmin(1)
        rgb2=pal[idx2].astype(float)
    g.write(b,p,idx2); open(outf,'wb').write(b)
