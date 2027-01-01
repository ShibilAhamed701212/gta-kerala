"""Bekal Fort, measured from open-licence photographs (Wikimedia Commons, see SOURCES in each info.json) and built as four pieces:
  bekal-fort-gate     the landward front: two round bastions, curtains, gatehouse, causeway and dry ditch
  bekal-fort-tower    the observation tower with its long ramp
  bekal-fort-wall     24 m of curtain with wall walk and humped battlements; ends are open so pieces join end to end
  bekal-fort-bastion  24 m of curtain with a round sea bastion and arched gun ports; joins the same way
bash run.sh bekal.py            builds all four;   PIECE=tower bash run.sh bekal.py shots   builds one and draws it (into $SHOTS)"""
import sys,os;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from lm import *
import random
def start(seed):
    l=L();random.seed(seed);M=lambda n,t,uv,r=.93,ns=1.:l.mat(n,tex=T/(t+'.jpg'),nor=T/(t+'_n.jpg'),rough=r,uv=uv,ns=ns)
    M('stone','lat',6.4);M('darkstone','latd',6.4);M('paving','latp',5.2);M('earth','earth',5.,ns=.6);l.mat('drygrass',tex=T/'drygrass.jpg',rough=1,uv=4.);l.mat('weed',0x5f6b32,rough=.9,two=True);l.mat('straw',0x9a8a55,rough=.95,two=True)
    l.mat('steel',0x9da2a0,rough=.4,metal=.7);l.mat('gatered',0x8a3b27,rough=.6);return l
def hole(c,w,z0,h,kind='slot'):
    """An opening through a wall: slot = open to the sky, point = gabled loophole, rect, arch. Returns (x0,x1,low,top function or None)."""
    a,e=c-w/2,c+w/2
    if kind=='slot':return(a,e,z0,None,[])
    if kind=='rect':return(a,e,z0,lambda x:z0+h,[])
    if kind=='point':return(a,e,z0,lambda x:z0+h-abs(x-c)*1.1,[c])
    n=10 if w>.6 else 4;r=w/2;return(a,e,z0,lambda x:z0+h-r+math.sqrt(max(r*r-(x-c)**2,0)),[c-r*cos(pi*i/n) for i in range(1,n)])
def wall(l,m,x0,x1,z0,z1,t,holes=(),xf=None,batter=0.,top=None,step=2.4,zs=(),back='stone',cap='darkstone',ends=True,u0=0.,rough=.05,face=True,t1=None):
    """Masonry wall, front at y=0 leaning back by `batter` per metre, t thick at the top, real openings, slightly uneven top."""
    xf=xf or(lambda x,y,z:(x,y,z));K=6.4;S={x0,x1};n=max(1,round((x1-x0)/step));S|={x0+(x1-x0)*i/n for i in range(n+1)}
    for a,e,_,_,q in holes:S|={a,e,*q}
    S=sorted({round(s,5) for s in S if x0-1e-6<=s<=x1+1e-6});J={s:random.uniform(-rough,rough) for s in S};T_=lambda x:(top(x) if top else z1)+J.get(x,0);yf=lambda z:(z-z0)*batter;B=(z1-z0)*batter+t
    def q(mm,P,uv,side=None):l.f(mm,[xf(*p) for p in P],[(u/K,v/K) for u,v in uv])
    for a,e in zip(S,S[1:]):
        if e-a<1e-4:continue
        c=(a+e)/2;H=sorted((h for h in holes if h[0]<=c<=h[1]),key=lambda h:h[2]);lo=(z0,z0);open_=False;R=[]
        for h in H:
            if h[2]>lo[0]:R.append((lo,(h[2],h[2])))
            if h[3] is None:open_=True;q('darkstone',[(a,yf(h[2]),h[2]),(e,yf(h[2]),h[2]),(e,B,h[2]),(a,B,h[2])],[(a,0),(e,0),(e,t),(a,t)]);break
            q('darkstone',[(a,yf(h[2]),h[2]),(e,yf(h[2]),h[2]),(e,B,h[2]),(a,B,h[2])],[(a,0),(e,0),(e,t),(a,t)])
            lo=(h[3](a),h[3](e));q('darkstone',[(a,B,lo[0]),(e,B,lo[1]),(e,yf(lo[1]),lo[1]),(a,yf(lo[0]),lo[0])],[(a,0),(e,0),(e,t),(a,t)])
        if not open_:
            R.append((lo,(T_(a),T_(e))));A,E_=T_(a),T_(e);q(cap,[(a,yf(A),A),(e,yf(E_),E_),(e,B,E_),(a,B,A)],[(a,0),(e,0),(e,t),(a,t)])
        for lo,hi in R:
            Z=[lo]+[(z,z) for z in zs if max(lo)+.02<z<min(hi)-.02]+[hi]
            for p,r in zip(Z,Z[1:]):
                if face:q(m,[(a,yf(p[0]),p[0]),(e,yf(p[1]),p[1]),(e,yf(r[1]),r[1]),(a,yf(r[0]),r[0])],[(u0+a,p[0]),(u0+e,p[1]),(u0+e,r[1]),(u0+a,r[0])])
                if back:q(back,[(e,B,p[1]),(a,B,p[0]),(a,B,r[0]),(e,B,r[1])],[(-e,p[1]),(-a,p[0]),(-a,r[0]),(-e,r[1])])
    for a,e,z,f,_ in holes:      # the sides of each opening
        for x,s in((a,1),(e,-1)):
            if not x0-1e-6<=x<=x1+1e-6:continue
            h=f(x) if f else T_(round(x,5))
            if h-z<.01:continue
            P=[(x,yf(z),z),(x,B,z),(x,B,h),(x,yf(h),h)];U=[(0,z),(t,z),(t,h),(0,h)];q('darkstone',P if s<0 else P[::-1],U if s<0 else U[::-1])
    if ends:
        for x,s in((x0,1),(x1,-1)):
            h=T_(x);P=[(x,yf(z0),z0),(x,B,z0),(x,B,h),(x,yf(h),h)];U=[(0,z0),(B,z0),(B,h),(0,h)];q(m,P[::-1] if s>0 else P,U[::-1] if s>0 else U)
def course(l,x0,x1,z,xf,out=.07,h=.16,step=2.4,y=0.):
    """projecting string course"""
    n=max(1,round((x1-x0)/step))
    for i in range(n):
        a,e=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n
        for P in([(a,y-out,z),(e,y-out,z),(e,y-out*.8,z+h),(a,y-out*.8,z+h)],[(a,y-out*.8,z+h),(e,y-out*.8,z+h),(e,y+.1,z+h+.03),(a,y+.1,z+h+.03)],[(a,y+.05,z),(e,y+.05,z),(e,y-out,z),(a,y-out,z)]):l.f('darkstone',[xf(*p) for p in P],[(p[0]/6.4,(p[2]+p[1])/6.4) for p in P])
def rnd(cx,cy,R):
    """round plan: x runs along the wall at radius R(0), angle 0 faces the front"""
    R0=R(0);return lambda x,y,z:(cx+(R(z)-y)*sin(x/R0),cy-(R(z)-y)*cos(x/R0),z)
def disc(l,m,cx,cy,r,z,n=40,rings=1,poly=None):
    for i in range(n):
        a,b=tau*i/n,tau*(i+1)/n;l.f(m,[(cx,cy,z),(cx+r*sin(b),cy-r*cos(b),z),(cx+r*sin(a),cy-r*cos(a),z)][::-1],[(0,0),(r*sin(a)/6.4,r*cos(a)/6.4),(r*sin(b)/6.4,r*cos(b)/6.4)])
def paved(l,cx,cy,r0,r1,z,n=48):
    """paving laid in rings, as on the tower"""
    k=max(1,round((r1-r0)/1.6))
    for j in range(k):
        a0,a1=r0+(r1-r0)*j/k,r0+(r1-r0)*(j+1)/k
        for i in range(n):a,b=tau*i/n,tau*(i+1)/n;P=lambda r,t:(cx+r*sin(t),cy-r*cos(t),z);l.f('paving',[P(a1,a),P(a1,b),P(a0,b),P(a0,a)],[(a*r1/6.4,a1/6.4),(b*r1/6.4,a1/6.4),(b*r1/6.4,a0/6.4),(a*r1/6.4,a0/6.4)])
def tuft(l,x,y,z,h,n=7,m=None):
    l.near=True
    for i in range(n):
        a=random.uniform(0,tau);d=h*random.uniform(.25,.8);w=random.uniform(.012,.03);H_=h*random.uniform(.6,1.1);X,Y=x+random.gauss(0,h*.3),y+random.gauss(0,h*.3);l.f(m or random.choice(('straw','straw','weed')),[(X-w*sin(a),Y+w*cos(a),z),(X+w*sin(a),Y-w*cos(a),z),(X+d*cos(a),Y+d*sin(a),z+H_)],[(0,0),(1,0),(.5,1)])
    l.near=False
def wallweeds(l,xf,x0,x1,z0,z1,n):
    """little plants rooted in the joints"""
    l.near=True
    for _ in range(n):
        x,z=random.uniform(x0,x1),random.uniform(z0,z1);s=random.uniform(.05,.16)
        for i in range(4):a=random.uniform(0,tau);P=[xf(x,-.01,z),xf(x+s*cos(a)-.03,-s*.8,z+s*sin(a)),xf(x+s*1.2*cos(a),-s*1.1,z+s*1.2*sin(a)+.02),xf(x+s*cos(a)+.03,-s*.7,z+s*sin(a)+.03)];l.f('weed',P,[(0,0),(1,0),(1,1),(0,1)])
    l.near=False
def steps(l,x0,x1,y0,z0,y1,z1,m='paving',n=None):
    """solid flight rising from (y0,z0) to (y1,z1)"""
    n=n or max(1,round(abs(z1-z0)/.2));d=(y1-y0)/n;h=(z1-z0)/n
    for i in range(n):
        a,b=y0+d*i,y0+d*(i+1);l.box(m,x0,x1,min(a,b),max(a,b),z0-.02,z0+h*(i+1),'t');l.f(m,[(x0,min(a,b),z0+h*(i+1)),(x1,min(a,b),z0+h*(i+1)),(x1,max(a,b),z0+h*(i+1)),(x0,max(a,b),z0+h*(i+1))])
SRC='Wikimedia Commons, used for measuring only, never as textures: '
def bastion(l,cx,cy,zb,zt,Rb,Rt,floor,slots,loops=()):
    """Round battered bastion, slightly hollow in profile, with string course, deep gun slots and loopholes. slots/loops are angles in degrees."""
    H_=zt-zb;R=lambda z:Rt+(Rb-Rt)*max(0,1-(z-zb)/H_)**1.35;R0=R(0);xf=rnd(cx,cy,R);C=R0*pi;r=lambda d:math.radians(d)*R0;par=zt-1.75
    hs=[hole(r(a),.42,par+.25,0,'slot') for a in slots]+[hole(r(a),.16,par+.45,.34,'rect') for a in loops]
    wall(l,'stone',-C,C,zb,par,.01,xf=xf,step=1.,zs=[zb+H_*k for k in(.12,.3,.5,.68)],back=None,ends=False,rough=0)
    wall(l,'darkstone',-C,C,par,zt,.75,hs,xf=xf,step=1.,ends=False,back='stone')
    course(l,-C,C,par-.1,xf,.05,.12,step=1.);course(l,-C,C,zb+H_*.16,xf,.045,.12,step=1.)
    disc(l,'paving',cx,cy,Rt-.3,floor);return xf,R
def gate():
    l=start(11);G=.5                       # causeway and court are half a metre above the road
    XB=25.5;YB=1.0;ZT=8.3
    for s in(-1,1):
        xf,R=bastion(l,s*XB,YB,-.35,ZT,4.75,3.35,ZT-1.95,[s*-28,s*38,s*100,s*-100],[-60,-8,14,62,s*75]);wallweeds(l,xf,-9,9,.3,8,45)
        # ground heaped round the foot, falling to the ditch on the gate side
        for i in range(28):
            a,b=tau*i/28,tau*(i+1)/28;P=lambda t,r,z:(s*XB+r*sin(t),YB-r*cos(t),z);dz=lambda t:-.0-1.1*max(0,-s*sin(t))
            l.f('drygrass',[P(a,7.8,-.05+dz(a)),P(b,7.8,-.05+dz(b)),P(b,4.4,.32),P(a,4.4,.32)])
    def side(s):
        X=lambda x:s*x      # mirrored about the middle; faces flip with it
        # curtain between gatehouse and bastion: string course, two deep slots, small loopholes
        x0,x1=6.1,XB-3.0;q=(lambda x,y,z:(x,.95+y,z)) if s>0 else(lambda x,y,z:(x-x1-x0,.95+y,z));w=x1-x0;m=(lambda x:x) if s>0 else(lambda x:x0+x1-x);top=6.35
        hs=[hole(m(x),.36,top-1.5,0,'slot') for x in(x0+6.3,x0+10.6)]+[hole(m(x),.17,top-1.15,.34,'rect') for x in(x0+1.2,x0+2.7,x0+4.2,x0+8.0,x0+9.2,x0+12.4,x0+13.8)]
        wall(l,'stone',x0,x1,-2.1,top-1.75,.01,[hole(m(x),.17,top-2.45,.5,'rect') for x in(x0+1.6,x0+3.6,x0+7.1,x0+9.6,x0+13.2)][:0],xf=q,batter=.055,zs=[0],back=None,ends=False,rough=0,u0=3*s);yo=(top-1.75+2.1)*.055;q2=lambda x,y,z:q(x,y+yo,z)
        wall(l,'darkstone',x0,x1,top-1.75,top,.8,hs,xf=q2,top=(lambda x:top+.3*(1-(m(x)-x0)/w)**3),ends=False,u0=3*s);course(l,x0,x1,top-1.85,lambda x,y,z:q(x,y+yo-.01,z),.08);course(l,x0,x1,-.75,lambda x,y,z:q(x,y+.07,z),.08)
        for x in(x0+1.6,x0+3.6,x0+7.1,x0+9.6,x0+13.2):      # dark holes under the string course
            a=q(m(x),yo-.1,top-2.5);l.box('darkstone',a[0]-.14,a[0]+.14,a[1]-.03,a[1]+.1,top-2.16,top-2.06);l.f('hole',[(a[0]-.08,a[1]-.012,top-2.6),(a[0]+.08,a[1]-.012,top-2.6),(a[0]+.08,a[1]-.0,top-2.16),(a[0]-.08,a[1]-.0,top-2.16)])
        wallweeds(l,q,x0,x1,-1.5,4,26)
        b=lambda m,a,e,*r:l.box(m,min(X(a),X(e)),max(X(a),X(e)),*r)
        # inside: wall walk, court platform and stairs
        b('stone',x0,x1+1,2.1,5.0,G-.1,4.3,'t');b('paving',x0,x1+1,2.1,5.0,4.3,4.3,'fblr');b('stone',x0,16,5.0,8.2,G-.1,1.25,'t');b('paving',x0,16,5.0,8.2,1.25,1.25,'fblr')
        b('stone',13.6,x1+1.5,5.0,5.45,4.3,5.1) if 0 else None
        steps(l,min(X(10.6),X(12.4)),max(X(10.6),X(12.4)),8.1,1.25,5.0,4.3);steps(l,min(X(7),X(9)),max(X(7),X(9)),9.0,G,8.2,1.25)
        steps(l,min(X(21.6),X(23.9)),max(X(21.6),X(23.9)),13.2,G,4.6,6.35);b('stone',21.15,21.6,4.6,8.2,G-.1,6.6,);b('stone',21.15,21.6,8.2,10.8,G-.1,4.2);b('stone',23.9,24.35,4.9,8.2,G-.1,6.6);b('stone',23.9,24.35,8.2,10.8,G-.1,4.2)
        # gatehouse tower: battered front, solid, straight slab top
        x0,x1=2.55,6.15;q=(lambda x,y,z:(x,y,z)) if s>0 else(lambda x,y,z:(x-x0-x1,y,z));Z=7.9
        wall(l,'stone',x0,x1,-2.1,4.6,.01,xf=q,batter=.05,back=None,ends=False,rough=0);yo=6.7*.05
        wall(l,'darkstone',x0,x1,4.6,Z,.6,[hole((x0+x1)/2+d,.17,5.5,.34,'rect') for d in(-.9,.6)],xf=lambda x,y,z:q(x,y+yo,z),batter=.03,top=(lambda x:Z),ends=False,back=None,rough=.03);course(l,x0,x1,4.5,lambda x,y,z:q(x,y+yo-.01,z),.08)
        a,e=sorted((X(x0),X(x1)))
        for x,inner in((X(x0),True),(X(x1),False)):
            o=(x<0)==inner;P=[(x,0,-2.1),(x,5.6,-2.1),(x,5.6,Z),(x,.435,Z),(x,.335,4.6)];l.f('stone',P if o else P[::-1],[(p[1]/6.4,p[2]/6.4) for p in(P if o else P[::-1])])
        l.f('stone',[(e,5.6,-2.1),(a,5.6,-2.1),(a,5.6,Z),(e,5.6,Z)]);l.f('darkstone',[(a,.43,Z+.0),(e,.43,Z),(e,5.6,Z),(a,5.6,Z)])
        # ditch: floor, causeway wall with two drain arches, low road parapet
        l.f('drygrass',[(a_,y,z) for a_,y,z in([(X(2.9),-9.4,-2.0),(X(15.5),-9.4,-1.6),(X(15.5),1.2,-1.6),(X(2.9),1.2,-2.0)] if s>0 else[(X(15.5),-9.4,-1.6),(X(2.9),-9.4,-2.0),(X(2.9),1.2,-2.0),(X(15.5),1.2,-1.6)])])
        q3=[(X(15.5),-9.4,-1.6),(X(21.5),-9.4,-.12),(X(21.5),1.2,-.1),(X(15.5),1.2,-1.6)];l.f('drygrass',q3 if s>0 else q3[::-1])
        q4=[(X(21.5),-9.4,-.12),(X(33.5),-9.4,-.1),(X(33.5),4,-.1),(X(21.5),4,-.1)];l.f('drygrass',q4 if s>0 else q4[::-1])
        cw=(lambda x,y,z:(2.9+y*-1+.0,-9.4+x if s>0 else -x,z));L_=9.6
        side_=(lambda x,y,z:(2.95-y,x-9.4,z)) if s>0 else(lambda x,y,z:(-2.95+y,.2-x,z))
        wall(l,'stone',0,L_,-2.1,1.05,.5,[hole(4.1,.8,-2.0,1.15,'arch'),hole(5.5,.8,-2.0,1.15,'arch')],xf=side_,back=None,ends=True,step=1.2,cap='paving')
        a,e=sorted((X(2.43),X(2.47)));l.f('stone',[(X(2.45),-9.4,0),(X(2.45),.2,0),(X(2.45),.2,1.05),(X(2.45),-9.4,1.05)][::-1 if s<0 else 1][::-1]);
        for c in(4.1,5.5):
            y=c-9.4 if s>0 else .2-c;l.box('hole',min(X(1.9),X(2.44)),max(X(1.9),X(2.44)),y-.5,y+.5,-2.05,-.7)
        # wall on the road side of the ditch, sweeping round the bastion
        P=[(3.2,-9.5),(9.5,-10.3),(15,-9.9),(21,-9.0),(27,-8.2),(32,-6.2),(34.5,-2.5)];acc=0
        for (xa,ya),(xb,yb) in zip(P,P[1:]):
            A,B_=((X(xa),ya),(X(xb),yb)) if s>0 else((X(xb),yb),(X(xa),ya));d=math.hypot(B_[0]-A[0],B_[1]-A[1]);ux,uy=(B_[0]-A[0])/d,(B_[1]-A[1])/d
            wall(l,'stone',0,d,-2.1,.48,.5,xf=lambda x,y,z:(A[0]+ux*x-uy*y,A[1]+uy*x+ux*y,z),step=1.5,cap='paving',u0=acc,rough=.07,ends=True);acc+=d;e_=[(A[0],min(-14.5,A[1]),0),(B_[0],-14.5,0),(B_[0],B_[1],0),(A[0],A[1],0)];l.f('earth',e_)
        for _ in range(150):x=random.uniform(4,33);y=random.uniform(-8.6,.4);z=-1.9+.0*x if x<15.5 else -1.5+1.45*min(1,(x-15.5)/6);tuft(l,X(x),y,z,random.uniform(.2,.55),5) if not(math.hypot(x-XB,y-YB)<5) else None
        for _ in range(40):x=random.uniform(4,31);tuft(l,X(x),-10.9+random.uniform(-.5,.3),0,random.uniform(.1,.3),5)
    l.mat('hole',0x120d0b,rough=1);side(1);side(-1)
    # arched wall between the towers, set back; the passage is open to the sky behind it
    wall(l,'stone',-2.6,2.6,G-.3,7.95,1.5,[hole(0,4.1,G,5.3,'arch')],xf=lambda x,y,z:(x,1.9+y,z),step=1.3,back='stone',ends=False,rough=.03)
    l.box('darkstone',-2.6,2.6,.5,1.95,6.7,7.95,'b');l.f('darkstone',[(-2.6,1.95,6.7),(2.6,1.95,6.7),(2.6,.5,6.7),(-2.6,.5,6.7)]);l.box('hole',-.1,.1,.47,.52,7.1,7.25)
    for s in(-1,1):      # blocks sloping off the tower fronts, as the photograph shows at both sides of the recess
        for z,o in((6.7,.28),(7.0,.2),(7.3,.12)):l.box('darkstone',min(s*2.2,s*2.9),max(s*2.2,s*2.9),.43-o,.6,z,z+.3)
    # causeway
    l.f('earth',[(-2.45,-9.6,.02),(2.45,-9.6,.02),(2.45,.3,G),(-2.45,.3,G)]);l.f('earth',[(-2.6,.3,G),(2.6,.3,G),(2.6,6,G),(-2.6,6,G)]);l.f('earth',[(-3.2,-14.5,0),(3.2,-14.5,0),(3.2,-9.5,0),(-3.2,-9.5,0)])
    l.f('earth',[(-24.5,5.0,G),(24.5,5.0,G),(24.5,17,G),(-24.5,17,G)])
    for P in([(-24.5,17,G),(24.5,17,G),(28,21,-.03),(-28,21,-.03)],[(24.5,5,G),(28,5,-.03),(28,21,-.03),(24.5,17,G)],[(-28,5,-.03),(-24.5,5,G),(-24.5,17,G),(-28,21,-.03)]):l.f('earth',P)
    # steel gate leaves: one open against the wall, one half closed
    def leaf(x,y,a,w=1.95,h=3.5):
        c,s_=cos(a),sin(a);P=lambda u,z:(x+u*c,y+u*s_,G+.08+z)
        for u in(0,w):l.tube('gatered',[P(u,0),P(u,h)],.04,6)
        for z in(0,h*.33,h*.66,h):l.tube('gatered',[P(0,z),P(w,z)],.037,6)
        for i in range(1,13):l.tube('gatered',[P(w*i/13,0),P(w*i/13,h)],.012,4)
    leaf(-2.0,1.85,math.radians(-83));leaf(2.0,1.85,math.radians(180));l.tube('steel',[(0,1.2,7.95),(0,1.2,9.3)],.03,6);l.box('hole',-.14,.14,1.05,1.3,8.7,9.1)
    for s in(-1,1):l.coll(*sorted((s*6.1,s*22.5)),1.0,5.0,-2.1,4.3);l.coll(*sorted((s*6.1,s*22.5)),1.3,2.2,4.3,6.35);l.coll(s*XB-3.6,s*XB+3.6,YB-3.6,YB+3.6,-.3,6.35);l.coll(*sorted((s*2.55,s*6.15)),.1,5.6,-2.1,7.9);l.coll(*sorted((s*2.45,s*2.95)),-9.4,.2,-2.1,1.05)
    l.coll(-2.45,2.45,-9.6,6,-.1,.25);l.coll(-2.6,2.6,1.9,3.4,5.8,7.95)
    l.export('bekal-fort-gate',dict(title='Bekal Fort, main gate',kind='landmark',origin='road level under the middle of the gatehouse front; the ditch goes 2.1 m below, so cut the terrain there or leave it covered',photos=SRC+'Pgsdas CC BY-SA 3.0; TP Radhakrishnan, Pragathi BH, Phadke09 CC BY-SA 4.0',measured='Shape and proportions of the front from Pgsdas\'s panorama and TP Radhakrishnan\'s photographs 36, 38, 40; metres estimated from the people in them',designed='Ditch beyond the photographs, stairs to the far bastion'))
def tower():
    l=start(12);N=8;CX,CY=-12.5,0;ZT=12.0;FL=10.65;R=lambda z:9.7-.11*min(z,4.8)-.27*max(0,z-4.8);R0=R(0);W=2*R0*math.tan(pi/N);off=.5
    def xf(x,y,z):      # eight flat sides
        k=math.floor(x/W+.5);u=x-k*W;a=k*tau/N;r=R(z)-y;f=u/(W/2)*r*math.tan(pi/N);return(CX+r*sin(a)+f*cos(a),CY-r*cos(a)+f*sin(a),z)
    X0,X1=-W*N/2+W/2*0,W*N/2;st=W/4
    wall(l,'stone',X0,X1,-.3,4.8,.01,xf=xf,step=st,zs=[2.3],back=None,ends=False,rough=0);wall(l,'stone',X0,X1,4.8,FL-.1,.01,xf=lambda x,y,z:xf(x,y+.05,z),step=st,back=None,ends=False,rough=0);course(l,X0,X1,4.72,xf,.08,step=st)
    gap=2*W          # the ramp comes in on the right
    hs=[hole(k*W+d,.62,FL+.12,0,'slot') for k,d in((0,-2.2),(0,1.6),(1,-1.9),(1,1.9),(-1,-2.4),(-1,1.4),(-2,-1.8),(-2,2.0),(-3,-1.8),(-3,1.9),(3,-1.8),(3,1.9))];par=lambda a,e:wall(l,'darkstone',a,e,FL-.1,ZT,.8,[h for h in hs if a<h[0]<e],xf=lambda x,y,z:xf(x,y+.05,z),step=st,zs=[])
    hs=[h for h in hs];par(X0,gap-W*.42);par(gap+W*.42,X1);course(l,X0,X1,FL-.2,lambda x,y,z:xf(x,y+.05,z),.07,step=st)
    for h in hs:       # steel bars across the gaps
        for z in(.45,.85):l.tube('steel',[xf(h[0],.4,FL+z),xf(h[1],.4,FL+z)],.02,5)
    paved(l,CX,CY,0.01,R(FL)-.3,FL,50);l.lathe('stone',[(2.1,FL),(2.05,FL+.55)],36,c=(CX,CY));paved(l,CX,CY,.01,2.06,FL+.55,36)
    wallweeds(l,xf,X0,X1,.2,9.5,110)
    RI=7.3;xa,xb,hw=CX+6.2,25.5,2.9;zr=lambda x:FL-(FL-.05)*max(0,(x-(CX+RI)))/(xb-CX-RI)      # ramp
    n=22
    for s in(-1,1):
        def side(x,y,z):return(x,CY-hw-.45*(1-z/FL)+y,z) if s<0 else(xa+xb-x,CY+hw+.45*(1-z/FL)-y,z)
        zz=(lambda x:zr(x)) if s<0 else(lambda x:zr(xa+xb-x));wall(l,'stone',xa,xb,-.3,FL,.01,xf=side,top=lambda x:zz(x)+.18,step=1.6,back=None,ends=False,rough=.02,zs=[])
    for i in range(n):
        a,e=xa+(xb-xa)*i/n,xa+(xb-xa)*(i+1)/n;l.f('paving',[(a,-hw,zr(a)),(e,-hw,zr(e)),(e,hw,zr(e)),(a,hw,zr(a))],[(-a/6.4,0),(-e/6.4,0),(-e/6.4,hw*2/6.4),(-a/6.4,hw*2/6.4)][:4])
        for s in(-1,1):
            y0,y1=sorted((s*(hw-.02),s*(hw-.42)));P=[(a,y0,zr(a)+.2),(e,y0,zr(e)+.2),(e,y1,zr(e)+.2),(a,y1,zr(a)+.2)];l.f('darkstone',P);yi=s*(hw-.42);P=[(a,yi,zr(a)),(e,yi,zr(e)),(e,yi,zr(e)+.2),(a,yi,zr(a)+.2)];l.f('darkstone',P if s>0 else P[::-1])
    l.box('stone',xb-.02,xb+.02,-hw-.45,hw+.45,-.3,.2)
    for s in(-1,1):
        y=s*(hw-.22);a=CX+RI+.1
        for h in(.55,1.1):l.tube('steel',[(a,y,zr(a)+.18+h),(xb,y,zr(xb)+.18+h)],.024,6)
        k=34
        for i in range(k+1):x=a+(xb-a)*i/k;l.tube('steel',[(x,y,zr(x)+.15),(x,y,zr(x)+1.28)],.02,5)
    for _ in range(160):
        a=random.uniform(0,tau);tuft(l,CX+9.9*cos(a),CY+9.9*sin(a),0,random.uniform(.12,.4),5) if abs(a if a<pi else a-tau)>.35 else None
    for _ in range(140):x=random.uniform(-2,25);tuft(l,x,random.choice((-1,1))*(hw+.6+random.random()*.25),0,random.uniform(.1,.35),5)
    for a,e,z in((CX-7.2,CX+7.2,FL),):l.coll(a,e,-7.2,7.2,0,z)
    for k in range(2,23):q=k*tau/24;x,y=CX+6.95*cos(q),CY+6.95*sin(q);l.coll(x-.85,x+.85,y-.85,y+.85,FL,ZT)
    for i in range(12):a=CX+RI+(xb-CX-RI)*i/12;e=CX+RI+(xb-CX-RI)*(i+1)/12;l.coll(a,e,-hw,hw,0,(zr(a)+zr(e))/2)
    l.export('bekal-fort-tower',dict(title='Bekal Fort, observation tower',kind='landmark',origin='on the ground under the middle of tower and ramp',photos=SRC+'Adilakv, Prathvi Acharya, TP Radhakrishnan, Ajeeshkumar4u, Ranjithsiji, Vijayanrajapuram CC BY-SA 4.0; Sivahari CC BY-SA 3.0',measured='Shape, slopes, ledge, gaps and ramp from Adilakv\'s and Prathvi Acharya\'s photographs; height about 12 m, estimated from visitors on the ramp',designed='Number of gaps on the side away from the cameras'))
HF=4.6                       # height of the wall walk
def hump(c,p=1.55,z=HF):return lambda x:z+1.42+.5*max(0,1-abs(((x-c)/p)%1*2-1)**2.2)
def curtain(l,x0,x1,u0=0):
    """plain curtain: battered face, wall walk, battlements with rounded humps between tall gabled loopholes and two rows of small holes"""
    b=.1;yo=(HF-.1+.3)*b;xf=lambda x,y,z:(x,y,z);wall(l,'stone',x0,x1,-.3,HF-.1,.01,xf=xf,batter=b,zs=[1.6],back=None,ends=False,rough=0,u0=u0);P=lambda x,y,z:(x,y+yo,z);p=1.55;c=x0+.5*p;n=round((x1-x0)/p);p=(x1-x0)/n;L_=[]
    for i in range(n):
        L_.append(hole(x0+(i+.5)*p,.24,HF+.75,.85,'point'))
        L_.append(hole(x0+(i+.5)*p-.45,.44,HF+.03,.6,'point') if i%2 else hole(x0+(i+.5)*p-.45,.26,HF+.12,.34,'point'));L_.append(hole(x0+(i+.5)*p+.42,.13,HF+.5,.12,'rect'))
    f=lambda x:HF+1.5+.55*(1-(1-abs(((x-x0)/p)%1*2-1))**1.7)
    wall(l,'darkstone',x0,x1,HF-.1,HF+2,.62,L_,xf=P,top=lambda x:f(min(max(x,x0),x1)),step=p/8,ends=False,rough=.015,u0=u0);course(l,x0,x1,HF-.2,lambda x,y,z:(x,y+yo-.01,z),.09)
    l.f('paving',[(x0,yo+.6,HF),(x1,yo+.6,HF),(x1,4.3,HF),(x0,4.3,HF)]);l.f('stone',[(x1,4.3,-.3),(x0,4.3,-.3),(x0,4.3,HF+.02),(x1,4.3,HF+.02)]);return yo
def ends(l,x):
    for s in(-1,1):
        P=[(s*x,0,-.3),(s*x,4.3,-.3),(s*x,4.3,HF),(s*x,.47,HF)];l.f('stone',P if s>0 else P[::-1])
def pieces(l,A,B):
    for _ in range(60):x=random.uniform(A,B);tuft(l,x,-.15-random.random()*.3,0,random.uniform(.12,.4),5)
def straight():
    l=start(13);curtain(l,-12.4,12.4);ends(l,12.4);wallweeds(l,lambda x,y,z:(x,(z+.3)*.1+y,z),-12,12,.3,4.3,60);pieces(l,-12,12)
    for s in(1,):steps(l,6.2,8.2,8.9,0,4.3,HF)
    l.coll(-12.4,12.4,.3,4.3,0,HF);l.coll(-12.4,12.4,.45,1.1,HF,HF+1.9);l.coll(6.2,8.2,4.3,6.6,0,HF*.6)
    l.export('bekal-fort-wall',dict(title='Bekal Fort, 24.8 m of wall',kind='landmark',origin='on the ground at the foot of the outer face, in the middle; copies join every 24.8 m',photos=SRC+'TP Radhakrishnan, Kondephy, Phadke09 CC BY-SA 4.0; Vinayaraj CC BY-SA 3.0',measured='Battlements, loopholes and wall walk from TP Radhakrishnan\'s photographs 4, 5, 10, 11, 13; height about 6.5 m, estimated',designed='Inner face and stairs'))
def seabastion():
    l=start(14);a=6.2;curtain(l,-12.4,-a,0);curtain(l,a,12.4,a);ends(l,12.4);Rb=7.4;R=lambda z:Rb-.13*min(z,HF)-.05*max(0,z-HF);CY=2.6;R0=R(0);xf=rnd(0,CY,R);C=R0*pi*.5;r=lambda d:math.radians(d)*R0;Z=HF+2.55
    wall(l,'stone',-C,C,-.3,HF-.1,.01,xf=xf,step=1.,zs=[1.6,3.],back=None,ends=False,rough=0)
    G3=(-52,0,52);rest=[hole(r(d),.24,HF+.75,.62,'point') for d in(-74,-34,-18,18,34,74)]+[hole(r(d),.15,HF+.95,.17,'rect') for d in(-64,-40,-25,-11,11,25,40,64)]+[hole(r(d),.5,HF+1.2,0,'slot') for d in(-84,84)]
    wall(l,'darkstone',-C,C,HF-.1,Z,.34,[hole(r(d),.55,HF+.5,.85,'arch') for d in G3]+rest,xf=xf,step=.8,back='stone',ends=True,rough=0);course(l,-C,C,HF-.2,xf,.06,.12,step=1.)
    wall(l,'darkstone',-C,C,HF-.1,Z,.56,[hole(r(d),1.5,HF+.04,1.5,'arch') for d in G3]+rest,xf=lambda x,y,z:xf(x,y+.34,z),step=.8,back='stone',ends=True,rough=0,face=False)
    for d in(-52,0,52):      # ring of wedge stones round each gun port, inside and out
        for k in range(13):
            a0,a1=pi*k/13,pi*(k+1)/13;Q=[(r(d)-q*cos(v),.93,HF+.79+q*sin(v)) for q,v in((.75,a0),(1.02,a0+.02),(1.02,a1-.02),(.75,a1))][::-1];l.f('stone',[xf(*p) for p in Q],[((k%3+p[0])/6.4,(p[2]+k*.3)/6.4) for p in Q])
    n=30;rr=R(HF)-.7
    for i in range(n):t0,t1=-pi/2+pi*i/n,-pi/2+pi*(i+1)/n;l.f('paving',[(0,CY,HF+.005),(rr*sin(t0),CY-rr*cos(t0),HF+.005),(rr*sin(t1),CY-rr*cos(t1),HF+.005)])
    l.f('paving',[(-a,CY,HF),(a,CY,HF),(a,4.3,HF),(-a,4.3,HF)]);l.f('stone',[(a,4.3,-.3),(-a,4.3,-.3),(-a,4.3,HF+.02),(a,4.3,HF+.02)])
    for s in(-1,1):b0,b1=sorted((s*5.7,s*6.85));l.box('darkstone',b0,b1,.47,CY+.6,HF-.1,HF+2.3,'b')
    l.f('paving',[(-7.2,.4,HF-.012),(7.2,.4,HF-.012),(7.2,CY+.2,HF-.012),(-7.2,CY+.2,HF-.012)]);wallweeds(l,xf,-C,C,.3,4.5,60)
    for _ in range(90):t=random.uniform(-pi/2,pi/2);tuft(l,(Rb+.2)*sin(t),CY-(Rb+.2)*cos(t),0,random.uniform(.12,.45),5)
    l.coll(-12.4,12.4,.3,4.3,0,HF);l.coll(-5.6,5.6,-3.2,.4,0,HF)
    for s in(-1,1):l.coll(*sorted((s*6.2,s*12.4)),.45,1.1,HF,HF+1.9)
    for k in range(-4,5):t=k*pi/9;x,y=(R(HF)-.4)*sin(t),CY-(R(HF)-.4)*cos(t);l.coll(x-.8,x+.8,y-.8,y+.8,HF,Z) if k not in(-3,0,3) else l.coll(x-.8,x+.8,y-.8,y+.8,HF,HF+.5)
    l.export('bekal-fort-bastion',dict(title='Bekal Fort, sea bastion with wall',kind='landmark',origin='on the ground at the foot of the outer wall face, in the middle; joins bekal-fort-wall every 24.8 m',photos=SRC+'TP Radhakrishnan CC BY-SA 4.0; Vinayaraj CC BY-SA 3.0',measured='Gun ports, loopholes and parapet from TP Radhakrishnan\'s photographs 14 to 17; outside from Vinayaraj\'s beach photograph; sizes estimated',designed='Inner face below the wall walk'))
V=dict(gate=[('g-front',(1.2,-31,1.75),(0,0,3.3),.5,(1900,560)),('g-left',(-41,-17,1.9),(-20,2,3.4),.95,(1200,900)),('g-in',(-4,30,2.4),(0,0,3.6),.75,(1400,900)),('g-top',(24,-26,20),(0,0,1),.9,(1400,900))],
       tower=[('t-a',(-27,-44,1.9),(2,0,4.5),.95,(1400,790)),('t-b',(-2,-52,1.6),(3,0,4.0),1.0,(1400,790)),('t-top',(-14.5,-5.6,12.4),(-12,3,10.7),.62,(1200,900)),('t-hi',(22,-36,24),(-2,0,3),.9,(1400,900))],
       wall=[('w-in',(-9,3.9,6.2),(6,.9,5.5),.75,(1200,900)),('w-out',(-13,-13,2),(1,0,3),.9,(1400,900)),('w-near',(0,3.6,5.9),(.2,.6,5.7),.75,(1200,900))],
       bastion=[('b-out',(-14,-20,3.6),(0,0,3),.95,(1400,900)),('b-in',(3.5,4.2,6.2),(-1.5,-3,5.9),.72,(1200,900)),('b-hi',(13,17,13),(0,0,4),.9,(1400,900))])
def ground(n):
    o=bpy.data.objects['Plane'];o.location.z=-.02
    if n=='gate':
        o.hide_render=True;m=o.data.materials[0]
        for x0,x1,y0,y1 in((-300,300,-300,-14.5),(-300,300,17,300),(-300,-34.5,-14.5,17),(34.5,300,-14.5,17),(-34.5,34.5,2.5,17)):
            bpy.ops.mesh.primitive_plane_add(size=1,location=((x0+x1)/2,(y0+y1)/2,-.02));q=bpy.context.object;q.scale=(x1-x0,y1-y0,1);q.data.materials.append(m)
if __name__=='__main__':
    for n,fn in dict(gate=gate,tower=tower,wall=straight,bastion=seabastion).items():
        if os.environ.get('PIECE',n)!=n:continue
        fn()
        if 'shots' in sys.argv:
            P=Path(os.environ.get('SHOTS','/tmp/lm'));P.mkdir(parents=True,exist_ok=True);scene(sun=(46,-32),strength=6,ground=True);ground(n)
            for a,loc,look,f,size in V[n]:shot(P/f'{a}.jpg',loc,look,f=f,size=size)
