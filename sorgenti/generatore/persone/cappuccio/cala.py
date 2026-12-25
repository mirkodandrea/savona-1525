# il cappuccio si abbassa: stoffa a doppio strato tirata per l'orlo all'indietro, poi lasciata cadere sulle spalle
from stoffa import *
from vedi import tavola
P,I,t,ly,NN=d['Pall'],d['Iall'],d['t'],d['ly'],d['N']/127.
G=lambda m:I[m[I[:,0]]]
# --- corpo contro cui si appoggia: punti fitti con normale in fuori
def fitti(tri,k,off):
    a,b,c=(P[tri[:,i]] for i in range(3)); nn=np.cross(b-a,c-a); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-12; m=(NN[tri].sum(1)*nn).sum(1); nn*=np.sign(m)[:,None]; Q=[];M=[]
    for u in range(k+1):
        for v in range(k+1-u): Q.append(a+(b-a)*u/k+(c-a)*v/k); M.append(nn)
    Q=np.vstack(Q); M=np.vstack(M); return Q+M*off,M
te=G(t==0); te=te[P[te][:,:,1].min(1)>1.50]; a1,m1=fitti(te,2,.013)
ca=G((t==5)&(ly==255)); ca=ca[P[ca][:,:,1].min(1)>1.18]; ce=P[ca].mean(1); no=NN[ca].mean(1); ax=ce-np.stack([ce[:,0]*.35,np.minimum(ce[:,1]-.02,1.40),np.full(len(ce),.03)],1); ca=ca[(no*ax).sum(1)>0]; a2,m2=fitti(ca,3,.004)
# collo: cilindro dalle spalle alla nuca
th,h=np.meshgrid(np.linspace(0,2*np.pi,48,endpoint=False),np.linspace(1.44,1.60,24)); cz=.004+(h-1.44)*.20; r_=.064; a3=np.stack([r_*np.sin(th),h,cz+r_*np.cos(th)],-1).reshape(-1,3); m3=np.stack([np.sin(th),0*th,np.cos(th)],-1).reshape(-1,3)
CP,CN=np.vstack([a1,a2,a3]),np.vstack([m1,m2,m3]); K=cKDTree(CP)
L0=np.linalg.norm(U0[E[:,0]]-U0[E[:,1]],axis=1)
# piega: vertici opposti di due facce vicine
ed={}; 
for i,q in enumerate(F):
    for k in range(3): ed.setdefault(tuple(sorted((q[k],q[(k+1)%3]))),[]).append(q[(k+2)%3])
Bd=np.array([v for v in ed.values() if len(v)==2]); B0=np.linalg.norm(U0[Bd[:,0]]-U0[Bd[:,1]],axis=1)
# i due strati restano cuciti: ogni punto di dentro col piu' vicino di fuori
io=np.where(fuori)[0]; ii=np.where(~fuori)[0]; dd,kk=cKDTree(U0[io]).query(U0[ii]); T=np.stack([ii,io[kk]],1); T=T[dd<.03]; T0=np.linalg.norm(U0[T[:,0]]-U0[T[:,1]],axis=1); print('cuciture',len(T),'spessore',T0.mean().round(4))
C=np.vstack([E,Bd,T]); R=np.r_[L0,B0,T0]; soft=np.r_[np.ones(len(E)),np.full(len(Bd),.10),np.full(len(T),.55)]
# base ferma: dove sta cucito alla mantellina
base=U0[:,1]<np.interp(U0[:,2],[-.13,-.03,.05,.10],[1.500,1.505,1.485,1.485]); w=np.where(base,0.,1.)
# orlo del viso
o=davanti[(U0[davanti,1]>1.50)]; an=np.arctan2(U0[o,0],U0[o,1]-1.49)      # 0 in cima, segno = lato
up=np.clip(np.cos(an),0,1); s=np.clip(np.abs(an)/(np.pi*.5),0,1)            # s=0 in cima, 1 al mento
print('orlo',len(o),'base',base.sum()); np.savez('orlo.npz',o=o,an=an)
liscio=lambda x:(lambda k:k*k*(3-2*k))(np.clip(x,0,1))
def via(tt):      # dove deve stare l'orlo al tempo tt (0 alzato, 1 giu')
    X0=U0[o]; top=np.array([[0,.0,.0]]); KT=[0,.18,.38,.58,.78,1.]
    y=np.interp(tt,KT,[1.72,1.795,1.808,1.755,1.63,1.535]); z=np.interp(tt,KT,[.246,.19,.02,-.125,-.165,-.135]); wx=np.interp(tt,KT,[1.,1.10,1.18,1.15,1.05,1.0])
    k=(1-s)[:,None]**.8; X=X0.copy(); yb=X0[:,1]-1.50; f=yb/(1.72-1.50); X[:,1]=1.50+f*(y-1.50); zb=.075; g=(X0[:,2]-zb)/(.246-zb); X[:,2]=zb*(1-f)+f*z*1.0+(g-f)*(1-liscio(tt))*(.246-zb)*1.0+(1-f)*0
    X[:,0]*=wx+ (1-np.abs(2*np.clip(f,0,1)-1))*.22*np.sin(np.pi*min(1,tt*1.1)); return X
def simula(T_tira=1.5,T_posa=1.3,fps=30,sub=12,it=6):
    x=U0.copy(); v=np.zeros_like(x); h=1/fps/sub; fr=[x.copy()]; deg=np.bincount(C.ravel(),np.r_[soft,soft].reshape(2,-1).T.ravel() if False else None,n).astype(float); deg=np.maximum(deg,1)
    for k in range(int((T_tira+T_posa)*fps)):
        for q in range(sub):
            tt=(k+q/sub)/fps; v[:,1]-=9.8*h*(w>0); v*=np.exp(-h*4.5); p=x+v*h*w[:,None]; tira=tt<T_tira; m=liscio(tt/T_tira) if tira else 1.
            if tira: Z=via(m)
            for j in range(it):
                dl=p[C[:,0]]-p[C[:,1]]; l=np.linalg.norm(dl,axis=1)+1e-9; ws=w[C[:,0]]+w[C[:,1]]; e=(l-R); g=(soft*e/l/np.maximum(ws,1e-9))[:,None]*dl; D=np.zeros_like(p)
                for c in range(3): D[:,c]=np.bincount(C[:,1],g[:,c],n)-np.bincount(C[:,0],g[:,c],n)
                p+=D*w[:,None]*np.minimum(1.,2.6/deg)[:,None]
                if tira: p[o]+=(Z-p[o])*(.35*w[o])[:,None]
                if j%3==2:
                    ds,ki=K.query(p); pen=((p-CP[ki])*CN[ki]).sum(1); z0=np.where(fuori,.0055,.0025); b=(ds<.05)&(pen<z0)&(w>0); p[b]+=CN[ki[b]]*(z0[b]-pen[b])[:,None]; x[b]+=(p[b]-x[b])*.35
            v=(p-x)/h; sp_=np.linalg.norm(v,axis=1); v*=np.minimum(1,3/np.maximum(sp_,1e-9))[:,None]; x=p
        fr.append(x.copy())
    return np.array(fr)
if __name__=='__main__':
    t0=time.time(); fr=simula(); print(fr.shape,time.time()-t0,'s'); np.save('fr.npy',fr); e=fr[:,E[:,0]]-fr[:,E[:,1]]; l=np.linalg.norm(e,axis=2)/L0; print('stiramento p1 p50 p99',np.percentile(l[-1],[1,50,99]),np.percentile(l[25],[1,50,99]))
    import cv2; corpo=[(P,G(t==0),(150,180,220)),(P,G((t==5)&(ly==255)),(120,60,60))]
    r=[]
    for k in (8,16,24,32,42,60,len(fr)-1): tavola(corpo+[(fr[k],F,(80,80,190))],'t.jpg',s=700,px=400); r.append(cv2.imread('t.jpg'))
    cv2.imwrite('cala.jpg',np.vstack(r))
