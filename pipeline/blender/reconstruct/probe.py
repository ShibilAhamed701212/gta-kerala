"""Read positions on a facade plane through a solved camera. probe.py cameras.json SET PHOTO y u,v [u,v ...], or probe.py --site SET PHOTO y u,v ..."""
import json,sys,math
sys.argv,a=[sys.argv[0]],sys.argv
from calibrate import rot,W,H
import numpy as np
def ray(cam,u,v):
    r,up,f=rot(*cam[3:6]);return np.array(cam[:3]),f+r*((u-W/2)/cam[6])+up*((H/2-v)/cam[6])
def plane(cam,u,v,y):c,d=ray(cam,u,v);t=(y-c[1])/d[1];p=c+d*t;return p
def side(cam,u,v,x):c,d=ray(cam,u,v);t=(x-c[0])/d[0];return c+d*t
if len(a)>5:
    from pathlib import Path
    cam=(json.load(open(Path(__file__).parent/'sites'/a[2]/'cameras.json')) if a[1]=='--site' else json.load(open(a[1]))[a[2]])['photos'][a[3]]['camera']
    for q in a[5:]:u,v=map(float,q.split(','));p=side(cam,u,v,float(a[4][1:])) if a[4][0]=='x' else plane(cam,u,v,float(a[4]));print(q,'->',[round(float(x),2) for x in p])
