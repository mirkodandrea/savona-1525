# La testa e le mani di Caterina, dal corpo «anziana» del gioco (forma MakeHuman, CC0): saldate, rese piu' fitte e invecchiate a mano (qui sotto, un ritocco per riga).
# si usa da corpo.py (exec); da sola: blender -b -P testa.py -- caterina/ prefisso   -> prove in creta
import bpy,bmesh,sys,numpy as np,math,os
from mathutils import Vector
ar=sys.argv[sys.argv.index('--')+1:]; LAV=ar[0]; Z=np.load(LAV+'/corpo_anziana.npz'); OSSA=[str(o) for o in Z['ossa']]; NB=53; IX={n:i for i,n in enumerate(OSSA)}; RIP=Z['rip'].copy()
def pezzo(tipi,ok=None):      # vertici saldati per posizione: P, T, uv per angolo, pesi densi
    P,T,t,U,J,W=(Z[k] for k in 'PTtUJW'); f=T[np.isin(t[T[:,0]],tipi)]; 
    if ok is not None: f=f[ok(P[f].mean(1))]
    k=np.round(P[f.ravel()]*20000).astype(int); q,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); us=f.ravel()[i]; D=np.zeros((len(us),NB)); [np.add.at(D,(np.arange(len(us)),J[us,c]),W[us,c]) for c in range(4)]
    F=inv.reshape(-1,3); F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]; return P[us],F,D/D.sum(1,keepdims=True)
def maglia(nome,P,F,D,sub=1):      # in Blender, z in su; triangoli in quadrati, poi suddivisa una volta
    me=bpy.data.meshes.new(nome); me.from_pydata([(p[0],-p[2],p[1]) for p in P],[],[tuple(map(int,f)) for f in F]); o=bpy.data.objects.new(nome,me); bpy.context.scene.collection.objects.link(o)
    for j in range(NB):
        m=np.nonzero(D[:,j]>.004)[0]
        if len(m):
            g=o.vertex_groups.new(name=OSSA[j]); [g.add([int(i)],float(D[i,j]),'REPLACE') for i in m]
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.join_triangles(bm,faces=bm.faces[:],angle_face_threshold=.7,angle_shape_threshold=.9); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    if sub: m=o.modifiers.new('s','SUBSURF'); m.levels=sub; bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.modifier_apply(modifier='s'); o.select_set(False)
    me.shade_smooth(); return o
def leggi(o): n=len(o.data.vertices); a=np.empty(n*3); o.data.vertices.foreach_get('co',a); a=a.reshape(-1,3); return np.stack([a[:,0],a[:,2],-a[:,1]],1)
def scrivi(o,P): o.data.vertices.foreach_set('co',np.stack([P[:,0],-P[:,2],P[:,1]],1).ravel()); o.data.update()
def normali(o): n=len(o.data.vertices); a=np.empty(n*3); o.data.vertices.foreach_get('normal',a); a=a.reshape(-1,3); return np.stack([a[:,0],a[:,2],-a[:,1]],1)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def tocco(P,a,b,r,peso=2.):      # quanto un punto sta vicino al segmento a-b (raggio r), dalle due parti del viso
    out=np.zeros(len(P))
    for s in (1,-1):
        A,B_=np.array(a,float)*[s,1,1],np.array(b,float)*[s,1,1]; d=B_-A; l=d@d; k=np.clip((P-A)@d/l,0,1) if l>1e-12 else np.zeros(len(P)); q=np.linalg.norm(P-A-k[:,None]*d,axis=1)/r; out=np.maximum(out,np.exp(-q**peso))
    return out
def invecchia(o,forza=1.):
    P=leggi(o); N=normali(o); s=np.sign(P[:,0]); f=forza; ax=np.abs(P[:,0]); D=np.zeros_like(P); mm=.001*f
    def spingi(k,n=0,x=0,y=0,z=0): D[:]+=k[:,None]*(N*n+np.stack([s*x,np.full(len(P),y),np.full(len(P),z)],1))*mm
    spingi(tocco(P,(.0195,1.459,.160),(.0320,1.428,.148),.0034),n=-2.6)                    # solco dal naso alla bocca
    spingi(tocco(P,(.0300,1.462,.152),(.0400,1.436,.138),.0100),n=2.6,y=-1.6)            # la guancia che ci ricade sopra
    spingi(tocco(P,(.0290,1.429,.148),(.0300,1.409,.143),.0032),n=-2.2)                    # dalla bocca al mento
    spingi(tocco(P,(.0430,1.414,.126),(.0540,1.420,.098),.0125),n=2.4,y=-3.8)            # mascella che cede
    spingi(tocco(P,(.0545,1.449,.112),(.0480,1.436,.128),.0125),n=-4.6)                   # guance scavate
    spingi(tocco(P,(.0430,1.471,.140),(.0590,1.476,.110),.0090),n=2.6)                   # zigomi
    spingi(tocco(P,(.0665,1.515,.090),(.0665,1.515,.090),.0200),n=-3.6)                   # tempie
    spingi(tocco(P,(.0170,1.4775,.152),(.0400,1.4775,.140),.0040),n=2.1,y=-.7)           # borse
    spingi(tocco(P,(.0150,1.4715,.153),(.0410,1.4705,.140),.0028),n=-2.2)                 # sotto le borse
    spingi(tocco(P,(.0190,1.5035,.150),(.0430,1.4990,.133),.0055),n=.6,y=-2.4,z=.6)       # palpebre pesanti
    spingi(tocco(P,(.0160,1.5130,.158),(.0440,1.5130,.142),.0060),n=.5)                  # arcata
    spingi(tocco(P,(.0045,1.5080,.160),(.0050,1.5170,.161),.0018),n=-1.3)                  # fra le ciglia
    spingi(tocco(P,(0,1.4800,.172),(0,1.4830,.172),.0075),n=2.0,z=1.0)                    # gobba del naso
    spingi(tocco(P,(0,1.4600,.187),(0,1.4600,.187),.0125),n=1.0,y=-3.6,z=1.4)              # punta che scende
    spingi(tocco(P,(.0125,1.4560,.168),(.0125,1.4560,.168),.0075),n=1.7,y=-.8)            # narici larghe
    lab=np.exp(-((P[:,1]-1.4350)/.0095)**2)*np.exp(-(ax/.027)**4)*(P[:,2]>.135); D[:,2]-=lab*3.0*mm; D[:,1]-=lab*(P[:,1]-1.4350)*.34*f      # labbra sottili, rientrate
    spingi(tocco(P,(.0255,1.4345,.150),(.0275,1.4345,.150),.0060),n=-.8,y=.7)            # angoli della bocca: burbera, ma sorride facile
    spingi(tocco(P,(0,1.4060,.158),(.0100,1.4060,.156),.0120),n=1.4,y=2.4,z=2.6)            # mento in avanti
    spingi(tocco(P,(0,1.4215,.156),(.0120,1.4205,.154),.0036),n=-1.6)                       # sotto il labbro
    # il collo: due corde e la pelle sotto il mento
    spingi(tocco(P,(.0110,1.385,.115),(.0190,1.330,.080),.0050),n=3.0); spingi(tocco(P,(0,1.383,.105),(0,1.340,.075),.0070),n=-1.8)
    r=np.random.default_rng(7); K=r.normal(size=(14,3))*55; ph=r.random(14)*6.3; ru=sum(np.sin(P@k+p) for k,p in zip(K,ph))/4; D+=N*(ru*.42*mm)[:,None]; D[:,1]+=np.where(P[:,0]>0,1,-1)*tocco(P,(.030,1.508,.147),(.030,1.508,.147),.016)*.9*mm      # nessun viso e' uguale dai due lati
    m=ss(1.30,1.34,P[:,1])*(1-ss(1.60,1.70,P[:,1])); P=P+D*m[:,None]; P[:,0]*=1-.075*np.exp(-((P[:,1]-1.415)/.040)**2)*(P[:,2]>.02); P[:,0]*=1      # la mascella piu' stretta: e' una donna
    ym=RIMA(P[:,0]); dy=P[:,1]-ym; k=np.exp(-(P[:,0]/.031)**6)*ss(.125,.135,P[:,2])*m; P[:,1]=ym+dy*(1-.80*k*np.exp(-(dy/.0042)**2))-(1-k)*0; scrivi(o,P)      # bocca chiusa: le labbra si toccano
RIMA=lambda x:1.4322-.0016*(x/.022)**2      # la linea fra le labbra
def invecchia_mani(o):      # nocche piu' grosse, dorso piu' scavato fra i tendini
    P=leggi(o); N=normali(o); D=np.zeros(len(P))
    for l in 'lr':
        for d in ('index','middle','ring','pinky'):
            j=[RIP[IX[f'{d}_0{k}_{l}']] for k in (1,2,3)]; h=RIP[IX['hand_'+l]]
            for p,r,a in ((j[0],.0105,.9),(j[1],.0085,1.5),(j[2],.0070,1.0)): D+=np.exp(-(np.linalg.norm(P-p,axis=1)/r)**2*.5)*a*.001
            a,b=h+(j[0]-h)*.30,j[0]+(h-j[0])*.10; e=b-a; k=np.clip((P-a)@e/(e@e),0,1); q=np.linalg.norm(P-a-k[:,None]*e,axis=1); D+=0*q
    scrivi(o,P+N*D[:,None])
def luce_prova(S):
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.42,.47,.55,1); su=bpy.data.lights.new('s','SUN'); su.energy=3.2; su.angle=.1; so=bpy.data.objects.new('s',su); S.collection.objects.link(so); so.rotation_euler=(.75,.25,.7); S.render.engine='CYCLES'; S.cycles.samples=24; S.view_settings.view_transform='Standard'
def foto(S,f,c0,l0,orto=None,fov=30,w=640,h=640):
    C=lambda v:Vector((v[0],-v[2],v[1])); cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; co.location=C(c0); co.rotation_euler=(C(l0)-C(c0)).to_track_quat('-Z','Y').to_euler(); cam.clip_start=.01
    if orto: cam.type='ORTHO'; cam.ortho_scale=orto
    else: cam.angle=math.radians(fov)
    S.render.resolution_x=w; S.render.resolution_y=h; S.render.filepath=os.path.abspath(f); bpy.ops.render.render(write_still=True)
def fai_testa():
    P,F,D=pezzo([0],lambda c:c[:,1]>1.30); o=maglia('testa',P,F,D,1); invecchia(o); return o
def porta_mano(P,l):      # il corpo «anziana» e' curvo in avanti ma usa lo scheletro della donna dritta: le mani di pelle stanno 5 cm davanti alle loro ossa, e girando il polso orbitavano staccandosi dal braccio (sulla «popolana», stesso scheletro, polso e falangi coincidono entro 5 mm). Si riportano sulle ossa
    g=1 if l=='l' else -1; X=P.copy(); X[P[:,0]*g>0]+=[-.004*g,-.008,-.050]; return X
def fai_mani():
    P,F,D=pezzo([0],lambda c:(np.abs(c[:,0])>.30)&(c[:,1]>.8))
    for l in 'lr': P=porta_mano(P,l)
    for l in 'lr':      # la pelle finiva a lembi sul bordo della manica: l'ultimo tratto sale dentro, lungo l'avambraccio, di quattro centimetri e mezzo
        e,w=np.array(RIP[IX['lowerarm_'+l]]),np.array(RIP[IX['hand_'+l]]); L=np.linalg.norm(w-e); ax=(w-e)/L; x=P-e; k=x@ax; r=x-k[:,None]*ax; m=(P[:,0]*e[0]>0)&(k<L-.037)&(k>L-.09)&(np.linalg.norm(r,axis=1)<.06); P[m]=e+(k[m]-.045)[:,None]*ax+r[m]*.88; D[m]=0; D[m,IX['lowerarm_'+l]]=1; print('panni pelle nel polsino',l,int(m.sum()),'da',round(float(L-k[(P[:,0]*e[0]>0)].min()),3))
    o=maglia('mani',P,F,D,1); invecchia_mani(o); return o
if ar[1:] and __name__=='__main__' and os.path.basename(ar[1]).startswith('prova'):
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; o=fai_testa(); h=fai_mani(); P,F,D=pezzo([1]); e=maglia('occhi',P,F,D,1)
    for q,c in ((o,(.62,.44,.36)),(h,(.62,.44,.36)),(e,(.8,.8,.78))): m=bpy.data.materials.new('m'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs[0].default_value=(*c,1); b.inputs['Roughness'].default_value=.6; q.data.materials.append(m)
    luce_prova(S); print(len(o.data.vertices),len(h.data.vertices))
    foto(S,ar[1]+'_a.png',(0,1.475,2),(0,1.475,0),.24); foto(S,ar[1]+'_b.png',(1.4,1.475,1.4),(0,1.475,.04),.24); foto(S,ar[1]+'_c.png',(2,1.475,.05),(0,1.475,.05),.24); foto(S,ar[1]+'_d.png',(1.1,1.7,.9),(.50,1.0,.2),.24)
