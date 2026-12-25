"""Castello dello Sperone. Perimetro e torrione a nord-ovest dalla pianta delle cinte (Varaldo, fig. 5); una torre alta sopra un corpo basso
dalla veduta del 1507 (fig. 6) e dalla "turris magna" dell'atto di consegna del 1458 (SSSP XXX, 1959). Altezze, corte, alloggi e scala sono ipotesi."""
import math, random
import numpy as np
from shapely.geometry import Polygon, Point
from dati import *
from maglia import *
from torri import torre_quadra
import pozzi
PI = (1.0, .97, .91)
ANELLO = [(538, 108), (597, 72), (606, 135), (582, 133), (574.5, 139), (556, 142), (549.5, 129), (538, 108)]
TORRE, LT, HT, H = (543.5, 98), 9.6, 27.0, 10.0
PORTA = (565.3, 140.5)

def costruisci(m, T, MO):
    v = lambda p: np.array(M(p), float); G = lambda p: float(T(float(p[0]), float(p[1])))
    t = v(TORRE); k = LT/2-.3; q_t = [tuple(t+np.array(d)*k) for d in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    a, b = v(ANELLO[4]), v(ANELLO[5]); u = (b-a)/np.hypot(*(b-a)); n = np.array([u[1], -u[0]]); n = n if n[1] > 0 else -n; p = v(PORTA)
    q_p = [tuple(p+n*i*3+u*j*2.6) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    i0 = len(m.coperture); MO.cortina(m, ANELLO, H, 2.4, 'pietra', lato=-1, salti=[q_t, q_p], verde=.3); cime = m.coperture[i0:]
    _, yt_ = torre_quadra(m, T, *t, LT, HT, random.Random(1227), 'pietra', PI, zoccolo=.7); MO.bandiera(m, (t[0], yt_, t[1]), 8, 3.6)
    MO.porta(m, PORTA, tuple(n), w=5.8, alt=12.5, luce=2.6, prof=4.4, band=False, nome='Sperone')
    # lo sperone: massiccio a cuneo sullo spigolo verso il monte
    A = v(ANELLO[1]); d1, d2 = (x/np.hypot(*x) for x in (v(ANELLO[0])-A, v(ANELLO[2])-A)); bis = -(d1+d2)/np.hypot(*(d1+d2)); g = G(A)
    fuori = lambda d: (lambda w: w if w@bis > 0 else -w)(np.array([-d[1], d[0]]))*1.15
    punta, L, R = A+bis*5.2, A+d1*5.5+fuori(d1), A+d2*5.5+fuori(d2); cima = A+bis*1.1; P3 = lambda q, y: (float(q[0]), float(y), float(q[1]))
    for e in (L, R):
        f = [P3(e, g-2.5), P3(punta, g-2.5), P3(cima, g+7.2)]; nn = np.cross(np.subtract(f[1], f[0]), np.subtract(f[2], f[0])); m.tri('pietra', *(f if nn[0]*bis[0]+nn[2]*bis[1] > 0 else f[::-1]), PI)
    # alloggi addossati al muro di levante
    B0, B1 = v(ANELLO[1]), v(ANELLO[2]); ue = (B1-B0)/np.hypot(*(B1-B0)); dentro = np.array([-ue[1], ue[0]]); dentro = dentro if dentro[0] < 0 else -dentro
    o = B0+ue*9.5+dentro*1.25; F = telaio((o[0], 0, o[1]), ue, dentro); y = max(G(o+dentro*5+ue*s) for s in (0, 8, 16))-.6
    MO.edificio(m, F, 0, 16.5, 0, 5.2, y, 6.2, 'pietra', PI, 2, 'a', pend=.36, passo=3.3, w=.8, hf=1.1, tipo='retto', giu=4)
    # scala al cammino di ronda, contro il muro di ponente-monte
    C0, C1 = v(ANELLO[0]), v(ANELLO[1]); us = (C1-C0)/np.hypot(*(C1-C0)); ds = np.array([-us[1], us[0]]); ds = ds if ds[1] > 0 else -ds; fine = C0+us*24.5
    yt = min(cime, key=lambda c: Polygon(c[0]).distance(Point(*fine)))[1]; Fs = telaio((fine[0], 0, fine[1]), us, ds); rnd = random.Random(1238); kk = 0
    while kk < 70:      # si scende finche' non si tocca terra
        a1 = -kk*.29; h = yt-.19*kk; pt = np.array(Fs(a1, 0, 2.0))[[0, 2]]; gt = G(pt)
        if h < gt+.1: break
        c = rnd.uniform(.84, 1.0); m.box('pietra', Fs, a1-.29, a1, gt-1.2, h-.05, 1.1, 2.75, PI); m.box('pietra', Fs, a1-.31, a1+.005, h-.05, h, 1.1, 2.80, tuple(x*c for x in PI)); kk += 1
    c = v((572, 111)); pozzi.pozzo(m, (float(c[0]), float(c[1])), G(c), 1, (float(us[0]), float(us[1])))
    print('sperone: gradini', kk, 'quota corte', round(G(c), 1), 'cima torre', round(G(t)+HT, 1))
