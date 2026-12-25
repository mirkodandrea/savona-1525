"""Dove cresce il verde (ricerca e fonti: vedi pagina delle fonti). Tutto procedurale, dai dati gia' prodotti dalla citta': lotti a verde (orti.json), case, suoli, arredi, usura.
- orti: i lotti contigui si uniscono in poderetti cintati (le 'muragie de li orti' sono documentate); dentro aiuole diverse, sentieri di terra, qualche albero, pergola contro la casa, pozzo o vasca
- lotti piccoli nel cuore degli isolati: cortili di terra battuta, non prati
- erbe da crepa: al piede dei muri, a gruppi, fitte nei vicoli trascurati e verso le mura, quasi nulle nelle vie nobili e al centro delle piazze
- olmi delle piazze, albero grande davanti al Duomo, chiostri, giardino del vescovo, giardinetti degli oratori
Scrive web/data/verde.bin (istanze), web/data/orti.glb (muretti, vasche), web/data/verde_urti.bin (tronchi e steccati per gli urti), ridipinge suoli.png e suoli2.png nei lotti verdi, lascia in ciuffi.bin i soli sassi."""
import os, sys, json, math, struct, shutil, numpy as np, cv2
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(QUI, '..')); os.chdir(os.path.join(QUI, '..'))
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter, label, binary_fill_holes
from scipy.spatial import cKDTree
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely import contains_xy
from maglia import *
from dati import *
from impacchetta import T, campo_tetti, GLB, parti
DATI = os.path.join(QUI, '..', '..', 'web', 'data'); TIPI = {q['n']: i for i, q in enumerate(json.load(open(os.path.join(DATI, 'piante.json')))['tipi'])}; J = lambda f: json.load(open(os.path.join(TMP, f)))
X0, Z0, R_, N = -260., -780., .45, 2048
g = np.random.default_rng(1525); I = []; URTI = []        # I: x, y, z, scala, rotazione, tipo, tinta, nx, nz
def alt(x, z): return float(T(x, z))
def metti(t, x, z, s=1., rot=None, y=None, tinta=None, piano=False, giu=0.):
    y = alt(x, z) if y is None else y; nx = nz = 0.
    if piano: e = .5; nx, nz = (alt(x-e, z)-alt(x+e, z))/(2*e), (alt(x, z-e)-alt(x, z+e))/(2*e)
    I.append((x, y-giu, z, s, g.uniform(0, 2*math.pi) if rot is None else rot, TIPI[t], g.uniform(.0, 1.) if tinta is None else tinta, nx, nz))
def tronco(x, z, r, h=2.2, y=None): URTI.append((x, alt(x, z) if y is None else y, z, r, r, 0., h))
def stecca(x, z, u, l, h=1.35): URTI.append((x, alt(x, z), z, l/2, .06, math.atan2(-u[1], u[0]), h))

# ------------------------------------------------------------------ campi letti dalla citta'
H = campo_tetti(['citta', 'cattedrale', 'fortificazioni', 'chiese']); ALTO = H-T.h
def cella(F, x, z): return F[np.clip(np.round(np.asarray(z)-T.z0).astype(int), 0, F.shape[0]-1), np.clip(np.round(np.asarray(x)-T.x0).astype(int), 0, F.shape[1]-1)]
suoli = cv2.imread(os.path.join(TMP, 'suoli.png'))[..., ::-1].copy(); VIA = suoli[..., 0] > 100; _i = lambda v, o: np.clip(((np.asarray(v)-o)/R_).astype(int), 0, N-1); suo = lambda F, x, z: F[min(max(int((z-Z0)/R_), 0), N-1), min(max(int((x-X0)/R_), 0), N-1)]
CASE = [Polygon(p) for p in J('case.json')['case']]; CASE = [p if p.is_valid else p.buffer(0) for p in CASE]; TC = STRtree(CASE)
casa = np.zeros((N, N), np.uint8); [cv2.fillPoly(casa, [np.round((np.array(p.exterior.coords)-[X0, Z0])/R_*8).astype(np.int32)], 1, 8, 3) for p in CASE if p.geom_type == 'Polygon']
gx, gz = np.meshgrid(X0+(np.arange(N)+.5)*R_, Z0+(np.arange(N)+.5)*R_); PIENO = (casa > 0) | (cella(ALTO, gx, gz) > 1.2); MURO = edt(~PIENO)*R_; DVIA = edt(~VIA)*R_
dm = lambda x, z: float(suo(MURO, x, z))
AR = J('arredo.json'); nomi = [n[1] for n in AR['nomi']]; A_ = [(nomi[int(l[0])], *l[1:5]) for l in AR['L']]; ALTI = ('davanzale', 'cornice', 'imposta', 'vaso', 'archetti', 'insegna', 'tenda', 'panni', 'ballatoio', 'cantonale')
porte = np.array([(a[1], a[3]) for a in A_ if a[0] in ('porta', 'portale', 'bottega', 'scala')]); KP = cKDTree(porte); terra_ = np.array([(a[1], a[3]) for a in A_ if a[0] not in ALTI and a[0] not in ('corda',)]); KT = cKDTree(terra_)
f_ = os.path.join(QUI, 'posti_covoni.json'); FIENO = np.array(json.load(open(f_)), float).reshape(-1, 2)          # posti da lasciare liberi, fissi: fieno.json si ricalcola DOPO il verde e leggerlo qui farebbe un giro
KF = cKDTree(FIENO) if len(FIENO) else None
porta_ = lambda x, z: float(KP.query((x, z))[0]); ogg = lambda x, z: float(KT.query((x, z))[0]); fieno = lambda x, z: float(KF.query((x, z))[0]) if KF else 99.
usura = cv2.imread(os.path.join(DATI, 'usura.png'), 0).astype(np.float32)/255; us = lambda x, z: float(usura[int(np.clip(round(z+1200), 0, usura.shape[0]-1)), int(np.clip(round(x+400), 0, usura.shape[1]-1))])
from citta import cinta
DENTRO = cinta(); from shapely.affinity import affine_transform
DENTRO = Polygon([tuple(M(p)) for p in np.array(DENTRO.exterior.coords)*2+ORIG]) if abs(np.array(DENTRO.exterior.coords)).max() > 1e4 else DENTRO
MU_ = DENTRO.exterior; piazze = [Polygon([tuple(M(p)) for p in q]) for q in PIAZZE]; PZ = unary_union(piazze); RIS = unary_union([Polygon([tuple(M(p)) for p in q]).buffer(0) for q in RISERVATE])
TAB = {}
def rumore(x, z, scala, seme):
    G = TAB[seme] if seme in TAB else TAB.setdefault(seme, np.random.default_rng(seme).random((257, 257))); u, v = (x/scala) % 256, (z/scala) % 256; i, j = int(u), int(v); a, b = u-i, v-j; a, b = a*a*(3-2*a), b*b*(3-2*b); return (G[j, i]*(1-a)+G[j, i+1]*a)*(1-b)+(G[j+1, i]*(1-a)+G[j+1, i+1]*a)*b

# ------------------------------------------------------------------ muretti
_ct, _st, _r = np.cos(np.arange(12)*math.pi/6)[:, None], np.sin(np.arange(12)*math.pi/6)[:, None], np.array([1.2, 2., 3.2, 5., 8., 13., 21.])
def cielo(x, y, z):
    """quanto cielo si vede da un punto: orizzonte dei tetti in dodici direzioni"""
    m = np.maximum((cella(H, x+_ct*_r, z+_st*_r)-y-.3)/_r, 0).max(1); return float((1/(1+m*m)).mean())
def luce_(p): x, z = p; return .40+.55*cielo(x, alt(x, z)+.9, z)
MM = Maglia(); PIE = (1.16, 1.10, .98)
def muretto(P, h=1.8, sp=.36, seme=0, testa=(True, True)):
    """muro d'orto lungo la spezzata P: a pietra, cresta irregolare con lastre; segue il terreno a gradoni morbidi"""
    q = np.random.default_rng(seme+77); P = [np.array(p, float) for p in P]
    for (A, B), k in zip(zip(P[:-1], P[1:]), range(len(P))):
        L = np.linalg.norm(B-A)
        if L < .15: continue
        u = (B-A)/L; n = np.array([-u[1], u[0]]); m = max(1, int(round(L/1.6))); s = np.linspace(0, L, m+1); y = np.array([alt(*(A+u*a)) for a in s]); hh = h*(1+.06*np.sin(s*.7+seme)+q.normal(0, .02, m+1)); c = tuple(v*q.uniform(.86, 1.06) for v in PIE); F = lambda a, yy, b: (A[0]+u[0]*a+n[0]*b, yy, A[1]+u[1]*a+n[1]*b); ll = {e: luce_((A+B)/2+n*e*.7) for e in (1, -1)}; lt = max(ll.values())
        for i in range(m):
            a0, a1, y0, y1 = s[i], s[i+1], y[i], y[i+1]; t0, t1 = y0+hh[i], y1+hh[i+1]; w = sp/2
            for e in (1, -1):
                Q = [F(a0, y0-.45, e*(w+.05)), F(a1, y1-.45, e*(w+.05)), F(a1, t1, e*w), F(a0, t0, e*w)]; MM.quad('muratura', *(Q if e > 0 else Q[::-1]), c, ll[e])
            o = w+.05; k_ = tuple(v*q.uniform(.80, 1.05) for v in (.80, .78, .73)); d = q.uniform(-.012, .012)
            C = [F(a0, t0+.07+d, -o), F(a0, t0+.07+d, o), F(a1, t1+.07+d, o), F(a1, t1+.07+d, -o)]; MM.quad('pietra', *C, k_, lt)
            for e in (1, -1): Q = [F(a0, t0-.01, e*o), F(a1, t1-.01, e*o), F(a1, t1+.07+d, e*o), F(a0, t0+.07+d, e*o)]; MM.quad('pietra', *(Q if e > 0 else Q[::-1]), tuple(.9*v for v in k_), ll[e])
        for a, i, e in ((0, 0, -1), (L, m, 1)):
            w = sp/2+.05; Q = [F(a, y[i]-.45, -w), F(a, y[i]-.45, w), F(a, y[i]+hh[i]+.07, w), F(a, y[i]+hh[i]+.07, -w)]; MM.quad('muratura', *(Q if e < 0 else Q[::-1]), c, lt)
def stipite(p, h, u):
    y = alt(*p); F = telaio((p[0], 0, p[1]), (u[0], u[1])); MM.box('pietra', F, -.21, .21, y-.4, y+h+.16, -.23, .23, (1.0, .96, .86), luce_(p)); MM.box('pietra', F, -.26, .26, y+h+.16, y+h+.25, -.28, .28, (.95, .91, .82), luce_(p), fondo=True)
def vasca(p, u, a=.95, b=.55):
    """vasca di pietra per annaffiare"""
    y = max(alt(p[0]+i, p[1]+j) for i in (-.6, 0, .6) for j in (-.6, 0, .6)); F = telaio((p[0], 0, p[1]), u); s = .15; c = (.82, .79, .72)
    for q in ((-a, a, -b, -b+s), (-a, a, b-s, b), (-a, -a+s, -b+s, b-s), (a-s, a, -b+s, b-s)): MM.box('pietra', F, q[0], q[1], y-.5, y+.62, q[2], q[3], c, luce_(p))
    MM.acqua(F, -a+s, a-s, -b+s, b-s, y+.50, .45)

# ------------------------------------------------------------------ poderetti: lotti contigui uniti
lotti = [Polygon(o) for o in J('orti.json')['orti']]; lotti = [p if p.is_valid else p.buffer(0) for p in lotti]; lotti = [p for p in lotti if cella(ALTO, *p.representative_point().coords[0]) < 1.2]
tr = STRtree(lotti); vic = [[] for _ in lotti]
for i, p in enumerate(lotti):
    for j in tr.query(p.buffer(.4)):
        if j != i and p.buffer(.4).intersection(lotti[j]).area > .8: vic[i].append(int(j))
def libero(p): return p.buffer(-.05)
ordine = sorted(range(len(lotti)), key=lambda i: (round(lotti[i].centroid.x/40), lotti[i].centroid.y)); preso = {}; POD = []
CH = campo_tetti(['chiese'])-T.h > 1.2; DCH = edt(~CH)
for i in ordine:
    if i in preso: continue
    q = np.random.default_rng(int(abs(lotti[i].centroid.x)*100)*7+int(abs(lotti[i].centroid.y)*100)); meta = q.uniform(150, 390); gr = [i]; preso[i] = len(POD); a = lotti[i].area
    while a < meta:
        c = unary_union([lotti[k] for k in gr]).centroid; cand = [j for k in gr for j in vic[k] if j not in preso]
        if not cand: break
        j = min(cand, key=lambda k: lotti[k].centroid.distance(c)); preso[j] = len(POD); gr.append(j); a += lotti[j].area
    p = unary_union([lotti[k].buffer(.32, join_style=2) for k in gr]).buffer(-.32, join_style=2); p = max(p.geoms, key=lambda s: s.area) if p.geom_type != 'Polygon' else p; POD.append(dict(p=Polygon(p.exterior), a=a, gr=gr, seme=int(q.integers(1 << 30))))
def bordo(p, passo=.5):
    e = p.exterior; n = max(8, int(e.length/passo)); return [(e.interpolate(k*e.length/n).coords[0], e.interpolate((k+.5)*e.length/n).coords[0]) for k in range(n)]
occupato = STRtree([d['p'] for d in POD])
for k, d in enumerate(POD):
    p = d['p']; c = p.centroid; x, z = c.x, c.y; q = np.random.default_rng(d['seme']); v = q.random(); zona_fitta = us(x, z) < .42 or min((l.distance(p) for l in [PZ]), default=99) < 45
    vicino_chiesa = float(cella(DCH, x, z)) < 16; vesc = -75 < x < -8 and -115 < z < -52
    d['tipo'] = 'vescovo' if vesc else 'cortile' if d['a'] < 72 else 'frati' if vicino_chiesa and d['a'] > 110 else 'cortile' if d['a'] < 150 and v < (.55 if zona_fitta else .28) else 'frutteto' if v > .84 else 'vigna' if v > .765 and d['a'] > 200 and MU_.distance(c) < 60 else 'incolto' if v > .735 and MU_.distance(c) < 45 else 'orto'

# ------------------------------------------------------------------ cinte e varchi
G2 = np.zeros((N, N), np.uint8); B2 = suoli[..., 2].copy(); s2 = cv2.imread(os.path.join(DATI, 'suoli2.png')); ANG = s2[..., 0].copy()          # suoli2 in BGR: B = angolo dei solchi
def dipingi(F, p, v):
    for q in ([p] if p.geom_type == 'Polygon' else getattr(p, 'geoms', [])):
        if q.geom_type == 'Polygon' and not q.is_empty: cv2.fillPoly(F, [np.round((np.array(q.exterior.coords)-[X0, Z0])/R_*8-4).astype(np.int32)], int(v), 8, 3)
for l in lotti: dipingi(B2, l, 0)
SAG = (campo_tetti(['cattedrale'])-T.h) > .10; DSAG = edt(~SAG)
def chiuso(w, p):
    """una facciata a meno di tre metri e mezzo dal muro, dalla parte dell'orto: li' il muro chiuderebbe portici e finestre"""
    m = np.array(w); q = np.array(p.exterior.interpolate(p.exterior.project(Point(m))).coords[0]); r = np.array(p.representative_point().coords[0]); best = [False]*2
    for k, a in enumerate((0, 1)):
        i = p.exterior.project(Point(m)); t = np.array(p.exterior.interpolate(i+.1).coords[0])-np.array(p.exterior.interpolate(i-.1).coords[0]); n = np.array([t[1], -t[0]])/max(1e-6, np.hypot(*t))*(1 if a else -1)
        if contains_xy(p, *(q+n*.4)): best[k] = any(suo(PIENO, *(q+n*s)) for s in (1., 1.7, 2.4, 3.1, 3.6))
    return any(best)
MURI = []; nmur = ncan = 0; VARCHI = []
def linea_libera(a, b): m = (np.array(a)+b)/2; return dm(*m) > .30 and fieno(*m) > 3.
for k, d in enumerate(POD):
    p = d['p']; q = np.random.default_rng(d['seme']+5); B = bordo(p); n = len(B); cl = []
    dentro = p.buffer(-.28)
    for (a, m) in B:
        c = np.array(p.exterior.interpolate(p.exterior.project(Point(m))+.05).coords[0])-np.array(p.exterior.interpolate(p.exterior.project(Point(m))-.05).coords[0]); nn = np.array([c[1], -c[0]])/max(1e-6, np.hypot(*c)); f = np.array(m)+nn*.9
        if contains_xy(p, *f): nn = -nn; f = np.array(m)+nn*.9
        if dm(*m) < .35 or dm(*f) < .30: cl.append(('casa', -1)); continue
        o = [int(j) for j in occupato.query(Point(f)) if j != k and POD[j]['p'].contains(Point(f))]; cl.append(('orto', o[0]) if o else ('via' if suo(DVIA, *f) < 1.6 else 'vuoto', -1))
    s0 = next((i for i in range(n) if cl[i] != cl[i-1]), 0); run = []; i = 0
    while i < n:
        a = i
        while i < n and cl[(s0+i) % n] == cl[(s0+a) % n]: i += 1
        run.append((cl[(s0+a) % n], [B[(s0+t) % n][0] for t in range(a, i)]+[B[(s0+i) % n][0]]))
    # tratti brevissimi di altro genere non spezzano il muro
    d['aperto'] = False
    for (t, altro), L in run:
        ls = LineString(L); lung = ls.length
        if t == 'casa' or lung < .7 or (t == 'orto' and altro < k): d['aperto'] |= t in ('via', 'vuoto') and lung >= .7; continue
        if t == 'orto' and POD[altro]['tipo'] == d['tipo'] == 'vescovo': continue
        L = [np.array(ls.simplify(.22).coords)]; ls = LineString(L[0]); lung = ls.length; strada = t in ('via', 'vuoto')
        if strada: ls_ = ls.parallel_offset(.24, 'left' if dentro.contains(ls.parallel_offset(.5, 'left').interpolate(.5, True)) else 'right', join_style=2); ls = ls_ if ls_.geom_type == 'LineString' and ls_.length > .6 else ls; lung = ls.length
        # varchi: davanti alle porte, contro gli oggetti, e uno di passaggio
        nv = 1 if lung < 26 else 2; vr = []
        if lung < 2.6: vr = [(0, lung)] if (strada or lung < 1.7) else [(lung/2-.65, lung/2+.65)]
        else:
            for v in range(nv):
                S = np.linspace(1.0, lung-1.0, max(2, int(lung/.7))); S = S[(S >= lung*v/nv) & (S <= lung*(v+1)/nv)] if nv > 1 else S; pt = [np.array(ls.interpolate(s).coords[0]) for s in S]; pes = [abs(s/lung-(v+.5)/nv)*2+(suo(DVIA, *w)*1.0 if strada else 0)+max(0, 2.-dm(*w))+(3 if ogg(*w) < 1. else 0)+q.uniform(0, .8) for s, w in zip(S, pt)]; s = S[int(np.argmin(pes))]; lv = .98 if strada else .82; vr.append((s-lv, s+lv)); VARCHI.append((*ls.interpolate(s).coords[0], k, altro))
        for s in np.arange(.2, lung, .4):
            w = ls.interpolate(s).coords[0]
            if chiuso(w, d['p']) or PZ.distance(Point(w)) < 3.5 and d['a'] < 150 or porta_(*w) < 1.35 or ogg(*w) < .75 or fieno(*w) < 3. or dm(*w) < .28 and .8 < s < lung-.8: vr.append((s-.3, s+.3))
        vr = unary_union([box(a, 0, b, 1) for a, b in vr]) if vr else Polygon(); pieni = box(0, 0, lung, 1).difference(vr); pieni = [pieni] if pieni.geom_type == 'Polygon' else list(pieni.geoms)
        basso = d['tipo'] == 'incolto'; h = q.uniform(1.65, 2.15) if strada else q.uniform(.75, 1.05); siepe = q.random()
        genere = 'muro' if strada and not basso else 'basso' if basso or (t == 'orto' and siepe < .30) else 'canniccio' if siepe < .78 else 'siepe'
        if d['tipo'] in ('vescovo', 'frati') and strada: h = q.uniform(2.1, 2.5)
        for z_ in pieni:
            if z_.is_empty: continue
            a, _, b, _ = z_.bounds
            if b-a < 1.3: continue
            K = [np.array(ls.interpolate(s).coords[0]) for s in sorted({a, b, *[ls.project(Point(w)) for w in ls.coords if a+.1 < ls.project(Point(w)) < b-.1]})]
            if genere in ('muro', 'basso'):
                muretto(K, h if genere == 'muro' else min(h, .95), .38 if genere == 'muro' else .42, d['seme'] % 1000); nmur += b-a; MURI.append((LineString(K), genere, d['tipo']))
                if genere == 'muro' and lung > 4:
                    for e, s in ((K[0], a), (K[-1], b)):
                        if .4 < s < lung-.4 and dm(*e) > .7: u = (K[1]-K[0])/np.linalg.norm(K[1]-K[0]); stipite(e, h, u)
            else:
                for A, C in zip(K[:-1], K[1:]):
                    l = np.linalg.norm(C-A); m = max(1, int(round(l/2.0))); u = (C-A)/max(l, 1e-6)
                    if l < .5: continue
                    for i_ in range(m):
                        w = A+u*(l*(i_+.5)/m); r_ = math.atan2(-u[1], u[0])
                        if genere == 'canniccio': metti('canniccio', *w, min(1.12, l/m/2.0) if l/m < 2.3 else 1., r_, tinta=q.uniform(.2, .9)); stecca(*w, u, l/m); ncan += l/m
                        else: metti('rovo' if q.random() < .4 else 'alloro', *w, q.uniform(.55, .75), tinta=q.uniform(.1, .7)); stecca(*w, u, l/m, 1.1)
print('poderetti', len(POD), {t: sum(d['tipo'] == t for d in POD) for t in ('orto', 'cortile', 'frutteto', 'vigna', 'incolto', 'frati', 'vescovo')}, 'muri m', round(nmur), 'cannicci m', round(ncan), 'varchi', len(VARCHI))

# ------------------------------------------------------------------ dentro i poderetti
muri_t = STRtree([m[0] for m in MURI]) if MURI else None
def cinta_(x, z): return min((MURI[int(i)][0].distance(Point(x, z)) for i in muri_t.query(Point(x, z).buffer(3.))), default=9.) if muri_t else 9.
KV = cKDTree(np.array([v[:2] for v in VARCHI])) if VARCHI else None; varco = lambda x, z: float(KV.query((x, z))[0]) if KV else 9.
def lati_casa(p):
    """lati delle case rivolti al poderetto: (A, u, n, lunghezza) con n verso l'orto"""
    out = []
    for i in TC.query(p.buffer(1.2)):
        c = np.array(CASE[int(i)].exterior.coords)
        for a, b in zip(c[:-1], c[1:]):
            l = np.linalg.norm(b-a)
            if l < 2.7: continue
            u = (b-a)/l; n = np.array([-u[1], u[0]]); m = (a+b)/2; n = n if not contains_xy(CASE[int(i)], *(m+n*.3)) else -n
            if all(contains_xy(p, *(a+u*l*t+n*1.7)) and dm(*(a+u*l*t+n*1.7)) > .9 for t in (.25, .5, .75)): out.append((a, u, n, l))
    return out
ALB = []
def libero_albero(x, z, r, p): return p.buffer(-1.1).contains(Point(x, z)) and dm(x, z) > r and all((x-a)**2+(z-b)**2 > (r+c)**2 for a, b, c in ALB) and porta_(x, z) > 2.2 and ogg(x, z) > 1.1 and fieno(x, z) > 3.6 and varco(x, z) > 1.7
def pianta(t, x, z, s, r, urto): metti(t, x, z, s, tinta=g.random(), giu=.05); ALB.append((x, z, r)); urto and tronco(x, z, urto*s*1.25)
MIS = dict(arancio=(1.7, .12), fico=(2.3, .16), melo=(2.1, .14), melograno=(1.4, .14), alloro=(1.3, .16), olivo=(2.2, .24), cipresso=(1.2, .17))
def cerca(p, r, q, prova=26, presso_muro=None):
    a, b, c, d = p.bounds; best = None
    for _ in range(prova):
        x, z = q.uniform(a, c), q.uniform(b, d)
        if not libero_albero(x, z, r, p): continue
        v = abs(dm(x, z)-r-.5) if presso_muro else q.random()
        if best is None or v < best[0]: best = (v, x, z)
    return best and best[1:]
colture = {}; naiu = 0
def aiuole(p, zone, q, scelte, fitto=.88):
    """aiuole di 1,2 m di passo, allineate ai solchi che lo shader del terreno disegna"""
    global naiu
    rr = np.array(p.minimum_rotated_rectangle.exterior.coords); e = np.diff(rr, axis=0); a = e[np.argmax(np.hypot(*e.T))]; t = math.atan2(a[1], a[0]) % math.pi; b0 = int(np.clip(round(8+t/math.pi*240), 8, 247)); Q = p.buffer(-1.05)
    if Q.is_empty: return
    c = np.array(p.centroid.coords[0]); settore = q.uniform(4.6, 7.4)
    for vs, qb in ((0, b0), (1, b0+120 if b0+120 <= 247 else b0-120)):
        th = (qb-8.)/240.*3.14159; u = np.array([math.cos(th), math.sin(th)]); v = np.array([-u[1], u[0]]); U0 = np.array([math.cos((b0-8.)/240.*3.14159), math.sin((b0-8.)/240.*3.14159)]); ext = max(p.bounds[2]-p.bounds[0], p.bounds[3]-p.bounds[1])
        for kv in range(int((c@v-ext)/1.2), int((c@v+ext)/1.2)+1):
            corr = None; vuota = q.random() < .10
            for ku in range(int((c@u-ext)/1.2), int((c@u+ext)/1.2)+1):
                w = u*(ku*1.2+.6)+v*(kv*1.2)
                if not Q.contains(Point(w)): continue
                s = (w-c)@U0; ss = math.floor(s/settore); 
                if (ss+int(c[0])) % 2 != vs or not .55 < (s-ss*settore) < settore-.55: continue
                if any(z_.contains(Point(w)) for z_ in zone) or dm(*w) < 1.0 or cinta_(*w) < .85 or ogg(*w) < .9 or varco(*w) < 1.5 or any((w[0]-a_)**2+(w[1]-b_)**2 < .85**2 for a_, b_, _ in ALB): continue
                blocco = (ss, (kv+int(q.integers(0, 2))*0)//2, vs); 
                if blocco not in colture: colture[blocco] = scelte[q.integers(len(scelte))]
                R = Polygon([tuple(w+u*i*.62+v*j*.50) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); dipingi(G2, R, 255); dipingi(ANG, R.buffer(.5), qb); dipingi(B2, R, 0); naiu += 1
                if vuota or q.random() > fitto: continue
                metti(colture[blocco], *w, q.uniform(.86, 1.12), -th+(math.pi if q.random() < .5 else 0), tinta=q.random(), piano=True)
    colture.clear()
npe = 0
for k, d in enumerate(POD):
    p, t = d['p'], d['tipo']; q = np.random.default_rng(d['seme']+11); zone = []; dipingi(ANG, p, 8); LC = lati_casa(p); q.shuffle(LC) if len(LC) > 1 else None
    if t not in ('frutteto', 'incolto'): dipingi(B2, p, 255)
    # pergola contro la casa
    if LC and t != 'incolto' and q.random() < dict(orto=.72, cortile=.55, frutteto=.35, vigna=.8, frati=.8, vescovo=1.).get(t, .2):
        for A, u, n, l in LC:
            m = int((l-.3)//2.4); m = min(m, 3)
            if m < 1: continue
            s0 = (l-m*2.4)/2; C = [A+u*(s0+2.4*(i+.5)) for i in range(m)]
            if any(fieno(*c) < 5 or varco(*(c+n*1.3)) < 1.0 or suo(DVIA, *(c+n*1.2)) < 1. or suo(DVIA, *(c+n*2.6)) < .8 or PZ.distance(Point(c)) < 7 for c in C) or not all(p.contains(Point(c+n*x)) and dm(*(c+n*x)) > .8*min(x, 1.) for c in C for x in (1.2, 2.45)): continue
            for c in C: metti('pergola', *(c+n*.05), 1., math.atan2(n[0], n[1]), y=alt(*(c+n*1.2))+.0, tinta=q.random()); w = c-u*1.1*np.sign(1)+n*2.2; tronco(*w, .09)
            zone.append(Polygon([tuple(C[0]-u*1.4), tuple(C[-1]+u*1.4), tuple(C[-1]+u*1.4+n*2.8), tuple(C[0]-u*1.4+n*2.8)])); npe += m; break
    A = d['a']; semplici = [z_.buffer(.6) for z_ in zone]
    def messo(lista, n, vicino=False):
        for _ in range(n):
            s_ = lista[q.integers(len(lista))]; r, ur = MIS[s_]; w = cerca(p, r, q, 30, vicino)
            if w and not any(z_.contains(Point(w)) for z_ in semplici): pianta(s_, *w, q.uniform(.78, 1.12), r, ur)
    if t == 'orto': messo(['fico', 'arancio', 'melo', 'melograno', 'alloro', 'arancio', 'fico', 'melo', 'olivo'], 1+int(A > 190)+int(A > 330 and q.random() < .6), True)
    elif t == 'cortile': q.random() < .45 and messo(['arancio', 'fico', 'alloro', 'arancio', 'melograno'], 1, True)
    elif t == 'frutteto': messo(['melo', 'melo', 'fico', 'olivo', 'melo', 'melograno'], int(A/26))
    elif t == 'frati': messo(['arancio', 'melo', 'fico', 'olivo', 'cipresso', 'alloro'], 2+int(A/140))
    elif t == 'vescovo': messo(['arancio', 'arancio', 'arancio', 'melo', 'melograno', 'cipresso', 'fico'], int(A/42))
    elif t == 'vigna': messo(['fico', 'melo'], 1, True)
    elif t == 'incolto': messo(['fico', 'melo', 'alloro'], int(A/120)); [w is not None and metti('rovo', *w, q.uniform(.6, 1.1)) for w in (cerca(p, .8, q, 12, True) for _ in range(int(A/45)))]
    if t in ('orto', 'frati', 'vescovo') and A > 120:
        w = cerca(p, 1.1, q, 30, True)
        if w and (t != 'orto' or q.random() < .55): a = q.uniform(0, 3.14) if not LC else math.atan2(LC[0][1][1], LC[0][1][0]); vasca(w, (math.cos(a), math.sin(a))); URTI.append((w[0], alt(*w), w[1], .95, .55, -a, .62)); ALB.append((*w, 1.2)); zone.append(Point(w).buffer(1.6))
    if t in ('orto', 'frati', 'vescovo'): aiuole(p, zone, q, dict(orto=['cavolo', 'cavolo', 'cipolla', 'cipolla', 'lattuga', 'bietola', 'fava'], frati=['lattuga', 'cavolo', 'cipolla', 'bietola', 'rosmarino', 'fava'], vescovo=['lattuga', 'rosmarino', 'rosmarino', 'bietola'])[t], .88 if t != 'vescovo' else .55)
    if t == 'vigna':
        rr = np.array(p.minimum_rotated_rectangle.exterior.coords); e = np.diff(rr, axis=0); a = e[np.argmax(np.hypot(*e.T))]; u = a/np.hypot(*a); v = np.array([-u[1], u[0]]); c = np.array(p.centroid.coords[0]); Q = p.buffer(-1.2); dipingi(B2, p, 150)
        for i in np.arange(-30, 30, 1.05):
            for j in np.arange(-30, 30, 1.9):
                w = c+u*(i+q.normal(0, .06))+v*(j+q.normal(0, .05))
                if Q.contains(Point(w)) and dm(*w) > 1. and varco(*w) > 1.5 and q.random() < .93 and all((w[0]-x)**2+(w[1]-z)**2 > 2.6 for x, z, _ in ALB) and not any(z_.contains(Point(w)) for z_ in zone): metti('filare', *w, q.uniform(.85, 1.1), math.atan2(-u[1], u[0]))
    if t == 'cortile' and LC:       # vasi al piede della casa
        a_, u, n, l = LC[0]
        for _ in range(int(q.integers(0, 4))): w = a_+u*q.uniform(.4, l-.4)+n*.32; porta_(*w) > 1.2 and dm(*(w+n*.3)) > .4 and metti(['vaso_erbe', 'vaso_erbe', 'vaso_rosmarino', 'vaso_agrume'][q.integers(4)], *w, q.uniform(.85, 1.2))
    if t in ('orto', 'frutteto', 'incolto', 'cortile', 'frati'):          # erbe ai margini, a chiazze
        for (a_, m_) in bordo(p.buffer(-.55) if p.buffer(-.55).geom_type == 'Polygon' and not p.buffer(-.55).is_empty else p, .7):
            if rumore(*m_, 3.2, 5) > (.50 if t != 'cortile' else .62) and dm(*m_) > .15: metti(['erba', 'erba', 'secca', 'rosetta', 'erba'][q.integers(5)], *(np.array(m_)+q.normal(0, .15, 2)), q.uniform(.9, 1.6 if t != 'incolto' else 2.), piano=True)
        if t in ('frutteto', 'incolto'):
            a, b, c, e = p.bounds
            for _ in range(int(A*(.5 if t == 'incolto' else .28))): x, z = q.uniform(a, c), q.uniform(b, e); p.contains(Point(x, z)) and dm(x, z) > .3 and rumore(x, z, 4., 6) > .42 and metti(['secca', 'erba', 'rosetta', 'secca'][q.integers(4)], x, z, q.uniform(1., 1.9), piano=True)
print('alberi negli orti', len([a for a in ALB if a[2] > 1.25]), 'pergole', npe, 'pezzi di aiuola', naiu)

# ------------------------------------------------------------------ alberi documentati, chiostri, oratori
import brandale
def grande(x, z, s, tipo='olmo', giu=.1): metti(tipo, x, z, s, 1.1, giu=giu, tinta=.5); tronco(x, z, .42*s*1.2, 3.)
grande(*brandale.OLMO, .82); x, z = map(float, M((551, 626))); grande(x, z, .66)
pd = piazze[int(np.argmin([p.distance(Point(-22, -30)) for p in piazze]))]; best = None      # l'albero 'altissimo e grosso' davanti al Duomo: nella piazza, fuori dal sagrato e dalle inquadrature del tour sulla facciata
for x in np.arange(pd.bounds[0], pd.bounds[2], .5):
    for z in np.arange(pd.bounds[1], pd.bounds[3], .5):
        a, b = (x+14.5)*.671+(z+14.5)*.742, (x+14.5)*.742-(z+14.5)*.671
        if pd.buffer(-3).contains(Point(x, z)) and not (a > -23.5 and abs(b) < 16.5) and dm(x, z) > 5.0 and abs(b) > 6 and ogg(x, z) > 2.2 and float(cella(DSAG, x, z)) > 2.6: v = -math.hypot(x+6, z+37); best = max(best or (-99,), (v, float(x), float(z)))
if best: grande(best[1], best[2], 1.18); print('albero del Duomo', best[1:]); GR = best[1:]
# l'olmo della Madonna dell'Olmo, presso la porta della Foce, lungo la contrada che ne porta il nome
cand = [(math.hypot(x+122, z+222), x, z) for x in np.arange(-165, -60, 1.) for z in np.arange(-320, -90, 1.) if dm(x, z) > 3.4 and suo(DVIA, x, z) > 1.4 and suo(DVIA, x, z) < 5 and ogg(x, z) > 2 and DENTRO.contains(Point(x, z)) and not PZ.contains(Point(x, z)) and all((x-a)**2+(z-b)**2 > 16 for a, b, _ in ALB) and cinta_(x, z) > 1.2]
if cand: _, x, z = min(cand); grande(x, z, .60); print('olmo della Madonna dell\'Olmo (posto ipotetico)', x, z)
lab, nl = label(~(cella(ALTO, *np.meshgrid(np.arange(-170, 260, 1.), np.arange(-760, 80, 1.))) > 1.2)); dimC = np.bincount(lab.ravel()); nch = 0
for l in range(1, nl+1):
    if not 55 < dimC[l] < 1400: continue
    jj, ii = np.nonzero(lab == l); xs, zs = ii-170., jj-760.
    if float(cella(DCH, xs, zs).mean()) > 9 or float((cella(DCH, xs, zs) < 2.5).sum()) < .5*2*(np.ptp(xs)+np.ptp(zs))*.5: continue
    cx, cz = xs.mean(), zs.mean()
    if not DENTRO.contains(Point(cx, cz)) or suo(DVIA, cx, cz) < 2 or not contains_xy(DENTRO, cx, cz): continue
    e = np.linalg.eigh(np.cov(np.c_[xs, zs].T))[1]; u, v = e[:, 1], e[:, 0]; a, b = np.abs((xs-cx)*u[0]+(zs-cz)*u[1]).max(), np.abs((xs-cx)*v[0]+(zs-cz)*v[1]).max(); nch += 1; print('chiostro', round(cx), round(cz), dimC[l], 'lati', round(2*a), round(2*b))
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        w = np.array([cx, cz])+u*i*a*.40+v*j*b*.40
        if dm(*w) > 1.8 and ogg(*w) > .8: pianta('arancio' if (i*j > 0 or dimC[l] < 200) else 'melograno', *w, g.uniform(.72, .9), 1.5, .12); [metti('rosmarino' if r_ % 2 else 'lattuga', *(w+np.array([math.cos(r_*1.05), math.sin(r_*1.05)])*1.05), .7, piano=True) for r_ in range(6)]
# giardinetti degli oratori sulla salita al Duomo: un'aiuola di semplici e un alberello accanto a ciascuno
lo, no = label(CH); 
for l in range(1, no+1):
    jj, ii = np.nonzero(lo == l); 
    if not 35 < len(ii) < 170: continue
    xs, zs = ii+T.x0, jj+T.z0; cx, cz = xs.mean(), zs.mean()
    if not (-125 < cx < -40 and -90 < cz < 10): continue
    best = None
    for a in np.arange(0, 6.28, .26):
        for r in (6., 7.5, 9.): x, z = cx+r*math.cos(a), cz+r*math.sin(a); d_ = dm(x, z); ok = 1.5 < d_ < 4 and suo(DVIA, x, z) > 2.6 and porta_(x, z) > 2 and ogg(x, z) > 1.6 and libero_albero(x, z, 1.4, Point(x, z).buffer(9)); best = max(best or (-9,), (-(d_-1.8)**2, x, z)) if ok else best
    if best: _, x, z = best; pianta(('arancio', 'melograno', 'alloro')[l % 3], x, z, .85, 1.5, .12); [metti(('rosmarino', 'lattuga', 'cipolla')[(l+i) % 3], x+1.3*math.cos(i*1.3), z+1.3*math.sin(i*1.3), .8, piano=True) for i in range(5) if dm(x+1.3*math.cos(i*1.3), z+1.3*math.sin(i*1.3)) > .6]

# ------------------------------------------------------------------ erbe da crepa
MODI = dict(erba=0, bordo=0, secca=0, rosetta=0, parietaria=0, felce=0, ombelico=0, muschio=0); nvie = 0
VJ = json.load(open(os.path.join(DATI, 'vie.json'))); NOTE = unary_union([LineString(np.array(q).reshape(-1, 2)) for v in VJ['vie'] if v.get('l', 0) >= 4 for q in v['p'] if len(q) >= 4])
def lati_vivi():
    """ogni tratto di muro che da' sulla via o su uno spiazzo: case, mura, chiese"""
    for i, p in enumerate(CASE):
        c = np.array(p.exterior.coords)
        for a, b in zip(c[:-1], c[1:]):
            l = np.linalg.norm(b-a)
            if l < .8: continue
            u = (b-a)/l; n = np.array([-u[1], u[0]]); m = (a+b)/2; yield a, u, (n if not contains_xy(p, *(m+n*.25)) else -n), l, us(*((a+b)/2))
    for ls, ge, ti in MURI:
        c = np.array(ls.coords)
        for a, b in zip(c[:-1], c[1:]):
            l = np.linalg.norm(b-a)
            if l > .8: u = (b-a)/l; n = np.array([-u[1], u[0]]); yield a, u, n, l, .85; yield a, u, -n, l, .85
for a, u, n, l, rov in lati_vivi():
    muro_orto = rov == .85 and any(True for _ in ()) ; s = g.uniform(.2, .6); off = .10
    while s < l-.15:
        w = a+u*s+n*(off+.03); f = w+n*.6; passo = g.uniform(.42, .80); s += passo
        if suo(casa, *f) or cella(ALTO, *(w+n*1.4)) > 1.2 and dm(*f) < .2 or porta_(*w) < 1.05: continue
        x, z = w; largo = 0.
        for r in (1.5, 2.5, 3.5, 5., 7.):
            if suo(PIENO, *(w+n*r)): break
            largo = r
        strada = suo(DVIA, *(w+n*.9)) < .8; mura = MU_.distance(Point(x, z)); nota = NOTE.distance(Point(x, z)) < 4.5; dens = np.clip((rov-.16)*1.25, .02, .85)+.10*(1.35 if largo < 3 and not nota else 1.)*(.42 if nota else 1.)+.30*math.exp(-(mura/22)**2)
        if PZ.distance(Point(x, z)) < 1.5: dens *= .40
        if not strada: dens = max(dens, .5)
        mac = .62*rumore(x, z, 5.5, 11)+.38*rumore(x, z, 1.9, 12); ang = ogg(x, z)
        if ang < .75: dens = dens*1.3+.08
        if mac < 1-.70*dens-.16: continue
        ci = cielo(x, alt(x, z)+.3, z); nord = n[1] < -.2; r_ = g.random(); rot = math.atan2(n[0], n[1]); sc = g.uniform(.72, 1.12)*(.78 if nota else 1.+.55*min(1, dens))
        t = 'bordo' if r_ < .46 else 'parietaria' if r_ < .46+.20*(.4+dens) else 'muschio' if r_ < .80 and (ci < .42 or nord) else 'rosetta' if r_ < .86 else 'felce' if ci < .45 and nord else 'secca' if ci > .5 and dens > .55 else 'erba'
        metti(t, x+n[0]*(.02 if t in ('bordo', 'parietaria', 'felce') else .12), z+n[1]*(.02 if t in ('bordo', 'parietaria', 'felce') else .12), sc*(1.15 if t == 'secca' else 1.), rot, piano=t in ('muschio', 'bordo', 'rosetta')); nvie += strada
        if rov > .55 and g.random() < .16*dens and porta_(x, z) > 1.7: metti('ombelico' if ci < .5 else 'cappero' if g.random() < .15 else 'ombelico', *(a+u*(s-passo)+n*off), g.uniform(.7, 1.2), rot, y=alt(x, z)+g.uniform(.25, 1.5))
        if mac > 1-.36*dens and strada and not nota and largo > 1.2:       # il gruppo si allarga verso la via, mai fino al centro
            for _ in range(int(g.integers(1, 3))): e = g.uniform(.25, min(.75, largo*.30)); metti(['erba', 'rosetta', 'muschio', 'bordo'][g.integers(4)], *(w+n*e+u*g.normal(0, .25)), g.uniform(.45, .8), rot, piano=True)
# attorno a pozzi, botti, cataste fermi da tempo
for nome, x, y, z, th in A_:
    if nome not in ('botte', 'legnaia', 'catasta', 'orcio', 'contrafforte', 'murato') or abs(y-alt(x, z)) > .6 or rumore(x, z, 9., 21) < .52 or us(x, z) < .3: continue
    for _ in range(2): a = g.uniform(0, 6.28); r = g.uniform(.38, .62); w = (x+r*math.cos(a), z+r*math.sin(a)); dm(*w) > .05 and porta_(*w) > 1. and metti(['erba', 'rosetta', 'muschio'][g.integers(3)], *w, g.uniform(.5, .85), piano=True)
for x, z, s in [(*brandale.OLMO, 1.), (*map(float, M((551, 626))), .9)]+([(best_[0], best_[1], 1.5)] if (best_ := globals().get('GR')) else []):
    for _ in range(int(15*s)): a = g.uniform(0, 6.28); r = g.uniform(.45, 1.15)*s; metti(['erba', 'rosetta', 'muschio', 'secca', 'erba'][g.integers(5)], x+r*math.cos(a), z+r*math.sin(a), g.uniform(.6, 1.1), piano=True)
print('erbe lungo le vie', nvie)

# ------------------------------------------------------------------ rampicanti: viti, rose e gelsomini che salgono da terra e corrono sulle facciate, girando attorno a porte e finestre
BU = J('aperture.json'); AP = np.array(BU['aperti'], float); KA = cKDTree((AP[:, :2]+AP[:, 2:4])/2); q = np.random.default_rng(1526); FUORI_ = np.array([(a[1], a[2], a[3]) for a in A_ if a[0] in ('insegna', 'tenda', 'panni', 'ballatoio', 'archetti', 'imposta', 'vaso')], float); KO = cKDTree(FUORI_); nr = {}; nf_ = 0; ULT = []
def arrampica(specie, a, u, n, l, y0, tetto, posti):
    """posti: aperture del muro come rettangoli (s0, s1, y0, y1)"""
    rot = math.atan2(n[0], n[1]); W = lambda s, d=.03: a+u*s+n*d
    def libero(s, y, r=.30):
        if not .30 < s < l-.30 or not y0+.3 < y < tetto: return False
        if any(p0-r < s < p1+r and b0-r < y < b1+r*.8 for p0, p1, b0, b1 in posti): return False
        w = W(s); return KO.query((w[0], y, w[1]))[0] > .75
    cand = [s for s in np.arange(.4, l-.35, .2) if all(libero(s, y0+h, .16) for h in (.5, 1., 1.5, 2., 2.4)) and porta_(*W(s)) > .8 and ogg(*W(s, .3)) > .6 and not (KF and fieno(*W(s)) < 3)]
    if not cand: return 0
    s0 = cand[q.integers(len(cand))]; quote = [h for h in np.arange(2.3, 3.7, .2) if libero(s0, y0+h)]
    if not quote: return 0
    val = [sum(libero(s, y0+h) for s in np.arange(s0-2.5, s0+2.6, .4)) for h in quote]; h = quote[int(np.argmax(val))]
    if max(val) < 3: return 0
    F = []; T_ = []
    for e in (-1, 1):                                   # due bracci: vanno in piano finche' trovano muro, poi cercano sopra o sotto
        s, y = s0, y0+h
        for _ in range(int(q.integers(3, 11))):
            for dy in (q.normal(.03, .07), .3, -.3, .55, .8):
                if libero(s+e*.44, y+dy): break
            else: break
            s += e*.44; y += dy; T_.append((s-e*.22, y-dy/2))
            if q.random() < .86: F.append((s+q.normal(0, .06), y+q.normal(0, .07)))
            if q.random() < .42:                        # getti verso l'alto, sempre piu' radi
                yy = y; ss = s
                for _ in range(int(q.integers(1, 5))):
                    yy += q.uniform(.30, .46); ss += q.normal(0, .17)
                    if not libero(ss, yy): break
                    F.append((ss, yy))
    if len(F) < 4: return 0
    F += [(s0, y0+h)]+[(s0+q.normal(0, .06), y0+hh) for hh in (h-.45, h-.85) if q.random() < .6 and libero(s0, y0+hh, .2)]
    tin = q.random(); w = W(s0); I.append((w[0], y0, w[1], h/2.4, rot, TIPI['ceppo' if q.random() < .5 else 'ceppob'], tin, 0, 0))
    for s, y in T_: w = W(s); I.append((w[0], y, w[1], 1., rot, TIPI['tralcio'], tin, 0, 0))
    for s, y in F: w = W(s, .02); I.append((w[0], y, w[1], q.uniform(.68, 1.12), rot+q.normal(0, .12), TIPI[specie+'_muro'+('', 'b', 'c')[q.integers(3 if specie == 'vite' else 2)]], float(np.clip(tin+q.normal(0, .12), 0, 1)), 0, 0))
    return len(F)
for i_, (p, ) in enumerate(zip(CASE)):
    c = np.array(p.exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        l = np.linalg.norm(b-a)
        if l < 2.6: continue
        u = (b-a)/l; n = np.array([-u[1], u[0]]); m = (a+b)/2; n = n if not contains_xy(p, *(m+n*.25)) else -n; f = m+n*1.1
        if suo(casa, *f) or suo(PIENO, *(m+n*1.6)): continue
        via = suo(DVIA, *f) < .8; largo = next((r for r in (1.5, 2.5, 3.5, 5., 7.) if suo(PIENO, *(m+n*r))), 9.); ci = cielo(m[0]+n[0]*.6, alt(*m)+2.5, m[1]+n[1]*.6); nota = NOTE.distance(Point(m)) < 4.5
        pr = (.34 if not via else 0. if largo < 2.6 else .035 if nota else .11 if largo < 5 else .16)*float(np.clip((ci-.18)*3, .15, 1.2))
        if q.random() > pr or any(math.hypot(m[0]-x, m[1]-z) < 9 for x, z in ULT): continue
        v = q.random(); sp = 'vite' if v < (.60 if via else .48) else 'rosa' if v < .70 else 'edera' if v < .82 else 'gelsomino' if v < .91 else 'caprifoglio'
        k = [j for j in KA.query_ball_point(m, l/2+1.5) if abs(np.dot((AP[j, :2]+AP[j, 2:4])/2-a, n)) < .5]; posti = [(*sorted((float(np.dot(AP[j, :2]-a, u)), float(np.dot(AP[j, 2:4]-a, u)))), AP[j, 4], AP[j, 5]) for j in k]
        r = arrampica(sp, a, u, n, l, max(alt(*(a+n*.2)), alt(*(b+n*.2)), alt(*(m+n*.2)))-.05, float(cella(H, *(m-n*1.2)))-.9, posti)
        if r: nr[sp] = nr.get(sp, 0)+1; nf_ += r; ULT.append(tuple(m))
for x, y, z, ax, az, qx, qz, W_, D_ in BU['terrazzi']:           # le pergole sui terrazzi dei tetti
    for s in np.arange(-W_+.25, W_, .55):
        for d in np.arange(-D_+.2, D_, .55):
            if q.random() < .86: I.append((x+ax*s+qx*d, y+2.60, z+az*s+qz*d, q.uniform(.7, .95), q.uniform(0, 6.28), TIPI['vite_tetto' if q.random() < .7 else 'vite_tettob'], q.random(), 0, 0))
    for e in (-1, 1): I.append((x+ax*e*W_*.8+qx*D_*.8, y, z+az*e*W_*.8+qz*D_*.8, 1.06, q.uniform(0, 6.28), TIPI['ceppo'], .5, 0, 0))
for i, (x, y, z) in enumerate(BU['vasi']): I.append((x, y, z, q.uniform(.85, 1.15), q.uniform(0, 6.28), TIPI[('vaso_agrume', 'vaso_rosmarino', 'vaso_erbe', 'vaso_rosmarino')[i % 4]], q.random(), 0, 0))
print('rampicanti', nr, 'fronde', nf_, 'terrazzi con pergola', len(BU['terrazzi'])); json.dump(ULT, open(os.path.join(TMP, 'rampicanti.json'), 'w'))

# ------------------------------------------------------------------ edera, erbe dei muri, vasi, erba di fuori, alberi di fuori
E = np.array(J('edera.json')).reshape(-1, 6); k = g.random(len(E)) < .80; [I.append((x, y, z, s*1.05, r, TIPI['edera'], g.random(), 0, 0)) for x, y, z, s, r, _ in E[k & (E[:, 5] == 5)]]
f = os.path.join(TMP, 'erbette_muri.json')
if os.path.exists(f): [I.append((x, y, z, s, r, TIPI[n], g.random(), 0, 0)) for x, y, z, s, r, n in json.load(open(f))]
[I.append((x, y-.02, z, s*.62, r, TIPI['rosmarino'], .4, 0, 0)) for x, y, z, s, r, _ in np.array(J('vasi.json')).reshape(-1, 6)[::4]]
for nome, x, y, z, th in A_:          # il coccio e' gia' nell'arredo (strade.py): qui la pianta
    if nome == 'vaso': I.append((x+.12*math.sin(th)*0, y+.02, z, g.uniform(.8, 1.1), th, TIPI['vaso_erbe'], g.random(), 0, 0))
f0, f1 = os.path.join(DATI, 'ciuffi.bin'), os.path.join(TMP, 'ciuffi_grezzi.bin'); C = np.fromfile(f0, np.float32).reshape(-1, 6)
if (C[:, 5] != 2).any(): shutil.copy(f0, f1)
else: C = np.fromfile(f1, np.float32).reshape(-1, 6)
C[C[:, 5] == 2].astype(np.float32).tofile(f0); K = C[np.isin(C[:, 5], (0, 1, 4))]; dc = contains_xy(DENTRO.buffer(-1.), K[:, 0], K[:, 2]); roc = K[:, 1] > np.array(T(K[:, 0], K[:, 2]))+.25
for (x, y, z, s, r, t), ins, rr in zip(K.astype(float), dc, roc):
    v = g.random()
    if ins and not rr:
        if suo(DVIA, x, z) < 1.2 or t == 4 or suo(G2, x, z) or suo(B2, x, z) > 200 and v < .8: continue
        if v < .45: continue
    if t == 4: metti('canna', x, z, s*.85, r, y=y); continue
    if not ins and v < .30: continue
    n_ = 'erba' if t == 0 and v < .72 else 'secca' if v < .90 else 'rosetta' if not rr else 'erba'; metti(n_, x, z, s*g.uniform(1.0, 1.75)*(.62 if ins else 1.), r, y=y, piano=not rr)
AL = np.fromfile(os.path.join(DATI, 'alberi.bin'), np.float32).reshape(-1, 6).astype(float); no_ = unary_union([d['p'].buffer(.5) for d in POD]); nf = 0; noti = [brandale.OLMO, tuple(map(float, M((551, 626))))]
for x, y, z, s, r, t in AL:
    if any(math.hypot(x-a, z-b) < .8 for a, b in noti) or (DENTRO.contains(Point(x, z)) and no_.contains(Point(x, z))): continue
    v = g.random(); t = int(t); fuori = not DENTRO.contains(Point(x, z)); nf += 1
    if t in (1, 4) and s < .56: metti('alloro' if v < .55 else 'rovo', x, z, max(.45, s*1.7), r, y=y); continue
    n_ = ('melo' if v < .62 else 'fico' if v < .84 else 'melograno') if t == 0 else ('olivo', 'pino', 'cipresso', 'quercia')[t-1]
    metti(n_, x, z, s*(1.05 if t == 0 else 1.1 if t == 1 else 1.), r, y=y)
    if not fuori or MU_.distance(Point(x, z)) < 60: tronco(x, z, .2*s if t != 4 else .36*s, y=y)
print('alberi di fuori', nf)

import costa; costa.verde(globals())      # fasce di Valloria
# ------------------------------------------------------------------ scrittura
W = np.array(I, float); tn = W[:, 5].astype(int); ci = np.array([1. if False else 0.]*len(W))
gxy = lambda q: cella(H, q[:, 0], q[:, 1]); P = W[:, [0, 2]]; y = W[:, 1]+.35; som = np.zeros(len(W))
for k in range(12):
    t = 2*math.pi*k/12; m = np.zeros(len(W)); dd = np.array([math.cos(t), math.sin(t)])
    for r in (1.6, 2.6, 4., 6.5, 10., 16., 26.): m = np.maximum(m, (gxy(P+dd*r)-y)/r)
    som += 1/(1+m*m)
ci = np.clip(som/12, 0, 1); a = W[:, 3]; assert a.max() < 16, a.max()
out = np.zeros(len(W), dtype=[('p', '<f4', 3), ('s', '<u2'), ('r', 'u1'), ('t', 'u1'), ('c', 'u1'), ('k', 'u1'), ('n', 'i1', 2)]); out['p'] = W[:, :3]; out['s'] = np.round(a*4096); out['r'] = np.round((W[:, 4] % (2*math.pi))/(2*math.pi)*256).astype(int) % 256; out['t'] = tn; out['c'] = np.round(ci*255); out['k'] = np.round(np.clip(W[:, 6], 0, 1)*255); out['n'] = np.clip(np.round(W[:, 7:9]*127), -127, 127)
out = out[np.lexsort((np.floor(W[:, 0]/32), np.floor(W[:, 2]/32), tn))]; out.tofile(os.path.join(DATI, 'verde.bin')); np.array(URTI, np.float32).tofile(os.path.join(DATI, 'verde_urti.bin'))
inv = {v: k for k, v in TIPI.items()}; print('istanze', len(out), 'KB', out.nbytes >> 10, {inv[i]: int(n) for i, n in enumerate(np.bincount(tn)) if n}); print('urti', len(URTI))
# il muro degli orti entra come edificio a se': stessi materiali della citta'
MM.salva('orti_muri'); gl = GLB(); nt = parti(gl, ['orti_muri'], H); gl.salva(os.path.join(TMP, 'orti.glb')); print('triangoli muri', nt)
im = np.dstack([suoli[..., 0], np.where(VIA, 0, G2), np.where(VIA, suoli[..., 2], B2)]); 
cv2.imwrite(os.path.join(DATI, 'suoli.png'), im[..., ::-1]); s2[..., 0] = np.where(G2 > 0, ANG, s2[..., 0]); s2[..., 0] = cv2.dilate(ANG, np.ones((3, 3), np.uint8))*0+ANG; cv2.imwrite(os.path.join(DATI, 'suoli2.png'), s2)
