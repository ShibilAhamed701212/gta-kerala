"""python row.py <name> <worktree> <middle x> <scale>: take a built older building into the new row layout and compare it with its photos."""
import bpy,json,sys,math
from pathlib import Path
from mathutils import Matrix,Vector
sys.argv=[a for a in sys.argv];n,wt,mid,sc,box=sys.argv[1],Path(sys.argv[2]).resolve(),float(sys.argv[3]),float(sys.argv[4]),json.loads(sys.argv[5])
O=Path.home()/'hand/new'/n;O.mkdir(exist_ok=True);src=wt/'assets/maps/towns/kasaragod/buildings';site=wt/'pipeline/blender/reconstruct/sites'/n;q=json.loads((site/'site.json').read_text());q.setdefault('photographs',{p:{} for p in q['photos']})
signs=set(json.loads((wt/'signs.json').read_text())) if (wt/'signs.json').exists() else set()
for t in('-far',''):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(src/f'{n}{t}.glb'))
    obs=[o for o in bpy.data.objects if o.type=='MESH'];M=Matrix.Diagonal((sc,sc,sc,1))@Matrix.Translation((-mid,0,0));G={}
    for o in obs:
        o.data.transform(M@o.matrix_world);o.matrix_world=Matrix();s=any(x.type=='TEX_IMAGE' and x.image and 'sign_' in x.image.name for m in o.data.materials for x in m.node_tree.nodes);G.setdefault('signs' if s else 'building',[]).append(o)
    for k,L in G.items():
        e=bpy.data.objects.new(k,None);bpy.context.scene.collection.objects.link(e)
        for o in L:o.parent=e
    x0,x1,y0,y1,z1=box;me=bpy.data.meshes.new('collision');v=[M@Vector((x,y,z)) for z in(0,z1/1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
    me.from_pydata(v,[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);c=bpy.data.objects.new('collision',me);bpy.context.scene.collection.objects.link(c)
    m=bpy.data.materials.new('clear');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=0;m.surface_render_method='BLENDED';me.materials.append(m)
    bpy.ops.export_scene.gltf(filepath=str(O/f'{n}{t}.glb'),export_format='GLB',export_yup=True,export_image_format='JPEG',export_jpeg_quality=84)
    P=[p for o in obs for p in(o.matrix_world@Vector(c) for c in o.bound_box)];S=[max(p[i] for p in P)-min(p[i] for p in P) for i in range(3)]
    q[f'{n}{t}.glb']=dict(size_xyz=[S[0],S[1],S[2]],triangles=sum(len(p.vertices)-2 for o in obs for p in o.data.polygons));print(n+t,q[f'{n}{t}.glb'],'materials',len({m.name for o in obs for m in o.data.materials}),'low',min(p.z for p in P))
(O/'site.json').write_text(json.dumps(q,indent=1,ensure_ascii=False))
# photos
sys.path.insert(0,str(wt/'pipeline/blender/reconstruct'));import numpy as np
def rot(yaw,pitch,roll):
    cy,sy,cp,sp,cr,sr=math.cos(yaw),math.sin(yaw),math.cos(pitch),math.sin(pitch),math.cos(roll),math.sin(roll);f=np.array([sy*cp,cy*cp,sp]);r=np.array([cy,-sy,0]);u=np.cross(r,f);return cr*r+sr*u,-sr*r+cr*u,f
g=float(sys.argv[6]);s=bpy.context.scene;bpy.data.objects['collision'].hide_render=True;s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=True;s.cycles.max_bounces=5
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.72,.82,.95,1);w.node_tree.nodes['Background'].inputs[1].default_value=1.1
l=bpy.data.lights.new('sun','SUN');l.energy=3;l.angle=.02;o=bpy.data.objects.new('sun',l);o.rotation_euler=(.75,.1,-.5);s.collection.objects.link(o)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.01));m=bpy.data.materials.new('g');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.3,.27,.25,1);bpy.context.object.data.materials.append(m)
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.4;s.render.resolution_x,s.render.resolution_y=1211,908
from PIL import Image
for k,c in list(json.load(open(site/'cameras.json'))["photos"].items()):
    d=bpy.data.cameras.new(k);o=bpy.data.objects.new(k,d);s.collection.objects.link(o);c=c['camera'];r,u,f=rot(*c[3:6]);d.sensor_width=36;d.lens=c[6]/1211*36;d.clip_end=900
    p=((c[0]-mid)*sc,c[1]*sc,(c[2]-g)*sc);o.matrix_world=Matrix(((r[0],u[0],-f[0],p[0]),(r[1],u[1],-f[1],p[1]),(r[2],u[2],-f[2],p[2]),(0,0,0,1)));s.camera=o
    s.render.filepath='/tmp/'+k+'.png';bpy.ops.render.render(write_still=True);a=Image.new('RGB',(2422,908));ref=wt/'runs/kasaragod/reconstruction/refs'/(k+'.jpg')
    if ref.exists():a.paste(Image.open(ref).convert('RGB').resize((1211,908)),(0,0))
    a.paste(Image.open('/tmp/'+k+'.png').convert('RGB'),(1211,0));a.save(O/(k+'.jpg'),quality=90)
