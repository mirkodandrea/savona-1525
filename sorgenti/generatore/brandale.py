"""Piazza del Brandale. Confronto fra i documenti (N. Russo, 1936; O. Giordano e A. Abate, primo Cinquecento) e gli edifici di oggi:
torre 'perforata' su sei archi acuti aperti al transito (due sui lati lunghi, uno sui corti: ancora leggibili), palazzo degli Anziani a sinistra con la loggia
dei popolari e le storie dei Romani dipinte in facciata, S. Pietro il Vecchio sul lato destro, loggetta del 1484, grande olmo (impacchetta.py), pozzo."""
import math, random
import numpy as np
from maglia import muro, telaio, alt_arco
from torri import torre_quadra, blocco, _filare, _ghiera, PIE, LEG
from rifiniture import parete
TX, TZ, L0 = 75.0, -332.5, 7.6; ALT = 49.6            # centro, lato della base, altezza prima del taglio del 1552 (m)
PO = (.93, .90, .85); X1, Z0, Z1, PROF = 79.0, TZ+L0/2-.03, TZ+L0/2+7.6, 12.6   # palazzo: fronte a levante
OLMO, POZZO = (88.2, -322.6), (85.2, -332.2)

def anello(m, P, n, r=.13):
    u = np.array([-n[1], 0, n[0]]); N = np.array([n[0], 0, n[1]]); P = np.array(P); f = lambda a, R: tuple(P+N*.05+u*R*math.cos(a)+np.array([0, R*math.sin(a)-r, 0]))
    for i in range(10):
        a, b = 2*math.pi*i/10, 2*math.pi*(i+1)/10; q = [f(a, r-.02), f(b, r-.02), f(b, r+.02), f(a, r+.02)]; m.quad('ferro', *q); m.quad('ferro', *q[::-1])
    blocco(m, 'ferro', P-u*.03-N*.02, u*.06, N*.08, (0, .08, 0), (1, 1, 1))

def torre(m, T, g):
    s = L0/2; rg = random.Random(1302); P = [(TX-s, TZ-s), (TX+s, TZ-s), (TX+s, TZ+s), (TX-s, TZ+s)]; sp = 1.15; yv, yc = g+8.3, g+15.6
    for i in range(4):
        A, B = P[i], P[(i+1) % 4]; n = ((A[0]+B[0])/2-TX, (A[1]+B[1])/2-TZ); d = math.hypot(*n); n = (n[0]/d, n[1]/d); lungo = abs(n[0]) > .5
        w, cc, ys = (2.2, (L0/2-1.5, L0/2+1.5), g+5.3) if lungo else (3.5, (L0/2,), g+4.3)
        ar = [dict(s0=c-w/2, s1=c+w/2, y0=g-.2, ys=ys, tipo='acuto', prof=sp, soglia=False, mostra='pietra', col_mostra=PIE, n=14) for c in cc]
        fi = [dict(s0=c-.5, s1=c+.5, y0=g+10.4, ys=g+12.5, tipo='acuto', prof=.45, fondo='vetro', ricco=True, mostra='marmo', col_mostra=PIE, davanzale='marmo') for c in cc]
        muro(m, A, B, g-2.5, [(g-2.5, g-.2, 'pietra', PO, []), (g-.2, yv, 'pietra', PO, ar), (yv, yc, 'pietra', PO, fi)], [], 'pietra', PO, n)
        I = lambda z: (z[0]+(TX-z[0])*sp/s, z[1]+(TZ-z[1])*sp/s)
        muro(m, I(A), I(B), g-.2, [(g-.2, yv, 'pietra', tuple(v*.85 for v in PO), [dict(o, s0=o['s0']-sp, s1=o['s1']-sp, prof=.02) for o in ar])], [], 'pietra', PO, (-n[0], -n[1]), ao=.55)
        L, q = parete(A, B, n); u = q(1, 0, 0)-q(0, 0, 0); N = q(0, 0, 1)-q(0, 0, 0)
        for y, h, d_ in ((yv+.35, .16, .08), (g+14.1, .14, .07), (yc-.2, .24, .20)): _filare(m, q, u, N, -d_, L+d_, y, h, d_, 'pietra', PIE, rg)
        for c in cc:              # cunei che seguono l'arco acuto: due rami centrati sull'imposta opposta
            K = 9
            for e in (-1, 1):
                for k in range(K):
                    a, b = math.pi/3*k/K+.012, math.pi/3*(k+1)/K-.012; R0, R1 = w+.01, w+.36+rg.uniform(-.03, .03); f = lambda t, r: q(c+e*(r*math.cos(t)-w/2), ys+r*math.sin(t), .045); z = [f(a, R0), f(b, R0), f(b, R1), f(a, R1)]
                    v = np.cross(z[1]-z[0], z[2]-z[0]); m.quad('pietra', *map(tuple, z if v@N > 0 else z[::-1]), tuple(v_*rg.uniform(.78, 1.04) for v_ in PIE))
            for e in (-1, 1): blocco(m, 'pietra', q(c+e*(w/2+.02)-.02-(.3 if e < 0 else 0), ys-.16, -.03), u*.34, N*.14, (0, .16, 0), PIE)
        for _ in range(26):
            x, y = rg.uniform(.1, L-.8), rg.uniform(g+8.9, yc-.7); w_ = rg.uniform(.35, .7)
            if all(abs(x+w_/2-c) > .5+w_/2+.3 or y > g+13.6 or y < g+9.8 for c in cc): blocco(m, 'pietra', q(x, y, -.02), u*w_, N*rg.uniform(.035, .06), (0, rg.uniform(.22, .32), 0), tuple(v*rg.uniform(.78, 1.05) for v in PIE))
        if n[0] > .5:             # levante, verso la piazza: anelli per i cavalli, sedile basso, Madonna del 1513
            for x in (.55, L/2, L-.55): anello(m, q(x, g+1.75, 0), n)
            for a, b in ((.12, .95), (L-.95, L-.12)): blocco(m, 'marmo', q(a, g-.1, -.02), u*(b-a), N*.42, (0, .55, 0), (.88, .85, .8))
            y0, y1 = g+21.8, g+25.7; k = .2+.10; a, b = L/2-1.3, L/2+1.3; Q = lambda x, y, d: tuple(q(x, y, d-.2)); sx = Q(a, 0, 0)[2] < Q(b, 0, 0)[2]
            z = [Q(b if sx else a, y0, k), Q(a if sx else b, y0, k), Q(a if sx else b, y1, k), Q(b if sx else a, y1, k)]; m.quadro('madonna_torre', *z)
            for x, w_ in ((a-.16, .16), (b, .16)): blocco(m, 'pietra', q(x, y0-.15, -.25), u*w_, N*.42, (0, y1-y0+.3, 0), PIE)
            for y in (y0-.16, y1): blocco(m, 'pietra', q(a-.22, y, -.25), u*(b-a+.44), N*.48, (0, .16, 0), PIE)
    # volta della loggia e porta della scala, sul fianco del palazzo
    e = s-sp+.02; c4 = [(TX-e, TZ-e), (TX+e, TZ-e), (TX+e, TZ+e), (TX-e, TZ+e)]
    for i in range(4): j = (i+1) % 4; m.tri('pietra', (c4[i][0], yv-.55, c4[i][1]), (c4[j][0], yv-.55, c4[j][1]), (TX, yv+.35, TZ), (.72, .69, .65), .45)
    m.quad('selciato', *[(x, g+.05, z) for x, z in [(TX-s, TZ-s), (TX-s, TZ+s), (TX+s, TZ+s), (TX+s, TZ-s)]], (.86, .83, .78), .6)
    F = telaio((TX, 0, Z0), (1, 0), (0, -1)); m.box('pietra', F, -.75, .75, g, g+2.5, 0, .10, PIE, .5); m.box('legno', F, -.55, .55, g, g+2.2, .08, .16, (.5, .38, .28), .5)
    # sopra, il fusto: la parte tagliata nel 1552 e' ricostruita per ipotesi
    alt = ALT-15.6; torre_quadra(m, T, TX, TZ, 7.2, alt, random.Random(515), 'mattone', (1, .95, .90), 'pietra', PO, zoccolo=.10, y0=yc)
    hp = alt*.90/max(1, int(alt*.90//5.5)); yb = g+ALT-hp+.45
    m.tornito('ferro', (TX, TZ), [(.68, yb+1.15), (.62, yb+1.30), (.50, yb+1.62), (.44, yb+2.05), (.36, yb+2.28), (0, yb+2.36)], 20, (1.5, 1.15, .7)); m.tornito('ferro', (TX, TZ), [(0, yb+1.25), (.60, yb+1.16)], 20, (.5, .4, .3)); F = telaio((TX, 0, TZ), (1, 0)); m.box('legno', F, -2.9, 2.9, yb+2.34, yb+2.62, -.13, .13, LEG)
    # la banderuola di rame sta nel visualizzatore (web/src/banderuola.js): una lamiera sottile qui perderebbe i bordi nella compressione

def vessillo(m, y):
    """stendardo girevole di rame, che prese il posto dell'aquila imperiale: lamiera sbalzata col palo di Savona, due code, cerniere sull'asta, croce in cima (forma ipotetica)"""
    from navi import palo
    R = (.15, .33, .26); S_ = (.40, .20, .10); U = np.array([.84, 0, .54]); N = np.array([-.54, 0, .84]); O = np.array([TX, y, TZ]); f = lambda a, h, d=0.: tuple(O+U*a+N*d+np.array([0, h, 0]))
    palo(m, f(0, -.5), f(0, 7.3), .085, .05, (.55, .52, .5), 'ferro', 8); L, h0, h1 = 3.1, 4.3, 6.35; hm = (h0+h1)/2
    a0, X1_, e = .12, 1.75, (h1-h0)/2                       # campo pieno fino a X1_, poi due code curve
    onda = lambda a, h: .13*math.sin(a*1.9+.3+.35*(h-hm))*(a/L)**.8
    orlo_ = lambda a: e*(1-.05*math.sin(math.pi*min(a/X1_, 1)))*(1-.34*max(0, (a-X1_)/(L-X1_))**1.6)          # profilo esterno
    taglio = lambda a: 0. if a <= X1_ else orlo_(a)*(1-(1-((a-X1_)/(L-X1_)))**.62)                              # profilo interno delle code
    g_ = lambda a, h, d=0.: f(a, h, onda(a, h)+d)
    def nor(a, h, o): t = 1e-2; v = np.cross(np.subtract(g_(a+t, h), g_(a-t, h)), np.subtract(g_(a, h+t), g_(a, h-t))); v /= np.linalg.norm(v); return tuple(v*(o if v@N > 0 else -o))
    def tinta(a, h, base):  # verderame piu' chiaro in basso e verso le code, rame scoperto vicino all'asta
        k = .5+.5*math.sin(a*1.7+h*1.1)*math.sin(h*1.9-a*.8); w = max(0., 1-a/1.1)*.45; return tuple((x*(.90+.16*k))*(1-w)+y_*w for x, y_ in zip(base, S_))
    def lamina(lo, hi, u0, u1, nx, ny, d, base):
        for i in range(nx):
            A, B = u0+(u1-u0)*i/nx, u0+(u1-u0)*(i+1)/nx
            for k in range(ny):
                q = [(x, lo(x)+(hi(x)-lo(x))*(k+z)/ny) for x, z in ((A, 0), (B, 0), (B, 1), (A, 1))]; c = tinta((A+B)/2, (q[0][1]+q[2][1])/2, base)
                for o in (1, -1): X = [g_(*p, o*d) for p in q]; ns = [nor(*p, o) for p in q]; fl = np.cross(np.subtract(X[1], X[0]), np.subtract(X[2], X[0]))@N*o < 0; X, ns = (X[::-1], ns[::-1]) if fl else (X, ns); m.quad('ferro', *X, c, -1., ns)
    for s in (-1, 1): lamina(lambda a: hm+min(s*taglio(a), s*orlo_(a)), lambda a: hm+max(s*taglio(a), s*orlo_(a)), a0, L-.004, 72, 10, .010, R)
    pa, pb = .72, 1.28; lamina(lambda a: hm-orlo_(a)*.93, lambda a: hm+orlo_(a)*.93, pa, pb, 14, 18, .034, (.36, .37, .25))          # palo di Savona a sbalzo
    def filo(pt, r=.022): [palo(m, a, b, r, r, tuple(x*.6 for x in S_), 'ferro', 6) for a, b in zip(pt, pt[1:])]
    for x in (pa, pb): filo([g_(x, hm+orlo_(x)*.93*t) for t in np.linspace(-1, 1, 16)], .028)
    for s in (-1, 1):
        filo([g_(a, hm+s*orlo_(a)) for a in np.linspace(a0, L-.004, 73)], .034); filo([g_(X1_+(L-X1_)*t**1.5, hm+s*taglio(X1_+(L-X1_)*t**1.5)) for t in np.linspace(0, 1, 60)], .034)
        filo([f(.42*math.sin(t), (h0 if s < 0 else h1)+s*(.03+.16*(1-math.cos(t))+.05*math.sin(t*2))) for t in np.linspace(0, 3.1, 24)], .017)          # volute di sostegno
    filo([g_(.12, h) for h in np.linspace(h0, h1, 4)], .03)
    for h in (h0+.15, hm, h1-.15): m.tornito('ferro', (TX, TZ), [(.06, y+h-.09), (.115, y+h-.07), (.115, y+h+.07), (.06, y+h+.09)], 10, (.5, .47, .44))
    palo(m, f(0, hm), f(-1.0, hm), .035, .03, (.55, .52, .5), 'ferro', 6); b = f(-1.05, 0); m.tornito('ferro', (b[0], b[2]), [(0, b[1]+hm-.17), (.12, b[1]+hm-.12), (.17, b[1]+hm), (.12, b[1]+hm+.12), (0, b[1]+hm+.17)], 10, S_)      # contrappeso
    m.tornito('ferro', (TX, TZ), [(.05, y+7.0), (.10, y+7.06), (.20, y+7.22), (.20, y+7.30), (.10, y+7.46), (.03, y+7.52)], 14, (.95, .55, .14)); palo(m, f(0, 7.5), f(0, 8.25), .03, .02, (.95, .55, .14), 'ferro', 5); palo(m, f(-.22, 7.98), f(.22, 7.98), .024, .024, (.95, .55, .14), 'ferro', 5)

def palazzo(m, g, edificio):
    L = Z1-Z0; F = telaio((X1, 0, Z0), (0, 1), (-1, 0)); y1, y2, y3 = g+5.0, g+8.7, g+13.4; I = (.98, .90, .77); n = (1., 0.); rg = random.Random(1331)
    ap = [dict(s0=L*k-1.3, s1=L*k+1.3, y0=g-.2, ys=g+2.55, tipo='tondo', prof=.55, soglia=False, mostra='pietra', col_mostra=PIE, n=16) for k in (.265, .735)]
    bi = [dict(s0=L*k-.75, s1=L*k+.75, y0=y2+1.1, ys=y2+2.75, tipo='tondo', prof=.35, ricco=True, fondo='vetro', bifora=True, mostra='marmo', col_mostra=PIE, davanzale='marmo', n=12) for k in (.265, .735)]
    edificio(m, F, 0, L, 0, PROF, g, y3-g, 'intonaco', I, 3, 'a', giu=2.5, bifora=True, w=1.2, hf=1.9, passo=3.7, aperto=(1, 1, 1, 0), fronte=[(g-2.5, g-.2, 'pietra', PO, []), (g-.2, y1, 'pietra', PO, ap), (y1, y2, 'intonaco', I, []), (y2, y3, 'intonaco', I, bi)])
    # loggia dei popolari: ambiente vero dietro gli archi, dipinto nel 1502
    d0, d1, e, yv = .55, 4.6, .45, y1-.35; q = lambda a, y, b: F(a, y, b)
    muro(m, F(0, 0, d1)[::2], F(L, 0, d1)[::2], g, [(g, yv, 'intonaco', (.95, .86, .72), [dict(s0=L/2-.8, s1=L/2+.8, y0=g, ys=g+2.1, tipo='tondo', prof=.3, fondo='porta', mostra='marmo', col_mostra=PIE)])], [], 'intonaco', I, n, ao=.5)
    muro(m, F(0, 0, d0)[::2], F(L, 0, d0)[::2], g, [(g, yv, 'intonaco', (.9, .82, .7), [dict(o, prof=.02) for o in ap])], [], 'intonaco', I, (-1., 0.), ao=.5)
    for a, nn in ((e, (0., 1.)), (L-e, (0., -1.))): muro(m, F(a, 0, d0)[::2], F(a, 0, d1)[::2], g, [(g, yv, 'intonaco', (.95, .86, .72), [])], [], 'intonaco', I, nn, ao=.5)
    m.quad('selciato', q(0, g+.06, 0), q(L, g+.06, 0), q(L, g+.06, d1), q(0, g+.06, d1), (.9, .86, .8), .6); m.quad('legno', q(0, yv, d0), q(0, yv, d1), q(L, yv, d1), q(L, yv, d0), LEG, .45)
    for k in range(7): a = .5+(L-1)*k/6; m.box('legno', F, a-.09, a+.09, yv-.24, yv, d0, d1, LEG, .5)
    import gioco; gioco.tavolo(gioco.BRANDALE, lambda a, y, b: F(L*.265+a, y, 2.35+b), g+.06, 1.45, .80, False, 7)      # si gioca a carte e a dadi (Abate)
    # visti di fronte (da levante) la sinistra e' a sud, cioe' a = L
    sc = lambda nome, a, b, y, h, p: m.quadro(nome, q(b, y, p), q(a, y, p), q(a, y+h, p), q(b, y+h, p))
    lp = L/2-.16; h = min(lp*2/3, y2-y1-.5); y = y1+.42
    for nome, a in (('romani0', L/2+.03), ('romani1', .13)): sc(nome, a, a+lp, y, h, -.035)
    for k, a in ((0, .1), (1, L-1.75)): sc('romani1' if k else 'romani0', a+.1, a+1.6, g+2.0, 1.0, d1-.03)
    Lp, qp = parete(F(0, 0, 0)[::2], F(L, 0, 0)[::2], n); u = qp(1, 0, 0)-qp(0, 0, 0); N = qp(0, 0, 1)-qp(0, 0, 0)
    for yy, hh, dd in ((y1, .16, .10), (y2-.02, .18, .13), (y3-.34, .30, .24)): _filare(m, qp, u, N, -.05, Lp+.05, yy, hh, dd, 'marmo', PIE, rg, (1., 1.9))
    for k in (.265, .735): _ghiera(m, qp, u, N, L*k, 2.6, g+2.55, 'pietra', PIE, rg, .34)
    for k, nome in ((.5, 'stemma0'),): sc(nome, L*k-.42, L*k+.42, y2+1.4, .95, -.05)

def loggetta(m, g, x0, x1, z):
    """loggetta del 1484 fra la torre e S. Pietro: scomparsa senza tracce, forma ipotetica"""
    F = telaio((x0, 0, z), (1, 0), (0, 1)); L = x1-x0; p = 2.5; k = 3; w = L/k; n = (0., 1.); A, B = F(0, 0, p)[::2], F(L, 0, p)[::2]
    ap = [dict(s0=w*i+.12, s1=w*(i+1)-.12, y0=g+2.35, ys=g+2.36, tipo='tondo', prof=.3, soglia=False, mostra='mattone', col_mostra=(1, .95, .9), n=12) for i in range(k)]
    for nn, b in ((n, p), ((0., -1.), p-.3)): muro(m, F(0, 0, b)[::2], F(L, 0, b)[::2], g+2.35, [(g+2.35, g+3.85, 'mattone', (1, .95, .9), ap)], [], 'mattone', (1, .95, .9), nn)
    for i in range(k+1): c = F(min(max(w*i, .16), L-.16), 0, p-.15); m.tornito('marmo', (c[0], c[2]), [(.24, g-.4), (.24, g+.16), (.17, g+.24), (.145, g+2.0), (.16, g+2.04), (.25, g+2.33), (.25, g+2.42)], 12, PIE)
    for a, s in ((0, -1.), (L, 1.)): muro(m, F(a, 0, 0)[::2], F(a, 0, p)[::2], g+2.35, [(g+2.35, g+3.85, 'mattone', (1, .95, .9), [])], [(0, g+4.9), (p, g+3.85)], 'mattone', (1, .95, .9), (s, 0.))
    m.quad('tetto', F(-.25, g+3.78, p+.4), F(L+.25, g+3.78, p+.4), F(L+.25, g+5.0, -.02), F(-.25, g+5.0, -.02)); m.quad('legno', F(-.25, g+4.94, -.02), F(L+.25, g+4.94, -.02), F(L+.25, g+3.72, p+.4), F(-.25, g+3.72, p+.4), LEG, .5)
    m.quad('selciato', F(0, g+.05, p), F(L, g+.05, p), F(L, g+.05, 0), F(0, g+.05, 0), (.85, .8, .75), .7); m.box('marmo', F, .3, L-.3, g, g+.46, .02, .42, (.88, .85, .8), .6)

def piazza(m, T, chiesa, edificio):
    g = float(np.mean([T(TX+a, TZ+b) for a in (-3.8, 3.8) for b in (-3.8, 3.8)])); print('Brandale: suolo', round(g, 2), [round(float(T(*p)), 2) for p in (OLMO, POZZO, (X1, Z1), (92, -341))])
    torre(m, T, g); palazzo(m, float(T(X1+1, (Z0+Z1)/2))+.12, edificio)
    chiesa(m, (580, 887.2), (605, 887.2), 7.4, 9.5, None, abside=False)          # S. Pietro il Vecchio, lato destro della piazza
    loggetta(m, float(T(84, -335.6))+.1, 81.0, 87.6, (887.2-1570)/2+3.75)
