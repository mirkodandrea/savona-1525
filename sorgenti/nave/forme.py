"""Caracca mercantile, circa 1500-1525: forme in metri, senza Blender. Prua +x, y verticale, galleggiamento y=0, dritta +z.
Scafo a corsi rastremati sulla ruota di prua e sul dritto di poppa, specchio stretto sopra la volta. Fonti e certezza: RIFERIMENTI.md, «La caracca del tour».
python nave/forme.py scrive nave/forme.npz; poi nave/prepara.py (Blender) e nave/esporta.sh."""
import numpy as np
from math import sin, cos, pi, hypot, atan2, sqrt, exp
from pathlib import Path
R = np.random.default_rng(1525)
V = lambda *a: np.array(a, float)
liscio = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(x, float)-a)/(b-a), 0, 1))
unita = lambda v: v/np.maximum(1e-9, np.linalg.norm(v, axis=-1, keepdims=True))

# tinte lineari che moltiplicano le texture
ROV = V(1, .97, .92); SCU = V(.62, .56, .50); CHI = V(1.25, 1.17, 1.02); GRI = V(1.0, .94, .84); PEC = V(.20, .17, .145)
CAN = V(.235, .165, .092); CAT = V(.050, .037, .026); FER = V(.055, .048, .044); BUI = V(.010, .008, .007)

class Forma:
    def __init__(s): s.d = {}; s.e = []
    def tri(s, m, p, n, u, c):
        q = s.d.setdefault(m, [[], [], [], []]); p = np.asarray(p, float); k = len(p)
        for a, b in zip(q, (p, n, u, np.broadcast_to(np.asarray(c, float).reshape((-1, 1, 3) if np.ndim(c) == 2 else (1, 1, 3) if np.ndim(c) == 1 else np.shape(c)), (k, 3, 3)))): a.append(np.array(b, float))
    def griglia(s, m, P, U, c, su=None, N=None, e=None):
        """superficie liscia; su = punto o verso da cui la si vede (le facce si girano da quella parte)"""
        P = np.asarray(P, float); U = np.asarray(U, float)
        G = unita(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))); N = G if N is None else np.asarray(N, float)
        if su is not None and (N*su).sum() < 0: N = -N
        giro = (G*N).sum() < 0
        c = np.broadcast_to(np.asarray(c, float), P.shape); a, b = P.shape[:2]; i, j = np.meshgrid(np.arange(a-1), np.arange(b-1), indexing='ij'); i, j = i.ravel(), j.ravel()
        T = [((0, 0), (1, 0), (1, 1)), ((0, 0), (1, 1), (0, 1))]
        for t in T:
            t = t[::-1] if giro else t; g = lambda X: np.stack([X[i+x, j+y] for x, y in t], 1); s.tri(m, g(P), g(N), g(U), g(c)); e is not None and s.e.append(g(np.asarray(e)[..., None])[..., 0])
    def quad(s, m, a, b, c, d, col, uv=None):
        a, b, c, d = map(np.asarray, (a, b, c, d)); n = unita(np.cross(b-a, c-a)); w, h = np.linalg.norm(b-a), np.linalg.norm(d-a); o = R.random(2)
        uv = uv or [(o[0], o[1]), (o[0]+w/1.6, o[1]), (o[0]+w/1.6, o[1]+h), (o[0], o[1]+h)]
        s.tri(m, [(a, b, c), (a, c, d)], [(n,)*3]*2, [(uv[0], uv[1], uv[2]), (uv[0], uv[2], uv[3])], col)
    def trave(s, m, pts, w, h, col, su=(0, 1, 0), sm=.14, capi=(1, 1)):
        """legno squadrato lungo una linea: w di traverso, h nel verso su (anche uno per punto); spigoli smussati"""
        P = np.asarray(pts, float); n = len(P); T = unita(np.gradient(P, axis=0)) if n > 2 else np.repeat(unita(P[1:]-P[:1]), 2, 0)
        Up = np.broadcast_to(np.asarray(su, float), P.shape); L = unita(np.cross(T, Up)); Up = unita(np.cross(L, T))
        w = np.broadcast_to(np.asarray(w, float), (n,))/2; h = np.broadcast_to(np.asarray(h, float), (n,))/2; e = np.minimum(w, h)*sm*2
        C = [P+L*x[:, None]+Up*y[:, None] for x, y in ((w, -h+e), (w, h-e), (w-e, h), (-w+e, h), (-w, h-e), (-w, -h+e), (-w+e, -h), (w-e, -h))]
        l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]/1.6+R.random(); v = R.random()
        for k in range(8):
            a, b = C[k], C[(k+1) % 8]; nn = [L, L+Up, Up, Up-L, -L, -L-Up, -Up, L-Up][k]; d = np.linalg.norm(b[0]-a[0]); G = np.stack([a, b], 1)
            s.griglia(m, G, np.stack([np.stack([l, np.full(n, v)], 1), np.stack([l, np.full(n, v+d)], 1)], 1), np.asarray(col)*(1.12 if k % 2 else 1), N=np.repeat(unita(nn)[:, None], 2, 1), su=np.repeat(nn[:, None], 2, 1)); v += d
        for q, e_ in zip((0, -1), capi):
            if e_: s.tappo(m, [c[q] for c in C], T[q]*(-1 if q == 0 else 1), (np.asarray(col)[q, 0] if np.ndim(col) == 3 else np.asarray(col))*.72)
    def tappo(s, m, K, n, col):
        K = [np.asarray(k) for k in K]
        if np.dot(np.cross(K[1]-K[0], K[2]-K[0]), n) < 0: K = K[::-1]
        a = V(1, 0, 0) if abs(n[0]) < .7 else V(0, 0, 1); a = unita(np.cross(n, a)); b = np.cross(n, a); u = [(np.dot(k, a), np.dot(k, b)) for k in K]
        s.tri(m, [(K[0], K[i], K[i+1]) for i in range(1, len(K)-1)], [(n,)*3]*(len(K)-2), [(u[0], u[i], u[i+1]) for i in range(1, len(K)-1)], col)
    def tubo(s, m, pts, r, col, N=8, capi=(0, 0), cima=False):
        P = np.asarray(pts, float); n = len(P); T = unita(np.gradient(P, axis=0)) if n > 2 else np.repeat(unita(P[1:]-P[:1]), 2, 0); r = np.broadcast_to(np.asarray(r, float), (n,))
        a = V(0, 1, 0) if abs(T[:, 1]).mean() < .8 else V(1, 0, 0); X = unita(np.cross(T, a)); Y = np.cross(X, T); t = np.arange(N+1)*2*pi/N
        D = X[:, None]*np.cos(t)[None, :, None]+Y[:, None]*np.sin(t)[None, :, None]; Q = P[:, None]+D*r[:, None, None]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        o = R.random(2); U = np.stack(np.broadcast_arrays(l[:, None]/1.6+o[0], t[None]*r.mean()+o[1]), 2) if not cima else np.stack(np.broadcast_arrays(r[:, None], l[:, None], t[None])[:2], 2)
        col = np.asarray(col, float); s.griglia(m, Q, U, col[:, None] if col.ndim == 2 else col, N=D, su=D)
        for q, e in zip((0, -1), capi):
            if e: s.tappo(m, Q[q, :-1], T[q]*(-1 if q == 0 else 1), (col[q] if col.ndim == 2 else col)*.75)
    def cima(s, a, b, r=.02, cala=.0, col=CAN, N=5):
        a, b = V(*a), V(*b); k = 2 if cala == 0 else 9; t = np.linspace(0, 1, k)[:, None]; s.tubo('canapa', a*(1-t)+b*t-V(0, 1, 0)*cala*4*t*(1-t), r, col, N, cima=True)
    def tornio(s, m, c, prof, col, N=14, asse=V(0, 1, 0)):
        """solido di rotazione: profilo [(raggio, quota)] attorno all'asse, dal basso in alto"""
        asse = unita(asse); a = V(1, 0, 0) if abs(asse[0]) < .8 else V(0, 1, 0); X = unita(np.cross(asse, a)); Y = np.cross(asse, X); t = np.arange(N+1)*2*pi/N; D = X*np.cos(t)[:, None]+Y*np.sin(t)[:, None]; c = np.asarray(c, float)
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            n = unita(D*(y1-y0)+asse*(r0-r1)); P = np.stack([c+asse*y0+D*r0, c+asse*y1+D*r1]); L = hypot(r1-r0, y1-y0); s.griglia(m, P, np.stack([np.stack([np.zeros(N+1), t*max(r0, r1)], 1), np.stack([np.full(N+1, L), t*max(r0, r1)], 1)]), col, N=np.stack([n, n]), su=np.stack([n, n]))
    def bozzello(s, p, verso, k=.16, col=SCU*.8):
        s.tornio('trave', p, [(0, -k), (k*.55, -k*.8), (k*.72, 0), (k*.55, k*.8), (0, k)], col, 7, V(*verso))
    def bigotta(s, p, n, r=.12): s.tornio('trave', p, [(0, -.055), (r*.8, -.055), (r, -.025), (r, .025), (r*.8, .055), (0, .055)], SCU*.55, 10, V(*n))
    def chiodo(s, p, n, r=.035): s.tornio('ferro', p, [(r, 0), (r*.7, .022), (0, .028)], FER*1.3, 6, n)

class Scafo:
    """superficie dello scafo: t da poppa (0) a prua (1), u dalla chiglia (0) al capo di banda (1)"""
    def __init__(s, B, sez, xs, xf, alza, specchio, tm=.45, pieno=((1.3, 1.15), (2.7, .60)), run=((1.25, 1.25), (2.5, .75)), ruota=.11):
        s.B, s.xs, s.xf, s.alza, s.sp, s.tm, s.pieno, s.run, s.ruota = B, xs, xf, alza, specchio, tm, pieno, run, ruota; K = np.array(sez, float); s.fu = np.linspace(0, 1, 401); f = lambda c: s.catmull(K[:, 0], K[:, c], s.fu); s.sz, s.sy = f(1), f(2); s._l = None
    @staticmethod
    def catmull(x, y, q):
        m = np.gradient(y, x); i = np.clip(np.searchsorted(x, q)-1, 0, len(x)-2); h = x[i+1]-x[i]; t = (q-x[i])/h; return (2*t**3-3*t**2+1)*y[i]+(t**3-2*t**2+t)*h*m[i]+(3*t**2-2*t**3)*y[i+1]+(t**3-t**2)*h*m[i+1]
    def y(s, t, u): t, u = np.broadcast_arrays(np.asarray(t, float), np.asarray(u, float)); f = np.clip((t-s.tm)/(1-s.tm), 0, 1); p = np.clip((s.tm-t)/s.tm, 0, 1); return np.interp(u, s.fu, s.sy)+s.alza[0]*u**1.2*p**2.1+s.alza[1]*u*f**2.2
    def __call__(s, t, u):
        t, u = np.broadcast_arrays(np.asarray(t, float), np.asarray(u, float)); y = s.y(t, u); f = np.clip((t-s.tm)/(1-s.tm), 0, 1); p = np.clip((s.tm-t)/s.tm, 0, 1); k = liscio(.12, .82, u); mx = lambda q: (q[0][0]*(1-k)+q[1][0]*k, q[0][1]*(1-k)+q[1][1]*k)
        a, b = mx(s.pieno); g = np.clip(1-f**a, 0, 1)**b; a, b = mx(s.run); w = s.sp[2]*liscio(s.sp[0], s.sp[1], u); h = w+(1-w)*np.clip(1-p**a, 0, 1)**b
        z = s.B*np.interp(u, s.fu, s.sz)*np.where(t > s.tm, g, h); z = np.sqrt(z*z+s.ruota**2); return np.stack([s.xs(y)+(s.xf(y)-s.xs(y))*t, y, z], -1)
    def n(s, t, u):
        e = 2e-3; t, u = np.broadcast_arrays(np.asarray(t, float), np.asarray(u, float)); a = s(np.minimum(t+e, 1), u)-s(np.maximum(t-e, 0), u); b = s(t, np.minimum(u+e, 1))-s(t, np.maximum(u-e, 0)); v = unita(np.cross(a, b)); return np.where((v[..., 2:3] < 0), -v, v)
    def t(s, x, u=1.):
        t = np.full(np.broadcast(x, u).shape, .5); x = np.asarray(x, float)
        for _ in range(30): y = s.y(t, u); t = np.clip((x-s.xs(y))/(s.xf(y)-s.xs(y)), 0, 1)
        return t
    def largo(s, x, y):
        """mezza larghezza esterna a (x, y)"""
        u = np.linspace(0, 1, 90); P = s(s.t(x, u), u); return float(np.interp(y, P[:, 1], P[:, 2]))
    def bordo(s, x): return s(s.t(x), 1.)
    def u(s, x, y): u = np.linspace(0, 1, 160); return float(np.interp(y, s.y(s.t(x, u), u), u))
lato = lambda P, l: P*V(1, 1, l)

def fasciame(F, H, mat, u0, u1, corsi, nt=72, lungo=4.2, v0=0, col=ROV):
    """tavole: ogni corso della texture (8 per ripetizione) segue un corso vero, rastremato alle estremita'"""
    d = np.linspace(-1, 1, nt+1); ts = .5+.5*np.sign(d)*(1-(1-abs(d))**1.45); us = np.linspace(u0, u1, corsi+1); P = H(ts[:, None], us[None]); N = H.n(ts[:, None], us[None]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, corsi//2], axis=0), axis=1))]/lungo
    for l in (1, -1): U = np.stack(np.broadcast_arrays(L[:, None]+(.37 if l < 0 else 0), -(np.arange(corsi+1)[None]+v0)/8), 2); F.griglia(mat, lato(P, l), U, col, N=lato(N, l), su=lato(N, l))

def cinta(F, H, u, h, sp, t0=0., t1=1., col=ROV, mat='trave', dn=0., n=64):
    ts = np.linspace(t0, t1, n); P = H(ts, u); N = H.n(ts, u)
    for l in (1, -1): F.trave(mat, lato(P+N*(sp/2-.03+dn), l), sp+.06, h, col, su=lato(np.cross(N, unita(np.gradient(P, axis=0))), l), sm=.2)

def puntone(F, H, x, u0, u1, w, sp, col=ROV):
    us = np.linspace(u0, u1, 9); t = H.t(x, us); P = H(t, us); N = H.n(t, us); g = sp*np.r_[.45, .85, np.ones(7)]
    for l in (1, -1): F.trave('trave', lato(P+N*(g/2-.02)[:, None], l), w, g+.04, col, su=lato(N, l), sm=.2)

def tavolato(F, linea, y0, y1, n, col, mat='trave', sp=.03, fuori=1, fori=(), smusso=None):
    """tavole sovrapposte (a tingladillo) su una linea in pianta [(x,z)...]; y0, y1 = quote sotto e sopra per punto; fori = (i0, i1, k0, k1) tratti e tavole aperti"""
    A = np.asarray(linea, float); m = len(A); T = np.gradient(A, axis=0) if m > 2 else np.repeat(A[1:]-A[:1], 2, 0); N = unita(np.stack([-T[:, 1], T[:, 0]], 1))*fuori; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]/1.6; y0 = np.broadcast_to(y0, (m,)); y1 = np.broadcast_to(y1, (m,))
    for k in range(n):
        a, b = y0+(y1-y0)*k/n, y0+(y1-y0)*((k+1)/n+.025); p = lambda y, o: np.stack([A[:, 0]+N[:, 0]*o, y, A[:, 1]+N[:, 1]*o], 1); c = col*R.uniform(.78, 1.12)*(1+R.uniform(-.05, .05, 3)); o = R.random(2); n3 = np.stack([N[:, 0], np.zeros(m), N[:, 1]], 1); w = float((b-a).mean())
        q = [(i, j) for i, j, k0, k1 in fori if k0 <= k < k1]; tratti = [np.arange(m)]
        for i, j in q: tratti = [z for r in tratti for z in (r[r <= i], r[r >= j]) if len(z) > 1]
        for r in tratti:
            for (ya, oa), (yb, ob), nn, f in (((a, sp+.035), (b, sp), n3+V(0, .06, 0), 1), ((a, 0), (a, sp+.035), V(0, -1, 0)+n3*.01, .6), ((a, -.03), (b, -.03), -n3, .8)):
                G = np.stack([p(ya, oa), p(yb, ob)], 1)[r]; F.griglia(mat, G, np.stack([np.stack([L+o[0], np.full(m, o[1])], 1), np.stack([L+o[0], np.full(m, o[1]+w)], 1)], 1)[r], c*f, N=np.repeat(unita(np.broadcast_to(nn, (m, 3)))[:, None], 2, 1)[r], su=np.repeat(np.broadcast_to(nn, (m, 3))[:, None], 2, 1)[r])

def ponte(F, H, xs, quota, larga, bolzone=.09, col=GRI, nz=8, mat='coperta'):
    """coperta con bolzone: quota(x), larga(x)"""
    P = np.array([[(x, quota(x)+bolzone*(1-q*q), larga(x)*q) for q in np.linspace(-1, 1, nz+1)] for x in xs]); F.griglia(mat, P, np.stack([P[..., 0]/3.2, P[..., 2]/1.6], 2), col, su=V(0, 1, 0))
    Q = P-V(0, .09, 0); F.griglia('trave', Q, np.stack([P[..., 0]/1.6, P[..., 2]], 2), SCU*.6, su=V(0, -1, 0))

def ringhiera(F, linea, y, h, passo=.62, col=ROV, r=.075, mezzo=True, pomi=False):
    """balaustra: ritti sagomati, corrimano, corrente di mezzo; linea [(x,z)], y per punto"""
    A = np.asarray(linea, float); y = np.broadcast_to(y, (len(A),)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; f = lambda l: V(np.interp(l, L, A[:, 0]), np.interp(l, L, y), np.interp(l, L, A[:, 1])); P = np.stack([A[:, 0], y, A[:, 1]], 1)
    F.trave('trave', P+V(0, h, 0), r*1.9, r*1.25, col); mezzo and F.trave('trave', P+V(0, h*.5, 0), r*.8, r*.9, col*.9)
    for l in np.linspace(0, L[-1], max(2, int(L[-1]/passo)+1)): p = f(l); F.trave('trave', [p-V(0, .05, 0), p+V(0, h+(.16 if pomi else 0), 0)], r, r, col*R.uniform(.85, 1.1), su=V(1, 0, 0))

def arco(F, c, dx, dy, w, h, n, prof=.10):
    """apertura ad arco scura con mostra di legno: c = base al centro, dx verso di larghezza, n = verso esterno"""
    c, dx, dy, n = map(lambda a: np.asarray(a, float), (c, dx, dy, n)); t = np.linspace(0, pi, 9); K = [c-dx*w/2, *[c+dy*(h-w/2)-dx*cos(a)*w/2+dy*sin(a)*w/2 for a in t], c+dx*w/2]
    F.tappo('ferro', [k+n*.012 for k in K], n, BUI); F.trave('trave', [k+n*.03 for k in K], .07, .09, SCU, su=n, capi=(1, 1)); F.trave('trave', [c-dx*(w/2+.09)+n*.05, c+dx*(w/2+.09)+n*.05], .14, .07, SCU, su=dy)

def gomena(F, c, r, giri, col=CAN):
    """cavo addugliato"""
    for k in range(giri): t = np.linspace(0, 2*pi, 19); q = r-.075*(k % 3); F.tubo('canapa', np.stack([c[0]+q*np.cos(t), np.full(19, c[1]+.05+.075*(k//3)), c[2]+q*np.sin(t)], 1), .042, col*R.uniform(.85, 1.15), 6, cima=True)

# ---------------------------------------------------------------- scafo
LARGO = 4.35
NAVE = Scafo(LARGO, [(0, .02, -3.), (.1, .33, -2.88), (.22, .68, -2.42), (.35, .905, -1.5), (.47, .985, -.5), (.58, 1., .42), (.7, .985, 1.3), (.85, .925, 2.15), (1, .855, 2.85)], lambda y: -11.55-.31*(y+3), lambda y: 7.4+6.9*(1-np.clip(1-(y+3)/9.6, 0, 1)**2.2), (2.75, 3.3), (.56, .84, .60))
PRUA0, TOLDA, TUGA = 7.7, -3.7, -9.1       # dove cominciano castello di prua, tolda, casotto
CINTE = [(.535, .20, .11), (.625, .24, .17), (.705, .20, .14), (.785, .20, .14), (.865, .20, .13), (.94, .18, .12)]
yB = lambda x: float(NAVE.bordo(x)[1]); zB = lambda x: float(NAVE.bordo(x)[2])
yC = lambda x: 1.45+.010*max(0, -x)**1.4+.012*max(0, x-2)**1.5           # coperta
yT = lambda x: yB(x)+.42                                               # tolda
zT = lambda x: zB(x)-.03
ALTO = 1.02                                                             # murata della tolda sopra il capo di banda
yR = lambda x: yT(x)+2.02-.02*(x+9)                                      # tetto del casotto
zR = lambda x: zT(x)*.93

def scafo(F):
    H = NAVE; fasciame(F, H, 'Carena', 0, .625, 16, 80); fasciame(F, H, 'fasciame', .625, 1, 12, 80)
    for i, (u, h, s) in enumerate(CINTE): cinta(F, H, u, h, s, col=PEC*1.2 if i == 0 else ROV*V(.70, .68, .67)*R.uniform(.9, 1.08))
    cinta(F, H, 1., .13, .24, dn=-.10, col=CHI*.8)        # capo di banda
    for x in np.arange(-11.2, 11.4, 1.62):
        puntone(F, H, x, .60, .995, .19, .235, ROV*R.uniform(.74, .95))
        for u, h, s in CINTE[1:]:
            t = H.t(x, u); p, n = H(t, u), H.n(t, u)
            for l in (1, -1): F.chiodo(lato(p+n*.215, l), lato(n, l), .045)
    for u, h, s in CINTE[1:]:       # chiodi delle cinte
        for x in np.arange(-11.8, 12.6, .81):
            t = H.t(x, u); p, n = H(t, u), H.n(t, u)
            for l in (1, -1): F.chiodo(lato(p+n*(s-.0), l), lato(n, l), .03)
    # teste dei bagli che escono dal fasciame
    for x in np.arange(-3.0, 7.4, 1.62):
        for l in (1, -1): z = H.largo(x, yC(x)-.12); F.trave('trave', [(x+.81, yC(x)-.12, l*(z-.1)), (x+.81, yC(x)-.12, l*(z+.27))], .24, .26, ROV*.8)
    # chiglia, ruota, dritto
    ys = np.linspace(-3.0, 6.35, 26); F.trave('trave', np.stack([H.xf(ys)+.13, ys, 0*ys], 1), .27, .42, np.where((ys < 2.4)[:, None, None], PEC, ROV*.8), su=(1, 0, 0))
    ys = np.linspace(-3.0, 5.4, 10); F.trave('trave', np.stack([H.xs(ys)-.12, ys, 0*ys], 1), .27, .36, np.where((ys < 1.4)[:, None, None], PEC, ROV*.8), su=(1, 0, 0)); F.trave('trave', [(-11.7, -3.1, 0), (7.6, -3.1, 0)], .3, .34, PEC)
    # specchio: tavole orizzontali fra i due fianchi
    us = np.linspace(.565, 1, 13); E = H(0*us, us); yy = E[:, 1]; q = np.linspace(-1, 1, 11); P = np.array([[(p[0]+.02-.10*(1-a*a), p[1], a*p[2]) for a in q] for p in E]); F.griglia('fasciame', P, np.stack([P[..., 2]/4.2, np.broadcast_to(-np.arange(13)[:, None]/8, P.shape[:2])], 2), ROV*.92, su=V(-1, 0, 0))
    for l in (1, -1): F.trave('trave', lato(E-V(.06, 0, .05), l), .24, .20, ROV*.8, su=(1, 0, 0))
    for u, w in ((.80, .22), (.90, .20), (.995, .26)): e = H(0., u); F.trave('trave', [(e[0]-.14+.10*(a*a), e[1], a*e[2]) for a in np.linspace(-1.02, 1.02, 9)], .24, w, ROV*.82)
    for z in (-1.45, -.72, .72, 1.45):
        a, b = H(0., .80), H(0., .995); F.trave('trave', [(H.xs(y)-.17, y, z) for y in np.linspace(2.35+.35*abs(z), b[1], 5)], .17, .15, ROV*.78, su=(1, 0, 0))
    # timone appeso al dritto, con agugliotti, femminelle e barra che entra nella losca
    F.trave('trave', [(H.xs(y)-.36-w/2, y, 0) for y, w in ((-2.95, 1.28), (-2, 1.2), (-.4, 1.02), (1.0, .86))], .2, [1.28, 1.2, 1.02, .86], PEC*.95, su=(1, .25, 0), sm=.06); F.trave('trave', [(H.xs(y)-.36-w/2, y, 0) for y, w in ((.95, .72), (2.4, .60), (3.75, .50))], .2, [.72, .6, .5], ROV*.62, su=(1, .3, 0), sm=.08)
    for y in (-2.1, -.7, .7, 2.0, 3.1):
        for l in (1, -1): F.trave('ferro', [(H.xs(y)+.24, y+.05, l*(H.largo(H.xs(y)+.24, y)+.03)), (H.xs(y)-.06, y+.02, l*.17), (H.xs(y)-.36, y, l*.115), (H.xs(y)-.85, y-.05, l*.115)], .03, .10, FER)
    F.trave('trave', [(H.xs(3.6)-.8, 3.62, 0), (H.xs(3.6)+1.6, 3.9, 0)], .15, .17, ROV*.8); F.tappo('ferro', [(H.xs(3.7)-.115, y, z) for y, z in ((3.38, -.5), (3.38, .5), (4.02, .5), (4.02, -.5))], V(-1, 0, 0), BUI)
    # cubie e gomena dell'ancora
    for l in (1, -1): x = 12.25; y = 4.1; z = H.largo(x, y); t = H.t(x, H.u(x, y)); n = H.n(t, H.u(x, y)); F.tornio('ferro', lato(V(x, y, z), l), [(.20, .0), (.24, .05), (.15, .07), (.14, .0)], FER*1.4, 14, lato(n, l)); F.tornio('ferro', lato(V(x, y, z)+n*.03, l), [(.15, 0), (0, .001)], BUI, 12, lato(n, l))
    # ombrinali: piombo e colatura
    for x in np.arange(-3, 7, 2.43):
        for l in (1, -1): z = H.largo(x, yC(x)+.03); F.tornio('ferro', (x, yC(x)+.05, l*(z-.02)), [(.07, 0), (.08, .06), (.05, .06), (.045, 0)], FER*2, 8, V(0, 0, l))

# ---------------------------------------------------------------- coperta e castelli
def coperta(F):
    H = NAVE; xs = np.linspace(-13.0, 12.3, 34); ponte(F, H, xs, yC, lambda x: max(.15, H.largo(x, yC(x))-.12))
    for l in (1, -1):       # interno della murata
        x = np.linspace(TOLDA-.2, PRUA0+.3, 22); a = np.array([(p, yC(p)-.05, l*(H.largo(p, yC(p))-.13)) for p in x]); b = np.array([(p, yB(p), l*(zB(p)-.13)) for p in x]); G = np.stack([a*(1-k)+b*k for k in np.linspace(0, 1, 6)], 1); F.griglia('fasciame', G, np.stack(np.broadcast_arrays(x[:, None]/4.2, np.arange(6)[None]/8), 2), ROV*.9, su=V(0, 0, -l))
        for p in np.arange(-3.4, 7.6, .81): F.trave('trave', [(p, yC(p), l*(H.largo(p, yC(p))-.20)), (p, yB(p)-.03, l*(zB(p)-.21))], .15, .16, ROV*R.uniform(.7, .95), su=(0, 0, 1))
        x = np.linspace(TOLDA, PRUA0, 16); F.trave('trave', [(p, yB(p)-.32, l*(zB(p)-.33)) for p in x], .10, .16, ROV*.85)      # cavigliera
        for p in np.arange(-3.0, 7.2, .54): F.tubo('trave', [(p, yB(p)-.55, l*(zB(p)-.35)), (p, yB(p)-.08, l*(zB(p)-.35))], .022, SCU, 5, (1, 1))
    # boccaporto con quartieri, boccaporto a grata
    for x0, x1, grata in ((3.0, 5.9, 0), (-2.9, -1.4, 1)):
        y = lambda x: yC(x)+.09; w = 1.15 if not grata else .75
        for l in (1, -1): F.trave('trave', [(x0, y(x0)+.13, l*w), (x1, y(x1)+.13, l*w)], .16, .36, ROV*.85)
        for x in (x0, x1): F.trave('trave', [(x, y(x)+.13, -w-.08), (x, y(x)+.13, w+.08)], .16, .36, ROV*.85)
        F.quad('ferro', (x0, y(x0)+.12, w), (x1, y(x1)+.12, w), (x1, y(x1)+.12, -w), (x0, y(x0)+.12, -w), BUI)
        if grata:
            for z in np.arange(-w+.14, w, .2): F.trave('trave', [(x0, y(x0)+.29, z), (x1, y(x1)+.29, z)], .07, .06, ROV)
            for x in np.arange(x0+.14, x1, .2): F.trave('trave', [(x, y(x)+.30, -w), (x, y(x)+.30, w)], .07, .06, ROV)
        else:
            for x in np.arange(x0+.1, x1-.15, .47): F.trave('trave', [(x+.23, y(x)+.35, -w-.05), (x+.23, y(x)+.35, w+.05)], .45, .07, CHI*R.uniform(.72, .95))
            for z in (-.7, .7): F.trave('trave', [(x0, y(x0)+.42, z), (x1, y(x1)+.42, z)], .12, .06, SCU)
    # argano davanti alla tolda con le aspe
    F.tornio('trave', (-2.1+3.95, yC(1.85)+.08, 0), [(.0, 0), (0, 0)], ROV)
    c = (7.0, yC(7)+.05, 0); F.tornio('trave', c, [(.5, 0), (.5, .10), (.27, .12), (.21, .55), (.30, .78), (.36, .80), (.36, 1.12), (0, 1.14)], ROV*.85, 16)
    for k in range(4): a = k*pi/4+.2; d = V(cos(a), 0, sin(a)); F.trave('trave', [V(*c)+V(0, .97, 0)-d*1.35, V(*c)+V(0, .97, 0)+d*1.35], .085, .085, CHI*.8)
    for k in range(5): t = np.linspace(0, 2*pi, 15); F.tubo('canapa', np.stack([c[0]+.27*np.cos(t), np.full(15, c[1]+.2+.085*k), .27*np.sin(t)], 1), .042, CAN, 6, cima=True)
    # tromba, bitte, botti, cavi addugliati
    F.tubo('trave', [(-.3, yC(0), .85), (-.3, yC(0)+1.35, .85)], .12, SCU, 10, (0, 1)); F.trave('trave', [(-.3, yC(0)+1.25, .85), (-1.25, yC(0)+1.5, .85)], .05, .08, ROV)
    for l in (1, -1): F.trave('trave', [(.1, yC(0), l*.55), (.1, yC(0)+1.25, l*.55)], .22, .22, SCU, su=(1, 0, 0))
    F.trave('trave', [(.1, yC(0)+.95, -.95), (.1, yC(0)+.95, .95)], .2, .22, SCU)
    for x, z in ((6.0, 2.6), (6.65, 2.45), (6.3, -2.6), (-2.6, 2.75), (-2.0, 2.8)): botte(F, (x, yC(x)+.02, z))
    gomena(F, (2.2, yC(2.2)+.05, 2.45), .55, 9); gomena(F, (6.1, yC(6)+.05, 1.35), .5, 6, CAN*.8)
    barca(F, V(.95, yC(1.5)+.52, -2.05), .78, 'fasciame', 0, False)
    for x in (-.4, 2.6): F.trave('trave', [(x, yC(x)+.12, -2.75), (x, yC(x)+.12, -1.35)], .16, .3, SCU)

def botte(F, c, r=.30, h=.82):
    F.tornio('trave', c, [(r*.8, 0), (r*.95, h*.25), (r, h*.5), (r*.95, h*.75), (r*.8, h), (r*.74, h), (r*.72, h-.05), (0, h-.05)], ROV*R.uniform(.7, 1.), 12)
    for k in (.08, .28, .72, .92): q = r*(.8+.2*sin(pi*k))+.012; F.tornio('ferro', V(*c)+V(0, h*k-.025, 0), [(q, 0), (q, .05)], FER*1.5, 12)

def barca(F, c, k, mat, verso, remi=True, giu=.0):
    """battello di servizio (schifo), c = centro al galleggiamento o sulle taccate"""
    H = Scafo(.92*k, [(0, .03, -.42*k), (.25, .5, -.36*k), (.5, .86, -.1*k), (.75, .98, .22*k), (1, 1., .52*k)], lambda y: -2.75*k-.25*(y+.4*k), lambda y: 2.2*k+.9*k*(1-np.clip(1-(y+.42*k)/(1.5*k), 0, 1)**2), (.22*k, .42*k), (.35, .8, .62), pieno=((1.4, 1.1), (2.2, .75)), ruota=.03)
    G = Forma(); fasciame(G, H, mat, 0, 1, 8, 28, 4.2); ts = np.linspace(0, 1, 29); us = np.linspace(.25, 1, 7); P = H(ts[:, None], us[None]); N = H.n(ts[:, None], us[None]); P = P-N*.035
    for l in (1, -1): G.griglia(mat, lato(P, l), np.stack(np.broadcast_arrays(P[..., 0]/4.2, us[None]), 2), ROV*.75, su=-lato(N, l)); cinta(G, H, 1., .06*k, .07*k, col=CHI*.75, n=26); cinta(G, H, .8, .05*k, .04*k, col=ROV*.7, n=26)
    e = H(0*us, us); G.griglia(mat, np.stack([e, lato(e, -1)], 1), np.stack([np.stack([us, 0*us], 1), np.stack([us, 0*us+.5], 1)], 1), ROV*.85, su=V(-1, 0, 0)); G.griglia(mat, np.stack([e, lato(e, -1)], 1)+V(.03, 0, 0), np.stack([np.stack([us, 0*us], 1), np.stack([us, 0*us+.5], 1)], 1), ROV*.6, su=V(1, 0, 0))
    y0 = .05*k; xs = np.linspace(-2.6*k, 2.3*k, 9); G.griglia('coperta', np.array([[(x, y0, q*max(.03, H.largo(x, y0)-.03)) for q in (-1, 0, 1)] for x in xs]), np.array([[(x/1.6, q*.5) for q in (-1, 0, 1)] for x in xs]), ROV*.75, su=V(0, 1, 0))
    for x in (-1.75*k, -.55*k, .7*k, 1.7*k): z = H.largo(x, .33*k)-.02; G.trave('trave', [(x, .33*k, -z), (x, .33*k, z)], .24*k, .05, CHI*.8)
    ys = np.linspace(-.42*k, 1.02*k, 9); G.trave('trave', np.stack([H.xf(ys)+.04, ys, 0*ys], 1), .07, .12, ROV*.6, su=(1, 0, 0))
    if remi:
        for l in (1, -1): G.tubo('trave', [(-2.2*k, .42*k, l*.42*k), (1.6*k, .46*k, l*.5*k)], .035, CHI*.8, 6, (1, 1)); G.trave('trave', [(-2.2*k, .42*k, l*.42*k), (-3.0*k, .42*k, l*.40*k)], .15, .03, CHI*.75)
        gomena(G, (1.95*k, .1*k, 0), .22, 4)
    C, S_ = cos(verso), sin(verso); M = np.array([[C, 0, S_], [0, 1, 0], [-S_, 0, C]])
    for m, (a, n, u, q) in G.d.items(): F.tri(m, np.concatenate(a)@M.T+c, np.concatenate(n)@M.T, np.concatenate(u), np.concatenate(q))

def poppa(F):
    H = NAVE; xs = np.linspace(H.bordo(-13.9)[0], TOLDA, 24); ponte(F, H, xs, yT, zT, .10)
    for l in (1, -1):        # murata della tolda, a tingladillo, col ricciolo dove scende alla coperta
        a = np.array([(x, l*zT(x)) for x in xs]); y0 = np.array([yB(x)+.02 for x in xs]); s = liscio(TOLDA, TOLDA-1.0, xs); y1 = y0+.42+ALTO*(.35+.65*s); tavolato(F, a, y0, y1, 5, ROV*.92, fuori=l); P = np.stack([xs, y1+.02, l*np.array([zT(x)+.02 for x in xs])], 1); F.trave('trave', P, .20, .12, CHI*.78)
        for x in np.arange(TUGA-4.2, TOLDA, .81): k = float(np.interp(x, xs, y1)); F.trave('trave', [(x, yB(x)-.1, l*(zT(x)+.09)), (x, k, l*(zT(x)+.08))], .13, .12, ROV*R.uniform(.72, .9), su=(0, 0, 1))
        F.trave('trave', np.stack([xs, y0+.42, l*np.array([zT(x)+.09 for x in xs])], 1), .13, .15, ROV*.8)
        x = np.linspace(TUGA+.1, TOLDA-1.0, 10); ringhiera(F, [(p, l*zT(p)) for p in x], [float(np.interp(p, xs, y1))+.05 for p in x], .42, .81, ROV, .065, False)
        for p in np.arange(-8.2, -4.0, 1.0): F.tornio('ferro', (p, yT(p)+.42, l*(zT(p)+.052)), [(.13, 0), (0, .001)], BUI, 14, V(0, 0, l)); F.tornio('trave', (p, yT(p)+.42, l*(zT(p)+.03)), [(.21, 0), (.21, .05), (.13, .05), (.13, 0)], SCU, 16, V(0, 0, l))
    # paratia verso la coperta: porta, finestre ad arco, testate, balaustra, scale
    x = TOLDA; w = zT(x)-.05; tavolato(F, [(x, -w), (x, w)], yC(x), yT(x), 7, ROV*.85, fuori=-1); arco(F, (x+.09, yC(x)+.05, -.75), (0, 0, 1), (0, 1, 0), .85, 1.75, (1, 0, 0))
    for z in (-2.45, .55, 1.4): arco(F, (x+.09, yC(x)+.85, z), (0, 0, 1), (0, 1, 0), .5, .72, (1, 0, 0))
    F.trave('trave', [(x+.12, yT(x)-.02, -w-.1), (x+.12, yT(x)-.02, w+.1)], .3, .24, ROV*.8); ringhiera(F, [(x+.05, -w), (x+.05, 1.45)], yT(x)+.08, .92, .42, ROV, .07)
    for z in np.arange(-w+.3, w, .62): F.trave('trave', [(x, yT(x)-.24, z), (x+.42, yT(x)-.22, z)], .15, .18, ROV*.75)
    for k in range(7): f = k/7; F.trave('trave', [(x+1.45-1.35*f, yC(x)+.25+(yT(x)-yC(x))*f, 1.6), (x+1.45-1.35*f, yC(x)+.25+(yT(x)-yC(x))*f, 2.5)], .24, .05, CHI*.75)
    for z in (1.58, 2.52): F.trave('trave', [(x+1.65, yC(x), z), (x+.05, yT(x)+.1, z)], .06, .24, ROV*.8)
    # casotto di poppa: fianchi arretrati, archetti, tetto a bolzone che sporge
    X0 = -14.55; xs = np.linspace(X0, TUGA, 13)
    for l in (1, -1):
        a = [(x, l*zR(x)) for x in xs]; tavolato(F, a, [yT(x)-.1 for x in xs], [yR(x) for x in xs], 8, ROV*1.02, fuori=l)
        for p in np.arange(X0+.55, TUGA-.2, .98): arco(F, (p, yT(p)+1.12, l*(zR(p)+.075)), (1, 0, 0), (0, 1, 0), .44, .62, (0, 0, l))
        for p in np.arange(X0+.06, TUGA+.05, .98): F.trave('trave', [(p, yT(p), l*(zR(p)+.10)), (p, yR(p), l*(zR(p)+.10))], .12, .11, ROV*.75, su=(0, 0, 1))
        F.trave('trave', [(x, yT(x)+1.02, l*(zR(x)+.10)) for x in xs], .12, .13, ROV*.8); F.trave('trave', [(x, yR(x)-.02, l*(zR(x)+.12)) for x in np.linspace(X0-.35, TUGA+.35, 13)], .22, .16, CHI*.72)
    ponte(F, H, np.linspace(X0-.35, TUGA+.35, 14), lambda x: yR(x)+.02, lambda x: zR(x)+.12, .28)
    w = zR(TUGA); tavolato(F, [(TUGA, -w), (TUGA, w)], yT(TUGA), yR(TUGA)+.02, 7, ROV*.9, fuori=-1); arco(F, (TUGA+.09, yT(TUGA)+.12, .9), (0, 0, 1), (0, 1, 0), .78, 1.6, (1, 0, 0)); arco(F, (TUGA+.09, yT(TUGA)+.95, -1.0), (0, 0, 1), (0, 1, 0), .5, .7, (1, 0, 0))
    F.trave('trave', [(TUGA+.3, yR(TUGA)+.02, -w-.15), (TUGA+.3, yR(TUGA)+.30, 0), (TUGA+.3, yR(TUGA)+.02, w+.15)], .2, .2, ROV*.8)
    xr = np.linspace(X0-.25, TUGA+.25, 9)
    for l in (1, -1): ringhiera(F, [(x, l*(zR(x)+.02)) for x in xr], [yR(x)+.08 for x in xr], .82, .78, ROV, .07, True, True)
    q = np.linspace(-1, 1, 9); ringhiera(F, [(X0-.25, a*(zR(X0)+.02)) for a in q], [yR(X0)+.08+.24*(1-a*a) for a in q], .82, .62, ROV, .07, True, True)
    # quadro di poppa: due registri che aggettano su mensole, archetti (Patinir)
    e = H(0., 1.); zz = e[2]; b0 = e[1]-.05; b1 = yT(-13.9)+.95; b2 = yR(X0); x1, x2 = e[0]-.42, X0-.12; wb = zz*1.0; wt = zR(X0)+.05
    for (x, a, b, w) in ((x1, b0+.18, b1, wb), (x2-.35, b1, b2, wt)):
        tavolato(F, [(x, -w), (x, w)], a, b, 4, ROV*1.0, fuori=1)
        for l in (1, -1): tavolato(F, [(x, l*w), (x+.75, l*(w+.02))], a, b, 4, ROV*.92, fuori=-l)
        F.quad('trave', (x, a, -w), (x+.9, a, -w), (x+.9, a, w), (x, a, w), SCU*.6)
        n = 5 if x == x1 else 4
        for z in (np.arange(n)-(n-1)/2)*(2*w-.35)/n: arco(F, (x-.085, a+.36, z), (0, 0, 1), (0, 1, 0), .52, b-a-.62, (-1, 0, 0))
        for y in (a+.04, b-.03): F.trave('trave', [(x-.10, y, -w-.10), (x-.10, y, w+.10)], .20, .16, CHI*.74)
        for z in np.linspace(-w, w, n+1): F.trave('trave', [(x-.10, a, z), (x-.10, b, z)], .12, .12, ROV*.74, su=(1, 0, 0))
        for z in np.linspace(-w+.12, w-.12, 6): F.trave('trave', [(x+.52, a-.62, z), (x+.30, a-.36, z), (x+.02, a-.12, z), (x-.12, a-.06, z)], .14, .17, ROV*.72)
    # fanale e asta con lo stendardo
    c = V(X0-.55, yR(X0)+1.35, 0); F.trave('ferro', [(X0-.2, yR(X0)+.95, 0), (X0-.55, yR(X0)+1.05, 0), (X0-.55, yR(X0)+1.36, 0)], .05, .05, FER); F.tornio('ferro', c, [(.05, 0), (.24, .06), (.26, .12), (.2, .13)], FER*1.6, 8); F.tornio('corno', c, [(.19, .13), (.23, .62)], V(.62, .42, .17), 8); F.tornio('ferro', c, [(.27, .60), (.29, .66), (.10, .92), (.05, .95), (.07, 1.02), (0, 1.08)], FER*1.6, 8)
    for k in range(8): a = k*pi/4; d = V(cos(a), 0, sin(a)); F.tubo('ferro', [c+d*.21+V(0, .12, 0), c+d*.25+V(0, .62, 0)], .016, FER*1.4, 4)

def pianta_prua():
    """tavolato del castello di prua: scudo che si protende oltre la ruota"""
    K = np.array([(PRUA0-.35, 3.02), (9.2, 3.28), (11, 3.2), (12.8, 2.72), (14.5, 1.95), (16.1, 1.12), (17.3, .46), (17.75, 0)]); t = np.linspace(0, 1, 15); k = np.linspace(0, 1, len(K)); return np.stack([Scafo.catmull(k, K[:, 0], t), np.maximum(0, Scafo.catmull(k, K[:, 1], t))], 1)
yP = lambda x: 5.55+.115*(np.asarray(x, float)-PRUA0)+.0045*np.maximum(0, np.asarray(x, float)-PRUA0)**2
def prua(F):
    H = NAVE; A = pianta_prua(); xs = A[:, 0]; Y = yP(xs)
    # fianco chiuso fra capo di banda e piano del castello, arretrato; aperture ad arco
    x = np.linspace(PRUA0, 13.6, 14); wi = np.array([min(zB(p)-.02, float(np.interp(p, xs, A[:, 1]))-.25) for p in x])
    for l in (1, -1):
        tavolato(F, np.stack([x, l*wi], 1), [yB(p)-.03 for p in x], yP(x)-.08, 5, ROV*.88, fuori=l)
        for p in (8.6, 9.7, 10.8): y = max(yB(p)+.18, yP(p)-.95); arco(F, (p, y, l*(float(np.interp(p, x, wi))+.09)), (1, 0, 0), (0, 1, 0), .5, min(.72, yP(p)-.2-y), (0, 0, l))
        for p in np.arange(PRUA0+.1, 14.4, .95):       # mensole curve sotto l'aggetto
            z0 = zB(min(p, 13.4)); z1 = float(np.interp(p, xs, A[:, 1])); y0 = yB(min(p, 13.4))-.55; y1 = float(yP(p))-.1; q = np.linspace(0, 1, 6); F.trave('trave', [(p+.10*a, y0+(y1-y0)*a, l*(z0+.03+(z1-z0-.05)*a**2.4)) for a in q], .16, .19, ROV*R.uniform(.7, .85), su=(0, 0, 1))
    # paratia verso coperta
    p = PRUA0; w = zB(p)-.1; tavolato(F, [(p, -w), (p, w)], yC(p), yP(p)-.05, 9, ROV*.85, fuori=1)
    for z in (-1.3, 1.3): arco(F, (p-.09, yC(p)+.05, z), (0, 0, 1), (0, 1, 0), .8, 1.7, (-1, 0, 0))
    for z in (-2, -.65, .65, 2): arco(F, (p-.09, yC(p)+2.35, z), (0, 0, 1), (0, 1, 0), .5, .72, (-1, 0, 0))
    for y in (yC(p)+2.1, yP(p)-.02): F.trave('trave', [(p-.12, y, -w-.45), (p-.12, y, w+.45)], .26, .2, ROV*.78)
    for z in np.linspace(-2.7, 2.7, 9): F.trave('trave', [(p+.1, yP(p)-.14, z), (p-.62, yP(p)-.12, z)], .15, .18, ROV*.75)
    # piano, trave di sprone, bagli
    P = np.array([[(a[0], y+.05*(1-q*q), a[1]*q) for q in np.linspace(-1, 1, 7)] for a, y in zip(A, Y)]); F.griglia('coperta', P, np.stack([P[..., 2]/3.2, P[..., 0]/1.6], 2), GRI, su=V(0, 1, 0)); F.griglia('trave', P-V(0, .12, 0), np.stack([P[..., 2], P[..., 0]], 2), SCU*.7, su=V(0, -1, 0))
    F.trave('trave', [(12.6, yP(12.6)-.30, 0), (15.5, yP(15.5)-.28, 0), (18.15, yP(18.15)-.18, 0), (18.7, yP(18.7)-.08, 0)], .3, [.42, .4, .32, .22], ROV*.75)
    F.trave('trave', [(H.xf(4.4)+.3, 4.4, 0), (14.55, 5.3, 0), (15.6, 6.15, 0), (16.4, yP(16.4)-.35, 0)], .24, .32, ROV*.72, su=(1, 0, 0))
    for x in np.arange(8.4, 17.2, .8): w = float(np.interp(x, xs, A[:, 1])); F.trave('trave', [(x, yP(x)-.18, -w-.04), (x, yP(x)-.18, w+.04)], .15, .17, SCU)
    # parapetto: fascia di tavole con rombi (stampa del 1470 circa), poi balaustra
    for l in (1, -1):
        a = A*V(1, l); tavolato(F, a, Y-.14, Y+.50, 3, ROV*.98, fuori=l); P = np.stack([xs, Y, l*A[:, 1]], 1); n = np.gradient(a, axis=0); n = unita(np.stack([-n[:, 1], 0*xs, n[:, 0]], 1))*l
        for dy, w, h in ((-.14, .14, .16), (.20, .09, .08), (.52, .20, .11)): F.trave('trave', P+V(0, dy, 0)+n*.07, w, h, CHI*.76 if dy > .3 else ROV*.8)
        ringhiera(F, a, Y+.55, .52, .66, ROV, .07, False)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]; g = lambda s, y: V(np.interp(s, L, xs), np.interp(s, L, Y)+y, np.interp(s, L, a[:, 1]))+V(*[np.interp(s, L, n[:, i]) for i in range(3)])*.075
        for k, s in enumerate(np.arange(.05, L[-1]-.6, .62)): F.trave('trave', [g(s, .22 if k % 2 else .48), g(s+.62, .48 if k % 2 else .22)], .05, .06, SCU, su=(0, 1, 0))
    a = [(PRUA0-.35, z) for z in np.linspace(-3.0, 3.0, 5)]; ringhiera(F, a, yP(PRUA0-.35)+.05, .98, .6, ROV, .07)

# ---------------------------------------------------------------- alberi, vele, manovre
BRACCIO = .33            # quanto i pennoni sono bracciati per il vento dal giardinetto di dritta
def telo(F, P, uv, col, orlo=.035, e=None):
    F.griglia('vela', P, uv, col, e=e); [F.tubo('canapa', e, orlo, CAN*1.25, 5, cima=True) for e in (P[0], P[-1], P[:, 0], P[:, -1])]
def quadra(F, xm, r, y, mezza, scende, larga, pancia, na, nv, arco_=.9, bonetta=True, seme=0., braccio=BRACCIO, strallo=None):
    """vela quadra su pennone bracciato: a = lungo il pennone (dritta +), n = sottovento"""
    ax = V(sin(braccio), 0, cos(braccio)); n = V(cos(braccio), 0, -sin(braccio)); c = V(xm, y, 0)+n*(r+.28); t = np.linspace(-1, 1, 17); F.tubo('trave', c+ax*(t*mezza)[:, None], .19*mezza/8*(1-.55*abs(t)**1.6)+.035, ROV*.98, 10, (1, 1))
    for s in np.linspace(-.72, .72, 9): F.tubo('canapa', c+ax*(s*mezza)+np.stack([V(0, cos(k), 0)+n*sin(k) for k in np.linspace(0, 2*pi, 9)])*(.19*mezza/8*(1-.55*abs(s)**1.6)+.05), .022, CAN, 5, cima=True)
    f = larga[1]/larga[0]; us, vs = np.linspace(0, 1, na+1), np.linspace(0, 1, nv+1); U, W = np.meshgrid(us, vs, indexing='ij'); q = 2*U-1; pieno = np.clip(1-abs(q)**2.25, 0, 1)**.80; alto = np.sin(pi*np.clip(W, 0, 1)**.80*.80)**.85
    giro = .035*abs(np.sin(9*pi*(U-.5)))*np.exp(-W*13); tira = .055*np.sin(26*(np.minimum(U, 1-U)*1.1+.55*(1-W))+seme)*np.exp(-3.2*np.hypot(np.minimum(U, 1-U)*1.3, 1-W)); fer = .030*abs(np.sin(pi*U*larga[0]/.6))*pieno*np.sin(pi*W); onda = .10*np.sin(5.1*U+seme)*np.sin(pi*W)*np.sin(2.4*W+seme)
    gon = pancia*pieno*alto+tira+fer*1.0+onda+.20*W*(1-pieno)*0; mw = larga[0]/2*(1+(f-1)*W)*(1-.075*np.sin(pi*W)); y_ = -.20-scende*W+arco_*np.clip(1-q*q, 0, 1)*W**5+.05*abs(np.sin(9*pi*(U-.5)))*np.exp(-W*16)*0-.0*gon
    if bonetta: gon = gon-.07*np.exp(-((W-.80)/.012)**2)
    fermo = 1.
    if strallo is not None:      # la vela gonfia contro lo strallo si divide in due sacche, come nella stampa del 1470 circa
        a_, b_ = strallo; yy = c[1]+y_; xl = a_[0]+(b_[0]-a_[0])*np.clip((a_[1]-yy)/(a_[1]-b_[1]), -.2, 1)-.34; zz = c[2]+ax[2]*q*mw+n[2]*gon; lim = (xl-c[0]-ax[0]*q*mw)/n[0]+.95*(np.sqrt(zz*zz+.5)-.707); k = .35; gon = .5*(gon+lim-np.sqrt((gon-lim)**2+k*k)); fermo = 1-.85*np.exp(-(zz/.8)**2)      # contro il cavo la tela non sventola
    P = c+ax*(q*mw)[..., None]+n*(gon+.02+giro)[..., None]+V(0, 1, 0)*y_[..., None]; uv = np.stack([U*larga[0]/2.4, W*scende*1.12/2.4], 2); w = .92+.10*np.sin(U*larga[0]*2.1+seme)*.5-.12*W**7-.10*np.exp(-W*20); telo(F, P, uv, V(1, .985, .95)*w[..., None], e=fermo*pieno*np.sin(pi*np.clip(W, 0, 1)))
    p = lambda u, v: P[int(round(u*na)), int(round(v*nv))]
    if bonetta:       # bonetta allacciata al bordo della vela: legatura a punti lunghi
        j = int(round(.80*nv)); L = P[:, j]
        for k in range(0, na, 1): F.cima(L[k]-n*.035+V(0, .06, 0), L[k+1]-n*.035-V(0, .06, 0), .014, 0, CAN*1.1, 4); F.cima(L[k]+n*.035+V(0, .06, 0), L[k+1]+n*.035-V(0, .06, 0), .014, 0, CAN*1.1, 4)
    j = int(round(.12*nv))            # matafioni
    for k in range(1, na, 2):
        for s in (-1, 1): a = P[k, j]+n*.02*s; F.cima(a, a+n*.06*s-V(0, .55, 0)+ax*R.uniform(-.06, .06), .013, 0, CAN*1.3, 4)
    for u in np.linspace(.04, .96, 13): a = p(u, 0); b = c+ax*np.dot(a-c, ax); F.tubo('canapa', [a, b+n*.17, b+V(0, .19, 0), b-n*.17, a-n*.03], .016, CAN*1.2, 4, cima=True)      # inferiture
    return c, ax, n, P

def sartie(F, xs, base, cima_, r, grisella=.42, lande=None, k=1., lati=(1, -1)):
    T = V(*cima_)
    for l in lati:
        B_ = [base(x) for x in xs]; pr = .40*k; a = np.array([(x, b[0], l*(b[1]+pr)) for x, b in zip(xs, B_)])
        F.trave('trave', [(xs[0]-.3, B_[0][0], l*(B_[0][1]+pr/2)), *[(x, b[0], l*(b[1]+pr/2)) for x, b in zip(xs, B_)], (xs[-1]+.3, B_[-1][0], l*(B_[-1][1]+pr/2))], pr+.12, .11, ROV*.72); capi = []
        for p, (yb, zb) in zip(a, B_):
            d = unita(V(T[0], T[1], l*.16)-p); lo, hi = p+d*.20*k, p+d*1.02*k; nn = unita(np.cross(d, V(1, 0, 0)))*l; F.bigotta(lo, nn, .125*k); F.bigotta(hi, nn, .125*k)
            for e in (-.055, 0, .055): F.cima(lo+V(e, .03, 0)*k, hi+V(e, -.03, 0)*k, .013*k, 0, CAN, 4)
            if lande: q = V(p[0]+.03, yb-lande, l*(NAVE.largo(p[0], yb-lande)+.06)); F.tubo('ferro', [lo, p, q], .024, FER, 5); F.chiodo(q, V(0, 0, l), .07)
            e = V(T[0]+(p[0]-T[0])*.05, T[1], l*.20); F.cima(hi+d*.08, e, r, 0, CAT, 6); capi.append((hi+d*.08, e))
        if grisella:
            y = max(c[0][1] for c in capi)+.32
            while y < T[1]-.9:
                q = [c0+(c1-c0)*(y-c0[1])/(c1[1]-c0[1]) for c0, c1 in capi]; m = [(q[i]+q[i+1])/2-V(0, .02, 0) for i in range(len(q)-1)]; F.tubo('canapa', [v for z in zip(q, m) for v in z]+[q[-1]], .0115, CAT*1.5, 4, cima=True); y += grisella

def gabbia(F, x, y, r, h, freccia=0):
    """coffa a corona di pali, come nella stampa del 1470 circa"""
    F.tornio('trave', (x, y, 0), [(r*.40, -.35*h), (r*.62, 0), (r*.98, h*.30), (r*1.0, h*.36), (r*.9, h*.36)], ROV*.85, 18); F.tornio('trave', (x, y, 0), [(r*.9, h*.36), (.05, h*.36)], CHI*.6, 18)
    for k in range(18): a = k*2*pi/18; d = V(cos(a), 0, sin(a)); F.trave('trave', [V(x, y+.02, 0)+d*r*.66, V(x, y+h*.34, 0)+d*r*1.0, V(x, y+h, 0)+d*r*1.13], .12*r/1.3, .05, ROV*R.uniform(.75, .95), su=d)
    for q, s in ((.40, 1.045), (.86, 1.13)): F.tornio('trave', (x, y+h*q, 0), [(r*s-.035, 0), (r*s+.03, 0), (r*s+.03, .10), (r*s-.035, .10), (r*s-.035, 0)], ROV*.72, 18)
    for k in range(freccia): a = .5+k*.21; F.tubo('trave', [(x+r*.75*cos(a), y+h*.36, r*.75*sin(a)), (x+r*1.05*cos(a), y+h*.36+1.75, r*1.05*sin(a))], .018, CHI*.8, 4)

def albero(F, x, y0, y1, r0, r1, trincature, cade=0., N=14):
    ys = np.linspace(y0, y1, 9); f = lambda y: r0+(r1-r0)*((y-y0)/(y1-y0))**1.3; px = lambda y: x+cade*(y-y0); F.tubo('trave', [(px(y), y, 0) for y in ys], [f(y) for y in ys], ROV*1.02, N, (0, 1))
    for y in trincature:
        for k in range(5): F.tornio('canapa', (px(y), y+k*.05, 0), [(f(y)-.01, 0), (f(y)+.034, .012), (f(y)+.034, .038), (f(y)-.01, .05)], CAN*.8, N)
    return f

def bandiera(F, p, lungo, alto, d, seme=0., palo=False, code=True):
    """drappo col palo rosso-bianco-rosso (fasce, come gli altri vessilli del modello); d = verso del vento"""
    d = unita(V(*d)); w = V(-d[2], 0, d[0]); t = np.linspace(0, 1, 19); v = np.linspace(0, 1, 7); P = np.array([[V(*p)+d*lungo*a*(.97)+V(0, 1, 0)*(-alto*(b if not code else .5+(b-.5)*(1-.72*a))-.30*a**1.6*lungo*.35)+w*(.16*sin(5.2*a+seme+b*.7)*a**.7) for b in v] for a in t]); C = np.array([[(V(.80, .76, .66) if .32 < b < .68 else V(.42, .035, .025)) for b in v] for a in t]); F.griglia('bandiera', P, np.zeros((19, 7, 2)), C)

def alberatura(F):
    H = NAVE
    # maestra: albero grosso, fasciato, fatto di piu' pezzi; alberetto dentro la coffa
    XM = 1.0; f = albero(F, XM, yC(1), 20.6, .47, .30, np.arange(3.2, 18.6, 1.55)); F.tubo('trave', [(XM+.42, 19.4, 0), (XM+.42, 22, 0), (XM+.44, 26.9, 0)], [.15, .14, .07], ROV, 10, (1, 1)); gabbia(F, XM, 19.75, 1.42, 1.25, 7)
    XT = 9.7; g = albero(F, XT, 3., 15.4, .27, .18, np.arange(7.2, 12.2, 1.2), .012); xt = XT+.012*11; F.tubo('trave', [(xt, 15, 0), (xt+.02, 18.2, 0)], [.10, .05], ROV, 8, (0, 1)); gabbia(F, xt, 14.5, .86, .92)
    XZ = -8.7; h = albero(F, XZ, 3., 15.6, .22, .12, (), -.012); xz = XZ-.012*12; F.tornio('trave', (xz-.03, 15.6, 0), [(.12, 0), (.17, .05), (.12, .16), (0, .2)], SCU, 10)
    c, ax, n, P = quadra(F, XM, .38, 17.6, 8.15, 11.9, (14.9, 15.9), 5.0, 60, 36, 1.5, strallo=((XM+.3, 19.35), (9.1, float(yP(9.1))+.35))); na, nv = 60, 36
    ct, _, nt, Pt = quadra(F, XT+.1, .2, 13.35, 4.9, 4.9, (8.7, 9.5), 2.4, 30, 18, .75, False, 2.)
    # velaccino di gabbia, largo in testa e stretto al piede
    cg, _, ng, Pg = quadra(F, XM+.42, .24, 25.4, 2.75, 3.9, (5., 2.3), .8, 16, 12, .25, False, 4.)
    # mezzana latina, antenna e vela sottovento (sinistra)
    a, b = V(-4.35, 8.35, -.42), V(-14.6, 18.6, -.42); t = np.linspace(0, 1, 13); F.tubo('trave', a+(b-a)*t[:, None]-V(0, 1, 0)*(.35*4*t*(1-t))[:, None], .055+.075*np.sin(pi*(.12+.8*t)), ROV, 8, (1, 1))
    for k in np.linspace(.40, .60, 5): p = a+(b-a)*k-V(0, 1.4*k*(1-k), 0); F.tubo('canapa', [p+V(.1*cos(q), .13*sin(q), .13*cos(q)) for q in np.linspace(0, 2*pi, 8)], .02, CAN, 5, cima=True)
    s = V(-15.35, 9.55, -1.05); NN, MM = 34, 30; U, W = np.meshgrid(np.linspace(0, 1, NN+1), np.linspace(0, 1, MM+1), indexing='ij'); lung = np.linalg.norm(b-a); A_ = a+(b-a)*(.02+.96*U)[..., None]-V(0, 1, 0)*(1.4*U*(1-U)+.17)[..., None]
    P3 = A_*(1-W)[..., None]+s*W[..., None]; gon = 1.45*np.sin(pi*np.clip(U*1.0, 0, 1)**.85)**.8*np.sin(pi*W**.85)*(1-.25*W)+.05*np.sin(38*U+5*W)*np.sin(pi*W)*np.exp(-2*(1-W))+.05*np.sin(24*(1-W)+9*U)*W**3*(1-W)*4; P3 = P3+V(-.10, .05, -1)*gon[..., None]+V(0, 1, 0)*(.55*np.sin(pi*U)*W**2*(1-W)*2)[..., None]
    ex = unita(V(-1, 0, 0)); telo(F, P3, np.stack([-P3[..., 0]/2.4, -P3[..., 1]/2.4], 2), V(1, .98, .94)*(.95-.10*W[..., None]**6), e=np.sin(pi*U)*np.sin(pi*W))
    for k in range(1, NN, 2): F.tubo('canapa', [P3[k, 0], A_[k, 0]+V(0, .30, .12), P3[k, 0]+V(0, .02, -.05)], .014, CAN*1.2, 4, cima=True)
    # manovre dormienti
    sartie(F, np.linspace(-2.6, 2.1, 9), lambda x: (yB(x)-.30, float(NAVE.largo(x, yB(x)-.30))), (XM, 19.3, 0), .036, .42, 1.15)
    sartie(F, np.linspace(8.5, 10.9, 5), lambda x: (float(yP(x))-.05, float(np.interp(x, *pianta_prua().T))+.0), (xt-.02, 14.25, 0), .026, .42, None, .8)
    sartie(F, np.linspace(-10.7, -8.9, 4), lambda x: (yR(max(x, -14))+.0 if x < TUGA else yR(TUGA), zR(x)+.18), (xz, 15.0, 0), .022, None, None, .7, (1,))      # quelle di sottovento si mollano: la latina ci gonfierebbe contro
    y0 = 19.35; F.cima((XM+.3, y0, 0), (9.1, yP(9.1)+.35, 0), .055, 0, CAT, 6); F.bozzello((8.75, yP(8.75)+.9, 0), (-.5, .8, 0), .24); F.cima((xt+.1, 14.3, 0), (21.7, 12.35, .42), .035, .12, CAT); F.cima((XM+.45, 24.3, 0), (xt, 15.4, 0), .024, .25, CAT); F.cima((XZ, 14.9, 0), (XM-.3, 5.2, 0), .028, .12, CAT)
    # bompresso, a dritta della ruota, con briglie
    F.tubo('trave', [(9.2, 6.15, .42), (14, 8.35, .42), (18.5, 10.55, .42), (22.4, 12.6, .42)], [.24, .235, .18, .10], ROV, 12, (1, 1))
    for q in (13.4, 13.9): y = float(np.interp(q, [9.2, 14, 18.5], [6.15, 8.35, 10.55])); [F.tubo('canapa', [(q, y+.22, .42), (q+.02, y-.1, .16), (q, yP(q)-.3, .1), (q, yP(q)-.3, .74), (q+.02, y-.1, .70), (q, y+.22, .42)], .035, CAN*.7, 5, cima=True) for q in (q, q+.09, q+.18)]
    # correnti dei pennoni: mantigli, bracci, scotte, mure, boline, drizze
    for c_, ax_, m, yt, x_ in ((c, ax, 8.15, 19.5, XM), (ct, ax, 4.9, 14.2, xt)):
        for l in (1, -1):
            e = c_+ax_*(l*m*.97)
            F.cima(e, (x_, yt, l*.32), .019, .05, CAN); F.bozzello((x_, yt-.1, l*.36), (0, 1, 0), .13); F.cima(c_+ax_*(l*m*.5), (x_, yt, l*.3), .016, .03, CAN)
            q = V(-9.4, yR(TUGA)+.35, l*2.3) if x_ == XM else V(7.2, 12.1, l*.15); z = e+(q-e)*.14; F.cima(e, z, .022, 0, CAN); F.bozzello(z, z-e, .14); F.cima(z, q, .018, .55, CAN); F.cima(z+V(0, -.1, 0), q+V(.4, -.35, 0), .018, .75, CAN)
        d = V(x_-.35, yC(1)+1.0 if x_ == XM else yP(9)+.3, 0)
        for s_ in (-.13, .13): F.cima((x_-.33, yt-.25, s_), d+V(0, 0, s_*2), .026, 0, CAN)
        F.bozzello((x_-.33, yt-1.6, 0), (0, 1, 0), .24); F.bozzello(d+V(0, .4, 0), (0, 1, 0), .22)
        F.tubo('canapa', [V(x_, c_[1]+.02, 0)+V(cos(k)*.5, .05*sin(2*k), sin(k)*.5)+V(.08, 0, 0) for k in np.linspace(1.2, 2*pi-1.2, 11)], .035, CAN*.7, 6, cima=True)      # trozza
    for P_, x0s, x0m, big in ((P, -5.2, 8.0, 1), (Pt, 1.6, 15.9, 0)):
        for l, i in ((1, -1), (-1, 0)):
            b_ = P_[i, -1]; F.bozzello(b_+V(0, -.12, 0), (0, 1, 0), .15 if big else .11)
            q = V(x0s, yB(x0s)+(1.0 if big else -.05), l*(zB(x0s)+.02)); F.cima(b_, q, .030 if big else .022, .30, CAN); m = V(x0m, yB(8.)-.1 if big else yP(15.9)+.45, l*(zB(8.)+.05 if big else 1.25)); F.cima(b_, m, .032 if big else .022, .06, CAN)
    L = P[-1]; q = V(21.0, 11.75, .42)       # bolina di dritta, sopravvento, con la branca
    z = L[int(.5*nv)]+V(2.8, .4, -.7); [F.cima(L[int(k*nv)], z, .013, .03, CAN, 4) for k in (.38, .5, .62)]; F.cima(z, q, .016, .35, CAN)
    F.cima(P[30, -1], (XM+.45, 6.2, 0), .026, .05, CAN)                                  # la «boza» che tiene il centro del piede (stampa del 1470 circa)
    for l, k in ((1, -1), (-1, 0)): F.cima(Pg[k, -1], (XM+1.2*.4, 21.0, l*1.35), .014, 0, CAN); F.cima(cg+ax*(l*2.7), (XM+.44, 26.5, 0), .012, .03, CAN)
    F.cima(s, (-15.5, yR(-14.5)+.75, -.3), .022, 0, CAN); F.bozzello(s, (0, 1, 0), .12); F.cima(a, (-4.2, yT(-4.2)+.35, -1.2), .02, .05, CAN); F.cima(a, (-4.2, yT(-4.2)+.35, .8), .02, .05, CAN); F.cima(b, (xz, 15.3, 0), .015, .15, CAN); F.cima((xz, 14.9, -.1), a+(b-a)*.5+V(0, -.2, 0), .024, 0, CAN)
    # ormeggio delle ancore alla prua, gomene, grippie
    for l in (1, -1): ancora(F, V(11.6, 4.95, l*(NAVE.largo(11.6, 4.95)+.32)), l)
    vento = V(.86, 0, -.50); bandiera(F, (XM+.45, 27.9, 0), 3.6, .85, vento, 1.); F.tubo('trave', [(XM+.44, 26.8, 0), (XM+.45, 28.1, 0)], .03, ROV, 5, (0, 1)); bandiera(F, (xt+.03, 18.9, 0), 2.6, .65, vento, 2.6); F.tubo('trave', [(xt+.02, 18, 0), (xt+.03, 19.05, 0)], .024, ROV, 5, (0, 1))

def ancora(F, p, l):
    d = unita(V(-.62, -.78, 0)); L = 2.55; F.trave('ferro', [p+V(.1, .1, 0), p+d*L], .10, .12, FER*1.2, su=(0, 0, 1)); a = p+d*L; q = np.linspace(-1.05, 1.05, 9); k = unita(V(.78, -.62, 0)); m = lambda t: a+k*sin(t)*1.0-d*(1-cos(t))*1.0
    F.trave('ferro', [m(t) for t in q], [.05, .08, .10, .12, .13, .12, .10, .08, .05], .11, FER*1.2, su=(0, 0, 1))
    for t in (-.86, .86): c = m(t); r = unita(m(t*1.15)-m(t*.8)); w = np.cross(r, V(0, 0, 1)); F.trave('ferro', [c-r*.24, c+r*.22], [.40, .05], .05, FER*1.2, su=w)
    F.trave('trave', [p+V(0, 0, -1.15)*1, p+V(0, 0, .25)], .20, .22, SCU) if False else F.trave('trave', [p-k*1.15, p+k*1.15], [.16]*2, .22, SCU*.8, su=(0, 0, 1))
    F.tubo('ferro', [p-d*.12+V(.16*cos(t), .16*sin(t), 0) for t in np.linspace(0, 2*pi, 13)], .03, FER, 5); F.cima(p-d*.2, (12.25, 4.1, l*(NAVE.largo(12.25, 4.1)+.05)), .055, .2, CAN*.8, 6); F.cima(p-d*.1, (12.4, float(yP(12.4))-.1, l*2.8), .03, 0, CAN); F.cima(a, (9.6, yB(9.6)+.05, l*(zB(9.6)+.1)), .03, 0, CAN)

def tutto():
    N = Forma(); scafo(N); coperta(N); poppa(N); prua(N); alberatura(N)
    B = Forma(); barca(B, V(0, 0, 0), 1., 'fasciame', 0.)
    return {'caracca': N, 'barca': B}
if __name__ == '__main__':
    out = {}
    for n, F in tutto().items():
        for m, q in F.d.items():
            P, N_, U, C = [np.concatenate(x).astype('f4') for x in q]; ok = np.linalg.norm(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]), axis=1) > 1e-9
            for k, v in zip('PNUC', (P, N_, U, C)): out[f'{n}|{m}|{k}'] = v[ok]
            if m == 'vela': out[f'{n}|{m}|E'] = np.concatenate(F.e).astype('f4')[ok]      # quanto sventola: 0 agli orli
            print(f'{n:8} {m:10} {ok.sum():7} triangoli', 'NaN!' if any(np.isnan(v).any() for v in (P, N_, U, C)) else '')
    np.savez_compressed(Path(__file__).with_name('forme.npz'), **out)
