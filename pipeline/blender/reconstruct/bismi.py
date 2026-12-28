"""Bismi Gold with New Canara and Sharada Medicals, MG Road. References: bismi-1, bismi-2 (Mapillary, smitha, 30 May 2022).
z = 0 is the shop floor. An older pink two-storey row carries the modern shopfronts. OSM/Open Buildings footprint roof:9874."""
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).parent))
from arch import *
b=Building('bismi','Bismi Gold, Canara and Sharada','bismi')
b.cams.update(json.load(open(RUN/'cameras.json'))['bismi1']['photos']);G=-.1
b.mat('board',0xe3e2de,.4);b.mat('boardedge',0xc3c2be,.5);b.mat('joint',0x6a6a68,.8);b.mat('grey',0x7e7b78,.5,.1);b.mat('greyd',0x55555a,.5,.1);b.mat('red',0x8a2b38,.45);b.mat('white',0xe9e9e5,.5);b.mat('pink',0xc49a8f,scan='pink_plaster',uv=5,tint=0xf4efe9);b.mat('pinkin',0x8f6a62,.9);b.mat('dark',0x17171a,.85)
b.mat('blue',0x2d6fae,.35);b.mat('bluefoot',0x2c5f94,.4);b.mat('tin',0x7b7a77,.6,.3);b.mat('glass',0x5c6b68,.04,.05,alpha=.13);b.mat('tile',0x8f5f4c,.6);b.mat('parapet',0xd9c3b6,scan='pink_plaster',uv=5,tint=0xfffaf4);b.mat('awn',0x4b4845,.7,.2);b.mat('cglass',0xa9bdba,.04,.05,alpha=.07);b.mat('frost',0x93a39c,.55,alpha=.8);b.mat('head',0x9b908b,.45,.2);b.mat('unit',0x2b2724,.6);b.mat('alu',0xd5d6d4,.35,.5);b.mat('lit',0x6e5b46,.7);b.mat('light',0xfff0cf,.5,emit=3);b.mat('shelf',0xa88f6c,.55);b.mat('velvet',0x24140f,.9);b.mat('gold',0xd9a73a,.3,.8);b.mat('floor',0x9c8f7f,.35);b.mat('counter',0xb9c4c1,.35);b.mat('chair',0x3a3c40,.7);b.mat('mat',0x6d2230,.95)
b.mat('orange',0xc4532f,.4);b.mat('teal',0x3f9aa8,.5);b.mat('black',0x1a1a1c,.5);b.mat('steel',0xbfc3c4,.35,.7);b.mat('redframe',0xb0302c,.5);b.mat('pave',0xa4695a,scan='forecourt',uv=1.4,tint=0xf2a48e);b.mat('green',0x4e6e2f,.85);b.mat('leaf',0x3f6a28,.85);b.mat('kerbstone',0x8d8a82,.85);b.mat('drain',0x43403c,.8);b.mat('pipe',0xe4e4e0,.5);b.mat('wire',0x1a1a1b,.7);b.mat('water',0xbcd3dc,.1,alpha=.6);b.mat('pd0',0x4a4c4e,.8);b.mat('pd1',0x3c4a50,.8);b.mat('pd2',0x55433f,.8);b.mat('kerb',0x8d8a82,.85)
for i,c in enumerate((0xc9cbc8,0x6d8f9e,0xa8675e,0x7a9a80,0xb9a873,0x8b7391,0xd2d2cf)):b.mat(f'pk{i}',c,.7)
for k in('similia','sharada','ideal','yellowwall','bismidoor'):b.sign(k,f'sign_{k}.png')
U=[(0,0),(1,0),(1,1),(0,1)]
def q(comp,mat,x0,x1,z0,z1,y):b.face(comp,mat,[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],U)
XL,XR=-8.9,9.2
# ---- the older pink building above and behind ----
o='Old pink storey';b.box(o,'pink',XL,7.7,2.9,12,0,8.0,'f');b.box(o,'pinkin',XL,7.7,2.88,2.92,4.4,7.0,'b');b.box(o,'pinkin',XL,8.6,.95,3,4.35,4.62);b.box(o,'pinkin',XL,8.7,.9,3.1,6.55,6.8)
for x in(-8.75,-5.35,-3.95,-.48,2.9,6.55):b.box(o,'pink',x,x+.45,1.0,1.42,4.6,6.6);b.box(o,'pinkin',x+.06,x+.39,1.05,2.9,6.3,6.56)
for x0,x1 in((-8.3,-5.35),(-3.5,-.5),(0,2.9),(3.35,6.5)):
    b.box(o,'dark',x0+.35,x1-.4,2.8,2.87,4.62,5.42);b.box(o,'pinkin',x0+.35,x1-.4,2.74,2.8,5.42,5.5)
b.box(o,'parapet',XL,-4.0,.93,1.12,3.75,4.42);b.box(o,'unit',XL,-4.0,.92,.95,3.66,3.76);b.box(o,'dark',-6.35,-4.55,1.0,1.1,4.42,5.0);b.box(o,'pink',XL,-6.35,.95,1.12,4.42,5.0);b.box(o,'pink',-4.55,-4.0,.95,1.12,4.42,5.0);b.box(o,'white',.9,2.2,2.8,2.86,5.95,6.02)
b.box(o,'pink',6.95,8.5,2.4,2.55,4.6,6.5);b.box(o,'pinkin',8.45,8.6,1.0,2.5,4.6,6.5)
t='Tin roof';n=78
for i in range(n):x=-9.2+i*(19.0/n);w=19.0/n;b.face(t,'tin',[(x,-.1,6.72),(x+w*.5,-.1,6.77),(x+w*.5,4,7.6),(x,4,7.55)]);b.face(t,'tin',[(x+w*.5,-.1,6.77),(x+w,-.1,6.72),(x+w,4,7.55),(x+w*.5,4,7.6)])
b.box(t,'tin',-9.2,9.7,1.0,3.9,7.02,7.06);b.face(t,'tin',[(-9.2,-.05,6.8),(9.8,-.05,6.8),(9.8,4,7.62),(-9.2,4,7.62)]);b.box(o,'alu',3.31,6.02,.82,.95,4.98,5.84);q('Similia board','similia',3.33,6.0,5.0,5.82,.815);b.box(o,'white',6.12,6.55,.9,.95,5.0,6.3)
# ---- blue rain gutter with straps ----
g='Rain gutter'
for x0,x1,z in((.05,XR+.4,4.72),(-4.47,.15,4.62)):
    b.tube(g,'blue',[(x0,-.12,z),(x1,-.12,z)],.085,12)
    for i in range(int((x1-x0)/1.5)+1):b.tube(g,'steel',[(x0+.3+i*1.5,-.12,z),(x0+.34+i*1.5,-.12,z)],.095,12);b.box(g,'steel',x0+.3+i*1.5,x0+.34+i*1.5,-.1,.9,z+.09,z+.11)
b.box(g,'tin',.1,XR+.3,.0,.95,4.8,4.84);b.box(g,'tin',-4.47,.1,.0,.95,4.7,4.74);b.tube(g,'blue',[(.1,-.12,4.62),(.1,-.12,4.72)],.1,12)
# ---- Bismi: deep white fascia over a recessed glazed front ----
k='Bismi fascia'
b.box(k,'joint',-.2,XR,.0,.86,3.43,4.5);b.panels(k,'board',[-.09,3.42,7.9,XR],[3.44,4.5],-.0,.05,.018);b.box(k,'board',-.22,-.1,-.06,.86,3.44,4.42);b.panels(k,'boardedge',[-.2]+[.45+1.496*i for i in range(6)]+[XR],[3.28,3.43],-.02,.05,.016);b.box(k,'boardedge',-.2,XR,-.02,.86,3.27,3.3)
b.box(k,'board',XR-.03,XR,-.05,2.6,3.28,4.5)
b.text('Bismi sign','red','BISMI',4.16,5.5,3.655,4.05,-.1,.05,'Supplemental/Arial Black.ttf',bold=-.012);b.text('Bismi sign','red','GOLD',6.69,8.08,3.655,4.05,-.1,.05,'Supplemental/Arial Black.ttf',bold=-.012)
cx,cz=6.12,3.89;b.ring('Bismi sign','red',cx,cz,.31,.035,-.13,-.05,48);b.text('Bismi sign','red','B',cx-.06,cx+.06,cz+.08,cz+.24,-.1,.05,'Supplemental/Arial Black.ttf',bold=-.01)
for s in(-1,1):b.prism('Bismi sign','red',[(cx,cz-.08),(cx+s*.12,cz+.03),(cx+s*.25,cz+.09),(cx+s*.14,cz-.02),(cx+s*.02,cz-.15)][::1 if s<0 else -1],-.12,-.06)
b.box('Bismi sign','red',cx-.014,cx+.014,-.12,-.06,cz-.27,cz+.05);b.box('Bismi sign','red',cx-.07,cx+.07,-.12,-.06,cz-.2,cz-.175)
s_='Bismi shopfront';yf=.87
b.panels(s_,'grey',[.1,.55,1.95,3.25,4.72,6.07,6.55],[2.86,3.28],yf,.04,.016);b.box(s_,'head',.0,6.6,yf-.02,yf+.14,2.72,2.86)
b.face(s_+' panes','glass',[(-.05,yf+.05,.03),(2.97,yf+.05,.03),(2.97,yf+.05,2.7),(-.05,yf+.05,2.7)]);[b.box(s_,'alu',x_,x_+w_,yf+.03,yf+.07,0,2.72) for x_,w_ in((-.06,.018),(.2,.016),(2.68,.02))];b.box(s_,'alu',2.97,3.13,yf-.03,yf+.15,0,2.86);b.face(s_+' panes','glass',[(4.06,yf+.045,.03),(6.32,yf+.045,.03),(6.32,yf+.045,2.6),(4.06,yf+.045,2.6)]);b.box(s_,'alu',4.05,4.075,yf+.03,yf+.07,0,2.6);b.box(s_,'head',4.05,6.32,yf,yf+.09,2.52,2.62);b.box(s_,'grey',3.13,6.3,yf,yf+.1,2.62,2.72)
# frosted film: fine bands, broken into short runs that step up and down, thinning towards the top
random.seed(3)
for a_,b_ in((-.03,2.95),(4.09,6.3)):
    x=a_
    while x<b_-.02:
        w_=min(random.uniform(.16,.34),b_-x);o_=random.uniform(-.012,.012)
        for i in range(27):z=.05+i*.0385+o_;q(s_,'frost',x+.006,x+w_-.006,z,z+.033-i*.0008,yf+.03)
        x+=w_
b.face(s_+' door','glass',[(4.06,yf+.05,.03),(4.35,yf+.95,.03),(4.35,yf+.95,2.5),(4.06,yf+.05,2.5)]);b.box(s_,'steel',3.98,4.02,yf-.05,yf-.02,.9,1.5)
b.text(s_,'red','BISMI',4.62,5.0,1.18,1.3,yf-.005,.01,'Supplemental/Arial Black.ttf');b.text(s_,'red','GOLD',5.18,5.58,1.18,1.3,yf-.005,.01,'Supplemental/Arial Black.ttf');b.ring(s_,'red',5.09,1.24,.055,.01,yf-.015,yf-.005,20);b.text(s_,'red','GOLD & SILVER',4.75,5.45,1.05,1.11,yf-.005,.008,'Helvetica.ttc')
q(s_,'bismidoor',5.82,6.33,1.53,2.5,yf-.01);b.box(s_,'white',6.3,6.5,.84,1.2,G,2.86);b.box(s_,'white',6.3,6.57,.5,1.1,G,.66);b.box(s_,'white',6.2,6.4,.8,1.1,.0,1.2)
b.box(s_,'floor',-.1,6.6,yf-.1,7,G,0);b.box(s_,'white',-.1,6.6,yf-.2,yf-.1,G,-.04)
b.box(s_,'white',-.2,.03,.0,.18,2.38,3.27);b.box(s_,'greyd',-.02,.03,.18,yf,2.38,3.27);b.box(s_,'greyd',-.16,-.02,.02,.2,G,2.38)
# lit showroom: glazed jewellery cabinets, counters, chairs, downlights
i_='Bismi interior';b.box(i_,'lit',-.1,6.6,4.75,4.85,0,3);[b.box(i_,'unit',-.1,-.04,y_,y_+.05,0,2.74) for y_ in(1,4.6)];b.face(i_+' panes','glass',[(-.07,4.6,0),(-.07,1,0),(-.07,1,2.72),(-.07,4.6,2.72)]);b.box(i_,'lit',6.55,6.6,1.0,6,0,3);b.box(i_,'white',-.1,6.6,.95,6,2.74,2.8)
# jewellery cabinets: bay lines and shelf heights measured through the glass
b.mat('cream',0xcdb48c,.7,emit=.22);b.mat('stock0',0x3a211a,.7);b.mat('stock1',0x51362a,.6);b.mat('stock2',0x6d5a4a,.5)
b.box(i_,'cream',-.1,6.55,4.62,4.74,2.13,2.74);b.box(i_,'unit',-.1,6.55,4.5,4.74,0,.9)
bays=[-.42,.62,1.76,2.5,3.72,4.78,5.48,6.5]
for x0_,x1_ in zip(bays,bays[1:]):
    b.box(i_,'velvet',x0_,x1_,4.68,4.74,.9,2.13);b.box(i_,'shelf',x0_-.03,x0_+.03,4.4,4.7,0,2.15)
    for z in(.88,1.24,1.62,2.08):b.box(i_,'shelf',x0_,x1_,4.42,4.7,z,z+.09 if z in(1.24,1.62) else z+.06)
    for z,h_ in((.95,.27),(1.34,.26),(1.72,.34)):
        x=x0_+.07
        while x<x1_-.1:
            w_=random.uniform(.05,.13);t_=random.uniform(.5,1)*h_;b.box(i_,f'stock{random.randrange(3)}',x,x+w_,4.6,4.66,z+.01,z+t_)
            if random.random()<.3:b.box(i_,'gold',x+w_*.3,x+w_*.45,4.585,4.6,z+t_*.3,z+t_*.9)
            x+=w_+random.uniform(.015,.05)
for j in range(3):x=5.85;b.box(i_,'shelf',x,6.5,2.0+j*.8,2.76+j*.8,.75,2.4);b.box(i_,'velvet',x-.02,x,2.05+j*.8,2.71+j*.8,.98,2.32)
b.box(i_,'unit',.3,2.6,2.9,3.5,0,.95);b.box(i_,'counter',4.45,5.15,1.4,2.1,0,.98);b.box(i_,'unit',3.4,5.6,3.4,3.8,0,.9)
for x,y in((.7,2.2),(1.6,2.25),(2.3,2.2),(3.75,2.5)):
    b.box(i_,'chair',x-.22,x+.22,y-.2,y+.22,.42,.48);b.box(i_,'chair',x-.22,x+.22,y-.24,y-.19,.5,.98)
    for a in(-.19,.17):
        for d in(-.18,.18):b.box(i_,'steel',x+a,x+a+.02,y+d,y+d+.02,0,.42)
for x in(.7,1.5,2.3,3.5,4.3,5.1,5.9):
    for y in(1.6,2.8,4.0):b.box(i_,'light',x-.07,x+.07,y-.07,y+.07,2.725,2.739)
b.box('Threshold','mat',4.3,6.0,-.05,.55,G+.01,G+.03)
# ---- New Canara ----
c='New Canara';yc=CY=-.25;Q=json.load(open(RUN/'cameras.json'))['bismi1']['dims'];cl,cr,ct,cb,wl,wr,vl,vr,wt=[Q[x] for x in('cl','cr','ct','cb','wl','wr','vl','vr','wt')]
XC0=cl-.5;b.box(c,'grey',XC0,cl,yc-.02,1.4,cb-.02,ct+.02);b.box(c,'grey',cr,-.25,yc-.02,1.4,cb-.02,ct-.05);b.box(c,'board',cl,cr,yc-.07,yc+.12,cb,ct);b.box(c,'greyd',cl,cr,yc+.1,1.4,cb-.03,cb+.02);b.box(c,'board',-.6,-.26,yc,.85,cb-.05,3.42)
b.box(c,'greyd',wl,wl+.16,yc+.0,yc+.16,G,cb);b.box(c,'greyd',vr-.02,vr+.2,yc,yc+.2,G,cb);b.box(c,'grey',wl,cl+1.0,yc,yc+.14,G,wt);b.box(c,'grey',wl,wl+.14,yc,2.2,G,wt);b.box(c,'grey',vl,vr+.2,yc,yc+.14,G,wt);b.box(c,'grey',vl,vl+.14,yc,1.5,G,wt)
W_=cr-cl;b.text(c+' sign','orange','CANARA',-3.26,-1.0,2.93,3.38,yc-.1,.07,'Supplemental/Trebuchet MS Bold Italic.ttf',bold=.03);b.text(c+' sign','greyd','NEW',cl+.02,cl+W_*.17,cb+.92,cb+1.14,yc-.1,.05,'Supplemental/Trebuchet MS Bold Italic.ttf',bold=.02)
b.box(c+' sign','black',cl+W_*.17,cl+W_*.86,yc-.14,yc-.07,2.6,2.83);b.text(c+' sign','board','ICE CREAM PARLOUR',cl+W_*.19,cl+W_*.84,2.645,2.785,yc-.14,.02,'Helvetica.ttc',bold=.02)
lx,lz=cl+W_*.40,ct-.02;b.ring(c+' sign','white',lx,lz,0,.4,yc-.34,yc-.22,40);b.ring(c+' sign','steel',lx,lz,.4,.03,yc-.35,yc-.2,40)
for r0,mz,m in((.1,.2,'lit'),(.13,.03,'teal'),(.19,-.15,'teal')):b.ring(c+' sign','teal' if m=='white' else m,lx,lz+mz,0,r0,yc-.36,yc-.34,20)
b.ring(c+' sign','white',lx,lz+.14,0,.09,yc-.37,yc-.36,16);b.box(c+' sign','white',lx+.42,cr-.3,yc-.2,yc-.1,lz-.2,lz+.1);b.text(c+' sign','teal','CANARA',lx+.5,cr-.42,lz-.12,lz+.03,yc-.2,.02,'Supplemental/Arial Black.ttf')
b.box(c,'floor',wl,-.25,.0,5,G,0);b.box(c,'dark',XC0,-.25,5,5.1,0,cb);b.box(c,'unit',wl+.3,cl+1.3,.9,1.6,0,.82);b.box(c,'counter',wl+.25,cl+.55,.45,1.1,.6,.88);b.box(c,'cglass',wl+.25,cl+.55,.45,1.1,.88,1.08);b.box(c,'unit',cl+1.6,cr-.2,4.6,4.9,1.0,2.3);b.box(c,'unit',cl+1.4,cr-.4,2.6,3.2,0,1.1);b.box(c,'light',cl+.6,cl+1.5,2.4,2.46,cb-.06,cb-.03);b.text(c,'red','CANARA',cr-1.0,cr-.35,1.95,2.12,1.2,.01,'Supplemental/Trebuchet MS Bold Italic.ttf')
for i in range(3):
    for j in range(4-i):
        for m in range(2):b.tube(c,'water',[(vl-.75+j*.16+i*.08,.45+m*.16,.02+i*.33),(vl-.75+j*.16+i*.08,.45+m*.16,.31+i*.33)],.055,8)
b.face(c+' panes','glass',[(vl+.1,yc+.07,wt),(vr,yc+.07,wt),(vr,yc+.07,cb),(vl+.1,yc+.07,cb)]);b.face(c+' panes','glass',[(wl+.1,yc+.07,wt),(cl+.95,yc+.07,wt),(cl+.95,yc+.07,cb),(wl+.1,yc+.07,cb)])
# ---- Sharada Medicals and the clinic boards ----
d='Sharada Medicals';sl,sr,st,sb,ys=[Q[x] for x in('sl','sr','st','sb','ys')]
b.box(d,'alu',sl,sr,ys,ys+.06,sb,st);q(d+' board','sharada',sl,sr,sb,st,ys-.004);b.box(d,'alu',sr-4.24,sr-.16,.45,.5,4.46,5.59);q(d+' board','ideal',sr-4.2,sr-.2,4.5,5.55,.446)
b.box(d,'dark',sl-2,sr+.2,5.0,5.1,0,sb+.4);b.box(d,'dark',sr+.0,sr+.05,.9,5,0,sb+.4);b.box(d,'tile',sl-1.2,sr+.2,.2,5,G,.14);b.box(d,'pink',sr+.05,wl-.05,.7,2.9,G,4.4);b.box(d,'pink',sl+.12,sl+.42,.45,.9,G,sb+.4);b.box(d,'dark',sl-2,sl+.12,2.6,2.7,G,4.4);b.box(d,'pink',XL,sr+.2,.9,2.9,sb+.3,4.4)
x0,x1=-6.53,-4.27;fz=.14
for z in(.18,.46,.73,.98):b.box(d,'redframe',x0,x1,.35,.95,z,z+.04)
for f_ in(0,.333,.666,1):x=x0+(x1-x0-.06)*f_;b.box(d,'redframe',x,x+.06,.35,.41,.18,1.02)
b.face(d+' panes','cglass',[(x0,.345,.2),(x1,.345,.2),(x1,.345,1.0),(x0,.345,1.0)]);b.box(d,'cglass',x0,x1,.35,.95,1.022,1.034)
random.seed(5)
for z in(.22,.5,.77):
    x=x0+.1
    while x<x1-.2:w=random.uniform(.07,.2);b.box(d,f'pk{random.randrange(7)}',x,x+w,.5,.75,z,z+random.uniform(.06,.18));x+=w+.02
for z in(1.035,):
    for i in range(7):x=x0+.3+i*.3;b.box(d,f'pk{i}',x,x+.13,.55,.75,z,z+.07+.04*(i%3))
for r_ in range(6):
    b.box(d,'black',x0,x1,4.2,4.6,.3+r_*.37,.33+r_*.37);x=x0+.05
    while x<x1-.1:w=random.uniform(.06,.16);b.box(d,f'pd{random.randrange(3)}',x,x+w,4.25,4.5,.33+r_*.37,.33+r_*.37+random.uniform(.12,.3));x+=w+.012
b.tube('Rain gutter','pipe',[(-4.43,-.12,4.6),(-4.38,-.1,4.35),(-3.98,-.1,3.9),(-4.02,-.1,3.2),(-4.12,-.1,2.8)],.055,10)
# ---- open driveway and painted boundary wall on the right ----
w='Painted boundary wall';b.mat('yellow',0xc79d2a,.75)
b.face(w,'yellowwall',[(10.8,10,G),(10.97,2.2,G),(10.97,2.2,1.85),(10.8,10,1.85)],U);b.face(w,'yellow',[(10.97,2.2,G),(11.02,-1.4,G),(11.02,-1.4,1.85),(10.97,2.2,1.85)]);b.box(w,'kerb',10.8,11.25,-1.4,10,1.85,1.9);b.box(w,'yellow',11.02,11.25,-1.4,-1.38,G,1.85)
for i in range(40):y_=-1.3+i*.29;b.box(w,'black',11.0,11.02,y_,y_+.02,1.9,2.62,'td')
for z_ in(1.98,2.58):b.box(w,'black',10.995,11.025,-1.35,10,z_,z_+.03)
for y_,L_ in((-1.0,3.5),(2.6,3.9),(6.6,4.3)):b.box(w,'yellow',11.6,11.65,y_,y_+L_,1.75,2.32);b.box(w,'blue',11.59,11.6,y_+.2,y_+L_-.2,1.9,1.96);b.box(w,'blue',11.59,11.6,y_+.4,y_+L_-.5,2.1,2.16)
k='Hillside planting';random.seed(11)
for i in range(7):b.box(k,'green',12.4+i*.7,20,1.5,16,1.6,2.0+i*.32)
b.shrub(k,['leaf','green'],11.9,18.5,2,15,1.9,2.6,2600);b.shrub(k,['green','leaf'],11.8,13.5,1.5,14,1.8,1.5,1500)
b.mat('render',0xa79c8c,.9);b.mat('shed',0x5f7584,.6,.3);b.box('Old pink storey','render',6.6,7.75,1.2,3.2,2.75,3.38)
aw=[(7.8,3.0,2.72),(10.69,3.0,3.08),(9.6,5.2,3.72),(8.55,5.2,3.55)];b.face('Tin roof','tin',aw);b.face('Tin roof','awn',[(x,y,z-.05) for x,y,z in aw][::-1])
for i in range(13):
    f=i/12;p0=V(aw[0]).lerp(V(aw[1]),f);p1=V(aw[3]).lerp(V(aw[2]),f);b.tube('Tin roof','tin',[tuple(p0-V((0,0,.03))),tuple(p1-V((0,0,.03)))],.022,5)
b.box('Tin roof','shed',13.2,17,6,9,2.0,3.62)
for i in range(16):b.box('Tin roof','shed',13.2+i*.24,13.26+i*.24,5.96,6,2.0,3.62)
# pavement, kerb, drain covers, supply pole
b.box('Pavement','pave',XL,13,-3.2,.5,G-.15,G);b.box('Pavement','pave',6.95,13,.5,10,G-.15,G);b.box('Pavement','kerbstone',XL,13,-3.45,-3.2,G-.25,G+.03);b.box('Pavement','drain',4.75,5.45,-.75,-.3,G,G+.012);b.box('Pavement','drain',5.9,6.5,-.55,-.1,G,G+.012)
b.distant('New Canara','tile',sl-1.2,sr+.2,.2,5,G,.14);b.distant('New Canara','redframe',-6.53,-4.27,.35,.95,.14,1.03);b.distant('New Canara','dark',sl-1.5,sr+.2,2.6,2.7,G,sb+.4)
b.farskip={('Bismi interior',m) for m in('gold','steel','chair','light','stock0','stock1','stock2')}|{('Bismi shopfront','red'),('Bismi shopfront','frost'),('New Canara','water'),('Hillside planting','*')}
b.far={'Old pink storey','Tin roof','Similia board','Rain gutter','Bismi fascia','Bismi sign','Bismi shopfront','New Canara','New Canara sign','Sharada Medicals board','Painted boundary wall','Bismi interior'}
b.pole(-3.2,-3.0,G-.3,6.6,top=(-3.95,-3.0),green=True)
b.finish(G)
