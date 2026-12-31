import sys,os
sys.path.insert(0,os.getcwd())
import mesh
from mesh import *
W,D,H,AP=7.5,9.6,3.3,7.55          # width, depth, height under the slab, top of the gable
CE,SL,RU,WH,GR,BR,BO,FL=["#t-"+n for n in("cement","slab","rust","white","green","brick","board","floor")]
def poster(pts,k):
    i,j=k%4,(k//4)%4;u,v=.5+i*.125,1-(j+1)*.25;old=mesh.group;mesh.group="signs";face(pts,"board",[(u,v),(u+.125,v),(u+.125,v+.25),(u,v+.25)]);mesh.group=old
def uvface(p,c,s):face(p,c,[((x+y)/s,z/s) for x,y,z in p])
def build(far):
    start(W/2,0,far);R=random.Random(4);mid=W/2;ov=.35
    box(mid,D/2,.06,W,D,.12,FL);box(mid,-.35,.05,W+.2,.75,.1,FL)
    # gable: weathered cement, a ledge across it, stepped back above the ledge
    z1=H+.1;zl=5.05;k=(AP-z1)/(mid+ov);xl=(zl-z1)/k-ov
    for y0,y1,a,b in((-.78,-.6,[(-ov,z1),(W+ov,z1),(W-xl,zl),(xl,zl)],0),(-.71,-.6,[(xl,zl),(W-xl,zl),(mid,AP)],1)):
        f=[(x,y0,z) for x,z in a];g=[(x,y1,z) for x,z in a];face(f,CE,[(x/8,(z-3.2)/4.6) for x,y,z in f]);uvface(g[::-1],CE,4.2)
        for i in range(len(a)):j=(i+1)%len(a);uvface([f[j],f[i],g[i],g[j]],SL,3)
    box(mid,-.74,zl,W-2*xl+.12,.16,.06,SL)
    for s in(0,1):          # coping along the slopes
        a=(-ov if not s else W+ov,-.69,z1+.0);b=(mid,-.69,AP+.03);beam(a,b,.24,SL,.05)
    box(mid,-.2,H+.16,W+2*ov,.9,.08,'55524b')      # soffit
    for i in range(5):beam((.3+i*(W-.6)/4,-.62,H+.0),(.3+i*(W-.6)/4,.1,H-.12),.07,'3f3d38')
    box(mid,.12,H-.02,W,.24,.22,SL)
    # front piers in painted blocks: white over green, bricks showing where plaster fell off
    def pier(x0,x1,seed):
        q=random.Random(seed);bh=.2;n=int((H-.12)/bh)
        for r in range(n+1):
            z0=.12+r*bh;zt=min(z0+bh,H-.1)
            if zt<=z0:continue
            cut=[x0]+[c for c in([x0+.2+.42*i for i in range(9)] if r%2 else [x0+.42*(i+1) for i in range(9)]) if x0+.05<c<x1-.05]+[x1]
            for a,b in zip(cut,cut[1:]):
                m=GR if z0<1.02 else WH;dd=.0
                if 1.45<z0<2.0 and b<x0+.75:m,dd=BR,.02
                box((a+b)/2,.12+dd,(z0+zt)/2,b-a-(0 if far else .012),.24-dd,zt-z0-(0 if far else .012),m)
        box((x0+x1)/2,.14,(H)/2,x1-x0-.01,.2,H-.2,"8f8a7e")
    pier(0,1.1,5);pier(W-.75,W,6)
    if not far:
        box(.82,-.05,1.95,.36,.13,.34,"5c5a50");box(.82,-.12,1.95,.28,.02,.26,"b9b7a6");beam((.82,-.02,2.12),(.82,-.02,H),.03,"3a3a36")
        cable((-.9,-.3,3.0),(.82,-.02,3.1),.12)
    # shutter: ribs, side channels, box above, bottom rail with locks
    a,b=1.1,W-.75;box((a+b)/2,.02,H-.32,b-a,.2,.42,"2c312e")
    if far:box((a+b)/2,.12,1.5,b-a,.05,2.86,"6f7e75")
    else:
        n=30;hh=(H-.55-.12)/n
        for i in range(n):
            z=.12+i*hh
            for za,zb,ya,yb,c in((z,z+hh*.3,.1,.055,"56635c"),(z+hh*.3,z+hh*.75,.055,.055,"75847b"),(z+hh*.75,z+hh,.055,.1,"65726a")):quad((a,ya,za),(b,ya,za),(b,yb,zb),(a,yb,zb),c)
        box((a+b)/2,.05,.17,b-a,.07,.1,"5f6862")
        for x in(a+.5,b-.5,(a+b)/2):box(x,0,.2,.16,.05,.06,"3d4440")
        for x in(a+.04,b-.04):box(x,.03,1.5,.08,.14,2.8,"2f3a35")
    # left side wall: boards below, plaster with torn bills above
    def side(x,s):
        P=[(x,D,.12),(x,.24,.12),(x,.24,H-.02),(x,D,H-.02)];uvface(P if s<0 else P[::-1],WH if s<0 else CE,4)
    side(0,-1);side(W,1)
    for i in range(5):box(-.03,.75+i*1.0,.72,.05,.96,1.2,BO)
    t=0
    for z0,h in((.3,.85),(1.36,1.35)):
        y=.4
        while y<5.6:
            w=R.uniform(.9,1.35);o=R.uniform(-.12,.12);dx=-.062-.004*(t%3) if z0<1 else -.012-.004*(t%3)
            if R.random()<.85:poster([(dx,y+w,z0+o),(dx,y,z0+o+R.uniform(-.04,.04)),(dx,y,z0+o+h*R.uniform(.8,1)),(dx,y+w,z0+o+h*R.uniform(.8,1))],t)
            y+=w*R.uniform(.72,1.02);t+=1
    # tin roof, rusty, ribbed, both slopes; ridge lower than the gable
    rz=AP-1.7;ez=H-.42;ex=-.75;n=10 if far else 50
    for s in(0,1):
        X0=lambda x:x if not s else W-x
        y0,y1=-.58,D+.35
        for i in range(n):
            ya=y0+(y1-y0)*i/n;yb=y0+(y1-y0)*(i+1)/n;ym=(ya+yb)/2;up=.0 if far else .06
            for p,q,za,zb in((ya,ym,0,up),(ym,yb,up,0)):
                f=[(X0(ex),p,ez+za),(X0(ex),q,ez+zb),(X0(mid),q,rz+zb),(X0(mid),p,rz+za)];f=f[::-1] if not s else f
                face(f,RU if p==ya else '8a4c3b',[(x/3,y/3) for x,y,z in f]);face([(x,y,z-.02) for x,y,z in f][::-1],"5e4336")
        beam((X0(ex)+(.1 if not s else -.1),.25,ez-.06),(X0(ex)+(.1 if not s else -.1),D+.2,ez-.06),.09,"4d3d31")
        for i in range(0 if far else 9):y=.6+i*1.1;beam((X0(ex),y,ez-.05),(X0(.3),y,ez+(.3-ex)*(rz-ez)/(mid-ex)-.05),.07,"4d3d31")
    beam((mid,-.58,rz+.04),(mid,D+.35,rz+.04),.26,RU,.05)
    # back: plain plaster gable, door, two barred windows
    bk=[(W,D,.12),(0,D,.12),(0,D,H-.02),(mid,D,rz-.05),(W,D,H-.02)];uvface(bk,CE,4)
    box(2.0,D+.03,1.15,.95,.06,2.05,"50453a");box(2.0,D+.05,1.15,.8,.06,1.9,"6d5b48")
    for x in(4.6,6.6):
        box(x,D+.03,1.95,1.0,.06,.9,"3b3a36")
        for i in range(0 if far else 7):beam((x-.42+i*.14,D+.08,1.52),(x-.42+i*.14,D+.08,2.38),.022,"6b6a62")
        box(x,D+.08,1.46,1.15,.16,.07,SL)
    # tall hoarding of the cycle shop on two posts, turned towards the road
    ang=math.radians(-72);w,zb,hh=1.9,2.62,4.7;cx,cy=-2.0,-.2;dx,dy=cos(ang)*w/2,sin(ang)*w/2;A,B=(cx-dx,cy-dy),(cx+dx,cy+dy)
    nx,ny=(B[1]-A[1])/w,-(B[0]-A[0])/w;old=mesh.group;mesh.group="signs"
    face([(A[0],A[1],zb),(B[0],B[1],zb),(B[0],B[1],zb+hh),(A[0],A[1],zb+hh)],"board",[(.001,.001),(.499,.001),(.499,.999),(.001,.999)])
    mesh.group=old;e=.06;Q=[(p[0]-nx*e,p[1]-ny*e) for p in(A,B)];face([(Q[1][0],Q[1][1],zb),(Q[0][0],Q[0][1],zb),(Q[0][0],Q[0][1],zb+hh),(Q[1][0],Q[1][1],zb+hh)],"77766c")
    for (p,q),o in zip(((A,Q[0]),(B,Q[1])),(1,-1)):
        f=[(*p,zb),(*p,zb+hh),(*q,zb+hh),(*q,zb)];face(f if o<0 else f[::-1],"6a695f")
    for z in(zb,zb+hh):f=[(*A,z),(*B,z),(*Q[1],z),(*Q[0],z)];face(f if z>zb else f[::-1],"6a695f")
    for t_ in(.12,.88):
        px,py=A[0]+(B[0]-A[0])*t_-nx*.12,A[1]+(B[1]-A[1])*t_-ny*.12;beam((px,py,0),(px,py,zb+hh-.1),.1,"3e2c26")
    export("tiledshop",W,D,AP)
for far in(False,True):build(far)
