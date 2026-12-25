import * as T from '../vendor/three/three.module.min.js'
const {min,max,hypot,abs,cos,sin,PI,floor}=Math
export function architecturalMaterials(loader){
 const map=n=>{const t=loader.load('assets/textures/streets/'+n+'.jpg');t.anisotropy=4;return t}
 const arm=map('arm'),diff=map('Diffuse');diff.colorSpace=T.SRGBColorSpace
 const masonry=new T.MeshStandardMaterial({map:diff,normalMap:map('nor_gl'),roughnessMap:arm,metalnessMap:arm,metalness:1,aoMap:arm,side:T.DoubleSide,vertexColors:true})
 masonry.onBeforeCompile=s=>{
 s.vertexShader='attribute float slot; varying float atlasIndex; varying vec2 tileUV;\n'+s.vertexShader.replace('#include <uv_vertex>','#include <uv_vertex>\n atlasIndex=slot;tileUV=uv;')
 s.fragmentShader='varying float atlasIndex; varying vec2 tileUV;\n'+s.fragmentShader.replace('#include <map_fragment>',`
 float k=floor(atlasIndex+.5);
 vec2 tile=(vec2(mod(k,4.),1.-floor(k/4.))+.016+.968*fract(tileUV))/vec2(4.,2.);
 #define vMapUv tile
 #define vAoMapUv tile
 #define vNormalMapUv tile
 #define vMetalnessMapUv tile
 #define vRoughnessMapUv tile
 #include <map_fragment>`)
 }
 const metal=new T.MeshStandardMaterial({side:T.DoubleSide,vertexColors:true,metalness:.36,roughness:.47})
 const sheet=document.createElement('canvas');sheet.width=1024;sheet.height=1024
 const ctx=sheet.getContext('2d')
 const titles=['കട','ചായ','വ്യാപാരം','കട','ഭക്ഷണം','ചായയും പലഹാരവും','പഴം','കട']
 titles.forEach((title,i)=>{
 ctx.fillStyle=['#1b4038','#822d21','#204153','#603037','#a94524','#23524b','#493929','#274568'][i]
 ctx.fillRect(0,i*128,1024,128);ctx.textAlign='center';ctx.fillStyle='#ffefcf'
 ctx.font='bold 64px system-ui';ctx.fillText(title,512,i*128+84,900)
 ctx.strokeStyle='#d8b277';ctx.lineWidth=3;ctx.strokeRect(9,i*128+9,1006,110)
 })
 const print=new T.CanvasTexture(sheet);print.colorSpace=T.SRGBColorSpace;print.anisotropy=4
 const signs=new T.MeshStandardMaterial({map:print,side:T.DoubleSide,roughness:.63})
 return {masonry,metal,signs}
}
const paint=[0xe9dec5,0xd1ccbb,0xe6ddce,0xd9b78f,0xf2e6d5,0xcbd4cf,0xe1d8c0]
export function family(o,seed){
 const p=o.places?.[0],k=(p?.kind||o.kind||'').toLowerCase()
 if(/fuel|petrol/.test(k))return 'fuel'
 if(/bus_station|terminal/.test(k))return 'terminal'
 if(/religio|temple|church|mosque|worship|community/.test(k))return 'community'
 if(/warehouse|industrial|factory|shed/.test(k))return 'warehouse'
 if(/mall|department_store|supermarket/.test(k))return 'mall'
 if(/office|bank/.test(k))return 'office'
 const f={Education:'school',Food:'tea',Health:'clinic',Stay:'lodge',Services:'office',Shops:max(o.x1-o.x0,o.z1-o.z0)<8?'kiosk':'shop'}[p?.group]
 if(!p&&o.area==='industrial')return 'warehouse'
 if(!p&&(o.market||o.area==='retail'||o.area==='commercial')&&seed%5!==2)return o.h>11?'office':seed%4===1?'tea':'shop'
 return f|| (o.h>=9?'flats':seed%3===1?'modern':'traditional')
}
// A facade is a local metre-space coordinate frame. Positive depth points outdoors.
export function facade(A,B,b){
 const L=A.distanceTo(B),ux=(B.x-A.x)/L,uz=(B.y-A.y)/L
 const v=(x,y,z)=>[A.x+x*ux+uz*z,y,A.y+x*uz-ux*z]
 function face(m,a,c,d,e,color,w,h,slot=2){
 const batch=b[m];batch.quad(a,c,d,e,color)
 const uv=batch.uv
 uv.splice(uv.length-12,12,0,0,w,0,w,h,0,0,w,h,0,h)
 if(m==='masonry')(batch.slots??=[]).push(slot,slot,slot,slot,slot,slot)
 }
 function panel(m,l,r,y,t,z,color,slot=2){
 if(r-l<.001||t-y<.001)return
 const scale=m==='glass'?1:m==='masonry'?2.25:3
 face(m,v(l,y,z),v(r,y,z),v(r,t,z),v(l,t,z),color,m==='glass'?1:(r-l)/scale,m==='glass'?1:(t-y)/scale,slot)
 }
 function box(m,l,r,y,t,a,z,color,slot=2){
 if(r-l<.001||t-y<.001||z-a<.001)return
 panel(m,l,r,y,t,z,color,slot)
 const w=(r-l)/2,h=(t-y)/2,d=(z-a)/2
 for(const x of [l,r])face(m,v(x,y,a),v(x,y,z),v(x,t,z),v(x,t,a),color,d,h,slot)
 for(const Y of [y,t])face(m,v(l,Y,a),v(r,Y,a),v(r,Y,z),v(l,Y,z),color,w,d,slot)
 if(a!==0)panel(m,l,r,y,t,a,color,slot)
 }
 function pipe(x,z,y,t,r,col,n=8){
 const p=(j,Y)=>v(x+r*cos(j*2*PI/n),Y,z+r*sin(j*2*PI/n))
 for(let j=0;j<n;j++)b.metal.quad(p(j,y),p(j+1,y),p(j+1,t),p(j,t),col)
 }
 return {L,v,box,panel,face,pipe}
}
export function construct(o,b,context,detail){
 const {ground,geo,clear,prop}=context
 const cx=(o.x0+o.x1)/2,cz=(o.z0+o.z1)/2
 const [lat,lon]=geo(cx,cz),seed=abs(Math.imul(Math.round(lat*1e5),6971)^Math.round(lon*1e5))
 const kind=family(o,seed),trad=kind==='traditional'||kind==='community',shop=['tea','kiosk','mall','shop','fuel','terminal'].includes(kind)
 const school=kind==='school',industrial=kind==='warehouse',office=kind==='office'||kind==='clinic'
 const ring=o.loops[0],height=min(155,max(3.6,o.h))
 const floors=industrial?1:max(1,min(33,Math.round(height/3.6))),story=height/floors
 const base=ground(cx,cz)+.22,top=base+height
 const tint=school?0xf1dfba:kind==='clinic'?0xe0e8de:paint[seed%paint.length]
 const accent=({school:0x255063,clinic:0x297673,tea:0x82371f,terminal:0x415342,fuel:0xb23824,office:0x334d54,lodge:0x734539,community:0x763c25})[kind]||[0x614435,0x35484a,0x893f29,0x584938][seed%4]
 const loops=o.loops.map(q=>q.slice()),faces=T.ShapeUtils.triangulateShape(loops[0],loops.slice(1)),pts=loops.flat()
 const convex=ring.every((p,i)=>{const q=ring[(i+1)%(ring.length-1)],r=ring[(i+2)%(ring.length-1)];return (q.x-p.x)*(r.y-q.y)>=(q.y-p.y)*(r.x-q.x)-.001})
 const tile=(trad||industrial)&&convex&&ring.length<=9&&loops.length===1
 let main=o.front?.i||o.streetFace||1
 if(!o.front&&!o.streetFace)for(let i=2;i<ring.length;i++)if(ring[i-1].distanceTo(ring[i])>ring[main-1].distanceTo(ring[main]))main=i
 const center=ring.slice(1).reduce((a,p)=>a.add(p),new T.Vector2()).multiplyScalar(1/(ring.length-1))
 const ridge=[center.x,top+min(3.4,min(o.x1-o.x0,o.z1-o.z0)*.31),center.y]
 const axis=ring[main].clone().sub(ring[main-1])
 const length=axis.length();axis.normalize()
 const axisDist=p=>(p.x-center.x)*axis.x+(p.y-center.y)*axis.y
 const hip=tile&&ring.length===5&&abs(ring[0].distanceTo(ring[1])-ring[2].distanceTo(ring[3]))<.35
 const half=hip?max(0,(length-ring[(main+1)%4].distanceTo(ring[main]))*.5):0
 const peak=p=>[center.x+Math.sign(axisDist(p))*half*axis.x,ridge[1],center.y+Math.sign(axisDist(p))*half*axis.y]
 for(const f of faces)b.walls.tri(...f.map(i=>[pts[i].x,top,pts[i].y]),0xb6af9b)
 for(const loop of o.loops)for(let i=1;i<loop.length;i++){
 const a=loop[i-1],c=loop[i]
 if(a.distanceTo(c)<.02)continue
 const {L,v,box,face,panel,pipe}=facade(a,c,b)
 const front=loop===ring&&main===i
 const low=min(ground(a.x,a.y),ground(c.x,c.y),base)-.6
 const depth=trad?.23:.155
 const grade=(x,z)=>{const [X,,Z]=v(x,0,z);return ground(X,Z)}
 const free=(r,margin=.18)=>{
 for(let j=0,n=Math.ceil(L/1.6);j<=n;j++){
 const [X,,Z]=v(.15+(L-.3)*j/n,0,r)
 if(!clear(X,Z,margin,o))return false
 }
 return true
 }
 if(tile){
 const e=p=>[p.x+(p.x-center.x)*.046,top+.03,p.y+(p.y-center.y)*.046]
 const p=peak(a),q=peak(c),color=industrial?0x9f9b8b:0xe0b899
 b.roof.tri(e(a),e(c),q,color,2.55)
 if(half&&(p[0]!==q[0]||p[2]!==q[2]))b.roof.tri(e(a),q,p,color,2.55)
 const lower=p=>{const q=e(p);q[1]-=.123;return q}
 b.wood.quad(e(a),e(c),lower(c),lower(a),0xc08c62,2,true)
 if(detail){
 const P=e(a),A=[P[0]-.065*axis.y,P[1]+.025,P[2]+.065*axis.x]
 const R=[p[0]-.065*axis.y,p[1]+.025,p[2]+.065*axis.x]
 b.trim.quad(P,A,R,p,0x8d4831)
 }
 }
 if(!detail){
 panel('walls',0,L,low,top+(tile?0:.64),0,tint)
 if(L>2.2){
 const n=min(12,max(1,floor(L/3.4)))
 for(let j=0;j<min(floors,14);j++)for(let k=0;k<n;k++){
 const y=base+j*story
 panel('glass',(k+.22)*L/n,(k+.78)*L/n,y+.84,y+2.22,.032,0x283634)
 }
 }
 continue
 }
 const ledge=front&&L>3&&free(1.28,.25)&&free(.57,.32)?1.26:free(.58,.22)?.56:.13
 const veranda=ledge>1&&front&&(trad||school||kind==='lodge')
 const side=trad?0x573626:0x4b5050
 const frame=trad?'wood':'metal'
 const plinth=trad?1:seed%2?3:2
 box('masonry',0,L,low,base,-.015,.046,trad?0xb36c52:0x928b7e,plinth)
 if(!tile){
 box('walls',0,L,top,top+.64,-.15,0,tint)
 
 box('masonry',0,L,top+.64,top+.72,-.19,.045,0xd4c6af)
 }else box('wood',0,L,top-.16,top,-.02,min(.21,ledge),0x966747)
 if(L<1.95){panel('walls',0,L,base,top,0,tint);continue}
 if(front&&shop&&ledge>.34){
 const m=Math.ceil(L/1.35)
 for(let k=0;k<m;k++){
 const a=k*L/m,c=(k+1)*L/m
 const pt=(x,z)=>v(x,grade(x,z)+.058,z)
 face('masonry',pt(a,.048),pt(c,.048),pt(c,ledge),pt(a,ledge),0xd7c7a5,(c-a)/1.7,ledge/1.7,5)
 }
 }
 const ext=industrial?5.6:office?2.5:school?3.28:2.9+(seed%7)*.19
 const n=min(20,max(1,floor(L/ext)))
 const step=L/n
 const masonry=industrial||trad&&seed%5===1
 const wall=(l,r,y,t)=>panel(masonry?'masonry':'walls',l,r,y,t,0,masonry?0xda9b78:tint,industrial?2:0)
 for(let j=0;j<floors;j++){
 const y=base+j*story,upper=y+story
 const balcony=j>0&&ledge>1&&(veranda||kind==='flats'||kind==='modern'||kind==='lodge')
 const canopy=front&&(shop||office||school||kind==='modern')&&j===0
 const h=min(story-.24,2.35)
 const doorIndex=floor(n/2)
 for(let k=0;k<n;k++){
 const shopfront=front&&!j&&(shop||industrial),door=front&&k===doorIndex&&(!j||balcony)
 const wide=shopfront||office
 const center=(k+.5)*step
 const half=min(step*.5-.245,wide?step*.434:door?.62:trad?.74:1.04)
 const l=center-half,r=center+half,bot=y+(door||shopfront?0:office?.48:.84),end=y+h
 // Fill only the four solid wall portions surrounding the through-opening.
 wall(k*step,l,y,upper);wall(r,(k+1)*step,y,upper)
 wall(l,r,y,bot);wall(l,r,end,upper)
 const reveal=trad?0xb7a58a:0xa49d90
 for(const x of [l,r])face('walls',v(x,bot,0),v(x,bot,-depth),v(x,end,-depth),v(x,end,0),reveal,depth/3,(end-bot)/3)
 for(const Y of [bot,end])face('walls',v(l,Y,0),v(r,Y,0),v(r,Y,-depth),v(l,Y,-depth),reveal,half*.65,depth/3)
 const w=.065
 for(const u of [l,r-w])box(frame,u,u+w,bot,end,-depth,-depth+.08,side)
 for(const Y of [bot,end-w])box(frame,l+w,r-w,Y,Y+w,-depth,-depth+.08,side)
 const faceZ=.023-depth
 if(shopfront&&(industrial||(seed+k)%4===0)){
 panel('masonry',l+w,r-w,bot+w,end-w,faceZ,0xb1c0bc,4)
 for(let q=bot+.18;q<end-.09;q+=.162)panel('metal',l+w,r-w,q,q+.016,faceZ+.013,0x504f48)
 }else if(door&&!wide){
 panel('wood',l+w,r-w,bot+w,end-w,faceZ,0xe3c8a4)
 for(const t of [.1,.54])for(const Y of [.16,1.04]){
 const x=l+2*half*t
 box('wood',x,x+half*.72,y+Y,y+Y+(Y<1?.73:1.12),faceZ,faceZ+.024,0xb18b66)
 }
 box('metal',r-.162,r-.124,y+.87,y+1.18,faceZ,faceZ+.083,0xe1b975)
 }else{
 panel('glass',l+w,r-w,bot+w,end-w,faceZ,0x35525a)
 box(frame,center-.027,center+.027,bot+w,end-w,faceZ,faceZ+.071,side)
 box(frame,l+w,r-w,end-.455,end-.414,faceZ+.071,faceZ+.104,side)
 if(school||trad)for(let x=l+.19;x<r-.1;x+=.17)panel('metal',x,x+.016,bot+w,end-w,faceZ+.11,0x3c3935)
 if(shopfront){
 box('metal',l+w,r-w,y+.18,y+.29,faceZ,faceZ+.06,accent)
 box('metal',center+.075,center+.112,y+.76,y+1.32,faceZ,faceZ+.103,0xddd2b4)
 }
 }
 if(bot>y)box('masonry',l-.065,r+.065,bot-.081,bot,0,.128,0xcebeaa,3)
 if(trad&&front&&!door&&ledge>.15&&step-(r-l)>.76){
 for(const edge of [l-.31,r+.03]){
 box('wood',edge,edge+.28,bot,end,0,.057,0x926039)
 for(let t=bot+.12;t<end-.04;t+=.104)panel('wood',edge+.04,edge+.24,t,t+.053,.061,0x543622)
 }
 }
 if(!canopy&&!veranda&&ledge>.15){
 const projection=min(ledge,.48)
 box('masonry',l-.125,r+.125,end+.073,end+.154,0,projection,0xd6cebb)
 box('metal',l-.125,r+.125,end+.054,end+.154,projection,projection+.021,accent)
 }
 if(!j&&door&&bot<end){
 const foot=grade(center,.72),rise=base-foot,levels=min(6,max(1,Math.ceil(rise/.164)))
 const run=min(ledge+.08,.32*levels)
 for(let s=0;s<levels;s++){
 const back=s*run/levels,z=(s+1)*run/levels,Y=base-s*rise/levels
 box('masonry',l-.14,r+.14,min(grade(l,z),grade(r,z),Y)-.13,Y,back,z,0xc5b7a0,3)
 }
 }
 }
 if(balcony){
 const m=.16,r=ledge
 box('masonry',m,L-m,y-.18,y,0,r,0xe7dac1,5)
 for(let k=0,N=Math.ceil((L-2*m)/.24);k<=N;k++){
 const x=m+(L-2*m)*k/N
 panel('metal',x-.017,x+.017,y,y+.98,r-.05,0x332f2b)
 }
 for(const t of [.31,.97])box('metal',m,L-m,y+t,y+t+.047,r-.086,r,accent)
 for(const x of [m,L-m])box('metal',x-.023,x+.023,y+.97,y+1.017,0,r-.086,accent)
 }
 if(canopy||veranda&&j===floors-1){
 const Y=canopy?y+2.49:upper-.31
 box('masonry',.015,L-.015,Y-.117,Y,0,ledge,0xe2d6c3)
 box('metal',.015,L-.015,Y-.142,Y,ledge,ledge+.043,accent)
 }
 if(front&&shop&&!j&&ledge>.34){
 const z=ledge+.043
 for(let k=0,N=Math.ceil(L/.43);k<N;k++){
 const x=.04+(L-.08)*k/N,X=.04+(L-.08)*(k+1)/N
 const col=seed%3===1?0x355651:seed%3===2?0x803936:k%2?accent:0xdbb980
 b.trim.quad(v(x,y+2.356,z),v(X,y+2.356,z),v(X,y+2.14,z),v(x,y+2.14,z),col)
 }
 }
 if(!j&&story>4.05&&front&&shop){
 for(let ix=0;ix<n;ix++){
 const l=step*(ix+.13),r=step*(ix+.87)
 box('metal',l,r,y+3.63,y+3.97,0,.093,accent)
 for(let k=0;k<4;k++)panel('metal',l+.07,r-.07,y+3.66+.08*k,y+3.692+.08*k,.095,0x171d20)
 }
 }
 if(j&&L>2)box('walls',0,L,y-.17,y-.063,0,.061,0xd9d0bb)
 }
 if(front&&ledge>1&&floors>=2&&L>9&&kind==='flats'&&free(2.54,.36)&&free(1.92,.28)){
 const end=(floor(n/2)+.5)*step
 const N=Math.ceil(story/.18),run=min(.272,(end-.44)/N),start=end-N*run
 const bottom=grade(start,1.93),rise=(base+story-bottom)/N
 for(let j=0;j<N;j++){
 const x=start+j*run,Y=bottom+rise*(j+1)
 box('masonry',x,x+run,Y-rise-.116,Y,1.28,2.4,0xcabfb2,2)
 if(j%2===0)pipe(x+.034,2.34,Y,Y+.93,.022,0x45413c)
 }
 const p=(x,Y)=>v(x,Y,2.34)
 b.metal.quad(p(start,bottom+1),p(end,base+story+1),p(end,base+story+1.05),p(start,bottom+1.05),0x544c42)
 box('masonry',end,end+1.06,base+story-.18,base+story,1.26,2.4,0xd3c5b2)
 }
 if(veranda||front&&ledge>1&&(kind==='terminal'||kind==='fuel')){
 const r=ledge-.21
 for(let k=0,N=max(1,Math.round(L/step));k<=N;k++){
 const x=.19+(L-.38)*k/N,Y=grade(x,r),t=veranda&&!school?top-.42:base+2.37
 box(trad?'wood':'walls',x-.095,x+.095,Y-.15,t,r-.095,r+.095,trad?0xad7149:tint)
 box('masonry',x-.146,x+.146,Y-.15,Y+.38,r-.14,r+.14,0x827265,3)
 box('trim',x-.14,x+.14,t-.19,t,r-.14,r+.14,accent)
 }
 }
 if(front&&trad&&ledge>.14){
 const aw=min(ledge,1.06),Y=base+story-.16
 face('roof',v(.06,Y,0),v(L-.06,Y,0),v(L-.06,Y-aw*.43,aw),v(.06,Y-aw*.43,aw),0xffceb4,L/2,.6)
 box('wood',.06,L-.06,Y-aw*.43-.125,Y-aw*.43,aw-.097,aw,0x845239)
 }
 if(i%2===1&&L>3){
 const r=min(.116,ledge-.025)
 pipe(.147,r,grade(.147,r)-.1,top,.048,0x807b6d)
 for(let Y=base+.58;Y<top-.14;Y+=2.6)pipe(.147,r,Y,Y+.038,.061,0x413c35,6)
 box('metal',0,L,top-.095,top,0,r+.054,0x726a5f)
 }
 if(front&&L>3.7)furnish({L,v,box,panel,pipe,base,top,story,kind,trad,shop,grade,free,accent,seed,ledge,prop,clear,o,tile,b})
 }
}
function furnish({L,v,box,panel,pipe,base:y,top,story,kind,trad,shop,grade,free,accent,seed,ledge,prop,clear,o,tile,b}){
 const iron=0x414341
 // Meter, weather hood and supply conduit.
 box('metal',.294,.56,y+1.22,y+1.62,0,.124,0xaba496)
 panel('glass',.332,.52,y+1.39,y+1.55,.125,0x1f3235)
 pipe(.413,.052,y+1.62,y+2.23,.019,iron,5)
 if(shop&&!o.places&&story>3.05){
 const w=min(L-.41,5.5),t=y+2.56,d=.18
 box('metal',L*.5-w*.5,L*.5+w*.5,t,t+.47,0,d,accent)
 const k=kind==='tea'?(seed%2?5:1):[0,2,3,7][seed%4]
 panel('signs',L*.5-w*.5+.025,L*.5+w*.5-.025,t+.013,t+.455,d+.002,0xffffff)
 const a=1-(k+1)/8+.002,c=1-k/8-.002
 b.signs.uv.splice(-12,12,0,a,1,a,1,c,0,a,1,c,0,c)
 }
 if(!tile&&L>5&&story>3.18){
 const t=y+story-.73
 if(!o.places&&!shop){box('metal',.29,1.17,t,t+.51,0,.32,0xc9c3b4)
 for(let j=0;j<7;j++)panel('metal',.35,1,t+.047+j*.06,t+.074+j*.06,.323,iron)}
 if(!o.places&&L>6&&o.loops.length===1){
 if(seed%3===1){
 pipe(1.25,-.075,top+.65,top+1.31,.026,iron)
 const rim=i=>v(1.25+.36*cos(i*PI/9),top+1.41+.29*sin(i*PI/9),.07-.19*sin(i*PI/9))
 for(let i=0;i<18;i++)b.metal.tri(v(1.25,top+1.32,-.075),rim(i),rim(i+1),0xbfc3bd)
 }
 if(seed%4===2&&L>8){
 for(const x of [L-3.4,L-.42])pipe(x,-.07,top+.64,top+1.84,.024,iron)
 panel('metal',L-3.4,L-.42,top+1.79,top+1.802,-.07,iron)
 for(let i=0;i<4;i++){
 const x=L-3.27+i*.71
 b.trim.quad(v(x,top+1.8,-.07),v(x+.55,top+1.8,-.07),v(x+.59,top+1.04,.036),v(x+.05,top+1.1,.03),[0xd8cfb0,0x914d35,0x6f8e91,0xe8dec3][i])
 }
 }
 const X=L*.5
 // Support and ribbed polyethylene water tank.
 if([-.86,.86].every(dx=>[-.77,-2.31].every(z=>{const [x,,a]=v(X+dx,0,z);return x>o.x0&&x<o.x1&&a>o.z0&&a<o.z1}))){
 box('masonry',X-.78,X+.78,top,top+.16,-2.28,-.72,0xafa99e)
 pipe(X,-1.5,top+.16,top+1.43,.63,0x272c2e,16)
 for(const h of [.25,.61,1.01,1.32])pipe(X,-1.5,top+h,top+h+.043,.65,0x292e32,16)
 const lid=j=>v(X+.63*cos(j*PI/8),top+1.43,-1.5+.63*sin(j*PI/8))
 for(let i=0;i<16;i++)b.metal.tri(lid(i),lid(i+1),v(X,top+1.51,-1.5),0x222629)
 }
 }
 }
 if(o.places)box('metal',L*.035,L*.965,y+2.52,y+min(3.42,story-.03),0,.234,accent)
 if(ledge<1)return
 const angle=Math.atan2(v(0,0,1)[0]-v(0,0,0)[0],v(0,0,1)[2]-v(0,0,0)[2])
 const set=(type,x,r)=>{const p=v(x,grade(x,r)+(shop?.058:0),r);prop(type,p,angle)}
 if(kind==='school'||kind==='clinic'||kind==='terminal'||kind==='lodge'){
 if(L>6)set('bench',L*.22,.56)
 }else if(shop){
 if(kind==='tea')set('chair',L-.82,.67)
 if(L>5){
 const h=grade(.86,.59)+.058
 box('wood',.31,1.44,h-.09,h+.82,.23,.88,0xc49c63)
 box('masonry',.27,1.48,h+.82,h+.89,.2,.9,0xf2e1cb,5)
 if(kind==='tea'||kind==='shop')prop('fruit',v(.72,h+.89,.54),angle)
 for(let j=0;j<3;j++)pipe(1+j*.16,.45,h+.89,h+1.21,.067,0xccaa65,8)
 }
 }else if(trad&&L>7&&free(2.35,.61)&&free(1.8,.43)){
 const r=2.35,mid=L*.5
 for(const [a,c] of [[.2,mid-1.52],[mid+1.52,L-.2]]){
 const h=grade((a+c)/2,r)
 if(abs(grade(a,r)-grade(c,r))>.52)continue
 box('masonry',a,c,min(grade(a,r),grade(c,r))-.17,h+.81,r-.15,r,0xa75b40,1)
 box('walls',a,c,h+.81,h+.88,r-.2,r+.04,0xd5c9af)
 for(const x of [a,c])box('walls',x-.13,x+.13,grade(x,r)-.12,h+1.29,r-.21,r+.046,0xcabc9e)
 // Open leaves folded back on the inside of the gateposts.
 const x=a===.2?c:a
 for(const t of [.19,.92])box('metal',x-.025,x+.025,h+t,h+t+.053,r-1.02,r-.2,iron)
 for(let j=0;j<7;j++)box('metal',x-.017,x+.017,h+.24,h+.92,r-.29-j*.112,r-.26-j*.112,iron)
 const A=v(a,0,r),B=v(c,0,r)
 ;(o.fences??=[]).push([{x:A[0],y:A[2]},{x:B[0],y:B[2]}])
 }
 }
}
