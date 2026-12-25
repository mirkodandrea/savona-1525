"""Palazzo della Giustizia (o del Podesta', o delle Cause), 1303, fra piazza delle Erbe, vico delle Ortolane e via degli Orefici.
Da G.B.N. Besio, "Il centro direzionale dell'antico Comune" (Atti SSSP n.s. II, 1968, pp. 56-64): pianta, 17,5 m di fronte e 27 di fianco, circa 379 mq, 22 m alla cornice, tetto d'ardesia a cuspide tronca,
loggiato terreno libero su una decina di pilastri con volte acute alte piu' di 5 m, pietra da taglio e laterizio, insegne di marmo sul fronte, torre di oltre 25 m su via degli Orefici.
Ipotesi: numero e forma delle finestre, profondita' della loggia, disegno del coronamento."""
import math, random
import numpy as np
from dati import GIUSTIZIA, M
from maglia import muro, telaio
from torri import torre_quadra, _filare, PIE, LEG
from rifiniture import parete, falda, colmo, blocco
PO, MT = (.92, .89, .84), (1., .95, .90)

def palazzo(m, T):
    A, B, C, D, E, F = (np.array(M(p), float) for p in GIUSTIZIA); g = 4.66; rg = random.Random(1303)
    t = 11/53; G = A+(F-A)*t                                    # dove l'ala stretta a tramontana si attacca al corpo maggiore
    cen = (D+E+F+G)/4; P = lambda s, d: (D+(E-D)*s)*(1-d)+(G+(F-G)*s)*d          # s lungo il fronte, d in profondita'
    y1, y2, y3, yt = g+6.35, g+11.6, g+16.8, g+22.; prof = .52; LF = np.hypot(*(E-D)); PR = np.hypot(*(F-E)); dl = 2*3.95/PR; nb = 5
    def fuori(a, b, c=cen): n = np.array([-(b-a)[1], (b-a)[0]]); n /= np.hypot(*n); return tuple(n if n@((a+b)/2-c) > 0 else -n)
    def archi(L, k, a0=0., a1=None, w=None):
        a1 = a1 or L; p = (a1-a0)/k; w = w or p-.78; return [dict(s0=a0+p*(i+.5)-w/2, s1=a0+p*(i+.5)+w/2, y0=g-.1, ys=g+3.05, tipo='acuto', prof=prof, soglia=False, mostra='pietra', col_mostra=PIE, n=14) for i in range(k)]
    def finestre(L, k, y, alto, w=1.5, a0=0.): p = (L-a0)/k; return [dict(s0=a0+p*(i+.5)-w/2, s1=a0+p*(i+.5)+w/2, y0=y, ys=y+alto, tipo='acuto', prof=.36, ricco=True, fondo='vetro', bifora=True, mostra='marmo', col_mostra=PIE, davanzale='marmo', n=12) for i in range(k)]
    def fin2(L, k, y, a0=0., w=.85, h=1.5): p = (L-a0)/k; return [dict(s0=a0+p*(i+.5)-w/2, s1=a0+p*(i+.5)+w/2, y0=y, ys=y+h, tipo='tondo', prof=.32, fondo='vetro', mostra='pietra', col_mostra=PIE, davanzale='marmo') for i in range(k)]
    def fascia(a, b, n):
        L, q = parete(a, b, n); u = q(1, 0, 0)-q(0, 0, 0); N = q(0, 0, 1)-q(0, 0, 0)
        for y, h, d in ((y1-.22, .24, .13), (y2-.1, .16, .10), (y3-.1, .16, .10), (yt-.42, .20, .14), (yt-.22, .26, .26)): _filare(m, q, u, N, -d, L+d, y, h, d, 'pietra', PIE, rg)
        return L, q, u, N
    lati = {}
    def lato(nome, a, b, terra, k1, k2, top=yt):
        n = fuori(a, b); L = float(np.hypot(*(b-a))); lati[nome] = n
        muro(m, tuple(a), tuple(b), g-3, [(g-3, g-.1, 'pietra', PO, []), (g-.1, y1, 'pietra', PO, terra(L)), (y1, y2, 'mattone', MT, finestre(L, k1, y1+1.05, 2.0) if k1 else []), (y2, y3, 'mattone', MT, finestre(L, k1, y2+1.0, 1.75, 1.3) if k1 else []), (y3, yt, 'mattone', MT, fin2(L, k2, y3+1.5) if k2 else [])], [], 'mattone', MT, n)
        return (n, *fascia(a, b, n))
    portina = lambda s, w=1.2: dict(s0=s-w/2, s1=s+w/2, y0=g-.1, ys=g+2.2, tipo='acuto', prof=.35, fondo='porta', mostra='pietra', col_mostra=PIE)
    n, L, q, u, N = lato('fronte', D, E, lambda L: archi(L, nb), 5, 6)
    # insegne di marmo del Comune sul fronte
    for k in (1, 2, 3, 4):
        a = L*k/5; w = .92; y = y1+1.55; z = [tuple(q(a+x, y+h, .05)) for x, h in ((-w/2, 0), (w/2, 0), (w/2, w*1.1), (-w/2, w*1.1))]; c = np.cross(np.subtract(z[1], z[0]), np.subtract(z[3], z[0])); z = z if c@N > 0 else [z[1], z[0], z[3], z[2]]
        blocco(m, 'marmo', q(a-w/2-.09, y-.09, -.02), u*(w+.18), N*.05, (0, w*1.1+.18, 0), PIE); m.quadro('stemma0', *z)
    for i in range(3): blocco(m, 'pietra', q(.25, g-.9, 0), u*(L-.5), N*(.36*(3-i)), (0, .9-.17*(2-i)-.14, 0), (.80, .77, .72))          # gradini verso la piazza, piu' bassa
    lE = dl*PR; lato('mezzogiorno', E, F, lambda L: archi(L, 2, .1, lE)+[portina(L*.72)], 4, 5)
    lato('ponente', F, G, lambda L: [portina(L*.30, 1.5), portina(L*.72)], 5, 6); lato('tramontana', D, C, lambda L: [], 2, 3)
    # l'ala stretta, piu' bassa, con la torre
    ya = g+17.; c2 = (A+B+C+G)/4
    for a, b, k in ((G, A, 1), (A, B, 2), (B, C, 1)):
        n_ = fuori(a, b, c2); L_ = float(np.hypot(*(b-a))); muro(m, tuple(a), tuple(b), g-3, [(g-3, y1, 'pietra', PO, []), (y1, y2, 'mattone', MT, fin2(L_, k, y1+1.3, h=1.7)), (y2, ya, 'mattone', MT, fin2(L_, k, y2+1.3))], [], 'mattone', MT, n_)
    muro(m, tuple(G), tuple(C), ya-.3, [(ya-.3, yt, 'mattone', MT, [])], [], 'mattone', MT, fuori(G, C))
    p3 = lambda p, y: (float(p[0]), y, float(p[1])); k_ = lambda a, b, d: a+(b-a)*d
    e0, e1 = k_(A, G, -.06), k_(B, C, -.06); falda(m, p3(e0, ya-.1), p3(e1, ya-.1), p3(G, ya+1.9), p3(C, ya+1.9), 71, sag=.02)
    for a, b in ((A, G), (B, C)): n_ = fuori(a, b, c2); z = [p3(a, ya-.35), p3(b, ya-.35), p3(b, ya+1.88)]; c = np.cross(np.subtract(z[1], z[0]), np.subtract(z[2], z[0])); m.tri('mattone', *(z if c[0]*n_[0]+c[2]*n_[1] > 0 else z[::-1]), MT)
    x, z = A*.52+G*.33+B*.15; torre_quadra(m, T, x, z, 5.0, 29.5, random.Random(1303), 'mattone', MT, 'pietra', PO, ang=math.atan2(*(F-A)[::-1])-math.pi/2, zoccolo=.34)
    # tetto: cuspide tronca, con un terrazzino in cima
    Q = [D, E, F, G]; O = [c+(c-cen)/np.hypot(*(c-cen))*.75 for c in Q]; I = [k_(c, cen, .66) for c in Q]; yi = yt+4.1
    for i in range(4):
        j = (i+1) % 4; falda(m, p3(O[i], yt), p3(O[j], yt), p3(I[i], yi), p3(I[j], yi), 80+i, sag=.02); colmo(m, p3(O[i], yt+.06), p3(I[i], yi+.06), .2, i)
        a, b = p3(O[i], yt-.02), p3(O[j], yt-.02); c, d = p3(Q[j], yt-.02), p3(Q[i], yt-.02); z = [a, b, c, d]; w = np.cross(np.subtract(b, a), np.subtract(d, a)); m.quad('legno', *(z if w[1] < 0 else z[::-1]), LEG, .5)
        n_ = fuori(I[i], I[j]); muro(m, tuple(I[i]), tuple(I[j]), yi-.4, [(yi-.4, yi+.75, 'mattone', MT, [])], [], 'mattone', MT, n_); w_ = (-n_[0], -n_[1]); a_, b_ = I[i]-np.array(n_)*.3, I[j]-np.array(n_)*.3; muro(m, tuple(a_), tuple(b_), yi, [(yi, yi+.75, 'mattone', MT, [])], [], 'mattone', MT, w_)
        z = [p3(I[i], yi+.75), p3(I[j], yi+.75), p3(b_, yi+.75), p3(a_, yi+.75)]; w = np.cross(np.subtract(z[1], z[0]), np.subtract(z[3], z[0])); m.quad('pietra', *(z if w[1] > 0 else z[::-1]), PIE)
    z = [p3(p, yi+.05) for p in I]; w = np.cross(np.subtract(z[1], z[0]), np.subtract(z[3], z[0])); m.quad('selciato', *(z if w[1] > 0 else z[::-1]), (.8, .77, .72))
    loggia(m, g, P, LF, PR, dl, nb, prof, y1, rg)

def loggia(m, g, P, LF, PR, dl, nb, prof, y1, rg):
    """ambiente vero dietro gli archi: cinque campate per due, volte a crociera acute su pilastri di pietra"""
    e = prof/PR; es = prof/LF; ys = g+3.05; q3 = lambda s, d, y: (lambda p: (float(p[0]), y, float(p[1])))(P(s, d)); IN = (.93, .86, .74)
    su = lambda z, v=1: z if np.cross(np.subtract(z[1], z[0]), np.subtract(z[3], z[0]))[1]*v > 0 else z[::-1]
    for i in range(10):
        for j in range(5): a, b, c, d = i/10, (i+1)/10, dl*j/5, dl*(j+1)/5; m.quad('selciato', *su([q3(a, c, g+.03), q3(b, c, g+.03), q3(b, d, g+.03), q3(a, d, g+.03)]), (.92, .88, .82), .7)
    pw, pd = 1/nb, dl/2; K = 12; R_ = .92; W = LF/nb; W2 = dl*PR/2
    def arco(t, w): return math.sqrt(max(R_*R_-(R_-min(t, 1-t))**2, 0))*w
    hx = arco(.5, W); hy = arco(.5, W2); top = min(hx, y1-.35-ys); fx, fy = (lambda t: arco(t, W)/hx*top), (lambda t: arco(t, W2)/hy*top)          # le due vele hanno il colmo alla stessa quota
    lim = lambda v, a: min(max(v, a), 1-a if a == es else 1)
    for i in range(nb):
        for j in range(2):
            def f(t, r, vela): return q3(min(max(pw*(i+t), es), 1-es), max(pd*(j+r), e), ys+.02+(fx(t) if vela else fy(r)))
            def nn(t, r, vela):
                h = .02; a, b = np.subtract(f(min(t+h, 1), r, vela), f(max(t-h, 0), r, vela)), np.subtract(f(t, min(r+h, 1), vela), f(t, max(r-h, 0), vela)); v = np.cross(a, b); l = np.linalg.norm(v); v = v/l if l > 1e-6 else np.array([0, -1., 0]); return tuple(v if v[1] < 0 else -v)
            def tr(P3, vela):
                X = [f(*p, vela) for p in P3]; N3 = [nn(*p, vela) for p in P3]; w = np.cross(np.subtract(X[1], X[0]), np.subtract(X[2], X[0]))
                if np.linalg.norm(w) < 1e-7: return
                if w@np.mean(N3, 0) < 0: X, N3 = X[::-1], N3[::-1]
                m.tri('intonaco', *X, tuple(v*.82 for v in IN), .5, tuple(N3))
            for x in range(K):
                for y in range(K):          # le diagonali della campata sono gli spigoli della crociera: ogni quadretto sta tutto in una vela
                    a, b, c, d = x/K, (x+1)/K, y/K, (y+1)/K; ma, mc = (a+b)/2, (c+d)/2
                    if x == y: T2 = [((a, c), (b, c), (b, d)), ((a, c), (b, d), (a, d))]
                    elif x+y == K-1: T2 = [((a, d), (a, c), (b, c)), ((a, d), (b, c), (b, d))]
                    else: T2 = [((a, c), (b, c), (b, d)), ((a, c), (b, d), (a, d))]
                    for t3 in T2: ct, cr = sum(p[0] for p in t3)/3, sum(p[1] for p in t3)/3; tr(t3, min(cr, 1-cr) <= min(ct, 1-ct))
    n_ = lambda a, b, s: (lambda v: tuple(np.array([-v[1], v[0]])/np.hypot(*v)*s))(b-a)
    def interno(a, b, verso, ap):
        n = n_(a, b, 1); n = n if np.dot(n, verso-(a+b)/2) > 0 else (-n[0], -n[1]); muro(m, tuple(a), tuple(b), g, [(g, y1-.3, 'intonaco', IN, ap)], [], 'intonaco', IN, n, ao=.55)
    cen = P(.5, dl/2); Lb = LF; porta = lambda s, w=1.5: dict(s0=s-w/2, s1=s+w/2, y0=g, ys=g+2.3, tipo='acuto', prof=.4, fondo='porta', mostra='marmo', col_mostra=PIE)
    interno(P(0, dl), P(1, dl), cen, [porta(Lb*.5, 1.8), porta(Lb*.14), porta(Lb*.86)]); interno(P(es, 0), P(es, dl), cen, [])
    ar = [dict(s0=LF/nb*(i+.5)-(W-.78)/2, s1=LF/nb*(i+.5)+(W-.78)/2, y0=g, ys=ys, tipo='acuto', prof=.02, n=14) for i in range(nb)]; interno(P(0, e), P(1, e), cen, ar)
    p = (dl*PR-.1)/2; interno(P(1-es, 0), P(1-es, dl), cen, [dict(s0=.1+p*(i+.5)-(p-.78)/2, s1=.1+p*(i+.5)+(p-.78)/2, y0=g, ys=ys, tipo='acuto', prof=.02, n=14) for i in range(2)])
    ux = P(1, 0)-P(0, 0); ux /= np.hypot(*ux)
    for i in range(1, nb):       # pilastri liberi in mezzo, a sezione quadra con base e imposta
        c = P(i/nb, dl/2); F = telaio((float(c[0]), 0, float(c[1])), tuple(ux)); m.box('pietra', F, -.34, .34, g, ys+.02, -.34, .34, PO, .7); m.box('pietra', F, -.44, .44, g, g+.34, -.44, .44, PIE, .7); m.box('pietra', F, -.43, .43, ys-.22, ys+.04, -.43, .43, PIE, .7)
    for s, d in ((.30, .80), (.68, .80), (.86, .30)):          # banchi dei notai
        c = P(s, dl*d); F = telaio((float(c[0]), 0, float(c[1])), tuple(ux)); m.box('legno', F, -.9, .9, g+.74, g+.80, -.36, .36, (.6, .46, .34)); [m.box('legno', F, a-.05, a+.05, g, g+.74, b-.05, b+.05, (.5, .4, .3)) for a in (-.78, .78) for b in (-.26, .26)]; m.box('legno', F, -.8, .8, g+.40, g+.46, .55, .85, (.6, .46, .34)); [m.box('legno', F, a-.04, a+.04, g, g+.40, .6, .8, (.5, .4, .3)) for a in (-.6, .6)]
