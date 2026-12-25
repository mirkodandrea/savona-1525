"""Scala del presbiterio (sette gradini: Giordano) e cancello del coro. Numero dei gradini documentato; balaustre, pilastrini e finiture sono ipotesi."""
import math, random
import numpy as np
import arredi_duomo as AD
MA, M2 = (.96, .94, .90), (.90, .87, .81)
X0, PED, ALZ, N, A0, H = 21.88, .36, .17, 7, 24.4, 1.19

def _q(a, b, r): return [(a-r, b-r), (a+r, b-r), (a+r, b+r), (a-r, b+r)]

def balaustrino(m, c, y, h, r, mat='marmo', col=MA, lati=16):
    """colonnina a candelabro: base, vaso, nodo, collarino; poggia tutta sul piano"""
    p = [(1.0, 0), (1.0, .05), (.72, .075), (.86, .11), (.62, .15), (.50, .19), (.80, .30), (.98, .40), (.92, .47), (.52, .62), (.44, .72), (.44, .80), (.66, .83), (.66, .865), (.48, .89), (.78, .94), (.95, .955), (.95, 1.0)]
    m.tornito(mat, c, [(0, y)]+[(q*r, y+t*h) for q, t in p]+[(0, y+h)], lati, col, .5)

def pilastrino(s, a, b, r, y0, y1, pomo=True, facce=((-1, 0),)):
    """pilastrino quadrato: zoccolo sagomato, fusto con specchio incassato e rilievo, cimasa, pigna che poggia per intero"""
    m, F, Y = s.m, s.F, 0; P = _q(a, b, r); h = y1-y0
    AD.giro(s, 'marmo', P, [(.045, y0), (.045, y0+.085)]+AD.toro(.030, y0+.085, y0+.115, .018)+AD.gola(.030, y0+.115, .0, y0+.155), MA); AD.giro(s, 'marmo', P, [(0, y0+.155), (0, y1-.115)], MA)
    AD.giro(s, 'marmo', P, [(0, y1-.115), (.012, y1-.115), (.012, y1-.098), (.004, y1-.092)]+AD.gola(.004, y1-.092, .048, y1-.040)+[(.058, y1-.040), (.058, y1-.006), (.052, y1)], MA); AD.coperchio(s, 'marmo', AD.scosta(P, .052), y1, 1, MA)
    for n in ((-1, 0), (0, 1), (0, -1), (1, 0)):
        G = AD.piano(s, a+n[0]*r, b+n[1]*r, n); w, lo, hi = r*1.30, y0+.215, y1-.175
        if hi-lo < .2: continue
        nn = np.subtract(G(0, 0, 1), G(0, 0, 0))
        for x0, x1, h0, h1 in ((-w/2-.022, -w/2, lo-.022, hi+.022), (w/2, w/2+.022, lo-.022, hi+.022), (-w/2, w/2, lo-.022, lo), (-w/2, w/2, hi, hi+.022)):
            c = [G(x0, h0, .011), G(x1, h0, .011), G(x1, h1, .011), G(x0, h1, .011)]; s._f('marmo', c, nn, MA)
            for (p, q), v in zip((((x0, h0), (x1, h0)), ((x1, h1), (x0, h1)), ((x1, h0), (x1, h1)), ((x0, h1), (x0, h0))), ((0, -1), (0, 1), (1, 0), (-1, 0))):
                s._f('marmo', [G(*p, 0), G(*q, 0), G(*q, .011), G(*p, .011)], np.subtract(G(v[0], v[1], 0), G(0, 0, 0)), M2)
        if n in facce: AD.rilievo(s, 'angelo', G, w, min(hi-lo, w*3.0), lo+max(0, (hi-lo-w*3.0)/2), .055, .008, r=(.04, .01, .96, .99), sfuma=1.5, sx=AD.destra(s, n), col=MA)
    if pomo:
        c = F(a, 0, b); yy = s.y0+y1; R = r*.86
        p = [(R, 0), (R, .022), (R*.80, .034), (R*.52, .050), (R*.44, .075), (R*.52, .092), (R*.86, .118), (R*.98, .150), (R*1.0, .185), (R*.90, .225), (R*.68, .262), (R*.38, .292), (R*.14, .308), (0, .314)]
        m.tornito('marmo', (c[0], c[2]), [(0, yy)]+[(q, yy+t) for q, t in p], 28, MA, .5)
        for k in range(10):      # foglie della pigna
            t = 2*math.pi*k/10
            for j, (rr, h0, h1) in enumerate(((R*.92, .118, .205), (R*.94, .165, .262))):
                t_ = t+j*math.pi/10; g = lambda u, v: F(a+(rr*(1-.36*v**2)+.012*(1-u*u)*(1-v*.3))*math.cos(t_+u*.26*(1-v)), y1+h0+(h1-h0)*v, b+(rr*(1-.36*v**2)+.012*(1-u*u)*(1-v*.3))*math.sin(t_+u*.26*(1-v)))
                AD.griglia(s, 'marmo', [[g(u, v) for u in (-1, -.5, 0, .5, 1)] for v in (0, .35, .7, .96)], np.array(s.n(math.cos(t_), math.sin(t_))), M2)

def gradini(s):
    """pedate col bordo a toro, consumate al centro; ogni gradino in tre lastre"""
    g = random.Random(1524); BB = 1.60
    for i in range(N):
        a, y = X0+PED*i, ALZ*i; Y = y+ALZ; gi = [-BB, -.56+g.uniform(-.22, .22), .56+g.uniform(-.22, .22), BB]
        prof = [(0, y), (0, Y-.062), (-.012, Y-.056), (-.020, Y-.048), (-.034, Y-.044), (-.043, Y-.032), (-.044, Y-.020), (-.038, Y-.008), (-.024, Y-.001), (-.006, Y), (.06, Y), (.16, Y), (.27, Y), (PED+.02, Y)]
        for b0, b1 in zip(gi, gi[1:]):
            B = np.linspace(b0+.0012, b1-.0012, max(4, int((b1-b0)/.16))); c = g.uniform(.93, 1.02); dy = g.uniform(-.0012, .0012)
            cal = lambda da, b: (.010*math.exp(-((abs(b)-.42)/.34)**2)+.004*math.exp(-(b/1.0)**2))*max(0, 1-max(0, da)/.30)*(1 if da > -.06 else 0)
            P = [[s.F(a+da+(.35*cal(0, b) if da < 0 else 0), h+dy-(cal(da, b) if h > Y-.03 else 0), b) for b in B] for da, h in prof]
            for lo, hi in ((0, 2), (1, 10), (9, 14)): AD.griglia(s, 'marmo', P[lo:hi], np.add(s.n(-1, 0), (0, 1, 0)), tuple(v*c for v in MA))

def fianco(s, e):
    """balaustra inclinata: fascia, balaustrini su ogni gradino, corrimano sagomato"""
    m, F = s.m, s.F; b = e*1.66; k = ALZ/PED; a0, a1 = X0+.10, A0+.06; ys = lambda a: ALZ+(a-X0)*k; w = .085
    def trave(h0, h1, w0, sm=0):
        x0, x1 = a0, a1; q = lambda a, h, z: F(a, ys(a)+h, b+z)
        for v in (-1, 1): s._f('marmo', [q(x0, h0, v*w0), q(x1, h0, v*w0), q(x1, h1, v*w0), q(x0, h1, v*w0)], s.n(0, v), MA)
        s._f('marmo', [q(x0, h1, -w0), q(x1, h1, -w0), q(x1, h1, w0), q(x0, h1, w0)], (0, 1, 0), MA); s._f('marmo', [q(x0, h0, -w0), q(x1, h0, -w0), q(x1, h0, w0), q(x0, h0, w0)], (0, -1, 0), M2)
    for v in (-1, 1): s._f('marmo', [F(a0, 0, b+v*w), F(a1, 0, b+v*w), F(a1, ys(a1)+.07, b+v*w), F(a0, ys(a0)+.07, b+v*w)], s.n(0, v), MA)
    trave(.055, .095, w+.016); trave(.62, .645, w-.012); trave(.645, .675, w+.012); trave(.675, .735, w+.030)
    n = 9
    for i in range(n):
        a = a0+.17+(a1-a0-.36)*i/(n-1); c = F(a, 0, b); y = ys(a)+.095; r = .052
        s.scatola('marmo', a-r, a+r, ys(a)+.05, y+.030, b-r, b+r, MA); balaustrino(m, (c[0], c[2]), s.y0+y+.030, .475, r*.93); s.scatola('marmo', a-r, a+r, y+.505, ys(a)+.64, b-r, b+r, MA)

def cancello(s):
    """parapetto del coro: zoccolo, specchi incorniciati con gli stemmi, cimasa, pilastrini alle testate e colonnine a candelabro centrate"""
    sc = s.scatola; am = A0+.21
    for e in (-1, 1):
        p0, p1 = 1.12, 3.76; b0, b1 = sorted((e*p0, e*p1)); f = A0+.12
        sc('marmo', f, A0+.30, H, H+.95, b0, b1, MA)
        for v, a in ((-1, f), (1, A0+.30)):
            G = AD.piano(s, a, 0, (v, 0)); nn = np.subtract(G(0, 0, 1), G(0, 0, 0)); sg = 1 if np.dot(np.subtract(G(1, 0, 0), G(0, 0, 0)), s.n(0, 1)) > 0 else -1; L, R = sorted((sg*(b0+.17), sg*(b1-.17)))
            for pr in ([(.034, H), (.034, H+.085)]+AD.toro(.018, H+.085, H+.112, .015)+AD.gola(.018, H+.112, 0, H+.150), [(0, H+.86)]+AD.gola(0, H+.86, .045, H+.925)+[(.055, H+.925), (.055, H+1.0), (.046, H+1.012), (-.09, H+1.012)]):
                for (d0, y0), (d1, y1) in zip(pr, pr[1:]): s._f('marmo', [G(L, y0, d0), G(R, y0, d0), G(R, y1, d1), G(L, y1, d1)], nn*(y1-y0)+np.array([0, -(d1-d0), 0]), MA)
            if v > 0: continue
            for j in range(2):      # specchi
                c = sg*e*(1.83+1.22*j); w, lo, hi = .50, H+.205, H+.815
                for k, (o, d0, d1) in enumerate(((.045, 0, .016), (.022, .016, .006))):
                    i = .023 if k == 0 else 0
                    for x0, x1, y0, y1 in ((-w-o, -w-i, lo-o, hi+o), (w+i, w+o, lo-o, hi+o), (-w-i, w+i, lo-o, lo-i), (-w-i, w+i, hi+i, hi+o)): s._f('marmo', [G(c+x0, y0, d0 if k else .016), G(c+x1, y0, d0 if k else .016), G(c+x1, y1, d0 if k else .016), G(c+x0, y1, d0 if k else .016)], nn, MA if k == 0 else M2)
                for q in ((-w-.045, lo-.045, w+.045, lo-.045, 0, -1), (-w-.045, hi+.045, w+.045, hi+.045, 0, 1), (-w-.045, lo-.045, -w-.045, hi+.045, -1, 0), (w+.045, lo-.045, w+.045, hi+.045, 1, 0)): s._f('marmo', [G(c+q[0], q[1], 0), G(c+q[2], q[3], 0), G(c+q[2], q[3], .016), G(c+q[0], q[1], .016)], np.subtract(G(q[4], q[5], 0), G(0, 0, 0)), M2)
                s.scudo(f-.010, e*(1.83+1.22*j), H+.51, .23, .285, (j+(1 if e > 0 else 0)*2) % 4)
        for b in (p0, p1):
            pilastrino(s, am, e*b, .165, H, H+1.10, False); c = s.F(am, 0, e*b); y = s.y0+H+1.10
            AD.giro(s, 'marmo', _q(am, e*b, .115), [(0, H+1.10), (0, H+1.15), (-.012, H+1.158)], MA); AD.coperchio(s, 'marmo', AD.scosta(_q(am, e*b, .115), -.012), H+1.158, 1, MA)
            balaustrino(s.m, (c[0], c[2]), y+.058, .74, .098, lati=24); Y = y+.798
            s.m.tornito('marmo', (c[0], c[2]), [(0, Y), (.060, Y), (.075, Y+.02), (.115, Y+.055), (.120, Y+.075), (.105, Y+.082), (0, Y+.082)], 24, MA, .5)
            s.m.tornito('cera', (c[0], c[2]), [(0, Y+.08), (.034, Y+.08), (.033, Y+.30), (.026, Y+.312), (0, Y+.306)], 14, (.95, .90, .76), .7)

def costruisci(s):
    gradini(s); cancello(s)
    for e in (-1, 1): fianco(s, e); pilastrino(s, 21.80, e*1.66, .165, 0, 1.02, True, ((-1, 0),))
