"""Small modelling kit for the landmarks. Blender axes: x right, y into the scene (front faces -y), z up, metres."""
import bpy,math,json,os,struct,sys,numpy as np
from pathlib import Path
H=Path(__file__).resolve().parent;T=H/'tex';G=H.parents[2];OUT=G/'assets/library';S=G/'assets/maps/towns/kasaragod/buildings/textures';PH=G/'assets/textures/cc0_polyhaven'
sin,cos,pi,tau=math.sin,math.cos,math.pi,math.tau
class L:
    def __init__(s):bpy.ops.wm.read_factory_settings(use_empty=True);s.m={};s.p={};s.near=False;s.group='body';s.xf=None;s.boxes=[]
    def mat(s,n,col=None,tex=None,nor=None,rgh=None,rough=.7,metal=0,alpha=None,emit=0,ns=.6,uv=1.,two=False):
        """tex etc. are file paths; uv = metres per picture for box mapping"""
        m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree;B=N.nodes['Principled BSDF'];B.inputs['Roughness'].default_value=rough;B.inputs['Metallic'].default_value=metal
        def img(f,cs):
            t=N.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(f),check_existing=True)
            if cs:t.image.colorspace_settings.name='Non-Color'
            return t
        if col is not None:c=[((v/255)/12.92 if v/255<.04045 else ((v/255+.055)/1.055)**2.4) for v in((col>>16)&255,(col>>8)&255,col&255)];B.inputs['Base Color'].default_value=(*c,1)
        if tex:
            t=img(tex,0);N.links.new(t.outputs[0],B.inputs['Base Color'])
            if alpha=='tex':N.links.new(t.outputs[1],B.inputs['Alpha']);m.surface_render_method='DITHERED'
        if isinstance(alpha,float):B.inputs['Alpha'].default_value=alpha;m.surface_render_method='BLENDED'
        if nor:n_=N.nodes.new('ShaderNodeNormalMap');n_.inputs['Strength'].default_value=ns;N.links.new(img(nor,1).outputs[0],n_.inputs['Color']);N.links.new(n_.outputs[0],B.inputs['Normal'])
        if rgh:N.links.new(img(rgh,1).outputs[0],B.inputs['Roughness'])
        if emit:B.inputs['Emission Strength'].default_value=emit;B.inputs['Emission Color'].default_value=B.inputs['Base Color'].default_value
        m.use_backface_culling=not two;s.m[n]=(m,uv);return m
    def f(s,m,P,uv=None,smooth=None):
        if s.xf:P=[s.xf(*p) for p in P]
        if uv is None:
            a,b,c=[np.array(P[i],float) for i in(0,1,2)];n=np.abs(np.cross(b-a,c-a));k=s.m[m][1]
            if n[2]>=max(n[0],n[1])*1.2:uv=[(p[0]/k,p[1]/k) for p in P]
            else:
                h=np.cross(b-a,c-a);t=np.array([-h[1],h[0],0]);t/=(np.linalg.norm(t)+1e-9);uv=[((p[0]*t[0]+p[1]*t[1])/k,p[2]/k) for p in P]
        s.p.setdefault((s.group,m,s.near,smooth),[]).append((P,uv))
    def box(s,m,x0,x1,y0,y1,z0,z1,skip=''):
        for n,q in dict(f=[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],b=[(x1,y1,z0),(x0,y1,z0),(x0,y1,z1),(x1,y1,z1)],l=[(x0,y1,z0),(x0,y0,z0),(x0,y0,z1),(x0,y1,z1)],r=[(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)],t=[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],d=[(x0,y1,z0),(x1,y1,z0),(x1,y0,z0),(x0,y0,z0)]).items():
            if n not in skip:s.f(m,q)
    def tube(s,m,P,r,n=6,cap=True):
        P=[np.array(p,float) for p in P];R=[];u=None;nr=s.near;s.near=nr or r<.036
        for i,p in enumerate(P):
            t=P[min(i+1,len(P)-1)]-P[max(i-1,0)];t/=np.linalg.norm(t)+1e-9;u=np.cross(t,(0,0,1) if abs(t[2])<.95 else (1,0,0)) if u is None else u-t*(u@t);u/=np.linalg.norm(u);v=np.cross(t,u);R.append([tuple(p+r*(u*cos(a*tau/n)+v*sin(a*tau/n))) for a in range(n)])
        for a,b in zip(R,R[1:]):
            for i in range(n):j=(i+1)%n;s.f(m,[a[i],a[j],b[j],b[i]],smooth=40)
        if cap:s.f(m,R[0][::-1]);s.f(m,R[-1])
        s.near=nr
    def lathe(s,m,P,n=48,a0=0,a1=tau,c=(0,0),uv=None,smooth=35):
        """P [(r,z)] bottom to top seen from outside; angle 0 = front (-y), growing to the right"""
        q=lambda r,z,a:(c[0]+r*sin(a),c[1]-r*cos(a),z);l=[0]
        for (r,z),(R,Z) in zip(P,P[1:]):l.append(l[-1]+math.hypot(R-r,Z-z))
        k=uv or s.m[m][1];rm=max(r for r,_ in P)
        for i in range(n):
            A,B=a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n
            for j,((r,z),(R,Z)) in enumerate(zip(P,P[1:])):
                Q=[q(r,z,A),q(r,z,B),q(R,Z,B),q(R,Z,A)];U=[(A*rm/k,l[j]/k),(B*rm/k,l[j]/k),(B*rm/k,l[j+1]/k),(A*rm/k,l[j+1]/k)]
                if r<1e-6:Q=Q[1:];U=U[1:]
                elif R<1e-6:Q=Q[:3];U=U[:3]
                s.f(m,Q,U,smooth=smooth)
    def ring(s,m,r,z,t,n=48,a0=0,a1=tau,k=5):s.tube(m,[(r*sin(a0+(a1-a0)*i/n),-r*cos(a0+(a1-a0)*i/n),z) for i in range(n+1)],t,k,cap=abs(a1-a0)<tau-.01)
    def build(s,far=False):
        O={}
        for (g,m,near,sm),F in s.p.items():
            if far and near:continue
            O.setdefault((g,m,sm),[]).extend(F)
        obs={}
        for (g,m,sm),F in O.items():
            V={};vs=[];fs=[];uv=[]
            for P,U in F:
                I=[]
                for p in P:
                    k=tuple(round(c,4) for c in p)
                    if k not in V:V[k]=len(vs);vs.append(p)
                    I.append(V[k])
                if len(set(I))<len(I):
                    J=[(i,u) for n_,(i,u) in enumerate(zip(I,U)) if i not in I[:n_]]
                    if len(J)<3:continue
                    I=[i for i,_ in J];U=[u for _,u in J]
                fs.append(I);uv+=U
            me=bpy.data.meshes.new(g+'-'+m);me.from_pydata(vs,[],fs);me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.array(uv,'f').ravel());me.materials.append(s.m[m][0])
            me.validate();o=bpy.data.objects.new(g+'-'+m,me);bpy.context.collection.objects.link(o)
            if sm:
                me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(sm))
            obs.setdefault(g,[]).append(o)
        R=[]
        for g,o in obs.items():
            bpy.ops.object.select_all(action='DESELECT');[q.select_set(True) for q in o];bpy.context.view_layer.objects.active=o[0]
            if len(o)>1:bpy.ops.object.join()
            q=bpy.context.view_layer.objects.active;q.name=q.data.name=g;R.append(q)
        return R
    def coll(s,*b):s.boxes.append(b)
    def export(s,name,info):
        d=OUT/name;d.mkdir(parents=True,exist_ok=True);st={}
        for x in('-far',''):
            [bpy.data.objects.remove(o,do_unlink=True) for o in list(bpy.data.objects)];R=s.build(far=bool(x))
            st[x]=sum(len(p.vertices)-2 for o in R for p in o.data.polygons);pts=np.concatenate([np.array([v.co for v in o.data.vertices]) for o in R])
            vs=[];fs=[]
            for x0,x1,y0,y1,z0,z1 in s.boxes:
                o=len(vs);vs+=[(a,b,c) for a in(x0,x1) for b in(y0,y1) for c in(z0,z1)];fs+=[[o+i for i in q] for q in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))]
            me=bpy.data.meshes.new('collision');me.from_pydata(vs,[],fs);c=bpy.data.objects.new('collision',me);bpy.context.collection.objects.link(c)
            bpy.ops.export_scene.gltf(filepath=str(d/f'{name}{x}.glb'),export_format='GLB',export_image_format='AUTO',export_apply=True,export_yup=True,export_tangents=False)
            c.hide_render=True
        lo,hi=pts.min(0),pts.max(0);info.update(name=name,size_m=dict(x=round(float(hi[0]-lo[0]),2),y=round(float(hi[2]-lo[2]),2),z=round(float(hi[1]-lo[1]),2)),width_m=round(float(hi[0]-lo[0]),2),triangles=st[''],triangles_far=st['-far'],bytes={k:(d/f'{name}{x}.glb').stat().st_size for k,x in(('near',''),('-far','-far'))})
        (d/'info.json').write_text(json.dumps(info,indent=1,ensure_ascii=False));print('DONE',name,info['size_m'],st,info['bytes'])
def scene(sun=(50,35),strength=4,sky=(.55,.68,.9),ground=True):
    sc=bpy.context.scene;sc.render.engine='BLENDER_EEVEE' if sys.platform=='darwin' else 'CYCLES';sc.cycles.samples=int(os.environ.get('SAMPLES',32));sc.cycles.use_denoising=True;sc.cycles.max_bounces=5;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(*sky,1);w.node_tree.nodes['Background'].inputs[1].default_value=.9
    l=bpy.data.lights.new('sun','SUN');l.energy=strength;l.angle=.01;o=bpy.data.objects.new('sun',l);o.rotation_euler=(math.radians(90-sun[0]),0,math.radians(sun[1]));sc.collection.objects.link(o)
    if ground:
        bpy.ops.mesh.primitive_plane_add(size=600);g=bpy.context.object;m=bpy.data.materials.new('gr');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.12,.16,.06,1);g.data.materials.append(m)
def shot(path,loc,look=None,rot=None,f=1.,size=(1000,1300),roll=0,sx=0,sy=0):
    """f = focal length over the longer picture side"""
    if os.environ.get('ONLY') and Path(path).stem not in os.environ['ONLY'].split(','):return      # ONLY=door,top renders just those
    q=float(os.environ.get('SCALE',1));size=(round(size[0]*q),round(size[1]*q))
    from mathutils import Vector,Matrix
    sc=bpy.context.scene;c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);sc.collection.objects.link(o);c.sensor_fit='AUTO';c.sensor_width=36;c.lens=36*f;c.clip_end=2000;c.clip_start=.05
    if rot is not None:o.matrix_world=Matrix(rot).to_4x4();o.location=loc
    else:o.location=loc;q=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y');o.rotation_mode='QUATERNION';o.rotation_quaternion=q
    sc.camera=o;sc.render.resolution_x,sc.render.resolution_y=size;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=92;sc.render.filepath=str(path);bpy.ops.render.render(write_still=True)
