import * as T from '../vendor/three/three.module.min.js'

// Depth-aware contact shading. Opposed taps cancel the slope of a planar surface.
export function cameraPass(renderer,camera,scene){
 if(!renderer.capabilities.isWebGL2 || !renderer.extensions.has('EXT_color_buffer_float') || new URLSearchParams(location.search).has('lite'))return ()=>renderer.render(scene,camera)
 const size=new T.Vector2(),target=new T.WebGLRenderTarget(1,1,{
 type:T.HalfFloatType,depthTexture:new T.DepthTexture(1,1,T.UnsignedIntType)})
 // Guard against incomplete FBO on ANGLE/Metal/integrated WebGL2 drivers
 const gl=renderer.getContext()
 const checkOk=()=>{
  renderer.setRenderTarget(target)
  const status=gl.checkFramebufferStatus(gl.FRAMEBUFFER)
  renderer.setRenderTarget(null)
  return status===gl.FRAMEBUFFER_COMPLETE
 }
 let usePost=true
 const screen=new T.Scene(),ortho=new T.OrthographicCamera(-1,1,1,-1,0,2)
 const post=new T.ShaderMaterial({
 uniforms:{frame:{value:target.texture},depthTex:{value:target.depthTexture},size:{value:size},clipRange:{value:new T.Vector2(camera.near,camera.far)}},
 depthTest:false,depthWrite:false,
 vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',
 fragmentShader:`
 varying vec2 v;
 uniform sampler2D frame,depthTex;
 uniform vec2 size,clipRange;
 float depthAt(vec2 p){
 float d=texture2D(depthTex,p).r;
 return clipRange.x/(1.-d*(1.-clipRange.x/clipRange.y));
 }
 float sampleAO(vec2 offset,float z,float radius){
 float h=z-depthAt(v+offset);
 return clamp(h/radius-.035,-1.,1.)*(1.-smoothstep(radius,5.*radius,abs(h)));
 }
 void main(){
 float z=depthAt(v);
 vec3 c=texture2D(frame,v).rgb;
 if(any(notEqual(c,c)))c=vec3(.5);
 c=clamp(c,vec3(0.),vec3(6.));
 float ao=0.;
 if(z<100.){
 vec2 dir=vec2(.93,.368);
 for(int i=0;i<8;i++){
 float r=min(.36,.035+.044*float(i));
 vec2 d=dir*clamp(r*size.y/z,1.4,42.)/size;
 ao+=max(0.,sampleAO(d,z,r)+sampleAO(-d,z,r));
 dir=mat2(.362,.932,-.932,.362)*dir;
 }
 c*=exp(-ao*.114*(1.-smoothstep(45.,100.,z)));
 }
 vec3 glow=vec3(0.);
 for(int i=0;i<8;i++){
 float a=float(i)*2.4;
 vec2 d=vec2(cos(a),sin(a))*(2.+float(i)*1.65)/size;
 vec3 s=texture2D(frame,v+d).rgb;
 if(!any(notEqual(s,s)))glow+=clamp(s-1.05,0.,3.);
 }
 c+=glow*.018;
 float l=dot(c,vec3(.2126,.7152,.0722));
 c=mix(vec3(l),c,.96);
 c*=mix(vec3(.95,1.,1.04),vec3(1.04,1.,.94),smoothstep(.05,.9,l));
 c*=1.-.22*dot(v-.5,v-.5);
 c=clamp(c,vec3(0.),vec3(8.));
 gl_FragColor=vec4(c,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`})
 screen.add(new T.Mesh(new T.PlaneGeometry(2,2),post))
 return ()=>{
 if(!usePost){renderer.render(scene,camera);return}
 renderer.getDrawingBufferSize(size)
 if(size.x!==target.width||size.y!==target.height){
  target.setSize(size.x,size.y)
  if(!checkOk()){usePost=false;renderer.render(scene,camera);return}
 }
 renderer.setRenderTarget(target);renderer.render(scene,camera)
 renderer.setRenderTarget(null);renderer.render(screen,ortho)
 }
}

// Tileable multi-scale noise shared by plaster, concrete, asphalt and glass.
export function finishes(mats){
 const data=new Uint8Array(256*256)
 let seed=617
 for(let i=0;i<data.length;i++){seed=(Math.imul(seed,1664525)+1013904223)>>>0;data[i]=seed>>>24}
 const tex=new T.DataTexture(data,256,256,T.RedFormat)
 tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.magFilter=T.LinearFilter
 tex.minFilter=T.LinearMipmapLinearFilter;tex.generateMipmaps=true;tex.needsUpdate=true
 const wet={value:0}
 function layer(mat,code){
 mat.customProgramCacheKey=()=>code
 mat.onBeforeCompile=s=>{
 s.uniforms.grainMap={value:tex};s.uniforms.wetLevel=wet
 s.vertexShader='varying vec3 wp;varying vec2 localUV;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n wp=position;localUV=uv;')
 s.fragmentShader=`varying vec3 wp;varying vec2 localUV;uniform sampler2D grainMap;uniform float wetLevel;
 float grain(vec2 p){return texture2D(grainMap,p/256.).r;}
 float stain(vec2 p){return .52*grain(p)+.28*grain(p*3.17)+.14*grain(p*9.2)+.06*grain(p*27.);}
 `+s.fragmentShader.replace('#include <opaque_fragment>',code+'\n#include <opaque_fragment>')
 }
 }
 layer(mats.walls,`
 vec2 p=localUV*3.;
 float streak=stain(p*vec2(7.,.48));
 float damp=1.-smoothstep(.0,1.25,localUV.y*3.-streak*.68);
 float drip=smoothstep(.60,.85,streak)*(.16+stain(p*.65));
 outgoingLight*=mix(vec3(1.),vec3(.48,.46,.39),clamp(damp*.36+drip*.26,0.,1.));
 outgoingLight*=.79+.32*stain(p*.56)+.10*grain(p*54.);
 `)
 layer(mats.trim,`
 vec2 p=wp.xz+wp.y*vec2(.4,.84);
 outgoingLight*=.56+.54*stain(p*1.8)+.23*grain(p*35.);
 `)
 layer(mats.street,`
 vec2 p=wp.xz;
 float s=stain(p*.62);
 float grit=stain(p*2.4);
 outgoingLight*=.7+.73*s+.24*grit;
 float pool=smoothstep(.46,.68,s+.14*grit)*wetLevel;
 float grazing=pow(clamp(1.-abs(dot(normal,normalize(vViewPosition))),0.0001,1.),4.);
 outgoingLight+=vec3(.41,.5,.57)*(.035+pool*.6)*grazing;
 `)
 layer(mats.glass,`
 vec3 wn=inverseTransformDirection(normal,viewMatrix);
 vec3 wi=normalize(inverseTransformDirection(vViewPosition,viewMatrix));
 vec3 rd=reflect(-wi,wn);
 float incidence=max(.06,abs(dot(wn,wi)));
 vec2 ray=vec2(dot(wi,vec3(wn.z,0.,-wn.x)),wi.y)/incidence;
 vec2 room=localUV-ray*1.15;
 float id=grain(floor(wp.xz)+floor(wp.y/3.));
 float blind=smoothstep(.48,.53,fract(room.x*1.8));
 float slat=.5+.5*sin(room.y*66.);
 vec3 inside=mix(vec3(.016,.022,.023),vec3(.21,.148,.076),id*blind*(.55+.45*slat));
 float skyline=.03+.29*grain(floor(rd.xz*14.))+.06*stain(rd.xz*75.);
 vec3 tint=mix(vec3(.038,.061,.05)*(.5+grain(rd.xy*28.)),vec3(.49,.62,.72),smoothstep(skyline-.01,skyline+.01,rd.y));
 outgoingLight=mix(inside,tint,.22+.68*pow(clamp(1.-incidence,0.0001,1.),3.))+.2*outgoingLight;
 outgoingLight*=.66+.57*stain(localUV*vec2(19.,4.));
 `)
 return wet
}

// Chest-local travel pack follows the torso during locomotion.
export function travelPack(hero){
 const chest=hero.root.getObjectByName('chest')
 const canvas=new T.MeshStandardMaterial({color:0x897153,roughness:.91})
 const leather=new T.MeshStandardMaterial({color:0x412d21,roughness:.6})
 const webbing=new T.MeshStandardMaterial({color:0x252524})
 const brass=new T.MeshStandardMaterial({color:0xe2ac60,metalness:.35,roughness:.34})
 function pad(x,y,z,w,h,d,r,mat){
 const geo=new T.BoxGeometry(w,h,d,10,12,8),p=geo.attributes.position
 const limit=new T.Vector3(w/2-r,h/2-r,d/2-r),a=new T.Vector3(),b=new T.Vector3()
 for(let i=0;i<p.count;i++){
 a.fromBufferAttribute(p,i);b.copy(a).clamp(limit.clone().negate(),limit)
 a.sub(b).setLength(r).add(b)
 p.setXYZ(i,a.x,a.y,a.z)
 }
 geo.computeVertexNormals()
 const m=new T.Mesh(geo,mat);m.position.set(x,y,z);chest.add(m)
 }
 pad(0,.023,-.171,.321,.439,.193,.068,canvas)
 pad(0,-.132,-.176,.324,.141,.193,.048,leather)
 pad(0,.126,-.238,.289,.127,.091,.04,leather)
 pad(0,-.042,-.265,.245,.208,.084,.036,webbing)
 pad(0,-.051,-.279,.232,.194,.081,.033,canvas)
 pad(0,.033,-.317,.204,.011,.01,.004,leather)
 pad(0,.134,-.285,.072,.029,.007,.003,brass)
 for(const s of [-1,1]){
 const curve=new T.CatmullRomCurve3([[.094,.165,-.187],[.126,.254,-.068],[.135,.256,.044],[.133,.114,.1],[.157,-.058,.035],[.144,-.117,-.151]].map(([x,y,z])=>new T.Vector3(x*s,y,z)))
 chest.add(new T.Mesh(new T.TubeGeometry(curve,22,.024,8),webbing))
 pad(.088*s,.044,-.3,.025,.17,.044,.009,leather)
 pad(.088*s,.071,-.321,.038,.028,.013,.006,brass)
 pad(.159*s,-.079,-.174,.057,.157,.108,.026,webbing)
 }
}
