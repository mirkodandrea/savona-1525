"""Pulpito, leggio e altare maggiore della cattedrale: modanature continue e rilievi scolpiti da mappe d'altezza (immagini/h_*.jpg).
Il pulpito segue le fotografie di quello autentico; leggio (documentato, 1517) e altare sono forme ipotetiche d'epoca."""
import math, os
import numpy as np, cv2
import scultura as SC
IMM = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'immagini')
M2 = (.84, .81, .75); NOCE = (.34, .20, .12); ORO = (.95, .75, .36); LINO = (.93, .91, .84)

def altezza(nome, nx, ny, r=(0, 0, 1, 1), sfuma=0, base=.06):
    """mappa d'altezza 0..1 campionata sui vertici, riga 0 in basso"""
    a = cv2.imread(os.path.join(IMM, 'h_'+nome+'.jpg'), 0).astype(np.float32)/255; H, W = a.shape; a = a[int(H*r[1]):int(H*r[3]), int(W*r[0]):int(W*r[2])]
    a = cv2.resize(a, (nx+1, ny+1), interpolation=cv2.INTER_AREA); lo, hi = np.percentile(a, 2), np.percentile(a, 99.5); a = np.clip((a-lo)/(hi-lo+1e-6), 0, 1); a = np.clip((a-base)/(1-base), 0, 1)
    if sfuma: x = np.minimum(np.arange(nx+1), np.arange(nx+1)[::-1])/sfuma; z = np.minimum(np.arange(ny+1), np.arange(ny+1)[::-1])/sfuma; a = a*np.clip(x, 0, 1)[None, :]*np.clip(z, 0, 1)[:, None]
    return cv2.GaussianBlur(a, (0, 0), 1.35 if nome in SC.RIQ else .55)[::-1].copy()

def griglia(s, mat, P, verso, col=M2, ombra=None, ao=.5, uv=None):
    """superficie liscia su una griglia di vertici P[riga, colonna]; verso = direzione esterna (griglia o vettore)"""
    P = np.asarray(P, float); N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-12); V = np.broadcast_to(np.asarray(verso, float), P.shape); inv = (N*V).sum(-1).mean() < 0; N = -N if inv else N
    for j in range(P.shape[0]-1):
        for i in range(P.shape[1]-1):
            k = ((j, i), (j, i+1), (j+1, i+1), (j+1, i)); k = k[::-1] if inv else k; o = 1 if ombra is None else float(ombra[j:j+2, i:i+2].mean()); s.m.quad(mat, *(tuple(P[q]) for q in k), tuple(e*o for e in col), ao, tuple(tuple(N[q]) for q in k), uv and [uv(q[1]/(P.shape[1]-1), q[0]/(P.shape[0]-1)) for q in k])

def tela(nome, r=(0, 0, 1, 1)): return lambda u, v: SC.uv(nome, r[0]+(r[2]-r[0])*u, 1-r[3]+(r[3]-r[1])*v)      # coordinate nell'atlante dei rilievi
def cavita(z, r=3.0): return np.clip(1.02-1.5*np.clip(cv2.GaussianBlur(z, (0, 0), r)-z, 0, 1)-.16*(z < .02), .42, 1.02)

def rilievo(s, nome, G, w, h, y, prof, passo=.009, mat='marmo', col=M2, r=(0, 0, 1, 1), sfuma=2, sx=1, base=.06):
    """rilievo pieno: lo sfondo resta a filo del piano, senza buchi. G(x, y, d)"""
    nx, ny = max(6, int(w/passo)), max(6, int(h/passo)); z = altezza(nome, nx, ny, r, sfuma, base); X = np.linspace(-w/2, w/2, nx+1)*sx; Y = np.linspace(y, y+h, ny+1)
    P = [[G(X[i], Y[j], float(z[j, i])*prof) for i in range(nx+1)] for j in range(ny+1)]; sc_ = mat == 'marmo' and nome in SC.RIQ; griglia(s, 'scolpito' if sc_ else mat, P, np.subtract(G(0, 0, 1), G(0, 0, 0)), col, cavita(z), uv=tela(nome, r) if sc_ else None)

def scosta(pts, d):
    """poligono convesso scostato verso l'esterno di d, spigoli a quartabuono"""
    n = len(pts); c = np.mean(pts, 0); L = []
    for p, q in zip(pts, pts[1:]+pts[:1]):
        u = np.subtract(q, p); u = u/np.hypot(*u); m = np.array([u[1], -u[0]]); m = m if np.dot(m, np.subtract(p, c)) > 0 else -m; L.append((np.add(p, m*d), u, m))
    out = []
    for i in range(n):
        (p, u, _), (q, v, _) = L[i-1], L[i]; D = u[0]*v[1]-u[1]*v[0]; out.append(tuple(p+u*(((q-p)[0]*v[1]-(q-p)[1]*v[0])/D)) if abs(D) > 1e-9 else tuple(q))
    return out
def esagono(ap, a, b): r = ap/math.cos(math.pi/6); return [(a+r*math.cos(math.pi/6+math.pi/3*k), b+r*math.sin(math.pi/6+math.pi/3*k)) for k in range(6)]
def giro(s, mat, pts, prof, col=M2, lati=None):
    """modanatura continua attorno a un poligono: prof = [(sporgenza, y)] dal basso"""
    F = s.F; n = len(pts); A = [scosta(pts, d) if d else list(pts) for d, _ in prof]
    for i in (range(n) if lati is None else lati):
        u = np.subtract(pts[(i+1) % n], pts[i]); m = np.array([u[1], -u[0]])/np.hypot(*u); m = m if np.dot(m, np.subtract(pts[i], np.mean(pts, 0))) > 0 else -m; nn = np.array(s.n(*m), float)
        for (d0, y0), (d1, y1), P, Q in zip(prof, prof[1:], A, A[1:]):
            if abs(d1-d0)+abs(y1-y0) < 1e-6: continue
            s._f(mat, [F(P[i][0], y0, P[i][1]), F(P[(i+1) % n][0], y0, P[(i+1) % n][1]), F(Q[(i+1) % n][0], y1, Q[(i+1) % n][1]), F(Q[i][0], y1, Q[i][1])], nn*(y1-y0)+np.array([0, -(d1-d0), 0]), col)
def coperchio(s, mat, pts, y, su=1, col=M2): F = s.F; [s._f(mat, [F(*q) for q in ((pts[0][0], y, pts[0][1]), (p[0], y, p[1]), (q_[0], y, q_[1]))]+[F(q_[0], y, q_[1])], (0, su, 0), col) for p, q_ in zip(pts[1:], pts[2:])]
def toro(d, y0, y1, r, n=5): return [(d+r*math.sin(math.pi*k/n), y0+(y1-y0)*(.5-.5*math.cos(math.pi*k/n))) for k in range(n+1)]
def gola(d0, y0, d1, y1, n=6): return [(d0+(d1-d0)*(t+.16*math.sin(2*math.pi*t)), y0+(y1-y0)*t) for t in (k/n for k in range(n+1))]

def lettere(s, G, testo, y, h, d, col=(.10, .085, .07), sx=1, largo=None):
    """iscrizione incisa e annerita: contorni dei caratteri triangolati, a filo del marmo"""
    from PIL import Image, ImageDraw, ImageFont
    import shapely; from shapely.geometry import Polygon
    f = ImageFont.truetype('/System/Library/Fonts/Palatino.ttc', 160); w = int(f.getlength(testo))+20; im = Image.new('L', (w, 230)); ImageDraw.Draw(im).text((10, 10), testo, 255, f); a = np.array(im); rg = np.where(a.max(1) > 99)[0]; cm = 114.0; k = h/cm
    if largo and w*k > largo: k = largo/w
    cs, ge = cv2.findContours((a > 127).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_TC89_L1); y0 = rg.max() if ',' not in testo else 150; nn = np.subtract(G(0, 0, 1), G(0, 0, 0))
    for i, c in enumerate(cs):
        if ge[0][i][3] >= 0 or len(c) < 3: continue
        fori = [cs[j][:, 0] for j in range(len(cs)) if ge[0][j][3] == i and len(cs[j]) > 2]; pg = Polygon(c[:, 0], fori).buffer(0).simplify(.6)
        for g in (pg.geoms if hasattr(pg, 'geoms') else [pg]):
            if g.is_empty: continue
            for t in shapely.constrained_delaunay_triangles(g).geoms:
                q = [G((p[0]-w/2)*k*sx, y+(y0-p[1])*k, d) for p in list(t.exterior.coords)[:3]]; q = q if np.dot(np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])), nn) > 0 else q[::-1]; s.m.tri('marmo', *q, col, .5)

def piano(s, cx, cz, n): F = s.F; t = (-n[1], n[0]); return lambda x, y, d: F(cx+t[0]*x+n[0]*d, y, cz+t[1]*x+n[1]*d)
def destra(s, n):
    """+1 se x cresce verso destra per chi guarda la faccia da fuori"""
    G = piano(s, 0, 0, n); return 1 if np.dot(np.cross(np.negative(np.subtract(G(0, 0, 1), G(0, 0, 0))), (0, 1, 0)), np.subtract(G(1, 0, 0), G(0, 0, 0))) > 0 else -1

def pulpito(s, a=16.9, b=-3.05):      # tra due colonne: la scala finisce a 21, con 1,4 m liberi davanti alla discesa della cripta
   
    F, m, Y = s.F, s.m, s.y0; c0 = F(a, 0, b); c = (c0[0], c0[2]); dirz = lambda t: (math.cos(t), math.sin(t))
    # zoccolo, calice di foglie, bacile baccellato, disco dei putti
    giro(s, 'marmo', esagono(.60, a, b), [(0, 0), (0, .07), (-.03, .09)]); coperchio(s, 'marmo', esagono(.57, a, b), .09)
    def tondo(prof, lobi=0, amp=0, nu=96, col=M2):
        pr = np.array(prof, float); R = lambda j, i: pr[j, 0]*(1+(amp*(abs(math.sin(lobi*math.pi*i/nu))-.6)*math.sin(math.pi*j/(len(pr)-1)) if lobi else 0)); P = np.array([[F(a+R(j, i)*math.cos(2*math.pi*i/nu), pr[j, 1], b+R(j, i)*math.sin(2*math.pi*i/nu)) for i in range(nu+1)] for j in range(len(pr))]); V = P-np.array(F(a, 0, b)); V[..., 1] = 0; om = np.array([[.72+.28*(abs(math.sin(lobi*math.pi*i/nu)) if lobi else 1) for i in range(nu+1)] for _ in pr]); griglia(s, 'marmo', P, V, col, om)
    tondo([(.44-.13*math.sin(t*math.pi/2)+.015*math.cos(t*9), .09+.12*t) for t in np.linspace(0, 1, 9)], 12, .10); tondo([(.30, .205), (.325, .215), (.33, .225), (.32, .235)])
    tondo([(.32+.075*math.sin(t*math.pi/2), .235+.06*t) for t in np.linspace(0, 1, 7)], 20, .045); m.tornito('marmo', c, [(.395, Y+.295), (.425, Y+.30), (.43, Y+.315), (.425, Y+.33), (.40, Y+.335), (.37, Y+.337), (.30, Y+.36), (.245, Y+.42), (.215, Y+.52), (.20, Y+.68), (.195, Y+.84), (.205, Y+.95), (.24, Y+1.02), (.25, Y+1.03)], 40, M2, .5)
    for k in range(3):       # tre putti-atlanti, avvolti attorno al fusto
        t0 = math.pi/2+2*math.pi*k/3; w, h = .46, .72; nx, ny = 58, 86; z = altezza('atlante', nx, ny, (.06, .02, .94, .98), 2); sx = destra(s, dirz(t0)); Rf = lambda y: .185+.10*max(0, 1-(y-.33)/.14)**2; X = np.linspace(-w/2, w/2, nx+1)*sx; Yv = np.linspace(.325, .325+h-.005, ny+1)
        P = np.array([[F(a+(Rf(Yv[j])+z[j, i]*.13)*math.cos(t0+X[i]/.27), Yv[j], b+(Rf(Yv[j])+z[j, i]*.13)*math.sin(t0+X[i]/.27)) for i in range(nx+1)] for j in range(ny+1)]); n = dirz(t0); griglia(s, 'scolpito', P, s.n(*n), M2, cavita(z), uv=tela('atlante', (.06, .02, .94, .98)))
    nu, nv = 240, 34; z = altezza('capitello', nu//2, nv, sfuma=0); z = np.c_[z[:, :-1], z]; xs = np.minimum(np.arange(nu+1) % 120, 120-np.arange(nu+1) % 120)/5; z = z*np.clip(xs, .25, 1)[None, :]                      # capitello: dal tondo all'esagono
    def Rc(v, t): e = .43/math.cos(((t) % (math.pi/3))-math.pi/6); c_ = .235+.215*v**1.5; return c_+(e-.45)*v**2
    P = np.array([[F(a+(Rc(j/nv, 2*math.pi*i/nu)+.075*z[j, i])*math.cos(2*math.pi*i/nu+math.pi/6), 1.02+.23*j/nv, b+(Rc(j/nv, 2*math.pi*i/nu)+.075*z[j, i])*math.sin(2*math.pi*i/nu+math.pi/6)) for i in range(nu+1)] for j in range(nv+1)]); V = P-np.array(F(a, 0, b)); V[..., 1] = -.5; griglia(s, 'scolpito', P, V, M2, cavita(z, 2), uv=lambda u, v: SC.uv('capitello', (u*2) % 1 if u < 1 else 1, v))
    E = esagono(.44, a, b); giro(s, 'marmo', E, [(-.1, 1.24)]+toro(.01, 1.24, 1.275, .028)+[(.012, 1.282), (0, 1.29), (0, 1.53)]+gola(0, 1.53, .075, 1.60)+[(.085, 1.60), (.085, 1.62), (-.02, 1.62), (-.02, 1.66)])
    for k in range(6):       # un profeta seduto per faccia
        t = math.pi/3*(k+1); n = dirz(t); r = (.05, .02, .45, .98) if k % 2 else (.55, .02, .95, .98); rilievo(s, 'profeti', piano(s, a+n[0]*.44, b+n[1]*.44, n), .19, .235, 1.292, .04, .006, r=r, sx=destra(s, n))
    E = esagono(.60, a, b); giro(s, 'marmo', E, gola(-.078, 1.615, 0, 1.665)+[(0, 1.83)]); E2 = esagono(.96, a, b); giro(s, 'marmo', E2, [(-.36, 1.825), (0, 1.825), (0, 1.845)])
    for k in range(6):
        t = math.pi/3*(k+1); n = dirz(t); G = piano(s, a+n[0]*.60, b+n[1]*.60, n); sx = destra(s, n); X = np.linspace(-.17, .17, 41); Yv = np.linspace(1.67, 1.82, 19)     # fiorone tra le mensole
        zf = np.array([[math.exp(-((x/.15)**4+((yy-1.745)/.068)**4))*(.35+.65*abs(math.cos(4*math.atan2((yy-1.745)*2.1, x))))*min(1, math.hypot(x, (yy-1.745)*2)/.02) + .8*math.exp(-(x*x+(yy-1.745)**2)/.0003) for x in X] for yy in Yv]); griglia(s, 'marmo', [[G(x, yy, .022*zf[j, i]) for i, x in enumerate(X)] for j, yy in enumerate(Yv)], s.n(*n), M2, cavita(zf.astype(np.float32), 2))
        t = math.pi/6+math.pi/3*k; n = dirz(t); G = piano(s, a, b, n); nv_, nu_ = 30, 18; z = altezza('foglie', nu_, nv_, (.02, .02, .155, .98), 2); cu = lambda v: (.655+.40*v**1.25+.035*math.sin(v*math.pi*2.2), 1.645+.18*v)                         # mensole a voluta agli spigoli
        P = [[G(.17*(i/nu_-.5), cu(j/nv_)[1], cu(j/nv_)[0]+.045*z[j, i]) for i in range(nu_+1)] for j in range(nv_+1)]; griglia(s, 'scolpito', P, np.add(s.n(*n), (0, -.6, 0)), M2, cavita(z, 2), uv=tela('foglie', (.02, .02, .155, .98)))
        for e in (-1, 1): [s._f('marmo', [G(e*.085, cu(j/12)[1], cu(j/12)[0]), G(e*.085, cu((j+1)/12)[1], cu((j+1)/12)[0]), G(e*.085, 1.83, cu((j+1)/12)[0]), G(e*.085, 1.83, cu(j/12)[0])], np.subtract(G(e, 0, 0), G(0, 0, 0)), M2) for j in range(12)]
        for e in (-1, 1): q = G(0, 0, 1.0); [s._f('marmo', [G(e*.10, 1.80, .97), G(e*.10, 1.80+.028*math.sin(w0), .97+.028*math.cos(w0)), G(e*.10, 1.80+.028*math.sin(w1), .97+.028*math.cos(w1)), G(e*.10, 1.80+.028*math.sin(w1), .97+.028*math.cos(w1))], np.subtract(G(e, 0, 0), G(0, 0, 0)), M2) for w0, w1 in ((math.pi*2*q_/10, math.pi*2*(q_+1)/10) for q_ in range(10))]
        [s._f('marmo', [G(-.10, 1.80+.028*math.sin(w0), .97+.028*math.cos(w0)), G(.10, 1.80+.028*math.sin(w0), .97+.028*math.cos(w0)), G(.10, 1.80+.028*math.sin(w1), .97+.028*math.cos(w1)), G(-.10, 1.80+.028*math.sin(w1), .97+.028*math.cos(w1))], np.add(np.array(s.n(*n))*math.cos((w0+w1)/2), (0, math.sin((w0+w1)/2), 0)), M2) for w0, w1 in ((math.pi*2*q_/10, math.pi*2*(q_+1)/10) for q_ in range(10))]
    for k in range(6):       # strigilature
        t = math.pi/3*(k+1); n = dirz(t); G = piano(s, a+n[0]*.96, b+n[1]*.96, n); W = .96*math.tan(math.pi/6); X = np.linspace(-W, W, 193); Yv = np.linspace(1.845, 1.985, 9); q = lambda x, j: -.016*abs(math.sin((x+W)/(2*W)*math.pi*24))**.7*min(1, j, (8-j)*.8)
        zz = np.array([[q(x, j) for x in X] for j in range(9)]); griglia(s, 'marmo', [[G(x, yy, zz[j, i]) for i, x in enumerate(X)] for j, yy in enumerate(Yv)], s.n(*n), M2, 1+zz*28)
    giro(s, 'marmo', E2, [(0, 1.985), (.012, 1.985)]+toro(.012, 1.99, 2.03, .024)+[(.02, 2.035)]); A0, A1 = .975, 1.15
    for k in range(6):       # gola d'acanto, spigoli a quartabuono
        t = math.pi/3*(k+1); n = dirz(t); G = piano(s, a, b, n); nu_, nv_ = 132, 28; z = altezza('foglie', nu_, nv_, sfuma=0); ta = math.tan(math.pi/6); gx = np.linspace(-1, 1, nu_+1); z = z*np.clip((1-np.abs(gx))/.02, 0, 1)[None, :]; ap = lambda v: A0+(A1-A0)*(v+.13*math.sin(2*math.pi*v))
        P = [[G(gx[i]*(ap(j/nv_)*ta), 2.035+.20*j/nv_, ap(j/nv_)+.05*z[j, i]) for i in range(nu_+1)] for j in range(nv_+1)]; griglia(s, 'scolpito', P, np.add(s.n(*n), (0, -.8, 0)), M2, cavita(z, 2), uv=tela('foglie'))
    E3 = esagono(1.126, a, b); giro(s, 'marmo', E3, [(.024, 2.235), (.10, 2.235), (.105, 2.245), (.105, 2.285), (.095, 2.295), (.02, 2.30), (-.2, 2.30)]); coperchio(s, 'marmo', esagono(1.12, a, b), 2.285)
    # parapetto: esagono con spigoli smussati, dove stanno le erme
    P6 = esagono(1.126, a, b); cut = .175; D = []
    for k in range(6): p, q, r = np.array(P6[k-1]), np.array(P6[k]), np.array(P6[(k+1) % 6]); D += [tuple(q+(p-q)/np.hypot(*(p-q))*cut), tuple(q+(r-q)/np.hypot(*(r-q))*cut)]
    facce = [i for i in range(12) if i != 11]; y0, y1 = 2.30, 3.40       # lato 11 = faccia 5, aperta verso la scala
    sx = destra(s, (1, 0)); ordine = list(range(5)) if sx > 0 else list(range(4, -1, -1)); testi = dict(zip(ordine, ('CAVTE · AMBVLETIS', 'NON · QVASI', 'INSIPIENTES · SED', 'VT · SAPIENTES', 'AD EPHESIOS · V'))); soggetti = dict(zip(ordine, ('marco', 'giovanni', 'predica', 'luca', 'marco')))
    interno = scosta(D, -.13)
    for i in facce:
        p, q = np.array(D[i]), np.array(D[(i+1) % 12]); md = (p+q)/2; W = np.hypot(*(q-p))/2; k = i//2; t = math.pi/6+math.pi/3*k if i % 2 == 0 else math.pi/3*(k+1); n = dirz(t); G = piano(s, md[0], md[1], n); nn = np.array(s.n(*n), float); pi, qi = interno[i], interno[(i+1) % 12]
        s._f('marmo', [F(pi[0], 2.28, pi[1]), F(qi[0], 2.28, qi[1]), F(qi[0], y1+.2, qi[1]), F(pi[0], y1+.2, pi[1])], -nn, M2)
        if i % 2 == 0: rilievo(s, 'angelo', G, 2*W, y1-y0, y0, .11, .010, r=(.04, .01, .96, .99), sfuma=1.5, sx=destra(s, n)); continue
        e, f, h0, h1, pr = .045, .07, y0+.045, y1-.045, .045       # specchiatura incassata con cornicetta
        for x0, x1, ya, yb in ((-W, -W+e, y0, y1), (W-e, W, y0, y1), (-W+e, W-e, y0, h0), (-W+e, W-e, h1, y1)): s._f('marmo', [G(x0, ya, 0), G(x1, ya, 0), G(x1, yb, 0), G(x0, yb, 0)], nn, M2)
        A_ = lambda o, d: [G(-W+e+o, h0+o, d), G(W-e-o, h0+o, d), G(W-e-o, h1-o, d), G(-W+e+o, h1-o, d)]; pf = [(0, 0), (.006, .010), (.014, .010), (.020, -.004), (f-e, -pr)]
        for (o0, d0), (o1, d1) in zip(pf, pf[1:]):
            q0, q1 = A_(o0, d0), A_(o1, d1); ce = np.array(G(0, (h0+h1)/2, 0))
            for j in range(4): X = [q0[j], q0[(j+1) % 4], q1[(j+1) % 4], q1[j]]; s._f('marmo', X, nn*.6*(o1-o0)+(ce-np.mean(X, 0))*(d0-d1), M2)
        w = 2*(W-f); rilievo(s, soggetti[k], lambda x, yy, d, G=G: G(x, yy, d-pr), w, h1-h0-2*(f-e), h0+f-e, .085, .0095, sfuma=2, sx=destra(s, n)); lettere(s, G, testi[k], 3.448, .046, .0215, sx=destra(s, n), largo=2*W-.1)
    lati = facce; corn = [(0, 3.40)]+toro(.004, 3.402, 3.422, .013)+[(.004, 3.424), (.02, 3.428), (.02, 3.512)]+gola(.024, 3.514, .062, 3.556)+[(.07, 3.558), (.07, 3.575), (.115, 3.59), (.115, 3.625), (.128, 3.632), (.128, 3.655), (.11, 3.665), (-.13, 3.665)]; giro(s, 'marmo', D, corn, lati=lati)
    for i in facce:          # fusarola e ovoli
        p, q = np.array(D[i]), np.array(D[(i+1) % 12]); md = (p+q)/2; W = np.hypot(*(q-p))/2; k = i//2; t = math.pi/6+math.pi/3*k if i % 2 == 0 else math.pi/3*(k+1); n = dirz(t); G = piano(s, md[0], md[1], n); nx = int(W*2/.048); st = 2*W/nx
        for j in range(nx):
            xc = -W+(j+.5)*st; U, V_ = 9, 6; zz = np.array([[max(0, 1-(2*u/(U-1)-1)**2*1.15)**.5*math.sin(math.pi*min(1, (v+.6)/V_)) for u in range(U)] for v in range(V_+1)]); griglia(s, 'marmo', [[G(xc+st*.46*(2*u/(U-1)-1), 3.516+.040*v/V_, .024+.036*v/V_+.020*zz[v, u]) for u in range(U)] for v in range(V_+1)], np.array(s.n(*n), float), M2, .62+.42*zz)
    # scala con parapetto pieno in marmo a specchi
    for k in range(10): s.scatola('marmo', a+1.13+.26*(9-k), a+1.13+.26*(10-k), 0, .23*(k+1)-.03, b-.42, b+.42, M2); s.scatola('marmo', a+1.10+.26*(9-k), a+1.13+.26*(10-k), .23*(k+1)-.03, .23*(k+1), b-.44, b+.44, tuple(x*.97 for x in M2))
    for e in (-1, 1):
        bb = sorted((b+e*.44, b+e*.52)); lin = lambda x: 2.3-.23*(x-1.13)/.26
        for d, v in ((b+e*.52, e), (b+e*.44, -e)): s._f('marmo', [F(a+1.08, 0, d), F(a+3.86, 0, d), F(a+3.86, lin(3.86)+.98, d), F(a+1.08, lin(1.08)+.98, d)], s.n(0, v), M2)
        for x0 in (1.24, 2.10, 2.96):
            for (o, dd), (o2, d2) in (((0, .0), (.02, .018)), ((.02, .018), (.045, .002))):
                z_ = lambda x, up, o: (F(a+x, max(.12, lin(x)+.10)+o if not up else lin(x)+.86-o, b+e*(.52+dd)), F(a+x, max(.12, lin(x)+.10)+o if not up else lin(x)+.86-o, b+e*(.52+d2))); pts = [(x0+o, 0, o), (x0+.76-o, 0, o), (x0+.76-o, 1, o), (x0+o, 1, o)]; pt2 = [(x0+o2, 0, o2), (x0+.76-o2, 0, o2), (x0+.76-o2, 1, o2), (x0+o2, 1, o2)]
                for j in range(4): s._f('marmo', [z_(*pts[j])[0], z_(*pts[(j+1) % 4])[0], z_(*pt2[(j+1) % 4])[1], z_(*pt2[j])[1]], s.n(0, e), M2)
        Q = lambda x, dy, d: F(a+x, lin(x)+.98+dy, b+e*d)
        for (d0, h0), (d1, h1) in zip([(.44, 0), (.41, .02), (.41, .07), (.43, .09), (.53, .09), (.55, .07), (.55, .02), (.52, 0)], [(.41, .02), (.41, .07), (.43, .09), (.53, .09), (.55, .07), (.55, .02), (.52, 0)]): s._f('marmo', [Q(1.06, h0, d0), Q(3.90, h0, d0), Q(3.90, h1, d1), Q(1.06, h1, d1)], np.add(np.multiply(s.n(0, e), (d0+d1)/2-.48), (0, ((h0+h1)/2-.045)*1.2, 0)), M2)
        s.scatola('marmo', a+3.84, a+3.98, 0, 1.02, bb[0]-.03, bb[1]+.03, M2); p = F(a+3.91, 0, b+e*.48); m.tornito('marmo', (p[0], p[2]), [(.075, Y+1.02), (.04, Y+1.05), (.075, Y+1.12), (.06, Y+1.18), (0, Y+1.21)], 16, M2, .5)

def libro(s, G, X, H, spess=.045, foglio='antifonario'):
    """libro corale aperto su un piano: G(x, v, d); pagine incurvate, tagli, coperta di cuoio con borchie, nastri"""
    m = s.m; h = lambda t: .014+spess*(1-math.exp(-abs(t)*11))*(1-.42*abs(t)); nn = np.subtract(G(0, 0, 1), G(0, 0, 0)); CU = (.17, .075, .045)
    fuori = [G(-X-.018, -.014, 0), G(X+.018, -.014, 0), G(X+.018, H+.014, 0), G(-X-.018, H+.014, 0)]; dentro_ = [G(-X-.018, -.014, .012), G(X+.018, -.014, .012), G(X+.018, H+.014, .012), G(-X-.018, H+.014, .012)]; s._f('stoffa_i', dentro_, nn, CU); ce = np.mean(dentro_, 0)
    for i in range(4): j = (i+1) % 4; s._f('stoffa_i', [fuori[i], fuori[j], dentro_[j], dentro_[i]], np.subtract(np.add(fuori[i], fuori[j]), 2*ce), CU)
    f = lambda u, v: G(X*(2*u-1), H*v, h(2*u-1)+.0015*math.sin(v*9+u*5)); P = np.array(f(.6, .5)); k = np.cross(np.subtract(f(.62, .5), P), np.subtract(f(.6, .52), P)); m.superficie(None, f, 44, 6, (1, 1, 1), .6, inv=np.dot(k, nn) < 0, atlante=foglio)
    for q in range(5):      # tagli delle pagine
        a0, a1 = q/5, (q+1)/5; c = (.80-.10*(q % 2), .72-.10*(q % 2), .56-.09*(q % 2))
        for v, e in ((0, -1), (H, 1)): [s._f('stoffa_i', [G(X*t0, v, .012+(h(t0)-.012)*a0), G(X*t1, v, .012+(h(t1)-.012)*a0), G(X*t1, v, .012+(h(t1)-.012)*a1), G(X*t0, v, .012+(h(t0)-.012)*a1)], np.subtract(G(0, e, 0), G(0, 0, 0)), c) for t0, t1 in ((t/10-1, (t+1)/10-1) for t in range(20))]
        for e in (-1, 1): s._f('stoffa_i', [G(e*X, 0, .012+(h(1)-.012)*a0), G(e*X, H, .012+(h(1)-.012)*a0), G(e*X, H, .012+(h(1)-.012)*a1), G(e*X, 0, .012+(h(1)-.012)*a1)], np.subtract(G(e, 0, 0), G(0, 0, 0)), c)
    for x, c in ((-.035, (.50, .05, .05)), (.05, (.10, .17, .36))):      # segnacoli
        g = lambda w, t: G(X*x+w, H*(.35-t*.62) if t < .56 else H*.0-.004, (h(x)+.003) if t < .56 else h(x)-.02-(t-.56)*.34); [s._f('stoffa_i', [g(-.006, t0), g(.006, t0), g(.006, t1), g(-.006, t1)], nn, c) for t0, t1 in ((t/9, (t+1)/9) for t in range(9))]

def leggio(s, a, b, y):
    """leggio da coro (documentato: 1517, G. M. Pantaleoni; forma ipotetica): piede esagono intarsiato, balaustro, leggio girevole a due spioventi con antifonari aperti"""
    F, m, Y = s.F, s.m, s.y0+y; c = F(a, 0, b); c = (c[0], c[2]); E = esagono(.30, a, b); leg = 'noce_v'; sc = lambda *q, col=NOCE: s.scatola('legno', *q, col); chi = tuple(x*1.22 for x in NOCE)
    giro(s, leg, E, [(.13, y), (.13, y+.05)]+toro(.10, y+.05, y+.10, .03)+[(.09, y+.105)]+gola(.09, y+.11, .015, y+.17)+[(.02, y+.18), (0, y+.18), (0, y+.80), (.02, y+.80)]+gola(.02, y+.815, .085, y+.87)+[(.095, y+.875), (.095, y+.90), (.07, y+.915), (-.08, y+.93)], NOCE); coperchio(s, leg, esagono(.23, a, b), y+.929, 1, NOCE)
    for k in range(6):
        n = (math.cos(math.pi/3*(k+1)), math.sin(math.pi/3*(k+1))); G = piano(s, a+n[0]*.30, b+n[1]*.30, n); sx = destra(s, n); w, y0, y1 = .125, y+.235, y+.755; s.quadro_g('tarsieL%d' % (k % 3), G, -w*sx, w*sx, y0, y1, .003)
        A = lambda o, d: [G(-w-o, y0-o, d), G(w+o, y0-o, d), G(w+o, y1+o, d), G(-w-o, y1+o, d)]; nn = np.array(s.n(*n), float); ce = np.array(G(0, (y0+y1)/2, 0))
        for (o0, d0), (o1, d1) in (((0, .003), (.004, .012)), ((.004, .012), (.016, .014)), ((.016, .014), (.024, 0))):
            q0, q1 = A(o0, d0), A(o1, d1)
            for j in range(4): X = [q0[j], q0[(j+1) % 4], q1[(j+1) % 4], q1[j]]; s._f(leg, X, nn+(np.mean(X, 0)-ce)*(d0-d1)*60, chi)
    for k in range(6):       # colonnine agli spigoli e zampe leonine
        t = math.pi/6+math.pi/3*k; p = F(a+.352*math.cos(t), 0, b+.352*math.sin(t)); m.tornito(leg, (p[0], p[2]), [(.030, Y+.18), (.030, Y+.20), (.018, Y+.215), (.024, Y+.33), (.026, Y+.44), (.017, Y+.62), (.016, Y+.74), (.028, Y+.765), (.030, Y+.80)], 12, chi, .5); p = F(a+.47*math.cos(t), 0, b+.47*math.sin(t)); m.tornito(leg, (p[0], p[2]), [(.055, Y), (.068, Y+.02), (.060, Y+.05), (.03, Y+.075), (0, Y+.08)], 14, NOCE, .5)
    m.tornito(leg, c, [(.17, Y+.93), (.175, Y+.95), (.12, Y+.97), (.07, Y+.99), (.065, Y+1.01), (.10, Y+1.05), (.118, Y+1.10), (.105, Y+1.15), (.06, Y+1.20), (.045, Y+1.23), (.07, Y+1.245), (.07, Y+1.26), (.045, Y+1.275), (.05, Y+1.34), (.085, Y+1.38), (.09, Y+1.40)], 32, chi, .5)
    L, ab, at, h0, h1 = .47, .40, .035, y+1.42, y+1.96; sc(a-ab, a+ab, h0-.035, h0, b-L, b+L); sl = math.hypot(ab-at, h1-h0); ca, sa = (ab-at)/sl, (h1-h0)/sl
    for e in (-1, 1):        # due spioventi
        G = lambda x, v, d, e=e: F(a+e*(ab-v*ca+d*sa), h0+v*sa+d*ca, b+x*e); s._f('noce_b', [G(-L, 0, .0), G(L, 0, .0), G(L, sl, .0), G(-L, sl, .0)], np.subtract(G(0, 0, 1), G(0, 0, 0)), NOCE)
        for x0, x1, v0, v1 in ((-L, L, .0, .035), (-L, L, sl-.03, sl), (-L, -L+.03, .035, sl-.03), (L-.03, L, .035, sl-.03)):
            pr = .06 if v0 == 0 else .014; q = [G(x0, v0, pr), G(x1, v0, pr), G(x1, v1, pr), G(x0, v1, pr)]; g0 = [G(x0, v0, 0), G(x1, v0, 0), G(x1, v1, 0), G(x0, v1, 0)]; s._f('noce_b', q, np.subtract(G(0, 0, 1), G(0, 0, 0)), chi); ce = np.mean(q, 0); [s._f('noce_b', [g0[j], g0[(j+1) % 4], q[(j+1) % 4], q[j]], np.subtract(np.add(q[j], q[(j+1) % 4]), 2*ce), chi) for j in range(4)]
        libro(s, lambda x, v, d, G=G: G(x*(1 if destra_g(G) > 0 else -1), v+.052, d+.002), .395, .50)
        T = [F(a-ab, h0, b+e*L), F(a+ab, h0, b+e*L), F(a+at, h1, b+e*L), F(a-at, h1, b+e*L)]; s._f(leg, T, s.n(0, e), NOCE); g = piano(s, a, b+e*(L+.002), (0, e)); sx = destra(s, (0, e))
        z = lambda x, yy: max(0, 1-abs(math.hypot(x, yy-(h0+.17))-.085)/.022)+max(0, 1-abs(math.hypot(x, (yy-(h0+.17))))/.03)+.8*max(0, 1-min(abs(abs(x)-(ab-.035-(yy-h0)*(ab-at)/(h1-h0))), abs(yy-h0-.03))/.014)
        X = np.linspace(-1, 1, 61); Yv = np.linspace(h0, h1, 45); wd = lambda yy: ab-(yy-h0)*(ab-at)/(h1-h0); zz = np.array([[min(1, z(x*wd(yy), yy))**.6 for x in X] for yy in Yv], np.float32); griglia(s, leg, [[g(x*wd(yy), yy, .016*zz[j, i]) for i, x in enumerate(X)] for j, yy in enumerate(Yv)], s.n(0, e), chi, cavita(zz, 2))
    sc(a-at-.015, a+at+.015, h1, h1+.03, b-L-.015, b+L+.015, col=chi)
    X = np.linspace(-L*.8, L*.8, 81); pf = lambda x: .025+.11*math.exp(-(x/.10)**2)+.05*abs(math.cos(x*9.5))*(1-abs(x)/(L*.82))       # cimasa intagliata
    for e in (-1, 1): g = piano(s, a+e*.016, b, (e, 0)); [s._f(leg, [g(x0, h1+.03, 0), g(x1, h1+.03, 0), g(x1, h1+.03+pf(x1), 0), g(x0, h1+.03+pf(x0), 0)], s.n(e, 0), chi) for x0, x1 in zip(X, X[1:])]
    [s._f(leg, [F(a-.016, h1+.03+pf(x0), b+x0), F(a+.016, h1+.03+pf(x0), b+x0), F(a+.016, h1+.03+pf(x1), b+x1), F(a-.016, h1+.03+pf(x1), b+x1)], (0, 1, 0), chi) for x0, x1 in zip(X, X[1:])]
    for e in (-1, 1): s.scatola('doratura', a-.008, a+.008, h1+.035, h1+.05, *sorted((b+e*.36, b+e*.58)), ORO); candeliere(s, a, b+e*.58, h1+.035, .10, ORO, .14)

def destra_g(G): n = np.subtract(G(0, 0, 1), G(0, 0, 0)); u = np.subtract(G(0, 1, 0), G(0, 0, 0)); return np.dot(np.cross(u, n), np.subtract(G(1, 0, 0), G(0, 0, 0)))

def candeliere(s, a, b, y, h, col=ORO, cera=.30):
    """candeliere tornito: piede, nodo, balaustro, padellina, cero"""
    c = s.F(a, 0, b); c = (c[0], c[2]); Y = s.y0+y; k = min(1, h/.5)
    s.m.tornito('doratura', c, [(.0, Y), (.092*k, Y), (.092*k, Y+.012*k), (.078*k, Y+.022*k), (.074*k, Y+.034*k), (.040*k, Y+.055*k), (.022*k, Y+h*.17), (.020*k, Y+h*.21), (.038*k, Y+h*.25), (.044*k, Y+h*.29), (.036*k, Y+h*.33), (.017*k, Y+h*.37), (.015*k, Y+h*.41), (.024*k, Y+h*.50), (.031*k, Y+h*.60), (.022*k, Y+h*.70), (.014*k, Y+h*.77), (.014*k, Y+h*.82), (.030*k, Y+h*.86), (.018*k, Y+h*.90), (.058*k, Y+h*.95), (.062*k, Y+h*.97), (.056*k, Y+h*.975), (.022, Y+h*.975), (.022, Y+h)], 24, col, .5)
    s.m.tornito('cera', c, [(.019, Y+h*.975), (.0195, Y+h+cera*.4), (.017, Y+h+cera*.96), (.012, Y+h+cera), (0, Y+h+cera-.004)], 12, (.97, .93, .8), .9); s.luci.append([*s.F(a, y+h+cera+.03, b), .5])

def altare(s, ca, y):
    """altare maggiore (documentato; forma ipotetica): predella, mensa di marmo, paliotto di velluto ricamato, tovaglie di lino, gradino dorato, tabernacolo"""
    F, m, sc = s.F, s.m, s.scatola; MA = (.93, .90, .84); G = piano(s, ca-.50, 0, (-1, 0)); sx = destra(s, (-1, 0)); Y = s.y0+y; T = y+1.17
    R = lambda q0, q1, w: [(ca+q0, -w), (ca+q1, -w), (ca+q1, w), (ca+q0, w)]
    giro(s, 'marmo', R(-1.15, .85, 2.0), [(0, y), (0, y+.10), (.025, y+.105), (.03, y+.12), (.02, y+.135), (-.3, y+.135)], MA); coperchio(s, 'marmo', R(-1.15, .85, 2.0), y+.134, 1, MA)
    B = R(-.50, .50, 1.46); giro(s, 'marmo', B, [(.06, y+.135), (.06, y+.19)]+gola(.055, y+.19, .012, y+.225)+[(0, y+.23), (0, y+1.03)]+gola(.004, y+1.03, .06, y+1.085)+[(.08, y+1.09), (.08, y+1.155), (.07, T), (-.5, T)], MA); coperchio(s, 'marmo', scosta(B, .07), T, 1, MA)
    # paliotto in telaio dorato
    w, h0, h1 = 1.34, y+.245, y+1.02; s.quadro_g('paliotto', G, -w*sx, w*sx, h0, h1, .03); A = lambda o, d: [G(-w-o, h0-o*.3, d), G(w+o, h0-o*.3, d), G(w+o, h1+o*.12, d), G(-w-o, h1+o*.12, d)]; ce = np.array(G(0, (h0+h1)/2, 0)); nn = np.array(s.n(-1, 0), float)
    for (o0, d0), (o1, d1) in (((-.012, .031), (0, .045)), ((0, .045), (.03, .055)), ((.03, .055), (.05, .045)), ((.05, .045), (.06, .0))):
        q0, q1 = A(o0, d0), A(o1, d1); [s._f('doratura', [q0[j], q0[(j+1) % 4], q1[(j+1) % 4], q1[j]], nn*max(.05, o1-o0)*4+(np.mean([q0[j], q0[(j+1) % 4]], 0)-ce)*(d0-d1)*6, ORO) for j in range(4)]
    for e in (-1, 1): g = piano(s, ca, e*1.46, (0, e)); sy = destra(s, (0, e)); s.quadro_g('tappeto0', g, -.42*sy, .42*sy, h0+.02, h1, .012); [s._f('doratura', [g(x0, h0, .02), g(x1, h0, .02), g(x1, h1+.01, .02), g(x0, h1+.01, .02)], s.n(0, e), ORO) for x0, x1 in ((-.46, -.42), (.42, .46))]
    # tovaglie: piano di lino appena ondulato, balza ricamata davanti, cadute lunghe ai fianchi
    X = np.linspace(-1.58, 1.58, 65); Ya = np.linspace(-.605, .56, 13); on = lambda x, z: .003*math.sin(x*7+z*3)+.002*math.sin(x*17-z*11); griglia(s, 'stoffa_i', [[F(ca+q, T+.014+on(x, q), x) for x in X] for q in Ya], (0, 1, 0), LINO, ao=.8)
    pieg = lambda x, v: .012+.016*v*(1+math.sin(x*23+1.3*math.sin(x*5)))
    for i in range(3):
        x0 = -1.58+3.16*i/3; f = lambda u, v, x0=x0: F(ca-.605-pieg((x0+3.16/3*u), 1-v), T+.014-.132*(1-v), (x0+3.16/3*u)*1); P = np.array(f(.5, .5)); k = np.cross(np.subtract(f(.52, .5), P), np.subtract(f(.5, .52), P)); m.superficie(None, f, 40, 5, (1, 1, 1), .8, inv=np.dot(k, nn) < 0, atlante='tovaglia')
    for e in (-1, 1):
        q = lambda x, v: F(ca+x, T+.014-.62*v, e*(1.58+pieg(x, v*.8))); griglia(s, 'stoffa_i', [[q(x, v) for x in np.linspace(-.605, .56, 49)] for v in np.linspace(0, .80, 9)], s.n(0, e), LINO, ao=.8); f = lambda u, v: q(-.605+1.165*u, .80+.235*(1-v)); P = np.array(f(.5, .5)); k = np.cross(np.subtract(f(.52, .5), P), np.subtract(f(.5, .52), P)); m.superficie(None, f, 48, 5, (1, 1, 1), .8, inv=np.dot(k, np.array(s.n(0, e))) < 0, atlante='tovaglia')
    # gradino dorato, ceri, tabernacolo, croce, messale
    T += .016; a0, a1 = ca+.12, ca+.48; C = [(a0, -1.42), (a1, -1.42), (a1, 1.42), (a0, 1.42)]; giro(s, 'doratura', C, [(.02, T), (.02, T+.02), (0, T+.03), (0, T+.17)]+gola(.002, T+.17, .03, T+.20)+[(.035, T+.215), (-.1, T+.22)], ORO); coperchio(s, 'doratura', C, T+.219, 1, ORO); Gg = piano(s, a0, 0, (-1, 0)); [s.quadro_g('fregio2', Gg, x0*sx, x1*sx, T+.04, T+.16, .004) for x0, x1 in ((-1.38, -.22), (.22, 1.38))]
    for b, h in ((-1.24, .50), (-.96, .44), (-.68, .38), (.68, .38), (.96, .44), (1.24, .50)): candeliere(s, ca+.30, b, T+.22, h, (.95, .78, .42), .30)
    g = piano(s, ca+.02, 0, (-1, 0)); w, h = .25, .38; ct = [(ca+.02, -w/2-.03), (ca+.44, -w/2-.03), (ca+.44, w/2+.03), (ca+.02, w/2+.03)]
    giro(s, 'doratura', ct, [(.05, T), (.05, T+.03)]+gola(.045, T+.03, .005, T+.06)+[(0, T+.06), (0, T+.06+h)]+gola(.005, T+.06+h, .05, T+.10+h)+[(.06, T+.105+h), (.06, T+.13+h), (-.03, T+.14+h)], ORO); rilievo(s, 'tabernacolo', g, w, h, T+.06, .03, .0045, 'doratura', ORO, sfuma=1.5, sx=sx, base=.0)
    for e in (-1, 1): p = F(ca+.0, 0, e*(w/2+.035)); m.tornito('doratura', (p[0], p[2]), [(.026, Y-y+T+.06), (.026, Y-y+T+.08), (.017, Y-y+T+.095), (.019, Y-y+T+.20), (.015, Y-y+T+.36), (.028, Y-y+T+.40), (.030, Y-y+T+.44)], 14, ORO, .5)
    T2 = s.y0+T+.14+h; p = F(ca+.23, 0, 0); p = (p[0], p[2]); r, kz = .115, .55; m.tornito('doratura', p, [(r+.03, T2), (r+.03, T2+kz*.015), (r, T2+kz*.02), (r, T2+kz*.07), (r+.02, T2+kz*.08), (r+.02, T2+kz*.095)]+[(r*math.cos(t), T2+kz*.095+kz*.19*math.sin(t)) for t in np.linspace(0, 1.32, 9)]+[(.028, T2+kz*.29), (.032, T2+kz*.295), (.022, T2+kz*.30), (.022, T2+kz*.36), (.032, T2+kz*.365), (.02, T2+kz*.40), (.012, T2+kz*.42), (0, T2+kz*.42)], 32, ORO, .5)
    for k in range(12):
        t = 2*math.pi*k/12; m.superficie('doratura', lambda u, v, t=t: (p[0]+(r+.008*math.cos(u*6.283))*math.cos(v*1.30)*math.cos(t)-.010*math.sin(u*6.283)*math.sin(t), T2+kz*.095+(kz*.19+.006*math.cos(u*6.283))*math.sin(v*1.30), p[1]+(r+.008*math.cos(u*6.283))*math.cos(v*1.30)*math.sin(t)+.010*math.sin(u*6.283)*math.cos(t)), 6, 10, ORO, .5)
    zc = T2-s.y0+kz*.42; sc('doratura', ca+.222, ca+.238, zc-.01, zc+.15, -.008, .008, ORO); sc('doratura', ca+.222, ca+.238, zc+.085, zc+.099, -.046, .046, ORO); [m.tornito('doratura', (F(ca+.23, 0, q)[0], F(ca+.23, 0, q)[2]), [(0, s.y0+zc+yy-.014), (.013, s.y0+zc+yy), (0, s.y0+zc+yy+.014)], 10, ORO, .5) for q, yy in ((-.05, .092), (.05, .092), (0, .155))]
    b = -.62*sx; sc('stoffa_i', ca-.46, ca-.10, T, T+.045, b-.24, b+.24, (.46, .06, .07)); th = .42; libro(s, lambda x, v, d: F(ca-.43+v*math.cos(th)-d*math.sin(th), T+.05+v*math.sin(th)+d*math.cos(th), b+x*sx), .205, .27, .028)      # messale sul cuscino
    for x in np.linspace(-.20, .20, 3): s._f('stoffa_i', [F(ca-.10, T+.02, b+x-.03), F(ca-.10, T+.02, b+x+.03), F(ca-.17, T+.16, b+x+.03), F(ca-.17, T+.16, b+x-.03)], s.n(1, 0), NOCE)
