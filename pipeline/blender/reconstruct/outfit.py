"""Qatar Gold, Ethihad passage and Outfit: one white block on MG Road. References: outfit-1, outfit-2 (Mapillary, Anjasasok, 30 May 2022).
Heights are measured from a datum 7.2 m below the balcony floor. OSM way 803471548."""
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).parent))
from arch import *
b=Building('outfit','Qatar Gold and Outfit','outfit');G=-2.42
b.mat('white',0xd9dad6,scan='white_plaster',uv=4);b.mat('trim',0xe2e3e0,.6);b.mat('rail',0xcfd1d0,.5,.2);b.mat('winframe',0xcdd2d2,.5);b.mat('winglass',0x39434a,.08,.1,alpha=.7);b.mat('door',0xc9cbc8,.6);b.mat('dark',0x15171a,.85);b.mat('grille',0x6c6a66,.6)
b.mat('beige',0xb39f80,scan='beige_tile',uv=2.4);b.mat('beigelip',0x9d8a6c,.5);b.mat('joint',0x4d4335,.8);b.mat('seam',0x4d4335,.8);b.mat('steel',0xe6e7e7,.35,.2);b.mat('shutter',0x2f2c2a,.6);b.mat('qglass',0x23282c,.05,.1,alpha=.6);b.mat('frost',0x5a6165,.35,alpha=.88)
b.mat('acp',0xeeefee,.35);b.mat('oglass',0x8fa9a8,.04,.05,alpha=.24);b.mat('lit',0xcdbfa4,.7,emit=.08);b.mat('light',0xfff4dd,.5,emit=3);b.mat('red',0xb3322f,.45);b.mat('ink',0x22262a,.5);b.mat('floor',0x9b8e7c,.5);b.mat('frame',0xb9bdbf,.35,.6)
for k,c in dict(cw=0xd9b95c,cg=0x3b8fc7,cb=0x3672c4,cp=0xc9437e,ck=0xd86a72).items():b.mat(k,c,.5)
for k in('insurance','ethihad','dental','dental2','festival'):b.sign(k,f'sign_{k}.png')
b.mat('stone',0x8a8e90,scan='stone_grey',uv=1.6);b.mat('brick',0xdcdbd5,.8);b.mat('pave',0x77706a,scan='forecourt',uv=2.4);b.mat('grass',0x3f6b2c,.9);b.mat('wire',0x1b1b1c,.7);b.mat('bulb',0x9a9078,.6)
skin=0xcdb69c;b.mat('skin',skin,.6)
for i,c in enumerate((0xb5523f,0xd8c07a,0xa94b52,0x8fc7b4,0xe8e6df,0x20242c,0x17181b,0x3a1f22,0x5d7fa6)):b.mat(f'cloth{i}',c,.85)
C=[1.27,4.5,7.76,13.3,17.85];XR=18.2;YW=.83;DP=15
def q(comp,mat,x0,x1,z0,z1,y,uv=None):b.face(comp,mat,[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],uv or None)
U=[(0,0),(1,0),(1,1),(0,1)]
# ---- the white block ----
c='White block';b.box(c,'white',.25,17.95,YW,DP,4.1,6.55,'');b.box(c,'white',.25,17.95,YW+.02,DP,7.0,9.55,'');b.box(c,'white',.25,17.95,3.5,DP,G,4.1)
b.box('Roof','trim',-.35,XR+.15,-.15,DP+.3,9.55,9.78);b.box('Roof','trim',-.45,XR+.25,-.25,DP+.4,9.78,9.9)
for i in range(46):b.box('Roof','rail',-.4+i*.408,-.4+i*.408+.33,-.2,.5,9.9,9.97,'d')
b.box('Balcony slab','white',.1,XR+.25,-.05,YW,6.95,7.2);b.box('Balcony slab','white',.1,XR+.25,-.05,.18,6.42,7.0);b.box('Balcony slab','trim',.05,XR+.3,-.12,.0,7.14,7.24);b.box('Balcony slab','white',XR+.02,XR+.25,-.05,3,6.42,7.2)
for x in C+[10.55]:b.prism('Balcony slab','white',[(x-.13,6.0),(x+.13,6.0),(x+.13,6.95),(x-.13,6.95)],.3,YW);b.face('Balcony slab','white',[(x-.13,.0,6.5),(x+.13,.0,6.5),(x+.13,.3,6.0),(x-.13,.3,6.0)][::-1])
for x in C:
    b.tube('Columns','trim',[(x,.14,7.2),(x,.14,9.55)],.165,16);b.box('Columns','trim',x-.2,x+.2,-.06,.34,7.2,7.3)
    b.face('Columns','white',[(x-.13,.3,9.55),(x+.13,.3,9.55),(x+.13,YW,9.0),(x-.13,YW,9.0)])
# balcony railing: verticals with crossed squares
def railing(x0,x1,y,z,h=.82):
    c='Balcony railing';w=x1-x0;b.tube(c,'rail',[(x0,y,z+h),(x1,y,z+h)],.024,6);b.tube(c,'rail',[(x0,y,z+.08),(x1,y,z+.08)],.014,5);b.tube(c,'rail',[(x0,y,z+h-.17),(x1,y,z+h-.17)],.012,5)
    n=max(1,round(w/.62));p=w/n
    for i in range(n+1):x=x0+i*p;b.tube(c,'rail',[(x,y,z),(x,y,z+h)],.014,5)
    for i in range(n):
        x=x0+i*p
        if i%3==1:
            m=(x+p/2,z+.36);b.tube(c,'rail',[(x,y,z+.08),(x+p,y,z+h-.17)],.01,4);b.tube(c,'rail',[(x+p,y,z+.08),(x,y,z+h-.17)],.01,4);k=.13;b.tube(c,'rail',[(m[0]-k,y,m[1]),(m[0],y,m[1]+k),(m[0]+k,y,m[1]),(m[0],y,m[1]-k),(m[0]-k,y,m[1])],.01,4)
        else:
            b.tube(c,'rail',[(x+p/2,y,z+.08),(x+p/2,y,z+h)],.01,4)
for a,d in zip([.3]+C,C+[XR+.1]):railing(a+.18,d-.18,.02,7.2)
# window with separate lights, some casements standing open
def casement(x0,x1,z0,z1,y,n,opened=()):
    c='Casement windows';b.box(c,'dark',x0,x1,y,y+.6,z0,z1,'f');b.glazing(c,'winframe','winglass',x0,x1,z0,z1,y-.04,n,[z0+(z1-z0)*.42],.055,.08);b.box(c,'trim',x0-.08,x1+.08,y-.12,y,z0-.09,z0-.02)
    p=(x1-x0)/n
    for i,s in opened:
        hx=x0+i*p if s<0 else x0+(i+1)*p;an=math.radians(62);dx,dy=-s*math.cos(an)*p,-math.sin(an)*p
        for a,d in((0,.1),(.9,1)):b.face(c,'winframe',[(hx+dx*a,y-.05+dy*a,z0),(hx+dx*d,y-.05+dy*d,z0),(hx+dx*d,y-.05+dy*d,z1),(hx+dx*a,y-.05+dy*a,z1)])
        for e,g in((z0,z0+.06),(z1-.06,z1),((z0+z1)/2-.03,(z0+z1)/2+.03)):b.face(c,'winframe',[(hx,y-.05,e),(hx+dx,y-.05+dy,e),(hx+dx,y-.05+dy,g),(hx,y-.05,g)])
        b.face(c+' panes','winglass',[(hx,y-.05,z0),(hx+dx,y-.05+dy,z0),(hx+dx,y-.05+dy,z1),(hx,y-.05,z1)])
for x0,x1,o in((1.94,3.81,[(2,1)]),(5.15,7.16,[(1,-1)]),(10.12,11.9,[(3,1)]),(15.36,17.12,[(0,-1),(2,1)])):casement(x0,x1,7.42,8.62,YW,4,o)
for x0,x1 in((8.17,8.99),(13.65,14.42)):
    b.box('Balcony doors','trim',x0-.07,x1+.07,YW-.06,YW,7.2,8.72);b.box('Balcony doors','door',x0,x1,YW-.08,YW-.05,7.22,8.64)
    for i in range(2):
        for j in range(3):b.box('Balcony doors','trim',x0+.08+i*.37,x0+.36+i*.37,YW-.1,YW-.08,7.32+j*.44,7.66+j*.44)
b.box('Grille','grille',12.35,13.0,.1,.13,7.95,7.98)
for i in range(7):b.box('Grille','grille',12.35+i*.105,12.37+i*.105,.1,.12,7.24,8.9)
for x0,x1,o in((1.62,3.62,[(0,-1),(2,-1)]),(4.93,6.83,[(1,1),(3,1)])):casement(x0,x1,4.36,5.73,YW,4,o)
casement(8.19,9.02,4.36,5.62,YW,2)
for x in(3.0,6.1,9.3,14.6):b.box('Wall fittings','rail',x,x+.55,YW-.09,YW,9.0,9.08)
b.tube('Wall fittings','wire',[(.4,YW-.03,6.15),(6,YW-.03,6.1),(12,YW-.03,6.05),(17,YW-.03,6.1)],.014,5)
# ---- Qatar Gold: beige tiled box standing in front of the block ----
k='Qatar Gold';Y0=-1.11;q0,q1=.2,8.64
b.box(k,'beige',q0,q1,Y0,YW,.57,4.12);b.box(k,'beige',q0,1.37,Y0,YW,G,.57);b.box(k,'beige',7.46,q1,Y0,YW,G,.57);b.box(k,'beige',4.02,4.38,Y0+.1,YW,G,.57)
b.face(k,'beige',[(7.46,Y0,G),(7.46,Y0,.57),(7.05,-.45,.57),(7.05,-.45,G)][::-1])
b.box(k,'beigelip',q0-.1,q1+.16,Y0-.3,YW,4.05,4.28);b.box(k,'beigelip',q0-.1,q0+.03,Y0-.3,Y0+.1,3.1,4.05);b.box(k,'beigelip',q1+.0,q1+.16,Y0-.3,Y0+.1,3.05,4.05)
J=lambda p,w=.011:[b.face(k+' joints','seam',[(a-n[0]*w,Y0-.016,z-n[1]*w),(c-n[0]*w,Y0-.016,e-n[1]*w),(c+n[0]*w,Y0-.016,e+n[1]*w),(a+n[0]*w,Y0-.016,z+n[1]*w)][::-1]) for (a,z),(c,e) in zip(p,p[1:]) for L in[math.hypot(c-a,e-z)] for n in[(-(e-z)/L,(c-a)/L)]]
J([(1.37,.57),(1.37,4.05)]);J([(7.46,.57),(7.46,4.05)]);J([(q0,1.85),(6.35,1.85)]);J([(q0,2.95),(1.37,2.95)]);J([(7.46,2.95),(q1,2.95)]);J([(7.46,1.85),(q1,1.85)]);J([(5.05,1.85),(5.05,.57)]);J([(6.18,2.5),(7.46,4.05)]);J([(6.18,2.5),(7.46,.6)]);J([(6.18,2.5),(6.35,1.85)]);J([(1.37,3.5),(6.18,2.5)]);J([(6.35,1.85),(7.46,1.85)])
for z in(-.65,):J([(q0,z),(1.37,z)]);J([(7.46,z),(q1,z)])
b.text(k+' sign','steel','QATAR',1.64,3.96,1.92,2.38,Y0-.06,.07,'Supplemental/Futura.ttc',bold=.004,spacing=1.05);b.text(k+' sign','steel','GOLD',2.42,3.26,1.66,1.83,Y0-.05,.05,'Supplemental/Futura.ttc',spacing=1.1)
for a,d in((1.95,2.28),(3.4,3.72)):b.box(k+' sign','steel',a,d,Y0-.1,Y0-.05,1.73,1.765)
cy=2.76;b.ring(k+' sign','steel',2.68,cy,.215,.06,Y0-.13,Y0-.06,40);b.ring(k+' sign','steel',3.06,cy,.215,.06,Y0-.13,Y0-.06,40,.9,.9+5.1);b.box(k+' sign','steel',3.06,3.33,Y0-.13,Y0-.06,cy-.03,cy+.03);b.face(k+' sign','steel',[(2.72,Y0-.13,cy-.12),(2.8,Y0-.13,cy-.12),(2.98,Y0-.13,cy-.34),(2.9,Y0-.13,cy-.34)][::-1]);b.ring(k+' sign','steel',2.44,cy+.27,0,.035,Y0-.13,Y0-.06,12)
for a,d in((1.37,4.02),(4.38,7.05)):
    b.box(k+' shopfront','shutter',a,d,-.62,-.4,.0,.57)
    for i in range(6):b.box(k+' shopfront','dark',a,d,-.63,-.62,.05+i*.09,.065+i*.09)
    b.glazing(k+' shopfront','ink','qglass',a+.05,d-.03,G+.03,0,-.5,2,(),.035,.05);q(k+' shopfront','frost',a+.08,d-.06,G+.05,-.72,-.51)
    b.box(k+' shopfront','floor',a,d,-.4,3,G,G+.03);b.box(k+' shopfront','dark',a,d,3,3.1,G,.6);b.box(k+' shopfront','lit',a+.5,d-.6,2.2,2.5,-1.2,-.4)
b.box(k+' shopfront','steel',5.62,5.66,-.62,-.56,-1.75,-.75);b.ring(k+' shopfront','steel',2.72,-.86,.05,.018,-.53,-.52,16)
# festoon strings over the front
for i in range(30):
    x=.5+i*.275;d=.3+((i*37)%11)*.06;
    for j in range(3+i%3):b.box('Festoon lights','bulb',x-.008,x+.008,Y0-.17,Y0-.155,3.8-j*.55-d*.3,3.825-j*.55-d*.3)
for i in range(22):b.box('Festoon lights','bulb',1.4+i*.28,1.43+i*.28,Y0-.05,Y0-.02,.47-(i%3)*.03,.55)
# ---- passage and upstairs lobby between the shops ----
p='Passage';b.mat('shade',0x4a4844,.9);b.mat('bike',0x23262b,.35,.3);b.mat('bikered',0x7c2424,.35);b.mat('chrome',0xb8babc,.3,.8)
for i in range(4):
    bx,by=10.45+i*.32,.9+i*.55
    for d in(-.32,.32):b.ring(p,'bike',bx+d*1.1,G+.3,.2,.08,by-.04,by+.04,16)
    b.box(p,'bikered' if i%2 else 'bike',bx-.22,bx+.12,by-.12,by+.12,G+.62,G+.86);b.box(p,'bike',bx+.05,bx+.48,by-.11,by+.11,G+.7,G+.8);b.box(p,'chrome',bx-.18,bx+.2,by-.1,by+.1,G+.28,G+.6);b.tube(p,'chrome',[(bx-.36,by,G+.3),(bx-.2,by,G+.98)],.03,6);b.tube(p,'bike',[(bx-.2,by-.3,G+1.0),(bx-.2,by+.3,G+1.0)],.018,6);b.ring(p,'chrome',bx-.27,G+.88,0,.08,by-.05,by+.05,12)
b.box(p,'shade',8.64,11.7,3.4,3.5,G,4.1);b.box(p,'white',8.64,8.8,YW,3.4,G,4.1);b.box(p,'shade',8.7,11.7,.9,3.4,3.0,3.06);b.box(p,'beige',8.64,9.35,-.3,1.4,-.02,.75);b.box(p,'white',9.35,11.7,1.4,3.4,.0,.2)
for i in range(9):b.box(p,'trim',8.85,10.0,1.6+i*.2,1.8+i*.2,G+i*.18,G+.18+i*.18)
railing(8.7,9.3,-.28,.75,.5);b.box(p,'red',9.3,9.9,1.38,1.4,.02,.3)
for i in range(13):
    x=8.95+i*.21
    for j in range(5+i%4):b.box('Festoon lights','bulb',x-.008,x+.008,-.95,-.935,2.75-j*.42-(i%3)*.1,2.775-j*.42-(i%3)*.1)
c='Tenant boards';b.box(c,'trim',9.2,13.7,-.64,-.56,3.9,5.36);q(c,'insurance',9.21,13.68,4.1,5.35,-.645,U);b.box(c,'trim',8.6,11.56,-1.24,-1.16,2.95,4.07);q(c,'ethihad',8.61,11.55,2.96,3.84,-1.245,U)
b.box(c,'trim',13.37,15.82,-.1,-.02,5.48,6.4);q(c,'dental',13.4,15.8,5.51,6.37,-.105,U);b.face(c,'dental2',[(16.0,-.35,5.45),(17.31,-.35,5.08),(17.5,-.35,5.89),(16.21,-.35,6.27)],U)
# ---- Outfit ----
o='Outfit';F=-2.78;x0,x1=11.61,18.35;zb,zt=3.31,4.34;zs=2.98;K=(F+15.95246)/(15.95246-1.664);SX=lambda x:10.46323+(x-10.46323)*K;SZ=lambda z:1.72781+(z-1.72781)*K
c=o+' sign box';B0=-1.29
b.face(c,'acp',[(x0,F,zb),(x1,F,zb),(x1,F,zt),(x0,F,zt)]);b.face(c,'acp',[(x0,F,zt),(x1,F,zt),(x1,.6,zt),(x0,.6,zt)])
b.face(c,'acp',[(x0-.1,B0,zs),(x0,F,zb),(x0,F,zt),(x0-.1,B0,zt)]);b.face(c,'acp',[(x0-.1,.6,zs),(x0-.1,B0,zs),(x0-.1,B0,zt),(x0-.1,.6,zt)])
b.face(c,'acp',[(x0-.1,B0,zs),(x1-.2,B0,zs),(x1,F,zb),(x0,F,zb)]);b.face(c,'acp',[(x0-.1,.6,zs),(x1-.2,.6,zs),(x1-.2,B0,zs),(x0-.1,B0,zs)]);b.face(c,'acp',[(x1,F,zb),(x1-.2,B0,zs),(x1-.2,.6,zs),(x1-.2,.6,zt),(x1,F,zt)])
for a in(SX(14.75),SX(16.9)):b.box(c,'seam',a,a+.01,F-.014,F,zb,zt)
def star(cx,cz,R,y,comp,M=None):
    for i in range(4):
        a=i*math.pi/4;d,e=math.cos(a),math.sin(a);w=R*.105;P=[(cx+d*R+e*w,cz+e*R-d*w),(cx+d*R-e*w,cz+e*R+d*w),(cx-d*R-e*w,cz-e*R+d*w),(cx-d*R+e*w,cz-e*R-d*w)];b.prism(comp,'red',P,y-.05-i*.002,y)
star(SX(13.68),SZ(4.05),.48,F-.03,o+' sign');b.text(o+' sign','ink','OUTFIT',SX(14.72),SX(17.48),SZ(3.86),SZ(4.38),F-.03,.06,'Supplemental/Rockwell.ttc',spacing=1.16);b.text(o+' sign','ink','FASHION DESTINATION',SX(14.92),SX(17.42),SZ(3.62),SZ(3.75),F-.03,.03,'Supplemental/Futura.ttc',spacing=1.35)
# upper display window with dressed mannequins
u=o+' upper display';gx0,gx1=11.78,18.35
b.box(u,'lit',gx0,17.9,2.9,3.0,1.0,3.4);b.box(u,'floor',gx0,18.3,-.0,2.9,.98,1.08);b.box(u,'acp',gx0,18.4,-.1,2.9,3.35,3.49);b.box(u,'acp',11.72,11.95,.25,.6,1.05,3.4);b.box(u,'acp',17.85,18.0,.3,.6,1.05,3.4)
for a,d in((gx0,13.9),(13.92,16.1),(16.12,gx1)):b.face(u+' panes','oglass',[(a,.22,1.08),(d,.22,1.08),(d,.22,3.35),(a,.22,3.35)])
b.face(u+' panes','oglass',[(gx1,.22,1.08),(gx1,2.4,1.08),(gx1,2.4,3.35),(gx1,.22,3.35)])
for i in range(9):b.box(u,'light',12.2+i*.66,12.34+i*.66,-1.1,-.96,2.965,2.979)
def dummy(comp,x,y,z,cloth,dress=False,s=1.,cloth2=None):
    n=10;R=lambda r,h,sq=.6:[(x+math.cos(t*2*math.pi/n)*r*s,y+math.sin(t*2*math.pi/n)*r*sq*s,z+h*s) for t in range(n)]
    prof=[(.30,0),(.24,.45),(.15,.92),(.12,1.02),(.17,1.22),(.19,1.38),(.06,1.47)] if dress else [(.15,.86),(.14,1.0),(.18,1.22),(.2,1.38),(.06,1.47)]
    for (r0,h0),(r1,h1) in zip(prof,prof[1:]):
        A,B=R(r0,h0),R(r1,h1)
        for i in range(n):b.face(comp,cloth,[A[i],A[(i+1)%n],B[(i+1)%n],B[i]])
    if not dress:
        for sg in(-1,1):b.tube(comp,cloth2 or 'cloth5',[(x+sg*.08*s,y,z),(x+sg*.075*s,y,z+.88*s)],.075*s,7)
    for sg in(-1,1):b.tube(comp,cloth,[(x+sg*.2*s,y,z+1.36*s),(x+sg*.27*s,y-.02,z+1.05*s)],.05*s,6);b.tube(comp,'skin',[(x+sg*.27*s,y-.02,z+1.05*s),(x+sg*.24*s,y-.08,z+.8*s)],.035*s,6)
    b.tube(comp,'skin',[(x,y,z+1.45*s),(x,y,z+1.54*s)],.045*s,6)
    for (r0,h0),(r1,h1) in zip([(.02,1.5),(.085,1.57),(.1,1.66),(.07,1.75)],[(.085,1.57),(.1,1.66),(.07,1.75),(.01,1.78)]):
        A,B=R(r0,h0,1),R(r1,h1,1)
        for i in range(n):b.face(comp,'skin',[A[i],A[(i+1)%n],B[(i+1)%n],B[i]])
for i,(x,cl,d,c2) in enumerate(((12.1,0,1,0),(12.95,1,1,0),(13.65,2,1,0),(14.5,3,1,0),(15.3,4,0,8),(16.1,6,0,8),(16.75,5,0,5),(17.55,7,0,5))):dummy(u,x,.95,1.08,f'cloth{cl}',bool(d),1.12,f'cloth{c2}')
# category strip
t=o+' category strip';b.box(t,'acp',11.68,18.15,-1.261,.4,.3,1.0);b.face(t,'acp',[(11.68,-1.26,.3),(11.68,-1.26,1.0),(10.75,1.0,1.0),(10.75,1.0,.3)][::-1]);b.box(t,'frame',11.68,18.15,-1.275,-1.26,.96,1.02)
for n_,m,a,d in(('WEDDINGS','cw',11.91,12.97),('GENTS','cg',13.14,14.2),('BOYS','cb',14.33,15.4),('GIRLS','cp',15.53,16.6),('KIDS','ck',16.73,17.8)):
    b.box(t,m,a,d,-1.3,-1.26,.52,.86);w=len(n_)*.115;b.text(t,'acp',n_,(a+d)/2-w/2,(a+d)/2+w/2,.62,.76,-1.3,.012,'Supplemental/Rockwell.ttc')
# street level: poster wall, glazed front with open entrance, lit shop
g=o+' shopfront';b.box(g,'acp',11.6,18.0,-1.2,3,.22,.3);b.box(g,'acp',11.6,13.12,-1.15,3.3,G,.3);q(g,'festival',11.62,13.08,G+.12,.26,-1.155,U)
b.box(g,'acp',13.1,18.1,-1.35,-.6,G,G+.2);b.box(g,'acp',17.95,18.12,-1.2,3,G,.3);b.box(g,'floor',13.1,18,-.6,4,G+.15,G+.2);b.box(g,'lit',13.1,18,4,4.1,G,.3)
b.glazing(g,'frame','oglass',13.15,14.6,G+.2,.22,-1.1,[13.88],(),.05,.06);b.glazing(g,'frame','oglass',16.12,17.95,G+.2,.22,-1.1,[16.7,17.28],[-.9],.05,.06);b.box(g,'frame',14.6,14.66,-1.1,-1.04,G+.2,.22);b.box(g,'frame',16.06,16.12,-1.1,-1.04,G+.2,.22);b.box(g,'frame',14.6,16.12,-1.1,-1.02,.1,.22);b.face(g+' panes','oglass',[(14.7,-1.06,G+.2),(15.2,-1.06,G+.2),(15.2,-1.06,.1),(14.7,-1.06,.1)])
for i in range(8):b.box(g,'light',13.3+i*.6,13.5+i*.6,-.7+(i%2)*1.2,-.5+(i%2)*1.2,.2,.215)
b.box(g,'floor',14.7,15.9,.6,1.2,G+.2,G+1.2)
dummy(g,13.5,-.75,G+.2,'cloth4',False,1.05,'cloth8');dummy(g,14.2,-.6,G+.2,'cloth7',False,1.05,'cloth5')
for i,x in enumerate((16.4,16.98,17.6)):dummy(g,x,-.75,-.86,f'cloth{(3,6,5)[i]}',False,.62,'cloth5');dummy(g,x,-.75,G+.2,f'cloth{(5,2,6)[i]}',i<2,.72,'cloth5')
for r_ in range(3):
    for i in range(12):b.box(g,f'cloth{(i*5+r_)%9}',13.4+i*.36,13.65+i*.36,3.4,3.7,G+.5+r_*.75,G+1.05+r_*.75)
# garden wall with the brand panel
w='Garden wall';b.prism(w,'stone',[(18.35,G-.3),(21.0,G-.3),(21.0,1.35),(18.35,.38)],-.6,-.35,True);b.box(w,'brick',18.84,19.95,-.68,-.6,-1.55,.42);b.box(w,'ink',18.77,20.02,-.64,-.6,-1.62,.49);star(19.39,-.32,.44,-.69,w);b.text(w,'ink','OUTFIT',18.93,19.88,-1.42,-1.08,-.69,.04,'Supplemental/Rockwell.ttc',bold=.012);b.box(w,'grass',18.3,21.2,-2.1,-.62,G-.02,G+.12)
b.box('Forecourt','pave',.0,21,-4.4,YW+3,G-.16,G-.0)
b.distant('Outfit shopfront','lit',11.8,18.3,.6,.7,1.08,3.3)
for i_,x_ in enumerate((12.1,12.95,13.65,14.5,15.3,16.1,16.75,17.55)):b.distant('Outfit sign box',f'cloth{(0,1,2,3,5,5,5,7)[i_]}',x_-.2,x_+.2,.5,.6,1.2,2.8)
b.farskip={('Outfit shopfront',f'cloth{i}') for i in range(9)}|{('Outfit shopfront','skin'),('Passage','bike'),('Passage','bikered'),('Passage','chrome'),('Qatar Gold shopfront','steel')}
b.far={'White block','Roof','Balcony slab','Columns','Casement windows','Casement windows panes','Qatar Gold','Qatar Gold sign','Qatar Gold shopfront','Tenant boards','Outfit sign box','Outfit sign','Outfit category strip','Outfit shopfront','Garden wall','Passage','Outfit upper display panes'}
b.pole(19.3,-3.2,G-.3,5.3)
b.pole(-.1,-2.2,G-.3,6.3)
b.finish(G)
