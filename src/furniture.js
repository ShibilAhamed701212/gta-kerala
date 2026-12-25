import * as T from '../vendor/three/three.module.min.js'
import {GLTFLoader} from '../vendor/three/loaders/GLTFLoader.js'
const loader=new GLTFLoader(),cache=new Map()
const files={bench:['painted_wooden_bench',1.68],chair:['plastic_monobloc_chair_01',.58],fruit:['bananas',.31],barrier:['concrete_road_barrier',2.1]}
function asset(type){
 if(!cache.has(type)){
 const [name,width]=files[type]
 cache.set(type,loader.loadAsync('assets/environment/local/'+name+'/mesh.gltf').then(({scene})=>{
 scene.updateMatrixWorld(true)
 const list=[]
 scene.traverse(o=>{if(o.isMesh)list.push(o)})
 const mesh=list.sort((a,b)=>a.geometry.attributes.position.count-b.geometry.attributes.position.count)[0]
 const geo=mesh.geometry.clone().applyMatrix4(mesh.matrixWorld)
 geo.computeBoundingBox()
 const box=geo.boundingBox,p=box.getCenter(new T.Vector3()),size=box.getSize(new T.Vector3())
 geo.translate(-p.x,-box.min.y,-p.z)
 if(size.z>size.x)geo.rotateY(Math.PI/2)
 const s=width/Math.max(size.x,size.z);geo.scale(s,s,s)
 return [geo,mesh.material]
 }))
 }
 return cache.get(type)
}
export function decorate(parent,items){
 for(const type of Object.keys(items)){
 asset(type).then(([g,m])=>{
 if(!parent.parent)return
 const entries=items[type],mesh=new T.InstancedMesh(g,m,entries.length),obj=new T.Object3D()
 entries.forEach(([p,a],i)=>{obj.position.fromArray(p);obj.rotation.y=a;obj.updateMatrix();mesh.setMatrixAt(i,obj.matrix)})
 mesh.receiveShadow=mesh.castShadow=true;parent.add(mesh)
 }).catch(e=>console.warn(type,e))
 }
}
