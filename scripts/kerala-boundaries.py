"""Pass LGD Subdistricts, SOI Subdistricts, LGD Blocks GeoJSONL paths, in order."""
import sys,json,shapely as s
from shapely.geometry import shape,mapping
from pyproj import Geod
from pathlib import Path
def read(i,token):
    for l in open(sys.argv[i],'rb'):
        if token in l.lower():
            f=json.loads(l)
            yield f['properties'],s.make_valid(shape(f['geometry']))
taluks={(p['dtname'],p['sdtname']):g for p,g in read(1,b'kerala') if p['state_lgd']==32}
def split(d,t,new,mask):
    old=taluks[d,t]
    part=old.intersection(mask)
    print(new,'fraction',part.area/old.area,'of parent, retained',part.area/mask.area)
    assert part.area > .005
    taluks[d,t]=old.difference(part)
    taluks[d,new]=part
# SOI merges coastal pieces into Chalakudy. Retain only the matching LGD eastern polygon.
east=taluks.pop(('Thrissur','Mukundapuram'))
soi=next(g for p,g in read(2,b'chalak') if p['TEHSIL_C']=='CHALAKKUDI')
assert east.intersection(soi).area > east.area*.99
taluks['Thrissur','Chalakudy']=east
taluks['Thrissur','Mukundapuram']=taluks.pop(('Thrissur','Kodungallur'))
split('Thrissur','Mukundapuram','Kodungallur',next(g for p,g in read(3,b'mathilakam') if p['district']=='Thrissur'))
split('Palakkad','Mannarkad','Attappadi',next(g for p,g in read(3,b'attap') if 76<g.centroid.x<77 and 10.7<g.centroid.y<11.4))
assert len(taluks)==78
districts={d:s.union_all([g for (a,b),g in taluks.items() if a==d]) for d,t in set((d,'') for d,t in taluks)}
assert len(districts)==14
features=[]
def add(d,t,g):
    g=s.set_precision(g.simplify(.00013),.000001)
    assert g.is_valid and g.area > .001
    center=g.centroid if g.contains(g.centroid) else g.representative_point()
    features.append(dict(type='Feature',geometry=mapping(g),properties=dict(d=d,t=t,x=round(center.x,6),y=round(center.y,6),approx=t in ('Mannarkad','Attappadi','Mukundapuram','Kodungallur','Chalakudy'))))
for d,g in sorted(districts.items()):add(d,'',g)
for (d,t),g in sorted(taluks.items()):add(d,t,g)
print('km²',sum(abs(Geod(ellps='WGS84').geometry_area_perimeter(s.orient_polygons(g))[0])/1e6 for g in districts.values()))
Path('assets/maps/kerala.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=features),separators=(',',':')))
