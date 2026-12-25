'use strict';
const $=id=>document.getElementById(id);
const scenes={
 Munnar:[77.062,10.088,13.6,66,25],
 Kochi:[76.2808,9.976,16.2,62,135],
 Alappuzha:[76.354,9.509,14,58,35],
 Varkala:[76.702,8.737,14,60,-28],
 Wayanad:[76.112,11.55,12.8,63,72]
};
function camera([x,y,zoom,pitch,bearing]){return {center:[x,y],zoom,pitch,bearing}}
const dem={type:'raster-dem',tiles:['https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'],tileSize:256,maxzoom:14,encoding:'terrarium',attribution:'<a href="https://github.com/tilezen/joerd/blob/master/docs/attribution.md">Terrain © Mapzen</a>'};
const admin='assets/maps/kerala.geojson';
const sources={
 dem,shade:{...dem,maxzoom:12},
 sat:{type:'raster',tiles:['https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2025_3857/default/g/{z}/{y}/{x}.jpg'],tileSize:256,maxzoom:14,attribution:'<a href="https://cloudless.eox.at/">EOxCloudless © EOX IT Services GmbH</a> · Modified Copernicus Sentinel data 2025 · <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a>'},
 osm:{type:'vector',url:'https://tiles.openfreemap.org/planet'},
 areas:{type:'geojson',data:admin,attribution:'<a href="https://github.com/ramSeraph/indian_admin_boundaries/releases">LGD / SOI</a>'}
};
const zoom=(...pairs)=>['interpolate',['linear'],['zoom'],...pairs];
const vector=(id,type,layer,paint,more={})=>({id,type,source:'osm','source-layer':layer,paint,...more});
const kind=['get','class'],district=['==',['get','t'],''];
const layers=[
 {id:'ground',type:'background',paint:{'background-color':'#797749'}},
 vector('cover','fill','landcover',{'fill-color':['match',kind,'wood','#254a34','grass','#627539','sand','#d8be8c','#596439']}),
 vector('land','fill','landuse',{'fill-color':['match',kind,'residential','#978e78','industrial','#908982','farmland','#8e9549','#677a48']}),
 vector('water','fill','water',{'fill-color':'#13414b'}),
 {id:'photo',type:'raster',source:'sat',paint:{'raster-opacity':zoom(14,1,17,.72,19,.4),'raster-contrast':.12,'raster-saturation':.16,'raster-fade-duration':300}},
 {id:'relief',type:'hillshade',source:'shade',paint:{'hillshade-shadow-color':'#001724','hillshade-highlight-color':'#ffe0a2','hillshade-exaggeration':zoom(7,0,10,.52)}},
 vector('rivers','line','waterway',{'line-color':'#448088','line-width':zoom(11,.3,17,3),'line-opacity':.6},{minzoom:11}),
 vector('roads','line','transportation',{'line-color':['match',kind,['primary','trunk','motorway'],'#f7cf84','rail','#524d45','#e3ded2'],'line-width':zoom(8,.35,13,1.3,17,9,20,65),'line-opacity':zoom(8,.12,13,.24,16,.65)},{minzoom:8,filter:['any',['in',kind,['literal',['primary','secondary','tertiary','trunk','motorway']]],['all',['>=',['zoom'],15],['!', ['in',kind,['literal',['ferry','aerialway']]]]]]}),
 vector('buildings','fill-extrusion','building',{'fill-extrusion-color':['interpolate',['linear'],['coalesce',['get','render_height'],4],0,'#b68767',6,'#efcfa6',15,'#ded9cd',50,'#8eafbc'],'fill-extrusion-height':['coalesce',['get','render_height'],4],'fill-extrusion-base':['coalesce',['get','render_min_height'],0],'fill-extrusion-opacity':zoom(13,0,14.6,1)},{minzoom:13,filter:['!=',['get','hide_3d'],true]}),
 {id:'highlight',source:'areas',type:'fill',filter:['==',['get','d'],'-'],paint:{'fill-color':'#feca6a','fill-opacity':.13}},
 {id:'districts',type:'line',source:'areas',filter:district,paint:{'line-color':'#ffe4a1','line-width':1.6,'line-opacity':zoom(8,1,12,.5,15,.08)}},
 {id:'taluks',type:'line',source:'areas',filter:['!',district],minzoom:8,paint:{'line-color':'#fffbe9','line-dasharray':[3,3],'line-opacity':zoom(8,0,9,.8,13,.25,16,0)}},
 vector('labels','symbol','place',{'text-color':'#fff9e8','text-halo-color':'#172b23','text-halo-width':1.6},{minzoom:9,layout:{'text-field':['coalesce',['get','name:en'],['get','name']],'text-font':['Noto Sans Regular'],'text-size':zoom(9,11,16,15),'text-padding':16,'symbol-sort-key':['coalesce',['get','rank'],20]}})
];
const map=new maplibregl.Map({container:'map',...camera(scenes.Munnar),minZoom:4,maxBounds:[[50,-8],[102,30]],maxPitch:75,maxZoom:19,keyboard:false,hash:true,style:{version:8,sources,layers,glyphs:'https://tiles.openfreemap.org/fonts/{fontstack}/{range}.pbf',terrain:{source:'dem',exaggeration:1},sky:{'sky-color':'#73a2bb','horizon-color':'#ffe9c7','fog-color':'#bfcbca','horizon-fog-blend':.8,'sky-horizon-blend':.65,'fog-ground-blend':.7,'atmosphere-blend':0},light:{anchor:'map',position:[1.4,240,54],intensity:.54}}});
map.addControl(new maplibregl.ScaleControl({unit:'metric'}));
let active=Math.abs(map.getCenter().lng-77.062)<.0005&&Math.abs(map.getCenter().lat-10.088)<.0005?'Munnar':'',data=[],selected='',ready=false;
map.on('error',e=>{console.warn(e.error.message);if(!ready)$('status').textContent='Some map layers are unavailable'});
map.on('load',()=>{ready=true;$('status').hidden=true;update()});
map.on('idle',()=>{$('status').hidden=true;update()});
const markers=[];
function inside([x,y],ring){
 let result=false;
 for(let i=0,j=ring.length-1;i<ring.length;j=i++){
  const [a,b]=ring[i],[c,d]=ring[j];
  if((b>y)!=(d>y)&&x<(c-a)*(y-b)/(d-b)+a)result=!result;
 }
 return result
}
function locate(point,taluk){
 const [x,y]=point;
 return data.find(f=>!!f.p.t===taluk&&x>=f.w&&x<=f.e&&y>=f.s&&y<=f.n&&f.polys.some(poly=>inside(point,poly[0])&&!poly.slice(1).some(r=>inside(point,r))))?.p
}
let profilesData=null,taluksMetaByKey=new Map();
function talukKey(d,t){return `${d}::${t}`}
Promise.all([
 fetch('assets/maps/kerala-profiles.json').then(r=>r.ok?r.json():null).catch(()=>null),
 fetch('assets/maps/taluks/taluks-meta.json').then(r=>r.ok?r.json():null).catch(()=>null)
]).then(([prof,tMeta])=>{
 profilesData=prof;
 if(tMeta?.taluks)for(const e of tMeta.taluks)taluksMetaByKey.set(talukKey(e.district,e.taluk),e);
 if(!$('panel').hidden)list();
 update();
});
function archLabelFor(d,t){
 if(!profilesData)return '';
 const tp=t?profilesData.taluks?.[talukKey(d,t)]:null;
 const dp=profilesData.districts?.[d];
 const ak=tp?.archetype||dp?.archetype;
 return ak?(profilesData.archetypes?.[ak]?.label||''):'';
}
function update(){
 const point=map.getCenter().toArray(),z=map.getZoom(),height=map.queryTerrainElevation(point);
 const p=locate(point,true)||locate(point,false);
 const wide=z<8.4&&!selected;
 const arch=p?archLabelFor(p.d,p.t):'';
 const tagline=p&&profilesData?.districts?.[p.d]?.tagline?profilesData.districts[p.d].tagline:'';
 $('region').textContent=wide?'India   /   14 districts   /   78 taluks':p?p.d+' district'+(tagline?' · '+tagline:arch?' · '+arch:'')+(p.approx?' · Approx. boundary':''):'India';
 $('place').textContent=wide?'Kerala':active||p?.t||p?.d||'Beyond Kerala';
 $('coords').textContent=point[1].toFixed(4)+'° N   '+point[0].toFixed(4)+'° E   /   '+(wide?'38,863 km²':(!ready&&!height)||height==null?'—':Math.round(height)+' m ASL');
 $('north').style.transform='rotate('+(-map.getBearing())+'deg)';
 $('tilt').textContent=map.getPitch()>5?'2D':'3D';
 const taken=[];
 for(const m of markers){
  const el=m.getElement(),pt=map.project(m.getLngLat());
  el.hidden=!wide||taken.some(q=>Math.abs(q.x-pt.x)<85&&Math.abs(q.y-pt.y)<17);
  if(!el.hidden)taken.push(pt)
 }
 for(const b of $('scenes').children)b.classList.toggle('on',b.textContent===active);
}
map.on('moveend',update);map.on('resize',update);
map.on('movestart',e=>{if(e.originalEvent){active='';if(map.getZoom()<8)selected=''}});
function closeMenus(){for(const id of ['panel','note'])$(id).hidden=true}
function fly(opts,name=''){
 closeMenus();active=name;
 map.setFilter('highlight',['==',['get','d'],'-']);
 map.flyTo({...opts,duration:2150,essential:true})
}
for(const [name,view] of Object.entries(scenes)){
 const btn=document.createElement('button');btn.textContent=name;btn.onclick=()=>fly(camera(view),name);$('scenes').append(btn)
}
function choose(f){
 const {d,t,x,y}=f.p;
 if(t){
  const tp=profilesData?.taluks?.[talukKey(d,t)];
  const lon=tp?.spawnLon??x,lat=tp?.spawnLat??y;
  const label=tp?.spawnName||t;
  fly({center:[lon,lat],zoom:15.4,pitch:58,bearing:18},label);
  return;
 }
 selected=d;$('search').value='';list();
 active='';map.setFilter('highlight',['all',district,['==',['get','d'],d]]);
 map.fitBounds([[f.w,f.s],[f.e,f.n]],{padding:Math.min(85,innerWidth*.13),pitch:0,bearing:0,duration:1350});
 $('panel').hidden=false;
}
const hubs={
 Alappuzha:['Alappuzha',76.3388,9.4981],Ernakulam:['Kochi',76.281,9.978],
 Idukki:['Thodupuzha',76.7185,9.8958],Kannur:['Kannur',75.3715,11.8745],
 Kasaragod:['Kasaragod',74.991,12.501],Kollam:['Kollam',76.591,8.886],
 Kottayam:['Kottayam',76.522,9.591],Kozhikode:['Kozhikode',75.78,11.253],
 Malappuram:['Malappuram',76.07,11.043],Palakkad:['Palakkad',76.655,10.772],
 Pathanamthitta:['Pathanamthitta',76.786,9.265],Thiruvananthapuram:['Thiruvananthapuram',76.95,8.49],
 Thrissur:['Thrissur',76.2145,10.524],Wayanad:['Kalpetta',76.083,11.61]
};
let settlements=[]
fetch('assets/maps/settlements.json').then(r=>r.json()).then(rows=>{settlements=rows;if(!$('panel').hidden)list()})
function list(){
 const q=$('search').value.toLowerCase().trim(),el=$('list');el.replaceChildren();
 function row(label,sub,fn){
  const b=document.createElement('button'),s=document.createElement('span');b.textContent=label;s.textContent=sub;b.append(s);b.onclick=fn;el.append(b)
 }
 if(selected&&!q){
  row('‹ All districts',selected,()=>{selected='';list()});
  const dTag=profilesData?.districts?.[selected]?.tagline;
  if(dTag){
   const note=document.createElement('div');
   note.style.cssText='font-size:11px;color:#ffd88c;padding:2px 6px 8px;opacity:.92';
   note.textContent=dTag;
   el.append(note);
  }
 }
 for(const [d,[name,x,y]] of Object.entries(hubs)){
  if(q?name.toLowerCase().includes(q):selected===d)row(name,'City view ↗',()=>fly(camera([x,y,16.7,63,32]),name))
 }
 for(const f of data){
  const {d,t,approx}=f.p;
  if(q?!(t||d).toLowerCase().includes(q):selected?(!t||d!==selected):!!t)continue;
  if(t){
   const tm=taluksMetaByKey.get(talukKey(d,t));
   const tp=profilesData?.taluks?.[talukKey(d,t)];
   const arch=archLabelFor(d,t);
   const bldTxt=tm?.stats?.buildings!=null?` · ${tm.stats.buildings} blds`:'';
   const sub=(approx?'≈ ':'')+(tp?.spawnName?tp.spawnName+' · ':'')+(arch||d)+bldTxt;
   row(t,sub,()=>choose(f));
  }else{
   const arch=archLabelFor(d,'');
   const tag=profilesData?.districts?.[d]?.tagline;
   const cnt=data.filter(o=>o.p.d===d&&o.p.t).length;
   row(d,(tag?tag.split('—')[0].split('&')[0].trim()+' · ':'')+(arch?arch+' · ':'')+cnt+' taluks ›',()=>choose(f));
  }
 }
 if(q.length>=2){
 const hits=settlements.filter(([n])=>n.toLowerCase().includes(q)).sort((a,b)=>a[0].toLowerCase().indexOf(q)-b[0].toLowerCase().indexOf(q))
 for(const [name,d,t,x,y] of hits.slice(0,80))row(name,t+' · '+d,()=>fly(camera([x,y,16,57,12]),name))
 }
 if(!el.children.length)el.textContent='No matching places';
 $('panel').scrollTop=0
}
fetch(admin).then(r=>r.json()).then(json=>{
 data=json.features.map(({geometry:g,properties:p})=>{
  const polys=g.type==='Polygon'?[g.coordinates]:g.coordinates;
  const b=new maplibregl.LngLatBounds();for(const poly of polys)for(const pt of poly[0])b.extend(pt);
  return {p,polys,w:b.getWest(),s:b.getSouth(),e:b.getEast(),n:b.getNorth()}
 });
 for(const f of data.filter(o=>!o.p.t)){
  const el=document.createElement('button');el.textContent=f.p.d;el.style.cssText='--maplibre-marker-opacity:1;opacity:1!important;color:white;font:bold 11px system-ui;padding:2px;text-shadow:0 1px 4px black,0 0 5px black';
  el.onclick=e=>{e.stopPropagation();choose(f)};
  el.setAttribute('aria-label',f.p.d);markers.push(new maplibregl.Marker({element:el,opacityWhenCovered:1}).setLngLat([f.p.x,f.p.y]).addTo(map))
 }
 list();update()
});
$('search').oninput=list;
$('browse').onclick=()=>{$('note').hidden=true;$('panel').hidden=!$('panel').hidden;if(!$('panel').hidden)list()};
$('help').onclick=()=>{$('panel').hidden=true;$('note').hidden=!$('note').hidden};
$('state').onclick=()=>{
 closeMenus();active='';selected='';$('search').value='';map.setFilter('highlight',['==',['get','d'],'-']);
 map.fitBounds([[74.85,8.27],[77.42,12.81]],{pitch:0,bearing:0,padding:{top:84,bottom:125,left:25,right:25},duration:1600})
};
$('north').onclick=()=>map.resetNorth();$('plus').onclick=()=>map.zoomIn();$('minus').onclick=()=>map.zoomOut();$('tilt').onclick=()=>map.easeTo({pitch:map.getPitch()>5?0:62});
map.on('click',e=>{
 closeMenus();const f=locate(e.lngLat.toArray(),map.getZoom()>=8.4);
 if(f&&map.getZoom()<11)choose(data.find(a=>a.p===f))
});
for(const [label,ids] of Object.entries({Satellite:['photo'],Buildings:['buildings'],Roads:['roads'],Borders:['districts','taluks'],Labels:['labels']})){
 const b=document.createElement('button');b.className='on';b.textContent=label;b.onclick=()=>{
 const on=b.classList.toggle('on');for(const id of ids)map.setLayoutProperty(id,'visibility',on?'visible':'none');
 if(label==='Labels')for(const m of markers)m.getElement().style.visibility=on?'':'hidden'
 };$('layers').append(b)
}
let keys=new Set(),last=0,running=false;
onkeydown=e=>{
 if(e.key==='Escape')closeMenus();
 if(e.target.tagName==='INPUT'||e.metaKey||e.ctrlKey||e.altKey)return;
 const k=e.key.toLowerCase();if(![...'wasdqerf','shift'].includes(k))return;
 if(!running){running=true;map.stop();last=performance.now();requestAnimationFrame(step)}
 keys.add(k)
};
onkeyup=e=>keys.delete(e.key.toLowerCase());onblur=()=>keys.clear();
function step(now){
 if(!keys.size){running=false;return;}
 const dt=Math.min(.08,(now-last)/1000);last=now;
 const axis=(a,b)=>Number(keys.has(a))-Number(keys.has(b));
 const a=map.getBearing()*Math.PI/180,c=Math.cos(a),s=Math.sin(a);
 const x=axis('d','a'),y=axis('s','w'),pt=maplibregl.MercatorCoordinate.fromLngLat(map.getCenter());
 const speed=(keys.has('shift')?850:190)*dt/(512*2**map.getZoom());
 pt.x+=(x*c-y*s)*speed;pt.y+=(x*s+y*c)*speed;
 active='';map.jumpTo({center:pt.toLngLat(),bearing:map.getBearing()+axis('e','q')*55*dt,zoom:map.getZoom()+axis('r','f')*dt*1.6});
 requestAnimationFrame(step)
}

function walkLink(){
 const center=map.getCenter();
 const p=locate(center.toArray(),true);
 const target=new URLSearchParams({lat:center.lat.toFixed(7),lon:center.lng.toFixed(7),bearing:map.getBearing(),name:active||p?.t||p?.d||'Kerala'});
 $('walk').href='roam.html?'+target;
}
map.on('move',walkLink);map.on('idle',walkLink);walkLink();
