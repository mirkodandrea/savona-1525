"""Passaggi sotto le case che le fonti ricordano: archivolto dei Berrettai (superstite), archivolto del Brandale (superstite), imbocco della strada di piazza dei Pesci (tratteggiato da Besio, 1968).
La posizione viene dalle fonti; altezza, volta e finestre sono ipotesi, per analogia con quelli ancora in piedi."""
import math, random
import numpy as np
from dati import VOLTONI, M
from maglia import muro, telaio
PIE = (.90, .87, .81)

def impronte(T):
    """(pianta, [muri ai due lati], quota della cima) di ogni passaggio coperto: citta.py non ci affaccia porte e finestre, strade.py non ci posa merci"""
    from shapely.geometry import Polygon
    out = []
    for w, linea, nome in VOLTONI:
        a, b = (np.array(M(p), float) for p in linea); L = float(np.hypot(*(b-a))); u = (b-a)/L; F = telaio((a[0], 0, a[1]), tuple(u)); h = w/2-.14; W = w/2+.12; top = max(float(T(*a)), float(T(*b)))+2.35+h*.80+.45
        r = lambda z0, z1: Polygon([F(x, 0, z)[::2] for x, z in ((0, z0), (L, z0), (L, z1), (0, z1))]); out.append((r(-W, W), [r(-W, -h), r(h, W)], top+(5.6 if L > 11 else 2.8)))
    return out

def voltone(m, T, w, linea, nome):
    a, b = (np.array(M(p), float) for p in linea); L = float(np.hypot(*(b-a))); u = (b-a)/L; F = telaio((a[0], 0, a[1]), tuple(u)); rg = random.Random(nome); n = 10; h = w/2-.14; W = w/2+.12
    g0, g1 = float(T(*a)), float(T(*b)); y = max(g0, g1); ys = y+2.35; r = h*.80; top = ys+r+.45; yg = top+(5.6 if L > 11 else 3.2); mat, col = {'berrettai': ('intonaco', (1.0, .86, .66)), 'brandale': ('mattone', (1, .95, .9))}.get(nome, ('intonaco2', (.98, .84, .74)))
    for s, q in ((-1., a), (1., b)):      # le due teste, con l'arco e le finestre
        P = F(0 if s < 0 else L, 0, -W)[::2], F(0 if s < 0 else L, 0, W)[::2]; g = min(g0, g1)-.6
        ap = [dict(s0=W-h, s1=W+h, y0=g-1, ys=ys+r-h, tipo='tondo', prof=.02, soglia=False, mostra='pietra', col_mostra=PIE, n=14)]
        file = [(g, top, 'muratura', PIE, ap)]; k = 0
        while top+2.8*(k+1) <= yg+.01: yy = top+2.8*k; file.append((yy, yy+2.8, mat, col, [dict(s0=W-.42, s1=W+.42, y0=yy+.85, ys=yy+2.0, tipo='retto', prof=.25, fondo='vetro', davanzale='marmo')])); k += 1
        muro(m, *P, g, file, [(0, file[-1][1]), (W, file[-1][1]+W*.62), (2*W, file[-1][1])], mat, col, tuple(u*s)); yt = file[-1][1]
    K = max(2, round(L/2)); prf = [(h*math.cos(math.pi*i/n), ys+r*math.sin(math.pi*i/n)) for i in range(n+1)]; C = (.70, .64, .56)
    for k in range(K):
        x0, x1 = L*k/K, L*(k+1)/K; o = .34+.40*abs(2*(k+.5)/K-1)**2
        for (z0, q0), (z1, q1) in zip(prf, prf[1:]): X = [F(x0, q0, z0), F(x1, q0, z0), F(x1, q1, z1), F(x0, q1, z1)]; c = np.cross(np.subtract(X[1], X[0]), np.subtract(X[3], X[0])); m.quad('intonaco', *(X if c@(np.array(F((x0+x1)/2, ys, 0))-np.mean(X, 0)) > 0 else X[::-1]), C, o)
        for e in (-1, 1): X = [F(x0, min(g0, g1)-.6, e*h), F(x1, min(g0, g1)-.6, e*h), F(x1, ys, e*h), F(x0, ys, e*h)]; c = np.cross(np.subtract(X[1], X[0]), np.subtract(X[3], X[0])); m.quad('muratura', *(X if c@(np.array(F(x0, ys, 0))-np.array(F(x0, ys, e*h))) > 0 else X[::-1]), (.78, .74, .68), o)
    for k in range(1, K): x = L*k/K; [m.quad('mattone', *(X if np.cross(np.subtract(X[1], X[0]), np.subtract(X[3], X[0]))[1] < 0 else X[::-1]), (1, .95, .9), .6) for (z0, q0), (z1, q1) in zip(prf, prf[1:]) for X in [[F(x-.2, q0-.05, z0*.985), F(x+.2, q0-.05, z0*.985), F(x+.2, q1-.05, z1*.985), F(x-.2, q1-.05, z1*.985)]]] if k % 2 else None      # sottarchi di mattone
    for e in (-1, 1):
        n_ = np.array(F(0, 0, e))-np.array(F(0, 0, 0)); muro(m, F(0, 0, e*W)[::2], F(L, 0, e*W)[::2], top-.5, [(top-.5, yt, mat, col, [])], [], mat, col, (n_[0], n_[2]))
        X = [F(-.25, yt-.16, e*(W+.3)), F(L+.25, yt-.16, e*(W+.3)), F(L+.25, yt+W*.62+.05, 0), F(-.25, yt+W*.62+.05, 0)]; c = np.cross(np.subtract(X[1], X[0]), np.subtract(X[3], X[0])); X = X if c[1] > 0 else X[::-1]; m.quad('tetto', *X); m.quad('legno', *[(p[0], p[1]-.07, p[2]) for p in X[::-1]], (.5, .38, .28), .5)
    print('voltone', nome, 'lungo', round(L, 1), 'luce', round(2*h, 2), 'alto', round(ys+r-y, 2))

def costruisci(m, T): [voltone(m, T, *v) for v in VOLTONI]; porta_bagno(m, T)

def porta_bagno(m, T):
    """Porta Balnei, o del Bagno: due archi acuti della prima cinta, a cavallo della Chiappinata. E' ancora in piedi: forma dalle foto di oggi (Wikimedia Commons), altezza stimata"""
    from dati import PORTA_BAGNO
    from rifiniture import parete, blocco
    a, b = (np.array(M(p), float) for p in PORTA_BAGNO); L = float(np.hypot(*(b-a))); g = min(float(T(*a)), float(T(*b)))-.05; h = 8.3; sp = .95; PO = (.86, .85, .82); CH = (.97, .94, .87); n = np.array([-(b-a)[1], (b-a)[0]])/L; rg = random.Random(1200)
    w1, w2, pil = 3.0, 4.0, .72; s0 = (L-w1-w2-pil)/2; ys = g+3.9; ar = [(s0, s0+w1), (s0+w1+pil, s0+w1+pil+w2)]
    for e in (1, -1):
        A, B = a+n*sp/2*e, b+n*sp/2*e; ap = [dict(s0=x, s1=y, y0=g-1, ys=ys, tipo='acuto', prof=sp/2+.01, soglia=False, mostra='pietra', col_mostra=CH, n=16) for x, y in ar]
        muro(m, tuple(A), tuple(B), g-1.5, [(g-1.5, g+h, 'pietra', PO, ap)], [], 'pietra', PO, tuple(n*e))
        _, q = parete(A, B, n*e); u = q(1, 0, 0)-q(0, 0, 0); N = q(0, 0, 1)-q(0, 0, 0)
        for x, y in ar:            # doppia ghiera di conci chiari
            w = y-x; R_ = .92*w; c0 = (x+R_, y-R_); t1 = math.acos((R_-w/2)/R_); K = 11
            for k in range(K):
                for sgn, c in ((-1, c0[0]), (1, c0[1])):
                    p0, p1 = t1*k/K+.01, t1*(k+1)/K-.01; r0, r1 = R_+.01, R_+.42+rg.uniform(-.02, .02); f = lambda t, r: q(c+sgn*r*math.cos(t), ys+r*math.sin(t), .035); z = [f(p0, r0), f(p1, r0), f(p1, r1), f(p0, r1)]; v = np.cross(z[1]-z[0], z[2]-z[0]); m.quad('pietra', *map(tuple, z if v@N > 0 else z[::-1]), tuple(o*rg.uniform(.84, 1.03) for o in CH))
        x = ar[0][1]                # il pilastro: zoccolo, due fasce scure, capitello
        for y0, y1, d, c in ((-1, 1.0, .16, PO), (1.0, 1.12, .20, CH), (1.75, 1.92, .035, (.42, .33, .30)), (2.2, 2.37, .035, (.42, .33, .30)), (3.45, 3.62, .07, CH), (3.62, 3.90, .15, CH)): blocco(m, 'marmo' if c is CH else 'pietra', q(x-min(d, .16), g+y0, -.02), u*(pil+2*min(d, .16)), N*(d+.02), (0, y1-y0, 0), c)
    for e, p in ((-1, a), (1, b)): w = (b-a)/L*e; muro(m, tuple(p+n*sp/2), tuple(p-n*sp/2), g-1.5, [(g-1.5, g+h, 'pietra', PO, [])], [], 'pietra', PO, tuple(w))
    z = [a+n*(sp/2+.1), b+n*(sp/2+.1), b-n*(sp/2+.1), a-n*(sp/2+.1)]; X = [(float(p[0]), g+h, float(p[1])) for p in z]; c = np.cross(np.subtract(X[1], X[0]), np.subtract(X[3], X[0])); m.quad('tetto', *(X if c[1] > 0 else X[::-1]), (.9, .9, .9))
