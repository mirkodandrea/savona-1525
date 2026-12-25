"""Monumenti: cattedrale di S. Maria di Castello, complesso episcopale, castelli, mura, arsenale, chiese."""
import sys
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union
import interno, rifiniture as rf
from interno import CAL
import math, random, json, os
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from dati import *
from maglia import *
from torri import torre_quadra as _quadra, torre_quarda, corona_gotica

T = Terreno(); R = random.Random(887)
PI = (1.0, .97, .91); MA = (.96, .94, .90); BI = (1, 1, 1)

def edificio(m, F, a0, a1, b0, b1, y0, alt, mat, col, piani=2, asse='a', pend=.42, passo=3.2, w=.95, hf=1.7, tipo='tondo', portico=None, bifora=False, giu=2.0, zoccolo=None, aperto=(1, 1, 1, 1), sporto=.4, fronte=None):
    """edificio rettangolare in coordinate locali. portico = lati (indici) con arcate al piano terra"""
    C = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]; W = [F(a, 0, b) for a, b in C]; P = [(p[0], p[2]) for p in W]; oy = W[0][1]
    g = oy+y0; area = Polygon(P); ccw = area.exterior.is_ccw
    c = np.array(area.centroid.coords[0]); ax = np.subtract(P[1], P[0]) if asse == 'a' else np.subtract(P[2], P[1])
    h, geo = tetto_falde(m, P if ccw else P[::-1], ax, g+alt, pend, sporto=sporto)
    hp = alt/piani
    for i in range(4):
        A, B = P[i], P[(i+1) % 4]; L = math.dist(A, B); mm = ((A[0]+B[0])/2, (A[1]+B[1])/2)
        n = np.array([B[1]-A[1], -(B[0]-A[0])])/L
        if np.dot(n, np.array(mm)-c) < 0: n = -n
        f = [(g-giu, g, zoccolo or mat, col, [])]
        for p in range(piani):
            y = g+p*hp; ap = []
            if aperto[i]:
                if p == 0 and portico and i in portico:
                    k = max(1, int(L//3.6)); wa = min(2.7, L/k-1.16)      # la parete interna e' piu' corta di mezzo metro per lato: l'arco deve starci anche li', se no resta murato
                    for q in range(k): ap.append(dict(s0=L*(q+.5)/k-wa/2, s1=L*(q+.5)/k+wa/2, y0=g-.1, ys=y+hp-.7-alt_arco(wa, 'acuto'), tipo='acuto', prof=.55, mostra='pietra', col_mostra=MA))
                else:
                    k = max(1, int(L//passo))
                    for q in range(k):
                        ap.append(dict(s0=L*(q+.5)/k-w/2, s1=L*(q+.5)/k+w/2, y0=y+hp*.32, ys=y+hp*.32+hf-(alt_arco(w, tipo) if tipo != 'retto' else 0), tipo=tipo, prof=.35, ricco=True, fondo=R.choice(['vetro', 'vetro', 'legno']), col_fondo=(.7, .6, .5), davanzale='marmo', bifora=bifora and p == piani-1))
            f.append((y, y+hp, mat, col, ap))
        if fronte and i == 0: f = fronte
        muro(m, A, B, g-giu, f, cima_parete(A, B, h, geo), mat, col, tuple(n))
        if portico and i in portico:      # la stessa parete vista da dentro
            s_ = .55; u = np.subtract(B, A)/L; A2, B2 = np.array(A)+(u-n)*s_, np.array(B)-(u+n)*s_; ap = [dict(o, s0=o['s0']-s_, s1=o['s1']-s_, prof=.02, soglia=False, fondo=None) for o in f[1][4]]; ap = [o for o in ap if o['s0'] > .02 and o['s1'] < L-2*s_-.02]
            muro(m, tuple(A2), tuple(B2), g-.4, [(g-.4, g+hp-.3, mat, tuple(v*.9 for v in col), ap)], [], mat, col, tuple(-n), ao=.55)
    if portico: loggiato(m, F, a0, a1, b0, b1, g-oy, hp, mat, col, portico)
    return h

def loggiato(m, F, a0, a1, b0, b1, y0, hp, mat, col, lati, D=3.0):
    """dentro i portici: pavimento, soffitto di travi, muro di fondo con porte, finestre e panche; se l'edificio e' stretto e aperto sui due lati resta una loggia da cui si passa"""
    e = .02; c = (a0+(D if 3 in lati else e), a1-(D if 1 in lati else e), b0+(D if 0 in lati else e), b1-(D if 2 in lati else e)); pieno = c[1]-c[0] > 1.8 and c[3]-c[2] > 1.8; y1 = y0+hp-.32; LE = (.62, .50, .38); chiaro = tuple(v*.95 for v in col); g = random.Random(int(abs(F(a0, 0, b0)[0]*31+F(a0, 0, b0)[2]*17)))
    def su(mat_, a_, b_, c_, d_, y, col_, ao, giu=False):
        q = [F(a_, y, c_), F(b_, y, c_), F(b_, y, d_), F(a_, y, d_)]; verso(m, mat_, q, (0, -1 if giu else 1, 0), col_, ao)
    zone = [(a0+.03, a1-.03, b0+.03, b1-.03)] if not pieno else [(a0+.03, c[0], b0+.03, b1-.03), (c[1], a1-.03, b0+.03, b1-.03), (c[0], c[1], b0+.03, c[2]), (c[0], c[1], c[3], b1-.03)]
    for a_, b_, c_, d_ in zone:
        if b_-a_ > .2 and d_-c_ > .2: su('selciato', a_, b_, c_, d_, y0+.05, (.80, .77, .72), .6); su('legno', a_, b_, c_, d_, y1, LE, .5, True)
    lungo = a1-a0 >= b1-b0; n = max(2, int((a1-a0 if lungo else b1-b0)/.85))
    for i in range(n):
        t = (i+.5)/n; q = (a0+(a1-a0)*t-.08, a0+(a1-a0)*t+.08, b0+.3, b1-.3) if lungo else (a0+.3, a1-.3, b0+(b1-b0)*t-.08, b0+(b1-b0)*t+.08); m.box('legno', F, q[0], q[1], y1-.20, y1+.02, q[2], q[3], tuple(v*g.uniform(.75, 1) for v in LE), .5, True)
    if not pieno: return
    P = [(c[0], c[2]), (c[1], c[2]), (c[1], c[3]), (c[0], c[3])]; N_ = [(0, -1), (1, 0), (0, 1), (-1, 0)]
    for i in lati:
        A, B = P[i], P[(i+1) % 4]; nl = N_[i]; w = lambda a, b: np.array(F(a, 0, b)); A3, B3 = w(*A), w(*B); L = float(np.linalg.norm(B3-A3)); nn = w(A[0]+nl[0], A[1]+nl[1])-A3; nn = (float(nn[0]), float(nn[2])); k = max(1, int(L//3.4)); ap = []; oy = A3[1]
        for j in range(k):
            s = L*(j+.5)/k; porta_ = (j+i) % 2 == 0; w_ = .62 if porta_ else .42
            ap.append(dict(s0=s-w_, s1=s+w_, y0=oy+y0+(.05 if porta_ else 1.15), ys=oy+y0+(2.15 if porta_ else 2.0), tipo='tondo' if porta_ else 'retto', prof=.22, fondo='porta' if porta_ else 'vetro', mostra='pietra', col_mostra=MA, ao_fondo=.6))
        muro(m, A3[[0, 2]], B3[[0, 2]], oy+y0-.3, [(oy+y0-.3, oy+y1+.02, mat, chiaro, ap)], [], mat, chiaro, nn, ao=.6); T_ = telaio((A3[0], 0, A3[2]), ((B3[0]-A3[0])/L, (B3[2]-A3[2])/L), nn)
        for j in range(k):
            if (j+i) % 2 and L/k > 2.6: s = L*(j+.5)/k; m.box('pietra', T_, s-.95, s+.95, oy+y0+.42, oy+y0+.50, 0, .40, MA, .7, True); [m.box('pietra', T_, s+x-.09, s+x+.09, oy+y0, oy+y0+.42, .02, .34, tuple(v*.85 for v in MA), .6) for x in (-.72, .72)]

def lastra(m, mat, F, a0, a1, y0, y1, b0, b1, col=BI, ao=-1.0):
    m.box(mat, F, a0, a1, y0, y1, b0, b1, col, ao, True)

# ============================================================ CATTEDRALE
def verso(m, mat, q, n, col, ao=-1.0):
    """quadrilatero con la normale dalla parte di n (x,y,z)"""
    a, b, c, d = (np.array(p, float) for p in q); k = np.cross(c-a, d-b)
    m.quad(mat, *(q if np.dot(k, n) >= 0 else q[::-1]), col, ao)

def cattedrale(m):
    """Lunghezza 61 m (scavo 2016-17), larghezza 20 m, tre navate su 7+7 colonne (pianta 1591 ca.),
    facciata romanica a fasce bianche e nere con protiro (de Beatis 1517, Giordano 1525), presbiterio
    rialzato di 7 gradini su cripta, loggiato a 5 colonne attorno all'abside a picco sul mare (scavo 1956-58)."""
    o = M((391, 1541)); u = np.array([.671, .742]); v = np.array([.742, -.671])   # v = sinistra entrando (NE)
    y0 = 27.3; F = telaio((o[0], y0, o[1]), u, v); m.luci = []
    IN = .34                                     # ombra ambientale interna
    HL, HC, W, N = 8.6, 15.2, 10.0, 4.7          # gronda navatelle, gronda centrale, semilarghezza, asse colonne
    U1 = 48.0; Uc = 53.0
    n2 = lambda a, b: (F(a, 0, b)[0]-F(0, 0, 0)[0], F(a, 0, b)[2]-F(0, 0, 0)[2])
    P2 = lambda a, b: (lambda p: (p[0], p[2]))(F(a, 0, b))
    pf, pl = .42, .36                            # pendenze tetti
    # piattaforma
    for a0, a1, b0, b1 in ((-.6, 22.6, -W-1.2, W+1.2), (36.4, 60.5, -W-1.2, W+1.2), (22.6, 36.4, -W-1.2, -3.8), (22.6, 36.4, 3.8, W+1.2)): m.box('pietra', F, a0, a1, -3.5, -.02, b0, b1, (.9, .88, .84))
    # sagrato: otto gradini e pavimento a scacchi
    for i in range(8): lastra(m, 'marmo', F, -1.2-(8-i)*.42, -.4, -1.3+i*.16-.16, -1.3+(i+1)*.16, -W-.5, W+.5, MA)
    for b in (-W-1.0, W+.5): lastra(m, 'marmo', F, -5.0, -.4, -2.2, .35, b, b+.5, MA)
    m.quad('scacchi_e', F(-21, -1.26, -W-3), F(-21, -1.26, W+3), F(-4.4, -1.26, W+3), F(-4.4, -1.26, -W-3), BI)
    m.box('marmo', F, -21.3, -4.4, -3.2, -1.29, -W-3.3, W+3.3, MA, .82)      # ombra fissa: calcolata, il fianco veniva nero
    # ---------------- facciata a salienti
    yl = lambda b: HL+pl*(W-abs(b))
    yc = lambda b: HC+pf*(N+.4-abs(b))
    def fac(a, est, dentro):
        """parete di facciata/controfacciata nel piano u=a"""
        nn = n2(-1, 0) if est else n2(1, 0); ao = -1 if est else IN
        def ap(c, w, yb, ys, tipo, fondo, **k): return dict(s0=c+W-w/2, s1=c+W+w/2, y0=yb+y0, ys=ys+y0, tipo=tipo, prof=.55 if fondo != 'vetrata' else .44, fondo=fondo, **k)
        A, B = P2(a, -W), P2(a, W); y = lambda k: y0+k
        MF, CF = ('strisce', BI) if est else ('calce', CAL)
        f = [(y(-1.5), y(5.4), MF, CF, [ap(-7.2, 1.7, 0, 2.6, 'tondo', 'porta', n=10), ap(0, 2.5, 0, 3.4, 'tondo', None, n=12), ap(7.2, 1.7, 0, 2.6, 'tondo', 'porta', n=10)]),
             (y(5.4), y(HL), MF, CF, [ap(-7.2, .9, 5.7, 7.5, 'acuto', 'vetrata', fuori=est, atl='vetro6'), ap(7.2, .9, 5.7, 7.5, 'acuto', 'vetrata', fuori=est, atl='vetro7')])]
        muro(m, A, B, y(-1.5), f, [(0, y(HL)), (W-N-.4, y(yl(N+.4))), (W-N-.39, y(HL)), (W+N+.39, y(HL)), (W+N+.4, y(yl(N+.4))), (2*W, y(HL))], MF, CF, nn, ao=ao)
        C, D = P2(a, -N-.4), P2(a, N+.4); L = 2*N+.8
        # rosone: anello di pannelli
        g = [(y(HL), y(HL+.35), MF, CF, []), (y(HL+.35), y(13.9), MF, CF, [dict(s0=L/2-2.35, s1=L/2+2.35, y0=y(HL+.35), ys=y(11.3), tipo='tondo', prof=.0, n=24, soglia=False)]), (y(13.9), y(HC), MF, CF, [])]
        muro(m, C, D, y(HL), g, [(0, y(HC)), (L/2, y(yc(0))), (L, y(HC))], MF, CF, nn, ao=ao)
        if est: import rosone; rosone.rosone(m, F, 11.3)
        K = 24; r = 2.35; yo = 11.3; pt = lambda t, q, d: F(a+(d if est else -d), yo+q*math.sin(t), q*math.cos(t))
        for i in range(K):     # settori pieni sotto il semicerchio del rosone
            t0, t1 = math.pi+math.pi*i/K, math.pi+math.pi*(i+1)/K
            q0, q1 = pt(t0, r, 0), pt(t1, r, 0); yb = HL+.35
            b0, b1 = r*math.cos(t0), r*math.cos(t1)
            verso(m, MF, [q0, F(a, yb, b0), F(a, yb, b1), q1], (nn[0], 0, nn[1]), CF, ao)
        for i in range(0):       # vecchio anello, sostituito da rosone.py
            t0, t1 = 2*math.pi*i/(2*K), 2*math.pi*(i+1)/(2*K)
            if est:
                for (ra, da), (rb, dd) in (((r+.28, -.10), (r+.28, .0)), ((r+.28, -.10), (r+.02, -.16)), ((r+.02, -.16), (r-.14, .05)), ((r-.14, .05), (r-.14, .5))):
                    ce = np.array(F(a+(.02 if ra > r+.1 and dd == 0 else -2 if ra > r-.1 else 0), yo+(r*2 if ra < r-.1 else 0)*math.sin(t0)*-1, (r*2 if ra < r-.1 else 0)*math.cos(t0)*-1)); md = np.array(pt((t0+t1)/2, (ra+rb)/2, (da+dd)/2)); vv = md-np.array(F(a, yo, 0)) if (ra > r+.1 and dd == 0) else (np.array(F(a, yo, 0))-md if ra < r-.1 else np.array([nn[0], 0, nn[1]])); verso(m, 'marmo', [pt(t0, ra, da), pt(t1, ra, da), pt(t1, rb, dd), pt(t0, rb, dd)], vv, MA, ao)
            if est: m.tri('vetrata', pt(t0, 0, .28), pt(t0, r, .28), pt(t1, r, .28), BI, ao)
            else:
                mt, u0, v0, u1, v1 = atl('rosone'); U = lambda t, q: (u0+(u1-u0)*(.5-.5*q*math.cos(t)), v0+(v1-v0)*(.5+.5*q*math.sin(t))); m.tri(mt, pt(t0, 0, .22), pt(t0, r, .22), pt(t1, r, .22), BI, ao, None, (U(t0, 0), U(t0, 1), U(t1, 1)))
        if 0:
            for i in range(16):    # colonnine radiali
                t = 2*math.pi*(i+.5)/16
                for (ra, rb, s) in ((.55, 1.85, .055),):
                    c, si = math.cos(t), math.sin(t)
                    q = lambda rr, e, d: F(a+d, yo+rr*si+e*c, rr*c-e*si)
                    verso(m, 'marmo', [q(ra, -s, .06), q(rb, -s, .06), q(rb, s, .06), q(ra, s, .06)], (nn[0], 0, nn[1]), MA); m.quad('marmo', q(ra, s, .06), q(rb, s, .06), q(rb, s, .24), q(ra, s, .24), MA); m.quad('marmo', q(ra, -s, .06), q(rb, -s, .06), q(rb, -s, .24), q(ra, -s, .24), MA)
                for e in range(6):   # archetti esterni
                    s0, s1 = t-math.pi/16+(math.pi/8)*e/6, t-math.pi/16+(math.pi/8)*(e+1)/6
                    rad = lambda s: 1.85+.30*math.sin((s-t+math.pi/16)/(math.pi/8)*math.pi)
                    verso(m, 'marmo', [pt(s0, rad(s0), .06), pt(s1, rad(s1), .06), pt(s1, r, .06), pt(s0, r, .06)], (nn[0], 0, nn[1]), MA)
            for i in range(20):
                t0, t1 = 2*math.pi*i/20, 2*math.pi*(i+1)/20
                verso(m, 'marmo', [pt(t0, .36, .04), pt(t1, .36, .04), pt(t1, .58, .04), pt(t0, .58, .04)], (nn[0], 0, nn[1]), MA)
    fac(0.0, True, False); fac(.95, False, True)
    # cornici ad archetti pensili della facciata
    def archetti(a, b0, b1, fy, d=-.16):
        k = int(abs(b1-b0)/.62); s = (b1-b0)/k
        for i in range(k):
            bA = b0+i*s; bB = bA+s; yA, yB = fy(bA), fy(bB)
            m.quad('marmo', F(a+d, yA, bA), F(a+d, yB, bB), F(a+d, yB-.22, bB), F(a+d, yA-.22, bA), MA)
            m.quad('marmo', F(a+d, yA-.22, bA), F(a+d, yB-.22, bB), F(a, yB-.22, bB), F(a, yA-.22, bA), MA); m.quad('marmo', F(a+d, yA, bA), F(a+d, yB, bB), F(a+.5, yB, bB), F(a+.5, yA, bA), MA)
            lastra(m, 'marmo', F, a+d+.02, a, min(yA, yB)-.62, min(yA, yB)-.2, bA-.07, bA+.07, MA)
    import facciata; ff = facciata.orna(m, F, y0, W, N, HL, HC, yl, yc)
    for b in (-W, -N-.1, N+.1, W):              # lesene
        lastra(m, 'strisce', F, -.24, .1, -1.4, (HL-.2 if abs(b) > 6 else HC-.3), b-.36, b+.36)
    lastra(m, 'marmo', F, -.10, .3, yc(0)+.1, yc(0)+.5, -.25, .25, MA); lastra(m, 'ferro', F, -.05, .03, yc(0)+.5, yc(0)+2.1, -.04, .04); lastra(m, 'ferro', F, -.05, .03, yc(0)+1.45, yc(0)+1.53, -.45, .45)
    # ---------------- protiro su due colonne
    for s in (-1, 1):
        c = F(-2.9, 0, s*1.95)
        lastra(m, 'marmo', F, -3.5, -2.3, -1.5, .28, s*1.95-.42, s*1.95+.42, MA)
        lastra(m, 'marmo', F, -3.32, -2.48, .28, .95, s*1.95-.40, s*1.95+.40, MA); lastra(m, 'marmo', F, -3.38, -2.42, .95, 1.06, s*1.95-.46, s*1.95+.46, MA)
        m.tornito('marmo', (c[0], c[2]), [(.34, y0+1.05), (.34, y0+1.15), (.26, y0+1.28), (.215, y0+1.4), (.20, y0+3.9)], 18, MA); interno.Duomo(m, F, y0).capitello(-2.9, s*1.95, 3.9, .70, .21, .34, MA, -1)
        lastra(m, 'marmo', F, -3.35, -2.45, 4.6, 4.78, s*1.95-.42, s*1.95+.42, MA)
    b1 = 2.35; apr = lambda d: [dict(s0=b1-1.55, s1=b1+1.55, y0=y0+4.78, ys=y0+4.78, tipo='tondo', prof=.7, n=16, soglia=False)]
    muro(m, P2(-3.25, -b1), P2(-3.25, b1), y0+4.78, [(y0+4.78, y0+6.55, 'strisce', BI, apr(0))], [(0, y0+6.55), (b1, y0+7.6), (2*b1, y0+6.55)], 'strisce', BI, n2(-1, 0))
    for s in (-1, 1):
        muro(m, P2(-3.25, s*b1), P2(0, s*b1), y0+4.78, [(y0+4.78, y0+6.55, 'strisce', BI, [])], [], 'strisce', BI, n2(0, s))
        muro(m, P2(-3.25, s*(b1-.75)), P2(0, s*(b1-.75)), y0+4.78, [(y0+4.78, y0+6.4, 'strisce', BI, [])], [], 'strisce', BI, n2(0, -s), ao=.6)
        m.quad('tetto', F(-3.6, 6.5, s*(b1+.3)), F(.05, 6.5, s*(b1+.3)), F(.05, 7.75, 0), F(-3.6, 7.75, 0), BI)
        m.quad('marmo', F(-3.6, 6.4, s*(b1+.3)), F(-3.6, 6.5, s*(b1+.3)), F(-3.6, 7.75, 0), F(-3.6, 7.62, 0), MA)
    # ---------------- fianchi, navatelle, cleristorio
    ks = 9
    for s in (-1, 1):
        for est in (True, False):
            b = s*W if est else s*(W-.9); nn = n2(0, s) if est else n2(0, -s); ao = -1 if est else IN
            ap = [dict(s0=3.3+i*5.0-.4, s1=3.3+i*5.0+.4, y0=y0+4.6, ys=y0+6.8, tipo='tondo', prof=.45 if est else .42, fondo='vetrata', n=8, fuori=est, atl='vetro%d' % ((i+4*(s > 0)) % 8)) for i in range(ks) if not (s > 0 and i in (1, 2, 4))]
            if s > 0: ap += [dict(s0=q-w, s1=q+w, y0=y0, ys=y0+h, tipo='tondo', prof=.45 if est else .47, n=20, soglia=False, mostra='strisce', col_mostra=BI) for q, w, h in interno.VARCHI]
            ma, co = ('strisce', BI) if est else ('calce', CAL)
            muro(m, P2(.0, b), P2(U1, b), y0-3, [(y0-3, y0, ma, co, []), (y0, y0+HL, ma, co, ap)], [], 'strisce', BI, nn, ao=ao)
            b = s*(N+.4) if est else s*(N-.4)
            ap = [dict(s0=3.8+i*5.0-.45, s1=3.8+i*5.0+.45, y0=y0+11.6, ys=y0+13.4, tipo='tondo', prof=.40 if est else .37, fondo='vetrata', n=8, fuori=est, atl='vetro%d' % ((i+3*(s > 0)) % 8)) for i in range(ks)]
            muro(m, P2(.0, b), P2(U1, b), y0+HL, [(y0+HL, y0+HC, 'strisce' if est else 'calce', BI if est else CAL, ap)], [], 'strisce', BI, nn, ao=ao if est else .42)
        # tetti navatelle (intradosso a vista) e contrafforti
        yy = lambda b: yl(b)+.1
        rf.falda(m, F(-.35, yy(W+.4), s*(W+.4)), F(U1+.3, yy(W+.4), s*(W+.4)), F(-.35, yy(N+.4), s*(N+.4)), F(U1+.3, yy(N+.4), s*(N+.4)), 1+s, sag=.05)
        yk = lambda b: yc(b)+.12
        rf.falda(m, F(-.35, yk(N+.9), s*(N+.9)), F(U1+.35, yk(N+.9), s*(N+.9)), F(-.35, yk(0), 0), F(U1+.35, yk(0), 0), 5+s)
        for i in (k for k in range(10) if not (s > 0 and k in (1, 2, 4, 5))): lastra(m, 'strisce', F, .8+i*5.0-.35, .8+i*5.0+.35, -3, HL-.5, s*W, s*(W+.38))
        # arcate su colonne: 7 per lato
        us = [3.8+5.0*i for i in range(9)]
        ap = []
        for i in range(8): ap.append(dict(s0=us[i]+.42, s1=us[i+1]-.42, y0=y0+5.3, ys=y0+5.3, tipo='tondo', prof=.8, n=16, soglia=False))
        for q, ss in ((N-.4, -1), (N+.4, 1)):
            muro(m, P2(us[0], s*q), P2(us[-1], s*q), y0, [(y0+5.3, y0+HL, 'calce', CAL, [dict(a, mostra='strisce', col_mostra=BI, s0=a['s0']-us[0], s1=a['s1']-us[0]) for a in ap])], [], 'strisce', BI, n2(0, s*ss), ao=.40)
        for a in (us[0], us[-1]): lastra(m, 'strisce', F, a-1.6 if a < 9 else a-.42, a+.42 if a < 9 else U1, 0, HL, s*(N-.4), s*(N+.4), BI, .4)
        for a in us[1:-1]:
            c = F(a, 0, s*N); g = (.92, .91, .89) if R.random() < .6 else (.75, .74, .76)
            lastra(m, 'marmo', F, a-.55, a+.55, 0, .22, s*N-.55, s*N+.55, MA, .45)
            interno.Duomo(m, F, y0).colonna(a, s*N, g); interno.Duomo(m, F, y0).capitello(a, s*N, 4.38, .72, .36, .50)
            lastra(m, 'marmo', F, a-.62, a+.62, 5.08, 5.32, s*N-.62, s*N+.62, MA, .45)
    # pavimento
    for a0, a1, b0, b1 in ((.4, 22.6, -W+.9, W-.9), (22.6, 43.2, -W+.9, -3.8), (22.6, 43.2, 3.8, W-.9)): m.quad('scacchi', F(a0, .02, b0), F(a0, .02, b1), F(a1, .02, b1), F(a1, .02, b0), BI, .5)
    # presbiterio: sette gradini, coro, altare
    rg = random.Random(42)
    for i in range(7):      # gradini in pezzi di lunghezza diversa, ognuno di un blocco
        bb = [-W+.9]
        while bb[-1] < W-2.6: bb.append(bb[-1]+rg.uniform(1.25, 2.1))
        for b0, b1 in zip(bb, bb[1:]+[W-.9]): k = rg.uniform(.86, 1.03); d = rg.uniform(-.006, .004); lastra(m, 'marmo', F, 39.9+i*.36+d, 47.35, i*.17, (i+1)*.17+d*.5, b0+.002, b1-.002, (MA[0]*k, MA[1]*k, MA[2]*k*rg.uniform(.96, 1.01)), .5)
    pz = 7*.17; m.box('marmo', F, 47.3, 54.4, 0, pz, -3.98, 3.98, MA, .5, True)
    m.quad('scacchi', F(42.08, pz+.02, -W+.9), F(42.08, pz+.02, W-.9), F(U1-.65, pz+.02, W-.9), F(U1-.65, pz+.02, -W+.9), BI, .5)
    # parete di fondo navatelle + arco trionfale
    for est, a in ((True, U1), (False, U1-.7)):
        nn = n2(1, 0) if est else n2(-1, 0); ao = -1 if est else .45
        muro(m, P2(a, -W), P2(a, W), y0-3, [(y0-3, y0+HL, 'strisce' if est else 'calce', BI if est else CAL, [dict(s0=W-4.0, s1=W+4.0, y0=y0-3, ys=y0+HL, tipo='retto', prof=0)])], [(0, y0+HL), (W-N-.4, y0+yl(N+.4)), (W-N-.39, y0+HL), (W+N+.39, y0+HL), (W+N+.4, y0+yl(N+.4)), (2*W, y0+HL)], 'strisce', BI, nn, ao=ao)
        L = 2*N+.8
        muro(m, P2(a, -N-.4), P2(a, N+.4), y0+HL, [(y0+HL, y0+HC, 'strisce' if est else 'calce', BI if est else CAL, [dict(s0=L/2-4.0, s1=L/2+4.0, y0=y0+HL, ys=y0+HL+.3, tipo='tondo', prof=.7 if not est else .0, n=20, soglia=False)])], [(0, y0+HC), (L/2, y0+yc(0)), (L, y0+HC)], 'strisce', BI, nn, ao=ao)
    # abside: cilindro interno, catino dorato, tetto conico; deambulatorio-loggia sul mare
    K = 22; ca = lambda r, t: (Uc+r*math.cos(t), r*math.sin(t)); H = HL+.3
    for i in range(K):
        t0, t1 = -math.pi/2+math.pi*i/K, -math.pi/2+math.pi*(i+1)/K
        for r, ao, seg in ((4.0, .5, 'dentro'), (4.8, -1, 'fuori')):
            (a0, b0), (a1, b1_) = ca(r, t0), ca(r, t1); nn = n2(math.cos((t0+t1)/2)*(1 if seg == 'fuori' else -1), math.sin((t0+t1)/2)*(1 if seg == 'fuori' else -1))
            L = math.dist(P2(a0, b0), P2(a1, b1_)); fin = i in (3, 7, 14, 18)
            ap = [dict(s0=L*.12, s1=L*.88, y0=y0+6.4, ys=y0+8.0, tipo='tondo', prof=.38, fondo='vetrata', n=6, fuori=ao < 0, atl='vetro%d' % (i % 8))] if fin else []
            muro(m, P2(a0, b0), P2(a1, b1_), y0-4, [(y0-4, y0+6.0, 'strisce' if ao < 0 else 'calce', BI if ao < 0 else CAL, []), (y0+6.0, y0+H+(.0 if seg == 'dentro' else 1.2), 'strisce' if ao < 0 else 'calce', BI if ao < 0 else CAL, ap)], [], 'strisce', BI, nn, ao=ao)
        q = lambda t, r, y: F(Uc+r*math.cos(t), y, r*math.sin(t))
        rf.falda(m, q(t0, 5.2, H+1.2), q(t1, 5.2, H+1.2), F(Uc, H+5.4, 0), F(Uc, H+5.4, 0), 300+i, sag=.0, smosse=.10); m.quad('marmo', q(t0, 5.2, H+.8), q(t1, 5.2, H+.8), q(t1, 5.2, H+1.2), q(t0, 5.2, H+1.2), MA)
    for s in (-1, 1):     # raccordo rettilineo coro-abside
        for bb, sg, ao in ((4.8, 1, -1), (4.0, -1, .5)): muro(m, P2(U1-.6, s*bb), P2(Uc, s*bb), y0-4, [(y0-4, y0+H+(1.2 if sg > 0 else 0), 'strisce' if sg > 0 else 'calce', BI if sg > 0 else CAL, [])], [], 'strisce', BI, n2(0, s*sg), ao=ao)
        rf.falda(m, F(U1, H+1.2, s*5.2), F(Uc, H+1.2, s*5.2), F(U1, H+5.4, 0), F(Uc, H+5.4, 0), 360+s, sag=.02); s > 0 and rf.colmo(m, F(U1, H+5.4, 0), F(Uc+.1, H+5.4, 0), .18, 9)
    D = interno.Duomo(m, F, y0); D.controfacciata(); D.navata(); D.navatelle(); D.arco_e_abside(); D.arredi(); m.luci += D.luci
    import loggia; loggia.loggia(m, F, y0)
    m.coperture += [([P2(0, -W), P2(U1, -W), P2(U1, W), P2(0, W)], y0+HL+1), ([P2(0, -N), P2(U1, -N), P2(U1, N), P2(0, N)], y0+HC+1), ([P2(U1, -5), P2(57.5, -5), P2(57.5, 5), P2(U1, 5)], y0+HL+2)]
    # ---------------- campanile ("bello et altissimo Pinacolo"), presso la sagrestia di sinistra
    c = F(44.2, 0, W+3.6); torre_quadra(m, T, c[0], c[2], 6.4, 33, random.Random(5), 'strisce', BI, 'pietra', PI, ang=math.atan2(u[1], u[0]), tetto=12, zoccolo=.30, y0=y0-.5)
    for a in (-1, 1):
        for b in (-1, 1):
            q = F(44.2+a*3.2, 0, W+3.6+b*3.2); m.tornito('marmo', (q[0], q[2]), [(.34, y0+33), (.34, y0+34.4), (0, y0+36.6)], 6, MA)
    TC = telaio((c[0], y0, c[2]), u); [rf.anello(m, TC, 3.2, h, .2, .16, 700+int(h*3)) for h in (9.2, 16.8, 24.4, 31.4)]
    for k, (sa, sb, nn) in enumerate((((-1, -1), (1, -1), (0, -1)), ((1, -1), (1, 1), (1, 0)), ((1, 1), (-1, 1), (0, 1)), ((-1, 1), (-1, -1), (-1, 0)))):
        A, B = (TC(3.2*e[0], 0, 3.2*e[1]) for e in (sa, sb)); O_ = TC(0, 0, 0); n_ = np.subtract(TC(nn[0], 0, nn[1]), O_); A, B, n_ = (A[0], A[2]), (B[0], B[2]), (n_[0], n_[2]); [rf.archetti(m, A, B, n_, y0+h, .58, .15, 720+k*5+int(h)) for h in (16.8, 24.4)]; rf.buche(m, A, B, n_, (y0+11.5, y0+14.2, y0+19.5, y0+22), 740+k, [(2.4, 4.0, 0, 99)]); rf.conci(m, A, B, n_, y0+10, y0+30, .12, 760+k, [(.6, 5.8, y0+a, y0+b) for a, b in ((15.4, 17.2), (17.5, 23), (23, 30.5))])
    # ---------------- battistero ottagonale, cappella di S. Giovanni, monastero delle Recluse, sagrestia
    q = F(23.5, 0, W+6.3); r = 6.4; g = y0; an = [math.pi/8+math.pi/4*i+math.atan2(u[1], u[0]) for i in range(9)]
    Pt = [(q[0]+r*math.cos(a), q[2]+r*math.sin(a)) for a in an]; Pe = [(q[0]+(r+.45)*math.cos(a), q[2]+(r+.45)*math.sin(a)) for a in an]; Pl = [(q[0]+2.4*math.cos(a), q[2]+2.4*math.sin(a)) for a in an]
    for i in range(8):
        A, B = Pt[i], Pt[i+1]; L = math.dist(A, B); nn = (math.cos(an[i]+math.pi/8), math.sin(an[i]+math.pi/8))
        varco = (nn[0]*v[0]+nn[1]*v[1]) < -.95
        if varco: muro(m, A, B, g-4, [(g-4, g, 'strisce', BI, []), (g, g+9.2, 'strisce', BI, [dict(s0=L/2-2, s1=L/2+2, y0=g, ys=g+3.6, tipo='tondo', prof=.6, n=20, soglia=False)])], [], 'strisce', BI, nn)
        else: muro(m, A, B, g-4, [(g-4, g+4.6, 'strisce', BI, []), (g+4.6, g+9.2, 'strisce', BI, [dict(s0=L/2-.5, s1=L/2+.5, y0=g+5.3, ys=g+7.2, tipo='tondo', prof=.5, fondo='vetrata', fuori=True, atl='vetro%d' % (i % 8))])], [], 'strisce', BI, nn)
        rf.falda(m, (Pe[i+1][0], g+9.1, Pe[i+1][1]), (Pe[i][0], g+9.1, Pe[i][1]), (q[0], g+12.6, q[2]), (q[0], g+12.6, q[2]), 400+i, sag=.05); rf.colmo(m, (Pe[i][0], g+9.12, Pe[i][1]), (q[0], g+12.62, q[2]), .13, 410+i)
        if not varco: rf.archetti(m, A, B, nn, g+8.84, seme=420+i, sp=.2); rf.fascia(m, A, B, nn, g+4.5, .14, .12, 430+i); rf.fascia(m, A, B, nn, g-.02, .55, .13, 440+i); rf.conci(m, A, B, nn, g+.8, g+8, .22, 450+i, [(L/2-.9, L/2+.9, g+4.6, g+8.2)]); rf.ghiera(m, A, B, nn, L/2, 1.0, g+5.3, g+7.2, 460+i); rf.buche(m, A, B, nn, (g+2.6,), 470+i)
        m.quad('marmo', (Pe[i][0], g+8.85, Pe[i][1]), (Pe[i+1][0], g+8.85, Pe[i+1][1]), (Pe[i+1][0], g+9.1, Pe[i+1][1]), (Pe[i][0], g+9.1, Pe[i][1]), MA)
        lastra(m, 'strisce', telaio((A[0], 0, A[1]), nn), -.3, .25, g-4, g+8.85, -.35, .35)
    interno.Duomo(m, F, y0).battistero(m)
    m.coperture.append((Pt[:8], g+10))
    q = F(9.5, 0, W); K = 14; r = 5.0
    pp = [F(9.5+r*math.cos(math.pi*i/K), 0, W+4+r*math.sin(math.pi*i/K)) for i in range(K+1)]
    pp = [F(9.5+r, 0, W)]+pp+[F(9.5-r, 0, W)]; Q = [(p[0], p[2]) for p in pp]; cc = F(9.5, 0, W+3)
    for i, (A, B) in enumerate(zip(Q, Q[1:])):
        L = math.dist(A, B); mm = ((A[0]+B[0])/2-cc[0], (A[1]+B[1])/2-cc[2]); k = math.hypot(*mm); nn = (B[1]-A[1])/L, -(B[0]-A[0])/L
        if nn[0]*mm[0]+nn[1]*mm[1] < 0: nn = (-nn[0], -nn[1])
        muro(m, A, B, g-4, [(g-4, g+6.8, 'strisce', BI, [dict(s0=L/2-.3, s1=L/2+.3, y0=g+3.2, ys=g+5, tipo='tondo', prof=.4, fondo='vetrata', n=6, fuori=True, atl='vetro%d' % (i % 8))] if i in (4, 11) else [])], [], 'strisce', BI, nn)
        rf.falda(m, (B[0]+nn[0]*.3, g+6.8, B[1]+nn[1]*.3), (A[0]+nn[0]*.3, g+6.8, A[1]+nn[1]*.3), F(9.5, 8.35, W-.1), F(9.5, 8.35, W-.1), 500+i, sag=.0, smosse=.22)
        rf.archetti(m, A, B, nn, g+6.76, seme=520+i, passo=.56); rf.fascia(m, A, B, nn, g-.02, .5, .12, 540+i); (i not in (4, 11) and L > .9) and rf.conci(m, A, B, nn, g+.8, g+5.6, .3, 560+i); i in (4, 11) and rf.ghiera(m, A, B, nn, L/2, .6, g+3.2, g+5, 580+i)
    interno.Duomo(m, F, y0).san_giovanni(m); m.coperture.append((Q, g+7.5))
    edificio(m, F, 30.5, 40.5, W+.2, W+9.0, 0, 7.6, 'intonaco', (.98, .9, .78), 2, 'b', passo=3.0, w=.7, hf=1.2, giu=12)      # Recluse
    edificio(m, F, 30.5, 40.6, W+9.0, W+13.0, -1.0, 6.2, 'muratura', PI, 2, 'a', passo=3.3, w=.6, hf=1.0, giu=14, tipo='retto')
    # ---------------- chiostri a destra (SO), capitolo
    def chiostro(a0, a1, b0, b1, y, alto, prof=3.0):
        for (A, B, nn, L) in ((P2(a0+prof, b0-prof), P2(a1-prof, b0-prof), n2(0, -1), 0), (P2(a0+prof, b1+prof), P2(a1-prof, b1+prof), n2(0, 1), 0), (P2(a0+prof, b0-prof), P2(a0+prof, b1+prof), n2(1, 0), 0), (P2(a1-prof, b0-prof), P2(a1-prof, b1+prof), n2(-1, 0), 0)):
            L = math.dist(A, B); k = max(2, int(L//1.9)); w = L/k-.34
            ap = [dict(s0=L*(i+.5)/k-w/2, s1=L*(i+.5)/k+w/2, y0=y0+y+.75, ys=y0+y+2.5, tipo='tondo', prof=.36, n=8) for i in range(k)]
            for z in ap: z.update(y0=y0+y+2.5, soglia=False)
            muro(m, A, B, y0+y-1, [(y0+y-1, y0+y+.75, 'pietra', PI, [])], [], 'pietra', PI, nn); muro(m, A, B, y0+y+2.5, [(y0+y+2.5, y0+y+alto, 'strisce', BI, ap)], [], 'strisce', BI, nn)
            G = telaio((A[0], y0, A[1]), (B[0]-A[0], B[1]-A[1]), (-nn[0], -nn[1])); fg = facciata.Fac(m, G, y0); m.box('marmo', G, 0, L, y+.75, y+.84, -.05, .41, MA, -1, True)
            for i in range(k+1):      # colonnine binate sul parapetto
                x = min(L-.12, max(.12, L*i/k)); [fg.colonnina(x, d, y+.84, y+2.38, .065) for d in (.09, .27)]; m.box('marmo', G, x-.19, x+.19, y+2.38, y+2.5, -.03, .39, MA, -1, True)
        r = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]; i_ = [(a0+prof-.25, b0-prof+.25), (a1-prof+.25, b0-prof+.25), (a1-prof+.25, b1+prof-.25), (a0+prof-.25, b1+prof-.25)]
        i_ = [(a0+prof+.3, b0-prof-.3), (a1-prof-.3, b0-prof-.3), (a1-prof-.3, b1+prof+.3), (a0+prof+.3, b1+prof+.3)]
        for k in range(4):
            j = (k+1) % 4; rf.falda(m, F(i_[k][0], y+alto, i_[k][1]), F(i_[j][0], y+alto, i_[j][1]), F(r[k][0], y+alto+1.5, r[k][1]), F(r[j][0], y+alto+1.5, r[j][1]), 600+k+int(a0), sag=.04); rf.colmo(m, F(i_[k][0], y+alto+.02, i_[k][1]), F(r[k][0], y+alto+1.52, r[k][1]), .12, 610+k)
            m.quad('selciato', F(r[k][0], y+.02, r[k][1]), F(r[j][0], y+.02, r[j][1]), F(i_[j][0], y+.02, i_[j][1]), F(i_[k][0], y+.02, i_[k][1]), (.9,)*3, .55)
        m.quad('erba', F(a0+prof, y+.05, b0-prof), F(a1-prof, y+.05, b0-prof), F(a1-prof, y+.05, b1+prof), F(a0+prof, y+.05, b1+prof))
        c = F((a0+a1)/2, 0, (b0+b1)/2); m.tornito('marmo', (c[0], c[2]), [(1.0, y0+y), (1.0, y0+y+.2), (.75, y0+y+.25), (.75, y0+y+1.0), (.85, y0+y+1.1), (.6, y0+y+1.1), (.6, y0+y+.5), (0, y0+y+.5)], 12, MA)
    chiostro(19.0, 37.5, -W-.4, -W-17, -.6, 3.9); chiostro(40.0, 52.0, -W-.4, -W-11.5, -.6, 3.5, 2.6)
    loggia.chiostro(m, F, y0, 19.0, 37.5, -W-.4, -W-17, -.6, 3.9, dict(b0=[], a1=[(-W-14.5, 1.3)]), D); loggia.chiostro(m, F, y0, 40.0, 52.0, -W-.4, -W-11.5, -.6, 3.5, dict(b0=[(50.1, 1.2)], a1=[(-W-6.3, 1.4)], a0=[(-W-8.5, 1.3)]), D)
    loggia.scala(D.scatola, 49.5, 50.7, 'b', -W-1.2, -.02, 4, .14, .30, -1, sponde=False, fondo=-1.0); loggia.scala(D.scatola, -W-7.0, -W-5.6, 'a', 52.44, -.58, 5, .165, .32, 1)
    for s0, s1, e in ((37.94, 38.6, 1), (39.58, 38.9, -1)): b = -W-14.5 if e > 0 else -W-8.5; loggia.scala(D.scatola, b-.7, b+.7, 'a', s0, -.58, 3, .27, .33, e, sponde=False)
    edificio(m, F, 13.0, 19.0, -W-19, -W-.5, -.6, 8.4, 'muratura', PI, 2, 'b', giu=4)
    edificio(m, F, 19.0, 37.5, -W-23, -W-17, -.6, 8.6, 'intonaco', (.97, .88, .74), 2, 'a', giu=10, bifora=True, w=1.3, hf=2.0, passo=3.7)   # Capitolo dei Canonici
    edificio(m, F, 37.5, 52.5, -W-16.5, -W-11.5, -1.2, 6.4, 'intonaco2', (.98, .92, .8), 2, 'a', giu=10)
    rf.cattedrale(m, F, y0, W, N, HL, HC, yl, yc, U1, Uc); rf.invecchia(m)
    return dict(luci=[[float(q) for q in l] for l in m.luci], o=[float(o[0]), y0, float(o[1])], u=u.tolist(), v=v.tolist())

# ============================================================ FORTIFICAZIONI
import mura as MU
# le fortificazioni si costruiscono due volte: la prima per sapere dove stanno torri e porte e quanto salgono le mura, la seconda buona. Le mura si fermano dentro il fianco della torre, senza merli ne' camminamento
# che la attraversino, e ogni torre supera di almeno due metri il muro che le arriva addosso
GIRO = dict(torri=[], cime=[], alza={}, attivo=False)
def _chiave(x, z): return round(float(x), 1), round(float(z), 1)
def _segna(m, x, z):
    if GIRO['attivo']: P, y = m.coperture[-1]; GIRO['torri'].append((_chiave(x, z), Polygon(P), y))
def torre_quadra(m, T_, x, z, lato, alt, *a, **k): r = _quadra(m, T_, x, z, lato, alt+GIRO['alza'].get(_chiave(x, z), 0), *a, **k); _segna(m, x, z); return r
def fortezza(f, passi):
    GIRO.update(torri=[], cime=[], alza={}, attivo=True); prova = Maglia(); st = R.getstate(); ed = list(MU.EDERA)
    for p in passi: p(prova)
    for k, P, y in GIRO['torri']:
        h = [c for A, B, c in GIRO['cime'] if LineString([A, B]).distance(P) < .4]
        if h and max(h)+2.2 > y: GIRO['alza'][k] = max(h)+2.2-y; print('torre alzata', k, round(max(h)+2.2-y, 2))
    for i, (k, P, y) in enumerate(GIRO['torri']):
        for k2, P2, y2 in GIRO['torri'][:i]:
            if P.intersection(P2).area > .5: print('torri che si toccano', k, k2, round(P.intersection(P2).area, 1), round(y, 1), round(y2, 1))
    GIRO['dentro'] = [P.buffer(-.4) for _, P, _ in GIRO['torri']]; GIRO['attivo'] = False; R.setstate(st); MU.EDERA[:] = ed
    for p in passi: p(f)
    GIRO['dentro'] = []; GIRO['alza'] = {}
def cortina(m, pts, h=9.5, sp=1.9, mat='muratura', col=PI, lato=1, merl=True, passo=9.0, gh=False, salti=(), quota=None, verde=.12):
    """muro merlato che segue il terreno; lato=+1/-1 esterno a sinistra/destra del percorso"""
    P = [np.array(M(p), float) for p in pts]; vuoto = unary_union([Point(M(q[0])).buffer(q[1]) if len(q) == 2 else Polygon(q) for q in salti]) if salti else Polygon(); vuoto = unary_union([vuoto, *GIRO.get('dentro', [])]); cime = []
    for A0, B0 in zip(P, P[1:]):
        t = LineString([A0, B0]).difference(vuoto)
        for g_ in (getattr(t, 'geoms', [t]) if not t.is_empty else []):
          A, B = (np.array(q) for q in (g_.coords[0], g_.coords[-1])); L = np.hypot(*(B-A))
          if L < .3: continue
          n = max(1, int(round(L/passo))); u = (B-A)/L
          for i in range(n):
            a = A+(B-A)*i/n; b = A+(B-A)*(i+1)/n; c = (a+b)/2
            g = [float(T(*p)) for p in (a, b, c)]; y = (max(g)*.6+min(g)*.4 if quota is None else quota)+h; d = L/n
            F = telaio((a[0], 0, a[1]), u); yb = min(g)-2.5
            # scarpa alla base
            e = -lato*sp/2
            m.box(mat, F, 0, d, yb, y, -sp/2, sp/2, col)
            yo = float(T(*(c+np.array([-u[1], u[0]])*e*3)));
            q = [F(0, yo+2.6, e), F(d, yo+2.6, e), F(d, yo-1.5, e*1.0+math.copysign(.8, e)), F(0, yo-1.5, e+math.copysign(.8, e))]
            m.quad(mat, *(q if e < 0 else q[::-1]), col)
            if merl:
                b0, b1 = (e, e-math.copysign(.5, e)); rg = MU.semi(a[0], a[1], d); MU.merlatura(m, F, d, y, min(b0, b1), max(b0, b1), mat, col, rg)
                Pa, Pb, Pc = (np.array(F(s_, 0, z_))[[0, 2]] for s_, z_ in ((0, e), (d, e), (0, 0))); nv = (Pa-Pc)/np.hypot(*(Pa-Pc)); g0, g1 = float(T(*Pa)), float(T(*Pb)); MU.veste(m, Pa, Pb, tuple(nv), yb, g0, g1, y, mat, col, rg, yo+2.6)
                if d > 5 and min(g0, g1) > 2 and rg.random() < verde: MU.edera(m, Pa, Pb, tuple(nv), g0, g1, y, rg)
                for _ in range(int(d*.35)): s_ = rg.uniform(.2, d-.2); k_ = rg.random() < .5; c_ = F(s_, y+.02 if k_ else yo+2.62, (b1 if k_ else e-math.copysign(-.06, e))); MU.EDERA.append((c_[0], c_[1], c_[2], rg.uniform(.35, .85), rg.uniform(0, 6.28), 1))
                m.quad('selciato', F(0, y+.02, -sp/2), F(d, y+.02, -sp/2), F(d, y+.02, sp/2), F(0, y+.02, sp/2), (.8, .77, .72))
            m.coperture.append(([F(0, 0, -sp/2)[::2], F(d, 0, -sp/2)[::2], F(d, 0, sp/2)[::2], F(0, 0, sp/2)[::2]], y))
            cime += [(a, y, yb), (b, y, yb)]; GIRO['attivo'] and GIRO['cime'].append((a, b, y+(1.3 if merl else 0)))
    chiuso = math.dist(P[0], P[-1]) < .1
    for v in (P[:-1] if chiuso else P[1:-1]):       # raccordo tondo negli angoli: nessuno spiraglio fra un tratto e l'altro
        if any(P_.distance(Point(v)) < .3 for P_ in GIRO.get('dentro', [])): continue
        q = [(y, yb) for p, y, yb in cime if math.dist(p, v) < .1]
        if len(q) > 1: yt, yb = max(k[0] for k in q), min(k[1] for k in q); m.tornito(mat, tuple(v), [(sp/2, yb), (sp/2, yt+(.9 if merl else 0)), (0, yt+(.9 if merl else 0))], 18, col)

def tangente(p, *linee):
    """direzione del muro nel punto p (bisettrice nei nodi) e punto piu' vicino sul tracciato, in metri"""
    p = np.array(M(p), float); best = None
    for l in linee:
        Q = [np.array(M(q), float) for q in l]
        for k, (A, B) in enumerate(zip(Q, Q[1:])):
            L = np.hypot(*(B-A)); u = (B-A)/L; t = min(max((p-A)@u, 0), L); c = A+u*t; d = np.hypot(*(p-c))
            if best is None or d < best[0]-1e-6:
                w = u
                if t < 1.5 and k > 0: v = Q[k-1]; e = (A-v)/np.hypot(*(A-v)); w = u+e
                if t > L-1.5 and k+2 < len(Q): v = Q[k+2]; e = (v-B)/np.hypot(*(v-B)); w = u+e
                best = (d, w/np.hypot(*w), c)
    return best[1], best[2]
def angolo(p, *linee): u, c = tangente(p, *linee); return math.atan2(u[1], u[0]), c

def torre_tonda(m, p, r, alt, mat='pietra', col=PI, y0=None, scarpa=.6):
    x, z = M(p); g = float(T(x, z)) if y0 is None else y0; alt += GIRO['alza'].get(_chiave(x, z), 0)
    m.tornito(mat, (x, z), [(r+scarpa+.5, g-6), (r+scarpa, g), (r, g+alt*.3), (r, g+alt-1.0), (r+.45, g+alt-.3), (r+.45, g+alt+.5)], 36, col)
    m.tornito('selciato', (x, z), [(r+.4, g+alt+.5), (0, g+alt+.5)], 36, (.75, .72, .68))
    k = max(6, int(2*math.pi*(r+.2)/1.9))
    for i in range(k):
        t = 2*math.pi*i/k; F = telaio((x+(r+.2)*math.cos(t), 0, z+(r+.2)*math.sin(t)), (-math.sin(t), math.cos(t))); m.box(mat, F, -.48, .48, g+alt+.5, g+alt+1.8, -.22, .25, col)
    for i in range(5):
        t = 2*math.pi*i/5+.4; F = telaio((x+r*math.cos(t), 0, z+r*math.sin(t)), (-math.sin(t), math.cos(t))); m.box('buio', F, -.12, .12, g+alt*.55, g+alt*.55+1.3, -.1, .06)
    m.coperture.append((list(Point(x, z).buffer(r, 6).exterior.coords)[:-1], g+alt)); _segna(m, x, z); return g

def porta(m, p, dirz, w=7.5, alt=16, luce=3.4, prof=7.0, mat='pietra', band=True, nome=''):
    """porta turrita passante"""
    x, z = M(p); alt += GIRO['alza'].get(_chiave(x, z), 0); u = np.array(dirz, float); u /= np.hypot(*u); g = float(T(x, z)); F = telaio((x, 0, z), u); v = np.array([-u[1], u[0]])
    P = lambda a, b: F(a, 0, b)[::2]; got = any(q in nome for q in ('Quarda', 'Colombo', 'Erbe', 'Pescheria', 'Molo'))      # verso il porto: archetti acuti come sulla Torretta (ipotesi, vedi RIFERIMENTI.md)
    for a, s in ((-prof/2, -1), (prof/2, 1)):
        ap = [dict(s0=w/2-luce/2, s1=w/2+luce/2, y0=g-.3, ys=g+3.2, tipo='acuto', prof=prof/2, n=12, mostra='pietra', col_mostra=PI, ao_mostra=.62)]
        f = [(g-2, g+6.6, mat, PI, ap), (g+6.6, g+alt, mat, PI, [dict(s0=w/2+k-.35, s1=w/2+k+.35, y0=g+9.5, ys=g+11, tipo='tondo', prof=.6, fondo='buio') for k in (-1.7, 1.7)])]
        muro(m, P(a, -w/2), P(a, w/2), g-2, f, [], mat, PI, tuple(u*s))
    for b, s in ((-w/2, -1), (w/2, 1)): muro(m, P(-prof/2, b), P(prof/2, b), g-2, [(g-2, g+alt, mat, PI, [])], [], mat, PI, tuple(v*s))
    m.box(mat, F, -prof/2-.35, prof/2+.35, g+alt-.3, g+alt+.6, -w/2-.35, w/2+.35, PI, fondo=True)
    for a0, b0, uu, L in ((-prof/2-.35, -w/2-.35, u, prof+.7), (-prof/2-.35, w/2+.0, u, prof+.7), (-prof/2, -w/2-.35, v, w+.7), (prof/2+.35, -w/2-.35, v, w+.7)):
        MU.merlatura(m, telaio(F(a0, 0, b0), uu), L, g+alt+.6, 0, .4, mat, PI, MU.semi(a0, b0, L))
    MU.ornamenti(m, F, g, w, prof, alt, luce, nome, u, v, MU.semi(x, z, 3), got)
    if got: corona_gotica(m, [P(-prof/2, -w/2), P(prof/2, -w/2), P(prof/2, w/2), P(-prof/2, w/2)], g+alt-1.36, g+alt-.28, .175, mat, PI, MU.semi(x, z, 4))
    if 'Bellaria' in nome: MU.ponte_levatoio(m, F, g, prof, luce)
    if band: bandiera(m, (x, g+alt+.6, z), 7)
    m.coperture.append(([P(-prof/2, -w/2), P(prof/2, -w/2), P(prof/2, w/2), P(-prof/2, w/2)], g+alt)); _segna(m, x, z)

def bandiera(m, p, h, w=3.0):
    x, y, z = p; m.tornito('legno', (x, z), [(.06, y-.3), (.035, y+h)], 6, (.6, .5, .4)); m.tornito('pietra', (x, z), [(.26, y-.2), (.26, y+.30), (.20, y+.36), (0, y+.36)], 12, PI)      # l'asta sta in un ceppo di pietra sul pavimento
    F = telaio((x, y+h-1.9, z), (1, .25))      # palo di Savona: rosso al palo d'argento
    drappo(m, lambda a, b: F(a+.03, b, 0), w, lambda a: (0, 1.7), lambda t: (.92, .90, .84) if 1/3 < t < 2/3 else (.70, .05, .04), 27, 9, pali=True)      # palo verticale, come nella tarsia di Giuliano della Serra, 1504

def castello_nuovo(m):
    """Castello Nuovo (gia' S. Maria): nucleo a goccia, loggia del 1417 ad archi acuti, palacium e torre tonda del 1440 (Varaldo fig. 7)."""
    a, b = M((496, 1376)), M((569, 1422)); u = np.array(b)-a; L = np.hypot(*u); q = M((480, 1398)); g = 26.6
    F = telaio((a[0], 0, a[1]), u)
    s = 1 if np.dot(np.array([-u[1], u[0]]), np.array(q)-a) > 0 else -1
    edificio(m, F, 0, L, *(sorted((0, s*11))), g, 11.5, 'pietra', PI, 3, 'a', portico=[0, 1, 2, 3], passo=4.2, w=.95, hf=1.3, tipo='retto', giu=6)
    torre_tonda(m, (466, 1362), 8.2, 15.0, col=PI, y0=25.0)                                    # nucleo del 1213
    x, z = M((462, 1385)); _, y = torre_quadra(m, T, x, z, 8.5, 16, random.Random(4), 'pietra', PI, ang=.55, y0=25.5); bandiera(m, (x, y, z), 9, 4)
    p = M((497, 1494)); F2 = telaio((p[0], 0, p[1]), (.80, -.60)); edificio(m, F2, -1, 16, -5, 5, 26, 10, 'pietra', PI, 3, 'a', giu=6, passo=3.4, w=.85, hf=1.3)   # palacium
    torre_tonda(m, (482, 1504), 4.6, 15.5, y0=25.0)
    torre_tonda(m, (607, 1403), 7.0, 17.0, y0=21.0)
    cortina(m, [(488, 1346), (520, 1340), (560, 1358), (598, 1380), (605, 1397)], 9, 2.2, 'pietra', lato=1)
    cortina(m, [(607, 1410), (603, 1426), (560, 1455), (485, 1506)], 8.5, 2.2, 'pietra', lato=1); cortina(m, [(481, 1499), (452, 1452), (436, 1415), (446, 1372), (462, 1346), (490, 1345)], 9.5, 2.2, 'pietra', lato=1)
    x, z = M((437, 1424)); torre_quadra(m, T, x, z, 6.5, 14.5, random.Random(8), 'pietra', PI, ang=.4, celle=False)

def san_giorgio(m):
    c = [(742, 1150), (752, 1110), (772, 1076), (840, 1062), (851, 1074)]; c2 = [(856, 1085), (826, 1128), (802, 1146), (742, 1150)]; cortina(m, c, 9, 2.0, 'pietra', lato=-1)
    cortina(m, c2, 9, 2.0, 'pietra', lato=-1)
    torre_tonda(m, (854, 1080), 6.2, 17, y0=17.0)
    for p, l, h in (((802, 1142), 6.5, 17), ((772, 1080), 5.5, 14), ((744, 1148), 6.0, 15)):
        an, (x, z) = angolo(p, c, c2); torre_quadra(m, T, x, z, l, h, random.Random(int(l*9)), 'pietra', PI, ang=an, celle=False)
    x, z = M((800, 1106)); F = telaio((x, 0, z), (.86, -.5)); edificio(m, F, -9, 9, -4, 4, 20, 8, 'muratura', PI, 2, 'a', giu=5)
    x, z = M((788, 1100)); _, y = torre_quadra(m, T, x, z, 7.5, 24, random.Random(3), 'pietra', PI, ang=-.5); bandiera(m, (x, y, z), 8, 3.6)

def sperone(m):
    import sperone as SPE; SPE.costruisci(m, T, sys.modules[__name__])

def mura(m):
    TUTTE = (MURA_TERRA, MURA_NORD, MURA_PORTO, MURA_LEVANTE, MURA_PONENTE); d = {'Porta della Foce': (-1, .3), 'Porta Bellaria': (-1, 0), 'Porta San Giovanni': (-.55, -.83), 'Porta della Quarda': (.8, -.55), 'Porta di piazza Colombo': (1, 0), 'Porta delle Erbe': (1, -.15), 'Porta della Pescheria': (.88, -.47), 'Porta del Molo': (.75, .55)}
    sal = []; dirz = {}
    for k, p in PORTE.items():       # la porta sta di traverso al muro, che le entra nei fianchi e lascia libero solo il passaggio
        u, _ = tangente(p, *((MURA_TERRA,) if 'Foce' in k else TUTTE)); n = np.array([-u[1], u[0]]); n = n if n@np.array(d[k]) > 0 else -n; dirz[k] = tuple(n); v = np.array([-n[1], n[0]]); c = np.array(M(p), float); sal.append([c+n*a+v*b for a, b in ((-4.2, -2.1), (4.2, -2.1), (4.2, 2.1), (-4.2, 2.1))])
    cortina(m, MURA_TERRA, 9.5, lato=1, salti=sal, verde=.26); cortina(m, MURA_NORD, 9.0, lato=1, salti=sal, verde=.24); cortina(m, MURA_PORTO, 10.0, 2.0, 'pietra', lato=1, salti=sal)
    cortina(m, MURA_LEVANTE, 8.0, lato=-1); cortina(m, MURA_PONENTE, 7.0, lato=-1, salti=sal)
    for q, al in (((206, 1508), 11), ((236, 1601), 12), ((330, 1645), 11.5)): an, (x, z) = angolo(q, MURA_PONENTE); torre_quadra(m, T, x, z, 6.4, al, random.Random(int(q[0])), 'pietra', PI, 'pietra', PI, ang=an, zoccolo=.4)      # "antica cinta di mura e torri" del lato sud (SSSP XXX, 1959); numero e posto ipotetici
    for k, p in PORTE.items(): porta(m, p, dirz[k], alt=17 if 'Giovanni' in k or 'Pescheria' in k else 13.5, w=7 if 'Foce' not in k else 6.4, nome=k)
    for i, p in enumerate(TORRI_MURA):
        assert min(math.dist(M(p), M(q)) for q in PORTE.values()) > 10, p
        an, (x, z) = angolo(p, *TUTTE); torre_quadra(m, T, x, z, 6.2, random.Random(i+50).uniform(13.5, 16.5), random.Random(i), 'muratura' if i % 3 else 'pietra', PI, 'muratura', PI, ang=an, celle=False, zoccolo=.5, gotica=LineString(MURA_PORTO).distance(Point(p)) < 5)
    x, z = M((95, 1262)); torre_quadra(m, T, x, z, 8.5, 21, random.Random(77), 'pietra', PI, celle=False)               # torre grande delle lizze
    x, z = M((862, 436)); x += .8*math.cos(.233); z += .8*math.sin(.233); g, y = torre_quarda(m, T, x, z, 6.0, 23, ang=.233); _segna(m, x, z); bandiera(m, (x, y+.1, z), 7.5, 3.6)   # Quarda (Torretta)
    # San Paolo: baluardo; faro del molo
    x, z = M((1398, 1034)); torre_quadra(m, T, x, z, 6.0, 20, random.Random(9), 'pietra', PI, ang=.5, celle=True, y0=1.8)
    x2 = telaio((x, 0, z), (1, 0)); m.box('pietra', x2, -5, 5, -3, 4.0, -5, 5, PI); m.tornito('ferro', (x, z), [(.9, 22.5), (1.0, 22.7), (1.0, 24.2), (0, 25.4)], 8)

def arsenale(m):
    """Arsenale di Marina ai piedi della rupe (B7, 'D'), con tre torri (veduta 1507); interno in arsenale.py."""
    P = [(802, 1146), (893, 1288), (764, 1375), (683, 1432), (562, 1275)]
    cortina(m, P, 6.2, 1.5, 'muratura', lato=-1, salti=[((726, 1402), 5), ((817, 1170), 3.1)])
    for p, l in (((893, 1288), 7.5), ((764, 1375), 6.0), ((683, 1432), 5.5)):
        x, z = M(p); torre_quadra(m, T, x, z, l, 12.5, random.Random(int(l*7)), 'muratura', PI, 'muratura', PI, ang=.98, celle=False)
    import arsenale as ars; ars.costruisci(m, T, edificio); porta(m, ars.PORTA, tuple(ars.W), 6.4, 9.5, 3.2, 4.4, 'muratura')     # porta custodita ai piedi di S. Giorgio

# ============================================================ CHIESE E PALAZZI
def abside_tonda(m, F, g, L, r, alt, mat, col):
    K = 10
    for i in range(K):
        t0, t1 = -math.pi/2+math.pi*i/K, -math.pi/2+math.pi*(i+1)/K; q = lambda t, r_: F(L-.05+r_*math.cos(t), 0, r_*math.sin(t))[::2]
        tm = (t0+t1)/2; n = np.array(F(math.cos(tm), 0, math.sin(tm))[::2])-np.array(F(0, 0, 0)[::2]); A_, B_ = q(t0, r), q(t1, r); LL = math.dist(A_, B_)
        muro(m, A_, B_, g-6, [(g-6, g+alt*.72, mat, col, [dict(s0=LL/2-.3, s1=LL/2+.3, y0=g+alt*.3, ys=g+alt*.55, tipo='acuto', prof=.3, fondo='vetrata')] if i in (2, 5, 7) and LL > .8 else [])], [], mat, col, tuple(n))
        C_, D_ = q(t0, r+.3), q(t1, r+.3); e = F(L, 0, 0); m.tri('tetto', (D_[0], g+alt*.72, D_[1]), (C_[0], g+alt*.72, C_[1]), (e[0], g+alt*.98, e[2]))

def chiesa(m, A, B, larg, alt, campanile=None, mat='pietra', col=PI, abside=True, aisles=.3, facc='strisce', quota=None):
    """chiesa: A = centro facciata, B = verso l'abside (px pianta); quota = piano della chiesa, se non lo decide il terreno"""
    a, b = np.array(M(A)), np.array(M(B)); u = b-a; L = np.hypot(*u); u /= L; g = max(float(T(*a)), float(T(*b))*.5+float(T(*a))*.5) if quota is None else quota
    F = telaio((a[0], 0, a[1]), u); w = larg/2; wn = w*(1-aisles)
    edificio(m, F, .5, L, -wn, wn, g, alt, mat, col, 1, 'a', pend=.6, passo=4.6, w=.9, hf=3.4, tipo='acuto', aperto=(0, 0, 0, 0), giu=5)
    for s in (-1, 1):
        muro(m, F(0, 0, s*wn)[::2], F(L, 0, s*wn)[::2], g+alt*.62, [(g+alt*.62, g+alt*.98, mat, col, [dict(s0=L*(i+.5)/6-.4, s1=L*(i+.5)/6+.4, y0=g+alt*.68, ys=g+alt*.83, tipo='acuto', prof=.3, fondo='vetrata') for i in range(6)])], [], mat, col, tuple(np.array([-u[1], u[0]])*s*1.0), prof=.3) if False else None
        q = sorted((s*wn, s*w)); edificio(m, F, .7, L-1, q[0], q[1], g, alt*.52, mat, col, 1, 'a', pend=.01, passo=4.6, w=.85, hf=alt*.24, tipo='acuto', giu=5, sporto=.2)
        y = alt*.52; verso(m, 'tetto', [F(.6, g+y+.05, s*(w+.35)), F(L-.8, g+y+.05, s*(w+.35)), F(L-.8, g+y+(w-wn)*.42, s*wn), F(.6, g+y+(w-wn)*.42, s*wn)], (0, 1, 0), BI)
        for e in (.65, L-.95): m.tri(mat, F(e, g+y, s*w), F(e, g+y, s*wn), F(e, g+y+(w-wn)*.42, s*wn), col)
        n = tuple(np.array([-u[1], u[0]])*s)
        for i in range(6):
            c = L*(i+.5)/6; k = arco(c-.42, c+.42, g+alt*.84, 'acuto', 6); pts = [F(c-.42, g+alt*.68, s*(wn+.03))]+[F(x, y_, s*(wn+.03)) for x, y_ in k]+[F(c+.42, g+alt*.68, s*(wn+.03))]; m.fan('buio', pts)
    nn = tuple(-u); P = lambda b: F(0, 0, b)[::2]; col1 = wn+.3
    ap = [dict(s0=w-1.15, s1=w+1.15, y0=g-.2, ys=g+3.1, tipo='acuto', prof=.45, fondo='porta', mostra='marmo', col_mostra=MA, n=12)]
    muro(m, P(-w), P(w), g-3, [(g-3, g+alt*.52, facc, BI, ap)], [(0, g+alt*.55), (w-col1, g+alt*.55+(w-col1)*.42), (w-col1+.01, g+alt*.55), (w+col1-.01, g+alt*.55), (w+col1, g+alt*.55+(w-col1)*.42), (2*w, g+alt*.55)], facc, BI, nn)
    L2 = 2*col1
    for y in (.66, .72, .78, .84): m.box('ferro', F, .36, .38, g+alt*y, g+alt*y+.03, -.55, .55, (.16, .15, .14))      # il telaio di ferro dei vetri
    m.box('ferro', F, .355, .385, g+alt*.62, g+alt*.8+.8, -.02, .02, (.16, .15, .14))
    muro(m, P(-col1), P(col1), g+alt*.52, [(g+alt*.52, g+alt+.3, facc, BI, [dict(s0=L2/2-.55, s1=L2/2+.55, y0=g+alt*.62, ys=g+alt*.8, tipo='acuto', prof=.4, fondo='vetrata')])], [(0, g+alt+.3), (L2/2, g+alt+.3+col1*.62), (L2, g+alt+.3)], facc, BI, nn)
    m.quad(facc, F(0, g-2, -w), F(.8, g-2, -w), F(.8, g+alt*.55, -w), F(0, g+alt*.55, -w)); m.quad(facc, F(0, g-2, w), F(.8, g-2, w), F(.8, g+alt*.55, w), F(0, g+alt*.55, w))
    for s in (-1, 1): m.quad(facc, F(0, g+alt*.5, s*col1), F(.8, g+alt*.5, s*col1), F(.8, g+alt+.3, s*col1), F(0, g+alt+.3, s*col1))
    if abside:
        abside_tonda(m, F, g, L, wn*.82, alt, mat, col)
    if campanile:
        a_, b_, l, h, cusp = campanile; c = F(a_, 0, b_); torre_quadra(m, T, c[0], c[2], l, h, random.Random(int(h)), 'mattone', (1, .95, .9), 'pietra', PI, ang=math.atan2(u[1], u[0]), tetto=cusp, zoccolo=.3, y0=g)
        for i in (-1, 1):
            for j in (-1, 1): q = F(a_+i*l/2, 0, b_+j*l/2); m.tornito('marmo', (q[0], q[2]), [(.36, g+h), (.36, g+h+1.6), (0, g+h+4.4)], 6, MA)
        m.tornito('ferro', (c[0], c[2]), [(.05, g+h+cusp), (.05, g+h+cusp+2.2)], 5); m.box('ferro', telaio((c[0], 0, c[2]), u), -.6, .6, g+h+cusp+1.3, g+h+cusp+1.4, -.05, .05)

def convento(m, p, dirz, a, b, alt=7.5, col=(.97, .88, .74), quota=None, giu=5, zoc=None):
    x, z = M(p); F = telaio((x, 0, z), dirz); g = float(T(x, z)) if quota is None else quota; d = 6.0
    edificio(m, F, 0, a, 0, d, g, alt, 'intonaco', col, 2, 'a', giu=giu, zoccolo=zoc, portico=[2]); edificio(m, F, 0, a, b-d, b, g, alt, 'intonaco', col, 2, 'a', giu=giu, zoccolo=zoc, portico=[0])
    edificio(m, F, 0, d, d, b-d, g, alt-.3, 'intonaco', col, 2, 'b', giu=giu, zoccolo=zoc, portico=[1]); edificio(m, F, a-d, a, d, b-d, g, alt-.3, 'intonaco', col, 2, 'b', giu=giu, zoccolo=zoc, portico=[3])

def blocco(m, c, dirz, a, b, alt, mat, col, piani=2, **k):
    x, z = M(c); F = telaio((x, 0, z), dirz); g = max(float(T(*F(i*a/2, 0, j*b/2)[::2])) for i in (-1, 1) for j in (-1, 1))*.6+float(T(x, z))*.4
    edificio(m, F, -a/2, a/2, -b/2, b/2, g, alt, mat, col, piani, 'a' if a >= b else 'b', giu=6, **k)

def altri(m):
    import sandomenico; sandomenico.costruisci(m, T, sys.modules[__name__])                             # S. Domenico il Vecchio, dagli scavi
    chiesa(m, (388, 750), (306, 752), 19, 14.5, (36, 13, 5.4, 27, 10.5), mat='mattone', col=(1, .95, .9))         # S. Francesco (sito del Duomo attuale)
    convento(m, (312, 690), (1, .0), 30, 21)
    chiesa(m, (352, 306), (396, 268), 15, 12, (22, -10, 5, 22, 9))                                     # S. Giovanni
    import brandale; brandale.piazza(m, T, chiesa, edificio); import giustizia; giustizia.palazzo(m, T)
    # le due logge di piazza della Maddalena, una per conversare e una per giocare (Abate): forma e lato ipotetici
    blocco(m, (537, 594.5), (1, 0), 7.5, 6, 9.0, 'intonaco', (1, .90, .72), 2, portico=[0, 2], bifora=True, w=1.2, hf=1.8, passo=3.2); blocco(m, (571.5, 645), (-.394, .919), 10, 6.5, 9.4, 'intonaco2', (1, .86, .74), 2, portico=[0, 2], bifora=True, w=1.2, hf=1.8, passo=3.2)
    # la loggia del gioco: due tavoli fra gli archi, nell'altra le panche di chi conversa
    import gioco
    def stanza(c, v, a, b): x, z = M(c); F = telaio((x, 0, z), v); return F, max(float(T(*F(i*a/2, 0, j*b/2)[::2])) for i in (-1, 1) for j in (-1, 1))*.6+float(T(x, z))*.4+.05
    F, g = stanza((571.5, 645), (-.394, .919), 10, 6.5); gioco.tavolo(gioco.MADDALENA, lambda a, y, b: F(a-2.3, y, b), g, seme=4); gioco.tavolo(gioco.MADDALENA, lambda a, y, b: F(-b+2.5, y, a), g, seme=9)
    F, g = stanza((537, 594.5), (1, 0), 7.5, 6); gioco.conversazione(gioco.MADDALENA, F, g)
    import sangiacomo, costa; sangiacomo.costruisci(m, T, sys.modules[__name__]); costa.costruisci(m, T, sys.modules[__name__])                               # S. Giacomo in Valloria, esistente
    d = (.70, -.714)
    blocco(m, (337, 1481), d, 34, 11, 11.5, 'intonaco', (1, .88, .72), 3, portico=[2, 0], bifora=True, w=1.35, hf=2.1, passo=3.8)    # Palazzo Vescovile con loggia
    x, z = M((318, 1504)); torre_quadra(m, T, x, z, 6.2, 20, random.Random(21), 'pietra', PI, ang=-.79)
    blocco(m, (335, 1556), (.72, .69), 17, 9, 8.5, 'muratura', PI, 2)
    blocco(m, (424, 1466), (.55, .83), 13, 8, 7.5, 'intonaco2', (1, .93, .8), 2)
    blocco(m, (470, 1262), (.55, -.83), 44, 10, 10.5, 'intonaco', (.98, .9, .78), 3, portico=[2], passo=3.4)  # Ospedale Grande della Misericordia
    blocco(m, (372, 1432), (.16, -.99), 20, 9, 9, 'mattone', (1, .95, .9), 2, passo=3.4); blocco(m, (386, 1374), (.3, -.95), 16, 9, 9, 'intonaco', (.98, .86, .7), 2)        # S. Paolo, SS. Crispino e Crispiniano
    # i dieci oratori delle confraternite lungo il pendio di ponente (Zona Oratori)
    pth = LineString(M([(212, 1395), (232, 1440), (262, 1487), (300, 1527), (330, 1546)]))
    for i in range(10):
        s = pth.length*(i//2+.5)/5; p, q = pth.interpolate(s), pth.interpolate(min(s+1, pth.length)); v = np.array([q.x-p.x, q.y-p.y]); v /= np.hypot(*v); n = np.array([-v[1], v[0]])*(1 if i % 2 else -1)
        c = np.array([p.x, p.y])+n*9.5; F = telaio((c[0], 0, c[1]), n); g = float(T(*c))+.3; col = R.choice([(1, .9, .74), (.98, .82, .68), (1, .95, .86)])
        edificio(m, F, -6.5, 6.5, -3.6, 3.6, g, 6.4, R.choice(['intonaco', 'muratura', 'intonaco2']), col, 1, 'a', passo=4.2, w=.75, hf=1.9, giu=6)
        e = F(-5.8, 0, 2.9); m.box('mattone', telaio((e[0], 0, e[2]), n), -.8, .8, g+6, g+9.4, -.35, .35, (1, .95, .9)); m.box('buio', telaio((e[0], 0, e[2]), n), -.35, .35, g+7.2, g+8.6, -.37, .37)
    # oltre porta Bellaria, dalla descrizione di Giordano: S. Brigida, ponte delle Pile, S. Agostino oltre il Letimbro
    import fiume; fiume.ponte(m); chiesa(m, (-574, 1118), (-574, 1080), 9, 8.5, None, abside=True); chiesa(m, (-848, 1226), (-912, 1220), 14, 12, (24, 9.6, 4.6, 21, 8), mat='mattone', col=(1, .95, .9)); convento(m, (-938, 1090), (1, 0), 30, 22)
    import chiese_minori; chiese_minori.costruisci(m, T, sys.modules[__name__])      # S. Agostino alla Quarda, S. Andrea, S. Erasmo, S. Nicolo' e i magazzini del molo: in fondo, per non spostare le estrazioni di prima
    # manca il Palazzo Della Rovere (Sangallo, dal 1495)

def main():
    m = Maglia(); info = cattedrale(m); m.salva('cattedrale')
    f = Maglia(); fortezza(f, (castello_nuovo, san_giorgio, sperone, mura, arsenale)); f.salva('fortificazioni'); MU.salva(TMP)
    a = Maglia(); altri(a); a.salva('chiese'); import gioco; gioco.BRANDALE.salva('gioco_brandale'); gioco.MADDALENA.salva('gioco_maddalena'); json.dump(info, open(os.path.join(TMP, 'cattedrale.json'), 'w'))

if __name__ == '__main__': main()
