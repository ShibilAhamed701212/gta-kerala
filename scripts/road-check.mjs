import {localRoads,corridor,bounds} from '../src/roads.js'
import {Vector2} from '../vendor/three/three.module.min.js'
import fs from 'node:fs'
import {execFile} from 'node:child_process'
import {promisify} from 'node:util'
import {VectorTile,classifyRings} from '../vendor/tiles/vector-tile.mjs'
import Pbf from '../vendor/tiles/pbf.mjs'
const get=async url=>(await promisify(execFile)('curl',['-fsSL','--compressed','--retry','2','--max-time','30',url],{encoding:'buffer',maxBuffer:2**24})).stdout
globalThis.fetch=async path=>new Response(fs.readFileSync(path))
const source=JSON.parse(await get('https://tiles.openfreemap.org/planet')).tiles[0]
const rows=fs.readFileSync('docs/taluk-samples.csv','utf8').trim().split('\n').slice(1)
let next=0
const stats=[]
async function run(){
 while(next<rows.length){
 const [district,taluk,x,y]=rows[next++].split(','),i=+x,j=+y
 const size=40075016.686/16384/Math.cosh(Math.PI*(1-2*(j+.5)/16384))
 const roads=await localRoads(i,j,0,0,size)||[],clip=corridor(roads)
 const layer=new VectorTile(new Pbf(await get(source.replace('{z}',14).replace('{x}',i).replace('{y}',j)))).layers.building
 let total=0,adjusted=0,removed=0,conflicts=0
 const grid=new Map()
 for(const o of roads){
 const pts=o.loops[0],r=o.w/2
 for(let n=1;n<pts.length;n++){
 const a=pts[n-1],b=pts[n]
 for(let k=Math.floor((Math.min(a.x,b.x)-r)/40);k<=Math.floor((Math.max(a.x,b.x)+r)/40);k++)
 for(let l=Math.floor((Math.min(a.y,b.y)-r)/40);l<=Math.floor((Math.max(a.y,b.y)+r)/40);l++){
 const id=k*1000+l
 if(!grid.has(id))grid.set(id,[])
 grid.get(id).push([a,b,r])
 }
 }
 }
 function collision(p){
 const segments=grid.get(Math.floor(p.x/40)*1000+Math.floor(p.y/40))||[]
 return segments.some(([a,b,r])=>{
 const dx=b.x-a.x,dy=b.y-a.y,t=Math.min(1,Math.max(0,((p.x-a.x)*dx+(p.y-a.y)*dy)/(dx*dx+dy*dy)))
 return Math.hypot(p.x-a.x-t*dx,p.y-a.y-t*dy)<r
 })
 }
 for(let k=0;k<(layer?.length||0);k++){
 const f=layer.feature(k)
 if(f.properties.hide_3d)continue
 for(const group of classifyRings(f.loadGeometry())){
 const o=bounds({loops:group.map(loop=>loop.map(p=>new Vector2(p.x*size/f.extent,p.y*size/f.extent)))})
 if(o.x1-o.x0<1||o.z1-o.z0<1)continue
 total++
 const parts=clip(o)
 if(!parts.length)removed++
 else if(parts[0].setback)adjusted++
 for(const part of parts)for(const ring of part.loops)for(let k=1;k<ring.length;k++){
 const a=ring[k-1],b=ring[k],n=Math.ceil(a.distanceTo(b))
 for(let t=0;t<n;t++)if(collision(a.clone().lerp(b,t/n))){conflicts++;break}
 }
 }
 }
 stats.push([district,taluk,roads.length,total,adjusted,removed,conflicts])
 }
}
await Promise.all([run(),run(),run()])
fs.writeFileSync('docs/road-clearance.csv','district,taluk,road_sections,source_buildings,processed_near_roads,omitted,edges_inside_road\n'+stats.sort().map(r=>r.join(',')).join('\n')+'\n')
console.log(stats.length,[2,3,4,5,6].map(i=>stats.reduce((a,b)=>a+b[i],0)),stats.filter(r=>r[2]===0))
