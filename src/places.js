// Spatial join within a single vector tile. An address point does not imply a surveyed façade.
import * as T from '../vendor/three/three.module.min.js'
const {min,max,hypot,floor,abs}=Math
const category=c=>/school|college|university|kindergarten|educational_institution/.test(c)?'Education':
 /shop|store|grocery|bakery|market|pharmacy|hairdresser|laundry/.test(c)?'Shops':
 /restaurant|fast_food|cafe|ice_cream/.test(c)?'Food':
 /hospital|clinic|dentist|doctors|veterinary/.test(c)?'Health':
 /hotel|lodging|chalet|guest_house/.test(c)?'Stay':
 /bank|office|police|post|library|cinema|town_hall|theatre/.test(c)?'Services':'Other'
export function populate(layers,bins,x0,z0,size,touches,segment){
 const bin=(x,z)=>floor((x-x0)*16/size)*16+floor((z-z0)*16/size)
 const list=bins.places=[],zone=bins.zones=new Map(),names=new Map()
 const inside=(x,z)=>x>=x0&&x<x0+size&&z>=z0&&z<z0+size
 for(const type of ['landuse','landcover']){
 const layer=layers[type]
 for(let k=0;k<(layer?.length||0);k++){
 const f=layer.feature(k),kind=f.properties.class
 if(f.type!==3)continue
 const o={kind,x0:Infinity,z0:Infinity,x1:-Infinity,z1:-Infinity}
 o.loops=f.loadGeometry().map(r=>r.map(p=>{
 const x=x0+p.x*size/f.extent,z=z0+p.y*size/f.extent
 o.x0=min(x,o.x0);o.z0=min(z,o.z0);o.x1=max(x,o.x1);o.z1=max(z,o.z1);return {x,y:z}
 }))
 for(let i=max(0,floor((o.x0-x0)*16/size));i<=min(15,floor((o.x1-x0)*16/size));i++)
 for(let j=max(0,floor((o.z0-z0)*16/size));j<=min(15,floor((o.z1-z0)*16/size));j++){
 const id=16*i+j;if(!zone.has(id))zone.set(id,[]);zone.get(id).push(o)
 }
 }
 }
 const layer=layers.poi
 for(let k=0;k<(layer?.length||0);k++){
 const f=layer.feature(k),a=f.properties
 if(f.type!==1||(!a.name&&!/bus_stop|traffic_signals|crossing/.test(a.subclass||a.class)))continue
 const pt=f.loadGeometry()[0][0],x=x0+pt.x*size/f.extent,z=z0+pt.y*size/f.extent
 if(!inside(x,z))continue
 const group=category(a.class+' '+a.subclass),name=a['name:en']||a.name_en||a.name||a.subclass||a.class
 const p={name,local:a['name:ml']||a.name,kind:a.subclass||a.class,group,x,z}
 const key=name.toLowerCase().trim()+'|'+p.kind
 const matches=names.get(key)||[]
 if(matches.some(q=>hypot(q.x-x,q.z-z)<8))continue
 matches.push(p);names.set(key,matches)
 list.push(p)
 if(group==='Other'&&!/fuel|bus_station|community|mosque|temple|church|worship|warehouse/.test(p.kind))continue
 const obs=bins.get(bin(x,z))||[]
 let house=obs.find(o=>o.type==='building'&&touches(o,x,z,0))
 if(!house){
 // Only use a stand-in where the plot is clear, never move a POI onto an unrelated footprint.
 const school=group==='Education',w=school?11:group==='Stay'?7:3.8,d=school?4.8:3.6
 let angle=0,best=100
 for(const o of obs)if(o.w)for(let j=1;j<o.loops[0].length;j++){
 const a=o.loops[0][j-1],b=o.loops[0][j],[u,v]=segment(x,z,a,b),dist=hypot(u-x,v-z)
 if(dist<best){best=dist;angle=Math.atan2(b.y-a.y,b.x-a.x)}
 }
 const r=hypot(w,d)+.7
 if(!inside(x-r,z-r)||!inside(x+r,z+r))continue
 const keys=new Set([bin(x-r,z-r),bin(x+r,z-r),bin(x-r,z+r),bin(x+r,z+r)])
 if([...keys].some(key=>bins.get(key)?.some(o=>touches(o,x,z,r+o.w/2+(o.w?1.6:0)))))continue
 const ring=[[-w,-d],[w,-d],[w,d],[-w,d],[-w,-d]].map(([a,b])=>new T.Vector2(x+a*Math.cos(angle)-b*Math.sin(angle),z+b*Math.cos(angle)+a*Math.sin(angle)))
 house={type:'building',loops:[ring],x0:min(...ring.map(v=>v.x)),x1:max(...ring.map(v=>v.x)),z0:min(...ring.map(v=>v.y)),z1:max(...ring.map(v=>v.y)),h:school?7.6:group==='Stay'?8:4.2,w:0,estimated:true}
 for(const key of keys){if(!bins.has(key))bins.set(key,[]);bins.get(key).push(house)}
 }
 if(house.estimated&&house.places?.length)continue
 p.house=house;(house.places??=[]).push(p)
 }
 // Pick a street-facing edge for signs, stores and verandas.
 const seen=new Set()
 for(const p of list){
 const h=p.house
 if(!h||seen.has(h))continue
 seen.add(h)
 const ring=h.loops[0],roads=(bins.get(bin(p.x,p.z))||[]).filter(o=>o.w)
 let best=Infinity
 for(let i=1;i<ring.length;i++){
 const a=ring[i-1],b=ring[i],L=a.distanceTo(b)
 if(L<2.2)continue
 const x=(a.x+b.x)/2,z=(a.y+b.y)/2,nx=(b.y-a.y)/L,nz=(a.x-b.x)/L
 let score=110-min(25,L)
 for(const o of roads)for(let j=1;j<o.loops[0].length;j++){
 const [u,v]=segment(x,z,o.loops[0][j-1],o.loops[0][j])
 if((u-x)*nx+(v-z)*nz>0)score=min(score,hypot(u-x,v-z)-min(L,15)*.38)
 }
 if(score<best){best=score;h.front={i,x,z,L,nx,nz}}
 }
 }
}
const colors={Education:'#163f60',Shops:'#882c1f',Food:'#8a4314',Health:'#146056',Stay:'#19443a',Services:'#263b50',Other:'#534538'}
function board(p){
 const c=document.createElement('canvas');c.width=1024;c.height=200
 const g=c.getContext('2d')
 const variant=[...p.name].reduce((n,v)=>n+v.charCodeAt(0),0)%5
 g.fillStyle=p.group==='Shops'?['#194955','#692834','#284137','#9a4722','#273e62'][variant]:colors[p.group];g.fillRect(0,0,1024,200)
 g.strokeStyle='#f8d69a';g.lineWidth=4;g.strokeRect(10,10,1004,180)
 g.textAlign='center';g.fillStyle='#ffda95';g.font='bold 32px system-ui'
 const ml={Shops:'കട',Food:'ഭക്ഷണശാല',Health:'ആരോഗ്യം',Education:'വിദ്യാഭ്യാസം',Stay:'താമസം',Services:'സേവനങ്ങൾ'}
 g.fillText(p.local!==p.name?p.local:ml[p.group]||p.kind.replaceAll('_',' ').toUpperCase(),512,61,950)
 g.fillStyle='#fff9e8';g.font='bold 74px system-ui';g.fillText(p.name,512,149,958)
 const map=new T.CanvasTexture(c);map.colorSpace=T.SRGBColorSpace;map.anisotropy=4
 const mesh=new T.Mesh(new T.BoxGeometry(1,1,.095),new T.MeshStandardMaterial({map,roughness:.56,emissiveMap:map,emissive:0x434343}))
 return mesh
}
export function directory({maps,player,ground,scene,geo,cam,mini}){
 const $=id=>document.getElementById(id),active=new Map(),panel=$('nearby')
 let target=null,near=[],filter='All'
 const dist=p=>hypot(p.x-player.x,p.z-player.z)
 function show(){
 const el=$('results'),q=$('find').value.trim().toLowerCase()
 el.replaceChildren()
 const rows=near.filter(p=>(filter==='All'||filter===p.group)&&[p.name,p.local,p.kind].join(' ').toLowerCase().includes(q))
 $('count').textContent=(rows.length>60?'Closest 60 of ':'')+rows.length+' nearby records · OpenStreetMap'
 for(const p of rows.slice(0,60)){
 const btn=document.createElement('button'),desc=document.createElement('span')
 btn.textContent=p.name
 desc.textContent=p.kind.replaceAll('_',' ')+' · '+Math.round(dist(p))+' m · '+(!p.house?'point only':p.house.estimated?'estimated building':'mapped footprint')
 btn.append(desc);btn.onclick=()=>{target=p;panel.hidden=true;$('guide').hidden=false;guide()};el.append(btn)
 }
 }
 for(const key of ['All','Education','Shops','Food','Health','Stay','Services','Other']){
 const btn=document.createElement('button');btn.textContent=key;btn.classList.toggle('chosen',key===filter)
 btn.onclick=()=>{filter=key;for(const b of $('types').children)b.classList.toggle('chosen',b===btn);show()}
 $('types').append(btn)
 }
 $('find').oninput=show
 $('places').onclick=()=>{panel.hidden=!panel.hidden;$('tips').hidden=true;if(!panel.hidden)show()}
 $('dismiss').onclick=()=>panel.hidden=true
 $('clear').onclick=()=>{target=null;$('guide').hidden=true}
 function guide(){
 if(!target)return
 const p=target,f=p.house?.front,d=dist(p),arrived=d<17||!!(f&&hypot(f.x-player.x,f.z-player.z)<14),[lat,lon]=geo(p.x,p.z)
 $('goal').textContent=p.name
 $('detail').textContent=(arrived?'At destination':Math.round(d)+' m straight line')+' · '+p.kind.replaceAll('_',' ')+(!p.house?' · point only':p.house.estimated?' · estimated building':' · mapped footprint')
 $('visit').style.display=arrived?'none':'inline-block'
 $('visit').href='roam.html?'+new URLSearchParams({lat,lon,name:p.name,bearing:0,poi:1})
 const dir=new T.Vector3();cam.getWorldDirection(dir)
 $('arrow').style.transform='rotate('+(Math.atan2(p.x-player.x,player.z-p.z)-Math.atan2(dir.x,-dir.z))+'rad)'
 }
 function refresh(){
 near=[...maps.values()].flatMap(m=>m.places).filter(p=>dist(p)<1400).sort((a,b)=>dist(a)-dist(b))
 if(!target&&new URLSearchParams(location.search).has('poi')&&!refresh.once){
 refresh.once=true;target=near.find(p=>p.name===$('place').textContent&&hypot(p.x,p.z)<3);if(target)$('guide').hidden=false
 }
 const visible=new Set(near.filter(p=>p.house?.front&&dist(p)<130&&p.house.places.indexOf(p)<3).slice(0,36))
 if(target?.house?.front&&dist(target)<130&&!visible.has(target)){
 const old=target.house.places[2]
 if(old)visible.delete(old)
 visible.add(target)
 }
 for(const [p,m] of active)if(!visible.has(p)){
 scene.remove(m);m.geometry.dispose();m.material.map.dispose();m.material.dispose();active.delete(p)
 }
 for(const p of visible)if(!active.has(p)){
 const m=board(p),h=p.house,f=h.front,count=min(3,h.places.length),width=min(8,f.L/count*.92)
 const shift=(min(2,h.places.indexOf(p))-(count-1)/2)*width
 m.scale.set(width,min(.84,width*.205),1)
 const bBase=h._baseElev??ground((h.x0+h.x1)/2,(h.z0+h.z1)/2)+.22
 m.position.set(f.x+f.nx*.282-shift*f.nz,bBase+2.95,f.z+f.nz*.282+shift*f.nx)
 m.rotation.y=Math.atan2(f.nx,f.nz);scene.add(m);active.set(p,m)
 }
 }
 function draw(){
 guide()
 for(const p of near){
 if(dist(p)>102)break
 if(p.group==='Other')continue
 mini.fillStyle=p.group==='Education'?'#6ccaff':'#ffcd72';mini.beginPath();mini.arc(p.x,p.z,2.25,0,Math.PI*2);mini.fill()
 }
 if(target){
 const f=min(1,91/max(1,dist(target)))
 mini.strokeStyle='#fff';mini.lineWidth=1.8;mini.fillStyle='#ff702e';mini.beginPath()
 mini.arc(player.x+(target.x-player.x)*f,player.z+(target.z-player.z)*f,5,0,Math.PI*2);mini.fill();mini.stroke()
 }
 }
 return {refresh,draw}
}
