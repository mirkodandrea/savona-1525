"""Panni stesi: lenzuola a cavallo della corda e capi del primo Cinquecento dipinti (prepara_panni.py) su una maglia che il vento muove. Tutto grado I."""
import json, os, random
import numpy as np
CAPI = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'panni.json')))
BIANCO = [(.74, .71, .64), (.68, .65, .57), (.76, .74, .68), (.62, .58, .48)]; TINTI = [(.46, .16, .11), (.20, .27, .38), (.55, .42, .22)]
def pezza(M, F, a, y, sx, dx, q0, q1, col, k, b=0., passo=.13, orlo=.035):
    """stoffa fra i profili sx(q) e dx(q), q metri sotto la corda; gli orli sono strisce piu' scure"""
    H = q1-q0; Q = [q0, q0+orlo]+list(np.linspace(q0+orlo, q1-orlo, max(2, int(H/passo)+1)))[1:]+[q1]; na = max(2, int(max(dx(q)-sx(q) for q in (q0, (q0+q1)/2, q1))/passo)); L = max(.05, dx((q0+q1)/2)-sx((q0+q1)/2)); T = sorted({0, min(.2, orlo*.6/L), 1-min(.2, orlo*.6/L), 1} | set(np.linspace(0, 1, na+1)[1:-1]))
    V = lambda t, q: (sx(q)+(dx(q)-sx(q))*t, q)
    for m, (qa, qb) in enumerate(zip(Q, Q[1:])):
        for i, (ta, tb) in enumerate(zip(T, T[1:])):
            c = V(ta, qa), V(tb, qa), V(tb, qb), V(ta, qb); f = .84 if m in (0, len(Q)-2) or i in (0, len(T)-2) else 1.
            M.quad('telo', *[F(a+x, y-q, b) for x, q in c], tuple(v*f for v in col), .95, uv=[(x+1., max(0., q)+k) for x, q in c])
def forcella(M, F, x): M.box('legno', F, x-.007, x+.007, -.055, .028, -.013, .013, (.62, .50, .34))      # bastoncino spaccato che stringe la stoffa sulla corda
def capo(M, F, a, i, k, R):
    """u = 10*capo + metri, v = 10*filo + metri sotto la corda"""
    c = CAPI[i]; f = R.uniform(.93, 1.06); w, h = c['w'], c['h']; sp = R.random() < .5; na, nb = max(3, round(w/.10)), max(4, round(h/.10)); t = R.uniform(.88, 1.04); K = (t, t*R.uniform(.97, 1.), t*R.uniform(.92, 1.)); X = lambda p: 10*i+(w-p if sp else p)
    for m in range(na):
        for q in range(nb): V = [(w*m/na, h*q/nb), (w*(m+1)/na, h*q/nb), (w*(m+1)/na, h*(q+1)/nb), (w*m/na, h*(q+1)/nb)]; M.quad('capi', *[F(a+p*f, .012-z*f, 0) for p, z in V], K, .95, uv=[(X(p), z+k) for p, z in V])
    for p in c['p']: forcella(M, F, a+(1-p if sp else p)*w*f)
    return w*f
def stesa(M, a, b, calo, R, corda):
    """riempie la corda da a a b; calo = freccia della corda"""
    a, b = np.array(a, float), np.array(b, float); L = float(np.linalg.norm(b-a)); d = (b-a)/L; h = np.array([d[0], 0, d[2]]); h /= np.linalg.norm(h)+1e-9; nn = np.array([-h[2], 0, h[0]])
    F = lambda x, y, z: tuple(a+(b-a)*(x/L)+np.array([0, y-calo*4*(x/L)*(1-x/L), 0])+nn*z)
    for i in range(8): corda(F(L*i/8, 0, 0), F(L*(i+1)/8, 0, 0))
    x = R.uniform(.35, .55); mai = -1
    while x < L-.6:
        k = 10*R.randrange(40); lib = L-.35-x; t = R.random()
        if lib > 1.3 and t < .30:      # lenzuolo o coperta, piegato sulla corda
            w = min(R.uniform(1.2, 1.8), lib); h1 = R.uniform(.9, 1.35); h2 = h1*R.uniform(.45, .9); c = R.choice(BIANCO if R.random() < .8 else TINTI); s = R.uniform(-.04, .04); r = R.uniform(0, .05)
            for hh, z in ((h1, .013), (h2, -.013)): pezza(M, F, x, 0, lambda q: r*q/h1+s*q, lambda q: w-r*q/h1+s*q*.6, 0, hh, c, k, z)
            for q in np.linspace(.06, w-.06, max(3, int(w/.5)+1)): forcella(M, F, x+q)
        else:
            q = [i for i in (0, 0, 0, 1, 1, 2, 3, 4, 5, 5, 6, 7, 8, 8) if CAPI[i]['w']*1.06 < lib and i != mai]
            if not q: break
            mai = R.choice(q); w = capo(M, F, x, mai, k, R)
        x += w+R.uniform(.05, .30)
