"""Pareti e speroni ricavati dalle scansioni CC0 Poly Haven. Coordinate in metri."""
from pathlib import Path
import numpy as np

# Centro, azimut tangente, larghezza, quota al piede e in cima, profondità e rotazione.
PARETI = [
    (-101, 9, 87, 30, -1, 16, 1.5, 6),
    (-94, 24, 34, 27, -2, 20, 1.9, -9),
    (-76, 31, 16, 29, -2, 24, 2.4, 7),
    (-57, 39, 27, 24, -2, 27, 2.3, -13),
    (-43, 46, -10, 25, -2, 26, 2.9, 5),
    (-26, 40, -8, 24, -2, 26, 2.2, 16),
    (-10, 44, 21, 24, -2, 27, 2.3, -10),
    (3, 54, 29, 24, -2, 26, 2.8, 6),
    (17, 54, -38, 22, -2, 25, 2.0, -14),
    (29, 37, -60, 33, -2, 25, 2.2, 12),
    (41, 18, -57, 25, -2, 25, 2.4, -5),
    (40, 2, -111, 28, -2, 23, 1.9, 9),
    (48, -15, -33, 30, -2, 23, 2.3, 14),
    (68, -29, -39, 30, -1, 22, 2.4, -8),
    (83, -48, -52, 29, -1, 18, 1.8, 6),
]

def aggiungi(g,massi,nucleo=None):
    posate = {}
    rng = np.random.default_rng(1525)
    for nome in ('mountainside','rock_face_02','boulder_01'):
        file = Path(__file__).resolve().parents[1]/'riferimenti/priamar/scansioni'/(nome+'.mesh')
        with file.open('rb') as f:
            n = int(np.fromfile(f,'<u4',1)[0])
            dati = np.fromfile(f,'<f4',n*8).reshape(n,8)
            ind = np.fromfile(f,'<u4').reshape(-1,3)
        p = dati[:,:3].astype(float)
        uv = dati[:,6:].copy()
        uv[:,1] = 1-uv[:,1]
        basso = nome=='rock_face_02'
        # Le estremità aperte della scansione rientrano nella massa di raccordo.
        x,y,z = ((p-p.min(0))/np.ptp(p,axis=0)).T
        bordi = np.maximum(0,(np.abs(x-.5)-.36)/.14)**2
        blocchi = []
        if nome=='boulder_01':
            # Conserva i centri dei massi in riva e posa il bordo inferiore
            # aperto della scansione sotto la superficie della spiaggia.
            for X,Y,Z,r,a,b,t in massi:
                if not (-120<X<90 and -45<Z and r>1.3): continue
                ca,sa=np.cos(t),np.sin(t)
                rotazione=np.array([[ca,0,-sa],[0,1,0],[sa,0,ca]])
                dimensioni=r*np.array([2.24*a,1.66,1.75*b])
                P=((p-[0,.36,0])*dimensioni)@rotazione+[X,Y,Z]
                N=(dati[:,3:6]/dimensioni)@rotazione
                C=np.ones((n,4))
                C[:,:3]*=rng.uniform(.65,.97)
                blocchi.append((P,N,C,uv,ind.ravel()+len(blocchi)*n))
            if blocchi: g.mesh('scoglio|'+nome,nome,*(np.concatenate(v) for v in zip(*blocchi)))
            continue
        for i,(cx,cz,ang,larg,base,cima,sp,rot) in enumerate(PARETI):
            t = np.radians(ang)
            dx,dz = np.cos(t),np.sin(t)
            if basso:
                if i in (0,11): continue
                anticipo = rng.uniform(-5,5)
                cx += dx*anticipo-3.1*dz
                cz += dz*anticipo+3.1*dx
                larg,base,cima,sp,rot = rng.uniform(10,19),-1.6,rng.uniform(6,13),rng.uniform(2.6,4.6),rng.uniform(-26,22)
                if i==5: cx,cz,ang,larg,cima,sp,rot=-21,42,-9,21,21,4.2,-22
                if i==6: cx,cz,ang,larg,cima,sp,rot=-5,47,25,24,24,4.4,8
            # La giacitura resta coerente fra speroni vicini. Varia la
            # porzione esposta per evitare la ripetizione speculare dei tagli.
            segno = -1 if basso and i%3==0 else 1
            if not basso:
                rot = .63*rot + .74*(8,-12,6,17,-4,20,-7,4,-5,18,-5,6,10,12,2)[i]
                base -= (2,1,6,0,9,2,4,1,8,2,0,3,7,1,3)[i]
            u = (x-.5)*larg*segno*(1.12 if not basso else 1.)+(y-.5)*np.tan(np.radians(rot))*(cima-base)
            h = base+y*(cima-base)
            if not basso:
                h += (x-.5)*np.sin(i*2.7)*5.*(1.-y)
                u += .96*np.sin(y*4+i*2.3)
            rientro = 6*np.maximum(0,(y-.76)/.24)**2
            prof = p[:,2]*sp+2.1-4*bordi-rientro+(1-y)*2.1
            if not basso:
                prof += 1.6*np.cos(4*x+i*2.6)*np.sin(2.6*y+.4*i)
            if basso: prof = p[:,2]*sp+1.6-3*bordi
            P = np.c_[cx+u*dx-prof*dz,h,cz+u*dz+prof*dx]
            if nucleo is not None: P = fondi(P,np.maximum(passo(y,.66,.97),passo(np.abs(x-.5),.36,.5)),nucleo)
            F = ind if segno>0 else ind[:,::-1]
            if nucleo is not None: q = P[F]; F = F[np.linalg.norm(q-np.roll(q,1,axis=1),axis=2).max(1)<3.4]      # via i lembi stirati dove l'orlo rientra troppo
            # Normali ricalcolate dopo l'adattamento, saldate alle cuciture UV.
            a,b,c = P[F].transpose(1,0,2)
            norm = np.cross(b-a,c-a)
            _,idv = np.unique(np.round(P,4),axis=0,return_inverse=True)
            idv = idv.ravel()
            N = np.zeros((n,3))
            for col in F.T: np.add.at(N,idv[col],norm)
            N = N[idv]
            corto = np.linalg.norm(N,axis=1)<1e-8
            N[corto] = [-dz,0.,dx]
            N /= np.linalg.norm(N,axis=1,keepdims=True)
            colore = np.ones((n,4))
            colore[:,:3] *= rng.uniform(.78,1.)*(np.array([.77,.75,.80]) if basso else 1.)      # le due scansioni prendono la stessa tinta
            blocchi.append((P,N,colore,uv,F.ravel()+len(blocchi)*n))
        posate[nome] = (blocchi,p,uv,ind)
    if nucleo is not None: riveste(posate,*nucleo)
    for nome,(blocchi,*_) in posate.items():
        g.mesh('scoglio|'+nome,nome,*(np.concatenate(v) for v in zip(*blocchi)))
    # vertici, normali e facce di ogni superficie: per il verde e per riempire il vuoto che resta dietro (roccia.py)
    return [(np.concatenate([b[0] for b in B[0]]),np.concatenate([b[1] for b in B[0]]),np.concatenate([b[4] for b in B[0]]).reshape(-1,3)) for B in posate.values()]

def passo(x,a,b):
    k = np.clip((x-a)/(b-a),0,1); return k*k*(3-2*k)

_alberi = {}
def fondi(V,e,nucleo):
    """dove e=1 il pezzo sta mezzo metro sotto la superficie del rilievo: l'orlo entra nel terreno e non si vede piu' il taglio dei poligoni"""
    from scipy.spatial import cKDTree
    P,N = nucleo[:2]; al = _alberi.setdefault(id(P),cKDTree(P)); d,j = al.query(V,k=6); w = 1/(d+.3); w /= w.sum(1,keepdims=True)
    C = (P[j]*w[...,None]).sum(1); M = (N[j]*w[...,None]).sum(1); M /= np.maximum(np.linalg.norm(M,axis=1,keepdims=True),1e-6); return V+(C-.55*M-V)*e[:,None]

def scoperto(Q,M,S):
    """punti Q del nucleo (normale orizzontale M) che nessuna scansione copre: davanti, entro 1,3 m di lato, non c'e' roccia scolpita"""
    from scipy.spatial import cKDTree
    fuori = np.ones(len(Q),bool); al = cKDTree(S)
    for avanti in (0.,1.,2.,3.2,4.6,6.2):
        d,_ = al.query(Q+M*avanti,distance_upper_bound=1.3); fuori &= ~np.isfinite(d)
    return fuori

def riveste(posate,P,N,saldo,quante=420):
    """tutto il giro del rilievo, dal piede al ciglio: dove resta a vista il nucleo liscio si stende un pezzo della stessa scansione, girato e scalato ogni volta in modo diverso.
    Il pezzo segue la superficie (non sta in piedi da solo) e i margini scendono sotto. saldo = 1 a ridosso di muri e case: li' la roccia non sporge"""
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(1527); B,p,uv,ind = posate['mountainside']; n = len(p); x,y = ((p-p.min(0))/np.ptp(p,axis=0)).T[:2]
    A = np.c_[np.ones(n),x,y,x*x,y*y,x*y]; largo = A@np.linalg.lstsq(A,p[:,2],rcond=None)[0]; fine = p[:,2]-largo; largo -= largo.mean()
    k = (np.linalg.norm(N[:,[0,2]],axis=1)>.36)&(P[:,1]>1.2)&(P[:,0]>-165)&(P[:,0]<258)&(P[:,2]>-282)&~((P[:,0]>208)&(P[:,2]>-213)); Q,M,R_ = P[k],N[k],saldo[k]
    Mo = M*[1,0,1]; Mo /= np.linalg.norm(Mo,axis=1,keepdims=True); nudo = scoperto(Q,Mo,np.concatenate([b[0] for m in ('mountainside','rock_face_02') for b in posate[m][0]])); nudo &= R_<.995; da = int(nudo.sum()); al = cKDTree(Q); messi = 0
    for i in range(quante):
        X = np.nonzero(nudo)[0]
        if len(X)<150: break
        prova = rng.choice(X,min(160,len(X)),replace=False); c = prova[int(np.argmax([nudo[v].sum() for v in al.query_ball_point(Q[prova],6.)]))]; v = np.array(al.query_ball_point(Q[c],7.)); vv = v[nudo[v]]
        if len(vv)<40: nudo[v] = False; continue
        o = Q[vv].mean(0); m = M[v].mean(0); m[1] = min(m[1],.75); m /= np.linalg.norm(m); d = np.array([m[2],0,-m[0]]); d /= np.linalg.norm(d); su = np.cross(m,d); su *= np.sign(su[1]) or 1
        L = rng.uniform(21,29); H = rng.uniform(17,23); an = np.radians(rng.uniform(-24,24)); segno = 1 if rng.random()<.5 else -1; a,b = (x-.5)*L*segno,(y-.5)*H; u,h = a*np.cos(an)-b*np.sin(an),a*np.sin(an)+b*np.cos(an)
        q = al.query_ball_point(o,24.); q = np.array(q); q = q[(M[q]@m)>.12]; K = np.c_[(Q[q]-o)@d,(Q[q]-o)@su]; dep = (Q[q]-o)@m; dist,j = cKDTree(K).query(np.c_[u,h],k=8); w = 1/(dist+.25)**2; w /= w.sum(1,keepdims=True); fondo = (dep[j]*w).sum(1); sal = (R_[q][j]*w).sum(1)
        orlo = np.maximum(passo(np.maximum(np.abs(x-.5),np.abs(y-.5)),.30,.48),passo(dist[:,0],1.,2.6)); f = 1-orlo; sc = rng.uniform(1.25,1.75)
        V = o+np.outer(u,d)+np.outer(h,su)+np.outer(fondo+f*(fine*sc*(1-.7*sal)+(largo*.45+1.05)*(1-.85*sal)+.1*sal)-.55*orlo,m)      # vicino ai muri il rilievo si appiattisce ma la pietra resta
        F = ind if (np.dot(np.cross(d*segno,su),m)>0) else ind[:,::-1]; a_,b_,c_ = V[F].transpose(1,0,2); no = np.cross(b_-a_,c_-a_); _,id_ = np.unique(np.round(V,4),axis=0,return_inverse=True); id_ = id_.ravel(); R = np.zeros((n,3)); [np.add.at(R,id_[col],no) for col in F.T]; R = R[id_]; l = np.linalg.norm(R,axis=1,keepdims=True); R = np.where(l<1e-8,m,R/np.maximum(l,1e-9))
        # le facce tutte sotto la superficie o fuori dal rilievo non servono
        F = F[(f[F]>.02).any(1)&(dist[F,0]<3.5).all(1)]
        if len(F)>200:
            us = np.unique(F); mp = np.full(n,-1); mp[us] = np.arange(len(us)); col = np.ones((len(us),4)); col[:,:3] *= rng.uniform(.80,1.); B.append((V[us],R[us],col,uv[us],mp[F].ravel()+sum(len(z[0]) for z in B))); messi += 1
        coperto = f>.45; nudo[c] = False
        if coperto.sum()<50: nudo[v] = False; continue
        v2 = np.array(al.query_ball_point(o,20.)); e,_ = cKDTree(V[coperto]).query(Q[v2]); nudo[v2[e<2.4]] = False
    print('rivestimento: pezzi',messi,'nucleo a vista: punti da',da,'a',int(nudo.sum()),'su',len(Q),'vertici',sum(len(z[0]) for z in B))
