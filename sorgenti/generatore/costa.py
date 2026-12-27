"""Il fronte mare a levante: scogliera e strada fra la Torretta e S. Giacomo, piede della Torretta in acqua, spiaggetta della Quarda, terra battuta e pontili
della darsena, fasce coltivate di Valloria, cappella di S. Lucia. Fonti e grado di certezza in RIFERIMENTI.md, "Fronte mare".
Documentati: il piede in mare (Abate, 1527), la «plagia Quarde» (1448), i pali dei pontili (Nicolini, 1454). Dalle vedute: scogli, strada con muri, fasce. Misure, forme minute e posti: ipotesi."""
import os, json, math, random
import numpy as np, cv2
from scipy.ndimage import gaussian_filter, map_coordinates
from maglia import *
from dati import *
TORRE = (221.8, -566.8)
FINE = (505., 530.)               # dove la scogliera torna spiaggia
FITTO = (195, 520, -950, -795)    # maglia fitta del suolo oltre quella di impacchetta.py
PASSO_F = 2.0                     # dislivello di una fascia
F_ = os.path.join(TMP, 'costa.json')
VIA_ALTA = [(224, -601), (232, -620), (241, -648), (249, -684), (252, -722), (248, -764), (243, -798)]      # a mezza costa; poi la salita di S. Giacomo
CAPPELLA = (299.5, -691.5)
PORTA_C, PORTA_E = M((706, 700)), M((713, 860))
def ls(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def _curva(P, passo=1.):
    from scipy.interpolate import splprep, splev
    P = np.array(P, float); L = np.hypot(*np.diff(P, axis=0).T).sum(); tk, _ = splprep(P.T, s=0, k=3); q = np.array(splev(np.linspace(0, 1, int(L*4)), tk)).T
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; s = np.linspace(0, d[-1], max(2, int(d[-1]/passo))); return np.c_[np.interp(s, d, q[:, 0]), np.interp(s, d, q[:, 1])]
def dati_(): return json.load(open(F_))
def _campo(T, F, x, z): z, x = np.broadcast_arrays(z, x); return map_coordinates(F, [np.atleast_1d(z)-float(T.z0), np.atleast_1d(x)-float(T.x0)], order=1, mode='nearest').reshape(x.shape)

# ------------------------------------------------------------------ zone
def scogli(x, z):
    """1 sulla scogliera, 0 altrove: nasce dolcemente dalla spiaggetta della Quarda e finisce oltre S. Lucia"""
    x, z = np.asarray(x, float), np.asarray(z, float); return ls(240, 254, x)*(1-ls(*FINE, x))*ls(-560, -575, z)
def nord(x, z): return ls(-562, -564, np.asarray(z, float))*(1-ls(*FINE, np.asarray(x, float)))
def _poligono(p, x, z):
    from shapely import contains_xy; from shapely.geometry import Polygon
    return contains_xy(Polygon(p).buffer(0), x, z)
def calata(x, z):
    """fra le mura del porto e il ciglio della darsena"""
    P = [(866, 447), (850, 480), (792, 580), (890, 548), (884, 534), (802, 600), (768, 640), (750, 700), (747, 780), (757, 860), (792, 945), (832, 1012), (812, 1042)]
    from shapely.geometry import Polygon; from shapely import contains_xy
    return contains_xy(Polygon([tuple(M(p)) for p in P+[(757, 942), (713, 860), (704, 760), (706, 700), (716, 650), (745, 572), (830, 475), (862, 436)]]).buffer(0).buffer(1.), np.asarray(x, float), np.asarray(z, float))
def dtorre(x, z):
    ca, sa = math.cos(.233), math.sin(.233); u, v = np.asarray(x)-TORRE[0], np.asarray(z)-TORRE[1]; return np.maximum(np.abs(u*ca+v*sa), np.abs(-u*sa+v*ca))-3.95

# ------------------------------------------------------------------ terreno (da terreno.py)
def riva(X, Z, out, h, spiaggia, dc, dm, rumore):
    """rimodella la riva a nord della Torretta; rende quota e distanza con segno dalla battigia"""
    from skimage.measure import find_contours
    sh = X.shape; n20, n7, n3 = rumore(sh, 22, 401, 2), rumore(sh, 7, 402, 2), rumore(sh, 2.6, 403, 2); sc = scogli(X, Z)
    pend = np.minimum(h, spiaggia+dc*.14); k = ls(236, 250, X)*(1-ls(560, 640, X))*ls(-560, -575, Z)*(dc > 0); out = out*(1-k)+pend*k       # il pendio continua oltre la fine della rupe, senza gradino
    s = np.where(dc > 0, dc, -dm); s1 = gaussian_filter(s, 1.2)+sc*(3.4*np.clip(n20, -1.6, 1.4)+1.7*np.clip(n7, -1.6, 1.6))*np.exp(-(s/26)**2)      # punte e calette
    # fuori dalle mura: dalla linea esterna del paramento in la'
    mu = np.array([M(p) for p in MURA_NORD]); fuori = np.zeros(sh, np.uint8); P = np.r_[mu+[.95, -.55], [(900, -400), (900, -1300), (60, -1300)]]; fuori = _poligono(P, X, Z)
    alto = 4.3+1.0*np.clip(n20, -1, 1)                                                    # ciglio della balza
    bal = .10+.20*np.clip(s1, 0, 3)+ls(1.6+.8*n7, 7.5+.8*n7, s1)*(alto-.6)+.35*n3*ls(.5, 3, s1)
    ter = bal*(1-ls(7, 11, s1))+np.maximum(out, alto)*ls(7, 11, s1)
    spi = np.minimum(h, .075*np.clip(s1, 0, None)+.75*(1-np.exp(-np.clip(s1, 0, None)/9))+.62*np.clip(s1-8.5, 0, None)); spi = spi+(out-spi)*ls(12, 24, s1)
    fondo_r = -(.35+.26*np.clip(-s1, 0, None))+.45*n7*np.exp(s1/9); fondo_s = -(.02+.10*np.clip(-s1, 0, None)); dt = dtorre(X, Z); fondo_s -= .95*np.exp(-np.clip(dt, 0, None)/5)
    terra = np.where(s1 > 0, sc*ter+(1-sc)*spi, sc*fondo_r+(1-sc)*fondo_s); largo = ls(10, 28, -s1); terra = np.where(s1 > 0, terra, terra*(1-largo)+out*largo)
    w = nord(X, Z)*fuori; w = np.where((dt < 9) & (s1 < 1) & (Z < -559) & (X > 219), 1, w); nu = out*(1-w)+terra*w
    # strade: la litoranea sul ciglio, quella a mezza costa
    d = gaussian_filter(s, 7.); C = max(find_contours(np.where(X < 238, -30, d), 13.5), key=len)[:, ::-1]+[X[0, 0], Z[0, 0]]; C = C[(C[:, 0] > 246) & (C[:, 0] < 528) & (C[:, 1] < -560)]; C = C if C[0, 0] < C[-1, 0] else C[::-1]
    g0 = np.array(M((850, 385))); bassa = _curva(np.r_[[g0+[7, -5], (229, -603), (238, -609)], C[6::14]]); a = np.arange(-196, -24, 9.); sal = np.c_[391.6+.7785*a+.6277*6*np.sin(a/30), -929.1-.6277*a+.7785*6*np.sin(a/30)]
    alta = _curva(np.r_[[g0+[7, -5]], VIA_ALTA, sal[1:]]); ris = dict(vie=[])
    for k, (P, mz) in enumerate(((bassa, 2.1), (alta, 1.7))):
        y = map_coordinates(gaussian_filter(nu, 2.), [P[:, 1]-Z[0, 0], P[:, 0]-X[0, 0]], order=1); y0 = y[0]; y = np.pad(y, 60, mode='edge'); y = gaussian_filter(y, 15)[60:-60]; y += (y0-y[0])*np.exp(-np.arange(len(y))/14.)
        nu = _spiana(nu, X, Z, P, y, mz, 3.2); ris['vie'].append(dict(p=P.round(2).tolist(), y=y.round(3).tolist(), m=mz))
    x, z = CAPPELLA; yc = float(np.median([v['y'][int(np.argmin(np.hypot(*(np.array(v['p'])-CAPPELLA).T)))] for v in ris['vie'][:1]]))+.55; r = np.hypot(X-x, Z-z); k = 1-ls(5.5, 9.5, r); nu = nu*(1-k)+yc*k; ris['cappella'] = yc
    json.dump(ris, open(F_, 'w')); s2 = np.where(w > .5, s1, s); print('costa: scogliera m2', int(((sc > .5) & (s1 > 0) & (s1 < 9)).sum()), 'litoranea m', len(bassa), 'a mezza costa m', len(alta), 'spostamento massimo', round(float(np.abs(nu-out)[w > 0].max()), 1)); return nu, s2
def _spiana(h, X, Z, P, y, mezza, sfuma):
    from scipy.spatial import cKDTree
    a, b = P.min(0)-9, P.max(0)+9; i0, i1, j0, j1 = int(a[0]-X[0, 0]), int(b[0]-X[0, 0]), int(a[1]-Z[0, 0]), int(b[1]-Z[0, 0]); q = (slice(max(j0, 0), j1), slice(max(i0, 0), i1))
    d, k = cKDTree(P).query(np.c_[X[q].ravel(), Z[q].ravel()]); d, k = d.reshape(X[q].shape), k.reshape(X[q].shape); w = 1-ls(mezza+.4, mezza+sfuma, d); h = h.copy(); h[q] = h[q]*(1-w)+np.asarray(y)[k]*w; return h
def dvia(X, Z, quali=(0, 1)):
    """distanza dall'asse delle strade"""
    from scipy.spatial import cKDTree
    P = np.concatenate([np.array(dati_()['vie'][k]['p']) for k in quali]); return cKDTree(P).query(np.c_[np.ravel(X), np.ravel(Z)], distance_upper_bound=40)[0].reshape(np.shape(X)).clip(0, 40)

# ------------------------------------------------------------------ suoli (da citta.py)
def suoli(im, x0, z0, r):
    """lastre solo lungo il ciglio e fra porte e pontili, il resto della calata terra battuta; strade di terra"""
    N = im.shape[0]; gx, gz = np.meshgrid(x0+(np.arange(N)+.5)*r, z0+(np.arange(N)+.5)*r); k = calata(gx, gz) & (gx > 120)
    import terreno as TR
    db = map_coordinates(TR.linea(BANCHINE), [gz-TR.Z0, gx-TR.X0], order=1, mode='nearest'); n = TR.rumore((N, N), 14, 411, 3); orlo = 4.6+.9*n; lastre = db < orlo
    for p in pontili(): a, b = np.array(p['porta']), np.array(p['a']); u = (b-a)/np.hypot(*(b-a)); t = (gx-a[0])*u[0]+(gz-a[1])*u[1]; d = np.abs((gx-a[0])*u[1]-(gz-a[1])*u[0]); lastre |= (t > -1) & (d < 1.9+.35*n)
    im[..., 0][k] = np.where(lastre, 255, 0)[k]; im[..., 2][k] = np.where(lastre, im[..., 2], 235)[k]
    d = dvia(gx, gz); v = (255*(1-ls(1.5, 2.3, d+.25*n))).astype(np.uint8); im[..., 2] = np.maximum(im[..., 2], np.where(im[..., 0] > 0, 0, v))
def sabbia(sab, P):
    """correzione della sabbia del terreno: via dalla scogliera e dalla calata; oltre la mappa dei suoli segna la strada"""
    x, z = P[:, 0], P[:, 2]; sab = sab*(1-ls(.05, .6, scogli(x, z)))*np.where(calata(x, z), 0, 1); k = (z < -776) & (x > 190) & (x < 540) & (z > -960); d = np.full(len(x), 40.); d[k] = dvia(x[k], z[k]); sab = sab*(1-ls(1.9, 2.9, P[:, 1])*nord(x, z)*(x < 300)); return np.maximum(sab, .9*(1-ls(1.2, 2.6, d)))

# ------------------------------------------------------------------ fasce di Valloria (da campagna.py)
def valloria(T, X, Z, dfuori):
    P = [(104, -690), (110, -800), (200, -815), (212, -944), (512, -944), (512, -560), (208, -560)]; q = np.array(P, float)
    im = np.zeros(X.shape, np.uint8); cv2.fillPoly(im, [np.round((q-[T.x0, T.z0])*16).astype(np.int32)], 1, 8, 4); w = ls(1, 12, cv2.distanceTransform(im, cv2.DIST_L2, 5))
    ga, gb = (X-391.6)*.7785-(Z+929.1)*.6277, (X-391.6)*.6277+(Z+929.1)*.7785; conv = np.hypot(np.maximum(np.maximum(-34-ga, ga-50), 0), np.maximum(np.abs(gb)-44, 0)); return w*ls(0, 12, conv)*ls(8, 15, dfuori)
def fasce(T, h, nu, X, Z, dfuori):
    """gradoni lungo le curve di livello, al posto del rilievo di campagna.py; prepara T.val (peso), T.fas (indice con parte decimale)"""
    dc = np.load(os.path.join(TMP, 'dist.npz'))['dc'].astype(np.float32); V = valloria(T, X, Z, dfuori)*(dc > 0); hb = gaussian_filter(h, 3.); import terreno as TR
    dv = np.full(X.shape, 40.); k = V > 0; dv[k] = dvia(X[k], Z[k]); gz, gx = np.gradient(gaussian_filter(h, 7)); pend = np.hypot(gx, gz)
    kf = V*ls(16, 21, dc)*ls(4.2, 7.5, dv)*ls(.05, .09, pend)*(1-ls(.60, .85, pend))*ls(7.5, 11, np.hypot(X-CAPPELLA[0], Z-CAPPELLA[1]))
    for x, z, *_ in CASE_: kf *= ls(6.5, 9, np.hypot(X-x, Z-z))
    q = (hb+.55*TR.rumore(X.shape, 38, 421, 2)+.12*TR.rumore(X.shape, 9, 422, 2))/PASSO_F; f = q-np.floor(q); g = (np.floor(q)+.10*f+.90*ls(.80, 1., f)-q)*PASSO_F
    T.val, T.fas, T.kfas, T.dvia, T.gfas = V.astype(np.float32), q.astype(np.float32), kf.astype(np.float32), dv.astype(np.float32), (gx, gz); return nu*(1-V)+(h+g*kf+.05*TR.rumore(X.shape, 5, 423, 2)*ls(2.5, 4, dv))*V
def libera(T, x, z): return _campo(T, T.val, x, z) < .25
def _muro(m, P, giu, yb, yt, sp, g, terra=None, vuoti=True):
    """muro a secco lungo P (n, 2); giu = versore verso valle per punto, yb piede, yt cima; terra = (distanza, quota) del terrapieno dietro"""
    def Q(mt, a, cl, s=1): m.quad(mt, *(a if np.dot(np.cross(np.subtract(a[1], a[0]), np.subtract(a[2], a[0])), vs)*s > 0 else a[::-1]), cl)
    n = len(P); col = lambda e: (.92*e, .88*e, .80*e); e = g.uniform(.80, 1.10, n); w = g.uniform(-.05, .05, n); out = 0
    A = lambda i, d, y: (P[i, 0]+giu[i, 0]*(d+w[i]), y, P[i, 1]+giu[i, 1]*(d+w[i]))
    for i in range(n-1):
        if min(yt[i]-yb[i], yt[i+1]-yb[i+1]) < .35: continue
        j = i+1; c = col(e[i]); t = P[j]-P[i]; vs = np.array([giu[i, 0], .8, giu[i, 1]])
        bat = .10+.10*(yt[i]-yb[i]); Q('muratura', [A(j, bat, yb[j]), A(i, bat, yb[i]), A(i, 0, yt[i]), A(j, 0, yt[j])], c); Q('muratura', [A(j, 0, yt[j]), A(i, 0, yt[i]), A(i, -sp, yt[i]), A(j, -sp, yt[j])], col(e[j]*1.04)); out += 1
        if terra is None: Q('muratura', [A(j, -sp, yt[j]), A(i, -sp, yt[i]), A(i, -sp-.08, yb[i]), A(j, -sp-.08, yb[j])], c, -1)
        else: D, Y = terra; Q('terra', [A(j, -sp, yt[j]-.05), A(i, -sp, yt[i]-.05), A(i, -sp-D[i], Y[i]), A(j, -sp-D[j], Y[j])], (0, 0, 0))
        for q_, k in ((i, i == 0 or yt[i-1]-yb[i-1] < .35), (j, j == n-1 or yt[min(j+1, n-1)]-yb[min(j+1, n-1)] < .35)):      # teste
            if k: a = [A(q_, bat, yb[q_]), A(q_, 0, yt[q_]), A(q_, -sp, yt[q_]), A(q_, -sp, yb[q_])]; m.quad('muratura', *a, c); m.quad('muratura', *a[::-1], c)
        for _ in range(int(g.integers(0, 3))):       # sassi di cresta
            d, s, r = g.uniform(-sp+.08, -.05), g.random(), g.uniform(.10, .21); x = P[i]+t*s+giu[i]*d; y = yt[i]+(yt[j]-yt[i])*s-.03; an = np.arange(5)*1.2566+g.uniform(0, 3); R = r*g.uniform(.75, 1.2, 5); hh = r*g.uniform(.5, .9); cs = col(g.uniform(.82, 1.1))
            B = [(x[0]+R[u]*np.cos(an[u]), y, x[1]+R[u]*np.sin(an[u])) for u in range(5)]; C = [(x[0]+.6*R[u]*np.cos(an[u]), y+hh, x[1]+.6*R[u]*np.sin(an[u])) for u in range(5)]
            for u in range(5): v = (u+1) % 5; m.quad('muratura', B[v], B[u], C[u], C[v], cs)
            m.fan('muratura', C[::-1], cs)
    return out
def _linee(F, liv, T, passo=.95):
    from skimage.measure import find_contours
    for c in find_contours(F, liv):
        c = c[:, ::-1]+[T.x0, T.z0]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
        if d[-1] < 7: continue
        s = np.arange(0, d[-1], passo); P = np.c_[np.interp(s, d, c[:, 0]), np.interp(s, d, c[:, 1])]; yield np.c_[gaussian_filter(P[:, 0], 1.), gaussian_filter(P[:, 1], 1.)]
def muri(m, T):
    """muri a secco delle fasce, della litoranea e delle strade"""
    g = np.random.default_rng(1448); q = np.where(T.kfas > .05, T.fas, np.nan); gx, gz = T.gfas; n = 0; lo, hi = int(np.nanmin(q)), int(np.nanmax(q))+1; t_ = lambda P: np.array(T(P[:, 0], P[:, 1]), float)
    for k in range(lo, hi):
        for P in _linee(q, k+.83, T):
            G = np.c_[_campo(T, gx, *P.T), _campo(T, gz, *P.T)]; p = np.maximum(np.hypot(*G.T), .03); D = -G/p[:, None]; su = np.clip(.17*PASSO_F/p+.35, .9, 3.2); yb, ya = t_(P+D*.9), t_(P-D*su[:, None]); yt = ya+.10+.05*np.sin(np.arange(len(P))*.7)
            yt = np.where(_campo(T, T.kfas, *P.T) > .45, yt, yb); yt = np.where(yt-yb > .55, yt, yb)
            for _ in range(int(g.poisson(len(P)/55))): c = g.uniform(0, len(P)); yt -= np.maximum(yt-yb-.15, 0)*g.uniform(.4, .85)*np.exp(-((np.arange(len(P))-c)/g.uniform(1., 2.4))**2)      # crolli
            n += _muro(m, P, D, yb-.55, yt+(yt <= yb)*-.55, .42, g, (np.maximum(su-.42, .3), ya+.02))
    ns = 0
    for v, (a, b, parap) in zip(dati_()['vie'], ((2.7, 5.2, True), (2.3, 4.6, False))):       # verso monte il muro di sostegno, verso il mare un parapetto a tratti
        P, y = np.array(v['p']), np.array(v['y']); t = np.gradient(P, axis=0); t /= np.hypot(*t.T)[:, None]; D = np.c_[-t[:, 1], t[:, 0]]; D *= np.where((D*np.c_[_campo(T, gx, *P.T), _campo(T, gz, *P.T)]).sum(1) > 0, -1, 1)[:, None]; s = np.arange(len(P)); X = P-D*a; ya = t_(P-D*b)
        vic = np.minimum.reduce([np.hypot(P[:, 0]-c[0], P[:, 1]-c[1]) for c in [CAPPELLA]+CASE_]) < 7.5; ok = (s > 11) & ~vic; yt = np.where(ok & (ya-y > .55), ya+.12, y-.5); ns += _muro(m, X, D, y-.5, yt, .45, g, (np.full(len(P), b-a-.45), ya+.02))
        if parap: e = np.sin(s/17.)+.7*np.sin(s/6.3+1); hp = np.where((e > -.75) & ok, .72+.10*np.sin(s*.37), 0)*np.clip((e+.75)*3, .35, 1); X = P+D*(a-.15); yq = np.minimum(y, t_(X)); ns += _muro(m, X, D, yq-1.3, np.where(hp > 0, y+hp, yq-1.3), .42, g)
    print('fasce: muri a secco m', round(n*.95), 'muri delle strade m', ns)
TIPI_F = ('vigna', 'vigna', 'vigna', 'ulivi', 'ulivi', 'orto', 'orto', 'prato')
def coltura(T, x, z):
    """che cosa cresce in un punto delle fasce: numero in TIPI_F per fascia e per tratto di una trentina di metri; -1 fuori"""
    x, z = np.asarray(x, float), np.asarray(z, float); q = _campo(T, T.fas, x, z); k = np.floor(q-.0).astype(int); a = np.floor((x*.80-z*.60+7*np.sin(k*2.1))/33).astype(int); H_ = np.random.default_rng(1507).integers(0, len(TIPI_F), 4096)
    return np.where(_campo(T, T.kfas, x, z) > .4, H_[((k//2)*131+a*57+(k % 2)*(a % 3 == 0)*977) % 4096], -1), q-np.floor(q)
def verde(S):
    """viti, ulivi, orti e frutti delle fasce; dipinge i solchi. S = globals() di verde/semina.py"""
    T, metti, tronco = S['T'], S['metti'], S['tronco']; g = np.random.default_rng(1470); H = S['ALTO']; q = np.where(T.kfas > .05, T.fas, np.nan); n = {}; lo, hi = int(np.nanmin(q)), int(np.nanmax(q))+1; posti = []
    sgombro = lambda x, z, r: H[(c := (int(round(z-T.z0)), int(round(x-T.x0))))] < .3 and T.dvia[c] > r
    def pianta(t, x, z, *a, **k): metti(t, float(x), float(z), *a, **k); n[t] = n.get(t, 0)+1
    for k in range(lo, hi):
        for f, nome in ((.10, 'a'), (.27, 'b'), (.45, 'c'), (.62, 'd')):
            for P in _linee(q, k+f, T, .5):
                C, _ = coltura(T, *P.T); t = np.gradient(P, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]; r = np.arctan2(-t[:, 1], t[:, 0]); i = int(g.integers(0, 6))
                while i < len(P):
                    x, z = P[i]; c = TIPI_F[C[i]] if C[i] >= 0 else None; j = g.normal(0, .08, 2)
                    if c == 'vigna' and nome in 'bd': i += 2; g.random() < .93 and sgombro(x, z, 2.8) and pianta('filare', x+j[0], z+j[1], g.uniform(.85, 1.12), float(r[i-2]))
                    elif c == 'ulivi' and nome == 'c': 
                        i += int(g.integers(11, 17)); s = g.uniform(.55, .92)
                        if sgombro(x, z, 4) and all((x-a)**2+(z-b)**2 > 30 for a, b in posti): posti.append((x, z)); pianta('olivo' if g.random() < .88 else ('fico', 'melo')[int(g.integers(2))], x, z, s, giu=.05); tronco(x, z, .2*s)
                    elif c == 'orto': i += 2 if nome in 'ac' else 1; e = ('cavolo', 'fava', 'cavolo', 'bietola')[(k*3+int(x*.8-z*.6)//11) % 4]; g.random() < .8 and sgombro(x, z, 2.8) and pianta(e, x+j[0], z+j[1], g.uniform(.75, 1.15), piano=True)
                    elif c == 'prato' and nome in 'ac': i += int(g.integers(1, 5)); sgombro(x, z, 2.6) and pianta(('erba', 'secca', 'secca', 'rosetta')[int(g.integers(4))], x+3*j[0], z+3*j[1], g.uniform(1., 2.1), piano=True)
                    else: i += 2
                    if C[min(i, len(P)-1)] < 0: i += 2
    # cespugli e fichi sui muri e lungo la strada, qualche cipresso alla cappella
    for k in range(lo, hi, 1):
        for P in _linee(q, k+.80, T, 1.):
            for x, z in P[g.random(len(P)) < .05]: sgombro(x, z, 3) and pianta(('rovo', 'alloro', 'rovo', 'cappero')[int(g.integers(4))], x, z, g.uniform(.45, .9))
    for dx, dz, s in ((-6.8, -3.2, .8), (-7.6, 2.4, .66)): pianta('cipresso', CAPPELLA[0]+dx, CAPPELLA[1]+dz, s); tronco(CAPPELLA[0]+dx, CAPPELLA[1]+dz, .16)
    # solchi e terra: orti e vigne in verde (suoli G), ulivi e prati in terra magra (B)
    gx, gz, G2, B2, ANG, VIA = (S[k] for k in ('gx', 'gz', 'G2', 'B2', 'ANG', 'VIA')); V = _campo(T, T.val, gx, gz); w = (V > .35) & ~VIA & (S['ALTO'][np.clip((gz-T.z0).round().astype(int), 0, T.h.shape[0]-1), np.clip((gx-T.x0).round().astype(int), 0, T.h.shape[1]-1)] < 1); C = np.full(gx.shape, -1); C[w], ff = coltura(T, gx[w], gz[w])
    F = np.zeros(gx.shape); F[w] = ff; colt = w & (C >= 0) & (C < 7) & (C != 3) & (C != 4) & (F < .74); G2[colt] = 225; d = cv2.GaussianBlur(np.where(w & ~colt, 165., 0).astype(np.float32), (0, 0), 1.6).astype(np.uint8); B2[w & ~colt] = np.maximum(B2, d)[w & ~colt]; B2[colt] = 0
    ux, uz = _campo(T, gaussian_filter(T.gfas[0], 9), gx, gz), _campo(T, gaussian_filter(T.gfas[1], 9), gx, gz); a = np.arctan2(ux, -uz) % math.pi; a = np.round(a/(math.pi/12))*(math.pi/12) % math.pi; ANG[w] = (8+a/math.pi*240).astype(np.uint8)[w]
    print('Valloria:', n, 'solchi m2', int(colt.sum()*.2025))

# ------------------------------------------------------------------ scogli (per roccia.py)
def pesi(T):
    """dove il terreno diventa roccia scolpita, e i massi al piede: (peso, massi)"""
    h = T.h.astype(np.float32); z, x = np.mgrid[0:h.shape[0], 0:h.shape[1]]; X, Z = x+T.x0, z+T.z0; s = np.load(os.path.join(TMP, 'dist.npz'))['dc'].astype(np.float32); sc = scogli(X, Z); import terreno as TR
    n = TR.rumore(h.shape, 12, 431, 2); dv = np.full(h.shape, 40.); k = sc > 0; dv[k] = dvia(X[k], Z[k], (0,)); w = sc*ls(-9, -4.5, s)*(1-ls(8.0+n, 11.5+n, s))*ls(2.9, 5.2, dv)*np.clip(.86+.12*n, .66, 1.)
    g = np.random.default_rng(1601); L = []
    for a, b, dens, r0, r1, sotto in ((-9, 1.5, .10, .45, 2.3, .25), (-22, -7, .013, .7, 2.5, .45), (0, 6, .05, .3, 1.3, .1)):
        j, i = np.nonzero((sc > .35) & (s > a) & (s < b)); k = g.random(len(j)) < dens*(.35+1.3*ls(-.5, .8, n[j, i])); j, i = j[k], i[k]; r = r0+(r1-r0)*g.random(len(j))**2.2; y = h[j, i]+r*g.uniform(-.2, .2, len(j)); y = np.where(s[j, i] < 0, np.clip(np.maximum(y, -.95*r*.74+g.uniform(-.1, .45, len(j))*r), None, h[j, i]+.5*r), y-sotto*0)
        L.append(np.c_[i+T.x0+g.uniform(-.5, .5, len(i)), y, j+T.z0+g.uniform(-.5, .5, len(i)), r, g.uniform(.7, 1.35, (len(i), 2)), g.uniform(0, 3.14, len(i))])
    # al piede della Torretta, sui lati di levante e tramontana
    ca, sa = math.cos(.233), math.sin(.233); q = []
    for lato, t0, t1, nn in ((0, -4.4, 5.2, 13), (1, .8, 5.2, 6)):
        for t in np.linspace(t0, t1, nn): d = 4.0+g.uniform(0, 1)**2*3.2; u, v = (d, t) if lato == 0 else (t, -d); u += g.normal(0, .15); v += g.normal(0, .3); xx, zz = TORRE[0]+ca*u-sa*v, TORRE[1]+sa*u+ca*v; f = float(T(xx, zz)); r = g.uniform(.0, 1.)**1.6*.75+.38+.45*max(0, -f); q.append((xx, min(max(f+r*.2, -.60*r+g.uniform(-.05, .35)), f+.5*r), zz, r, g.uniform(.75, 1.3), g.uniform(.75, 1.3), g.uniform(0, 3.14)))
    L.append(np.array(q)); return gaussian_filter(w, .8).astype(np.float32), np.concatenate(L)

def scogliera(g, T):
    """fondo di roccia (roccia.py, maglia larga) e davanti le stesse scansioni CC0 del Priamar (scogli.py): fronti lungo la balza, massi in riva e al piede della Torretta"""
    import roccia as RO; from pathlib import Path; from skimage.measure import find_contours
    class Levante(RO.Rocca):
        def __init__(s, T): super().__init__(T); s.w, s.sassi = pesi(T); s.massi = np.zeros((0, 7)); s.h = s.h-.25*s.w; s.cima = gaussian_filter(cv2.dilate(T.h.astype(np.float32), np.ones((5, 5), np.uint8)), 1.)+.3
    R = Levante(T); vx = RO.VOX; RO.VOX = .75; nucleo = R.estrai()[0]; RO.VOX = vx
    s = gaussian_filter(np.load(os.path.join(TMP, 'dist.npz'))['dc'].astype(np.float32), 2.); L = max(find_contours(s, 3.6), key=len)[:, ::-1]+[T.x0, T.z0]; L = L[(L[:, 0] > 238) & (L[:, 0] < 520) & (L[:, 1] < -585)]; L = L if L[0, 0] < L[-1, 0] else L[::-1]
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; pt = lambda a: np.array([np.interp(a, d, L[:, 0]), np.interp(a, d, L[:, 1])]); r = np.random.default_rng(1526); tot = 0; blocchi = {}
    def metti(nome, P, N, uv, F, c, zona): blocchi.setdefault((nome, zona), []).append((P, N, np.c_[np.full((len(P), 3), c)*(1, .985, .96), np.ones(len(P))], uv, F))
    def scan(nome):
        with (Path(__file__).resolve().parents[1]/'riferimenti/priamar/scansioni'/(nome+'.mesh')).open('rb') as f: n = int(np.fromfile(f, '<u4', 1)[0]); D = np.fromfile(f, '<f4', n*8).reshape(n, 8); I = np.fromfile(f, '<u4').reshape(-1, 3)
        uv = D[:, 6:].copy(); uv[:, 1] = 1-uv[:, 1]; return D[:, :3].astype(float), D[:, 3:6].astype(float), uv, I
    for nome, passo, l0, l1, av in (('mountainside', 10.5, 13., 19., 0.), ('rock_face_02', 6.2, 5., 9.5, .9)):
        p, _, uv, I = scan(nome); q = (p-p.min(0))/np.ptp(p, axis=0); x, y = q[:, 0], q[:, 1]; z = p[:, 2]/np.ptp(p[:, 2]); a = r.uniform(3, 6); _, sald = np.unique(np.round(p, 4), axis=0, return_inverse=True); sald = sald.ravel()
        while a < d[-1]-3:
            c, t = pt(a), pt(a+3)-pt(a-3); t /= np.hypot(*t); m = np.array([-t[1], t[0]]); m = m if float(_campo(T, s, *(c+m*4))) < float(_campo(T, s, *(c-m*4))) else -m; k = float(scogli(*c)); a += passo*r.uniform(.75, 1.2)
            if k < .35: continue
            larg, seg = r.uniform(l0, l1)*(.6+.4*k), r.choice((-1, 1)); yc = float(np.median([T(*(c-m*o)) for o in (4., 5.5)])); cima = yc+(.25 if av == 0 else r.uniform(-1.9, .1)); base = -1.9 if av == 0 else -1.5; sp = r.uniform(3.2, 4.6) if av == 0 else r.uniform(2.6, 4.); rot = np.tan(r.uniform(-.24, .24))
            u = (x-.5)*larg*seg+(y-.5)*rot*(cima-base); h = base+y*(cima-base)+(x-.5)*r.uniform(-.7, .7)*(1-y); pr = z*sp+av+r.uniform(-.3, .5)+(1-y)*2.2-3.*np.maximum(0, (np.abs(x-.5)-.34)/.16)**2-4.2*np.maximum(0, (y-.74)/.26)**2
            o = c+np.outer(u, t)+np.outer(pr, m); P = np.c_[o[:, 0], h, o[:, 1]]; F = I; na = np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]])
            if (na@np.array([m[0], .5, m[1]])).sum() < 0: F = I[:, ::-1]; na = -na
            N = np.zeros((sald.max()+1, 3)); [np.add.at(N, sald[f], na) for f in F.T]; N = N[sald]; e = np.linalg.norm(N, axis=1, keepdims=True); N = np.where(e < 1e-8, [m[0], 0, m[1]], N/np.maximum(e, 1e-8)); metti(nome, P, N, uv, F, r.uniform(.78, 1.), int(c[0]//75)); tot += 1
    p, n, uv, I = scan('boulder_01'); S_ = R.sassi; S_ = S_[(S_[:, 3] > .62) | (np.arange(len(S_)) >= len(S_)-19)]
    for X, Y, Z, q, a, b, t in S_:
        ca, sa, i, j = math.cos(t*2), math.sin(t*2), *r.uniform(-.28, .28, 2); W = np.array([[ca, 0, -sa], [0, 1, 0], [sa, 0, ca]])@np.array([[1, 0, 0], [0, math.cos(i), -math.sin(i)], [0, math.sin(i), math.cos(i)]])@np.array([[math.cos(j), -math.sin(j), 0], [math.sin(j), math.cos(j), 0], [0, 0, 1]])
        k = q*np.array([1.55*a, 1.45, 1.2*b]); P = ((p-[0, .36, 0])*k)@W+[X, Y, Z]; N = (n/k)@W; metti('boulder_01', P, N/np.linalg.norm(N, axis=1, keepdims=True), uv, I, r.uniform(.62, .98), int(X//75))
    # come al Priamar: il fondo riempie il vuoto dietro i fronti, che sono gusci aperti
    RO.VOX = .6; R.tampona(nucleo, [(b[0], b[1], b[4]) for (nome, _), B in blocchi.items() if nome != 'boulder_01' for b in B]); P, N, A, F = R.estrai(); RO.VOX = vx; ao = A*(.42+.58*np.clip(.85+.5*N[:, 1], 0, 1)); g.mesh('rocca_levante|roccia', 'roccia', P, N, np.c_[np.ones((len(P), 3)), ao], None, F.ravel())
    for (nome, zona), B in blocchi.items(): o = np.cumsum([0]+[len(b[0]) for b in B]); g.mesh(f'scoglio_lev{zona}|{nome}', nome, *(np.concatenate([b[k] for b in B]) for k in range(4)), np.concatenate([b[4].ravel()+q for b, q in zip(B, o)]))
    print('scogliera: fondo', len(P), 'fronti', tot, 'massi', len(S_)); return R

# ------------------------------------------------------------------ pontili
def pontili():
    """due pontili sull'asse delle porte: da = attacco al ciglio, a = testa"""
    from shapely.geometry import LineString, Point
    L = LineString(M(np.array(BANCHINE)[:]) if False else [tuple(M(p)) for p in BANCHINE]); out = []
    for nome, c, lung in (('Erbe', np.array(PORTA_E), 19.), ('Colombo', np.array(PORTA_C), 21.)):
        cand = [L.interpolate(s) for s in np.arange(0, L.length, .5)]; cand = [q for q in cand if q.x < 200 and -500 < q.y < -290]; p = min(cand, key=lambda q: math.hypot(q.x-c[0], q.y-c[1])); s = L.project(p); a, b = L.interpolate(s-3), L.interpolate(s+3); t = np.array([b.x-a.x, b.y-a.y]); t /= np.hypot(*t); u = np.array([-t[1], t[0]]); u = u if u[0] > 0 else -u
        q = np.array([p.x, p.y]); out.append(dict(nome=nome, porta=(c+(q-c)/np.hypot(*(q-c))*4.5).tolist(), da=(q-u*.4).tolist(), a=(q+u*lung).tolist(), u=u.tolist()))
    return out
LARGO = 1.45      # mezza larghezza del tavolato
def sul_passaggio(x, z, r=.5):
    """vero se un oggetto posato li' chiude la via fra la porta e il pontile"""
    for p in pontili():
        a, b = np.array(p['porta']), np.array(p['a']); u = (b-a)/np.hypot(*(b-a)); t = (x-a[0])*u[0]+(z-a[1])*u[1]; d = abs((x-a[0])*u[1]-(z-a[1])*u[0])
        if -1 < t < np.hypot(*(b-a))+1 and d < 2.2+r: return True
    return False
def ingombri(T, H):
    """copia delle quote con i pontili e un margine, perche' le barche si scostino"""
    H = H.copy()
    for p in pontili(): a, b = np.array(p['da']), np.array(p['a']); u = np.array(p['u']); n = np.array([-u[1], u[0]]); q = np.array([a+n*2.4, b+u*1.5+n*2.4, b+u*1.5-n*2.4, a-n*2.4]); cv2.fillPoly(H, [np.round((q-[T.x0, T.z0])*16).astype(np.int32)], 2.0, 8, 4)
    return H
def costruisci_pontili(m, T, Y=1.95):
    """tavolato su travi e pali di rovere conficcati nel fondo, a coppie; bitte, qualche tavola rifatta, pali piu' scuri dove batte l'acqua"""
    from navi import palo
    for k, p in enumerate(pontili()):
        g = random.Random(1454+k); F = telaio((p['da'][0], 0, p['da'][1]), p['u']); L = math.dist(p['da'], p['a']); w = LARGO; grig = lambda e: tuple(v*e for v in (.74, .69, .61)); yt = Y+.03
        n = max(3, round((L-1.6)/2.5)); xs = [1.5+(L-2.0)*i/n for i in range(n+1)]
        for i, a in enumerate(xs):
            for s in (-1, 1):
                b = s*(w-.02); da, db = g.uniform(-.10, .10), s*g.uniform(.10, .30); r = g.uniform(.125, .165); c0 = F(a+da, 0, b+db); fondo = min(float(T(c0[0], c0[2])), -1.)-1.6; cima = yt+(g.uniform(.55, .95) if (i % 2 == (s > 0)) or i == n else -.28); P = lambda y: F(a+da*(yt-y)/3, y, b+db*(yt-y)/3); e = g.uniform(.72, .98)
                palo(m, P(fondo), P(.12), r*1.12, r*1.07, (.16, .17, .125), 'legno', 9); palo(m, P(.12), P(.62), r*1.07, r*1.04, (.33*e, .31*e, .25*e), 'legno', 9); palo(m, P(.62), P(cima), r*1.04, r, grig(e), 'legno', 9)
                o = P(cima); m.tornito('legno', (o[0], o[2]), [(r, cima-.005), (r*.82, cima+.035), (0, cima+.045)], 9, grig(e*.86))
                if cima > yt+.3 and g.random() < .6: [m.tornito('corda' if False else 'legno', (o[0], o[2]), [(r+.005, cima-.42+j*.05), (r+.032, cima-.395+j*.05), (r+.005, cima-.37+j*.05)], 9, (.60, .50, .34)) for j in range(g.randint(2, 4))]      # giri di cavo
            m.box('legno', F, a-.10, a+.10, yt-.42, yt-.20, -w-.28, w+.28, grig(g.uniform(.62, .82)), fondo=True)                                        # traversa sui pali
            if i < n and i % 2 == 0: a1 = xs[i+1]; [palo(m, F(a, yt-.35, s*(w+.10)), F(a1, .35, s*(w+.18)), .055, .05, grig(.6), 'legno', 6) for s in (-1, 1)]      # controventi
        for b in (-w+.12, -.45, .45, w-.12): m.box('legno', F, .5, L, yt-.20, yt-.055, b-.075, b+.075, grig(g.uniform(.6, .75)), fondo=True)
        a = -.35
        while a < L+.05:      # tavole di traverso, larghe e sconnesse
            l = g.uniform(.19, .31); e = g.uniform(.74, 1.08) if g.random() > .07 else 1.32; dy = g.uniform(-.010, .012); m.box('legno', F, a, a+l-g.uniform(.008, .028), yt-.055+dy, yt+dy, -w-g.uniform(.0, .12), w+g.uniform(.0, .12), grig(e), fondo=True); a += l
        for s in (-1, 1):      # guardabordo
            a = .6
            while a < L-.8: l = min(g.uniform(2.6, 4.4), L-a-.1); m.box('legno', F, a, a+l-.04, yt+.01, yt+.12, *sorted((s*(w-.16), s*(w-.02))), grig(g.uniform(.7, .95))); a += l
        for i in range(8): y = yt-.12-i*.33; m.box('legno', F, L+.16, L+.21, y-.03, y+.03, -.27, .27, grig(.7), fondo=True)          # scala a pioli alla testa
        for s in (-1, 1): c = [F(L+.19, y, s*.29) for y in (-1.0, yt+.55)]; palo(m, c[0], c[1], .045, .04, grig(.66), 'legno', 7)
        F0 = [F(a_, 0, b_)[::2] for a_, b_ in ((0, -w), (L, -w), (L, w), (0, w))]; m.coperture.append((F0, yt))
    print('pontili', [(p['nome'], [round(v, 1) for v in p['da']], [round(v, 1) for v in p['a']]) for p in pontili()])

# ------------------------------------------------------------------ cappella di S. Lucia e casette (da monumenti.py)
CASE_ = [(262.5, -645.5, .0), (352., -757., .0), (415., -790., 0.)]       # case d'orto sulla litoranea: ipotetiche, ce ne sono nella veduta del 1507
def _davanti(c):
    """versore verso la litoranea e quota della strada nel punto piu' vicino"""
    v = dati_()['vie'][0]; P = np.array(v['p']); d = np.hypot(*(P-np.array(c)[:2]).T); i = int(np.argmin(d)); u = P[i]-np.array(c)[:2]; return u/np.hypot(*u), v['y'][i], float(d[i])
def costruisci(m, T, mon):
    """S. Lucia: auletta a capanna con campaniletto a vela, portale ad arco, oculo. Posto e forme ipotetici"""
    u, yv, _ = _davanti(CAPPELLA); g = dati_()['cappella']+.05; F = telaio((CAPPELLA[0], 0, CAPPELLA[1]), tuple(u)); PI, MA = mon.PI, mon.MA; col = (.98, .93, .84); a0, a1, w, H, pd = -4.6, 4.1, 2.75, 4.5, .55; P = lambda a, b: F(a, 0, b)[::2]; o = np.array(F(0, 0, 0)); nn = lambda a, b: tuple((np.array(F(a, 0, b))-o)[[0, 2]]); yk = g+H+w*pd
    fronte = [(g-3, g+.5, 'pietra', PI, []), (g+.5, g+H, 'intonaco', col, [])]
    ap = [dict(s0=w-.62, s1=w+.62, y0=g-.02, ys=g+1.85, tipo='tondo', prof=.42, fondo='porta', mostra='pietra', col_mostra=MA, n=12)]
    mon.muro(m, P(a1, -w), P(a1, w), g-3, [(g-3, g+H, 'intonaco', col, ap)], [(0, g+H), (w, yk), (2*w, g+H)], 'intonaco', col, nn(1, 0))
    mon.muro(m, P(a0, -w), P(a0, w), g-3, [(g-3, g+H, 'intonaco', col, [])], [(0, g+H), (w, yk), (2*w, g+H)], 'intonaco', col, nn(-1, 0))
    for s in (-1, 1): mon.muro(m, P(a0, s*w), P(a1, s*w), g-3, [(g-3, g+H, 'intonaco', col, [dict(s0=x-.32, s1=x+.32, y0=g+2.2, ys=g+3.3, tipo='tondo', prof=.32, fondo='vetro', n=8) for x in (2.6, 6.1)])], [], 'intonaco', col, nn(0, s))
    def su(q, mt, c, giu=False): v = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); m.quad(mt, *(q if (v[1] > 0) != giu else q[::-1]), c)
    for s in (-1, 1):
        b, y = s*(w+.32), g+H-.32*pd; su([F(a0-.25, y, b), F(a1+.25, y, b), F(a1+.25, yk+.02, 0), F(a0-.25, yk+.02, 0)], 'tetto', (1, 1, 1)); su([F(a0-.25, y-.12, b), F(a1+.25, y-.12, b), F(a1+.25, yk-.10, 0), F(a0-.25, yk-.10, 0)], 'legno', (.5, .4, .3), True); q = [F(a0-.25, y-.12, b), F(a1+.25, y-.12, b), F(a1+.25, y, b), F(a0-.25, y, b)]; m.quad('tetto', *(q if s < 0 else q[::-1]), (.9, .9, .92))
        for a in (a0-.25, a1+.25): q = [F(a, y-.12, b), F(a, yk-.10, 0), F(a, yk+.02, 0), F(a, y, b)]; m.quad('tetto', *q, (.85, .85, .88)); m.quad('tetto', *q[::-1], (.85, .85, .88))
    K = 14; ang = [2*math.pi*i/K for i in range(K+1)]      # oculo con mostra di pietra
    for t0, t1 in zip(ang, ang[1:]): f = lambda t, r, d: F(a1+d, g+H-.15+r*math.sin(t), r*math.cos(t)); q = [f(t0, .36, .05), f(t1, .36, .05), f(t1, .54, .05), f(t0, .54, .05)]; m.quad('pietra', *q[::-1], MA); m.quad('pietra', *q, MA); q = [f(t0, .54, .05), f(t1, .54, .05), f(t1, .54, -.02), f(t0, .54, -.02)]; m.quad('pietra', *q, MA); m.quad('pietra', *q[::-1], MA); q = [F(a1+.02, g+H-.15, 0), f(t0, .37, .02), f(t1, .37, .02)]; m.tri('buio', *q); m.tri('buio', *q[::-1])
    y = yk-.25      # campaniletto a vela con la sua campana
    for b0, b1 in ((-.72, -.38), (.38, .72)): m.box('intonaco', F, a1-.50, a1-.08, y-.6, y+1.45, b0, b1, col)
    m.box('intonaco', F, a1-.50, a1-.08, y+1.45, y+1.75, -.72, .72, col, fondo=True); m.box('pietra', F, a1-.58, a1, y+1.75, y+1.86, -.84, .84, PI, fondo=True); c = F(a1-.29, 0, 0); m.tornito('ferro', (c[0], c[2]), [(.27, y+.72), (.21, y+.86), (.17, y+1.10), (.06, y+1.24), (0, y+1.25)], 12, (.42, .30, .14)); m.box('legno', F, a1-.35, a1-.23, y+1.24, y+1.33, -.40, .40, (.45, .34, .24))
    m.box('ferro', F, a1-.31, a1-.27, y+1.86, y+2.75, -.022, .022, (.16, .15, .14)); m.box('ferro', F, a1-.31, a1-.27, y+2.36, y+2.42, -.24, .24, (.16, .15, .14))
    m.box('pietra', F, a1, a1+.75, g-1.5, g-.02, -1.05, 1.05, PI); m.box('pietra', F, a1+.75, a1+1.15, g-1.5, g-.20, -1.2, 1.2, PI)
    m.box('pietra', F, a1+.02, a1+.42, g-.05, g+.42, 1.25, 2.55, PI); m.coperture.append(([tuple(P(a, b)) for a, b in ((a0, -w), (a1, -w), (a1, w), (a0, w))], yk))
    era = mon.R.getstate(); mon.R.seed(1507)
    for i, (x, z, _) in enumerate(CASE_):      # il caso della citta' non si tocca
        u, yv, d = _davanti((x, z)); F = telaio((x, 0, z), tuple(u)); gg = max(float(T(*F(a, 0, b)[::2])) for a in (-2.4, 2.4) for b in (-3.4, 3.4)); g0 = min(yv+.5, gg); mon.edificio(m, F, -2.6, 2.6, -3.7, 3.7, g0, (5.4, 4.9, 5.8)[i], ('muratura', 'intonaco', 'intonaco2')[i], (PI, (.96, .84, .70), (.98, .93, .82))[i], 2, 'b', passo=2.9, w=.72, hf=1.05, giu=4)
        for s, b in ((1, -.9),): m.box('legno', F, 2.58, 2.66, g0-.05, g0+2.0, b-.5, b+.5, (.46, .35, .25)); m.box('pietra', F, 2.55, 2.72, g0+2.0, g0+2.2, b-.72, b+.72, PI); m.box('pietra', F, 2.6, 3.2, g0-2, g0-.02, b-.8, b+.8, PI)
    mon.R.setstate(era)
