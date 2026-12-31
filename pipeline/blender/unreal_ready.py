"""Make library buildings safe to import into Unreal Engine 5. The library files themselves are not changed.

    python unreal_ready.py <library folder> <output folder> [names...]        needs numpy and pillow

For every <name>.glb and <name>-far.glb it writes the same picture of the building with:
- all plain-colour materials joined into one that reads a small colour chart (Nanite fails above 64 materials on a mesh)
- colours stored on the points moved into that same chart, because the importer's materials do not show them
- see-through parts (glass) in a mesh of their own, because Nanite cannot draw them
- node moves, turns and sizes worked into the points
- pictures at power-of-two sizes, so Unreal can make smaller copies for far away
- the collision boxes taken out of the drawing and listed in <name>.json, metres, Y up: [x0,x1,y0,y1,z0,z1]
report.json sums it up. Scale: glTF is in metres, Unreal's importer turns that into centimetres.
"""
import io,json,math,struct,sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image
CT={5120:'i1',5121:'u1',5122:'i2',5123:'u2',5125:'u4',5126:'f4'};NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)
def read(p):
    b=Path(p).read_bytes();n=struct.unpack('<I',b[12:16])[0];return json.loads(b[20:20+n]),b[28+n:]
def acc(g,b,i):
    a=g['accessors'][i];assert 'sparse' not in a;v=g['bufferViews'][a['bufferView']];t=np.dtype('<'+CT[a['componentType']]);c=NC[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);s=v.get('byteStride',0) or t.itemsize*c
    x=np.lib.stride_tricks.as_strided(np.frombuffer(b,t,offset=o,count=((a['count']-1)*s+t.itemsize*c)//t.itemsize),(a['count'],c),(s,t.itemsize))
    if a.get('normalized'):x=x.astype('f4')/np.iinfo(t).max
    return np.array(x)
def mat(n):
    if 'matrix' in n:return np.array(n['matrix'],float).reshape(4,4).T
    x,y,z,w=n.get('rotation',[0,0,0,1]);R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]);M=np.eye(4);M[:3,:3]=R*np.array(n.get('scale',[1,1,1]));M[:3,3]=n.get('translation',[0,0,0]);return M
def srgb(c):c=np.clip(c,0,1);return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
def pot(n):return min(4096,max(4,2**round(math.log2(n))))
def convert(job):
    src,out,name,x=job
    try:g,b=read(src/name/f'{name}{x}.glb')
    except FileNotFoundError:return name+x,dict(missing=True)
    M=g.get('materials',[]);parts=[];boxes=[];warn=[]
    def visit(i,W,tag):
        n=g['nodes'][i];W=W@mat(n);nm=n.get('name','');tag='collision' if nm.startswith('collision') else 'signs' if nm.startswith('signs') else tag
        if 'mesh' in n:
            for p in g['meshes'][n['mesh']]['primitives']:
                if p.get('mode',4)!=4:warn.append('not triangles');continue
                A=p['attributes'];P=acc(g,b,A['POSITION']).astype(float)@W[:3,:3].T+W[:3,3];I=acc(g,b,p['indices']).ravel().astype(np.int64) if 'indices' in p else np.arange(len(P))
                if tag=='collision':
                    # separate boxes: group corners joined by triangles
                    _,inv=np.unique(np.round(P,4),axis=0,return_inverse=True);lab=np.arange(inv.max()+1);T=inv.ravel()[I].reshape(-1,3)
                    while True:
                        m=lab[T].min(1);l2=lab.copy();np.minimum.at(l2,T.ravel(),np.repeat(m,3))
                        if (l2==lab).all():break
                        lab=l2
                    for k in np.unique(lab):q=P[lab[inv.ravel()]==k];lo,hi=q.min(0),q.max(0);boxes.append([round(float(v),3) for v in(lo[0],hi[0],lo[1],hi[1],lo[2],hi[2])])
                    continue
                if np.linalg.det(W[:3,:3])<0:I=I.reshape(-1,3)[:,::-1].ravel()
                if 'NORMAL' in A:N=acc(g,b,A['NORMAL'])@np.linalg.inv(W[:3,:3])
                else:
                    t=I.reshape(-1,3);f=np.cross(P[t[:,1]]-P[t[:,0]],P[t[:,2]]-P[t[:,0]]);N=np.zeros_like(P);[np.add.at(N,t[:,k],f) for k in range(3)];warn.append('normals made')
                N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);U=acc(g,b,A['TEXCOORD_0']).astype('f4') if 'TEXCOORD_0' in A else np.zeros((len(P),2),'f4');K=None
                if 'COLOR_0' in A:
                    K=acc(g,b,A['COLOR_0'])[:,:3].astype(float)
                    if K.max()<=1 and np.ptp(K,0).max()==0 and K.min()==1:K=None
                    elif np.ptp(K[I.reshape(-1,3)],axis=1).max(1).mean()>.004:warn.append('colours blend inside a face')
                parts.append((tag,p.get('material'),P,N,U,I,K))
        for c in n.get('children',[]):visit(c,W,tag)
    for r in g['scenes'][g.get('scene',0)]['nodes']:visit(r,np.eye(4),'body')
    def hastex(m):return 'Texture"' in json.dumps(m)
    used=sorted({p[1] for p in parts if p[1] is not None});flat=[i for i in used if not hastex(M[i]) and M[i].get('alphaMode','OPAQUE')=='OPAQUE'];cells={}
    for q in parts:
        if q[1] is None or q[1] in flat:continue
        if q[6] is not None:warn.append('point colours on a pictured or see-through material')
    ids=[]          # chart cell of every point, for the plain materials
    for q in parts:
        if q[1] not in flat:ids.append(None);continue
        f=np.array(M[q[1]].get('pbrMetallicRoughness',{}).get('baseColorFactor',[1,1,1,1])[:3],float);c=np.round(srgb(f*(q[6] if q[6] is not None else np.ones((len(q[2]),3))))*255).astype(int);u,inv=np.unique(c,axis=0,return_inverse=True);t=np.array([cells.setdefault((q[1],*map(int,k)),len(cells)) for k in u]);ids.append(t[inv.ravel()])
    chart=bool(cells)
    blob=bytearray();G=dict(asset=dict(version='2.0',generator='unreal_ready.py'),scene=0,bufferViews=[],accessors=[],materials=[],meshes=[],nodes=[],images=[],textures=[],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497),dict(magFilter=9728,minFilter=9728,wrapS=33071,wrapT=33071)])
    def view(d):
        blob.extend(b'\0'*(-len(blob)%4));G['bufferViews'].append(dict(buffer=0,byteOffset=len(blob),byteLength=len(d)));blob.extend(d);return len(G['bufferViews'])-1
    imgs={};sizes=[]
    def image(i):
        if i in imgs:return imgs[i]
        q=g['images'][i];v=g['bufferViews'][q['bufferView']];o=v.get('byteOffset',0);d=b[o:o+v['byteLength']];im=Image.open(io.BytesIO(d));w,h=im.size;W,H=pot(w),pot(h);mt=q['mimeType']
        if (W,H)!=(w,h):
            if im.mode=='P':im=im.convert('RGBA')
            f=io.BytesIO();im=im.resize((W,H),Image.LANCZOS);im.save(f,'PNG') if mt=='image/png' else im.convert('RGB').save(f,'JPEG',quality=92);d=f.getvalue();sizes.append([q.get('name'),w,h,W,H])
        G['images'].append(dict(name=q.get('name') or f'{name}_{i}',mimeType=mt,bufferView=view(d)));imgs[i]=len(G['images'])-1;return imgs[i]
    tex={}
    def fix(m):
        if isinstance(m,dict):
            for k,v in m.items():
                if k.endswith('Texture') and isinstance(v,dict) and 'index' in v:
                    t=v['index']
                    if t not in tex:G['textures'].append(dict(sampler=0,source=image(g['textures'][t]['source'])));tex[t]=len(G['textures'])-1
                    v['index']=tex[t]
                else:fix(v)
        return m
    new={}
    for i in used:
        if chart and i in flat:continue
        m=json.loads(json.dumps(M[i]));m['name']=f"{name}_{m.get('name',i)}";G['materials'].append(fix(m));new[i]=len(G['materials'])-1
    if chart:
        S=8;w=2**math.ceil(math.log2(max(2,math.ceil(math.sqrt(len(cells))))));C=np.zeros((w,w,3));O=np.zeros((w,w,3));E=np.zeros((w,w,3))
        for (i,*rgb),k in cells.items():
            m=M[i];p=m.get('pbrMetallicRoughness',{});y,z=divmod(k,w);C[y,z]=np.array(rgb)/255;O[y,z]=1,p.get('roughnessFactor',1),p.get('metallicFactor',1);E[y,z]=np.array(m.get('emissiveFactor',[0,0,0]))*m.get('extensions',{}).get('KHR_materials_emissive_strength',{}).get('emissiveStrength',1)
        top=max(1.,float(E.max()));T=[]
        for nm,a in(('colours',C),('surface',O),('glow',srgb(E/top))):
            if nm=='glow' and not E.any():continue
            f=io.BytesIO();Image.fromarray((np.repeat(np.repeat(np.clip(a,0,1),S,0),S,1)*255+.5).astype('u1')).save(f,'PNG');G['images'].append(dict(name=f'{name}_{nm}',mimeType='image/png',bufferView=view(f.getvalue())));G['textures'].append(dict(sampler=1,source=len(G['images'])-1));T.append(dict(index=len(G['textures'])-1))
        m=dict(name=f'{name}_plain',pbrMetallicRoughness=dict(baseColorTexture=T[0],metallicRoughnessTexture=T[1]),doubleSided=any(M[i].get('doubleSided') for i in flat))
        if E.any():
            m.update(emissiveTexture=T[2],emissiveFactor=[1,1,1])
            if top>1:m['extensions']=dict(KHR_materials_emissive_strength=dict(emissiveStrength=top))
        G['materials'].append(m);pl=len(G['materials'])-1
    groups={}
    for (tag,mi,P,N,U,I,K),cell in zip(parts,ids):
        glass=mi is not None and M[mi].get('alphaMode')=='BLEND';key=('glass' if glass else 'signs' if tag=='signs' else 'body')
        if cell is not None:U=np.stack([(cell%w+.5)/w,(cell//w+.5)/w],1).astype('f4');k=pl
        else:k=new.get(mi)
        groups.setdefault(key,{}).setdefault(k,[]).append((P,N,U,I))
    lo=np.full(3,1e9);hi=-lo;tris=0;slots={}
    def ac(a,typ,ct,**kw):G['accessors'].append(dict(bufferView=view(a.tobytes()),componentType=ct,count=len(a) if a.ndim>1 else a.size,type=typ,**kw));return len(G['accessors'])-1
    for key,D in groups.items():
        pr=[]
        for k,L in D.items():
            o=np.cumsum([0]+[len(q[0]) for q in L]);P,N,U=[np.concatenate([q[j] for q in L]).astype('<f4') for j in range(3)];I=np.concatenate([q[3]+s for q,s in zip(L,o)]).astype('<u4');lo=np.minimum(lo,P.min(0));hi=np.maximum(hi,P.max(0));tris+=len(I)//3
            q=dict(attributes=dict(POSITION=ac(P,'VEC3',5126,min=P.min(0).tolist(),max=P.max(0).tolist()),NORMAL=ac(N,'VEC3',5126),TEXCOORD_0=ac(U,'VEC2',5126)),indices=ac(I,'SCALAR',5125))
            if k is not None:q['material']=k
            pr.append(q)
        slots[key]=len(pr);G['meshes'].append(dict(name=f'{name}_{key}',primitives=pr));G['nodes'].append(dict(name=f'{name}_{key}',mesh=len(G['meshes'])-1))
    G['scenes']=[dict(nodes=list(range(len(G['nodes']))))];G['buffers']=[dict(byteLength=len(blob)+(-len(blob)%4))];ext={e for m in G['materials'] for e in m.get('extensions',{})}
    if ext:G['extensionsUsed']=sorted(ext)
    for k in('images','textures'):
        if not G[k]:del G[k]
    d=out/name;d.mkdir(parents=True,exist_ok=True);j=json.dumps(G,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*(-len(j)%4);blob+=b'\0'*(-len(blob)%4);(d/f'{name}{x}.glb').write_bytes(struct.pack('<4sII',b'glTF',2,28+len(j)+len(blob))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(blob),b'BIN\0')+blob)
    r=dict(materials_before=len(used),point_colours=any(q[6] is not None for q in parts),slots=slots,triangles=tris,min=[round(float(v),3) for v in lo],max=[round(float(v),3) for v in hi],resized=len(sizes),collision=boxes,warnings=sorted(set(warn)))
    if not x:(d/f'{name}.json').write_text(json.dumps(r,indent=1))
    return name+x,r
if __name__=='__main__':
    src,out=Path(sys.argv[1]),Path(sys.argv[2]);names=sys.argv[3:] or sorted(p.name for p in src.iterdir() if (p/f'{p.name}.glb').exists())
    with Pool(4) as pool:R=dict(pool.imap_unordered(convert,[(src,out,n,x) for n in names for x in('','-far')]))
    old=json.loads((out/'report.json').read_text()) if (out/'report.json').exists() else {};R={**old,**R}
    (out/'report.json').write_text(json.dumps({k:R[k] for k in sorted(R)},indent=1));print(len(R),'files; most material slots on one mesh:',max(max(r['slots'].values()) for r in R.values() if 'slots' in r))
