"""Surface pictures for the landmarks, made from CC0 scans and drawn by hand. uv run --no-project --with pillow --with numpy --with scipy python tex.py"""
import sys,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.ndimage import gaussian_filter as gf,zoom
H=Path(__file__).resolve().parent;G=H.parents[2];O=H/'tex';S=G/'assets/maps/towns/kasaragod/buildings/textures'
rng=np.random.default_rng(7)
def noise(w,h,s,seed=0):
    r=np.random.default_rng(seed);a=gf(r.standard_normal((h,w)),s,mode='wrap');return (a-a.mean())/a.std()
def scan(n,w,h,rx=1,ry=1):
    a=np.asarray(Image.open(S/n).convert('RGB').resize((w//rx,h//ry),3),float)/255;a=np.concatenate([a,a[:,::-1]],1);a=np.concatenate([a,a[::-1]],0);return np.tile(a,(ry,rx,1))[:h,:w]
def save(a,n,q=90):Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).save(O/n,quality=q)
def paint(name,col,seed,W=1024,Hh=1536,dirt=.5,topdark=.3,grain=1.1):
    """one painted stripe, 3.4 m wide and 5.5 m high: plaster grain, blotches, rain streaks"""
    g=scan('white_plaster_color.jpg',W,Hh,2,3).mean(2);g=g/gf(g,60,mode='wrap')
    r=np.random.default_rng(seed);blot=noise(W,Hh,38,seed)*.5+noise(W,Hh,9,seed+1)*.35+noise(W,Hh,2.2,seed+2)*.45
    col=np.array(col,float);a=np.ones((Hh,W,3))*col*(1+.041*grain*noise(W,Hh,70,seed+3))[...,None]
    a*=(1+(g-1)*grain)[...,None]
    st=gf(r.standard_normal((Hh,W)),(130,3.2),mode='wrap');st/=st.std();st2=gf(r.standard_normal((Hh,W)),(300,7),mode='wrap');st2/=st2.std()
    d=np.clip(blot-.35,0,2)*.55+np.clip(st-1.1,0,2)*.3*np.clip(blot+.9,0,1.5)+np.clip(st2-.7,0,2)*.3
    y=np.linspace(0,1,Hh)[:,None];x=np.linspace(0,1,W)[None];d=d*(.55+topdark*np.exp(-y*5)*2)+np.exp(-np.minimum(x,1-x)*28)*.18*(1+blot*.4)
    d=np.clip(d*dirt,0,.8)[...,None];a=a*(1-d)+np.array([.21,.21,.2])*(.55+.45*col.max())*d
    save(a,name)
paint('white1.jpg',(.9,.9,.92),1,dirt=.17,grain=.6);paint('white2.jpg',(.9,.9,.92),2,dirt=.14,grain=.6)
paint('red1.jpg',(.74,.085,.115),3,dirt=.13);paint('red2.jpg',(.72,.08,.11),4,dirt=.15)
paint('lilac.jpg',(.84,.83,.9),5,dirt=.02,topdark=.1,grain=.25)
for n in('white1','white2','red1','red2'):i=Image.open(O/(n+'.jpg')).resize((512,768),3);save(np.asarray(i,float)/255*(.88 if n[0]=='w' else .85),n+'s.jpg')
if len(sys.argv)>1 and sys.argv[1]=='paint':sys.exit()      # just the wall paint
# weathered white slab edge: black algae running from the top
W,Hh=2048,256;b=noise(W,Hh,14,9)*.5+noise(W,Hh,4,10)*.5+noise(W,Hh,60,11)*.8;y=np.linspace(0,1,Hh)[:,None]
d=np.clip(b*.34+.22-y*.25,0,.7)[...,None];a=np.array([.83,.82,.78])*(1-d)+np.array([.2,.2,.17])*d;m=np.clip(noise(W,Hh,30,12)-1,0,1)[...,None]*.6;save(a*(1-m)+np.array([.42,.42,.2])*m,'algae.jpg')
d=np.clip(b*.22+.1-y*.3,0,.5)[...,None];save(np.array([.6,.1,.11])*(1-d)+np.array([.2,.12,.1])*d,'redfascia.jpg')
# marble
W=1024;v=np.zeros((W,W))
for s,k in((60,1),(25,.6),(10,.35)):v+=noise(W,W,s,20+s)*k
vein=np.exp(-np.abs(v)*16)*np.clip(noise(W,W,50,5)*.5+.5,0,1);a=np.array([.88,.88,.87])*(1+.02*noise(W,W,30,6))[...,None];save(a*(1-.55*vein[...,None])+np.array([.42,.43,.45])*.55*vein[...,None],'marble.jpg')
# cast-iron scroll panel, 1.2 m x .75 m
n=4;im=Image.new('L',(1024*n//2,640*n//2),0);D=ImageDraw.Draw(im);k=n/2;c=lambda x,y,r,w:D.ellipse([(x-r)*k,(y-r)*k,(x+r)*k,(y+r)*k],outline=255,width=int(w*k*1.5));l=lambda P,w:D.line([(x*k,y*k) for x,y in P],fill=255,width=int(w*k*1.5),joint='curve')
sp=lambda cx,cy,r0,r1,a0,a1:[(cx+(r0+(r1-r0)*t/40)*np.cos(a0+(a1-a0)*t/40),cy+(r0+(r1-r0)*t/40)*np.sin(a0+(a1-a0)*t/40)) for t in range(41)]
for y in(14,96,560,626):l([(0,y),(1024,y)],15)
for i in range(4):
    x=i*256;l([(x,0),(x,640)],16);l([(x+256,0),(x+256,640)],16);m=x+128
    for s in(1,-1):
        for q in(1,-1):
            l([(m+s*(px-m) if s>0 else 2*m-px,328+q*(py-328)) for px,py in sp(m+56,328-150,12,58,0,np.pi*2.6)],13);l([(m+s*4,328-q*20),(m+s*50,328-q*70),(m+s*104,328-q*92)],13)
    c(m,328,30,13);l([(m,100),(m,300)],11);l([(m,356),(m,556)],11)
    for j in range(3):c(x+43+j*85,55,30,11);c(x+43+j*85,593,24,11)
im=im.resize((1024,640),3);a=np.zeros((640,1024,4),'uint8');a[...,:3]=(26,27,30);a[...,3]=np.asarray(im);Image.fromarray(a).save(O/'iron.png')
# square wire mesh on the gallery rail, .5 m x .5 m
a=np.zeros((256,256,4),'uint8');a[...,:3]=(28,60,58)
for i in range(0,256,32):a[:,i:i+4,3]=255;a[i:i+4,:,3]=255
Image.fromarray(a).save(O/'mesh.png')
