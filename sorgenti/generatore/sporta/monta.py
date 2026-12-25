import bpy,numpy as np,math
from mathutils import Vector
A=np.load('vuota.npz'); B=np.load('piena.npz'); D=np.load('corpo.npz'); P,T=D['P'],D['T']; C0,n,t=A['C0'],A['n'],A['t']; up=np.array([0,1.,0]); LA,NU,NF,NB,NT,NL=float(A['LA']),*[int(A[k]) for k in('NU','NF','NB','NT','NL')]; G,GS=A['G'],A['GS']; R=len(G); rl=R-1-NL
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; gb=lambda p:Vector((p[0],-p[2],p[1])); cuoio=lambda a,b:(.02+.58*a,.02+.20*b)
mt=bpy.data.materials.new('sporta'); mt.use_nodes=True; N=mt.node_tree; bs=[x for x in N.nodes if x.type=='BSDF_PRINCIPLED'][0]; mt.use_backface_culling=False
def tex(f,dati): x=N.nodes.new('ShaderNodeTexImage'); x.image=bpy.data.images.load(bpy.path.abspath('//')+f if 0 else __import__('os').path.abspath(f)); x.image.colorspace_settings.name='Non-Color' if dati else 'sRGB'; return x
N.links.new(tex('colore.jpg',0).outputs[0],bs.inputs['Base Color']); nm=N.nodes.new('ShaderNodeNormalMap'); N.links.new(tex('normali.jpg',1).outputs[0],nm.inputs['Color']); N.links.new(nm.outputs[0],bs.inputs['Normal']); sp=N.nodes.new('ShaderNodeSeparateColor'); N.links.new(tex('arm.jpg',1).outputs[0],sp.inputs[0]); N.links.new(sp.outputs['Green'],bs.inputs['Roughness']); N.links.new(sp.outputs['Blue'],bs.inputs['Metallic'])
class M:
    def __init__(s): s.v=[]; s.w=[]; s.f=[]; s.u=[]
    def add(s,v,w,f,u): o=len(s.v); s.v+=list(v); s.w+=list(w); s.f+=[tuple(int(i)+o for i in q) for q in f]; s.u+=u
    def fai(s,nome,forma=True):
        me=bpy.data.meshes.new(nome); me.from_pydata([gb(p) for p in s.v],[],s.f); ob=bpy.data.objects.new(nome,me); sc.collection.objects.link(ob); uv=me.uv_layers.new(name='UVMap')
        for p,u in zip(me.polygons,s.u):
            p.use_smooth=True
            for l,q in zip(p.loop_indices,u): uv.data[l].uv=q
        me.materials.append(mt)
        if forma: ob.shape_key_add(name='Basis'); k=ob.shape_key_add(name='piena'); [setattr(k.data[i],'co',gb(p)) for i,p in enumerate(s.w)]
        return ob
def anello(m,c,asse,r,s,a,b,zona,na=14,nb=6,c2=None):
    asse=asse/np.linalg.norm(asse); e=np.cross(asse,up); e=e/np.linalg.norm(e) if np.linalg.norm(e)>.1 else t; g=np.cross(asse,e); rel=[]
    for i in range(na):
        x=2*math.pi*i/na; d=e*math.cos(x)+g*math.sin(x)
        for j in range(nb): y=2*math.pi*j/nb; rel.append(d*(r+s*math.cos(y))+asse*s*math.sin(y))
    f=[(i*nb+j,((i+1)%na)*nb+j,((i+1)%na)*nb+(j+1)%nb,i*nb+(j+1)%nb) for i in range(na) for j in range(nb)]; u=[[(zona[0]+.1*(i+a)/na,zona[1]+.1*(j+b)/nb) for a,b in((0,0),(1,0),(1,1),(0,1))] for i in range(na) for j in range(nb)]
    m.add([c+q for q in rel],[(c if c2 is None else c2)+q for q in rel],f,u)
def bastone(m,c,c2,ax,r,l,zona,na=9):
    e=n-ax*(n@ax); e/=np.linalg.norm(e); g=np.cross(ax,e); prof=[(-.5,.25),(-.47,.75),(-.3,1),(-.06,.95),(0,.78),(.06,.95),(.3,1),(.47,.75),(.5,.25)]; rel=[ax*l*a+(e*math.cos(2*math.pi*i/na)+g*math.sin(2*math.pi*i/na))*r*k for a,k in prof for i in range(na)]; q=len(prof)
    f=[(j*na+i,(j+1)*na+i,(j+1)*na+(i+1)%na,j*na+(i+1)%na) for j in range(q-1) for i in range(na)]+[tuple(range(na)),tuple(range((q-1)*na,q*na))[::-1]]; u=[[(zona[0]+.03*(i+b)/na,zona[1]+.15*(j+a)/q) for a,b in((0,0),(1,0),(1,1),(0,1))] for j in range(q-1) for i in range(na)]+[[(zona[0],zona[1])]*na]*2; m.add([c+x for x in rel],[c2+x for x in rel],f,u)
def ferramenta(m,na,nb):
    for s in(1,-1): anello(m,C0+t*s*.142+up*.010+n*.004,n,.0135,.0022,0,0,(.65,.05),na,nb)
    i=G[rl+13,NU//2]; bastone(m,A['V'][i]+n*.009,B['V'][i]+n*.009,t,.0065,.048,(.86,.05),7 if na<12 else 10)
sacca=M(); sacca.add(A['V'],B['V'],[[i for i in f if i>=0] for f in A['F']],[[tuple(x) for x in u][:sum(f>=0)] for u,f in zip(A['U'],A['F'])]); ferramenta(sacca,16,7); so=sacca.fai('sacca')
# versione per la distanza: un punto su due
m=M(); ids={}; nv=[]; 
def I(i):
    if i not in ids: ids[i]=len(nv); nv.append(i)
    return ids[i]
f=[]; u=[]; uv=lambda c,r:(.19+.595*c/NU,.27+.71*(1-r/(R-1)))
for r in range(0,R-1,2):
    for c in range(0,NU,2):
        f.append((I(G[r,c]),I(G[r,c+2]),I(G[r+2,c+2]),I(G[r+2,c]))); u.append([uv(c,r),uv(c+2,r),uv(c+2,r+2),uv(c,r+2)] if r<R-3 else [cuoio(c/NU,0),cuoio((c+2)/NU,0),cuoio((c+2)/NU,.6),cuoio(c/NU,.6)])
bk=NF+NB
for k,c in((0,0),(1,NU)):
    for i in range(0,NF,2):
        for a in(0,1):
            q=(G[i,c],G[i+2,c],GS[k][i+2],GS[k][i]) if a==0 else (GS[k][i],GS[k][i+2],G[bk+NF-i-2,c],G[bk+NF-i,c]); q=q if k==0 else q[::-1]; f.append(tuple(I(x) for x in q)); u.append([(.03,.3+.03*i),(.03,.36+.03*i),(.09,.36+.03*i),(.09,.3+.03*i)])
m.add([A['V'][i] for i in nv],[B['V'][i] for i in nv],f,u); ferramenta(m,8,4); mo=m.fai('sacca_media')
# ---- tracolla: tesa come una corda attorno al busto, dalla spalla destra ai due anelli
a0,a1=C0+t*.142+up*.024+n*.004,C0-t*.142+up*.024+n*.004; Sp=np.array([-.105,1.5,.015]); nn=np.cross(a0-Sp,a1-Sp); nn/=np.linalg.norm(nn); e1=a0-a1; e1/=np.linalg.norm(e1); e2=np.cross(nn,e1); e2=e2 if e2@(Sp-a0)>0 else -e2
q=P[T&(abs((P-Sp)@nn)<.024)]; q2=np.stack([(q-a0)@e1,(q-a0)@e2],1); q2=q2[q2[:,1]>.0]; pts=sorted(map(tuple,np.vstack([q2,[[0,0]],[[(a1-a0)@e1,0]]])))
def mezzo(p):
    h=[]
    for x in p:
        while len(h)>1 and (h[-1][0]-h[-2][0])*(x[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(x[0]-h[-2][0])<=0: h.pop()
        h.append(x)
    return h
hull=mezzo(pts)[:-1]+mezzo(pts[::-1])[:-1]; k0=min(range(len(hull)),key=lambda i:hull[i][0]**2+hull[i][1]**2); hull=hull[k0:]+hull[:k0]; e=(a1-a0)@e1; k1=min(range(len(hull)),key=lambda i:(hull[i][0]-e)**2+hull[i][1]**2); via1=hull[:k1+1]; via2=[hull[0]]+hull[k1:][::-1]; via=max((via1,via2),key=lambda v:sum(math.dist(a,b) for a,b in zip(v,v[1:]))); via=np.array(via)
s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(via,axis=0),axis=1))]); NS=84; x=np.linspace(0,s[-1],NS+1); L2=np.stack([np.interp(x,s,via[:,i]) for i in(0,1)],1)
for _ in range(3): L2[1:-1]=(L2[:-2]+2*L2[1:-1]+L2[2:])/4
tg=np.gradient(L2,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]; no=np.stack([tg[:,1],-tg[:,0]],1); cen=L2.mean(0); no*=np.sign(((L2-cen)*no).sum(1))[:,None]; print('tracolla lunga',s[-1],'punti',len(via))
v=[];f=[];u=[]; la,sp=.019,.0035
for i in range(NS+1):
    fine=min(i,NS-i)/6; w=la*(.45+.55*min(1,fine)); off=.0055*min(1,fine); c=a0+e1*L2[i,0]+e2*L2[i,1]+(e1*no[i,0]+e2*no[i,1])*off; nr=e1*no[i,0]+e2*no[i,1]
    v+=[c-nn*w,c-nn*w*.93+nr*sp,c+nn*w*.93+nr*sp,c+nn*w]
    if i<NS:
        for j in range(3): f.append((i*4+j,i*4+j+1,i*4+j+5,i*4+j+4)); z=lambda i:abs(((i/NS*3.2)%2)-1); yy=[.02,.1,.9,.98]; u.append([cuoio(z(i),yy[j]),cuoio(z(i),yy[j+1]),cuoio(z(i+1),yy[j+1]),cuoio(z(i+1),yy[j])])
        f.append((i*4+3,i*4,i*4+4,i*4+7)); u.append([cuoio(z(i),.95),cuoio(z(i),.05),cuoio(z(i+1),.05),cuoio(z(i+1),.95)])
m=M(); m.add(v,v,f,u); tr=m.fai('tracolla',False)
vu=bpy.data.objects.new('attacchi',None); sc.collection.objects.link(vu); vu['punti']=[float(x) for x in [*a0,*a1,*n]]
# facce verso fuori
import bmesh
for o in(tr,):
    b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free()
for o in (so,mo,tr): print(o.name,sum(len(p.vertices)-2 for p in o.data.polygons),'triangoli')
bpy.ops.export_scene.gltf(filepath='sporta.glb',export_format='GLB',export_extras=True,export_morph=True,export_morph_normal=True,export_tangents=False,export_image_format='WEBP',export_image_quality=88,export_yup=True)
# ---- viste di prova col corpo
me=bpy.data.meshes.new('corpo'); me.from_pydata([gb(p) for p in P],[],[tuple(map(int,x)) for x in D['F']]); bo=bpy.data.objects.new('corpo',me); sc.collection.objects.link(bo); g=bpy.data.materials.new('g'); g.diffuse_color=(.25,.3,.35,1); g.use_nodes=True; [x for x in g.node_tree.nodes if x.type=='BSDF_PRINCIPLED'][0].inputs['Base Color'].default_value=(.10,.13,.17,1); me.materials.append(g); [setattr(p,'use_smooth',True) for p in me.polygons]
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.62,.7,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7
su=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); su.data.energy=3.2; su.rotation_euler=(.75,.35,2.2); sc.collection.objects.link(su); cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=60; mo.hide_render=True
sc.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in type(sc.render).bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'; sc.render.resolution_x=sc.render.resolution_y=640; sc.view_settings.view_transform='AgX'
for k in(0,1):
    so.data.shape_keys.key_blocks['piena'].value=k
    for nome,pos,mira in(('dietro',(1.3,1.35,-2.0),(.02,1.1,0)),('davanti',(.9,1.3,2.2),(0,1.15,0)),('vicino',(.95,1.0,-.75),(.14,.87,-.1))):
        cam.location=gb(np.array(pos)); cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=(gb(np.array(mira))-cam.location).to_track_quat('-Z','Y'); sc.render.filepath=__import__('os').path.abspath(f'v_{nome}_{k}.png'); bpy.ops.render.render(write_still=True)
