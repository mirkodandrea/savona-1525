import numpy as np, sys, time
from scipy.spatial import cKDTree; import scipy.sparse as sp
from vedi import tavola
d=np.load('capp.npz'); U0=d['U'].copy(); inv=d['inv']; F=inv[d['F']]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]; n=len(U0)
def norm(V,F):
    c=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V)
    for k in range(3): np.add.at(N,F[:,k],c)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
N0=norm(U0,F); 
vol=np.einsum('ij,ij->i',U0[F[:,0]],np.cross(U0[F[:,1]],U0[F[:,2]])).sum()
if vol<0: F=F[:,::-1]; N0=-N0
E=np.unique(np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0)
# strato di dentro e di fuori: verso o contro l'asse della testa
asse=np.stack([np.zeros(n),np.clip(U0[:,1],1.44,1.66),np.full(n,.03)],1); r=U0-asse; r/=np.linalg.norm(r,axis=1,keepdims=True); fuori=(N0*r).sum(1)>0
A=sp.coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr(); f=fuori*1.
for _ in range(6): f=.5*f+.5*(A@f)/np.asarray(A.sum(1)).ravel()
fuori=f>.5; misto=E[fuori[E[:,0]]!=fuori[E[:,1]]]; orlo=np.unique(misto); davanti=orlo[(U0[orlo,2]>.075)]
if __name__=='__main__': print('fuori',fuori.sum(),'orlo',len(orlo),'davanti',len(davanti)); np.savez('strati.npz',fuori=fuori,orlo=orlo,davanti=davanti)
