"""Unisce le parti: visibilita' del cielo, UV metriche, terreno, istanze -> GLB + dati per il visualizzatore."""
import os, sys, json, math, struct, pickle, random
import numpy as np, cv2
from maglia import *
from dati import *
import terreno as TR, lontano as LO, dettagli as DE, tetti, boschi as BO, roccia as RO, spiagge as SP, fiume as FI, campagna as CA, costa as CO

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'data')
T = Terreno(); CA.modella(T); RO.ciglio(T); SP.dune(T); FI.letto(T)

def campo_tetti(nomi):
    """quota superiore di terreno+edifici, 1 m"""
    H = T.h.copy(); x0, z0 = T.x0, T.z0
    for n in nomi:
        for poly, y in pickle.load(open(os.path.join(TMP, n+'.cop'), 'rb')):
            q = np.round((np.array([[p[0], p[-1]] for p in poly])-[x0, z0])*16).astype(np.int32)
            a = np.maximum(q.min(0)//16-1, 0); b = q.max(0)//16+3; sub = H[a[1]:b[1], a[0]:b[0]]
            if sub.size == 0: continue
            mk = np.zeros(sub.shape, np.uint8); cv2.fillPoly(mk, [q-a*16], 1, shift=4); sub[(mk > 0) & (sub < y)] = y
    return H

def cielo(P, N, H, dirs=12):
    """frazione di cielo visibile pesata col coseno"""
    g0 = T(P[:, 0], P[:, 2]); y = np.maximum(P[:, 1], g0+.8); p = P+N*.6; libero = np.zeros(len(P), bool); q = p.copy()
    for d in (.9, 1.5, 2.2, 3.0):      # si esce dall'impronta del proprio edificio
        t = P+N*d; i = np.clip(np.round(t[:, 0]-T.x0).astype(int), 0, H.shape[1]-1); j = np.clip(np.round(t[:, 2]-T.z0).astype(int), 0, H.shape[0]-1); ok = (H[j, i] <= y+.6) & ~libero; q[ok] = t[ok]; libero |= ok
    p = np.where(libero[:, None], q, P+N*1.2); som = np.zeros(len(P), np.float32); w = np.zeros(len(P), np.float32)
    for k in range(dirs):
        t = 2*math.pi*k/dirs; dx, dz = math.cos(t), math.sin(t); hor = np.zeros(len(P), np.float32)
        for d in (1.5, 3, 5, 8, 13, 21, 34):
            i = np.clip(np.round(p[:, 0]+dx*d-T.x0).astype(int), 0, H.shape[1]-1); j = np.clip(np.round(p[:, 2]+dz*d-T.z0).astype(int), 0, H.shape[0]-1)
            hor = np.maximum(hor, (H[j, i]-y)/d)
        s = hor/np.sqrt(1+hor*hor); ww = np.clip(.5*(N[:, 0]*dx+N[:, 2]*dz)+.25+.45*np.clip(N[:, 1], 0, 1), .0, 1); som += ww*(1-s)**1.2; w += ww
    return np.clip(som/np.maximum(w, 1e-4), 0, 1)

def uvmap(P, Nf):
    up = np.abs(Nf[:, 1]) > .97
    t = np.stack([Nf[:, 2], np.zeros(len(Nf)), -Nf[:, 0]], 1); l = np.linalg.norm(t, axis=1); t = np.where((up | (l < 1e-5))[:, None], [1., 0, 0], t/np.maximum(l, 1e-6)[:, None])
    b = np.cross(Nf, t); return np.stack([np.einsum('ijk,ik->ij', P, t), np.einsum('ijk,ik->ij', P, b)], -1)

class GLB:
    def __init__(s): s.bin = bytearray(); s.j = dict(asset=dict(version='2.0', generator='savona-1525'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], buffers=[]); s.mat = {}
    def acc(s, a, tgt, typ, ct, norm=False, mm=False):
        while len(s.bin) % 4: s.bin.append(0)
        o = len(s.bin); b = a.tobytes(); s.bin += b; s.j['bufferViews'].append(dict(buffer=0, byteOffset=o, byteLength=len(b), target=tgt)); d = dict(bufferView=len(s.j['bufferViews'])-1, componentType=ct, count=len(a), type=typ)
        if norm: d['normalized'] = True
        if mm: d['min'] = a.min(0).tolist(); d['max'] = a.max(0).tolist()
        s.j['accessors'].append(d); return len(s.j['accessors'])-1
    def mesh(s, nome, mat, P, N, C, UV=None, idx=None):
        if mat not in s.mat: s.mat[mat] = len(s.mat); s.j['materials'].append(dict(name=mat, doubleSided=True))
        P = P.astype(np.float32); N = N.astype(np.float32); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-6)[:, None]; C = np.clip(C*255+.5, 0, 255).astype(np.uint8)
        if idx is None:
            k = [np.round(P*500).astype(np.int32), np.round(N*100).astype(np.int32), C.astype(np.int32)]+([np.round(UV*(200 if np.abs(UV).max() > 1.01 else 16384)).astype(np.int32)] if UV is not None else [])
            key = np.ascontiguousarray(np.concatenate(k, 1)); v = key.view(np.dtype((np.void, key.dtype.itemsize*key.shape[1]))).ravel(); _, first, inv = np.unique(v, return_index=True, return_inverse=True)
            idx = inv.ravel().astype(np.uint32); P, N, C = P[first], N[first], C[first]; UV = UV[first] if UV is not None else None
        at = dict(POSITION=s.acc(P, 34962, 'VEC3', 5126, mm=True), NORMAL=s.acc(N, 34962, 'VEC3', 5126), COLOR_0=s.acc(C, 34962, 'VEC4', 5121, True))
        if UV is not None: at['TEXCOORD_0'] = s.acc(UV.astype(np.float32), 34962, 'VEC2', 5126)
        s.j['meshes'].append(dict(name=nome, primitives=[dict(attributes=at, indices=s.acc(idx.astype(np.uint32), 34963, 'SCALAR', 5125), material=s.mat[mat])])); s.j['nodes'].append(dict(name=nome, mesh=len(s.j['meshes'])-1)); s.j['scenes'][0]['nodes'].append(len(s.j['nodes'])-1); return len(P), len(idx)//3
    def salva(s, f):
        while len(s.bin) % 4: s.bin.append(0)
        s.j['buffers'] = [dict(byteLength=len(s.bin))]; js = json.dumps(s.j, separators=(',', ':')).encode(); js += b' '*(-len(js) % 4)
        open(f, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28+len(js)+len(s.bin))+struct.pack('<II', len(js), 0x4E4F534A)+js+struct.pack('<II', len(s.bin), 0x004E4942)+bytes(s.bin))

def parti(g, nomi, H=None, prefisso='', solo=None):
    tot = 0
    for n in nomi:
        z = np.load(os.path.join(TMP, n+'.npz')); mats = sorted({k.split('|')[0] for k in z.files if solo is None or solo(k.split('|')[0])})
        for mt in mats:
            P, N, C, A = (z[f'{mt}|{k}'] for k in 'PNCA'); k = len(P)
            Nf = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); Nf /= np.maximum(np.linalg.norm(Nf, axis=1), 1e-9)[:, None]
            if mt == 'tetto': g_ = N[:, :, 1] < -.2; N = np.where(g_[..., None], -N, N)
            UV = uvmap(P, Nf).reshape(-1, 2)
            if mt in ('scafo', 'legno', 'trave', 'coperta'):      # la texture ha le tavole lungo V: nei pezzi piu' larghi che alti si gira
                w_ = UV.reshape(-1, 3, 2); e_ = w_.max(1)-w_.min(1); UV = np.where((e_[:, 0] > 1.25*e_[:, 1])[:, None, None], w_[..., ::-1], w_).reshape(-1, 2)
            if f'{mt}|U' in z.files: U = z[f'{mt}|U'].reshape(-1, 2); UV = np.where(np.isfinite(U), U, UV)
            Pv, Nv = P.reshape(-1, 3), N.reshape(-1, 3); ao = np.ones(k*3, np.float32)
            if H is not None: ao = (.36+.64*cielo(Pv, Nv, H)) if n == 'citta' else .2+.8*cielo(Pv, Nv, H)
            if n == 'cattedrale':
                la = (Pv[:, 0]+14.5)*.671+(Pv[:, 2]+14.5)*.742; lb = (Pv[:, 0]+14.5)*.742-(Pv[:, 2]+14.5)*.671; ao[(la > .6) & (la < 47.6) & (np.abs(lb) < 9.3) & (Pv[:, 1] < 27.3+17.2-.42*np.abs(lb)) & (Nv[:, 1] < .5)] = .5
            f = np.repeat(A, 3); ao = np.where(f >= 0, f, ao); col = np.c_[np.repeat(C, 3, 0)/1.25, ao]
            UV -= np.floor(UV.reshape(-1, 3, 2).min(1)/8)[:, None].repeat(3, 1).reshape(-1, 2)*0
            if n == 'citta':       # la citta' va in blocchi di 100 m: quelli fuori vista non si disegnano
                c_ = P.mean(1)[:, [0, 2]]; q_ = np.floor((c_-[-300, -800])/100).astype(int); ch = q_[:, 0]*100+q_[:, 1]
                for b in np.unique(ch): m_ = np.repeat(ch == b, 3); v, t = g.mesh(f'citta_{b}|{mt}', mt, Pv[m_], Nv[m_], col[m_], UV[m_]); tot += t
                continue
            if n == 'cattedrale' and mt == 'marmo':      # il fonte scolpito sta in una mesh sua: la compressione arrotonda i vertici in proporzione alla grandezza della mesh
                c_ = P.mean(1); m_ = np.repeat(np.hypot((c_[:, 0]+14.5)*.671+(c_[:, 2]+14.5)*.742-23.5, (c_[:, 0]+14.5)*.742-(c_[:, 2]+14.5)*.671-16.3) < 1.12, 3) & np.repeat(np.abs(c_[:, 1]-28.3) < 1.1, 3); print('fonte: triangoli', int(m_.sum()//3)); v, t = g.mesh('cattedrale|fonte', mt, Pv[m_], Nv[m_], col[m_], UV[m_]); tot += t; Pv, Nv, col, UV = Pv[~m_], Nv[~m_], col[~m_], UV[~m_]
            v, t = g.mesh(f'{n}|{mt}', mt, Pv, Nv, col, UV); tot += t
    return tot

def griglia(x0, x1, z0, z1, r, fh, buco=None, gonna=2.0):
    xs, zs = np.arange(x0, x1+r/2, r), np.arange(z0, z1+r/2, r); X, Z = np.meshgrid(xs, zs); h = fh(X, Z); W, Hh = len(xs), len(zs)
    e = r*.5; N = np.stack([-(fh(X+e, Z)-fh(X-e, Z))/(2*e), np.ones_like(X), -(fh(X, Z+e)-fh(X, Z-e))/(2*e)], -1).reshape(-1, 3); P = np.stack([X, h, Z], -1).reshape(-1, 3)
    i = np.arange(W*Hh).reshape(Hh, W); a, b, c, d = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel()
    if buco is not None:
        cx, cz = (X[:-1, :-1]+r/2).ravel(), (Z[:-1, :-1]+r/2).ravel(); m = r/2-1e-3; k = ~((cx > buco[0]+m) & (cx < buco[1]-m) & (cz > buco[2]+m) & (cz < buco[3]-m));   # si tolgono solo le celle tutte dentro: i bordi si sovrappongono, mai fessure
        a, b, c, d = a[k], b[k], c[k], d[k]
    idx = np.stack([a, d, c, a, c, b], 1).ravel(); bordo = np.concatenate([i[0, :], i[1:, -1], i[-1, ::-1][1:], i[::-1, 0][1:]]); n0 = len(P); S = P[bordo].copy(); S[:, 1] -= gonna; P = np.r_[P, S]; N = np.r_[N, N[bordo]]
    q = np.arange(len(bordo)-1); idx = np.r_[idx, np.stack([bordo[q], bordo[q+1], n0+q+1, bordo[q], n0+q+1, n0+q], 1).ravel()]
    if buco is not None:      # grembiule anche attorno al buco: dove la maglia larga passa sopra quella fine non si vede piu' il cielo
        K = np.pad(k.reshape(Hh-1, W-1), 1, constant_values=True); v = i; E = [np.stack([v[j, u], v[j, u+1]], 1) for j, u in [np.where(K[:-1, 1:-1] != K[1:, 1:-1])]]+[np.stack([v[j, u], v[j+1, u]], 1) for j, u in [np.where(K[1:-1, :-1] != K[1:-1, 1:])]]; E = np.concatenate(E)
        if len(E): V = np.unique(E); n1 = len(P); S = P[V].copy(); S[:, 1] -= max(3.0, r*.6); P = np.r_[P, S]; N = np.r_[N, N[V]]; t = n1+np.searchsorted(V, E); idx = np.r_[idx, np.c_[E[:, 0], E[:, 1], t[:, 1], E[:, 0], t[:, 1], t[:, 0]].ravel()]
    return P, N, idx

def suolo(g, H):
    D = np.load(os.path.join(TMP, 'dist.npz')); dc = D['dc'].astype(np.float32); dr = D['dr'].astype(np.float32); db = TR.linea(BANCHINE)
    def campo(F, X, Z): i = np.clip(np.round(X-T.x0).astype(int), 0, F.shape[1]-1); j = np.clip(np.round(Z-T.z0).astype(int), 0, F.shape[0]-1); return F[j, i]
    rupe = TR.linea(RUPE)
    def col(P, N, vicino=True):
        X, Z = P[:, 0], P[:, 2]; c = campo(dc, X, Z); b = campo(db, X, Z); sab = np.clip(1-(c-16)/22, 0, 1)*(b > 6)*(P[:, 1] < 6)
        roc = np.clip(1-campo(rupe, X, Z)/16, 0, 1)*(P[:, 1] < 25); n = N/np.linalg.norm(N, axis=1)[:, None]; sab = CO.sabbia(sab, P); ao = .32+.68*cielo(P, n, H) if vicino else np.ones(len(P)); return np.c_[sab, roc, np.clip(1-b/3.2, 0, 1), ao]
    f = lambda X, Z: T(X, Z); RC = RO.Rocca(T); RO.aggiungi(g, RC); RS = CO.scogliera(g, T)      # sotto la rocca scolpita il terreno si abbassa
    A = (-160, 130, -190, 75); B = (-300, 520, -800, 100)
    for nome, p in (('terra0', griglia(*A, 1.0, f)), ('terra1', griglia(B[0], B[1], B[2], B[3], 1.5, f, A))): p[0][:, 1] -= RC.affonda(p[0][:, 0], p[0][:, 2])+RS.affonda(p[0][:, 0], p[0][:, 2]); print(nome, g.mesh(nome, 'terra', p[0], p[1], col(p[0], p[1]), None, p[2]))
    C = (-1090, 1090, -1290, 490); p = griglia(*C, 10.0, f, B, 6); q_ = FI.RIQ; P_ = p[0]; P_[(P_[:, 0] > q_[0]+5) & (P_[:, 0] < q_[1]-5) & (P_[:, 2] > q_[2]+5) & (P_[:, 2] < q_[3]-5), 1] -= 5; FI.aggiungi(g, T, griglia, H); q_ = CO.FITTO; P_[(P_[:, 0] > q_[0]+5) & (P_[:, 0] < q_[1]-5) & (P_[:, 2] > q_[2]+5) & (P_[:, 2] < q_[3]+5), 1] -= 5; p2 = griglia(*q_, 1.5, f); print('terra_v', g.mesh('terra_v', 'terra', p2[0], p2[1], col(p2[0], p2[1]), None, p2[2])); print('terra2', g.mesh('terra2', 'terra', p[0], p[1], col(p[0], p[1], False), None, p[2]))
    def lont(X, Z):
        h = LO.quota(X, Z); x, z = np.asarray(X), np.asarray(Z); d = (x > C[0]+15) & (x < C[1]-15) & (z > C[2]+15) & (z < C[3]-15); bord = np.clip(1-np.maximum.reduce([C[0]-x, x-C[1], C[2]-z, z-C[3]])/500, 0, 1); return np.where(d, T(x, z), h*(1-bord)+T(np.clip(x, C[0], C[1]), np.clip(z, C[2], C[3]))*bord)
    suolo.lont = lont; p = griglia(-11090, 9910, -11290, 8710, 60.0, lont, (C[0], C[1], C[2], C[3]), 0); print('terra3', g.mesh('terra3', 'terra', p[0], p[1], np.c_[np.zeros((len(p[0]), 3)), np.ones(len(p[0]))], None, p[2]))

BITTE = []       # (x, quota del giro di cavo, z)
def banchine(g, H):
    import shapely
    from shapely.geometry import LineString
    BITTE.clear(); m = Maglia(); R = random.Random(1525); asse = LineString([M(p) for p in BANCHINE]); L = asse.buffer(1.7, cap_style=2, join_style=1, quad_segs=6); interno = L.buffer(-.45); Y = 1.95
    def piano(pg, mat, y, col):
        for g_ in (pg.geoms if hasattr(pg, 'geoms') else [pg]):
            for t in shapely.constrained_delaunay_triangles(g_).geoms: m.tri(mat, *[(a[0], y, a[1]) for a in list(t.exterior.coords)[:3]], col)
    piano(interno, 'selciato', Y, (.95, .93, .9))
    for pg in (L.geoms if hasattr(L, 'geoms') else [L]):
        for r in [pg.exterior]+list(pg.interiors):       # paramento a scarpa con cordolo di grandi conci sconnessi
            n = max(8, int(r.length/1.25)); P = [r.interpolate(i/n, True) for i in range(n)]; cw = 1 if r.is_ccw else -1
            for i in range(n):
                a, b = P[i], P[(i+1) % n]; L_ = math.hypot(b.x-a.x, b.y-a.y)
                if L_ < .05: continue
                verso_terra = float(T((a.x+b.x)/2+(b.y-a.y)/L_*cw*2.6, (a.y+b.y)/2-(b.x-a.x)/L_*cw*2.6)) > .6
                if verso_terra: u = ((b.x-a.x)/L_, (b.y-a.y)/L_); w = (u[1]*cw, -u[0]*cw); X = [(b.x+w[0]*.5, Y-.16, b.y+w[1]*.5), (a.x+w[0]*.5, Y-.16, a.y+w[1]*.5), (a.x-w[0]*.6, Y+.012, a.y-w[1]*.6), (b.x-w[0]*.6, Y+.012, b.y-w[1]*.6)]; m.quad('selciato', *(X if cw > 0 else X[::-1]), (.95, .93, .9)); continue
                u = ((b.x-a.x)/L_, (b.y-a.y)/L_); w = (u[1]*cw, -u[0]*cw); k = R.uniform(.72, 1.06); dy, dp = R.uniform(-.045, .05), R.uniform(-.03, .06); c = (.93*k, .91*k, .86*k); f = lambda q, d, y: (q[0]+w[0]*d, y, q[1]+w[1]*d); A, B = (a.x+u[0]*.012, a.y+u[1]*.012), (b.x-u[0]*.012, b.y-u[1]*.012); e = .07+dp; hh = Y+.10+dy
                Q = lambda mt, X, cl: m.quad(mt, *(X if cw > 0 else X[::-1]), cl)
                Q('pietra', [f(B, e, Y-.32), f(A, e, Y-.32), f(A, e, hh-.05), f(B, e, hh-.05)], c); Q('pietra', [f(B, e, hh-.05), f(A, e, hh-.05), f(A, e-.06, hh), f(B, e-.06, hh)], c); Q('pietra', [f(B, e-.06, hh), f(A, e-.06, hh), f(A, -.62, hh), f(B, -.62, hh)], c); Q('pietra', [f(B, -.62, hh), f(A, -.62, hh), f(A, -.62, Y-.05), f(B, -.62, Y-.05)], c)
                Q('pietra', [f(B, e, Y-.32), f(B, -.05, Y-.32), f(A, -.05, Y-.32), f(A, e, Y-.32)], c)
                k = R.uniform(.84, 1.0); Q('pietra', [f((b.x, b.y), .42, -4), f((a.x, a.y), .42, -4), f((a.x, a.y), 0, Y-.3), f((b.x, b.y), 0, Y-.3)], (.80*k, .79*k, .74*k))
    n = int(asse.length/8.5)       # bitte e anelli, scalette verso l'acqua
    for i in range(1, n):
        p, q = asse.interpolate(i*8.5+R.uniform(-1.2, 1.2)), asse.interpolate(i*8.5+.5); d = math.hypot(q.x-p.x, q.y-p.y) or 1; u = ((q.x-p.x)/d, (q.y-p.y)/d); w = (-u[1], u[0])
        for s in ((1, -1) if R.random() < .35 else (R.choice((1, -1)),)):
            c = (p.x+w[0]*s*.85, Y-.05, p.y+w[1]*s*.85)
            if CO.sul_passaggio(c[0], c[2]): R.random(); continue      # la via dei pontili resta libera
            BITTE.append((float(c[0]), float(c[1])+.46, float(c[2])))
            if R.random() < .7: tetti.vaso(m, 'pietra', c, [(.19, 0), (.17, .10), (.135, .40), (.15, .52), (.21, .58), (.20, .68), (.10, .74), (0, .75)], 10, (.80, .78, .72))
            else: tetti.vaso(m, 'legno', c, [(.15, 0), (.14, .75), (.11, .86), (0, .87)], 9, (.62, .52, .42))
    for i in range(3, n, 6):
        p, q = asse.interpolate(i*8.5+4), asse.interpolate(i*8.5+4.5); d = math.hypot(q.x-p.x, q.y-p.y) or 1; u = ((q.x-p.x)/d, (q.y-p.y)/d); w = (-u[1], u[0])
        for s in (1, -1):
            if float(T(p.x+w[0]*s*7, p.y+w[1]*s*7)) > -.6: continue
            F = telaio((p.x, 0, p.y), u, (w[0]*s, w[1]*s))
            # scaletta in muratura piena accostata alla calata: ogni gradino e' un blocco con pedata sporgente, facce orientate a mano
            def blocco(a0, a1, y0, y1, b0, b1, c):
                for q, n in (((( a0, y1, b0), (a1, y1, b0), (a1, y1, b1), (a0, y1, b1)), (0, 1, 0)), (((a0, y0, b1), (a1, y0, b1), (a1, y1, b1), (a0, y1, b1)), (0, 0, 1)), (((a0, y0, b0), (a0, y0, b1), (a0, y1, b1), (a0, y1, b0)), (-1, 0, 0)), (((a1, y0, b0), (a1, y0, b1), (a1, y1, b1), (a1, y1, b0)), (1, 0, 0)), (((a0, y0, b0), (a1, y0, b0), (a1, y0, b1), (a0, y0, b1)), (0, -1, 0))):
                    X = [F(*p_) for p_ in q]; X = X if np.dot(np.cross(np.subtract(X[1], X[0]), np.subtract(X[2], X[0])), np.subtract(F(*n), F(0, 0, 0))) > 0 else X[::-1]; m.quad('pietra', *X, c, .9)
            for k in range(10):
                kc = R.uniform(.90, 1.06); c = tuple(x*kc for x in (.86, .84, .78)); y1 = Y-.02-k*.22; blocco(k*.31, k*.31+.31, -3.2, y1-.09, 1.45, 2.80, tuple(x*.93 for x in c)); blocco(k*.31-.02, k*.31+.325, y1-.09, y1, 1.45, 2.86+R.uniform(-.015, .015), c)
    CA.muretti(m, T); CO.muri(m, T); CO.costruisci_pontili(m, T); m.salva('banchine'); parti(g, ['banchine'], H)

def istanze(H):
    R = random.Random(7); al = []   # x,y,z,scala,rot,tipo (0 frutteto, 1 olivo, 2 pino, 3 cipresso, 4 quercia)
    from shapely.geometry import Polygon, Point
    from shapely.ops import unary_union
    vietato = unary_union([Polygon([tuple(M(p)) for p in q]) for q in PIAZZE+RISERVATE]).buffer(3); import arsenale as ars; vietato = vietato.union(Polygon([tuple(M(p)) for p in ars.P]))
    cc = lambda a, b: (-14.5+.671*a+.742*b, -14.5+.742*a-.671*b); vietato = vietato.union(Polygon([cc(-48, -26), cc(70, -30), cc(70, 26), cc(-48, 26)]))
    def ok(x, z, s=2.0): return bool(FI.libero(T, np.array([x]), np.array([z]), 1)[0]) and not vietato.contains(Point(x, z)) and H[int(round(z-T.z0)), int(round(x-T.x0))]-float(T(x, z)) < .3
    for o in json.load(open(os.path.join(TMP, 'orti.json')))['orti']:
        pg = Polygon(o)
        for _ in range(max(1, int(pg.area/55))):
            a, b, c, d = pg.bounds; x, z = R.uniform(a, c), R.uniform(b, d)
            if pg.buffer(-1.6).contains(Point(x, z)) and ok(x, z): al.append((x, float(T(x, z)), z, R.uniform(.55, .95), R.uniform(0, 6.28), R.choice([0, 0, 0, 1, 1, 3 if R.random() < .3 else 0])))
    rng = np.random.default_rng(3); rupe = TR.linea(RUPE); D = np.load(os.path.join(TMP, 'dist.npz')); dc = D['dc'].astype(np.float32); dens = TR.rumore(T.h.shape, 90, 11, 3)
    from citta import cinta
    dentro = TR.maschera([tuple(np.array(p)*2+ORIG) for p in cinta().exterior.coords]).astype(bool)
    def spargi(n, x0, x1, z0, z1, scelta):
        for x, z, u in zip(rng.uniform(x0, x1, n), rng.uniform(z0, z1, n), rng.random(n)):
            j, i = int(z-T.z0), int(x-T.x0); h = float(T.h[j, i])
            if dentro[j, i] or dc[j, i] < 34 or not ok(x, z): continue
            r = scelta(h, dens[j, i], u)
            if r is not None: al.append((x, h-.1, z, rng.uniform(.75, 1.25), u*37 % 6.28, r))
    def sc(h, d, u):
        if h < 9: return (0 if u < .5 else 1) if d+u*1.4 > .95 else None          # piana coltivata del Letimbro
        if h < 75: return (1 if u < .62 else 4 if u < .8 else 2 if u < .93 else 3) if d+u > .35 else None
        return (4 if u < .55 else 2) if d+u > .1 else None
    # vicino alle mura alberi veri, disposti dove il terreno li giustifica; piu' lontano continuano gli impostori di boschi.py
    n = 90000; x, z, u, v = rng.uniform(-900, 1000, n), rng.uniform(-1250, 200, n), rng.random(n), rng.random(n); j, i = (z-T.z0).astype(int), (x-T.x0).astype(int); dm = T.dmura[j, i]; k = (u < T.alb[j, i]) & ~dentro[j, i] & (dc[j, i] > 34) & (dm < 200+60*v); pres = []; griglia_ = {}
    for x, z, v, j, i in zip(x[k], z[k], v[k], j[k], i[k]):
        h = float(T.h[j, i]); kx, kz = int(x//5), int(z//5)
        if any((x-a)**2+(z-b)**2 < 4.6**2 for p in (-1, 0, 1) for q in (-1, 0, 1) for a, b in griglia_.get((kx+p, kz+q), ())) or not ok(x, z): continue
        r = (4 if v < .7 else 0) if T.riva[j, i] > .4 else (0 if v < .45 else 1 if v < .72 else 4 if v < .9 else 3) if T.conf[j, i] > .3 else (1 if v < .60 else 4 if v < .80 else 2 if v < .93 else 3) if h > 11 else (4 if (int(x//45)+int(z//45)) % 2 else 1 if v < .85 else 0); griglia_.setdefault((kx, kz), []).append((x, z)); al.append((x, h-.1, z, rng.uniform(.70, 1.30), v*37 % 6.28, r))
    print('alberi fuori le mura', sum(map(len, griglia_.values())))
    for _ in range(420):       # rupe e pendii del Priamar: macchia e lecci
        x, z = R.uniform(-150, 130), R.uniform(-190, 70);
        if ok(x, z) and rupe[int(z-T.z0), int(x-T.x0)] < 12 and 6 < float(T(x, z)) < 24: al.append((x, float(T(x, z))-.5, z, R.uniform(.22, .5), R.uniform(0, 6), R.choice([4, 1, 4])))
    import brandale; x, z = brandale.OLMO; al.append((x, float(T(x, z))-.1, z, .92, 1.1, 4))     # l'olmo della piazza, da Giordano
    x, z = M((551, 626)); al.append((float(x), float(T(x, z))-.1, float(z), .72, 1.9, 4))     # l'altro olmo, alla Maddalena (Giordano)
    for a, b, q, k in ((84, 22, .34, 1), (92, 38, .42, 1), (101, 29, .30, 1), (78, 45, .36, 1), (106, 46, .45, 0), (118, 34, .5, 1), (4, 58, .55, 1), (97, 74, .8, 1), (46, 70, .7, 1), (54, 77, .85, 4), (82, 76, .6, 1)): x, z = ars.xz(a, b); al.append((x, float(T(x, z))-.15, z, q, a*1.7 % 6.28, k))     # arbusti cresciuti fra le rovine
    p = M([(300, 1470), (290, 1490), (282, 1520)])
    for q in p: al.append((q[0], float(T(*q)), q[1], R.uniform(.7, 1), 1, 3))
    return al

def navi():
    R = random.Random(12); n = []     # tipo,x,z,rot
    def a(t, p, g): q = M(p); n.append([t, float(q[0]), float(q[1]), math.radians(g)])
    # galee affiancate al molo di S. Erasmo (veduta 1507), prua a nord
    for i in range(8): a('n_galea', (1064+i*44, 968), 91+R.uniform(-1.5, 1.5))
    for p, g in (((985, 800), 65), ((1080, 720), 20), ((1210, 780), 140)): a('n_nave', p, g)
    # darsena: leudi e navi alla calata
    for t in np.linspace(0, 1, 9): q = np.array([(790, 640), (770, 700), (768, 780), (778, 850), (812, 930)]); s = t*(len(q)-1); i = min(int(s), len(q)-2); p = q[i]+(q[i+1]-q[i])*(s-i); a('n_leudo' if R.random() < .75 else 'n_gozzo', p+np.array([16, 0]), 180+R.uniform(-8, 8)+(-18 if t > .6 else 0))
    for i in range(6): a('n_leudo', (850+i*24, 985), 95+R.uniform(-4, 4))
    a('n_nave', (880, 800), 72); a('n_nave', (925, 895), 68)
    for i in range(16): a('n_gozzo', (R.uniform(810, 940), R.uniform(690, 960)), R.uniform(0, 360))
    for p, g in (((1500, 1500), 200), ((620, 2050), 25), ((2100, 900), 160), ((-300, 2400), 330)): a('n_nave_vele', p, g)
    for p, g in (((760, 1620), 215), ((1150, 1420), 30), ((300, 1880), 200), ((-350, 1960), 10), ((1650, 1250), 190), ((950, 1900), 250)): a('n_leudo_vele', p, g)
    for i in range(5): a('n_gozzo', (R.uniform(500, 900), R.uniform(1560, 1700)), R.uniform(0, 360))
    tirate = []    # barche tirate in secco sulla spiaggia
    for i in range(14):
        t = R.random(); p = np.array([-120, 1722])*(1-t)+np.array([150, 1652])*t+np.array([0, R.uniform(-22, -8)]) if i % 2 else np.array([640, 1480])*(1-t)+np.array([1180, 1165])*t+np.array([-4, R.uniform(-20, -9)])
        q = M(p); tirate.append(['n_gozzo', float(q[0]), float(q[1]), R.uniform(0, 6.28), float(T(*q))+.42])
    return n, tirate

INGOMBRO = dict(n_galea=(-20.8, 26.8, 10.8), n_nave=(-14.8, 21.8, 5.0), n_caravella=(-9.9, 9.8, 3.3), n_leudo=(-6.9, 8.8, 2.1), n_gozzo=(-3.1, 3.1, 1.05))
def ormeggia(L, H, secca=False):
    """sposta il minimo necessario le barche che toccherebbero moli, muri o altri scafi"""
    from shapely.geometry import Polygon
    from shapely.prepared import prep
    fatti = []; mossi = []
    for q in sorted(range(len(L)), key=lambda i: -np.prod(INGOMBRO[next(k for k in INGOMBRO if L[i][0].startswith(k))][1:])):
        b = L[q]; a0, a1, w = INGOMBRO[next(k for k in INGOMBRO if b[0].startswith(k))]; c, s = math.cos(b[3]), math.sin(b[3]); lx, lz = np.meshgrid(np.arange(a0-.8, a1+1.3, .5), np.arange(-w-.8, w+1.3, .5)); lx, lz = lx.ravel(), lz.ravel(); gx, gz = lx*c+lz*s, -lx*s+lz*c; ang = np.array([(a0-.5, -w-.5), (a1+.5, -w-.5), (a1+.5, w+.5), (a0-.5, w+.5)]); ang = np.c_[ang[:, 0]*c+ang[:, 1]*s, -ang[:, 0]*s+ang[:, 1]*c]
        for k in range(1400):
            r = .55*math.sqrt(k); t = k*2.39996; x, z = b[1]+r*math.cos(t), b[2]+r*math.sin(t); i, j = np.round(x+gx-T.x0).astype(int), np.round(z+gz-T.z0).astype(int); d = (i >= 0) & (j >= 0) & (i < H.shape[1]) & (j < H.shape[0]); hh = H[j[d], i[d]]
            if secca:
                g = T.h[j[d], i[d]]
                if len(g) and (g.min() < .45 or g.max() > 3.6 or (hh-g).max() > .3): continue
            elif len(hh) and hh.max() > -.35: continue
            pg = Polygon(ang+[x, z])
            if any(pg.intersects(o) for o in fatti): continue
            break
        else: print('nessun posto per', b[0], b[1:3]); L[q] = None; continue
        if r > .1: mossi.append((b[0], round(r, 1)))
        fatti.append(pg); b[1], b[2] = float(x), float(z)
        if secca: b[4] = float(T(x, z))+.42
    print('barche spostate', len(mossi), 'su', len(L), mossi[:12]); return [b for b in L if b]

# capi d'ormeggio di ogni scafo: x della cubia di prua e di poppa, quota sul galleggiamento, mezza larghezza
CAPI = dict(n_galea=(18.3, 1.75, .25, -19.0, 2.3, .8), n_nave=(12.4, 4.0, .4, -12.6, 3.6, 1.6), n_caravella=(8.6, 2.75, .3, -8.8, 3.0, 1.0), n_leudo=(5.6, 1.55, .2, -5.9, 1.3, .5), n_gozzo=(2.6, .72, .15, -2.7, .60, .2))
def cime(L):
    """gomene: ogni barca ferma va a una o due bitte vicine senza passare sopra altri scafi; chi e' in mezzo all'acqua sta all'ancora. [barca, x, y, z locali, x, y, z a terra, lasco]"""
    from shapely.geometry import Polygon, LineString
    tipo = lambda b: next(k for k in CAPI if b[0].startswith(k)); fuori = []; usate = {}
    def mondo(b, x, z): c, s = math.cos(b[3]), math.sin(b[3]); return b[1]+x*c+z*s, b[2]-x*s+z*c
    S = [Polygon([mondo(b, x, z) for x, z in ((INGOMBRO[tipo(b)][0], -INGOMBRO[tipo(b)][2]), (INGOMBRO[tipo(b)][1], -INGOMBRO[tipo(b)][2]), (INGOMBRO[tipo(b)][1], INGOMBRO[tipo(b)][2]), (INGOMBRO[tipo(b)][0], INGOMBRO[tipo(b)][2]))]).buffer(-.5) for b in L]
    for i, b in enumerate(L):
        if b[0].endswith('vele'): continue
        t = tipo(b); a = CAPI[t]; lung = dict(n_gozzo=13, n_leudo=20).get(t, 30); n0 = len(fuori)
        for x, y, w in (a[:3], a[3:]):
            if t == 'n_gozzo' and len(fuori) > n0: break
            p = mondo(b, x, 0); q = sorted(BITTE, key=lambda q: math.hypot(q[0]-p[0], q[2]-p[1])+1.5*usate.get(q, 0))
            for q in q[:6]:
                d = math.hypot(q[0]-p[0], q[2]-p[1])
                if d > lung or d < 1.2 or any(j != i and S[j].intersects(LineString([p, (q[0], q[2])])) for j in range(len(L))): continue
                # la cima non attraversa il ponte della sua barca
                if S[i].intersection(LineString([p, (q[0], q[2])])).length > .25*(a[0]-a[3]): continue
                c, s = math.cos(b[3]), math.sin(b[3]); lato = (q[0]-p[0])*s+(q[2]-p[1])*c; usate[q] = usate.get(q, 0)+1
                fuori.append([i, x, y, round(math.copysign(w, lato), 2), round(q[0], 2), round(q[1]+.03*usate[q], 2), round(q[2], 2), round((.02, .035, .06)[(i+len(fuori)) % 3], 3)]); break
        if len(fuori) == n0:      # all'ancora: il cavo scende dalla prua
            k = mondo(b, x := a[0], 0); g = mondo(b, a[0]+a[1]*1.9+1.5, .4); fuori.append([i, a[0], a[1], a[2], round(g[0], 2), -.7, round(g[1], 2), .015])
    print('cime d\'ormeggio', len(fuori), 'all\'ancora', sum(f[5] < 0 for f in fuori), 'bitte', len(BITTE)); return fuori

def oceano():
    """normal map periodica da spettro di Phillips"""
    N, L = 512, 48.0; rng = np.random.default_rng(4); k = np.fft.fftfreq(N, L/N)*2*np.pi; KX, KY = np.meshgrid(k, k); K = np.hypot(KX, KY); K[0, 0] = 1e-6
    V = 5.5; Lw = V*V/9.81; w = np.array([.8, .6]); Ph = np.exp(-1/(K*Lw)**2)/K**4*(.25+((KX*w[0]+KY*w[1])/K)**2)*np.exp(-(K*.05)**2); Ph[0, 0] = 0
    h = np.fft.ifft2(np.sqrt(Ph)*(rng.standard_normal((N, N))+1j*rng.standard_normal((N, N)))).real; h /= h.std(); r = L/N; h *= .085
    dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))/(2*r); dy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))/(2*r); n = np.stack([-dx, -dy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1)[..., None]
    cv2.imwrite(os.path.join(OUT, 'onde.png'), np.clip((n[..., ::-1]*.5+.5)*255, 0, 255).astype(np.uint8))

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); fissi = ['citta', 'cattedrale', 'fortificazioni', 'chiese']; H = campo_tetti(fissi)
    gc, gt = GLB(), GLB(); print('triangoli citta e tetti', parti(gc, ['citta'], H, solo=lambda m: m != 'tetto'), parti(gt, ['citta'], H, solo=lambda m: m == 'tetto')); gc.salva(os.path.join(TMP, 'citta.glb')); gt.salva(os.path.join(TMP, 'tetti.glb')); g = GLB(); print('triangoli edifici', parti(g, fissi[1:]+['gioco_brandale', 'gioco_maddalena'], H)); suolo(g, H); LO.aggiungi(g); import paesi; print('triangoli paesi', parti(g, paesi.costruisci(BO.superficie(T, suolo.lont)))); banchine(g, H); SP.legni(T); print('triangoli navi e legni', parti(g, ['legni', 'n_galea', 'n_nave', 'n_nave_vele', 'n_leudo', 'n_leudo_vele', 'n_gozzo', 'n_nave_b', 'n_caravella', 'n_leudo_b', 'n_leudo_c', 'n_gozzo_b', 'n_gozzo_c'])); g.salva(os.path.join(TMP, 'savona.glb')); print('MB', len(g.bin)/1e6)
    al = istanze(H); np.array(al, np.float32).tofile(os.path.join(OUT, 'alberi.bin')); nv, ti = navi(); nv = ormeggia(nv, CO.ingombri(T, H)); ti = ormeggia(ti, H, True); import arsenale as ars; ti += [[t, *ars.xz(s, d), r, float(T(*ars.xz(s, d)))+h] for t, s, d, r, h in (('n_gozzo', 10, 14, .9, .42), ('n_gozzo', 8.5, 20, 1.2, .42), ('n_gozzo', 57, 30, 4.1, .42))]; oceano()
    VAR = dict(n_nave=('n_nave', 'n_caravella', 'n_nave_b'), n_leudo=('n_leudo', 'n_leudo_b', 'n_leudo_c'), n_gozzo=('n_gozzo', 'n_gozzo_b', 'n_gozzo_c')); cont = {}       # varianti a rotazione, senza toccare le posizioni
    for q in nv+ti:
        if q[0] in VAR: k = cont[q[0]] = cont.get(q[0], -1)+1; q[0] = VAR[q[0]][(k*2+k//3) % 3]
    # batimetria/quota per mare e onde di riva
    h = T.h; q = np.round((.5+.5*np.sign(h)*np.sqrt(np.minimum(np.abs(h), 40)/40))*255).astype(np.uint8); cv2.imwrite(os.path.join(OUT, 'fondale.png'), cv2.resize(q, (2048, 1676), interpolation=cv2.INTER_AREA)); cv2.imwrite(os.path.join(OUT, 'suoli.png'), cv2.imread(os.path.join(TMP, 'suoli.png')))
    DE.semina(T, *DE.campi(T, H, OUT), OUT); BO.semina(T, suolo.lont, OUT)
    # quote pedonali (terreno) per la passeggiata, 1 m, area centrale
    a = T.h[100+0:1400, 700:1720]; a.astype(np.float32); np.round(a*100).astype(np.int16).tofile(os.path.join(OUT, 'passo.bin'))
    json.dump(dict(navi=nv, tirate=ti, cime=cime(nv), alberi=len(al), cattedrale=json.load(open(os.path.join(TMP, 'cattedrale.json'))), fondale=[T.x0, T.z0, T.h.shape[1], T.h.shape[0]], passo=dict(x0=T.x0+700, z0=T.z0+100, w=1020, h=1300)), open(os.path.join(OUT, 'scena.json'), 'w')); print('alberi', len(al), 'navi', len(nv))
