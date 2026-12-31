"""Vypin (Puthuvype) lighthouse, measured from openly licensed photographs. blender -b --factory-startup -P lighthouse.py [-- shots]
Origin: middle of the tower on the ground, entrance towards -y (Blender) / +Z (glTF)."""
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent));from lm import *
import random;random.seed(4);l=L();M=l.mat;D2=pi/180
pn,pr=S/'white_plaster_normal.jpg',S/'white_plaster_rough.jpg';cn,cr=S/'monsoon_concrete_normal.jpg',S/'monsoon_concrete_rough.jpg'
for n in('white1','white2','red1','red2','lilac','white1s','white2s','red1s','red2s'):M(n,tex=T/f'{n}.jpg',nor=pn,rgh=pr,ns=.5,uv=3.4)
M('algae',tex=T/'algae.jpg',nor=cn,rgh=cr,uv=6);M('redfascia',tex=T/'redfascia.jpg',nor=pn,rgh=pr,uv=6);M('conc',tex=S/'monsoon_concrete_color.jpg',nor=cn,rgh=cr,uv=3)
M('marble',tex=T/'marble.jpg',rough=.28,uv=1.6);M('signs',tex=T/'lh-signs.jpg',rough=.35);M('iron',tex=T/'iron.png',alpha='tex',rough=.5,metal=.3,two=True);M('mesh',tex=T/'mesh.png',alpha='tex',rough=.5,two=True)
M('green',0x1f5a50,rough=.45);M('wpaint',0xe6e8e6,rough=.45);M('grey',0x8d9698,rough=.45);M('dark',0x101214,rough=.8);M('steel',0xb9bec0,rough=.25,metal=.9);M('wood',0x3a1d17,rough=.5);M('radar',0xaab4ba,rough=.4);M('radard',0x5d6a74,rough=.4)
M('glass',0x9fc7c0,rough=.05,alpha=.28);M('lens',0xb9e0c8,rough=.05,metal=.2);M('roofred',0xa8352c,rough=.5);M('panel',0x1b2430,rough=.2,metal=.3);M('ltgrey',0xd9dcda,rough=.5);M('lamp',0xf3f3ea,rough=.4);M('pane',0x26343a,rough=.12)
z6=9.39;B=5.53;E=[z6+i*B for i in range(6)];TOP=38.05;FL=.82;R0=3.655;A0=25.1*D2;NA=12
def sector(k):
    """front fin corner to front fin corner, then half grooves; local front is -y"""
    x,y=R0*sin(A0),-R0*cos(A0);t=.15;P=[(-x,y,0),(-x+t,y,0)];xi=x-t;s=.36
    for i in range(NA+1):u=-1+2*i/NA;P.append((xi*u,y+.11+s*(1-u*u),1))
    P+=[(x-t,y,0),(x,y,0)];g=.8;h=30*D2;gx,gy=x-g*sin(h)*1.0,y+g*cos(h);P.append((gx,gy,2))
    r=k*pi/3;P=[(p[0]*cos(r)-p[1]*sin(r),p[0]*sin(r)+p[1]*cos(r),p[2]) for p in P]     # turning right as seen from above keeps outward faces
    return P
SEC=[sector(k) for k in range(6)]
def loop():
    out=[]
    for k in range(6):
        P=SEC[k];Q=SEC[(k+1)%6];x=sector(k)
        gl=(SEC[k][-1]);r=k*pi/3;xx,yy=R0*sin(A0),-R0*cos(A0);g=.8;h=pi/6;lx,ly=-xx+g*sin(h),yy+g*cos(h);L0=(lx*cos(r)-ly*sin(r),lx*sin(r)+ly*cos(r),2)
        out+=[(L0,k)]+[(p,k) for p in P]
    return out
LP=loop()
def vault(p):t=2*(((math.atan2(p[0],-p[1])%tau)/(tau/12)+.5)%1)-1;return 3.46+.6*(1-t*t)+.1     # underside of the canopy above a wall point
def wallband(m,z0,z1,vtop=None,vh=5.5):
    n=len(LP);per=n//6
    for i in range(n):
        (p,k),(q,_)=LP[i],LP[(i+1)%n];j=i%per
        d=math.dist(p[:2],q[:2]);u0=.02 if j in(0,per-1,per-2) else .03+.94*max(0,min(1,(j-1)/(per-3)));u1=u0+d/3.4 if j in(0,per-1,per-2) else .03+.94*max(0,min(1,j/(per-3)));o=k*.37
        side=j in(0,per-1,per-2);gr=side and m!='lilac';b0,b1=(vault(p),vault(q)) if side and z0==3.5 else(z0,z0);t0,t1=(vault(p),vault(q)) if side and z1==3.5 else(z1,z1);l.f(m+'s' if gr else m,[(p[0],p[1],b0),(q[0],q[1],b1),(q[0],q[1],t1),(p[0],p[1],t0)],[(u0+o,1-(z1-z0)/vh),(u1+o,1-(z1-z0)/vh),(u1+o,1),(u0+o,1)],smooth=28)
# tower: ground wall, red foot, five stripes, red collar
wallband('lilac',FL-.3,3.5);wallband('red1',3.5,z6)
for i in range(5):wallband(('white1','red2','white2','red1','white1')[i],E[i],E[i+1])
wallband('red2',E[5],TOP+.5)
def P3(r,a,z):return(r*sin(a),-r*cos(a),z)
# bell under the lower gallery, gallery and its kerb
l.lathe('redfascia',[(2.45,37.75),(2.95,37.95),(3.4,38.3),(3.75,38.68),(3.93,38.95)],72);l.lathe('redfascia',[(3.95,38.95),(3.97,39.8)],72,uv=9);l.lathe('conc',[(3.97,39.8),(3.8,39.8),(3.8,39.52),(2.3,39.52)],72,uv=3)
def rail(r,z,h,n,rails=3,mesh=True,m='green',a0=0,a1=tau,t=.028):
    for i in range(n+(a1-a0<tau-.01)):a=a0+(a1-a0)*i/n;l.tube(m,[P3(r,a,z),P3(r,a,z+h)],t*1.15,6)
    for i in range(rails):l.ring(m,r,z+h*(i+1)/rails-(.0 if i==rails-1 else .04),t,int(60*(a1-a0)/tau)+2,a0,a1,5)
    if mesh:
        l.near=True;N=48
        for i in range(N):a,b=a0+(a1-a0)*i/N,a0+(a1-a0)*(i+1)/N;w=r*(a1-a0)/.5;l.f('mesh',[P3(r-.035,a,z),P3(r-.035,b,z),P3(r-.035,b,z+h),P3(r-.035,a,z+h)],[(w*i/N,0),(w*(i+1)/N,0),(w*(i+1)/N,h/.5),(w*i/N,h/.5)])
        l.near=False
rail(3.88,39.8,1.0,24)
# lantern room drum with paired ribs, white upper deck
dr=[(2.62,39.5),(2.62,40.4),(2.68,41.2),(2.82,41.9),(3.02,42.55)];l.lathe('red1',dr,72,uv=3.4)
for k in range(6):
    for s in(-1,1):
        a=k*pi/3+pi/6+s*4.6*D2;w=.1;ip=[(2.5,39.5),(2.6,41.),(2.95,42.6)];op=[(2.98,39.5),(3.02,40.4),(3.1,41.3),(3.2,42.),(3.3,42.6)]
        ip=[(2.5,z) for _,z in op];C=lambda r,z,e:(r*sin(a)+e*w*cos(a),-r*cos(a)+e*w*sin(a),z)
        for (r,z),(q,y),(ri,_),(qi,_) in zip(op,op[1:],ip,ip[1:]):
            l.f('red2',[C(r,z,-1),C(r,z,1),C(q,y,1),C(q,y,-1)]);l.f('red2',[C(r,z,1),C(ri,z,1),C(qi,y,1),C(q,y,1)]);l.f('red2',[C(ri,z,-1),C(r,z,-1),C(q,y,-1),C(qi,y,-1)])
l.lathe('red2',[(2.6,42.6),(3.2,42.56),(3.27,42.58)],72);l.lathe('algae',[(3.27,42.58),(3.34,42.66),(3.34,43.3)],72,uv=6.99);l.lathe('conc',[(3.34,43.3),(1.0,43.36)],72,uv=3);rail(3.24,43.3,1.08,24)
def onwall(a,r,w,z0,z1,m,d=.05,fr=None):
    """a flat piece standing on a round wall at angle a"""
    q=lambda x,y,z:((r+y)*sin(a)+x*cos(a),-(r+y)*cos(a)+x*sin(a),z);s=l.xf;l.xf=lambda x,y,z:q(x,-y,z);l.box(m,-w/2,w/2,-d,.02,z0,z1,'b')
    if fr:
        for x0,x1,a0,a1 in((-w/2-.06,-w/2,z0,z1+.06),(w/2,w/2+.06,z0,z1+.06),(-w/2,w/2,z1,z1+.06)):l.box(fr,x0,x1,-d-.03,.02,a0,a1,'b')
    l.xf=s
onwall(153*D2,2.6,.85,39.52,41.5,'dark',.06,'red2');onwall(184*D2,2.66,.7,40.3,41.3,'pane',.06,'wpaint')
def split(a,r,z):          # air-conditioner outdoor unit
    s=l.xf;l.xf=lambda x,y,z_:((r-y)*sin(a)+x*cos(a),-(r-y)*cos(a)+x*sin(a),z_);l.box('ltgrey',-.42,.42,-.32,0,z,z+.6);l.near=True
    for i in range(3):l.tube('grey',[(-.12+(.07+.07*i)*cos(t*tau/14),-.33,z+.3+(.07+.07*i)*sin(t*tau/14)) for t in range(15)],.008,4,False)
    l.near=False;l.box('grey',-.35,-.3,-.3,.05,z-.05,z);l.box('grey',.3,.35,-.3,.05,z-.05,z);l.xf=s
split(60*D2,2.72,41.35);onwall(96*D2,2.72,.5,41.4,41.58,'ltgrey',.02)
# lantern, lens, red dome
l.lathe('wpaint',[(1.22,43.3),(1.22,43.75)],24);l.lathe('glass',[(1.2,43.75),(1.2,45.0)],24);l.lathe('roofred',[(1.32,45.0),(1.3,45.08),(1.0,45.28),(.45,45.42),(.18,45.44),(.18,45.62),(0,45.66)],24);l.lathe('lens',[(.0,43.7),(.42,43.8),(.5,44.1),(.52,44.4),(.46,44.75),(0,44.9)],14)
for i in range(12):a=i*tau/12;l.tube('wpaint',[P3(1.21,a,43.7),P3(1.21,a,45.02)],.022,4)
l.ring('wpaint',1.21,44.35,.018,24,k=4)
# lattice stand of the radar
UP=.85
def lat(r0,z0,r1,z1,t=.07):
    for i in range(6):
        a=i*pi/3+.3;b=a+pi/3;l.tube('wpaint',[P3(r0,a,z0),P3(r1,a,z1)],t*1.25,6);l.tube('wpaint',[P3(r0,a,z0),P3(r1,b,z1)],t*.75,5);l.tube('wpaint',[P3(r0,b,z0),P3(r1,a,z1)],t*.75,5)
lat(1.5,43.3,1.5,45.2);l.ring('wpaint',1.5,45.2,.07,24);lat(1.5,45.2,1.36,46.55);l.ring('wpaint',1.36,46.55,.07,24);lat(1.36,46.55,.84,47.3+UP);l.xf=lambda x,y,z:(x,y,z+UP);l.lathe('wpaint',[(0,47.26),(.9,47.26),(.92,47.34),(0,47.36)],6,a0=.3,a1=tau+.3,smooth=None)
for i in range(30):a=.3+i*tau/30;c=cos(pi/6)/cos((i*tau/30)%(pi/3)-pi/6);l.tube('wpaint',[P3(.9*c,a,47.34),P3(.9*c,a,48.2)],.016,4)
for z in(47.75,48.2):l.ring('wpaint',.9,z,.022,6,.3,tau+.3,4)
l.lathe('wpaint',[(.34,47.34),(.3,47.5),(.3,48.55),(.42,48.6),(.42,48.72)],14);l.box('radar',-.36,.36,-.62,.5,48.72,49.12);l.lathe('radar',[(.2,49.1),(.2,49.32),(0,49.33)],12)
ca,sa=cos(.45),sin(.45);l.xf=lambda x,y,z:(x*ca-y*sa,x*sa+y*ca,z+UP);pr_=[(-.28,49.3),(.24,49.25),(.33,49.41),(.33,49.76),(.24,49.93),(-.28,49.88),(-.33,49.6)];X=3.4
for (a,z),(b,y),m in zip(pr_,pr_[1:]+pr_[:1],['radard','radar','radard','radar','radard','radar','radar']):l.f(m,[(X,a,z),(X,b,y),(-X,b,y),(-X,a,z)])
l.f('ltgrey',[(X,a,z) for a,z in pr_][::-1]);l.f('ltgrey',[(-X,a,z) for a,z in pr_]);l.box('radar',-.1,.1,-.27,.27,49.2,49.96);l.xf=lambda x,y,z:(x,y,z+UP)
def bx(m,c,w,d,z0,z1):l.box(m,c[0]-w/2,c[0]+w/2,c[1]-d/2,c[1]+d/2,z0,z1)
p=P3(.95,2.0,0);l.tube('wpaint',[(*p[:2],47.34),(*p[:2],48.55)],.07,8);bx('ltgrey',p,.5,.42,48.55,49.0);l.lathe('dark',[(0,48.62),(.11,48.64),(.11,48.9),(0,48.92)],10,c=(p[0]+.27,p[1]))
l.xf=None
# mast, whip aerials, wind vane, floodlights on brackets, cable
a=-84*D2;l.tube('wpaint',[P3(3.1,a,43.3),P3(3.1,a,50.3)],.065,8);l.tube('wpaint',[P3(3.1,a,50.3),P3(3.1,a,50.8)],.025,5)
for r,a,z in((3.3,-1.75,44.9),(3.3,1.2,45.4),(3.3,1.0,45.1),(3.32,2.6,45.),(2.9,-1.2,45.7)):l.tube('wpaint',[P3(r,a,43.35),P3(r,a,z)],.016,4)
a=-1.0;l.tube('dark',[P3(1.5,a,45.0),P3(2.25,a,45.25),P3(2.3,a,46.1)],.025,5);l.tube('dark',[P3(2.0,a-.1,45.75),P3(2.6,a+.1,45.75)],.02,4);[l.tube('dark',[P3(r,a+s,45.75),P3(r,a+s,46.25)],.02,4) for r,s in((2.0,-.1),(2.6,.1))]
for a in(-48*D2,-36*D2,-62*D2):
    for z in(42.75,43.7):
        s=l.xf;l.xf=lambda x,y,z_,a=a:((3.36-y)*sin(a)+x*cos(a),-(3.36-y)*cos(a)+x*sin(a),z_);l.tube('grey',[(0,0,z+.1),(0,-.45,z+.1)],.025,5)
        if a!=-36*D2 or z<43:q=[(-.3,-.35,z+.32),(.3,-.35,z+.32),(.3,-.8,z-.06),(-.3,-.8,z-.06)];l.f('panel',q[::-1]);l.f('lamp',[(x,y,z_+.0) for x,y,z_ in q]) if 0 else l.f('dark',[(x,y,z_-.07) for x,y,z_ in q]);[l.f('grey',[q[i],q[(i+1)%4],(q[(i+1)%4][0],q[(i+1)%4][1],q[(i+1)%4][2]-.07),(q[i][0],q[i][1],q[i][2]-.07)]) for i in range(4)]
        l.xf=s
l.near=True;a=88*D2;l.tube('ltgrey',[P3(3.37,a,43.3),P3(3.37,a,42.6),P3(3.2,a,41.4),P3(3.99,a,39.9),P3(3.98,a,38.95),P3(3.72,a,37.4),P3(3.71,a,30)],.008,4);l.near=False
for s in(-1,1):
    for k in range(6):a=k*pi/3+s*14*D2;(k%3==0) and l.lathe('dark',[(0,38.02),(.12,38.05),(.13,38.28),(0,38.3)],8,c=P3(3.42,a,0)[:2])
# groove windows on the balcony side
for k in(2,3):
    a=k*pi/3+pi/6
    for z in(14.6,20.1,25.6,31.1,36.0):onwall(a,3.02,.42,z,z+1.15,'pane',.03)
# two balconies behind (opposite the entrance): curved slab, hood, rail, door
def balcony(z):
    s0=l.xf;l.xf=lambda x,y,z_:(-x,-y,z_);w=1.52;n=14;c=-3.2;g=lambda u,e=0:(w*u,-(3.26+.62*math.sqrt(max(0,1-abs(u)**2.6))+e))
    U=[-1+2*i/n for i in range(n+1)]
    for a,b in zip(U,U[1:]):
        p,q=g(a),g(b);l.f('redfascia',[(*p,z),(*q,z),(*q,z+.38),(*p,z+.38)],smooth=40);l.f('conc',[(*p,z+.38),(*q,z+.38),(q[0],-2.85,z+.38),(p[0],-2.85,z+.38)]);v=lambda e:(1.42*e,-3.0);l.f('red2',[(*v(a),z-.85),(*v(b),z-.85),(*q,z),(*p,z)],smooth=40)
        h=lambda e:z+2.35+.42*(1-e*e);p,q=g(a,.05),g(b,.05);l.f('redfascia',[(*p,h(a)-.02),(*q,h(b)-.02),(*q,h(b)+.14),(*p,h(a)+.14)],smooth=40);l.f('red2',[(*p,h(a)+.14),(*q,h(b)+.14),(q[0],-2.85,h(b)+.14),(p[0],-2.85,h(a)+.14)],smooth=40);l.f('red1s',[(p[0],-2.85,h(a)-.02),(q[0],-2.85,h(b)-.02),(*q,h(b)-.02),(*p,h(a)-.02)],smooth=40)
    for e in(-1,1):
        p=g(e);Q=[(p[0],-2.85,z),(*p,z),(*p,z+.38),(p[0],-2.85,z+.38)];l.f('red2',Q if e>0 else Q[::-1]) if 0 else l.f('red2',Q[::-1] if e>0 else Q)
        l.f('red2',Q if e>0 else Q[::-1])
    for t in(.35,.7,1.0):l.tube('green',[(*g(u,-.06),z+.38+t) for u in U],.026,5)
    for u in U[::2]:l.tube('green',[(*g(u,-.06),z+.38),(*g(u,-.06),z+1.38)],.026,5)
    l.box('dark',-.45,.45,-2.95,-2.7,z+.38,z+2.4,'b');[l.box('wood',x,x+.07,-2.99,-2.7,z+.38,z+2.46,'b') for x in(-.52,.45)];l.box('wood',-.52,.52,-2.99,-2.7,z+2.4,z+2.46,'b');l.xf=s0
balcony(27.0);balcony(15.3)
# canopy: twelve red-edged vaults on twelve columns
NL=12;ns=10;ze=3.46;ap=.6
def can(k,t,r,up=0):a=(k+t*.5)*tau/NL;rr=r+(.1*(1-t*t) if r>5 else 0);return P3(rr,a,ze+ap*(1-t*t)+up+(0 if r>5 else -.06))
for k in range(NL):
    for i in range(ns):
        a,b=-1+2*i/ns,-1+2*(i+1)/ns
        l.f('lilac',[can(k,a,2.7),can(k,b,2.7),can(k,b,6.72),can(k,a,6.72)][::-1] if 0 else [can(k,a,2.7),can(k,b,2.7),can(k,b,6.72),can(k,a,6.72)][::1],smooth=50)
        l.f('red1',[can(k,a,6.72,-.03),can(k,b,6.72,-.03),can(k,b,6.72,.13),can(k,a,6.72,.13)],smooth=50);l.f('red2',[can(k,a,6.72,.13),can(k,b,6.72,.13),can(k,b,2.7,.13),can(k,a,2.7,.13)],smooth=50)
    a=(k+.5)*tau/NL;l.lathe('white1',[(.12,FL),(.115,ze+.12)],16,c=P3(5.95,a,0)[:2],uv=3.4)
for i in range(len(LP)):       # white wall inside each vault
    def up(p,o=.015):r=math.hypot(*p[:2]);a=math.atan2(p[0],-p[1])%tau;t=2*((a/(tau/NL)+.5)%1)-1;return (p[0]*(1+o/r),p[1]*(1+o/r)),ze+ap*(1-t*t)-.02
    (p,_),(q,_)=LP[i],LP[(i+1)%len(LP)]
    if i%(len(LP)//6) in(0,len(LP)//6-1,len(LP)//6-2):continue      # groove sides carry the colour change themselves
    (p,zp),(q,zq)=up(p),up(q);l.f('lilac',[(*p,3.46),(*q,3.46),(*q,max(zq,3.47)),(*p,max(zp,3.47))])
# platform: marble slab on a set-back plinth, steps, cast-iron rail
R=6.78;l.lathe('marble',[(R,FL-.27),(R,FL)],72,uv=1.6);l.lathe('conc',[(5.6,FL-.27),(R,FL-.27)],72,uv=3);l.lathe('conc',[(5.6,-.3),(5.6,FL-.27)],48,uv=3)
N=72
for i in range(N):a,b=tau*i/N,tau*(i+1)/N;l.f('marble',[P3(R,a,FL),P3(R,b,FL),P3(2.4,b,FL),P3(2.4,a,FL)])
SW=1.9;ang=math.asin(SW/R)
for i in range(1,5):y=-(6.45+.3*i);z=FL-i*FL/5;w=SW+.03*i;l.box('marble',-w,w,y,-5.7,z-.035,z,'b');l.box('marble',-w+.03,w-.03,y+.025,-5.7,z-FL/5,z-.035,'bt')
y=-(6.45);l.box('marble',-SW,SW,y-.02,-5.9,FL-.04,FL+.002,'b');l.box('marble',-SW+.02,SW-.02,y,-5.9,FL-.2,FL-.04,'b')
l.near=False;hR=.86;N=60;a0,a1=ang+.01,tau-ang-.01;r=6.66
for i in range(N):
    a,b=a0+(a1-a0)*i/N,a0+(a1-a0)*(i+1)/N;w=r*(a1-a0)/1.25;l.f('iron',[P3(r,a,FL+.04),P3(r,b,FL+.04),P3(r,b,FL+hR-.04),P3(r,a,FL+hR-.04)],[(w*i/N,0),(w*(i+1)/N,0),(w*(i+1)/N,1),(w*i/N,1)])
l.ring('steel',r,FL+hR,.025,60,a0,a1,6)
for i in range(13):a=a0+(a1-a0)*i/12;l.tube('steel',[P3(r,a,FL),P3(r,a,FL+hR+(.05 if i in(0,12) else 0))],.024,6)
for s in(-1,1):
    x=s*(SW+.06);p,q=(x,-6.38),(x*1.03,-7.72);l.f('iron',[(*p,FL+.05),(*q,.12),(*q,.84),(*p,FL+.82)],[(0,0),(1.25,0),(1.25,1),(0,1)]);l.tube('steel',[(*p,FL+hR+.04),(*q,.93)],.025,6);l.tube('steel',[(*p,FL),(*p,FL+hR+.08)],.028,6);l.tube('steel',[(*q,0),(*q,1.0)],.028,6)
# glazed bays on the left of the entrance
for k in(-4,-3,-2):
    a,b=(k+.5)*tau/NL-tau/NL,(k+.5)*tau/NL;p,q=P3(5.9,a+.025,0),P3(5.9,b-.025,0);n=4
    l.f('glass',[(p[0],p[1],FL+.05),(q[0],q[1],FL+.05),(q[0],q[1],3.35),(p[0],p[1],3.35)])
    for i in range(n+1):t=i/n;c=(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t);l.tube('ltgrey',[(*c,FL),(*c,3.4)],.03,4)
    for z in(FL+.04,2.6,3.38):l.tube('ltgrey',[(p[0],p[1],z),(q[0],q[1],z)],.03,4)
# entrance wall: door, boards; wall centre is at y=-2.835, 0.36 further out at the fins
wy=lambda x:-(R0*cos(A0)-.11-.36*(1-(x/1.4)**2))
l.box('dark',-.5,.5,wy(0)-.12,wy(0)+.1,FL,2.86,'b');[l.box('wood',x,x+.08,wy(0)-.2,wy(0)+.1,FL,2.94,'b') for x in(-.58,.5)];l.box('wood',-.58,.58,wy(0)-.2,wy(0)+.1,2.86,2.94,'b')
for s in(-1,1):
    x0,x1=(-.5,-.04) if s<0 else(.04,.5);l.box('wood',x0+(.3 if s>0 else 0),x1-(.3 if s<0 else 0),wy(0)-.16,wy(0)-.1,FL+.02,2.84,'b')
def sg(x0,x1,z0,z1,px,dep=.05):
    l.group='signs';c=(x0+x1)/2;ya,yb=wy(x0)-dep,wy(x1)-dep;u0,v0,u1,v1=px[0]/2048,1-px[3]/1720,px[2]/2048,1-px[1]/1720;l.f('signs',[(x0,ya,z0),(x1,yb,z0),(x1,yb,z1),(x0,ya,z1)],[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]);l.group='body'
    for P in([(x0,ya,z0),(x0,ya,z1),(x0,wy(x0)+.02,z1),(x0,wy(x0)+.02,z0)],[(x1,yb,z1),(x1,yb,z0),(x1,wy(x1)+.02,z0),(x1,wy(x1)+.02,z1)],[(x0,ya,z1),(x1,yb,z1),(x1,wy(x1)+.02,z1),(x0,wy(x0)+.02,z1)]):l.f('wood',P)
sg(-1.32,-.78,2.3,3.15,(780,0,1400,900));sg(.72,1.32,1.72,2.92,(0,0,760,1240));sg(-.22,.22,2.98,3.08,(1420,490,2047,600));sg(-1.28,-.82,3.2,3.32,(1420,620,2047,730));sg(.74,1.24,3.0,3.3,(1820,750,2047,960));sg(-.6,.5,3.36,3.58,(780,980,1860,1240),.03) if 0 else None
sg(-.56,.56,3.3,3.53,(780,1030,1850,1240),.02);sg(-.2,.2,3.58,3.8,(1420,750,1800,960),.02)
x0,x1=-1.38,-.62;l.box('lilac',x0,x1,-3.42,-2.6,FL,2.28,'b');l.group='signs';l.f('signs',[(x0+.06,-3.425,1.68),(x1-.06,-3.425,1.68),(x1-.06,-3.425,2.2),(x0+.06,-3.425,2.2)],[(1420/2048,1-470/1720),(2047/2048,1-470/1720),(2047/2048,1),(1420/2048,1)]);l.group='body'
l.near=True;l.tube('wpaint',[(-.05,-3.5,4.45),(-.02,-3.75,5.45)],.05,8);l.tube('grey',[(-.05,-3.3,4.15),(-.05,-3.5,4.35)],.02,5);l.near=False
l.coll(-3.6,3.6,-3.6,3.6,0,39.5);l.coll(-6.4,6.4,-4.2,4.2,0,FL);l.coll(-4.2,4.2,-6.4,6.4,0,FL);l.coll(-1.9,1.9,-7.4,-6.4,0,.45);l.coll(-3.9,3.9,-3.9,3.9,38.9,39.55)
l.export('vypin-lighthouse',dict(title='Vypin lighthouse',kind='landmark',origin='middle of the tower, on the ground',photos='Wikimedia Commons, Category:Vypin lighthouse (CC BY 4.0, CC BY-SA 4.0), used for measuring only',measured='Tower height 46 m from its own plaque; stripes, width, galleries from three solved photographs and two distant ones',designed='Hidden parts of the ground floor behind the trees'))
if '--' in sys.argv:
    P=Path(os.environ.get('SHOTS','/tmp/lm'));P.mkdir(parents=True,exist_ok=True);scene(sun=(42,-60));q=np.load(H/'vypin-cameras.npy');W={60:(3840,6827),28:(3840,5120),14:(3840,2880)}
    for i,n in enumerate((60,28,14)):
        az,d,h,yw,p,r,f=q[9+7*i:16+7*i];a=az+yw;F=np.array([-sin(a)*cos(p),cos(a)*cos(p),sin(p)]);X=np.array([cos(a),sin(a),0]);U=np.cross(X,F);X,U=X*cos(r)+U*sin(r),-X*sin(r)+U*cos(r);w,hh=W[n];k=1500/max(w,hh)
        th=-pi/3 if n==28 else 0;Z=np.array([[cos(th),-sin(th),0],[sin(th),cos(th),0],[0,0,1]])
        if n==28:Z=np.array([[cos(pi/3),-sin(pi/3),0],[sin(pi/3),cos(pi/3),0],[0,0,1]])
        loc=Z@np.array([d*sin(az),-d*cos(az),h-.5])*1.02;rot=(Z@np.stack([X,U,-F],1)).tolist();shot(P/f'{n}.jpg',tuple(loc),rot=rot,f=f,size=(round(w*k),round(hh*k)))
    shot(P/'top.jpg',tuple(np.array([48*1.02*sin(pi/3),-48*1.02*cos(pi/3),1.6])),(0,0,44.3),f=4.2,size=(1100,1300));shot(P/'door.jpg',(1.5,-13,1.9),(0,0,2.1),f=.9,size=(1300,900));shot(P/'bal.jpg',(-14,34,24),(0,0,27),f=2.2,size=(800,900))
    shot(P/'back.jpg',(22,45,14),(0,0,22),f=.8,size=(900,1400))
    shot(P/'thumb.jpg',(-32,-62,9),(0,0,25),f=1.05,size=(640,480))
