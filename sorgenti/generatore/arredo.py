"""Prototipi dell'arredo delle strade in arredo.glb e posizioni in arredo.bin (istanze). Va lanciato dopo impacchetta.py."""
import os, json, numpy as np
from impacchetta import GLB, cielo, campo_tetti, uvmap, TMP, OUT, T
from maglia import Terreno
import costa
d = json.load(open(os.path.join(TMP, 'arredo.json'))); H = campo_tetti(['citta', 'cattedrale', 'fortificazioni', 'chiese']); g = GLB(); n = 0
for nome, tipo in d['nomi']:
    z = np.load(os.path.join(TMP, nome+'.npz'))
    for mt in sorted({k.split('|')[0] for k in z.files}):
        P, N, C, A = (z[f'{mt}|{k}'] for k in 'PNCA'); Nf = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); Nf /= np.maximum(np.linalg.norm(Nf, axis=1), 1e-9)[:, None]; UV = uvmap(P, Nf).reshape(-1, 2)
        if mt == 'trave': w_ = UV.reshape(-1, 3, 2); e_ = w_.max(1)-w_.min(1); UV = np.where((e_[:, 0] > 1.25*e_[:, 1])[:, None, None], w_[..., ::-1], w_).reshape(-1, 2)      # la venatura segue il pezzo, come in impacchetta.py
        if f'{mt}|U' in z.files: U = z[f'{mt}|U'].reshape(-1, 2); UV = np.where(np.isfinite(U), U, UV)
        f = np.repeat(A, 3); y = P[..., 1].ravel(); v, t = g.mesh(f'{nome}_{tipo}|{mt}', mt, P.reshape(-1, 3), N.reshape(-1, 3), np.c_[np.repeat(C, 3, 0)/1.25, np.where(f >= 0, f, np.clip(.62+y*.5, .62, .95) if tipo not in ('imposta', 'panni', 'tenda', 'insegna', 'grida', 'edicola', 'davanzale', 'cornice', 'cantonale', 'archetti', 'murato', 'rete') else .95)], UV); n += t
L = np.array(d['L'], np.float32)
# gli oggetti a terra sono stati posati prima che dune, battigia e ciglio modellassero il suolo: si riportano sulla superficie disegnata (maglie da 1 e da 1,5 m, banchine, gradini, selciati), non sul campo di quota
TERRA = {'botte','cassa','sacco','cesta','orcio','legnaia','carretto','catasta','balle','rete','remi','corda','ancora','travi','gru','bottega','scala'}; MURO = {'bottega', 'scala', 'retro'}; ALTO = dict(rete=.45, gru=.5, travi=.4, ancora=.5, remi=.4, carretto=.4)
from shapely import STRtree, box, points; from shapely.geometry import Polygon, LineString, Point; from glb_leggi import leggi
tipo = np.array([d['nomi'][int(i)][1] for i in L[:, 0]]); su = {int(a): int(b) for a, b in d['su']}; ing = {}
for k, (nome, t) in enumerate(d['nomi']):
    if t in TERRA or t in ('portale', 'contrafforte', 'retro'): z = np.load(os.path.join(TMP, nome+'.npz')); v = np.concatenate([z[q].reshape(-1, 3) for q in z.files if q.endswith('|P')]); ing[k] = v.min(0), v.max(0)
def mondo(l, p): p = np.asarray(p, float)*l[5:8]; c, s = np.cos(l[4]), np.sin(l[4]); return np.stack([p[..., 0]*c+p[..., 2]*s+l[1], p[..., 1]+l[2], -p[..., 0]*s+p[..., 2]*c+l[3]], -1)
piani, muri = [], []
for n_, P in leggi(os.path.join(TMP, 'savona.glb'), ('terra0', 'terra1', 'rocca', 'chiese', 'fortificazioni', 'cattedrale', 'banchine')):
    N = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); a = np.linalg.norm(N, axis=1); ok = a > 1e-6; P, ny = P[ok], np.abs(N[ok, 1]/a[ok]); ter = n_.startswith(('terra', 'rocca')); piani.append(P[ny > (.3 if ter else .95)])
    if not n_.startswith('terra'): muri.append(P[ny < .6])
for n_, P in leggi(os.path.join(TMP, 'citta.glb'), ('citta',)):       # muri, gradini, banchi e panche delle case e delle piazze, nella fascia vicina a terra
    N = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); a = np.linalg.norm(N, axis=1); m = P.mean(1); y = P[..., 1].min(1); ok = (a > 1e-4) & (np.abs(N[:, 1]) < .6*a) & (y < T(m[:, 0], m[:, 2])+1.6) & (P[..., 1].max(1) > T(m[:, 0], m[:, 2])); muri.append(P[ok])
piani, muri = np.concatenate(piani), np.concatenate(muri); bb = lambda P: box(P[..., 0].min(1), P[..., 2].min(1), P[..., 0].max(1), P[..., 2].max(1)); tp, tm = STRtree(bb(piani)), STRtree(bb(muri))
def quota(p, y):
    """suolo disegnato sotto i punti p (x, z): la superficie piu' alta che non superi di 60 cm la quota y"""
    i, j = tp.query(points(p)); A, B, C = (piani[j, k] for k in range(3)); x, z = p[i].T; D = (B[:, 0]-A[:, 0])*(C[:, 2]-A[:, 2])-(C[:, 0]-A[:, 0])*(B[:, 2]-A[:, 2]); D = np.where(np.abs(D) < 1e-9, 1e-9, D)
    u = ((x-A[:, 0])*(C[:, 2]-A[:, 2])-(C[:, 0]-A[:, 0])*(z-A[:, 2]))/D; v = ((B[:, 0]-A[:, 0])*(z-A[:, 2])-(x-A[:, 0])*(B[:, 2]-A[:, 2]))/D; h = A[:, 1]+u*(B[:, 1]-A[:, 1])+v*(C[:, 1]-A[:, 1]); ok = (u > -1e-4) & (v > -1e-4) & (u+v < 1.0001) & (h < y[i]+.6); r = np.full(len(p), -99.); np.maximum.at(r, i[ok], h[ok]); return r
q0 = Terreno()(L[:, 1], L[:, 3]); TONDI = {'botte', 'cesta', 'orcio', 'sacco', 'corda'}; storti = set(); a_terra = np.array([t in TERRA for t in tipo]) & (np.abs(L[:, 2]-q0) < 1.4); via = {}; T0 = L[:, 2].copy(); dy = T(L[:, 1], L[:, 3])-q0
for i in np.where(a_terra)[0]:
    lo, hi = ing[int(L[i, 0])]
    if tipo[i] == 'gru': lo, hi = lo.clip(-1.7, 0), hi.clip(0, 1.7)       # i piedi, non il braccio
    if i in su: continue
    if costa.sul_passaggio(L[i, 1], L[i, 3], max(hi[0]-lo[0], hi[2]-lo[2])/2): via[int(i)] = 'fra la porta e il pontile'; continue
    c = (lo+hi)/2
    gg = np.array([(x, 0, z) for x in (lo[0]*.9, c[0], hi[0]*.9) for z in (lo[2]*.9, c[2], hi[2]*.9)]) if tipo[i] not in MURO else np.array([(x, 0, -.35) for x in (lo[0]*.6, 0, hi[0]*.6)])
    y = L[i, 2]+(dy[i] if abs(dy[i]) < 1.5 else 0); w = mondo(L[i], gg); h = quota(w[:, [0, 2]], np.full(len(w), y)); h = h[h > -90]
    if not len(h): continue
    if tipo[i] in MURO: L[i, 2] += np.clip(np.median(h)-float(np.median(Terreno()(w[:, 0], w[:, 2]))), -.6, .6); continue
    if h.max()-h.min() > ALTO.get(tipo[i], .22 if tipo[i] in TONDI | {'cassa'} else .30):
        if tipo[i] in TONDI | {'cassa'}: storti.add(int(i))      # piccoli: si prova a scostarli dallo scalino
        else: via[int(i)] = 'scalino o pendio sotto'; continue
    L[i, 2] = .5*(h.min()+np.median(h))-.01
Lp = L.copy()      # prima degli scostamenti
print('riportati a terra', int((a_terra & (np.abs(L[:, 2]-T0) > .02)).sum()), 'scarto massimo', round(float(np.abs((L[:, 2]-T0)[a_terra]).max()), 2))
# chi finisce dentro un muro, una casa, un passaggio coperto o un altro oggetto si scosta di poco; se non c'e' posto si toglie. I piu' ingombranti restano dove sono
case = [Polygon(p) for p in json.load(open(os.path.join(TMP, 'case.json')))['case']]+[Polygon(p) for v in d['voltoni'] for p in v]; tc = STRtree(case); dentro = set(d['dentro']); FISSI = MURO | {'portale', 'contrafforte'}
def ingombro(i):
    """impronta un po' ridotta (chi si sfiora resta) e quote del corpo"""
    l, t = L[i], tipo[i]; lo, hi = (v.copy() for v in ing[int(l[0])])
    if t == 'gru': lo[[0, 2]] = -1.7; hi[[0, 2]] = 1.7; hi[1] = 4.5       # il braccio passa sopra
    if t in FISSI: hi[2] = min(hi[2], -.02); lo[2] = min(lo[2], -.55) if t == 'portale' else lo[2]
    m, r = (lo+hi)/2, np.maximum((hi-lo)/2-np.array([.05, 0, 0 if t in FISSI else .05])*(.3 if t in TONDI else 1), .05); a, b = m-r, m+r; y = l[2]+max(a[1], 0)*l[6]+.04, l[2]+b[1]*l[6]-.04
    if t in TONDI: p = mondo(l, m); return Point(p[0], p[2]).buffer(max(r[0], r[2])*l[5]), *y
    return Polygon(mondo(l, [(a[0], 0, a[2]), (b[0], 0, a[2]), (b[0], 0, b[2]), (a[0], 0, b[2])])[:, [0, 2]]), *y
def intralcio(i, o, messi):
    f, y0, y1 = o
    if i not in dentro and any(case[k].intersection(f).area > .02 for k in tc.query(f, predicate='intersects')): return 'dentro una casa'
    for k in tm.query(f) if i not in dentro else ():
        t = muri[k]
        if t[:, 1].max() > y0+.12 and t[:, 1].min() < y1-.05 and LineString(t[[0, 1, 2, 0]][:, [0, 2]]).intersection(f).length > .05: return 'dentro un muro'
    for k, (h, z0, z1) in messi.items():
        if z0 < y1 and z1 > y0 and abs(h.centroid.x-f.centroid.x) < 6 and abs(h.centroid.y-f.centroid.y) < 6 and h.intersection(f).area > .006: return 'addosso a un altro oggetto'
O = {int(i): ingombro(i) for i in np.where(a_terra | np.isin(tipo, ['portale', 'contrafforte', 'retro']))[0] if int(i) not in via and int(i) not in su}; griglia = {}; mossi = 0
vicini = lambda f: {k: v for a in (-1, 0, 1) for b in (-1, 0, 1) for k, v in griglia.get((int(f.centroid.x//7)+a, int(f.centroid.y//7)+b), {}).items()}
for i in sorted(O, key=lambda i: (tipo[i] not in FISSI, tipo[i] != 'gru', -O[i][0].area)):
    o = O[i]; c = None if tipo[i] in FISSI else intralcio(i, o, vicini(o[0])) or ('scalino o pendio sotto' if i in storti else None)
    if c and i not in dentro and tipo[i] != 'gru':
        P0 = L[i, 1:4].copy()
        for r, k in ((r, k) for r in (.12, .24, .36, .5, .7, .9) for k in range(12)):
            L[i, 1] = P0[0]+r*np.cos(k*np.pi/6); L[i, 3] = P0[2]+r*np.sin(k*np.pi/6); h = quota(mondo(L[i], [(x, 0, z) for x in (-.25, .25) for z in (-.25, .25)])[:, [0, 2]], np.full(4, P0[1])); L[i, 2] = h.mean()-.01
            if h.max()-h.min() > .15: continue
            o = ingombro(i)
            if not intralcio(i, o, vicini(o[0])): c = None; mossi += 1; break
        else: L[i, 1:4] = P0
    if c: via[i] = c; continue
    griglia.setdefault((int(o[0].centroid.x//7), int(o[0].centroid.y//7)), {})[i] = o
for i, b in su.items():
    if b in via: via[i] = 'senza la cassa sotto'
    else: L[i, 1:4] += L[b, 1:4]-Lp[b, 1:4]-[0, L[i, 2]-Lp[i, 2], 0]; L[i, 2] = L[b, 2]+.5*L[b, 6]
from collections import Counter; print('scostati', mossi, 'tolti', len(via), dict(Counter(via.values())), dict(Counter(str(tipo[i]) for i in via))); L = np.delete(L, sorted(via), 0)
u = np.stack([-np.sin(L[:, 4])*-1, 0*L[:, 4], np.cos(L[:, 4])], 1); fuori = np.stack([-np.sin(L[:, 4]), 0*L[:, 4], -np.cos(L[:, 4])], 1); p = L[:, 1:4]+[0, .8, 0]+fuori*.6
k = .45+.55*cielo(p, np.tile([0., 1., 0.], (len(p), 1)), H); np.c_[L, k].astype(np.float32).tofile(os.path.join(OUT, 'arredo.bin')); g.salva(os.path.join(TMP, 'arredo.glb')); print('prototipi', len(d['nomi']), 'triangoli', n, 'istanze', len(L))
