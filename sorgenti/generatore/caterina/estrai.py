# corpo di un tipo da web/data/gente.bin (livello 0) in caterina/corpo_NOME.npz: posizioni, normali, uv, ossa, pesi, tipo di materia, triangoli. uso: estrai.py WEB nome uscita
import json,sys,numpy as np
W,n,o=sys.argv[1:4]; J=json.load(open(W+'/data/gente.json')); B=open(W+'/data/gente.bin','rb').read(); c=[c for c in J['corpi'] if c['n']==n][0]; a,N,i,k=c['liv'][0]
v=np.frombuffer(B,np.dtype([('p','<i2',4),('n','i1',4),('u','<u2',2),('j','u1',4),('w','u1',4)]),N,a); T=np.frombuffer(B,'<u2',k,i).reshape(-1,3).astype(int)
np.savez(o,P=v['p'][:,:3]/16000.,N=v['n'][:,:3]/127.,U=v['u']/65535.,J=v['j'].astype(int),W=v['w']/255.,t=v['n'][:,3].astype(int),lay=v['p'][:,3].astype(int),T=T,rip=np.array(J['riposo'][c['s']]),ossa=np.array(J['ossa']),padri=np.array(J['padri']))
print(c,N,len(T)); t=v['n'][:,3]
for q in np.unique(t): m=t==q; P=v['p'][m][:,:3]/16000.; print('tipo',q,m.sum(),'y',P[:,1].min().round(3),P[:,1].max().round(3),'tri',(t[T[:,0]]==q).sum())
