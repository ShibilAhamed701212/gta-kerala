"""Laterite masonry, paving and earth for Bekal Fort, drawn from scratch (no photographs). python tex_bekal.py"""
import numpy as np
from pathlib import Path
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
O=Path(__file__).resolve().parent/'tex';W=2048;PX=W/6.4          # one picture covers 6.4 m, 32 courses of 20 cm
def noise(s,seed):a=gf(np.random.default_rng(seed).standard_normal((W,W)),s,mode='wrap');return a/a.std()
def save(a,n,q=88):Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).save(O/n,quality=q)
def normal(h,n,k):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;v=np.stack([-gx,gy,np.ones_like(h)],2);v/=np.linalg.norm(v,axis=2,keepdims=True);save(v*.5+.5,n,92)
def masonry(name,course,lo,hi,seed,cols,mortar,gap=.011,pores=1.,nk=1.):
    r=np.random.default_rng(seed);R=round(6.4/course);hh=W/R;wob=noise(26,seed+1)*2.4;y,x=np.mgrid[0:W,0:W].astype(float);yy=(y+wob)%W;xx=(x+noise(18,seed+2)*2.2)%W
    row=np.minimum((yy//hh).astype(int),R-1);fy=yy-row*hh;dv=np.minimum(fy,hh-fy);D=np.zeros((W,W));I=np.zeros((W,W),int);k=0;tone=[]
    for j in range(R):
        ws=[]
        while sum(ws)<6.4:ws.append(r.uniform(lo,hi))
        ws=np.array(ws)*6.4/sum(ws);e=np.concatenate([[0],np.cumsum(ws)])*PX;off=r.uniform(0,W);m=row==j;u=(xx[m]+off)%W;i=np.clip(np.searchsorted(e,u,'right')-1,0,len(ws)-1);D[m]=np.minimum(u-e[i],e[i+1]-u);I[m]=k+i;k+=len(ws)
    d=np.minimum(D,dv)+noise(3,seed+3)*1.5+noise(9,seed+4)*1.5;g=gap*PX;body=np.clip((d-g)/5.,0,1);t=r.random((k,4))
    c=np.array(cols,float);q=np.clip(t[I,0]*.75+noise(60,seed+5)*.07+noise(200,seed+12)*.06+.12,0,1)[...,None];a=np.where(q<.5,c[0]+(c[1]-c[0])*q*2,c[1]+(c[2]-c[1])*(q*2-1))
    a=a*(1+.16*(t[I,1]-.5)*2)[...,None]*(1+.07*noise(1.2,seed+6)+.06*noise(5,seed+7))[...,None]
    p=np.clip(noise(1.7,seed+8)-.7,0,1.3)+np.clip(noise(3.4,seed+9)-1.2,0,1.2);p*=pores*body;a*=(1-.6*np.clip(p,0,1))[...,None]
    li=np.clip(noise(10,seed+10)-1.6,0,1)[...,None]*.6*body[...,None];a=a*(1-li)+np.array([.47,.45,.4])*li        # lichen
    mo=np.array(mortar)*(1+.12*noise(3,seed+11))[...,None];a=a*body[...,None]+mo*(1-body[...,None]);ao=np.clip((d-g*.2)/12,0,1);a*=(.72+.28*ao)[...,None]
    save(a,name+'.jpg');h=body*(1+.25*(t[I,2]-.5))+.12*noise(5,seed+7)-.55*np.clip(p,0,1);normal(gf(h,1.1,mode='wrap'),name+'_n.jpg',2.6*nk)
masonry('lat',.2,.34,.62,11,[(.235,.172,.148),(.315,.208,.168),(.39,.25,.195)],(.4,.335,.285))
masonry('latd',.2,.34,.62,31,[(.185,.155,.14),(.245,.188,.162),(.315,.222,.182)],(.39,.35,.31),pores=1.2)
masonry('latp',.32,.34,.62,51,[(.22,.165,.14),(.305,.21,.165),(.385,.265,.205)],(.27,.19,.15),gap=.008,pores=.8,nk=.7)
n=noise(70,1)*.5+noise(18,2)*.35+noise(4,3)*.3;q=np.clip(n*.5+.45,0,1)[...,None];a=np.array([.45,.27,.17])*(1-q)+np.array([.62,.45,.3])*q;s=np.clip(noise(1.6,4)-1.7,0,1)[...,None];a=a*(1-s)+np.array([.3,.2,.15])*s
save(a*(1+.05*noise(1,5))[...,None],'earth.jpg');normal(gf(noise(3,6)*.25+noise(1.5,4)*.1,1),'earth_n.jpg',1.6)
g=np.clip(noise(30,8)*.5+noise(6,9)*.3+.5,0,1)[...,None];save(a*(1-g*.8)+np.array([.5,.46,.25])*g*.8*(1+.14*noise(1,10))[...,None],'drygrass.jpg')
