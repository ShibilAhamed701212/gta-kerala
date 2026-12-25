import * as T from '../vendor/three/three.module.min.js'
import {createKeralaCharacter} from '../kerala-characters/rig-builder.js'
import {SanAndreasCharacterController} from '../kerala-characters/physics-locomotion.js'
const {sin,cos,min,max,hypot,abs,PI}=Math
function rickshaw(){
 const root=new T.Group(),wheels=[],black=0x191c1f,yellow=0xf5af14
 const cube=new T.BoxGeometry(),tyre=new T.CylinderGeometry(.235,.235,.136,16)
 const mats=new Map()
 function part(geometry,x,y,z,color){
 if(!mats.has(color))mats.set(color,new T.MeshStandardMaterial({color,roughness:.52,metalness:.15}))
 const m=new T.Mesh(geometry,mats.get(color));m.position.set(x,y,z);root.add(m);m.castShadow=true;return m
 }
 function box(x,y,z,w,h,d,c){
 const r=min(w*.21,d*.21,h*.25,.13)
 if(r<.018){const m=part(cube,x,y,z,c);m.scale.set(w,h,d);return m}
 const g=new T.BoxGeometry(w,h,d,8,6,8),p=g.attributes.position
 const lim=new T.Vector3(w*.5-r,h*.5-r,d*.5-r),neg=lim.clone().negate()
 const a=new T.Vector3(),b=new T.Vector3()
 for(let i=0;i<p.count;i++){
 a.fromBufferAttribute(p,i);b.copy(a).clamp(neg,lim);a.sub(b).setLength(r).add(b);p.setXYZ(i,a.x,a.y,a.z)
 }
 g.computeVertexNormals()
 return part(g,x,y,z,c)
 }
 box(0,.42,-.08,1.28,.21,1.98,black);box(0,.74,-.76,1.36,.5,.65,black)
 box(0,1.17,-1.06,1.38,.82,.07,black);box(0,1.28,-1.106,.87,.36,.025,0x2c4348)
 box(0,1.7,-.18,1.42,.18,1.96,black);box(0,1.58,.8,1.29,.12,.115,yellow)
 box(0,1.26,.87,1.18,.58,.045,0x475d66).rotation.x=-.22
 box(0,1.268,.902,.023,.59,.025,black).rotation.x=-.22
 box(0,1.05,.945,1.15,.032,.032,black)
 box(0,.83,1.182,.28,.047,.019,0xa09d87)
 box(0,1.63,.86,.45,.155,.13,0x231f19)
 box(0,1.63,.93,.383,.082,.026,0xf1bb42)
 box(0,.53,1.16,1.24,.08,.09,0x949487)
 for(const side of [-1,1]){
 const lamp=part(new T.SphereGeometry(.086,12,9),side*.432,.802,1.166,0xf8e2b3)
 lamp.scale.z=.63
 box(.667*side,1.33,.84,.21,.025,.038,0x858076)
 box(.306*side,1.213,.957,.32,.016,.019,0x18171a).rotation.z=.37
 }
 box(0,.8,.99,1.23,.42,.35,yellow);box(0,.54,1.03,1.14,.25,.19,black)
 box(0,.72,1.18,.46,.12,.025,0xfffaf0);box(0,.59,-1.1,.44,.12,.025,yellow)
 box(0,.72,-.52,1.25,.16,.42,0x5a4331)
 box(0,1.06,.31,.46,.49,.29,0xb18954)
 part(new T.SphereGeometry(.16,10,8),0,1.43,.32,0x573c2b)
 for(const s of [-1,1]){
 box(.62*s,1.28,.86,.07,.75,.065,yellow).rotation.x=-.22
 box(.66*s,1.19,-.39,.053,.91,.054,0xafa992)
 box(.67*s,.86,-.7,.032,.12,.76,yellow)
 box(.55*s,.83,1.18,.125,.115,.06,0xfff5bd);box(.54*s,.78,-1.105,.11,.17,.045,0xbc2f1b)
 box(.76*s,1.25,.85,.13,.14,.04,black)
 }
 for(const [x,z] of [[-.634,-.67],[.634,-.67],[0,1.04]]){
 const m=part(tyre,x,.235,z,0x151413);m.rotation.z=PI/2;wheels.push(m)

 const hub=part(tyre,x,.235,z,0x868482);hub.rotation.z=PI/2;hub.scale.set(.49,1.08,.49)
 }
 return {root,wheels}
}
function route(road,reverse){
 const pts=road.loops[0],points=reverse?[...pts].reverse():pts
 let length=0
 const legs=[]
 for(let i=1;i<points.length;i++){
 const a=points[i-1],b=points[i],l=a.distanceTo(b)
 if(l<.03)continue
 legs.push({x:a.x,z:a.y,dx:(b.x-a.x)/l,dz:(b.y-a.y)/l,s:length,l});length+=l
 }
 function at(t,offset){
 t=min(length,max(0,t))
 const p=legs.find(k=>k.s+k.l>=t)||legs.at(-1)
 return {x:p.x+p.dx*(t-p.s)+p.dz*offset,z:p.z+p.dz*(t-p.s)-p.dx*offset,dx:p.dx,dz:p.dz}
 }
 return {at,length,road,legs,reverse}
}
export function streetLife({scene,ground,player,objects,bx,bz,blocked,climate}){
 const actors=[],used=new Set(),walked=new Set()
 let timer=0,cycle=0
 const ids=['suresh_auto','maya_chechi','anjali_student','chacko_elder']
 function paths(){
 const roads=new Set()
 for(let i=bx(player.x)-1;i<=bx(player.x)+1;i++)for(let j=bz(player.z)-1;j<=bz(player.z)+1;j++)
 for(const o of objects(i,j))if(o.type==='transportation'&&o.w>=2)roads.add(o)
 const candidates=[]
 for(const o of roads){
 const r=route(o,!o.one&&cycle%2===1)
 if(r.length<20)continue
 let near=1e6,s=0
 for(const l of r.legs){
 const a=min(l.l,max(0,(player.x-l.x)*l.dx+(player.z-l.z)*l.dz))
 const d=hypot(l.x+a*l.dx-player.x,l.z+a*l.dz-player.z)
 if(d<near){near=d;s=l.s+a}
 }
 if(near<125)candidates.push({r,s,near})
 }
 return candidates.sort((a,b)=>a.near-b.near)
 }
 function attach(actor,roads){
 for(const {r,s} of roads){
 const o=r.road
 if((actor.motor?used:walked).has(o)||actor.motor&&(!o.drive||r.length<39))continue
 const offset=actor.motor?(o.w<5?.72:o.w*.23):o.w/2+.66
 let t=max(2,min(r.length-5,s+(actor.motor?-34:cycle<3?16:-30)))
 if(!actor.motor&&abs(t-s)<9)t=max(1,s-14)
 const p=r.at(t,offset)
 if(hypot(p.x-player.x,p.z-player.z)<(cycle<3?8:31)||blocked(p.x,p.z,actor.motor?.84:.22))continue
 actor.route=r;actor.t=t;actor.offset=offset;actor.speed=0;actor.wait=0;actor.terminal=false
 actor.root.visible=true;actor.root.position.set(p.x,ground(p.x,p.z)+.11,p.z)
 actor.root.rotation.y=Math.atan2(p.dx,p.dz)
 ;(actor.motor?used:walked).add(o);return
 }
 }
 function retire(a){(a.motor?used:walked).delete(a.route.road);a.route=null;a.root.visible=false}
 function connect(a){
 const r=a.route,last=r.at(r.length,0)
 let candidate=null,score=-1
 const choices=new Set()
 for(let b=bx(last.x)-1;b<=bx(last.x)+1;b++)for(let c=bz(last.z)-1;c<=bz(last.z)+1;c++)
 for(const road of objects(b,c))if(road.drive&&!used.has(road))choices.add(road)
 for(const road of choices){
 for(const reverse of road.one?[false]:[false,true]){
 const pts=road.loops[0],p=reverse?pts.at(-1):pts[0]
 if(hypot(last.x-p.x,last.z-p.y)>1.2)continue
 const next=route(road,reverse)
 if(next.length<4)continue
 const start=next.at(0,0),dot=last.dx*start.dx+last.dz*start.dz
 if(dot>score&&dot>-.35){candidate=next;score=dot}
 }
 }
 if(!candidate)return false
 used.delete(r.road);used.add(candidate.road)
 a.route=candidate;a.t=0;a.offset=candidate.road.w*.23
 return true
 }
 function update(dt){
 timer-=dt
 if(timer<=0){
 timer=1.2;cycle++
 const roads=paths()
 if(actors.length<6&&roads.length>actors.length/2){
 const motor=actors.length%2===0
 const a=motor?rickshaw():createKeralaCharacter(T,ids[Math.floor(actors.length/2)])
 if(!motor)a.ctrl=new SanAndreasCharacterController(T,a,{getGroundY:(x,z)=>ground(x,z)+.077})
 a.motor=motor;scene.add(a.root);a.root.visible=false;actors.push(a)
 }
 for(const a of actors)if(!a.route)attach(a,roads)
 }
 for(const a of actors){
 if(!a.route)continue
 const r=a.route,p=a.root.position,dist=hypot(p.x-player.x,p.z-player.z)
 if(dist>178){retire(a);continue}
 if(a.motor&&r.length-a.t<1.65&&!a.terminal){
 if(connect(a))continue
 a.terminal=true
 }
 const look=r.at(a.t+(a.motor?2:.62),a.offset)
 const theta=Math.atan2(look.x-p.x,look.z-p.z)
 if(!a.motor){
 const can=!(blocked(look.x,look.z,.24)||dist<1.3)
 if(!can||a.t>=r.length-.6){
 a.ctrl.update(dt,{})
 a.wait+=dt
 if(a.wait>1.4){a.route=route(r.road,!r.reverse);a.t=r.length-a.t;a.offset=-a.offset;a.wait=0}
 }else{
 a.ctrl.update(dt,{moveX:sin(theta),moveZ:cos(theta)})
 a.t+=dt*a.ctrl.def.walkSpeed
 }
 continue
 }
 const brake=climate.wet*1.8+1.8
 let stop=r.length-a.t-1.5
 const dx=sin(theta),dz=cos(theta)
 for(const other of [player,...actors.filter(b=>b!==a&&b.route).map(b=>b.root.position)]){
 const u=other.x-p.x,v=other.z-p.z,L=u*dx+v*dz
 if(L>0&&abs(u*dz-v*dx)<1.6)stop=min(stop,L-3.5)
 }
 if(blocked(look.x,look.z,.78))stop=0
 const speed=min(r.road.w>=7?8.8:5.6,Math.sqrt(max(0,stop)*10/brake))
 a.speed+=max(-dt*5.8,min(dt*1.75,speed-a.speed))
 if(stop<=.06)a.speed=0
 if(a.speed<.07){a.wait+=dt;if(a.wait>5&&dist>35){retire(a);continue}}else a.wait=0
 const travel=min(a.speed*dt,max(0,stop));a.t+=travel
 const next=r.at(a.t,a.offset)
 const d=hypot(next.x-p.x,next.z-p.z),f=min(1,travel/max(.0001,d))
 p.x+=(next.x-p.x)*f;p.z+=(next.z-p.z)*f;p.y=ground(p.x,p.z)+.114
 const delta=theta-a.root.rotation.y
 a.root.rotation.y+=Math.atan2(sin(delta),cos(delta))*min(1,dt*5)
 a.root.rotation.order='YXZ'
 a.root.rotation.x=-Math.atan2(ground(p.x+dx,p.z+dz)-ground(p.x-dx,p.z-dz),2)
 for(const wheel of a.wheels)wheel.rotateY(travel/.235)
 }
 }
 function collides(x,z){
 return actors.some(a=>{
 if(!a.route)return false
 const p=a.root.position,u=x-p.x,v=z-p.z,t=a.root.rotation.y
 return a.motor?abs(u*cos(t)-v*sin(t))<1&&abs(u*sin(t)+v*cos(t))<1.57:hypot(u,v)<.52
 })
 }
 function draw(ctx){
 for(const a of actors)if(a.route){
 const p=a.root.position
 ctx.fillStyle=a.motor?'#ffb128':'#eaf3e1'
 ctx.beginPath();ctx.arc(p.x,p.z,a.motor?3.7:2.2,0,2*PI);ctx.fill()
 }
 }
 return {update,collides,draw}
}
