"""Baby World, Juice Mahal and Kasaragod Cycle Company: one concrete building on MG Road.
References: cycle-1, -2, -3 (Mapillary, Anjasasok, 30 May 2022). OSM way 1064908747.
z = 0 is the underside of the red Cycle Company board, x = 0 the left end of the long concrete band. Sides, rear and the inside of the courtyard are guesses."""
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from arch import *
b=Building('cycle','Baby World, Juice Mahal and Kasaragod Cycle Company','cycle');G=-7.35
b.mat('conc',0x8f918b,scan='monsoon_concrete',uv=4);b.mat('concdark',0x5c5e59,scan='monsoon_concrete',uv=4,tint=0x9a9c98);b.mat('pale',0xc3c5bd,scan='cream_weathered',uv=4);b.mat('soffit',0x8b8a80,.9);b.mat('rib',0x9b998d,.9);b.mat('moss',0x3f413b,.95);b.mat('hole',0x2c3031,.9);b.mat('inwall',0x4c4f4d,.9)
b.mat('red',0x74231f,.55);b.mat('redd',0x571c1a,.6);b.mat('redboard',0xb2333d,.4);b.mat('joint',0x6b1f27,.7);b.mat('white',0xd4d6d2,.5);b.mat('groove',0xc9b9b4,.7);b.mat('gold',0xa8874a,.5,.3);b.mat('goldd',0x76602f,.6,.2);b.mat('grey',0x8b8f8f,.5);b.mat('yellowp',0xd8cd97,.5);b.mat('black',0x17181a,.5)
b.mat('cream',0xcfcdbb,.5);b.mat('cap',0x2e3236,.5);b.mat('glass',0x35454a,.05,.1,alpha=.38);b.mat('dglass',0x232c31,.06,.15,alpha=.72);b.mat('blind',0xa9b9b8,.7);b.mat('blindd',0x7d9090,.7);b.mat('frame',0xc4c8c8,.4,.3);b.mat('iron',0x6e2622,.5,.3);b.mat('steel',0xa9aeb0,.35,.7);b.mat('col',0xc2c2b8,.7);b.mat('colyel',0xa88347,.7);b.mat('capital',0xb5b4a8,.8)
b.mat('step',0x6e6a61,.9);b.mat('stepd',0x45433e,.95);b.mat('shop',0x5b5349,.7,emit=.05);b.mat('light',0xfff2d8,.5,emit=3);b.mat('screen',0x3f7fd0,.4,emit=1.2);b.mat('day',0xcfe0e6,.6,emit=.8);b.mat('brick',0x7f3f3c,scan='red_brickface',uv=1.6,tint=0xc9b4b0);b.mat('tyre',0x18191b,.9);b.mat('chrome',0x9da2a4,.3,.8);b.mat('pave',0x77706a,scan='forecourt',uv=2.4);b.mat('wood',0x5a3b26,.7);b.mat('cord',0xc9cbc0,.6);b.mat('carton',0x9a7a55,.85)
TOY=[0x2f8f8a,0xd9dfe0,0x3f79b5,0xc9568c,0xd98a3a,0x74a84a,0x7b5aa0,0xc23c3c]
for i,c in enumerate(TOY):b.mat(f't{i}',c,.55)
for i,c in enumerate((0x8f332d,0xa86c28,0x456b39,0x31577f,0x6b3f70,0x32706a)):b.mat(f'l{i}',c,.4)
for k in('dental','babypic','ccc','juice','firefox','hero','oval','city','water','card','post','poster1','poster2','frame','brick'):b.sign('p'+k,f'sign_cycle_{k}.png')
U=[(0,0),(1,0),(1,1),(0,1)];W2=22.8;DP=20.6;FL=-6.1
def q(c,m,x0,x1,z0,z1,y):b.face(c,m,[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],U)
def rail(c,m,pts,h,n,r=.022,mid=True):
    """Straight railing between two points at foot level: top rail, middle rail and uprights."""
    (x0,y0,z0),(x1,y1,z1)=pts;b.tube(c,m,[(x0,y0,z0+h),(x1,y1,z1+h)],r,6)
    if mid:b.tube(c,m,[(x0,y0,z0+h*.5),(x1,y1,z1+h*.5)],r*.6,5)
    for i in range(n+1):t=i/n;x,y,z=x0+(x1-x0)*t,y0+(y1-y0)*t,z0+(z1-z0)*t;b.tube(c,m,[(x,y,z),(x,y,z+h)],r*(1 if i in(0,n) else .55),5)
# ---- long concrete band and slab ----
c='Concrete band'
prof=[(6.2,6.46,1.16),(6.46,6.6,1.0),(6.6,7.78,.86),(7.78,8.2,1.02),(8.2,8.84,1.28),(8.84,12.44,1.46)]
for a,d,t in prof:b.box(c,'conc',a,d,0,.16,-.16,t);b.box(c,'moss',a-.01,d+.01,-.03,.2,t,t+.05)
b.box(c,'conc',.0,6.2,0,.16,-.3,1.16);b.box(c,'moss',0,6.2,-.02,.2,1.16,1.21);b.box(c,'conc',12.44,15.2,0,.16,-.16,1.3);b.box(c,'red',14.0,15.25,-.03,.0,-.18,.3);b.box(c,'conc',15.1,W2,.05,.2,-.1,1.5)
b.box(c,'soffit',0,W2,.1,DP,-.12,.0);b.box(c,'conc',0,.16,.16,DP,-.3,1.16,'f');b.box(c,'conc',W2-.16,W2,.2,DP,-.12,1.3,'f')
b.face(c,'conc',[(.0,0,-.3),(.0,.6,-.95),(6.2,.6,-.95),(6.2,0,-.3)]);b.box(c,'soffit',.0,6.2,.6,1.0,-1.0,-.12)
for x in(1.2,2.9,4.6,6.0):b.box(c,'conc',x,x+.16,.3,.9,-.95,-.3)
# coffered ceiling over the courtyard
for i in range(8):x=5.9+i*1.3;b.box('Coffered ceiling','rib',x,x+.2,.2,11.5,-.62,-.12,'t')
for j in range(9):y=.9+j*1.25;b.box('Coffered ceiling','rib',5.9,16.6,y,y+.18,-.6,-.12,'t')
b.box('Coffered ceiling','goldd',12.6,16.8,.16,.9,-.55,-.12)
# ---- top floor, set back and symmetrical ----
c='Top floor';Y=7.65
b.box(c,'pale',.7,20.0,Y+.35,DP,0,3.5,'f');b.box(c,'pale',.7,20.0,Y+.3,Y+.5,0,3.5)
def wall(x0,x1,z0,z1,y=Y+.3,m='pale'):b.box(c,m,x0,x1,y,y+.2,z0,z1)
wall(.7,1.05,3.5,5.9);wall(2.65,3.7,3.5,5.9);wall(5.1,5.5,3.5,5.9);wall(1.05,2.65,5.1,5.9);wall(3.7,5.1,5.1,5.9)
wall(6.7,13.6,3.5,3.95);wall(9.77,10.65,3.95,6.0,Y+.22);wall(6.7,9.77,5.05,6.1,Y+.45);wall(10.65,13.6,5.0,6.1,Y+.45)
wall(14.9,17.3,3.5,6.2);wall(18.82,20.0,3.5,6.2);wall(17.3,18.82,3.5,3.95);wall(17.3,18.82,5.58,6.2)
b.box(c,'hole',.9,19.8,Y+3.2,Y+3.3,3.4,6.2);b.box(c,'inwall',.9,19.8,Y+.5,DP-.2,3.4,3.46);b.box(c,'inwall',.7,20,Y+.4,DP,6.2,6.35)
for a,d in((5.4,6.72),(13.56,14.92)):b.box(c,'conc',a,d,Y-.35,Y+.35,0,6.4);b.box(c,'pale',d-.42 if a<9 else a,d if a<9 else a+.22,Y-.36,Y-.34,3.4,6.3)
b.box(c,'concdark',13.9,14.8,Y-.37,Y-.352,2,6.3)
for a,d in((.55,.95),(19.85,20.2)):b.box(c,'concdark',a,d,Y-.2,Y+.4,0,6.3)
b.box(c,'pale',.9,.96,Y+.5,DP,0,6.2);b.box(c,'pale',19.75,19.95,Y+.5,DP,0,6.2);b.box(c,'pale',.9,19.9,DP-.2,DP,0,6.2)
# pierced screen seen through the left opening
for i in range(10):
    for j in range(9):
        if (i+j)%2:b.box('Pierced screen','white',.97,1.02,Y+.6+i*.26,Y+.84+i*.26,3.5+j*.18,3.67+j*.18)
c='Stepped parapet'
P=[(.55,1.35,6.82),(1.35,2.0,6.64),(2.0,3.1,6.76),(3.1,4.3,6.93),(4.3,5.5,7.1),(5.5,6.76,7.42),(6.76,8.04,7.57),(8.04,8.6,7.66),(8.6,9.24,7.74),(9.24,11.2,7.84),(11.2,12.42,7.7),(12.42,13.7,7.6),(13.7,14.96,7.46),(14.96,16.27,7.22),(16.27,17.47,6.96),(17.47,18.7,6.78),(18.7,19.42,6.66),(19.42,20.15,6.9)]
for i,(a,d,t) in enumerate(P):
    lo=5.96+.42*min(1,max(0,(a-.5)/4.6)) if a<5.5 else 6.36 if a<16 else 6.3
    b.box(c,'conc',a,d,Y-.42,Y-.22,lo,t);b.box(c,'moss',a-.02,d+.02,Y-.46,Y-.18,t,t+.05)
    b.box(c,'soffit',a,d,Y-.3,Y+.5,lo,lo+.08)
# concrete brackets at each end
for x0,x1 in((-.36,.6),(20.1,20.95)):
    b.box(c,'concdark',x0,x1,Y-.3,Y+1.2,5.78,5.96)
    a,d=(x0,x1) if x0<5 else (x1,x0);b.prism(c,'concdark',[(a,5.78),(d,5.02),(d,5.2),(a+(.12 if x0<5 else -.12),5.8)][::1 if x0<5 else -1],Y-.3,Y+.0,True)
b.box('Water tank','conc',13.5,14.8,.35,1.65,0,1.0);n=24
for (r0,z0),(r1,z1) in zip(((.95,.0),(1.0,.1),(1.0,.55),(.97,.6),(1.0,.65),(1.0,1.15),(.85,1.45),(.35,1.6),(.3,1.72)),((1.0,.1),(1.0,.55),(.97,.6),(1.0,.65),(1.0,1.15),(.85,1.45),(.35,1.6),(.3,1.72),(.0,1.74))):
    for i in range(n):
        A,B=i*2*math.pi/n,(i+1)*2*math.pi/n;f=lambda r,t,z:(14.15+.69*r*math.cos(t),1.0+.69*r*math.sin(t),z*.8+1.0);pts=[f(r0,A,z0),f(r0,B,z0),f(r1,B,z1),f(r1,A,z1)];b.face('Water tank','white',pts if r1>0 else pts[:3])
# ---- dental clinic floor ----
c='Dental clinic';b.box(c,'grey',.12,6.16,-.12,.0,-.28,1.2);q('Dental board','pdental',.14,6.14,-.27,1.19,-.125)
for a,d in((.34,1.2),(4.98,5.66)):
    b.box(c,'red',a,d,-.25,.6,-2.9,-.85)
    for z in(-1.02,-1.6,-2.2,-2.72):b.box(c,'groove',a-.005,d+.005,-.256,.3,z,z+.03)
b.box(c,'gold',1.2,4.98,-.32,.1,-1.14,-.86)
for i in range(6):b.box(c,'goldd',1.2,4.98,-.33,-.32,-1.12+i*.045,-1.1+i*.045)
b.box(c,'gold',1.2,1.26,-.24,-.1,-2.9,-1.14);b.box(c,'gold',4.92,4.98,-.24,-.1,-2.9,-1.14)
random.seed(5);x=1.28
while x<4.88:
    w=random.uniform(.07,.12);b.box(c,'blindd' if random.random()<.25 else 'blind',x,min(x+w,4.9),.04+random.uniform(0,.03),.09,-2.88,-1.15);x+=w+.012
b.glazing(c,'frame','glass',1.26,4.92,-2.9,-1.14,-.2,[2.2],[],.05,.06)
# clinic emblem on the glass: a tooth and two letters
x0,z0=2.86,-2.0
for s_ in(0,):
    T=[(0,.36),(.09,.44),(.2,.38),(.31,.44),(.4,.36),(.37,.14),(.3,-.05),(.25,.12),(.2,.16),(.15,.12),(.1,-.05),(.03,.14)]
    for (a,e),(f_,g) in zip(T,T[1:]+T[:1]):b.tube('Clinic emblem','inwall',[(x0+a,-.23,z0+e),(x0+f_,-.23,z0+g)],.028,6)
b.ring('Clinic emblem','inwall',x0+.6,z0+.12,.09,.05,-.25,-.21,24);b.box('Clinic emblem','inwall',x0+.7,x0+.75,-.25,-.21,z0,z0+.4);b.ring('Clinic emblem','inwall',x0+.98,z0+.13,.1,.05,-.25,-.21,24,.8,5.5)
b.tube('Clinic drain pipe','white',[(6.1,-.06,.3),(5.48,-.34,-2.82)],.05,10);b.box('Clinic drain pipe','moss',6.05,7.05,-.02,.0,-.15,.2)
# ---- Baby World ----
c='Baby World board';b.box(c,'cream',-.3,5.53,-.55,-.2,-3.84,-2.92);b.box(c,'cap',-.36,5.72,-.62,.3,-2.92,-2.8);q('Baby World print','pbabypic',-.12,.72,-3.72,-3.08,-.555);b.box('Baby World print','black',4.3,5.32,-.6,-.55,-3.7,-3.02);q('Baby World print','pccc',4.32,5.3,-3.69,-3.03,-.61)
L=[('B',.98,1.3,.62,1),('a',1.33,1.56,.4,2),('b',1.61,1.86,.62,4),('y',1.9,2.17,.42,3),('W',2.4,2.92,.6,0),('o',2.96,3.22,.4,3),('r',3.27,3.44,.4,5),('l',3.5,3.6,.62,1),('d',3.66,3.93,.62,4)]
for ch,a,d,h,k in L:z=-3.66 if ch!='y' else -3.8;b.text('Baby World letters',f'l{k}',ch,a,d,z,z+h+(.14 if ch=='y' else 0),-.555,.06,'MarkerFelt.ttc',index=1,bold=.012)
c='Baby World shop'
for a,d in((.24,1.16),(4.9,5.66)):b.box(c,'red',a,d,-.2,.6,FL,-3.84)
b.box(c,'redd',1.16,4.9,-.12,.2,-4.0,-3.84);b.glazing(c,'frame','dglass',1.16,4.9,FL,-4.0,-.05,[2.6,3.7],[],.045,.06)
b.box(c,'shop',1.1,5.0,5,5.1,FL,-3.84);b.box(c,'inwall',1.1,1.16,.1,5,FL,-3.84);b.box(c,'inwall',4.9,4.96,.1,5,FL,-3.84);b.box(c,'inwall',1.1,5,.1,5,-3.95,-3.9);b.box(c,'step',.2,5.7,-1.0,5,FL-.1,FL)
for x in(1.9,3.0,4.1):
    for y in(1.2,2.8):b.box('Shop lights','light',x-.3,x+.3,y,y+.06,-3.98,-3.95)
random.seed(11)
for y,z1 in((4.6,-4.3),(3.0,-4.7),(1.6,-5.0)):
    for i in range(12):
        x=1.3+i*.3
        for z in np.arange(FL+.05,z1,.42):
            if random.random()<.85:b.box('Shop stock',f't{random.randrange(8)}',x,x+random.uniform(.18,.27),y-.25,y,z,z+random.uniform(.22,.38))
for x in(1.6,1.95,2.5,3.9,4.3,4.6):b.box('Hanging toys',f't{random.randrange(8)}',x,x+.22,.5,.65,-4.75+random.uniform(-.1,.1),-4.2)
q('Pillar pictures','pframe',5.0,5.56,-5.08,-4.3,-.215);b.box('Pillar pictures','wood',4.96,5.6,-.21,-.2,-5.12,-4.26);q('Pillar pictures','pposter1',.42,.98,-4.7,-4.25,-.21)
b.box('Shop stock','t0',4.95,5.2,-.4,-.21,FL,-5.3)
# stock standing on the top step: nappy packs, pink chair, prams, plastic chairs
for x,cs in((3.42,(1,1,1,1)),(3.92,(0,0,0,0)),(4.42,(2,1,0)),(4.86,(6,1,6,1,6)),(5.16,(2,1,2,1))):
    for i,k in enumerate(cs):b.box('Nappy packs',f't{k}',x,x+.44 if x<4.8 else x+.27,-.75,-.4,FL+i*.21,FL+.19+i*.21);b.box('Nappy packs','t1' if k!=1 else 't2',x+.12,x+.3 if x<4.8 else x+.2,-.756,-.75,FL+.05+i*.21,FL+.14+i*.21)
for x,k in((1.75,5),(2.25,3),(5.72,3),(6.1,2)):
    c='Prams and chairs';b.box(c,f't{k}',x,x+.38,-.62,-.55,FL+.45,FL+.95);b.box(c,f't{k}',x,x+.38,-.95,-.55,FL+.38,FL+.46)
    for u in(.03,.35):b.tube(c,'steel',[(x+u,-.95,FL+.05),(x+u,-.55,FL+1.0)],.014,6);b.tube(c,'steel',[(x+u,-.5,FL+.05),(x+u,-.9,FL+.5)],.012,6);b.ring(c,'tyre',x+u,FL+.08,.05,.03,-.98,-.92,10);b.ring(c,'tyre',x+u,FL+.08,.05,.03,-.52,-.46,10)
for i in range(3):b.box('Prams and chairs','t4',.1+i*.24,.28+i*.24,-1.0,-.8,FL,FL+.38)
b.box('Prams and chairs','t3',2.9-1.0,2.3,-1.35,-1.05,FL-.25,FL+.2)
for i,(x,z) in enumerate(((3.05,0),(3.62,0),(3.05,1),(3.62,1))):b.box('Cartons','carton',x,x+.53,-2.15,-1.75,FL-.98+z*.38,FL-.98+.36+z*.38)
# red steps, wider towards the street, and the grey steps beside them
c='Red steps';N=6;H=(FL-.02-G)/N
for i in range(N):z=FL-.02-i*H;y=-1.0-i*.28;b.box(c,'red',.26-i*.05,5.2,y-.3,y+.05,z-H,z-H+.0+H*.98);b.box(c,'redd',.24-i*.05,5.21,y-.315,y-.3,z-.05,z-.03)
b.box(c,'red',.22,5.2,-1.0,-.2,G,FL-.02);pass
c='Grey steps'
for i in range(N+1):z=FL-.05-i*H*.86;y=-.9-i*.3;b.box(c,'step',5.22,6.95,y-.32,y+.05,z-.07,z);b.box(c,'stepd',5.24,6.93,y-.28,.4,G-.2,z-.07)
b.box(c,'step',5.22,6.95,-.9,1.5,FL-.12,FL-.05)
# ---- balcony box and Juice Mahal ----
c='Balcony';b.box(c,'white',5.7,7.42,.8,.95,-3.82,-3.16);b.box(c,'white',5.7,7.42,.95,3,-3.82,-3.7);b.box(c,'step',5.7,7.42,.8,8,-3.16,-3.1)
rail(c,'steel',((5.8,1.0,-3.1),(7.3,1.0,-3.1)),.7,8,.016);b.box(c,'white',6.45,6.75,1.3,1.5,-3.1,-2.1)
for i in range(7):b.box(c,'inwall',6.48,6.72,1.29,1.3,-3.0+i*.12,-2.95+i*.12)
b.box(c,'redd',6.85,7.1,1.4,1.6,-3.1,-2.3);b.box(c,'inwall',5.66,5.72,.6,8,-3.1,-.3)
c='Juice Mahal board';b.box(c,'yellowp',7.44,14.66,1.03,1.12,-4.18,-3.24);q(c,'pjuice',7.45,14.65,-4.17,-3.25,1.02)
for z in(-3.24,-4.18):b.tube(c,'steel',[(7.44,1.1,z),(14.66,1.1,z)],.025,6)
def column(x,y,m):
    c='Columns';b.tube(c,m,[(x,y,-9.0),(x,y,-.75)],.205,20)
    for r,z0,z1 in((.24,-.8,-.72),(.22,-.72,-.62),(.27,-.62,-.5),(.31,-.5,-.38),(.29,-.38,-.3),(.34,-.3,-.12)):
        b.tube(c,'capital',[(x,y,z0),(x,y,z1)],r,20);P=[(x+r*math.cos(t*math.pi/10),y+r*math.sin(t*math.pi/10)) for t in range(20)];b.face(c,'capital',[(u,v,z0) for u,v in P][::-1]);b.face(c,'capital',[(u,v,z1) for u,v in P])
for y in(1.5,3.6,5.3,7.0):column(7.7,y,'col');column(14.28,y,'colyel')
for y in(3.6,5.3):b.tube('Columns','col',[(14.28,y,-9),(14.28,y,-6.0)],.212,20)
c='Courtyard';YB=11.5
b.box(c,'inwall',5.6,16.6,YB,YB+.2,-9.0,-.1);b.box(c,'inwall',5.5,5.7,1,YB,-9,-3.8);b.box(c,'stepd',5.6,16.6,.3,YB,G-.05,G);b.box(c,'inwall',16.4,16.6,1.2,YB,-9,-.1);b.box(c,'step',7.9,14.2,6.4,YB,-6.2,-6.05);b.box(c,'inwall',7.9,14.2,6.5,6.7,-9,-6.2);b.box(c,'soffit',5.7,16.4,7.6,YB,-3.7,-3.55)
b.glazing(c,'inwall','dglass',8.2,13.9,-6.05,-3.75,8.6,6,[-4.4],.09,.1);b.box(c,'hole',8.2,13.9,9.4,9.5,-6.05,-3.7);b.box(c,'screen',10.55,11.25,8.4,8.45,-5.1,-4.6);b.box(c,'black',10.5,11.3,8.45,8.5,-5.15,-4.55)
for x,z,w,h in((9.3,-2.9,1.0,.55),(11.2,-2.65,.6,.3),(12.2,-2.65,.7,.3),(13.3,-3.2,.4,.6)):b.box(c,'day',x,x+w,YB-.06,YB-.02,z,z+h)
rail(c,'steel',((7.9,6.5,-6.05),(14.2,6.5,-6.05)),.8,14,.018)
b.box(c,'wood',9.2,10.1,3.0,3.5,-9,-8.0);b.box(c,'black',9.6,9.62,2.95,3.0,-8.9,-8.1)
b.tube(c,'steel',[(11.05,-.1,1.0),(11.05,-.35,-1.9)],.03,6);b.box(c,'inwall',10.75,11.35,-.6,-.2,-2.15,-1.9);b.tube(c,'steel',[(11.05,-.1,1.4),(11.05,-.6,1.0),(11.3,-.6,.6)],.02,5)
def tilted(c,m,p0,p1,z0,z1,back='white'):
    (x0,y0),(x1,y1)=p0,p1;b.face(c,m,[(x0,y0,z0),(x1,y1,z0),(x1,y1,z1),(x0,y0,z1)],U);b.face(c,back,[(x1,y1+.04,z0),(x0,y0+.04,z0),(x0,y0+.04,z1),(x1,y1+.04,z1)])
tilted('Driving school board','pcity',(7.5,.75),(8.55,3.3),-7.1,-5.95)
tilted('Water advertisement','pwater',(12.55,2.0),(15.05,.55),-6.35,-5.3);tilted('Menu card','pcard',(8.75,4.4),(9.95,4.4),-7.2,-6.2)
# ---- Kasaragod Cycle Company ----
c='Cycle Company board'
for a,d in zip((15.2,16.45,18.0,19.27,20.53,21.75),(16.45,18.0,19.27,20.53,21.75,22.82)):b.box(c,'redboard',a+.008,d-.008,-.16,-.08,.0,1.68)
b.box(c,'joint',15.2,22.82,-.08,.05,.0,1.68);b.box(c,'black',15.08,15.2,-.15,.05,.02,1.5);b.box(c,'white',22.82,23.05,-.2,.0,.55,1.45);b.box(c,'yellowp',12.46,15.06,-.12,-.03,.36,1.44);b.box(c,'black',13.3,15.06,-.1,-.02,.24,.36)
n=40;cx,cz=16.02,1.03
b.prism('Cycle emblem','black',[(cx+.68*math.cos(i*2*math.pi/n),cz+.38*math.sin(i*2*math.pi/n)) for i in range(n)],-.2,-.16)
for x in(cx-.28,cx+.3):b.ring('Cycle emblem','white',x,cz-.06,.13,.05,-.24,-.2,28,.7,5.6)
for p in([(-.16,.12),(.14,.12)],[(-.2,-.1),(-.12,.14)],[(-.2,-.1),(.08,-.1)],[(.08,-.1),(.16,.16)]):b.tube('Cycle emblem','l1',[(cx+x,-.22,cz+z) for x,z in p],.018,6)
b.tube('Cycle emblem','white',[(cx+.3,-.22,cz-.06),(cx+.18,-.22,cz+.24),(cx+.34,-.22,cz+.26)],.018,6)
f='Avenir Next.ttc';y=-.165
b.text('Cycle letters','white','KASARAGOD',18.05,21.82,.95,1.38,y,.07,f,index=2,spacing=1.1)
b.text('Cycle letters','white','CYCLE COMPANY',17.4,22.58,.28,.84,y,.09,'Supplemental/Futura.ttc',index=4,bold=.01)
b.text('Cycle letters','white','www.ksdcycle.com',15.45,17.0,.24,.4,y,.01,f,index=2)
c='Cycle shop';y0=.75
b.box(c,'red',16.76,22.48,y0,y0+.5,-.8,-.12);b.box(c,'red',16.76,17.46,y0,y0+.5,-6.0,-.8);b.box(c,'red',21.45,22.48,y0,y0+.5,-6.0,-.8);b.box(c,'red',17.46,21.45,y0,y0+.5,-3.6,-2.2);b.box(c,'white',15.3,22.6,.0,.7,-.2,-.1);b.box(c,'red',22.3,22.5,y0+.5,DP,-6,-.12)
b.glazing(c,'white','dglass',17.44,21.46,-2.3,-.8,y0-.04,2,[],.09,.12);b.box(c,'hole',17.4,21.5,y0+1.4,y0+1.5,-2.3,-.8);b.box(c,'steel',17.4,21.5,y0-.02,y0+.05,-.86,-.78)
b.box(c,'goldd',16.9,22.4,y0-.7,y0,-3.72,-3.5);b.glazing(c,'steel','dglass',17.46,21.45,-5.9,-3.72,y0+.05,[20.2],[],.07,.1);b.box(c,'shop',17.4,21.5,y0+4,y0+4.1,-6,-3.6);b.box(c,'step',16.6,22.5,-.2,y0+4,-6.1,-6.0);b.box(c,'inwall',17.4,21.5,y0+.3,y0+4,-3.7,-3.6)
for x in(16.9,):
    for z in(-1.05,-2.0):b.box(c,'black',x+.1,x+.2,y0-.03,y0,z-.18,z+.1)
q('Cycle posters','pposter1',21.62,22.42,-1.14,-.3,y0-.02);q('Cycle posters','pposter2',21.62,22.42,-2.1,-1.28,y0-.02);b.box('Cycle posters','white',19.75,21.1,y0+.02,y0+.05,-4.75,-4.0)
for x in(18.3,18.5,18.7,20.8):b.box('Shop lights','light',x,x+.06,y0+1.4,y0+1.46,-4.0,-3.95)
c='Side opening';b.box(c,'hole',14.9,16.76,3.4,3.5,-6,-.6);b.box(c,'red',14.75,16.5,2.2,2.35,-3.65,-3.2);rail(c,'iron',((14.8,2.2,-3.2),(16.7,2.2,-3.2)),.85,8,.018)
c='Sports boards'
b.box(c,'black',14.46,17.33,-1.75,-1.6,-3.31,-2.33);q(c,'pfirefox',14.47,17.32,-3.3,-2.34,-1.755);b.box(c,'redd',17.34,23.37,-1.75,-1.6,-3.29,-2.31);q(c,'phero',17.35,23.36,-3.28,-2.32,-1.755)
for x in(15,17,19,21,22.8):b.tube(c,'steel',[(x,-1.62,-2.5),(x,.7,-2.3)],.02,6);b.tube(c,'steel',[(x,-1.62,-3.2),(x,.7,-3.3)],.02,6)
# strings of small lamps
random.seed(4)
for i in range(22):
    x=15.45+i*.33;e=-2.25 if i%3 else -2.0;P=[(x+.02*math.sin(k),-.05,-.14-(abs(e)-.14)*k/6) for k in range(7)];b.tube('Lamp strings','cord',P,.006,3)
    for k in range(1,7):b.box('Lamp strings','cord',x-.014,x+.014,-.065,-.035,-.14-(abs(e)-.14)*k/6,-.11-(abs(e)-.14)*k/6)
for i in range(16):x=14.9+i*.45;b.tube('Lamp strings','cord',[(x,.1,-3.75),(x+.02,.1,-5.2+.5*random.random())],.006,3)
# terrace of rough brick, railing, steps
c='Brick terrace';b.box(c,'brick',16.25,22.56,-.3,.0,G-.3,-6.02);b.box(c,'brick',22.3,22.56,0,3,G-.3,-6.02);b.box(c,'step',16.2,22.6,-.34,.8,-6.04,-5.98);rail('Terrace railing','iron',((16.3,-.25,-5.98),(22.5,-.25,-5.98)),.62,6,.03,False);q('Terrace lettering','pbrick',18.4,20.3,-7.05,-6.35,-.306)
c='Cycle shop steps';N=8;H=(6.0+G)/N
for i in range(N):z=-6.0+i*H;yy=.6-i*.29;b.box(c,'step',13.95-.0*i,16.15,yy-.3,yy+.04,z-.06,z);b.box(c,'stepd',13.97,16.13,yy-.27,1.2,G-.4,z-.06)
b.box(c,'step',13.95,16.6,.6,2.6,-6.06,-6.0)
for x in(13.95,16.15):
    rail('Stair railing','iron',((x,.6,-6.0),(x,-1.7,G)),.85,7,.026);rail('Stair railing','iron',((x,.6,-6.0),(x,2.2,-6.0)),.85,3,.026)
def bicycle(c,x,y,z,k,ang=0,s=1.):
    """A shop bicycle standing side-on, turned by ang about its middle."""
    ca,sa=math.cos(ang)*s,math.sin(ang)*s;M=lambda a,o,h:(x+a*ca-o*sa,y+a*sa+o*ca,z+h*s);m=f'l{k}'
    for a in(-.5,.5):
        R=[(a+.31*math.cos(t*math.pi/7),.32+.31*math.sin(t*math.pi/7)) for t in range(15)];b.tube(c,'tyre',[M(p,0,h) for p,h in R],.022*s,5)
        for t in range(6):b.tube(c,'chrome',[M(a,0,.32),M(a+.3*math.cos(t*math.pi/3),0,.32+.3*math.sin(t*math.pi/3))],.004,3)
    for P in([(-.5,.32),(-.18,.72),(.33,.76),(-.05,.32),(-.5,.32)],[(-.05,.32),(-.2,.86)],[(.5,.32),(.36,.72),(.32,.92)]):b.tube(c,m,[M(a,0,h) for a,h in P],.019*s,6)
    b.tube(c,'black',[M(.32,-.25,.95),M(.32,.25,.95)],.015*s,6);b.box(c,'black',-.32,-.1,-.06,.06,.86,.92,'',M);b.tube(c,'black',[M(-.05,-.12,.22),M(-.05,.12,.42)],.012,5)
random.seed(9)
for i in range(11):bicycle('Bicycles outside',16.5+i*.47+(.4 if i>5 else 0),-.95+random.uniform(-.05,.05),G,random.randrange(6),1.25+random.uniform(-.12,.12),.86)
for i in range(12):bicycle('Bicycles on the terrace',16.55+i*.5,.28,-5.98,random.randrange(6),1.35+random.uniform(-.1,.1),.62)
bicycle('Bicycles outside',17.05,.35,-4.65,2,.35,.72);bicycle('Bicycles outside',21.9,.45,-4.6,3,-.25,.75);bicycle('Bicycles outside',14.55,.9,-5.95,3,.2,.75)
# hanging sign by the kerb, side-on to the road
c='Kerb sign';x,yy=15.14,-6.9;b.box(c,'black',x-.05,x+.05,yy-.55,yy+.55,-4.65,-2.2)
for s_,xx in((-1,x-.06),(1,x+.06)):P=[(xx,yy+.54,-4.6),(xx,yy-.54,-4.6),(xx,yy-.54,-2.25),(xx,yy+.54,-2.25)];b.face(c,'ppost',P if s_<0 else [(xx,yy-.54,-4.6),(xx,yy+.54,-4.6),(xx,yy+.54,-2.25),(xx,yy-.54,-2.25)],U)
b.tube(c,'steel',[(x,yy,G),(x,yy,-4.6)],.04,8)
# ---- body behind (not photographed) ----
b.box('Rear body','pale',.1,5.6,5.1,DP,-9,-.1);b.box('Rear body','pale',5.6,16.5,YB+.2,DP,-9,-.1);b.box('Rear body','pale',16.6,22.4,5.2,DP,-9,-.1);b.box('Rear body','pale',.1,.3,.6,5.2,-9,-1)
b.box('Forecourt','pave',-3,W2+2,-6,.3,G-.1,G)
b.distant('Baby World shop','shop',1.16,4.9,.3,.4,FL,-4.0)
b.farskip={('Shop stock','*'),('Hanging toys','*'),('Lamp strings','*'),('Terrace railing','*'),('Stair railing','*'),('Bicycles outside','*'),('Bicycles on the terrace','*'),('Pierced screen','*'),('Clinic emblem','*'),('Shop lights','*'),('Water tank','*'),('Balcony','steel'),('Courtyard','steel'),('Side opening','iron'),('Prams and chairs','*'),('Coffered ceiling','rib')}|{('Dental clinic',m) for m in('blind','blindd','goldd','groove')}
b.distant('Bicycles outside','tyre',16.4,21.8,-1.0,-.9,G,G+.5);b.farskip-={('Bicycles outside','*')};b.farskip|={('Bicycles outside',m) for m in['chrome','black']+[f'l{i}' for i in range(6)]}
b.distant('Dental clinic','blind',1.26,4.92,.0,.05,-2.9,-1.14)
b.far={c for c,_ in list(b.parts)+list(b.low)}-{'Forecourt'}
b.finish(G)
