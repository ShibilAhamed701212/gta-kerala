"""Front-row buildings along the streets that have open street photographs.
usage: uv run --no-project --with mapbox-vector-tile python kasaragod_photo_front_row.py"""
import json,gzip,glob,math,mapbox_vector_tile as M,collections
D='assets/maps/towns/kasaragod/';B=[];roads=collections.defaultdict(list);tr=[]
for f in glob.glob(D+'verified/*.bin'):B+=json.loads(gzip.open(f).read())['buildings']
for f in glob.glob(D+'1160*-76*.pbf'):
    i,j=map(int,f.split('/')[-1][:-4].split('-'));b=open(f,'rb').read()
    if b[:2]==b'\x1f\x8b':b=gzip.decompress(b)
    d=M.decode(b,default_options={'y_coord_down':True})
    for L in('transportation','transportation_name'):
        if L not in d:continue
        e=d[L]['extent']
        for q in d[L]['features']:
            g=q['geometry'];n=q['properties'].get('name') or q['properties'].get('ref') or ''
            for l in ([g['coordinates']] if g['type']=='LineString' else g['coordinates'] if g['type']=='MultiLineString' else []):
                c=[(math.degrees(math.atan(math.sinh(math.pi*(1-2*(j+y/e)/16384)))),(i+x/e)/16384*360-180) for x,y in l]
                if L=='transportation':tr.append((q['properties'].get('class'),c))
                else:roads[n].append(c)
K=111320;kx=K*math.cos(math.radians(12.5));P=lambda p:(p[1]*kx,p[0]*K)
def seg(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1];t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/((dx*dx+dy*dy) or 1)));q=(a[0]+t*dx,a[1]+t*dy);return math.hypot(q[0]-p[0],q[1]-p[1]),q
o=lambda p,q,r:(q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
X=lambda a,b,c,d:o(a,b,c)*o(a,b,d)<0 and o(c,d,a)*o(c,d,b)<0
near=[b for b in B if 12.495<b['bbox'][0]<12.52 and 74.984<b['bbox'][1]<75.02 and b['areaM2']>=25]
R=[[(y*kx,x*K) for y,x in b['rings'][0]] for b in near]
# extents (south, north, west, east) where the coverage map shows photographs; MG Road follows every trunk/primary/secondary line beside it
mg=[(12.4994,74.9874),(12.4998,74.9885),(12.5012,74.9900),(12.5028,74.9923),(12.5046,74.99345),(12.5062,74.9944)]
def on_mg(p):return min(seg(P(p),P(a),P(b))[0] for a,b in zip(mg,mg[1:]))<30
spec={'MG Road':([c for k,c in tr if k in('trunk','primary','secondary','tertiary')],on_mg),
 'Bank Road':(roads['Bank Road'],lambda p:12.499<p[0]<12.5046),'KPR Rao Road':(roads['KPR Rao road'],lambda p:True),
 'Nayaks Road':(roads['Nayaks Road'],lambda p:p[1]<74.9895),'Railway Station Road':(roads['Railway Station Road'],lambda p:12.4945<p[0])}
known=['osm:way/1065910626','osm:way/803471548','osm:way/1065911160','roof:9874','osm:way/802852203','osm:way/1064908746','osm:way/1064908747','roof:9587']
where={}
for n,(LL,ok) in spec.items():
    S=[(P(a),P(b)) for l in LL for a,b in zip(l,l[1:]) if ok(a) or ok(b)]
    hit=set()
    for b,r in zip(near,R):
        best=min(((*seg(p,a,c),p) for a,c in S for p in r),key=lambda t:t[0],default=None)
        if not best or best[0]>30:continue
        _,q,p=best;m=lambda t:(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t)
        if not any(X(m(.03),m(.97),u,v) for z in R if z is not r for u,v in zip(z,z[1:])):hit.add(b['id'])
    print(n,len(S),'segments',len(hit),'front-row');[where.setdefault(h,n) for h in hit]
print('known buildings missing:',[k for k in known if k not in where]);print('TOTAL',len(where),'of',len(B))
json.dump(where,open('runs/kasaragod/count/front-row.json','w'),indent=0)
