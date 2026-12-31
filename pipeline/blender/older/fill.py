"""Deep, stocked shop rooms and loose goods for the older MG Road buildings (used by their build.py files)."""
import random, math
CO=dict(k1=0xB8392F,k2=0x2F6FA8,k3=0xE0B73A,k4=0x4C8C4A,k5=0xD9D4C6,k6=0xC96A2B,k7=0x7A3F6B,k8=0x5F9EA0,k9=0xEDE9DC)
def setup(b):
    for k,c in dict(CO,roomwall=0x9C9588,roomfloor=0x8A7F72,ceil=0xA8A398,shelf=0x6E5138,tube=0xF4F8FF).items():
        b.mat(k,c,emit=1.4) if k=='tube' else b.mat(k,c)
def goods(b,x0,x1,y0,y1,z,h,comp='Stock',kinds=None,rnd=random):
    x=x0
    while x<x1-.06:
        w=min(rnd.uniform(.08,.24),x1-x);t=h*rnd.uniform(.45,.92);k=rnd.choice(kinds or list(CO))
        if rnd.random()<.3:b.tube(comp,k,[(x+w/2,(y0+y1)/2,z),(x+w/2,(y0+y1)/2,z+t*.8)],w*.42,6);b.tube(comp,'k9',[(x+w/2,(y0+y1)/2,z+t*.8),(x+w/2,(y0+y1)/2,z+t)],w*.2,5)
        elif rnd.random()>.08:
            b.box(comp,k,x,x+w-.012,y0+rnd.uniform(0,.05),y1,z,z+t)
            b.face(comp,'k9',[(x+w*.15,y0-.004,z+t*.35),(x+w*.8,y0-.004,z+t*.35),(x+w*.8,y0-.004,z+t*.62),(x+w*.15,y0-.004,z+t*.62)])
        x+=w
def room(b,x0,x1,y0,y1,z0,z1,shelves=5,kinds=None,counter=True,tubes=2,side=True):
    """Open room behind a shop front: walls, floor, ceiling, tube lights, shelves on the back and both sides."""
    B=b.box;t=.05
    B('Room','roomwall',x0,x1,y1-t,y1,z0,z1);B('Room','roomwall',x0,x0+t,y0,y1,z0,z1);B('Room','roomwall',x1-t,x1,y0,y1,z0,z1)
    B('Room','roomfloor',x0,x1,y0,y1,z0,z0+.03);B('Room','ceil',x0,x1,y0,y1,z1-t,z1)
    for i in range(tubes):
        c=x0+(x1-x0)*(i+.5)/tubes;B('Room','tube',c-.55,c+.55,y0+.5,y0+.54,z1-.13,z1-.09)
    H=min(z1-z0-.35,2.3)
    for j in range(shelves):
        z=z0+.12+j*H/shelves;B('Shelving','shelf',x0+.08,x1-.08,y1-.42,y1-.06,z-.025,z);goods(b,x0+.1,x1-.1,y1-.38,y1-.1,z,H/shelves-.05,kinds=kinds)
    n=max(2,int((x1-x0)/1.2))
    for i in range(n+1):
        x=x0+.08+(x1-x0-.18)*i/n;B('Shelving','shelf',x,x+.03,y1-.42,y1-.06,z0,z0+H)
    if side:
        for sx in(0,1):
            for j in range(shelves):
                z=z0+.12+j*H/shelves;a=x0+.06 if not sx else x1-.36
                B('Shelving','shelf',a,a+.3,y0+.35,y1-.5,z-.025,z);y=y0+.4
                while y<y1-.7:
                    w=random.uniform(.12,.3);B('Stock',random.choice(kinds or list(CO)),a+.03,a+.27,y,y+w-.015,z,z+(H/shelves-.05)*random.uniform(.5,.92));y+=w
    if counter:
        c0,c1=x0+(x1-x0)*.18,x0+(x1-x0)*.72;B('Room','shelf',c0,c1,y0+.45,y0+.95,z0,z0+.92);B('Room','k9',c0-.03,c1+.03,y0+.42,y0+.98,z0+.92,z0+.96);goods(b,c0+.1,c1-.1,y0+.5,y0+.8,z0+.96,.28,kinds=kinds)
def basket(b,x,y,z,r,h,m,heap=None):
    n=12;P=lambda a,q,t:(x+math.cos(a)*q,y+math.sin(a)*q,t)
    for i in range(n):
        a,c=i*2*math.pi/n,(i+1)*2*math.pi/n;b.face('Goods',m,[P(a,r*.74,z),P(c,r*.74,z),P(c,r,z+h),P(a,r,z+h)]);b.face('Goods',m,[P(c,r*.7,z+.01),P(a,r*.7,z+.01),P(a,r*.95,z+h),P(c,r*.95,z+h)])
    b.ring('Goods',m,0,0,r,.02,0,0,n) if False else None
    b.face('Goods',heap or m,[P(i*2*math.pi/n,r*.9,z+h*.72) for i in range(n)])
    if heap:
        for i in range(12):ball(b,x+random.uniform(-.6,.6)*r,y+random.uniform(-.6,.6)*r,z+h*.8+random.uniform(0,.06),.055,heap)
def ball(b,x,y,z,r,m):
    p=[(1,0,0),(0,1,0),(-1,0,0),(0,-1,0)];S=lambda v:tuple(o+q*r for o,q in zip((x,y,z),v));k=.7071
    mid=[(k,k,0),(-k,k,0),(-k,-k,0),(k,-k,0)];eq=[p[0],mid[0],p[1],mid[1],p[2],mid[2],p[3],mid[3]]
    for s in(1,-1):
        up=[(a*k,c*k,s*k) for a,c,_ in eq]
        for i in range(8):
            j=(i+1)%8;q=[S(eq[i]),S(eq[j]),S(up[j]),S(up[i])];t=[S(up[i]),S(up[j]),S((0,0,s))]
            b.face('Goods',m,q if s>0 else q[::-1]);b.face('Goods',m,t if s>0 else t[::-1])
def stall(b,x0,x1,y0,y1,z,steps=3,rnd=random):
    """A tiered heap of plastic ware: tubs, buckets, balls and boxes, never two alike."""
    for s in range(steps):
        zz=z+s*.3;y=y0+(y1-y0)*s/steps;d=(y1-y0)/steps
        if s:b.box('Goods','shelf',x0,x1,y,y1,z,zz)
        x=x0+.12
        while x<x1-.12:
            r=rnd.uniform(.1,.2);k=rnd.choice(['k1','k2','k3','k4','k6','k7','k8','k9'])
            if rnd.random()<.6:
                n=rnd.randrange(1,4);h=rnd.uniform(.14,.26)
                for i in range(n):basket(b,x+r,y+d/2,zz+i*h*.45,r,h,k if i%2==0 else rnd.choice(['k1','k2','k3','k8']))
            elif rnd.random()<.6:ball(b,x+r,y+d/2,zz+r,r*.9,k)
            else:b.box('Goods',k,x,x+2*r,y+.03,y+d-.03,zz,zz+rnd.uniform(.12,.3))
            x+=2*r+.03
def hang(b,x0,x1,y,z,n,L=.5,rnd=random):
    b.tube('Hardware','iron',[(x0,y,z),(x1,y,z)],.018,6)
    for i in range(n):
        x=x0+(x1-x0)*(i+.5)/n;w=(x1-x0)/n*.42;h=L*rnd.uniform(.6,1);k=rnd.choice(list(CO))
        b.face('Goods',k,[(x-w,y-.02,z-h),(x+w,y-.02,z-h),(x+w*.7,y-.02,z-.06),(x-w*.7,y-.02,z-.06)]);b.face('Goods',k,[(x+w,y+.05,z-h),(x-w,y+.05,z-h),(x-w*.7,y+.05,z-.06),(x+w*.7,y+.05,z-.06)])
        b.tube('Hardware','iron',[(x-w*.4,y,z-.07),(x,y,z),(x+w*.4,y,z-.07)],.008,5)
