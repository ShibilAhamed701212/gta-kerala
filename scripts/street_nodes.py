"""Index tagged roadside features from the same ODbL extract as roads.py."""
import osmium as osm,sys,json,math,collections
data=collections.defaultdict(list)
counts=collections.Counter()
for n in osm.FileProcessor(sys.argv[1]).with_filter(osm.filter.EntityFilter(osm.osm.NODE)).with_filter(osm.filter.KeyFilter('highway','power','amenity','shop')):
 t=n.tags
 k=t.get('highway')
 if k not in ['crossing','bus_stop','traffic_signals','stop','street_lamp']:
  if t.get('power')=='transformer':k='transformer'
  elif t.get('amenity') in ('bench','waste_basket','motorcycle_parking','bicycle_parking','parking'):k=t['amenity']
  elif t.get('shop')=='kiosk':k='kiosk'
  else:continue
 x=(n.location.lon+180)*16384/360
 z=(1-math.asinh(math.tan(math.radians(n.location.lat)))/math.pi)*8192
 i,j=int(x),int(z)
 data[f'{i},{j}'].append([round((x-i)*32768),round((z-j)*32768),k])
 counts[k]+=1
print(counts)
with open('assets/maps/street-nodes.json','w') as f:json.dump(data,f,separators=(',',':'))
