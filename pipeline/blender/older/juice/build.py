"""The long grey-and-white panelled building with Juice Camp, Fresh Men's Beauty and AdSpot Celebrations under a tin eave, and shuttered shops below a glass front at its right end.

x runs along the shopfronts from the south-west, wall panels at y=0, forecourt about z=0; three overlapping photographs solved together. Scale: the mapped roof (11.6 m of front) and 1.04 m wall panels.
Estimated: everything above 6.5 m, the back, the last three metres at the right, and the shop left of Juice Camp, whose sign keeps only parts of its letters.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from arch import Building,math,random
from kit import Kit,tau
b=Building('juice','Juice Camp, Fresh and AdSpot','juice');k=Kit(b);box,rect,board,streaks=b.box,k.rect,k.board,k.streaks
for n,h,r,m in [('dark',0x15181a,.95,0),('inside',0x55595a,.9,0),('board',0x32373a,.8,0),('steel',0x8a9090,.4,.5),('grey',0x5f6e75,.4,.15),('greylight',0x74828a,.4,.15),('greydark',0x5a686f,.45,.15),('panelwhite',0xb9c8cc,.4,.05),('oldwhite',0xb4bdbb,.6,0),('joint',0x2a3235,.8,0),('white',0xcfd4d2,.5,0),('whiteedge',0xa7aeac,.6,0),('tindark',0x33383a,.7,.2),('tinred',0xb06a48,.7,.1),
    ('shutter',0x59605e,.55,.3),('shutterline',0x343a39,.7,.1),('grime',0x3a3a34,.95,0),('stain',0x7c7f74,.95,0),('concrete2',0x8c8a80,.9,0),('floor',0xb0ab9c,.6,0),('floorgrey',0x8f9690,.7,0),('blackpaint',0x24292c,.45,.1),('redtrim',0xa83e44,.5,0),('pinkframe',0xb8705c,.6,0),('yellow',0xc9a428,.45,.1),('adletter',0x2f3438,.5,0),('timber',0x9a6a3c,.7,0),('mat',0x2e3a34,.95,0),('rug',0x8a8262,.95,0),('carton',0xa07f56,.85,0),
    ('chrome',0xaab4b6,.25,.7),('gold',0xc09a4a,.3,.5),('leaf',0x4c7a34,.8,0),('leaf2',0x6d9a3e,.8,0),('bark',0x6a543e,.9,0),('blueside',0x3f7fb0,.6,0),('skin',0xc9b8a4,.6,0),('cl0',0xa83040,.5,0),('cl1',0x2f62b0,.35,.2),('cl2',0xc9ae36,.5,0),('cl3',0x2f9a86,.35,.2),('cl4',0xc65a94,.45,.1),('cl5',0xcdd0ce,.5,0),('cl6',0xb06a44,.3,.35),('cl7',0xc87830,.6,0),('cl8',0x2a2f36,.7,0),('cl9',0x5fa0b8,.5,0)]:b.mat(n,h,r,m)
b.mat('wall',0xc2bcaa,scan='cream_weathered',uv=3.4,tint=0xe6e2d6);b.mat('pave',0x8a7c68,scan='brushed_concrete',uv=2.0,tint=0xbfae92);b.mat('slab',0x8d8a80,scan='monsoon_concrete',uv=2.4,tint=0xe0dccf);b.mat('glass',0x55666a,.06,.05,alpha=.24);b.mat('blueglass',0x3f7f8a,.1,.05,alpha=.5);b.mat('lamp',0xf6fbff,emit=2.2)
X0,X1,G0,G1,TOP,D=-2.69,11.2,11.44,17.4,8.7,13.0
# ---------- body and panels ----------
box('Body','wall',X0+.05,G0,.25,D,3.5,TOP-.1);box('Body','wall',G0,G1,.6,D,3.5,TOP-.1);box('Body','wall',X0+.05,G1,6.0,D,0,3.5);box('Body','concrete2',X0,G1+.05,-.05,D+.05,TOP-.1,TOP+.08);box('Body','inside',X0+.05,G1,.1,6.05,3.4,3.55)
JX=[-.24,.8,1.858,2.912,3.951,4.965]+[5.7,6.45]+[7.191,8.206,9.235,10.287,11.21]
rows=[(3.45,4.51,'greylight'),(4.51,5.536,'panelwhite'),(5.536,6.6,'grey'),(6.6,7.65,'panelwhite'),(7.65,TOP,'grey')]
c='Wall panels';random.seed(2)
for a,e in zip(JX,JX[1:]):
    for z0,z1,m in rows:
        if a>9.2 and z0<3.5:continue
        box(c,m,a+.006,e-.006,-.03,.05,z0+.006,z1-.006,'b')
box(c,'greylight',9.241,X1-.006,-.03,.05,3.496,4.504,'b');box(c,'joint',10.28,10.294,-.032,-.03,2.45,4.51,'b')
for a,e in((9.241,10.281),(10.293,X1-.006)):box(c,'panelwhite',a,e,-.03,.05,2.45,3.484,'b')
box('Panel joints','joint',X0,X1,.02,.1,2.45,TOP);
c='Left panels'
for a,e in((X0,-1.15),(-1.138,.36)):
    box(c,'oldwhite',a+.006,e-.006,-.05,.05,4.94,6.4,'b');box(c,'greylight',a+.006,e-.006,-.05,.05,3.84,4.93,'b');box(c,'oldwhite',a+.006,e-.006,-.05,.05,7.5,TOP,'b');box(c,'grey',a+.006,e-.006,-.05,.05,6.412,7.49,'b')
streaks(X0,.36,6.39,-.052,26,.7,'stain')
c='Centre bay';box(c,'grey',4.965,7.191,-.2,.05,4.52,TOP,'b');b.to='near'
for x in(5.5,6.6):box(c,'joint',x-.007,x+.007,-.204,-.2,4.53,5.2,'b')
for z in(5.05,6.2,7.4):box(c,'joint',4.97,7.18,-.204,-.2,z-.007,z+.007,'b')
b.to='both';box('Light box','whiteedge',5.4,6.78,-.42,-.2,5.21,8.4);box('Light box','white',5.52,6.66,-.44,-.42,5.36,8.28,'b')
b.to='near'
for q in range(5):
    x=1.7+q*.0;P=[(5.15+.03*math.sin(i*1.7),-.24-.02*(i%2),7.9-i*.3) for i in range(14)];b.tube('Loose cables','joint',P,.012,4) if q==0 else None
b.tube('Loose cables','joint',[(2.2-.045*i**1.25,-.08,5.9-i*.21) for i in range(12)],.012,4);b.to='both'
# ---------- right end: glass front over shutters ----------
c='Right end';box(c,'grey',X1,G0,-.12,.2,2.44,TOP);box(c,'grey',G0,G1,-.12,.2,2.44,2.93);box(c,'greydark',G1-.15,G1,-.12,.2,0,TOP);box(c,'inside',G0,G1,.35,.45,2.9,TOP-.1);board('Blinds','blinds',G0+.02,G0+2.95,2.95,TOP-.15,.3,.03);board('Blinds 2','blinds',G0+2.97,G1-.15,2.95,TOP-.15,.3,.03)
b.glazing('Glass front','greydark','glass',G0,G1-.15,2.93,TOP-.1,-.06,[12.49,13.53,14.57,15.6,16.45],[3.59,4.66,5.77,6.85,7.8],.05,.07)
for i,x in enumerate((11.68,12.4,13.11,13.82,14.53,15.24,15.95,16.6)):box('Sign boxes','greydark' if i%3==1 else 'oldwhite',x,x+.5,-.62,-.1,2.47,2.9)
streaks(11.7,17,2.9,-.625,30,.35,'grime')
def shutter(x0,x1,z1=2.42):
    box('Shutters','shutter',x0,x1,.06,.1,0,z1);b.to='near'
    for i in range(1,int(z1/.075)):z=i*.075;box('Shutter ribs','shutterline',x0,x1,.05,.06,z-.01,z+.01,'b')
    b.to='both'
shutter(9.23,11.36);shutter(11.58,13.6);shutter(13.8,15.7);shutter(15.9,G1-.1)
for x in(11.36,13.6,15.7):box('Shutter posts','whiteedge',x,x+.21,-.15,.1,.5 if x<12 else 0,2.42);box('Shutter posts','concrete2',x+.04,x+.17,-.05,.1,0,.5)
# ---------- tin eave and signs ----------
def tin(c,m,x0,x1,y0,z0,y1,z1,w):
    b.to='near';n=int((x1-x0)/w)
    for i in range(n):
        a=x0+i*(x1-x0)/n;e=x0+(i+1)*(x1-x0)/n;h,g=(.022,-.014) if i%2 else(-.014,.022);q=[(a,y0,z0+h),(e,y0,z0+g),(e,y1,z1+g),(a,y1,z1+h)];b.face(c,m,q);b.face(c,m,[(x,y,z-.006) for x,y,z in q[::-1]])
    b.to='far';b.face(c,m,[(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1)]);b.to='both'
tin('Tin eave','tindark',-1.0,9.25,-2.15,3.44,-.02,3.62,.07)
def leaning(n,x0,x1,z0,z1,y0,y1,frame='board',t=.12):
    c='Sign '+n;b.sign(n,f'sign_juice_{n}.png');q=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1)];r=[(x,y+t,z) for x,y,z in q];b.face(c,n,q,[(0,0),(1,0),(1,1),(0,1)])
    for i in range(4):j=(i+1)%4;b.face(c,frame,[q[j],q[i],r[i],r[j]])
    b.face(c,frame,r[::-1])
leaning('hon',-.88,.925,2.53,3.3,-1.968,-2.093,'whiteedge');leaning('juice',1.006,3.714,2.492,3.257,-1.968,-2.093,'steel');leaning('fresh',3.73,6.17,2.53,3.29,-1.8,-1.86);leaning('adspot',6.342,9.199,2.662,3.353,-1.743,-1.761,'yellow',.2)
b.text('AdSpot letters','adletter','AdSPOt',6.62,8.05,2.985,3.24,-1.785,.03,'Supplemental/Arial Rounded Bold.ttf',bold=.02);b.text('AdSpot letters','adletter','Celebrations',7.58,8.47,2.75,2.9,-1.775,.015,'Supplemental/Brush Script.ttf')
for x in(6.89,7.72):box('Sign lamps','steel',x,x+.19,-2.0,-1.88,3.25,3.36);box('Sign lamps','lamp',x+.02,x+.17,-2.01,-2.0,3.27,3.34,'b')
for x in(-.9,.96,3.72,6.26,9.15):b.tube('Eave frame','steel',[(x,-1.7,2.55),(x,.1,2.6)],.025,5)
# ---------- shops ----------
c='Shop shell';box(c,'floor',-.95,3.75,-1.25,5.9,.0,.34);box(c,'floorgrey',3.75,6.05,-1.15,5.9,0,.2);box(c,'floor',6.1,9.75,-1.25,5.9,0,.31);box(c,'concrete2',5.95,9.95,-1.75,-1.2,0,.17);box(c,'concrete2',-.95,3.75,-1.3,-1.25,0,.3);box(c,'inside',-.95,9.25,5.8,5.9,.2,3.45);box(c,'inside',-.95,9.25,-1.6,.2,3.35,3.4)
for x,m in((-.93,'blackpaint'),(.95,'whiteedge'),(3.78,'blackpaint'),(6.0,'yellow'),(9.12,'whiteedge')):box(c,m,x-.06,x+.06,.0,5.9,.2,3.4)
box('Left side','blackpaint',X0+.1,-.95,.1,.2,0,3.5);box('Left side','wall',X0,X0+.15,.0,D,0,3.9)
# left shop: glass front, inverter cartons
b.glazing('Left shop glass','blackpaint','glass',-.85,.8,.34,2.7,.2,2,[2.2],.05,.06);b.to='near'
for z in(.35,.77):
    for x in(.08,.56):board('Inverter cartons','hykon',x,x+.46,z,z+.41,-1.0,.35,'white')
for i in range(6):box('Shop lights','lamp',-.6+i*.22,-.5+i*.22,1.4+.5*(i%2),1.5+.5*(i%2),3.1,3.13)
b.to='both'
# Juice Camp: counter with glass case, dark doorway, food cart
c='Juice Camp';box(c,'blackpaint',.8,1.6,-1.0,-.45,.4,1.2);box(c,'redtrim',.78,.9,-1.03,-.42,.38,1.22);box(c,'redtrim',.78,1.62,-1.03,-.42,1.14,1.23);box(c,'blackpaint',.78,1.62,-1.0,-.45,1.62,1.68);b.glazing(c,'blackpaint','glass',.78,1.62,1.23,1.63,-1.0,1,[],.03,.03);box(c,'steel',.82,1.58,-.95,-.5,1.4,1.42);b.to='near'
for i,(x,m,h) in enumerate(((.95,'cl5',.06),(1.2,'cl7',.2),(1.27,'cl2',.15),(1.35,'cl0',.18),(1.5,'cl5',.05))):k.lathe(c,m,x,-.75,[(1.68,.035),(1.68+h*.7,.035),(1.68+h,.015),(1.69+h,0)],7)
for i in range(9):k.lathe(c,('cl7','cl2','carton')[i%3],.88+i*.08,-.75,[(1.25,.03),(1.29,.035),(1.32,.01)],6)
b.to='both';box(c,'dark',1.65,2.35,.9,1.0,.34,2.7);b.tube(c,'chrome',[(2.02,.7,.75),(2.02,.7,1.75)],.02,6);box(c,'blackpaint',1.63,1.72,.1,.9,.34,2.7);b.glazing('Juice Camp glass','blackpaint','blueglass',2.35,3.7,.34,2.7,.4,2,[2.1],.05,.06)
box(c,'blackpaint',2.6,3.6,2.6,2.8,.34,1.3);box(c,'steel',1.85,2.4,1.6,2.0,.34,2.0);b.to='near'
for i in range(5):box('Shop lights','lamp',1.2+i*.5,1.35+i*.5,1.2,1.3,3.0,3.03)
b.to='both'
c='Food cart';CX0,CX1,CY=2.33,3.67,-2.55
board('Cart front','shawarma',CX0,CX1,.38,1.4,CY,.05,'whiteedge');b.sign('juicecart','sign_juice_juicecart.png');b.face('Cart side','juicecart',[(CX0,-1.55,.38),(CX0,CY,.38),(CX0,CY,1.4),(CX0,-1.55,1.4)],[(0,0),(1,0),(1,1),(0,1)]);box(c,'whiteedge',CX0+.02,CX1,CY+.05,-1.55,1.36,1.42);box(c,'whiteedge',CX1-.03,CX1,CY,-1.55,.38,1.4);box(c,'blackpaint',CX0,CX1,CY,-1.55,.3,.38)
for x in(CX0+.03,CX1-.03):
    for y in(CY+.03,-1.58):box(c,'pinkframe',x-.03,x+.03,y-.03,y+.03,1.4,2.42)
box(c,'pinkframe',CX0,CX1,CY,CY+.05,2.36,2.42);b.face('Cart glass','glass',[(CX0,CY+.02,1.42),(CX1,CY+.02,1.42),(CX1,CY+.02,2.36),(CX0,CY+.02,2.36)]);b.face('Cart glass','glass',[(CX0+.01,-1.55,1.42),(CX0+.01,CY,1.42),(CX0+.01,CY,2.36),(CX0+.01,-1.55,2.36)]);tin('Cart roof','tinred',CX0-.18,CX1+.18,CY-.25,2.42,-1.45,2.6,.06);box(c,'steel',2.5,3.4,-2.2,-1.8,1.42,1.6);k.lathe(c,'cl6',2.62,-1.8,[(1.6,.04),(1.68,.08),(1.95,.07),(2.05,.03)],9)
for x in(2.45,3.55):
    for y in(-2.4,-1.7):b.tube(c,'board',[(x,y,0),(x,y,.3)],.03,5)
c='Totem';b.sign('totem','sign_juice_totem.png');b.tube(c,'steel',[(3.62,-3.1,0),(3.62,-3.1,2.0)],.04,6);TT=lambda x,y,z:(3.4+x*.55+y*.6,-2.85-x*.6+y*.55,z);box(c,'white',0,.72,-.07,.07,1.93,3.75,'',TT);b.face(c,'totem',[TT(0,-.075,1.95),TT(.72,-.075,1.95),TT(.72,-.075,3.73),TT(0,-.075,3.73)],[(0,0),(1,0),(1,1),(0,1)]);b.face(c,'totem',[TT(.72,.075,1.95),TT(0,.075,1.95),TT(0,.075,3.73),TT(.72,.075,3.73)],[(0,0),(1,0),(1,1),(0,1)]);box(c,'blackpaint',.72,.76,-.05,.05,1.93,3.75,'',TT)
k.lathe('Bin','whiteedge',3.05,-3.0,[(0,.14),(.42,.19),(.46,.2),(.46,.17),(.2,.15)],12)
# Fresh: printed glass doors, mat, chairs, standee
c='Fresh shop';box(c,'blackpaint',3.84,5.95,.28,.34,2.2,3.35);b.text(c,'cl0','Fresh',4.6,5.1,2.45,2.65,.27,.01,'Supplemental/Brush Script.ttf',bold=.02);board('Fresh doors','freshdoor2',3.95,4.62,.25,2.18,.3,.03,'steel');board('Fresh doors','freshdoor',4.66,5.36,.25,2.18,.3,.03,'steel');board('Fresh doors','freshdoor2',5.4,5.92,.25,2.18,.3,.03,'steel');b.tube(c,'chrome',[(4.72,.22,.9),(4.72,.22,1.5)],.018,6);box(c,'mat',4.4,5.3,-.85,-.35,.2,.225);b.to='near'
for i in range(3):
    x=5.5+i*.3;b.tube('Waiting chairs','chrome',[(x,-.95,.2),(x,-.35,.24),(x,-.3,.6)],.014,4);b.face('Waiting chairs','cl8',[(x-.13,-.85,.62),(x+.13,-.85,.62),(x+.13,-.4,.58),(x-.13,-.4,.58)]);b.face('Waiting chairs','cl8',[(x-.13,-.42,.6),(x+.13,-.42,.6),(x+.13,-.3,1.02),(x-.13,-.3,1.02)]);b.face('Waiting chairs','cl8',[(x+.13,-.42,.6),(x-.13,-.42,.6),(x-.13,-.3,1.02),(x+.13,-.3,1.02)])
b.to='both';SM=lambda x,y,z:(x,-2.7+.22*z+y,z);b.sign('standee','sign_juice_standee.png');box('Standee','whiteedge',4.75,5.35,0,.03,.02,1.2,'',SM);b.face('Standee','standee',[SM(4.75,-.012,.02),SM(5.35,-.012,.02),SM(5.35,-.012,1.2),SM(4.75,-.012,1.2)],[(0,0),(1,0),(1,1),(0,1)])
# AdSpot: yellow grille, party goods, balloons, easels, cart of rugs
c='AdSpot';box(c,'inside',6.06,9.1,2.2,2.3,.31,3.3);b.glazing('AdSpot glass','yellow','glass',7.35,8.62,.62,2.27,.4,[7.57,8.1],[.95,1.3,1.62,1.95],.03,.04);box(c,'floor',6.1,9.1,.35,.5,.31,.62);b.to='near'
for x in(7.75,7.93,8.27,8.44):b.tube('AdSpot grille','yellow',[(x,.38,.65),(x,.38,2.25)],.012,4)
for z in(.8,1.12,1.46,1.78,2.1):b.tube('AdSpot grille','yellow',[(7.36,.38,z),(8.6,.38,z)],.012,4)
for i in range(5):b.tube('AdSpot grille','yellow',[(6.12,.35-i*.22,.35),(6.12,.35-i*.22,2.4)],.012,4)
for z in(.8,1.2,1.6,2.0,2.4):b.tube('AdSpot grille','yellow',[(6.12,.35,z),(6.12,-.55,z)],.012,4)
random.seed(8)
for j in range(5):
    z=.75+j*.3;box('Party goods','cl5',6.3,7.25,-.3,.3,z-.015,z)
    for i in range(7):
        x=6.38+i*.13;y=random.uniform(-.2,.2);r=random.uniform(.04,.07);k.lathe('Party goods',random.choice(('cl5','cl5','whiteedge','cl4','cl9')),x,y,[(z,r*.7),(z+.03,r*.3),(z+.09,r*.25),(z+.1,r),(z+.115,r),(z+.12,0)],8)
for i in range(34):
    x=8.62+(i%9)*.055;z=2.3-(i//9)*.42;box('Hanging packs',random.choice(('cl5','whiteedge','cl4','cl9')),x,x+.045,-.1,-.08,z-.36,z)
for i in range(26):x=6.2+random.random()*.5;z=1.4+random.random()*.9;box('Hanging packs',random.choice(('cl8','cl8','cl6','steel')),x,x+.06,.1,.12,z,z+.16)
def star(x,y,z,r,m):
    P=[(x+(r if i%2==0 else r*.48)*math.sin(i*tau/10+.25),z+(r if i%2==0 else r*.48)*math.cos(i*tau/10+.25)) for i in range(10)][::-1];C=[(x,y-.09,z),(x,y+.09,z)]
    for (a,c_),(e,g) in zip(P,P[1:]+P[:1]):b.face('Balloons',m,[(a,y,c_),(e,y,g),C[0]]);b.face('Balloons',m,[(e,y,g),(a,y,c_),C[1]])
def ball(x,y,z,r,m,dots=None):
    k.lathe('Balloons',m,x,y,[(z-r,.001),(z-r*.85,r*.5),(z-r*.4,r*.92),(z,r),(z+r*.5,r*.87),(z+r*.87,r*.48),(z+r,.001)],12)
    if dots:
        for i in range(16):a=random.uniform(-1.2,1.2);h=random.uniform(-.75,.75)*r;w=math.sqrt(r*r-h*h);b.ring('Balloons',dots,x+w*math.sin(a),z+h,0,.018,y-.68*w*math.cos(a)-.012,y-.6*w*math.cos(a),8)
star(6.72,-1.55,2.36,.2,'cl1');ball(6.92,-1.45,2.2,.14,'cl6');star(7.32,-1.6,2.35,.17,'cl5');ball(7.42,-1.45,2.32,.16,'chrome');ball(7.55,-1.55,2.24,.13,'cl1','cl5');star(7.86,-1.55,2.35,.2,'cl3');ball(8.02,-1.45,2.17,.13,'cl6');ball(8.23,-1.55,2.39,.14,'cl4','cl5');star(8.42,-1.6,2.37,.1,'cl4');ball(8.58,-1.55,2.32,.16,'cl1','cl5');ball(8.46,-1.45,2.12,.14,'cl2');ball(8.92,-1.5,2.33,.16,'cl4','cl5');star(6.45,-.9,2.3,.17,'cl0');ball(6.28,-.8,2.2,.13,'cl3');ball(7.33,-1.5,2.1,.13,'gold')
for x in(6.72,7.32,7.55,7.86,8.23,8.58,8.92):b.tube('Balloon strings','cl5',[(x,-1.55,2.5),(x,-1.6,2.62)],.004,3)
b.tube('Balloon strings','steel',[(6.4,-1.55,2.62),(9.1,-1.55,2.62)],.012,4)
for x,y,h in((8.37,-.9,.85),(8.66,-.7,1.1)):
    for d in(-.16,.16):b.tube('Easels','timber',[(x+d,y,.31),(x+d*.3,y+.12,.31+h)],.018,4)
    b.tube('Easels','timber',[(x,y+.4,.31),(x,y+.12,.31+h)],.016,4)
    for z in(.5,.72):b.tube('Easels','timber',[(x-.14,y-.01,.31+z*h),(x+.14,y-.01,.31+z*h)],.016,4)
b.to='both';box('Rug cart','carton',6.4,6.95,-1.1,-.65,.52,1.0);b.to='near'
for i in range(9):box('Rug cart',('cl2','cl3','cl7','cl0')[i%4],6.41+i*.06,6.445+i*.06,-1.115,-1.1,.52,1.0)
box('Rug cart','steel',6.3,7.1,-1.2,-.55,.46,.5);b.tube('Rug cart','steel',[(7.05,-1.15,.5),(7.12,-.9,1.05),(7.05,-.6,.5)],.018,5);box('Rug cart','rug',7.2,8.0,-1.0,-.6,.31,.335)
for i in range(14):b.tube('Brooms','carton',[(6.14+i*.018,-1.35,.2),(6.17+i*.012,-1.25,.75)],.012,3)
b.to='both';box(c,'carton',7.1,7.4,-.2,.15,.62,.9);box(c,'timber',7.05,7.22,.1,.3,.62,1.55)
for x in(6.44,9.08):b.tube('AdSpot poles','chrome',[(x,-1.68,.17),(x,-1.68,2.66)],.024,6)
# ---------- solar sign box and young tree at the left ----------
c='Solar sign';b.sign('outage','sign_juice_outage.png');b.sign('solar','sign_juice_solar.png');P=lambda x,y,z:(-1.75+x*.92-y*.39,-3.3-x*.39*-1*-1+y*.92,z)
box(c,'blueside',0,.75,-.0,.55,.75,2.0,'',P);b.face(c,'outage',[P(0,-.012,.75),P(.75,-.012,.75),P(.75,-.012,2.0),P(0,-.012,2.0)],[(0,0),(1,0),(1,1),(0,1)])
b.face(c,'solar',[P(-.1,-.3,1.9),P(.85,-.3,1.9),P(.85,.28,2.4),P(-.1,.28,2.4)],[(0,0),(1,0),(1,1),(0,1)]);b.face(c,'solar',[P(.85,.85,1.9),P(-.1,.85,1.9),P(-.1,.28,2.4),P(.85,.28,2.4)],[(0,0),(1,0),(1,1),(0,1)])
for x,y in((.08,.08),(.67,.08),(.08,.47),(.67,.47)):b.tube(c,'board',[P(x,y,0),P(x,y,.76)],.022,5)
b.to='near';random.seed(4);b.tube('Young tree','bark',[(-1.9,-1.2,0),(-1.85,-1.2,1.4),(-1.95,-1.2,2.6),(-1.85,-1.15,3.7)],.035,6)
for i in range(330):
    a=random.uniform(0,tau);r=random.uniform(.15,.95);z=random.uniform(1.9,4.2);x,y=-1.9+r*math.cos(a),-1.2+r*.8*math.sin(a);d=random.uniform(.12,.21);m=random.choice(('leaf','leaf','leaf2'));q=[(x,y,z),(x+d*math.cos(a)+d*.35*math.sin(a),y+d*math.sin(a)-d*.35*math.cos(a),z-.03),(x+1.9*d*math.cos(a),y+1.9*d*math.sin(a),z-.12),(x+d*math.cos(a)-d*.35*math.sin(a),y+d*math.sin(a)+d*.35*math.cos(a),z-.03)];b.face('Young tree',m,q);b.face('Young tree',m,q[::-1])
b.to='both'
# ---------- stocked rooms behind the fronts ----------
import os;sys.path.insert(0,os.path.expanduser("~/hand/wt"));import fill
fill.setup(b)
b.mat('weed',0x3f5427);b.to='near';random.seed(71)
fill.room(b,-.86,.88,1.9,5.7,.34,3.3,tubes=1,counter=False);fill.room(b,1.03,3.7,2.9,5.7,.34,3.3,tubes=2)
fill.room(b,6.08,9.04,.75,2.18,.33,3.28,tubes=2,counter=False,side=False)
for x in(0,2.3):box('Room','tube',x-.5,x+.5,1.1,1.14,3.2,3.24)
# weeds along the left edge, a worn concrete apron and litter on bare earth
for i in range(1100):
    x=random.uniform(X0,-1.5)+random.gauss(0,.12);y=random.uniform(-3.4,-.05);h=random.random()**2*.55*(1.3 if y>-1.2 else .7)+.06;a=random.uniform(0,tau);w=random.uniform(.012,.035);d=h*.6
    q=[(x-w*math.sin(a),y+w*math.cos(a),h*.35),(x+d*math.cos(a),y+d*math.sin(a),h),(x+w*math.sin(a),y-w*math.cos(a),h*.35),(x,y,0)];m=random.choice(('leaf','weed','weed'));b.face('Weeds',m,q);b.face('Weeds',m,q[::-1])
for i in range(70):
    x=random.uniform(X0,10);y=random.uniform(-3.8,-1.9);r=random.uniform(.03,.09);a=random.uniform(0,tau);b.face('Litter',random.choice(('whiteedge','carton','concrete2')),[(x+r*math.cos(a+t),y+r*math.sin(a+t)*.7,.012) for t in(0,1.5,3.1,4.6)])
streaks(X0,17,6.3,-.056,50,1.0,'stain')
b.to='both';box('Forecourt','slab',9.95,17,-3.2,-.12,.0,.06)
b.face('Forecourt','pave',[(X0,-5,.0),(G1,-5,.0),(G1,.1,.0),(X0,.1,.0)])
b.farskip={(x,'*') for x in('Stock','Shelving','Goods','Weeds','Litter','Weathering','Shutter ribs','Loose cables','Party goods','Hanging packs','AdSpot grille','Balloon strings','Easels','Brooms','Waiting chairs','Shop lights')}
b.distant('Party goods','cl5',6.3,7.25,-.3,.3,.7,2.2);b.distant('Young tree','leaf',-2.6,-1.2,-1.8,-.6,2.2,3.9)
b.far={x for x,_ in list(b.parts)+list(b.low)}-{'Forecourt'}
b.finish(0)
