# Il becco della gazza, modellato in Blender come pezzo a parte: due mandibole col colmo ricurvo e la punta che sporge, taglio della bocca, setole sulle narici.
# blender -b -P becco.py -- web/src/gazza_becco.js [prova.png]      misure sul dipinto di fianco (x in avanti cala, y in giu' cresce), come in gazza_corpo.js
import bpy, sys, math, json, re, random, os
from mathutils import Vector
ar=sys.argv[sys.argv.index('--')+1:]; WEB=os.path.dirname(os.path.dirname(os.path.abspath(ar[0]))); PX,PY,OX,OY=.000432,.000385,335,300
def P3(x,y,w=0): return Vector((w*PX,(OY-y)*PY,(OX-x)*PX))
def curva(T,x):      # Catmull-Rom monotona in x decrescente
    T=sorted(T); n=len(T)
    for i in range(n-1):
        if x<=T[i+1][0] or i==n-2:
            t=min(1,max(0,(x-T[i][0])/(T[i+1][0]-T[i][0]))); a,b,c,d=(T[max(0,min(n-1,j))][1] for j in (i-1,i,i+1,i+2)); return .5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)
SOPRA=[(26,143),(29,137.8),(38,128.5),(53,118.5),(70,110.5),(95,106),(120,103),(150,102)]
TAGLIO=[(26,143.6),(32,141.5),(40,139.6),(70,137.6),(100,137.2),(130,138.8),(158,142)]
SOTTO=[(33,142.4),(41,146.2),(52,150.2),(78,152.6),(104,153.4),(130,155),(158,158)]
LARGO=[(26,.7),(32,3.1),(46,6.6),(70,11.2),(100,16),(130,21),(158,24)]
def pezzo(su):
    X0=26 if su else 33; N=22; K=14; v=[]; f=[]; col=[]
    for i in range(N+1):
        s=i/N; x=X0+(156-X0)*s**1.25; w=curva(LARGO,x)*(1 if su else .90); c=curva(TAGLIO,x); e=curva(SOPRA if su else SOTTO,x)
        for k in range(K+1):
            a=math.pi*k/K; co,se=math.cos(a),math.sin(a)
            z=w*math.copysign(abs(co)**(.86 if su else .74),co); y=c+(e-c)*(se**(1.02 if su else .8)); v.append(P3(x,y,z)); col.append(.0 if k in(0,K) else 1.)
        v.append(P3(x,c+(1.2 if su else -1.2)*0,0)); col.append(0.)
    R=K+2
    for i in range(N):
        for k in range(R):
            a,b=i*R+k,i*R+(k+1)%R; f.append((a,b,b+R,a+R))
    f.append(tuple(range(R))); return v,f,col
def setole():
    random.seed(7); v=[]; f=[]; col=[]
    for e in (-1,1):
        for q in range(46):
            r=random.random(); a=random.random(); x=128+10*r; w=curva(LARGO,x); an=.12+1.30*a; c=curva(TAGLIO,x); t=curva(SOPRA,x)
            b=P3(x,c+(t-c)*math.sin(an)**1.02-1.2,e*(w*math.cos(an)**.86+1.0)); L=22+22*random.random(); d=P3(x-L,c+(t-c)*math.sin(an)*(.96-.05*r)+3.5*random.random(),e*(curva(LARGO,x-L)*math.cos(an)**.86+1.6)); m=(b+d)/2+Vector((e*.0007*math.cos(an),.0007*math.sin(an),0)); u=Vector((0,1,0)).cross(d-b).normalized()*.00062+Vector((0,.00035,0)); j=len(v)
            v+=[b-u,b+u,m-u*.75,m+u*.75,d]; col+=[.5]*5; f+=[(j,j+1,j+3,j+2),(j+2,j+3,j+4)]
    return v,f,col
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; out={}
def mat(n,c,r):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; return m
def ogg(n,v,f,m,liscia=True):
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); me.validate(); o=bpy.data.objects.new(n,me); S.collection.objects.link(o); me.materials.append(m)
    for p in me.polygons: p.use_smooth=liscia
    return o
corno=mat('corno',(.018,.018,.020),.34); pelo=mat('pelo',(.006,.006,.007),.7)
for n,(v,f,c) in {'su':pezzo(True),'giu':pezzo(False),'setole':setole()}.items():
    o=ogg(n,v,f,pelo if n=='setole' else corno)
    if n!='setole':
        bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False)
    me=o.data; me.calc_loop_triangles(); out[n]={'p':[round(x*1e5) for q in me.vertices for x in q.co],'i':[k for t in me.loop_triangles for k in t.vertices]}
open(ar[0],'w').write('// generato da generatore/gazza/becco.py (Blender): centesimi di millimetro\nexport const BECCO='+json.dumps(out,separators=(',',':'))+';\n')
if len(ar)>1:   # prova: il corpo tornito coi suoi anelli, col dipinto, e il becco davanti
    js=open(WEB+'/src/gazza_corpo.js').read(); A=json.loads(re.search(r'const A=(\[\[.*?\]\]);',js).group(1).replace('[.','[0.').replace(',.',',0.')); v=[]; f=[]; uv=[]; SS=24
    for i,(x,y,x1,y1,w) in enumerate(A):
        for k in range(SS+1):
            a=k/SS*2*math.pi; c=math.cos(a); px=(x+x1)/2+(x-x1)/2*c; py=(y+y1)/2+(y-y1)/2*c; v.append(P3(px,py,w*math.sin(a)*(1-.1*c))); uv.append((px/700,1-py/500))
            if i<len(A)-1 and k<SS: j=i*(SS+1)+k; f.append((j,j+1,j+SS+2,j+SS+1))
    mt=mat('penne',(1,1,1),.7); im=mt.node_tree.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(WEB+'/tex/gazza_posata.webp'); mt.node_tree.links.new(im.outputs[0],mt.node_tree.nodes['Principled BSDF'].inputs['Base Color']); o=ogg('corpo',v,f,mt); l=o.data.uv_layers.new()
    for q in o.data.loops: l.data[q.index].uv=uv[q.vertex_index]
    m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=2
    oc=mat('occhio',(.012,.005,.002),.05)
    for e in(-1,1): bpy.ops.mesh.primitive_uv_sphere_add(radius=.0050,location=P3(180,116,e*32)); bpy.context.object.data.materials.append(oc); bpy.ops.object.shade_smooth()
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.62,.72,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
    su=bpy.data.lights.new('s','SUN'); su.energy=3; su.angle=.03; so=bpy.data.objects.new('s',su); S.collection.objects.link(so); so.rotation_euler=Vector((.5,.9,.6)).to_track_quat('Z','Y').to_euler()
    S.render.engine='CYCLES'; S.cycles.samples=24; S.cycles.use_denoising=False; S.render.resolution_x=640; S.render.resolution_y=480; S.view_settings.view_transform='AgX'
    cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; cam.lens=85; cam.clip_start=.01; c0=P3(150,140)
    for i,d in enumerate([(1,0,0),(.75,.12,.75),(.12,.10,1),(.6,.55,.5)]):
        d=Vector(d).normalized(); co.location=c0+d*.34; z=d; xa=Vector((0,1,0)).cross(z).normalized(); ya=z.cross(xa); from mathutils import Matrix; co.rotation_euler=Matrix((xa,ya,z)).transposed().to_euler(); S.render.filepath=ar[1].replace('.png',f'_{i}.png'); bpy.ops.render.render(write_still=True)
