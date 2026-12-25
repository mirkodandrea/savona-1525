"""S. Domenico il Vecchio, dei Predicatori: preso il luogo nel 1288, chiesa del 1306, abbattuta dal 1544 per la fortezza.
Pianta dagli scavi (Istituto Internazionale di Studi Liguri) e tavole di G.B.M. Venturino, "Una chiesa dimenticata", 2015:
48,5 x 18 m, testata piatta a tre cappelle, cinque cappelle gentilizie a destra, chiostro a destra, intonaco bianco fuori con cordolo di pietra a 70 cm.
Ipotesi dello stesso studio: gronda a 11 m, colmo a 14,2, rosone, finestre, campanile a fasce sulla cappella destra (schizzo dell'Abate), gronda a 23 m e cuspide.
La posizione esatta e' adattata alla pianta della scena: chiesa accanto alla via in salita, facciata verso la strada di fondovalle."""
import math, random
import numpy as np
from maglia import *
U = np.array([.71368, .70047]); V = np.array([-U[1], U[0]]); C0 = np.array([-33., -159.])+U*1.5+V*5.6   # centro della facciata, verso il coro
G, GC = 14.0, 15.6                         # pavimento della chiesa e del chiostro
L, W, H, HC = 48.5, 9.0, 11.0, 14.2
CH = (10., 38., 16.4, 52.4)                # chiostro: a0, a1, b0, b1
CALCE = (.97, .935, .86)

def locale(X, Z): return (X-C0[0])*U[0]+(Z-C0[1])*U[1], (X-C0[0])*V[0]+(Z-C0[1])*V[1]
def rett(a0, a1, b0, b1): return [tuple(C0+U*a+V*b) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]
IMPRONTA = [rett(-3.2, L+1, -W-.6, W+.6), rett(-.3, 36, W, 16.8), rett(CH[0]-1, CH[1]+1, CH[2]-1, CH[3]+1)]

def terreno(X, Z, out):
    """piano del chiostro, raccordato attorno (il pendio sale verso il castello)"""
    a, b = locale(X, Z); d = np.hypot(np.maximum(np.maximum(CH[0]-a, a-CH[1]), 0), np.maximum(np.maximum(CH[2]-b, b-CH[3]), 0)); k = np.maximum(d-.8, 0)
    return np.where(d < 14, np.clip(out, GC-.12-k*.45, GC-.12+k*.45), out)

def costruisci(m, T, mon):
    BI, PI, MA = mon.BI, mon.PI, mon.MA; F = telaio((C0[0], 0, C0[1]), U); g = G; P = lambda a, b: F(a, 0, b)[::2]; O = np.array(F(0, 0, 0))
    n = lambda a, b: tuple(np.array(P(a, b))-np.array(P(0, 0)))
    def faccia(mat, Q, verso, col=(1, 1, 1)):          # orienta il poligono secondo la normale voluta (a, y, b)
        d = np.array(F(verso[0], verso[1], verso[2]))-O; nv = np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0])); Q = Q if np.dot(nv, d) > 0 else Q[::-1]
        (m.quad if len(Q) == 4 else m.tri)(mat, *Q, col)
    fin = lambda x, w, y0, ys, mt='mattone', cm=(.95, .80, .72): dict(s0=x-w/2, s1=x+w/2, y0=y0, ys=ys, tipo='acuto', prof=.45, fondo='vetrata', n=12, mostra=mt, col_mostra=cm)
    def fasce(giu, su, ap): return [(g-giu, g+.68, 'pietra', PI, []), (g+.68, su, 'calcina', CALCE, ap)]
    def cordolo(a0, a1, b0, b1): m.box('ardesia' if False else 'pietra', F, a0, a1, g+.66, g+.81, b0, b1, (.86, .85, .82))
    ys_ = float(T(*P(32.7, -W-.8)))+.12               # soglia della porta laterale, alla quota della via
    # fianchi: finestre alte sotto la gronda, lesene, cordolo; la porta di sinistra da' sulla via in salita
    for s in (-1, 1):
        ap = [fin(x, .85, g+7.75, g+9.1) for x in (4.2, 12.2, 20.4, 28.6, 36.8)]; a1 = L if s < 0 else L-5.7
        if s < 0: ap.append(dict(s0=32.0, s1=33.4, y0=ys_, ys=ys_+2.1, tipo='acuto', prof=.5, fondo='porta', n=10, mostra='pietra', col_mostra=PI))
        muro(m, P(0, s*W), P(a1, s*W), g-7, fasce(7, g+H, ap), [], 'calcina', CALCE, n(0, s))
        for x in (.45, 8.2, 16.3, 24.5, 32.7 if s > 0 else 34.6, 40.9): m.box('calcina', F, x-.42, x+.42, g+.8, g+H-.1, *sorted((s*W, s*(W+.13))), CALCE)
        cordolo(-.12, a1, *sorted((s*(W-.05), s*(W+.12))))
    def ghiera(pos, verso, c, w, y0, ys, l, sp=.07, toni=(('mattone', (.95, .80, .72)),)):     # cornice a sesto acuto a conci alterni, con stipiti
        A, B = arco(c-w/2, c+w/2, ys, 'acuto', 12), arco(c-w/2-l, c+w/2+l, ys, 'acuto', 12); h = max(1, round((ys-y0)/.34)); lati = [((c-w/2, y0+(ys-y0)*i/h), (c-w/2-l, y0+(ys-y0)*i/h)) for i in range(h)]
        J = lati+list(zip(A, B))+[((c+w/2, a[1]), (c+w/2+l, a[1])) for a, _ in lati[::-1]]; o = np.array(pos(0, 0, 1))-np.array(pos(0, 0, 0))
        for i, ((a, b), (a2, b2)) in enumerate(zip(J, J[1:])):
            mt, cc = toni[i % len(toni)]; faccia(mt, [pos(*a, sp), pos(*a2, sp), pos(*b2, sp), pos(*b, sp)], verso, cc)
            for x, y in ((a, a2), (b, b2)):          # spessore: verso il vano e verso l'esterno
                Q = [pos(*x, 0), pos(*y, 0), pos(*y, sp), pos(*x, sp)]; m.quad(mt, *Q, cc); m.quad(mt, *Q[::-1], cc)
    for s in (-1, 1):
        for x in (4.2, 12.2, 20.4, 28.6, 36.8): ghiera(lambda a, y, d, s=s: F(a, y, s*(W+d)), (0, 0, s), x, .85, g+7.75, g+9.1, .24)
    BN = (('pietra', (.52, .52, .55)), ('marmo', MA))
    ghiera(lambda b, y, d: F(-d, y, b), (-1, 0, 0), 0, 2.1, g, g+2.7, .42, .10, (('marmo', MA), ('marmo', (.90, .88, .84))))
    for b, w, y0, ys in ((-6.0, 1.75, g+4.7, g+7.1), (0, 2.1, g+4.9, g+7.5)): ghiera(lambda b_, y, d: F(L+d, y, b_), (1, 0, 0), b, w, y0, ys, .34, .06, BN)
    ghiera(lambda b_, y, d: F(L+.1+d, y, b_), (1, 0, 0), W-2.85, 1.75, g+4.7, g+7.1, .34, .06, BN)
    ghiera(lambda a, y, d: F(a, y, -W-d), (0, 0, -1), 32.7, 1.4, ys_, ys_+2.1, .28, .06, (('pietra', PI),))
    # tetto unico a capanna, in lastre, su tutta la larghezza
    kp = (HC-H)/W; sp, a0, a1 = .55, -.35, L+.3
    for s in (-1, 1):
        y = g+H-kp*sp; b = s*(W+sp)
        faccia('tetto', [F(a0, y, b), F(a1, y, b), F(a1, g+HC, 0), F(a0, g+HC, 0)], (0, 1, 0))
        faccia('legno', [F(a0, y-.16, b), F(a1, y-.16, b), F(a1, y, b), F(a0, y, b)], (0, 0, s), (.5, .38, .28)); faccia('legno', [F(a0, y-.16, b), F(a1, y-.16, b), F(a1, g+H-.14, s*W), F(a0, g+H-.14, s*W)], (0, -1, 0), (.45, .34, .25))
        for a, v in ((a0, -1), (a1, 1)): faccia('legno', [F(a, y-.16, b), F(a, y, b), F(a, g+HC, 0), F(a, g+HC-.18, 0)], (v, 0, 0), (.45, .34, .25))
        for i in range(int((a1-a0)/.62)):               # mensole della gronda
            x = a0+.4+.62*i
            if s < 0 or x < L-6: m.box('legno', F, x-.05, x+.05, y-.10, y+.02, *sorted((s*W, s*(W+sp-.05))), (.42, .32, .24))
    for i in range(int((a1-a0)/.5)): m.box('mattone', F, a0+.5*i, a0+.5*i+.47, g+HC-.05, g+HC+.08+.015*(i % 3), -.15, .15, (1, .86, .76), fondo=False)
    # facciata: portale archiacuto con tettoia, rosone di quattro metri
    base = g+5.2; gab = lambda b: g+H+kp*(W-abs(b))-.03
    porta = [dict(s0=W-1.05, s1=W+1.05, y0=g, ys=g+2.7, tipo='acuto', prof=.8, fondo='porta', mostra='marmo', col_mostra=MA, n=16)]
    muro(m, P(0, -W), P(0, W), g-4, fasce(4, base, porta), [], 'calcina', CALCE, n(-1, 0))
    R, yr, K = 2.0, g+8.15, 48; an = lambda b, y: math.atan2(y-yr, b) % (2*math.pi)
    ang = sorted([2*math.pi*i/K for i in range(K+1)]+[an(b, y) for b in (-W, W) for y in (base, g+H-.03)])
    def bordo(t):
        c, s_ = math.cos(t), math.sin(t); best = 99
        if abs(c) > 1e-6: best = W/abs(c)
        if s_ < 0: best = min(best, (yr-base)/-s_)
        den = s_+kp*abs(c)
        if den > 1e-6: best = min(best, (g+HC-.03-yr)/den)
        return best
    for t0, t1 in zip(ang, ang[1:]):
        if t1-t0 < 1e-6: continue
        q = lambda t, r, a=0: F(a, yr+r*math.sin(t), r*math.cos(t)); fr = (-1, 0, 0)
        faccia('calcina', [q(t0, R), q(t1, R), q(t1, bordo(t1)), q(t0, bordo(t0))], fr, CALCE)
        for ra, rb, aa, ab, cc in ((R+.22, R-.02, -.09, -.09, MA), (R-.02, R-.34, -.09, .30, (.92, .90, .86))): faccia('marmo', [q(t0, rb, ab), q(t1, rb, ab), q(t1, ra, aa), q(t0, ra, aa)], fr, cc)
        faccia('marmo', [q(t0, R+.22, -.09), q(t1, R+.22, -.09), q(t1, R+.22, 0), q(t0, R+.22, 0)], (0, math.sin((t0+t1)/2), math.cos((t0+t1)/2)), MA); faccia('vetrata', [q(t0, R-.30, .32), q(t1, R-.30, .32), F(.32, yr, 0)], fr)
    import sangiacomo as sg
    for i in range(16):
        t = 2*math.pi*i/16; c, s_ = math.cos(t), math.sin(t); sg.asta(m, F(.22, yr+.42*s_, .42*c), F(.22, yr+1.42*s_, 1.42*c), .045, MA)
        t2 = t+math.pi/8; p0 = F(.22, yr+1.42*s_, 1.42*c); pm = F(.22, yr+1.70*math.sin((t+t2)/2), 1.70*math.cos((t+t2)/2)); p1 = F(.22, yr+1.42*math.sin(t2), 1.42*math.cos(t2)); sg.asta(m, p0, pm, .04, MA, 5); sg.asta(m, pm, p1, .04, MA, 5)
        sg.asta(m, F(.22, yr+.42*s_, .42*c), F(.22, yr+.42*math.sin(t2), .42*math.cos(t2)), .05, MA, 5)
    for b in (-W+.42, -3.6, 3.6, W-.42): m.box('calcina', F, -.13, 0, g+.8, gab(abs(b)+.4)-.25, b-.42, b+.42, CALCE)
    for s in (-1, 1): cordolo(-.12, .05, *sorted((s*1.75, s*(W+.12))))
    y = g+5.0; faccia('tetto', [F(-1.55, y-.05, -1.9), F(-1.55, y-.05, 1.9), F(-.02, y+.75, 1.9), F(-.02, y+.75, -1.9)], (0, 1, 0)); faccia('legno', [F(-1.55, y-.13, -1.9), F(-1.55, y-.13, 1.9), F(-.02, y+.67, 1.9), F(-.02, y+.67, -1.9)], (0, -1, 0), (.5, .38, .28)); faccia('legno', [F(-1.55, y-.13, -1.9), F(-1.55, y-.13, 1.9), F(-1.55, y-.05, 1.9), F(-1.55, y-.05, -1.9)], (-1, 0, 0), (.45, .34, .25))
    for b in (-1.7, 1.7): m.box('legno', F, -1.4, 0, y-.18, y-.05, b-.06, b+.06, (.45, .34, .25)); sg.asta(m, F(-1.2, y-.12, b), F(0, y-1.15, b), .06, (.45, .34, .25)) if False else m.box('legno', F, -.12, 0, y-1.2, y-.1, b-.06, b+.06, (.45, .34, .25))
    # gradinata davanti al portale
    gr = min(float(T(*P(-2.6, b))) for b in (-3, 0, 3)); k = max(1, math.ceil((g-gr)/.17)); al = (g-gr)/k
    for i in range(k): y = g-i*al; e = .5+.30*i; m.box('pietra', F, -e, 0, gr-1.5, y-(.0 if i else .004), -1.9-.30*i, 1.9+.30*i, (.88, .87, .84))
    # testata piatta: tre ogive, una per cappella; quella di destra sta nella base del campanile
    ca = W-2.85; bt = ca-2.95
    rear = [fin(W-6.0, 1.75, g+4.7, g+7.1, 'pietra', (.62, .62, .64)), fin(W, 2.1, g+4.9, g+7.5, 'pietra', (.62, .62, .64))]
    muro(m, P(L, -W), P(L, bt), g-7, fasce(7, g+H, rear), [(0, g+H-.03), (W, g+HC-.03), (W+bt, gab(bt))], 'calcina', CALCE, n(1, 0))
    for b in (-W+.42, -3.0, 2.75): m.box('calcina', F, L, L+.13, g+.8, gab(abs(b)+.4)-.3, b-.42, b+.42, CALCE)
    # campanile a fasce sulla cappella destra: base, poi la torre con cornici, monofora e cella
    l = 5.9; a_ = L-l+.1; b_ = ca+l/2
    ft = lambda ap: [(g-7, g+.7, 'pietra', PI, []), (g+.7, g+9.52, 'strisce', BI, ap)]
    muro(m, P(L+.1, bt), P(L+.1, b_), g-7, ft([fin(l/2, 1.75, g+4.7, g+7.1, 'pietra', (.62, .62, .64))]), [], 'strisce', BI, n(1, 0)); muro(m, P(a_, b_), P(L+.1, b_), g-7, ft([]), [], 'strisce', BI, n(0, 1))
    muro(m, P(a_, W-.1), P(a_, b_), g-7, ft([]), [], 'strisce', BI, n(-1, 0)); muro(m, P(L, bt), P(L+.1, bt), g-7, ft([]), [], 'strisce', BI, n(0, -1))
    c = F(L+.1-l/2, 0, ca); _, yc_ = mon.torre_quadra(m, T, c[0], c[2], l, 12.0, random.Random(1306), 'strisce', BI, 'pietra', PI, ang=math.atan2(U[1], U[0]), tetto=12.5, zoccolo=-.123, y0=g+11.0)      # le fasce cominciano dove finisce la base: due muri sullo stesso piano sfarfallano
    for a_ in (-1, 1):                                    # cuspide alta con quattro pinnacoli, come nella tarsia del 1504
        for b_ in (-1, 1): p_ = F(L+.1-l/2+a_*(l/2+.12), 0, ca+b_*(l/2+.12)); m.tornito('pietra', (p_[0], p_[2]), [(.42, yc_+.55), (.42, yc_+1.5), (.5, yc_+1.55), (.5, yc_+1.7), (.36, yc_+1.75), (.04, yc_+4.1), (0, yc_+4.15)], 4, PI)
    TF = telaio((c[0], 0, c[2]), U)
    for y in (11.5, 17.2, 22.75): m.box('marmo', TF, -l/2-.14, l/2+.14, g+y, g+y+.20, -l/2-.14, l/2+.14, MA)
    for i in (-1, 1):
        for j in (-1, 1): q = F(L+.1-l/2+i*(l/2-.25), 0, ca+j*(l/2-.25)); m.tornito('pietra', (q[0], q[2]), [(.30, g+22.9), (.30, g+24.0), (.36, g+24.05), (0, g+26.2)], 6, (.7, .7, .72))
    m.tornito('ferro', (c[0], c[2]), [(.05, g+30.2), (.05, g+32.2)], 5); m.box('ferro', TF, -.5, .5, g+31.4, g+31.48, -.04, .04)
    # cinque cappelle gentilizie a destra, sotto un tetto a una falda
    b1, ac, y0, y1 = 16.2, 35.2, g+4.9, g+7.0
    muro(m, P(.35, b1), P(ac, b1), g-7, fasce(7, y0, [dict(fin(x, .6, g+2.6, g+3.6), n=8) for x in (4.0,)]), [], 'calcina', CALCE, n(0, 1))
    for a, s in ((.35, -1), (ac, 1)): muro(m, P(a, W), P(a, b1), g-7, fasce(7, g+4.0, []), [(0, y1), (b1-W, y0)], 'calcina', CALCE, n(s, 0))
    kk = (y1-y0)/(b1-W); yb = y0-kk*.4; Q = lambda d: [F(.05, yb+d, b1+.4), F(ac+.3, yb+d, b1+.4), F(ac+.3, y1+d, W), F(.05, y1+d, W)]
    faccia('tetto', Q(.03), (0, 1, 0)); faccia('legno', Q(-.12), (0, -1, 0), (.45, .34, .25)); faccia('legno', [F(.05, yb-.12, b1+.4), F(ac+.3, yb-.12, b1+.4), F(ac+.3, yb+.03, b1+.4), F(.05, yb+.03, b1+.4)], (0, 0, 1), (.5, .38, .28))
    for a, s in ((.05, -1), (ac+.3, 1)): faccia('legno', [F(a, yb-.12, b1+.4), F(a, yb+.03, b1+.4), F(a, y1+.03, W), F(a, y1-.12, W)], (s, 0, 0), (.5, .38, .28))
    # chiostro con pozzo e quattro ali porticate (posizione dagli scavi, alzati ipotetici)
    a0, a1, b0, b1 = CH; d = 5.6; E = lambda *q, **k: mon.edificio(m, F, *q, GC, k.pop('h', 7.4), 'calcina', k.pop('col'), 2, k.pop('v'), giu=7, passo=3.2, w=.85, hf=1.35, **k)
    E(a0, a1, b0+.35, b0+d, h=5.9, col=(1, .96, .88), v='a', portico=[2]); E(a0, a1, b1-d, b1, col=(1, .95, .86), v='a', portico=[0]); E(a0, a0+d, b0+d, b1-d, h=7.1, col=(1, .97, .90), v='b', portico=[1]); E(a1-d, a1, b0+d, b1-d, h=7.1, col=(1, .95, .87), v='b', portico=[3])
    z = F((a0+a1)/2, 0, (b0+b1)/2); m.tornito('marmo', (z[0], z[2]), [(1.15, GC-.3), (1.15, GC+.14), (.92, GC+.16), (.86, GC+.80), (.98, GC+.88), (.98, GC+.98), (.72, GC+.98), (.70, GC+.3), (0, GC+.3)], 18, (.88, .86, .82))
