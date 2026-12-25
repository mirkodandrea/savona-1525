"""Vita sopra i tetti: abbaini, altane, terrazzi con pergola, colombaie, sfiati, sassi sulle lastre. Ipotetico, per analogia con i borghi liguri."""
import math, numpy as np
from maglia import *
LE = (.60, .50, .42); AR = (.78, .76, .72)

class Rinvio:
    """registra i pezzi e li posa solo se c'e' posto"""
    def __init__(s): s.l = []
    def __getattr__(s, n): return lambda *a, **k: s.l.append((n, a, k))
    def posa(s, MM): [getattr(MM, n)(*a, **k) for n, a, k in s.l]
VASI = []
TERRAZZI = []        # terrazzi con pergola: centro, asse, traverso, mezza larghezza, mezza profondita'
def pianta(F, x0, x1, z0, z1):
    from shapely.geometry import Polygon
    return Polygon([F(x, 0, z)[::2] for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))])

def vaso(MM, mat, c, prof, lati, col): MM.tornito(mat, (c[0], c[2]), [(r, c[1]+y) for r, y in prof], lati, col)

def accessori(MM, R, poly, c, asse, largo, gronda, pend, h, geo, tipo, zona, mat, col, piani):
    a = np.asarray(asse, float); a = a/np.hypot(*a); q = np.array([-a[1], a[0]]); lung = max(np.dot(np.subtract(p, c), a) for p in poly); mezzo = largo/2; g = R.random; vero = MM; occ = []; abb = []
    if largo < 4.4: return occ
    fitta = zona in ('centro', 'porto', 'nord')
    if tipo == 'capanna' and g() < (.42 if fitta else .25):        # abbaini
        for s in ((1, -1) if g() < .3 else (R.choice((1, -1)),)):
            MM = Rinvio(); x = R.uniform(-.45, .45)*lung; v = s*mezzo*R.uniform(.34, .52); p = c+a*x+q*(geo[3]+v); y = h(*p); F = telaio((p[0], 0, p[1]), a, q*s); w, hh = R.uniform(.55, .85), R.uniform(1.0, 1.45); dep = min(hh/pend*.9, mezzo*.55)
            MM.box(mat if g() < .6 else 'legno', F, -w, w, y-.5, y+hh, -dep, 0, col if g() < .6 else LE); MM.quad('buio', F(-w*.55, y+.28, .012), F(w*.55, y+.28, .012), F(w*.55, y+hh-.18, .012), F(-w*.55, y+hh-.18, .012), (1, 1, 1))
            MM.box('legno', F, -w*.62, w*.62, y+.2, y+.28, -.02, .09, LE); MM.box('legno', F, w*.55, w*1.0, y+.28, y+hh-.18, .01, .05, (.45, .40, .32))
            k = R.uniform(.8, 1.05); C = (k, k*.98, k*.95)
            for e in (-1, 1):
                X = [F(0, y+hh+.42, .28), F(0, y+hh+.42, -dep-.6), F(e*(w+.2), y+hh-.02, -dep-.6), F(e*(w+.2), y+hh-.02, .28)]; n = np.cross(np.subtract(X[1], X[0]), np.subtract(X[2], X[0])); MM.quad('tetto', *(X if n[1] > 0 else X[::-1]), C); MM.quad('legno', *[(p_[0], p_[1]-.035, p_[2]) for p_ in (X[::-1] if n[1] > 0 else X)], LE)
            MM.tri(mat, F(-w, y+hh, 0), F(w, y+hh, 0), F(0, y+hh+.38, 0), col); abb.append((MM, pianta(F, -w-.2, w+.2, -dep-.6, .3)))
    MM = vero; t = g(); y = gronda+pend*mezzo
    if fitta and largo > 5.6 and t < .10:                            # terrazzo con parapetto e pergola
        F = telaio((c[0], 0, c[1]), a, q); W, D = min(lung*.55, 2.6), min(mezzo*.6, 1.9); y0 = y-.15; MM.box(mat, F, -W, W, y0-1.6, y0, -D, D, col); MM.box('mattone', F, -W, W, y0, y0+.03, -D, D, (.9, .74, .62)); occ.append(pianta(F, -W-.3, W+.3, -D-.3, D+.3))
        for b in (-D, D): MM.box(mat, F, -W, W, y0, y0+.9, b-.11, b+.11, col); MM.box('pietra', F, -W-.05, W+.05, y0+.9, y0+.98, b-.16, b+.16, AR)
        for b in (-W, W): MM.box(mat, F, b-.11, b+.11, y0, y0+.9, -D, D, col); MM.box('pietra', F, b-.16, b+.16, y0+.9, y0+.98, -D, D, AR)
        for i in (-1, 0, 1):
            for b in (-1, 1): MM.box('legno', F, i*W*.85-.05, i*W*.85+.05, y0, y0+2.45, b*D*.82-.05, b*D*.82+.05, LE)
            MM.box('legno', F, i*W*.85-.05, i*W*.85+.05, y0+2.45, y0+2.55, -D-.2, D+.2, LE)
        for i in range(5): z_ = D*(-.8+.4*i); g(), R.uniform(0, .1), R.uniform(.1, .55); MM.box('legno', F, -W, W, y0+2.55, y0+2.60, z_-.025, z_+.025, LE)
        TERRAZZI.append((*F(0, y0, 0), float(a[0]), float(a[1]), float(q[0]), float(q[1]), float(W), float(D)))       # la vite vera la mette verde/semina.py
        for i in range(R.randint(2, 5)): p = F(R.uniform(-W+.4, W-.4), y0, R.choice((-1, 1))*(D-.35)); VASI.append([float(v) for v in p])
    elif t < .19 and largo > 5:                                       # altana loggiata
        F = telaio((c[0], 0, c[1]), a, q); w, d = R.uniform(1.3, 1.9), R.uniform(1.1, 1.5); y1 = y+.35; MM.box(mat, F, -w, w, y-1.6, y1, -d, d, col); H = 1.95; occ.append(pianta(F, -w-.35, w+.35, -d-.35, d+.35))
        for i in (-1, 1):
            for j in (-1, 1): MM.box('pietra' if g() < .3 else mat, F, i*w-.16*(i > 0)-.0, i*w+.16*(i < 0), y1, y1+H, j*d-.16*(j > 0), j*d+.16*(j < 0), col)
            MM.box('legno', F, -w, w, y1+H, y1+H+.14, i*d-.09, i*d+.09, LE); MM.box('legno', F, -w, w, y1+.80, y1+.88, i*d-.04, i*d+.04, LE)
            for b in np.arange(-w+.35, w-.2, .35): MM.box('legno', F, b-.02, b+.02, y1, y1+.8, i*d-.02, i*d+.02, LE)
        P = [F(e*(w), 0, f*(d))[::2] for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; ar = sum(P[i][0]*P[(i+1) % 4][1]-P[(i+1) % 4][0]*P[i][1] for i in range(4)); tetto_falde(MM, P if ar > 0 else P[::-1], a, y1+H+.1, .38, col=(.92, .9, .87), sporto=.3)
    elif t < .25:                                                    # colombaia
        x = R.uniform(-.5, .5)*lung; p = c+a*x; F = telaio((p[0], 0, p[1]), a, q); w = R.uniform(.7, .95); MM.box(mat, F, -w, w, y-1.2, y+1.5, -w, w, col); occ.append(pianta(F, -w-.25, w+.25, -w-.25, w+.25)); MM.box('pietra', F, -w-.1, w+.1, y+.75, y+.83, -w-.1, w+.1, AR)
        for i in (-.4, 0, .4): MM.box('buio', F, i*w-.08, i*w+.08, y+.95, y+1.2, w-.05, w+.008, (1, 1, 1)); MM.box('buio', F, i*w-.08, i*w+.08, y+.95, y+1.2, -w-.008, -w+.05, (1, 1, 1))
        ap = F(0, y+2.3, 0); B = [F(e*(w+.2), y+1.48, f*(w+.2)) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4):
            X = [B[i], B[(i+1) % 4], ap]; n = np.cross(np.subtract(X[1], X[0]), np.subtract(X[2], X[0])); MM.tri('tetto', *(X if n[1] > 0 else X[::-1]), (.9, .88, .85))
    for r, z in abb:
        if not any(z.intersects(o) for o in occ): r.posa(vero); occ.append(z)
    if tipo == 'capanna':                                             # sfiati, lastre rialzate per la luce, sassi contro il vento
        for i in range(R.choice((0, 1, 1, 2, 3))):
            x, v = R.uniform(-.75, .75)*lung, R.uniform(-.75, .75)*mezzo; p = c+a*x+q*(geo[3]+v); yy = h(*p)+.10; F = telaio((p[0], 0, p[1]), a, q); k = g(); z = pianta(F, -.4, .4 if k < .6 else 2.3, -.35, .35); MM = Rinvio() if any(z.intersects(o) for o in occ) else vero
            if k < .35: MM.box(mat, F, -.17, .17, yy-.3, yy+R.uniform(.4, .8), -.17, .17, col); MM.box('tetto', F, -.26, .26, yy+.8, yy+.85, -.26, .26, AR, fondo=True)
            elif k < .6: MM.box('legno', F, -.32, .32, yy-.1, yy+.16, -.28, .28, LE); MM.box('buio', F, -.25, .25, yy+.16, yy+.165, -.21, .21, (1, 1, 1))
            else:
                for j in range(R.randint(2, 5)): MM.box('pietra', F, j*.42, j*.42+R.uniform(.14, .26), yy-.05, yy+R.uniform(.08, .16), -.1, .1, (.8, .78, .72))
            if MM is vero and k < .6: occ.append(z)
    return occ
