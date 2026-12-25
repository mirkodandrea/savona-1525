"""Il Letimbro (allora detto torrente di Lavagnola) e la piana di ponente.
Fonti: tracciato odierno OpenStreetMap; foce "una ventina di metri almeno piu' a levante dell'attuale", con stagni attorno, e antico ponte "delle pile" (studi SSSP);
borgo della Bavora, S. Brigida, ponte delle Pile e S. Agostino oltre il torrente nella descrizione di O. Giordano (1525). Larghezza, meandri, forme e colture: ipotetici."""
import os, json, numpy as np, cv2
from scipy.ndimage import gaussian_filter1d, gaussian_filter
from maglia import *
from dati import *
import terreno as TR
_P = np.array(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'geo', 'letimbro.json'))), float)      # metri scena, da monte a valle
_s = np.r_[0, np.cumsum(np.hypot(*np.diff(_P, axis=0).T))]; S_ = np.arange(0, _s[-1], 2.0); ASSE = np.c_[np.interp(S_, _s, _P[:, 0]), np.interp(S_, _s, _P[:, 1])]
ASSE = np.c_[gaussian_filter1d(ASSE[:, 0], 14), gaussian_filter1d(ASSE[:, 1], 14)]; ASSE[:, 0] += 22*np.clip((ASSE[:, 1]+500)/300, 0, 1)+13*np.sin(ASSE[:, 1]/118.)+6*np.sin(ASSE[:, 1]/47.+1)
MEZZO = 19+5*np.sin(ASSE[:, 1]/83.)+13*np.clip((ASSE[:, 1]+60)/200, 0, 1)
ZP = -158.; _i = int(np.argmin(abs(ASSE[:, 1]-ZP))); XP = float(ASSE[_i, 0]); LP = float(MEZZO[_i])+7      # ponte delle Pile
STRADA = [(-352, -292), (-430, -262), (-482, -222), (XP+LP+10, ZP-4), (XP+LP, ZP), None, (XP-LP, ZP), (XP-LP-26, ZP+4), (-690, -122), (-757, -84)]
STAGNI = [(-505, 78, 13, 7, .5), (-487, 96, 9, 5, .9), (-622, 92, 15, 6, -.3)]
RIQ = (-760, -340, -1280, 190)
VIETATI = [(-515, -262, -478, -224), (-690, -245, -606, -160)]      # S. Brigida, S. Agostino
def letto(T):
    """scava il greto nella copia di T; prepara livello dell'acqua e distanza dall'asse"""
    h = T.h.astype(np.float32); sh = h.shape; I = np.zeros(sh, np.int32)
    g = gaussian_filter1d(np.array([float(T(*p)) for p in ASSE]), 25); d = np.r_[np.cumsum(np.hypot(*np.diff(ASSE[::-1], axis=0).T))[::-1], 0]; foce = 26.
    b = np.minimum(g-1.5, .10+.0062*np.clip(d-foce, 0, None)); b = np.minimum.accumulate(b); b = np.maximum(b, .02)-.75*np.clip(1-d/foce, 0, 1); T.lv = b-.10
    z, x = np.mgrid[0:sh[0], 0:sh[1]]; X, Z = x+T.x0, z+T.z0; m = np.zeros(sh, bool); lo, hi = ASSE.min(0)-75, ASSE.max(0)+75; m[int(max(lo[1]-T.z0, 0)):int(hi[1]-T.z0), int(max(lo[0]-T.x0, 0)):int(hi[0]-T.x0)] = True
    from scipy.spatial import cKDTree
    q = np.c_[X[m], Z[m]]; dist, k = cKDTree(ASSE).query(q); tg = np.gradient(ASSE, axis=0); tg /= np.hypot(*tg.T)[:, None]; lat = (q[:, 0]-ASSE[k, 0])*tg[k, 1]-(q[:, 1]-ASSE[k, 1])*tg[k, 0]; k0 = np.unwrap(k*0+0.)
    n1 = TR.rumore(sh, 9, 61, 2)[m]; n2 = TR.rumore(sh, 26, 62, 2)[m]; w = MEZZO[k]*(1+.10*n2); filo = MEZZO[k]*.48*np.sin(S_[k]/71.+1.3*np.sin(S_[k]/190.)); ramo = -MEZZO[k]*.55*np.sin(S_[k]/93.+2)
    fondo = b[k]+.26+.20*n1+.22*n2*(dist < w)+.35*np.clip(np.abs(lat)/w-.55, 0, 1)-.95*np.exp(-((lat-filo)/4.6)**2)-.50*np.exp(-((lat-ramo)/2.6)**2)
    o = h[m]; nu = np.where(dist < w, np.minimum(fondo, np.maximum(o, fondo*0+b[k]-.6)), np.minimum(o, np.maximum(fondo, b[k])+(dist-w)*(.62+.2*n1))); nu = np.where(dist < w+30, nu, o); h2 = h.copy(); h2[m] = nu
    r = np.zeros(sh, np.float32); L = np.zeros(sh, np.float32); r[m] = np.clip(1-(dist-w)/2.5, 0, 1)*(dist < w+3); L[m] = T.lv[k]; T.greto = r; T.livello = L; T.dfiume = np.full(sh, 99., np.float32); T.dfiume[m] = dist-w
    T.stagni = []
    for x0, z0, a, c, t in STAGNI:
        u, v = (X-x0)*np.cos(t)+(Z-z0)*np.sin(t), -(X-x0)*np.sin(t)+(Z-z0)*np.cos(t); e = np.hypot(u/a, v/c)+.12*TR.rumore(sh, 7, 65, 2); y = float(np.percentile(h2[e < 1.1], 12))-.05; h2 = np.where(e < 1.35, np.minimum(h2, y-.65+.85*np.clip(e, 0, 1.4)**2+np.clip(e-1.1, 0, 1)*1.5), h2); T.stagni.append((x0, z0, a, c, t, y)); q_ = e < 1.12; r[q_] = np.maximum(r[q_], .6); L[q_] = y
    T.h = h2.astype(T.h.dtype); print('letimbro: ponte', round(XP), ZP, 'luce', round(2*LP), 'quote letto', b[::120].round(1))
def cella(x, z):
    """particella coltivata, identica a quella dello shader del terreno: tipo 0-1, coordinata dei filari"""
    a, b = .95*x-.31*z, .31*x+.95*z; i, j = np.floor(a/46), np.floor(b/31); k = (i*37+j*91) % 101; return k/101, np.where(k % 2 == 1, a, b), a-i*46, b-j*31
def libero(T, x, z, r=0):
    i, j = np.clip((x-T.x0).round().astype(int), 0, T.h.shape[1]-1), np.clip((z-T.z0).round().astype(int), 0, T.h.shape[0]-1); ok = T.dfiume[j, i] > 2+r
    for a, b, c, d in VIETATI: ok &= ~((x > a-r-3) & (x < c+r+3) & (z > b-r-3) & (z < d+r+3))
    p = [q for q in STRADA if q]
    for (x0, z0), (x1, z1) in zip(p, p[1:]): dx, dz = x1-x0, z1-z0; t = np.clip(((x-x0)*dx+(z-z0)*dz)/(dx*dx+dz*dz), 0, 1); ok &= np.hypot(x-x0-t*dx, z-z0-t*dz) > 3+r
    for x0, z0, a, c, *_ in STAGNI: ok &= np.hypot(x-x0, z-z0) > a+2+r
    return ok
def filari(T, buono):
    """viti e alberi da frutto in fila nelle particelle; salici e canne lungo il greto"""
    g = np.random.default_rng(91); out = []
    for passo, lungo, lo, hi, la, al, tipo in ((2.4, 1.75, 0, .30, 1.7, 1.55, 0), (6.0, 5.2, .38, .52, 3.7, 3.4, 0)):
        for par in (0, 1):
            u, v = np.meshgrid(np.arange(-1500, 1500, passo), np.arange(-1500, 1500, lungo)); u, v = u.ravel(), v.ravel()+g.uniform(-.25, .25, u.size); a, b = (u, v) if par else (v, u); D = .95**2+.31**2; x, z = (.95*a+.31*b)/D, (-.31*a+.95*b)/D
            k = (x > -1070) & (x < 700) & (z > -1270) & (z < 240) & (np.hypot(x-80, z+350) > 330); x, z = x[k], z[k]; t, f, ea, eb = cella(x, z); k = (t >= lo) & (t < hi) & (np.abs(f/passo-np.round(f/passo)) < .02) & (ea > 1.6) & (ea < 44.4) & (eb > 1.6) & (eb < 29.4) & (g.random(len(x)) > .05); x, z = x[k], z[k]
            k = libero(T, x, z) & buono(x, z); x, z = x[k], z[k]; n = len(x); s = g.uniform(.8, 1.15, n); y = T(x, z); out.append(np.c_[x, y-.12, z, la*s, al*s, np.full(n, tipo), g.uniform(.25, .8, n)])
    n = 5200; k = g.integers(0, len(ASSE)-30, n); s = g.choice((-1, 1), n); d = MEZZO[k]+g.gamma(1.6, 2.2, n); tg = np.gradient(ASSE, axis=0); tg /= np.hypot(*tg.T)[:, None]; x, z = ASSE[k, 0]+tg[k, 1]*s*d, ASSE[k, 1]-tg[k, 0]*s*d; q = libero(T, x, z, -1.5) & (np.hypot(x-XP, z-ZP) > 34); x, z = x[q], z[q]; n = len(x); la = g.choice((1.1, 1.6, 2.4, 4.5), n, p=(.35, .3, .22, .13))*g.uniform(.8, 1.2, n)
    out.append(np.c_[x, T(x, z)-.15, z, la, la*g.uniform(.8, 1.25, n), np.zeros(n), g.uniform(.45, 1, n)]); print('filari e ripe', [len(o) for o in out]); return np.concatenate(out)
def aggiungi(g, T, griglia, H):
    f = lambda X, Z: T(X, Z); D = np.load(os.path.join(TMP, 'dist.npz'))['dc'].astype(np.float32); p = griglia(*RIQ, 2.5, f); P, N = p[0], p[1]
    c = lambda F: F[np.clip((P[:, 2]-T.z0).round().astype(int), 0, F.shape[0]-1), np.clip((P[:, 0]-T.x0).round().astype(int), 0, F.shape[1]-1)]
    gr, dc = c(T.greto), c(D); sab = np.clip(1-(dc-16)/22, 0, 1)*(P[:, 1] < 6); y = np.where(gr > .02, P[:, 1]-c(T.livello), P[:, 1]); g.mesh('terra_f', 'terraf', P, N, np.c_[np.maximum(sab, gr), np.clip(y/4, 0, 1), np.zeros(len(P)), np.ones(len(P))], None, p[2])
    tg = np.gradient(ASSE, axis=0); tg /= np.hypot(*tg.T)[:, None]; k = np.arange(0, len(ASSE)-3, 2); M_ = 7; V = []; U = []
    for i in k:
        for j in range(M_): l = (j/(M_-1)*2-1)*(MEZZO[i]+2); V.append((ASSE[i, 0]+tg[i, 1]*l, T.lv[i], ASSE[i, 1]-tg[i, 0]*l)); U.append((l, S_[i]))
    a = (np.arange(len(k)-1)[:, None]*M_+np.arange(M_-1)).ravel(); idx = np.stack([a, a+1, a+M_, a+1, a+M_+1, a+M_], 1).ravel(); V = np.array(V); V[:, 1] = np.where(V[:, 2] > 120, np.maximum(V[:, 1], -.02), V[:, 1]); o = np.ones((len(V), 4)); g.mesh('acquaf', 'acquaf', V, np.tile([0., 1, 0], (len(V), 1)), o, np.array(U), idx)
    for n, (x0, z0, a, c, t, y) in enumerate(T.stagni):
        q = np.linspace(0, 6.2832, 25)[:-1]; u, v = 1.25*a*np.cos(q), 1.25*c*np.sin(q); V = np.r_[[[x0, y, z0]], np.c_[x0+u*np.cos(t)-v*np.sin(t), np.full(24, y), z0+u*np.sin(t)+v*np.cos(t)]]; i = np.arange(24); g.mesh(f'acquaf_{n}', 'acquaf', V, np.tile([0., 1, 0], (25, 1)), np.ones((25, 4)), V[:, [0, 2]]*0+99., np.stack([i*0, (i+1) % 24+1, i+1], 1).ravel())
    tr = [[]]
    for q in STRADA: tr.append([]) if q is None else tr[-1].append(q)
    for n, t in enumerate(tr):      # strada battuta con ciottoli
        t = np.array(t, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(t, axis=0).T))]; e = np.arange(0, s[-1]+.1, 1.5); C = np.c_[gaussian_filter1d(np.interp(e, s, t[:, 0]), 4, mode='nearest'), gaussian_filter1d(np.interp(e, s, t[:, 1]), 4, mode='nearest')]; d = np.gradient(C, axis=0); d /= np.hypot(*d.T)[:, None]; V = np.array([(x+d_[1]*l, 0, z-d_[0]*l) for (x, z), d_ in zip(C, d) for l in (-2.1, -1.1, 0, 1.1, 2.1)]); V[:, 1] = T(V[:, 0], V[:, 2])+np.tile([-.06, .10, .13, .10, -.06], len(C)); a = (np.arange(len(C)-1)[:, None]*5+np.arange(4)).ravel(); g.mesh(f'terra_s{n}', 'terraf', V, np.tile([0., 1, 0], (len(V), 1)), np.tile([0, 0, .55, 1.], (len(V), 1)), None, np.stack([a, a+1, a+5, a+1, a+6, a+5], 1).ravel())
def ponte(m):
    """ponte delle Pile: cinque archi su pile massicce, di origine creduta romana; forma ipotetica"""
    T = Terreno(); ga, gb = float(T(XP+LP, ZP)), float(T(XP-LP, ZP)); letto(T); bed = float(T(XP, ZP))-.6; L = 2*LP; F = telaio((XP+LP, 0, ZP), (-1, 0)); n = 5; pi = 2.3; W = 2.5; col = (.92, .88, .80); Y = lambda s: ga+(gb-ga)*s/L+.12+2.6*math.sin(math.pi*min(max(s/L, 0), 1))**1.2; lu = L/n; K = 12
    def f(s0, s1, i0, i1):
        for b in (-W, W): q = [F(s0, i0, b), F(s1, i1, b), F(s1, Y(s1)+.02, b), F(s0, Y(s0)+.02, b)]; m.quad('pietra', *(q if b > 0 else q[::-1]), col)
        m.quad('pietra', F(s0, Y(s0), -W), F(s1, Y(s1), -W), F(s1, Y(s1), W), F(s0, Y(s0), W), (.7, .66, .58))
        for b in (-W, W-.35):
            q = lambda s, y, c: F(s, Y(s)+y, c); m.quad('pietra', q(s0, .85, b), q(s1, .85, b), q(s1, .85, b+.35), q(s0, .85, b+.35), col); m.quad('pietra', q(s0, 0, b), q(s1, 0, b), q(s1, .85, b), q(s0, .85, b), col); m.quad('pietra', q(s1, 0, b+.35), q(s0, 0, b+.35), q(s0, .85, b+.35), q(s1, .85, b+.35), col)
    for i in range(n):
        a, b = i*lu+pi/2, (i+1)*lu-pi/2; imp = bed+1.0; ch = min(Y(a), Y(b), Y((a+b)/2))-.75; H = min(ch-imp, (b-a)/2); imp = ch-H; I = lambda s: imp+H*math.sqrt(max(0, 1-((s-(a+b)/2)/((b-a)/2))**2))
        f(i*lu, a, bed-2, bed-2); f(b, (i+1)*lu, bed-2, bed-2); C = [(a+b)/2-(b-a)/2*math.cos(math.pi*k/K) for k in range(K+1)]
        for s0, s1 in zip(C, C[1:]):
            f(s0, s1, I(s0), I(s1)); m.quad('pietra', F(s0, I(s0), W), F(s1, I(s1), W), F(s1, I(s1), -W), F(s0, I(s0), -W), (.62, .58, .52))
            for e in (-1, 1): ro = lambda s, r: ((a+b)/2+(s-(a+b)/2)*(1+r/((b-a)/2)), imp+(I(s)-imp)*(1+r/max(H, .1))); p = [ro(s0, 0), ro(s1, 0), ro(s1, .5), ro(s0, .5)]; m.quad('muratura', *[F(x, y, e*(W+.06)) for x, y in (p if e > 0 else p[::-1])], (1.0, .96, .88))
        for s in (a, b): m.quad('pietra', F(s, bed-2, -W), F(s, bed-2, W), F(s, imp, W), F(s, imp, -W), col)
        if i:
            for e in (-1, 1): c = F(i*lu, 0, e*W); G = telaio((c[0], 0, c[2]), (.7071, .7071)); r = pi/2*.98/1.414*1.41; m.box('pietra', G, -r*.72, r*.72, bed-2, imp+1.2, -r*.72, r*.72, col, fondo=True)
