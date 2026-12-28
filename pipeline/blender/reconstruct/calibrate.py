"""Solve the camera behind each reference photograph together with the unknown facade dimensions.

Facade frame: x to the viewer's right along the front, y into the building, z up. Metres.
Each landmark is (x, y, z, u, v). Numbers are fixed, strings are unknowns shared between landmarks and photographs.
Landmarks marked 'check' are left out of the solve and only used to test it.
usage: python calibrate.py --site NAME, or python calibrate.py OUT.json landmarks.json   (needs numpy, scipy)
"""
import sys,json,math,re
import numpy as np
from scipy.optimize import least_squares
W,H=1211,908
def rot(yaw,pitch,roll):
    cy,sy,cp,sp,cr,sr=math.cos(yaw),math.sin(yaw),math.cos(pitch),math.sin(pitch),math.cos(roll),math.sin(roll)
    f=np.array([sy*cp,cy*cp,sp]);r=np.array([cy,-sy,0]);u=np.cross(r,f)
    return cr*r+sr*u,-sr*r+cr*u,f
def project(cam,p):
    r,u,f=rot(*cam[3:6]);d=np.asarray(p)-cam[:3];k=d@f
    return W/2+cam[6]*(d@r)/k,H/2-cam[6]*(d@u)/k
SETS=json.load(open(sys.argv[2])) if __name__=='__main__' and len(sys.argv)>2 and sys.argv[1]!='--site' else {}
def val(e,V):
    if isinstance(e,(int,float)):return e
    return eval(e,{'__builtins__':{}},V)
def solve(name,S):
    names=list(S['unknown']);v0=[S['unknown'][n][0] for n in names];sg=[S['unknown'][n][1] for n in names]
    ph=list(S['photos']);shared=S.get('f',[905,45])
    x0=v0+[shared[0]]
    for p in ph:x0+=S['photos'][p]['start']
    x0=np.array(x0,float);n=len(names)
    def unpack(x):
        V=dict(zip(names,x[:n]));f=x[n];C={p:np.r_[x[n+1+6*i:n+7+6*i],f] for i,p in enumerate(ph)};return V,C
    def res(x):
        V,C=unpack(x);o=[]
        for p in ph:
            for q in S['photos'][p]['points']:
                if len(q)>5 and q[5]=='check':continue
                u,v=project(C[p],[val(e,V) for e in q[:3]]);o+=[(u-q[3])/3,(v-q[4])/3]
            o.append(C[p][5]/.05)
            if 'camz' in V:o.append((C[p][2]-V['camz'])/.05)
        o+=[(V[k]-a)/s for k,a,s in zip(names,v0,sg)];o.append((x[n]-shared[0])/shared[1]);return np.array(o)
    best=None
    for s in range(S.get('tries',10)):
        rng=np.random.default_rng(s);x=x0.copy()
        if s:
            for i in range(len(ph)):x[n+1+6*i:n+4+6*i]+=rng.normal(0,[3,4,1]);x[n+4+6*i:n+7+6*i]+=rng.normal(0,[.2,.1,.02])
        try:r=least_squares(res,x,loss='soft_l1',f_scale=2,max_nfev=600)
        except Exception:continue
        if best is None or r.cost<best.cost:best=r
    V,C=unpack(best.x);out=dict(dims={k:round(float(a),3) for k,a in V.items()},focal=round(float(best.x[n]),1),photos={})
    for p in ph:
        E={'solve':[],'check':[]}
        for q in S['photos'][p]['points']:
            u,v=project(C[p],[val(e,V) for e in q[:3]]);E['check' if len(q)>5 and q[5]=='check' else 'solve'].append((round(math.hypot(u-q[3],v-q[4]),1),q[:5]))
        rm=lambda a:round(float(np.sqrt(np.mean([e[0]**2 for e in a]))),2) if a else None
        out['photos'][p]=dict(camera=[round(float(c),5) for c in C[p]],rms_px=rm(E['solve']),check_px=rm(E['check']),worst=sorted(E['solve']+E['check'],key=lambda e:-e[0])[:3])
    return out
if __name__=='__main__' and sys.argv[1]=='--site':
    from pathlib import Path
    D=Path(__file__).parent/'sites'/sys.argv[2];r=solve(sys.argv[2],json.load(open(D/'landmarks.json')));json.dump(r,open(D/'cameras.json','w'),indent=1);print('f',r['focal'],r['dims'])
    for p,q in r['photos'].items():print('  ',p,'cam',[round(c,2) for c in q['camera'][:6]],'rms',q['rms_px'],'check',q['check_px'],'worst',q['worst'])
elif __name__=='__main__':
    R={k:solve(k,s) for k,s in SETS.items()};json.dump(R,open(sys.argv[1],'w'),indent=1)
    for k,r in R.items():
        print('==',k,'f',r['focal'],r['dims'])
        for p,q in r['photos'].items():print('  ',p,'cam',[round(c,2) for c in q['camera'][:6]],'rms',q['rms_px'],'check',q['check_px'],'worst',q['worst'][:2])
