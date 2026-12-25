import json,numpy as np,sys
W=sys.argv[1]; O=sys.argv[2]; J=json.load(open(W+'/data/gente.json')); B=open(W+'/data/gente.bin','rb').read()
D=np.dtype([('p','<i2',4),('n','i1',4),('u','<u2',2),('j','u1',4),('w','u1',4)])
def liv(n,l): c=[c for c in J['corpi'] if c['n']==n][0]; o,m,i,k=c['liv'][l]; return np.frombuffer(B,D,m,o),np.frombuffer(B,'<u2',k,i).reshape(-1,3)
v,I=liv('eroe',0); t=v['n'][:,3]; ly=(v['p'][:,3]>>8)+128; P=v['p'][:,:3]/16000
h=(t==5)&(ly==10); idx=np.where(h)[0]; print('contigui',idx[0],idx[-1],len(idx)); rm=np.full(len(v),-1); rm[idx]=np.arange(len(idx)); F=rm[I[h[I[:,0]]]]; assert F.min()>=0; V=P[h]
from collections import Counter
osse=Counter()
for a,b in zip(v['j'][h],v['w'][h]):
    for j,w in zip(a,b): osse[J['ossa'][j]]+=int(w)
print(osse.most_common(8))
# salda i vertici doppi
k=np.round(V*8000).astype(int); u,inv=np.unique(k,axis=0,return_inverse=True); inv=inv.ravel(); print('saldati',len(u))
E=Counter()
for f in F:
    q=inv[f]
    for a,b in ((0,1),(1,2),(2,0)):
        if q[a]!=q[b]: E[tuple(sorted((q[a],q[b])))]+=1
bo=[e for e,c in E.items() if c==1]; print('lati',len(E),'bordo',len(bo),'multipli',sum(c>2 for c in E.values()))
import scipy.sparse as sp, scipy.sparse.csgraph as cg
n=len(u); vs=np.array(list(E)); g=sp.coo_matrix((np.ones(len(vs)),(vs[:,0],vs[:,1])),(n,n)); nc,lab=cg.connected_components(g,False); U=np.zeros((n,3)); np.add.at(U,inv,V); U/=np.bincount(inv)[:,None]
for c in range(nc): q=U[lab==c]; print('pezzo',c,len(q),q.min(0).round(3),q.max(0).round(3))
np.savez(O,V=V,F=F,U=U,inv=inv,idx=idx,lab=lab,Pall=P,Iall=I,t=t,ly=ly,N=v['n'][:,:3],j=v['j'],w=v['w'],rip=np.array(J['riposo']['uomo']))
