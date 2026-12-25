"""Rosone della facciata: strombo, cornici, traforo a sedici colonnine, vetrata unica vista da fuori e da dentro.
Forma ipotetica, sul modello dei rosoni gotici liguri: di quello di Savona non resta alcun disegno."""
import math
import numpy as np
from maglia import atl
MA, NERO, MB = (.92, .90, .86), (.13, .14, .15), (.80, .76, .70)
R0, RV = 2.35, 2.0          # luce del muro, raggio della vetrata
def rosone(m, F, yo, ae=0.0, ai=.95):
    pt = lambda t, q, a: F(a, yo+q*math.sin(t), q*math.cos(t)); fx = np.subtract(F(1, 0, 0), F(0, 0, 0)); am = (ae+ai)/2-.02
    def q4(mat, P, n, col=MA, ao=.8): k = np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0])); m.quad(mat, *(P if np.dot(k, n) >= 0 else P[::-1]), col, ao)
    def giro(prof, col=MA, N=64, col2=None, nc=32, ao=.8, v=None):
        """anello con profilo [(raggio, a)]; col2 = conci alterni; v = verso della normale lungo a quando il tratto e' piano"""
        for i in range(N):
            t0, t1 = 2*math.pi*i/N, 2*math.pi*(i+1)/N; c = col2 if col2 and int(i*nc/N) % 2 else col; tm = (t0+t1)/2; e = np.subtract(pt(tm, 1, 0), pt(tm, 0, 0))
            for (r0, a0), (r1, a1) in zip(prof, prof[1:]):
                n = e*(a0-a1)+fx*(r1-r0); q4('marmo', [pt(t0, r0, a0), pt(t1, r0, a0), pt(t1, r1, a1), pt(t0, r1, a1)], n if v is None else fx*v, c, ao)
    def toro(rc, ac, r, N=64, K=8, corda=0, col=MA, ao=.8, c=(0, 0)):
        """toro (corda>0: cordone tortile) attorno al centro del rosone o a c=(raggio, angolo)"""
        cy, cb = c[0]*math.sin(c[1]), c[0]*math.cos(c[1])
        def f(u, v): t, p = 2*math.pi*u, 2*math.pi*v; k = r*(1+.22*math.cos(2*p+corda*t)) if corda else r; q = rc+k*math.cos(p); return F(ac+k*math.sin(p), yo+cy+q*math.sin(t), cb+q*math.cos(t))
        d = 1e-3; o = np.array(f(0, 0)); n = np.cross(np.array(f(d, 0))-o, np.array(f(0, d))-o); e = np.subtract(F(0, 0, 1), F(0, 0, 0)); m.superficie('marmo', f, N, K, col, ao, inv=np.dot(n, e) < 0)
    # fuori: conci bianchi e neri in facciata, poi gola, toro, cordone, foglie, listello fino al vetro (profilo dal grande al piccolo: normale verso chi guarda)
    giro([(2.98, ae), (2.98, ae-.07), (2.62, ae-.07), (2.55, ae-.02), (2.43, ae-.015)], MA, 64, NERO); toro(2.99, ae-.05, .055); toro(2.50, ae-.02, .085, 128, 10, corda=44, col=MB)
    giro([(2.44, ae-.02), (2.38, ae+.02), (2.34, ae+.07), (2.28, ae+.07)]); toro(2.26, ae+.10, .06)
    for i in range(48):          # giro di foglie nella gola
        t = 2*math.pi*(i+.5)/48
        def fo(u, v, t=t): s = (u*2-1)*.056*math.sin(math.pi*min(1, .25+v*.75))**.7; q = 2.235-.10*v; return F(ae+.12+.10*v-.05*math.sin(math.pi*v)-.012*(1-(u*2-1)**2), yo+q*math.sin(t+s), q*math.cos(t+s))
        d = 1e-3; o = np.array(fo(.5, .5)); n = np.cross(np.array(fo(.5+d, .5))-o, np.array(fo(.5, .5+d))-o); m.superficie('marmo', fo, 4, 4, MA, .75, inv=np.dot(n, fx) > 0)
    giro([(2.27, ae+.10), (2.22, ae+.16), (2.12, ae+.24), (2.12, ae+.27), (RV+.04, ae+.27), (RV, ae+.31), (RV, am)], MB); toro(2.07, ae+.25, .05, 128, 8, corda=36)
    # dentro: strombo liscio e cornice a conci
    giro([(RV, am), (RV, ai-.34), (RV+.05, ai-.30), (R0-.03, ai-.02), (R0-.03, ai+.05)]); giro([(R0-.03, ai+.05), (2.60, ai+.05), (2.60, ai)], MA, 64, NERO); toro(2.63, ai+.03, .035)
    # vetrata unica: stesso disegno dalle due parti
    mt, u0, v0, u1, v1 = atl('rosone'); U = lambda t, q: (u0+(u1-u0)*(.5-.497*q*math.cos(t)), v0+(v1-v0)*(.5+.497*q*math.sin(t))); N = 64
    for i in range(N):
        t0, t1 = 2*math.pi*i/N, 2*math.pi*(i+1)/N
        for a, mat, v in ((am-.004, 'vetf', -1), (am+.004, mt, 1)):
            P, V = [pt(0, 0, a), pt(t0, RV, a), pt(t1, RV, a)], [U(0, 0), U(t0, 1), U(t1, 1)]
            if np.dot(np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0])), fx*v) < 0: P, V = P[::-1], V[::-1]
            m.tri(mat, *P, (1, 1, 1), .9, None, tuple(V))
    # traforo passante, spesso 22 cm, in controluce da entrambe le parti
    s = .11
    toro(.62, am, .075, 48, 8); toro(.70, am-s, .03, 64, 6, corda=20); toro(.70, am+s, .03, 64, 6, corda=20)
    def tubo(t, prof, K=10):
        """colonnina radiale: profilo [(raggio dal centro, spessore)]"""
        d = (math.cos(t), math.sin(t)); x = (-d[1], d[0]); g = lambda q, r, p: F(am+r*math.sin(p)*1.35, yo+q*d[1]+x[1]*r*math.cos(p), q*d[0]+x[0]*r*math.cos(p))
        for (q0, r0), (q1, r1) in zip(prof, prof[1:]):
            for k in range(K): p0, p1 = 2*math.pi*k/K, 2*math.pi*(k+1)/K; pm = (p0+p1)/2; q4('marmo', [g(q0, r0, p0), g(q1, r1, p0), g(q1, r1, p1), g(q0, r0, p1)], np.subtract(g(0, 1, pm), g(0, 0, pm)))
    hw = math.pi/16; J = 18; lob = lambda x: 1.40+max(.19*math.sqrt(max(0, 1-((abs(x)-.60)/.40)**2)), (.13+.20*math.sqrt(max(0, 1-(x/.42)**2))) if abs(x) < .42 else 0)
    for i in range(16):
        t = 2*math.pi*i/16; c = t+hw; tubo(t, [(.68, .085), (.73, .085), (.75, .06), (.77, .066), (.79, .046), (1.24, .042), (1.25, .058), (1.27, .05), (1.33, .088), (1.36, .095), (1.40, .095)])
        for j in range(J):       # archetto trilobo fra due colonnine e campitura fino all'anello
            x0, x1 = -1+2*j/J, -1+2*(j+1)/J; a0, a1 = c+hw*x0, c+hw*x1; r0, r1 = lob(x0), lob(x1)
            for a, v in ((am-s, -1), (am+s, 1)): q4('marmo', [pt(a0, r0, a), pt(a1, r1, a), pt(a1, 1.80, a), pt(a0, 1.80, a)], fx*v)
            q4('marmo', [pt(a0, r0, am-s), pt(a1, r1, am-s), pt(a1, r1, am+s), pt(a0, r0, am+s)], np.subtract(pt(c, 0, 0), pt(c, 1, 0)))
        for a in (am-s, am+s): toro(.085, a, .022, 16, 6, c=(1.69, t)); toro(.03, a, .03, 10, 5, c=(1.69, t))
    giro([(1.80, am+s), (1.86, am+s+.03), (RV, am+s+.03)], v=1); giro([(1.80, am-s), (1.86, am-s-.03), (RV, am-s-.03)], v=-1); toro(1.83, am-s-.02, .035); toro(1.83, am+s+.02, .035)
