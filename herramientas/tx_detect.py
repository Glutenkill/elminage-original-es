import sys; sys.path.insert(0,'tools_elm/psp'); import gimraw_lib as g, numpy as np
from scipy import ndimage
b=open(sys.argv[1],'rb').read(); p=int(sys.argv[2],16); y0,y1=int(sys.argv[3]),int(sys.argv[4])
idx=g.read(b,p); pal=g.pal_before(b,p)
m=pal[idx][:,:,3]>0; m[:y0]=0; m[y1:]=0
d=ndimage.binary_dilation(m,np.ones((3,6)))
lab,n=ndimage.label(d)
for i,s in enumerate(ndimage.find_objects(lab)):
    ys,xs=s; sub=m[s]&(lab[s]==i+1)
    if sub.sum()<6: continue
    yy,xx=np.nonzero(sub); ya,yb,xa,xb=ys.start+yy.min(),ys.start+yy.max()+1,xs.start+xx.min(),xs.start+xx.max()+1
    c=pal[idx[s][sub]][:,:3]; col=np.median(c,0).astype(int)
    print(i,xa,ya,xb,yb,'%02x%02x%02x'%tuple(col))
