# funzioni comuni ai passi di Caterina: ossa e cinematica inversa (da attore.py), pose, griglie, prove in colore piatto
import sys,os,time; QUI=os.path.dirname(os.path.abspath(__file__)); _av=sys.argv; _ar=_av[_av.index('--')+1:]
sys.argv=['x','--',_ar[0]+'/lav','x']; _t=open(QUI+'/../sorgenti/generatore/scene/attore.py').read(); exec(_t[:_t.index('# ---------------------------------------------------------------- pelle')]); leggi_chiavi=leggi; sys.argv=_av      # ossa, cinematica inversa, mani: le stesse delle scene recitate
exec(open(QUI+'/testa.py').read()); from mathutils import Matrix,Quaternion,Euler; from mathutils.bvhtree import BVHTree; from mathutils.kdtree import KDTree; rip=[Vector(v) for v in RIP]
e3=lambda x,y,z:Euler((x,y,z),'XYZ').to_quaternion()
def seduta(k=1.):      # k: 0 in piedi, 1 seduta. Il ginocchio destro, quello malandato, sta piu' disteso
    P=Posa([Quaternion() for _ in range(NB)],rip[IX['pelvis']]); a=rip[IX['pelvis']]; m=lambda u,v:Vector(u).lerp(Vector(v),k); P.p=m(a,(0,.575,-.06)); P.ruota('spine_01',e3(.10*k,0,0)); P.ruota('spine_02',e3(.08*k,0,0)); P.ruota('spine_03',e3(.06*k,0,0)); P.ruota('neck_01',e3(-.06*k,0,0)); P.ruota('head',e3(-.10*k,0,0))
    for l,g,T in (('l',1,(.150,.075,.300)),('r',-1,(-.175,.075,.460))):
        c=m(rip[IX['foot_'+l]],T); c.y+=.10*math.sin(math.pi*k)*0; P.arto('thigh_'+l,'calf_'+l,'foot_'+l,c,Vector((g*.22,.5,1))); P.ruota('foot_'+l,(Quaternion((0,1,0),g*.22*k)@Quaternion((1,0,0),(-.10 if l=='r' else 0)*k))@P.D[IX['foot_'+l]].inverted())
    for l,g,T,di,pa in (('l',1,(.165,.612,.200),(-.30,-.10,.95),(.05,-1,-.10)),('r',-1,(-.165,.618,.220),(.12,-.16,.97),(-.05,-1,-.14))):
        if k>0: P.arto('upperarm_'+l,'lowerarm_'+l,'hand_'+l,m(rip[IX['hand_'+l]],T),Vector((g*1.0,-.55,-.75))); f,n=riposo(l); mano(P,l,f.normalized().lerp(Vector(di).normalized(),k),n.normalized().lerp(Vector(pa).normalized(),k)); 
    if k>=1: [dita(P,l,(.16,.19,.23,.28),.18,-1.1) for l in "lr"]
    return P
def mat4(P):      # per ogni osso: rotazione e spostamento dalla posizione di riposo
    J=P.giunti(); R=np.array([np.array(q.to_matrix()) for q in P.D]); t=np.array([np.array(J[i])-R[i]@np.array(rip[i]) for i in range(NB)]); return R,t
def lbs(X,D,P): R,t=mat4(P); return np.einsum('nj,jab,nb->na',D,R,X)+D@t
def pesi(o):
    n=len(o.data.vertices); D=np.zeros((n,NB)); nomi={g.index:IX[g.name] for g in o.vertex_groups if g.name in IX}
    for v in o.data.vertices:
        for g in v.groups:
            if g.group in nomi: D[v.index,nomi[g.group]]=g.weight
    return D/np.maximum(D.sum(1,keepdims=True),1e-9)
def metti_pesi(o,D):
    o.vertex_groups.clear()
    for j in range(NB):
        m=np.nonzero(D[:,j]>.01)[0]
        if len(m): g=o.vertex_groups.new(name=OSSA[j]); [g.add([int(i)],float(D[i,j]),'REPLACE') for i in m]
def oggetto(nome,P,F,uv=None,gira=False):      # gira: facce rivolte in fuori (i panni urtano solo da quel lato)
    me=bpy.data.meshes.new(nome); me.from_pydata([(p[0],-p[2],p[1]) for p in P],[],[tuple(map(int,f)) for f in F])
    if gira: bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(nome,me); S.collection.objects.link(o); me.shade_smooth()
    if uv is not None:
        l=me.uv_layers.new(name='UVMap'); [setattr(l.data[i],'uv',uv[me.loops[i].vertex_index]) for i in range(len(me.loops))]
    return o
def griglia(P,chiusa,nome,uv):      # P: righe x colonne x 3; uv per colonna in piu' se chiusa (cucitura)
    r,c=P.shape[:2]; F=[]; C=c if chiusa else c-1
    for i in range(r-1):
        for j in range(C): a=i*c+j; b=i*c+(j+1)%c; F.append((a,b,b+c,a+c))
    o=oggetto(nome,P.reshape(-1,3),F); l=o.data.uv_layers.new(name='UVMap'); k=0
    for i in range(r-1):
        for j in range(C):
            for (di,dj) in ((0,0),(0,1),(1,1),(1,0)): l.data[k].uv=uv(i+di,j+dj); k+=1
    return o
def colore(o,c,r=.85): m=bpy.data.materials.new(o.name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs[0].default_value=(*c,1); b.inputs['Roughness'].default_value=r; o.data.materials.clear(); o.data.materials.append(m)
COL=dict(corpetto=(.28,.07,.10),testa=(.62,.44,.36),mani=(.62,.44,.36),occhi=(.8,.8,.8),abito=(.28,.07,.10),manica_l=(.28,.07,.10),manica_r=(.28,.07,.10),grembiule=(.60,.54,.42),scarpe=(.08,.05,.03),sgabello=(.25,.16,.09),cuffia=(.80,.76,.66),gola=(.80,.76,.66),velo=(.72,.64,.50),terra=(.3,.27,.24))
def prova_colori():
    for o in bpy.context.scene.objects:
        if o.name in COL: colore(o,COL[o.name])
    luce_prova(bpy.context.scene)
