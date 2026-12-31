"""Take finished rows from the library/<name> branches into the building library.

    python library_take.py <library folder> <folder with the rows> <name>=<good|fair>:<note> ...

Look at each row beside its photograph first; the mark and the note say what you saw. Copies both models, draws the
thumbnail, and updates verdicts.json and index.json. The version it replaces is kept in <library>/../replaced/<name>/.
Needs Blender as a Python module (bpy 5.3.1) and pillow."""
import json,math,shutil,sys
from pathlib import Path
import bpy
from mathutils import Vector
def thumb(glb,out,threads=0):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(glb));P=[]
    for o in bpy.data.objects:
        if o.name.startswith('collision'):o.hide_render=True
        elif o.type=='MESH':P+=[o.matrix_world@Vector(c) for c in o.bound_box]
    lo,hi=[Vector([f(p[k] for p in P) for k in range(3)]) for f in(min,max)];c=(lo+hi)/2;c.y=lo.y;s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=True
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.74,.9,1)
    l=bpy.data.lights.new('sun','SUN');l.energy=3.2;l.angle=.01;o=bpy.data.objects.new('sun',l);o.rotation_euler=(math.radians(48),0,math.radians(28));s.collection.objects.link(o)
    bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,-.01));m=bpy.data.materials.new('g');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.3,.29,.27,1);bpy.context.object.data.materials.append(m)
    d=bpy.data.cameras.new('c');d.lens=32;o=bpy.data.objects.new('c',d);s.collection.objects.link(o);W=max(hi.x-lo.x,(hi.z-lo.z)*1.5);o.location=c+Vector((W*.32,-W*1.08,W*.06));o.rotation_euler=(c-o.location).to_track_quat('-Z','Y').to_euler();s.camera=o
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.5;s.render.resolution_x,s.render.resolution_y=900,577;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=84;s.render.filepath=str(out);bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    L,S=Path(sys.argv[1]),Path(sys.argv[2]);ix=json.loads((L/'index.json').read_text());V=json.loads((L/'verdicts.json').read_text())
    for a in sys.argv[3:]:
        n,r=a.split('=',1);mark,note=r.split(':',1);assert mark in('good','fair','to re-check');d=L/n;q=json.loads((S/n/'site.json').read_text());old=L.parent/'replaced'/n
        if d.exists() and not old.exists():shutil.copytree(d,old)
        d.mkdir(exist_ok=True)
        for x in('','-far'):shutil.copy2(S/n/f'{n}{x}.glb',d/f'{n}{x}.glb')
        thumb(d/f'{n}.glb',d/'thumb.jpg');A,F=q.get(n+'.glb',{}),q.get(n+'-far.glb',{});V[n]=[mark,note]
        ix[n]=dict(title=ix.get(n,{}).get('title') or q.get('title',n),by='Astra, checked in the cloud',status=mark,note=(note+' '+str(q.get('designed',''))).strip(),size=[round(v,1) for v in A.get('size_xyz',[0,0,0])],triangles=A.get('triangles'),triangles_far=F.get('triangles'),photos='Mapillary, CC BY-SA 4.0: '+', '.join(q.get('photographs',{})),bytes=(d/f'{n}.glb').stat().st_size);(d/'info.json').write_text(json.dumps(ix[n],indent=1,ensure_ascii=False))
    (L/'verdicts.json').write_text(json.dumps(V,indent=1,ensure_ascii=False));(L/'index.json').write_text(json.dumps(ix,indent=1,ensure_ascii=False));print(len(ix),{k:sum(v['status']==k for v in ix.values()) for k in('good','fair','to re-check')})
