# Movimenti: dalle raccolte CC0 di Quaternius agli scheletri di uomo, donna e bimbo; piu' i gesti di mestiere costruiti qui.
# Ogni osso tiene la rotazione "in piu'" rispetto al riposo, in coordinate del personaggio: pelle = T(p) D T(-riposo).
import json, struct, sys, os, numpy as np
from math import sin, cos, pi
LAV,OUT=sys.argv[1],sys.argv[2]
FPS=24
def qm(a,b):
    a,b=np.asarray(a,float),np.asarray(b,float); x1,y1,z1,w1=np.moveaxis(a,-1,0); x2,y2,z2,w2=np.moveaxis(b,-1,0)
    return np.stack([w1*x2+x1*w2+y1*z2-z1*y2,w1*y2-x1*z2+y1*w2+z1*x2,w1*z2+x1*y2-y1*x2+z1*w2,w1*w2-x1*x2-y1*y2-z1*z2],-1)
qi=lambda q:np.asarray(q)*np.array([-1,-1,-1,1.])
def qv(q,v): q=np.asarray(q,float); v=np.asarray(v,float); u=q[...,:3]; w=q[...,3:]; t=2*np.cross(u,v); return v+w*t+np.cross(u,t)
def norm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def tra(a,b):   # rotazione minima da a verso b
    a,b=norm(np.asarray(a,float)),norm(np.asarray(b,float)); c=np.cross(a,b); d=np.sum(a*b,-1,keepdims=True); q=np.concatenate([c,1+d],-1)
    n=np.linalg.norm(q,axis=-1,keepdims=True); return np.where(n<1e-6,np.array([0,1.,0,0]),q/np.maximum(n,1e-9))
def asse(a,t): a=norm(np.asarray(a,float)); t=np.asarray(t,float)[...,None]; return np.concatenate([a*np.sin(t/2)*np.ones_like(t),np.cos(t/2)],-1)
def qmat(m):
    m=np.asarray(m); w=np.sqrt(max(0,1+m[0,0]+m[1,1]+m[2,2]))/2; x=np.sqrt(max(0,1+m[0,0]-m[1,1]-m[2,2]))/2; y=np.sqrt(max(0,1-m[0,0]+m[1,1]-m[2,2]))/2; z=np.sqrt(max(0,1-m[0,0]-m[1,1]+m[2,2]))/2
    return np.array([np.copysign(x,m[2,1]-m[1,2]),np.copysign(y,m[0,2]-m[2,0]),np.copysign(z,m[1,0]-m[0,1]),w])
def quadro(d,n): d=norm(d); s=norm(np.cross(n,d)); return np.stack([d,np.cross(d,s)*-1*-1,s],1)
SK=json.load(open(LAV+'/scheletri.json')); OSSA=[o['n'] for o in SK['uomo']['ossa']]; PAD=[OSSA.index(o['p']) if o['p'] else -1 for o in SK['uomo']['ossa']]; IX={n:i for i,n in enumerate(OSSA)}
ORD=[]; 
while len(ORD)<len(OSSA): ORD+= [i for i in range(len(OSSA)) if i not in ORD and (PAD[i]<0 or PAD[i] in ORD)]
src=lambda n:{'head':'Head','Root':'root'}.get(n,n)
def nomi(n):   # la prima raccolta usa i nomi di Rigify
    if not n.startswith('DEF-'): return n
    n=n[4:]; l=''
    if n[-2:] in('.L','.R'): l='_'+n[-1].lower(); n=n[:-2]
    n={'head':'Head','neck':'neck_01','hips':'pelvis','shoulder':'clavicle','upper_arm':'upperarm','forearm':'lowerarm','thigh':'thigh','shin':'calf','foot':'foot','toe':'ball','hand':'hand','spine.001':'spine_01','spine.002':'spine_02','spine.003':'spine_03'}.get(n,n).replace('f_','').replace('.','_')
    return n+l
class Lib:
    def __init__(s,f):
        b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; s.j=json.loads(b[20:20+n]); s.b=b[28+n:]; s.N=s.j['nodes']; s.ix={nomi(q['name']):i for i,q in enumerate(s.N)}; s.pad={}
        for i,q in enumerate(s.N):
            for c in q.get('children',[]): s.pad[c]=i
        s.an={a['name']:a for a in s.j['animations']}; s.r=s.fk({})
    def acc(s,i):
        a=s.j['accessors'][i]; v=s.j['bufferViews'][a['bufferView']]; k={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); return np.frombuffer(s.b,np.float32,a['count']*k,o).reshape(-1,k).astype(float)
    def fk(s,P,n=1):
        R={}; T={}
        def g(i):
            if i in R: return
            q=s.N[i]; t,r=P.get(i,(None,None)); t=np.tile(q.get('translation',[0,0,0.]),(n,1)) if t is None else t; r=np.tile(q.get('rotation',[0,0,0,1.]),(n,1)) if r is None else r
            if i in s.pad: p=s.pad[i]; g(p); R[i]=qm(R[p],r); T[i]=T[p]+qv(R[p],t)
            else: R[i]=r; T[i]=t
        for i in s.ix.values(): g(i)
        return R,T
    def clip(s,nome):
        a=s.an[nome]; D=max(s.acc(q['input'])[-1,0] for q in a['samplers']); n=max(2,int(round(D*FPS))+1); tt=np.linspace(0,D,n); P={}
        for c in a['channels']:
            i=c['target']['node']; k=c['target']['path']; 
            if k=='scale': continue
            S=a['samplers'][c['sampler']]; t=s.acc(S['input'])[:,0]; v=s.acc(S['output'])
            if k=='rotation':
                v=v.copy()
                for m in range(1,len(v)):
                    if (v[m]*v[m-1]).sum()<0: v[m]*=-1
            w=np.stack([np.interp(tt,t,v[:,m]) for m in range(v.shape[1])],1); 
            if k=='rotation': w=norm(w)
            o=P.setdefault(i,[None,None]); o[0 if k=='translation' else 1]=w
        return s.fk({k:tuple(v) for k,v in P.items()},n)
L1=Lib(LAV+'/../dl/ual1/Animation Library[Standard]/Godot/AnimationLibrary_Godot_Standard.glb'); L2=Lib(LAV+'/../dl/ual2/Universal Animation Library 2 [Standard]/Unreal-Godot/UAL2_Standard.glb')
class Corpo:
    def __init__(s,n):
        q=SK[n]['ossa']; s.r=np.array([o['t'] for o in q]); s.r[0]=0; s.c=np.array([o['c'] for o in q]); s.n=n
        s.A={}; 
        for L in (L1,L2):
            R,T=L.r; p=lambda b:T[L.ix[src(b)]][0]; t=lambda b:s.r[IX[b]]; A=np.tile([0,0,0,1.],(len(OSSA),1))
            z=tra(t('neck_01')-t('pelvis'),p('neck_01')-p('pelvis'))
            for b in ('spine_01','spine_02','spine_03'): A[IX[b]]=z
            A[IX['neck_01']]=tra(t('head')-t('neck_01'),p('Head' if False else 'head')-p('neck_01'))
            # verso di ogni osso: verso il figlio che lo continua
            for l in 'lr':
                for a,b in [('clavicle','upperarm'),('upperarm','lowerarm'),('lowerarm','hand'),('thigh','calf'),('calf','foot')]: A[IX[f'{a}_{l}']]=tra(t(f'{b}_{l}')-t(f'{a}_{l}'),p(f'{b}_{l}')-p(f'{a}_{l}'))
                fr=lambda g:quadro(g(f'middle_01_{l}')-g(f'hand_{l}'),np.cross(g(f'index_01_{l}')-g(f'pinky_01_{l}'),g(f'middle_01_{l}')-g(f'hand_{l}')))
                A[IX[f'hand_{l}']]=qmat(fr(p)@fr(t).T)
                for d in ('index','middle','ring','pinky'):
                    nn=lambda g,a,b:quadro(g(b)-g(a),np.cross(g(f'index_01_{l}')-g(f'pinky_01_{l}'),g(b)-g(a)))
                    for k in (1,2,3):
                        a,b=(f'{d}_0{k}_{l}',f'{d}_0{k+1}_{l}') if k<3 else (f'{d}_02_{l}',f'{d}_03_{l}'); A[IX[f'{d}_0{k}_{l}']]=qmat(nn(p,a,b)@nn(t,a,b).T)
                for k in (1,2,3):
                    a,b=(f'thumb_0{k}_{l}',f'thumb_0{k+1}_{l}') if k<3 else (f'thumb_02_{l}',f'thumb_03_{l}'); A[IX[f'thumb_0{k}_{l}']]=qm(tra(qv(A[IX[f'hand_{l}']],t(b)-t(a)),p(b)-p(a)),A[IX[f'hand_{l}']])
                v=lambda g:(lambda d:d*np.array([1,0,1]))(g(f'ball_{l}')-g(f'foot_{l}')); A[IX[f'foot_{l}']]=A[IX[f'ball_{l}']]=tra(v(t),v(p))
            s.A[id(L)]=A
        s.gamba=lambda g:np.linalg.norm(g('thigh_l')-g('calf_l'))+np.linalg.norm(g('calf_l')-g('foot_l'))
    def porta(s,L,nome):
        R,T=L.clip(nome); R0,T0=L.r; n=len(T[0]); D=np.zeros((n,len(OSSA),4)); A=s.A[id(L)]
        for i,b in enumerate(OSSA): k=L.ix[src(b)]; D[:,i]=qm(qm(R[k],qi(R0[k])),A[i])
        g=lambda b:T0[L.ix[src(b)]][0]; k=s.gamba(lambda b:s.r[IX[b]])/s.gamba(g); pv=L.ix['pelvis']; rt=L.ix['root']; hip0=T0[pv][0]
        root=T[rt]*k; P=(T[pv]-T[rt]-hip0)*k+s.r[IX['pelvis']]; D[:,0]=[0,0,0,1]
        return Mov(s,D,P,root)
class Mov:
    def __init__(s,C,D,P,root=None): s.C,s.D,s.P,s.root=C,D,P,root if root is not None else np.zeros_like(P)
    def copia(s): return Mov(s.C,s.D.copy(),s.P.copy(),s.root.copy())
    def ripeti(s,n):   # ricampiona su n fotogrammi, in ciclo
        m=len(s.D)-1; t=np.linspace(0,m,n); i=np.minimum(t.astype(int),m-1); f=(t-i)[:,None]; a,b=s.D[i],s.D[i+1]; b=np.where((a*b).sum(-1,keepdims=True)<0,-b,b); return Mov(s.C,norm(a*(1-f[...,None])+b*f[...,None]),s.P[i]*(1-f)+s.P[i+1]*f)
    def pos(s):
        T=np.zeros(s.D.shape[:2]+(3,)); C=s.C
        for i in ORD:
            if OSSA[i]=='pelvis': T[:,i]=s.P
            elif PAD[i]>=0: T[:,i]=T[:,PAD[i]]+qv(s.D[:,PAD[i]],C.r[i]-C.r[PAD[i]])
        return T
    def gira(s,osso,q,figli=True):   # q in piu', in coordinate del personaggio, sull'osso e su cio' che regge
        i0=IX[osso]; giu=[i0]
        if figli:
            for i in ORD:
                if PAD[i] in giu: giu.append(i)
        for i in giu: s.D[:,i]=qm(q,s.D[:,i])
        return s
    def arto(s,rad,bers,polo,mano=None,peso=1.):   # due ossa: braccio (upperarm,lowerarm,hand) o gamba (thigh,calf,foot)
        a,b,c=[IX[x] for x in rad]; bers=np.broadcast_to(bers,(len(s.D),3)); polo=np.broadcast_to(polo,(len(s.D),3)); T=s.pos(); A=T[:,a]; r=s.C.r; l1=np.linalg.norm(r[b]-r[a]); l2=np.linalg.norm(r[c]-r[b]); v=bers-A; d=np.clip(np.linalg.norm(v,axis=1),.05,(l1+l2)*.997)[:,None]; u=norm(v); k=(l1*l1+d*d-l2*l2)/(2*d); h=np.sqrt(np.maximum(l1*l1-k*k,0)); p=polo-(polo*u).sum(1,keepdims=True)*u; G=A+u*k+norm(p)*h; F=A+u*d
        for i,x,y,q in ((a,A,G,r[b]-r[a]),(b,G,F,r[c]-r[b])): cur=qv(s.D[:,i],q); z=tra(cur,y-x); n=qm(z,s.D[:,i]); s.D[:,i]=n
        if mano is not None:
            old=s.D[:,c].copy(); new=np.broadcast_to(mano,old.shape); dl=qm(new,qi(old)); s.D[:,c]=new
            for i in range(len(OSSA)):
                k=i
                while k>=0 and k!=c: k=PAD[k]
                if k==c and i!=c: s.D[:,i]=qm(dl,s.D[:,i])
        return s
    def tese(s,l,verso):   # dita unite e tese in una direzione, pollice accostato
        r=s.C.r; hd=s.D[:,IX[f'hand_{l}']]; v=norm(np.array(verso,float)); q=norm(np.array([0,.93,.12]))
        for d in ('index','middle','ring','pinky','thumb'):
            for k in (1,2,3):
                a,b=(f'{d}_0{k}_{l}',f'{d}_0{k+1}_{l}') if k<3 else (f'{d}_02_{l}',f'{d}_03_{l}'); s.D[:,IX[f'{d}_0{k}_{l}']]=qm(tra(qv(hd,r[IX[b]]-r[IX[a]]),np.broadcast_to(q if d=='thumb' else v,(len(hd),3))),hd)
        return s
    def dita(s,l,x):   # x: 0 mano aperta, 1 pugno; angoli attorno alla cerniera delle dita
        r=s.C.r; ac=norm(r[IX[f'index_01_{l}']]-r[IX[f'pinky_01_{l}']]); hd=s.D[:,IX[f'hand_{l}']]; seg=1 if l=='l' else -1
        palmo=norm(np.cross(ac,r[IX[f'middle_01_{l}']]-r[IX[f'hand_{l}']]))*(1 if l=='l' else -1); 
        for d in ('index','middle','ring','pinky'):
            tot=0
            for k,g in ((1,.95),(2,1.45),(3,.8)): tot+=g*x; s.D[:,IX[f'{d}_0{k}_{l}']]=qm(hd,asse(ac,tot*CHIUDI[l]))
        s.D[:,IX[f'thumb_01_{l}']]=qm(hd,asse(r[IX[f'middle_01_{l}']]-r[IX[f'hand_{l}']],.45*x*seg)); 
        for k in (2,3): s.D[:,IX[f'thumb_0{k}_{l}']]=s.D[:,IX[f'thumb_01_{l}']]
        return s
    def viva(s,x,polso=.5):   # mano rilassata: polso che non scatta, torsione divisa con l'avambraccio, dita accostate che si chiudono a scalare dal mignolo all'indice, pollice verso il palmo
        r=s.C.r; I=np.array([-1,-1,-1,1.]); y=np.array([0,0,0,1.])
        for l in 'lr':
            a,h=IX['lowerarm_'+l],IX['hand_'+l]; ax=norm(r[h]-r[a]); q=qm(s.D[:,a]*I,s.D[:,h]); q=q*np.sign(q[:,3:]+1e-9); an=2*np.arccos(np.clip(q[:,3],-1,1)); k=np.minimum(polso,.52/np.maximum(an,1e-3)); q=catture.slerpq(np.tile(y,(len(q),1)),q,k[:,None])
            if len(q)>9:
                w=np.hanning(9)[1:-1]; w/=w.sum(); p=np.concatenate([q[-4:-1],q,q[1:4]]) if np.abs(s.D[0]-s.D[-1]).max()<.02 else np.concatenate([q[:1]]*3+[q]+[q[-1:]]*3); q=np.stack([np.convolve(p[:,i],w,'valid') for i in range(4)],1); q=norm(q)
            tw=2*np.arctan2(q[:,:3]@ax,q[:,3])*.45; nuovo=qm(s.D[:,a],q); s.D[:,a]=qm(s.D[:,a],asse(ax,tw)); s.D[:,h]=nuovo
            R=lambda n:r[IX[f'{n}_{l}']]; ac=norm(R('index_01')-R('pinky_01')); dm=norm(R('middle_02')-R('middle_01')); pn=norm(np.cross(ac,dm))
            for d,f in (('index',.72),('middle',.95),('ring',1.1),('pinky',1.2)):
                v=R(d+'_02')-R(d+'_01'); v=norm(v-pn*(v@pn)); m=norm(dm-pn*(dm@pn)); ap=np.arctan2(np.cross(v,m)@pn,v@m)*.8; b=asse(pn,ap); tot=0
                for k,g in ((1,.62),(2,1.05),(3,.6)): tot+=g*x*f; s.D[:,IX[f'{d}_0{k}_{l}']]=qm(nuovo,qm(asse(ac,tot*CHIUDI[l]),b))
            # pollice: si accosta all'indice e scende verso il palmo
            t=norm(R('thumb_02')-R('thumb_01')); giu=np.cross(ac*CHIUDI[l],dm); meta=norm(dm*.80+ac*.34+giu*.42); q1=tra(t,norm(t*.45+meta*.55)); s.D[:,IX['thumb_01_'+l]]=qm(nuovo,q1); t2=norm(R('thumb_03')-R('thumb_02')); q2=tra(t2,norm(t2*.35+norm(dm*.9+giu*.35+ac*.1)*.65)); s.D[:,IX['thumb_02_'+l]]=qm(nuovo,q2); s.D[:,IX['thumb_03_'+l]]=qm(nuovo,q2)
        return s
CHIUDI={'l':-1,'r':1}      # le due mani sono speculari: la cerniera gira al contrario
def braccio(l): return (f'upperarm_{l}',f'lowerarm_{l}',f'hand_{l}')
def mano(C,l,dita,palmo):   # orientamento della mano: verso delle dita e verso del palmo
    r=C.r; a=r[IX[f'middle_01_{l}']]-r[IX[f'hand_{l}']]; b=r[IX[f'index_01_{l}']]-r[IX[f'pinky_01_{l}']]; n=np.cross(b,a)*(1 if l=='r' else -1)
    dita=np.atleast_2d(np.asarray(dita,float)); palmo=np.broadcast_to(np.atleast_2d(np.asarray(palmo,float)),dita.shape); return np.stack([qmat(quadro(d,p)@quadro(a,n).T) for d,p in zip(dita,palmo)])

# ---- gesti di mestiere
def onda(n,f=1,fase=0): return np.sin(np.linspace(0,2*pi*f,n)+fase)
def stk(*v): n=max(np.size(x) for x in v); return np.stack([np.broadcast_to(np.asarray(x,float),n) for x in v],1)
def calmo(C,m,busto=.75,largo=.105):      # in piedi e dritti, piedi sotto le anche: le raccolte per videogiochi hanno tutti la guardia alta
    n=len(m.D); m=m.copia(); P=C.r[IX['pelvis']].copy(); o=np.sin(np.linspace(0,2*pi,n)); m.P=P+np.stack([.012*o,-.012+.003*np.sin(np.linspace(0,4*pi,n)),0*o],1); y=np.array([0,0,0,1.])
    def verso(b,k,tutti):      # raddrizza un osso e trascina cio' che regge
        c=m.D[:,IX[b]]; c=np.where(c[:,3:]<0,-c,c); m.gira(b,qm(norm(c*(1-k)+y*k),qi(c)))
    for b,k in (('pelvis',1.),('spine_01',busto),('spine_02',busto*.6),('neck_01',.7),('head',.75)): verso(b,k,1)
    for l,sg in (('l',1),('r',-1)):
        r=C.r; h=r[IX['foot_'+l]][1]; f=qm(asse([0,1,0],np.array([sg*.22]))[0],[0,0,0,1.]); m.arto((f'thigh_{l}',f'calf_{l}',f'foot_{l}'),np.array([sg*largo,h,.02 if l=='l' else -.03]),[sg*.25,0,1],f)
    return m
def passo_vero(C): D,P,*_=catture.ciclo(globals(),C,CMU+CICLI['cammina'][C.n!='uomo']+'.bvh',33,1.1); D=catture.raddrizza(globals(),D,.045); m=Mov(C,D,P); m.viva(.48); return m
def gesti(C):
    P=lambda n,L=L1:passo_vero(C).copia() if n=='Walk_Loop' else calmo(C,C.porta(L,n)) if n in('Idle_Loop',) else C.porta(L,n); M={}; r=C.r; h=r[IX['head']]; sp=r[IX['upperarm_l']]; al=np.linalg.norm(r[IX['upperarm_l']]-r[IX['lowerarm_l']])+np.linalg.norm(r[IX['lowerarm_l']]-r[IX['hand_l']]); k=al/.52
    # cesta sul capo, una mano la tiene
    m=P('Walk_Loop').ripeti(33); T=m.pos(); t=T[:,IX['head']]; m.arto(braccio('l'),t+np.array([.17*k,.17*k,.02]),[1,.2,-.3],mano(C,'l',[-.25,.95,.1],[-1,-.2,0])); m.dita('l',.25); q=qi(m.D[:,IX['head']]); m.gira('head',q); M['testa']=m
    m=P('Idle_Loop'); T=m.pos(); t=T[:,IX['head']]; m.arto(braccio('l'),t+np.array([.17*k,.17*k,.02]),[1,.2,-.3],mano(C,'l',[-.25,.95,.1],[-1,-.2,0])); m.dita('l',.25); M['testa_ferma']=m; m=P('Idle_Loop'); m.D=catture.raddrizza(globals(),m.D,-.02); [m.gira('upperarm_'+l,np.array([-np.sin(.04),0,0,np.cos(.04)])) for l in 'lr']; M['fermo_e']=m
    # secchio o fagotto in una mano
    m=P('Walk_Loop').ripeti(31); T=m.pos(); a=T[:,IX['upperarm_r']]; m.arto(braccio('r'),a+np.array([-.10,-al*.97,.02]),[-.3,0,-1],mano(C,'r',[0,-1,.05],[1,0,0])); m.dita('r',.9); m.gira('spine_02',asse([0,0,1],np.full(len(m.D),-.05))); M['secchio']=m
    # in ginocchio a pregare
    b=P('Fixing_Kneeling'); g=int(b.P[:,1].argmin()); m=Mov(C,np.repeat(b.D[g:g+1],73,0),np.repeat(b.P[g:g+1],73,0)); y=onda(73)*.006      # busto dritto e appena chino, mani giunte davanti allo sterno, gomiti fuori dai fianchi
    for o,t in (('spine_01',.06),('spine_02',.09),('spine_03',.12),('neck_01',.34),('head',.46)): m.gira(o,qm(asse([1,0,0],t+y*2),qi(m.D[:,IX[o]])))
    avanti(m); T=m.pos(); c=T[:,IX['spine_03']]*np.array([0,1,1])+np.array([0,.05,.31*k])
    for l,sg in (('l',1),('r',-1)): m.arto(braccio(l),c+np.array([sg*.026,0,0]),[sg*1.,-1.1,.1],mano(C,l,[0,.80,.60],[-sg,0,0])); m.tese(l,[-sg*.03,.80,.60])
    if OUT=='x' or 1:
        T=m.pos()[0]; print('   prega',C.n,{b:np.round(T[IX[b]]-T[IX['spine_03']],3).tolist() for b in ('hand_l','hand_r','index_01_l','pinky_01_l','thumb_02_l','middle_03_l','middle_03_r','lowerarm_l')})
    m.pronte=True; M['prega']=m
    # scopa
    b=P('Idle_Loop').ripeti(49); m=b.copia(); o=onda(49); m.gira('spine_01',asse([1,0,0],np.full(49,.22))); m.gira('spine_01',asse([0,1,0],.25*o)); T=m.pos(); c=T[:,IX['spine_03']]; m.arto(braccio('r'),c+stk(-.06+.14*o,.04,.24)*[k,k,k],[-1,-.6,-.2],mano(C,'r',[.75,-.1,.6],[0,-.5,-1])); m.arto(braccio('l'),c+stk(.06+.26*o,-.30,.36)*[k,k,k],[1,-.6,-.2],mano(C,'l',[-.75,-.1,.6],[0,-.5,-1])); m.dita('l',.85); m.dita('r',.85); m.gira('head',asse([1,0,0],np.full(49,.25))); M['spazza']=m
    # martello sull'incudine o sul legno
    n=27; b=P('Idle_Loop').ripeti(n); t=np.linspace(0,1,n); a=np.where(t<.62,.5-.5*np.cos(t/.62*pi),1-np.clip((t-.62)/.16,0,1)**1.6); m=b.copia(); m.gira('spine_01',asse([1,0,0],.20+.14*(1-a))); m.gira('spine_02',asse([0,1,0],-.22*a)); T=m.pos(); s=T[:,IX['upperarm_r']]; m.arto(braccio('r'),s+stk(.04+0*a,-.30+.50*a,.33-.26*a)*k,[-1,-.5,-.6],mano(C,'r',stk(.15+0*a,-.45+1.35*a,.85-.55*a),[1,0,0])); m.dita('r',.95); c=T[:,IX['spine_03']]; m.arto(braccio('l'),c+np.array([.13,-.34,.34])*k,[1,-.4,-.3],mano(C,'l',[-.5,-.2,.8],[0,-1,-.1])); m.dita('l',.7); m.gira('head',asse([1,0,0],np.full(n,.22))); M['martella']=m
    # rete da rammendare, seduti
    b=P('Sitting_Idle_Loop').ripeti(61); m=b.copia(); T=m.pos(); c=T[:,IX['spine_03']]; o=onda(61,2); q=onda(61,2,1.6); m.gira('spine_01',asse([1,0,0],np.full(61,.12))); m.arto(braccio('r'),c+stk(-.07+.07*o,-.16+.07*q,.28)*k,[-1,-.6,0],mano(C,'r',[.7,-.1,.6],[.2,-1,.2])); m.arto(braccio('l'),c+stk(.09,-.20,.27+.01*o)*k,[1,-.6,0],mano(C,'l',[-.7,-.1,.6],[-.2,-1,.2])); m.dita('l',.6); m.dita('r',.7); m.gira('neck_01',asse([1,0,0],np.full(61,.30))); M['rete']=m
    # panni al lavatoio, in ginocchio
    b=P('Fixing_Kneeling'); n=37; g=int(b.P[:,1].argmin()); m=Mov(C,np.repeat(b.D[g:g+1],n,0),np.repeat(b.P[g:g+1],n,0)); o=onda(n); m.gira('spine_01',qi(m.D[:,IX['spine_01']])); m.gira('spine_01',asse([1,0,0],.62+.12*o)); T=m.pos(); c=T[:,IX['spine_03']]
    for l,sg in (('l',1),('r',-1)): m.arto(braccio(l),c+stk(sg*.07,-.36,.26+.12*o)*k,[sg,.2,-.4],mano(C,l,[-sg*.15,-.35,.9],[0,-1,-.3])); m.dita(l,.55)
    M['lava']=m
    # fuso e conocchia
    b=P('Idle_Loop').ripeti(73); m=b.copia(); T=m.pos(); c=T[:,IX['spine_03']]; o=.5+.5*onda(73,1,-pi/2); m.arto(braccio('l'),c+np.array([.17,.02,.20])*k,[1,-1,-.2],mano(C,'l',[-.3,.6,.7],[-.9,0,0])); m.arto(braccio('r'),c+stk(-.08-.05*o,.0-.32*o,.27)*k,[-1,-.7,-.1],mano(C,'r',[.4,-.5,.7],[.8,-.2,0])); m.dita('l',.75); m.dita('r',.55); m.gira('head',asse([1,0,0],np.full(73,.18))); M['fila']=m
    # tirare una fune, a mani alterne
    n=45; b=P('Push_Loop').ripeti(n); b=Mov(C,np.repeat(b.D[:1],n,0),np.repeat(b.P[:1],n,0)); t=np.linspace(0,1,n); m=b; m.gira('spine_01',asse([1,0,0],-.42+.10*onda(n,2))); T=m.pos(); c=T[:,IX['spine_03']]
    for l,sg,f in (('l',1,0),('r',-1,.5)):
        p=(t+f)%1; a=np.where(p<.6,p/.6,1-(p-.6)/.4); a=a*a*(3-2*a); up=np.where(p<.6,0,np.sin((p-.6)/.4*pi)); m.arto(braccio(l),c+stk(sg*(.05+.05*up),-.08+.10*up,.52-.34*a)*k,[sg,-.7,-.2],mano(C,l,[-sg*.5,.1,.85],[-sg*.6,-.6,0])); m.dita(l,.92)
    M['tira']=m
    # guardia con l'alabarda
    b=P('Idle_Loop'); m=b.copia(); m.arto(braccio('r'),np.array([-.30*k,sp[1]-.12*k,.20*k]),[-1,-.8,-.3],mano(C,'r',[.35,.15,.9],[1,0,0])); m.dita('r',.95); M['guardia']=m
    # cenno del capo: due piccoli inchini della testa, mani giu' (quello della raccolta alzava il pollice, gesto di un altro secolo)
    n=61; m=P('Idle_Loop').ripeti(n); t=np.linspace(0,1,n); g=.21*np.sin(pi*np.clip((t-.10)/.30,0,1))**2+.14*np.sin(pi*np.clip((t-.44)/.26,0,1))**2; m.gira('neck_01',asse([1,0,0],g*.45)); m.gira('head',asse([1,0,0],g*.75)); m.gira('spine_03',asse([1,0,0],g*.18)); m.viva(.46,.45); M['annuisce']=m
    # chi grida la merce: in piedi, una mano a conca accanto alla bocca, l'altra che invita
    m=P('Idle_Loop').ripeti(n); o=onda(n,1); w=.5+.5*onda(n,2,-pi/2); m.gira('spine_01',asse([1,0,0],-.05+.03*w)); m.gira('spine_02',asse([0,1,0],.24*o)); m.gira('head',asse([1,0,0],-.07-.05*w)); T=m.pos(); t=T[:,IX['head']]; q=T[:,IX['spine_03']]
    m.arto(braccio('l'),t+np.array([.150*k,-.095*k,.085*k]),[.55,-1.2,-.1],mano(C,'l',[-.22,.88,.22],[-.80,-.1,.35])); m.dita('l',.18); m.arto(braccio('r'),q+stk(-.24-.05*w,-.16+.07*w,.27+.04*w)*k,[-1,-.9,-.3],mano(C,'r',stk(-.25-.25*w,.10+.15*w,.9),[.35,.9,-.1])); m.dita('r',.22); M['chiama']=m
    # sdraiato
    b=P('LayToIdle',L2); M['dorme']=Mov(C,np.repeat(b.D[:1],25,0),np.repeat(b.P[:1],25,0))
    return M
import catture, mosse_folla
# catture: per ogni gesto la ripresa dell'uomo e quella della donna
CMU=LAV+'/../dl/cmu/'
CICLI={'cammina':('35_01','113_25',1.1),'passeggia':('08_04','12_01',1.29),'lento':('137_33','137_33',1.5),'corsetta':('09_02','09_02',.74),'corre':('09_01','09_01',.73),'quatto_va':('136_09','136_09',1.29)}
ATTESE={'fermo':('111_28',7,'113_21',7),'fianchi':('137_28',7,'137_28',7),'fermo2':('40_10',7,'137_23',7),'fermo_v':('137_32',6,'137_32',6),'parla':('18_08',8,'18_08',8),'parla2':('19_08',8,'19_08',8)}
TRATTI={'salto_c':('127_25',.40,1.86),'rotola':('128_10',.45,2.45)}
def dalvero(C,ns):
    A=globals(); M=[]
    for n,q in CICLI.items(): D,P,l,per,e=catture.ciclo(A,C,CMU+q[ns]+'.bvh',33,q[2]); D=D if n in('lento','quatto_va') else catture.raddrizza(A,D,{'corre':.19,'corsetta':.12}.get(n,.035),1.,.17*ns); m=Mov(C,D,P); m.viva({'corre':.95,'corsetta':.8}.get(n,.48)); m.passo=l; M.append((n,m,1)); print('  ',n,'falcata',round(l,2),'giro',round(per,2),'scarto',round(e,3))
    for n,q in ATTESE.items(): D,P,_,per,e=catture.attesa(A,C,CMU+q[ns*2]+'.bvh',q[ns*2+1]); D=D if n=='fermo_v' else catture.raddrizza(A,D,None,1.,.17*ns); m=Mov(C,D,P); m.viva(.30 if n[:3]=='par' else .46,.6 if n[:3]=='par' else .45); M.append((n,m,1)); print('  ',n,'dura',round(per,1),'scarto',round(e,3))
    for n,(f,a,b) in TRATTI.items():
        D,P,cam=catture.tratto(A,C,CMU+f+'.bvh',a,b); m=Mov(C,D,P); m.viva(.5); m.cam=cam; M.append((n,m,0)); print('  ',n,len(D),'avanza',round(cam[-1],2))
    return M
FONTI=[('braccia',L2,'Idle_FoldArms_Loop',1),('annuisce',L2,'Yes',1),('nega',L2,'Idle_No_Loop',1),('scatta',L1,'Sprint_Loop',1),('salta',L1,'Jump_Start',0),('aria',L1,'Jump_Loop',1),('atterra',L1,'Jump_Land',0),('quatto',L1,'Crouch_Idle_Loop',1),('siede',L1,'Sitting_Idle_Loop',1),('siede_parla',L1,'Sitting_Talking_Loop',1),('ripara',L1,'Fixing_Kneeling',1),('spinge',L1,'Push_Loop',1),('raccoglie',L2,'Farm_Harvest',1),('semina',L2,'Farm_PlantSeed',1),('annaffia',L2,'Farm_Watering',1),('taglia',L2,'TreeChopping_Loop',1),('porta',L2,'Walk_Carry_Loop',1),('ringhiera',L2,'Idle_Rail_Loop',1),('chiama',L2,'Idle_Rail_Call',1),('prende',L1,'Interact',1),('nuota',L1,'Swim_Fwd_Loop',1),('galleggia',L1,'Swim_Idle_Loop',1),('sale',L2,'ClimbUp_1m_RM',0),('beve',L2,'Consume',1),('balla',L1,'Dance_Loop',1)]
def avanti(m,k=.27):      # le spalle stanno sopra il busto, non dietro: la clavicola di riposo del modello e' tirata indietro
    T=m.D[:,IX['spine_03']]; Ti=T*np.array([-1,-1,-1,1])
    for l,g in (('l',-1),('r',1)): i=IX['clavicle_'+l]; m.D[:,i]=catture.qm(catture.qm(T,np.array([0,g*np.sin(k/2),0,np.cos(k/2)])),catture.qm(Ti,m.D[:,i]))
if OUT!='x':
    J={'ossa':OSSA,'padri':PAD,'fps':FPS,'mov':[],'riposo':{n:[[round(float(x),5) for x in v] for v in Corpo(n).r] for n in SK},'alt':{n:SK[n]['alt'] for n in SK}}; tutti=[]
    for ns,sk in enumerate(('uomo','donna')):
        C=Corpo(sk); G=gesti(C); L=[(n,G.pop(n) if n in G else calmo(C,C.porta(l,c),.6) if n in('fermo','braccia','parla','annuisce','nega','prende','beve') else C.porta(l,c),cc) for n,l,c,cc in FONTI]+dalvero(C,ns)+[('pronto',C.porta(L1,'Idle_Loop'),1)]+[(n,m,1) for n,m in G.items()]+[('urtato',C.porta(L1,'Hit_Chest'),0),('barcolla',C.porta(L2,'Hit_Knockback'),0),('si_alza',C.porta(L2,'LayToIdle'),0)]+mosse_folla.nuovi(globals(),C,ns); Q=[]; Pp=[]; f0=0
        for n,m,cc in L:
            if not getattr(m,'pronte',False): avanti(m)
            T=m.pos(); v=0
            if n in('cammina','passeggia','corre','scatta','quatto_va','porta','testa','secchio','spinge'):      # passo reale: quanto arretra il piede che poggia
                vv=[]
                for l in 'lr': y=T[:,IX['ball_'+l],1]; z=np.gradient(T[:,IX['ball_'+l],2])*FPS; vv.append(-np.median(z[y<y.min()+.02+(.03 if n in('corre','scatta') else 0)]))
                v=float(np.mean(vv))
            if hasattr(m,'passo'): v=m.passo/((len(m.D)-1)/FPS)
            if ns==1: q=J['mov'][len(Q)]; assert q['n']==n; q['vd']=round(v,3)
            if ns==0: J['mov'].append(dict(n=n,i=f0,f=len(m.D),c=cc,v=round(v,3),r=[round(float(x),4) for x in m.root[-1]]))
            f0+=len(m.D); Q.append(m.D); Pp.append(m.P)
            y=T[:,[IX['ball_l'],IX['ball_r'],IX['foot_l'],IX['foot_r']],1].min(1)
            if ns==0: print(n,len(m.D),'v',round(v,2),'terra',y.min().round(3),y.max().round(3))
        Q=np.concatenate(Q); Pp=np.concatenate(Pp); tutti.append((np.round(Q*32767).astype('<i2').tobytes(),np.round(Pp*8000).astype('<i2').tobytes())); J['nf']=len(Q)
    open(OUT+'/gente_mov.bin','wb').write(b''.join(a+b for a,b in tutti)); json.dump(J,open(LAV+'/mov.json','w')); print('fotogrammi',J['nf'],os.path.getsize(OUT+'/gente_mov.bin')/1e6,'MB')
