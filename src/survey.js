import * as T from '../vendor/three/three.module.min.js'
const params=new URLSearchParams(location.search)
export const sites=await fetch('assets/maps/pilots/sites.json').then(r=>r.json())
export const current=sites.find(p=>Math.abs(p.lat-Number(params.get('lat')))<1e-7&&Math.abs(p.lon-Number(params.get('lon')))<1e-7)
export function survey(cam,hero,ground){
 const shot=current?.shots[Number(new URLSearchParams(location.search).get('shot')??-1)]
 if(!shot)return
 const [x,y,z,u,h,v]=shot
 hero.root.visible=false
 cam.position.set(x,ground(x,z)+y,z);cam.lookAt(new T.Vector3(u,ground(u,v)+h,v))
}
