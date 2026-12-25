"""Arsenale di Marina ai piedi di S. Giorgio, come doveva apparire verso il 1525. Fonti (Verzellino, Giordano, Monti, in SSSP 1959): capace di 25-30 galee, 'rivolto in piu' archi',
cinto di mura, porta custodita sotto S. Giorgio, cisterna; 'in gran parte caduto da se stesso', diroccato nel 1516-18 levandone le chiavi di ferro; poi vi filavano i cordai.
Numero delle campate, parti ancora in piedi, attrezzi e scafo in costruzione sono ipotesi."""
import math, random
import numpy as np
from maglia import muro, telaio
from navi import palo
from rifiniture import falda
P = [(802, 1146), (893, 1288), (764, 1375), (683, 1432), (562, 1275)]        # recinto (px pianta)
O, W, V = np.array((131.5, -69.)), np.array((.825, -.566)), np.array((-.566, -.825))      # s lungo la spiaggia, d verso terra
PORTA = (817, 1170); MU, MT, LE = (.90, .86, .79), (.98, .92, .86), (.66, .55, .44)
S0, B, K, D0, C, N = 42., 8.4, 8, 14., 7.4, 5          # prima campata, luce, campate, inizio, passo dei pilastri, archi per fila
def xz(s, d): p = O+W*s+V*d; return float(p[0]), float(p[1])
SCAFO, CAMPO = (26., 18.), [(2, 2), (124, 2), (127, 80), (0, 92)]

def masso(m, g, x, z, y, r, mat='muratura', col=MU):
    a = g.uniform(0, 3.14); F = telaio((x, 0, z), (math.cos(a), math.sin(a))); k = g.uniform(.72, 1.05); m.box(mat, F, -r, r*g.uniform(.6, 1), y-.15, y+r*g.uniform(.5, 1.1), -r*.7, r*g.uniform(.4, .8), tuple(v*k for v in col))

def cumulo(m, T, g, s, d, R, h):
    x, z = xz(s, d); n = 14; rr = [g.uniform(.75, 1.15) for _ in range(n)]; q = lambda i, f, k: (lambda a: (lambda X, Z: (X, float(T(X, Z))-.12+h*k*(1+.25*math.sin(i*2.7+k*5)), Z))(x+math.cos(a)*R*f*rr[i % n], z+math.sin(a)*R*f*rr[i % n]))(2*math.pi*i/n)
    L = ((1, 0), (.72, .42), (.42, .80), (.12, 1.))
    for (f0, k0), (f1, k1) in zip(L, L[1:]):
        for i in range(n):
            c = g.uniform(.55, .8); X = [q(i, f0, k0), q(i+1, f0, k0), q(i+1, f1, k1), q(i, f1, k1)]; v = np.cross(np.subtract(X[1], X[0]), np.subtract(X[3], X[0])); m.quad('muratura', *(X if v[1] > 0 else X[::-1]), (c, c*.95, c*.86))
    for _ in range(int(16*R)):
        a, f = g.uniform(0, 6.28), g.uniform(.05, 1.25); X, Z = x+math.cos(a)*R*f, z+math.sin(a)*R*f; masso(m, g, X, Z, float(T(X, Z))+max(0, h*(1-f)*.95), g.uniform(.10, .34), *(('mattone', MT) if g.random() < .45 else ('muratura', MU)))

def campate(m, T):
    g = random.Random(1518); sp = .42; hi, hp = 6.7, 3.3
    # stato di ogni arco: 2 intero, 1 rotto, 0 caduto. Tre campate reggono ancora il tetto
    st = [[2 if i <= 3 else (2 if (i, j) in ((4, 0), (4, 1), (5, 0), (5, 3), (7, 1), (7, 2)) else 1 if (i*7+j*3) % 4 else 0) for j in range(N)] for i in range(K+1)]
    Y = [[float(T(*xz(S0+B*i, D0+C*j))) for j in range(N+1)] for i in range(K+1)]
    for i in range(K+1):
        s = S0+B*i; y0 = max(Y[i])+.0; F = telaio((xz(s, D0)[0], 0, xz(s, D0)[1]), V, W); q = lambda a, b: F(a, 0, b)[::2]
        for j in range(N+1):
            vicini = [st[i][k] for k in (j-1, j) if 0 <= k < N]; a = C*j; y = Y[i][j]; c = tuple(v*g.uniform(.88, 1.03) for v in MU)
            if max(vicini) == 2: m.box('muratura', F, a-.62, a+.62, y-.8, y0+hp, -.60, .60, c, fondo=False); m.box('pietra', F, a-.70, a+.70, y0+hp-.02, y0+hp+.22, -.68, .68, (.88, .85, .8), -1, True)
            else:
                h = (g.uniform(2.6, 4.6) if max(vicini) == 1 else g.uniform(.4, 1.5)); m.box('muratura', F, a-.62, a+.62, y-.8, y+h, -.60, .60, c)
                for _ in range(7): X = F(a+g.uniform(-.45, .45), 0, g.uniform(-.42, .42)); masso(m, g, X[0], X[2], y+h, g.uniform(.12, .3))
        for j in range(N):
            a0, a1 = C*j, C*(j+1); r = (C-1.24)/2
            if st[i][j] == 2:
                rott = i > 3; cima = [(0, y0+hi-g.uniform(.3, 1.2)), (C*.2, y0+hi-g.uniform(0, .8)), (C*.45, y0+hi-.1), (C*.7, y0+hi-g.uniform(0, .5)), (C, y0+hi-g.uniform(.4, 1.6))] if rott else [(0, y0+hi), (C, y0+hi)]; bs = min(v for _, v in cima)-.02
                for e in (-1, 1):
                    n = (float(W[0]*e), float(W[1]*e)); ap = [dict(s0=.62, s1=C-.62, y0=y0+hp+.2, ys=y0+hp+.21, tipo='ribassato' if False else 'tondo', prof=sp, soglia=False, mostra='mattone', col_mostra=MT, n=16)]; top = y0+hp+.2+r+.12
                    muro(m, q(a0, e*sp), q(a1, e*sp), y0+hp+.2, [(y0+hp+.2, max(top, bs), 'muratura', MU, ap)], [(u, max(v, top)) for u, v in cima], 'muratura', MU, n)
                    for k in range(17):       # ghiera di mattoni
                        t0, t1 = math.pi*k/17+.012, math.pi*(k+1)/17-.012; f = lambda t, R_: F(a0+C/2-R_*math.cos(t), y0+hp+.2+R_*math.sin(t), e*(sp+.035)); z = [f(t0, r), f(t1, r), f(t1, r+.32), f(t0, r+.32)]; v = np.cross(np.subtract(z[1], z[0]), np.subtract(z[2], z[0])); cc = g.uniform(.78, 1.05); m.quad('mattone', *(z if v@np.array([n[0], 0, n[1]]) > 0 else z[::-1]), tuple(x*cc for x in MT))
                for (u0, v0), (u1, v1) in zip(cima, cima[1:]): v0, v1 = max(v0, top), max(v1, top); m.quad('muratura', F(a0+u0, v0, -sp), F(a0+u1, v1, -sp), F(a0+u1, v1, sp), F(a0+u0, v0, sp), (.7, .67, .6)); m.quad('muratura', F(a0+u0, v0, sp), F(a0+u1, v1, sp), F(a0+u1, v1, -sp), F(a0+u0, v0, -sp), (.7, .67, .6))
                if rott: [masso(m, g, *F(a0+g.uniform(.3, C-.3), 0, g.uniform(-.2, .2))[::2], top+g.uniform(0, .2), g.uniform(.12, .25)) for _ in range(8)]
            elif st[i][j] == 1:           # moncone dell'arco: conci ancora attaccati alla reni
                for u, e in ((a0+.62, 1), (a1-.62, -1)):
                    nk = g.randint(1, 4); yb = min(Y[i][j], Y[i][j+1])
                    if i and st[i][max(j-1, 0)] == 2 or st[i][min(j+1, N-1)] == 2:
                        for k in range(nk): t = math.pi/2*k/7; m.box('mattone', F, u+e*r*(1-math.cos(t))-(0 if e > 0 else .5), u+e*r*(1-math.cos(t))+(.5 if e > 0 else 0), y0+hp+.2+k*.36, y0+hp+.58+k*.36, -.40, .40, tuple(v*g.uniform(.8, 1) for v in MT), -1, True)
                cumulo(m, T, g, s+g.uniform(-1, 1), D0+C*(j+.5), g.uniform(1.6, 2.8), g.uniform(.5, 1.2))
            else: cumulo(m, T, g, s+g.uniform(-2, 2), D0+C*(j+.5), g.uniform(1.0, 2.0), g.uniform(.3, .6))
    # tetti superstiti: la terza campata ha perso parte delle lastre e mostra le capriate
    for i in range(3):
        s = S0+B*i; y0 = max(max(Y[i]), max(Y[i+1])); F = telaio((xz(s, D0)[0], 0, xz(s, D0)[1]), V, W); ye, yr = y0+hi+.05, y0+hi+2.3; Lt = C*N
        for k in range(int(Lt/3.7)+1):
            a = k*3.7
            m.box('legno', F, a-.13, a+.13, ye-.32, ye-.06, .0, B, LE, -1, True); palo(m, F(a, ye-.1, B/2), F(a, yr-.25, B/2), .10, .09, LE, 'legno', 5)
            for b in (0, B): palo(m, F(a, ye-.14, b), F(a, yr-.22, B/2), .10, .09, LE, 'legno', 5)
        for e in np.linspace(.08, .92, 6): b = B*e; h = ye-.02+(yr-ye-.10)*(1-abs(2*e-1)); palo(m, F(-.6, h, b), F(Lt+.6, h, b), .065, .065, LE, 'legno', 4)
        for side in (0, 1):
            for k in range(6):
                if i == 2 and (side, k) in ((0, 2), (0, 3), (1, 3), (1, 4), (0, 5)): continue
                a0, a1 = -.7+(Lt+1.4)*k/6, -.7+(Lt+1.4)*(k+1)/6; b = -.35 if side == 0 else B+.35; X = [F(a0, ye+.02, b), F(a1, ye+.02, b), F(a0, yr+.12, B/2), F(a1, yr+.12, B/2)]; X = X if side else [X[1], X[0], X[3], X[2]]
                falda(m, *X, 900+i*20+side*7+k, sag=.05)
        if i < 2: m.coperture.append(([F(0, 0, 0)[::2], F(Lt, 0, 0)[::2], F(Lt, 0, B)[::2], F(0, 0, B)[::2]], ye))

def ossatura(m, T):
    """scafo in costruzione sullo scalo: chiglia, ruote, costole, prime tavole, puntelli"""
    s0, d0 = SCAFO; L, Bm = 19., 5.4; y = float(T(*xz(s0, d0+L/2)))+.75; F = telaio((xz(s0, d0)[0], 0, xz(s0, d0)[1]), V, W); c = (.80, .66, .48); g = random.Random(41)
    for k in range(9): m.box('legno', F, k*L/8-.18, k*L/8+.18, y-1.5, y-.12, -.9, .9, tuple(v*.75 for v in LE), -1, True)
    m.box('legno', F, 0, L, y-.15, y+.18, -.14, .14, c, -1, True)
    for a, s in ((0, -1), (L, 1)): q = [F(a+s*(1.5*(t/5)**1.6), y+t*.62, 0) for t in range(6)]; [palo(m, u, v, .15, .14, c, 'legno', 5) for u, v in zip(q, q[1:])]
    def cost(t, u, e):
        f = max(.05, 1-abs(2*t-.95)**2.6); w = Bm/2*f; h = 2.5+.9*abs(2*t-1)**2; return F(L*t, y+.1+h*u**1.7+(1-f)*.9*(1-u), e*w*min(1, 1.12*math.sin(math.pi/2*min(1, u*1.25))))
    n = 21; U = [k/7 for k in range(8)]
    for i in range(1, n):
        fin = 7 if i not in (15, 17, 18) else 4
        for e in (-1, 1): pt = [cost(i/n, u, e) for u in U[:fin+1]]; cc = tuple(v*g.uniform(.86, 1.05) for v in c); [palo(m, a, b, .085, .08, cc, 'legno', 5) for a, b in zip(pt, pt[1:])]
    for e in (-1, 1):
        for u0, u1, i0, i1 in ((.10, .19, 1, 20), (.20, .29, 1, 20), (.30, .39, 1, 17), (.40, .49, 2, 12), (.88, .97, 1, 14)):
            if e > 0 and u0 in (.40,): continue
            for i in range(i0, i1):
                X = [cost(i/n, u0, e), cost((i+1)/n, u0, e), cost((i+1)/n, u1, e), cost(i/n, u1, e)]; X = [tuple(np.array(p)+np.array([W[0], 0, W[1]])*e*.10) for p in X]; cc = tuple(v*(.80+.25*((i//4*7+int(u0*50)) % 5)/5) for v in c); m.quad('legno', *X, cc); m.quad('legno', *X[::-1], cc)
        for i in (4, 9, 14): a = cost(i/n, .8, e); b = F(L*i/n, float(T(*F(L*i/n, 0, e*(Bm/2+1.7))[::2])), e*(Bm/2+1.7)); palo(m, b, a, .08, .07, LE, 'legno', 5)
    for e in (-1, 1): palo(m, F(1.5, y+3.4, e*.6), F(L-1.5, y+3.4, e*.6), .05, .05, LE, 'legno', 4)

def servizi(m, T, edificio):
    g = random.Random(1569); Y = lambda s, d: float(T(*xz(s, d))); F0 = lambda s, d, u=W, v=V: telaio((xz(s, d)[0], 0, xz(s, d)[1]), u, v)
    edificio(m, F0(6, 74), 0, 25, 0, 7.5, Y(18, 78), 5.4, 'muratura', MU, 2, 'a', giu=4, passo=4.2, w=.8, hf=1.1)          # magazzini
    edificio(m, F0(110, 70), 0, 8, 0, 6, Y(113, 73), 4.6, 'muratura', MU, 1, 'a', giu=4, passo=3.6, w=.8, hf=1.3)          # casa delle guardie presso la porta
    y = Y(70, 64); F = F0(66, 62); m.box('muratura', F, 0, 8, y-1.2, y+.75, 0, 5, MU); m.box('pietra', F, -.12, 8.12, y+.75, y+.92, -.12, 5.12, (.85, .82, .77), -1, True); c = xz(70, 64.5)            # cisterna
    m.tornito('marmo', c, [(.72, y+.9), (.72, y+1.7), (.80, y+1.72), (.80, y+1.82), (.52, y+1.82), (.52, y+1.0)], 12, (.86, .83, .77)); m.acqua(telaio((c[0], 0, c[1]), (1, 0)), -.53, .53, -.53, .53, y+1.32, 1.1, True)
    for e in (-1, 1): palo(m, F(4+e*.95, y+.9, 2.5), F(4+e*.95, y+3.2, 2.5), .08, .07, LE, 'legno', 6)
    palo(m, F(2.9, y+3.2, 2.5), F(5.1, y+3.2, 2.5), .08, .08, LE, 'legno', 6); palo(m, F(4, y+3.2, 2.5), F(4, y+1.6, 2.5), .02, .02, (.5, .4, .3), 'legno', 4)
    for k in range(3): m.box('pietra', F, 8.1+k*.35, 8.45+k*.35, y-.6, y+.75-k*.27, 1.6, 3.4, (.82, .79, .74), -1, True)
    # filatoio dei cordai: cavalletti con pioli, funi tese, ruota
    a, b, dd = 38., 118., 57.; q = [a+(b-a)*k/12 for k in range(13)]; top = [Y(s, dd)+1.25 for s in q]
    for k, s in enumerate(q):
        G = F0(s, dd); [m.box('legno', G, -.05, .05, top[k]-1.7, top[k], e*.85-.05, e*.85+.05, LE) for e in (-1, 1)]; m.box('legno', G, -.05, .05, top[k]-.02, top[k]+.08, -1.1, 1.1, LE, -1, True); [m.box('legno', G, -.02, .02, top[k]+.08, top[k]+.24, u-.02, u+.02, LE) for u in (-.9, -.45, 0, .45, .9)]
    for k in range(12):
        for u in (-.68, -.22, .22, .68):
            A, E = np.array(F0(q[k], dd)(0, top[k]+.12, u)), np.array(F0(q[k+1], dd)(0, top[k+1]+.12, u)); M_ = (A+E)/2-np.array([0, .16, 0]); [palo(m, x, z, .022, .022, (.78, .66, .46), 'legno', 4) for x, z in ((A, M_), (M_, E))]
    y = Y(a-2.4, dd); G = F0(a-2.4, dd); [m.box('legno', G, u-.09, u+.09, y-.5, y+2.0, -.12, .12, LE) for u in (-.5, .5)]; R_ = .95
    for k in range(16): t0, t1 = 2*math.pi*k/16, 2*math.pi*(k+1)/16; palo(m, G(0, y+1.3+R_*math.sin(t0), R_*math.cos(t0)), G(0, y+1.3+R_*math.sin(t1), R_*math.cos(t1)), .055, .055, LE, 'legno', 5); k % 2 or palo(m, G(0, y+1.3, 0), G(0, y+1.3+R_*math.sin(t0), R_*math.cos(t0)), .03, .03, LE, 'legno', 4)
    palo(m, G(-.6, y+1.3, 0), G(.9, y+1.3, 0), .07, .06, LE, 'legno', 6)
    # fuoco della pece, argani, biga
    c = xz(37, 32); y = Y(37, 32); m.tornito('muratura', c, [(.95, y-.3), (.95, y+.55), (.62, y+.6), (.55, y+.1)], 9, (.55, .5, .45)); m.tornito('ferro', c, [(0, y+.45), (.45, y+.5), (.62, y+.85), (.60, y+1.15), (.52, y+1.15), (.50, y+.95)], 14, (.35, .33, .32)); m.tornito('ferro', c, [(.51, y+1.0), (.40, y+1.012), (.24, y+1.004), (0, y+1.016)], 14, (.10, .085, .075))      # pece densa, quasi all'orlo
    for s, d in ((26, 42), (18, 14)):
        c = xz(s, d); y = Y(s, d); G = F0(s, d); m.tornito('legno', c, [(.34, y), (.26, y+.35), (.24, y+.9), (.33, y+1.15), (.33, y+1.3), (0, y+1.3)], 10, LE)
        for t in (.3, 1.87): palo(m, G(-1.9*math.cos(t), y+1.05, -1.9*math.sin(t)), G(1.9*math.cos(t), y+1.05, 1.9*math.sin(t)), .05, .05, LE, 'legno', 5)
        for e in (-1, 1): m.box('legno', G, -1.1, 1.1, y-.2, y+.16, e*.62-.12, e*.62+.12, LE)
    s, d = 26, 26; y = Y(s, d); ap = np.array(F0(s, d)(0, y+10.5, 0)); [palo(m, F0(s, d)(e*4.6, y-.3, 1.2), tuple(ap), .16, .11, LE, 'legno', 6) for e in (-1, 1)]; palo(m, tuple(ap), F0(s, d)(0, Y(26, 42)+.8, 16), .025, .025, (.5, .42, .3), 'legno', 4); palo(m, tuple(ap), F0(s, d)(0, y+4.6, 0), .025, .025, (.5, .42, .3), 'legno', 4)

def costruisci(m, T, edificio):
    for n, q in (('porta', PORTA), ): print('arsenale', n, round(float(T((q[0]-420)/2, (q[1]-1570)/2)), 1), [round(float(T(*xz(s, d))), 1) for s, d in ((26, 5), (26, 40), (60, 14), (105, 14), (60, 50), (105, 50), (18, 78), (113, 73), (70, 64))])
    campate(m, T); ossatura(m, T); servizi(m, T, edificio)

def arreda(s):
    """oggetti sparsi: legname, botti di pece, sartiame, ancore, remi"""
    T, g = s.T, random.Random(77); w = (float(W[0]), float(W[1])); v = (float(V[0]), float(V[1])); y = lambda p: float(T(*p))
    for n, a, d, u in [('travi', 14, 26, v), ('travi', 14, 32, v), ('travi', 11, 40, w), ('travi', 20, 45, w), ('travi', 34, 22, v), ('catasta', 34, 38, w), ('catasta', 47, 48, v), ('ancora', 38, 10, None), ('ancora', 47, 20, None), ('corda', 41, 58, None), ('corda', 43, 60, None), ('corda', 37, 60.5, None), ('corda', 116, 60, None), ('corda', 53, 19, None), ('remi', 50, 30, v), ('remi', 58, 36, v), ('legnaia', 12, 73.6, w), ('legnaia', 40, 33, v), ('carretto', 32, 50, None), ('carretto', 108, 66, None), ('rete', 90, 70, w), ('balle', 24, 73, w), ('cassa', 29, 72.6, w), ('cassa', 60, 24, w), ('cassa', 61.3, 24, w), ('gru', 63, 10, v)]:
        if n in s.var and n != 'gru': p = xz(a, d); s.posa(n, p, y(p), u)
    for a, d in [(35.4, 30.6), (36.2, 34.2), (38.6, 33.9), (39, 31), (27, 72.8), (28, 72.4), (54, 40), (55, 40.6), (54.4, 41.4), (62, 44), (63, 44.4), (109, 69)]: p = xz(a, d); s.posa('botte', p, y(p))
    for a, d in [(55, 26), (56, 26.8), (20, 73.2), (110, 68.8)]: p = xz(a, d); s.posa('sacco', p, y(p))
