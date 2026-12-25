"""Pozzi pubblici: vera di marmo ottagonale modanata (come quella conservata in piazza del Brandale) con arco di ferro, oppure vera di pietra con tettoia d'ardesia.
Consumati dalle funi, con carrucola, secchi, abbeveratoio e lastricato attorno. Forme d'insieme ipotetiche."""
import math, random
import numpy as np
from maglia import telaio
from navi import palo
LE = (.58, .47, .37)

def _r(t, R, ott):       # raggio a un dato angolo: ottagono di apotema R oppure cerchio
    if not ott: return R
    a = (t+math.pi/8) % (math.pi/4)-math.pi/8; return R/math.cos(a)

def giro(m, mat, c, prof, col, g, n=32, ao=-1., usura=0.):
    """solido con profilo [(raggio, quota, ottagonale)]; facce orientate in fuori rispetto al profilo"""
    f = lambda i, p: (lambda t: (c[0]+_r(t, p[0], p[2])*math.cos(t), p[1]-usura*(p[2] != 1)*max(0, math.sin(t*3+1.1))**6, c[1]+_r(t, p[0], p[2])*math.sin(t)))(math.pi/8+2*math.pi*(i % n)/n)
    tono = [g.uniform(.90, 1.04) for _ in range(8)]
    for p0, p1 in zip(prof, prof[1:]):
        for i in range(n):
            X = [f(i, p0), f(i, p1), f(i+1, p1), f(i+1, p0)]; tm = math.pi/8+2*math.pi*(i+.5)/n; dr, dy = p1[0]-p0[0], p1[1]-p0[1]; N = np.array([math.cos(tm)*dy, -dr, math.sin(tm)*dy]); v = np.cross(np.subtract(X[1], X[0]), np.subtract(X[2], X[0])); k = tono[i*8//n]
            m.quad(mat, *(X if v@N > 0 else X[::-1]), tuple(x*k for x in col), ao)

def secchio(m, x, y, z, g, r=.17):
    giro(m, 'legno', (x, z), [(0, y, 0), (r*.80, y, 0), (r, y+.30, 0), (r-.02, y+.30, 0), (r*.78, y+.04, 0), (0, y+.04, 0)], (.66, .52, .40), g, 12)
    for h in (.05, .22): giro(m, 'ferro', (x, z), [(r*(.80+.2*h/.3)+.004, y+h, 0), (r*(.80+.2*h/.3)+.012, y+h+.015, 0), (r*(.80+.2*h/.3)+.008, y+h+.035, 0)], (.5, .46, .42), g, 12)
    q = [(x+r*math.cos(t), y+.29+.20*math.sin(t), z) for t in np.linspace(0, math.pi, 8)]; [palo(m, a, b, .010, .010, (.45, .42, .4), 'ferro', 4) for a, b in zip(q, q[1:])]

def carrucola(m, F, y, r=.13):
    for i in range(12): a, b = 2*math.pi*i/12, 2*math.pi*(i+1)/12; palo(m, F(r*math.cos(a), y+r*math.sin(a), 0), F(r*math.cos(b), y+r*math.sin(b), 0), .028, .028, LE, 'legno', 5); i % 3 or palo(m, F(0, y, 0), F(r*math.cos(a), y+r*math.sin(a), 0), .016, .016, LE, 'legno', 4)
    palo(m, F(0, y, -.09), F(0, y, .09), .016, .016, (.4, .38, .36), 'ferro', 5); [m.box('ferro', F, -.018, .018, y-.02, y+r+.12, e*.07-.006, e*.07+.006, (.45, .42, .4), -1, True) for e in (-1, 1)]

def lastricato(m, c, y, R0, R1, g, mat='pietra', col=(.80, .76, .70)):
    n = 14
    for i in range(n):
        a, b = 2*math.pi*(i+.02)/n, 2*math.pi*(i+.98)/n; h = y+g.uniform(.03, .07); q = lambda r, t, e=0: (c[0]+r*math.cos(t), h-e, c[1]+r*math.sin(t)); k = g.uniform(.78, 1.04); cc = tuple(v*k for v in col); R = R1*g.uniform(.94, 1.05)
        m.quad(mat, q(R0, a), q(R0, b), q(R, b), q(R, a), cc); m.quad(mat, q(R, a), q(R, b), q(R, b, .4), q(R, a, .4), cc)

def pozzo(m, c, y, tipo=0, u=(1, 0)):
    g = random.Random(int(abs(c[0]*7+c[1]*13))+tipo); F = telaio((c[0], 0, c[1]), u); MA = (.90, .87, .81)
    lastricato(m, c, y, .9, 2.35 if tipo == 0 else 1.9, g)
    if tipo == 0:
        y0 = y+.04; giro(m, 'pietra', c, [(1.62, y-.5, 1), (1.62, y0+.17, 1), (1.58, y0+.20, 1), (1.0, y0+.20, 1)], (.84, .81, .75), g, usura=.0); b = y0+.20
        P = [(1.04, b, 1), (1.04, b+.10, 1), (1.00, b+.14, 1), (.93, b+.17, 1), (.90, b+.23, 1), (.86, b+.25, 1), (.86, b+.66, 1), (.90, b+.68, 1), (.92, b+.73, 1), (1.00, b+.79, 1), (1.02, b+.82, 1), (1.02, b+.91, 1), (.99, b+.94, 1), (.66, b+.945, 0), (.60, b+.90, 0), (.58, b+.60, 0), (.58, b-.3, 0)]
        giro(m, 'marmo', c, P, MA, g, 48, usura=.035)
        for i in range(8):        # specchiature delle otto facce; stemma del Comune su quella verso la piazza
            t = math.pi/4*i+math.pi/4; N = np.array([math.cos(t), 0, math.sin(t)]); w = np.array([-N[2], 0, N[0]]); o = np.array([c[0], 0, c[1]])+N*.862; h0, h1, l = b+.31, b+.60, .25; q = lambda a, h, d=0.: tuple(o+w*a+N*d+np.array([0, h, 0]))
            for a0, a1, k0, k1 in ((-l, l, h0, h0+.028), (-l, l, h1-.028, h1), (-l, -l+.028, h0, h1), (l-.028, l, h0, h1)):
                z = [q(a0, k0, .018), q(a1, k0, .018), q(a1, k1, .018), q(a0, k1, .018)]; v = np.cross(np.subtract(z[1], z[0]), np.subtract(z[2], z[0])); m.quad('marmo', *(z if v@N > 0 else z[::-1]), MA)
                for A, B in (((a0, k0), (a1, k0)), ((a1, k1), (a0, k1)), ((a0, k1), (a0, k0)), ((a1, k0), (a1, k1))): z = [q(*A, .018), q(*B, .018), q(*B), q(*A)]; m.quad('marmo', *z, MA); m.quad('marmo', *z[::-1], MA)
            if i % 2 == 0: S_ = [q(a*l*.55, h0+.05+(h1-h0-.10)*e, .02) for a, e in ((-1, 1), (1, 1), (1, .45), (.55, .12), (0, 0), (-.55, .12), (-1, .45))]; v = np.cross(np.subtract(S_[1], S_[0]), np.subtract(S_[2], S_[0])); m.fan('marmo', S_ if v@N > 0 else S_[::-1], tuple(x*.9 for x in MA))
        m.acqua(F, -.60, .60, -.60, .60, b+.05, 3.4, True); top = b+.93
        fe = (.40, .37, .35)      # arco di ferro battuto con volute
        A = [(-.80, top-.04)]+[(-.80+.0*k, top+.45*k) for k in (1, 2, 3)]+[(-.80*math.cos(t), top+1.35+.62*math.sin(t)) for t in np.linspace(.2, math.pi-.2, 9)]+[(.80, top+.45*k) for k in (3, 2, 1)]+[(.80, top-.04)]
        for b_ in (0,): [palo(m, F(a[0], a[1], b_), F(d[0], d[1], b_), .026, .026, fe, 'ferro', 6) for a, d in zip(A, A[1:])]
        for e in (-1, 1):
            q = [(e*(.80-.16+.16*math.cos(t)*(1-t/9)), top+1.18+.16*math.sin(t)*(1-t/9)) for t in np.linspace(0, 6.6, 15)]; [palo(m, F(*a, 0), F(*d, 0), .013, .013, fe, 'ferro', 4) for a, d in zip(q, q[1:])]; m.box('ferro', F, e*.80-.07, e*.80+.07, top-.05, top+.03, -.07, .07, fe, -1, True)
            giro(m, 'ferro', F(e*.80, 0, 0)[::2], [(.045, top+.62, 0), (.045, top+.68, 0)], fe, g, 8)
        yt = top+1.97; palo(m, F(0, yt, 0), F(0, yt+.30, 0), .02, .006, fe, 'ferro', 5); yc = yt-.34; palo(m, F(0, yt, 0), F(0, yc+.2, 0), .013, .013, fe, 'ferro', 4); carrucola(m, F, yc)
        palo(m, F(.13, yc, 0), F(.13, top+.36, 0), .012, .012, (.72, .62, .46), 'tela', 5); secchio(m, *F(.13, top-.14, 0), g); palo(m, F(-.13, yc, 0), F(-.77, top+.50, .03), .012, .012, (.72, .62, .46), 'tela', 5); [palo(m, F(-.80, top+.44+k*.03, -.05), F(-.80, top+.45+k*.03, .05), .034, .034, (.72, .62, .46), 'tela', 6) for k in range(4)]; palo(m, F(-.78, top+.44, .04), F(-.76, top+.04, .10), .012, .012, (.72, .62, .46), 'tela', 5)
        secchio(m, *F(1.35, b, .55), g, .16)
        # abbeveratoio
        G = telaio(F(0, 0, 2.15), u); m.box('marmo', G, -.85, .85, y-.2, y+.50, -.05, .06, MA); m.box('marmo', G, -.85, .85, y-.2, y+.50, .46, .57, MA); [m.box('marmo', G, a, a+.11, y-.2, y+.50, .06, .46, MA) for a in (-.85, .74)]; m.acqua(G, -.745, .745, .055, .465, y+.38, .30)
    else:
        P = [(.98, y-.5, 0), (.98, y+.12, 0), (.86, y+.14, 0), (.83, y+.72, 0), (.52, y+.72, 0), (.52, y-.2, 0)]; giro(m, 'muratura', c, P, (.88, .84, .77), g, 24)
        for i in range(7):       # corona di lastre disuguali
            a, b = 2*math.pi*(i+.015)/7, 2*math.pi*(i+.985)/7; h = y+.72; e = g.uniform(.13, .17); R0, R1 = .50, .92+g.uniform(-.02, .04); k = g.uniform(.82, 1.05); cc = tuple(v*k for v in (.80, .77, .72))
            for t0, t1 in ((a, (a+b)/2), ((a+b)/2, b)):
                f = lambda r, t, z: (c[0]+r*math.cos(t), h+z, c[1]+r*math.sin(t))
                m.quad('pietra', f(R0, t1, e), f(R1, t1, e), f(R1, t0, e), f(R0, t0, e), cc); m.quad('pietra', f(R1, t0, 0), f(R1, t0, e), f(R1, t1, e), f(R1, t1, 0), cc); m.quad('pietra', f(R0, t1, 0), f(R0, t1, e), f(R0, t0, e), f(R0, t0, 0), cc)
        m.acqua(F, -.53, .53, -.53, .53, y+.1, 3.0, True); top = y+.87; yb = y+2.75
        for e in (-1, 1): m.box('legno', F, e*1.06-.075, e*1.06+.075, y-.4, yb, -.075, .075, LE); [palo(m, F(e*1.06, yb-.55, 0), F(e*1.06, yb-.02, s*.55), .045, .045, LE, 'legno', 5) for s in (-1, 1)]; m.box('legno', F, e*1.06-.06, e*1.06+.06, yb-.06, yb+.06, -.72, .72, LE, -1, True); [palo(m, F(e*1.06, yb+.02, s*.72), F(e*1.06, yb+.56, 0), .05, .05, LE, 'legno', 5) for s in (-1, 1)]
        for s in (-1, 1):        # falde di lastre sovrapposte
            for r in range(3):
                for k in range(6):
                    a0, a1 = -1.38+k*.46+g.uniform(-.01, .01), -1.38+(k+1)*.46-.012; b0, b1 = .84-r*.28, .84-(r+1)*.28-.07; hh = lambda b: yb+.10+.56*(1-max(b, 0)/.78); d = .022+.018*r+g.uniform(0, .008); X = [F(a0, hh(b0)+d, s*b0), F(a1, hh(b0)+d, s*b0), F(a1, hh(b1)+d-.012, s*max(b1, 0)), F(a0, hh(b1)+d-.012, s*max(b1, 0))]; v = np.cross(np.subtract(X[1], X[0]), np.subtract(X[3], X[0])); X = X if v[1] > 0 else X[::-1]; q = g.uniform(.75, 1.05)
                    m.quad('tetto', *X, (q,)*3); m.quad('legno', *[(p[0], p[1]-.045, p[2]) for p in X[::-1]], LE, .5); z = [F(a0, hh(b0)+d, s*b0), F(a1, hh(b0)+d, s*b0), F(a1, hh(b0)+d-.045, s*b0), F(a0, hh(b0)+d-.045, s*b0)]; m.quad('tetto', *z, (q*.8,)*3); m.quad('tetto', *z[::-1], (q*.8,)*3)
        palo(m, F(-1.42, yb+.71, 0), F(1.42, yb+.71, 0), .07, .07, (.7, .7, .7), 'tetto', 6)
        yr = top+.72; palo(m, F(-1.30, yr, 0), F(1.12, yr, 0), .075, .075, (.62, .50, .38), 'legno', 9)      # verricello con manovella
        for k in range(9): giro_ = -.22+k*.05; palo(m, F(giro_, yr, 0), F(giro_+.035, yr, 0), .095, .095, (.74, .64, .48), 'tela', 9)
        palo(m, F(-1.30, yr, 0), F(-1.30, yr-.32, .10), .022, .022, (.42, .4, .38), 'ferro', 5); palo(m, F(-1.30, yr-.32, .10), F(-1.52, yr-.32, .10), .025, .025, LE, 'legno', 6)
        palo(m, F(.10, yr-.09, 0), F(.10, top+.30, 0), .012, .012, (.72, .62, .46), 'tela', 5); secchio(m, *F(.10, top-.20, 0), g); secchio(m, *F(.95, y+.07, 1.0), g, .16)
