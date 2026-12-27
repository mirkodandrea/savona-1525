# Ritocchi ai movimenti dei passanti, da eseguire DOPO anima.py (le raccolte di partenza non servono: si lavora sui clip gia' pronti).
#   blender -b -P generatore/persone/vive.py -- web/data web/data          (va bene anche python3 con numpy)
# Aggiunge in coda: gira_s, gira_d (i passi di chi si volta da fermo) e cammina_n (l'andatura della folla: braccia e spalle che lavorano).
# Ritocca sul posto solo clip che chi gioca non usa: cammina2 e passeggia (le braccia delle donne), martella e spazza (il peso del corpo).
# 'cammina', 'fermo' e gli altri clip del protagonista restano identici al byte.
import json, sys, numpy as np
from math import pi
ar=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]; IN,OUT=ar[:2]
J=json.load(open(IN+'/gente.json')); assert not J.get('vive'), 'gente_mov.bin e\' gia\' ritoccato: si parte da quello uscito da anima.py'
O=J['ossa']; IX={n:i for i,n in enumerate(O)}; PAD=J['padri']; NB=len(O); NF=J['nf']; FPS=J['fps']
raw=open(IN+'/gente_mov.bin','rb').read(); LQ=NF*NB*8; LP=NF*6; assert len(raw)==2*(LQ+LP)
QQ=[np.frombuffer(raw,'<i2',NF*NB*4,k*(LQ+LP)).reshape(NF,NB,4).copy() for k in (0,1)]; PP=[np.frombuffer(raw,'<i2',NF*3,k*(LQ+LP)+LQ).reshape(NF,3).copy() for k in (0,1)]
RIP=[np.array(J['riposo'][n]) for n in ('uomo','donna')]; MOV={m['n']:m for m in J['mov']}
ORD=[]
while len(ORD)<NB: ORD+=[i for i in range(NB) if i not in ORD and (PAD[i]<0 or PAD[i] in ORD)]
def antenati(k):
    while k>=0: yield k; k=PAD[k]
SOTTO={i:[k for k in range(NB) if i in antenati(k)] for i in range(NB)}
def qm(a,b):
    a,b=np.asarray(a,float),np.asarray(b,float); x1,y1,z1,w1=np.moveaxis(a,-1,0); x2,y2,z2,w2=np.moveaxis(b,-1,0)
    return np.stack([w1*x2+x1*w2+y1*z2-z1*y2,w1*y2-x1*z2+y1*w2+z1*x2,w1*z2+x1*y2-y1*x2+z1*w2,w1*w2-x1*x2-y1*y2-z1*z2],-1)
def qv(q,v): u=q[...,:3]; w=q[...,3:]; t=2*np.cross(u,v); return v+w*t+np.cross(u,t)
def norm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def asse(a,t): t=np.asarray(t,float)[...,None]; return np.concatenate([np.asarray(a,float)*np.sin(t/2),np.cos(t/2)],-1)
def tra(a,b):
    a,b=norm(a),norm(b); c=np.cross(a,b); d=np.sum(a*b,-1,keepdims=True); return norm(np.concatenate([c,1+d],-1))
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
class Clip:
    def __init__(s,k,D,P): s.k=k; s.r=RIP[k]; s.D=norm(D.astype(float)); s.P=P.astype(float)
    def pos(s):
        T=np.zeros((len(s.D),NB,3))
        for i in ORD:
            if O[i]=='pelvis': T[:,i]=s.P
            elif PAD[i]>=0: T[:,i]=T[:,PAD[i]]+qv(s.D[:,PAD[i]],s.r[i]-s.r[PAD[i]])
        return T
    def gira(s,b,q):      # q in piu' sull'osso e su tutto cio' che regge
        for i in SOTTO[IX[b]]: s.D[:,i]=qm(q,s.D[:,i])
    def gamba(s,l,bers,piede):      # due ossa: la caviglia va in bers, ginocchio in avanti; piede e punta col loro orientamento
        a,b,c,t=[IX[f'{n}_{l}'] for n in ('thigh','calf','foot','ball')]; r=s.r; T=s.pos(); A=T[:,a]; l1=np.linalg.norm(r[b]-r[a]); l2=np.linalg.norm(r[c]-r[b])
        v=bers-A; d=np.clip(np.linalg.norm(v,axis=1),.05,(l1+l2)*.997)[:,None]; u=norm(v); k=(l1*l1+d*d-l2*l2)/(2*d); h=np.sqrt(np.maximum(l1*l1-k*k,0))
        polo=qv(piede,np.array(Z,float)); p=polo-(polo*u).sum(1,keepdims=True)*u; G=A+u*k+norm(p)*h; F=A+u*d
        for i,x,y,q in ((a,A,G,r[b]-r[a]),(b,G,F,r[c]-r[b])): s.D[:,i]=qm(tra(qv(s.D[:,i],q),y-x),s.D[:,i])
        old=s.D[:,c].copy(); dl=qm(piede,old*np.array([-1,-1,-1,1])); s.D[:,c]=piede; s.D[:,t]=qm(dl,s.D[:,t])
def prendi(k,n,f=None):
    m=MOV[n]; a=m['i']; D=QQ[k][a:a+m['f']]/32767; P=PP[k][a:a+m['f']]/8000
    if f is not None: D=np.repeat(D[f:f+1],1,0); P=P[f:f+1]
    return Clip(k,D,P)
def impacca(c):
    D=norm(c.D)
    for f in range(1,len(D)):      # stesso emisfero da un fotogramma all'altro
        s=np.sign((D[f]*D[f-1]).sum(-1,keepdims=True)); D[f]*=np.where(s==0,1,s)
    return np.round(D*32767).astype('<i2'), np.round(c.P*8000).astype('<i2')

# ---- voltarsi da fermi. Un ciclo gira di TETA; il piede che poggia resta fermo al suolo (nel corpo arretra dello stesso angolo), l'altro si alza e va avanti
TETA=1.40; NG=25
def gira(k,verso):
    b=prendi(k,'annuisce',0); c=Clip(k,np.repeat(b.D,NG,0),np.repeat(b.P,NG,0)); u=np.linspace(0,1,NG); T=c.pos()[0]
    # il corpo ruota attorno al punto in cui sta, non al bacino
    centro=np.zeros(3); piedi={l:(T[IX['foot_'+l]].copy(),c.D[0,IX['foot_'+l]].copy()) for l in 'lr'}; SW=.44; appoggio={}
    for l,inizio in (('r',.03),('l',.53)):
        t=(u-inizio)%1; vola=t<SW; q=np.clip(t/SW,0,1); e=q*q*(3-2*q); meta=TETA*(1-SW)/2
        ang=verso*np.where(vola,-meta+2*meta*e, meta-TETA*(t-SW)); alza=np.where(vola,np.sin(pi*q)*.055,0); appoggio[l]=np.where(vola,np.sin(pi*q),0)
        f0,r0=piedi[l]; R=asse(Y,ang); v=qv(R,np.broadcast_to(f0-centro,(NG,3)))+centro; v[:,1]=f0[1]+alza
        piedi[l]=(v,qm(R,np.broadcast_to(r0,(NG,4))))
    # il peso va sul piede che resta a terra
    peso=appoggio['r']-appoggio['l']; c.P[:,0]+=.018*peso; c.P[:,1]+=-.006+.004*(appoggio['r']+appoggio['l'])
    c.gira('spine_01',asse(Z,.025*peso))
    for l,sg in (('l',1),('r',-1)): c.gira('upperarm_'+l,asse(Z,sg*((.035,.10)[k]+.02*(appoggio['l']+appoggio['r'])))); c.gamba(l,*piedi[l])
    return c

# ---- braccia che lavorano: in avanti quando avanza la gamba opposta, col gomito e il polso in ritardo; spalle contro il bacino, testa ferma
def andatura(k,n,braccio,gomito,fuori,busto):
    c=prendi(k,n); N=len(c.D)-1; T=c.pos(); d=T[:N,IX['foot_r'],2]-T[:N,IX['foot_l'],2]
    F=np.fft.rfft(d); F[2:]=0; s=np.fft.irfft(F,N); s/=np.abs(s).max()      # solo il passo, senza i tremiti della ripresa
    rit=lambda x,m:np.append(np.roll(x,m),np.roll(x,m)[0]); s0=rit(s,0)
    c.gira('spine_02',asse(Y,-busto*s0)); c.gira('neck_01',asse(Y,busto*.8*s0))
    for l,sg in (('l',1),('r',-1)):
        a=sg*s0      # >0: questo braccio va avanti
        c.gira('upperarm_'+l,qm(asse(Z,np.full(N+1,sg*fuori)),asse(X,-braccio*sg*rit(s,1))))
        c.gira('lowerarm_'+l,asse(X,-gomito*np.clip(sg*rit(s,3)+.25,0,1.25)))
        c.gira('hand_'+l,asse(X,-.10*sg*(rit(s,5)-rit(s,2))))
    return c

# ---- chi martella e chi spazza: il corpo intero, non il solo braccio
def mestiere(k,n):
    c=prendi(k,n); T=c.pos(); piedi={l:(T[:,IX['foot_'+l]].copy(),c.D[:,IX['foot_'+l]].copy()) for l in 'lr'}
    if n=='martella':
        h=T[:,IX['hand_r'],1]; giu=(h.max()-h)/(h.max()-h.min()); botta=giu**3; dopo=np.roll(botta[:-1],2); dopo=np.append(dopo,dopo[0])
        c.P[:,1]-=.012+.030*botta; c.P[:,2]+=-.015+.035*giu; c.P[:,0]+=-.028*(1-giu)+.012
        c.gira('spine_01',asse(X,.07*botta)); c.gira('head',asse(X,.09*dopo)); avanti={'l':.11,'r':-.09}
    else:
        x=T[:,IX['hand_r'],0]; o=(x-x.mean())/(np.ptp(x)/2); r=np.roll(o[:-1],-4); r=np.append(r,r[0])      # il bacino parte prima delle mani
        c.P[:,0]+=.055*r; c.P[:,1]-=.020+.014*r*r; c.gira('spine_01',asse(Z,-.05*r)); c.gira('neck_01',asse(Y,-.08*o)); avanti={'l':.13,'r':-.08}
    for l,sg in (('l',1),('r',-1)):
        p,q=piedi[l]; p=p.copy(); p[:,2]+=avanti[l]; p[:,0]+=sg*.025; c.gamba(l,p,q)
    return c

nuovi={};
for k in (0,1):
    for n,v in (('gira_s',1),('gira_d',-1)): nuovi.setdefault(n,[]).append(gira(k,v))
    nuovi.setdefault('cammina_n',[]).append(andatura(k,'cammina',(.21,.17)[k],.20,(.055,.085)[k],.050))
    for n in ('cammina2','passeggia'):
        if k==1: c=andatura(k,n,.13,.10,.04,.025); m=MOV[n]; D,P=impacca(c); QQ[k][m['i']:m['i']+m['f']]=D; PP[k][m['i']:m['i']+m['f']]=P
    for n in ('martella','spazza'):
        c=mestiere(k,n); m=MOV[n]; D,P=impacca(c); QQ[k][m['i']:m['i']+m['f']]=D; PP[k][m['i']:m['i']+m['f']]=P
f0=NF; app=[([],[]),([],[])]
for n,L in nuovi.items():
    nf=len(L[0].D); e=dict(n=n,i=f0,f=nf,c=1,v=0,r=[0,0,0],vd=0)
    if n=='cammina_n': e.update(v=MOV['cammina']['v'],vd=MOV['cammina']['vd'])
    J['mov'].append(e); f0+=nf
    for k in (0,1): D,P=impacca(L[k]); app[k][0].append(D); app[k][1].append(P)
J['nf']=f0; J['vive']={'teta':TETA}
open(OUT+'/gente_mov.bin','wb').write(b''.join(np.concatenate([QQ[k]]+app[k][0]).tobytes()+np.concatenate([PP[k]]+app[k][1]).tobytes() for k in (0,1)))
json.dump(J,open(OUT+'/gente.json','w'),separators=(',',':'))
print('fotogrammi',NF,'->',f0)
