import sys,numpy as np; sys.path.insert(0,'tools_elm/psp'); import gimraw_lib as g
from PIL import Image
b=open(sys.argv[1],'rb').read(); p=int(sys.argv[2],16); idx=g.read(b,p); pal=g.pal_before(b,p)
im=Image.fromarray(pal[idx].astype(np.uint8),'RGBA'); bg=Image.new('RGBA',im.size,(60,0,60,255)); bg.alpha_composite(im)
x0,y0,x1,y1=map(int,sys.argv[3:7]); s=float(sys.argv[7]) if len(sys.argv)>7 else 2
c=bg.convert('RGB').crop((x0,y0,x1,y1)); c.resize((int(c.width*s),int(c.height*s)),Image.NEAREST).save(sys.argv[8] if len(sys.argv)>8 else '/tmp/pa.png')
