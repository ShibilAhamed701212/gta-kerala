import * as T from '../vendor/three/three.module.min.js'
import clipping from '../vendor/polygon/clip.mjs'
const types='motorway trunk primary secondary tertiary unclassified residential living_street service track road pedestrian cycleway path footway steps bridleway'.split(' ')
const defaults=[10.5,10,9,8,7.4,6.5,5.8,5,4.4,3.4,6,3.4,2.4,1.9,1.8,1.6,2]
const {max,min,abs,hypot,floor}=Math
const cache=new Map()
let index
export async function localRoads(i,j,x0,z0,size){
 try{
 index??=fetch('assets/maps/roads/index.json').then(r=>r.json()).then(x=>new Set(x.tiles))
 const id=(i>>2)+'-'+(j>>2)
 if(!(await index).has(id))return null
 if(!cache.has(id)){
 if(cache.size>=8)cache.delete(cache.keys().next().value)
 cache.set(id,fetch('assets/maps/roads/'+id+'.bin').then(r=>new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).json()))
 }
 const roads=[]
 for(const [tile,k,width,lanes,flags,name,pts] of await cache.get(id)){
 if(tile!==4*(i&3)+(j&3))continue
 const one=!!(flags&1),ramp=!!(flags&4)
 const w=width?width/100:lanes?lanes*(k<=3?3.5:3.15)+(lanes===1?.7:.35):ramp?4.5:one&&k<8?min(defaults[k],k<4?7.2:4.2):defaults[k]
 const line=[]
 for(let l=0;l<pts.length;l+=2){
 const p=new T.Vector2(x0+pts[l]*size/32768,z0+pts[l+1]*size/32768)
 if(!line.length||line.at(-1).distanceTo(p)>.08)line.push(p)
 }
 if(line.length<2)continue
 roads.push({type:'transportation',loops:[line],one,name,w,lanes:lanes||(w>=6.8?Math.round(w/3.5):1),kind:types[k],source:width?'OSM width':lanes?'Lane estimate':'Class estimate',bridge:!!(flags&2),unpaved:!!(flags&8)||k===9,drive:k<=10&&k!==9&&w>=4})
 }
 return roads.length?roads:null
 }catch(e){console.warn('Using vector road fallback',e.message);return null}
}
export function bounds(o){
 o.x0=o.z0=Infinity;o.x1=o.z1=-Infinity
 for(const p of o.loops[0]){o.x0=min(o.x0,p.x);o.x1=max(o.x1,p.x);o.z0=min(o.z0,p.y);o.z1=max(o.z1,p.y)}
 return o
}
// Reserve a continuous strip along each segment. Rounded ends also protect junctions.
export function corridor(roads){
 const groups=new Map(),id=(x,y)=>floor(x/32)*1048576+floor(y/32)
 function each(x,y,X,Y,fn){
 for(let i=floor(x/32);i<=floor(X/32);i++)for(let j=floor(y/32);j<=floor(Y/32);j++)fn(id(i*32,j*32))
 }
 for(const road of roads){
 const line=road.loops[0],r=road.w/2+(road.w>=5?1.65:road.w>=3?1.12:.42)
 for(let k=1;k<line.length;k++){
 const a=line[k-1],b=line[k],dx=b.x-a.x,dy=b.y-a.y,L=hypot(dx,dy)
 if(L<.01)continue
 const edge={a,b,r,dx,dy,L,x:min(a.x,b.x)-r,y:min(a.y,b.y)-r,X:max(a.x,b.x)+r,Y:max(a.y,b.y)+r}
 each(edge.x,edge.y,edge.X,edge.Y,key=>{if(!groups.has(key))groups.set(key,[]);groups.get(key).push(edge)})
 }
 }
 function nearby(o){
 const hits=new Set()
 each(o.x0,o.z0,o.x1,o.z1,key=>{
 for(const edge of groups.get(key)||[]){
 const {a,r,dx,dy,L,x,y,X,Y}=edge
 if(X<o.x0||Y<o.z0||x>o.x1||y>o.z1)continue
 const dist=(((o.x0+o.x1)/2-a.x)*dy-((o.z0+o.z1)/2-a.y)*dx)/L
 if(abs(dist)>r+(abs(dy)*(o.x1-o.x0)+abs(dx)*(o.z1-o.z0))/(2*L))continue
 hits.add(edge)
 }
 })
 return [...hits]
 }
 return o=>{
 const hits=nearby(o)
 if(!hits.length)return [o]
 const cuts=hits.map(edge=>{
 if(edge.poly)return edge.poly
 const {a,b,dx,dy,r}=edge,theta=Math.atan2(dy,dx),ring=[]
 for(const p of [b,a])for(let n=0;n<=6;n++){
 const t=theta+(p===b?-1:1)*Math.PI/2+n*Math.PI/6
 ring.push([p.x+r*1.036*Math.cos(t),p.y+r*1.036*Math.sin(t)])
 }
 ring.push(ring[0]);return edge.poly=[ring]
 })
 let parts
 try{parts=clipping.difference(o.loops.map(loop=>loop.map(p=>[p.x,p.y])),...cuts)}
 catch{return []}
 return parts.filter(poly=>poly[0].length>=4).map(poly=>bounds({...o,loops:poly.map(r=>r.map(([x,z])=>new T.Vector2(x,z))),setback:true})).filter(h=>abs(T.ShapeUtils.area(h.loops[0]))>4&&min(h.x1-h.x0,h.z1-h.z0)>1)
 }
}
