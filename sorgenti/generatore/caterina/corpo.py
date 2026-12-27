# Caterina, ceraiola: monta il personaggio seduto. blender -b -P corpo.py -- CARTELLA prefisso_prove [abito]
# 1 posa seduta con lo scheletro comune (53 ossa); 2 testa e mani di testa.py; 3 abito, maniche e grembiule simulati mentre il corpo passa da in piedi a seduto; 4 soggolo dalla pelle della testa, velo lasciato cadere; 5 tutto in caterina.blend. Poi: clip.py anima, esporta.py scrive il GLB.
import sys,os; QUI=os.path.dirname(os.path.abspath(__file__)); _av=sys.argv; _ar=_av[_av.index('--')+1:]
sys.argv=['x','--',_ar[0]+'/lav','x']; _t=open(QUI+'/../sorgenti/generatore/scene/attore.py').read(); exec(_t[:_t.index('# ---------------------------------------------------------------- pelle')]); leggi_chiavi=leggi; sys.argv=_av      # ossa, cinematica inversa, mani: le stesse delle scene recitate
exec(open(QUI+'/testa.py').read()); from mathutils import Matrix,Quaternion,Euler; from mathutils.bvhtree import BVHTree; from mathutils.kdtree import KDTree; rip=[Vector(v) for v in RIP]
PRE=ar[1]; e3=lambda x,y,z:Euler((x,y,z),'XYZ').to_quaternion()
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
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.fps=30; P1=seduta(1.)
testa=fai_testa(); mani=fai_mani(); Po,Fo,Do=pezzo([1]); occhi=maglia('occhi',Po,Fo,Do,1); Ps,Fs,Ds=pezzo([7]); scarpe=maglia('scarpe',Ps,Fs,Ds,1)
RIPOSO={o.name:leggi(o) for o in (testa,mani,occhi,scarpe)}
# ---- il corpo che fa da sostegno ai panni: il vestito del gioco (busto e braccia) e capsule per le gambe
def capsula(a,b,ra,rb,n=20,m=10):
    a,b=np.array(a),np.array(b); d=b-a; L=np.linalg.norm(d); z=d/L; x=np.cross(z,[.31,.2,.93]); x/=np.linalg.norm(x); y=np.cross(z,x); V=[]; prof=[(-ra*math.cos(q),ra*math.sin(q)) for q in np.linspace(.05,math.pi/2,m)]+[(L*q,ra+(rb-ra)*q) for q in np.linspace(0,1,14)[1:-1]]+[(L+rb*math.sin(q),rb*math.cos(q)) for q in np.linspace(0,math.pi/2-.05,m)]
    for h,r in prof: V+=[a+z*h+(x*math.cos(t)+y*math.sin(t))*r for t in np.linspace(0,2*math.pi,n,endpoint=False)]
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)]; F+=[tuple(range(n))[::-1],tuple(range((len(prof)-1)*n,len(prof)*n))]; return np.array(V),F
R0=lambda n:np.array(rip[IX[n]]); CP=[]; CF=[]; CD=[]
def agg(V,F,osso):
    k=sum(map(len,CP)); CP.append(V); CF.extend([tuple(i+k for i in f) for f in F]); D=np.zeros((len(V),NB))
    if isinstance(osso,str): D[:,IX[osso]]=1
    else: a,b,ja,jb=osso; u=np.clip(((V-a)@(b-a))/((b-a)@(b-a)),0,1); w=ss(.3,.7,u); D[:,IX[ja]]=1-w; D[:,IX[jb]]=w
    CD.append(D)
for l,g in (('l',1),('r',-1)):
    agg(*capsula(R0('thigh_'+l)+[0,-.02,0],R0('calf_'+l),.083,.058),'thigh_'+l); agg(*capsula(R0('calf_'+l),R0('foot_'+l),.056,.042),'calf_'+l); agg(*capsula(R0('upperarm_'+l),R0('lowerarm_'+l),.050,.041),'upperarm_'+l); agg(*capsula(R0('lowerarm_'+l),R0('hand_'+l),.040,.027),'lowerarm_'+l)
def anelli(Y,n=48):      # il busto, ad anelli ellittici: quota, mezza larghezza, mezza profondita', centro z
    V=[]; [V.extend([(rx*math.cos(t),y,cz+rz*math.sin(t)) for t in np.linspace(0,2*math.pi,n,endpoint=False)]) for y,rx,rz,cz in Y]; m=len(Y); F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m-1) for j in range(n)]+[tuple(range(n))[::-1],tuple(range((m-1)*n,m*n))]; return np.array(V),F
BUSTO=[(.76,.150,.115,.000),(.82,.168,.128,-.005),(.88,.160,.122,-.003),(.94,.143,.112,.006),(1.00,.133,.106,.014),(1.06,.136,.110,.018),(1.12,.146,.120,.026),(1.17,.152,.124,.026),(1.23,.157,.110,.012),(1.28,.150,.088,.002),(1.32,.105,.070,-.002),(1.345,.062,.058,-.002)]
bv,bf=anelli(BUSTO); bd=np.zeros((len(bv),NB)); CAT=['pelvis','spine_01','spine_02','spine_03']; yy=[.86,.94,1.01,1.10]
for i,(x,y,z) in enumerate(bv): w=np.interp(y,yy,range(4)); a=int(min(2,math.floor(w))); bd[i,IX[CAT[a]]]=1-(w-a); bd[i,IX[CAT[a+1]]]=w-a
k=sum(map(len,CP)); CP.append(bv); CF.extend([tuple(i+k for i in f) for f in bf]); CD.append(bd); CP=np.concatenate(CP); CD=np.concatenate(CD)
corpo=oggetto('corpo',CP,CF,gira=True); KN=30; FA=50
def anima(o,X,D): scrivi(o,lbs(X,D,P1))
ARTI_=[max(D[IX[n+l]] for n in ('upperarm_','lowerarm_') for l in 'lr')>.5 for D in CD]      # le braccia sono un collisore a parte: se la gonna le urta, la infilzano e la tirano giu'
def parte(nome,ok): k={v:i for i,v in enumerate([i for i in range(len(CP)) if ok(i)])}; o=oggetto(nome,CP[list(k)],[tuple(k[v] for v in f) for f in CF if all(v in k for v in f)],gira=True); anima(o,CP[list(k)],CD[list(k)]); return o
bpy.data.objects.remove(corpo); corpo=parte('corpo',lambda i:not ARTI_[i]); braccia=parte('braccia',lambda i:ARTI_[i]); braccia.modifiers.new('c','COLLISION'); braccia.collision.thickness_outer=.004; q=corpo.modifiers.new('c','COLLISION'); corpo.collision.thickness_outer=.006; corpo.collision.cloth_friction=14
def profilo(y): B=np.array(BUSTO); return [np.interp(y,B[:,0],B[:,c]) for c in (1,2,3)]
if '--corpo' in ar:
    luce_prova(S); print('panni bacino',[tuple(round(c,2) for c in P1.giunti()[IX[n]]) for n in ('pelvis','thigh_l','calf_l','foot_l','calf_r')]); foto(S,PRE+'_a.png',(.9,1.15,2.6),(0,.62,.12),fov=30); foto(S,PRE+'_b.png',(-2.6,1.05,1.0),(0,.62,.12),fov=30); sys.exit()
# ---- l'abito: corpetto aderente; la gonna nasce gia' appoggiata: esce dalla vita, copre cosce e sgabello, scende a terra. La simulazione la assesta soltanto
N_=144; yb=np.linspace(1.343,.985,22); GI=P1.giunti(); righe=[]; al=[]
for y in yb: rx,rz,cz=profilo(y); righe.append([((rx+.011)*math.cos(t),y,cz+(rz+.011)*math.sin(t)) for t in np.linspace(0,2*math.pi,N_,endpoint=False)]); al.append(1.343-y)
KT=KDTree(len(CP)); mb=[i for i in range(len(CP)) if i>=len(CP)-len(bv)]; [KT.insert(CP[i],i) for i in mb]; KT.balance()
def peso_da(X,kt,D,n=6):
    o=np.zeros((len(X),NB))
    for a,p in enumerate(X):
        for c,i,d in kt.find_n(p,n): o[a]+=D[i]/(d+.004)
    return o/o.sum(1,keepdims=True)
B0=np.array(righe); BD=peso_da(B0.reshape(-1,3),KT,CD); Bs=lbs(B0.reshape(-1,3),BD,P1).reshape(B0.shape); vita=Bs[-1]
KY=max(GI[IX['calf_l']].y,GI[IX['calf_r']].y)+.085; KZ=max(GI[IX['calf_l']].z,GI[IX['calf_r']].z)+.125; print('panni ginocchio',round(KY,3),round(KZ,3),'vita',vita[:,1].min().round(3),vita[:,1].max().round(3),flush=True)
def orlo(t,q=0.):      # il giro della gonna visto dall'alto: davanti le ginocchia, dietro lo sgabello
    c,s_=math.cos(t),math.sin(t); n=2.7; r=(abs(c)**n+abs(s_)**n)**(-1/n); return np.array([(.300+q*.6)*c*r,0,(.105+(KZ+q-.105 if s_>0 else .395+q)*s_*r)])
def telo(i,j,t,H1,H2,q0,fondo,amp,pieghe):      # H1 righe fino all'orlo delle ginocchia, H2 di caduta; restituisce la colonna
    pass
def colonna(p0,t,q0,fondo,amp,f,H1=22,H2=34):
    e=orlo(t,q0); s_=math.sin(t); yb_=KY+.02 if s_>0 else .50+(KY-.48)*(1+s_)*1.; C=[]
    for a in np.linspace(0,1,H1+1)[1:]:
        p=p0*(1-a)+np.array([e[0],yb_,e[2]])*a; p[1]+=.045*math.sin(math.pi*a)*(1 if s_>-.2 else .4)+.004*math.cos(f*t)*min(1,a*4); C.append(p)
    n=np.array([e[0],0,e[2]-.1]); n/=np.linalg.norm(n)
    for a in np.linspace(0,1,H2+1)[1:]: k=ss(0,.5,a); C.append(np.array([e[0],yb_-(yb_-fondo)*a,e[2]])+n*(.018*math.sin(min(1,a*3)*math.pi/2)+(.045+.085*max(0,s_))*a+amp*k*math.cos(f*t+.9*math.sin(3*t))))
    return C
T_=np.linspace(0,2*math.pi,N_,endpoint=False); K_=np.array([colonna(vita[j],t,0,.045,.020,24) for j,t in enumerate(T_)]).transpose(1,0,2); GP=np.concatenate([Bs,K_]); nB=len(Bs); lun=np.concatenate([al,al[-1]+np.cumsum(np.linalg.norm(np.diff(GP[nB-1:],axis=0),axis=2).mean(1))]); X=GP.reshape(-1,3); corpetto=griglia(GP[:nB],True,'corpetto',lambda i,j:(j/N_*4,-lun[i]/.42)); gonna=griglia(GP[nB-1:],True,'abito',lambda i,j:(j/N_*4,-lun[i+nB-1]/.42)); riga=np.repeat(np.arange(len(GP)),N_)
PV=np.zeros(NB); PV[IX['pelvis']]=1; GD=np.zeros((len(X),NB)); GD[:len(BD)]=BD; GD[len(BD):]=PV; 
for r in range(6): w=(r+1)/6; m=riga==nB+r; GD[m]=BD[-N_:]*(1-w)+PV*w
GG=GD[(nB-1)*N_:]
def panno(o,fissi,massa=.32,tesa=30,piega=.6,mod='cloth',strati=8):
    g=o.vertex_groups.new(name='FISSI'); [g.add([int(i)],float(w),'REPLACE') for i,w in fissi if w>0]; m=o.modifiers.new('p','CLOTH'); s=m.settings; s.quality=strati; s.mass=massa*.28; s.effector_weights.gravity=.6 if hasattr(s,'effector_weights') else 1; s.tension_stiffness=s.compression_stiffness=tesa; s.shear_stiffness=tesa*.6; s.bending_stiffness=piega; s.bending_damping=.5; s.air_damping=2.5; s.tension_damping=s.compression_damping=12; s.vertex_group_mass='FISSI'; s.pin_stiffness=2.; c=m.collision_settings; c.collision_quality=3; c.distance_min=.005; c.use_self_collision=True; c.self_distance_min=.003; m.point_cache.frame_start=1; m.point_cache.frame_end=FINE_; return m
FINE_=70
mg_=panno(gonna,[(i,1. if i<N_ else .5 if i<2*N_ else (1. if i>=len(GG)-2*N_ else .05*float(ss(0,.4,i/len(GG))))) for i in range(len(GG))]); mg_.collision_settings.use_self_collision=False; mg_.collision_settings.distance_min=.010; mg_.collision_settings.collision_quality=6; mg_.settings.quality=12; mg_.settings.air_damping=6; mg_.settings.pin_stiffness=.6; q=gonna.modifiers.new('c','COLLISION'); gonna.collision.thickness_outer=.005; gonna.collision.cloth_friction=18
# ---- le maniche: tubi larghi che si arricciano piegando il gomito; fissi alla spalla e al polso
def manica(l):
    a,b,c=R0('upperarm_'+l),R0('lowerarm_'+l),R0('hand_'+l); g=1 if l=='l' else -1; a=a+[-g*.052,-.006,0]; n=44; M=46; L1=np.linalg.norm(b-a); L2=np.linalg.norm(c-b); tot=L1+L2+.004; R_=[]; D=[]; A_=[]; x0=None
    for i in range(M):
        s_=tot*i/(M-1); u=s_/L1 if s_<L1 else 1; p=a+(b-a)*u if s_<L1 else b+(c-b)*((s_-L1)/L2); k=ss(L1-.05,L1+.05,s_); d=(b-a)/L1*(1-k)+(c-b)/L2*k; d/=np.linalg.norm(d); x=np.cross(d,[0,0,1.]) if x0 is None else x0-d*(x0@d); x/=np.linalg.norm(x); x0=x; y=np.cross(d,x); f=s_/tot; r=np.interp(f,(0,.10,.30,.52,.75,.93,1),(.050,.062,.068,.068,.063,.050,.0385)); R_.append([p+(x*math.cos(t)+y*math.sin(t))*r*(1+.035*math.sin(7*t+f*9)*math.sin(math.pi*f)) for t in np.linspace(0,2*math.pi,n,endpoint=False)]); w=np.zeros(NB); w1=float(ss(.0,.05,s_)); w2=float(ss(L1-.05,L1+.05,s_)); w3=float(ss(tot-.03,tot,s_))*0; w[IX['spine_03']]=(1-w1)*.6; w[IX['clavicle_'+l]]=(1-w1)*.4; w[IX['upperarm_'+l]]=w1*(1-w2); w[IX['lowerarm_'+l]]=w2*(1-w3); w[IX['hand_'+l]]=w3; D+=[w]*n; A_.append(s_)
    P_=np.array(R_); o=griglia(P_,True,'manica_'+l,lambda i,j:(j/n*1.0,-A_[i]/.42)); X=P_.reshape(-1,3); D=np.array(D); anima(o,X,D); f=np.repeat(np.array(A_)/tot,n); panno(o,[(i,max(1-float(ss(.03,.16,f[i])),float(ss(.90,.965,f[i])))) for i in range(len(X))],massa=.25,tesa=14,piega=.5); return o,X,D
maniche=[manica(l) for l in 'lr']
# ---- il grembiule: un telo legato in vita, davanti
W_=64; tg=np.linspace(math.pi/2+.98,math.pi/2-.98,W_); vg=np.array([[np.interp(t,T_,vita[:,c]) for c in range(3)] for t in tg]); cv=vita.mean(0); vg=vg+(vg-cv)*[.075,0,.075]+[0,.012,0]
GR=np.concatenate([vg[None],np.array([colonna(vg[j],t,.022,.20,.010,15,20,22) for j,t in enumerate(tg)]).transpose(1,0,2)]); GR[1:,:,1]+=.012; H_=len(GR); grem=griglia(GR,False,'grembiule',lambda i,j:(j/(W_-1),1-i/(H_-1))); X2=GR.reshape(-1,3); GD2=np.zeros((len(X2),NB)); GD2[:]=PV; rg=np.repeat(np.arange(H_),W_); tt=np.tile(tg,H_)
for r in range(6): GD2[rg==r]=np.array([[np.interp(t,T_,BD[-N_:][:,c]) for c in range(NB)] for t in tg])*(1-r/6)+PV*(r/6)
m_=panno(grem,[(i,1. if rg[i]==0 else 0) for i in range(len(X2))],massa=.22,tesa=14,piega=.35); m_.collision_settings.distance_min=.006; mgr=m_
# terra e sgabello
sg=[]; 
def sgabello():
    V=[];F=[]
    def ad(v,f): k=len(V); V.extend(map(tuple,v)); F.extend([tuple(i+k for i in q) for q in f])
    ad(*anelli([(.430,.165,.160,-.075),(.434,.176,.170,-.075),(.462,.180,.174,-.075),(.468,.172,.166,-.075)],36))
    for t in (.6,2.55,4.7): ad(*capsula((.10*math.cos(t),.44,-.075+.10*math.sin(t)),(.185*math.cos(t),.0,-.075+.185*math.sin(t)),.019,.022,12,4))
    return oggetto('sgabello',np.array(V),F,gira=True)
sgab=sgabello(); q=sgab.modifiers.new('c','COLLISION'); sgab.collision.thickness_outer=.006
terra=oggetto('terra',np.array([(-2,0,-2),(2,0,-2),(2,0,2),(-2,0,2)],float),[(0,1,2,3)]); terra.modifiers.new('c','COLLISION')
if '--passi' in ar: luce_prova(S); grem.hide_render=True
def verso(o,asse):      # facce rivolte in fuori rispetto a un asse o a una linea: se guardano dentro, i panni non sentono l'urto
    P=leggi(o); N=normali(o); v=P-asse(P); d=(N*v).sum(1).mean(); print('panni verso',o.name,round(float(d),3)); 
    if d<0: o.data.flip_normals(); o.data.update()
ce=lambda P:np.stack([P[:,0]*0,P[:,1],P[:,0]*0+.06],1); verso(gonna,ce); verso(grem,lambda P:np.stack([P[:,0]*0,P[:,1]*.6,P[:,0]*0],1))
for o,X_,_ in maniche: verso(o,lambda P:np.repeat(P.reshape(-1,44,3).mean(1),44,0))
def urtano(m,nome,L): c=bpy.data.collections.new(nome); [c.objects.link(o) for o in L]; m.collision_settings.collection=c
urtano(mg_,'u_gonna',[corpo,sgab,terra]); urtano(mgr,'u_grem',[corpo,sgab,terra,gonna]); [urtano(o.modifiers['p'],'u_'+o.name,[corpo,braccia]) for o,_,_ in maniche]
S.frame_start=1; S.frame_end=FINE_; import time; t0=time.time()
for f in range(1,FINE_+1):
    S.frame_set(f)
    if '--passi' in ar and f in (8,16,30): foto(S,PRE+'_'+{8:'a',16:'b',30:'c'}[f]+'.png',(-2.6,1.05,1.0),(0,.62,.12),fov=30)
    if '--passi' in ar and f==30: sys.exit()
    if f%10==0 or f<4: print('panni fotogramma',f,round(time.time()-t0,1),flush=True)
print('panni',round(time.time()-t0,1),'s'); dg=bpy.context.evaluated_depsgraph_get()
def fissa(o):      # la forma simulata diventa la maglia
    e=o.evaluated_get(dg); me=bpy.data.meshes.new_from_object(e); v=o.data; nome=o.name; bpy.data.objects.remove(o); n=bpy.data.objects.new(nome,me); S.collection.objects.link(n); n.name=nome; me.shade_smooth(); return n
abito=fissa(gonna); grem=fissa(grem); mani_=[fissa(o) for o,_,_ in maniche]; bpy.data.objects.remove(corpo); bpy.data.objects.remove(braccia)
for o,(_,X_,D_) in zip(mani_,maniche):      # le grinze sotto l'ascella vengono spianate, il resto della manica tiene le sue pieghe
    P=leggi(o); n=44; G_=P.reshape(-1,n,3); f=np.linspace(0,1,len(G_)); w=(1-ss(.22,.42,f))[:,None,None]*.8
    for _ in range(14): Q_=G_.copy(); Q_[1:-1]=.25*(G_[:-2]+G_[2:])+.25*(np.roll(G_,1,1)+np.roll(G_,-1,1))[1:-1]; G_=G_*(1-w)+Q_*w
    scrivi(o,G_.reshape(-1,3))
for l in 'lr':
    h=P1.giunti()[IX['middle_01_'+l]]; dg2=bpy.context.evaluated_depsgraph_get(); z=[o.ray_cast(Vector((h.x,-h.z,2)),Vector((0,0,-1)))for o in (grem,abito)]; print('panni sotto la mano',l,'nocca',round(h.y,3),'panno',[round(q[1].z,3) if q[0] else None for q in z])
for o,D in ((abito,GG),(corpetto,GD[:nB*N_]),(grem,GD2),(mani_[0],maniche[0][2]),(mani_[1],maniche[1][2])): metti_pesi(o,D)
for o in (testa,mani,occhi,scarpe): D=pesi(o); scrivi(o,lbs(RIPOSO[o.name],D,P1))
np.savez(LAV+'/riposo.npz',**RIPOSO)
bpy.ops.wm.save_as_mainfile(filepath=LAV+'/corpo1.blend')
def colore(o,c,r=.85): m=bpy.data.materials.new(o.name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs[0].default_value=(*c,1); b.inputs['Roughness'].default_value=r; o.data.materials.clear(); o.data.materials.append(m)
colore(testa,(.62,.44,.36)); colore(mani,(.62,.44,.36)); colore(occhi,(.8,.8,.8)); colore(abito,(.28,.07,.10)); colore(corpetto,(.28,.07,.10)); [colore(o,(.28,.07,.10)) for o in mani_]; colore(grem,(.60,.54,.42)); colore(scarpe,(.08,.05,.03)); colore(sgab,(.25,.16,.09)); luce_prova(S)
foto(S,PRE+'_a.png',(.9,1.15,2.6),(0,.62,.12),fov=30); foto(S,PRE+'_b.png',(-2.6,1.05,1.0),(0,.62,.12),fov=30); foto(S,PRE+'_c.png',(0,1.35,1.5),(0,.85,.1),fov=34)
