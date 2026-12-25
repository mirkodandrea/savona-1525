"""Quali spezzoni si seguono meglio: misura in tutte le coppie quanto cambiano tono, colore, lato e volume, e tiene la meta' migliore.
Uso: python passaggi.py CARTELLA_WAV web/suoni/musica/passaggi.json"""
import sys,os,json,wave,numpy as np
SR=44100; OTT=60/108/3; BAT=int(OTT*6*SR); LEV=int(OTT*3*SR); F={'esplora':8,'quieto':4,'cima':2,'missione':8}; J={'torre':4,'consegna':3,'tardi':3,'via':2}
def leggi(p): w=wave.open(p); return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768
fr=np.fft.rfftfreq(16384,1/SR); ok=(fr>60)&(fr<5000); pc=np.round(69+12*np.log2(fr[ok]/440)).astype(int)%12; banda=np.clip((np.log2(fr[ok]/60)*3).astype(int),0,19)
def carat(x):     # x stereo: classi di altezza e colore, su una finestra
    m=x.mean(1); P=0; 
    for i in range(0,len(m)-16384+1,4096): P=P+np.abs(np.fft.rfft(m[i:i+16384]*np.hanning(16384)))[ok]**2
    c=np.sqrt(np.bincount(pc,P,12)); b=10*np.log10(np.bincount(banda,P,20)+1e-9); s=[10*np.log10((x[:,k]**2).mean()+1e-9) for k in (0,1)]; return c/np.linalg.norm(c),b,s[0]-s[1]
def dist(a,b): return 1-float(a[0]@b[0]), float(np.abs((a[1]-a[1].mean())-(b[1]-b[1].mean())).mean()), abs(a[2]-b[2]), abs(a[1].max()-b[1].max())
D=sys.argv[1]; X={n:leggi(f'{D}/{n}.wav') for n in [f+str(i+1) for f in F for i in range(F[f])]+list(J)}; bt=lambda n:J.get(n,8)
def pezzo(n,a,k=2): return X[n][LEV+a*BAT:LEV+(a+k)*BAT]
C=lambda n,a:carat(pezzo(n,a)); inz={n:C(n,0) for n in X}; fin={n:C(n,bt(n)-2) for n in X}
for f in F:
    N=[f+str(i+1) for i in range(F[f])]; g=np.array([dist(fin[a],inz[b]) for a in N for b in N if a!=b]); d=np.array([dist(C(n,2),C(n,4)) for n in N]); print(f'{f:9s} giunture: tono {g[:,0].mean():.2f} (max {g[:,0].max():.2f}) colore {g[:,1].mean():.1f} dB  lato {g[:,2].mean():.1f} dB | dentro lo spezzone: tono {d[:,0].mean():.2f} colore {d[:,1].mean():.1f} lato {d[:,2].mean():.1f}')
for a,b in (('torre','cima'),('via','missione'),('consegna','esplora'),('consegna','quieto'),('cima','esplora'),('esplora','quieto'),('quieto','esplora')):
    A=[a] if a in J else [a+str(i+1) for i in range(F[a])]; g=np.array([dist(fin[x],inz[b+str(i+1)]) for x in A for i in range(F[b])]); print(f'{a}->{b}: tono {g[:,0].mean():.2f} max {g[:,0].max():.2f} colore {g[:,1].mean():.1f}')

if len(sys.argv)>2:
    costo=lambda a,b:(lambda q:q[0]*14+q[1]+q[2]*.6+q[3]*.4)(dist(fin[a],inz[b])); T={}; scelti=[]
    for a in [f+str(i+1) for f in F for i in range(F[f])]+list(J):
        T[a]={}
        for f in F:
            L=sorted((costo(a,f+str(i+1)),i+1) for i in range(F[f]) if f+str(i+1)!=a); k=max(1,min(len(L),(len(L)+1)//2)); T[a][f]=[i for _,i in L[:k]]
            if a.startswith(f): scelti+=[dist(fin[a],inz[f+str(i)]) for i in T[a][f]]
    g=np.array(scelti); print(f'passaggi scelti nella stessa fase: tono {g[:,0].mean():.2f} max {g[:,0].max():.2f}  colore {g[:,1].mean():.1f}  lato {g[:,2].mean():.1f}')
    arrivi={n:sum(int(n[len(f):]) in T[a][f] for a in T for f in F if n.startswith(f)) for n in T if n not in J}; print('mai raggiunti:',[n for n,v in arrivi.items() if not v]); json.dump(T,open(sys.argv[2],'w'),separators=(',',':'))
