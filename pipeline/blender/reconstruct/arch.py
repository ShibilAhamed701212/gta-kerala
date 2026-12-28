"""Shared joinery for the photo-reconstructed buildings: solids, frames, glazing, lettering, planting, cameras, export.

There are no whole-building templates here. Each building has its own script that places every element.
Frame: x to the viewer's right, y into the building, z up, metres. Origin at the front left corner.
"""
import bpy,bmesh,json,math,sys,os,random
from pathlib import Path
from mathutils import Vector as V,Matrix
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
RUN=ROOT/'runs/kasaragod/reconstruction'
OUT=ROOT/'assets/maps/towns/kasaragod/buildings'
TEX=ROOT/'assets/textures'
FONT='/System/Library/Fonts/'
W,H=1211,908
def lin(h):
    return tuple(((c/255)/12.92 if c/255<=.04045 else ((c/255+.055)/1.055)**2.4) for c in (h>>16&255,h>>8&255,h&255))
def rot(yaw,pitch,roll):
    cy,sy,cp,sp,cr,sr=math.cos(yaw),math.sin(yaw),math.cos(pitch),math.sin(pitch),math.cos(roll),math.sin(roll)
    f=np.array([sy*cp,cy*cp,sp]);r=np.array([cy,-sy,0]);u=np.cross(r,f)
    return cr*r+sr*u,-sr*r+cr*u,f
def cameras(n):
    f=Path(__file__).parent/'sites'/n/'cameras.json'
    return json.load(open(f)) if f.exists() else json.load(open(RUN/'cameras.json'))[n]
def fontfile(f):
    """macOS system font, or on Linux the nearest installed open font. Never commit Apple's font files."""
    if os.path.exists(FONT+f):return FONT+f
    import subprocess
    n=os.path.splitext(os.path.basename(f))[0];alias={'Futura':'Jost:bold','Rockwell':'Roboto Slab:bold','Arial Black':'Archivo Black','HelveticaNeue':'Liberation Sans:bold','Helvetica':'Liberation Sans:bold','Avenir Next':'Nunito Sans:bold','Kohinoor':'Noto Sans Devanagari'}
    r=subprocess.run(['fc-match','-f','%{file}',alias.get(n,n)],capture_output=True,text=True).stdout
    print('FONT',f,'->',r);return r
class Building:
    def __init__(s,name,title,cams):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s.name,s.title=name,title;s.parts={};s.printed=set();s.low={};s.to='both';s.farskip=set();s.mats={};s.scale={};s.cams=cameras(cams)['photos'];s.far=set();s.context={'Utility pole','Overhead wires'};random.seed(7)
        bpy.context.scene.unit_settings.system='METRIC'
    # ---- materials ----
    def mat(s,k,col,rough=.6,metal=0,scan=None,uv=2.,alpha=1,emit=0,normal=.6,tint=None):
        m=bpy.data.materials.new(s.name+' '+k);m.use_nodes=True;n=m.node_tree.nodes;L=m.node_tree.links.new;p=n['Principled BSDF']
        c=(*lin(col),1);p.inputs['Base Color'].default_value=c;m.diffuse_color=c;p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
        if alpha<1:p.inputs['Alpha'].default_value=alpha;m.surface_render_method='BLENDED';m.use_backface_culling=False
        if emit:p.inputs['Emission Color'].default_value=c;p.inputs['Emission Strength'].default_value=emit
        def img(f,color):
            t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(f),check_existing=True)
            if not color:t.image.colorspace_settings.name='Non-Color'
            return t.outputs[0]
        if scan:
            d=TEX/'cc0_polyhaven'/scan
            if (d/(scan+'_diffuse_1k.jpg')).exists():a,b,r=[d/f'{scan}_{x}_1k.jpg' for x in('diffuse','nor_gl','rough')]
            else:a,b,r=[OUT/'textures'/f'{scan}_{x}.jpg' for x in('color','normal','rough')]
            o=img(a,True)
            if tint is not None:
                x=n.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;L(o,x.inputs[6]);x.inputs[7].default_value=(*lin(tint),1);o=x.outputs[2]
            L(o,p.inputs['Base Color'])
            if b.exists():q=n.new('ShaderNodeNormalMap');q.inputs[0].default_value=normal;L(img(b,False),q.inputs[1]);L(q.outputs[0],p.inputs['Normal'])
            if r.exists():L(img(r,False),p.inputs['Roughness'])
        s.mats[k]=m;s.scale[k]=uv;return m
    def sign(s,k,file,rough=.55):
        s.printed.add(k)      # a printed face always sits in front of its own board
        m=bpy.data.materials.new(s.name+' '+k);m.use_nodes=True;n=m.node_tree.nodes;t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(OUT/'textures'/file));p=n['Principled BSDF'];m.node_tree.links.new(t.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=rough;s.mats[k]=m;s.scale[k]=1
    # ---- geometry ----
    def face(s,comp,mat,pts,uv=None):
        f=([tuple(p) for p in pts],uv)
        if s.to!='far':s.parts.setdefault((comp,mat),[]).append(f)
        if s.to!='near':s.low.setdefault((comp,mat),[]).append(f)
    def box(s,comp,mat,x0,x1,y0,y1,z0,z1,skip='',M=None):
        if x1<x0:x0,x1=x1,x0
        if y1<y0:y0,y1=y1,y0
        if z1<z0:z0,z1=z1,z0
        F={'f':[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],'b':[(x1,y1,z0),(x0,y1,z0),(x0,y1,z1),(x1,y1,z1)],'l':[(x0,y1,z0),(x0,y0,z0),(x0,y0,z1),(x0,y1,z1)],'r':[(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)],'t':[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],'d':[(x0,y1,z0),(x1,y1,z0),(x1,y0,z0),(x0,y0,z0)]}
        c=min(.012,.18*min(x1-x0,y1-y0,z1-z0));s.to='far' if c>=.004 else 'both'
        for k,f in F.items():
            if k not in skip:s.face(comp,mat,[M(*p) for p in f] if M else f)
        s.to='near'
        if c>=.004:s._bevelled(comp,mat,(x0,x1,y0,y1,z0,z1),c,skip,M)
        s.to='both'
    def _bevelled(s,comp,mat,B,c,skip,M):
        """The same box with its hard edges taken off at 45 degrees wherever two of its faces meet."""
        side={'l':(0,0),'r':(0,1),'f':(1,0),'b':(1,1),'d':(2,0),'t':(2,1)};name={v:k for k,v in side.items()};on=lambda a,i:name[a,i] not in skip
        def P(face,i,j,k):
            # corner (i,j,k) of the box as it lies on one face, drawn in from every neighbouring face that exists
            q=[]
            for a,h in enumerate((i,j,k)):v=B[2*a+h];q.append(v if a==face or not on(a,h) else v+(c if h==0 else -c))
            return q
        def add(p,out):
            n=(V(p[1])-V(p[0])).cross(V(p[2])-V(p[0]))
            if n.length<1e-10:return
            if n.dot(V(out))<0:p=p[::-1]
            s.face(comp,mat,[M(*x) for x in p] if M else p)
        def corner(a,h,b,i,j):q=[0,0,0];o=[x for x in(0,1,2) if x!=a];q[a]=h;q[o[0]],q[o[1]]=i,j;return q
        for a in(0,1,2):
            for h in(0,1):
                if not on(a,h):continue
                o=[0,0,0];o[a]=1 if h else -1;add([P(a,*corner(a,h,0,i,j)) for i,j in((0,0),(1,0),(1,1),(0,1))],o)
        for a,b in((0,1),(0,2),(1,2)):
            t=3-a-b
            for h in(0,1):
                for g in(0,1):
                    if not(on(a,h) and on(b,g)):continue
                    def C(e):q=[0,0,0];q[a],q[b],q[t]=h,g,e;return q
                    o=[0,0,0];o[a]=1 if h else -1;o[b]=1 if g else -1;add([P(a,*C(0)),P(a,*C(1)),P(b,*C(1)),P(b,*C(0))],o)
        for i in(0,1):
            for j in(0,1):
                for k in(0,1):
                    if on(0,i) and on(1,j) and on(2,k):add([P(0,i,j,k),P(1,i,j,k),P(2,i,j,k)],[2*i-1,2*j-1,2*k-1])
    def prism(s,comp,mat,poly,y0,y1,back=False):
        """Extrude a polygon given in x,z (counter-clockwise as seen from the street) from y0 to y1."""
        s.face(comp,mat,[(x,y0,z) for x,z in poly])
        if back:s.face(comp,mat,[(x,y1,z) for x,z in reversed(poly)])
        for (a,b),(c,d) in zip(poly,poly[1:]+poly[:1]):s.face(comp,mat,[(a,y0,b),(a,y1,b),(c,y1,d),(c,y0,d)])
    def tube(s,comp,mat,pts,r,n=8):
        for a,b in zip(pts,pts[1:]):
            a,b=V(a),V(b);v=(b-a);
            if v.length<1e-4:continue
            v.normalize();i=v.orthogonal().normalized()*r;j=v.cross(i);R=[i*math.cos(t*2*math.pi/n)+j*math.sin(t*2*math.pi/n) for t in range(n)]
            for p,q in zip(R,R[1:]+R[:1]):s.face(comp,mat,[a+p,b+p,b+q,a+q])
    def ring(s,comp,mat,cx,cz,r,w,y0,y1,n=48,a0=0,a1=2*math.pi):
        P=[(math.cos(a0+(a1-a0)*i/n),math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)];R=r+w
        for (a,b),(c,d) in zip(P,P[1:]):
            if r<=0:s.face(comp,mat,[(cx,y0,cz),(cx+a*R,y0,cz+b*R),(cx+c*R,y0,cz+d*R)]);s.face(comp,mat,[(cx+a*R,y0,cz+b*R),(cx+c*R,y0,cz+d*R),(cx+c*R,y1,cz+d*R),(cx+a*R,y1,cz+b*R)][::-1]);continue
            s.face(comp,mat,[(cx+a*r,y0,cz+b*r),(cx+c*r,y0,cz+d*r),(cx+c*R,y0,cz+d*R),(cx+a*R,y0,cz+b*R)][::-1])
            s.face(comp,mat,[(cx+a*R,y0,cz+b*R),(cx+c*R,y0,cz+d*R),(cx+c*R,y1,cz+d*R),(cx+a*R,y1,cz+b*R)][::-1])
            s.face(comp,mat,[(cx+c*r,y0,cz+d*r),(cx+a*r,y0,cz+b*r),(cx+a*r,y1,cz+b*r),(cx+c*r,y1,cz+d*r)][::-1])
    def text(s,*a,**k):
        s.to='near';s._text(*a,**k);s.to='far';s._text(*a,flat=True,**k);s.to='both'
    def _text(s,comp,mat,body,x0,x1,z0,z1,y,depth,font,index=0,spacing=1,M=None,bold=0,flat=False):
        """Raised lettering, fitted to the measured box on the facade."""
        c=bpy.data.curves.new('t','FONT');c.body=body;c.font=bpy.data.fonts.load(fontfile(font));c.size=1;c.extrude=.5;c.space_character=spacing;c.offset=bold;c.resolution_u=0 if flat else 3
        o=bpy.data.objects.new('t',c);bpy.context.collection.objects.link(o);bpy.context.view_layer.update()
        m=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();P=[v.co.copy() for v in m.vertices];a,b=min(p.x for p in P),max(p.x for p in P);e,f=min(p.y for p in P),max(p.y for p in P)
        g=lambda p:(x0+(p.x-a)/(b-a)*(x1-x0),y-(p.z+.5)*depth,z0+(p.y-e)/(f-e)*(z1-z0))
        for q in m.polygons:
            if q.normal.z<-.9 or (flat and q.normal.z<.9):continue
            s.face(comp,mat,[(M(*g(P[i])) if M else g(P[i])) for i in q.vertices])
        o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear();bpy.data.objects.remove(o)
    def panels(s,comp,mat,xs,zs,y,t=.035,gap=.014,M=None,skip=()):
        """Metal composite cladding: separate trays with open joints."""
        for i,(a,b) in enumerate(zip(xs,xs[1:])):
            for j,(c,d) in enumerate(zip(zs,zs[1:])):
                if (i,j) not in skip:s.box(comp,mat,a+gap/2,b-gap/2,y-t,y,c+gap/2,d-gap/2,'b',M)
    def glazing(s,comp,frame,glass,x0,x1,z0,z1,y,nx,rails=(),fw=.06,fd=.1,M=None,sub=None):
        """One frame, real mullions and transoms, and a separate pane in every opening."""
        for a,b,c,d in((x0,x1,z0,z0+fw),(x0,x1,z1-fw,z1),(x0,x0+fw,z0+fw,z1-fw),(x1-fw,x1,z0+fw,z1-fw)):s.box(comp,frame,a,b,y,y+fd,c,d,'',M)
        X=[x0+(x1-x0)*i/nx for i in range(nx+1)] if isinstance(nx,int) else [x0,*nx,x1];Z=[z0,*rails,z1]
        for x in X[1:-1]:s.box(comp,frame,x-fw*.42,x+fw*.42,y+.01,y+fd-.01,z0+fw,z1-fw,'td',M)
        for z in Z[1:-1]:s.box(comp,frame,x0+fw,x1-fw,y+.012,y+fd-.012,z-fw*.42,z+fw*.42,'lr',M)
        for i in range(len(X)-1):
            for j in range(len(Z)-1):
                q=[(X[i]+.03,y+fd*.5,Z[j]+.03),(X[i+1]-.03,y+fd*.5,Z[j]+.03),(X[i+1]-.03,y+fd*.5,Z[j+1]-.03),(X[i]+.03,y+fd*.5,Z[j+1]-.03)];s.face(comp+' panes',glass,[M(*p) for p in q] if M else q)
    def pole(s,x,y,z0,z1,top=None,green=False):
        """Electricity pole and its lines, for the photograph match only. The game strings its own along the whole street."""
        if 'poleconc' not in s.mats:s.mat('poleconc',0x8d877b,.9);s.mat('polegreen',0x4f8a6e,.8);s.mat('polewood',0x4a3b2f,.85);s.mat('linewire',0x1a1a1b,.7)
        t=top or (x,y);c='Utility pole';s.tube(c,'poleconc',[(x,y,z0),(t[0],t[1],z1)],.11,16)
        if green:s.tube(c,'polegreen',[(x,y,z0),(x+(t[0]-x)*.3,y,z0+(z1-z0)*.3)],.116,16)
        for d in(.35,.95):s.box(c,'polewood',t[0]-.07,t[0]+.07,t[1]-.75,t[1]+.75,z1-d,z1-d+.09)
        for o,d in((-.65,.3),(0,.3),(.65,.3),(-.5,.9),(.5,.9)):
            for a,b in((-30,0),(0,30)):P=[(t[0]+a+(b-a)*i/10,t[1]+o,z1-d+.05-.5*math.sin(i*math.pi/10)) for i in range(11)];s.tube('Overhead wires','linewire',P,.011,4)
    def distant(s,comp,mat,x0,x1,y0,y1,z0,z1):
        """A plain box that stands in for fine detail in the distant version only."""
        for k,p in {'f':[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],'r':[(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)],'l':[(x0,y1,z0),(x0,y0,z0),(x0,y0,z1),(x0,y1,z1)],'t':[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]}.items():s.low.setdefault((comp,mat),[]).append((p,None))
    def shrub(s,comp,mats,x0,x1,y0,y1,z,h,n):
        for i in range(n):
            x,y=random.uniform(x0,x1),random.uniform(y0,y1);t=z+h*random.uniform(.15,1)*(1-.25*abs((x-x0)/(x1-x0)*2-1)**4);a,b=random.uniform(0,6.28),random.uniform(-.5,1);l,w=random.uniform(.09,.17),random.uniform(.03,.055)
            d=V((math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)))*l;e=V((-math.sin(a),math.cos(a),.2))*w;c=V((x,y,t));s.face(comp,mats[i%len(mats)],[c-d*.5,c+e,c+d,c-e])
    # ---- output ----
    def _mesh(s,items,name,mat,col):
        # Each material sits a fraction of a millimetre to a few millimetres proud of the last, so touching surfaces never flicker
        vs,fs,us=[],[],[];sc=s.scale[mat];lift=0 if mat=='seam' else .011 if mat in s.printed else (list(s.mats).index(mat)*5%9)*.0009
        for P,uv in items:
            n=(V(P[1])-V(P[0])).cross(V(P[2])-V(P[0]))
            if n.length>1e-9:n=n.normalized()*lift;P=[(p[0]+n.x,p[1]+n.y,p[2]+n.z) for p in P]
            i=len(vs);vs+=P;fs.append(tuple(range(i,i+len(P))))
            if uv:us+=uv;continue
            n=(V(P[1])-V(P[0])).cross(V(P[2])-V(P[0]));
            if abs(n.z)>=max(abs(n.x),abs(n.y)):us+=[(p[0]/sc,p[1]/sc) for p in P]
            elif abs(n.x)>abs(n.y):us+=[(p[1]/sc,p[2]/sc) for p in P]
            else:us+=[(p[0]/sc,p[2]/sc) for p in P]
        m=bpy.data.meshes.new(name);m.from_pydata(vs,[],fs);m.materials.append(s.mats[mat]);u=m.uv_layers.new(name='UVMap');u.data.foreach_set('uv',[c for q in us for c in q]);m.validate();m.update()
        o=bpy.data.objects.new(name,m);col.objects.link(o);return o
    def finish(s,ground,render=True,context=None):
        """Create named collections, save the source .blend, export near and far GLBs, render every matched camera."""
        S=bpy.context.scene;root=bpy.data.collections.new(s.title);S.collection.children.link(root);cols={};objs=[]
        for (comp,mat),items in s.parts.items():
            if comp not in cols:cols[comp]=bpy.data.collections.new(s.title+' • '+comp);root.children.link(cols[comp])
            o=s._mesh(items,f'{s.name} • {comp} • {mat}',mat,cols[comp]);o['component']=comp;objs.append(o)
        OUT.mkdir(parents=True,exist_ok=True);tris=lambda L:sum(len(p.vertices)-2 for o in L for p in o.data.polygons)
        S['reference']='Mapillary, CC BY-SA 4.0. See runs/kasaragod/reconstruction/refs/CREDITS.md. Dimensions solved from the photograph and scaled to the OpenStreetMap footprint.'
        for k,c in s.cams.items():
            d=bpy.data.cameras.new(k);o=bpy.data.objects.new(k,d);S.collection.objects.link(o);q=c['camera'];r,u,f=rot(*q[3:6]);d.sensor_width=36;d.sensor_fit='HORIZONTAL';d.lens=q[6]/W*36;d.clip_end=900
            o.matrix_world=Matrix(((r[0],u[0],-f[0],q[0]),(r[1],u[1],-f[1],q[1]),(r[2],u[2],-f[2],q[2]),(0,0,0,1)))
            ref=RUN/'refs'/(k+'.jpg')
            if ref.exists():d.show_background_images=True;b=d.background_images.new();b.image=bpy.data.images.load(str(ref));b.alpha=.5
        S.render.resolution_x,S.render.resolution_y=W,H
        def export(L,path):
            bpy.ops.object.select_all(action='DESELECT');old=[]
            for o in L:o.select_set(True);old.append(o.matrix_world.copy());o.matrix_world=Matrix.Translation((0,0,-ground))@o.matrix_world
            bpy.ops.export_scene.gltf(filepath=str(path),use_selection=True,export_format='GLB',export_cameras=False,export_lights=False,export_yup=True,export_image_format='JPEG',export_jpeg_quality=82,export_apply=True)
            for o,m in zip(L,old):o.matrix_world=m
        # Merge by material for the game, so each building costs few draw calls
        def merged(filt,tag):
            by={}
            for (comp,mat),items in (s.low if tag=='far' else s.parts).items():
                if filt(comp) and not(tag=='far' and ((comp,mat) in s.farskip or (comp,'*') in s.farskip)):by.setdefault(mat,[]).extend(items)
            c=bpy.data.collections.new(tag);S.collection.children.link(c)
            # Plain opaque paints share a few materials coloured per face, so a building with dozens of colours stays cheap to draw
            plain={}
            for k in list(by):
                n=s.mats[k].node_tree.nodes;p=n['Principled BSDF'].inputs
                if any(x.type=='TEX_IMAGE' for x in n) or p['Alpha'].default_value<1 or p['Emission Strength'].default_value>0 or k in('pave','drain','kerbstone'):continue
                me,ro=p['Metallic'].default_value,p['Roughness'].default_value;plain.setdefault('metal' if me>=.5 else 'satin' if ro<.6 else 'matte',[]).append(k)
            L=[s._mesh(v,f'{s.name}_{tag}_{k}',k,c) for k,v in by.items() if not any(k in g for g in plain.values())]
            for g,ks in plain.items():
                if len(ks)==1:L.append(s._mesh(by[ks[0]],f'{s.name}_{tag}_{ks[0]}',ks[0],c));continue
                name=s.name+' paint '+g;m=bpy.data.materials.get(name)
                if not m:
                    m=bpy.data.materials.new(name);m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'].inputs;q['Roughness'].default_value,q['Metallic'].default_value=dict(metal=(.35,.7),satin=(.48,.05),matte=(.8,0))[g]
                    v=m.node_tree.nodes.new('ShaderNodeVertexColor');v.layer_name='Paint';m.node_tree.links.new(v.outputs[0],q['Base Color'])
                O=[]
                for k in ks:
                    o=s._mesh(by[k],f'{s.name}_{tag}_{k}',k,c);u=o.data;t=u.color_attributes.new('Paint','BYTE_COLOR','CORNER');t.data.foreach_set('color',list(s.mats[k].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value)*len(u.loops));u.color_attributes.active_color=t;u.materials[0]=m;O.append(o)
                bpy.ops.object.select_all(action='DESELECT')
                for o in O:o.select_set(True)
                bpy.context.view_layer.objects.active=O[0];bpy.ops.object.join();O[0].name=f'{s.name}_{tag}_paint_{g}';L.append(O[0])
            return c,L
        c1,L1=merged(lambda c:c not in s.context,'near');c2,L2=merged(lambda c:c in s.far,'far');export(L1,OUT/(s.name+'.glb'));export(L2,OUT/(s.name+'-far.glb'));info=dict(near_tris=tris(L1),far_tris=tris(L2),materials=len(L1))
        for c in (c1,c2):
            for o in list(c.objects):bpy.data.objects.remove(o)
            bpy.data.collections.remove(c)
        # Neutral daylight for checking
        w=bpy.data.worlds.new('Sky');S.world=w;w.use_nodes=True;n=w.node_tree.nodes;e=n.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(str(TEX/'hdri/daylight_cloudy_2k.hdr'));hs=n.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.3;w.node_tree.links.new(e.outputs[0],hs.inputs['Color']);w.node_tree.links.new(hs.outputs[0],n['Background'].inputs[0]);n['Background'].inputs[1].default_value=1.0
        l=bpy.data.lights.new('Sun','SUN');l.energy=1.6;l.angle=.05;lo=bpy.data.objects.new('Sun',l);S.collection.objects.link(lo);lo.rotation_euler=(.75,.1,-.5)
        S.render.engine='BLENDER_EEVEE';S.render.film_transparent=True;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.45;S.eevee.taa_render_samples=48
        # KSD_ENGINE=cycles renders on the processor, for machines with no graphics card
        if os.environ.get('KSD_ENGINE')=='cycles':S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=int(os.environ.get('KSD_SAMPLES','32'));S.cycles.use_denoising=True;S.cycles.max_bounces=5
        try:S.eevee.use_raytracing=True
        except Exception:pass
        S.camera=bpy.data.objects[next(iter(s.cams))];bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(s.name+'.blend')),compress=True)
        if render:
            ctx=[cols[c] for c in s.context if c in cols]
            for k in s.cams:
                for tag,hide in (('',True),('-context',False)):
                    for c in ctx:c.hide_render=hide
                    S.camera=bpy.data.objects[k];S.render.filepath=str(RUN/'renders'/(k+tag+'.png'));bpy.ops.render.render(write_still=True)
        np.savez_compressed(RUN/(s.name+'-points.npz'),**{f'{c}|{m}':np.array([p for P,_ in it for p in P],np.float32) for (c,m),it in s.parts.items()})
        json.dump(dict(info,components=sorted(cols),ground=ground),open(RUN/(s.name+'-build.json'),'w'),indent=1);print('BUILT',s.name,info)
