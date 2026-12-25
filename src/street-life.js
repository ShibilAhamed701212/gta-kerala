import * as T from '../vendor/three/three.module.min.js'
import {
 Kerala100AssetCache,
 Kerala100NPCController,
} from '../kerala_npc_library/runtime/kerala-npc-library.js?v=solid3'
const {sin,cos,min,max,hypot,abs,PI}=Math

function makeMatCache(){
 const mats=new Map()
 return (color,rough=.52,metal=.15)=>{
 const k=color+'|'+rough+'|'+metal
 if(!mats.has(k))mats.set(k,new T.MeshStandardMaterial({color,roughness:rough,metalness:metal}))
 return mats.get(k)
 }
}
const getMat=makeMatCache()
const sharedCube=new T.BoxGeometry()

function addPart(root,geometry,x,y,z,color,rough=.52,metal=.15){
 const m=new T.Mesh(geometry,getMat(color,rough,metal))
 m.position.set(x,y,z);m.castShadow=true;root.add(m);return m
}
function addBox(root,x,y,z,w,h,d,c,rough=.52,metal=.15){
 const m=addPart(root,sharedCube,x,y,z,c,rough,metal);m.scale.set(w,h,d);return m
}
function addWheel(root,wheels,x,z,r,w){
 const tyre=new T.CylinderGeometry(r,r,w,14)
 const m=addPart(root,tyre,x,r,z,0x161615,.85,.08);m.rotation.z=PI/2;wheels.push(m)
 const hub=addPart(root,tyre,x,r,z,0x8d8b86,.45,.45);hub.rotation.z=PI/2;hub.scale.set(.50,1.08,.50)
}

function rickshaw(){
 const root=new T.Group(),wheels=[],black=0x191c1f,yellow=0xf5af14
 addBox(root,0,.42,-.08,1.28,.21,1.98,black)
 addBox(root,0,.74,-.76,1.36,.5,.65,black)
 addBox(root,0,1.17,-1.06,1.38,.82,.07,black)
 addBox(root,0,1.28,-1.106,.87,.36,.025,0x2c4348,.18,.3)
 addBox(root,0,1.7,-.18,1.42,.18,1.96,black)
 addBox(root,0,1.58,.8,1.29,.12,.115,yellow)
 addBox(root,0,1.26,.87,1.18,.58,.045,0x475d66,.15,.25).rotation.x=-.22
 addBox(root,0,.8,.99,1.23,.42,.35,yellow)
 addBox(root,0,.54,1.03,1.14,.25,.19,black)
 addBox(root,0,.72,-.52,1.25,.16,.42,0x5a4331,.75,.05)
 addBox(root,0,1.06,.31,.46,.49,.29,0xb18954,.72,.05)
 addPart(root,new T.SphereGeometry(.16,10,8),0,1.43,.32,0x573c2b,.7,.05)
 for(const s of [-1,1]){
 addBox(root,.62*s,1.28,.86,.07,.75,.065,yellow).rotation.x=-.22
 addBox(root,.66*s,1.19,-.39,.053,.91,.054,0xafa992)
 addBox(root,.67*s,.86,-.7,.032,.12,.76,yellow)
 addBox(root,.55*s,.83,1.18,.125,.115,.06,0xfff5bd,.3,.1)
 addBox(root,.54*s,.78,-1.105,.11,.17,.045,0xbc2f1b,.3,.1)
 }
 addWheel(root,wheels,-.634,-.67,.235,.136)
 addWheel(root,wheels,.634,-.67,.235,.136)
 addWheel(root,wheels,0,1.04,.235,.136)
 return {root,wheels,kind:'auto',minRoadW:4.0,halfLen:1.45,halfWid:.82,maxSpeed:7.8}
}

function ksrtcBus(){
 const root=new T.Group(),wheels=[],red=0xb22820,cream=0xf2e8cf,dark=0x222528
 addBox(root,0,.78,0,2.38,.42,8.4,dark,.7,.2)
 addBox(root,0,1.38,0,2.42,1.02,8.48,red,.44,.16)
 addBox(root,0,2.14,0,2.40,.58,8.44,cream,.46,.12)
 addBox(root,0,2.78,0,2.36,.82,8.36,red,.44,.16)
 addBox(root,0,3.24,0,2.24,.14,8.1,0xded8c8,.58,.1)
 // Windows band
 for(const s of [-1,1]){
 addBox(root,s*1.215,2.22,0,.04,.82,7.3,0x273c46,.15,.35)
 addBox(root,s*1.21,1.65,0,.05,.16,8.44,0xe8b944,.4,.15)
 addBox(root,s*.82,1.02,4.25,.28,.16,.05,0xfff3c4,.2,.1)
 addBox(root,s*.82,1.02,-4.25,.22,.24,.05,0xd92d1e,.3,.1)
 }
 addBox(root,0,2.22,4.25,2.18,.84,.05,0x2b424c,.14,.3)
 // Malayalam destination board glow
 addBox(root,0,2.86,4.22,1.42,.26,.06,0x191d19,.5,.1)
 addBox(root,0,2.86,4.255,1.26,.16,.02,0xffd15c,.3,.1)
 for(const x of [-1.14,1.14])for(const z of [-2.45,2.55])addWheel(root,wheels,x,z,.46,.28)
 return {root,wheels,kind:'ksrtc_bus',minRoadW:6.8,halfLen:4.5,halfWid:1.35,maxSpeed:8.4}
}

const CAR_PALETTES=[0xf2f2ec,0x9ca4ab,0x2d4a66,0x7d2924,0x364f44,0xd4b67c]
function keralaCar(seed=0){
 const root=new T.Group(),wheels=[],col=CAR_PALETTES[seed%CAR_PALETTES.length]
 addBox(root,0,.58,0,1.68,.54,3.88,col,.36,.28)
 addBox(root,0,1.06,-.24,1.52,.52,2.15,col,.36,.25)
 addBox(root,0,1.04,.86,1.42,.44,.06,0x283e47,.14,.35).rotation.x=-.48
 addBox(root,0,1.04,-1.28,1.38,.40,.06,0x283e47,.14,.35).rotation.x=.42
 addBox(root,0,1.06,-.24,1.55,.36,1.76,0x23363f,.16,.32)
 addBox(root,0,.46,1.95,1.64,.22,.08,0x1d1f21,.65,.12)
 addBox(root,0,.46,-1.95,1.64,.22,.08,0x1d1f21,.65,.12)
 for(const s of [-1,1]){
 addBox(root,s*.58,.66,1.96,.28,.12,.04,0xfff6c7,.2,.1)
 addBox(root,s*.58,.68,-1.96,.28,.12,.04,0xba2a1e,.3,.1)
 }
 for(const x of [-.78,.78])for(const z of [-1.22,1.26])addWheel(root,wheels,x,z,.30,.19)
 return {root,wheels,kind:'car',minRoadW:4.8,halfLen:2.25,halfWid:.98,maxSpeed:9.2}
}

function keralaScooter(seed=0){
 const root=new T.Group(),wheels=[],col=[0x1c4f6b,0x912922,0x2c3032,0xe8e5dc][seed%4]
 addBox(root,0,.46,0,.42,.24,1.35,col,.4,.22)
 addBox(root,0,.86,.56,.34,.52,.22,col,.4,.22)
 addBox(root,0,1.12,.58,.66,.06,.06,0x222426,.5,.4)
 addBox(root,0,.78,-.28,.38,.12,.68,0x221f1c,.8,.05)
 // Rider silhouette in shirt + helmet
 addBox(root,0,1.12,-.12,.38,.56,.26,[0x2c6b4e,0xd99a38,0x2e4e7d,0x8c3a32][seed%4],.72,.05)
 addPart(root,new T.SphereGeometry(.155,10,8),0,1.56,-.06,0x242628,.35,.2)
 addBox(root,0,.92,.69,.18,.12,.04,0xfff4bd,.2,.1)
 addWheel(root,wheels,0,-.56,.21,.10)
 addWheel(root,wheels,0,.58,.21,.10)
 return {root,wheels,kind:'scooter',minRoadW:3.2,halfLen:.95,halfWid:.45,maxSpeed:7.6}
}

function deliveryTempo(){
 const root=new T.Group(),wheels=[]
 addBox(root,0,.72,1.25,1.62,1.02,1.45,0xf2ede0,.48,.16)
 addBox(root,0,1.05,1.98,1.42,.48,.05,0x2a404a,.15,.3)
 addBox(root,0,.98,-.68,1.72,1.38,2.62,0x285670,.52,.18)
 addBox(root,0,.46,0,1.54,.24,3.8,0x212325,.7,.2)
 for(const s of [-1,1]){
 addBox(root,s*.56,.62,1.99,.24,.14,.04,0xfff2bd,.2,.1)
 addBox(root,s*.62,.58,-2.01,.24,.14,.04,0xb82e20,.3,.1)
 }
 for(const x of [-.78,.78])for(const z of [-1.18,1.25])addWheel(root,wheels,x,z,.32,.21)
 return {root,wheels,kind:'tempo',minRoadW:5.0,halfLen:2.25,halfWid:.98,maxSpeed:7.2}
}

function pickVehicleForContext(idx, zoneId){
 if(zoneId==='ernakulam_market'||zoneId==='mattancherry'){
 return [rickshaw,deliveryTempo,keralaScooter,rickshaw,keralaCar,ksrtcBus,keralaScooter][idx%7](idx)
 }
 if(zoneId==='fort_kochi'){
 return [keralaScooter,rickshaw,keralaCar,keralaScooter,rickshaw,ksrtcBus,keralaCar][idx%7](idx)
 }
 if(zoneId==='panampilly_nagar'){
 return [keralaCar,keralaScooter,keralaCar,rickshaw,ksrtcBus,keralaCar,keralaScooter][idx%7](idx)
 }
 return [rickshaw,keralaCar,keralaScooter,ksrtcBus,deliveryTempo,rickshaw][idx%6](idx)
}

function pickNpcForZone(pool, zoneId){
 if(!pool.length)return null
 const prefs=zoneId==='ernakulam_market'
 ?/vendor|shop|merchant|market|tea|fish|baker|auto|trader|worker/i
 :zoneId==='mattancherry'
 ?/merchant|spice|shop|vendor|artisan|tailor|tourist|heritage|elder/i
 :zoneId==='fort_kochi'
 ?/artist|student|tourist|teacher|fisherman|nurse|officer|cafe|guide/i
 :zoneId==='panampilly_nagar'
 ?/doctor|engineer|student|resident|teacher|lawyer|homemaker|office|jogger/i
 :/.*/
 const matched=pool.filter(c=>prefs.test([c.occupation,c.category,c.garment_type,c.name].join(' ')))
 const src=matched.length>=6?matched:pool
 return src[Math.floor(Math.random()*src.length)]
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

export function streetLife({scene,ground,player,objects,bx,bz,blocked,climate,k100Cache,cam,getZoneId=()=>null}){
 const cache=k100Cache||new Kerala100AssetCache(T,'./kerala_npc_library/',24)
 const actors=[],used=new Set(),walked=new Set(),usedIds=new Set()
 let timer=0,cycle=0,spawningPed=false,manifestPool=null,motorCount=0
 const frustum=new T.Frustum(),projScreen=new T.Matrix4(),sphere=new T.Sphere(new T.Vector3(),1.4)

 function paths(){
 const roads=new Set()
 for(let i=bx(player.x)-1;i<=bx(player.x)+1;i++)for(let j=bz(player.z)-1;j<=bz(player.z)+1;j++)
 for(const o of objects(i,j))if(o.type==='transportation'&&o.w>=2.8)roads.add(o)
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
 if(near<130)candidates.push({r,s,near})
 }
 return candidates.sort((a,b)=>a.near-b.near)
 }

 function attach(actor,roads){
 const pedIdx=actors.indexOf(actor)
 for(const {r,s} of roads){
 const o=r.road
 if(actor.motor&&(!o.drive||o.w<(actor.minRoadW||4)||r.length<(actor.halfLen>3?60:34)||used.has(o)))continue
 if(!actor.motor&&o.w<3)continue
 const sideSign=pedIdx%2===0?1:-1
 // Left-hand drive in India/Kerala (negative/positive offset depending on route tangent)
 const offset=actor.motor?(o.w<5?.72:o.w*.23):sideSign*(o.w/2+.68)
 const spread=actor.motor?(-32-((pedIdx*7)%24)):(6+((pedIdx*9)%36))*(pedIdx%4<2?1:-1)
 let t=max(2,min(r.length-5,s+spread))
 if(!actor.motor&&abs(t-s)<5.5)t=max(1,min(r.length-3,s+(spread>=0?9:-9)))
 const p=r.at(t,offset)
 if(hypot(p.x-player.x,p.z-player.z)<(actor.motor?14:5.5)||blocked(p.x,p.z,actor.motor?actor.halfWid:.22))continue
 if(!actor.motor&&actors.some(other=>other!==actor&&other.route&&!other.motor&&hypot(other.root.position.x-p.x,other.root.position.z-p.z)<2.2))continue
 actor.route=r;actor.t=t;actor.offset=offset;actor.speed=0;actor.wait=0;actor.terminal=false
 actor.root.visible=true;actor.root.position.set(p.x,ground(p.x,p.z)+.11,p.z)
 actor.root.rotation.y=Math.atan2(p.dx,p.dz)
 if(actor.ctrl)actor.ctrl.yaw=Math.atan2(p.dx,p.dz)
 if(actor.motor)used.add(o)
 return
 }
 }

 function retire(a){(a.motor?used:walked).delete(a.route.road);a.route=null;a.root.visible=false}

 function connect(a){
 const r=a.route,last=r.at(r.length,0)
 let candidate=null,score=-1
 const choices=new Set()
 for(let b=bx(last.x)-1;b<=bx(last.x)+1;b++)for(let c=bz(last.z)-1;c<=bz(last.z)+1;c++)
 for(const road of objects(b,c))if(road.drive&&road.w>=(a.minRoadW||4)&&!used.has(road))choices.add(road)
 for(const road of choices){
 for(const reverse of road.one?[false]:[false,true]){
 const pts=road.loops[0],p=reverse?pts.at(-1):pts[0]
 if(hypot(last.x-p.x,last.z-p.y)>1.6)continue
 const next=route(road,reverse)
 if(next.length<6)continue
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
 timer=actors.length<20?.32:1.1;cycle++
 const roads=paths()
 const zId=getZoneId()
 if(actors.length<20&&roads.length>0){
 const wantMotor=motorCount<6&&(actors.length%3===0)
 if(wantMotor){
 const a=pickVehicleForContext(motorCount++,zId)
 a.motor=true;scene.add(a.root);a.root.visible=false;actors.push(a)
 }else if(!spawningPed){
 spawningPed=true
 ;(manifestPool?Promise.resolve(manifestPool):cache.loadManifest().then(m=>manifestPool=m.characters.slice())).then(pool=>{
 const avail=pool.filter(c=>!usedIds.has(c.id))
 const pick=pickNpcForZone(avail.length?avail:pool,zId)
 if(!pick)return
 usedIds.add(pick.id)
 return cache.loadCharacter(pick).then(ch=>{
 ch.root.traverse(o=>{if(o.isMesh||o.isSkinnedMesh){o.castShadow=true;o.receiveShadow=true}})
 const a={root:ch.root,motor:false,meta:pick,ctrl:new Kerala100NPCController(T,ch,{getGroundY:(x,z)=>ground(x,z)+.08})}
 scene.add(a.root);a.root.visible=false;actors.push(a)
 })
 }).catch(e=>console.warn('Kerala100 pedestrian load failed:',e)).finally(()=>{spawningPed=false})
 }
 }
 for(const a of actors)if(!a.route)attach(a,roads)
 }
 if(cam){
 cam.updateMatrixWorld()
 projScreen.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse)
 frustum.setFromProjectionMatrix(projScreen)
 }
 for(const a of actors){
 if(!a.route)continue
 const r=a.route,p=a.root.position,dist=hypot(p.x-player.x,p.z-player.z)
 if(dist>180){retire(a);continue}
 if(!a.motor&&cam){
 sphere.center.set(p.x,p.y+.9,p.z)
 a.root.visible=dist<115&&frustum.intersectsSphere(sphere)
 if(!a.root.visible)continue
 if(dist>78)continue
 const cast=dist<30
 if(a._cast!==cast){a._cast=cast;a.root.traverse(o=>{if(o.isMesh||o.isSkinnedMesh)o.castShadow=cast})}
 }
 if(a.motor&&r.length-a.t<2.2&&!a.terminal){
 if(connect(a))continue
 a.terminal=true
 }
 const look=r.at(a.t+(a.motor?2.2:.62),a.offset)
 const theta=Math.atan2(look.x-p.x,look.z-p.z)
 if(!a.motor){
 const can=!(blocked(look.x,look.z,.24)||dist<1.3)
 if(!can||a.t>=r.length-.6){
 a.ctrl.update(dt,{})
 a.wait+=dt
 if(a.wait>1.4){a.route=route(r.road,!r.reverse);a.t=r.length-a.t;a.offset=-a.offset;a.wait=0}
 }else{
 a.ctrl.update(dt,{moveX:sin(theta),moveZ:cos(theta)})
 const pace=a.meta?.age_group==='senior'?1.15:a.meta?.age_group==='child'?1.65:1.42
 a.t+=dt*pace
 }
 continue
 }
 const brake=climate.wet*1.8+1.8
 let stop=r.length-a.t-a.halfLen-.4
 const dx=sin(theta),dz=cos(theta)
 for(const other of [player,...actors.filter(b=>b!==a&&b.route).map(b=>b.root.position)]){
 const u=other.x-p.x,v=other.z-p.z,L=u*dx+v*dz
 if(L>0&&abs(u*dz-v*dx)<a.halfWid+0.9)stop=min(stop,L-a.halfLen-2.0)
 }
 if(blocked(look.x,look.z,a.halfWid*.9))stop=0
 const roadMax=min(a.maxSpeed||8.5,r.road.w>=7?8.8:5.8)
 const speed=min(roadMax,Math.sqrt(max(0,stop)*10/brake))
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
 const wheelR=a.kind==='ksrtc_bus'?.46:a.kind==='car'?.30:a.kind==='tempo'?.32:.22
 for(const wheel of a.wheels)wheel.rotateY(travel/wheelR)
 }
 }

 function collides(x,z){
 return actors.some(a=>{
 if(!a.route)return false
 const p=a.root.position,u=x-p.x,v=z-p.z,t=a.root.rotation.y
 return a.motor
 ?abs(u*cos(t)-v*sin(t))<a.halfWid+.15&&abs(u*sin(t)+v*cos(t))<a.halfLen+.15
 :hypot(u,v)<.52
 })
 }

 function draw(ctx){
 for(const a of actors)if(a.route){
 const p=a.root.position
 ctx.fillStyle=a.motor?(a.kind==='ksrtc_bus'?'#e04038':a.kind==='auto'?'#ffb128':a.kind==='tempo'?'#4da8cf':'#e8e8e0'):'#eaf3e1'
 ctx.beginPath();ctx.arc(p.x,p.z,a.motor?(a.kind==='ksrtc_bus'?5.2:3.6):2.2,0,2*PI);ctx.fill()
 }
 }

 function stats(){
 const active=actors.filter(a=>a.route)
 const vehicles={}
 for(const a of active)if(a.motor)vehicles[a.kind]=(vehicles[a.kind]||0)+1
 return {total:active.length,vehicles,pedestrians:active.filter(a=>!a.motor).length}
 }

 return {update,collides,draw,stats}
}
