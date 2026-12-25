import * as T from '../vendor/three/three.module.min.js'
const {sin,cos,PI,min,max}=Math
export function climate({scene,sky,sun,cam,mats,leafMaterial,player}){
 const hemi=scene.children.find(x=>x.isHemisphereLight)
 const $=id=>document.getElementById(id)
 const labels=['Auto','Clear','Monsoon','Mist','Cloudy']
 const urlP=new URLSearchParams(location.search)
 let season=urlP.has('day')?1:0,daylight=0,mode=urlP.has('clear')?1:0,time=0,wet=0,cloud=0,fog=0,rain=0
 const isAerial=urlP.get('shot')==='4'
 const color=new T.Color(),sunDir=new T.Vector3()
 const times=['Cycle','Day','Sunset']
 $('hour').onclick=()=>{season=(season+1)%3;$('hour').textContent=times[season]}
 $('hour').textContent=times[season]
 const base=mats.street.color.clone()
 $('weather').onclick=()=>{mode=(mode+1)%labels.length;updateTitle()}
 function updateTitle(){
 const title=mode?labels[mode]:'Auto · '+(rain>.3?'Rain':fog>.4?'Mist':cloud>.5?'Cloudy':'Sun')
 if($('weather').textContent!==title)$('weather').textContent=title
 }
 const lines=new Float32Array(6*3600),speeds=[]
 for(let i=0;i<lines.length;i+=6){
 lines[i]=Math.random()*42-21;lines[i+1]=Math.random()*24-9;lines[i+2]=Math.random()*42-21;speeds.push(13+Math.random()*8)
 }
 const g=new T.BufferGeometry(),pos=new T.BufferAttribute(lines,3).setUsage(T.DynamicDrawUsage)
 g.setAttribute('position',pos)
 const drops=new T.LineSegments(g,new T.LineBasicMaterial({transparent:true,color:0xc8dcf0,opacity:.28,depthWrite:false}))
 drops.frustumCulled=false;scene.add(drops)
 const u={clock:{value:0},storm:{value:0},haze:{value:0},lightDir:{value:sunDir},dusk:{value:0},breeze:{value:0}}
 Object.assign(sky.material.uniforms,u)
 sky.material.fragmentShader='uniform float clock,storm,haze,dusk;uniform vec3 lightDir;\n'+sky.material.fragmentShader
 .replace('float n=0.;','q+=clock*vec2(.028,.009);float n=0.;')
 .replace('normalize(vec3(-48.,43.,-33.))','lightDir')
 .replace('gl_FragColor=','c=mix(c,c*vec3(1.18,.59,.41)+vec3(.34,.09,.03)*pow(l,7.),dusk*(1.-smoothstep(.0,.65,h)));c=mix(c,vec3(.29,.36,.44)+.29*n,storm);c=mix(c,vec3(.78,.82,.81),haze*.72);gl_FragColor=')
 leafMaterial.onBeforeCompile=shader=>{
 Object.assign(shader.uniforms,u)
 shader.vertexShader='uniform float clock,breeze;\n'+shader.vertexShader.replace('#include <begin_vertex>',`
 #include <begin_vertex>
 #ifdef USE_INSTANCING
 float phase=clock*1.7+instanceMatrix[3].x*.32+instanceMatrix[3].z*.16;
 transformed.x+=(.036+breeze*.14)*sin(phase+position.y*.53)*clamp(position.y*.4,0.,2.);
 transformed.z+=.026*sin(phase*2.4+position.x);
 #endif`)
 }
 function update(dt){
 time+=dt
 const phase=time*PI/110
 const lerp=1-Math.exp(-dt*.84)
 const damp=(a,b)=>a+(b-a)*lerp
 const autoRain=max(0,min(1,-cos(phase)*2.7-.8))
 rain=damp(rain,mode===0?autoRain:+(mode===2))
 cloud=damp(cloud,mode===0?.48-.48*cos(phase):mode===2?.99:mode===4?.8:mode===3?.38:0)
 fog=damp(fog,mode===0?max(0,-sin(phase)*2-1):+(mode===3))
 wet+=(rain-wet)*(1-Math.exp(-dt*(rain>wet?.4:.028)))
 u.clock.value=time;u.storm.value=cloud;u.haze.value=fog;u.breeze.value=rain
 daylight+=((season===0?.5-.5*cos(time*.016):season===2?1:0)-daylight)*(1-Math.exp(-dt*.92))
 u.dusk.value=daylight
 sunDir.set(-38+daylight*16,37-30*daylight,-53).normalize()
 sun.position.copy(player).addScaledVector(sunDir,74);sun.target.position.copy(player)
 sun.intensity=(4.65-1.18*daylight)*(1-.91*cloud)*(1-.53*fog)
 sun.color.setHex(0xffdfb5).lerp(color.setHex(0xff9754),daylight).lerp(color.setHex(0xe2edff),cloud)
 hemi.intensity=1.72-.58*daylight+.43*cloud-.23*rain;hemi.color.setHex(0xd3e8ff).lerp(color.setHex(0xafc6e0),cloud)
 scene.fog.color.setHex(0xd4ddd5).lerp(color.setHex(0xf4b58e),daylight).lerp(color.setHex(0x8092a7),cloud).lerp(color.setHex(0xc9d0ce),fog)
 scene.fog.density=(.0041+.0046*rain+.014*fog)*(isAerial?.14:1)
 mats.street.roughness=.98-wet*.7;mats.street.color.copy(base).multiplyScalar(1-wet*.47)
 mats.pavers.roughness=1-wet*.61;mats.roof.roughness=1-wet*.53
 drops.visible=rain>.01
 if(drops.visible){
 drops.position.copy(cam.position)
 const n=floorRain(rain)
 for(let i=0;i<n*6;i+=6){
 lines[i+1]-=dt*speeds[i/6]
 lines[i]+=dt*2.6
 if(lines[i+1]<-9||lines[i]>21){lines[i+1]=15;lines[i]=Math.random()*42-21}
 lines[i+3]=lines[i]-.079;lines[i+4]=lines[i+1]+.48;lines[i+5]=lines[i+2]-.03
 }
 g.setDrawRange(0,n*2);pos.needsUpdate=true
 }
 updateTitle()
 }
 return {update,get wet(){return wet}}
}
function floorRain(a){return Math.floor(3600*a)}
