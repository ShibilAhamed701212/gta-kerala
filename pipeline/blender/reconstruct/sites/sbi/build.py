"""State Bank of India in Kallarackal's building, MG Road. Reference: sbi-1 (Mapillary, Anjasasok, 30 May 2022).
z = 0 is the top of the blue plinth band, x = 0 the left edge of the left corner pilaster. OSM way 802852201.
The front is symmetrical in its masonry, and not in its windows, boards and doors. Sides and rear are not in the photograph."""
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from arch import *
b=Building('sbi',"SBI, Kallarackal's",'sbi');G=-1.0;W2=13.92
b.mat('cream',0xd9d9c6,scan='cream_weathered',uv=4);b.mat('trim',0xc4c3b0,.7);b.mat('aged',0xa9a796,.9);b.mat('moss',0x67685c,.95);b.mat('streak',0x77786e,.95);b.mat('grey',0x9aa3a6,scan='white_plaster',uv=4,tint=0xc9d2d6)
b.mat('blue',0x4a6a94,.55);b.mat('bluedeep',0x2c447a,.5);b.mat('seam',0x6f705f,.9);b.mat('line',0x3e4038,.9);b.mat('pane',0xaeb5b6,.35);b.mat('iron',0x3c4a52,.5,.4);b.mat('glasspanel',0x4a6480,.15,.1)
b.mat('board',0x192759,.4);b.mat('boardedge',0x1a2450,.5);b.mat('red',0x82402f,.5);b.mat('redpanel',0x702429,.45);b.mat('dark',0x101214,.8);b.mat('smoke',0x1d2628,.08,.1,alpha=.72);b.mat('band',0x40382f,.5);b.mat('gold',0xc9b98d,.4,emit=.25)
b.mat('wood',0x35281f,.6);b.mat('steel',0xaeb4b6,.3,.75);b.mat('step',0x8e8b80,.85);b.mat('riser',0x5f5d56,.9);b.mat('white',0xd4d9da,.5);b.mat('conc',0xa5a79d,.85);b.mat('ceil',0x6e716b,.85);b.mat('pave',0x77706a,scan='forecourt',uv=2.4);b.mat('paper',0x9fa3a0,.7);b.mat('atm',0xc7d3da,.4);b.mat('roof',0x8d8c84,.9);b.mat('shade',0x5f635f,.8);b.mat('shadewall',0x4d514f,.85)
for k in('main','side','ecorner','inner','oldboard','poster','banner'):b.sign('p'+k,f'sign_sbi_{k}.png')
U=[(0,0),(1,0),(1,1),(0,1)]
def q(c,m,x0,x1,z0,z1,y):b.face(c,m,[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],U)
class Half:
    """The left half as measured, or its reflection. Extents are reflected, so faces keep the right side out."""
    def __init__(s,right):s.r=right
    def x(s,a):return W2-a if s.r else a
    def box(s,c,m,x0,x1,*a):b.box(c,m,s.x(x0),s.x(x1),*a)
    def poly(s,P):P=[(s.x(x),z) for x,z in P];return P[::-1] if s.r else P
    def prism(s,c,m,P,y0,y1):b.prism(c,m,s.poly(P),y0,y1)
HV=(Half(0),Half(1))
def moulding(h,c,m,x0,x1,z0,z1,y0,y1,left=0,back=.25):
    """A sloping cornice face from (y0,z0) out to (y1,z1), with its return at the free end."""
    a,d=sorted((h.x(x0),h.x(x1)));b.face(c,m,[(a,y0,z0),(d,y0,z0),(d,y1,z1),(a,y1,z1)])
    for x,s in((a,-1),(d,1)):p=[(x,back,z0),(x,y0,z0),(x,y1,z1),(x,back,z1)];b.face(c,m,p[::-1] if s<0 else p)
def line(c,m,pts,w,y,d):
    for (a,e),(f,g) in zip(pts,pts[1:]):
        L=math.hypot(f-a,g-e) or 1;n=(-(g-e)/L*w/2,(f-a)/L*w/2);P=[(a-n[0],e-n[1]),(f-n[0],g-n[1]),(f+n[0],g+n[1]),(a+n[0],e+n[1])];b.prism(c,m,P,y-d,y)
def arc(cx,cz,r,n,a0=0,a1=math.pi):return [(cx+r*math.cos(a0+(a1-a0)*i/n),cz+r*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
# ---- main block, rear hall and the lower strip set back at each end ----
s='Structure';D=9.5
b.box(s,'cream',.0,W2,.35,D,G,6.0,'f');b.box(s,'cream',.02,W2-.02,.3,D,6.0,11.5,'');b.box(s,'roof',-.1,W2+.1,.5,D+.1,11.5,11.62)
b.box(s,'cream',.1,W2-.1,D,35.5,G,6.3,'f');b.box(s,'roof',-.05,W2+.05,D,35.7,6.3,6.45);b.box(s,'cream',.1,8.3,35.5,47.5,G,3.4,'f');b.box(s,'roof',0,8.4,35.5,47.6,3.4,3.52)
for h in HV:
    h.box('Side strip','grey',-.36,.0,.22,3.2,G,7.35)
    for z in(6.0,5.2,4.45,3.75,3.0,2.28,1.55,.85):h.box('Side strip','seam',-.362,.0,.214,.222,z,z+.02)
# guessed side windows, plain and evenly spaced
for x,sg in((.0,-1),(W2,1)):
    for y in range(3,34,4):
        for z in((2.2,) if y>D-1 else (2.2,8.9)):
            f=(lambda *p,x=x,sg=sg:(x+sg*p[1],p[0],p[2]) if sg>0 else (x+sg*p[1],-p[0],p[2]));a=y+1.1
            b.box('Side windows','dark',x-.02 if sg>0 else x-.13+.1,x+.03 if sg>0 else x+.02,a,a+1.2,z,z+1.3);b.box('Side windows','conc',min(x,x+sg*.45),max(x,x+sg*.45),a-.15,a+1.35,z+1.36,z+1.44)
# ---- lower storey ----
JZ=(6.0,5.22,4.45,3.74,3.0,2.28,1.56,.86)
for h in HV:
    c='Lower front';R=h.r
    if not R:h.box(c,'cream',.63,3.4,.1,.4,-.2,7.4)
    else:h.box(c,'cream',.63,3.4,.1,.4,1.2,7.4);h.box(c,'cream',.63,.68,.1,.4,-.2,1.2);h.box(c,'cream',3.3,3.4,.1,.4,-.2,1.2)
    for a,d in((.0,.6),(3.42,3.94)):
        h.box(c,'cream',a,d,.0,.4,.0,6.98);h.box(c,'trim',a-.03,d+.03,-.04,.4,.0,.16)
    for a,d in((.6,.92),(3.2,3.42)):h.box(c,'cream',a,d,.05,.4,.0,7.4)
    for z in JZ:
        if not(R and z<5):h.box(c,'seam',.93,3.2,.094,.102,z,z+.02)
        for a,d in((.61,.92),(3.21,3.41)):h.box(c,'seam',a,d,.044,.052,z,z+.02)
    # blue string, wrapped round every projection
    for a,d,y in((-.03,.63,-.035),(.63,.95,.02),(.95,3.18,.07),(3.18,3.4,.02),(3.4,3.97,-.035)):
        h.box('Blue string','blue',a,d,y,.4,6.78,6.92);h.box('Blue string','trim',a-.01,d+.01,y-.03,.4,6.92,6.98)
    # leaf capitals: a flared bell, two rows of leaves and corner scrolls
    for a,d in((.02,.58),(3.44,3.92)):
        k='Capitals'
        for i in range(5):f=.012*i*i*.6;h.box(k,'trim',a+.04-f,d-.04+f,-.02-f,.35,6.98+i*.075,7.055+i*.075)
        for row,(z,n) in enumerate(((6.99,4),(7.13,5))):
            for i in range(n):x=a+(d-a)*(i+.5)/n;h.prism(k,'aged' if row else 'trim',[(x-.05,z),(x+.05,z),(x+.06,z+.1),(x,z+.17),(x-.06,z+.1)],-.075-.03*row,-.02)
        for x in(a+.03,d-.03):b.ring(k,'trim',h.x(x),7.29,.02,.045,-.13,-.05,14)
        h.box(k,'trim',a-.09,d+.09,-.13,.35,7.36,7.42)
    # small pediment in relief over the window
    P=lambda o:[(.98-o,6.99),(1.96,7.36+o*.45),(3.08+o,6.99)];k='Window pediments'
    h.prism(k,'trim',P(.0),.03,.1);line(k,'line',h.poly(P(-.1)),.035,.028,.012);line(k,'line',h.poly(P(-.38)),.028,.028,.012)
    # entablature
    k='Lower cornice';x0,x1=-.32,3.96
    h.box(k,'trim',x0+.25,x1,-.06,.4,7.4,7.5);moulding(h,k,'aged',x0+.12,x1,7.42,7.52,-.08,-.22)
    h.box(k,'trim',x0+.1,x1,-.2,.4,7.5,7.66)
    for i in range(33):x=x0+.13+i*.127;h.box('Dentils','trim',x,x+.072,-.29,-.2,7.53,7.65)
    moulding(h,k,'trim',x0,x1,7.66,7.74,-.3,-.43);h.box(k,'blue',x0-.18,x1,-.46,.4,7.74,7.9);h.box(k,'aged',x0-.2,x1,-.49,.4,7.9,7.98);h.box(k,'moss',x0-.12,x1,-.4,.4,7.98,8.03)
    # plinth
    k='Plinth';e=3.96
    if not R:
        for a,d,y in((-.38,e,-.05),):h.box(k,'bluedeep',a,d,y,.4,-.21,.0);h.box(k,'cream',a-.03,d,y-.05,.4,G,-.21)
        h.box(k,'moss',-.4,e,-.115,-.1,G,G+.16)
    else:
        for a,d in((-.38,.64),(3.3,e)):h.box(k,'bluedeep',a,d,-.05,.4,-.21,.0);h.box(k,'cream',a-.03,d,-.1,.4,G,-.21)
def fan(k,h,cx,z,r):
    """Blind fanlight: blue arch, cream shell with glazing ribs."""
    X=h.x(cx);o=arc(X,z,r,20);i=arc(X,z,r-.15,20)
    for (a,e),(f,g),(p,t),(u,v) in zip(o,o[1:],i,i[1:]):b.prism(k,'blue',[(a,e),(f,g),(u,v),(p,t)],-.02,.1)
    b.prism(k,'trim',arc(X,z,r-.15,20),.05,.1)
    for n in range(1,8):t=math.pi*n/8;line(k,'aged',[(X+.2*math.cos(t),z+.2*math.sin(t)),(X+(r-.19)*math.cos(t),z+(r-.19)*math.sin(t))],.028,.05,.03)
    for rr in(.2,r-.2):
        A=arc(X,z,rr,14);line(k,'aged',A,.03,.05,.03)
def window(k,h,cx,z0,z1,hw,sill,rail=True,scroll=True):
    x0,x1=cx-hw,cx+hw;h.box(k,'blue',x0,x1,-.02,.1,z1-.1,z1+.03)
    for a,d in((x0,x0+.13),(x1-.13,x1)):h.box(k,'blue',a,d,-.02,.1,z0,z1-.1)
    h.box(k,'trim',x0+.13,x1-.13,.03,.1,z0,z1-.1);h.box(k,'aged',x0+.17,x1-.17,.02,.032,z0,z1-.16);h.box(k,'pane',x0+.22,x1-.22,.008,.022,z0+.02,z1-.22)
    k2=k+' railing';a,d=sorted((h.x(x0+.04),h.x(x1-.04)));y=-.1;zt=z0+.52
    b.tube(k2,'iron',[(a,y,zt),(d,y,zt)],.016,6);b.tube(k2,'iron',[(a,y,z0+.05),(d,y,z0+.05)],.012,6);n=9
    for i in range(n+1):x=a+(d-a)*i/n;b.tube(k2,'iron',[(x,y,z0+.05),(x,y,zt)],.008,5)
    for i in range(n):x=a+(d-a)*(i+.5)/n;b.ring(k2,'iron',x,z0+.29,.04,.011,y-.006,y+.006,12)
    for x in(a,d):b.tube(k2,'iron',[(x,y,zt),(x,.02,zt)],.012,5)
    w,t=sill;h.box(k+' sill','trim',cx-w,cx+w,-.24,.1,t-.1,t);h.box(k+' sill','aged',cx-w+.05,cx+w-.05,-.18,.1,t-.17,t-.1);h.box(k+' sill','aged',cx-w-.02,cx+w+.02,-.26,.1,t,t+.02)
    for o in(-.5,.5):h.box(k+' sill','trim',cx+o-.09,cx+o+.09,-.14,.1,t-.42,t-.17);h.box(k+' sill','trim',cx+o-.07,cx+o+.07,-.1,.1,t-.5,t-.42)
LW='Lower windows'
for h in HV:
    fan(LW,h,2.04,5.17,.68);window(LW,h,2.04,3.64,5.17,.67,(.84,3.55))
# wall lamps and bolts
for x in(1.18,2.95):b.ring('Fittings','iron',x,5.62,0,.035,.04,.1,10)
b.box('Fittings','aged',.17,.55,-.012,0,.55,.68)
# ---- centre opening with the flat arch ----
c='Entrance recess';ox0,ox1=3.94,W2-3.94
for h in HV:
    h.box(c,'cream',3.6,3.94,.3,6,G,7.4);h.box(c,'grey',3.94,4.43,1.02,3.2,-.3,5.65)
    # carved bracket where the arch springs
    h.prism(c,'trim',[(3.94,5.2),(4.02,5.24),(4.1,5.33),(4.12,5.42),(4.22,5.47),(4.3,5.58),(4.28,5.68),(3.94,5.68)],.18,.42)
A=[(3.94,5.62)]+[(4.3+1.55*t,5.62+.33*math.sin(t*math.pi/2)**1.0*(t**.6)) for t in(0,.15,.3,.45,.6,.75,.9,1)]
for h in HV:
    for (a,e),(d,f) in zip(A,A[1:]):h.prism(c,'cream',[(a,e),(d,f),(d,6.2),(a,6.2)],.1,.5);h.prism(c,'trim',[(a,e-.0),(d,f-.0),(d,f+.07),(a,e+.07)],.05,.1)
b.box(c,'cream',5.85,W2-5.85,.1,.5,5.95,6.2);b.box(c,'trim',5.85,W2-5.85,.05,.1,5.95,6.02)
b.box(c,'cream',3.94,W2-3.94,.1,.5,6.2,8.2)
for x0,x1,z0,z1 in((4.3,9.6,7.52,7.55),):b.box(c,'line',x0,x1,.09,.1,z0,z1)
for a,e,d,f in((5.8,7.62,6.1,7.05),(6.96,7.6,6.96,7.05),(8.1,7.62,7.85,7.05)):line(c,'line',[(a,e),(d,f)],.03,.1,.01)
b.box(c,'ceil',ox0,ox1,.5,6,5.98,6.05);b.box(c,'dark',5.25,8.7,3.85,3.92,4.35,5.6);b.box(c,'shade',4.45,ox1-.5,2.6,2.75,5.5,5.98);b.box(c,'shadewall',ox0,ox1,3.95,6,3.0,5.98)
b.box(c,'steel',8.95,9.35,3.82,3.9,4.5,5.5);b.box(c,'dark',9.0,9.3,3.8,3.83,4.55,5.45)
for x in(5.2,6.96,8.7):b.ring(c,'gold',x,5.9,0,.05,2.4,2.42,10)
b.box(c,'band',4.43,9.49,1.2,1.5,2.44,3.24);b.box(c,'shade',4.4,9.52,1.1,1.5,2.36,2.46);b.box(c,'shade',4.4,9.52,1.12,1.5,1.66,1.76)
for i in range(8):x=4.78+i*.605;b.box('Lamp squares','gold',x,x+.13,1.16,1.2,2.78,2.91)
for x0,x1,m in((4.43,5.16,'redpanel'),(5.16,6.44,'dark'),(6.44,7.66,'redpanel'),(7.66,8.81,'dark'),(8.81,9.49,'redpanel')):b.box(c,m,x0,x1,1.22 if m=='redpanel' else 1.3,1.5,1.76,2.36)
F='Bank doors';b.box(F,'dark',4.43,9.49,3.4,3.5,-.3,1.7);b.glazing(F,'iron','smoke',4.43,6.3,-.3,1.66,1.3,2,[1.2],.05,.07);b.box(F,'wood',6.3,7.06,1.32,1.38,-.3,1.5);b.box(F,'iron',6.28,6.33,1.28,1.4,-.3,1.66);b.box(F,'wood',6.33,7.0,1.3,1.33,-.1,.6);b.glazing(F,'iron','smoke',7.06,9.49,-.3,1.66,1.3,3,[1.35],.05,.07)
b.box(F,'redpanel',8.86,9.47,1.22,1.3,.0,1.2);q('Paper notices','pbanner',8.06,9.3,.75,1.45,1.18);b.box('Paper notices','paper',5.0,5.55,1.27,1.29,.55,.78);b.box('Paper notices','paper',7.14,7.36,1.27,1.29,1.0,1.2);b.box('Paper notices','paper',7.5,7.78,1.27,1.29,.95,1.15);b.box('Paper notices','paper',7.16,7.46,1.27,1.29,.65,.9)
b.box(c,'riser',ox0-.02,ox1+.02,.35,3.5,-.42,-.3);b.box(c,'step',ox0-.02,ox1+.02,.0,.35,-.42,-.3);b.box(c,'riser',ox0,ox1,.05,3.4,G,-.42)
st='Entrance steps'
for i in range(3):z=-.45-i*.18;b.box(st,'step',5.26,8.52,-.95-i*.3,.05,z-.05,z);b.box(st,'riser',5.28,8.5,-.92-i*.3,.05,z-.18,z-.05)
for x0_,x1_ in((ox0+.02,5.26),(8.52,ox1-.02)):b.box(st,'step',x0_,x1_,-.72,.05,-.36,-.3);b.box(st,'cream',x0_,x1_,-.68,.05,G,-.36)
b.box(st,'step',5.26,8.52,-.72,.05,-.36,-.3);b.box(st,'riser',5.28,8.5,-.68,.05,-.45,-.36)
for x,s_ in((5.32,-1),(8.45,1)):
    r='Hand rails';e=x+s_*1.15
    b.tube(r,'steel',[(e,-.5,.52),(x,-.68,.52),(x,-.68,-.32)],.026,8);b.tube(r,'steel',[(e,-.5,.52),(e,-.5,-.32)],.026,8)
    for i in range(1,5):t=i/5;xx=x+(e-x)*t;b.tube(r,'steel',[(xx,-.68+.18*t,.5),(xx,-.68+.18*t,-.32)],.011,6)
    b.tube(r,'steel',[(e,-.5,.05),(x,-.68,.05)],.014,6)
# ---- boards ----
def board(c,k,x0,x1,z0,z1,y,d=.2,m='boardedge'):b.box(c,m,x0,x1,y,y+d,z0,z1);q(c,k,x0,x1,z0,z1,y)
board('Main SBI board','pmain',4.06,10.0,7.69,8.92,-.42,.4)
for x in(5.4,8.8):b.tube('Main SBI board','iron',[(x,-.25,7.6),(x,-.25,7.7)],.02,6)
board('Old restaurant board','poldboard',3.97,9.9,6.03,7.0,-.2,.2,'redpanel')
for x in(4.12,9.78):line('Old restaurant board','iron',[(x,6.0),(x,5.62)],.03,.05,.03);line('Old restaurant board','iron',[(x-.07,5.85),(x+.07,5.85)],.03,.05,.03)
board('Inner SBI board','pinner',4.47,9.45,3.24,4.02,1.12,.12)
board('Side SBI board','pside',10.24,13.52,3.63,4.92,-.24,.3);board('E-corner board','pecorner',10.6,13.24,2.14,3.16,-.2,.26)
for x0,x1 in((10.6,11.93),(11.95,13.25)):b.box('Cash machine front','white',x0,x1,-.16,.1,1.66,2.1)
b.box('Cash machine front','iron',11.93,11.95,-.15,.1,1.66,2.1)
# ---- cash machine room under its canopy ----
k='Cash machine front';b.box('Canopy slab','conc',9.72,13.78,-.95,.1,1.33,1.5);b.box('Canopy slab','aged',9.7,13.8,-.97,.05,1.5,1.54)
for x in(11.0,12.2):b.box('Canopy slab','seam',x,x+.02,-.955,-.94,1.33,1.5)
b.box(k,'conc',10.62,13.28,-.05,.12,1.08,1.33);b.box(k,'dark',10.62,13.28,2.2,2.3,G,1.2);b.box(k,'white',10.6,10.66,.1,2.2,G,1.1);b.box(k,'white',13.24,13.3,.1,2.2,G,1.1);b.box(k,'step',10.6,13.3,-.12,2.2,G,G+.05)
b.glazing(k,'iron','smoke',10.66,11.72,G+.05,1.08,.14,1,[],.05,.06);b.glazing(k,'iron','smoke',11.72,13.24,G+.05,1.08,.14,2,[],.05,.06)
b.box(k,'atm',11.85,12.95,.1,.135,G+.1,.05);b.box(k,'bluedeep',12.05,12.8,.085,.1,-.35,-.05);b.box(k,'paper',12.75,13.15,.1,.13,.5,1.0);b.box(k,'bluedeep',12.77,13.13,.09,.1,.75,.98)
board(k,'pposter',11.16,12.55,.42,1.13,-.3,.05,'steel')
for x in(11.3,12.4):b.tube(k,'iron',[(x,-.28,1.12),(x,-.28,1.33)],.01,5)
b.box('Fittings','aged',13.5,13.85,-.012,0,.35,.55)
# ---- upper storey ----
UZ=(8.75,9.45,10.12,10.8)
for h in HV:
    c='Upper front';R=h.r
    h.box(c,'cream',.0,.84,-.02,.35,8.0,11.35);h.box(c,'cream',3.22,4.14,-.02,.35,8.0,11.35);h.box(c,'cream',4.14,4.82,.04,.35,8.0,11.35);h.box(c,'cream',.84,3.22,.1,.35,8.0,11.35)
    h.box(c,'moss',-.03,.86,-.06,.3,8.0,8.12);h.box(c,'moss',3.2,4.16,-.06,.3,8.0,8.12)
    h.box(c,'trim',4.12,4.86,.0,.3,10.86,10.94);h.box(c,'trim',4.1,4.9,-.03,.3,10.94,11.05);h.box(c,'trim',4.08,4.94,-.07,.3,11.05,11.13)
    for z in UZ:
        for a,d in((.85,1.33),(2.77,3.21)):h.box(c,'seam',a,d,.094,.102,z,z+.02)
    for a,d in((.01,.83),(3.23,4.13)):h.box(c,'seam',a,d,-.026,-.018,10.72,10.74)
    for x in(.36,3.62):
        k='Consoles';h.box(k,'trim',x-.13,x+.13,-.26,.0,11.02,11.35);h.box(k,'trim',x-.1,x+.1,-.17,.0,10.8,11.02);h.box(k,'aged',x-.12,x+.12,-.13,.0,10.72,10.8)
        for i in(-.06,.0,.06):h.box(k,'aged',x+i-.012,x+i+.012,-.27,-.255,11.04,11.33)
    # top cornice breaks forward over each pilaster
    for a,d,o in((-.18,1.05,.12),(1.05,3.0,0),(3.0,4.42,.12),(4.42,6.96,.0)):
        k='Top cornice';y=-.3-o;moulding(h,k,'trim',a+.1 if a<0 else a,d,11.2,11.38,-.08,y+.03);h.box(k,'blue',a,d,y,.4,11.38,11.56);h.box(k,'aged',a-.02 if a<0 else a,d,y-.03,.4,11.56,11.62)
        if a<4.4:h.box(k,'trim',a+.08,d-.02,y+.08,.4,11.62,11.76);h.box(k,'blue',a+.05,d,y+.05,.4,11.76,11.87);h.box(k,'aged',a+.03,d+.01,y+.02,.4,11.87,11.94);h.box(k,'trim',a+.1,d-.04,y+.1,.4,11.94,12.1);h.box(k,'moss',a+.09,d-.03,y+.08,.4,12.1,12.13)
        else:h.box(k,'trim',a,d,y+.08,.4,11.62,11.8);h.box(k,'aged',a,d,y+.05,.4,11.8,11.84)
    # black monsoon run-off below the cornice
    for x,w,z0 in((3.5,.2,8.7),(3.66,.1,8.2)) if not R else ((.36,.16,8.3),(.5,.07,8.9)):h.box('Water stains','streak',x-w/2,x+w/2,-.024,-.019,z0,10.7)
b.box('Upper front','cream',4.82,W2-4.82,.1,.35,8.0,11.35)
fan('Upper windows',HV[0],2.05,10.07,.68);window('Upper windows',HV[0],2.05,8.62,10.07,.67,(.86,8.53))
b.tube('Upper windows','iron',[(1.17,-.02,8.6),(1.17,-.02,10.95),(2.95,-.02,10.95),(2.95,-.02,8.5)],.022,6)
h=HV[1];window('Upper windows',h,W2-11.82,8.5,9.98,.64,(.8,8.4));b.box('Upper windows','glasspanel',11.36,12.27,-.03,.1,10.04,10.76);b.box('Upper windows','steel',11.32,12.31,-.02,.1,10.76,10.8)
for a in(11.32,12.27):b.box('Upper windows','steel',a,a+.04,-.04,.1,10.02,10.8)
# name in raised letters
b.text("Kallarackal's letters",'red',"Kallarackal's",4.98,8.95,9.27,9.93,.02,.08,'Supplemental/Rockwell.ttc',index=2,bold=.012,spacing=1.04)
# ---- three pediments with scroll relief ----
k='Pediments'
def pediment(x0,x1,xa,z0,ze,za):
    b.prism(k,'cream',[(x0+.1,z0),(x1-.1,z0),(x1-.1,ze-.12),(xa,za-.16),(x0+.1,ze-.12)],-.05,.35,True)
    for a,e,s_ in((x0,ze,1),(x1,ze,-1)):
        P=[(a,e-.16),(xa,za-.16),(xa,za),(a,e)] if s_>0 else [(xa,za-.16),(a,e-.16),(a,e),(xa,za)];b.prism(k,'trim',P,-.34,.4,True)
        P=[(p[0],p[1]-.1) if i<2 else (p[0],p[1]-.16) for i,p in enumerate(P)];b.prism(k,'aged',P,-.22,.3);P=[(xx,z+.16+.04*(j>1)) for j,(xx,z) in enumerate(P)]
    for a,e,s_ in((x0,ze,1),(x1,ze,-1)):
        Q=[(a,e),(xa,za),(xa,za+.045),(a,e+.045)] if s_>0 else [(xa,za),(a,e),(a,e+.045),(xa,za+.045)];b.prism(k,'moss',Q,-.36,.4,True)
    cz=z0+.36;y=-.07;r='Scroll relief'
    for s_ in(-1,1):
        P=[(xa+s_*(.12+1.0*t),cz+.11*math.sin(t*6.6)*(1-t*.3)+.02) for t in[i/16 for i in range(17)]];b.tube(r,'trim',[(x,y,z) for x,z in P],.032,6)
        for t,rr in((.2,.085),(.55,.075),(.95,.06)):b.ring(r,'trim',xa+s_*(.12+t),cz+(.1 if t<.3 or t>.9 else -.08),rr*.55,rr*.42,y-.03,y+.02,14)
        b.prism(r,'trim',[(xa+s_*.05,cz),(xa+s_*.2,cz+.1),(xa+s_*.17,cz+.24)][::s_],y-.03,y+.02)
    b.prism(r,'trim',[(xa-.07,cz-.02),(xa+.07,cz-.02),(xa+.1,cz+.2),(xa,cz+.36),(xa-.1,cz+.2)],y-.04,y+.02)
pediment(-.2,4.64,2.05,12.1,12.38,13.3);pediment(9.28,W2+.2,W2-2.12,12.1,12.38,13.3);pediment(4.46,9.46,6.96,11.8,12.2,13.62)
b.box(k,'aged',11.62,11.86,-.2,.1,13.2,13.5)
b.tube('Fittings','iron',[(13.95,.1,8),(14.0,.1,12.5)],.02,6)
b.tube('Fittings','iron',[(14.15,-.1,G+.5),(14.0,-.05,8)],.014,5)
# ---- forecourt (the game lays its own) ----
b.box('Forecourt','pave',-2,W2+2,-6,.3,G-.1,G)
b.distant('Entrance recess','dark',4.43,9.49,1.6,1.7,-.3,1.66)
b.farskip={('Paper notices','*'),('Scroll relief','*'),('Lower windows railing','*'),('Upper windows railing','*'),('Hand rails','*'),('Capitals','aged'),('Lower front','seam'),('Side strip','seam'),('Fittings','*')}
b.far={c for c,_ in list(b.parts)+list(b.low)}-{'Forecourt'}
b.finish(G)
