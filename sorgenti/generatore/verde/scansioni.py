"""Alberi dalle scansioni di Poly Haven (CC0). Tronco e rami sono quelli veri, alleggeriti; le foglie, modellate una per una nella scansione (fino a due milioni di triangoli),
si fotografano a rametti e si rimettono come carte dove stavano. Scrive scansioni.npz (forme per piante.py) e web/tex/alberi.png -> .webp. Si rifa' solo a mano: PY scansioni.py CARTELLA_SCANSIONI NODE_MODULES"""
import json, os, sys, struct, subprocess, tempfile, numpy as np, cv2
from scipy.cluster.vq import kmeans2; from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
QUI = os.path.dirname(os.path.abspath(__file__)); WEB = os.path.join(QUI, '..', '..', 'web'); GIU, NM = sys.argv[1:3]
W, H, T = 4096, 2048, 512      # sopra: tre tronchi da 1024 e tre cortecce di ramo; sotto: sedici rametti
ATL = np.zeros((H, W, 4), np.uint8); unit = lambda v: v/np.maximum(1e-9, np.linalg.norm(v, axis=-1, keepdims=True))

def leggi(n):
    r = f'{GIU}/{n}'; j = json.load(open(r+'/m.gltf')); B = open(f"{r}/{j['buffers'][0]['uri']}", 'rb').read(); D = {}
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0)+a.get('byteOffset', 0); k = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)[a['type']]; t = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[a['componentType']]; assert not v.get('byteStride') or v['byteStride'] == k*np.dtype(t).itemsize; return np.frombuffer(B, t, a['count']*k, o).reshape(-1, k)
    for p in j['meshes'][0]['primitives']:
        m = j['materials'][p['material']]; im = j['images'][j['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]['uri']; k = 'foglie' if 'leaves' in m['name'] else 'rami' if 'branch' in m['name'] else 'tronco'
        D[k] = (acc(p['attributes']['POSITION']).astype(float), acc(p['attributes']['TEXCOORD_0']).astype(float), acc(p['indices']).reshape(-1, 3).astype(int), cv2.imread(f'{r}/{im}'))
    return D

def pezzi(P, I):
    """componenti, saldando i vertici doppi"""
    _, u = np.unique(np.round(P, 5), axis=0, return_inverse=True); u = u.ravel(); K = u[I]; n = u.max()+1; c = connected_components(coo_matrix((np.ones(len(K)*2), (np.r_[K[:, 0], K[:, 1]], np.r_[K[:, 1], K[:, 2]])), shape=(n, n)), directed=False)[1]; return c[K[:, 0]]

def riduci(P, U, I, n, err=.05):
    q, I = np.unique(I, return_inverse=True); P, U, I = P[q], U[q], I.reshape(-1, 3)
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a', 'wb').write(struct.pack('<2I', len(P), I.size)+P.astype('<f4').tobytes()+U.astype('<f4').tobytes()+I.astype('<u4').tobytes()); print('  ', subprocess.run(['node', QUI+'/semplifica.mjs', NM, d+'/a', d+'/b', str(n), str(err)], capture_output=True, text=True, check=True).stdout.strip()); I = np.fromfile(d+'/b', '<u4').astype(int).reshape(-1, 3)
    q, I = np.unique(I, return_inverse=True); return P[q], U[q], I.reshape(-1, 3)

def normali(P, I):
    _, u = np.unique(np.round(P, 4), axis=0, return_inverse=True); u = u.ravel(); f = np.cross(P[I[:, 1]]-P[I[:, 0]], P[I[:, 2]]-P[I[:, 0]]); N = np.zeros((u.max()+1, 3)); [np.add.at(N, u[I[:, k]], f) for k in range(3)]; return unit(N)[u]

def telaio(X, C):
    """assi di un ciuffo: x largo, y verso fuori (la punta), z faccia"""
    c = X.mean(0); w, E = np.linalg.eigh(np.cov((X-c).T)); z = E[:, 0]; y = c-C+np.array([0, .25, 0])*np.linalg.norm(c-C); y = y-z*(y@z); y = unit(y if np.linalg.norm(y) > 1e-3 else E[:, 2]); return c, np.cross(y, z), y, z

def foto(D, fuori, C, posto, seme):
    """un rametto della scansione visto di faccia: triangoli dal fondo in avanti, quattro volte piu' grande e poi ridotto"""
    PF, UF, IF, TF = D['foglie']; PR, UR, IR, TR = D['rami']; IR = IR[D['fini']]; X = PF[IF[fuori]].reshape(-1, 3); c, x, y, z = telaio(X, C); q = (X-c)@np.c_[x, y]; a, b = np.percentile(q, .2, 0), np.percentile(q, 99.8, 0); m = (a+b)/2; e = (b-a).max()/2*1.04; S_ = T*3; im = np.zeros((S_, S_, 4), np.uint8)
    cr = PR[IR].mean(1); d = (cr-c)@np.c_[x, y, z]; dz = np.abs((X-c)@z).max(); R = np.flatnonzero((np.abs(d[:, 0]-m[0]) < e*.8) & (np.abs(d[:, 1]-m[1]) < e) & (np.abs(d[:, 2]) < dz)); lav = []
    for P, U, I, t, w in ((PR, UR, IR[R], TR, 0), (PF, UF, IF[fuori], TF, 1)):
        p = (P[I]-c)@np.c_[x, y, z]; h, l = t.shape[:2]; u = U[I].mean(1) % 1; col = t[(u[:, 1]*h).astype(int) % h, (u[:, 0]*l).astype(int) % l].astype(float); lav.append((p, col*(1 if w else .72), np.full(len(p), w)))
    p, col, w = [np.concatenate(k) for k in zip(*lav)]; k = (w == 0) | (col.max(1) > 26); p, col = p[k], col[k];      # il nero e' il fuori della foglia
    o = p[:, :, 2].mean(1); l_ = .62+.38*np.clip((o+dz*.6)/(1.2*dz), 0, 1); col = np.clip(col*l_[:, None], 0, 255); s = np.c_[(p[:, :, 0].ravel()-m[0])/e, -(p[:, :, 1].ravel()-m[1])/e].reshape(-1, 3, 2); s = np.round((s*.5+.5)*S_*16).astype(np.int32)
    for i in np.argsort(o): cv2.fillConvexPoly(im, s[i], (*col[i], 255), cv2.LINE_8, 4)
    a_ = im[..., 3:].astype(float)/255; pr = cv2.resize(im[..., :3]*a_, (T, T), interpolation=cv2.INTER_AREA); al = cv2.resize(a_[..., 0], (T, T), interpolation=cv2.INTER_AREA); k = al > .004; rgb = np.zeros((T, T, 3)); rgb[k] = pr[k]/al[k][:, None]
    # il colore si allarga sotto il ritaglio: niente orli scuri da lontano
    for _ in range(9): g = cv2.blur(np.dstack([rgb*k[..., None], k.astype(float)]), (9, 9)); n = (~k) & (g[..., 3] > 0); rgb[n] = g[n][:, :3]/g[n][:, 3:]; k = k | n
    rgb[~k] = rgb[k].mean(0); al[:3] = al[-3:] = 0; al[:, :3] = al[:, -3:] = 0; i = posto; ATL[H-1024+(i//8)*T:H-1024+(i//8+1)*T, (i % 8)*T:(i % 8+1)*T] = np.dstack([rgb, np.clip(al*1.25, 0, 1)*255]); return round(float((al > .4).mean()), 3)

def fai(n, k, y_piatto=.10, dritto=0., liscia=1.):
    D = leggi(n); PF, UF, IF, _ = D['foglie']; print(n); base = np.random.default_rng(k+3); tr = lambda P: P-np.outer(P[:, 1], np.array(dritto)) if np.any(dritto) else P
    for q in D: P = tr(D[q][0]); D[q] = (P, *D[q][1:])
    PF = D['foglie'][0]
    # immagini: tronco intero, corteccia dei rami
    ATL[0:1024, k*1024:(k+1)*1024] = np.dstack([cv2.resize(D['tronco'][3], (1024, 1024)), np.full((1024, 1024), 255)]); ATL[k*340:k*340+340, 3072:3072+1024] = np.dstack([cv2.resize(D['rami'][3], (1024, 340)), np.full((340, 1024), 255)])
    uT = lambda U: np.c_[(k+.002+.996*np.clip(U[:, 0], 0, 1))*1024/W, (.002+.996*np.clip(U[:, 1], 0, 1))*1024/H]
    # il piede di terra della scansione se ne va
    P, U, I = D['tronco'][:3]; c = P[I].mean(1); f = np.cross(P[I[:, 1]]-P[I[:, 0]], P[I[:, 2]]-P[I[:, 0]]); f = unit(f); piede = P[(P[:, 1] > y_piatto*2) & (P[:, 1] < y_piatto*4)]; o = piede[:, [0, 2]].mean(0); r = np.percentile(np.linalg.norm(piede[:, [0, 2]]-o, axis=1), 97); I = I[~((c[:, 1] < y_piatto*2.4) & ((f[:, 1] > .72) | (np.linalg.norm(c[:, [0, 2]]-o, axis=1) > r*1.55)))]; g = pezzi(P, I); t = np.bincount(g); I = I[g == t.argmax()] if t.max() > .5*t.sum() else I; giu = np.array([o[0], y_piatto, o[1]]); print('   piede', o.round(2), 'raggio', round(float(r), 2), 'triangoli', len(I))
    C = PF[IF].mean((0, 1)); E = np.percentile(np.abs(PF-C), 98, 0); y0 = C[1]-E[1]
    cup = lambda p: unit((p-C+np.array([0, E[1]*.55, 0]))/E); ao = lambda p: np.clip(.42+.50*np.linalg.norm((p-C)/E, axis=-1)**1.5+.16*(p[..., 1]-y0)/(2*E[1]), .38, 1)
    # rami: solo i pezzi lunghi, i ramoscelli sono gia' nelle foto dei rametti
    Pr, Ur, Ir = D['rami'][:3]; g = pezzi(Pr, Ir); lo = np.full((g.max()+1, 3), 1e9); hi = -lo; q = Pr[Ir]; np.minimum.at(lo, g, q.min(1)); np.maximum.at(hi, g, q.max(1)); lung = np.linalg.norm(hi-lo, axis=1); print('   pezzi di ramo', len(np.unique(g)), 'lunghezze', np.percentile(lung[np.unique(g)], [10, 50, 90, 99]).round(2))
    D['fini'] = (lung[g] < np.percentile(lung[g], 60))      # nelle foto solo ramoscelli
    lun = np.percentile(np.linalg.norm(PF[IF].mean(1)-C, axis=1), 95); liv = []; cf = PF[IF].mean(1); rng = np.random.default_rng(k); ca = cf[rng.choice(len(cf), 60000)]; ns = {}
    # rametti da fotografare: quattro piccoli e uno grande, scelti fra i piu' pieni
    for j, nc in enumerate((110, 110, 110, 110, 60) if k == 0 else (260, 260, 260, 260, 110)):
        if nc not in ns: cc, _ = kmeans2(ca, ca[rng.choice(len(ca), nc, replace=False)], iter=12, minit='matrix', seed=k); d, l = cKDTree(cc).query(cf); ns[nc] = (cc, l, np.bincount(l, minlength=nc))
        cc, l, t = ns[nc]; fuo = np.linalg.norm((cc-C)/E, axis=1); ok = np.flatnonzero((t > np.percentile(t, 50)) & (fuo > .7)); ok = ok[rng.permutation(len(ok))[:12]]; v = [foto(D, np.flatnonzero(l == i), C, k*5+j, j) for i in ok]; o = np.argsort(np.abs(np.array(v)-(.40 if j < 4 else .46))); i = ok[o[min(j, 3) if j < 4 else 0]]; print('   rametto', j, 'triangoli', t[i], 'pieno', foto(D, np.flatnonzero(l == i), C, k*5+j, j))
    for li, (nt, nr, lmin, nc, croce, sc) in enumerate(((9000, 7000, .28, 1100, 2, 1.75) if k == 0 else (4500, 3200, .34, 560, 2, 1.30), (1400, 1100, .55, (420, 260)[k > 0], 1, (1.75, 1.45)[k > 0]), (320, 160, 1.2, 70, 1, 1.5))):
        L = []; a = riduci(P, U, I, nt, (.02, .05, .2)[li]); L.append((a[0], normali(a[0], a[2]), uT(a[1]), np.c_[ao(a[0])*.92*(a[0][:, 1] > y0)+.86*(a[0][:, 1] <= y0), np.zeros(len(a[0])), np.ones(len(a[0])), np.zeros(len(a[0]))], a[2]))
        m = lung[g] > lmin*lun*.5
        if m.any(): b = riduci(Pr, Ur, Ir[m], nr, (.02, .06, .25)[li]); u = b[1]; u = np.c_[u[:, 0]-np.floor(u[:, 0].min()), u[:, 1]-np.floor(u[:, 1].min())]; u = 1-np.abs(1-(u % 2)); v = np.clip(np.linalg.norm(b[0]-C, axis=1)/lun, 0, 1)*.25; L.append((b[0], normali(b[0], b[2]), np.c_[(3072+4+1016*u[:, 0])/W, (k*340+4+332*u[:, 1])/H], np.c_[ao(b[0])*.9, v, np.ones(len(u)), np.zeros(len(u))], b[2]))
        cc, _ = kmeans2(ca, ca[rng.choice(len(ca), nc, replace=False)], iter=10, minit='matrix', seed=k+li); l = cKDTree(cc).query(ca)[1]
        for i in range(nc):
            X = ca[l == i]
            if len(X) < 12: continue
            c, x, y, z = telaio(X, C); q = (X-c)@np.c_[x, y]; e = np.sqrt(np.prod(np.percentile(np.abs(q), 95, 0)))*sc*base.uniform(.95, 1.15)
            for w in range(croce):
                j = k*5+(4 if li else int(base.integers(0, 4))); s = 1 if base.random() < .5 else -1; r_ = base.normal(0, .35); xx = x*np.cos(r_)+y*np.sin(r_); yy = y*np.cos(r_)-x*np.sin(r_); zz = z
                if w: xx, zz = z*.94+x*.34, -x*.94+z*.34; c = c+base.normal(0, .12*e, 3)
                if zz@cup(c) < 0: zz = -zz; xx = -xx
                Pc = []; Uc = []; Nc = []
                for v_ in (-1, 1):
                    for u_ in (-1, 0, 1): p = c+xx*(u_*e)+yy*(v_*e)+zz*((.22 if u_ == 0 else -.10)*e); Pc.append(p); Uc.append((((j % 8)+.5+u_*s*.5*.985)*T/W, (H-1024+((j//8)+.5-v_*.5*.985)*T)/H)); Nc.append(unit(cup(p)*.72+unit(zz+xx*u_*.55)*.28))
                Pc = np.array(Pc); L.append((Pc, np.array(Nc), np.array(Uc), np.c_[ao(Pc), [.28]*3+[.55]*3, np.zeros(6), np.ones(6)], np.array([[0, 1, 4], [0, 4, 3], [1, 2, 5], [1, 5, 4]])))
        n0 = 0; Z = [[], [], [], [], []]
        for a in L: [Z[q].append(a[q] if q < 4 else a[q]+n0) for q in range(5)]; n0 += len(a[0])
        Z = [np.concatenate(q) for q in Z]; Z[0] = Z[0]-giu; liv.append(Z); print('   livello', li, 'vertici', len(Z[0]), 'triangoli', len(Z[4]), 'alto', Z[0][:, 1].max().round(2))
    return liv

if __name__ == '__main__':
    F = {}
    for k, (n, y, d) in enumerate((('tree_small_02', .06, (.0, 0, .22)), ('island_tree_01', .10, (0, 0, 0)), ('island_tree_02', .10, (.0, 0, .30)))):
        for li, Z in enumerate(fai(n, k, y, d)): [F.__setitem__(f'{n}_{li}_{q}', Z[i].astype(np.uint16 if q == 'I' else np.float32)) for i, q in enumerate('PNUAI')]
    v = cv2.imread(os.path.join(WEB, 'tex', 'verde.webp'), cv2.IMREAD_UNCHANGED); x, y, q = [int(round(c*v.shape[1])) for c in json.load(open(os.path.join(QUI, 'caselle.json')))['arancia']]; ATL[H-T:, 7*T:] = cv2.resize(v[y:y+q, x:x+q], (T, T), interpolation=cv2.INTER_CUBIC)      # l'arancia, dall'altro atlante
    np.savez_compressed(os.path.join(QUI, 'scansioni.npz'), **F); f = os.path.join(QUI, 'alberi.png'); cv2.imwrite(f, ATL); subprocess.run(['cwebp', '-quiet', '-mt', '-exact', '-sharp_yuv', '-q', '86', '-alpha_q', '90', f, '-o', os.path.join(WEB, 'tex', 'alberi.webp')], check=True); cv2.imwrite(f, cv2.resize(ATL, (W//2, H//2), interpolation=cv2.INTER_AREA)); subprocess.run(['cwebp', '-quiet', '-mt', '-exact', '-sharp_yuv', '-q', '84', '-alpha_q', '90', f, '-o', os.path.join(WEB, 'tex', 'm', 'alberi.webp')], check=True); os.remove(f); print('atlante KB', os.path.getsize(os.path.join(WEB, 'tex', 'alberi.webp')) >> 10)
