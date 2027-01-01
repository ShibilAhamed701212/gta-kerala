"""Small shared parts for whole-block models: weathering, printed boards, shop dummies and clothes rails. Every building still places its own."""
import math,random
tau=math.tau
class Kit:
    def __init__(s,b):s.b=b
    def rect(s,c,m,x0,x1,z0,z1,y):s.b.face(c,m,[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)])
    def board(s,c,k,x0,x1,z0,z1,y,t=.05,frame='board'):
        b=s.b
        if k not in b.mats:b.sign(k,f'sign_{b.name}_{k}.png')
        b.box(c,frame,x0,x1,y,y+t,z0,z1,'f');b.face(c,k,[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[(0,0),(1,0),(1,1),(0,1)])
    def streaks(s,x0,x1,z,y,n,l,m='grime'):
        b=s.b;b.to='near'
        for _ in range(n):x=random.uniform(x0,x1);w=random.uniform(.008,.05);h=random.random()**2*l+.08;b.face('Weathering',m,[(x,y,z),(x+w*.3,y,z-h),(x+w*.6,y,z-h*.93),(x+w,y,z)])
        b.to='both'
    def patches(s,x0,x1,z0,z1,y,n,m,r0=.3):
        """Lost plaster and stains: small ragged flecks clustered round a few centres."""
        b=s.b;b.to='near'
        for _ in range(max(2,n//4)):
            cx,cz=random.uniform(x0,x1),random.uniform(z0,z1)
            for _ in range(9):
                x,z=cx+random.gauss(0,r0*1.1),cz+random.gauss(0,r0*.75)
                if not(x0<x<x1 and z0<z<z1):continue
                r=r0*random.uniform(.08,.34);k=random.randint(9,14);q=random.uniform(0,tau);f=.0005*(len(b.parts.get(('Weathering',m),()))%24);b.face('Weathering',m,[(x+math.cos(q+i*tau/k)*r*random.uniform(.45,1.25),y-f,z+math.sin(q+i*tau/k)*r*random.uniform(.35,.95)) for i in range(k)])
        b.to='both'
    def lathe(s,c,m,x,y,P,n=10):
        for (z,r),(t,q) in zip(P,P[1:]):
            for i in range(n):
                a,e=tau*i/n,tau*(i+1)/n;f=lambda v,h,w:(x+w*math.cos(v),y+.66*w*math.sin(v),h);p=[f(a,z,r),f(e,z,r),f(e,t,q),f(a,t,q)]
                if q<1e-4:p=p[:3]
                if r<1e-4:p=[p[0],p[2],p[3]]
                s.b.face(c,m,p)
    def figure(s,c,x,y,z,hue,trim='skin',veil=None,man=False,h=.92):
        """A shop dummy in shaped clothes: full skirt with folds, or shirt and trousers."""
        b=s.b;L=lambda P:[(z+a*h,r*h) for a,r in P];s.lathe(c,'skin',x,y,L([(1.5,.055),(1.6,.052),(1.64,.075),(1.74,.095),(1.84,.085),(1.9,.04),(1.905,0)]),9)
        if man:
            s.lathe(c,hue,x,y,L([(.92,.17),(1.1,.17),(1.35,.2),(1.48,.17),(1.54,.06)]))
            for d in(-1,1):s.lathe(c,trim,x+.085*d*h,y,L([(.04,.075),(.5,.085),(.95,.1)]),7)
        else:
            s.lathe(c,hue,x,y,L([(.03,.31),(.3,.25),(.85,.17),(1.08,.12),(1.3,.165),(1.46,.16),(1.53,.06)]),12);s.lathe(c,trim,x,y,L([(.07,.312),(.11,.302)]),12);s.lathe(c,trim,x,y,L([(1.05,.132),(1.09,.132)]),10)
            for j in range(-3,4):u=j/4;v=math.sqrt(1-u*u);b.tube(c,hue,[(x+.305*u*h,y-.21*v*h,z+.04*h),(x+.15*u*h,y-.115*v*h,z+.95*h)],.012,4)
        for d in(-1,1):b.tube(c,hue,[(x+.16*d*h,y,z+1.42*h),(x+.23*d*h,y-.02,z+1.14*h)],.055*h,6);b.tube(c,'skin',[(x+.23*d*h,y-.02,z+1.14*h),(x+.2*d*h,y-.12,z+.92*h)],.035*h,6)
        if veil:
            for d in(-1,1):b.tube(c,veil,[(x+.02*d,y+.02,z+1.89*h),(x+.11*d*h,y,z+1.76*h),(x+.19*d*h,y-.05,z+1.45*h),(x+.24*d*h,y-.1,z+.8*h)],.05*h,6)
    def frock(s,c,x,y,z,l,w,hue,trim=None,sleeve=.12):
        """A dress or shirt on a hanger, z at the shoulders: shaped body, sleeves, neck, folds and a hem line."""
        b=s.b;P=[(-w*.5,-l),(w*.5,-l),(w*.3,-l*.45),(w*.36,-.1),(w*.3,-.02),(w*.1,0),(0,-.05),(-w*.1,0),(-w*.3,-.02),(-w*.36,-.1),(-w*.3,-l*.45)];b.prism(c,hue,[(x+a,z+e) for a,e in P],y-.05,y+.05,True)
        if sleeve:
            for d in(-1,1):
                Q=[(x+d*w*.3,z-.02),(x+d*(w*.36+sleeve),z-.12-sleeve*.8),(x+d*(w*.36+sleeve*.45),z-.2-sleeve*.8),(x+d*w*.33,z-.18)];b.prism(c,hue,Q if d<0 else Q[::-1],y-.045,y+.045,True)
        for i in(-1,0,1):b.tube(c,trim or hue,[(x+i*w*.32,y-.055,z-l+.01),(x+i*w*.12,y-.055,z-l*.5)],.008,3)
        if trim:b.box(c,trim,x-w*.47,x+w*.47,y-.056,y-.05,z-l+.02,z-l+.06)
        b.tube(c,'steel',[(x-w*.28,y,z-.01),(x,y,z+.05),(x+w*.28,y,z-.01)],.006,3);b.tube(c,'steel',[(x,y,z+.05),(x,y,z+.13)],.006,3)
    def rail(s,c,x0,x1,y,z,n,hs,l=.75):
        b=s.b;b.tube(c,'steel',[(x0,y,z),(x1,y,z)],.014,5)
        for i in range(n):
            x=x0+(x1-x0)*(i+.5)/n;m=random.choice(hs);w=(x1-x0)/n*.42;b.prism(c,m,[(x-w,z-l),(x+w,z-l*1.03),(x+w*.9,z-.12),(x+w*.3,z-.03),(x-w*.3,z-.03),(x-w*.9,z-.12)],y-.16,y+.16,True)
