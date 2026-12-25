# Movimenti di persone vere: catture della Carnegie Mellon (mocap.cs.cmu.edu, uso libero anche commerciale; versione BVH di B. Hahne) portate sui nostri scheletri.
import numpy as np, os, re
class Bvh:      # posa di riposo = braccia aperte (gli scostamenti), rotazioni del mondo a 120 fotogrammi al secondo
    NOMI={'pelvis':'Hips','spine_01':'LowerBack','spine_02':'Spine','spine_03':'Spine1','neck_01':'Neck','head':'Head','clavicle_l':'LeftShoulder','upperarm_l':'LeftArm','lowerarm_l':'LeftForeArm','hand_l':'LeftHand','thigh_l':'LeftUpLeg','calf_l':'LeftLeg','foot_l':'LeftFoot','ball_l':'LeftToeBase'}
    NOMI.update({k[:-1]+'r':v.replace('Left','Right') for k,v in list(NOMI.items()) if k.endswith('_l')})
    def __init__(s,f):
        t=open(f).read().split('MOTION'); s.n=[]; s.p=[]; s.o=[]; s.c=[]; pila=[]; ult=None
        for r in t[0].split('\n'):
            r=r.split()
            if not r: continue
            if r[0] in('ROOT','JOINT'): s.n.append(r[1]); s.p.append(pila[-1] if pila else -1); s.o.append([0,0,0.]); s.c.append(0); ult=len(s.n)-1
            elif r[0]=='End': ult=-1
            elif r[0]=='{': pila.append(ult)
            elif r[0]=='}': pila.pop()
            elif r[0]=='OFFSET' and ult>=0: s.o[ult]=[float(v) for v in r[1:]]
            elif r[0]=='CHANNELS' and ult>=0: s.c[ult]=int(r[1]); s.ord=r[2:]
        L=t[1].strip().split('\n'); s.dt=float(L[1].split()[-1]); A=np.array(' '.join(L[2:]).split(),float).reshape(len(L)-2,-1); s.o=np.array(s.o); s.N=len(A); R=[None]*len(s.n); P=[None]*len(s.n); k=0
        def as_(i,a): a=np.radians(a)/2; q=np.zeros((len(a),4)); q[:,i]=np.sin(a); q[:,3]=np.cos(a); return q
        for i in range(len(s.n)):
            a=A[:,k:k+s.c[i]]; k+=s.c[i]; tr=a[:,:3] if s.c[i]==6 else None; r=a[:,-3:]; q=qm(qm(as_(2,r[:,0]),as_(1,r[:,1])),as_(0,r[:,2]))      # Z Y X
            if s.p[i]<0: R[i]=q; P[i]=tr
            else: R[i]=qm(R[s.p[i]],q); P[i]=P[s.p[i]]+qv(R[s.p[i]],np.tile(s.o[i],(s.N,1)))
        s.R=np.stack(R,1); s.P=np.stack(P,1); s.ix={n:i for i,n in enumerate(s.n)}; r0=np.zeros((len(s.n),3))
        for i in range(1,len(s.n)): r0[i]=r0[s.p[i]]+s.o[i]
        s.r0=r0; s.g=lambda b:r0[s.ix[s.NOMI[b]]]
def qm(a,b):
    x1,y1,z1,w1=np.moveaxis(np.asarray(a,float),-1,0); x2,y2,z2,w2=np.moveaxis(np.asarray(b,float),-1,0)
    return np.stack([w1*x2+x1*w2+y1*z2-z1*y2,w1*y2-x1*z2+y1*w2+z1*x2,w1*z2+x1*y2-y1*x2+z1*w2,w1*w2-x1*x2-y1*y2-z1*z2],-1)
def qv(q,v): q=np.asarray(q,float); v=np.asarray(v,float); u=q[...,:3]; w=q[...,3:]; t=2*np.cross(u,v); return v+w*t+np.cross(u,t)
# ---- dal file allo scheletro: fun riceve gli attrezzi di anima.py (A) e restituisce rotazioni in piu' e bacino, passo in +z
def slerpq(a,b,k): b=np.where((a*b).sum(-1,keepdims=True)<0,-b,b); q=a*(1-k)+b*k; return q/np.linalg.norm(q,axis=-1,keepdims=True)
_letti={}
def porta(A,C,f):
    if f not in _letti: _letti[f]=Bvh(f)
    b=_letti[f]; O=A['OSSA']; IX=A['IX']; r=C.r; t=lambda n:r[IX[n]]; p=b.g; tra=A['tra']; Z=np.tile([0,0,0,1.],(len(O),1)); z=tra(t('neck_01')-t('pelvis'),p('neck_01')-p('pelvis'))
    for n in ('spine_01','spine_02','spine_03'): Z[IX[n]]=z
    Z[IX['neck_01']]=tra(t('head')-t('neck_01'),b.r0[b.ix['Head']]-b.r0[b.ix['Neck']])
    for l,L,sg in (('l','Left',1),('r','Right',-1)):
        for x,y in (('clavicle','upperarm'),('upperarm','lowerarm'),('lowerarm','hand'),('thigh','calf'),('calf','foot')): Z[IX[f'{x}_{l}']]=tra(t(f'{y}_{l}')-t(f'{x}_{l}'),p(f'{y}_{l}')-p(f'{x}_{l}'))
        Z[IX['clavicle_'+l]]=z      # la spalla tiene la sua discesa naturale: allineata alla cattura sembrava alzata
        m=A['mano'](C,l,[sg,0,0],[0,-1,0])[0]; 
        for n in O:
            if n.endswith('_'+l) and (n[:-2] in('hand',) or n[:3] in('ind','mid','rin','pin','thu')): Z[IX[n]]=m
        # gomito: con la braccia tese in riposo la cerniera va dritta in avanti
        v=lambda g:(g(f'ball_{l}')-g(f'foot_{l}'))*np.array([1,0,1]); Z[IX[f'foot_{l}']]=Z[IX[f'ball_{l}']]=tra(v(t),v(p))
    D=np.zeros((b.N,len(O),4)); D[...,3]=1
    for i,n in enumerate(O):
        if n=='Root': continue
        if n[:8]=='clavicle': D[:,i]=qm(D[:,IX['spine_03']],qm(b.R[:,b.ix[b.NOMI['spine_03']]]*np.array([-1,-1,-1,1]),b.R[:,b.ix[b.NOMI[n]]])); D[:,i]=qm(D[:,i],np.array([0,0,(-1 if n[-1]=='l' else 1)*np.sin(.06),np.cos(.06)])); continue      # sette gradi piu' basse: in riposo il modello le tiene per le braccia aperte
        l=n[-1]; q=n if n in b.NOMI else 'hand_'+l; D[:,i]=qm(b.R[:,b.ix[b.NOMI[q]]],Z[i])
    leg=lambda g:np.linalg.norm(g('thigh_l')-g('calf_l'))+np.linalg.norm(g('calf_l')-g('foot_l')); k=leg(t)/leg(p); an=(b.P[:,b.ix['LeftUpLeg']]+b.P[:,b.ix['RightUpLeg']])/2*k; me=(t('thigh_l')+t('thigh_r'))/2-t('pelvis'); P=an-qv(D[:,IX['pelvis']],np.tile(me,(b.N,1)))
    return D,P,b.dt
def _gira(D,P,a): q=np.array([0,np.sin(a/2),0,np.cos(a/2)]); return qm(q,D),qv(q,P)
def _fermo(D): D=D.copy(); D[:,0]=[0,0,0,1]; return D
def _pos(A,C,D,P):
    m=A['Mov'](C,D,P); return m.pos()
def _suolo(A,C,D,P):      # il piede piu' basso tocca terra
    T=_pos(A,C,D,P); IX=A['IX']; r=C.r; h=np.minimum((T[:,[IX['foot_l'],IX['foot_r']],1]-r[IX['foot_l']][1]).min(1),(T[:,[IX['ball_l'],IX['ball_r']],1]-r[IX['ball_l']][1]).min(1)); return h
def ciclo(A,C,f,n=33,per=None,lato=0):      # un passo doppio che si richiude, dal centro della ripresa
    D,P,dt=porta(A,C,f); IX=A['IX']; V=P[len(P)*3//10:len(P)*8//10]; w=V[-1]-V[0]; a=-np.arctan2(w[0],w[2]); D,P=_gira(D,P,a); T=_pos(A,C,D,P); X=T-P[:,None]*np.array([1,0,1]); js=[IX[q] for q in('foot_l','foot_r','calf_l','calf_r','hand_l','hand_r','lowerarm_l','lowerarm_r','head','spine_03')]; X=X[:,js]; F=X[:,0,2]
    T0=int((per or 1.1)/dt); m=None; vel=np.gradient(X,axis=0)/dt; att=np.linalg.norm(np.gradient(P[:,[0,2]],axis=0),axis=1)/dt; vm=np.median(att[len(P)//4:len(P)*3//4])
    for i in range(3,len(P)-int(T0*.75)-3,2 if len(P)<700 else 5):
        for j in range(i+int(T0*.75),min(len(P)-3,i+int(T0*1.3))):
            e=np.linalg.norm(X[i]-X[j],axis=1).mean()+.05*np.linalg.norm(vel[i]-vel[j],axis=1).mean()+.25*abs(np.hypot(P[j,2]-P[i,2],P[j,0]-P[i,0])/((j-i)*dt)-vm)
            if m is None or e<m[0]: m=(e,i,j)
    e,i,j=m; per=(j-i)*dt; w=P[j]-P[i]; D,P=_gira(D[i:j+1],P[i:j+1],-np.arctan2(w[0],w[2])); D,P=_chiudi(A,C,D,P,n,True); F=_pos(A,C,D,P)[:-1,IX['foot_l'],2]; k=int(F.argmax()); D=np.concatenate([D[k:-1],D[:k+1]]); P=np.concatenate([P[k:-1],P[:k+1]]); return D,P,float(np.hypot(w[0],w[2])),per,e
def _chiudi(A,C,D,P,n,passo):      # toglie la deriva, richiude il giro, ricampiona
    m=len(D); k=np.linspace(0,1,m); D=D.copy()
    for q in range(1,m): D[q]=np.where((D[q]*D[q-1]).sum(-1,keepdims=True)<0,-D[q],D[q])
    e=qm(D[0],D[-1]*np.array([-1,-1,-1,1])); I=np.zeros_like(e); I[...,3]=1; D=np.stack([qm(slerpq(I,e,a),D[q]) for q,a in enumerate(k)]); P=P-(P[-1]-P[0])*k[:,None]; P=P*np.array([1,1,1]); P[:,0]-=P[:,0].mean(); P[:,2]-=P[:,2].mean()
    t=np.linspace(0,m-1,n); i=np.minimum(t.astype(int),m-2); u=(t-i)[:,None]; D=slerpq(D[i],D[i+1],u[...,None]); P=P[i]*(1-u)+P[i+1]*u; D=_fermo(D); P[:,1]-=np.percentile(_suolo(A,C,D,P),8); return D,P
# toglie le pendenze fisse di chi e' stato ripreso (testa storta, collo tirato indietro, busto troppo piegato) e lascia intatto il movimento
def raddrizza(A,D,busto=None,forza=1.,largo=0.):
    IX=A['IX']; O=A['OSSA']; D=D.copy(); assev=lambda i,a:np.array([np.sin(a/2) if k==i else 0. for k in range(3)]+[np.cos(a/2)])
    def corr(b,giu,gir):      # rotazione costante che porta la media dell'osso alla pendenza voluta
        u=qv(D[:,IX[b]],np.tile([0,1.,0],(len(D),1))).mean(0); f=qv(D[:,IX[b]],np.tile([0,0,1.],(len(D),1))).mean(0); y=-np.arctan2(f[0],f[2])*gir; q=assev(1,y); u=qv(q,u); u/=np.linalg.norm(u); av=np.arctan2(u[2],u[1]) if giu is None else giu; t=np.array([0,np.sin(av),np.cos(av)])[[0,2,1]]; return qm(A['tra'](u,t),q)
    def app(b,q): D[:,IX[b]]=qm(slerpq(np.array([[0,0,0,1.]]),q[None],forza)[0],D[:,IX[b]])
    for b,k in (('pelvis',.35),('spine_01',.8),('spine_02',.9),('spine_03',1.)):
        q=corr(b,None if busto is None else busto*k,1.); app(b,q)
    for n in O:
        if n[:5] in('clavi','upper','lower') or n[:4]=='hand' or n[:3] in('ind','mid','rin','pin','thu'): app(n,q)
    app('neck_01',corr('neck_01',-.13 if busto is None else busto*.45-.13,1.)); app('head',corr('head',.0,1.))
    if largo:      # braccia un po' scostate, per non entrare nella gonna; solo quando pendono
        for l,g in (('l',1),('r',-1)):
            d=qv(D[:,IX['upperarm_'+l]],np.tile([g*.55,-.83,0],(len(D),1))); k=np.clip((-d[:,1]-.55)/.35,0,1)*largo*g; q=np.stack([0*k,0*k,np.sin(k/2),np.cos(k/2)],1)
            for n in O:
                if n.endswith('_'+l) and (n[:5] in('upper','lower') or n[:4]=='hand' or n[:3] in('ind','mid','rin','pin','thu')): D[:,IX[n]]=qm(q,D[:,IX[n]])
    return D
def attesa(A,C,f,sec,da=0,a=1e9,fps=24):      # un tratto fermo che si richiude da solo
    D,P,dt=porta(A,C,f); IX=A['IX']; z=8; D=D[::1]; i0=max(0,int(da/dt)); i1=min(len(D),int(a/dt)); D,P=D[i0:i1],P[i0:i1]; an=[]; 
    v=qv(D[:,IX['pelvis']],np.tile([0,0,1.],(len(D),1))); D,P=_gira(D,P,-np.arctan2(v[:,0].mean(),v[:,2].mean())); T=_pos(A,C,D,P)[:,[IX[q] for q in('foot_l','foot_r','hand_l','hand_r','head','pelvis','lowerarm_l','lowerarm_r')]]; L=int(sec/dt); m=None
    for i in range(0,len(D)-int(L*.8),z):
        for j in range(i+int(L*.8),min(len(D),i+int(L*1.2)),z):
            e=np.linalg.norm(T[i]-T[j],axis=1); e=e.mean()+2*e[:2].max()
            if m is None or e<m[0]: m=(e,i,j)
    e,i,j=m; n=int(round(sec*fps))+1; return _chiudi(A,C,D[i:j+1],P[i:j+1],n,False)+(0,(j-i)*dt,e)
def tratto(A,C,f,da,a,fps=24):      # un pezzo che si fa una volta sola, in avanti lungo +z; resta sul posto, il cammino e' a parte
    D,P,dt=porta(A,C,f); i,j=int(da/dt),min(len(D),int(a/dt)); D,P=D[i:j],P[i:j]; w=P[-1]-P[0]; D,P=_gira(D,P,-np.arctan2(w[0],w[2])); n=int(round((j-i)*dt*fps))+1; m=len(D); t=np.linspace(0,m-1,n); q=np.minimum(t.astype(int),m-2); u=(t-q)[:,None]; D=_fermo(slerpq(D[q],D[q+1],u[...,None])); P=P[q]*(1-u)+P[q+1]*u; P[:,1]-=min(_suolo(A,C,D,P)[0],_suolo(A,C,D,P)[-1]); cam=P[:,2]-P[0,2]; P=P.copy(); P[:,2]=0; P[:,0]-=P[:,0].mean(); return D,P,cam
if __name__=='__main__':
    import sys,glob
    for f in sorted(sys.argv[1:]):
        try: b=Bvh(f)
        except Exception as e: print(f,e); continue
        leg=np.linalg.norm(b.r0[b.ix['LeftUpLeg']]-b.r0[b.ix['LeftLeg']])+np.linalg.norm(b.r0[b.ix['LeftLeg']]-b.r0[b.ix['LeftFoot']]); k=.87/leg; H=b.P[:,0]*k; v=np.linalg.norm(np.diff(H[::12,[0,2]],axis=0),axis=1)/(12*b.dt); y=b.P[:,b.ix['LeftFoot'],1]*k; yy=y-y.mean(); F=np.abs(np.fft.rfft(yy*np.hanning(len(yy)),8192)); fr=np.fft.rfftfreq(8192,b.dt); c=fr[30:][F[30:].argmax()]; print(os.path.basename(f),round(b.N*b.dt,1),'s v',np.round(np.percentile(v,[10,50,90]),1),'ciclo',round(1/c,2),'s y bacino',np.round([H[:,1].min(),H[:,1].max()],2))
