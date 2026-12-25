"""Build local road tiles from the Kerala extract. OSM contributors / ODbL."""
import osmium as osm
import sys,json,math,re,gzip
from pathlib import Path
from collections import Counter,defaultdict
out=Path('assets/maps/roads')
out.mkdir(exist_ok=True)
classes='motorway trunk primary secondary tertiary unclassified residential living_street service track road pedestrian cycleway path footway steps bridleway'.split()
tiles=defaultdict(list)
counts=Counter()
def num(raw):
 m=re.fullmatch(r"(\d{1,2}(?:\.\d+)?)\s*(m|metres|meters|ft|feet|')?",raw.lower().strip())
 if not m:return 0
 return float(m[1])*(.3048 if m[2] in ("'",'ft','feet') else 1)
def xy(pt):
 return (pt.lon+180)*16384/360,(1-math.asinh(math.tan(math.radians(pt.lat)))/math.pi)*8192
def store(i,j,props,line):
 if len(line)<2:return
 pts=[]
 for x,y in line:pts.extend((round((x-i)*32768),round((y-j)*32768)))
 tiles[i>>2,j>>2].append([(i%4)*4+j%4,*props,pts])
for way in osm.FileProcessor(sys.argv[1]).with_locations('sparse_mem_array').with_filter(osm.filter.EntityFilter(osm.osm.WAY)).with_filter(osm.filter.KeyFilter('highway')):
 t=way.tags
 h=t['highway'].removesuffix('_link')
 if h not in classes or t.get('area')=='yes' or t.get('indoor')=='yes' or t.get('tunnel') in ('yes','building_passage') or len(way.nodes)<2:continue
 width=num(t.get('width:carriageway') or t.get('width') or '')
 if not 0.5<=width<=42:width=0
 lanes=int(num(t.get('lanes','')))
 if not 1<=lanes<=10:lanes=0
 flags=(1 if t.get('oneway') in ('yes','1','true','-1') or h=='motorway' or t.get('junction')=='roundabout' else 0)|(2 if t.get('bridge','no')!='no' else 0)|(4 if t['highway'].endswith('_link') else 0)|(8 if t.get('surface') in ('dirt','ground','gravel','unpaved','sand','earth','mud') else 0)
 coords=[xy(n) for n in way.nodes if n.location.valid()]
 if len(coords)<2:continue
 if t.get('oneway')=='-1':coords.reverse()
 counts['width' if width else 'lanes' if lanes else 'class']+=1
 props=[classes.index(h),round(width*100),lanes,flags,t.get('name:en') or t.get('name') or t.get('ref') or '']
 # Split at tile seams while preserving identical shared endpoints.
 tile=None;line=[]
 for (x,y),(u,v) in zip(coords,coords[1:]):
  dx,dz=u-x,v-y
  splits=[0,1]
  for a,b in [(x,u),(y,v)]:
   splits.extend((k-a)/(b-a) for k in range(math.floor(min(a,b))+1,math.ceil(max(a,b))))
  splits.sort()
  for a,b in zip(splits,splits[1:]):
   if a==b:continue
   mid=(a+b)*.5
   new=math.floor(x+dx*mid),math.floor(y+dz*mid)
   if new!=tile:
    if tile:store(*tile,props,line)
    line=[(x+dx*a,y+dz*a)];tile=new
   line.append((x+dx*b,y+dz*b))
 if tile:store(*tile,props,line)
print(counts,len(tiles),flush=True)
for (i,j),rows in tiles.items():
 (out/f'{i}-{j}.bin').write_bytes(gzip.compress(json.dumps(rows,ensure_ascii=False,separators=(',',':')).encode(),compresslevel=5,mtime=0))
(out/'index.json').write_text(json.dumps(dict(counts=counts,tiles=[f'{i}-{j}' for i,j in tiles])))
