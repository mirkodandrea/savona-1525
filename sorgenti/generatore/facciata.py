"""Ornamento esterno della cattedrale: portali strombati con lunette dipinte, archetti veri, cornici, tarsie, colonnine dei chiostri.
Documentati: tre porte, fasce bianche e nere, protiro. Forme, lunette e tarsie sono ipotesi sul modello delle facciate gotiche liguri (Genova, San Matteo e Sant'Agostino)."""
import math
import numpy as np
from maglia import atl
MA, NE, VE, RO, GR = (.92, .90, .86), (.14, .15, .16), (.24, .34, .28), (.56, .26, .20), (.74, .71, .66)
class Fac:
    def __init__(s, m, F, y0): s.m = m; s.F = F; s.y0 = y0; s.O = np.array(F(0, 0, 0)); s.fx = np.subtract(F(1, 0, 0), s.O); s.fb = np.subtract(F(0, 0, 1), s.O); s.Y = np.array((0., 1., 0.))
    def q(s, mat, P, n, col=MA, ao=.8, uv=None):
        if np.dot(np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0])), n) < 0: P = P[::-1]; uv = uv and uv[::-1]
        s.m.quad(mat, *P, col, ao, None, uv)
    def giro(s, b, ys, prof, N=20, col=MA, col2=None, nc=11, ao=.8):
        """archivolto: prof = [(raggio, a)] dal fuori al dentro, semicerchio sopra ys"""
        pt = lambda t, r, a: s.F(a, ys+r*math.sin(t), b+r*math.cos(t))
        if col2: N = nc*2
        for i in range(N):
            t0, t1 = math.pi*i/N, math.pi*(i+1)/N; tm = (t0+t1)/2; e = s.Y*math.sin(tm)+s.fb*math.cos(tm); c = col2 if col2 and (i*nc//N) % 2 else col
            for (r0, a0), (r1, a1) in zip(prof, prof[1:]): s.q('marmo', [pt(t0, r0, a0), pt(t1, r0, a0), pt(t1, r1, a1), pt(t0, r1, a1)], e*(a0-a1)+s.fx*(r1-r0), c, ao)
    def toro(s, b, ys, rc, ac, r, corda=0, col=MA, N=30, K=8):
        def f(u, v): t, p = math.pi*u, 2*math.pi*v; k = r*(1+.22*math.cos(2*p+corda*t)) if corda else r; q = rc+k*math.cos(p); return s.F(ac+k*math.sin(p), ys+q*math.sin(t), b+q*math.cos(t))
        d = 1e-3; o = np.array(f(.5, 0)); n = np.cross(np.array(f(.5+d, 0))-o, np.array(f(.5, d))-o); s.m.superficie('marmo', f, N*(3 if corda else 1), K, col, .8, inv=np.dot(n, s.Y) < 0)
    def colonnina(s, a, b, y, yt, r, col=MA, corda=False):
        c = s.F(a, 0, b); p = (c[0], c[2]); Y = s.y0
        s.m.tornito('marmo', p, [(r*1.7, Y+y), (r*1.7, Y+y+.08), (r*1.35, Y+y+.12), (r*1.5, Y+y+.16), (r, Y+y+.21), (r*.92, Y+yt-.34), (r*1.2, Y+yt-.32), (r*1.2, Y+yt-.29), (r*.98, Y+yt-.27), (r*1.15, Y+yt-.14), (r*1.75, Y+yt-.05), (r*1.8, Y+yt)], 14, col)
        for k in range(6):       # foglie del capitello
            t = 2*math.pi*k/6; g = lambda u, v, t=t: s.F(a+(r*1.05+r*(.15+.85*v*v))*math.cos(t+(u-.5)*.85*(1-.5*v)), yt-.27+.21*v-.05*max(0, v-.75)*4, b+(r*1.05+r*(.15+.85*v*v))*math.sin(t+(u-.5)*.85*(1-.5*v))); s.m.superficie('marmo', g, 3, 4, col, .8)
    def scatola(s, *v, col=MA, mat='marmo'): s.m.box(mat, s.F, *v, col, -1, True)
    def portale(s, b, w, ys, lun, rg, passi=2, stemmi=True):
        """luce w, imposta ys, raggio esterno rg; tre risalti con colonnine e archivolti a conci"""
        r = w/2; dr = (rg-r)/passi; d = .16
        for k in range(passi):
            r0 = r+dr*k; a1 = -d*(k+1)
            for e in (-1, 1): s.scatola(a1, .0, 0, ys-.02, *sorted((b+e*(r0+.02), b+e*(r0+dr))), col=MA if k % 2 == 0 else NE); s.scatola(a1-.03, 0, 0, .34, *sorted((b+e*(r0-.01), b+e*(r0+dr+.02)))); s.scatola(a1-.05, .0, ys-.05, ys+.10, *sorted((b+e*(r0-.02), b+e*(r0+dr+.03)))); s.colonnina(a1-.05, b+e*(r0+.03), .34, ys-.05, .062, col=(MA, RO, MA)[k % 3])
            s.giro(b, ys+.10, [(r0+dr, 0), (r0+dr, a1), (r0, a1), (r0, a1+d+.02)], col=MA, col2=NE, nc=13+k*2); s.toro(b, ys+.10, r0+.02, a1-.03, .058, corda=26 if k % 2 == 0 else 0, col=GR)
        s.giro(b, ys+.10, [(rg+.11, 0), (rg+.11, -d*passi-.05), (rg+.02, -d*passi-.09), (rg, -d*passi)])
        # architrave scolpito e lunetta dipinta
        s.scatola(-.10, .32, ys-.30, ys+.10, b-r-.02, b+r+.02); X = [s.F(-.104, ys-.26, b+r), s.F(-.104, ys-.26, b-r), s.F(-.104, ys+.06, b-r), s.F(-.104, ys+.06, b+r)]; s.m.quadro('rorn1', *X, None, (.95, .92, .86), .8)
        mt, u0, v0, u1, v1 = atl(lun); N = 20; P = lambda t: s.F(.16, ys+.10+r*math.sin(t), b+r*math.cos(t)); U = lambda t: (u0+(u1-u0)*(.5-.49*math.cos(t)), v0+(v1-v0)*(.02+.96*math.sin(t))); c = s.F(.16, ys+.10, b); uc = (u0+(u1-u0)*.5, v0+(v1-v0)*.02)
        for i in range(N):
            t0, t1 = math.pi*i/N, math.pi*(i+1)/N; T = [c, P(t0), P(t1)]; V = [uc, U(t0), U(t1)]
            if np.dot(np.cross(np.subtract(T[1], T[0]), np.subtract(T[2], T[0])), s.fx) > 0: T, V = T[::-1], V[::-1]
            s.m.tri(mt, *T, (1, 1, 1), .85, None, tuple(V))
    def archetti(s, b0, b1, fy, d=.17, passo=.62):
        """archetti pensili veri su peducci, lungo una linea anche inclinata"""
        n = max(1, round(abs(b1-b0)/passo)); st = (b1-b0)/n; r = abs(st)*.36
        for i in range(n):
            bA, bB = b0+i*st, b0+(i+1)*st; bm = (bA+bB)/2; yA, yB = fy(bA), fy(bB); yt = lambda b: yA+(yB-yA)*(b-bA)/st; yc = min(yA, yB)-.30-r
            P = [(bA, yc)]+[(bm-math.copysign(r, st)*math.cos(math.pi*j/10), yc+r*math.sin(math.pi*j/10)) for j in range(11)]+[(bB, yc)]
            for (p, y), (p1, y1) in zip(P, P[1:]):
                if abs(p1-p) > 1e-4: s.q('marmo', [s.F(-d, y, p), s.F(-d, y1, p1), s.F(-d, yt(p1), p1), s.F(-d, yt(p), p)], -s.fx)
                nn = s.Y*(-1 if abs(p1-p) > 1e-4 else 0)+s.fb*(bm-(p+p1)/2)*3; s.q('marmo', [s.F(-d, y, p), s.F(-d, y1, p1), s.F(0, y1, p1), s.F(0, y, p)], nn, GR, .6)
            for z0, z1, dd in ((-.0, -.13, d), (-.13, -.24, d*.6)): s.scatola(-dd, 0, yc+z1, yc+z0, bA-.09, bA+.09)
        for z0, z1, dd in ((.0, .10, d+.06), (.10, .20, d+.14)):
            for i in range(n): bA, bB = b0+i*st, b0+(i+1)*st; X = [s.F(-dd, fy(bA)+z0, bA), s.F(-dd, fy(bB)+z0, bB), s.F(-dd, fy(bB)+z1, bB), s.F(-dd, fy(bA)+z1, bA)]; s.q('marmo', X, -s.fx); s.q('marmo', [X[0], X[1], s.F(.02, fy(bB)+z0, bB), s.F(.02, fy(bA)+z0, bA)], -s.Y, GR); s.q('marmo', [X[3], X[2], s.F(.02, fy(bB)+z1, bB), s.F(.02, fy(bA)+z1, bA)], s.Y)
    def cornice(s, b0, b1, y):
        s.scatola(-.10, 0, y-.10, y, b0, b1); s.scatola(-.17, 0, y, y+.09, b0, b1); n = int((b1-b0)/.24); [s.scatola(-.15, 0, y-.09, y-.005, b0+(b1-b0)*(i+.28)/n, b0+(b1-b0)*(i+.72)/n) for i in range(n)]
    def tarsia(s, b, y, r, c=(VE, RO)):
        """disco intarsiato: stella a otto punte entro cornice"""
        pt = lambda t, q, a: s.F(a, y+q*math.sin(t), b+q*math.cos(t)); N = 32
        for i in range(N):
            t0, t1 = 2*math.pi*i/N, 2*math.pi*(i+1)/N; tm = (t0+t1)/2; e = s.Y*math.sin(tm)+s.fb*math.cos(tm)
            for (r0, a0), (r1, a1) in zip([(r+.10, 0), (r+.10, -.05), (r+.02, -.07), (r, -.02)], [(r+.10, -.05), (r+.02, -.07), (r, -.02), (r, -.012)]): s.q('marmo', [pt(t0, r0, a0), pt(t1, r0, a0), pt(t1, r1, a1), pt(t0, r1, a1)], e*(a0-a1)+s.fx*(r1-r0))
            s.q('marmo', [pt(t0, 0, -.012), pt(t0, r, -.012), pt(t1, r, -.012), pt(tm, 0.001, -.012)], -s.fx, c[0])
        for i in range(8):
            t = math.pi/4*i; T = [pt(t, r*.94, -.018), pt(t+math.pi/8, r*.42, -.018), pt(t, 0, -.018), pt(t-math.pi/8, r*.42, -.018)]; s.q('marmo', T, -s.fx, MA if i % 2 else (.96, .93, .86)); t += math.pi/8; T = [pt(t, r*.9, -.015), pt(t+.16, r*.70, -.015), pt(t, r*.5, -.015), pt(t-.16, r*.70, -.015)]; s.q('marmo', T, -s.fx, c[1])
        s.q('marmo', [pt(math.pi/2*i, r*.2, -.024) for i in range(4)], -s.fx, c[1])
def orna(m, F, y0, W, N, HL, HC, yl, yc):
    f = Fac(m, F, y0); f.portale(0, 2.5, 3.4, 'lunetta0', 1.56, 2)
    for e, l in ((-1, 'lunetta1'), (1, 'lunetta2')):
        f.portale(e*7.2, 1.7, 2.6, l, 1.36, 3); [f.scatola(-.07, .02, 5.60, 5.70, *sorted((e*7.2+q*.46, e*7.2+q*.62))) for q in (-1, 1)]
        for q in (-1, 1): f.scatola(-.06, .02, 5.70, 7.5, *sorted((e*7.2+q*.47, e*7.2+q*.58)))
        f.scatola(-.13, .02, 5.52, 5.66, e*7.2-.68, e*7.2+.68); f.tarsia(e*3.6, 6.15, .52); f.tarsia(e*3.6, 3.4, .40, (RO, VE)); f.tarsia(e*6.9, 13.0, 0.01) if 0 else None
    for b0, b1 in ((-W+.36, -N-.46), (-N+.26, -2.45), (2.45, N-.26), (N+.46, W-.36)): f.cornice(b0, b1, 5.12)
    f.archetti(-W, -N-.4, yl); f.archetti(W, N+.4, yl); f.archetti(-N-.4, 0, yc); f.archetti(N+.4, 0, yc)
    return f
