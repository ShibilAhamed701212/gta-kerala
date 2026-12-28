"""Place a point seen in two photographs. Prints x,y,z and how far the two sight lines miss each other (metres)."""
import sys,json
from pathlib import Path
import numpy as np
A,sys.argv=sys.argv,sys.argv[:1]
from probe import ray
C=json.load(open(Path(__file__).resolve().parents[3]/'runs/kasaragod/reconstruction/cameras.json'))
def cams(s):
    f=Path(__file__).parent/'sites'/s/'cameras.json'
    return (json.load(open(f)) if f.exists() else C[s])['photos']
def tri(s,p,u,v,q,s2,t2):
    a,d=ray(cams(s)[p]['camera'],u,v);b,e=ray(cams(s)[q]['camera'],s2,t2);d/=np.linalg.norm(d);e/=np.linalg.norm(e);t=np.linalg.lstsq(np.c_[d,-e],b-a,rcond=None)[0];x,y=a+d*t[0],b+e*t[1];return (x+y)/2,np.linalg.norm(x-y)
if __name__=='__main__':
    for l in sys.stdin:
        if l.strip():n,s,p,u,v,q,a,b=l.split();x,g=tri(s,p,float(u),float(v),q,float(a),float(b));print(n,x.round(2),'miss',round(float(g),2))
