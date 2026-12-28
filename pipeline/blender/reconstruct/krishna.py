"""Sri Krishna Hardware, MG Road. References: krishna-1, -2, -3 (Mapillary, Anjasasok, 30 May 2022).
z = 0 is the underside of the pale band. Front along x, side wall along y at x = 0. OSM way 1065911160."""
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).parent))
from arch import *
b=Building('krishna','Sri Krishna Hardware','krishna');G=-1.75
b.mat('panel',0x454f51,.34,.12);b.mat('paneldark',0x2c3234,.38,.12);b.mat('joint',0x14171a,.8);b.mat('pale',0xb7bdc0,.45,.3);b.mat('white',0xe4e6e6,.4);b.mat('gold',0xe3c987,.28,.6);b.mat('rib',0x9a8d79,.5,.3);b.mat('ribdark',0x3a352f,.7)
b.mat('shutter',0x4d565c,.5,.4);b.mat('bronze',0x7c7365,.5,.4);b.mat('dark',0x0e1012,.8);b.mat('glass',0x1c2529,.05,.1,alpha=.55);b.mat('canopy',0xcfd8d4,.15,alpha=.55);b.mat('steel',0xc3c7c8,.35,.8);b.mat('concrete',0x9d9e9b,.85);b.mat('inner',0x646b6c,.7);b.mat('light',0xfff2d8,.5,emit=2)
b.mat('pave',0x827c72,scan='forecourt',uv=2.4,tint=0xb8b8b0);b.mat('red',0xa9322c,.6);b.mat('wood',0x7a5238,scan='wood_clad',uv=3.2,tint=0xe6e2d8);b.mat('render',0x958b7a,.85);b.mat('stair',0x4b5a60,.1,alpha=.7);b.mat('grey',0x77797a,.85);b.sign('duralife','sign_duralife.png');b.mat('tin',0x9c5a43,.7)
W0,SD,TOP=21.2,25.,8.72
SM=lambda x,y,z:(y,x,z)      # turn a front element onto the side wall: x runs back along it, y stays outwards
def side(f):return lambda x,y,z:(y,x,z)
# ---- body ----
b.box('Structure','paneldark',.06,W0,.08,SD,0,TOP,'f');b.box('Structure','joint',0,8.5,.0,.08,0,TOP,'b');b.box('Structure','joint',12.5,W0,.0,.08,0,TOP,'b');b.box('Structure','joint',8.5,12.5,.3,.4,3.9,TOP)
b.box('Structure','joint',0,.06,.08,SD,0,TOP,'r')
# ---- dark composite panels on a 1.22 x 0.95 m grid ----
zs=[.95,1.9,2.85,3.8,4.75,5.7,6.65,7.6,TOP];xs=[.0]+[1.22*i for i in range(1,8)]
xl=[0,1.22,2.44,3.66,4.88,6.1,7.1];b.panels('Dark cladding','panel',xl,zs,0,.03,.012);b.panels('Dark cladding','panel',[7.1,8.5],[3.1,3.8,4.75,5.7,6.65,7.6,TOP],0,.03,.012)
xr=[12.45,13.82,14.5,15.95,17.4,18.8,20.2,W0];Z2=[.95,2.0,3.32,3.8,4.75,5.7,6.65,7.6,TOP]
b.panels('Dark cladding','panel',xr,Z2,0,.03,.012,skip={(i,j) for i in(2,3,4,5) for j in(0,1)}|{(0,0),(0,1)})
ys=[1.22*i for i in range(21)];ys[-1]=SD;b.panels('Dark cladding side','paneldark',ys,zs,0,.03,.012,SM)
# ---- triple white frame, wrapping the corner ----
c='Triple white frame'
for i in range(3):
    o=i*.325;zt,zb=7.86-o,1.92+o*1.0;xe=6.8-o;t=.17
    b.box(c,'white',-.12,xe,-.12,0,zt-t,zt);b.box(c,'white',-.12,xe,-.12,0,zb,zb+t);b.box(c,'white',xe-t,xe,-.12,0,zb+t,zt-t)
    ye=16.47-o*1.6
    b.box(c,'white',-.12,0,0,ye,zt-t,zt);b.box(c,'white',-.12,0,0,ye,zb,zb+t);b.box(c,'white',-.12,0,ye-t,ye,zb+t,zt-t)
# ---- raised gold lettering on both faces ----
def logo(comp,x0,x1,M):
    u=(x1-x0)/4.58;X=lambda v:x0+(v-.78)*u
    b.text(comp,'gold','SRI KRISHNA',x0,x1,4.36,4.92,-.05,.07,'Supplemental/Times New Roman Bold.ttf',M=M,bold=.02);b.text(comp,'gold','HARDWARE',X(1.47),X(4.75),3.98,4.24,-.05,.06,'Supplemental/Arial Black.ttf',spacing=1.25,M=M)
    def slab(P):
        P=[(X(a),z) for a,z in P];f=[(a,-.12,z) for a,z in P];b.face(comp,'gold',[M(*p) for p in f] if M else f)
        for (a,z),(d,w) in zip(P,P[1:]+P[:1]):q=[(a,-.12,z),(a,-.05,z),(d,-.05,w),(d,-.12,w)];b.face(comp,'gold',[M(*p) for p in q] if M else q)
    slab([(2.42,5.02),(3.72,5.02),(3.62,5.14),(2.52,5.14)]);slab([(2.5,5.18),(3.64,5.18),(3.54,5.27),(2.6,5.27)])
    slab([(2.55,5.3),(3.0,5.3),(3.06,5.42),(3.02,5.74)]);slab([(3.02,5.74),(3.06,5.42),(3.36,5.42),(3.4,5.3),(3.58,5.3)]);slab([(3.1,5.3),(3.2,5.3),(3.2,5.4),(3.1,5.4)])
logo('Front sign',.78,5.36,None)
logo('Side sign',.5,6.3,lambda x,y,z:(y,6.8-x,z))
# ---- pale lower band, facing down the street and the side ----
b.panels('Pale band','pale',[0,1.35,2.75,4.15,5.55,6.95],[0,.946],-.13,.09,.014);b.panels('Pale band','pale',[13.82,15.35,16.9,18.4,19.85,W0],[0,.946],-.13,.09,.014)
b.box('Pale band','concrete',-.2,W0,-.2,.2,-.04,0);b.panels('Pale band','pale',[0,1.8,3.6,5.4,7.2,9,10.8,12.6,14.4,16.2,18,19.8,21.6,23.4,SD],[0,.946],-.13,.09,.014,SM);b.box('Pale band','pale',-.22,0,-.22,0,0,.946)
for a,d,s in((6.95,8.5,1),(12.5,13.82,-1)):     # splayed returns either side of the portal
    y0,y1=(-.2,-.05);b.face('Pale band','pale',[(a,-.2,0),(d,-.02,0),(d,-.02,.946),(a,-.2,.946)] if s>0 else [(a,-.02,0),(d,-.2,0),(d,-.2,.946),(a,-.02,.946)])
# ---- recessed bays and the wide shutter ----
for a,d in((7.1,8.5),(12.45,13.82)):
    b.box('Recessed bays','dark',a,d,.9,1.0,.95,3.1);b.box('Recessed bays','paneldark',a,a+.03,0,.9,.95,3.1);b.box('Recessed bays','paneldark',d-.03,d,0,.9,.95,3.1);b.box('Recessed bays','joint',a,d,0,.9,3.08,3.1)
b.box('Wide shutter','joint',14.5,20.2,.3,.36,.95,3.32)
for i in range(24):z=.97+i*.0985;b.face('Wide shutter','shutter',[(14.52,.24,z),(20.18,.24,z),(20.18,.29,z+.088),(14.52,.29,z+.088)]);b.face('Wide shutter','joint',[(14.52,.29,z+.088),(20.18,.29,z+.088),(20.18,.24,z+.0985),(14.52,.24,z+.0985)])
b.box('Wide shutter','paneldark',17.1,17.2,.18,.24,.95,3.32)
for a in(14.5,20.17):b.box('Wide shutter','paneldark',a,a+.03,0,.3,.95,3.32)
b.box('Wide shutter','paneldark',14.5,20.2,0,.3,3.29,3.32)
# ---- entrance portal: ribbed surround standing 2.4 m forward ----
p='Ribbed portal';X0,X1,PT,Y=8.54,12.41,6.44,-2.4
b.box(p,'ribdark',X0+.03,X0+.3,Y+.04,.1,G,PT-.03);b.box(p,'ribdark',X1-.3,X1-.03,Y+.04,.1,G,PT-.03);b.box(p,'ribdark',X0+.03,X1-.03,Y+.04,.1,PT-.3,PT-.03)
n=int((PT-G)/.092)
for i in range(n):
    z=G+i*.092
    for a,d in((X0,X0+.32),(X1-.32,X1)):b.box(p,'rib',a,d,Y,.1,z,z+.05,'b')
for i in range(int((X1-X0-.6)/.092)):x=X0+.33+i*.092;b.box(p,'rib',x,x+.05,Y,.1,PT-.32,PT,'b')
b.box(p,'panel',X0+.32,X1-.32,.0,.06,3.0,PT-.3);b.panels(p,'panel',[X0+.32,9.93,11.05,X1-.32],[3.2,4.35,PT-.32],0,.03)
b.box(p,'paneldark',X0+.32,X0+.36,Y+.1,0,G,PT-.32);b.box(p,'paneldark',X1-.36,X1-.32,Y+.1,0,G,PT-.32)
for i in range(11):z=2.0+i*.085;b.box(p,'bronze',X0+.36,X1-.36,-.05,.02,z,z+.055)
b.box(p,'inner',X0+.36,X1-.36,1.6,1.7,-.05,2.0);b.box(p,'joint',X0+.36,X1-.36,-.03,1.6,1.95,2.0)
for x in(9.19,10.03):b.box(p,'dark',x,x+.46,1.5,1.6,.92,1.88);b.box(p,'joint',x-.05,x+.51,1.53,1.61,.87,1.93)
b.glazing(p,'joint','glass',X0+.36,X1-.36,G,-.08,1.4,4,[-.55]);b.box(p,'light',9.6,11.3,.8,.9,-.15,-.12);b.box(p,'dark',X0+.36,X1-.36,5,5.1,G,0)
b.panels('Dark cladding','panel',[8.5,9.93,11.05,12.45],[6.42,7.6,TOP],0,.03,.012);b.box('Structure','joint',8.4,12.6,.0,.08,6.3,TOP,'b')
k='Glass canopy';cx0,cx1=8.8,12.18;cz=lambda y:3.23+(y+1.66)*(3.23-2.95)/(-1.66+4.8)      # rises towards the wall
def beam(xa,xb,y0,y1,h=.13):
    A=[(xa,y0,cz(y0)-h),(xb,y0,cz(y0)-h),(xb,y0,cz(y0)),(xa,y0,cz(y0))];B=[(x,y1,z+cz(y1)-cz(y0)) for x,_,z in A];b.face(k,'white',A);b.face(k,'white',B[::-1])
    for i in range(4):b.face(k,'white',[A[i],B[i],B[(i+1)%4],A[(i+1)%4]])
beam(cx0,cx1,-4.8,-4.7);beam(cx0,cx1,-1.76,-1.66)
for x in(cx0,9.9,11.02,cx1-.07):beam(x,x+.07,-4.7,-.05,.16)
b.face(k,'canopy',[(cx0,-4.7,cz(-4.7)+.01),(cx1,-4.7,cz(-4.7)+.01),(cx1,-.05,cz(-.05)+.01),(cx0,-.05,cz(-.05)+.01)])
for x in(9.94,11.06):b.tube(k,'steel',[(x,-3.77,cz(-3.77)),(x,-.05,4.7)],.018)
# ---- oversailing roof edge ----
e=.6;b.box('Roof edge','pale',-e,W0+.3,-e,SD+.2,TOP,TOP+.06);xs=[-e+1.35*i for i in range(17)]+[W0+.3];b.panels('Roof edge','pale',xs,[TOP+.02,TOP+.62],-e,.03,.014);b.box('Roof edge','joint',-e,W0+.3,-e,-e+.05,TOP,TOP+.64)
b.box('Roof edge','joint',-e,-e+.05,-e,SD+.2,TOP,TOP+.64);b.panels('Roof edge','pale',[1.8*i-e for i in range(15)]+[SD+.2],[TOP+.02,TOP+.62],-e,.03,.014,SM);b.box('Roof edge','paneldark',-e-.05,W0+.35,-e-.05,SD+.25,TOP+.62,TOP+.78);b.box('Roof edge','concrete',-e,0,-e,SD,TOP-.02,TOP);b.box('Roof edge','concrete',0,W0,-e,0,TOP-.02,TOP)
# ---- open parking level and services ----
u='Parking level';b.box(u,'dark',.1,W0,7,7.1,G-1.2,0);b.box(u,'concrete',0,W0,.0,7,-.08,0)
for x in(.2,6.9,13.7,17.3,20.8):b.box(u,'concrete',x,x+.4,.3,.75,G-.2,0)
for y in(5,10,15,20,24.6):b.box(u,'concrete',.15,.55,y,y+.45,G-2.6,0)
b.box(u,'dark',.6,.7,.8,SD,G-2.6,0);b.box(u,'concrete',W0-.2,W0,0,7,G,0);b.glazing(u,'joint','glass',.9,6.8,G,-.1,2.2,4);b.glazing(u,'joint','glass',14.2,20.6,G,-.1,2.2,4)
for a,d in((1.5,6.3),(13.2,20.6)):
    for z in(-1.15,-.72):b.tube(u,'steel',[(a,-.35,z),(d,-.35,z)],.028)
    for i in range(int((d-a)/1.6)+1):b.tube(u,'steel',[(a+i*1.6,-.35,G),(a+i*1.6,-.35,-.7)],.028)
b.box(u,'red',2.3,3.3,-.42,-.4,-1.02,-.82)
for y,z in((2.2,-1.3),(3.6,-1.25)):b.box(u,'pale',-.3,0,y,y+.6,z,z+.55)
b.box('Side lean-to','tin',-1.6,0,8,19,-.75,-.7);b.tube('Side lean-to','steel',[(-1.5,8,-.75),(-1.5,8,G-1.5)],.03);b.tube('Side lean-to','steel',[(-1.5,14,-.75),(-1.5,14,G-2)],.03)
b.box('Services wing','grey',-.1,6,SD,SD+9,-2,6.9);
for i in range(3):b.box('Services wing','concrete',-.9,0,SD+.5,SD+4,.6+i*2.1,.75+i*2.1);b.box('Services wing','dark',-.12,-.1,SD+1,SD+2.4,1+i*2.1,2.2+i*2.1)
for y in(SD+.6,SD+1.1):b.tube('Services wing','steel',[(-.2,y,-1.5),(-.2,y,7.4)],.06)
# pylon board, boundary wall and forecourt
k='Pylon board';b.box(k,'pale',-1.89,-1.67,.8,2.38,-.78,1.61);b.box(k,'joint',-1.83,-1.73,.79,.8,-.76,1.59)
b.face(k,'duralife',[(-1.9,2.32,-.72),(-1.9,.86,-.72),(-1.9,.86,1.55),(-1.9,2.32,1.55)],[(0,0),(1,0),(1,1),(0,1)]);b.face(k,'duralife',[(-1.66,.86,-.72),(-1.66,2.32,-.72),(-1.66,2.32,1.55),(-1.66,.86,1.55)],[(0,0),(1,0),(1,1),(0,1)]);b.box(k,'steel',-1.82,-1.74,1.5,1.58,G-.4,-.78)
for (y0,z0),(y1,z1) in zip([(-6.5,G+.12),(-2.2,G+.62),(9,G+.62)],[(-2.2,G+.62),(9,G+.62),(16,G+.62)]):
    for x in(-3.9,-3.68):b.face('Boundary wall','concrete',[(x,y1,G-1.4),(x,y0,G-1.4),(x,y0,z0),(x,y1,z1)] if x<-3.8 else [(x,y0,G-1.4),(x,y1,G-1.4),(x,y1,z1),(x,y0,z0)])
    b.face('Boundary wall','concrete',[(-3.9,y0,z0),(-3.68,y0,z0),(-3.68,y1,z1),(-3.9,y1,z1)])
b.box('Boundary wall','concrete',-3.9,-3.68,-6.52,-6.5,G-1.4,G+.12)
b.box('Forecourt','pave',-3.5,W0,-9,-.0,G-.15,G);b.box('Forecourt','pave',-16,-3.9,-9,8,G-.75,G-.6)
# The neighbouring showroom with the timber-look fold, which closes the view on the left
q='Timber-look neighbour';N0,N1,yn=-13.17,-4.93,10;fx=-8.93
b.box(q,'render',N0+.3,N1,yn+.2,yn+23,G-.6,8.7,'f');b.prism(q,'render',[(N0+.4,G-.6),(N1,G-.6),(N1,8.75),(fx,9.01),(N0,9.18),(N0,1.2)],yn,yn+.2)
b.face(q,'wood',[(N0,yn-.1,1.35),(fx,yn-.1,4.22),(fx,yn-.1,9.01),(N0,yn-.1,9.18)]);b.face(q,'render',[(N0,yn-.1,1.35),(N0,yn,1.35),(fx,yn,4.22),(fx,yn-.1,4.22)])
b.box(q,'stair',-7.13,-5.86,yn-.03,yn,.36,6.27);b.box(q,'joint',-7.19,-7.13,yn-.05,yn,.36,6.27)
for z in(1.3,2.75,4.15):b.box(q,'glass',-7.12,-5.87,yn-.036,yn-.03,z,z+.5)
b.box(q,'joint',-12.62,-9.16,yn-.02,yn,-1.95,.66)
for i in range(26):z=-1.95+i*.1;b.box(q,'shutter',-12.58,-9.2,yn-.06,yn-.02,z,z+.085)
b.face(q,'render',[(-8.9,yn-1.0,-1.9),(-5.2,yn-1.0,-1.9),(-5.86,yn-.02,.3),(-7.13,yn-.02,.3)]);b.face(q,'render',[(-8.9,yn-1.0,-1.9),(-7.13,yn-.02,.3),(-8.9,yn,-1.9)]);b.face(q,'render',[(-5.2,yn-1.0,-1.9),(-5.2,yn,-1.9),(-5.86,yn-.02,.3)])
for a_,d_,z_,e_ in((X0,X0+.32,G,PT),(X1-.32,X1,G,PT),(X0,X1,PT-.32,PT)):b.distant('Structure','rib',a_,d_,Y,.1,z_,e_)
b.farskip={('Timber-look neighbour','shutter')}
b.far={'Structure','Dark cladding','Dark cladding side','Triple white frame','Front sign','Side sign','Pale band','Recessed bays','Roof edge','Glass canopy','Parking level','Services wing','Timber-look neighbour'}
b.pole(-2.62,-5.65,-2.15,4.53)
b.finish(G)
