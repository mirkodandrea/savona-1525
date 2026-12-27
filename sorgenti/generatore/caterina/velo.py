# secondo passo di Caterina: soggolo (la fascia di lino che chiude collo, orecchie e capelli) e velo di lino greggio lasciato cadere sulla testa. blender -b -P velo.py -- CARTELLA prefisso
import sys,os; QUI=os.path.dirname(os.path.abspath(__file__)); exec(open(QUI+'/comune.py').read()); PRE=ar[1]
bpy.ops.wm.open_mainfile(filepath=LAV+'/corpo1.blend'); S=bpy.context.scene; O={o.name:o for o in S.objects}; R=np.load(LAV+'/riposo.npz'); P1=seduta(1.); testa=O['testa']; TR=R['testa']; TS=leggi(testa); Rm,tm=mat4(P1); h=IX['head']; giu=lambda X:X@Rm[h].T+tm[h]      # dalla testa a riposo alla testa di lei seduta
# il soggolo segue la testa a riposo: un guscio sulla pelle fuori dall'ovale del viso
ov=lambda X:np.sqrt((X[:,0]/.0585)**2+((X[:,1]-1.476)/np.where(X[:,1]>1.476,.066,.0745))**2); me=testa.data; N=normali(testa); bvh=BVHTree.FromPolygons([tuple(p) for p in TR],[tuple(f.vertices) for f in me.polygons])
def fuori_pelle(p,c,gonfio):      # dal centro della testa verso fuori: il punto piu' esterno della pelle, piu' lo spessore
    d=Vector(p)-Vector(c); d.normalize(); q=Vector(c)+d*.4; hit=bvh.ray_cast(q,-d,.5); return np.array(hit[0]+d*gonfio) if hit[0] else np.array(Vector(c)+d*.07)
# righe: dall'orlo dell'ovale (0) girando indietro sulla testa; colonne: attorno all'ovale
C0=(0,1.480,.045); nc=112; nr=26; G=[]
for i in range(nr):
    a=i/(nr-1); riga=[]
    for j in range(nc):
        t=2*math.pi*j/nc; x,y=.0585*math.cos(t),1.476+(.066 if math.sin(t)>0 else .0745)*math.sin(t); ph=math.pi*.5*0
        e=np.array([x,y,.125 if i==0 else .125]); v=e-np.array(C0); lato=np.array([math.cos(t),math.sin(t),0]); ang0=math.atan2(math.hypot(v[0],v[1]),v[2]); ang=ang0+(math.pi-.02-ang0)*a; d=lato*math.sin(ang)+np.array([0,0,1.])*math.cos(ang); riga.append(fuori_pelle(np.array(C0)+d,C0,.0035+.0025*ss(0,.12,a)))
    G.append(riga)
G=np.array(G)
for _ in range(5): G[1:-1]=.5*G[1:-1]+.25*(G[:-2]+G[2:]); G=.6*G+.2*(np.roll(G,1,1)+np.roll(G,-1,1))
cuf=griglia(giu(G.reshape(-1,3)).reshape(G.shape),True,'cuffia',lambda i,j:(j/nc*1.6,i/nr*.8))
# forma liscia della testa: l'unico urto del velo (orecchie e cuffia insieme lo farebbero accartocciare)
FO=np.array([[fuori_pelle(np.array(C0)+np.array([math.sin(b)*math.cos(a),math.cos(b),math.sin(b)*math.sin(a)]),C0,.0) for a in np.linspace(0,2*math.pi,56,endpoint=False)] for b in np.linspace(.04,2.25,30)])
for _ in range(16): FO[1:-1]=.5*FO[1:-1]+.25*(FO[:-2]+FO[2:]); FO=.5*FO+.25*(np.roll(FO,1,1)+np.roll(FO,-1,1))
cfo=FO.mean((0,1)); d_=FO-np.array(C0); FO=FO+d_/np.linalg.norm(d_,axis=2,keepdims=True)*.013; FO[-1]=FO[-2]*.7+np.array([0,1.36,.02])*.3
forma=griglia(giu(FO.reshape(-1,3)).reshape(FO.shape),True,'forma',lambda i,j:(0,0))
# la gola: lino morbido dal soggolo alle spalle, con le pieghe a mezzaluna sotto il mento; modellata, appoggiata sul corpetto con un raggio
Rs,ts=Rm[IX['spine_03']],tm[IX['spine_03']]; dg=bpy.context.evaluated_depsgraph_get(); BV=[BVHTree.FromObject(O[n],dg) for n in ('corpetto','manica_l','manica_r')]
ng=30; mg=100; GO=[]
for i in range(ng):
    a=i/(ng-1); riga=[]
    for j in range(mg):
        t=2*math.pi*j/mg; s_,c_=math.sin(t),math.cos(t); fr=max(s_,0)
        su=np.array([.062*c_,1.426-.022*fr**2+.046*max(-s_,0)+.018*abs(c_),.060+(.064 if s_>0 else .074)*s_]); gi=np.array([(.158+.006*math.cos(8*t))*c_,1.312-.040*fr**1.5-.030*max(-s_,0)-.020*abs(c_),.010+(.140 if s_>0 else .124)*s_])
        ar=a**1.9; p=su*(1-a)+gi*a; p[[0,2]]=(su*(1-ar)+gi*ar)[[0,2]]; b=math.sin(math.pi*min(1,a*1.15)); p[[0,2]]*=1-.06*b*(1-.45*fr); on=math.sin(a*math.pi*5.2-1.4*abs(c_)+.5*math.sin(2*t+1))*(.0052*ss(.12,.34,a)*(1-ss(.72,1,a)))*(.35+.65*fr); p+=np.array([c_,-.4,s_])*on; riga.append(p)
    GO.append(riga)
GO=np.array(GO); X=GO.reshape(-1,3); k=ss(1.33,1.415,X[:,1])[:,None]; Y=giu(X)*k+(X@Rs.T+ts)*(1-k); ce_=Vector(tuple((np.array([0,1.24,.012])@Rs.T+ts)))
Yb=[]
for p in Y:
    q=Vector((p[0],-p[2],p[1])); c_=Vector((ce_.x,-ce_.z,ce_.y)); d=q-c_; L_=d.length; d.normalize(); m_=0
    for b in BV:
        h_=b.ray_cast(c_+d*.6,-d,.6)
        if h_[0]: m_=max(m_,(h_[0]-c_).length)
    if m_>0 and L_<m_+.007: q=c_+d*(m_+.007)
    Yb.append((q.x,q.z,-q.y))
Y=np.array(Yb).reshape(GO.shape)
for _ in range(2): Y[2:-1]=.6*Y[2:-1]+.2*(Y[1:-2]+Y[3:])*1.; Y=.7*Y+.15*(np.roll(Y,1,1)+np.roll(Y,-1,1))
gola=griglia(Y,True,'gola',lambda i,j:(j/mg*2.2,-i/ng*.55))
def urto(o,sp,at=20): m=o.modifiers.new('c','COLLISION'); o.collision.thickness_outer=sp; o.collision.cloth_friction=at
corp=[O[n] for n in ('abito','manica_l','manica_r')]; corp.append(O['corpetto']); [urto(o,.004) for o in corp if o.name!='abito']; urto(forma,.004,30); urto(gola,.004,25)
def panno(o,fissi,fine,massa=.18,tesa=10,piega=.15,auto=True):
    g=o.vertex_groups.new(name='FISSI'); [g.add([int(i)],float(w),'REPLACE') for i,w in fissi if w>0]; m=o.modifiers.new('p','CLOTH'); s=m.settings; s.quality=8; s.mass=massa; s.tension_stiffness=s.compression_stiffness=tesa; s.shear_stiffness=tesa*.5; s.bending_stiffness=piega; s.air_damping=3; s.tension_damping=s.compression_damping=10; s.vertex_group_mass='FISSI'; c=m.collision_settings; c.collision_quality=3; c.distance_min=.003; c.use_self_collision=auto; c.self_distance_min=.003; m.point_cache.frame_start=1; m.point_cache.frame_end=fine
def simula(n):
    S.frame_start=1; S.frame_end=n; t=time.time()
    for f in range(1,n+1): S.frame_set(f)
    print('panni',n,round(time.time()-t,1),flush=True)
def fissa(o):
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); n=o.name; bpy.data.objects.remove(o); q=bpy.data.objects.new(n,me); S.collection.objects.link(q); q.name=n; me.shade_smooth(); return q
# il velo: un telo che segue il profilo della testa da davanti a dietro (si piega senza tirarsi), poi cade ai lati; fisso solo sull'attaccatura della fronte
prof=[(1.531,.158)]; 
for a in np.linspace(.72,3.0,60):
    d=np.array([0,math.sin(a),math.cos(a)]); p=np.array(C0)+d*(max(np.interp(math.pi/2-a if a<math.pi/2 else a-math.pi/2,np.linspace(.04,2.25,30),np.linalg.norm(FO[:,14 if a<math.pi/2 else 42]-np.array(C0),axis=1)),.05)+.012); 
    if p[1]>1.47 or a<1.8: prof.append((p[1],p[2]))
prof=[prof[0]]+[q for q in prof[1:] if q[0]>1.535 or q[1]<.05]; prof.append((prof[-1][0]-.40,prof[-1][1]-.06)); prof=np.array(prof); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(prof,axis=0),axis=1))]); lu=.50; wv=.72; nu=48; nv=76; V=[]
for i in range(nu):
    s=lu*i/(nu-1); y,z=np.interp(s,L,prof[:,0]),np.interp(s,L,prof[:,1])
    for j in range(nv): x=(j/(nv-1)-.5)*wv; V.append((x,y,z))
V=np.array(V).reshape(nu,nv,3); velo=griglia(giu(V.reshape(-1,3)).reshape(V.shape),False,'velo',lambda i,j:(j/(nv-1)*wv/.42,i/(nu-1)*lu/.42)); xs=np.abs(V[:,:,0]).ravel(); ri=np.repeat(np.arange(nu),nv)
panno(velo,[(i,1. if ri[i]<2 and xs[i]<.030 else .25*(ri[i]<2)*(xs[i]<.075)) for i in range(len(xs))],80,massa=.16,tesa=9,piega=.08); simula(80); velo=fissa(velo)
P_=leggi(velo).reshape(nu,nv,3)
for _ in range(5): Q_=P_.copy(); Q_[1:-1]=.5*P_[1:-1]+.25*(P_[:-2]+P_[2:]); P_=Q_.copy(); Q_[:,1:-1]=.5*P_[:,1:-1]+.25*(P_[:,:-2]+P_[:,2:]); P_=Q_
for _ in range(40):      # l'orlo sulla fronte: una curva sola, senza scalini
    for r_,w_ in ((0,1.),(1,1.),(2,.7),(3,.4),(4,.2)): m_=.25*P_[r_,:-2]+.5*P_[r_,1:-1]+.25*P_[r_,2:]; P_[r_,1:-1]+=(m_-P_[r_,1:-1])*w_
vx=V[0,:,0]; win=1-ss(.065,.115,np.abs(vx)); sel=np.abs(vx)<.115
for r_,w_ in ((0,1.),(1,1.),(2,.8),(3,.55),(4,.3),(5,.12)):      # e niente dentello in mezzo, dove il telo e' appuntato: un arco semplice
    for e_ in range(3): c_=np.polyfit(vx[sel],P_[r_,sel,e_],4 if e_!=1 else 2); P_[r_,:,e_]+=(np.polyval(c_,vx)-P_[r_,:,e_])*win*w_
    P_[r_]+=np.outer(win*w_,Rm[h][:,2])*.008+np.outer(win*w_,Rm[h][:,1])*.001      # davanti alla fronte, non dentro
scrivi(velo,P_.reshape(-1,3))      # toglie i dentini che l'urto con se stesso lascia nelle pieghe
# spessore e orlo del velo e della gola
for o,s in ((velo,.0016),):
    m=o.modifiers.new('sp','SOLIDIFY'); m.thickness=s; m.offset=0; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='sp'); o.data.shade_smooth()
for o in corp+[testa,cuf,gola]: [o.modifiers.remove(m) for m in list(o.modifiers)]
bpy.data.objects.remove(forma)
bpy.ops.wm.save_as_mainfile(filepath=LAV+'/corpo2.blend')
prova_colori(); foto(S,PRE+'_a.png',(.9,1.15,2.6),(0,.62,.12),fov=30); foto(S,PRE+'_b.png',(.35,1.18,.95),(0,1.13,.02),fov=30); foto(S,PRE+'_c.png',(-1.0,1.2,.1),(0,1.12,.02),fov=34)
