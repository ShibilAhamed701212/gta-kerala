"""The KG2 corner building: a curved wall of blue panels with a timber band, Ruby Driving School up the side road and a row of pharmacies along MG Road.

The front is one line seen from the junction, left to right: 10.85 m of straight wall on the side road, a 70 degree curve of 8.5 m radius, then 17 m of straight wall on MG Road. x runs along that MG Road part (y=0); x=0 is where the two straight walls would meet.
Four overlapping photographs solved together. The side road climbs, so the floor of the Ruby end is about half a metre higher.
Estimated: the back walls, the roof, the stock inside each pharmacy, and the wall past the open right-hand corner.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from arch import Building,math,random
from kit import Kit,tau
b=Building('kg2','KG2 corner with Ruby and the pharmacies','kg2');k=Kit(b)
BE=math.radians(70);R=8.5;TT=R*math.tan(BE/2);SL=16.8;LL=SL-TT;AL=R*BE;XE=23.0;DE=LL+AL+XE-TT
dL=lambda s:SL-s
dA=lambda a:LL+AL*(70-a)/70
dX=lambda x:LL+AL+x-TT
def pt(d,o=0):
    """Point at distance d along the wall line and o metres out from it."""
    if d<=LL:s=SL-d;return(-math.cos(BE)*s-math.sin(BE)*o,math.sin(BE)*s-math.cos(BE)*o)
    if d>=LL+AL:return(TT+d-LL-AL,-o)
    a=(LL+AL-d)/R;return(TT-math.sin(a)*(R+o),R-math.cos(a)*(R+o))
W=lambda x,y,z:(*pt(x,-y),z)     # x along the wall, y into the building
_face=b.face;T=None
def face(c,m,p,uv=None):_face(c,m,[T(*q) for q in p] if T else p,uv)
b.face=face;box=b.box;rect=k.rect;streaks=k.streaks;patches=k.patches
_distant=b.distant
def distant(c,m,*a):
    n={x:len(v) for x,v in b.low.items()};_distant(c,m,*a)
    if T:
        L=b.low[(c,m)];i=n.get((c,m),0);L[i:]=[([T(*q) for q in p],u) for p,u in L[i:]]
def bend(d0,d1,step=.75):
    """Stops along d0-d1, close enough together to follow the curve."""
    if T is not W:return[d0,d1]
    q=[d0,d1]+[LL+AL*i/14 for i in range(15) if d0<LL+AL*i/14<d1];return sorted(set(q))
def band(c,m,d0,d1,y0,y1,z0,z1,skip=''):
    """A box that follows the wall round the curve."""
    Q=bend(d0,d1)
    for i,(a,e) in enumerate(zip(Q,Q[1:])):box(c,m,a,e,y0,y1,z0,z1,skip+('l' if i else '')+('r' if i<len(Q)-2 else ''))
def printed(c,key,d0,d1,z0,z1,y,t=.05,frame='steel',tile=None):
    if key not in b.mats:b.sign(key,f'sign_kg2_{key}.png')
    Q=bend(d0,d1);w=tile or(d1-d0)
    if frame:band(c,frame,d0,d1,y,y+t,z0,z1,'f')
    for a,e in zip(Q,Q[1:]):u,v=(a-d0)/w,(e-d0)/w;b.face(c,key,[(a,y,z0),(e,y,z0),(e,y,z1),(a,y,z1)],[(u,0),(v,0),(v,1),(u,1)])
for n,h,r,m in [('dark',0x16181a,.95,0),('inside',0x5c5b56,.9,0),('blue',0x7fb0b4,.35,.15),('blue2',0x76a7ac,.35,.15),('blue3',0x88b8bb,.35,.15),('joint',0x2f4446,.7,0),('steelwhite',0xb9bebd,.45,.3),('steel',0x8a9090,.45,.4),('charcoal',0x33383d,.45,.1),('chardark',0x24282c,.5,.1),('yellow',0xc79a1e,.5,0),('orange',0xc97f22,.5,0),('white',0xd6d8d8,.5,0),
    ('chrome',0xb9c4c4,.25,.6),('letterdark',0x23282a,.5,.1),('designwhite',0xc9cfce,.4,.1),('greensign',0x1f7a63,.55,0),('greendark',0x1f4a34,.6,0),('tinblue',0x4c86b4,.5,.2),('tinwhite',0xb9c6cc,.45,.3),('pipeblue',0x3f7fb0,.5,.2),('concrete2',0x8f8b80,.9,0),('grime',0x3e3a32,.95,0),('stain',0x7d7662,.95,0),('timber',0x4f3a2c,.7,0),('timberlight',0x7a5f48,.7,0),('teal',0x2f8f92,.5,.1),
    ('cream',0xc9b690,.75,0),('curtain',0xb9a884,.8,0),('floor',0x9a958b,.6,0),('ochrewall',0x8a7a58,.9,0),('orangewall',0xb0623c,.8,0),('tinblack',0x2c2f31,.6,.3),('skin',0xc9b8a4,.6,0),('cl0',0x9c3034,.8,0),('cl1',0x355a8a,.8,0),('cl2',0xc0ab36,.8,0),('cl3',0x2f7a50,.8,0),('cl4',0xc65a86,.8,0),('cl5',0xc9c6bb,.8,0),('cl7',0xc06a2c,.8,0),('cl9',0x6fa0ac,.8,0),('board',0x35383a,.8,0)]:b.mat(n,h,r,m)
b.mat('wall',0xc8bfa8,scan='cream_weathered',uv=3.4,tint=0xeae2cf);b.mat('oldwall',0xb7b3a4,scan='monsoon_concrete',uv=2.8,tint=0xf4eee0);b.mat('pave',0x93705f,scan='forecourt',uv=2.4,tint=0xd8a894);b.mat('glass',0x5c6a6a,.06,.05,alpha=.22);b.mat('frost',0x8fa09c,.4,0,alpha=.5);b.mat('lamp',0xf6fbff,emit=2.2)
T=W
# top edge as measured: a little higher at the curve, falling away along MG Road
def top(d):
    P=[(0,11.45),(LL,11.4),(LL+AL*.5,11.68),(LL+AL,11.15),(dX(12.6),10.55),(DE,9.95)]
    for (a,z),(e,w) in zip(P,P[1:]):
        if d<=e:return z+(w-z)*(d-a)/(e-a)
    return P[-1][1]
JR=[dX(x) for x in(6.5,8.1,9.72,11.28,12.81,14.4,15.96,17.53,19.12,20.72,22.2)]+[DE];JA=[dA(a) for a in(66,56.5,46.5,36.7,27,17.2,7.6)];JL=[0]+[dL(s) for s in(14.7,12.8,10.95,9.26,7.5,5.96,5.2)]
G=sorted(set(JL+JA+JR));random.seed(3)
WL,WR=dL(9.26),dX(16.64);ZB=3.88
woodz=lambda d:(5.02 if d<LL else 5.02+.34*min(1,(d-LL)/(AL*.5)) if d<LL+AL*.5 else 5.36-.14*min(1,(d-LL-AL*.5)/8),8.05 if d<LL else min(8.5,8.05+.45*(d-LL)/(AL*.35)) if d<LL+AL else 8.5-.22*min(1,(d-LL-AL)/11))
# ---------- blue panels ----------
c='Blue panels';ROW=[ZB,5.07,6.64,8.23,9.9]
def blue(d0,d1,z0,z1a,z1b,m):
    g=.012;Q=bend(d0+g,d1-g)
    for a,e in zip(Q,Q[1:]):
        f=lambda d:z1a+(z1b-z1a)*(d-d0)/(d1-d0);b.face(c,m,[(a,-.03,z0+g),(e,-.03,z0+g),(e,-.03,f(e)-g),(a,-.03,f(a)-g)])
for a,e in zip(G,G[1:]):
    m=(a+e)/2;zs=[6.65 if e<=WL+.01 else ZB]+[z for z in ROW[1:] if z>(6.7 if e<=WL+.01 else ZB)]
    if WL-.01<=a<dL(5.97):zs=[5.05]+[z for z in ROW[2:]]
    for i,z in enumerate(zs):
        hue=random.choice(('blue','blue2','blue3'));last=i==len(zs)-1;blue(a,e,z,top(a) if last else zs[i+1],top(e) if last else zs[i+1],hue)
Q=bend(0,DE)
for a,e in zip(Q,Q[1:]):b.face('Blue panels back','joint',[(a,0,ZB if a>=dL(6) else 5.0),(e,0,ZB if a>=dL(6) else 5.0),(e,0,top(e)),(a,0,top(a))]);b.face('Coping','steel',[(a,-.06,top(a)),(e,-.06,top(e)),(e,.35,top(e)),(a,.35,top(a))]);b.face('Coping','steel',[(a,-.06,top(a)-.05),(e,-.06,top(e)-.05),(e,-.06,top(e)),(a,-.06,top(a))]);b.face('Blue panels back','oldwall',[(e,.35,8),(a,.35,8),(a,.35,top(a)),(e,.35,top(e))])
b.to='near'
for d in[x+.05 for x in JR if x>dX(6)]+JA[2:]:
    for _ in range(3):x=d+random.uniform(-.1,.1);h=random.uniform(.2,1.1);b.face('Weathering','stain',[(x,-.034,top(d)-.06),(x+.03,-.034,top(d)-h),(x+.05,-.034,top(d)-h*.8),(x+.07,-.034,top(d)-.06)])
    box('Drain spouts','tinblack',d-.03,d+.03,-.18,-.03,top(d)-.34,top(d)-.24)
b.to='both'
# ---------- timber band with the big letters ----------
c='Timber band';b.sign('wood','sign_kg2_wood.png');YW=-.25
Q=[x for x in bend(WL,WR)]
for a,e in zip(Q,Q[1:]):
    (z0,z1),(w0,w1)=woodz(a),woodz(e);u=lambda d,z:((d-WL)/5.2,(z-5)/3.4);b.face(c,'wood',[(a,YW,z0),(e,YW,w0),(e,YW,w1),(a,YW,z1)],[u(a,z0),u(e,w0),u(e,w1),u(a,z1)]);b.face(c,'board',[(a,0,z0),(e,0,w0),(e,YW,w0),(a,YW,z0)]);b.face(c,'board',[(a,YW,z1),(e,YW,w1),(e,0,w1),(a,0,z1)])
z0,z1=woodz(WR);E=dX(18.34);b.face(c,'wood',[(WR,YW,z0),(E,YW,8.28),(WR,YW,8.28)],[((WR-WL)/5.2,(z0-5)/3.4),((E-WL)/5.2,(8.28-5)/3.4),((WR-WL)/5.2,(8.28-5)/3.4)]);b.face(c,'board',[(WR,YW,z0),(WR,0,z0),(E,0,8.28),(E,YW,8.28)]);b.face(c,'board',[(WL,0,5.02),(WL,YW,5.02),(WL,YW,8.05),(WL,0,8.05)]);b.to='near'
for d in(dA(66),dA(40),dA(7.4),dX(11.3),dX(16.05)):box(c,'joint',d-.012,d+.012,YW-.004,YW,woodz(d)[0]+.02,woodz(d)[1]-.02,'b')
for z in(5.98,7.52):band(c,'joint',WL,dX(17.0 if z<7 else 17.9),YW-.004,YW,z-.01,z+.01,'b')
for i in range(150):d=random.uniform(dL(3),dX(17));l=random.uniform(.2,2.3);b.face('Weathering',random.choice(('grime','stain','stain')),[(d,YW-.006,8.24),(d+.02,YW-.006,8.24-l),(d+.05,YW-.006,8.24-l*.7),(d+.07,YW-.006,8.24)])
b.to='both'
IT='Supplemental/Georgia Bold Italic.ttf'
def big(ch,a0,a1,z0,z1):
    d0,d1=dA(a0),dA(a1);b.text('KG2 letters edge','letterdark',ch,d0-.05,d1+.05,z0-.05,z1+.05,YW-.08,.2,IT,M=W,bold=.03) if False else None
    t0=T
    globals()['T']=None
    b.text('KG2 letters edge','letterdark',ch,d0-.05,d1+.05,z0-.05,z1+.05,YW-.1,.18,IT,M=W,bold=.05);b.text('KG2 letters','chrome',ch,d0+.03,d1-.03,z0+.03,z1-.03,YW-.29,.05,IT,M=W,bold=.02);globals()['T']=t0
big('K',48.8,39.2,6.05,7.3);big('G',39.2,31.8,6.15,7.6);big('2',28.2,19.4,6.25,7.55)
b.to='near'
for a0,a1 in((48,40.5),(38.6,33),(27.6,20.8)):
    for i in range(3):band('KG2 letters','letterdark',dA(a0),dA(a1),YW-.36,YW-.34,6.45+i*.09,6.48+i*.09,'b')
b.to='both';T=None;b.text('KG2 design','designwhite','DESIGN',dA(44.8),dA(28.5),5.36,5.86,YW-.02,.07,'HelveticaNeue.ttc',M=W,bold=.02);T=W
# ---------- Ruby Driving School ----------
c='Ruby front';RL,RR,RM=dL(14.0),dL(5.92),dL(9.26);S0=lambda s:.37+(s-5.9)*.052     # floor climbs with the road
b.face(c,'charcoal',[(RL,-.3,2.85),(RR,-.3,3.17),(RR,-.3,4.96),(RM,-.3,5.03),(RM,-.3,6.62),(RL,-.3,6.66)]);b.face(c,'chardark',[(RL,.1,2.85),(RR,.1,3.17),(RR,-.3,3.17),(RL,-.3,2.85)]);b.face(c,'chardark',[(RL,-.3,6.66),(RM,-.3,6.62),(RM,0,6.62),(RL,0,6.66)]);b.face(c,'chardark',[(RR,-.3,3.17),(RR,0,3.17),(RR,0,4.96),(RR,-.3,4.96)]);b.to='near'
for s in(12.55,10.8,9.26,7.6):box(c,'chardark',dL(s)-.01,dL(s)+.01,-.304,-.3,2.95+(12-s)*.03,6.6 if s>9.3 else 4.95,'b')
b.to='both';printed('Ruby sign','ruby',dL(13.4),dL(10.2),3.85,6.05,-.32,.02,None);printed('Ruby slogan','smart',dL(9.42),dL(7.35),3.38,4.5,-.32,.02,None)
c='Ruby figure';F=lambda s:dL(s)
b.tube(c,'white',[(F(7.02),-.36,4.12),(F(7.0),-.36,3.75),(F(7.12),-.36,3.42),(F(7.34),-.36,3.36)],.085,7);b.tube(c,'white',[(F(7.12),-.36,3.42),(F(6.7),-.36,3.38),(F(6.42),-.36,3.24)],.085,7);b.ring(c,'orange',F(6.98),4.42,0,.13,-.4,-.32,16)
c='Yellow frame';box(c,'yellow',dL(15.65),dL(14.95),-.55,.3,.75,6.28);box(c,'yellow',dL(16.75),dL(14.95),-.55,.3,5.55,6.28);b.face(c,'yellow',[(dL(14.95),-.45,2.8),(RL,-.32,2.85),(RL,-.32,6.66),(dL(14.95),-.45,6.28)]);b.face(c,'yellow',[(dL(14.95),-.45,6.28),(RL,-.32,6.66),(RL,.2,6.66),(dL(14.95),.2,6.28)])
c='Ruby figure';b.tube(c,'orange',[(F(14.35),-.5,3.1),(F(14.1),-.5,3.25),(F(13.95),-.5,3.6),(F(14.15),-.5,3.95),(F(14.5),-.5,4.05)],.13,7);b.ring(c,'white',F(13.7),3.42,0,.13,-.55,-.45,14);b.tube(c,'orange',[(F(13.45),-.5,3.45),(F(13.3),-.5,3.55)],.05,6)
c='Ruby glass'
for s0,s1,n in((15.35,10.68,3),(10.34,5.95,3)):
    z=S0((s0+s1)/2)
    for i in range(n):
        a,e=s0+(s1-s0)*i/n,s0+(s1-s0)*(i+1)/n;x0,x1=dL(a),dL(e);b.face(c+' panes','glass',[(x0,0,S0(a)),(x1,0,S0(e)),(x1,0,3.1),(x0,0,2.95)]);box(c,'steel',x1-.02,x1+.02,-.02,.03,S0(e),3.05)
    box(c,'chardark',dL(s1)-.02,dL(s1)+.34,-.12,.2,S0(s1)-.2,3.1)
b.face(c,'chardark',[(dL(15.35),-.05,-.1),(dL(5.9),-.05,-.1),(dL(5.9),-.05,S0(5.9)),(dL(15.35),-.05,S0(15.35))]);b.face(c,'floor',[(dL(15.35),-.05,S0(15.35)),(dL(5.9),-.05,S0(5.9)),(dL(5.9),3.5,S0(5.9)),(dL(15.35),3.5,S0(15.35))]);box(c,'cream',dL(15.35),dL(6),3.4,3.5,.3,3.2);box(c,'inside',dL(15.4),dL(5.9),0,3.5,3.1,3.2);b.to='near'
for i in range(34):x=dL(9.6)+i*.105;b.tube('Ruby curtain','curtain',[(x,.35+.03*(i%2),.55),(x,.35+.03*(i%2),2.95)],.05,5)
for i in range(4):box('Shop lights','lamp',dL(14.5-i*2.2),dL(14.2-i*2.2),1.2,1.4,3.05,3.09)
b.to='both';box(c,'timberlight',dL(14.2),dL(12.4),2.2,2.9,.8,1.55);printed('Ruby stand sign','rubystand',dL(6.9),dL(5.75),.12,.95,-.6,.04)
# ---------- upper frame, dark gap and tin awning ----------
c='Open frame';PS=dL(6.0);band(c,'dark',PS,DE,.6,.7,2.95,3.95);band(c,'inside',PS,DE,.0,.65,3.84,3.88);band(c,'steelwhite',PS,DE,-.05,.01,3.82,3.88);band(c,'steelwhite',PS,DE,-.05,.0,3.36,3.42);b.to='near'
for d in[dA(a) for a in(64,54,44,33.7,24,14.2)]+[x for x in JR if x<DE-.1]+[dX(4.9)]:box(c,'steelwhite',d-.03,d+.03,-.05,0,3.4,3.85)
b.to='both';AW0,AW1=dL(5.3),dX(22.0)
def tin(c,d0,d1,y0,z0,y1,z1,w,ms):
    b.to='near';n=int((d1-d0)/w)
    for i in range(n):
        a=d0+i*(d1-d0)/n;e=d0+(i+1)*(d1-d0)/n;h,g=(.03,-.02) if i%2 else(-.02,.03);m=ms[(i//9)%len(ms)];q=[(a,y0,z0+h),(e,y0,z0+g),(e,y1,z1+g),(a,y1,z1+h)];b.face(c,m,q);b.face(c,m,[(x,y,z-.008) for x,y,z in q[::-1]])
    b.to='far'
    for a,e in zip(bend(d0,d1),bend(d0,d1)[1:]):b.face(c,ms[0],[(a,y0,z0),(e,y0,z0),(e,y1,z1),(a,y1,z1)])
    b.to='both'
tin('Tin awning',dX(4.9),AW1,-1.6,2.87,-.05,3.24,.085,('tinwhite','tinblue','tinblue','tinwhite','tinblue'));tin('Tin awning',AW0,dX(5.1),-1.45,3.02,-.05,3.3,.085,('tinblue','tinblue'))
for d0,d1,z0,z1,o in((dL(5.1),dL(.8)+.6,2.95,3.08,-1.35),(dA(38),dX(4.6),3.04,3.04,-1.5),(dX(4.6),dX(6.0),3.04,2.76,-1.62),(dX(6.0),dX(11.2),2.76,2.9,-1.62)):
    Q=bend(d0,d1);b.tube('Blue pipes','pipeblue',[(a,o,z0+(z1-z0)*(a-d0)/(d1-d0)) for a in Q],.05,7)
b.tube('Blue pipes','timberlight',[(dX(5.7),-1.7,2.62),(dX(7.2),-1.65,3.3)],.035,5)
# ---------- boards ----------
printed('Ruby side board','medl',dA(62.3),dA(43.0),2.56,2.93,-1.0);printed('Ruby Medicals boards','medm',dA(37.1),dA(23.3),2.5,2.96,-1.2);printed('Ruby Medicals boards','medr',dA(23.1),dA(11.0),2.44,2.95,-1.2);printed('Ruby Medicals boards','meds',dX(4.05),dX(4.8),2.4,2.82,-1.2);band('Ruby Medicals boards','greendark',dA(11),dX(4.0),-1.1,-1.06,2.45,2.86)
printed('Jeelani board','jeelani',dX(6.493),dX(9.685),3.14,4.29,-.1,.05,'white')
printed('Ayurvedic board','ayur',dX(11.293),dX(15.088),2.574,2.951,-.4);printed('Ayurvedic board','ayurm',dX(10.1),dX(11.27),2.6,2.95,-.38)
printed('Modern board','modern',dX(16.527),dX(20.417),2.539,2.907,-.4);printed('Modern light board','modern2',dX(20.13),dX(21.85),2.55,2.88,-1.2,.1,'white');printed('Modern red board','modred',dX(18.92),dX(19.68),1.9,2.45,-.9,.03)
b.mat('roomwall',0x9c9588)
# ---------- pharmacies ----------
c='Pharmacy shell';P0=dL(5.85);PE=dX(19.3);band(c,'floor',P0,DE,-1.35,3.2,-.05,.1);band(c,'roomwall',P0,DE,3.1,3.2,.1,3.4);band(c,'inside',P0,PE,-.1,3.2,2.98,3.05)
for d,w,m,y in((dL(5.6),.3,'timber',-.3),(dL(3.4),.12,'steel',-.3),(dL(1.0),.25,'timber',-.3),(dA(48),.3,'ochrewall',-.3),(dA(24),.1,'steel',-.3),(dA(10),.12,'timber',-.3),(dX(4.2),.1,'steel',-.3),(dX(5.4),.25,'timber',-.3),(dX(6.27),.24,'cream',-.3),(dX(9.75),.2,'cream',-.3),(dX(13.5),.4,'timberlight',-.3),(dX(14.8),.3,'timberlight',-.3),(dX(19.13),.4,'ochrewall',-.3)):box(c,m,d-w/2,d+w/2,y,3.1,.1,3.0)
def counter(d0,d1,h,m,key='glasscase',y=-1.0,shelves=True):
    band('Counters',m,d0,d1,y,y+.55,h-.06,h);band('Counters',m,d0,d1,y,y+.5,.1,.2);band('Counters','dark',d0,d1,y+.42,y+.5,.2,h-.06)
    for x in(d0,(d0+d1)/2,d1-.07):box('Counters',m,x,x+.07,y+.004,y+.496,.2,h-.06)
    printed('Counter stock',key,d0+.07,d1-.07,.22,h-.08,y+.3,.02,None)
    Q=bend(d0,d1)
    for a,e in zip(Q,Q[1:]):b.face('Counter glass','glass',[(a,y+.01,.2),(e,y+.01,.2),(e,y+.01,h-.06),(a,y+.01,h-.06)])
counter(dL(3.2),dL(1.2),1.05,'timber');counter(dA(47),dA(31),1.15,'timber');counter(dA(30),dA(12),1.15,'timber');counter(dA(9),dX(4.15),1.12,'timber');counter(dX(4.55),dX(5.88),1.14,'timber');counter(dX(5.95),dX(8.85),1.0,'teal');counter(dX(14.95),dX(16.0),1.04,'white');counter(dX(10.0),dX(13.2),1.0,'steelwhite',y=-.7);counter(dX(16.4),dX(18.8),1.02,'steel',y=-.6)
for i,(d0,d1,key,y) in enumerate(((dL(5.3),dL(3.5),'shelf2',1.6),(dL(3.2),dL(1.2),'shelf1',1.9),(dA(46),dA(25),'shelf1',1.8),(dA(23),dA(11),'shelf2',1.8),(dA(9),dX(4.1),'shelf1',1.8),(dX(4.3),dX(5.25),'shelf2',1.8),(dX(7.0),dX(9.0),'shelf1',1.5),(dX(10.0),dX(13.2),'shelf3',2.6),(dX(15.1),dX(15.9),'shelf1',.9),(dX(16.7),dX(17.85),'shelf1',1.5),(dX(18.0),dX(18.85),'shelf2',1.2))):printed('Medicine shelves',key,d0,d1,.6 if key!='shelf3' else .4,2.6,y,.05,'timber')
b.to='near';c='Hanging stock';random.seed(9)
def pack(d,z,m,y=-.75,w=.24,h=.34):b.prism(c,m,[(d-w/2,z-h),(d+w/2,z-h),(d+w/2*.92,z-.05),(d+w*.2,z),(d-w*.2,z),(d-w/2*.92,z-.05)],y-.05,y+.05,True);b.tube(c,'steel',[(d,y,z),(d,y,2.7)],.006,3)
for x,m in((11.35,'cl4'),(11.6,'cl4'),(11.85,'cl9'),(13.05,'cl9'),(13.3,'cl3'),(13.55,'cl9'),(6.75,'cl3'),(7.0,'cl9'),(9.35,'cl4'),(10.5,'cl5'),(10.8,'cl7')):pack(dX(x),2.42,m)
for i in range(22):pack(dA(46-i*1.7),2.35-random.random()*.12,random.choice(('cl0','cl5','cl9','cl3','cl2','cl1')),-.6,.13,.2)
for i in range(16):d=dX(random.choice((9.72,13.45,14.78)))+random.uniform(-.17,.17);z=random.uniform(.9,2.4);box(c,random.choice(('cl5','cl0','cl2','cl9','white')),d-.07,d+.07,-.47,-.455,z,z+.2)
for d in(dX(9.0),dX(11.9),dX(8.0),dA(20),dA(36)):k.lathe('Bulbs','lamp',d,-.6,[(2.42,.001),(2.45,.05),(2.53,.05),(2.57,.02)],8)
for d in(dA(40),dA(28),dA(16),dX(4.6),dX(7.2),dX(8.3),dX(11),dX(12.4),dX(15.5),dX(17.2),dX(18.3)):box('Shop lights','lamp',d-.3,d+.3,.8,.86,2.92,2.96)
b.to='both';printed('Shop posters','poster',dX(18.98),dX(19.28),1.25,1.8,-.52,.01,None)
# ---------- stocked rooms behind the fronts ----------
import os;sys.path.insert(0,os.path.expanduser("~/hand/wt"));import fill
fill.setup(b)
EDGES=[dL(5.45),dL(3.4),dL(1.0),dA(48),dA(24),dA(10),dX(4.2),dX(5.4),dX(6.27),dX(9.75),dX(13.5),dX(14.8),dX(19.13)]
b.to='near';random.seed(61)
for i,(a,e) in enumerate(zip(EDGES,EDGES[1:])):
    a,e=a+.17,e-.17
    if e-a<.5:continue
    for j in range(6):
        z=.3+j*.42;box('Shelving','shelf',a,e,2.72,3.08,z-.025,z);fill.goods(b,a+.02,e-.02,2.75,3.05,z,.36,kinds=('k5','k9','k8','k2','k9','k5','k6','k1'))
        for s in(a,e-.24):
            box('Shelving','shelf',s,s+.24,.4,2.6,z-.02,z);y=.45
            while y<2.4:w=random.uniform(.16,.34);box('Stock',random.choice(('k5','k9','k5','k9','k8','k2','k6')),s+.02,s+.22,y,y+w-.015,z,z+.36*random.uniform(.5,.9));y+=w
    box('Room','tube',(a+e)/2-.35,(a+e)/2+.35,1.4,1.46,2.9,2.95)
    for q in range(int((e-a)/.28)):
        x=a+.14+q*.28
        if random.random()<.6:fill.goods(b,x-.1,x+.1,-.55,-.5,random.uniform(1.9,2.3),.3)
b.to='both'
# ---------- open right-hand corner ----------
T=None;c='Right corner';box(c,'concrete2',18.9,XE,.0,6,3.42,3.8);box(c,'wall',XE-.12,XE,.0,19,3.8,9.9)
SR=lambda a,o,h:(22.2-o,-a,h)
for key,a0,a1,z0,z1 in(('blade',.0,1.18,5.45,7.88),('fyn',.18,1.05,4.18,5.15)):
    b.sign(key,f'sign_kg2_{key}.png');box('Blade signs','board',22.2,22.42,-a1,-a0,z0,z1);b.face('Blade signs',key,[SR(a0,.014,z0),SR(a1,.014,z0),SR(a1,.014,z1),SR(a0,.014,z1)],[(0,0),(1,0),(1,1),(0,1)]);b.tube('Blade signs','steel',[(22.3,-a1,(z0+z1)/2),(22.3,.05,(z0+z1)/2)],.03,5)
# ---------- roof and old block behind ----------
c='Body';import itertools
PL=[pt(DE*i/40,-.7) for i in range(41)];BK=[(XE-.1,19.5),(3.0,22.0),pt(0,-9)]
for z,m in((9.0,'concrete2'),):b.face(c,m,[(x,y,z) for x,y in PL+BK])
for p,q in zip([PL[-1]]+BK,BK+[PL[0]]):lo=3.9 if p==PL[-1] else 0;b.face(c,'wall',[(*p,lo),(*q,lo),(*q,9.6),(*p,9.6)]);b.face(c,'wall',[(*q,lo),(*p,lo),(*p,9.6),(*q,9.6)])
for z in(3.95,):b.face(c,'inside',[(x,y,z) for x,y in PL+BK][::-1])
T=W;c='Old block';box(c,'oldwall',-4.6,1.4,.8,7,12.0,12.35);box(c,'oldwall',-4.8,5.3,.4,1.0,12.1,13.0);box(c,'white',-4.6,.0,1.4,7,8.3,8.5);box(c,'white',-4.6,.0,1.4,7,4.9,5.1)
for d in(-4.5,-2.4,-.3):box(c,'white',d,d+.35,1.0,1.35,.6,12.0)
box(c,'oldwall',-4.6,0,4.6,4.8,.5,12)
b.to='near'
for i in range(9):b.tube(c,'steel',[(-4.4+i*.5,1.1,8.5),(-4.4+i*.5,1.1,9.4)],.02,4);b.tube(c,'steel',[(-4.4+i*.5,1.1,5.1),(-4.4+i*.5,1.1,6.0)],.02,4)
for z in(9.4,6.0):b.tube(c,'steel',[(-4.5,1.1,z),(-.2,1.1,z)],.025,5)
b.to='both';box('Roof shed','tinblack',dL(12.8),dL(7.2),3.0,6,12.2,13.4);box('Roof shed','wall',dL(8.0),dL(2.6),3.8,8.4,9,13.6);box('Roof shed','orangewall',dL(7.9),dL(5.6),3.74,3.8,12.0,13.6);box('Roof shed','concrete2',dL(8.4),dL(2.0),3.4,8.8,13.6,13.8)
c='Roof letters';b.to='near'
for i in range(5):b.tube(c,'steel',[(dL(9.3),2.75,13.6+i*.37),(dL(4.0),2.75,13.6+i*.37)],.025,4)
for s in(8.9,6.7,4.4):b.tube(c,'steel',[(dL(s),2.8,11.5),(dL(s),2.8,15.2)],.035,5)
b.to='both';T=None
for ch,s0,s1 in(('K',9.9,8.3),('G',8.1,6.6),('2',6.2,5.0)):b.text(c,'chrome',ch,dL(s0-.9),dL(s1-.9),13.7,15.1,2.6,.1,IT,M=W,bold=.02)
b.face('Forecourt','pave',[(*pt(LL,3.2),.02),(*pt(LL+AL*.5,3.2),.02),(*pt(LL+AL,3.2),.02),(XE,-3.2,.02),(XE,0,.02),(TT,0,.02),(*pt(LL+AL*.5),.02),(*pt(LL),.02)])
b.farskip={(x,'*') for x in('Stock','Shelving','Goods','Weathering','Drain spouts','Hanging stock','Bulbs','Shop lights','Ruby curtain')}
b.far={x for x,_ in list(b.parts)+list(b.low)}-{'Forecourt'}
b.finish(0)
