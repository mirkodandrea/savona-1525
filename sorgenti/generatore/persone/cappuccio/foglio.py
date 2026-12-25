# un foglio solo (lo strato di fuori con l'orlo); lo strato di dentro lo segue, appeso alla sua terna locale
import cala as c; from cala import *
from scipy.ndimage import gaussian_filter1d
giro=np.zeros(n,bool); giro[c.o]=True; giro[orlo]=True; tieni=fuori|giro
Fs=F[tieni[F].all(1)&(fuori[F].sum(1)>=1)]; us=np.unique(Fs); io_=np.full(n,-1); io_[us]=np.arange(len(us)); Fs=io_[Fs]; Us=U0[us]; m=len(us); print('foglio',m,len(Fs))
Es=np.unique(np.sort(np.vstack([Fs[:,[0,1]],Fs[:,[1,2]],Fs[:,[2,0]]]),1),axis=0); ed={}
for q in Fs:
    for k in range(3): ed.setdefault(tuple(sorted((q[k],q[(k+1)%3]))),[]).append(q[(k+2)%3])
Bs=np.array([v for v in ed.values() if len(v)==2]); le=lambda E:np.linalg.norm(Us[E[:,0]]-Us[E[:,1]],axis=1)
As=sp.coo_matrix((np.ones(len(Es)*2),(np.r_[Es[:,0],Es[:,1]],np.r_[Es[:,1],Es[:,0]])),(m,m)).tocsr(); gr=np.asarray(As.sum(1)).ravel()[:,None]; Lap=lambda x:(As@x)/gr
A2=(As@As); A2.setdiag(0); A2.eliminate_zeros(); q=sp.triu(A2,1).tocoo(); D2=np.stack([q.row,q.col],1)      # vicini di secondo grado: tengono la stoffa distesa
C_=np.vstack([Es,D2]); R_=np.r_[le(Es),le(D2)]; so=np.r_[np.ones(len(Es)),np.full(len(D2),.06)]; tipo2=np.r_[np.zeros(len(Es),bool),np.ones(len(D2),bool)]
ws_=w[us]; os_=io_[c.o]; assert (os_>=0).all(); dg=np.bincount(C_.ravel(),np.repeat(so,2),m)
def simula(T_tira=1.5,T_posa=1.2,fps=30,sub=12,it=6):
    x=Us.copy(); v=np.zeros_like(x); h=1/fps/sub; fr=[x.copy()]; Lr=Us-Lap(Us)
    for k in range(int((T_tira+T_posa)*fps)):
        for q in range(sub):
            tt=(k+q/sub)/fps; v[:,1]-=9.8*h; v*=np.exp(-h*5); p=x+v*h*ws_[:,None]; tira=tt<T_tira
            if tira: Z=c.via(liscio(tt/T_tira))
            for j in range(it):
                dl=p[C_[:,0]]-p[C_[:,1]]; l=np.linalg.norm(dl,axis=1)+1e-9; W=np.maximum(ws_[C_[:,0]]+ws_[C_[:,1]],1e-9); g=(so*(l-R_)/l/W)[:,None]*dl; D=np.stack([np.bincount(C_[:,1],g[:,a],m)-np.bincount(C_[:,0],g[:,a],m) for a in range(3)],1)
                p+=D*ws_[:,None]*np.minimum(1.,2.4/dg)[:,None]
                if j%2==0: p+=(Lap(p)-p)*(.012*ws_)[:,None]
                if tira: p[os_]+=(Z-p[os_])*(.35*ws_[os_])[:,None]
                if j%3==2:
                    ds,ki=K.query(p); pen=((p-CP[ki])*CN[ki]).sum(1); z0=.010; b=(ds<.06)&(pen<z0)&(ws_>0); p[b]+=CN[ki[b]]*(z0-pen[b])[:,None]; x[b]+=(p[b]-x[b])*.45
            v=(p-x)/h; q_=np.linalg.norm(v,axis=1); v*=np.minimum(1,3/np.maximum(q_,1e-9))[:,None]; x=p
        fr.append(x.copy())
    return np.array(fr)
def nor(V):
    c_=np.cross(V[Fs[:,1]]-V[Fs[:,0]],V[Fs[:,2]]-V[Fs[:,0]]); N=np.stack([sum(np.bincount(Fs[:,k],c_[:,a],m) for k in range(3)) for a in range(3)],1); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
    for _ in range(2): N=N+Lap(N)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def lega():      # ogni punto di dentro: i quattro piu' vicini del foglio, scostamento nella terna di ognuno
    res=np.setdiff1d(np.arange(n),us); d_,k_=cKDTree(Us).query(U0[res],4); W=1/(d_+.002)**2; W/=W.sum(1,keepdims=True); return res,k_,W
VIC=[As.indices[As.indptr[i]:As.indptr[i+1]][0] for i in range(m)]
def terna(V): N=nor(V); T=V[VIC]-V; T-=N*(T*N).sum(1,keepdims=True); T/=np.maximum(np.linalg.norm(T,axis=1,keepdims=True),1e-9); return np.stack([T,np.cross(N,T),N],1)
def intero(fr):
    res,k_,W=lega(); T0=terna(Us); lo=np.einsum('rkij,rkj->rki',T0[k_],U0[res][:,None]-Us[k_]); O=np.zeros((len(fr),n,3))
    for f,V in enumerate(fr):
        g=liscio(f/14); T=terna(V); l=lo.copy(); q=l[...,2]; l[...,2]=q*(1-g)+np.clip(q*.6,-.007,-.0025)*g; l[...,:2]*=1-.35*g; O[f,us]=V; O[f,res]=(W[...,None]*(V[k_]+np.einsum('rkij,rki->rkj',T[k_],l))).sum(1)
    return O
if __name__=='__main__':
    t0=time.time(); fr=simula(); print(time.time()-t0); f2=gaussian_filter1d(fr,1.6,axis=0,mode='nearest'); a=np.clip(np.arange(len(fr))/5,0,1)[:,None,None]; fr=fr*(1-a)+f2*a; O=intero(fr); print('fermo al via',np.abs(O[0]-U0).max()); np.save('fr2.npy',O); l=np.linalg.norm(fr[:,Es[:,0]]-fr[:,Es[:,1]],axis=2)/le(Es); print('stiramento',np.percentile(l[-1],[1,50,99]),np.percentile(l[25],[1,50,99]))
    import cv2; corpo=[(P,G(t==0),(150,180,220)),(P,G((t==5)&(ly==255)),(120,60,60))]; r=[]
    for k in (4,10,16,24,32,40,len(fr)-1): tavola(corpo+[(O[k],F,(80,80,190))],'t.jpg',s=800,px=400); r.append(cv2.imread('t.jpg'))
    cv2.imwrite('cala2.jpg',np.vstack(r))
