# ultimo passo di Caterina: uv dipinte, pesi, ombre morbide nei vertici, espressioni, gesti -> web/data/caterina.bin. blender -b -P esporta.py -- CARTELLA prefisso USCITA.bin
# formato: 'CAT1', lunghezza json (u32), json, poi i dati. Le ossa partono dalla posa SEDUTA: nel gioco ogni osso ha rotazione zero a riposo e i gesti sono scarti da quella posa.
import sys,os; QUI=os.path.dirname(os.path.abspath(__file__)); exec(open(QUI+'/comune.py').read()); import struct,json; PRE,USC=ar[1],ar[2]
bpy.ops.wm.open_mainfile(filepath=LAV+'/corpo2.blend'); S=bpy.context.scene; O={o.name:o for o in S.objects}; RI=np.load(LAV+'/riposo.npz'); P1=seduta(1.); Rm,tm=mat4(P1); H=IX['head']; J1=np.array([tuple(v) for v in P1.giunti()])
giuv=lambda X:X@Rm[H].T
# ---- la mano: colore dal dorso o dal palmo secondo dove guarda la pelle
h=RIP[IX['hand_l']]; m_=RIP[IX['middle_01_l']]; i_=RIP[IX['index_01_l']]; p_=RIP[IX['pinky_01_l']]; su=(m_-h)/np.linalg.norm(m_-h); nn=np.cross(i_-p_,su); nn/=np.linalg.norm(nn); OM=h+su*.090
def uv_mani(P,Nf):      # P di un angolo, Nf normale della faccia (a riposo)
    P=P-np.array([-.004*np.sign(P[0]),-.008,-.050])      # le uv si leggono dove la mano stava quando le e' stata dipinta la pelle (testa.py, porta_mano)
    s=np.sign(P[0]); a=P*[s,1,1]; n=Nf*[s,1,1]; d=n@nn>0; z=nn if d else -nn; x=np.cross(su,z); q=a-OM; return ((q@x/.23+.5)*.5+(0 if d else .5),q@su/.23+.5)
uv_viso=lambda P:(P[0]/.200+.5,(P[1]-1.462)/.200+.5)
# ---- pesi dei panni di testa
def pesi_testa(o,y0,y1,mx=1.):      # la testa comanda sopra y1 (quota da seduta), il petto sotto y0
    P=leggi(o); k=ss(y0,y1,P[:,1])*mx; D=np.zeros((len(P),NB)); n=ss(0,1,1-np.abs(k*2-1))*.45; D[:,H]=k*(1-n); D[:,IX['neck_01']]=n; D[:,IX['spine_03']]=(1-k)*(1-n); return D/D.sum(1,keepdims=True)
yh=J1[H,1]; yn=J1[IX['neck_01'],1]; W={}
for o in ('testa','mani','occhi','scarpe','abito','corpetto','manica_l','manica_r','grembiule'): W[o]=pesi(O[o])
NT=[(IX['lowerarm_'+l],IX['hand_'+l]) for l in 'lr']      # quattro nodi in piu', due per avambraccio: portano meta' e tutta la torsione della mano (caterina.js), cosi' pelle e manica si girano a poco a poco dal gomito al polso
def torce_pesi(P,D,pelle=False):
    D=np.concatenate([D,np.zeros((len(D),4))],1)
    for z,(b,c) in enumerate(NT):
        ax=J1[c]-J1[b]; L=np.linalg.norm(ax); ax/=L; t=np.clip(((P-J1[b])@ax/L-.08)/.84,0,1)*2; t=t*0+2 if pelle else t; w=D[:,b].copy(); D[:,b]=w*np.clip(1-t,0,1); D[:,NB+z*2]=w*(1-np.abs(t-1)); D[:,NB+z*2+1]=w*np.clip(t-1,0,1)
    return D
W['cuffia']=np.eye(NB)[[H]*len(O['cuffia'].data.vertices)]; W['gola']=pesi_testa(O['gola'],yn-.045,yh-.075); W['velo']=pesi_testa(O['velo'],yn-.09,yh+.0,1.); W['sgabello']=np.eye(NB)[[0]*len(O['sgabello'].data.vertices)]
for o in ('mani','manica_l','manica_r'): W[o]=torce_pesi(leggi(O[o]),W[o],o=='mani')      # la pelle nascosta nel polsino gira tutta con la mano: a strizzarsi e' solo la manica, che e' larga
# ---- la bocca: una sacca scura dietro le labbra
bx,by=np.meshgrid(np.linspace(-1,1,13),np.linspace(-1,1,9)); BP=np.stack([bx*.027,1.4305+by*.017,.1400-.016*bx**2-.004*by**2],2).reshape(-1,3); F=[(i*13+j,i*13+j+1,(i+1)*13+j+1,(i+1)*13+j) for i in range(8) for j in range(12)]; O['bocca']=oggetto('bocca',BP@Rm[H].T+tm[H],F); W['bocca']=np.eye(NB)[[H]*len(BP)]
# i denti di sopra: otto, un arco stretto dietro il labbro, orlo appena smerlato; fermi col cranio
nd=8; dx=np.linspace(-1,1,nd*6+1); u_d=(dx+1)/2*nd; sm=np.abs(np.sin(np.pi*u_d)); DP=np.concatenate([np.stack([dx*.0185,1.4415-r_*(.0088+.0011*sm**.4)*(1-.10*dx**2),.1432-.0135*dx**2+.0007*sm**.5-.0004*r_],1) for r_ in (0,.5,1.)]); n_=len(dx); O['denti']=oggetto('denti',DP@Rm[H].T+tm[H],[(i*n_+j,(i+1)*n_+j,(i+1)*n_+j+1,i*n_+j+1) for i in range(2) for j in range(n_-1)]); W['denti']=np.eye(NB)[[H]*len(DP)]
# la lingua: un dorso basso dietro i denti, che scende con la mandibola
lx,ly=np.meshgrid(np.linspace(-1,1,9),np.linspace(0,1,6)); LP=np.stack([lx*.0150*(1-.35*ly**2)[::1],1.4235+.0040*(1-lx**2)-.0012*np.exp(-(lx/.18)**2)-.002*(1-ly),.1240+.0135*ly*(1-.35*lx**2)],2).reshape(-1,3); F=[(i*9+j,i*9+j+1,(i+1)*9+j+1,(i+1)*9+j) for i in range(5) for j in range(8)]; O['lingua']=oggetto('lingua',LP@Rm[H].T+tm[H],F); W['lingua']=np.eye(NB)[[H]*len(LP)]
# ---- espressioni, sulla testa a riposo
def espressioni(P):
    ax=np.abs(P[:,0]); s=np.sign(P[:,0]); E={}; y=P[:,1]; z=P[:,2]; fr=ss(.085,.120,z)
    ym=RIMA(np.clip(P[:,0],-.03,.03)); lab=ss(-.0008,.0006,ym-y)*(ax<.0235); lar=ss(-.004,.016,ym-y); k=np.where(ax<.0235,lab,lar*(1-ss(.0235,.075,ax)*.5)); k=k*ss(1.372,1.398,y)*ss(.035,.105,z)*(y<1.4345)
    c=np.array([1.452,.055]); a=math.radians(11); dy,dz=y-c[0],z-c[1]; D=np.zeros_like(P); D[:,1]=(dy*math.cos(a)-dz*math.sin(a)-dy)*k; D[:,2]=(dy*math.sin(a)+dz*math.cos(a)-dz)*k; E['apre']=D
    D=np.zeros_like(P); w=tocco(P,(.0265,1.4325,.148),(.0265,1.4325,.148),.0125); D[:,0]=s*w*.0042; D[:,1]=w*.0050; D[:,2]=-w*.0018; w=tocco(P,(.040,1.458,.138),(.046,1.462,.128),.016); D[:,1]+=w*.0030; D[:,2]+=w*.0016; w=tocco(P,(.030,1.4795,.146),(.038,1.480,.142),.007); D[:,1]+=w*.0012; E['sorride']=D
    D=np.zeros_like(P); xe=.0300; ch=1.4885; q=np.exp(-((ax-xe)/.0150)**4)*fr; su_=(y>ch)&(y<1.5045); w=np.where(su_,1-ss(1.4965,1.5045,y),0); D[:,1]=-(y-ch)*w*q*.97; D[:,2]=.0014*w*q; E['chiude']=D
    D=np.zeros_like(P); w=ss(1.499,1.510,y)*(1-ss(1.522,1.545,y))*(1-ss(.045,.058,ax))*fr; D[:,1]=w*.0048*(.6+.4*np.exp(-(ax/.02)**2)); E['alza']=D
    D=np.zeros_like(P); w=lambda c,r:np.exp(-((ax-c)/r)**2); mm=(np.abs(y-ym)<.012)*(1-np.clip(np.abs(y-ym)/.012,0,1)); D[:,0]=-s*mm*ss(.004,.02,ax)*(1-ss(.028,.040,ax))*.0040*(z>.12); D[:,2]=mm*(ax<.026)*.0030*(z>.12); E['stringe']=D
    return E
E={'testa':espressioni(RI['testa']),'lingua':{'apre':np.stack([LP[:,0]*0,LP[:,0]*0-.0075,LP[:,0]*0],1)},'bocca':{'apre':np.stack([BP[:,0]*0,-.010*ss(-.3,1,-(BP[:,1]-1.4305)/.017),BP[:,0]*0],1)}}
# il lino va con la mandibola: stesso spostamento della pelle che ci sta sotto, se no il mento lo buca quando parla
for n_ in ('cuffia','gola'): E[n_]={'apre':espressioni((leggi(O[n_])-tm[H])@Rm[H])['apre']}
MORF=['apre','sorride','chiude','alza','stringe']
# ---- ombra morbida per vertice: quanta volta di cielo vede, col resto del corpo addosso
dg=bpy.context.evaluated_depsgraph_get(); bvh=[]
for n in ('testa','abito','corpetto','manica_l','manica_r','grembiule','cuffia','gola','velo','mani'): bvh.append(BVHTree.FromObject(O[n],dg))
rng=np.random.default_rng(3); DIR=rng.normal(size=(36,3)); DIR/=np.linalg.norm(DIR,axis=1,keepdims=True); DIR[:,2]=np.where(rng.random(36)<.75,np.abs(DIR[:,2]),DIR[:,2])
def ombra(P,N):
    out=np.ones(len(P),np.float32)
    for i,(p,n) in enumerate(zip(P,N)):
        p=Vector(p); n=Vector(n); v=t=0.
        for d in DIR:
            c=d[0]*n[0]+d[1]*n[1]+d[2]*n[2]
            if c<.05: continue
            t+=c; dv=Vector(d); o=p+n*.004
            if any(b.ray_cast(o,dv,.28)[0] is not None for b in bvh): continue
            v+=c
        out[i]=v/t if t else 1
    return out
MAT={'testa':'viso','occhi':'occhi','mani':'mani','bocca':'bocca','denti':'denti','lingua':'lingua','abito':'lana','corpetto':'lana','manica_l':'lana','manica_r':'lana','grembiule':'grembiule','cuffia':'lino','gola':'lino','velo':'velo','scarpe':'cuoio','sgabello':'legno'}
VV={k:[] for k in 'pnuowjm'}; GR={}; nv=0
for nome,mat in MAT.items():
    o=O[nome]; me=o.data; P=leggi(o); me.calc_loop_triangles(); uvl=me.uv_layers.active; cn=np.empty(len(me.loops)*3,np.float32); me.corner_normals.foreach_get('vector',cn); cn=cn.reshape(-1,3); cn=np.stack([cn[:,0],cn[:,2],-cn[:,1]],1); vi=np.array([l.vertex_index for l in me.loops]); R=RI[nome] if nome in RI.files else None
    fa=np.empty(len(me.polygons)*3); me.polygons.foreach_get('normal',fa); fa=fa.reshape(-1,3); fa=np.stack([fa[:,0],fa[:,2],-fa[:,1]],1); U=np.zeros((len(me.loops),2))
    if nome in ('testa','occhi'): U=np.stack([R[vi,0]/.200+.5,(R[vi,1]-1.462)/.200+.5],1)
    elif nome=='mani':
        for f in me.polygons:
            vs=list(f.vertices); a,b,c=R[vs[0]],R[vs[1]],R[vs[2]]; fn=np.cross(b-a,c-a); l=np.linalg.norm(fn); fn=fn/(l or 1)
            for li in f.loop_indices: U[li]=uv_mani(R[vi[li]],fn)
    elif uvl: uu=np.empty(len(me.loops)*2,np.float32); uvl.data.foreach_get('uv',uu); U=uu.reshape(-1,2)
    N=normali(o); bl=np.stack([P[:,0],-P[:,2],P[:,1]],1); bn=np.stack([N[:,0],-N[:,2],N[:,1]],1); A=ombra(bl,bn) if nome not in ('bocca','denti','lingua','lingua') else np.ones(len(P))
    if nome in ('corpetto','abito','grembiule','manica_l','manica_r','gola','velo'): A=np.maximum(A,ombra(bl,-bn))      # panni: vale la faccia che vede piu' cielo
    A0=A.copy(); ed=np.array([e.vertices[:] for e in me.edges]); [np.maximum.at(A0,ed[:,0],A0[ed[:,1]]) or np.maximum.at(A0,ed[:,1],A0[ed[:,0]]) for _ in range(2)]
    if nome in ('cuffia','gola','occhi','bocca','denti','lingua','mani','manica_l','manica_r','velo','grembiule','abito'): A0[:]=1
    for _ in range(2):      # sfumata lungo gli spigoli
        ed=np.array([e.vertices[:] for e in me.edges]); s_=np.zeros(len(P)); c_=np.zeros(len(P)); np.add.at(s_,ed[:,0],A[ed[:,1]]); np.add.at(s_,ed[:,1],A[ed[:,0]]); np.add.at(c_,ed.ravel(),1); A=.5*A+.5*s_/np.maximum(c_,1)
    key=np.concatenate([vi[:,None],np.round(U*8192).astype(int),np.round(cn*(24 if nome!='sgabello' else 60)).astype(int)],1); q,ii,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); w=vi[ii]; TL=np.array([t.loops[:] for t in me.loop_triangles]); tv=A0[vi[TL]].max(1)>.004; tv&=~((R[vi[TL],1]+np.clip((R[vi[TL],2]-.090)/.035,0,1)*.022).max(1)<1.404) if nome=='testa' else True;      # il collo nudo non serve mai: sotto c'e' il lino
    T=inv[TL[tv]]      # le facce che non vedono nulla (la nuca sotto il velo, il corpetto sotto la gola) si tolgono
    D=W[nome][w]; D=D if D.shape[1]==NB+4 else np.concatenate([D,np.zeros((len(D),4))],1); top=np.argsort(-D,1)[:,:4]; ww=np.take_along_axis(D,top,1); ww/=ww.sum(1,keepdims=True)
    VV['p'].append(P[w]); VV['n'].append(cn[ii]); VV['u'].append(U[ii]); VV['o'].append(A[w]); VV['w'].append(ww); VV['j'].append(top); M=np.zeros((len(w),len(MORF),3))
    if nome in E: [M.__setitem__((slice(None),MORF.index(k)),giuv(v)[w]) for k,v in E[nome].items()]
    u_=np.unique(T); k_=np.zeros(len(w),int); k_[u_]=np.arange(len(u_)); T=k_[T]; M=M[u_]; [VV[q_].__setitem__(-1,VV[q_][-1][u_]) for q_ in 'pnuowj']; w=w[u_]
    VV['m'].append(M); GR.setdefault(mat,[]).append(T+nv); nv+=len(w); print('# ',nome,len(w),len(T),'ombra',A.min().round(2),A.mean().round(2),flush=True)
V={k:np.concatenate(v) for k,v in VV.items()}; IDX=[]; gruppi=[]
for m,L in GR.items(): t=np.concatenate(L); gruppi.append([m,sum(map(len,IDX))*3,len(t)*3]); IDX.append(t)
IDX=np.concatenate(IDX).astype(np.uint32)
# ---- i gesti (clip.py): pose dense, 30 al secondo, scarti dalla posa seduta
exec(open(QUI+'/clip.py').read()); D1=[q.inverted() for q in P1.D]; Q=[]; clip={}; n0=0
for nome,(dur,giro,fn) in CLIP.items():
    nf=int(round(dur*30))+1; clip[nome]=[n0,nf,int(giro)]; prec=None
    for f in range(nf):
        P=fn(f/30); r=[]
        G=[P.D[i]@D1[i] for i in range(NB)]
        for i in range(NB): q=G[i] if pad[i]<0 else G[pad[i]].inverted()@G[i]; r.append((q.x,q.y,q.z,q.w))
        r=np.array(r); 
        if prec is not None: s_=np.sign((r*prec).sum(1)); r*=np.where(s_==0,1,s_)[:,None]
        prec=r; Q.append(np.concatenate([(np.array(P.p)-np.array(P1.p))*4,r.ravel()]))
    n0+=nf
Q=np.clip(np.round(np.array(Q)*32767),-32767,32767).astype(np.int16)
vm=np.nonzero(np.abs(V['m']).sum((1,2))>1e-6)[0]; blocchi=[('p',np.round(V['p']*16000).astype(np.int16)),('n',np.round(V['n']*127).astype(np.int8)),('u',V['u'].astype(np.float32)),('o',np.round(V['o']*255).astype(np.uint8)),('w',np.round(V['w']*255).astype(np.uint8)),('j',V['j'].astype(np.uint8)),('i',IDX),('mi',vm.astype(np.uint32)),('m',np.round(V['m'][vm]*1e6).astype(np.int16)),('q',Q)]
B=b''; T={}
for n,a in blocchi: B+=b'\0'*(-len(B)%4); T[n]=[len(B),int(a.size)]; B+=a.tobytes()
J=json.dumps(dict(nv=nv,ossa=OSSA+['torce1_l','torce2_l','torce1_r','torce2_r'],padri=pad+[b for b,_ in NT for _ in (0,1)],giunti=[[round(float(x),5) for x in v] for v in list(J1)+[J1[b] for b,_ in NT for _ in (0,1)]],gruppi=gruppi,morf=MORF,clip=clip,t=T)).encode(); J+=b' '*(-len(J)%4); open(USC,'wb').write(b'CAT1'+struct.pack('<I',len(J))+J+B); print('# scritto',USC,len(B)//1024,'KB, vertici',nv,'triangoli',len(IDX))
