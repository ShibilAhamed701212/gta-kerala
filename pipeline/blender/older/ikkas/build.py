"""Ikkas Bakery, Muthoot, Club-14, Zeenath, the Kallangadi passage and Gents Garage: one weathered block on MG Road.

Road level z=0, main wall face y=0, x=0 at the left edge of Club-14. Sizes come from three photographs solved together.
Estimated because no photograph shows them: the back, depth, roof line above the frame, the right end past Gents Garage, and shop interiors.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from arch import Building,math,random
b=Building('ikkas','Ikkas Bakery to Gents Garage','ikkas');box=b.box;tau=math.tau
XL,XR,D=-8.95,22.2,11.5
for k,h,r,m in [('dark',0x17171a,.95,0),('inside',0x5a5248,.9,0),('black',0x26272a,.7,0),('white',0xd3d6d8,.45,0),('whiteedge',0x9da1a4,.5,0),('red',0xb43a35,.45,0),('letterblack',0x2a2b2e,.5,0),
    ('yellow',0xa87716,.5,0),('yellowedge',0xa06f17,.55,0),('gold',0xc79a35,.5,0),('greyboard',0x9a9896,.5,0),('greyline',0x55524f,.7,0),('maroon',0x5b2328,.6,0),('oval',0x9e2a35,.45,0),('ovaltext',0xe0d8d4,.5,0),
    ('orange',0x8f3524,.5,0),('redfascia',0x5c1f1e,.6,0),('iron',0x3a3431,.7,.2),('rust',0x5e4236,.8,.1),('grime',0x5a4d40,.95,0),('tin',0x4a4a49,.7,.3),('mastic',0x8f8d87,.8,0),('board',0x33383c,.8,0),
    ('skin',0xd9d2c6,.5,0),('floor',0x8b837a,.8,0),('stepstone',0x8a7f74,.9,0),('cream',0xcfc39a,.6,0),('louvre',0x2d3031,.75,0),('sillgrey',0x8b867d,.95,0),('timber',0x6b4a34,.8,0),('bluecrate',0x31549a,.6,0),('redbin',0xb03830,.6,0),
    ('cl0',0x9c2f35,.8,0),('cl1',0xb98a72,.8,0),('cl2',0xc7bd74,.8,0),('cl3',0x6e8d80,.8,0),('cl4',0x8b7f68,.8,0),('cl5',0xb0483c,.8,0),('cl6',0xc98d55,.8,0),('cl7',0x8d8a3a,.8,0),('cl8',0xa8b083,.8,0),('cl9',0x33405a,.8,0),('cl10',0x5b5e63,.8,0),('cl11',0xb9b2a5,.8,0),('cl12',0x3f6f63,.8,0),('cl13',0x743043,.8,0)]:b.mat(k,h,r,m)
b.mat('ochre',0xc9ae86,scan='cream_weathered',uv=3.2,tint=0xdabda2);b.mat('rough',0xa08c72,scan='monsoon_concrete',uv=2.2,tint=0xc9b39c);b.mat('block',0x8d8d8a,scan='brushed_concrete',uv=2.6,tint=0xe2dfd4);b.mat('pave',0x93897b,scan='forecourt',uv=2.4)
b.mat('steel',0xa9aaa8,.35,.7);b.mat('glass',0x39474a,.12,.04,alpha=.26);b.mat('lamp',0xfff0d2,emit=2.2);b.mat('neon',0xf0322f,.4,0,emit=.55);b.mat('led',0xf4f6f6,.4,0,emit=1.5);b.mat('warm',0xe8c77c,.6,0,emit=.55);b.mat('glow',0xb5ab82,.7,0,emit=.22)
b.mat('flake',0xc7b598);b.mat('damp',0xa48f72)
def rect(c,m,x0,x1,z0,z1,y):b.face(c,m,[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)])
def board(c,k,x0,x1,z0,z1,y,t=.05,frame='board'):
    if k not in b.mats:b.sign(k,f'sign_ikkas_{k}.png')
    box(c,frame,x0,x1,y,y+t,z0,z1,'f');b.face(c,k,[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[(0,0),(1,0),(1,1),(0,1)])
def streaks(x0,x1,z,y,n,l,m='grime'):
    b.to='near'
    for _ in range(n):
        x=random.uniform(x0,x1);w=random.uniform(.008,.05);h=random.random()**2*l+.08;b.face('Weathering',m,[(x,y,z),(x+w*.3,y,z-h),(x+w*.6,y,z-h*.93),(x+w,y,z)])
    b.to='both'
def patches(x0,x1,z0,z1,y,n,m,s=.3):
    """Lost plaster and stains: small ragged flecks clustered round a few centres."""
    b.to='near'
    for _ in range(max(2,n//4)):
        cx,cz=random.uniform(x0,x1),random.uniform(z0,z1)
        for _ in range(9):
            x,z=cx+random.gauss(0,s*1.1),cz+random.gauss(0,s*.75)
            if not(x0<x<x1 and z0<z<z1):continue
            r=s*random.uniform(.08,.34);k=random.randint(9,14);q=random.uniform(0,tau);P=[(x+math.cos(q+i*tau/k)*r*random.uniform(.45,1.25),y,z+math.sin(q+i*tau/k)*r*random.uniform(.35,.95)) for i in range(k)]
            if P[1][0]<P[0][0]:pass
            b.face('Weathering',m,[(u,v-.0005*(len(b.parts.get(('Weathering',m),()))%24),w) for u,v,w in P])
    b.to='both'
# ---------- body ----------
box('Body','block',XL,-4.5,.6,D,0,10.6,'b');box('Body','dark',-4.5,.35,8.5,D,0,3.8,'b');box('Body','block',-4.5,.35,.6,D,3.8,10.6,'b');box('Body','block',.35,11.35,4.6,D,0,4.6,'b');box('Body','block',.35,XR,.6,D,4.6,8.85,'b')
box('Body','dark',.35,11.35,4.5,4.6,0,4.6);box('Body','block',15.1,XR,5,D,0,4.6,'b');box('Body','dark',15.1,XR,4.9,5,0,4.6);box('Body','rough',XR-.3,XR,0,.6,0,8.85)
box('Passage','dark',11.35,15.1,D-1,D,0,4.6)
for x in(11.35,14.95):box('Passage','inside',x,x+.16,.0,D-1,0,4.6)
# ---------- weathered upper wall: yellow-ochre with openings ----------
wall='Upper wall'
def wallrow(m,x0,x1,z0,z1,holes,t=.55):
    """Wall face from x0 to x1 with rectangular holes (a,b,c,d) cut right through, with reveals."""
    xs=sorted({x0,x1,*[h[0] for h in holes],*[h[1] for h in holes]})
    for a,e in zip(xs,xs[1:]):
        inside=[h for h in holes if h[0]<=a and h[1]>=e];z=z0
        for h in sorted(inside,key=lambda h:h[2]):
            if h[2]>z:box(wall,m,a,e,0,t,z,h[2],'lrtdb'.replace('t','').replace('d',''))
            z=h[3]
        if z<z1:box(wall,m,a,e,0,t,z,z1,'lrb')
    for a,e,c,d in holes:
        b.face(wall,m,[(a,0,c),(a,t,c),(a,t,d),(a,0,d)][::-1]);b.face(wall,m,[(e,0,c),(e,t,c),(e,t,d),(e,0,d)])
S1=(-3.1,-2.3,5.49,6.95);S2=(-1.58,-.945,4.925,7.01);S3=(-.34,.035,4.89,6.99);HW=(-9.0,-9.0,0,0)
wallrow('ochre',XL,-4.72,3.0,7.72,[(-8.55,-7.5,5.55,6.3)]);wallrow('ochre',-4.72,.1,3.8,7.62,[S1,S2,S3])
box(wall,'ochre',XL,-4.5,.0,.6,2.9,3.0)
O=[(.22,1.1),(2.81,3.68),(3.94,4.77),(6.51,7.4),(7.67,8.55),(10.34,11.24),(11.51,12.42),(14.15,14.89),(15.35,16.16),(17.92,18.79),(19.05,19.9)]
wallrow('ochre',.1,XR,4.55,7.22,[(a,e,5.12,7.22) for a,e in O]);box(wall,'rough',.1,XR,-.02,.55,7.22,8.2,'b')
patches(.1,XR,7.25,8.15,-.024,60,'sillgrey',.3);patches(.1,XR,7.3,8.18,-.026,40,'mastic',.24);streaks(.1,XR,7.25,-.02,80,.5);streaks(XL,.1,7.6,-.006,50,.9)
for a,e in O:
    box('Window recess','sillgrey',a-.02,e+.02,-.05,.55,4.98,5.14);box('Window recess','dark',a,e,.5,.54,5.14,7.22);box('Louvres','louvre',a+.02,a+.06,.42,.5,5.14,7.2);box('Louvres','louvre',e-.06,e-.02,.42,.5,5.14,7.2);box('Louvres','louvre',(a+e)/2-.02,(a+e)/2+.02,.42,.5,5.14,7.2)
    b.to='near'
    for i in range(20):z=5.2+i*.1;b.face('Louvres','louvre',[(a+.06,.49,z+.05),(e-.06,.49,z+.05),(e-.06,.43,z),(a+.06,.43,z)])
    b.to='both';streaks(a-.05,e+.05,4.98,-.052,10,.42)
patches(.1,XR,4.6,5.0,-.004,40,'damp',.34);streaks(.1,XR,7.2,-.006,90,1.6,'damp')
# left end: blind concrete box round a small window, plaster lost in patches
c='Window hood';box(c,'sillgrey',-9.08,-7.75,-.62,-.52,6.95,7.05);
for a,e,f,g in((-9.08,-8.95,5.6,7.0),(-7.9,-7.77,5.6,7.0)):box(c,'whiteedge',a,e,-.62,0,f+.55,g)
box(c,'whiteedge',-9.08,-7.77,-.62,0,6.9,7.02);box(c,'whiteedge',-9.08,-7.77,-.62,0,6.1,6.2);box(c,'dark',-8.95,-7.9,-.02,.02,6.2,6.9);box(c,'sillgrey',-8.6,-7.72,-.02,.03,5.2,6.1)
patches(-7.2,-4.9,5.0,7.3,-.004,46,'flake',.6);patches(-7,-4.8,5,7.2,-.006,16,'damp',.5);streaks(XL+.2,-4.75,7.7,-.008,40,1.3,'damp')
box('Ledge','sillgrey',XL-.35,-4.72,-.75,.1,7.72,7.86);streaks(XL-.3,-4.8,7.74,-.752,40,.18)
box('Blocked window','sillgrey',-4.336,-3.672,-.012,.02,4.945,6.975);patches(-4.25,-3.75,5.1,6.8,-.016,10,'mastic',.16);box('Blocked lower','sillgrey',-3.0,-2.26,-.012,.02,4.79,5.45);patches(-2.95,-2.35,4.85,5.4,-.016,5,'mastic',.14)
def bars(x0,x1,z0,z1,y,nx,nz):
    c='Barred windows';box(c,'dark',x0,x1,.3,.34,z0,z1);b.to='near'
    for i in range(nx+1):x=x0+(x1-x0)*i/nx;b.tube(c,'iron',[(x,y,z0),(x,y,z1)],.011,4)
    for i in range(nz+1):z=z0+(z1-z0)*i/nz;b.tube(c,'iron',[(x0,y,z),(x1,y,z)],.011,4)
    b.to='both'
bars(*S1,-.32,6,6);bars(*S2,.08,5,9);bars(*S3,.08,3,9)
for z in(5.49,6.95):
    for x in(-3.1,-2.3):b.tube('Barred windows','iron',[(x,-.32,z),(x,0,z)],.011,4)
b.prism('Barred windows','rust',[(-3.45,7.0),(-2.0,7.12),(-2.0,7.16),(-3.45,7.04)],-.75,0,True);box('Barred windows','cl9',-1.4,-1.18,.0,.06,5.3,6.1);box('Barred windows','cl11',-1.35,-1.1,-.04,.06,4.95,5.3)
# ---------- unfinished storey above ----------
def blockwall(x0,x1,z0,z1,y=0):
    box('Block storey','block',x0,x1,y,y+.4,z0,z1);b.to='near'
    z=z0+.2
    while z<z1:box('Block joints','greyline',x0,x1,y-.004,y,z-.008,z+.004,'b');z+=.2
    k=0;z=z0
    while z<z1:
        x=x0+(.2 if k%2 else .4)
        while x<x1:rect('Block joints','greyline',x-.005,x+.005,z,min(z+.2,z1),y-.003);x+=.4
        z+=.2;k+=1
    b.to='both'
for a,e in((-8.6,-5.75),(-4.3,-3.35),(-2.5,-1.4),(-.6,.3)):blockwall(a,e,8.0 if a<-5 else 7.75,10.3)
for a,e in((-5.75,-5.5),(-4.6,-4.3),(-3.4,-3.25),(-2.62,-2.5),(-1.45,-1.32),(-.8,-.6),(XL,-8.6)):box('Block storey','block',a,e,-.12,.5,7.7,10.6)
box('Block storey','dark',XL,.4,.4,.5,7.8,10.4);box('Block storey','block',XL-.1,.4,-.15,.6,10.3,10.6);box('Block storey','sillgrey',XL,.1,-.03,.5,7.6,7.76)
box('Rear parapet','block',.3,XR,.9,1.2,8.2,9.3);
for a in(.8,3.0,6.2,9.4,12.6,15.8,19):box('Rear parapet','dark',a,a+.75,.88,.92,8.75,9.6);
box('Rear parapet','block',.3,XR,.85,1.3,9.6,9.8)
for a in(.3,1.55,3.75,6.95,10.15,13.35,16.55,19.75):box('Rear parapet','block',a,a+.45 if a<1 else a+2,.9,1.2,9.2,9.6)
# ---------- posters, bank board ----------
for k,x0,x1,z0,z1 in(('nunu',1.163,2.387,5.285,7.161),('disha',5.011,6.208,5.177,7.013),('hiba',8.763,9.987,5.276,7.1),('beegum',12.628,13.801,5.049,6.856),('child',16.413,17.654,5.122,6.646)):board('Poster '+k,k,x0,x1,z0,z1,-.1,.05)
board('Bank board','canara',5.825,13.41,7.049,8.336,-.36,.14)
for x in(6.4,8.6,10.8,12.9):b.tube('Bank board','iron',[(x,-.22,7.2),(x,0,7.4)],.02,5)
c='Air conditioner';box(c,'whiteedge',2.93,3.42,-.62,-.28,5.24,5.76);b.ring(c,'greyline',3.12,5.5,.0,.16,-.63,-.62,16);b.ring(c,'black',3.12,5.5,.15,.02,-.635,-.62,16);box(c,'iron',2.95,3.4,-.6,0,5.2,5.23);b.tube(c,'whiteedge',[(3.35,-.4,5.7),(3.3,-.1,6.4),(3.0,.1,6.9)],.02,5)
# ---------- Muthoot board and the dark hall under it ----------
board('Muthoot board','muthoot',-3.633,-.28,3.804,4.586,-.12,.1)
box('Hall','timber',-4.5,.35,-.02,.5,3.62,3.8);box('Hall','inside',-4.5,.35,.5,8.5,3.6,3.7);box('Hall','floor',-4.5,.35,-.4,8.5,.0,.14)
for x in(-4.5,.15):box('Hall','inside',x,x+.2,0,8.5,.1,3.62)
b.to='near'
for i in range(9):
    x=-4.1+i*.3;z=2.7-.12*(i%3);b.prism('Hall cloth',f'cl{(13,10,4,10,13,1,10,4,13)[i]}',[(x-.16,z-1.6),(x+.18,z-1.65),(x+.11,z),(x-.09,z)],2.2,2.32,True)
for i in range(3):
    for j in range(4):box('Hall cloth',f'cl{(9,10,5,12,11,3,1,6,13,8,2,4)[i*4+j]}',-2.0+j*.5,-1.62+j*.5,4.5,4.9,.9+i*.62,1.35+i*.62)
for z in(.85,1.47,2.09):box('Hall cloth','timber',-2.1,0,4.5,5,z,z+.04)
b.to='both';box('Hall','lamp',-2.6,-1.5,3.4,3.46,3.52,3.57)
# ---------- Ikkas Bakery: white box fascia on posts ----------
X0,X1,Y0,Y1,Z0,Z1=-10.517,-4.503,-3.652,-.084,3.062,4.704
c='Bakery fascia';box(c,'whiteedge',X0+.03,X1-.03,Y0+.03,Y1,Z0+.02,Z1-.02);J=[X0,-9.75,-8.62,-7.42,-6.3,-5.13,X1];b.panels(c,'white',J,[Z0,Z1],Y0+.035,.035,.03)
side=lambda a,o,h:(X1-o,a,h);b.panels(c,'white',[Y0,-2.75,-1.95,-1.05,Y1],[Z0,Z1],.035,.035,.03,side)
box(c,'whiteedge',X0,X1,Y0,Y1,Z0-.03,Z0+.02);box(c,'whiteedge',X0-.0,X0+.04,Y0,Y1,Z0,Z1)
BR='MarkerFelt.ttc'
b.text('Ikkas','red','\u0131kkas',-8.4,-6.1,3.7,4.27,Y0-.0,.035,BR,bold=.022);b.ring('Ikkas','letterblack',-8.2,4.37,0,.055,Y0-.045,Y0,14)
b.text('Bakery','letterblack','BAKERY',-6.58,-4.88,3.16,3.55,Y0,.05,'HelveticaNeue.ttc',bold=.03);board('Angel','angel',-9.3,-8.52,3.52,4.38,Y0-.012,.012,'white')
b.text('Ikkas side','red','\u0131kkas',-2.92,-1.5,3.72,4.18,.0,.035,BR,M=side,bold=.022);b.tube('Ikkas side','letterblack',[side(-2.8,-.0,4.27),side(-2.8,-.045,4.27)],.05,12);b.text('Bakery side','letterblack','BAKERY',-1.85,-.4,3.2,3.6,.0,.05,'HelveticaNeue.ttc',M=side,bold=.03)
streaks(X0,X1,Z0+.5,Y0-.002,16,.3)
for x,y in((-8.78,Y0+.2),(-6.1,Y0+.2),(-10.4,Y0+.2)):box('Bakery posts','whiteedge',x-.1,x+.1,y-.1,y+.1,0,Z0)
c='Bakery shop';box(c,'floor',XL,-4.5,Y0+.3,.6,0,.12);box(c,'inside',XL,-4.5,.5,.62,.1,3.0)
rect(c,'timber',-8.0,-4.6,2.35,3.05,-.1);board('Bakery light box','drinks',-7.5,-5.1,2.42,2.98,-.16,.06);b.text('Bakery light box','warm','CAFE',-6.5,-5.95,2.55,2.75,-.2,.02,'HelveticaNeue.ttc',bold=.02)
box('Bakery counter','timber',-8.0,-5.0,-.55,-.05,.12,.5);b.glazing('Bakery counter','steel','glass',-8.0,-5.0,.5,1.25,-.5,4,[.85],.03,.03);box('Bakery counter','steel',-8.02,-4.98,-.58,-.02,1.25,1.29)
b.to='near';random.seed(4)
for z in(.55,.9):
    for i in range(18):x=-7.9+i*.16;box('Bakery goods',f'cl{(1,6,2,4,5)[(i*3+int(z*10))%5]}',x,x+.12,-.4,-.15,z,z+.05+.1*random.random())
for k in range(4):
    z=1.35+k*.27;box('Bakery goods','timber',-7.9,-4.7,.18,.45,z-.03,z)
    for i in range(24):x=-7.86+i*.13;h=.1+.1*random.random();box('Bakery goods',f'cl{random.choice((0,1,2,5,6,7,9,11,12))}',x,x+.1,.2,.4,z,z+h)
b.to='both';box('Bakery shop','lamp',-7.2,-6.0,-1.2,-1.12,3.0,3.03);box('Bakery shop','lamp',-5.6,-4.9,-1.2,-1.12,3.0,3.03)
c='Bakery front';b.glazing(c,'steel','glass',-8.75,-7.75,.55,1.75,-2.9,2,[],.03,.45);box(c,'steel',-8.75,-7.75,-2.9,-2.4,.12,.55)
for i in range(4):
    z=.1+i*.3
    for a,e in((-7.55,-7.05),):box(c,'bluecrate',a,e,-3.0,-2.6,z,z+.27)
box(c,'redbin',-8.35,-7.95,-3.35,-3.0,.1,.62);b.prism(c,'cl5',[(-6.98,.15),(-6.42,.15),(-6.42,1.35),(-6.98,1.35)],-3.2,-3.16,True);board(c,'drinks',-6.95,-6.45,.7,1.28,-3.22,.02)
# ---------- awning over Club-14 and Zeenath ----------
YP,ZP=-2.068,4.194;c='Awning';AL,AR=-.557,11.32;b.tube(c,'mastic',[(AL,YP,ZP),(AR,YP,ZP+.02)],.075,10)
for x in(1.4,3.6,5.8,8,10.2):b.ring(c,'greyline',x,ZP,.07,.02,YP-.02,YP+.02,14)
n=int((AR-AL)/.152);prev=None
for i in range(n+1):
    x=AL+i*(AR-AL)/n;h=.022 if i%2 else -.012;q=((x,YP+.05,ZP+.09+h),(x,-.02,4.72+h))
    if prev:b.face(c,'tin',[prev[0],q[0],q[1],prev[1]]);b.face(c,'board',[prev[1],q[1],q[0],prev[0]])
    prev=q
b.to='near';random.seed(11)
for i in range(46):
    x=random.uniform(AL,AR);t=random.random();y=YP+.1+t*1.8;z=ZP+.12+t*.45;b.face('Awning litter',random.choice(('sillgrey','grime','tin','cl9','whiteedge')),[(x,y,z),(x+random.uniform(.1,.5),y+.03,z+.03),(x+random.uniform(.1,.45),y+.15,z+.09),(x-.05,y+.14,z+.06)])
b.to='both'
for x in(-.4,1.2,2.9,4.6,6.3,7.9,9.5,11.0):b.tube(c,'iron',[(x,YP+.05,ZP+.04),(x,0,4.6)],.022,5)
b.tube(c,'iron',[(AL,-1.2,4.36),(AR,-1.2,4.36)],.022,5)
b.tube('Awning posts','whiteedge',[(-.12,YP,.0),(-.12,YP,ZP-.45),(-.5,YP,ZP-.05)],.055,10);b.tube('Awning posts','iron',[(-.5,YP,ZP-.28),(.9,YP+.4,ZP-.28)],.02,5)
for i in range(4):b.tube('Awning posts','iron',[(-.3+i*.33,YP+.05*i,ZP-.28),(-.3+i*.33,YP+.05*i,ZP)],.014,4)
for x in(6.93,7.5,10.3):b.tube('Awning posts','rust',[(x,YP,.0),(x,YP,ZP)],.035,8)
c='Floodlights'
for z in(3.35,2.95):box(c,'black',6.62,6.86,YP-.1,YP+.06,z,z+.17);box(c,'glow',6.64,6.84,YP-.105,YP-.1,z+.02,z+.15)
# ---------- raised shop floor and steps ----------
FL=.52
box('Plinth','stepstone',.2,11.3,-1.42,4.6,0,FL);box('Plinth','stepstone',6.9,11.1,-2.25,-1.4,0,.29);box('Plinth','stepstone',7.2,10.9,-2.72,-2.2,0,.1);streaks(.3,11.2,FL,-1.424,30,.25)
# ---------- Club-14 ----------
YC=-1.145;c='Club fascia';box(c,'yellowedge',.23,7.27,YC+.03,.0,2.87,4.32);b.panels(c,'yellow',[.23,.72,1.95,3.38,4.86,6.25,7.27],[2.87,4.32],YC+.03,.03,.022)
for i in range(30):x=.4+i*.23;box('Club slats','yellowedge',x,x+.03,YC-.05,YC,3.98,4.3)
box('Club band','yellow',.2,7.3,YC-.07,.1,2.78,2.9);b.text('Club letters','neon','CLUB-14',2.475,4.638,3.04,3.65,YC-.02,.07,'Supplemental/Impact.ttf',bold=.012);b.text('Club letters','letterblack','BOYS & GENTS',3.22,4.34,2.9,3.01,YC-.075,.015,'HelveticaNeue.ttc',bold=.015)
b.prism('Club emblem','gold',[(3.3,3.78),(3.55,3.74),(3.62,3.82),(3.82,3.74),(3.96,3.8),(3.7,3.92),(3.5,3.92)],YC-.06,YC);b.ring('Club emblem','neon',3.6,3.98,0,.09,YC-.08,YC-.02,12)
c='Club front';box(c,'yellow',2.86,3.02,YC-.02,.0,FL,2.8);box(c,'yellow',4.42,4.6,YC-.02,.0,FL,2.8);box(c,'yellow',3.0,4.44,YC-.02,.0,2.32,2.8);box(c,'yellowedge',2.95,4.5,YC-.05,YC,2.3,2.36);box(c,'yellow',.2,.36,YC-.02,0,FL,2.8)
b.glazing('Club door','steel','glass',3.02,4.42,FL,2.32,YC+.12,2,[],.04,.05);b.glazing('Club window','steel','glass',.36,2.86,FL,2.8,YC+.06,3,[],.035,.05);b.glazing('Club window','steel','glass',4.6,7.3,FL,2.8,YC+.06,3,[],.035,.05)
for x in(3.66,3.78):b.tube('Club door','steel',[(x,YC+.06,1.2),(x,YC+.06,1.65)],.014,6)
board('Club prices','tickets',.771,2.785,2.107,2.705,YC-.03,.03);board('Club shirt','shirt',4.72,6.12,2.02,2.72,YC-.03,.03);board('Club pant','pant',6.12,7.32,2.02,2.72,YC-.03,.03);board('Big sale','sale',6.66,7.45,.22,2.03,YC-.24,.03)
c='Club blade sign';box(c,'maroon',.42,.68,YC-.42,YC-.02,2.2,4.02);
for i,ch in enumerate('CLUB14'):z=3.72-i*.285;b.text(c,'neon' ,ch,.47,.63,z,z+.22,YC-.42,.03,'Supplemental/Impact.ttf')
def lathe(c,m,x,y,P,n=10):
    for (z,r),(t,s) in zip(P,P[1:]):
        for i in range(n):
            a,e=tau*i/n,tau*(i+1)/n;f=lambda q,h,w:(x+w*math.cos(q),y+.66*w*math.sin(q),h)
            q=[f(a,z,r),f(e,z,r),f(e,t,s),f(a,t,s)]
            if s<1e-4:q=q[:3]
            if r<1e-4:q=[q[0],q[2],q[3]]
            b.face(c,m,q)
def figure(c,x,y,z,hue,trim='skin',veil=None,man=False,s=.92):
    """A shop dummy in shaped clothes: head, neck, torso, sleeves, and either a full skirt with folds or shirt and trousers."""
    L=lambda P:[(z+h*s,r*s) for h,r in P];lathe(c,'skin',x,y,L([(1.5,.055),(1.6,.052),(1.64,.075),(1.74,.095),(1.84,.085),(1.9,.04),(1.905,0)]),9)
    if man:
        lathe(c,hue,x,y,L([(.92,.17),(1.1,.17),(1.35,.2),(1.48,.17),(1.54,.06)]))
        for d in(-1,1):lathe(c,trim,x+.085*d*s,y,L([(.04,.075),(.5,.085),(.95,.1)]),7)
    else:
        lathe(c,hue,x,y,L([(.03,.31),(.3,.25),(.85,.17),(1.08,.12),(1.3,.165),(1.46,.16),(1.53,.06)]),12);lathe(c,trim,x,y,L([(.07,.312),(.11,.302)]),12);lathe(c,trim,x,y,L([(1.05,.132),(1.09,.132)]),10)
        for j in range(-3,4):
            u=j/4;v=math.sqrt(1-u*u);b.tube(c,hue,[(x+.305*u*s,y-.21*v*s,z+.04*s),(x+.15*u*s,y-.115*v*s,z+.95*s)],.012,4)
    for d in(-1,1):b.tube(c,hue,[(x+.16*d*s,y,z+1.42*s),(x+.23*d*s,y-.02,z+1.14*s)],.055*s,6);b.tube(c,'skin',[(x+.23*d*s,y-.02,z+1.14*s),(x+.2*d*s,y-.12,z+.92*s)],.035*s,6)
    if veil:
        for d in(-1,1):b.tube(c,veil,[(x+.02*d,y+.02,z+1.89*s),(x+.11*d*s,y,z+1.76*s),(x+.19*d*s,y-.05,z+1.45*s),(x+.24*d*s,y-.1,z+.8*s)],.05*s,6)
b.to='near';c='Club stock'
for i,(x,h,t) in enumerate(((.7,'cl6','cl9'),(1.12,'cl4','cl10'),(1.5,'cl11','cl9'),(1.9,'cl10','cl4'),(2.28,'cl12','cl9'),(2.62,'cl4','cl10'))):figure(c,x,YC+.45+.12*(i%2),FL,h,t,man=True)
def rail(c,x0,x1,y,z,n,hs,l=.75):
    b.tube(c,'steel',[(x0,y,z),(x1,y,z)],.014,5)
    for i in range(n):
        x=x0+(x1-x0)*(i+.5)/n;m=random.choice(hs);w=(x1-x0)/n*.42;b.prism(c,m,[(x-w,z-l),(x+w,z-l*1.03),(x+w*.9,z-.12),(x+w*.3,z-.03),(x-w*.3,z-.03),(x-w*.9,z-.12)],y-.16,y+.16,True)
random.seed(21);rail('Club rails',3.0,4.4,3.4,1.95,16,('cl9','cl10','cl11','cl0','cl12'));rail('Club rails',4.8,7.0,1.6,1.8,22,('cl9','cl10','cl4','cl0','cl7','cl11'));rail('Club rails',4.8,7.0,2.6,2.5,20,('cl9','cl12','cl11','cl5'));rail('Club rails',.6,2.8,2.4,2.2,20,('cl11','cl3','cl9','cl6'))
b.to='both'
for i in range(5):box('Shop lights','lamp',.7+i*1.45,1.3+i*1.45,.6,.72,2.74,2.78)
box('Club inside','cream',.36,7.27,4.4,4.5,FL,2.8);box('Club inside','greyboard',.3,7.3,-1.0,4.5,2.8,2.86)
# ---------- Zeenath Silks ----------
YZ=-.85;c='Zeenath fascia';box(c,'greyline',7.33,11.05,YZ+.03,0,2.9,4.32);b.panels(c,'greyboard',[7.33,8.22,9.3,10.35,11.05],[2.91,4.3],YZ+.03,.03,.025)
P=[(8.947+1.091*math.cos(a*tau/56),3.52+.52*math.sin(a*tau/56)) for a in range(56)];b.prism('Zeenath oval','oval',P,YZ-.05,YZ)
b.text('Zeenath letters','ovaltext','Zeenath',8.12,9.83,3.33,3.86,YZ-.05,.045,'Supplemental/Impact.ttf',M=lambda x,y,z:(x+(z-3.55)*.22,y,z));b.text('Zeenath letters','ovaltext','Silks',9.22,9.55,3.16,3.29,YZ-.05,.02,'Supplemental/Bodoni 72.ttc')
c='Zeenath end sign';box(c,'greyboard',11.05,11.5,YZ-.32,YZ+.4,2.84,4.36);Q=[(11.27+.13*math.cos(a*tau/30),3.6+.6*math.sin(a*tau/30)) for a in range(30)];b.prism(c,'oval',Q,YZ-.35,YZ-.32)
for i,ch in enumerate('ZEENATH'):z=3.98-i*.13;b.text(c,'letterblack',ch,11.22,11.32,z,z+.1,YZ-.35,.012,'Supplemental/Impact.ttf')
c='Zeenath front';box(c,'maroon',7.3,11.5,YZ-.06,.2,2.78,2.92);box(c,'maroon',7.3,7.46,YZ,.2,FL,2.8);box(c,'greyboard',7.46,8.05,YZ+.02,YZ+.08,2.42,2.78);rect(c,'glow',8.98,11.45,2.3,2.78,YZ+.02);box(c,'maroon',8.6,12.0,YZ-.05,2.6,FL-.1,.68);box(c,'black',11.45,12.0,YZ+.1,3.2,.0,2.84);box(c,'whiteedge',11.6,11.95,YZ+.05,YZ+.1,.72,2.1)
b.glazing('Zeenath window','steel','glass',8.95,11.45,.68,2.3,YZ,2,[],.03,.05);b.glazing('Zeenath door','steel','glass',7.5,8.0,FL,2.75,YZ+.06,1,[],.03,.05)
M2=lambda a,o,h:(11.5-o,a,h);b.glazing('Zeenath side window','steel','glass',YZ+.05,2.4,.68,2.75,.0,2,[],.03,.05,M2)
box('Zeenath inside','cream',7.4,11.4,3.0,3.05,FL,2.8);box('Zeenath inside','timber',7.4,8.9,2.9,2.96,FL,1.4);box('Zeenath inside','inside',8.2,8.55,2.88,2.95,FL,2.5);box('Zeenath inside','greyboard',7.4,11.45,YZ+.1,3.0,2.8,2.86)
b.to='near';c='Zeenath dummies'
for x,y,z,h,t,v in((7.62,-.45,FL,'cl0','cl13',None),(7.98,-.25,FL,'cl1','cl4','cl1'),(8.45,-.1,FL,'cl2','gold',None),(9.38,-.42,.68,'cl3','cl0','cl8'),(9.92,-.4,.68,'cl4','gold','cl4'),(10.42,-.42,.68,'cl5','gold','cl5'),(10.78,-.2,.68,'cl6','cl10','cl6'),(11.1,.2,.68,'cl7','cl10','cl7'),(11.12,.75,.68,'cl8','cl3',None),(11.12,1.3,.68,'cl10','cl8',None)):figure(c,x,y,z,h,t,v,s=.86)
random.seed(5);rail('Zeenath rails',8.7,11.2,2.4,2.35,24,('cl0','cl2','cl6','cl13','cl3','cl8'),1.2)
b.to='both'
for x in(7.9,9.6,10.6):box('Shop lights','lamp',x,x+.35,-.3,-.2,2.76,2.8)
# ---------- passage beside Zeenath ----------
board('Society board','edu',11.816,14.774,4.131,4.748,-.14,.08);box('Passage','mastic',11.4,15.1,-.02,.3,4.55,4.98)
board('Kallangadi board','kall',11.97,15.02,3.17,4.0,-.6,.06);box('Passage','greyline',11.97,15.02,-.58,-.5,2.72,3.1);b.text('Kallangadi lower','grime','COLLECTIONS',12.4,14.5,2.8,3.0,-.6,.01,'Supplemental/Bodoni 72.ttc');box('Passage','inside',11.5,15.05,-.5,8,4.05,4.12);box('Passage','grime',11.5,15.0,-.6,D-1,0,.05)
for y in(1.5,4,6.5):box('Passage','lamp',12.9,13.5,y,y+.08,3.9,3.93)
b.to='near';random.seed(8)
for i in range(4):
    y=1.0+i*1.8;box('Passage shops','warm',14.88,14.95,y,y+1.3,.5,2.3)
    for j in range(5):b.prism('Passage shops',f'cl{random.randrange(14)}',[(14.55+j*.05,.7),(14.75+j*.05,.7),(14.72+j*.05,1.8),(14.58+j*.05,1.8)],y+.1+j*.22,y+.25+j*.22,True)
b.text('Passage shops','warm','KIDS',13.0,13.5,2.7,2.85,6.4,.02,'HelveticaNeue.ttc',bold=.02);b.to='both'
# ---------- stocked rooms behind the fronts ----------
import os;sys.path.insert(0,os.path.expanduser("~/hand/wt"));import fill
fill.setup(b)
b.to='near'
fill.room(b,-4.28,.13,3.0,8.3,.14,3.58,counter=True,tubes=2);fill.hang(b,-4.1,.0,.9,3.0,9,.9)
fill.room(b,11.53,14.93,3.2,7.9,.05,4.0,counter=True,tubes=2);fill.hang(b,11.7,14.7,1.6,2.9,8,1.1)
for y in(.9,2.0):box('Room','tube',-2.6,-1.5,y,y+.05,3.5,3.55);box('Room','tube',12.6,13.8,y,y+.05,3.9,3.95)
b.to='both'
# ---------- Gents Garage ----------
YG=-1.139;GR=21.6;c='Garage fascia';box(c,'redfascia',15.207,GR,YG,.0,2.861,3.97);box(c,'orange',15.207,16.7,YG-.02,YG,3.66,3.9);box(c,'black',15.25,16.5,YG-.03,YG,3.08,3.62);box(c,'orange',15.18,GR+.02,YG-.05,.05,2.78,2.9)
ST='Supplemental/Bodoni 72.ttc'
b.text('Gents letters','led','GENTS',17.48,19.0,3.46,3.8,YG,.05,'Supplemental/Rockwell.ttc',bold=.03);b.text('Garage letters','led','GARAGE',16.73,19.66,3.02,3.42,YG,.05,'Supplemental/Rockwell.ttc',bold=.035)
c='Garage tin';prev=None
for i in range(60):
    x=15.1+i*(GR+.3-15.1)/59;h=.02 if i%2 else -.012;q=((x,YG-.55,4.0+h),(x,0,4.5+h))
    if prev:b.face(c,'tin',[prev[0],q[0],q[1],prev[1]]);b.face(c,'board',[prev[1],q[1],q[0],prev[0]])
    prev=q
FG=.459;box('Garage plinth','stepstone',15.1,GR,YG-.25,5,0,FG);c='Garage frame'
for a,e in((15.2,15.33),(16.98,17.16),(18.86,19.12),(GR-.16,GR)):box(c,'orange',a,e,YG-.03,.05,FG,2.8)
board('Garage sale board','mega',15.34,16.98,2.12,2.76,YG,.03);b.glazing('Garage window','iron','glass',15.33,16.98,FG,2.12,YG+.04,2,[],.03,.05);b.glazing('Garage window','iron','glass',17.16,18.86,FG,2.8,YG+.04,2,[],.03,.05);b.glazing('Garage window','iron','glass',19.12,GR-.16,FG,2.8,YG+.04,2,[],.03,.05)
M3=lambda a,o,h:(GR-o,a,h);box('Garage end','orange',YG,4.8,-.02,.05,FG,2.8,'',M3);board('Garage end board','garageside',GR-.02,GR-.01,3,3.9,-.02) if False else None
box('Garage end','greyboard',YG+.1,1.4,-.06,-.02,2.95,3.9,'',M3);b.text('Garage end','oval','GENTS',YG+.4,1.1,3.45,3.75,-.06,.03,'Supplemental/Rockwell.ttc',M=M3,bold=.03);b.text('Garage end','oval','GARAGE',YG+.3,1.2,3.05,3.35,-.06,.03,'Supplemental/Rockwell.ttc',M=M3,bold=.03)
box('Garage inside','cream',15.3,GR-.1,4.75,4.85,FG,2.8);box('Garage inside','greyboard',15.2,GR,-1.0,4.8,2.82,2.88)
b.to='near';random.seed(31);c='Garage rails'
rail(c,17.2,18.8,1.2,2.35,20,('cl10','cl9','cl11','cl4'),.8);rail(c,17.2,18.8,2.6,1.45,18,('cl9','cl10','cl9','cl12'),.8);rail(c,15.4,16.9,1.0,1.9,14,('cl9','cl12','cl11','cl10'),.8);rail(c,19.2,21.3,1.1,2.3,22,('cl11','cl9','cl4','cl0'),.8);rail(c,19.2,21.3,2.4,1.45,20,('cl9','cl10'),.8)
for x,h,t in((15.75,'cl11','cl9'),(17.4,'cl12','cl9'),(18.15,'cl9','cl9'),(18.6,'cl6','cl10'),(19.6,'cl10','cl9'),(20.6,'cl0','cl9')):figure('Garage dummies',x,-.55,FG,h,t,man=True)
b.to='both'
for x in(17.3,17.9,18.55,19.6,20.6):b.ring('Garage lamps','lamp',x,2.42,0,.06,-.5,-.44,12);b.tube('Garage lamps','black',[(x,-.47,2.48),(x,-.47,2.8)],.008,4)
box('Forecourt','pave',X0-.6,XR,-4.6,-.2,-.06,0)
b.farskip={(k,'*') for k in('Stock','Shelving','Goods','Block joints','Weathering','Louvres','Awning litter','Bakery goods','Club stock','Club rails','Zeenath rails','Garage rails','Garage dummies','Passage shops','Hall cloth','Barred windows','Club slats')}
b.distant('Zeenath dummies','cl5',9.1,11.2,-.4,-.3,.7,2.1);b.distant('Club stock','cl4',.5,2.8,-.7,-.6,.55,2.05);b.distant('Garage rails','cl9',15.4,21.3,1.1,1.2,.6,2.3);b.distant('Louvres','louvre',.2,.21,.4,.41,5,5.1)
for k in('Club stock','Garage rails','Louvres'):b.farskip.discard((k,'*'))
b.far={k for k,_ in list(b.parts)+list(b.low)}-{'Forecourt'}
b.finish(0)
