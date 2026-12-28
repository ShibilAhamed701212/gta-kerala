"""Reflex, Golden Trading Company and Powrnami Enterprises: an old single-storey row on MG Road with dry grass growing on its roof.
References: reflex-1, reflex-2 (Mapillary, Anjasasok, 30 May 2022). Open Buildings footprint roof:9847.
z = 0 is the floor of Golden Trading, x = 0 the left edge of its aluminium front, y = 0 the line of the shutters. Scale assumes that front is 2.1 m high.
The board left of REFLEX is cut off by the photograph and stays blank. The far left bay, the last bay on the right, sides and rear are guesses."""
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from arch import *
b=Building('reflex','Reflex, Golden Trading Company and Powrnami','reflex');G=-.38;XL,XR=-6.6,10.7;DP=5.6;EV=-3.3
b.mat('concrete',0x54564f,scan='monsoon_concrete',uv=3,tint=0x8f918a);b.mat('dark',0x141716,.85);b.mat('wall',0x6a6557,.9);b.mat('ochre',0x8a7550,.85);b.mat('floor',0x5f6a68,.8);b.mat('plinth',0x73736a,scan='monsoon_concrete',uv=3)
for i,c in enumerate((0x8a8068,0x6f6854,0x9c9076,0x5b5644)):b.mat(f'straw{i}',c,.95)
b.mat('shutbrown',0x5d5140,.6,.2);b.mat('shutblack',0x22282a,.6,.2);b.mat('shutgrey',0x4a4c49,.6,.2);b.mat('yellow',0xa8842c,.7);b.mat('pier',0x8b8a80,.9);b.mat('pierd',0x3b3a36,.9)
b.mat('alu',0xb3ab91,.4,.3);b.mat('glass',0x4d5e62,.05,.1,alpha=.22);b.mat('counterglass',0x7f918f,.06,.1,alpha=.34);b.mat('maroon',0x5a2f30,.5);b.mat('pinkframe',0x9a5c66,.5);b.mat('frost',0x8a938d,.5);b.mat('brown',0x4a3526,.8);b.mat('light',0xc9d0ce,.5,emit=.7)
b.mat('steel',0x2f2b2a,.7,.4);b.mat('boardback',0xb9c2c2,.8);b.mat('ceil',0xb6b5a8,.75);b.mat('blackbar',0x191b1c,.6);b.mat('white',0xb4b8b4,.5);b.mat('tin',0x8a8a84,.7,.2);b.mat('red',0xa8352c,.5);b.mat('stool',0xb23a30,.45);b.mat('greenbox',0x2c3f37,.6);b.mat('ply',0x9c825e,.8);b.mat('bottle',0xb9c4c6,.15,.1,alpha=.55);b.mat('pave',0x77706a,scan='forecourt',uv=2.4);b.mat('chrome',0xa2a7a8,.3,.8)
for i,c in enumerate((0x4f9cc0,0xc05f7d,0xd2d6d8,0x3f7f93,0xb06a3a)):b.mat(f'g{i}',c,.5)
for k in('reflex','golden','powrnami','banner','goods1','goods2'):b.sign('p'+k,f'sign_reflex_{k}.png')
U=[(0,0),(1,0),(1,1),(0,1)]
def q(c,m,x0,x1,z0,z1,y):b.face(c,m,[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],U)
def bar(c,p0,p1,r=.03,m='steel'):b.tube(c,m,[p0,p1],r,5)
def shutter(c,m,x0,x1,z0,z1,y):
    """Rolling shutter of interlocking curved slats."""
    n=int((z1-z0)/.085)
    for i in range(n):z=z0+i*(z1-z0)/n;h=(z1-z0)/n;b.face(c,m,[(x0,y,z),(x1,y,z),(x1,y-.028,z+h*.5),(x0,y-.028,z+h*.5)]);b.face(c,m,[(x0,y-.028,z+h*.5),(x1,y-.028,z+h*.5),(x1,y,z+h),(x0,y,z+h)])
# ---- roof slab, its broken edge and the grass on it ----
c='Roof slab';b.box(c,'concrete',XL,-.4,-1.6,DP,3.28,3.5);b.box(c,'concrete',-.4,XR,EV+.1,DP,3.28,3.5);
ED=lambda x:-3.43-(x+.64)*.19+.13                       # the left part of the roof edge runs back at the same slant as the board
TZ=lambda x:1.88+2.12*(ED(x)+8.85)/(EV+8.85)
for i in range(6):
    x0=XL+i*(-.42-XL)/6;x1=XL+(i+1)*(-.42-XL)/6
    b.face(c,'concrete',[(x0,ED(x0),2.9),(x1,ED(x1),2.9),(x1,ED(x1),TZ(x1)),(x0,ED(x0),TZ(x0))]);b.face(c,'concrete',[(x0,ED(x0),TZ(x0)),(x1,ED(x1),TZ(x1)),(x1,ED(x1)+.9,TZ(x1)),(x0,ED(x0)+.9,TZ(x0))]);b.face(c,'concrete',[(x0,ED(x0),2.9),(x0,ED(x0)+1.5,2.9),(x1,ED(x1)+1.5,2.9),(x1,ED(x1),2.9)])
b.box(c,'concrete',-.36,.35,EV+.05,EV+.2,2.9,3.9);b.box(c,'concrete',.35,XR,EV+.6,EV+.75,3.2,3.95);b.box(c,'concrete',XL,XL+.15,ED(XL),DP,3.28,3.95);b.box(c,'concrete',XR-.15,XR,EV+.6,DP,3.28,3.95);b.box(c,'concrete',XL,XR,DP-.15,DP,3.28,3.9)
random.seed(21)
def tuft(x,y,z,n,l,fall):
    for _ in range(n):
        a=random.uniform(-.9,.9);h=l*random.uniform(.5,1.1);px,py=x+random.uniform(-.09,.09),y+random.uniform(-.05,.25);w=.006
        P=[(px,py,z),(px+a*h*.35,py-fall*.35*h,z+h*.32*(1-fall*.5)),(px+a*h*.55,py-fall*h*.45,z+h*(.35-fall*1.0))]
        for u,v in zip(P,P[1:]):b.face('Dry roof grass',f'straw{random.randrange(4)}',[(u[0]-w,u[1],u[2]),(u[0]+w,u[1],u[2]),(v[0]+w*.6,v[1],v[2]),(v[0]-w*.6,v[1],v[2])])
for i in range(520):x=random.uniform(XL,-.4);tuft(x,ED(x)+.02,TZ(x)-.05+random.uniform(-.04,.05),6,random.uniform(.25,.5),random.choice((.45,.8,1.0,1.1)))
for i in range(80):tuft(random.uniform(-.36,.4),EV+.08,3.86,6,random.uniform(.2,.42),random.choice((.5,.9,1.1)))
for i in range(110):tuft(random.uniform(5.2,XR),EV+.65,3.95,5,random.uniform(.15,.3),random.choice((.3,.7)))
b.box('Dry roof grass','straw3',-.36,.4,EV+.06,EV+.5,3.86,3.94)
for i in range(16):
    x=random.uniform(XL,-.6);h=random.uniform(.25,.6);b.tube('Dry roof grass','straw3',[(x,ED(x)+.2,TZ(x)),(x+random.uniform(-.2,.2),ED(x)+.15,TZ(x)+h)],.005,3)
# ---- back walls, piers and lintels ----
c='Walls'
b.box(c,'wall',XL,XL+.15,0,DP,G,3.3);b.box(c,'wall',XR-.15,XR,0,DP,G,3.3);b.box(c,'wall',XL,XR,DP-.15,DP,G,3.3);b.box(c,'dark',XL,2.75,3.9,4.0,0,3.2)
for x in(-3.2,-.18,2.86,6.2,9.5):b.box(c,'wall',x-.06,x+.06,.1,4,0,3.3)
b.box(c,'pierd',-.32,-.04,-.05,.2,G,3.25);b.box(c,'pier',2.76,2.96,-.04,.2,G,2.5);b.box(c,'concrete',2.72,6.1,-.06,.2,2.62,3.3);b.box(c,'pier',6.12,6.34,-.02,.25,.25,2.75);b.box(c,'ochre',6.05,XR,-.05,.2,2.86,3.3);b.box(c,'pierd',5.86,6.16,-.12,.1,2.45,2.8)
b.box(c,'pier',9.38,9.62,-.03,.25,G,2.9);b.box(c,'red',9.4,9.58,-.045,-.03,1.72,2.05);b.box(c,'white',9.42,9.56,-.05,-.045,1.76,1.82);b.box(c,'concrete',XL,-.04,-.02,.2,2.98,3.3)
# floors: a raised walk on the left, one step lower at Golden Trading
c='Floors';b.box(c,'floor',XL,-.05,-2.35,4,-.06,.0);b.box(c,'plinth',XL,-.05,-2.3,0,G-.2,-.06);b.box(c,'floor',XL,-3.18,-1.75,4,0,.02);b.box(c,'plinth',-.05,6.2,-1.55,4,G-.2,-.05);b.box(c,'floor',-.05,6.2,-1.6,0,-.07,-.03);b.box(c,'plinth',2.96,6.12,-.35,.1,-.05,.28);b.box(c,'plinth',6.12,XR,-1.2,.1,G-.2,.3)
for i in range(2):b.box(c,'plinth',XL,-3.2,-2.35-.32*(i+1),-2.3,G-.2,-.12-i*.13)
b.ring(c,'dark',-2.7,-.2,0,.045,-2.312,-2.3,12)
# ---- workshop on the left, shutter half up ----
c='Workshop';shutter(c,'shutgrey',XL+.15,-3.46,2.36,2.98,-.02);b.box(c,'shutgrey',XL+.15,-3.46,-.06,.0,2.32,2.38)
b.box(c,'greenbox',-5.36,-4.88,-.1,.45,.06,.8);b.box(c,'tin',-5.4,-4.84,-.14,.5,.8,.84);b.face(c,'white',[(-5.85,-.1,.05),(-5.42,-.1,.05),(-5.38,.12,.84),(-5.8,.12,.84)]);b.box(c,'tin',-5.86,-5.4,.0,.02,.82,.86)
for x,y in((-4.74,-.05),(-4.42,-.05),(-4.74,.25),(-4.42,.25)):b.box(c,'stool',x-.02,x+.02,y-.02,y+.02,.02,.5)
b.box(c,'stool',-4.77,-4.39,-.08,.28,.5,.56);b.box(c,'stool',-4.74,-4.42,-.05,-.03,.2,.24)
for i in range(4):
    b.box(c,'tin',-4.9,-4.0,3.2,3.5,.6+i*.42,.63+i*.42)
    for k in range(4):x=-4.8+k*.2;b.box(c,('white','greenbox','red','tin')[(i+k)%4],x,x+.12,3.2,3.35,.63+i*.42,.83+i*.42)
b.box(c,'white',-3.95,-3.7,.8,1.1,.3,1.15);b.ring(c,'dark',-3.7,.45,.16,.1,.5,.62,16);b.box(c,'tin',-3.95,-3.45,.5,.9,.3,.5);b.box(c,'light',-3.78,-3.66,.3,.36,1.05,1.12)
b.box(c,'yellow',-3.27,-3.02,-.12,.1,.02,2.72);b.box(c,'yellow',-3.2,-3.12,-.15,-.12,.02,2.72);b.box(c,'pierd',-3.02,-2.95,-.1,.1,.0,3.0)
for z,h in((.35,.5),(1.3,.3),(2.1,.2)):b.box(c,'brown',-3.1,-3.04,-.125,-.12,z,z+h)
# ---- Reflex counter ----
c='Reflex shop';shutter(c,'shutbrown',-2.96,-.34,2.36,3.0,-.02)
for x0,x1 in((-2.94,-1.66),(-1.62,-.36)):
    b.box(c,'maroon',x0,x1,-.08,-.02,2.06,2.36);b.box(c,'pinkframe',x0+.03,x1-.03,-.1,-.08,2.1,2.33);b.box(c,'frost',x0+.06,x1-.06,-.108,-.1,2.13,2.3)
b.box(c,'light',-2.4,-1.35,.2,.24,1.98,2.02);b.box(c,'brown',-.95,-.4,.6,.7,.0,2.9);b.box(c,'brown',-2.95,-.4,3.2,3.3,0,2.9);b.box(c,'paper' if 'paper' in b.mats else 'white',-.9,-.74,.58,.6,1.45,1.95);b.box(c,'white',-.68,-.5,.58,.6,1.48,1.95)
k='Glass counter';x0,x1=-2.92,-.72;yf=-.18;b.box(k,'maroon',x0,x1,yf,.4,.0,.06);b.box(k,'maroon',x0,x1,yf,.4,.88,.93)
for x in(x0,(x0+x1)/2-.02,x1-.05):b.box(k,'maroon',x,x+.05,yf,yf+.05,.06,.88)
for z in(.74,):b.box(k,'maroon',x0,x1,yf,yf+.03,z,z+.05)
for z in(.32,.56):b.box(k,'frost',x0+.05,x1-.05,yf+.05,.38,z,z+.02)
b.face(k+' panes','counterglass',[(x0,yf+.02,.06),(x1,yf+.02,.06),(x1,yf+.02,.88),(x0,yf+.02,.88)]);b.box(k,'dark',x0+.05,x1-.05,.36,.38,.06,.88);b.box(k,'brown',-.7,-.36,.0,.1,.05,.9)
for i,(x,z) in enumerate(((-2.0,.34),(-1.6,.58),(-1.2,.58),(-1.0,.34),(-2.5,.34))):b.box(k,f'g{i%5}',x,x+.16,.05,.2,z,z+.12)
P=[(.02,.93),(.13,.95),(.14,1.25),(.1,1.3),(.13,1.33),(.13,1.55),(.05,1.62),(.03,1.72)]
for (r0,z0),(r1,z1) in zip(P,P[1:]):
    for i in range(14):A,B=i*math.pi/7,(i+1)*math.pi/7;b.face(k,'chrome',[(-2.33+r0*math.cos(A),.05+r0*math.sin(A),z0),(-2.33+r0*math.cos(B),.05+r0*math.sin(B),z0),(-2.33+r1*math.cos(B),.05+r1*math.sin(B),z1),(-2.33+r1*math.cos(A),.05+r1*math.sin(A),z1)])
n=16
for (r0,z0),(r1,z1) in zip(((.11,-.0),(.125,.2),(.155,.3)),((.125,.2),(.155,.3),(.17,.3))):
    for i in range(n):A,B=i*2*math.pi/n,(i+1)*2*math.pi/n;b.face('Yellow bucket','yellow',[(-2.88+r0*math.cos(A),-1.95+r0*math.sin(A),z0),(-2.88+r0*math.cos(B),-1.95+r0*math.sin(B),z0),(-2.88+r1*math.cos(B),-1.95+r1*math.sin(B),z1),(-2.88+r1*math.cos(A),-1.95+r1*math.sin(A),z1)])
# ---- hanging board: Reflex ----
c='Reflex board';ry=lambda x:-3.43-(x+.64)*.19
for m_,o_,x_ in(('preflex',0,(-6.3,-.64)),('white',.06,(-.64,-6.3))):b.face(c,m_,[(x_[0],ry(x_[0])+o_,2.67),(x_[1],ry(x_[1])+o_,2.67),(x_[1],ry(x_[1])+o_,3.44),(x_[0],ry(x_[0])+o_,3.44)],U)
for x in(-5.5,-3.6,-1.4):bar(c,(x,ry(x)+.03,3.4),(x,ED(x),3.6),.012)
c='Corrugated awning'
for i in range(12):x=-.66+i*.1;b.face(c,'tin',[(x,-3.2,3.05),(x+.05,-3.2,3.09),(x+.05,-1.6,3.4),(x,-1.6,3.36)]);b.face(c,'tin',[(x+.05,-3.2,3.09),(x+.1,-3.2,3.05),(x+.1,-1.6,3.36),(x+.05,-1.6,3.4)])
# ---- Golden Trading: projecting box, barred ceiling, banner, aluminium front ----
c='Golden board';b.box(c,'tin',-.28,2.4,-3.85,-3.5,3.1,4.24);q(c,'pgolden',-.26,2.385,3.11,4.23,-3.86);b.box(c,'white',-.3,-.27,-3.87,-3.5,3.1,4.24)
c='Golden canopy';b.box(c,'ceil',-.1,2.75,-3.5,-.42,3.14,3.18);b.box(c,'blackbar',-.12,2.77,-3.52,-3.42,3.02,3.14);b.box(c,'blackbar',-.12,2.77,-.5,-.42,3.04,3.14)
for i in range(5):x=-.12+i*.71;b.box(c,'blackbar',x,x+.05,-3.5,-.42,3.08,3.14)
for i in range(1,4):y=-3.5+i*.77;b.box(c,'blackbar',-.1,2.75,y,y+.04,3.09,3.14)
for x,y in((.4,-1),(1.1,-1.3),(1.7,-.9),(2.2,-1.2)):bar(c,(x,y,3.09),(x+.06,y,2.86),.008)
b.face('Golden banner','pbanner',[(-.12,-.38,2.46),(2.85,-.38,2.46),(2.85,-.44,3.05),(-.12,-.44,3.05)],U);b.box('Golden banner','blackbar',-.12,2.85,-.36,-.34,2.46,3.05)
c='Golden front';shutter(c,'shutblack',-.04,2.76,2.12,2.6,.0);b.box(c,'dark',0,2.66,1.6,1.7,0,2.6);b.box(c,'brown',1.2,1.62,1.2,1.3,0,2.1)
A='alu'
for a,d,z0,z1 in((0,.05,0,2.1),(.62,.69,0,2.1),(1.6,1.67,0,2.1),(2.61,2.66,0,2.1),(0,.69,1.76,1.82),(1.6,2.66,1.76,1.82),(0,.69,0,.1),(1.6,2.66,0,.1),(0,2.66,2.05,2.1),(.8,.84,0,2.05)):b.box(c,A,a,d,-.03,.05,z0,z1)
for x0,x1,m in((.05,.62,'pgoods1'),(1.67,2.61,'pgoods2')):
    b.box(c,'dark',x0,x1,.3,.32,.1,1.76);q(c,m,x0,x1,.1,1.76,.14);b.face(c+' panes','glass',[(x0,.01,.1),(x1,.01,.1),(x1,.01,1.76),(x0,.01,1.76)])
    for i in range(3):x=x0+.03+i*(x1-x0-.05)/3;b.box(c,('ply','g4','g2')[i],x,x+(x1-x0-.1)/3,.1,.25,1.83,2.0)
for x in(.03,2.45):b.ring(c,'light',x,2.17,0,.03,-.08,-.04,8)
def rack(x0,x1,y,z,items):
    c='Display racks'
    for x in(x0,x1):
        for yy in(y,y+.42):b.box(c,'blackbar',x-.012,x+.012,yy-.012,yy+.012,z,z+1.15)
    for h in(.32,.72,1.13):b.box(c,'blackbar',x0,x1,y,y+.42,z+h,z+h+.02)
    b.box(c,'ply',x0+.02,x1-.02,y+.02,y+.4,z+.02,z+.31)
    for h in(.34,.74,1.15):
        x=x0+.05
        while x<x1-.12:
            if x<x1-.4 and random.random()<.3:x+=.14;continue
            if x>x1-.36:b.box(c,f'g{random.randrange(3)}',x,min(x+.26,x1),y+.02,y+.3,z+h,z+h+.27);break
            b.tube(c+' bottles','bottle',[(x+.05,y+.14,z+h),(x+.05,y+.14,z+h+.17)],.05,8);b.tube(c+' bottles','bottle',[(x+.05,y+.14,z+h+.17),(x+.05,y+.14,z+h+.2)],.02,6);b.box(c,'white',x+.01,x+.09,y+.1,y+.18,z+h+.2,z+h+.22);x+=.13
rack(-.18,.72,-1.75,-.05,0);rack(2.62,3.85,-1.0,-.05,0)
M=lambda x,y,z:(1.0+x,-1.6+y,.2+z);b.box('Display racks','brown',-.2,.2,-.1,.1,-.22,.3,'',M);b.prism('Display racks','white',[(.8,.22),(1.0,-.0),(1.2,.22),(1.0,.46)],-1.72,-1.705)
b.prism('Display racks','g1',[(.86,.22),(1.0,.06),(1.14,.22),(1.0,.4)],-1.735,-1.72)
# ---- closed shops on the right ----
c='Closed shutters';shutter(c,'shutblack',2.98,6.1,.28,2.62,.02);shutter(c,'shutbrown',6.36,9.36,.3,2.86,.02);shutter(c,'shutbrown',9.64,XR-.15,.3,2.86,.02)
for x0,x1 in((2.98,6.1),(6.36,9.36)):b.box(c,'pierd',x0,x1,-.03,.03,.24,.32)
b.box(c,'light' if 0 else 'white',3.9,4.3,-.12,-.07,2.6,2.66)
c='Powrnami board';b.box(c,'white',2.49,6.15,-3.76,-3.72,2.77,3.79);q(c,'ppowrnami',2.49,6.15,2.77,3.79,-3.77)
for x in(3.0,5.4):b.box(c,'blackbar',x-.03,x+.03,-3.8,-3.7,3.74,3.84);bar(c,(x,-3.74,3.8),(x,-2.7,3.9),.02);bar(c,(x,-3.74,2.8),(x,-2.7,3.3),.02)
# ---- steel frames and the back of the big hoarding ----
c='Hoarding frames'
for x,t in((-2.52,5.42),(-2.2,5.95)):b.box(c,'steel',x-.035,x+.035,-2.04,-1.97,3.5,t)
for x in(-1.36,-.86,.4,1.62,2.1,3.27):bar(c,(x,-2,3.5),(x,-2,8.6),.035)
for z in(4.8,6.08,7.3,8.55):bar(c,(-1.36,-2,z),(3.27,-2,z),.032)
for x in(-.86,.4,1.62,3.0):bar(c,(x-.35,-.7,3.5),(x+.1,-2,6.6),.03);bar(c,(x-.35,-.7,3.5),(x-.35,-.7,4.9),.03)
# the hoarding stands square to the road: its far end is over the back of the roof, its near end over the pavement
HX,HN,HF=4.6,-3.9,3.2;HB,HT=4.35,8.72
b.face('Hoarding sheet','boardback',[(HX,HF,HB),(HX,HN,HB),(HX,HN,HT),(HX,HF,HT)]);b.face('Hoarding sheet','boardback',[(HX+.03,HN,HB),(HX+.03,HF,HB),(HX+.03,HF,HT),(HX+.03,HN,HT)])
for i in range(7):y=HF-.05-i*(HF-HN-.1)/6;bar(c,(HX-.07,y,3.45 if y>-2.6 else HB),(HX-.07,y,HT),.035)
for z in(HB+.05,5.5,6.6,7.7,HT-.05):bar(c,(HX-.1,HF,z),(HX-.1,HN,z),.024)
for i in range(6):
    y=HF-.6-i*1.05;bar(c,(HX-.09,y,7.9),(HX-1.35,y+.15,3.5),.032);bar(c,(HX-.09,y,5.9),(HX-.95,y+.1,4.9),.022);bar(c,(HX-.09,y+.5,4.9),(HX-.09,y-1.0 if y-1>HN else HN,7.4),.02)
b.box(c,'boardback',2.5,4.2,-2.6,-2.56,3.6,4.35);bar(c,(2.5,-2.62,4.0),(4.2,-2.62,4.0),.03)
b.box('Forecourt','pave',XL-1,XR+1,-7,-1,G-.1,G)
for x0,x1 in((XL,-3.5),(-2.96,-.34)):b.distant('Reflex shop','dark',x0,x1,.5,.6,0,2.3)
b.distant('Reflex shop','shutbrown',-2.96,-.34,-.05,0,2.36,3.0);b.distant('Closed shutters','shutblack',2.98,6.1,0,.05,.28,2.62);b.distant('Closed shutters','shutbrown',6.36,XR-.15,0,.05,.3,2.86)
b.farskip={('Dry roof grass',f'straw{i}') for i in(0,2)}|{('Display racks bottles','*'),('Yellow bucket','*'),('Glass counter','chrome'),('Reflex shop','shutbrown'),('Closed shutters','shutbrown'),('Closed shutters','shutblack'),('Workshop','shutgrey')}
for k in(('Reflex shop','shutbrown'),('Closed shutters','shutbrown'),('Closed shutters','shutblack')):b.farskip.discard(k);b.low[k]=[f for f in b.low[k] if len(f[0])==4 and abs(f[0][0][2]-f[0][2][2])>.3]
b.low[('Dry roof grass','straw3')]=b.low[('Dry roof grass','straw3')][:6]+[];b.low.pop(('Dry roof grass','straw1'));b.distant('Dry roof grass','straw1',-3.6,-.42,-3.1,-2.7,3.7,4.02)
b.far={c for c,_ in list(b.parts)+list(b.low)}-{'Forecourt'}
b.finish(G)
