import fs from 'node:fs'
import {promisify} from 'node:util'
import {execFile} from 'node:child_process'
import {VectorTile,classifyRings} from '../vendor/tiles/vector-tile.mjs'
import Pbf from '../vendor/tiles/pbf.mjs'
const get=async url=>(await promisify(execFile)('curl',['-fsSL','--compressed','--retry','2','--max-time','35',url],{encoding:'buffer',maxBuffer:2**24})).stdout
const url=JSON.parse(await get('https://tiles.openfreemap.org/planet')).tiles[0]
const rows=JSON.parse(fs.readFileSync('assets/maps/kerala.geojson')).features.map(x=>x.properties).filter(p=>p.t)
const results=[]
let next=0
async function check(){
 while(next<rows.length){
 const {x,y,d,t}=rows[next++],i=Math.floor((x+180)/360*16384),j=Math.floor((1-Math.asinh(Math.tan(y*Math.PI/180))/Math.PI)*16384/2)
 try{
 const layers=new VectorTile(new Pbf(await get(url.replace('{z}',14).replace('{x}',i).replace('{y}',j)))).layers
 let buildings=0,named=0,education=0,retail=0
 for(let k=0;k<(layers.building?.length||0);k++)buildings+=classifyRings(layers.building.feature(k).loadGeometry()).length
 for(let k=0;k<(layers.poi?.length||0);k++){
 const p=layers.poi.feature(k).properties
 if(!p.name)continue
 named++
 if(['school','college','university','kindergarten'].includes(p.class))education++
 if(/shop|store|grocery|bakery|pharmacy/.test(p.class))retail++
 }
 results.push([d,t,i,j,buildings,named,education,retail])
 }catch(e){console.error(t,e.message)}
 }
}
await Promise.all([check(),check(),check()])
fs.writeFileSync('docs/taluk-samples.csv','district,taluk,z14_x,z14_y,footprints,named_pois,education,retail\n'+results.sort().map(a=>a.join(',')).join('\n')+'\n')
console.log(results.length,new Set(results.map(a=>a[0])).size,[4,5,6,7].map(i=>[results.filter(a=>a[i]>0).length,results.reduce((s,a)=>s+a[i],0)]))
