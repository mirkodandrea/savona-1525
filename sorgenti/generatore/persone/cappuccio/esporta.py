import nuca as nu; from nuca import *; from cala import U0,inv,fuori,cKDTree
import struct
O=np.load('fr2.npy'); G_,Ig,Pg,tg,f=prova('garzone'); q=Pg+f(Pg); te=E_['n'][:,3]; Pe=E_['p'][:,:3]/16000
def punti(V,I):
    a,b,c=(V[I[:,k]] for k in range(3)); return np.vstack([a,b,c,(a+b+c)/3,(a+b)/2,(b+c)/2,(a+c)/2])
K0=cKDTree(punti(Pe,Ie[te[Ie[:,0]]==0])); pel=Ig[tg[Ig[:,0]]==0]; ce=q[pel].mean(1); d_=K0.query(ce)[0]; pel=pel[(ce[:,1]>1.43)&(ce[:,1]<1.62)&(d_>.0035)&(np.abs(ce[:,0])<.12)]; cap=Ig[tg[Ig[:,0]]==2]
# capelli un poco piu' aderenti
Kt=cKDTree(punti(Pe,Ie[te[Ie[:,0]]==0])); vc=np.unique(cap); s=Kt.query(q[vc]); base=Kt.data[s[1]]; q[vc]=base+(q[vc]-base)*.80
usati=np.unique(np.r_[pel.ravel(),cap.ravel()]); rm=np.full(len(q),-1); rm[usati]=np.arange(len(usati)); X=G_[usati].copy(); X['p'][:,:3]=np.round(q[usati]*16000); IX_=np.vstack([rm[pel],rm[cap]]).astype('<u2'); print('nuca',len(pel),'capelli',len(cap),'vertici',len(X))
osse=J['ossa']; ix={n:i for i,n in enumerate(osse)}
# quanto e' aderente al cranio ogni capello (0..1), per schiacciarlo quando passa la stoffa: serve il punto sotto
sotto=np.round(np.where((X['n'][:,3]==2)[:,None],Kt.data[Kt.query(X['p'][:,:3]/16000)[1]],X['p'][:,:3]/16000)*16000).astype('<i2')
chiavi=[0,3,6,9,12,15,18,21,24,27,30,33,36,39,43,48,54,62,len(O)-1]; T=[k/30 for k in chiavi]; Kf=np.round(O[chiavi]*16000).astype('<i2'); print('chiavi',Kf.shape,Kf.nbytes)
d=np.load('capp.npz'); j,w=d['j'][d['idx']],d['w'][d['idx']]; n=len(U0); W=np.zeros((n,len(osse)))
for a in range(4): np.add.at(W,(inv,j[:,a]),w[:,a])
W/=W.sum(1,keepdims=True); L=['head','neck_01','spine_03']; A=W[:,[ix[a] for a in L]]; A/=A.sum(1,keepdims=True)
giu=O[-1]; dn=np.clip((.13-np.hypot(giu[:,0],giu[:,2]-.02))/.06,0,1)*.45; B_=np.stack([0*dn,dn,1-dn],1)      # abbassato segue le spalle, vicino al collo un poco anche il collo
o=np.load('orlo.npz'); g=[int(o['o'][np.argmin(np.abs(o['an']-a))]) for a in (.45,-.45)]; print('prese',g,U0[g],[O[k][g].round(3).tolist() for k in (12,24,36,-1)])
from stoffa import F as F_, orlo as or_
giro=np.zeros(n,bool); giro[o['o']]=True; giro[or_]=True; foglio=fuori|giro      # i vertici dello strato di fuori (piu' l'orlo): a cappuccio mosso si disegna solo quello, visto dai due lati
# il giro di base resta infilato nella mantellina anche a capo chino
bs=np.clip((1.545-U0[:,1])/.05,0,1)[:,None]; bs=bs*bs*(3-2*bs); A=A*(1-bs)+np.array([[0,0,1.]])*bs; B_=B_*(1-bs)+np.array([[0,0,1.]])*bs
h=dict(nw=n,nh=len(inv),nk=len(T),t=[round(t,3) for t in T],presa=g,nx=len(X),ni=int(IX_.size)); hb=json.dumps(h).encode(); hb+=b' '*(-len(hb)%4)
P=[struct.pack('<I',len(hb)),hb,inv.astype('<u2').tobytes(),Kf.tobytes(),IX_.tobytes(),sotto.tobytes()]; out=b''.join(P); out+=b'\0'*(-len(out)%4); out+=np.round(np.hstack([A,B_])*255).astype('u1').tobytes()+foglio.astype('u1').tobytes(); out+=b'\0'*(-len(out)%4); out+=X.tobytes()
open(nu.QUI+'/../../../web/data/cappuccio.bin','wb').write(out); print(len(out)); import gzip; print('gz',len(gzip.compress(out)))
