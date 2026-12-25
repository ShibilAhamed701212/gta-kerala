import {survey,current,sites} from './survey.js'
import {streetNodes,orient,fittings} from './streetscape.js?v=4'
import {construct,architecturalMaterials} from './architecture.js?v=4'
import {decorate} from './furniture.js'
import {cameraPass,finishes,travelPack} from './cinema.js?v=4'
import {climate} from './climate.js?v=5'
import {streetLife} from './street-life.js?v=5'
import {localRoads,bounds,corridor} from './roads.js'
import {populate,directory} from './places.js?v=arch'
import * as T from '../vendor/three/three.module.min.js'
import {createKeralaCharacter} from '../kerala-characters/rig-builder.js'
import {SanAndreasCharacterController} from '../kerala-characters/physics-locomotion.js'
import {VectorTile,classifyRings} from '../vendor/tiles/vector-tile.mjs'
import Pbf from '../vendor/tiles/pbf.mjs'
const $=id=>document.getElementById(id),args=new URLSearchParams(location.search)
const lat=+(args.get('lat')||10.088),lon=+(args.get('lon')||77.062)
const {sin,cos,PI,floor,hypot,min,max,abs}=Math,rad=PI/180,N=16384
const X=(lon+180)*N/360,Z=(1-Math.asinh(Math.tan(lat*rad))/PI)*N/2
const unit=40075016.686*cos(lat*rad)/N,cell=unit/16
const geo=(x,z)=>[Math.atan(Math.sinh(PI*(1-2*(Z+z/unit)/N)))/rad,(X+x/unit)*360/N-180]
let yaw=Number(args.get('bearing')||0)*rad,pitch=.129,distance=3.85
$('place').textContent=args.get('name')||'Munnar'
const scene=new T.Scene(),cam=new T.PerspectiveCamera(61,1,.055,5500)
const renderer=new T.WebGLRenderer({canvas:$('view'),antialias:true,powerPreference:'high-performance'})
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap
renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.12
function resize(){cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();renderer.setPixelRatio(min(devicePixelRatio,args.has('lite')?.86:1.35,Math.sqrt(2300000/(innerWidth*innerHeight))));renderer.setSize(innerWidth,innerHeight,false)}
onresize=resize;resize()
scene.background=new T.Color(0xf4dbaf);scene.fog=new T.FogExp2(0xc5d1cc,.00295)
const sun=new T.DirectionalLight(0xffd59d,3.35)
sun.castShadow=true;sun.shadow.mapSize.setScalar(args.has('lite')?1024:2048)
Object.assign(sun.shadow.camera,{near:1,far:155,left:-33,right:33,top:33,bottom:-33})
sun.shadow.normalBias=.022;sun.shadow.bias=-.00038
scene.add(sun,sun.target,new T.HemisphereLight(0xd3e8ff,0xc69e75,2.05))
const sky=new T.Mesh(new T.SphereGeometry(4600,44,32),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,
 vertexShader:'varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:`varying vec3 p;
 float hash(vec2 v){return fract(sin(dot(v,vec2(127.1,311.7)))*43758.54);}
 float noise(vec2 v){vec2 a=floor(v),b=fract(v);b=b*b*(3.-2.*b);return mix(mix(hash(a),hash(a+vec2(1,0)),b.x),mix(hash(a+vec2(0,1)),hash(a+1.),b.x),b.y);}
 void main(){vec3 d=normalize(p);float h=max(d.y,0.);vec2 q=d.xz/(h+.07)*1.9;
 float n=0.;float w=.56;for(int i=0;i<5;i++){n+=noise(q)*w;q=q*2.15+5.3;w*=.48;}
 float l=max(0.,dot(d,normalize(vec3(-48.,43.,-33.))));
 vec3 c=mix(vec3(1.38,1.08,.81),vec3(.048,.22,.47),pow(h,.27));
 c=mix(c,vec3(1.22,1.13,1.01),smoothstep(.48,.73,n)*smoothstep(.015,.17,h)*.8);
 c+=vec3(1.,.65,.28)*(.65*pow(l,12.)+2.*pow(l,320.)+10.*pow(l,4400.));gl_FragColor=vec4(c,1.);}`}))
scene.add(sky)
const hero=createKeralaCharacter(T,'arjun_kochi'),player=hero.root.position
const crown=new T.Mesh(new T.SphereGeometry(.105,20,14),new T.MeshStandardMaterial({color:0x19130f,roughness:.87}))
crown.position.set(0,.072,-.017);crown.scale.set(.94,.81,1.04);hero.root.getObjectByName('head').add(crown)
travelPack(hero);scene.add(hero.root);hero.root.traverse(o=>{if(o.isMesh)o.castShadow=true})
const elevation=new Map(),maps=new Map(),chunks=new Map(),pending=new Map()
async function fetchData(url){
 const r=await fetch(url,{signal:AbortSignal.timeout(18000)})
 if(!r.ok)throw Error('Map service '+r.status)
 return r
}
async function dem(i,j){
 const name=i+','+j
 if(elevation.has(name))return
 const r=await fetchData('https://s3.amazonaws.com/elevation-tiles-prod/terrarium/11/'+i+'/'+j+'.png')
 const img=await createImageBitmap(await r.blob()),c=document.createElement('canvas')
 c.width=c.height=256;const ctx=c.getContext('2d',{willReadFrequently:true})
 ctx.drawImage(img,0,0);img.close()
 const rgba=ctx.getImageData(0,0,256,256).data,h=new Float32Array(65536)
 for(let k=0;k<h.length;k++)h[k]=max(0,rgba[4*k]*256+rgba[4*k+1]+rgba[4*k+2]/256-32768)
 elevation.set(name,h)
}
function sample(i,j){return elevation.get((i>>8)+','+(j>>8))?.[(j&255)*256+(i&255)]??0}
function ground(x,z){
 const u=(X+x/unit)*32-.5,v=(Z+z/unit)*32-.5,i=floor(u),j=floor(v),s=u-i,t=v-j
 return (sample(i,j)*(1-s)+sample(i+1,j)*s)*(1-t)+(sample(i,j+1)*(1-s)+sample(i+1,j+1)*s)*t
}
function footing(x,z){
 const road=objects(bx(x),bz(z)).find(o=>o.w&&touches(o,x,z,o.w/2+.12))
 const sidewalk=!road&&objects(bx(x),bz(z)).some(o=>o.w>=5&&touches(o,x,z,o.w/2+1.39))
 return ground(x,z)+(road?.w ? .09+min(road.w/2,10)*.004:sidewalk?.157:0)
}
const ctrl=new SanAndreasCharacterController(T,hero,{getGroundY:footing})
function around(x,z,d,fn){
 const jobs=[]
 for(let i=floor((X+(x-4800)/unit)/8);i<=floor((X+(x+4800)/unit)/8);i++)
 for(let j=floor((Z+(z-4800)/unit)/8);j<=floor((Z+(z+4800)/unit)/8);j++)jobs.push(dem(i,j))
 for(let i=floor(X+(x-d)/unit);i<=floor(X+(x+d)/unit);i++)
 for(let j=floor(Z+(z-d)/unit);j<=floor(Z+(z+d)/unit);j++)jobs.push(fn(i,j))
 return Promise.all(jobs)
}
const widths={motorway:12,trunk:10,primary:9,secondary:8,tertiary:7.4,minor:5.8,service:4.4,track:3.4,path:1.9}
let template
function loadTile(i,j){
 const key=i+','+j
 if(maps.has(key))return
 if(pending.has(key))return pending.get(key)
 const promise=(async()=>{
 const localData=localRoads(i,j,(i-X)*unit,(j-Z)*unit,unit)
 const res=await fetchData(template.replace('{z}',14).replace('{x}',i).replace('{y}',j))
 const layers=new VectorTile(new Pbf(new Uint8Array(await res.arrayBuffer()))).layers
 const bins=new Map(),roads=await localData,roadList=roads||[],buildings=[]
 function insert(obj){
 const {x0,x1,z0,z1}=obj,pad=obj.w?obj.w/2+4:1
 for(let b=max(0,floor((x0-pad)/cell+16*(X-i)));b<=min(15,floor((x1+pad)/cell+16*(X-i)));b++)
 for(let c=max(0,floor((z0-pad)/cell+16*(Z-j)));c<=min(15,floor((z1+pad)/cell+16*(Z-j)));c++){
 const id=b*16+c;if(!bins.has(id))bins.set(id,[]);bins.get(id).push(obj)
 }
 }
 for(const type of ['building','water','transportation']){
 if(type==='transportation'&&roads)continue
 const layer=layers[type]
 for(let k=0;k<(layer?.length||0);k++){
 const f=layer.feature(k),a=f.properties,w=widths[a.class]
 if(type==='transportation'&&(!w||f.type!==2||a.brunnel==='tunnel')||type==='building'&&a.hide_3d)continue
 const rings=f.loadGeometry()
 for(const group of type==='transportation'?rings.map(r=>[r]):classifyRings(rings)){
 let x0=Infinity,z0=Infinity,x1=-Infinity,z1=-Infinity
 const loops=group.map(r=>r.map(pt=>{
 const x=(i-X+pt.x/f.extent)*unit,z=(j-Z+pt.y/f.extent)*unit
 x0=min(x,x0);x1=max(x,x1);z0=min(z,z0);z1=max(z,z1);return new T.Vector2(x,z)
 }))
 const obj={type,loops,x0,z0,x1,z1,w:type==='transportation'?w:0,kind:a.class||a.type,h:a.render_height||5,bridge:a.brunnel==='bridge'}
 if(type==='building'&&(x1-x0<1||z1-z0<1))continue
 if(type==='building'){if(T.ShapeUtils.area(loops[0])<0)loops.forEach(q=>q.reverse());buildings.push(obj)}
 else if(type==='transportation')roadList.push({...obj,kind:a.class,source:'Class estimate',one:!!a.oneway,lanes:w>=7?2:1,drive:w>=4})
 else insert(obj)
 }
 }
 }
 const clip=corridor(roadList)
 for(const obj of buildings)for(const part of clip(obj))insert(part)
 for(const o of roadList)insert(bounds(o))
 populate(layers,bins,(i-X)*unit,(j-Z)*unit,unit,touches,segment)
 await streetNodes(bins,key,(i-X)*unit,(j-Z)*unit,unit)
 maps.set(key,bins)
 })().finally(()=>pending.delete(key))
 pending.set(key,promise);return promise
}
function objects(b,c){return maps.get((b>>4)+','+(c>>4))?.get((b&15)*16+(c&15))||[]}
const bx=x=>floor(X*16+x/cell),bz=z=>floor(Z*16+z/cell)
function segment(x,z,a,b){
 const dx=b.x-a.x,dz=b.y-a.y,t=max(0,min(1,((x-a.x)*dx+(z-a.y)*dz)/(dx*dx+dz*dz||1)))
 return [a.x+dx*t,b.y-dz*(1-t)]
}
function touches(o,x,z,r){
 if(x<o.x0-r||x>o.x1+r||z<o.z0-r||z>o.z1+r)return false
 let inside=false
 for(const ring of o.loops)for(let i=1;i<ring.length;i++){
 const a=ring[i-1],b=ring[i]
 if(o.type!=='transportation'&&(a.y>z)!==(b.y>z)&&x<(b.x-a.x)*(z-a.y)/(b.y-a.y)+a.x)inside=!inside
 if(r>0){const [u,v]=segment(x,z,a,b);if((x-u)**2+(z-v)**2<r*r)return true}
 }
 return inside
}
function blocked(x,z,r=.48){
 const b=bx(x),c=bz(z),obs=objects(b,c)
 if(!maps.has((b>>4)+','+(c>>4)))return true
 if(obs.some(o=>o.type==='building'&&touches(o,x,z,r)))return true
 if(obs.some(o=>o.fences?.some(([a,b])=>{const [u,v]=segment(x,z,a,b);return hypot(u-x,v-z)<r+.16})))return true
 if(obs.some(o=>o.poles?.some(p=>hypot(p.x-x,p.z-z)<r+.105)))return true
 if(obs.some(o=>o.type==='water'&&touches(o,x,z,r))&&!obs.some(o=>o.bridge&&touches(o,x,z,o.w/2)))return true
 return chunks.get(b+','+c)?.trees.some(t=>hypot(t.x-x,t.z-z)<r+.19)
}
let spawn
function findSpawn(){
 let best=185
 for(let b=bx(0)-2;b<=bx(0)+2;b++)for(let c=bz(0)-2;c<=bz(0)+2;c++)
 for(const o of objects(b,c)){
 if(o.type!=='transportation')continue
 const ring=o.loops[0]
 for(let i=1;i<ring.length;i++){
 const a=ring[i-1],d=ring[i],[x,z]=segment(0,0,a,d),score=hypot(x,z)+max(0,6-o.w)*6
 if(score<best&&!blocked(x,z,1)){
 let angle=Math.atan2(d.x-a.x,a.y-d.y)
 if(cos(angle-yaw)<0)angle+=PI
 spawn={x,z,angle};best=score
 }
 }
 }
 if(args.has('poi')){
 const poi=[...maps.values()].flatMap(m=>m.places).find(p=>p.name===args.get('name')&&hypot(p.x,p.z)<3)
 if(poi){
 const f=poi.house?.front
 if(f){
 for(const dist of [9,7,5,4,12,3])for(const s of [0,-2,2,-4,4]){
 const x=f.x+dist*f.nx+s*f.nz,z=f.z+dist*f.nz-s*f.nx
 if(blocked(x,z,.85)||blocked(x+4*f.nx,z+4*f.nz,.5))continue
 if([.2,.4,.6,.8].some(t=>blocked(f.x+(x-f.x)*t,f.z+(z-f.z)*t,.25)))continue
 spawn={x,z,angle:Math.atan2(f.x-x,z-f.z)}
 return
 }
 }
 if(spawn)spawn.angle=Math.atan2(poi.x-spawn.x,spawn.z-poi.z)
 }
 }
 if(!spawn)for(let r=0;r<680&&!spawn;r+=6)for(let a=0;a<6.28;a+=.12){
 const x=r*cos(a),z=r*sin(a);if(!blocked(x,z,1)){spawn={x,z,angle:yaw};break}
 }
 if(!spawn)throw Error('No dry landing nearby. Select land on the map.')
}
const tex=new T.TextureLoader()
function surface(path,color=0xffffff){
 const map=tex.load('assets/textures/'+path+'_Color.jpg')
 map.wrapS=map.wrapT=T.RepeatWrapping;map.colorSpace=T.SRGBColorSpace;map.anisotropy=4
 const normalMap=tex.load('assets/textures/'+path+'_NormalGL.jpg')
 normalMap.wrapS=normalMap.wrapT=T.RepeatWrapping
 const roughnessMap=tex.load('assets/textures/'+path+'_Roughness.jpg')
 roughnessMap.wrapS=roughnessMap.wrapT=T.RepeatWrapping
 return new T.MeshStandardMaterial({map,color,normalMap,normalScale:new T.Vector2(.66,.66),roughnessMap,roughness:1,side:T.DoubleSide,vertexColors:true})
}
const mats={grass:surface('grass/Grass004',0xb7ad85),street:surface('asphalt/Asphalt012_1K-JPG',0xffffff),walls:surface('plaster/Plaster001_1K-JPG'),roof:surface('roof/RoofingTiles013A',0xd78666),trim:new T.MeshLambertMaterial({side:T.DoubleSide,vertexColors:true}),lake:new T.MeshPhongMaterial({color:0x318c92,side:T.DoubleSide,shininess:65,specular:0xffe9ab,vertexColors:true})}
mats.sand=surface('sand/Ground054',0xf3d6ab)
mats.rock=surface('rock/Ground111',0xb9a087)
mats.pavers=surface('pavers/PavingStones092_1K-JPG',0xcbb59d)
mats.wood=surface('wood/Wood099',0x956339)
mats.glass=new T.MeshStandardMaterial({roughness:.19,metalness:.22,vertexColors:true,side:T.DoubleSide})
Object.assign(mats,architecturalMaterials(tex))
const wetSurface=finishes(mats),draw=cameraPass(renderer,cam,scene)
const waveTime={value:0}
mats.lake.onBeforeCompile=shader=>{
 shader.uniforms.waveTime=waveTime
 shader.fragmentShader='uniform float waveTime;\n'+shader.fragmentShader.replace('#include <normal_fragment_maps>',`
 #include <normal_fragment_maps>
 vec2 p=vViewPosition.xy+.6*vViewPosition.zz;
 normal=normalize(normal+vec3(.068*sin(p.x*6.+p.y+waveTime)+.044*sin(p.y*3.-waveTime),.035*cos(p.y*7.+waveTime),.014));
 `)
}
class Batch{
 constructor(){this.p=[];this.uv=[];this.c=[]}
 tri(a,b,c,color,scale=4,wall=false){
 const col=new T.Color(color)
 for(const v of [a,b,c]){
 this.p.push(...v);this.c.push(col.r,col.g,col.b)
 this.uv.push((v[0]+(wall?v[2]*.73:0))/scale,(wall?v[1]:v[2])/scale)
 }
 }
 quad(a,b,c,d,color=0xffffff,scale=4,wall=false){this.tri(a,b,c,color,scale,wall);this.tri(a,c,d,color,scale,wall)}
 add(group,mat,shadow=false){
 if(!this.p.length)return
 const g=new T.BufferGeometry()
 for(const [key,arr,n] of [['position',this.p,3],['color',this.c,3],['uv',this.uv,2]])g.setAttribute(key,new T.Float32BufferAttribute(arr,n))
 if(this.slots)g.setAttribute('slot',new T.Float32BufferAttribute(this.slots,1))
 g.computeVertexNormals();const m=new T.Mesh(g,mat);m.receiveShadow=true;m.castShadow=shadow;group.add(m)
 }
}
function terrain(x,z,n,step,low){
 const g=new T.PlaneGeometry(n*step,n*step,n,n).rotateX(-PI/2),p=g.attributes.position,uv=g.attributes.uv,colors=[]
 for(let i=0;i<p.count;i++){
 const a=p.getX(i)+x,b=p.getZ(i)+z,h=ground(a,b)
 p.setXYZ(i,a,h-(low?4:.055),b);uv.setXY(i,a/5,b/5)
 const c=.81+.14*sin(a*.056+sin(b*.09))+.1*sin(b*.027)+.08*cos(a*.13+b*.29)
 colors.push(c,c,.95*c)
 }
 g.setAttribute('color',new T.Float32BufferAttribute(colors,3));g.computeVertexNormals()
 const mesh=new T.Mesh(g,mats.grass);mesh.receiveShadow=!low;scene.add(mesh);return mesh
}
let land,back
function recenter(){
 for(const m of [land,back])if(m){scene.remove(m);m.geometry.dispose()}
 const x=Math.round(player.x/120)*120,z=Math.round(player.z/120)*120
 land=terrain(x,z,360,5,false);back=terrain(x,z,180,36,true)
 land.userData={x,z}
}
function build(o,batches,prop){
 const {walls,roof,trim,street,lake,pavers,glass,wood}=batches
 const ring=o.loops[0]
 if(o.type==='transportation'){
 o.poles=[]
 for(let i=1;i<ring.length;i++){
 const a=ring[i-1],b=ring[i],dx=b.x-a.x,dz=b.y-a.y,len=hypot(dx,dz)
 if(len<.02)continue
 const point=(t,r,h)=>{const x=a.x+dx*t-dz/len*r,z=a.y+dz*t+dx/len*r;return [x,ground(x,z)+h,z]}
 if(o.w>=4.5&&len>13){
 const side=o.w*.5+1.18,n=Math.ceil(len/29)
 const at=(k,r,h)=>point(k/n,side+r,h)
 for(let j=0;j<=n;j++){
 const [x,,z]=at(j,0,0)
 if(objects(bx(x),bz(z)).some(item=>item!==o&&touches(item,x,z,item.w*.5+.35)))continue
 if(o.poles.some(p=>hypot(p.x-x,p.z-z)<8))continue
 o.poles.push({x,z})
 for(let a=0;a<6;a++){
 const pole=(k,y)=>[x+.091*cos(k*PI/3),ground(x,z)+y,z+.091*sin(k*PI/3)]
 trim.quad(pole(a,-.3),pole(a+1,-.3),pole(a+1,7.1),pole(a,7.1),0x847d6f)
 trim.quad(pole(a,.28),pole(a+1,.28),pole(a+1,.92),pole(a,.92),0x242728)
 }
 trim.quad(at(j,-.8,6.77),at(j,.8,6.77),at(j,.8,6.87),at(j,-.8,6.87),0x47372d)
 trim.quad(at(j,0,5.5),at(j,-1.6,6.04),at(j,-1.6,6.12),at(j,0,5.59),0x686f68)
 trim.quad(at(j,-1.45,6.02),at(j,-2.13,6.02),at(j,-2.13,6.16),at(j,-1.45,6.16),0xc7ba97)
 if(j===n)continue
 for(const offset of [-.68,0,.68]){
 const a=at(j,offset,6.93),b=at(j+1,offset,6.93)
 const wire=(t,h)=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t-.45*sin(t*PI)+h,a[2]+(b[2]-a[2])*t]
 for(let k=0;k<6;k++)trim.quad(wire(k/6,0),wire((k+1)/6,0),wire((k+1)/6,.024),wire(k/6,.024),0x201f21)
 }
 }
 }
 const n=Math.ceil(len/3),w=o.w/2,level=.09+min(w,10)*.004
 if(i>=1){
 const arc=j=>{const u=a.x+w*cos(j*PI/7),v=a.y+w*sin(j*PI/7);return [u,ground(u,v)+level+.007,v]}
 for(let j=0;j<14;j++)street.tri(point(0,0,level+.007),arc(j),arc(j+1),o.unpaved||o.w<3?0xe3bc82:0xffffff)
 }
 for(let k=0;k<n;k++){
 const t=k/n,u=(k+1)/n
 function strip(mat,l,r,h,color,from=t,to=u){mat.quad(point(from,l,h),point(to,l,h),point(to,r,h),point(from,r,h),color)}
 strip(street,-w,w,level,o.unpaved||o.w<3?0xe3bc82:0xffffff,t-.13/n,u+.13/n)
 const mx=a.x+dx*(t+u)*.5,mz=a.y+dz*(t+u)*.5
 const junction=objects(bx(mx),bz(mz)).some(q=>q!==o&&q.w>=3&&touches(q,mx,mz,q.w/2+1.65))
 if(junction)continue
 for(const sign of [-1,1]){
 strip(trim,sign*w,sign*(w+.32),.012,0x946542)
 if(w>=2.5){
 const curb=sign*(w+.15),edge=sign*(w+1.4)
 const [px,,pz]=point((t+u)/2,edge,0)
 const conflict=objects(bx(px),bz(pz)).some(q=>q!==o&&q.w&&touches(q,px,pz,q.w/2+.21))
 if(conflict)continue
 strip(pavers,curb,edge,.157,0xe8ddc9)
 strip(trim,sign*w,curb,.166,0xb6afa0)
 for(const [r,Y,h] of [[sign*w,.166,.01],[edge,.157,-.26],[curb,.166,.157]]){
 trim.quad(point(t,r,Y),point(u,r,Y),point(u,r,h),point(t,r,h),0x877f72)
 }
 if(o.bridge){
 if(k===0&&len>7&&sign===1&&o.w>=7)prop('barrier',point(0,edge+.36,.012),-Math.atan2(dz,dx))
 const r=edge-sign*.09
 trim.quad(point(t,r,.68),point(u,r,.68),point(u,r,.94),point(t,r,.94),0x989893)
 trim.quad(point(t,r,.15),point(t+.04/n,r,.15),point(t+.04/n,r,1),point(t,r,1),0x645f57)
 }
 if(k%6===2){
 strip(trim,sign*(w+.19),sign*(w+.54),.164,0x343735,t,t+.28/n)
 for(let slot=0;slot<7;slot++)strip(trim,sign*(w+.2),sign*(w+.53),.167,0x777168,t+.04*slot/n,t+(.04*slot+.012)/n)
 }
 }
 if(w>=3)strip(trim,sign*(w-.21),sign*(w-.11),level+.022,0xebe2c4)
 }
 if(o.lanes>=2&&k%2===0)for(let lane=1;lane<o.lanes;lane++){
 const r=w*(lane*2/o.lanes-1)
 strip(trim,r-.06,r+.06,level+.026,0xfff0cd,t,t+.73/n)
 }
 }
 }
 return
 }
 const loops=o.loops.map(loop=>loop.slice()),faces=T.ShapeUtils.triangulateShape(loops[0],loops.slice(1)),points=loops.flat()
 if(o.type==='water'){
 function waterTriangle(a,b,c,depth){
 const len=max(a.distanceTo(b),b.distanceTo(c),c.distanceTo(a))
 if(depth<3&&len>40){
 const ab=a.clone().lerp(b,.5),bc=b.clone().lerp(c,.5),ca=c.clone().lerp(a,.5)
 for(const sub of [[a,ab,ca],[ab,b,bc],[ca,bc,c],[ab,bc,ca]])waterTriangle(...sub,depth+1)
 }else lake.tri(...[a,b,c].map(p=>[p.x,ground(p.x,p.y)+.15,p.y]),0xffffff)
 }
 for(const face of faces)waterTriangle(...face.map(i=>points[i]),0)
 return
 }
}
// Small facade blocks are swapped atomically. No old wall remains behind a new opening.
function clear(x,z,r,except){
 return !objects(bx(x),bz(z)).some(o=>o!==except&&touches(o,x,z,r+(o.w?o.w*.5+.42:0)))
}
function release(group){
 group.removeFromParent()
 group.traverse(m=>{if(m.isInstancedMesh)m.dispose();else m.geometry?.dispose()})
}
function facades(block,near){
 const group=new T.Group(),items={}
 const bat=Object.fromEntries(['signs','walls','trim','glass','wood','masonry','metal','roof'].map(key=>[key,new Batch()]))
 const prop=(type,p,a)=>(items[type]??=[]).push([p,a])
 for(const o of block.houses){
 o.fences=[]
 construct(o,bat,{ground,geo,clear,prop},near)
 }
 for(const [key,b] of Object.entries(bat))b.add(group,mats[key],key!=='glass')
 if(block.mesh)release(block.mesh)
 block.parent.add(group);block.mesh=group;block.near=near
 decorate(group,items)
}
function blocksFor(obs,group,id){
 const blocks=new Map()
 for(const o of obs){
 if(o.type!=='building'||owned.has(o))continue
 const x=(o.x0+o.x1)/2,z=(o.z0+o.z1)/2,u=(floor(x/48)+.5)*48,v=(floor(z/48)+.5)*48
 const key=u+','+v
 if(!blocks.has(key))blocks.set(key,{x:u,z:v,parent:group,houses:[],radius:0})
 const block=blocks.get(key)
 block.houses.push(o);block.radius=max(block.radius,min(100,hypot(o.x1-o.x0,o.z1-o.z0)/2))
 owned.set(o,id)
 }
 for(const block of blocks.values())facades(block,hypot(block.x-player.x,block.z-player.z)<118+block.radius)
 return [...blocks.values()]
}
function rng(seed){return ()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}}
function palm(seed=214){
 const batch=new Batch(),random=rng(seed)
 for(let i=0;i<19;i++){
 const a=i*2.4,c=cos(a),s=sin(a),reach=2.6+random()*1.8,lift=2.7-i*.114
 function v(t,w,h=0){return [c*(reach*t+.6)-s*w,8+lift*t*2-3.8*t*t+h,s*reach*t+c*w]}
 for(let j=0;j<16;j++){
 const t=j/16,u=t+1/16
 batch.quad(v(t,-.035),v(t,.035),v(u,.035),v(u,-.035),0x7b8232)
 for(const sign of [-1,1]){
 const w=sign*(.25+.48*sin(PI*t))*(.76+random()*.36)
 const col=[0x526f21,0x345722,0x759137,0x28491e][floor(random()*4)]
 const fall=.62+.4*random()
 batch.quad(v(t,0),v(u,0),v(u+.034,w*.57,-abs(w)*.24),v(t+.048,w*.57,-abs(w)*.26),col)
 batch.tri(v(t+.048,w*.57,-abs(w)*.26),v(u+.034,w*.57,-abs(w)*.24),v(t+.14,w,-abs(w)*fall),col)
 }
 }
 }
 for(let i=0;i<8;i++)for(let j=0;j<16;j++){
 function v(a,b){const r=.23-.006*b;return [b*.0375+cos(a*PI/4)*r,b*.53-.4,sin(a*PI/4)*r]}
 batch.quad(v(i,j),v(i+1,j),v(i+1,j+1),v(i,j+1),j%2?0x76523a:0x84654e)
 }
 const group=new T.Group();batch.add(group,mats.trim);return group.children[0].geometry
}
function leaves(){
 const canvas=document.createElement('canvas');canvas.width=canvas.height=512
 const ctx=canvas.getContext('2d'),r=rng(411)
 for(let j=0;j<64;j++){
 const a=r()*6.283,dist=177*Math.sqrt(r()),x=256+cos(a)*dist,y=256+sin(a)*dist
 ctx.strokeStyle='#46391f';ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(256,300);ctx.lineTo(x,y);ctx.stroke()
 for(let i=0;i<42;i++){
 const u=x+(r()-.5)*90,v=y+(r()-.5)*90,l=10+r()*22
 ctx.save();ctx.translate(u,v);ctx.rotate(r()*6.283)
 const light=12+(512-v)*.041+r()*23
 ctx.fillStyle='hsl('+(73+27*r())+',39%,'+light+'%)'
 ctx.beginPath();ctx.moveTo(-l*.5,0);ctx.quadraticCurveTo(-l*.2,-l*.47,l*.5,0);ctx.quadraticCurveTo(-l*.1,l*.48,-l*.5,0);ctx.fill()
 ctx.strokeStyle='rgba(224,245,123,.27)';ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(-l*.5,0);ctx.lineTo(l*.4,0);ctx.stroke();ctx.restore()
 }
 }
 const map=new T.CanvasTexture(canvas);map.colorSpace=T.SRGBColorSpace
 return new T.MeshLambertMaterial({map,side:T.DoubleSide,alphaTest:.28,vertexColors:true})
}
const leafMaterial=leaves()
function broadleaf(tree){
 const batch=new Batch(),random=rng(tree?117:513)
 for(let i=0;i<(tree?28:6);i++){
 const a=i*2.4,r=tree?2.9:.36,s=tree?1.1+random()*.88:.65,dist=Math.sqrt(random())*r,x=cos(a)*dist,z=sin(a)*dist
 const h=tree?7.85-.265*dist*dist+random()*1.49:.35+random()*.22,tilt=random()*1.46-.63
 const rot=random()*.8-.4
 const v=(u,w)=>[x+u*s*cos(a)-w*sin(a)*s*tilt,h+(w+u*rot)*s*.82,z+u*s*sin(a)+w*cos(a)*s*tilt]
 const tint=new T.Color().setScalar(.55+random()*.48)
 batch.quad(v(-1,-1),v(1,-1),v(1,1),v(-1,1),tint)
 batch.uv.splice(-12,12,0,0,1,0,1,1,0,0,1,1,0,1)
 }
 const group=new T.Group();batch.add(group,leafMaterial);return group.children[0].geometry
}
function limbs(){
 const b=new Batch()
 function limb(start,end,r,R){
 const axis=end.clone().sub(start).normalize(),u=axis.clone().cross(new T.Vector3(0,0,1)).normalize(),v=u.clone().cross(axis)
 const p=(a,k)=> (k?end:start).clone().addScaledVector(u,cos(a*PI/4)*(k?R:r)).addScaledVector(v,sin(a*PI/4)*(k?R:r)).toArray()
 for(let i=0;i<8;i++)b.quad(p(i,0),p(i+1,0),p(i+1,1),p(i,1),i%3?0x78604c:0x68513e,1.8,true)
 }
 const vec=(x,y,z)=>new T.Vector3(x,y,z)
 limb(vec(0,-.45,0),vec(0,6.95,0),.253,.095)
 for(let i=0;i<9;i++){
 const a=i*2.4,x=cos(a),z=sin(a),h=3.2+i*.28
 const fork=vec(x*.83,h+.89,z*.83)
 limb(vec(0,h,0),fork,.122,.068)
 limb(fork,vec(x*1.62,h+2.23,z*1.62),.069,.022)
 limb(vec(0,.79,0),vec(.67*x,-.14,.67*z),.081,.135)
 }
 const group=new T.Group();b.add(group,mats.trim);return group.children[0].geometry
}
const trunkGeo=limbs()
const bark=mats.wood.clone();bark.color.setHex(0xe5d6bf)
const broadGeo=broadleaf(true),teaGeo=broadleaf(false)

function plant(){
 const b=new Batch(),r=rng(71)
 for(let i=0;i<9;i++){
 const a=i*2.4,c=cos(a),s=sin(a),l=.75+r()*.84
 const p=(t,w)=>[c*t*l-s*w,1.28+t*(2.6-i*.14)-1.87*t*t-abs(w)*.52,s*t*l+c*w]
 for(let j=0;j<9;j++){
 const t=j/9,u=t+1/9
 for(const sign of [-1,1]){
 const W=t=>sign*.224*Math.pow(max(0,sin(t*PI)),.55)
 b.quad(p(t,0),p(t,W(t)),p(u,W(u)),p(u,0),sign===1?0x48642c:0x638537)
 }
 }
 const stem=(i,y)=>[.095*cos(i*PI*2/9),y,.095*sin(i*PI*2/9)]
 b.quad(stem(i,-.18),stem(i+1,-.18),stem(i+1,1.33),stem(i,1.33),i%2?0x798445:0x515e2a)
 }
 const group=new T.Group();b.add(group,mats.trim);return group.children[0].geometry
}
const bananaGeo=plant(),palmGeo=palm(),otherPalm=palm(2407)
const grassBatch=new Batch(),rand=rng(5)
for(let i=0;i<48;i++){
 const x=rand()-.5,z=rand()-.5,h=.09+rand()*.26
 grassBatch.tri([x-.013,-.06,z],[x+.013,-.06,z+.025],[x+rand()*.22-.11,h,z+.08],i%2?0x78912c:0x476222)
}
const clump=new T.Group();grassBatch.add(clump,mats.trim)
const grassGeo=clump.children[0].geometry
function instance(group,geometry,items){
 if(!items.length)return
 const mesh=new T.InstancedMesh(geometry,geometry===trunkGeo?bark:geometry===teaGeo||geometry===broadGeo?leafMaterial:mats.trim,items.length),o=new T.Object3D()
 items.forEach(({x,z,size,angle},i)=>{o.position.set(x,ground(x,z),z);o.rotation.y=angle;o.scale.setScalar(size);o.updateMatrix();mesh.setMatrixAt(i,o.matrix)})
 mesh.castShadow=geometry!==grassGeo;mesh.receiveShadow=true;group.add(mesh)
}
const owned=new Map()
function addCell(b,c){
 const id=b+','+c
 if(chunks.has(id)||!maps.has((b>>4)+','+(c>>4)))return
 const group=new T.Group(),obs=objects(b,c),trees=[],tufts=[],highTrees=[],palms=[],shrubs=[],rand=rng(b*397+c)
 const batches=Object.fromEntries(['metal','pavers','glass','wood','walls','roof','trim','street','lake'].map(k=>[k,new Batch()]))
 const items={},prop=(type,p,a)=>(items[type]??=[]).push([p,a])
 const points=maps.get((b>>4)+','+(c>>4)).features.get((b&15)*16+(c&15))||[]
 fittings(points,batches,obs,{segment,ground,clear,prop})
 for(const o of obs)if(o.type==='building'&&!owned.has(o)){
 orient(o,obs,segment)
 const x=(o.x0+o.x1)/2,z=(o.z0+o.z1)/2
 o.area=maps.get((b>>4)+','+(c>>4)).zones.get((b&15)*16+(c&15))?.find(t=>['commercial','retail','industrial'].includes(t.kind)&&touches(t,x,z,0))?.kind
 }
 const blocks=blocksFor(obs,group,id)
 for(const o of obs)if(o.type!=='building'&&!owned.has(o)){build(o,batches,prop);owned.set(o,id)}
 for(const [key,batch] of Object.entries(batches))batch.add(group,mats[key],['walls','roof','trim'].includes(key))
 const x0=(b-X*16)*cell,z0=(c-Z*16)*cell
 const zones=maps.get((b>>4)+','+(c>>4)).zones.get((b&15)*16+(c&15))||[]
 const landAt=(x,z)=>zones.find(o=>touches(o,x,z,0))?.kind
 const uses=Array.from({length:256},(_,i)=>landAt(x0+(i%16+.5)*cell/16,z0+(floor(i/16)+.5)*cell/16))
 const use=(x,z)=>uses[(floor((x-x0)*16/cell)&15)+16*(floor((z-z0)*16/cell)&15)]

 // Subdivide the local land cover only where a mapped surface overrides the grass.
 const patches={}
 const surfaces={sand:'sand',beach:'sand',rock:'rock',quarry:'rock',bare_rock:'rock',parking:'street',bus_station:'street',industrial:'pavers',school:'pavers',hospital:'pavers',retail:'pavers',commercial:'pavers',railway:'rock',farmland:'grass',wood:'grass',pitch:'grass',park:'grass'}
 if(zones.some(o=>surfaces[o.kind])){
 const step=cell/32
 const pt=(i,j)=>{const x=x0+i*step,z=z0+j*step;return [x,ground(x,z)-.016,z]}
 for(let j=0;j<32;j++)for(let i=0;i<32;i++){
 const kind=landAt(x0+(i+.5)*step,z0+(j+.5)*step),key=surfaces[kind]
 if(!key)continue
 const tint=kind==='wood'?0x718465:kind==='farmland'?0xe3cb84:key==='grass'?0xa9c592:key==='pavers'?0xd7cbbc:0xffffff
 const batch=patches[key]??=new Batch()
 batch.quad(pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1),tint,5)
 }
 for(const [key,patch] of Object.entries(patches))patch.add(group,mats[key])
 }
 for(let i=0;i<930;i++){
 const x=x0+rand()*cell,z=z0+rand()*cell
 if(hypot(x-spawn.x,z-spawn.z)<2||obs.some(o=>touches(o,x,z,o.w?o.w*.5+1.72:o.type==='building'?2.9:1.72)))continue
 const kind=use(x,z)
 if(['pitch','stadium','industrial','school','college','playground','hospital','parking','bus_station','retail','commercial','railway','sand','rock'].includes(kind))continue
 if(kind==='residential'&&rand()<.65)continue
 const item={x,z,size:.68+rand()*.8,angle:rand()*6.28}
 if(i<(kind==="wood"?135:54)){
 trees.push(item)
 if(ground(x,z)>650||rand()<.39)highTrees.push(item);else palms.push(item)
 }else if(i<176)shrubs.push(item)
 else tufts.push(item)
 }
 if(ground(x0,z0)>620&&uses.includes('farmland')){
 for(let j=0;j<36;j++)for(let i=0;i<67;i++){
 const x=x0+i*cell/67,z=z0+j*cell/36+1.9*sin(x*.072)
 if(use(x,z)!=="farmland"||obs.some(o=>touches(o,x,z,o.w*.5+1.86)))continue
 shrubs.push({x,z,angle:rand()*PI,size:1.15+rand()*.32})
 }
 }
 instance(group,bananaGeo,shrubs.filter((s,i)=>i%8===3&&ground(s.x,s.z)<600))
 instance(group,palmGeo,palms.filter((s,i)=>i%2));instance(group,otherPalm,palms.filter((s,i)=>i%2===0));instance(group,trunkGeo,highTrees);instance(group,broadGeo,highTrees);instance(group,teaGeo,shrubs);instance(group,grassGeo,tufts)
 scene.add(group);decorate(group,items);chunks.set(id,{group,b,c,trees,obs,blocks})
}
function updateCells(all=false){
 const B=bx(player.x),C=bz(player.z)
 for(const [key,o] of chunks)if(max(abs(o.b-B),abs(o.c-C))>6){
 release(o.group)
 for(const obj of o.obs)if(owned.get(obj)===key)owned.delete(obj)
 chunks.delete(key)
 }
 for(let r=0;r<=4;r++)for(let b=B-r;b<=B+r;b++)for(let c=C-r;c<=C+r;c++)
 if(max(abs(b-B),abs(c-C))===r&&!chunks.has(b+','+c)&&maps.has((b>>4)+','+(c>>4))){
 addCell(b,c);if(!all&&r>1)return
 }
}
const keys=new Set(),taps=new Map(),view=$('view')
let jump=false,drag=null,sx=0,sz=0
function reset(){
 if(!spawn)return
 player.set(spawn.x,ground(spawn.x,spawn.z),spawn.z)
 yaw=spawn.angle;ctrl.yaw=PI-yaw;ctrl.vel.set(0,0,0);ctrl.grounded=true;pitch=.19
}
$('reset').onclick=()=>{
 if(!maps.has(floor(X+spawn.x/unit)+','+floor(Z+spawn.z/unit)))location.reload()
 else reset()
}
$('help').onclick=()=>$('tips').hidden=!$('tips').hidden
onkeydown=e=>{
 if(e.code==='Escape')$('nearby').hidden=true
 if(e.target.tagName==='INPUT')return
 if(e.metaKey||e.ctrlKey||e.altKey)return
 if(e.code==='Space'){e.preventDefault();if(!e.repeat)jump=true}
 if(e.code==='KeyR')$('reset').click()
 if(e.code==='KeyM')$('atlas').click()
 if(e.code==='Escape')$('tips').hidden=true
 keys.add(e.code);if(!e.repeat)taps.set(e.code,performance.now()+110)
}
onkeyup=e=>keys.delete(e.code)
onblur=()=>{keys.clear();taps.clear();drag=null;sx=sz=0}
view.onpointerdown=e=>{view.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY]}
view.onpointermove=e=>{
 if(!drag)return
 yaw+=(e.clientX-drag[0])*.005;pitch=max(-.24,min(1.12,pitch+(e.clientY-drag[1])*.004))
 drag=[e.clientX,e.clientY]
}
view.onlostpointercapture=()=>drag=null
view.onwheel=e=>distance=max(1.7,min(78,distance+e.deltaY*.009))
view.oncontextmenu=e=>e.preventDefault()
$('jump').onpointerdown=()=>jump=true
const stick=$('stick')
function steer(e){
 const rect=stick.getBoundingClientRect(),x=e.clientX-rect.left-50,z=e.clientY-rect.top-50,m=max(34,hypot(x,z))
 sx=x/m;sz=z/m;$('knob').style.transform='translate('+sx*32+'px,'+sz*32+'px)'
}
stick.onpointerdown=e=>{stick.setPointerCapture(e.pointerId);steer(e)}
stick.onpointermove=e=>{if(stick.hasPointerCapture(e.pointerId))steer(e)}
stick.onlostpointercapture=()=>{sx=sz=0;$('knob').style.transform=''}
const mini=$('mini').getContext('2d')
const weather=climate({scene,sky,sun,cam,mats,leafMaterial,player})
const contactCanvas=document.createElement('canvas')
contactCanvas.width=contactCanvas.height=96
const cc=contactCanvas.getContext('2d'),fade=cc.createRadialGradient(48,48,0,48,48,48)
fade.addColorStop(0,'#000b');fade.addColorStop(1,'#0000')
cc.fillStyle=fade;cc.fillRect(0,0,96,96)
const contact=new T.Mesh(new T.PlaneGeometry(1.1,.76).rotateX(-PI/2),new T.MeshBasicMaterial({map:new T.CanvasTexture(contactCanvas),transparent:true,depthWrite:false}))
scene.add(contact)
const life=streetLife({scene,ground,player,objects,bx,bz,blocked,climate:weather})
const local=directory({maps,player,ground,scene,geo,cam,mini})
function hud(){
 const [lat,lon]=geo(player.x,player.z)
 let best=12,street=null
 for(const r of objects(bx(player.x),bz(player.z)))if(r.w){
 const pts=r.loops[0]
 for(let j=1;j<pts.length;j++){
 const [x,z]=segment(player.x,player.z,pts[j-1],pts[j]),d=hypot(x-player.x,z-player.z)
 if(d<best){best=d;street=r}
 }
 }
 $('road').textContent=street?(street.name||street.kind.replaceAll('_',' '))+'  ·  '+(street.source==='OSM width'?'':'≈')+Number(street.w.toFixed(2))+' m  ·  '+street.source:'Off road'

 $('pos').textContent=lat.toFixed(5)+'° N  '+lon.toFixed(5)+'° E   /   '+Math.round(player.y)+' m'
 $('mode').textContent='On foot   /   '+ctrl.state.replaceAll('_',' ')
 $('atlas').href='world.html?v=settlements3#16.5/'+lat.toFixed(7)+'/'+lon.toFixed(7)+'/'+((yaw/rad%360+540)%360-180).toFixed(1)+'/60'
 const m=mini;m.fillStyle='#345640';m.fillRect(0,0,300,300)
 m.save();m.translate(150,150);m.scale(1.45,1.45);m.translate(-player.x,-player.z)
 const seen=new Set()
 for(let i=bx(player.x)-1;i<=bx(player.x)+1;i++)for(let j=bz(player.z)-1;j<=bz(player.z)+1;j++)for(const o of objects(i,j)){
 if(seen.has(o))continue;seen.add(o)
 m.beginPath()
 for(const ring of o.loops){m.moveTo(ring[0].x,ring[0].y);for(const p of ring)m.lineTo(p.x,p.y)}
 if(o.w){m.lineWidth=o.w;m.strokeStyle='#d6b984';m.stroke()}
 else{m.fillStyle=o.type==='water'?'#256782':'#859474';m.fill('evenodd')}
 }
 local.draw();life.draw(m);m.restore();m.save();m.translate(150,150);m.rotate(yaw)
 m.fillStyle='white';m.strokeStyle='#132c28';m.lineWidth=3;m.beginPath();m.moveTo(0,-20);m.lineTo(13,15);m.lineTo(0,9);m.lineTo(-13,15);m.closePath();m.fill();m.stroke();m.restore()
 m.fillStyle='white';m.font='bold 23px system-ui';m.fillText('N',142,29)
}
const key=(a,b)=>+(keys.has(a)||keys.has(b)||taps.get(a)>performance.now()||taps.get(b)>performance.now())
function tick(dt){
 yaw+=(key('KeyE')-key('KeyQ'))*dt*1.9
 const x=key('KeyD','ArrowRight')-key('KeyA','ArrowLeft')+sx,z=key('KeyS','ArrowDown')-key('KeyW','ArrowUp')+sz,l=max(1,hypot(x,z))
 const a=player.x,b=player.z,y=ground(a,b)
 const dx=(x*cos(yaw)-z*sin(yaw))/l,dz=(z*cos(yaw)+x*sin(yaw))/l
 const grade=ground(a+dx,b+dz)-y,speed=max(.31,1-max(0,grade)*.88-weather.wet*.09)
 const oldX=ctrl.vel.x,oldZ=ctrl.vel.z
 ctrl.update(dt,{moveX:dx,moveZ:dz,sprint:key('ShiftLeft','ShiftRight'),run:hypot(sx,sz)>.85,crouch:key('KeyC'),jump})
 jump=false
 const slip=ctrl.grounded?weather.wet*.46:0
 ctrl.vel.x+=(oldX-ctrl.vel.x)*slip;ctrl.vel.z+=(oldZ-ctrl.vel.z)*slip
 player.x=a+ctrl.vel.x*dt*speed;player.z=b+ctrl.vel.z*dt*speed
 if(life.collides(player.x,b)||blocked(player.x,b)||ground(player.x,b)-y>abs(player.x-a)*.85+.003){player.x=a;ctrl.vel.x=0}
 if(life.collides(player.x,player.z)||blocked(player.x,player.z)||ground(player.x,player.z)-ground(player.x,b)>abs(player.z-b)*.85+.003){player.z=b;ctrl.vel.z=0}
 if(ctrl.grounded){
 player.y=footing(player.x,player.z)
 }
}
function withinFogRange(b,c,x,z){
 const d=hypot((b+.5-X*16)*cell-x,(c+.5-Z*16)*cell-z)
 return d<min(800,2.44/scene.fog.density+170)
}
let refresh=0,last=0,next=0,streamAt=0,arm=4
function frame(now){
 waveTime.value=now*.001
 let dt=min(.08,(now-last)/1000);last=now
 const steps=Math.ceil(dt/.017)
 for(let i=0;i<steps;i++)tick(dt/steps)
 contact.position.set(player.x,footing(player.x,player.z)+.053,player.z)
 contact.material.opacity=max(0,1-abs(player.y-contact.position.y)*.65)
 const {x,y,z}=player,dx=-sin(yaw)*cos(pitch),dz=cos(yaw)*cos(pitch)
 let maxArm=distance
 for(let t=.42;t<distance;t+=.22){
 const u=x+dx*t,v=z+dz*t
 if(ground(u,v)>y+1.12+t*sin(pitch)||objects(bx(u),bz(v)).some(o=>o.type==='building'&&y+1.12+t*sin(pitch)<ground((o.x0+o.x1)/2,(o.z0+o.z1)/2)+o.h+2.7&&touches(o,u,v,.2))){maxArm=t-.2;break}
 }
 arm=min(maxArm,arm+dt*max(6,distance*1.2))
 cam.position.set(x+arm*dx,y+1.24+arm*sin(pitch),z+arm*dz)
 cam.lookAt(x,y+1.24,z);hero.root.visible=arm>.72
 survey(cam,hero,ground);sky.position.copy(cam.position);weather.update(dt);life.update(min(.05,dt))
 if(now>=refresh){local.refresh();refresh=now+850}
 if(now>=next){hud();next=now+135}
 if(now>=streamAt){
 streamAt=now+6000
 around(x,z,920,loadTile).catch(e=>{console.warn(e.message);streamAt=now+15000})
 for(const key of maps.keys()){
 const [i,j]=key.split(',').map(Number)
 if(abs(i+.5-X-x/unit)>1.7||abs(j+.5-Z-z/unit)>1.7)maps.delete(key)
 }
 if(hypot(x-land.userData.x,z-land.userData.z)>205)recenter()
 }
 updateCells()
 let updated=false
 for(const {group,b,c,blocks} of chunks.values()){
 group.visible=withinFogRange(b,c,x,z)
 if(!updated)for(const block of blocks){
 const d=hypot(block.x-x,block.z-z)-block.radius
 if(block.near?d>161:d<118){facades(block,!block.near);updated=true;break}
 }
 const d=hypot((b+.5-X*16)*cell-x,(c+.5-Z*16)*cell-z)
 for(const m of group.children)if(m.isInstancedMesh){
 if(![trunkGeo,grassGeo,broadGeo,teaGeo,palmGeo,otherPalm,bananaGeo].includes(m.geometry)){m.visible=d<202;continue}
 m.visible=d<(m.geometry===grassGeo?216:m.geometry===teaGeo?370:690)
 m.castShadow=d<180&&m.geometry!==grassGeo
 }
 }
 wetSurface.value=weather.wet;draw();requestAnimationFrame(frame)
}
async function start(){
 const info=await (await fetchData('https://tiles.openfreemap.org/planet')).json()
 template=info.tiles[0]
 await around(0,0,920,loadTile)
 findSpawn();reset();recenter();updateCells();local.refresh();hud()
 $('loading').hidden=true;last=performance.now();requestAnimationFrame(frame)
}
start().catch(err=>{
 console.error(err);$('status').textContent=err.message
 const retry=document.createElement('button');retry.textContent='Retry';retry.onclick=()=>location.reload();$('loading').append(retry)
})
