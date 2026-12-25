"""Chiese e magazzini che mancavano nella citta' del 1525. Documentati esistenza e posto, alzati ipotetici, per analogia con le altre chiese:
- S. Agostino alla Quarda col convento (dal 1343): posto e giacitura dalla pianta di Besio (Atti SSSP n.s. IV, p. 143), campanile a cuspide in Lamberti (H);
- S. Andrea, che dava il nome al quartiere del Mare: facciata sulla via, abside a levante (Besio, F);
- S. Erasmo (1419) e S. Nicolo' al Molo, abbattute per la fortezza: S. Erasmo verso il faro, come in Lamberti (Y) e Besio (T6); il posto di S. Nicolo' nel borgo e' plausibile;
- pochi magazzini staccati fra il borgo e il faro (Besio, Lamberti)."""
import math
import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
from maglia import *

PI = (1.0, .97, .91); MA = (.96, .94, .90); MU = (.98, .95, .90)
px = lambda x, z: (2*x+420, 2*z+1570)           # dai metri alla pianta
vers = lambda x, z: (x/math.hypot(x, z), z/math.hypot(x, z))
AGO = dict(o=(189.0, -592.4), u=vers(-.737, -.675), L=29.0, w=13.6, alt=12.5, camp=(23.6, 9.6, 5.0, 23, 9.5))
CON = dict(a0=36.0, b0=-7.5, a=27.0, b=20.0)        # convento, nel riferimento della chiesa: dietro l'abside
AND = dict(o=(83.9, -529.9), u=vers(.973, .23), L=19.5, w=9.6, alt=9.6, camp=(15.6, -7.1, 4.2, 18, 7.5))
ERA = dict(o=(429.0, -257.2), u=vers(1, .03), L=13.5, w=7.6, alt=6.6)
NIC = dict(o=(300.0, -266.3), u=vers(.02, 1), L=11.4, w=6.4, alt=6.2)
MAG = [((403.5, -262.5), (1, .02), 13.0, 8.0, 6.4), ((411.0, -243.5), (1, -.32), 11.5, 7.5, 5.8), ((461.0, -262.0), (1, .05), 10.5, 7.0, 6.0)]
F2 = lambda q: telaio((q['o'][0], 0, q['o'][1]), q['u'])
def rett(F, a0, a1, b0, b1): return Polygon([F(a, 0, b)[::2] for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))])

def impronte():
    """piante degli edifici, senza margine"""
    out = []
    for q in (AGO, AND):
        F = F2(q); w = q['w']/2; a, b, l = q['camp'][:3]; out += [rett(F, 0, q['L'], -w, w), rett(F, q['L'], q['L']+w*.6, -w*.6, w*.6), rett(F, a-l/2, a+l/2, b-l/2, b+l/2)]
    F = F2(AGO); out.append(rett(F, CON['a0'], CON['a0']+CON['a'], CON['b0'], CON['b0']+CON['b']))
    out += [rett(F2(ERA), 0, ERA['L']+3, -ERA['w']/2, ERA['w']/2), rett(F2(NIC), 0, NIC['L'], -NIC['w']/2, NIC['w']/2)]
    out += [rett(telaio((c[0], 0, c[1]), d), -a/2, a/2, -b/2, b/2) for c, d, a, b, h in MAG]
    return out
def sagrati():
    """gli slarghi davanti alle facciate: terra battuta, senza case"""
    return [rett(F2(AGO), -5.2, .5, -6.8, 6.8), rett(F2(AND), -2.2, .5, -4.8, 4.8), rett(F2(ERA), -7, 0, -5.5, 5.5), rett(F2(NIC), -4, 0, -4.5, 4.5)]
def aree(): return unary_union([p.buffer(1.1, join_style=2) for p in impronte()]+sagrati())

def gradini(m, F, T, g, w):
    """gradinata davanti alla porta, dal piano della chiesa al suolo"""
    gr = min(float(T(*F(-2.4, 0, b)[::2])) for b in (-w, 0, w)); k = max(1, math.ceil((g-gr)/.17)); al = (g-gr)/k
    for i in range(k): y = g-i*al; m.box('pietra', F, -(.7+.30*i), 0, gr-1.2, y-(.004 if i else 0), -w-.30*i, w+.30*i, (.88, .87, .84))

def cappella(m, T, mon, q, mat, col, facc, colf, abside=True):
    """aula unica: facciata a capanna con porta e occhio, tetto d'ardesia, campanile a vela sul colmo della facciata"""
    F = F2(q); L, w, alt = q['L'], q['w']/2, q['alt']; u = q['u']; h_ = lambda aa: max(float(T(*F(a, 0, b)[::2])) for a in aa for b in (-w, w)); g = max(h_((0,))+.15, h_((0, L/2, L))-.35)
    mon.edificio(m, F, .5, L, -w, w, g, alt, mat, col, 1, 'a', pend=.55, passo=4.4, w=.62, hf=1.9, tipo='acuto', aperto=(1, 0, 1, 0), giu=3, sporto=.3)
    P = lambda b: F(0, 0, b)[::2]; y1, yc = g+alt+.30, g+alt+.55+w*.55; W = w+.12
    ap = [dict(s0=W-.78, s1=W+.78, y0=g-.1, ys=g+2.25, tipo='acuto', prof=.45, fondo='porta', mostra='marmo', col_mostra=MA, n=10)]
    su = [dict(s0=W-.42, s1=W+.42, y0=g+alt*.62, ys=g+alt*.62+.75, tipo='acuto', prof=.35, fondo='tela')]
    muro(m, P(-W), P(W), g-2.5, [(g-2.5, g+alt*.56, facc, colf, ap), (g+alt*.56, y1, facc, colf, su)], [(0, y1), (W, yc), (2*W, y1)], facc, colf, tuple(-np.array(u)))
    N = lambda b: (F(0, 0, b)[0]-F(0, 0, 0)[0], F(0, 0, b)[2]-F(0, 0, 0)[2])
    for s in (-1, 1):       # i fianchi della facciata e la sua copertina di pietra
        A, B = F(0, 0, s*W)[::2], F(.6, 0, s*W)[::2]; muro(m, A, B, g-2.5, [(g-2.5, y1, facc, colf, [])], [], facc, colf, N(s))
        K = [F(-.12, y1+.02, s*(W+.10)), F(.68, y1+.02, s*(W+.10)), F(.68, yc+.05, 0), F(-.12, yc+.05, 0)]; mon.verso(m, 'pietra', K, (0, 1, 0), PI); D = [(p[0], p[1]+.13, p[2]) for p in K]; mon.verso(m, 'pietra', D, (0, 1, 0), PI)
        for i, j, n in ((0, 3, (-u[0], 0, -u[1])), (1, 2, (u[0], 0, u[1])), (0, 1, (N(s)[0], 0, N(s)[1]))): mon.verso(m, 'pietra', [K[i], K[j], D[j], D[i]], n, PI)
    y = yc-.25; B = lambda *a, c=colf, t='pietra', f=False: m.box(t, F, *a, c, fondo=f)          # campanile a vela
    for s in (-1, 1): B(.02, .58, y, y+1.75, *sorted((s*.38, s*.80)))
    B(.02, .58, y+1.75, y+2.10, -.80, .80); B(.02, .58, y, y+.42, -.38, .38); [mon.verso(m, 'tetto', [F(-.12, y+2.08, s*.98), F(.72, y+2.08, s*.98), F(.72, y+2.55, 0), F(-.12, y+2.55, 0)], (0, 1, 0), (.9, .9, .9)) for s in (-1, 1)]
    for a, n in ((.0, -1), (.60, 1)): mon.verso(m, 'pietra', [F(a, y+2.10, -.8), F(a, y+2.10, .8), F(a, y+2.50, .04), F(a, y+2.50, -.04)], (n*u[0], 0, n*u[1]), colf)
    c = F(.30, 0, 0); B(.26, .34, y+1.60, y+1.68, -.40, .40, c=(.5, .4, .3), t='legno', f=True); m.tornito('ferro', (c[0], c[2]), [(.27, y+.98), (.24, y+1.06), (.17, y+1.22), (.15, y+1.42), (.05, y+1.56), (0, y+1.62)], 10, (.62, .52, .34))
    m.box('ferro', F, .28, .32, y+2.5, y+3.25, -.02, .02); m.box('ferro', F, .28, .32, y+2.95, y+2.99, -.2, .2)
    if abside: mon.abside_tonda(m, F, g, L, w*.72, alt*.94, mat, col)
    gradini(m, F, T, g, 1.15); return g

def agostino(m, T, mon):
    F = F2(AGO); A = np.array(AGO['o']); B = A+np.array(AGO['u'])*AGO['L']; g = float(T(*F(-1, 0, 0)[::2]))+1.05
    mon.chiesa(m, px(*A), px(*B), AGO['w'], AGO['alt'], AGO['camp'], quota=g); gradini(m, F, T, g, 1.9)
    # il convento, su un terrazzo: il chiostro sta alla quota piu' alta del terreno che copre, verso valle le ali poggiano su un basamento di pietra a contrafforti
    a0, b0, a, b = (CON[k] for k in ('a0', 'b0', 'a', 'b')); d = 6.0; f = max(float(T(*F(a0+x, 0, b0+z)[::2])) for x in np.linspace(d, a-d, 9) for z in np.linspace(d, b-d, 6))+.14
    o = F(a0, 0, b0); mon.convento(m, px(o[0], o[2]), AGO['u'], a, b, 7.2, (.98, .90, .76), quota=f, giu=11, zoc='muratura')
    m.box('selciato', F, a0+d-.05, a0+a-d+.05, f-5, f+.03, b0+d-.05, b0+b-d+.05, (.86, .82, .74))
    c = F(a0+a/2, 0, b0+b/2); m.tornito('marmo', (c[0], c[2]), [(1.05, f), (1.05, f+.16), (.84, f+.18), (.80, f+.82), (.92, f+.90), (.92, f+1.0), (.66, f+1.0), (.64, f+.3), (0, f+.3)], 16, (.88, .86, .82))
    def contrafforti(p0, p1, n):
        """speroni a scarpa dove il basamento sporge piu' di un metro e mezzo dal suolo"""
        L = math.dist(p0, p1); k = max(2, round(L/5.2))
        for i in range(k+1):
            t = min(max(i/k, .5/L), 1-.5/L); q = (p0[0]+(p1[0]-p0[0])*t, p0[1]+(p1[1]-p0[1])*t); s = F(q[0]+n[0]*1.0, 0, q[1]+n[1]*1.0); y = float(T(s[0], s[2])); h = f-.35-y
            if h < 1.5: continue
            v = (p1[0]-p0[0])/L, (p1[1]-p0[1])/L; Q = lambda e, r, y: F(q[0]+v[0]*e+n[0]*r, y, q[1]+v[1]*e+n[1]*r); r0 = min(1.5, .35+h*.22); nn = lambda x: tuple(np.subtract(F(x[0], 0, x[1]), F(0, 0, 0)))
            mon.verso(m, 'muratura', [Q(-.42, r0, y-1), Q(.42, r0, y-1), Q(.42, .12, f-.35), Q(-.42, .12, f-.35)], np.add(nn(n), (0, .3, 0)), MU); mon.verso(m, 'pietra', [Q(-.42, .12, f-.35), Q(.42, .12, f-.35), Q(.42, 0, f-.2), Q(-.42, 0, f-.2)], (0, 1, 0), PI)
            for e in (-.42, .42): mon.verso(m, 'muratura', [Q(e, 0, y-1), Q(e, r0, y-1), Q(e, .12, f-.35), Q(e, 0, f-.2)], np.multiply(nn(v), 1 if e > 0 else -1), MU)
    a1, b1 = a0+a, b0+b; contrafforti((a0, b0), (a0, b1), (-1, 0)); contrafforti((a0, b0), (a1, b0), (0, -1))

def costruisci(m, T, mon):
    st = mon.R.getstate(); mon.R.seed(1343)
    agostino(m, T, mon)
    A = np.array(AND['o']); B = A+np.array(AND['u'])*AND['L']; F = F2(AND); g = max(float(T(*F(a, 0, b)[::2])) for a in (0, 3) for b in (-4, 0, 4))+.15
    mon.chiesa(m, px(*A), px(*B), AND['w'], AND['alt'], AND['camp'], mat='mattone', col=(1, .95, .9), quota=g); gradini(m, F, T, g, 1.6)
    cappella(m, T, mon, ERA, 'muratura', MU, 'pietra', PI); cappella(m, T, mon, NIC, 'intonaco', (1, .92, .78), 'intonaco', (1, .95, .84), abside=False)
    for i, (c, d, a, b, h) in enumerate(MAG): mon.blocco(m, px(*c), d, a, b, h, 'muratura' if i != 1 else 'intonaco2', MU if i != 1 else (1, .9, .76), 2, portico=[0, 2] if i != 1 else [2], passo=3.0, w=.7, hf=.9, tipo='retto')
    mon.R.setstate(st)
