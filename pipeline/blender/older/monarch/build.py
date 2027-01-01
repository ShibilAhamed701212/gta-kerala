"""The shopping complex from Smitha Key Point and Monarch Gold to the Deepa Gold corner: nine shopfronts under a set-back upper floor.

Road level z=0, shop signs at y=-.1, x from 0 at the south-west end to 47 at the corner, as mapped. Five overlapping photographs solved together.
Estimated: the back, roof height above the frame, shops down the side street beyond Lexel, and the word before "US" on the yellow board, hidden by a pole.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from arch import Building,math,random
from kit import Kit,tau
b=Building('monarch','Monarch Gold to Deepa Gold','monarch');box=b.box;k=Kit(b);rect,board,streaks,patches=k.rect,k.board,k.streaks,k.patches
for n,h,r,m in [('dark',0x17191b,.95,0),('inside',0x5d5c58,.9,0),('black',0x26282a,.6,0),('white',0xd9dcdd,.45,0),('whiteedge',0xa9aeb0,.5,0),('brown',0x4e3b37,.6,0),('brownlight',0x6b534d,.6,0),('greyboard',0x5b5a57,.45,.1),('creamletter',0xc9bda4,.45,.1),('copper',0x9c4a3c,.45,.1),('gold',0xc79a35,.4,.4),('redletter',0xb33a38,.45,0),
    ('yellow',0xc99400,.85,0),('yellowedge',0xa98516,.6,0),('green',0x7fae3e,.6,0),('fascia',0x57504b,.5,.1),('fascialine',0x3a3532,.6,0),('capcream',0xb3a47e,.7,0),('pink',0x9a4d68,.7,0),('shutterdark',0x2b2c2f,.6,.2),('shutterbrown',0x4a3a36,.6,.1),('shutterblue',0x3c4f66,.55,.2),('shutterline',0x191a1c,.7,0),
    ('bluepaint',0x4a7fb0,.6,0),('bluerail',0x2f4a78,.5,.2),('steelpaint',0x7c8486,.5,.3),('concrete2',0x86827a,.9,0),('grime',0x4c453b,.95,0),('stain',0x7a6a50,.95,0),('floor',0x99948a,.7,0),('tin',0x9ea2a2,.5,.3),('board',0x35383a,.8,0),('timber',0x6b4a34,.8,0),('skin',0xd9d2c6,.5,0),('cream2',0xc9b48c,.7,0),('carton',0xa58a62,.85,0),('maroon',0x6b2c38,.7,0),
    ('orange',0xd8842a,.7,0),('apple',0xb03a30,.7,0),('lime',0x8fae3a,.7,0),('banana',0xc9ae3a,.7,0),('cl0',0x7f2f32,.8,0),('cl1',0x335b89,.8,0),('cl2',0xb19f33,.8,0),('cl3',0x337556,.8,0),('cl4',0xb17183,.8,0),('cl5',0xb1afa7,.8,0),('cl6',0x643c71,.8,0),('cl7',0xaa5b26,.8,0),('cl8',0x24272d,.8,0),('cl9',0x5b8a94,.8,0),('cl10',0x716450,.8,0),('cl11',0x903b58,.8,0)]:b.mat(n,h,r,m)
b.mat('wall',0xb99a72,scan='cream_weathered',uv=3.2,tint=0xe6cdab);b.mat('concrete',0x8d8a80,scan='monsoon_concrete',uv=2.6,tint=0xdcd6c6);b.mat('pave',0x93897b,scan='forecourt',uv=2.4);b.mat('steel',0xa9aaa8,.35,.7);b.mat('glass',0x5c6a6a,.1,.05,alpha=.2);b.mat('frost',0x9fb0ac,.5,.0,alpha=.45)
b.mat('lamp',0xf6fbff,emit=2.4);b.mat('warm',0xffd9a0,emit=1.6);b.mat('neon',0xff5a2a,emit=1.4);b.mat('halo',0xe6d5b2,.4,0,emit=.35)
R=46.99;E=2.63;TOP=9.9;D=15.5;YS=-.1;FL=.15
# ---------- body and the set-back upper floor ----------
box('Body','concrete',0,R-3.6,5.2,D,0,4.75,'b');box('Body','concrete',R-3.6,R,2.9,D,3.6,4.75,'b');box('Body','concrete',R-3.6,R,11.4,D,0,3.6,'b');box('Body','wall',0,R,E+.35,D,4.7,TOP,'b');box('Body','concrete2',-.05,R+.1,E-.9,D+.1,TOP,TOP+.18)
box('Deck','concrete2',0,R,-.05,E+.4,4.62,4.8);box('Deck','inside',.1,R,.0,5.2,4.5,4.62);streaks(.2,35,4.8,-.06,40,.16)
def shutter(x0,x1,z0,z1,m='shutterdark',y=E):
    box('Shutters',m,x0,x1,y+.2,y+.26,z0,z1);b.to='near';n=int((z1-z0)/.085)
    for i in range(1,n):z=z0+(z1-z0)*i/n;box('Shutter ribs','shutterline',x0,x1,y+.192,y+.2,z-.012,z+.012,'b')
    b.to='both';box('Shutters','whiteedge' if m=='shutterblue' else 'black',x0,x1,y+.1,y+.2,z1,z1+.08)
c='Upper wall'
piers=[(-.05,.35,'bluepaint'),(5.35,5.7,'wall'),(8.7,9.1,'wall'),(12.55,12.85,'wall'),(15.75,16.05,'pink'),(19.3,19.6,'pink'),(22.8,23.1,'steelpaint'),(25.6,25.9,'wall'),(29.0,29.35,'steelpaint'),(32.75,33.05,'steelpaint'),(35.93,36.22,'pink')]
for a,e,m in piers:box(c,m,a,e,E-.02,E+.36,4.8,7.2)
for x0,x1,m in((5.7,8.7,'shutterbrown'),(9.1,12.55,'shutterdark'),(12.85,15.75,'shutterdark'),(16.05,19.3,'shutterbrown'),(19.6,22.8,'shutterdark'),(23.1,25.6,'shutterdark'),(33.05,35.93,'shutterblue')):shutter(x0,x1,4.8 if m!='shutterbrown' or x0<10 else 6.0,7.1,m)
box(c,'wall',0,R,E-.05,E+.36,7.1,TOP-.02);streaks(.2,36,8.9,E-.055,60,1.2,'stain');patches(.3,36,7.3,9.6,E-.054,40,'concrete2',.35);streaks(.2,36,7.15,E-.054,40,.1)
for i in range(18):x=.8+i*2.0;b.tube('Brackets','board',[(x,E-.05,8.0),(x,-.0,7.05)],.02,4) if x<13 else None
# Smitha and Different Tailor in their blue-painted corner
c='Tailor shop';box(c,'dark',.35,5.35,E+.3,E+.35,4.8,7.1);b.glazing(c,'whiteedge','glass',2.6,5.3,4.85,6.0,E,3,[5.4],.05,.06)
for x in(.35,2.6,5.3):box(c,'bluepaint',x-.06,x+.06,-.02,.1,4.8,6.1)
for z in(4.92,5.05,5.2):b.tube('Blue railing','bluepaint',[(.0,-.05,z),(5.8,-.05,z)],.022,5);b.tube('Blue railing','bluepaint',[(.0,-.05,z),(.0,E,z)],.022,5)
for i in range(9):b.tube('Blue railing','bluepaint',[(.0+i*.72,-.05,4.75),(.0+i*.72,-.05,5.2)],.022,5)
board('Smitha board','smitha',-2.3,-.1,6.05,6.98,-.1,.05,'white');box('Smitha board','white',-.08,.36,-.1,-.05,6.02,6.9);b.prism('Smitha board','black',[(.06,6.1),(.24,6.1),(.26,6.55),(.14,6.8),(.03,6.55)],-.115,-.1)
for x in(-2.0,-1.0):b.tube('Smitha board','bluepaint',[(x,-.04,6.1),(.05,.3,5.6)],.03,5)
board('Different Tailor board','different',.84,5.75,5.99,6.95,-.1,.05);box('Blank hoarding','white',5.21,7.9,-.1,-.02,7.12,9.2)
for x in(1.0,3.2,5.6):b.tube('Brackets','board',[(x,-.05,6.9),(x,E,7.4)],.025,5)
for x in(5.4,7.7):b.tube('Brackets','board',[(x,-.02,8.9),(x,E,8.9)],.03,5)
# Blossom, bare frame, Maruthi, twaiba, Style Wear
board('Blossom board','blossom',15.3,18.51,6.975,7.565,E-.07,.05);board('Blossom white board','blossomw',14.45,18.12,7.9,9.3,E-.12,.06);c='Blossom shop';box(c,'pink',16.05,19.3,E+.05,E+.15,5.9,6.05);b.glazing(c,'white','glass',16.1,19.25,4.85,5.9,E+.05,3,[],.06,.06);box(c,'maroon',17.6,18.3,E+.0,E+.04,5.1,5.35)
for z in(5.85,6.3):b.tube('Bare frame','whiteedge',[(19.9,-.05,z),(25.0,-.05,z-.15)],.022,5)
for i in range(6):x=19.9+i*1.02;b.tube('Bare frame','whiteedge',[(x,-.05,5.8),(x,-.05,6.3)],.02,5);b.tube('Bare frame','whiteedge',[(x,-.05,6.25),(x,E,6.6)],.02,5)
for z in(4.95,5.1,5.25):b.tube('Veranda rail','board',[(19.5,-.02,z),(29.0,-.02,z)],.016,4)
for i in range(14):b.tube('Veranda rail','board',[(19.5+i*.73,-.02,4.78),(19.5+i*.73,-.02,5.25)],.016,4)
c='Small tin roof';b.face(c,'tin',[(21.6,-.3,5.0),(24.5,-.3,5.0),(24.5,1.1,5.25),(21.6,1.1,5.25)]);b.face(c,'board',[(21.6,1.1,5.24),(24.5,1.1,5.24),(24.5,-.3,4.99),(21.6,-.3,4.99)])
for x in(22.3,23.7):b.tube(c,'white',[(x,.1,4.75),(x,.1,5.1)],.05,6)
board('Maruthi board','maruthi',25.93,28.93,6.59,7.44,E-.08,.05);board('Bag strip left','v2bag',25.93,26.33,4.9,6.57,E-.08,.05);board('Bag strip right','v2bag',28.55,28.94,4.9,6.57,E-.08,.05)
c='Maruthi shop';box(c,'dark',25.9,29.0,E+.3,E+.35,4.8,7.1);b.glazing(c,'steelpaint','glass',26.9,28.4,4.85,6.4,E,3,[5.5],.05,.06);b.to='near';random.seed(3)
for i in range(22):box(c,f'cl{random.randrange(12)}',26.5+(i%11)*.2,26.66+(i%11)*.2,E+.2,E+.3,5.0+(i//11)*.6,5.35+(i//11)*.6)
b.to='both'
c='Twaiba';box(c,'dark',29.35,32.75,E+.3,E+.35,4.8,7.1);board('Twaiba board','twaiba',29.95,32.8,6.2,6.9,E-.02,.05);b.glazing(c,'steelpaint','glass',29.95,32.75,4.85,6.2,E,3,[],.05,.06);box(c,'frost',29.35,32.1,-.02,0,4.55,5.02);b.text(c,'white','twaiba',30.75,32.0,4.62,4.9,-.03,.01,'HelveticaNeue.ttc',bold=.02);b.text(c,'neon','PRINT',30.2,31.7,7.12,7.26,E-.05,.01,'HelveticaNeue.ttc')
c='Style Wear';box(c,'cl6',36.22,41.2,E-.02,E+.1,6.75,6.9);box(c,'cl6',36.22,36.34,E-.02,E+.1,4.8,6.9);box(c,'cl6',41.1,41.2,E-.02,E+.1,4.8,6.9);b.glazing(c,'black','glass',36.34,41.1,4.8,6.75,E,4,[],.04,.05);box(c,'cream2',36.3,41.1,E+.3,E+.35,4.8,6.8);board('Style Wear board','style',36.45,38.4,6.05,6.7,E-.05,.03)
for x,m in((37,'cl5'),(38.2,'cl1'),(39.4,'cl10')):k.frock('Style Wear',x,E+.2,6.5,1.1,.5,m)
for z in(4.98,5.14,5.3):b.tube('Blue veranda rail','bluerail',[(35.9,-.05,z),(41.5,-.05,z)],.024,5)
for i in range(9):b.tube('Blue veranda rail','bluerail',[(35.9+i*.7,-.05,4.8),(35.9+i*.7,-.05,5.3)],.024,5)
# right end: maroon bay with the air conditioner, cream corner with arched windows
c='Right upper end';box(c,'maroon',41.2,43.1,1.0,E+.4,4.75,7.1);box(c,'dark',42.55,43.0,.98,1.0,4.8,7.0);box(c,'maroon',43.1,44.6,.9,E+.4,4.75,7.1);box(c,'wall',44.6,R,.25,E+.4,4.75,TOP-.05);box(c,'cream2',R-.02,R+.06,.25,D,7.4,7.55);box(c,'cream2',R-.02,R+.06,.25,D,4.72,4.85)
box('Air conditioner','white',41.45,42.5,.2,.55,4.85,5.6);b.ring('Air conditioner','board',41.82,5.22,0,.27,.19,.2,20);b.ring('Air conditioner','whiteedge',41.82,5.22,.0,.07,.18,.19,12)
SM=lambda a,o,h:(R-o,a,h)
def arch(y0,y1,z0,z1):
    """Arched window in the side wall."""
    c='Arched windows';r=(y1-y0)/2;m=(y0+y1)/2;P=[(y0,z0),(y1,z0)]+[(m+r*math.cos(i*math.pi/10),z1-r+r*math.sin(i*math.pi/10)) for i in range(11)]
    b.face(c,'dark',[SM(a,-.012,h) for a,h in P]);
    for i in range(10):
        q=[(m+(r+w)*math.cos(j*math.pi/10),z1-r+(r+w)*math.sin(j*math.pi/10)) for j,w in((i,0),(i+1,0),(i+1,.12),(i,.12))];b.face(c,'cream2',[SM(a,-.05,h) for a,h in q])
    for a in(y0,m,y1):b.tube(c,'whiteedge',[SM(a,-.03,z0),SM(a,-.03,z1-r)],.025,4)
    box(c,'cream2',y0-.08,y1+.08,-.08,0,z0-.1,z0,'',SM)
for y in(.95,2.55,4.3,6.4,8.5,10.6,12.8):arch(y,y+.75,5.05,6.75);arch(y,y+.75,7.8,9.3) if y>4 else None
# ---------- signboards ----------
c='Deepa small front';box(c,'brown',.78,4.33,-.12,.0,3.42,4.7);b.to='near'
for i in range(5):box(c,'brownlight',.78,4.33,-.15,-.12,3.5+i*.24,3.64+i*.24)
b.to='both';b.prism(c,'white',[(1.13,3.52),(3.21,3.52),(3.7,4.6),(1.66,4.6)],-.19,-.15);b.text('Deepa small letters','copper','DEEPA',1.55,3.05,3.92,4.18,-.19,.04,'Supplemental/Bodoni 72.ttc',bold=.03);b.text('Deepa small letters','black','GOLD',1.8,2.7,3.68,3.84,-.19,.03,'Supplemental/Bodoni 72.ttc',bold=.03)
bird=lambda x,z,s:[(x-1.0*s,z+.28*s),(x-.45*s,z+.2*s),(x,z-.3*s),(x+.3*s,z+.18*s),(x+1.0*s,z+.36*s),(x+.45*s,z+.42*s),(x+.05*s,z+.12*s),(x-.4*s,z+.42*s)]
b.prism('Deepa small letters','gold',bird(2.35,4.38,.28)[::-1],-.21,-.19) if False else b.prism('Deepa small letters','gold',[(2.07,4.4),(2.35,4.3),(2.63,4.42),(2.42,4.42),(2.36,4.5),(2.28,4.42)],-.21,-.19)
c='Monarch board';box(c,'brown',4.377,8.493,-.14,.0,3.447,4.709);box(c,'greyboard',4.45,8.42,-.2,-.14,3.52,4.64);b.text('Monarch letters','creamletter','Monarch',4.93,8.05,3.86,4.42,-.2,.07,'Supplemental/Bodoni 72.ttc',bold=.02);b.text('Monarch letters','copper','GOLD & DIAMONDS',5.31,7.7,3.6,3.77,-.2,.04,'Supplemental/Bodoni 72.ttc',bold=.03)
b.ring('Monarch emblem','creamletter',6.5,4.86,0,.24,-.24,-.18,28);b.ring('Monarch emblem','cl1',6.5,4.86,.17,.05,-.25,-.24,28);b.text('Monarch emblem','cl1','M',6.38,6.62,4.76,4.96,-.25,.015,'Supplemental/Bodoni 72.ttc',bold=.03)
box('Yellow board','yellow',8.497,12.592,-.12,.0,3.449,4.823);box('Yellow board','yellowedge',8.45,12.62,-.2,.05,4.82,4.88);box('Yellow board','yellowedge',9.9,9.93,-.124,-.12,3.45,4.82);box('Yellow board','yellowedge',11.25,11.27,-.124,-.12,3.45,4.82)
b.text('Yellow board letters','redletter','US',10.85,11.2,3.78,4.02,-.12,.03,'HelveticaNeue.ttc',bold=.04);b.ring('Yellow board letters','green',11.02,4.28,0,.13,-.135,-.12,18)
def leaning(n,x0,x1,z0,z1,y0,y1):
    """Shop board whose top (y1) hangs further out than its foot (y0), as solved from two photographs."""
    c='Board '+n;b.sign(n,f'sign_monarch_{n}.png');q=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1)];k_=[(x,y+.1,z) for x,y,z in q]
    b.face(c,n,q,[(0,0),(1,0),(1,1),(0,1)])
    for i in range(4):j=(i+1)%4;b.face(c,'whiteedge',[q[j],q[i],k_[i],k_[j]])
    b.face(c,'board',k_[::-1])
    for x in(x0+.3,x1-.3):b.tube(c,'board',[(x,y1+.1,z1-.1),(x,.3,z1-.1)],.02,4)
for n,x0,x1,z0,z1 in(('weone',12.592,18.273,3.559,4.713),('alameen',18.293,21.713,3.571,4.66),('shoemax',31.795,35.21,3.657,4.814)):board('Board '+n,n,x0,x1,z0,z1,YS,.1)
leaning('canara',21.597,25.041,3.26,4.105,-.276,-.354);leaning('nastore',24.928,28.34,3.533,4.399,.069-.12,-.078-.12);leaning('kanmani',28.404,31.715,3.517,4.558,-.09,-.1)
b.to='near'
def tin(x0,x1,y0,y1,z0,z1):
    n=int((x1-x0)/.09);prev=None
    for i in range(n+1):
        x=x0+i*(x1-x0)/n;h=.018 if i%2 else -.01;q=((x,y0,z0+h),(x,y1,z1+h))
        if prev:b.face('White tin eave','tin',[prev[0],q[0],q[1],prev[1]]);b.face('White tin eave','whiteedge',[prev[1],q[1],q[0],prev[0]])
        prev=q
b.to='both';tin(24.9,35.2,-.95,.0,3.24,3.5)
# ---------- Deepa Gold corner showroom ----------
YD=-.112;c='Deepa Gold fascia';box(c,'fascia',35.2,R,YD,.1,3.266,4.46);box(c,'capcream',35.15,R+.12,YD-.12,1.0,4.46,4.6);b.to='near'
for x in(36.15,37.55,39.35,41.1,42.95,44.3,45.7):box(c,'fascialine',x-.012,x+.012,YD-.004,YD,3.27,4.46,'b')
b.to='both';box(c,'fascia',YD,2.8,.0,.3,3.266,4.46,'',SM);box(c,'capcream',YD-.1,2.85,-.12,.3,4.46,4.6,'',SM);box(c,'inside',35.2,R,YD,5,3.2,3.27)
BD='Supplemental/Bodoni 72.ttc'
b.text('Deepa Gold letters','halo','DEEPA',38.63,40.36,3.457,3.87,YD-.04,.06,BD,bold=.008);b.text('Deepa Gold letters','halo','GOLD',40.78,42.65,3.457,3.878,YD-.04,.06,BD,bold=.008);b.prism('Deepa Gold bird','halo',[(40.0,4.2),(40.45,4.14),(40.6,3.98),(40.75,4.14),(41.15,4.24),(40.8,4.3),(40.6,4.14),(40.4,4.3)],YD-.09,YD-.04)
board('Deepa poster','ladyd',36.376,36.954,3.354,4.244,YD-.03,.03,'white');board('Deepa corner poster','lady2',44.838,45.553,3.38,4.341,YD-.03,.03,'white')
b.text('Deepa side letters','halo','DEEPA',.12,1.4,3.5,3.84,-.02,.05,BD,M=SM,bold=.008);b.text('Deepa side letters','halo','GOLD',1.58,2.62,3.5,3.86,-.02,.05,BD,M=SM,bold=.008);b.prism('Deepa side letters','halo',[(.0,0)]*0 or [(1.0,4.12),(1.3,4.08),(1.42,3.94),(1.52,4.08),(1.8,4.14),(1.55,4.22),(1.42,4.08),(1.25,4.2)],0,.01) if False else None
b.face('Deepa side bird','halo',[SM(a,-.03,h) for a,h in((1.0,4.1),(1.32,4.06),(1.42,3.94),(1.52,4.06),(1.85,4.14),(1.55,4.2),(1.42,4.06),(1.25,4.2))])
c='Deepa Gold front';box(c,'floor',35.3,R,-.6,5,0,FL+.55)
for x0,x1 in((35.3,35.55),(38.99,39.31),(42.64,42.95),(46.6,R)):box(c,'brown',x0,x1,-.06,.2,.6,3.27)
for x0,x1,n in((35.55,38.99,2),(39.31,42.64,2),(42.95,46.6,2)):b.glazing('Deepa Gold glass','steelpaint','glass',x0,x1,.7,3.25,-.02,n,[],.035,.05);rect('Deepa Gold glass','frost',x0,x1,.72,1.75,-.03)
b.to='near'
for x0,x1 in((35.55,38.99),(39.31,42.64)):
    for i in range(9):box('Deepa Gold glass','whiteedge',x0,x1,-.035,-.03,.8+i*.105,.83+i*.105,'b')
b.to='both';box('Deepa Gold inside','cream2',35.4,R-.3,3.6,3.7,.7,3.2);board('Deepa Gold jewellery','jewel',35.7,38.9,1.75,2.85,1.1,.04);board('Deepa Gold jewellery 2','jewel',39.35,40.2,1.75,2.7,1.4,.04) if False else box('Deepa Gold inside','timber',39.4,42.6,1.5,1.6,.7,1.6)
board('Deepa inner poster','ladym',40.45,40.98,1.72,2.72,1.15,.04);b.text('Deepa Gold inside','neon','GOLD & SILVER',37.0,38.7,2.95,3.08,.5,.01,'HelveticaNeue.ttc')
for x in(36.2,37.4,38.4,40.0,41.2,42.2,43.6,44.8,46):box('Shop lights','lamp',x,x+.18,.5,.68,3.17,3.2)
b.glazing('Deepa side glass','steelpaint','glass',.2,2.7,.7,3.25,.02,2,[],.035,.05,SM);b.prism('Standing oval','black',[(35.72+.26*math.cos(a*tau/20),1.45+.45*math.sin(a*tau/20)) for a in range(20)],-.55,-.5,True);b.text('Standing oval','whiteedge','DEEPA',35.62,35.9,1.5,1.6,-.55,.01,BD)
random.seed(8)
def lights(x0,x1,z,drop,y):
    """Slack string of small lamps, tied up at both ends."""
    P=[(x0+(x1-x0)*i/12,y,z-drop*(1-(i/6-1)**2)) for i in range(13)];b.tube('Light strings','fascialine',P,.0035,3)
    for x,_,h in P[1:-1:2]:box('Light strings','capcream',x-.006,x+.006,y-.008,y+.002,h-.016,h)
for i in range(11):lights(35.3+i*1.06,35.3+(i+1)*1.06,4.44,random.uniform(.25,.75),YD-.02)
for i in range(7):lights(35.4+i*1.6,35.4+(i+1)*1.6+.3,4.4,random.uniform(.5,.95),YD-.03)
# ---------- side street: Big Offer, lottery, Lexel ----------
def sboard(n,y0,y1,z0,z1,o=-.08):
    if n not in b.mats:b.sign(n,f'sign_monarch_{n}.png')
    box('Side boards','black',y0,y1,o,.1,z0,z1,'',SM);b.face('Side boards',n,[SM(y0,o-.01,z0),SM(y1,o-.01,z0),SM(y1,o-.01,z1),SM(y0,o-.01,z1)],[(0,0),(1,0),(1,1),(0,1)])
sboard('offer',2.9,6.2,3.4,4.55);sboard('lottery',6.3,8.3,3.5,4.45);sboard('lexel',8.5,11.2,3.45,4.35)
box('Side shops','floor',0,D,-.5,.0,0,.18,'',SM);box('Side shops','brown',11.4,D,-.02,.02,0,4.6,'',SM)
for y in(2.8,6.25,8.4,11.3):box('Side shops','black',y-.08,y+.08,-.05,.3,.15,3.45,'',SM)
b.glazing('Side shops','black','glass',2.9,6.15,.2,3.35,.05,3,[],.04,.05,SM)
box('Side shops','inside',2.7,11.3,3.4,3.5,.1,3.4,'',SM);box('Side shops','cream2',2.7,6.2,2.9,3.0,.1,3.3,'',SM)
b.to='near';random.seed(12)
for y in(3.4,4.3,5.3):k.figure('Side dummies',R-.55,y,.2,f'cl{int(y*3)%12}','cl8',None,man=True)
for y in(3.2,4.4,5.4):k.rail('Side stock',R-2.6,R-1.0,y,2.2,16,('cl8','cl1','cl10','cl5','cl9'),.9)
for i in range(18):y=6.4+i*.11;box('Side stock',f'cl{random.randrange(12)}',y,y+.09,.3,.34,1.2+(i%3)*.5,1.6+(i%3)*.5,'',SM)
for i in range(24):y=8.6+(i%8)*.33;z=.6+(i//8)*.8;box('Side stock',f'cl{(i*5)%12}',y,y+.26,.8,1.0,z,z+.6,'',SM)
for i in range(10):a=6.3+i*.5;b.tube('Garlands','banana',[SM(a,-.15,3.2),SM(a+.12,-.15,2.9),SM(a+.25,-.15,2.8),SM(a+.38,-.15,2.9),SM(a+.5,-.15,3.2)],.03,4)
b.to='both'
for y in(3.4,4.6,5.6,7.3,9.5):box('Shop lights','lamp',y,y+.4,.7,.8,3.28,3.32,'',SM)
# ---------- shop interiors, each after its own photograph ----------
for x,m in((.8,'brown'),(4.33,'copper'),(8.5,'brown'),(12.6,'black'),(18.4,'black'),(21.7,'board'),(25.07,'black'),(28.47,'whiteedge'),(31.76,'board'),(35.2,'steelpaint')):box('Shop walls',m,x-.07,x+.07,.05,5,0,3.6)
box('Shop walls','inside',.8,35.2,5.0,5.15,0,4.5);box('Shop floor','floor',.7,35.3,-.35,5,0,FL);box('Shop walls','inside',.8,35.2,.1,5.1,3.62,3.7)
c='Deepa small shop';b.glazing(c,'brownlight','glass',1.1,4.2,FL,3.4,.3,2,[],.06,.06);box(c,'concrete2',.85,1.05,.1,.5,FL,3.4);box(c,'white',1.7,2.0,.2,.28,1.6,2.0);box(c,'white',2.2,2.5,.2,.28,1.1,1.45);box(c,'brown',2.5,4.1,1.2,1.7,FL,1.0);box(c,'brownlight',1.1,4.2,3.2,3.3,FL,3.4);b.to='near'
for i in range(12):b.lathe if False else k.lathe(c,'white',2.6+i*.125,1.4,[(1.0,.03),(1.1,.05),(1.2,.02)],6)
b.to='both'
c='Monarch front';box(c,'brown',4.35,4.75,.0,.4,FL,3.45);box(c,'brown',8.2,8.5,.0,.4,FL,3.45);box(c,'brown',4.35,8.5,.1,.45,3.0,3.45);b.to='near'
for i in range(9):box(c,'black',5.9+i*.29,5.97+i*.29,.06,.1,3.05,3.42)
b.to='both';b.text(c,'neon','Monarch',4.88,5.55,2.9,3.12,.06,.02,BD,bold=.03);b.tube(c,'neon',[(5.65,.05,2.98),(8.38,.05,2.98),(8.38,.05,2.86),(5.65,.05,2.86),(5.65,.05,2.98)],.014,5)
board('Monarch poster','ladym',5.02,5.55,.5,2.42,.2,.06);board('Monarch strip','strip',5.92,6.29,.16,2.5,-.05,.05);b.glazing(c,'brown','glass',5.6,8.2,FL,2.85,.35,3,[],.05,.06);board('Monarch jewellery','jewel',5.7,8.15,1.1,2.6,1.6,.05);box(c,'timber',5.6,8.2,1.1,1.5,FL,.95);b.to='near'
for i in range(3):b.tube(c,'steel',[(6.4+q*.1,.3,.62+i*.14+.05*math.sin(q*1.2)) for q in range(16)],.012,4)
b.to='both'
for x in(6.2,7.0,7.8):box('Shop lights','warm',x,x+.2,1.0,1.2,3.0,3.03)
def bag(c,x,y,z,s,m,q):
    """School bag: rounded body, front pocket, straps."""
    P=[(x+a*s,z+h*s) for a,h in((-.16,0),(.16,0),(.18,.26),(.12,.4),(0,.44),(-.12,.4),(-.18,.26))];b.prism(c,m,P,y-.09*s,y+.09*s,True);b.prism(c,q,[(x+a*s,z+h*s) for a,h in((-.12,.04),(.12,.04),(.12,.2),(0,.24),(-.12,.2))],y-.13*s,y-.09*s);b.tube(c,q,[(x-.04*s,y,z+.44*s),(x,y,z+.52*s),(x+.04*s,y,z+.44*s)],.012,4)
c='Kids shop';b.to='near';random.seed(41)
for x,z,s,m,q in((9.55,2.3,1.0,'cl5','green'),(11.6,2.1,1.2,'cl5','cl9'),(12.45,1.9,1.5,'cl9','cl5'),(12.4,1.55,.9,'cl0','cl5'),(12.9,1.6,1.0,'cl1','cl9'),(9.2,.75,1.1,'cl2','cl8'),(9.3,1.3,1.0,'cl4','cl5')):bag(c,x,-.15,z,s,m,q)
for x,l,m,q in((9.95,.6,'cl9','cl5'),(10.85,.55,'cl4','cl5'),(10.88,.9,'cl5','cl0'),(11.15,.62,'cl9','cl1'),(12.0,.7,'cl5','cl4'),(13.4,.7,'cl11','cl5'),(13.9,.6,'cl1',None),(14.4,.75,'cl5','cl9'),(14.9,.6,'cl2',None),(15.4,.7,'cl0','cl5'),(15.9,.6,'cl9',None),(16.4,.7,'cl4','cl5'),(17.0,.65,'cl1','cl5')):k.frock(c,x,-.05,3.15,l,.34,m,q,.07)
for a in(11.72,11.98):b.tube(c,'whiteedge',[(a,-.3,FL),(a,.1,2.7)],.022,5)
for i in range(7):b.tube(c,'whiteedge',[(11.72,-.28+.05*i,.5+i*.32),(11.98,-.28+.05*i,.5+i*.32)],.016,4)
for y,z in((1.0,2.9),(2.0,2.9),(3.0,2.2)):k.rail(c,8.8,18.2,y,z,56,('cl0','cl1','cl4','cl5','cl9','cl2','cl11'),.7)
for i in range(16):x=13+i*.32;bag(c,x,.2,1.0+.5*(i%2),.8,f'cl{(i*5)%12}',f'cl{(i*7+2)%12}')
for i in range(7):b.prism(c,f'cl{(2,0,7,1,4,3,9)[i]}',[(13.2+i*.55,.2),(13.65+i*.55,.2),(13.7+i*.55,.5),(13.15+i*.55,.5)],-.3,.05,True)
b.to='both';box(c,'carton',12.7,13.1,-.3,.1,FL,.7);board('We One small sign','weone',14.9,16.4,3.05,3.35,-.35,.03)
c='Clock shop';box(c,'white',18.5,21.7,2.2,2.3,2.3,3.5);box(c,'white',18.5,18.6,.3,2.2,1.0,3.5);b.to='near'
def clock(x,y,z,r,m):b.ring(c,m,x,z,r*.82,r*.18,y-.03,y,20);b.ring(c,'white',x,z,0,r*.82,y-.01,y,20);b.tube(c,'black',[(x,y-.02,z+r*.6),(x,y-.02,z),(x+r*.35,y-.02,z+r*.2)],.008,3)
for i in range(6):clock(18.95+i*.48,2.15,3.15,.2,('black','copper','board','black','brown','black')[i])
for i in range(6):clock(18.95+i*.48,2.15,2.68,.19,('cl10','black','gold','brown','black','copper')[i])
def wallclock(y,z,r,m):
    M=lambda a,o,h:(18.6+o,a,h);b.face(c,m,[M(y+r*math.cos(-i*tau/20),.03,z+r*math.sin(-i*tau/20)) for i in range(20)][::-1]);b.face(c,'white',[M(y+r*.8*math.cos(-i*tau/20),.04,z+r*.8*math.sin(-i*tau/20)) for i in range(20)][::-1]);b.tube(c,'black',[M(y,.05,z+r*.55),M(y,.05,z),M(y+r*.35,.05,z+r*.2)],.008,3)
for j in range(3):
    for i in range(4):wallclock(.55+i*.45,3.2-j*.48,.19,('black','brown','black','copper','board')[(i+j*2)%5])
for x0 in(18.8,19.9,20.95):
    box(c,'timber',x0,x0+.95,1.9,2.2,1.0,2.35);box(c,'warm',x0+.05,x0+.9,1.88,1.9,2.25,2.3)
    for j in range(3):
        for i in range(7):k.lathe(c,'gold',x0+.12+i*.12,1.85,[(1.15+j*.36,.03),(1.22+j*.36,.045),(1.32+j*.36,.02)],6)
b.to='both';box(c,'timber',18.6,21.6,1.0,1.4,FL,.95);b.glazing(c,'steel','glass',18.6,21.6,.95,1.25,.98,4,[],.02,.03)
for i in range(6):box('Shop lights','lamp',18.8+i*.5,18.95+i*.5,.8,.95,3.55,3.58)
c='Fruit and ice cream shop';board('Canara inner board','canara',22.9,24.95,2.55,3.1,1.8,.05);b.to='near';random.seed(17)
def heap(x0,x1,y0,y1,z,n,ms,r=.055):
    for _ in range(n):x,y=random.uniform(x0,x1),random.uniform(y0,y1);h=z+.22*(1-abs((x-x0)/(x1-x0)*2-1)**2)*random.uniform(.5,1);k.lathe(c,random.choice(ms),x,y,[(h-r,.001),(h-r*.5,r*.85),(h+r*.4,r*.9),(h+r,.001)],6)
heap(23.0,24.0,-.2,.3,1.35,90,('orange','orange','apple'));heap(24.05,24.95,-.2,.3,1.35,80,('lime','lime','apple'));heap(22.2,23.2,-.6,-.2,.85,70,('orange','banana'))
b.to='both';box(c,'timber',22.95,25.0,-.25,.4,FL,1.32);box(c,'timber',22.15,23.25,-.65,-.15,FL,.82)
for i in range(3):
    for j in range(2):b.prism(c,('cl3','cl1','cl8')[i],[(22.2+i*.62,.17+j*.3),(22.75+i*.62,.17+j*.3),(22.78+i*.62,.44+j*.3),(22.17+i*.62,.44+j*.3)],-1.05,-.7,True)
box(c,'cl0',22.0,22.45,.9,1.2,2.1,2.4);box(c,'cl2',22.45,23.0,.9,1.2,2.1,2.55);b.tube(c,'black',[(23.2,.2,3.6),(23.2,.2,2.9)],.01,4);b.ring(c,'warm',23.2,2.85,0,.05,.16,.24,10)
c='Toys outside N.A. Store';b.to='near';random.seed(23)
for i in range(46):x=25.35+random.gauss(0,.16);z=random.uniform(1.75,2.95);r=.085;k.lathe(c,('cl0','lime','orange','cl2','cl3')[i%5],x,-.45+random.uniform(-.1,.1),[(z-r,.001),(z-r*.6,r*.8),(z,r),(z+r*.6,r*.8),(z+r,.001)],8)
for i in range(16):x=27.0+random.gauss(0,.15);z=random.uniform(2.1,3.1);r=.13;k.lathe(c,('banana','banana','cl9','cl0','cl5','lime')[i%6],x,-.5+random.uniform(-.1,.1),[(z-r,.001),(z-r*.6,r*.8),(z,r),(z+r*.6,r*.8),(z+r,.001)],9)
for i in range(120):x=random.uniform(25.7,28.3);z=random.uniform(.9,2.9);w,h=random.uniform(.06,.13),random.uniform(.12,.3);box(c,f'cl{random.randrange(12)}',x-w/2,x+w/2,-.42,-.4+random.random()*.05,z,z+h)
for i in range(14):b.tube(c,f'cl{(i*5)%12}',[(26.2+i*.09,-.5,FL),(26.2+i*.09,-.42,1.3+.1*(i%3))],.02,5)
for j in range(5):box(c,('cl4','cl5','cl11','cl9','cl4')[j],28.05,28.38,-.55,-.52,1.35+j*.33,1.64+j*.33)
k.rail(c,25.3,28.3,1.0,2.9,34,('cl8','cl5','cl1','cl10','cl3'),1.2);b.to='both'
c='Kanmani shop';box(c,'white',28.55,28.62,.1,4.8,FL,3.5);box(c,'cl0',28.9,30.1,1.2,1.24,2.75,3.3);b.to='near';random.seed(29)
k.frock(c,29.7,.2,3.05,.85,.5,'cl8');bag(c,28.95,.0,2.5,.7,'cl0','cl5');bag(c,30.9,.1,2.6,.8,'cl9','cl5');bag(c,31.3,.1,2.5,.8,'cl2','cl8')
for x,z in((28.95,2.05),(29.3,1.9)):b.prism(c,'cl0',[(x-.12,z),(x+.12,z),(x+.17,z+.22),(x-.17,z+.22)],-.05,.2,True);b.tube(c,'cl0',[(x-.15,.07,z+.22),(x,.07,z+.42),(x+.15,.07,z+.22)],.014,4)
for x in(29.0,29.45,29.9):
    for z in(.55,.8,1.05,1.3):b.tube(c,'cl7',[(x-.18,-.25,z),(x+.2,-.25,z),(x+.2,.1,z),(x-.18,.1,z),(x-.18,-.25,z)],.012,4)
for j in range(6):
    for i in range(13):w=random.uniform(.12,.22);h=random.uniform(.12,.3);x=29.9+i*.14;box(c,f'cl{random.randrange(12)}',x,x+w,1.6+(i%3)*.3,1.9+(i%3)*.3,.3+j*.45,.3+j*.45+h)
box(c,'cl5',30.4,31.2,-.35,-.1,1.05,1.55);box(c,'cl4',30.45,31.15,-.36,-.35,1.15,1.35);k.rail(c,28.8,31.6,2.6,2.9,30,tuple(f'cl{i}' for i in range(12)),.9);b.to='both'
c='Shoe shop';b.to='near';random.seed(37)
for j in range(9):
    z=.45+j*.33;box(c,'whiteedge',32.0,35.0,3.6,3.85,z-.02,z)
    for i in range(22):x=32.05+i*.134;m=random.choice(('cl8','cl10','cl0','cl8','cl1','cl5','timber'));b.prism(c,m,[(x,z),(x+.11,z),(x+.11,z+.05),(x+.05,z+.11),(x,z+.11)],3.5,3.75,True)
for j in range(8):
    z=.45+j*.36
    for i in range(12):y=.5+i*.25;box(c,random.choice(('cl8','cl10','cl0','cl5','cl1')),31.95,32.12,y,y+.18,z,z+.11);box(c,random.choice(('cl8','cl10','cl0','cl5','cl1')),34.9,35.05,y,y+.18,z,z+.11)
for i in range(40):x=32.1+(i%10)*.3;z=FL+(i//10)*.17;box(c,random.choice(('cl2','cl0','cl7','cl5','banana')),x,x+.26,-.2-.05*(i//10),.15,z,z+.15)
for i in range(18):x=32.2+i*.16;b.prism(c,random.choice(('cl8','cl10','cl9')),[(x,2.7),(x+.1,2.7),(x+.1,2.95),(x,2.95)],.0,.12,True);b.tube(c,'steel',[(x+.05,.05,2.95),(x+.05,.05,3.2)],.005,3)
b.to='both';box(c,'timber',33.9,34.9,.9,1.3,FL,1.0)
for x0 in(28.8,29.9,31.0,32.1,33.2,34.3):
    for y in(.6,1.8):box('Shop lights','lamp',x0,x0+.7,y,y+.05,3.5,3.54)
for x in(22.3,24.0,25.6,27.2):box('Shop lights','lamp',x,x+.8,-.5,-.46,3.18,3.21)
for x in(9.2,10.6,12,13.8,15.2,16.6):box('Shop lights','lamp',x,x+.3,.8,.95,3.55,3.58)
# ---------- stocked rooms behind the fronts ----------
import os;sys.path.insert(0,os.path.expanduser("~/hand/wt"));import fill
fill.setup(b)
b.mat('iron',0x2c2b2a,.6,.4)
b.to='near';random.seed(81)
for a,e,y0,cn in((.87,4.26,2.4,False),(8.57,12.53,3.3,False),(12.67,18.33,3.3,False),(18.47,21.63,2.5,False),(21.77,25.0,1.6,False),(25.14,28.4,1.7,True),(28.54,31.69,3.1,False),(31.83,35.13,3.9,False)):
    fill.room(b,a,e,y0,4.98,FL,3.6,shelves=6,tubes=max(1,int((e-a)/1.6)),counter=cn,side=y0<3)
for a,e in((8.6,18.3),(21.8,25),(25.2,28.4),(28.6,31.6),(31.9,35.1)):
    n=max(1,int((e-a)/1.5))
    for i in range(n):x=a+(e-a)*(i+.5)/n;box('Room','tube',x-.5,x+.5,.7,.75,3.55,3.6)
fill.hang(b,25.3,28.2,1.3,3.1,14,.7);fill.hang(b,28.8,31.5,1.2,3.1,12,.7)
b.to='both'
box('Forecourt','pave',-.4,R+1.4,-3.9,-.3,-.06,0)
b.farskip={(x,'*') for x in('Stock','Shelving','Goods','Weathering','Shutter ribs','Side stock','Side dummies','Garlands','Brackets','Shop lights','Clock shop','Bare frame','Veranda rail','White tin eave','Light strings')}
b.distant('Kids shop','cl4',8.8,18.2,.9,1.0,1.0,3.2);b.distant('Toys outside N.A. Store','cl2',25.2,28.3,-.45,-.4,1.0,3.0);b.distant('Kanmani shop','cl0',28.8,31.6,1.5,1.6,.4,3.0);b.distant('Shoe shop','cl10',32,35,3.4,3.5,.4,3.2);b.distant('Fruit and ice cream shop','orange',22.3,25,-.2,.0,1.3,1.5)
b.far={x for x,_ in list(b.parts)+list(b.low)}-{'Forecourt'}
b.finish(0)
