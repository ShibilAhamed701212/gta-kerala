"""Build a searchable local point index from SOI_VILLAGE_POINT.geojsonl."""
import json,sys,shapely as s
from collections import Counter
taluks=[f for f in json.load(open('assets/maps/kerala.geojson'))['features'] if f['properties']['t']]
tree=s.STRtree([s.geometry.shape(f['geometry']) for f in taluks])
rows=set()
for line in open(sys.argv[1],'rb'):
 if b'"state": "KERALA"' not in line:continue
 f=json.loads(line)
 name=(f['properties']['vill_name_c'] or '').strip().title()
 x,y=f['geometry']['coordinates']
 matches=tree.query(s.Point(x,y),predicate='within')
 if len(matches) and len(name)>1 and name not in ('Null','N/A','Unnamed'):
  p=taluks[matches[0]]['properties']
  rows.add((name,p['d'],p['t'],round(x,6),round(y,6)))
print(len(rows),len(set(r[2] for r in rows)),Counter(r[1] for r in rows))
json.dump(sorted(rows),open('assets/maps/settlements.json','w'),separators=(',',':'),ensure_ascii=False)
