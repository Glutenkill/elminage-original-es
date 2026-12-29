import sys,subprocess; sys.path.insert(0,'tools_elm/psp'); import gimraw_lib as g, numpy as np
from scipy import ndimage
from PIL import Image
b=open(sys.argv[1],'rb').read(); p=int(sys.argv[2],16); y0,y1=int(sys.argv[3]),int(sys.argv[4])
idx=g.read(b,p); pal=g.pal_before(b,p); m=pal[idx][:,:,3]>0; m[:y0]=0; m[y1:]=0
d=ndimage.binary_dilation(m,np.ones((1,7))); lab,n=ndimage.label(d)
rows=[]
for i,s in enumerate(ndimage.find_objects(lab)):
    sub=m[s]&(lab[s]==i+1)
    if sub.sum()<8: continue
    yy,xx=np.nonzero(sub); ya,yb,xa,xb=s[0].start+yy.min(),s[0].start+yy.max()+1,s[1].start+xx.min(),s[1].start+xx.max()+1
    if yb-ya>12 or xb-xa<8 or xb-xa>200: continue
    rgb=pal[idx[ya-1:yb+1,xa-1:xb+1]]; im=Image.fromarray(np.where(rgb[:,:,3:]>0,255-rgb[:,:,:3]//1*0-rgb[:,:,:3]*0,255).astype('uint8')[:,:,0]) if 0 else None
    a=(rgb[:,:,3]>0); img=Image.fromarray(np.where(a,0,255).astype('uint8')).resize(((xb-xa+2)*5,(yb-ya+2)*5),Image.LANCZOS)
    img.save('/tmp/o.png'); 
    t=subprocess.run(['tesseract','/tmp/o.png','-','--psm','7'],capture_output=True,text=True).stdout.strip()
    print(xa,ya,xb,yb,t)
