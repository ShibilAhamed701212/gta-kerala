import {construct,family} from '../src/architecture.js'
import {Vector2} from '../vendor/three/three.module.min.js'
import assert from 'node:assert/strict'
const styles=['traditional','modern','flats','shop','mall','tea','lodge','office','school','clinic','community','temple','church','mosque','warehouse','heritage_warehouse','heritage_colonial','heritage_shophouse','modern_villa','nalukettu','bakery','market_hall','gov_office','terminal','fuel','kiosk']
const samples=[{},{},{h:14},{group:'Shops'},{kind:'mall'},{group:'Food'},{group:'Stay'},{kind:'office'},{group:'Education'},{group:'Health'},{kind:'community'},{kind:'temple'},{kind:'church'},{kind:'mosque'},{kind:'industrial'},{typology:'heritage_warehouse'},{typology:'heritage_colonial'},{typology:'heritage_shophouse'},{typology:'modern_villa'},{typology:'nalukettu'},{typology:'bakery'},{typology:'market_hall'},{typology:'gov_office'},{kind:'bus_station'},{kind:'fuel'},{group:'Shops'}]
let runs=0
for(const [index,t] of styles.entries()){
 for(const detailed of [true,false])for(const slope of [-.18,0,.14]){
 const l=t==='kiosk'?6:16,d=t==='kiosk'?5:11
 const loops=[[[0,0],[l,0],[l,d],[0,d],[0,0]].map(p=>new Vector2(...p))]
 const h=samples[index].h||7.3
 const o={loops,x0:0,z0:0,x1:l,z1:d,h,front:{i:1},typology:samples[index].typology,places:samples[index].group||samples[index].kind?[samples[index]]:undefined}
 const seed=index===1?1:0
 assert.equal(family(o,seed),t)
 const b={}
 for(const key of ['wood','walls','masonry','metal','trim','glass','roof','signs']){
 b[key]={uv:[],n:0,tri(...args){for(const v of args.slice(0,3))assert.ok(v.every(Number.isFinite));this.n+=3;this.uv.push(0,0,1,0,1,1)},quad(a,b,c,d){this.tri(a,b,c);this.tri(a,c,d)}}
 }
 construct(o,b,{geo:()=>[0,seed*.00001],ground:(x,z)=>x*slope,clear:()=>true,prop:()=>{}},detailed)
 for(const batch of Object.values(b))assert.equal(batch.uv.length,batch.n*2)
 if(detailed)assert.equal(b.masonry.slots.length,b.masonry.n)
 assert.ok(b.walls.n>0)
 runs++
 }
}
console.log(runs,'facade cases passed')
