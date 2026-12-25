"""Fonte battesimale (ICCD 4257478): vasca ricavata da un capitello, scolpita ricalcando la fotografia frontale (Wikimedia Commons, CC BY 3.0).
Il rilievo e' disegnato nelle coordinate della foto ingrandita 2.2x a partire da (580,395). Visibile solo la fronte: gli altri tre lati ripetono il disegno (ipotesi)."""
import math, functools
import numpy as np, cv2
CX, SC = 790., 139/1500/100*1.0          # asse della vasca e metri per pixel (orlo largo 1490 px = 1.39 m)
# profilo: (y foto, mezza larghezza px, sporgenza extra)
PROF = [(92, 738), (100, 748), (118, 750), (176, 748), (184, 738), (192, 712), (200, 706), (235, 698), (275, 684), (318, 660), (334, 640), (342, 612), (350, 598), (362, 592), (388, 588), (398, 584), (404, 578), (440, 568), (480, 548), (520, 512), (560, 456), (590, 398), (612, 340), (640, 312), (690, 296)]
@functools.lru_cache(None)
def rilievo():
    """altezze del rilievo, in metri, su 1584x700 px"""
    H = np.zeros((700, 1584), np.float32)
    def tondo(disegna, r, alt, comp=.55):
        nonlocal H
        im = np.zeros(H.shape, np.uint8); disegna(im); d = cv2.distanceTransform(im, cv2.DIST_L2, 5); t = np.clip(d/r, 0, 1); H = np.maximum(H, alt*np.sqrt(np.clip(1-(1-t)**2, 0, 1))+0) if comp else H
    def poli(P): return [np.round(np.array(P)*16).astype(np.int32)]
    def lobo(im, c, L, w, a):     # lobo a foglia: base c, lungo L, largo w, direzione a (rad, 0 = su)
        t = np.linspace(0, 1, 16); b = w*np.sin(np.pi*t**.8)*.5; u = np.array([math.sin(a), -math.cos(a)]); n = np.array([u[1], -u[0]]); P = [np.array(c)+u*L*x+n*y for x, y in zip(t, b)]+[np.array(c)+u*L*x-n*y for x, y in zip(t[::-1], b[::-1])]; cv2.fillPoly(im, poli(P), 255, cv2.LINE_8, 4)
    def spirale(c, r0, giri, a0, verso, coda=()):
        T = np.linspace(0, 1, 60); P = [(c[0]+r0*(1-.80*t)*math.cos(a0+verso*giri*2*math.pi*t), c[1]+r0*(1-.80*t)*math.sin(a0+verso*giri*2*math.pi*t)) for t in T]; return list(coda)+P
    foglie = [108+0, 252, 397, 547, 697, 852, 1006, 1164, 1318, 1455]
    for i, x in enumerate(foglie):            # fascia alta: foglia d'acanto con punta rovesciata, due ordini di lobi
        k = 1 if 0 < i < 9 else .82
        tondo(lambda im: cv2.ellipse(im, (int(x), 268), (17, 62), 0, 0, 360, 255, -1), 15, .012)
        for s in (-1, 1):
            for a, L, w, y in ((.35, 62, 22, 318), (.72, 66, 22, 318), (1.08, 60, 20, 314), (.30, 58, 24, 262), (.70, 50, 20, 258)): tondo(lambda im: lobo(im, (x+s*6*k, y), L*k, w, s*a), 9, .017 if y > 300 else .024)
        for a in (-.45, 0, .45): tondo(lambda im: lobo(im, (x, 236), 56, 30, a), 12, .036)
        im = np.zeros(H.shape, np.uint8); cv2.line(im, (int(x), 330), (int(x), 200), 255, 3); H -= .006*(cv2.GaussianBlur(im, (0, 0), 1.6)/255.)
    for i in range(9): x = (foglie[i]+foglie[i+1])/2; tondo(lambda im: [lobo(im, (x, 236), 46, 13, a) for a in (-.5, 0, .5)], 6, .010)
    for s in (-1, 1):                        # ventre: due girali affrontati per parte, tralcio, palmetta
        X = lambda x: CX+s*x
        for c, r0, giri, a0, v, coda in (((372, 458), 66, 1.35, -math.pi/2, 1, [(500, 412), (440, 396)]), ((258, 452), 58, 1.35, -math.pi/2, -1, [(150, 402), (200, 396)])):
            P = [(X(x), y) for x, y in spirale(c, r0, giri, a0, v, coda)]; tondo(lambda im: cv2.polylines(im, [np.round(P).astype(np.int32)], False, 255, 17), 8.5, .019)
        for P in ([(212, 420), (206, 480), (204, 560), (222, 604)], [(186, 420), (196, 470), (190, 560)], [(330, 520), (310, 560), (250, 590)], [(120, 418), (150, 440), (166, 500), (150, 560), (92, 625)]):
            tondo(lambda im: cv2.polylines(im, [np.round([(X(x), y) for x, y in P]).astype(np.int32)], False, 255, 13), 6.5, .014)
        for x, y, L, w, a in ((352, 500, 52, 24, 2.8), (322, 500, 54, 24, 3.4), (292, 500, 46, 20, 3.9), (470, 470, 86, 20, -.9), (478, 490, 96, 20, -.5), (480, 520, 80, 22, .1), (440, 560, 70, 20, 1.0), (400, 580, 64, 20, 1.4), (520, 480, 60, 22, .3)): tondo(lambda im: lobo(im, (X(x), y), L, w, s*a), 9, .015)
        for a, L in ((.10, 150), (.34, 172), (.60, 176), (.86, 160), (1.15, 130), (1.5, 96)): tondo(lambda im: lobo(im, (X(8), 588), L, 34, s*a), 13, .021)      # palmetta centrale traforata
        tondo(lambda im: cv2.polylines(im, [np.round([(X(x), y) for x, y in ((0, 600), (70, 560), (140, 500), (150, 450), (110, 424), (50, 440), (12, 480))]).astype(np.int32)], False, 255, 12), 6, .018)
        tondo(lambda im: lobo(im, (X(10), 440), 110, 26, s*.95), 10, .022)
    tondo(lambda im: lobo(im, (CX, 446), 84, 50, 0), 20, .030); tondo(lambda im: cv2.fillPoly(im, poli([(CX-46, 690), (CX-30, 600), (CX+30, 600), (CX+46, 690)]), 255, cv2.LINE_8, 4), 22, .020)
    for x, y in ((678, 471), (668, 490), (720, 494), (704, 517), (760, 532), (736, 557), (756, 598)):       # fori di trapano
        for q in (x, 2*CX-x): cv2.circle(H, (int(q), y), 5, -.012, -1)
    r = np.random.default_rng(6); n = cv2.GaussianBlur(r.standard_normal(H.shape).astype(np.float32), (0, 0), 14); n2 = cv2.GaussianBlur(r.standard_normal(H.shape).astype(np.float32), (0, 0), 4); H = cv2.GaussianBlur(H, (0, 0), 3.2)*np.clip(1-.28*n/n.std(), .45, 1.1)+.0011*n/n.std()+.0004*n2/n2.std()
    return H
def vasca(s, a, b, y0, alt=.62, NU=176, NV=110):
    """a,b centro; y0 = quota del piede della vasca"""
    F, m = s.F, s.m; H = rilievo(); Py = np.array([p[0] for p in PROF], float); Pw = np.array([p[1] for p in PROF], float)*.70/750; ys = np.interp(np.linspace(0, 1, NV+1), np.linspace(0, 1, 61), np.interp(np.linspace(0, 1, 61), np.linspace(0, 1, len(Py)), Py))
    ys = np.unique(np.r_[np.linspace(92, 690, NV-len(Py)+3), Py])[::-1]; W = np.interp(ys, Py, Pw); U = np.linspace(-1, 1, NU+1); quota = lambda y: y0+alt*(690-y)/598
    for n in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        t = (-n[1], n[0]); P = np.zeros((len(ys), NU+1, 3))
        for j, (y, w) in enumerate(zip(ys, W)):
            px = CX+U*w/.70*750; h = cv2.remap(H, px[None].astype(np.float32), np.full((1, NU+1), y, np.float32), cv2.INTER_LINEAR)[0]; sm = np.clip((1-np.abs(U))/.05, 0, 1); h = h*.85; d = w*(1-.035*np.abs(U)**8)+h*(.25+.75*sm); x = U*w*(1-.012*np.abs(U)**8)+np.sign(U)*h*(1-sm)*.8
            for i in range(NU+1): P[j, i] = F(a+n[0]*d[i]+t[0]*x[i], quota(y), b+n[1]*d[i]+t[1]*x[i])
        du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0); N = np.cross(du, dv); N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-12); nn = np.array(s.n(*n)); inv = (N@nn).mean() < 0; N = -N if inv else N
        cav = np.array([cv2.remap(cv2.GaussianBlur(H, (0, 0), 9)-H, (CX+U*w/.70*750)[None].astype(np.float32), np.full((1, NU+1), y, np.float32), cv2.INTER_LINEAR)[0] for y, w in zip(ys, W)]); oc = np.clip(1.0-46*np.clip(cav, 0, .02), .30, 1)
        for j in range(len(ys)-1):
            for i in range(NU):
                k = [(j, i), (j, i+1), (j+1, i+1), (j+1, i)]; k = k[::-1] if inv else k; c = oc[j, i]; m.quad('marmo', *[tuple(P[q]) for q in k], (.93*c, .90*c, .83*c), .5*c, tuple(tuple(N[q]) for q in k))
    # orlo piano, interno della vasca, acqua, perni di ferro del coperchio
    MA = (.92, .89, .83); w = float(Pw[0]); yt = quota(92); sp = .115; q = lambda x, z, y: F(a+x, y, b+z); r = w-sp
    for n in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        t = (-n[1], n[0]); g = lambda e, z, y: q(n[0]*z+t[0]*e, n[1]*z+t[1]*e, y); s._f('marmo', [g(-w*.965, w*.975, yt), g(w*.965, w*.975, yt), g(r, r, yt+.004), g(-r, r, yt+.004)], (0, 1, 0), MA); s._f('marmo', [g(-r, r, yt+.004), g(r, r, yt+.004), g(r*.86, r*.86, yt-.30), g(-r*.86, r*.86, yt-.30)], np.negative(s.n(*n)), (.74, .71, .65))
        for e in (-.32, .02, .38): s.scatola('ferro', *sorted((a+n[0]*(w-.05)+t[0]*e-.014, a+n[0]*(w-.05)+t[0]*e+.014)), yt, yt+.022, b+n[1]*(w-.05)+t[1]*e-.014, b+n[1]*(w-.05)+t[1]*e+.014, (.22, .17, .13))
    k = r*.95; m.acqua(lambda a_, y, b_: q(a_, b_, y), -k, k, -k, k, yt-.10, .20)
def fonte(s, a, b):
    F, m, Y = s.F, s.m, s.y0; MA = (.93, .90, .84)
    for r, y0, y1 in ((2.0, 0, .15), (1.55, .15, .30)):          # gradini ottagoni consumati, con toro sul bordo
        for i in range(8):
            v = lambda k, q: (a+q*math.cos(math.pi/8+math.pi/4*k), b+q*math.sin(math.pi/8+math.pi/4*k)); o = (math.cos(math.pi/4*(i+1)), math.sin(math.pi/4*(i+1)))
            K = 8; pt = lambda e, d, y: (lambda p, q: F(p[0]+(q[0]-p[0])*e, y, p[1]+(q[1]-p[1])*e))(v(i, r+d), v(i+1, r+d))
            for j in range(K):
                e0, e1 = j/K, (j+1)/K; cal = lambda e: -.016*math.sin(math.pi*e)**2*(1+.4*math.sin(i*2.1+e*7)); pr = [(-.05, y0, 0), (-.05, y1-.07, 0), (-.012, y1-.062, 0), (0, y1-.035, .5), (-.012, y1-.008, 1), (-.04, y1, 1), (-r*.45 if y1 > .2 else -.62, y1, .3)]
                for (d0, h0, c0), (d1, h1, c1) in zip(pr, pr[1:]): X = [pt(e0, d0, h0+cal(e0)*c0), pt(e1, d0, h0+cal(e1)*c0), pt(e1, d1, h1+cal(e1)*c1), pt(e0, d1, h1+cal(e0)*c1)]; s._f('marmo', X, np.array(s.n(*o))*max(.05, h1-h0)+np.array([0, max(0, d0-d1), 0]), MA)
        for i in range(8): p, q = v(i, r*.6), v(i+1, r*.6); m.tri('marmo', F(p[0], y1-.004, p[1]), F(q[0], y1-.004, q[1]), F(a, y1-.004, b), MA, .5)
    c = F(a, 0, b); m.tornito('marmo', (c[0], c[2]), [(.60, Y+.30), (.60, Y+.40), (.575, Y+.43), (.50, Y+.45), (.47, Y+.50), (.455, Y+.56), (.46, Y+.62), (.50, Y+.645), (.53, Y+.67), (.52, Y+.70), (.46, Y+.72), (.30, Y+.725)], 48, MA, .5)   # piede tondo modanato
    vasca(s, a, b, .72)
