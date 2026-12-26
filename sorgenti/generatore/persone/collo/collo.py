# Gola e collo del protagonista: cuciti punto per punto al bordo vero del viso (nessuna giunta), con la mappa della pelle presa dal camallo;
# poi testa e cappuccio con quattro volte i poligoni, seguendo la curvatura. Uso: python collo.py cartella_web
import json, os, sys, numpy as np
from scipy.interpolate import RBFInterpolator; from scipy.spatial import cKDTree
Q=os.path.dirname(os.path.abspath(__file__))+'/'; W=sys.argv[1]; J=json.load(open(Q+'gente_prima.json')); B=open(Q+'gente_prima.bin','rb').read(); dt=np.dtype([('p','<i2',4),('n','i1',4),('u','<u2',2),('j','u1',4),('w','u1',4)])
C={c['n']:c for c in J['corpi']}; S=16000.; uni=lambda a:a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-12); sm=lambda a,b,v:(lambda q:q*q*(3-2*q))(np.clip((v-a)/(b-a),0,1))
def leggi(n,l): o,k,i,ni=C[n]['liv'][l]; return np.frombuffer(B,dt,k,o).copy(), np.frombuffer(B,'<u2',ni,i).reshape(-1,3).astype(int)
def chiavi(P): _,k=np.unique(P[:,:3],axis=0,return_inverse=True); return k.ravel()
def ao(v): return v['p'][:,3].astype(int)&255
def metti_ao(v,a): v['p'][:,3]=v['p'][:,3].astype(int)-ao(v)+np.clip(np.round(a),0,255).astype(int)
d,K=leggi('camallo',0); pd=d['p'][:,:3]/S; ud=d['u']/65535.; td=K[(d['n'][K,3]==0).all(1)&(pd[K][:,:,1]>1.36).all(1)&(abs(pd[K][:,:,0])<.14).all(1)]
def collo(e,I):
    pe=e['p'][:,:3]/S; te=I[(e['n'][I,3]==0).all(1)&(pe[I][:,:,1]>1.45).all(1)]; ck=chiavi(e['p']); E={}
    for t in te:
        for a,b in ((0,1),(1,2),(2,0)): E.setdefault((ck[t[a]],ck[t[b]]),(t[a],t[b]))
    succ={a:(b,v) for (a,b),v in E.items() if (b,a) not in E}; giri=[]; visti=set()
    for a in list(succ):
        g=[]; 
        while a in succ and a not in visti: visti.add(a); g.append(succ[a][1][0]); a=succ[a][0]
        if len(g)>8: giri.append(g)
    g=min(giri,key=lambda g:pe[g][:,1].mean()); n=len(g); b=pe[g]; print(' bordo',n,'y',b[:,1].min().round(3),b[:,1].max().round(3),'altri',[(len(q),pe[q][:,1].mean().round(3)) for q in giri])
    # mappa della pelle: il camallo portato sulla mandibola del protagonista
    ve=np.unique(te); vd=np.unique(td); s=np.array([1024,1728]); D,k=cKDTree(ud[vd]*s).query(e['u'][ve]/65535.*s); ok=(D<2.5)&(pe[ve][:,1]<1.62); a0,b0=pd[vd[k[ok]]],pe[ve[ok]]; _,un=np.unique(a0.round(4),axis=0,return_index=True)
    sposta=RBFInterpolator(a0[un],(b0-a0)[un],kernel='linear',smoothing=1e-3); qd=pd[vd]+sposta(pd[vd]); basso=qd[:,1]<1.60; T=cKDTree(qd[basso]); idx=vd[basso]
    # colonne: dal bordo, sotto il mento verso la gola, poi giu' nel colletto
    cen=np.array([0,.016]); th=np.arctan2(b[:,0],b[:,2]-cen[1]); R=12; righe=[]; f=np.clip(np.cos(th),0,1)
    ell=lambda y,rx,zf,zb:np.stack([rx*np.sin(th),np.broadcast_to(y,th.shape),cen[1]+np.where(np.cos(th)>0,zf-cen[1],cen[1]-zb)*np.cos(th)],1)
    yg=np.minimum(b[:,1]-.010,1.512+.040*(1-f)); G=ell(yg,.0535,.060,-.030); M=ell(1.475,.0555,.058,-.034); F=ell(1.425,.068,.074,-.046)
    for r in range(1,R+1):
        t=r/R; 
        if t<=.6: q=t/.6; p=(1-q)**2*b+2*q*(1-q)*(G*.72+np.stack([b[:,0]*.92,b[:,1]-.004,b[:,2]*.80+cen[1]*.20],1)*.28)+q*q*M
        else: q=(t-.6)/.4; p=M*(1-q)+F*q; p[:,[0,2]]=M[:,[0,2]]+(F-M)[:,[0,2]]*(q*q)
        righe.append(p)
    P=np.array([b]+righe)
    for _ in range(3): P[1:-1]=P[1:-1]*.5+.125*(np.roll(P,1,1)+np.roll(P,-1,1))[1:-1]+.125*(P[:-2]+P[2:])      # le irregolarita' del bordo si spengono nelle prime file
    # cartilagine appena accennata e muscoli del collo
    x,y,z=P[...,0],P[...,1],P[...,2]; v=np.arange(R+1)[:,None]/R; P[...,2]+=.0032*np.exp(-(x/.009)**2-((y-1.488)/.010)**2)*(z>.03); lat=np.exp(-((abs(x)-(.020+.5*(y-1.43)))/.010)**2)*(z>.02)*sm(.35,.7,v); P[...,2]+=.0022*lat
    dist,j=T.query(P[1:].reshape(-1,3),k=1); nu=np.zeros(R*n,dt); nu['p'][:,:3]=np.round(P[1:].reshape(-1,3)*S); src=idx[j]; nu['u']=d['u'][src]; nu['j']=d['j'][src]; nu['w']=d['w'][src]; nu['n'][:,3]=0; nu['p'][:,3]=e['p'][g[0],3]
    # la mappa: media dei piu' vicini, dove non attraversa una cucitura
    dk,jk=T.query(P[1:].reshape(-1,3),k=6); uu=ud[idx[jk]]; ww=1/(dk+.002); vic=np.linalg.norm((uu-uu[:,:1]),axis=2)<.05; ww=ww*vic; nu['u']=np.round((uu*ww[...,None]).sum(1)/ww.sum(1)[:,None]*65535)
    # le ossa: dalla testa al collo, con dolcezza
    IX=J.get('ossa') or None; base=len(e); id=lambda r,c:np.where(r==0,np.array(g)[c%n],base+(r-1)*n+c%n); tri=[]
    for r in range(R):
        c=np.arange(n); a,b_,c_,d_=id(r,c),id(r,c+1),id(r+1,c),id(r+1,c+1); tri+= [np.stack([b_,a,c_],1),np.stack([b_,c_,d_],1)]
    v2=np.concatenate([e,nu]); T2=np.concatenate(tri); us=v2['u'][T2]/65535.; largo=np.linalg.norm(us-np.roll(us,1,1),axis=2).max(1)>.06; print(' cuciture nella mappa',largo.sum(),'di',len(T2))
    extra=[]; 
    for q in np.where(largo)[0]:
        t=T2[q].copy(); u0=v2['u'][t[0]].copy()
        for h in (1,2):
            if np.linalg.norm((v2['u'][t[h]].astype(float)-u0)/65535)>.06: w=v2[t[h]].copy(); w['u']=u0; extra.append(w); t[h]=len(v2)+len(extra)-1
        T2[q]=t
    if extra: v2=np.concatenate([v2,np.array(extra,dt)])
    # il bordo del mento era seghettato: si rilassa insieme alla pelle attorno
    kk=chiavi(v2['p']); q=np.zeros((kk.max()+1,3)); q[kk]=v2['p'][:,:3]/S; TT=np.concatenate([te,T2]); ed=np.concatenate([kk[TT[:,[0,1]]],kk[TT[:,[1,2]]],kk[TT[:,[2,0]]]]); ed=np.unique(np.concatenate([ed,ed[:,::-1]]),axis=0)
    db,_=cKDTree(b).query(q); pe_=np.zeros(len(q)); pe_[np.unique(kk[TT])]=1; w=(np.clip((.017-db)/.011,0,1)*pe_*(q[:,1]<1.60))[:,None]; gr=np.bincount(ed[:,0],minlength=len(q))[:,None]
    for giro in range(24):
        m=np.zeros_like(q); np.add.at(m,ed[:,0],q[ed[:,1]]); m=np.where(gr>0,m/np.maximum(gr,1),q); q=q+(m-q)*w*(.60 if giro%2==0 else -.56)
    sp=np.linalg.norm(q[kk]-v2['p'][:,:3]/S,axis=1); print(' rilassati',(sp>1e-4).sum(),'spostamento max mm',(sp.max()*1000).round(2)); mossi=sp>2e-5; v2['p'][mossi,:3]=np.round(q[kk]*S)[mossi]
    # le ossa: il passaggio dalla testa al collo sfuma lungo la gola, senza salti fra punti vicini
    nk=len(q); nj=int(v2['j'].max())+1; D_=np.zeros((nk,nj)); cnt=np.zeros(nk); 
    for h in range(4): np.add.at(D_,(kk,v2['j'][:,h]),v2['w'][:,h]/255.)
    D_/=np.maximum(D_.sum(1,keepdims=True),1e-9); zona=(np.clip((.024-db)/.010,0,1)*pe_*(q[:,1]<1.62)); zona[np.unique(kk[np.arange(len(v2))>=base])]=1; zona[(q[:,1]<1.435)&(pe_>0)]*=.0; orig=D_.copy()
    for giro in range(60):
        m=np.zeros_like(D_); np.add.at(m,ed[:,0],D_[ed[:,1]]); m=np.where(gr>0,m/np.maximum(gr,1),D_); D_=D_+(m-D_)*zona[:,None]*.7
    toc=zona[kk]>.01; R_=D_[kk[toc]]; o4=np.argsort(-R_,1)[:,:4]; w4=np.take_along_axis(R_,o4,1); w4/=w4.sum(1,keepdims=True); wi=np.round(w4*255).astype(int); wi[:,0]+=255-wi.sum(1); v2['j'][toc]=o4; v2['w'][toc]=wi; print(' ossa sfumate',toc.sum())
    # ombra uguale sulle due pelli attorno al bordo
    p2=v2['p'][:,:3]/S; OM=lambda y:200-85*sm(1.535,1.46,y); a=ao(v2).astype(float); nuovi=np.arange(len(v2))>=base; db,_=cKDTree(b).query(p2); m=np.where(nuovi,1.,np.clip(1-db/.040,0,1)**.7*((v2['n'][:,3]==0)&(p2[:,1]>1.45)&(p2[:,1]<1.61))); metti_ao(v2,a*(1-m)+OM(p2[:,1])*m)
    I2=np.concatenate([I,T2]); normali(v2,I2,nuovi|((v2['n'][:,3]==0)&(db<.016)&(p2[:,1]<1.605))); return v2,I2
def normali(v,I,quali):
    k=chiavi(v['p']); pel=(v['n'][I,3]==0).all(1); t=I[pel]; p=v['p'][:,:3]/S; nf=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]); N=np.zeros((k.max()+1,3)); 
    for h in range(3): np.add.at(N,k[t[:,h]],nf)
    v['n'][quali,:3]=np.round(uni(N[k[quali]])*127)
def infittisci(v,I,scelti,alfa=.72):
    # ogni lato dei triangoli scelti si spezza; il punto nuovo segue la curvatura (Phong); i vicini si spezzano di conseguenza: nessuna fessura
    k=chiavi(v['p']); p=v['p'][:,:3]/S; N=uni(v['n'][:,:3].astype(float)); med=np.zeros((k.max()+1,3)); np.add.at(med,k,N); med=uni(med); duro=np.zeros(k.max()+1,bool); np.logical_or.at(duro,k,(N*med[k]).sum(1)<.86)
    es=set(); 
    for t in k[I[scelti]]:
        for a,b in ((0,1),(1,2),(2,0)): es.add((min(t[a],t[b]),max(t[a],t[b])))
    nuovi=[]; mem={}
    def mezzo(a,b):
        q=(min(a,b),max(a,b)); 
        if q in mem: return mem[q]
        w=v[a].copy(); ka,kb=k[a],k[b]; m=(p[a]+p[b])/2
        if not(duro[ka] or duro[kb]): 
            na,nb=med[ka],med[kb]; m=m+alfa*.5*(-(((m-p[a])@na)*na)-(((m-p[b])@nb)*nb))
        w['p'][:3]=np.round(m*S); la=int(v[a]['p'][3])&255; lb=int(v[b]['p'][3])&255; w['p'][3]=int(v[a]['p'][3])-la+(la+lb)//2; w['n'][:3]=np.round(uni(N[a]+N[b])*127); w['u']=(v[a]['u'].astype(int)+v[b]['u'])//2
        o={}; 
        for s in (a,b):
            for h in range(4): o[int(v[s]['j'][h])]=o.get(int(v[s]['j'][h]),0)+int(v[s]['w'][h])/2
        o=sorted(o.items(),key=lambda z:-z[1])[:4]+[(0,0)]*4; tot=sum(z[1] for z in o[:4]) or 1; ww=[int(round(z[1]*255/tot)) for z in o[:4]]; ww[0]+=255-sum(ww); w['j']=[z[0] for z in o[:4]]; w['w']=ww
        mem[q]=len(v)+len(nuovi); nuovi.append(w); return mem[q]
    out=[]
    for t in I:
        kt=k[t]; sp=[(min(kt[a],kt[b]),max(kt[a],kt[b])) in es for a,b in ((0,1),(1,2),(2,0))]; c=sum(sp); a,b,d_=t
        if c==0: out.append((a,b,d_))
        elif c==3: x,y,z=mezzo(a,b),mezzo(b,d_),mezzo(d_,a); out+=[(a,x,z),(x,b,y),(z,y,d_),(x,y,z)]
        else:
            r=[a,b,d_]
            while not(sp[0] and not sp[2]): r=r[1:]+r[:1]; sp=sp[1:]+sp[:1]
            a,b,d_=r; x=mezzo(a,b)
            if c==1: out+=[(a,x,d_),(x,b,d_)]
            else: y=mezzo(b,d_); out+=[(x,b,y),(a,x,y),(a,y,d_)]
    return np.concatenate([v,np.array(nuovi,dt)]),np.array(out)
def puliti(v):      # lo shader scarta i pesi sotto 2/255: qui non ne devono restare, o il punto cala di qualche millimetro
    w=v['w'].astype(int); m=(w<3)&(w>0); q=m.any(1); w[m]=0; k=w.argmax(1); w[np.arange(len(w)),k]+=255-w.sum(1); v['w'][q]=w[q]; return v
nuovi={}
for l in (0,1):
    e,I=leggi('eroe',l); v,I=collo(e,I)
    if l==0:
        y=v['p'][:,1]/S; tt=v['n'][:,3]; s10=(v['p'][:,3].astype(int)>>8)+128; capp=(tt==5)&(s10==10); v,I=infittisci(v,I,((tt[I]==0).all(1)&(y[I]>1.42).all(1))|(capp[I].all(1)&(y[I]>1.44).all(1)))
    print(l,'vertici',len(e),'->',len(v),'triangoli',len(I)); assert len(v)<65000; nuovi[l]=(puliti(v),I)
out=bytearray()
for c in J['corpi']:
    for l in range(4):
        if 'liv' not in c or l>=len(c['liv']): continue
        v,i=nuovi[l] if c['n']=='eroe' and l in nuovi else leggi(c['n'],l); o=len(out); out+=v.tobytes(); k=len(out); out+=i.astype('<u2').tobytes(); out+=b'\0'*(-len(out)%4); c['liv'][l]=[o,len(v),k,int(i.size)]
print('byte',len(B),'->',len(out)); open(W+'/data/gente.bin','wb').write(out); json.dump(J,open(W+'/data/gente.json','w'),separators=(',',':'))
