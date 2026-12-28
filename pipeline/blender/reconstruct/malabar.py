"""Malabar Gold & Diamonds, MG Road. Reference: malabar-1 (Mapillary, smitha, 1 June 2022).
z = 0 is the underside of the silver cladding. The left wall stands at 117 degrees to the front, as in OSM way 1065910626."""
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).parent))
from arch import *
b=Building('malabar','Malabar Gold & Diamonds','malabar');G=-3.55
b.mat('silver',0xa9a9ac,.38,.55);b.mat('joint',0x3c3d40,.8);b.mat('frame',0x2a2d31,.45,.6);b.mat('glass',0x55646c,.05,.1,alpha=.62);b.mat('shopglass',0x1d2224,.05,.1,alpha=.28)
b.mat('screenback',0x565a5d,.5,.45);b.mat('relief',0x74797a,.45,.5);b.mat('pink',0x78123e,.2,.05);b.mat('pinkrelief',0x8c3560,.3,.1);b.mat('bronze',0x6a5f4c,.45,.5)
b.mat('white',0xf1f0ee,.4);b.mat('stone',0x55565a,scan='stone_strip',uv=1.6,rough=.8);b.mat('grey',0x8d8f93,.8);b.mat('greydark',0x5b5d61,.8);b.mat('dark',0x101113,.8);b.mat('interior',0x7d6f5f,.8);b.mat('warm',0x8a5733,.6,emit=.12);b.mat('light',0xfff0d0,.5,emit=2.5)
b.mat('stepgrey',0x55575b,.6);b.mat('stepred',0x5f1520,.8);b.mat('leafa',0x35591f,.75);b.mat('leafb',0x4c7528,.75);b.mat('leafc',0x24401a,.8);b.mat('rose',0xd98aa2,.7);b.mat('rosew',0xf0dcd8,.7);b.mat('rail',0xb9bcbf,.35,.8);b.mat('pave',0x77706a,scan='forecourt',uv=2.4);b.mat('kerbstone',0xb8b6b0,.8);b.mat('kerb',0xb8b6b0,.8);b.mat('railglass',0x7fa39a,.08,alpha=.3);b.mat('poster',0x2b2420,.6);b.mat('gold',0xb98d3c,.35,.7);b.mat('terracotta',0x8a4634,.6)
gl,gr,sl,W0=.57,5.2,5.76,15.42;TOP=10.95
S=[-.4686,.8834]   # direction of the left wall, going back
L=lambda x,y,z:(S[0]*y+x*0+ (0),S[1]*y+0,z)
def leftwall(d,off,z):    # d metres along the wall, off metres outwards
    n=(-S[1],S[0]);return (S[0]*d+n[0]*off,S[1]*d+n[1]*off,z)
# ---- structure ----
for z in (0,3.45,6.7,9.35,TOP-.25):b.box('Floor slabs','greydark',.05,W0-.05,.3,9,z-.12,z+.12)
b.face('Structure','greydark',[(0,.05,TOP),(W0,.05,TOP),(W0-6.4,12.1,TOP),(.05,12.1,TOP)])
b.box('Structure','interior',.2,W0-.1,5.2,5.3,-3.5,TOP-.3)
b.face('Structure','grey',[(W0,.05,-3.5),(W0-6.4,12.1,-3.5),(W0-6.4,12.1,TOP),(W0,.05,TOP)])
b.face('Structure','grey',[(W0-6.4,12.1,-3.5),(.3,12.1,-3.5),(.3,12.1,TOP),(W0-6.4,12.1,TOP)])
for x in (.1,5.35,W0-.4):b.box('Structure','grey',x,x+.3,.35,.75,-3.5,TOP-.3)
# ---- silver cladding with open joints ----
zs=[0,1.6,3.2,4.8,6.35,7.95,9.5,TOP]
for a,c in((0,gl),(gr,sl)):
    b.box('Silver cladding','joint',a,c,0,.12,0,TOP);b.panels('Silver cladding','silver',[a,c],zs,0)
five=[gl+(gr-gl)*i/5 for i in range(6)]
for lo,hi in((0,.54),(3.14,3.74),(6.34,7.0),(9.05,TOP)):
    b.box('Silver cladding','joint',gl,gr,0,.12,lo,hi);b.panels('Silver cladding','silver',five,[lo,hi],0)
    b.box('Silver cladding','silver',gl,gr,.0,.24,hi-.01,hi,'') if hi<TOP else None
    b.box('Silver cladding','frame',gl,gr,0,.24,lo,lo+.012) if lo else None
b.box('Silver cladding','silver',-.02,sl,-.05,.3,TOP,TOP+.07)
for i in range(3):
    y=[0,.42,1.62,2.05][i],[0,.42,1.62,2.05][i+1]
    for j,(c,d) in enumerate(zip(zs,zs[1:])):
        win=i==1 and j in(0,2,4)
        if not win:b.face('Silver cladding','silver',[leftwall(y[1]-.007,.035,c+.007),leftwall(y[0]+.007,.035,c+.007),leftwall(y[0]+.007,.035,d-.007),leftwall(y[1]-.007,.035,d-.007)])
b.face('Silver cladding','joint',[leftwall(2.05,0,0),leftwall(0,0,0),leftwall(0,0,TOP),leftwall(2.05,0,TOP)])
x,y,_=leftwall(2.05,0,0);b.face('Structure','grey',[(.3,12.1,0),(.3,y,0),(.3,y,TOP),(.3,12.1,TOP)]);b.face('Structure','grey',[(.3,y,0),(x,y,0),(x,y,TOP),(.3,y,TOP)])
for z in(.25,3.75,6.95):     # narrow two-light side windows
    a,c=.46,1.58
    q=lambda d,o,w:leftwall(d,o,w)
    b.face('Side windows','glass',[q(c,.05,z),q(a,.05,z),q(a,.05,z+2.05),q(c,.05,z+2.05)])
    for u,v in((a,a+.09),((a+c)/2-.04,(a+c)/2+.04),(c-.09,c)):b.face('Side windows','white',[q(v,.08,z),q(u,.08,z),q(u,.08,z+2.05),q(v,.08,z+2.05)])
    for u,v in((0,.09),(1.35,1.42),(1.96,2.05)):b.face('Side windows','white',[q(c,.081,z+u),q(a,.081,z+u),q(a,.081,z+v),q(c,.081,z+v)])
# ---- three glazed floors, 4 x 2 panes ----
for z0,z1,r in((.54,3.14,.52),(3.74,6.34,.48),(7.0,9.05,.47)):b.glazing('Stair glazing','frame','glass',gl,gr,z0,z1,.16,4,[z0+(z1-z0)*r],.07,.1)
# staircase and balustrade seen through the glass
for z,n in((.12,11),(3.57,11)):
    for i in range(n):b.box('Staircase','white',1.4+i*.3,1.75+i*.3,1.5,2.7,z+3.05-i*.3,z+3.15-i*.3);b.box('Staircase','interior',1.4+i*.3,1.45+i*.3,1.5,2.7,z+3.05-i*.3,z+3.4-i*.3)
    b.tube('Staircase','rail',[(1.4,1.5,z+4.1),(4.7,1.5,z+.9)],.03)
for z in(3.6,6.85):
    for i in range(12):b.box('Staircase','rail',.75+i*.11,.77+i*.11,1.1,1.12,z,z+1)
for i in range(9):b.box('Staircase','rail',4.1+i*.12,4.12+i*.12,1.1,1.12,6.85,7.9)
# ---- projecting patterned screen ----
ys=-.384;st=10.745
b.box('Patterned screen','screenback',sl,W0,ys+.05,.1,-.04,st)
for a,c,d,e in((sl,sl+.09,-.06,st),(W0-.09,W0,-.06,st),(sl,W0,st-.09,st),(sl,W0,-.1,.0)):b.box('Patterned screen','bronze',a,c,ys-.07,ys+.12,d,e)
yp=ys-.287;pl,pr,pt=7.74,13.16,7.69
def lattice(mat,x0,x1,z0,z1,y,skip=None):
    """Vertical fins crossed by interlaced pointed waves, as on the real panels."""
    pw,ph=.215,.6;am=.07;nx=round((x1-x0)/pw);pw=(x1-x0)/nx;t=.016
    inside=lambda x,z:skip and skip[0]<x<skip[1] and skip[2]<z<skip[3]
    def rib(a,c,w=.011):
        (x,z),(u,v)=a,c
        if inside((x+u)/2,(z+v)/2):return
        d=V((u-x,0,v-z));d.normalize();n=V((-d.z,0,d.x))*w;A,C=V((x,y-t,z)),V((u,y-t,v))
        b.face('Screen relief',mat,[A-n,C-n,C+n,A+n]);o=V((0,t,0));b.face('Screen relief',mat,[A+n,C+n,C+n+o,A+n+o]);b.face('Screen relief',mat,[C-n,A-n,A-n+o,C-n+o])
    def up(j,i):return z0+j*ph+(am if (i+j)%2 else -am)
    for j in range(int((z1-z0)/ph)+2):
        for i in range(nx+1):
            x=x0+i*pw
            for o in(0,.075):
                if i<nx and max(up(j,i),up(j,i+1))+o<z1 and min(up(j,i),up(j,i+1))+o>z0:rib((x,up(j,i)+o),(x+pw,up(j,i+1)+o),.013)
            if (i+j)%2 and 0<i<nx:
                lo,hi=max(z0,up(j,i)+.075),min(z1,up(j+1,i))
                if hi-lo>.05:
                    for o in(-.03,.03):rib((x+o,lo),(x+o,hi),.009)
            if i<nx and not i%1:
                lo,hi=max(z0,z0+j*ph+.14),min(z1,z0+(j+1)*ph-.06)
                if hi-lo>.05:rib((x+pw/2,lo),(x+pw/2,hi),.005)
lattice('relief',sl+.1,W0-.1,.05,st-.1,ys+.05,(pl-.05,pr+.05,-.1,pt+.05))
b.box('Pink panel','pink',pl,pr,yp,ys+.05,-.04,pt,'b')
for a,c,d,e in((pl-.02,pl+.1,-.06,pt+.05),(pr-.1,pr+.02,-.06,pt+.05),(pl,pr,pt-.07,pt+.05),(pl,pr,-.08,.03)):b.box('Pink panel','bronze',a,c,yp-.07,ys+.05,d,e)
lattice('pinkrelief',pl+.1,pr-.1,.03,pt-.07,yp)
def emblem(comp,cx,cz,R,y,d):
    b.ring(comp,'white',cx,cz,R*.9,R*.1,y-d,y);w=R*.085
    P=lambda q:[(cx+u*R,cz+v*R) for u,v in q]
    for s in(-1,1):
        b.prism(comp,'white',P([(s*.50,-.46),(s*.62,-.46),(s*.5,.55),(s*.4,.55)][::1 if s>0 else -1]),y-d,y)
        b.prism(comp,'white',P([(s*.5,.55),(s*.40,.55),(s*-.12,-.10),(s*-.02,-.14)][::1 if s>0 else -1]),y-d,y)
    b.ring(comp,'white',cx,cz-.24*R,0,.065*R,y-d,y,12)
emblem('Main sign',10.56,3.88,.9,yp-.05,.09)
b.text('Main sign','white','MALABAR',8.78,12.33,2.05,2.5,yp-.04,.08,'Avenir.ttc',spacing=1.12,bold=.012)
b.text('Main sign','white','GOLD & DIAMONDS',8.8,12.32,1.6,1.86,yp-.04,.05,'Avenir.ttc',spacing=1.05,bold=.006)
# ---- ground floor: stone, soffit, recessed doors ----
b.box('Canopy','bronze',3.7,W0,-1.0,.3,-.13,-.02);b.box('Canopy','greydark',3.7,W0,-.95,.3,-.17,-.16)
for x in(4.4,5.4,7.2,9.6,11,12.4,14.2):b.box('Canopy','light',x-.06,x+.06,-.55,-.43,-.18,-.17)
st1='Stone ground floor'
b.box(st1,'stone',1.58,4.16,-.02,.25,G,0);b.box(st1,'stone',0,1.58,-.02,.25,-2.18,0);b.face(st1,'stone',[leftwall(2.05,.02,-2.18),leftwall(0,.02,-2.18),leftwall(0,.02,0),leftwall(2.05,.02,0)])
b.box(st1,'stone',5.78,6.34,-.02,.25,-2.85,-.17);b.box(st1,'stone',8.7,9.3,-.02,.25,-2.85,-.17);b.box(st1,'stone',14.6,W0,-.02,.25,G,-.17)
b.box(st1,'stone',4.16,5.78,-.02,.25,-.62,-.17)
b.box('Service door','dark',4.16,5.78,.9,1,-2.85,-.6);b.glazing('Service door','frame','shopglass',4.2,4.82,-2.85,-.66,.2,1,[-1.6]);b.box('Service door','rail',5.45,5.48,.16,.2,-2.1,-1.3);b.glazing('Service door','frame','shopglass',4.86,5.72,-2.85,-.66,.55,1)
b.box('Green wall','dark',6.34,8.7,0,.1,-2.7,-.5)
b.shrub('Green wall',['leafc','leafa','leafc','leafb'],6.36,8.68,-.1,.02,-2.7,2.2,2600);emblem('Green wall',7.5,-1.08,.42,-.12,.05)
b.text('Green wall','white','MALABAR',6.72,8.3,-1.98,-1.72,-.12,.05,'Avenir.ttc',spacing=1.1);b.text('Green wall','white','GOLD & DIAMONDS',6.74,8.28,-2.2,-2.06,-.12,.03,'Avenir.ttc')
# garlanded showroom entrance
e='Showroom entrance';b.box(e,'bronze',9.3,9.62,-.1,.2,-2.85,-.3);b.box(e,'bronze',12.9,13.3,-.1,.2,-2.85,-.3);b.box(e,'bronze',9.3,13.3,-.1,.2,-.62,-.17)
b.glazing(e,'gold','shopglass',9.62,12.9,-2.85,-.62,.12,[10.35,11.25,12.15],(),.05,.06)
for x in(11.17,11.33):b.tube(e,'rail',[(x,.04,-2.2),(x,.04,-1.2)],.018)
b.box(e,'warm',9.4,13.2,3.2,3.3,-2.85,-.3);b.box(e,'interior',9.4,13.2,.3,3.2,-2.86,-2.84)
for i in range(4):b.box(e,'gold',9.9+i*.8,10.4+i*.8,2.4,2.8,-2.85,-1.9);b.box(e,'light',9.95+i*.8,10.35+i*.8,2.38,2.4,-2.1,-1.95)
random.seed(4)
for i in range(620):
    t=random.random()*9.1;r=random.uniform(-.13,.13)
    x,z=(9.45+r,-2.9+t) if t<2.45 else (9.45+(t-2.45),-.45+r) if t<6.2 else (13.1+r,-.45-(t-6.2)) ;
    if z<-2.9:continue
    s=random.uniform(.05,.085);y=-.16-random.random()*.1;m=('rose','rosew','rose','leafb')[i%4];b.face('Flower garland',m,[(x-s,y,z),(x,y-.02,z-s),(x+s,y,z),(x,y+.02,z+s)])
b.box('Poster frame','gold',13.42,14.55,-.12,.02,-2.6,-.42);b.box('Poster frame','poster',13.5,14.47,-.135,-.11,-2.52,-.5)
# ---- steps, planters, glass rails ----
for i in range(4):b.box('Service steps','stepgrey',4.1,6.15,-1.0-i*.32,.0,G,-2.87-i*.17)
for i in range(4):b.box('Red steps','stepred',9.2,13.1,-1.0-i*.34,.0,G,-2.87-i*.17);b.box('Red steps','rosew',9.2,13.1,-1.012-i*.34,-1.0-i*.34,-2.9-i*.17,-2.875-i*.17)
for x0,x1 in((1.75,4.05),(6.2,9.1),(13.15,15.4)):
    b.box('Planters','stone',x0,x1,-1.95,-1.8,G,-2.95);b.box('Planters','stone',x0,x1,-.4,-.3,G,-2.95);b.box('Planters','stone',x0,x0+.12,-1.95,-.3,G,-2.95);b.box('Planters','stone',x1-.12,x1,-1.95,-.3,G,-2.95);b.box('Planters','dark',x0+.1,x1-.1,-1.85,-.35,G,-3.02)
    b.shrub('Planting',['leafa','leafb','leafc'],x0+.05,x1-.05,-1.9,-.4,-3.0,.75,int(520*(x1-x0)))
for a,c in(((1.75,-1.2,-2.05),(4.05,-1.2,-2.05)),((6.17,-2.0,-3.0),(6.17,-.3,-2.05)),((9.12,-2.1,-3.0),(9.12,-.3,-2.05)),((13.14,-2.1,-3.0),(13.14,-.3,-2.05))):
    b.face('Glass rails','railglass',[(a[0],a[1],a[2]-.85),(c[0],c[1],c[2]-.85),c,a]);b.tube('Glass rails','frame',[a,c],.022)
# ---- basement ramp, louvred gate, pylon sign, annexe ----
b.box('Basement ramp','dark',.2,1.55,2.4,2.5,G-1.6,-2.2);b.box('Basement ramp','stone',1.5,1.62,-2.6,2.4,G-1.5,-2.75);b.box('Basement ramp','stone',1.62,2.75,-2.6,-2.45,G,-2.95);b.face('Basement ramp','pave',[(-.4,-5,G),(1.5,-5,G),(1.5,2.4,G-1.4),(-.4,2.4,G-1.4)])
for i in range(14):b.box('Basement ramp','frame',.16,.62,.05,.1,-4.6+i*.17,-4.5+i*.17)
for i in range(3):b.box('Planters','kerb',1.95+i*.28,2.17+i*.28,-2.6,-2.35,-2.95,-2.68)
P1,P2,P3=V((-1.13,-1.6,0)),V((-.52,-2.55,0)),V((-.05,-2.0,0));P4=P1+P3-P2
def pylon(m1,m2,z0,z1,k=1):
    c=(P1+P3)/2;Q=[c+(p-c)*k for p in(P1,P2,P3,P4)]
    for n,(u,v) in enumerate(zip(Q,Q[1:]+Q[:1])):b.face('Pylon sign',m1 if n==0 else m2,[(u.x,u.y,z0),(v.x,v.y,z0),(v.x,v.y,z1),(u.x,u.y,z1)])
    b.face('Pylon sign',m2,[(q.x,q.y,z1) for q in Q])
pylon('stone','stone',G-.75,1.4,.8);pylon('terracotta','bronze',-1.68,.78)
e1=(P2-P1).normalized();n1=V((e1.y,-e1.x,0));wd=(P2-P1).length
M=lambda x,y,z:tuple(P1+e1*x-n1*y+V((0,0,z)))
for a,c,d,e in((0,.05,-1.68,.78),(wd-.05,wd,-1.68,.78),(0,wd,.7,.78),(0,wd,-1.68,-1.6)):b.box('Pylon sign','bronze',a,c,-.05,0,d,e,'b',M)
for u in range(24):
    a,c=u*math.pi/12,(u+1)*math.pi/12;b.face('Pylon sign','white',[M(wd/2+math.cos(t)*k,-.05,.05+math.sin(t)*k) for t,k in((a,.3),(a,.345),(c,.345),(c,.3))][::-1])
for sg in(-1,1):b.box('Pylon sign','white',wd/2+sg*.16-.02,wd/2+sg*.16+.02,-.05,0,-.1,.22,'b',M);b.face('Pylon sign','white',[M(wd/2+sg*.17,-.05,.22),M(wd/2+sg*.13,-.05,.22),M(wd/2-.01*sg,-.05,-.02),M(wd/2+.03*sg,-.05,-.02)])
b.text('Pylon sign','white','MALABAR',.16,wd-.16,-.78,-.6,-.01,.04,'Avenir.ttc',M=M,bold=.01);b.text('Pylon sign','white','GOLD & DIAMONDS',.16,wd-.16,-.95,-.86,-.01,.03,'Avenir.ttc',M=M)
an='Rear annexe';A=[(-1.35,6),(-3.75,6),(-7.0,7.6),(-11,14),(-6.4,14)]
for (x,y),(u,v) in zip(A,A[1:]):b.face(an,'grey',[(u,v,G-.6),(x,y,G-.6),(x,y,7.3),(u,v,7.3)]);b.face(an,'greydark',[(u*1.01,v-.12,7.25),(x*1.01,y-.12,7.25),(x*1.01,y-.12,7.95),(u*1.01,v-.12,7.95)])
b.face(an,'greydark',[(x,y,7.9) for x,y in A])
def onann(t,z,o=.03):x,y=-3.75-3.25*t,6+1.6*t;return (x-.44*o,y-.9*o,z)
for t0,t1,z0,z1 in((.12,.42,5.6,6.6),(.55,.7,5.3,6.2),(.12,.45,1.7,2.7),(.5,.85,1.9,2.4)):
    b.face(an,'white',[onann(t1+.02,z0-.06),onann(t0-.02,z0-.06),onann(t0-.02,z1+.06),onann(t1+.02,z1+.06)]);b.face(an,'dark',[onann(t1,z0,.05),onann(t0,z0,.05),onann(t0,z1,.05),onann(t1,z1,.05)])
    for i in range(1,5):k=t0+(t1-t0)*i/5;b.face(an,'white',[onann(k+.012,z0,.07),onann(k-.012,z0,.07),onann(k-.012,z1,.07),onann(k+.012,z1,.07)])
for t in(.5,.93):b.tube(an,'rail',[onann(t,G-.5,.12),onann(t,6.8,.12)],.05)
b.tube(an,'rail',[onann(.1,3.6,.12),onann(.5,3.2,.12)],.05);b.tube(an,'rail',[onann(.1,-.4,.12),onann(.5,-.7,.12)],.05)
# telecom mast hint and forecourt
for i in range(5):b.tube('Roof steel','frame',[(6.6+i*.9,2.6,TOP),(6.9+i*.9,2.6,TOP+1.1)],.03)
b.box('Forecourt','pave',2.75,W0+1.2,-8.5,-2.3,G-.12,G);b.box('Forecourt','pave',1.5,2.75,-8.5,-2.6,G-.12,G);b.box('Forecourt','kerbstone',-.4,W0+1.2,-8.7,-8.5,G-.25,G+.06)
b.far={'Structure','Silver cladding','Side windows','Stair glazing','Stair glazing panes','Patterned screen','Pink panel','Main sign','Stone ground floor','Canopy','Rear annexe','Showroom entrance','Red steps','Pylon sign'}
b.pole(17.7,-1.0,G-.3,3.3)
b.finish(G)
