# Controllo delle mani: per OGNI fotogramma di ogni gesto recitato (lui e Caterina) misura quel che l'occhio vede per primo quando e' sbagliato, e fallisce (uscita 1) oltre soglia.
# blender -b -P controllo_mani.py -- LAV_SCENA CARTELLA_CATERINA CARTELLA_DATI [nomi: apertura apertura_en tetto caterina] [--tutto]
#   torsione  pronazione o supinazione della mano dal punto neutro (un braccio vero arriva a 85 circa per parte; i nodi di torsione la spargono lungo l'avambraccio)      gomito  quanto l'osso dell'avambraccio e' girato fuori dal cardine del gomito
#   flessione gradi del polso fuori dal suo asse      scatto  gradi che la mano gira in un fotogramma (1/30 s)      strappo  allungamento massimo dei lati di pelle vicino al polso      strozza  raggio del polso rispetto a riposo
#   fuori     mm di pelle della mano che escono dalla manica, dove la manica c'e'      scoperta  mm fra l'orlo della manica e la pelle (se la pelle comincia dopo l'orlo la mano e' staccata)
#   diario    mm di dita dentro il diario      busto  mm di avambraccio o mano dentro il busto
import sys,os; _q=os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])); _a=sys.argv[sys.argv.index('--')+1:]; LAVS,CAT,DATI=_a[:3]; NOMI=[a for a in _a[3:] if not a.startswith('--')] or ['apertura','apertura_en','tetto','caterina']; TUTTO='--tutto' in _a
sys.argv=['x','-P',_q+'/x','--',LAVS,'x']; _t=open(_q+'/attore.py').read(); exec(_t[:_t.index('# la presa della penna')]+_t[_t.index('# ---------------------------------------------------------------- pelle'):_t.index('def esci(')])
SOGLIE=dict(torsione=88,gomito=60,flessione=74,scatto=24,strappo=2.2,strozza=.55,fuori=2.0,scoperta=0,diario=5.0,busto=12)
RG=57.2958
def giro(q,ax):      # parte di q attorno ad ax, in gradi con segno, e il resto
    q=q.normalized(); q=-q if q.w<0 else q; tw=2*math.atan2(Vector((q.x,q.y,q.z)).dot(ax),q.w); tw=(tw+math.pi)%(2*math.pi)-math.pi; sw=q@Quaternion(ax,tw).inverted(); return tw*RG,min(sw.angle,2*math.pi-sw.angle)*RG
def polso(D,l,RP,Jp):      # come vincoli.js: l'avambraccio "pulito" e' quello che il cardine del gomito porta; da li' si contano pronazione della mano (0 = pollice verso la spalla) e quanto si e' girato l'osso dell'avambraccio
    a,b,c,m,i,p=[IX[n+l] for n in ('upperarm_','lowerarm_','hand_','middle_01_','index_01_','pinky_01_')]; f0=(RP[c]-RP[b]).normalized(); u0=(RP[b]-RP[a]).normalized(); h0=u0.cross(f0).normalized(); f=(Jp[c]-Jp[b]).normalized(); u=(Jp[b]-Jp[a]).normalized(); m0=(RP[m]-RP[c]).normalized(); an=u.angle(f); W=D[b].inverted()@D[c]; fl=(W@m0).angle(m0)*RG
    if an<.20: Df=D[b]
    else: Df=(base3(f,u.cross(f))@base3(f0,h0).transposed()).to_quaternion()
    R=Df.inverted()@D[c]; sw=f0.rotation_difference(R@f0); tw=torce_ax(sw.inverted()@R,f0); pf=lambda v:(v-f0*v.dot(f0)).normalized(); x,y=pf(RP[i]-RP[p]),pf(-u0); neu=math.atan2(x.cross(y).dot(f0),x.dot(y)); pr=(tw-neu+math.pi)%(2*math.pi)-math.pi; pr=pr if abs(pr)<3.05 else 3.05; R=Df.inverted()@D[b]; g=torce_ax(R,f0); W=D[b].inverted()@D[c]; sw=f0.rotation_difference(W@f0); return pr*RG,g*RG,fl,torce_ax(sw.inverted()@W,f0)*RG
class Mano:      # la pelle della mano e la manica di un lato: V a riposo della maglia, pesi, facce
    def __init__(s,V,J,W,T,l,RP,pelle_,stoffa_,nodi_):
        b,c=IX['lowerarm_'+l],IX['hand_'+l]; s.l=l; s.ib,s.ic=b,c; m=np.array([n.startswith('hand_'+l) or (n.endswith('_'+l) and n.split('_')[0] in('index','middle','ring','pinky','thumb')) for n in OSSA]); wm=(np.concatenate([m,np.zeros(20,bool)])[J]*W).sum(1); wa=(np.isin(J,[b]+list(nodi_))*W).sum(1); s.pel=pelle_&((wm+wa)>.5)
        ax=(RP[c]-RP[b]).normalized(); s.ax=np.array(ax); s.L=(RP[c]-RP[b]).length; x=np.array(V)-np.array(RP[b]); s.k=x@s.ax; s.r=np.linalg.norm(x-s.k[:,None]*s.ax,axis=1); s.man=stoffa_&((wa+wm)>.5)
        s.V=V; s.J=J; s.W=W; vic=s.pel&(abs(s.k-s.L)<.045); tt=T[(vic[T]).all(1)]; E=np.unique(np.sort(np.concatenate([tt[:,[0,1]],tt[:,[1,2]],tt[:,[2,0]]]),1),axis=0) if len(tt) else np.zeros((0,2),int); d=np.linalg.norm(V[E[:,0]]-V[E[:,1]],axis=1) if len(E) else np.zeros(0); s.E=E[d>.0035]; s.d=d[d>.0035]; s.an=s.pel&(abs(s.k-s.L)<.008); s.dita=pelle_&(wm>.6); s.pol=(s.k<s.L+.004)[s.pel]
    def misura(s,v,Jp,D,x=None):      # v pelle in posa, Jp giunti, x diario (posto, giro, apertura)
        b=np.array(Jp[s.ib]); c=np.array(Jp[s.ic]); ax=(c-b)/np.linalg.norm(c-b); o={}
        o['strappo']=float((np.linalg.norm(v[s.E[:,0]]-v[s.E[:,1]],axis=1)/s.d).max()) if len(s.E) else 1.
        if s.an.any(): p=v[s.an]; h=p.mean(0); q=p-h; q=q-(q@ax)[:,None]*ax; p0=s.V[s.an]; q0=p0-p0.mean(0); q0=q0-(q0@s.ax)[:,None]*s.ax; o['strozza']=float(np.linalg.norm(q,axis=1).mean()/np.linalg.norm(q0,axis=1).mean())
        else: o['strozza']=1.
        o['fuori']=0.; o['scoperta']=0.
        if s.man.any():
            M=v[s.man]-b; km=M@ax; e1=np.cross(ax,[.31,.2,.93]); e1/=np.linalg.norm(e1); e2=np.cross(ax,e1); am=np.arctan2(M@e2,M@e1); rm=np.hypot(M@e2,M@e1); orlo=np.sort(km)[-max(4,len(km)//60)]; P=v[s.pel]-b; kp=P@ax; o['scoperta']=max(0.,float((kp.min()-orlo+.010)*1000)); ok=(kp<orlo-.004)&(kp>km.min())&s.pol; P=P[ok]; kp=kp[ok]; ap=np.arctan2(P@e2,P@e1); rp=np.hypot(P@e2,P@e1); mx=-1.
            for k,a,r in zip(kp,ap,rp):
                z=(abs(km-k)<.012)&(abs((am-a+np.pi)%(2*np.pi)-np.pi)<.30)
                if z.any(): mx=max(mx,r-rm[z].max())
            o['fuori']=max(0.,mx*1000)
        o['diario']=0.
        if x is not None:
            q=Quaternion((x[6],x[3],x[4],x[5])).normalized(); R=np.array(q.to_matrix()); P=(v[s.dita]-np.array(x[:3]))@R; su=.0115 if x[7]<.05 else .006; e=np.minimum.reduce([.050-P[:,0],P[:,0]+.050,su-P[:,1],P[:,1]+.0165,.069-P[:,2],P[:,2]+.069]); o['diario']=max(0.,float(e.max()*1000))
        return o
def corpo(D,Jp,V,J,W,RP,NO=None):
    N=nodi(D,Jp) if NO is None else NO; R=np.array([np.array(q.to_matrix()) for q,_,_ in N]); t=np.array([np.array(j)-R[k]@np.array(RP[i]) for k,(q,i,j) in enumerate(N)]); o=np.zeros_like(V)
    for k in range(4): m=W[:,k]>0; o[m]+=(np.einsum('nab,nb->na',R[J[m,k]],V[m])+t[J[m,k]])*W[m,k][:,None]
    return o
_AB={l:np.nonzero(np.array([n.startswith(('hand_'+l,'lowerarm_'+l)) or (n.endswith('_'+l) and n.split('_')[0] in('index','middle','ring','pinky','thumb')) for n in nd_]))[0][::4] for l in 'lr'}; _ft=[tuple(map(int,f)) for f in TR[tr_[TR].all(1)]]
def affonda(v):      # quanto avambraccio e mano stanno sotto la superficie del busto
    T=BVHTree.FromPolygons([Vector(a) for a in v],_ft); r=[]
    for l in 'lr':
        m=0.
        for i in _AB[l]:
            p=Vector(v[i]); co,no,_,d=T.find_nearest(p,.07)
            if co is not None and (p-co).dot(no)<-.7*d and d>m:
                # dentro davvero solo se anche a raggio, verso fuori, si incontra la stoffa dal rovescio
                h=T.ray_cast(p,no,.09); m=d if h[0] is not None and h[1].dot(no)>0 else m
        r.append(m*1000)
    return r
male=0
def bilancio(nome,R):      # R: righe (tempo, lato, misure). Stampa il peggiore di ogni misura e gli intervalli oltre soglia
    global male; print('MANI',nome,'fotogrammi',len({r[0] for r in R}))
    for l in 'lr':
        A=[r for r in R if r[1]==l]; 
        for k,s in SOGLIE.items():
            val=[(abs(r[2][k]) if k!='strozza' else -r[2][k],r[0]) for r in A if k in r[2]]
            if not val: continue
            p,t=max(val); lim_=-s if k=='strozza' else s; f=[a[1] for a in val if a[0]>lim_+1e-6]; male+=len(f); I=[]
            for x in f:
                if I and x-I[-1][1]<.10: I[-1][1]=x
                else: I.append([x,x])
            print('MANI  ',{'l':'sin','r':'des'}[l],f'{k:10s} peggiore {abs(p):7.2f} a {t:6.2f}  soglia {s:<5}', 'ok' if not f else f'FUORI {len(f)}: '+' '.join(f'{a:.2f}-{b:.2f}' for a,b in I[:14]))
NASCOSTI={'tetto':[(9.55,10.95)]}      # tratti che il gioco non mostra mai: fra la prima e la seconda parte c'e' la mappa
VISTO={'apertura':(-9,11.45),'apertura_en':(-9,11.45),'tetto':(1.0,15.86)}      # quando il diario e' davvero li' (poi ce l'ha la gazza, o sta nella sporta)
def lui(nome):
    B=open(f'{DATI}/{nome}.bin','rb').read(); n0=struct.unpack('<I',B[:4])[0]; h=json.loads(B[4:4+n0]); k=4+n0; n=h['n']; Pz=np.frombuffer(B,'<f4',n*3,k).reshape(n,3)/8000; k+=n*12; X=np.frombuffer(B,'<f4',n*h['px'],k).reshape(n,-1); k+=n*h['px']*4; Q=np.frombuffer(B,'<i2',n*NB*4,k).reshape(n,NB,4)/32767.
    ti=b64('aN','i1').reshape(-1,4)[:,3]; print('tipi',np.unique(ti,return_counts=True)); M=[Mano(VV,JN,WW,TR,l,rip,ti==0,ti==8,(55,56) if l=='l' else (61,62)) for l in 'lr']; R=[]; pr={}
    for i in range(n):
        D=[Quaternion((q[3],q[0],q[1],q[2])).normalized() for q in Q[i]]; P=Posa(D,Vector(Pz[i])); Jp=P.giunti(); v=corpo(D,Jp,VV,JN,WW,rip); u=affonda(v); t=h['t0']+i/h['fps']
        if any(a<t<b for a,b in NASCOSTI.get(nome,())): pr={}; continue
        for z,m in enumerate(M): o=m.misura(v,Jp,D,X[i] if VISTO[nome][0]<t<VISTO[nome][1] else None); o['torsione'],o['gomito'],o['flessione'],_=polso(D,m.l,rip,Jp); q=D[m.ic]; o['scatto']=pr[m.l].rotation_difference(q).angle*RG if m.l in pr else 0; o['scatto']=min(o['scatto'],360-o['scatto']); pr[m.l]=q; o['busto']=u[z]; R.append((t,m.l,o))
    bilancio(nome,R); return R
def lei():
    global ar; sys.argv=['x','--',CAT,'x']; 
    B=open(DATI+'/caterina.bin','rb').read(); nJ=struct.unpack('<I',B[4:8])[0]; H=json.loads(B[8:8+nJ]); o0=8+nJ; nv=H['nv']; T=lambda n,d:np.frombuffer(B,d,H['t'][n][1],o0+H['t'][n][0]); V=T('p','<i2').reshape(-1,3)/16000.; J=T('j','u1').reshape(-1,4).astype(int); W=T('w','u1').reshape(-1,4)/255.; I=T('i','<u4').reshape(-1,3).astype(int); G={g:(a//3,b//3) for g,a,b in H['gruppi']}; Q=T('q','<i2').reshape(-1,3+NB*4)/32767.
    g0=[Vector(v) for v in H['giunti']]; fa=lambda n:np.isin(np.arange(nv),np.unique(I[G[n][0]:G[n][0]+G[n][1]])); mani,lana=fa('mani'),fa('lana')
    d={'__file__':CAT+'/comune.py','__name__':'c'}; exec(open(CAT+'/comune.py').read(),d); P1=d['seduta'](1.); RP=d['rip']; S1=[q.copy() for q in P1.D]
    M=[Mano(V,J,W,I,l,g0,mani,lana,(53,54) if l=='l' else (55,56)) for l in 'lr']
    def nodi_lei(Gq,Jp):
        NO=[(Gq[i],i,Jp[i]) for i in range(NB)]
        for l in 'lr':
            b,c=IX['lowerarm_'+l],IX['hand_'+l]; ax=(g0[c]-g0[b]).normalized(); r=Gq[b].inverted()@Gq[c]; sw=ax.rotation_difference(r@ax); a_=torce_ax(sw.inverted()@r,ax); NO+=[(Gq[b]@Quaternion(ax,a_*k),b,Jp[b]) for k in (.5,1)]
        return NO
    Gr=[q.inverted() for q in S1]; vr=corpo(Gr,RP,V,J,W,g0,nodi_lei(Gr,RP))      # la mano distesa di partenza: da seduta il polso e' gia' piegato e i lati di pelle gia' schiacciati, lo strappo si conta dalla lunghezza piu' grande delle due
    for m in M: m.d=np.maximum(m.d,np.linalg.norm(vr[m.E[:,0]]-vr[m.E[:,1]],axis=1))
    mb=np.array([n in('pelvis','spine_01','spine_02','spine_03') for n in OSSA])
    dom=np.minimum(J[np.arange(nv),W.argmax(1)],NB-1); lf=I[G['lana'][0]:G['lana'][0]+G['lana'][1]]; tb=lf[mb[dom][lf].all(1)]; 
    def loc(n,t): a,k,gi=H['clip'][n]; f=(t*30)%(k-1) if gi else min(t*30,k-1); f0=int(f); f1=min(f0+1,k-1); u=f-f0; A,B_=Q[a+f0],Q[a+f1]; q=[Quaternion((A[3+i*4+3],*A[3+i*4:6+i*4])).normalized().slerp(Quaternion((B_[3+i*4+3],*B_[3+i*4:6+i*4])).normalized(),u) for i in range(NB)]; return q,Vector(A[:3])/4
    def prova(nome,passi):      # passi: elenco di (tempo, rotazioni locali, bacino)
        R=[]; pr={}
        for t,q,p in passi:
            Gq=[None]*NB; Jp=[None]*NB
            for i in ORD:
                if pad[i]<0: Gq[i]=q[i]; Jp[i]=g0[i].copy()
                else: b=g0[i]-g0[pad[i]]+(p if i==IX['pelvis'] else Vector()); Gq[i]=Gq[pad[i]]@q[i]; Jp[i]=Jp[pad[i]]+Gq[pad[i]]@b
            v=corpo(Gq,Jp,V,J,W,g0,nodi_lei(Gq,Jp)); D=[Gq[i]@S1[i] for i in range(NB)]
            for m in M:
                o=m.misura(v,Jp,D); o['torsione'],o['gomito'],o['flessione'],_=polso(D,m.l,RP,Jp); x=D[m.ic]; o['scatto']=pr[m.l].rotation_difference(x).angle*RG if m.l in pr else 0; o['scatto']=min(o['scatto'],360-o['scatto']); pr[m.l]=x.copy(); o.pop('diario'); o['busto']=0; R.append((t,m.l,o))
        bilancio(nome,R); return R
    for n,(a,k,gi) in H['clip'].items(): prova('caterina/'+n,[(f/30,*loc(n,f/30)) for f in range(k)])
    for da,t0,a,tp in (('attesa',2.5,'chiama',.3),('attesa',6.,'chiama',.3),('chiama',3.15,'parla',.4),('parla',1.2,'attesa',.7),('parla',4.,'ascolta',.5),('ascolta',2.,'ceri',.35),('ceri',4.1,'parla',.5),('chiama',2.3,'attesa',.5)):
        L=[]
        for f in range(int(tp*30)+2):
            w=min(1,f/30/tp); w=w*w*(3-2*w); q0,p0=loc(da,t0+f/30); q1,p1=loc(a,f/30); L.append((f/30,[x.slerp(y,w) for x,y in zip(q0,q1)],p1))
        prova(f'caterina/{da}>{a}',L)
for n in NOMI: lei() if n=='caterina' else lui(n)
print('MANI','TUTTO DENTRO LE SOGLIE' if not male else f'FALLITO: {male} misure oltre soglia'); sys.stdout.flush(); os._exit(1 if male else 0)
