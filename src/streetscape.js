import * as T from '../vendor/three/three.module.min.js'
import {facade} from './architecture.js'
const {hypot,abs,min,max,sin,cos,PI}=Math
const local=fetch('assets/maps/street-nodes.json').then(r=>r.json()).catch(()=>({}))
export async function streetNodes(bins,key,x0,z0,size){
 bins.features=new Map()
 for(const [x,z,k] of (await local)[key]||[]){
 const id=(x>>11)*16+(z>>11)
 if(!bins.features.has(id))bins.features.set(id,[])
 bins.features.get(id).push([x0+x*size/32768,z0+z*size/32768,k])
 }
}
function nearest(x,z,obs,segment,normal){
 let best=45,out
 for(const o of obs)if(o.w>=2.8&&x>=o.x0-best&&x<=o.x1+best&&z>=o.z0-best&&z<=o.z1+best){
 const line=o.loops[0]
 for(let i=1;i<line.length;i++){
 const a=line[i-1],b=line[i],d=a.distanceTo(b)
 if(d<.05)continue
 const [u,v]=segment(x,z,a,b),dist=hypot(x-u,z-v)
 if(dist>=best||normal&&(u-x)*normal[0]+(v-z)*normal[1]<dist*.53)continue
 const dx=(b.x-a.x)/d,dz=(b.y-a.y)/d
 best=dist;out={u,v,dist,dx,dz,w:o.w/2,road:o}
 }
 }
 return out
}
export function orient(h,obs,segment){
 if(h.front||h.streetFace)return
 const ring=h.loops[0]
 let best=Infinity
 for(let i=1;i<ring.length;i++){
 const a=ring[i-1],b=ring[i],L=a.distanceTo(b)
 if(L<2.7)continue
 const x=(a.x+b.x)/2,z=(a.y+b.y)/2
 const hit=nearest(x,z,obs,segment,[(b.y-a.y)/L,(a.x-b.x)/L])
 if(!hit)continue
 const score=hit.dist-hit.w-min(16,L)*.25
 if(score<best){best=score;h.streetFace=i;h.market=/market|bazaar|bazar|shopping/i.test(hit.road.name||"")&&hit.dist-hit.w<10}
 }
}
export function fittings(points,b,obs,{segment,ground,clear,prop,glbProp}){
 const steel=0x565e5c,ivory=0xe1d6bb,yellow=0xc99228
 for(const [x,z,k] of points){
 const hit=nearest(x,z,obs,segment)
 if(!hit)continue
 const {u,v:Z,w,road}=hit
 const s=(x-u)*hit.dz-(z-Z)*hit.dx>0?-1:1
 const dx=s*hit.dx,dz=s*hit.dz
 const crossing=k==='crossing'
 if(crossing&&hit.dist>w+.5)continue
 const dist=crossing?0:max(w+(k==='bus_stop'||k==='kiosk'?2.52:1),hit.dist)
 const X=u-dz*dist,Y=Z+dx*dist,angle=Math.atan2(dz,-dx)
 const {box,panel,pipe,v,face}=facade(new T.Vector2(X,Y),new T.Vector2(X+dx,Y+dz),b)
 const base=ground(X,Y)+(dist<=w+1.4?.157:0)
 if(crossing){
 for(let t=-w+.36;t<w-.32;t+=.68){
 const p=(a,c)=>{const [i,,j]=v(a,0,c);return [i,ground(i,j)+.145+min(w,10)*.004,j]}
 b.trim.quad(p(-1.28,t),p(1.28,t),p(1.28,t+.32),p(-1.28,t+.32),0xf2edd4)
 }
 continue
 }
 if(!clear(X,Y,.28))continue
 if(k==='bus_stop'||k==='kiosk'){
 if(![-1.52,1.52,0].every(t=>{const [a,,c]=v(t,0,0);return clear(a,c,.67)&&abs(ground(a,c)-base)<.28}))continue
 const h=base
 for(const t of [-1.5,1.5])for(const c of [-.54,.54])pipe(t,c,h-.38,h+2.48,.055,steel)
 box('trim',-1.57,1.57,h-.35,h+.055,-.65,.65,0x908e86)
 box('metal',-1.68,1.68,h+2.41,h+2.55,-.77,.77,0x285658)
 box('metal',-1.68,1.68,h+2.29,h+2.41,.68,.77,yellow)
 if(k==='bus_stop'){
 panel('glass',-1.47,1.47,h+.45,h+2.34,-.54,0x83918c)
 prop('bench',v(0,h+.055,0),angle)
 pipe(1.83,0,h-.31,h+2.52,.041,steel)
 box('metal',1.51,2.15,h+2.1,h+2.64,-.04,.057,0x224577)
 panel('trim',1.65,2.01,h+2.18,h+2.55,.059,ivory)
 panel('trim',1.68,1.98,h+2.32,h+2.51,.061,0x1a3750)
 }else{
 box('metal',-1.45,1.45,h+.055,h+.99,-.51,.51,0x7b432e)
 prop('fruit',v(.62,h+.99,.12),angle)
 prop('chair',v(-.36,h+.055,-.19),angle+PI)
 }
 }else if(k==='bench')prop('bench',[X,base,Y],angle)
 else if(k==='waste_basket'){
 pipe(0,0,base-.1,base+.88,.264,0x36624b,12);pipe(0,0,base+.84,base+.94,.295,steel,12)
 }else if(k.includes('parking')){
 if(k==='parking'){
 if(glbProp){glbProp('sign_noparking',[X,base,Y],angle);continue}
 pipe(0,0,base-.18,base+2.44,.047,steel)
 box('metal',-.31,.31,base+1.87,base+2.52,-.055,.05,0x184372)
 panel('trim',-.12,-.056,base+1.98,base+2.41,.055,ivory)
 for(const y of [2.17,2.35])panel('trim',-.06,.13,base+y,base+y+.06,.055,ivory)
 panel('trim',.08,.14,base+2.21,base+2.35,.055,ivory)
 }else cycle(b,v,box,base,k==='motorcycle_parking')
 }else if(k==='stop'&&glbProp){
 glbProp('sign_stop',[X,base,Y],angle)
 }else if(k==='auto_stand'){
 // Kerala Auto-Rickshaw stand signpost & shade pole
 pipe(0,0,base-.24,base+2.75,.052,0xf5af14)
 box('metal',-.58,.58,base+2.20,base+2.74,-.04,.05,0x191b1d)
 panel('trim',-.53,.53,base+2.25,base+2.69,.054,0xf5af14)
 box('metal',-.46,.46,base+2.36,base+2.42,.056,.065,0x191b1d)
 box('metal',-.36,.36,base+2.50,base+2.56,.056,.065,0x191b1d)
 }else if(k==='vendor_stall'){
 // Roadside Kerala fruit/vegetable stall with bright tarpaulin canopy
 for(const tx of [-1.05,1.05])for(const tz of [-.55,.55])pipe(tx,tz,base-.15,base+2.15,.032,0x6e4b2c)
 box('wood',-1.08,1.08,base+.68,base+.80,-.58,.58,0x855630)
 box('trim',-1.06,1.06,base+.0,base+.68,-.54,.54,0x4d6b52)
 face('trim',v(-1.18,base+2.18,-.72),v(1.18,base+2.18,-.72),v(1.18,base+1.82,.78),v(-1.18,base+1.82,.78),0x1d6896,1,1)
 prop('fruit',v(-.42,base+.80,.06),angle)
 prop('fruit',v(.42,base+.80,-.08),angle+.8)
 }else{
 const lamp=k==='street_lamp',power=k==='transformer'
 if(glbProp&&lamp){glbProp('lamp_single',[X,base,Y],angle);continue}
 if(glbProp&&k==='traffic_signals'){glbProp('traffic_light',[X,base,Y],angle);continue}
 pipe(0,0,base-.31,base+(lamp?6.22:power?5.4:3.3),.069,steel)
 if(lamp){
 box('metal',-.045,.045,base+6.15,base+6.22,0,1.57,steel)
 box('metal',-.148,.148,base+6.03,base+6.17,1.14,1.89,ivory)
 }else if(power){
 box('metal',-.56,.56,base+2.52,base+3.68,-.41,.41,0x616952)
 for(let j=-5;j<=5;j++)box('metal',j*.09,j*.09+.032,base+2.64,base+3.59,.41,.61,steel)
 for(const t of [-.3,0,.3])pipe(t,.13,base+3.68,base+4,.052,0x3b291b)
 }else if(k==='traffic_signals'){
 box('metal',-.19,.19,base+2.28,base+3.33,-.14,.145,0x20251f)
 for(let i=0;i<3;i++){
 const h=base+3.15-i*.335
 for(let j=0;j<12;j++){
 const p=a=>v(.124*cos(a*PI/6),h+.124*sin(a*PI/6),.15)
 b.trim.tri(v(0,h,.15),p(j),p(j+1),[0xad3222,0xa86d1c,0x34894e][i])
 }
 }
 }else box('metal',-.31,.31,base+2.63,base+3.31,-.04,.045,0xa43826)
 }
 }
}
function cycle(b,v,box,y,motor){
 const end=(x,h,z)=>v(x,h+y,z)
 const tube=(x,h,X,H,r,c)=>{
 const angle=Math.atan2(H-h,X-x),dx=-r*sin(angle),dy=r*cos(angle)
 b.metal.quad(end(x+dx,h+dy,0),end(X+dx,H+dy,0),end(X-dx,H-dy,0),end(x-dx,h-dy,0),c)
 }
 for(const x of [-.59,.59])for(let j=0;j<20;j++){
 const p=(i,r,z)=>end(x+r*cos(i*PI/10),.31+r*sin(i*PI/10),z)
 const w=motor?.063:.022
 b.trim.quad(p(j,.31,-w),p(j+1,.31,-w),p(j+1,.31,w),p(j,.31,w),0x232323)
 for(const z of [-w,w]){
 b.trim.quad(p(j,.31,z),p(j+1,.31,z),p(j+1,.31-w,z),p(j,.31-w,z),0x252422)
 b.metal.tri(p(j,.28,z),p(j+.19,.28,z),end(x,.31,z),0xbaaea1)
 }
 }
 for(const [a,h,c,d] of [[-.59,.31,-.22,.74],[-.59,.31,0,.29],[-.22,.74,0,.29],[0,.29,.39,.74],[-.22,.74,.39,.74],[.59,.31,.3,.99]])tube(a,h,c,d,motor?.04:.018,0x57332a)
 box('metal',-.39,-.11,y+.74,y+.814,-.09,.09,0x201e1c)
 box('metal',.26,.31,y+.98,y+1.02,-.28,.28,0x373634)
 if(motor){box('metal',-.15,.28,y+.32,y+.62,-.16,.16,0x433f3b);box('metal',-.095,.31,y+.62,y+.84,-.15,.15,0x7c2b1c)}
}
