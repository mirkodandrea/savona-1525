import json,numpy as np
import os; W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','web','data',''); g=json.load(open(W+'gente.json')); b=open(W+'gente.bin','rb').read(); c=[c for c in g['corpi'] if c['n']=='eroe'][0]; o,n,i,ni=c['liv'][0]
v=np.frombuffer(b,np.dtype([('p','<i2',4),('n','i1',4),('u','<u2',2),('j','u1',4),('w','u1',4)]),n,o); P=v['p'][:,:3]/16000; F=np.frombuffer(b,'<u2' if n<65536 else '<u4',ni,i).reshape(-1,3).astype(int)
B=[g['ossa'].index(x) for x in ('pelvis','spine_01','spine_02','spine_03','clavicle_l','clavicle_r','neck_01','thigh_l','thigh_r')]; T=(np.isin(v['j'],B)*(v['w']/255.)).sum(1)>.6
np.savez('corpo.npz',P=P,F=F,T=T); R=g['riposo']; print(type(R), json.dumps(R)[:200]); print(P.min(0),P.max(0),T.sum())
for y in (.8,.9,1.0,1.1,1.3,1.45,1.5):
    q=P[T&(abs(P[:,1]-y)<.02)]; print(y,q.min(0).round(3),q.max(0).round(3))
