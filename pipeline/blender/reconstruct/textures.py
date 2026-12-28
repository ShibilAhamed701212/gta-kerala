"""Original surface textures for the reconstructed buildings, drawn from scratch. python textures.py"""
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
O=Path(__file__).resolve().parents[3]/'assets/maps/towns/kasaragod/buildings/textures';O.mkdir(parents=True,exist_ok=True);r=np.random.default_rng(3);N=1024
def noise(*oct):
    a=np.zeros((N,N))
    for s,w in oct:
        q=np.array(Image.fromarray((r.random((s,s))*255).astype('u1')).resize((N,N),Image.BICUBIC))/255;a+=w*q
    return a
def save(k,c,h,ro,st=3.):
    gx=np.roll(h,-1,1)-np.roll(h,1,1);gy=np.roll(h,-1,0)-np.roll(h,1,0);n=np.dstack([-gx*st,gy*st,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2)[...,None]
    Image.fromarray((np.clip(c,0,1)*255).astype('u1')).save(O/f'{k}_color.jpg',quality=88);Image.fromarray(((n*.5+.5)*255).astype('u1')).save(O/f'{k}_normal.jpg',quality=88);Image.fromarray((np.clip(ro,0,1)*255).astype('u1')).save(O/f'{k}_rough.jpg',quality=85)
# Dark split-face stone in upright strips, laid in courses (Malabar ground floor). One repeat is 1.6 m.
c=np.zeros((N,N,3));h=np.zeros((N,N));ro=np.full((N,N),.8);g=noise((16,.4),(64,.35),(256,.25));Y=np.linspace(0,N,6).astype(int)
for a,b in zip(Y,Y[1:]):
    x=0
    while x<N:
        w=min(int(r.uniform(28,72)),N-x);t=r.uniform(.24,.42);k=np.array([t,t*1.0,t*.97]);c[a:b,x:x+w]=k;h[a:b,x:x+w]=r.uniform(.3,1)*6;c[a:b,x:x+2]*=.45;h[a:b,x:x+3]=0;x+=w
    c[a:a+5]*=.4;h[a:a+5]=0
streak=noise((8,.5),(128,.5));c*=(.62+.75*g)[...,None]*(.85+.3*streak)[...,None];save('stone_strip',c,h+g*4,ro,.35)
# Large vitrified wall tile, beige (Qatar). One repeat is 2.4 m wide by 1.2 m, joints supplied by geometry.
g=noise((6,.5),(24,.3),(200,.2));c=np.ones((N,N,3))*np.array([.70,.62,.50]);c*=(.93+.14*g)[...,None];save('beige_tile',c,g*.6,np.full((N,N),.42)+.1*g,.5)
# Weathered painted concrete: monsoon streaks and algae under ledges
g=noise((5,.4),(20,.3),(120,.3));s=np.array(Image.fromarray((r.random((4,170))*255).astype('u1')).resize((N,N),Image.BICUBIC))/255;d=np.clip((s-.52)*2.4,0,1)*np.linspace(1,.15,N)[:,None];s2=np.array(Image.fromarray((r.random((7,26))*255).astype('u1')).resize((N,N),Image.BICUBIC))/255;d=np.clip(noise((9,.6),(34,.4))-.5,0,1)*2.2*s2+d*.12;c=np.ones((N,N,3))*np.array([.90,.90,.87]);c=c*(.93+.1*g)[...,None]*(1-.2*d[...,None]*np.array([1,.97,.9]));save('white_plaster',c,g*2,np.full((N,N),.85),.8)
c=np.ones((N,N,3))*np.array([.74,.62,.57]);c=c*(.88+.2*g)[...,None]*(1-.38*d[...,None]*np.array([.9,.95,1]));save('pink_plaster',c,g*2,np.full((N,N),.9),.8)
# Wood-look cladding
v=np.array(Image.fromarray((r.random((6,400))*255).astype('u1')).resize((N,N),Image.BICUBIC))/255;c=np.ones((N,N,3))*np.array([.46,.30,.19]);c*=(.7+.6*v)[...,None];B=np.linspace(0,N,9).astype(int)
for a in B[:-1]:c[:,a:a+3]*=.45
save('wood_clad',c,v*2,np.full((N,N),.55),.6)
# Brick-pattern forecourt pavers with a darker band grid
c=np.zeros((N,N,3));h=np.zeros((N,N))
for j in range(16):
    for i in range(9):
        x=int((i-(j%2)*.5)*N/8);y=j*N//16;t=r.uniform(.8,1.1);k=np.array([.44,.38,.34])*t;xa,xb=max(0,x+2),min(N,x+N//8-2)
        if xb>xa:c[y+2:y+N//16-2,xa:xb]=k;h[y+2:y+N//16-2,xa:xb]=5
c[c.sum(2)==0]=[.2,.18,.16];c*=(.8+.35*noise((10,.5),(150,.5)))[...,None];save('forecourt',c,h,np.full((N,N),.88),.4)
# Cream painted plaster after many monsoons: grey-green runs below ledges, faint blotches (SBI). One repeat is 4 m.
g=noise((4,.45),(18,.35),(110,.2));k=np.array(Image.fromarray((r.random((3,38))*255).astype('u1')).resize((N,N),Image.BICUBIC))/255;d=np.clip((k-.6)*2.2,0,1)*np.linspace(1,.1,N)[:,None]
c=np.ones((N,N,3))*np.array([.78,.775,.685]);c=c*(.86+.24*g)[...,None]*(1-.2*d[...,None]*np.array([1,.96,.9]));save('cream_weathered',c,g*2,np.full((N,N),.88),.7)
# Bare concrete after decades of monsoon: dark upright runs, pale lime, black algae along the top (Juice Mahal). One repeat is 4 m.
g=noise((5,.4),(26,.35),(140,.25));k=np.array(Image.fromarray((r.random((3,34))*255).astype('u1')).resize((N,N),Image.BICUBIC))/255;d=np.clip((k-.45)*1.6,0,1);e=np.array(Image.fromarray((r.random((3,160))*255).astype('u1')).resize((N,N),Image.BICUBIC))/255
c=np.ones((N,N,3))*np.array([.60,.61,.58]);c=c*(.6+.72*g)[...,None]*(1-.26*d)[...,None]*(1-.1*np.clip((e-.55)*2,0,1))[...,None];save('monsoon_concrete',c,g*4,np.full((N,N),.93),.9)
# Rough red brick facing with wide pale joints (cycle shop terrace). One repeat is 1.6 m.
c=np.ones((N,N,3))*np.array([.55,.47,.43]);h=np.zeros((N,N));g=noise((30,.5),(160,.5))
for j in range(12):
    x=-int(r.uniform(0,160));y=j*N//12
    while x<N:
        w=int(r.uniform(150,260));t=r.uniform(.75,1.15);a_,b_=max(0,x+5),min(N,x+w-5)
        if b_>a_:c[y+6:y+N//12-6,a_:b_]=np.array([.50,.24,.23])*t;h[y+6:y+N//12-6,a_:b_]=r.uniform(4,9)
        x+=w
c*=(.7+.6*g)[...,None];save('red_brickface',c,h+g*4,np.full((N,N),.9),.5)
print(sorted(p.name for p in O.iterdir()))
