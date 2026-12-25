"""Pittore procedurale: figure panneggiate, scene, ornati. Tutto e' disegnato qui, nessuna opera reale e' riprodotta.
Ogni forma ha un campo d'altezza: serve all'ombreggiatura dipinta e, per i rilievi, alla mappa delle normali."""
import math, random
import numpy as np, cv2

ORO = (.80, .58, .22); PELLE = (.86, .66, .50); BRUNO = (.20, .12, .08)
AZZ = (.13, .24, .52); ROS = (.68, .15, .12); VER = (.22, .40, .24); OCR = (.80, .58, .24); BIA = (.90, .86, .76); VIO = (.42, .20, .36); ROA = (.84, .50, .42); TER = (.52, .28, .16); GRI = (.52, .52, .50); NER = (.12, .11, .12); GIA = (.90, .74, .34); CEL = (.42, .58, .72)
STOFFE = [AZZ, ROS, VER, OCR, VIO, ROA, TER, BIA, GIA, CEL]
LUCE = np.array([-.52, -.55, .66]); LUCE = LUCE/np.linalg.norm(LUCE)

def spl(p, n=10, chiusa=True):
    p = np.asarray(p, float); k = len(p); out = []
    for i in range(k if chiusa else k-1):
        a, b, c, d = (p[(i-1) % k], p[i], p[(i+1) % k], p[(i+2) % k]) if chiusa else (p[max(i-1, 0)], p[i], p[i+1], p[min(i+2, k-1)])
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    r = np.concatenate(out); return r if chiusa else np.vstack([r, p[-1]])

_rum = {}
def rum(h, w, s, seme=0, ott=3):
    """rumore morbido -1..1 con passo s pixel"""
    k = (h, w, round(s, 1), seme, ott)
    if k in _rum: return _rum[k]
    g = np.random.default_rng(seme+17); o = np.zeros((h, w), np.float32); a = 1; t = 0
    for i in range(ott):
        q = max(s/2**i, 1.2); b = g.standard_normal((int(h/q)+3, int(w/q)+3)).astype(np.float32); o += a*cv2.resize(b, (w, h), interpolation=cv2.INTER_CUBIC); t += a; a *= .5
    o = np.clip(o/t/1.1, -1, 1)
    if h*w > 4e5: _rum[k] = o
    return o

class Tela:
    def __init__(s, w, h, col=(.8, .74, .62), seme=1):
        s.w, s.h = w, h; s.im = np.empty((h, w, 3), np.float32); s.im[:] = col; s.alt = np.zeros((h, w), np.float32); s.R = random.Random(seme); s.oro = np.zeros((h, w), np.float32); s.z = 0.0; s.contorno = 1.0
    def roi(s, P, m=6):
        a = np.floor(P.min(0)-m).astype(int); b = np.ceil(P.max(0)+m).astype(int)
        return max(a[0], 0), max(a[1], 0), min(b[0], s.w), min(b[1], s.h)
    def maschera(s, P, m=6):
        P = np.asarray(P, float); x0, y0, x1, y1 = s.roi(P, m)
        if x1-x0 < 2 or y1-y0 < 2: return None, None
        k = np.zeros((y1-y0, x1-x0), np.uint8); cv2.fillPoly(k, [np.round((P-[x0, y0])*16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        return (slice(y0, y1), slice(x0, x1)), k.astype(np.float32)/255
    def posa(s, r, k, col, a=1.0):
        k = (k*a)[..., None]; s.im[r] = s.im[r]*(1-k)+np.asarray(col, np.float32)*k
    def piatto(s, P, col, a=1.0, sfoca=0):
        r, k = s.maschera(P, 6+sfoca*3)
        if k is None: return
        if sfoca: k = cv2.GaussianBlur(k, (0, 0), sfoca)
        s.posa(r, k, col, a)
    def forma(s, P, col, R=None, pieghe=None, forza=1.0, z=None, contorno=None, scuro=.34, chiaro=.55, oro=0):
        """campitura con volume; pieghe(X,Y,k)->altezza aggiunta in pixel"""
        r, k = s.maschera(P)
        if k is None: return
        d = cv2.distanceTransform((k > .5).astype(np.uint8), cv2.DIST_L2, 5); R = R or max(3, d.max()*.9); q = np.clip(d/R, 0, 1); H = R*.75*np.sqrt(np.clip(1-(1-q)**2, 0, 1)); H = cv2.GaussianBlur(H, (0, 0), max(.8, R*.10))
        if pieghe is not None:
            Y, X = np.mgrid[r[0], r[1]].astype(np.float32); H = (H+pieghe(X, Y, k)).astype(np.float32)
        gx = cv2.Sobel(H, cv2.CV_32F, 1, 0, ksize=3)/8; gy = cv2.Sobel(H, cv2.CV_32F, 0, 1, ksize=3)/8
        n = 1/np.sqrt(gx*gx+gy*gy+1); l = (-gx*LUCE[0]-gy*LUCE[1]+LUCE[2])*n; l = (l-LUCE[2])*forza
        c = np.asarray(col, np.float32); sc = c**1.15*scuro*np.array([1.05, .92, .95], np.float32); ch = c+(np.array([1, .97, .88], np.float32)-c)*chiaro
        t = l[..., None]; C = np.where(t > 0, c+(ch-c)*np.clip(t*2.1, 0, 1), c+(sc-c)*np.clip(-t*1.55, 0, 1))
        C *= (1+.05*rum(k.shape[0], k.shape[1], 7, 3))[..., None]
        kk = k[..., None]; s.im[r] = s.im[r]*(1-kk)+C*kk
        if oro: s.oro[r] = np.maximum(s.oro[r]*(1-k), k*oro)
        else: s.oro[r] *= 1-k
        s.z += 1; zb = z if z is not None else 0; s.alt[r] = s.alt[r]*(1-k)+(np.maximum(cv2.blur(s.alt[r], (3, 3))*.55, zb)+H+R*.18)*k
        w = (s.contorno if contorno is None else contorno)
        if w > 0: s.linea(np.vstack([P, P[:1]]), max(1.0, w*s.h/900*1.3), BRUNO, .62)
    def linea(s, P, w, col, a=1.0, sfoca=0):
        P = np.asarray(P, float); x0, y0, x1, y1 = s.roi(P, 4+w+sfoca*3)
        if x1-x0 < 2 or y1-y0 < 2: return
        S = 3 if w < 3 else 1; k = np.zeros(((y1-y0)*S, (x1-x0)*S), np.uint8); cv2.polylines(k, [np.round((P-[x0, y0])*S*16).astype(np.int32)], False, 255, max(1, int(round(w*S))), cv2.LINE_AA, 4)
        k = k.astype(np.float32)/255
        if S > 1: k = cv2.resize(k, (x1-x0, y1-y0), interpolation=cv2.INTER_AREA)
        if sfoca: k = cv2.GaussianBlur(k, (0, 0), sfoca)
        s.posa((slice(y0, y1), slice(x0, x1)), k, col, a)
    def disco(s, x, y, r, col, a=1.0, ry=None, sfoca=0): t = np.linspace(0, 2*math.pi, 40, endpoint=False); s.piatto(np.stack([x+r*np.cos(t), y+(ry or r)*np.sin(t)], 1), col, a, sfoca)
    def ell(s, x, y, rx, ry, a=0): t = np.linspace(0, 2*math.pi, 40, endpoint=False); p = np.stack([rx*np.cos(t), ry*np.sin(t)], 1); c, q = math.cos(a), math.sin(a); return p@np.array([[c, q], [-q, c]])+[x, y]

def nastro(P, ww):
    """poligono di un braccio/manica: linea P con semilarghezze ww"""
    P = np.asarray(P, float); L = spl(P, 8, False); t = np.linspace(0, len(P)-1, len(L)); w = np.interp(t, range(len(P)), ww); d = np.gradient(L, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1), 1e-6)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1)
    an = np.linspace(0, math.pi, 7)[1:-1]; e = d[-1]; m = n[-1]; pf = [L[-1]+w[-1]*(m*math.cos(a)+e*math.sin(a)) for a in an]; e = -d[0]; m = -n[0]; pi_ = [L[0]+w[0]*(m*math.cos(a)+e*math.sin(a)) for a in an]
    return np.vstack([L+n*w[:, None], pf, (L-n*w[:, None])[::-1], pi_])

def cadute(n, amp, seme, y0, y1, stretto=.0):
    """pieghe verticali che si aprono verso l'orlo"""
    def f(X, Y, k):
        m = k > .5; h, w = k.shape; ix = np.arange(w); a = np.where(m.any(1), m.argmax(1), 0).astype(np.float32); b = np.where(m.any(1), w-1-m[:, ::-1].argmax(1), w).astype(np.float32); a = cv2.GaussianBlur(a[:, None], (1, 0) if 0 else (1, 31), 9)[:, 0]; b = cv2.GaussianBlur(b[:, None], (1, 31), 9)[:, 0]
        u = (ix[None]-a[:, None])/np.maximum(b-a, 1)[:, None]; v = np.clip((Y-y0)/(y1-y0), 0, 1); g = np.random.default_rng(seme); off = g.uniform(0, 1, 6)
        p = u*n+.55*np.sin(u*5+off[0]*6)+.22*np.sin(v*5+u*7+off[1]*6)+off[2]; r = np.abs(np.sin(math.pi*p))**.62; q = np.abs(np.sin(math.pi*(p*1.9+off[3]+.3*v)))**.8
        return amp*(.22+.78*v**.8)*(r+.35*q*v)
    return f
def raggi(px, py, n, amp, seme, archi=.0, passo=30):
    """pieghe a raggiera da un punto di presa, piu' archi concentrici"""
    def f(X, Y, k):
        g = np.random.default_rng(seme); o = g.uniform(0, 6, 4); dx, dy = X-px, Y-py; r = np.hypot(dx, dy)+1; t = np.arctan2(dx, dy); w = .25*np.sin(r/passo*.6+o[0])
        a = .5+.5*np.sin(t*n+w+o[1]+.9*np.sin(t*n*.5+o[3])+.5*np.sin(t*n+w+o[1])); b = np.abs(np.sin(r/passo+t*1.3+o[2]))**.8; a = a*1.5; return amp*np.clip(r/(passo*1.5), .15, 1)*((1-archi)*a+archi*b*1.1)
    return f

def nimbo(T, x, y, r, tipo='oro', croce=False):
    P = T.ell(x, y, r, r); T.piatto(P, ORO); q, k = T.maschera(P); Y, X = np.mgrid[q[0], q[1]]; a = np.arctan2(Y-y, X-x); d = np.hypot(X-x, Y-y)/r
    v = .80+.22*np.cos(a*2-1.2)+.13*np.sign(np.sin(a*24))*(d > .55)*(d < .84)+.18*(np.abs(d-.88) < .03); C = np.array(ORO)*v[..., None]; T.im[q] = T.im[q]*(1-k[..., None])+C*k[..., None]; T.oro[q] = np.maximum(T.oro[q], k); T.alt[q] = np.maximum(T.alt[q], k*3)
    if croce:
        for b in (0, math.pi/2, -math.pi/2, math.pi): c, s = math.cos(b), math.sin(b); T.piatto(np.array([[x+c*r*.4-s*r*.1, y+s*r*.4+c*r*.1], [x+c*r*.95-s*r*.2, y+s*r*.95+c*r*.2], [x+c*r*.95+s*r*.2, y+s*r*.95-c*r*.2], [x+c*r*.4+s*r*.1, y+s*r*.4-c*r*.1]]), ROS)
    T.linea(np.vstack([P, P[:1]]), max(1, r*.045), BRUNO, .8)

def testa(T, x, y, r, volto=0., incl=0., pelle=PELLE, capelli=(.30, .18, .10), barba=None, copri=None, col=BIA, nimb=True, eta=0, croce=False, donna=False, lunghi=False):
    """x,y centro del viso, r semialtezza del viso. volto -1..1, incl radianti"""
    c, s = math.cos(incl), math.sin(incl); q = lambda P: (np.asarray(P, float)*r)@np.array([[c, s], [-s, c]])+[x, y]; v = volto; w = .74 if not donna else .72; cp = np.array(capelli)
    if nimb: nimbo(T, x+v*r*-.08, y-r*.12, r*1.75, croce=croce)
    ciocche = lambda X, Y, k: r*.07*np.abs(np.sin((X-x)*.9/r*6+np.sin((Y-y)/r*3)*1.1))**.7
    if copri == 'velo': T.forma(spl(q([[-.98, -.35], [-.62, -1.12], [.1, -1.3], [.75, -1.05], [1.0, -.3], [1.0, .6], [1.25, 1.5], [.5, 1.95], [-.5, 1.95], [-1.25, 1.5], [-1.0, .6]])), col, pieghe=raggi(x, y-r*1.3, 7, r*.10, 5))
    elif copri != 'calvo': 
        g = 1.35 if (donna or lunghi) else .45
        T.forma(spl(q([[-.92, -.2], [-.72, -.92], [0, -1.24], [.72, -.92], [.92, -.2], [.98, g*.6], [.80, g], [.35, g*.8], [-.35, g*.8], [-.80, g], [-.98, g*.6]])), cp, pieghe=ciocche)
    T.forma(q([[-.28, .5], [-.33, 1.45], [.33, 1.45], [.28, .5]]), np.array(pelle)*.86, contorno=0)
    t = np.linspace(0, 2*math.pi, 48, endpoint=False); fx = np.sin(t)*w*(1-.20*np.clip(-np.cos(t), 0, 1)**1.5); fy = -np.cos(t); P = np.stack([fx+v*.06, np.where(fy > 0, fy*1.0, fy*.98)], 1); T.forma(q(P), pelle, R=r*.95, forza=.85, contorno=.6)
    X = lambda a: a*(1-.18*abs(v))+v*.26
    # incavi e guance
    os_ = np.array(pelle)*np.array([.60, .46, .40])
    for e in (-1, 1):
        T.disco(*q([[X(e*.33), -.12]])[0], r*.20, os_, .55, r*.13, r*.07); T.disco(*q([[X(e*.40), .28]])[0], r*.17, (.86, .42, .34), .35 if eta == 0 else .15, r*.14, r*.08)
    T.linea(q(spl([[X(.02), -.22], [X(.0+v*.10), .10], [X(.02+v*.20), .30]], 8, False)), r*.07, os_, .55, r*.03); T.piatto(q([[X(.03+v*.2), .02], [X(.17+v*.1), .32], [X(-.02+v*.15), .36]]), os_, .45, r*.035); T.linea(q(spl([[X(-.13+v*.12), .30], [X(-.06+v*.15), .37], [X(.06+v*.15), .37], [X(.14+v*.12), .30]], 6, False)), r*.05, np.array(pelle)*.42, .8)
    T.linea(q([[X(-.05+v*.12), -.1], [X(-.05+v*.2), .27]]), r*.07, (1, .92, .80), .5, r*.03)
    for e in (-1, 1):
        cx = X(e*.33); b = 1-.25*max(0, e*v); occhio = spl([[cx-.18*b, -.10], [cx, -.19], [cx+.18*b, -.10], [cx, -.045]], 6); T.piatto(q(occhio), (.93, .88, .78)); T.disco(*q([[cx+v*.05, -.115]])[0], r*.072, (.17, .11, .07)); T.linea(q(spl([[cx-.21*b, -.09], [cx, -.205], [cx+.21*b, -.09]], 6, False)), r*.055, (.16, .09, .06), .95); T.linea(q(spl([[cx-.16*b, -.07], [cx, -.03], [cx+.16*b, -.07]], 6, False)), r*.03, os_, .8)
        T.linea(q(spl([[cx-.24*b, -.30], [cx-.02, -.385], [cx+.23*b, -.30]], 6, False)), r*(.05 if donna else .075), cp*.7, .85)
    if not barba or barba == 'corta' or 1: T.piatto(q(spl([[X(-.19), .56], [X(-.05), .515], [X(0), .53], [X(.05), .515], [X(.19), .56], [X(0), .66]], 6)), (.70, .26, .22), .9); T.linea(q(spl([[X(-.21), .56], [X(0), .575], [X(.21), .56]], 6, False)), r*.032, (.32, .10, .08), .9); T.linea(q([[X(-.10), .74], [X(.10), .74]]), r*.06, os_, .5, r*.03)
    if eta:
        for k in (-.52, -.62, -.72): T.linea(q(spl([[X(-.28), k+.03], [X(0), k], [X(.28), k+.03]], 5, False)), r*.022, os_, .6)
    if barba:
        bc = np.array(barba if not isinstance(barba, str) else capelli); l = 1.55 if eta else 1.18
        T.forma(spl(q([[-.70*w/.74, .10], [-.60, .30], [X(-.30), .43], [X(0), .47], [X(.30), .43], [.60, .30], [.70*w/.74, .10], [.62, .80], [.25, l], [0, l+.08], [-.25, l], [-.62, .80]])), bc, pieghe=ciocche, contorno=.5)
        T.piatto(q(spl([[X(-.15), .57], [X(0), .54], [X(.15), .57], [X(0), .67]], 6)), (.62, .24, .20), .95); T.linea(q(spl([[X(-.16), .575], [X(0), .59], [X(.16), .575]], 5, False)), r*.03, (.25, .09, .07))
    # capelli davanti
    if copri is None:
        for e in (-1, 1): T.forma(spl(q([[e*.02+v*.1, -1.10], [e*.55, -.95], [e*.84, -.45], [e*.86, .05], [e*.70, -.18], [e*.52, -.60], [e*.15+v*.1, -.80]])), cp, pieghe=ciocche, contorno=.4)
    elif copri == 'velo': T.forma(np.vstack([spl(q([[-.95, .7], [-.88, -.3], [-.6, -1.0], [0, -1.22], [.6, -1.0], [.88, -.3], [.95, .7]]), 8, False), spl(q([[.72, .62], [.70, -.2], [.46, -.72], [0, -.88], [-.46, -.72], [-.70, -.2], [-.72, .62]]), 8, False)]), col, contorno=.6)
    elif copri == 'calvo':
        for e in (-1, 1): T.forma(spl(q([[e*.62, -.62], [e*.86, -.40], [e*.92, .1], [e*.74, .25], [e*.68, -.15]])), cp, pieghe=ciocche, contorno=.4)
    elif copri == 'mitra': 
        T.forma(q([[-.72, -.55], [-.86, -1.35], [-.45, -1.95], [0, -2.45], [.45, -1.95], [.86, -1.35], [.72, -.55], [0, -.66]]), BIA); T.piatto(q([[-.74, -.55], [-.77, -.80], [0, -.92], [.77, -.80], [.74, -.55], [0, -.66]]), ORO); T.piatto(q([[-.1, -.85], [-.1, -2.2], [.1, -2.2], [.1, -.85]]), ORO); [T.disco(*q([[a, -1.45]])[0], r*.12, ROS) for a in (-.45, .45)]
    elif copri == 'corona':
        T.forma(q([[-.72, -.55], [-.92, -1.35], [-.60, -1.02], [-.36, -1.50], [-.15, -1.05], [0, -1.62], [.15, -1.05], [.36, -1.50], [.60, -1.02], [.92, -1.35], [.72, -.55], [0, -.68]]), ORO, oro=1); [T.disco(*q([[a, -.78]])[0], r*.07, k) for a, k in ((-.5, ROS), (-.25, AZZ), (0, ROS), (.25, AZZ), (.5, ROS))]
    elif copri == 'cuffia': T.forma(spl(q([[-.86, .1], [-.82, -.7], [0, -1.25], [.82, -.7], [.86, .1], [.62, -.45], [0, -.72], [-.62, -.45]])), col)
    elif copri == 'berretto': T.forma(spl(q([[-1.05, -.5], [-.95, -1.05], [0, -1.35], [.95, -1.05], [1.05, -.5], [0, -.68]])), col)

def mano(T, x, y, r, ang, pelle=PELLE, tipo='aperta'):
    c, s = math.cos(ang), math.sin(ang); q = lambda P: (np.asarray(P, float)*r)@np.array([[c, s], [-s, c]])+[x, y]
    if tipo == 'pugno': T.forma(spl(q([[-.35, -.42], [.45, -.48], [.75, 0], [.45, .48], [-.35, .42]])), pelle, contorno=.6); [T.linea(q([[.15, a], [.68, a]]), max(1, r*.06), np.array(pelle)*.45, .7) for a in (-.22, .02, .25)]; return
    for a, l, w in ((-.62, .75, .15), (-.20, 1.45, .15), (.0, 1.55, .155), (.20, 1.45, .15), (.40, 1.2, .13)):
        if tipo == 'benedice' and a > .15: l = .75
        T.forma(nastro(q([[.1, a*.9], [l*.6, a*1.15], [l, a*(1.25 if tipo != 'giunta' else .8)]]), np.array([w, w*.95, w*.7])*r), pelle, contorno=.5)
    T.forma(spl(q([[-.55, -.30], [.1, -.46], [.55, -.36], [.62, .30], [.1, .46], [-.55, .30]])), pelle, contorno=.35)

def ali(T, x, y, h, d=0, cols=((.75, .30, .22), (.88, .70, .36), (.30, .42, .60))):
    for e in (-1, 1):
        if d and e == d: k = .55
        else: k = 1
        for j, (c, L) in enumerate(zip(cols, (.44, .33, .20))):
            n = 9-j
            for i in range(n):
                t = i/(n-1); a = 1.05+.95*t; lx = L*h*(1-.35*t); bx, by = x+e*k*h*(.04+.16*(1-t)*.8), y-h*(.05+.10*(1-t)-.02*t); ex, ey = bx+e*k*math.cos(a)*lx*1.0, by+math.sin(a)*lx
                T.forma(nastro([[bx, by], [(bx+ex)/2+e*k*h*.02, (by+ey)/2-h*.012], [ex, ey]], [h*.016, h*.021, h*.010]), np.array(c)*(1-.12*(i % 2)), contorno=.5)
        T.forma(spl([[x+e*k*h*.02, y+h*.02], [x+e*k*h*.08, y-h*.10], [x+e*k*h*.19, y-h*.17], [x+e*k*h*.24, y-h*.09], [x+e*k*h*.14, y-h*.02]]), np.array(cols[1]))

def bimbo(T, x, y, h, d=1):
    """Bambino seduto in grembo"""
    T.forma(nastro([[x, y-h*.55], [x+d*h*.28, y-h*.38], [x+d*h*.30, y]], [h*.13, h*.12, h*.07]), PELLE); T.forma(spl([[x-h*.2, y-h*.72], [x+h*.2, y-h*.72], [x+h*.26, y-h*.35], [x-h*.02, y-h*.25], [x-h*.26, y-h*.35]]), GIA, pieghe=cadute(4, h*.03, 3, y-h*.7, y-h*.25))
    T.forma(nastro([[x+d*h*.15, y-h*.66], [x+d*h*.36, y-h*.72], [x+d*h*.45, y-h*.92]], [h*.07, h*.06, h*.045]), PELLE); testa(T, x, y-h*.95, h*.20, volto=d*.4, capelli=(.62, .40, .18), croce=True)

def figura(T, x, y, h, veste=ROS, manto=AZZ, posa='piedi', d=0, mani=None, viso=None, attr=None, seme=1, mante=True, ali_=None, orlo=ORO, scapola=None):
    """x,y = piedi. h = altezza in piedi. d = verso (-1 sinistra, 1 destra). mani = [(x,y,tipo,ang)] in unita' di h (y dall'alto dei piedi in su)"""
    R = random.Random(seme); m = d if d else R.choice((-1, 1)); U = lambda P: np.array([[x+(a*(m if d else 1))*h, y-b*h] for a, b in P]); viso = dict(viso or {}); hr = .0655*h
    if posa == 'piedi':
        sp = .825; s = R.uniform(-.018, .018); tx, ty = .0+.012*(1 if d else 0), .925; largh = R.uniform(.9, 1.1)
        corpo = [(-.055, .865), (-.125, .82), (-.128, .70), (-.092+s, .59), (-.112+s, .48), (-.128, .28), (-.150*largh, .055), (-.10, .02), (-.045, .045), (.01, .018), (.06, .04), (.115, .02), (.150*largh, .06), (.128, .28), (.112+s, .48), (.092+s, .59), (.128, .70), (.125, .82), (.055, .865)]; ys = (.60, .03); spalle = ((-.112, .79), (.112, .79))
        for e in (-1, 1): T.forma(spl(U([(e*.05-.035, .035), (e*.05+.035, .035), (e*.075+.03, .0), (e*.07-.03, -.012)])), TER if not viso.get('scalzo') else PELLE)
    elif posa == 'ginocchio':
        tx, ty = .055, .655; corpo = [(-.03, .60), (-.095, .555), (-.125, .42), (-.115, .30), (-.165, .20), (-.24, .08), (-.33, .02), (-.20, .0), (.0, .0), (.13, .0), (.175, .04), (.165, .12), (.115, .22), (.09, .33), (.115, .45), (.115, .54), (.06, .60)]; ys = (.36, .0); spalle = ((-.075, .53), (.095, .53))
    else:
        tx, ty = .0, .745; corpo = [(-.055, .685), (-.125, .64), (-.125, .52), (-.10, .42), (-.165, .36), (-.185, .28), (-.165, .14), (-.20, .03), (-.10, .0), (0, .025), (.10, .0), (.20, .03), (.165, .14), (.185, .28), (.165, .36), (.10, .42), (.125, .52), (.125, .64), (.055, .685)]; ys = (.34, .0); spalle = ((-.112, .61), (.112, .61))
    if ali_: ali(T, x, U([(0, spalle[0][1]+.02)])[0][1], h, d, *([ali_] if isinstance(ali_, tuple) else []))
    mani = mani if mani is not None else [(-.05, spalle[0][1]-.17, 'aperta', None), (.07, spalle[0][1]-.21, 'aperta', None)]
    fm = manto if mante else veste
    if mante:      # falda posteriore del manto
        if posa == 'piedi': T.forma(spl(U([(-.06, .87), (-.15, .82), (-.165, .55), (-.175, .30), (-.20, .06), (-.08, .035), (.08, .035), (.19, .07), (.17, .30), (.165, .55), (.15, .82), (.06, .87)])), np.array(manto)*.72, pieghe=cadute(7, h*.012, seme+5, y-h*.8, y))
    ccad = cadute(7 if posa == 'piedi' else 8, h*.0105, seme, y-ys[0]*h, y-ys[1]*h)
    if posa == 'seduto': 
        g1, g2 = U([(-.12, .34)])[0], U([(.12, .34)])[0]; a_, b_ = raggi(g1[0], g1[1], 8, h*.011, seme, .3, h*.05), raggi(g2[0], g2[1], 8, h*.011, seme+1, .3, h*.05); ccad = lambda X, Y, k: np.where(Y > y-h*.40, np.where(X < x, a_(X, Y, k), b_(X, Y, k)), 0)
    T.forma(spl(U(corpo)), veste, R=h*.075, pieghe=ccad)
    if posa != 'seduto' and not (mante and posa == 'ginocchio'): T.linea(spl(U([(-.094, ys[0]), (0, ys[0]-.012), (.094, ys[0])]), 6, False), max(1, h*.012), np.array(orlo)*.9)
    if orlo is not None and posa == 'piedi': T.linea(spl(U([(-.150, .065), (-.10, .035), (-.045, .06), (.01, .033), (.06, .055), (.115, .035), (.150, .07)]), 6, False), max(1, h*.009), orlo, .9)
    T.linea(spl(U([(-.052, spalle[0][1]+.07), (0, spalle[0][1]+.035), (.052, spalle[0][1]+.07)]), 6, False), max(1, h*.011), orlo if orlo is not None else BIA, .95)
    if scapola is not None: T.forma(U([(-.045, .84), (-.05, .05), (.05, .05), (.045, .84)]), scapola, pieghe=cadute(2, h*.006, 3, y-h*.8, y))
    if mante:
        pr = U([(mani[1][0], mani[1][1]-.02)])[0]
        if posa == 'piedi':
            T.forma(spl(U([(.05, .872), (.135, .825), (.165, .66), (.155, .50), (.170, .30), (.185, .085), (.12, .11), (.02, .22), (-.10, .33), (-.135, .38), (-.12, .46), (0, .53), (.055, .62), (.065, .75)])), manto, R=h*.06, pieghe=raggi(pr[0], pr[1], 13, h*.0125, seme+2, .20, h*.05)); T.linea(spl(U([(.045, .87), (.062, .75), (.05, .62), (0, .535), (-.12, .465)]), 8, False), max(1, h*.008), orlo, .9); T.linea(spl(U([(.185, .09), (.12, .115), (.02, .225), (-.10, .335), (-.135, .385)]), 8, False), max(1, h*.008), orlo, .9)
            T.forma(spl(U([(-.05, .872), (-.135, .825), (-.158, .66), (-.150, .50), (-.112, .52), (-.088, .66), (-.072, .78)])), manto, pieghe=cadute(3, h*.007, seme+3, y-h*.85, y-h*.5))
        elif posa == 'ginocchio': T.forma(spl(U([(-.02, .605), (-.10, .56), (-.14, .42), (-.13, .30), (-.18, .20), (-.26, .08), (-.36, .01), (-.18, -.005), (.03, .0), (.05, .10), (.0, .24), (-.02, .38), (.0, .50)])), manto, R=h*.06, pieghe=raggi(*U([(-.05, .56)])[0], 14, h*.0125, seme+2, .2, h*.06)); T.linea(spl(U([(-.02, .605), (.0, .50), (-.02, .38), (.0, .24), (.05, .10), (.03, .0)]), 8, False), max(1, h*.008), orlo, .9)
        else:
            T.forma(spl(U([(-.05, .69), (-.14, .645), (-.16, .50), (-.19, .38), (-.215, .28), (-.20, .16), (-.235, .02), (-.12, .01), (-.02, .10), (.06, .05), (.13, .10), (.17, .22), (.18, .34), (.12, .36), (.02, .30), (-.07, .33), (-.105, .43), (-.10, .55), (-.07, .64)])), manto, R=h*.06, pieghe=raggi(*U([(.13, .34)])[0], 12, h*.0125, seme+2, .3, h*.045)); T.linea(spl(U([(-.12, .012), (-.02, .102), (.06, .052), (.13, .102), (.17, .22)]), 8, False), max(1, h*.008), orlo, .9)
            T.forma(spl(U([(.05, .69), (.14, .645), (.165, .50), (.15, .42), (.105, .45), (.095, .56), (.07, .64)])), manto)
    for i in ((0, 1)):
        sx, sy = spalle[i]; hx, hy, tp, an = mani[i]; dd = math.hypot(hx-sx, hy-sy); el = np.array([(sx+hx)/2, (sy+hy)/2]); L = max(.25, min(.29, dd+.045)); pi_ = math.sqrt(max(0, (L/2)**2-(dd/2)**2)); nn = np.array([hy-sy, -(hx-sx)])/max(dd, 1e-6)
        if nn[1] > 0: nn = -nn
        if abs(nn[1]) < .35 and np.sign(nn[0]) != (-1 if i == 0 else 1): nn = -nn
        el = el+nn*pi_; cm = fm if (mante and i == 1 and posa != 'ginocchio') else veste; pts = U([(sx, sy), tuple(el), (hx, hy)]); av = pts[2]-pts[1]; av = av/max(np.linalg.norm(av), 1e-6); an_ = math.atan2(av[1], av[0]) if an is None else (an if (not d or m > 0) else math.pi-an)
        T.forma(nastro([pts[0], pts[1], pts[2]-av*h*.022], [h*.036, h*.034, h*.024]), cm, R=h*.03, pieghe=raggi(pts[2][0], pts[2][1], 3, h*.0062, seme+i+9, .85, h*.026)); T.linea(np.array([pts[2]-av*h*.022+[av[1]*h*.028, -av[0]*h*.028], pts[2]-av*h*.022-[av[1]*h*.028, -av[0]*h*.028]]), max(1, h*.011), orlo if orlo is not None else BIA)
        if attr and i == 1: attributo(T, attr, *pts[2], h, m if d else 1, y)
        mano(T, *(pts[2]+av*h*.006), h*.030, an_, tipo=tp)
    p = U([(tx, ty)])[0]; viso.pop('scalzo', None); testa(T, p[0], p[1], hr, volto=viso.pop('volto', .55*d if d else R.choice((-.35, .35, .15, -.15))), incl=viso.pop('incl', .10*d if d else R.uniform(-.08, .08)), **viso)
    return p

def attributo(T, n, x, y, h, m, yb):
    a = lambda P: np.array([[x+m*p*h, y-q*h] for p, q in P])
    if n == 'chiavi':
        for k in (-.02, .02): T.linea(a([(k, -.02), (k*1.5, .13)]), h*.013, ORO); T.linea(T.ell(x+m*k*h, y+h*.045, h*.022, h*.022), h*.010, ORO); T.piatto(a([(k*1.5, .13), (k*1.5+.035, .13), (k*1.5+.035, .10), (k*1.5, .10)]), ORO)
    elif n == 'spada': T.forma(a([(-.010, -.03), (-.008, .44), (0, .47), (.008, .44), (.010, -.03)]), (.74, .76, .78)); T.linea(a([(-.045, .035), (.045, .035)]), h*.014, ORO); T.disco(x, y+h*.045, h*.012, ORO)
    elif n == 'libro': T.forma(a([(-.05, -.05), (-.04, .09), (.06, .10), (.05, -.04)]), ROS); T.linea(a([(-.045, -.045), (-.035, .085), (.055, .095), (.045, -.035), (-.045, -.045)]), h*.007, ORO); T.disco(x, y-h*.025, h*.012, ORO)
    elif n == 'giglio':
        T.linea(spl(a([(0, -.12), (.01, .08), (.03, .24)]), 8, False), h*.007, VER)
        for p, q in ((.03, .24), (.0, .18), (.055, .17), (.02, .12)): [T.piatto(nastro(a([(p, q), (p+.025*math.cos(b), q+.03*math.sin(b))]), [h*.004, h*.009]), (.97, .95, .88)) for b in (.3, 1.2, 2.0, 2.9)]
    elif n == 'pastorale': T.linea(a([(.0, -(yb-y)*-1/h), (.0, .36)]) if 0 else np.array([[x, yb], [x, y-h*.34]]), h*.013, ORO); T.linea(spl(a([(0, .34), (.0, .42), (.045, .46), (.075, .42), (.05, .38), (.03, .41)]), 8, False), h*.013, ORO)
    elif n == 'croce': T.linea(np.array([[x, min(yb, y+h*.5)], [x, y-h*.40]]), h*.014, TER); T.linea(a([(-.06, .32), (.06, .32)]), h*.014, TER)
    elif n == 'palma':
        T.linea(spl(a([(0, -.06), (.01, .12), (.05, .30)]), 8, False), h*.006, VER)
        for i in range(12): t = i/12; p, q = .01+.04*t*t, .04+.25*t; [T.linea(a([(p, q), (p+e*.035*(1-t*.6), q+.035)]), h*.006, np.array(VER)*(1.2 if e > 0 else .9)) for e in (-1, 1)]
    elif n == 'ruota': T.linea(T.ell(x, y+h*.10, h*.10, h*.10), h*.016, TER); [T.linea(np.array([[x, y+h*.10], [x+math.cos(b)*h*.13, y+h*.10+math.sin(b)*h*.13]]), h*.010, TER) for b in np.arange(8)*math.pi/4]
    elif n == 'torre': T.forma(a([(-.04, 0), (-.035, .15), (-.05, .15), (-.05, .19), (.05, .19), (.05, .15), (.035, .15), (.04, 0)]), BIA); T.piatto(a([(-.012, .03), (-.012, .09), (.012, .09), (.012, .03)]), NER)
    elif n == 'freccia': T.linea(a([(-.02, -.10), (.02, .22)]), h*.008, TER); T.piatto(a([(.02, .26), (.0, .21), (.035, .205)]), GRI)
    elif n == 'calice': T.forma(a([(-.03, .02), (-.008, .035), (-.008, .06), (-.035, .09), (-.038, .13), (.038, .13), (.035, .09), (.008, .06), (.008, .035), (.03, .02)]), ORO, oro=1)
    elif n == 'dono': T.forma(a([(-.04, .0), (-.045, .06), (0, .11), (.045, .06), (.04, .0)]), ORO, oro=1)
    elif n == 'cartiglio': T.forma(spl(a([(-.02, .03), (.05, .10), (.02, .20), (.09, .30), (.13, .28), (.07, .19), (.10, .09), (.02, -.02)])), BIA); [T.linea(a([(.03+.01*i, .05+.05*i), (.075+.01*i, .06+.05*i)]), h*.006, BRUNO, .7) for i in range(4)]

def nudo(T, x, y, h, posa='croce', d=1, perizoma=BIA):
    """figura di Cristo con perizoma; y = piedi"""
    U = lambda P: np.array([[x+d*a*h, y-b*h] for a, b in P]); sk = np.array(PELLE)*[1.02, 1.02, 1.0]; muscoli = None
    if posa == 'croce': gambe = [[(-.045, .50), (-.03, .27), (.0, .03)], [(.045, .50), (.055, .27), (.01, .02)]]; br = [[(-.11, .80), (-.24, .86), (-.40, .93)], [(.11, .80), (.24, .86), (.40, .93)]]; tx, ty, inc = .03, .915, .35
    elif posa == 'giunte': gambe = [[(-.045, .50), (-.055, .27), (-.05, .02)], [(.045, .50), (.06, .27), (.06, .01)]]; br = [[(-.11, .80), (-.13, .67), (.0, .70)], [(.11, .80), (.13, .67), (.01, .71)]]; tx, ty, inc = 0, .925, .12
    else: gambe = [[(-.045, .50), (-.055, .27), (-.05, .02)], [(.045, .50), (.07, .30), (.09, .05)]]; br = [[(-.11, .80), (-.17, .92), (-.12, 1.02)], [(.11, .80), (.17, .68), (.20, .60)]]; tx, ty, inc = 0, .925, 0
    for g in gambe: T.forma(nastro(U(g), [h*.055, h*.036, h*.018]), sk)
    if posa == 'croce':
        for b in br: T.forma(nastro(U(b), [h*.032, h*.024, h*.016]), sk)
    T.forma(spl(U([(-.05, .86), (-.125, .81), (-.115, .68), (-.082, .58), (-.095, .48), (.095, .48), (.082, .58), (.115, .68), (.125, .81), (.05, .86)])), sk, R=h*.07)
    os_ = np.array(sk)*[.62, .5, .45]
    for P in ([(-.085, .725), (-.04, .70), (0, .715), (.04, .70), (.085, .725)], [(0, .84), (0, .60)], [(-.06, .655), (0, .69), (.06, .655)]): T.linea(spl(U(P), 6, False), h*.007, os_, .55, h*.003)
    if posa != 'croce':
        for b in br: T.forma(nastro(U(b), [h*.034, h*.027, h*.019]), sk)
    T.forma(spl(U([(-.105, .53), (.105, .54), (.115, .40), (.06, .35), (-.02, .33), (-.10, .37)])), perizoma, pieghe=raggi(*U([(.09, .5)])[0], 5, h*.010, 4, .4, h*.03)); T.forma(spl(U([(.09, .53), (.15, .45), (.13, .30), (.095, .36)])), perizoma)
    if posa == 'alto': mano(T, *U([br[0][2]])[0], h*.028, -1.5, tipo='benedice')
    p = U([(tx, ty)])[0]; testa(T, p[0], p[1], h*.0655, volto=.3*d, incl=inc*d, barba='corta', lunghi=True, croce=True)

# ------------------------------------------------------------------ fondali
def cielo_(T, orizz=.62, alto=(.16, .30, .56), basso=(.78, .82, .78)):
    v = np.linspace(0, 1, T.h, dtype=np.float32)[:, None, None]; T.im[:] = np.array(alto)+(np.array(basso)-np.array(alto))*np.clip(v/orizz, 0, 1)**1.4
    for i in range(5):
        x, y = T.R.uniform(0, T.w), T.R.uniform(.05, orizz*.6)*T.h
        for j in range(5): T.disco(x+T.R.uniform(-.09, .09)*T.w, y+T.R.uniform(-.01, .01)*T.h, T.R.uniform(.02, .05)*T.w, (.94, .93, .88), .30, T.R.uniform(.008, .018)*T.h, T.h*.008)
def colli(T, orizz=.62, terra=(.52, .50, .28)):
    W, H = T.w, T.h
    for k, (c, a) in enumerate((((.46, .56, .60), .16), ((.38, .48, .38), .11), ((.40, .44, .24), .06))):
        yb = (orizz-.10+.05*k)*H; xs = np.linspace(-10, W+10, 40); ys = yb-a*H*(.5+.5*np.sin(xs/W*(5+3*k)+T.R.uniform(0, 6)))*(.6+.4*np.sin(xs/W*13+k)); T.piatto(np.vstack([np.stack([xs, ys], 1), [[W+10, H], [-10, H]]]), c)
        for i in range(9 if k else 0):
            i_ = T.R.randrange(3, 37); s = H*(.012+.010*k); T.forma(T.ell(xs[i_], ys[i_]-s*.7, s*T.R.uniform(.5, 1.0), s*1.5), np.array((.16, .27, .14))*(1+.2*k), contorno=.3)
    T.piatto([[0, (orizz+.06)*H], [W, (orizz+.06)*H], [W, H], [0, H]], terra); q = slice(int((orizz+.06)*H), H); n = rum(H, W, 22, 9); T.im[q] *= (1+.14*n[q])[..., None]
    for i in range(26): x, y = T.R.uniform(0, W), T.R.uniform(orizz+.10, .98)*H; [T.linea([[x, y], [x+T.R.uniform(-.01, .01)*H, y-T.R.uniform(.012, .03)*H]], 1.2, (.28, .36, .16), .8) for _ in range(4)]
def pavimento(T, orizz, a=(.80, .72, .60), b=(.62, .34, .26), n=9):
    W, H = T.w, T.h; y0 = orizz*H; Y, X = np.mgrid[int(y0):H, 0:W].astype(np.float32); z = 1/np.maximum((Y-y0)/(H-y0), .02); u = (X-W/2)/W*n*z*.55; v = z*3.1; q = ((np.floor(u)+np.floor(v)) % 2)[..., None]; k = np.clip((Y-y0)/(H-y0)*3, 0, 1)[..., None]; c = np.array(a)*q+np.array(b)*(1-q); T.im[int(y0):H] = c*k+(np.array(a)+np.array(b))/2*(1-k)
def edificio(T, x, y, w, h, col=(.82, .70, .56), archi=1, tetto=None, prof=.22, scuro=.6):
    """scatola in assonometria con archi; y = base"""
    c = np.array(col); p = w*prof
    T.piatto([[x+w, y], [x+w+p, y-p*.5], [x+w+p, y-h-p*.5+p*.25], [x+w, y-h]], c*scuro); T.piatto([[x, y], [x+w, y], [x+w, y-h], [x, y-h]], c); T.linea([[x, y-h], [x+w, y-h], [x+w+p, y-h-p*.25]], max(1, h*.018), c*.5)
    if archi:
        a = w/archi
        for i in range(archi):
            cx = x+a*(i+.5); r = a*.34; t = np.linspace(math.pi, 0, 14); P = np.vstack([[[cx-r, y]], np.stack([cx+r*np.cos(t), y-h*.52-r*np.sin(t)], 1), [[cx+r, y]]]); T.piatto(P, c*.36); T.piatto(P+[a*.05, 0], c*.24); T.linea(P, max(1, h*.014), c*.55)
    T.piatto([[x-w*.03, y-h*.82], [x+w*1.02, y-h*.82], [x+w*1.02, y-h*.85], [x-w*.03, y-h*.85]], np.minimum(c*1.18, 1))
    if tetto is not None: T.piatto([[x-w*.06, y-h], [x+w/2, y-h-w*.28], [x+w*1.05, y-h]], tetto); T.piatto([[x+w/2, y-h-w*.28], [x+w/2+p, y-h-w*.28-p*.25], [x+w*1.05+p, y-h-p*.25], [x+w*1.05, y-h]], np.array(tetto)*.7)
def oro_(T, passo=None):
    """fondo oro operato"""
    p = passo or T.w/14; Y, X = np.mgrid[0:T.h, 0:T.w].astype(np.float32); a = np.sin((X+Y)*math.pi/p)*np.sin((X-Y)*math.pi/p); T.im[:] = np.array(ORO)*(.92+.10*np.sign(a)*np.clip(np.abs(a)*6, 0, 1)+.10*rum(T.h, T.w, T.w/3, 4))[..., None]; T.oro[:] = 1
    k = (np.hypot((X/p+.5) % 1-.5, (Y/p+.5) % 1-.5) < .10); T.im[k] *= .62
def damasco(T, c1, c2, p=None):
    p = p or T.w/6; Y, X = np.mgrid[0:T.h, 0:T.w].astype(np.float32); u = X/p; v = Y/p/1.5; r = np.floor(v) % 2; u = (u+.5*r) % 1-.5; v = v % 1-.5; d = np.hypot(u, v*1.2); a = np.arctan2(v, u); f = d-(.24+.09*np.cos(a*6)+.05*np.cos(a*2)); k = np.clip(-f*p*.8+.5, 0, 1)*np.clip((np.abs(f+.09)-.018)*p*.8+.5, 0, 1); k = np.maximum(k, np.clip(-(d-.07)*p*.8, 0, 1)); T.im[:] = np.array(c1)*(1-k[..., None])+np.array(c2)*k[..., None]
def nicchia(T, col=(.80, .66, .50), dentro=(.20, .27, .46), acuta=False):
    W, H = T.w, T.h; b = W*.09; T.piatto([[0, 0], [W, 0], [W, H], [0, H]], col); r = W/2-b; ys = b*1.2+r*(1.25 if acuta else 1); t = np.linspace(math.pi, 0, 30); arc = np.stack([W/2+r*np.cos(t), ys-r*(1.25 if acuta else 1)*np.sin(t)**(1 if not acuta else .8)], 1); P = np.vstack([[[b, H-b*1.1]], arc, [[W-b, H-b*1.1]]]); r_, k = T.maschera(P)
    T.piatto(P, dentro); h = np.linspace(0, 1, k.shape[1])[None, :, None]; T.im[r_] = T.im[r_]*(1-k[..., None])+T.im[r_]*k[..., None]*(.55+.75*h**.8); T.linea(np.vstack([P, P[:1]]), max(2, W*.02), np.array(col)*.45); Q = np.vstack([[[b*.6, H]], arc+(arc-[W/2, ys])*(b*.35/r), [[W-b*.6, H]]]); T.linea(Q, max(1, W*.010), np.array(col)*1.2)
    for e in (0, 1): x = b*.5 if e == 0 else W-b*.5; T.linea([[x, H], [x, ys]], b*.42, np.array(col)*1.12); T.linea([[x+b*.14, H], [x+b*.14, ys]], b*.12, np.array(col)*.62); T.piatto([[x-b*.4, ys], [x+b*.4, ys], [x+b*.45, ys-b*.45], [x-b*.45, ys-b*.45]], ORO)
    T.piatto([[0, H-b*1.1], [W, H-b*1.1], [W, H], [0, H]], np.array(col)*.9); T.linea([[0, H-b*1.1], [W, H-b*1.1]], max(1, W*.012), np.array(col)*.45)
FONT = '/System/Library/Fonts/Supplemental/Luminari.ttf'
def scritta(T, s, x, y, h, col=BRUNO, a=.9):
    from PIL import Image, ImageDraw, ImageFont
    try: f = ImageFont.truetype(FONT, max(6, int(h)))
    except OSError: f = ImageFont.load_default(max(6, int(h)))
    b = f.getbbox(s); w, hh = b[2]-b[0]+4, b[3]-b[1]+4; I = Image.new('L', (w, hh), 0); ImageDraw.Draw(I).text((2-b[0], 2-b[1]), s, 255, f); k = np.asarray(I, np.float32)/255; x0, y0 = int(x-w/2), int(y-hh/2)
    if x0 < 0 or y0 < 0 or x0+w > T.w or y0+hh > T.h: return
    T.posa((slice(y0, y0+hh), slice(x0, x0+w)), k, col, a)
def affresco(im, seme=0, usura=1.0, oro=None):
    """invecchiamento: velature, abrasioni, crepe, piccole cadute d'intonaco"""
    h, w = im.shape[:2]; a = rum(h, w, w*.16, seme, 4); b = rum(h, w, 6, seme+1, 3); c = rum(h, w, w*.05, seme+2, 5); I = im*(1+.10*a+.05*b)[..., None]; g = I.mean(-1, keepdims=True); I = g+(I-g)*.80; I = (I*(1-.10*usura)+np.array([.80, .74, .63])*.10*usura)*np.array([1.03, 1.0, .93])
    k = np.clip((c-.66+.05*b)*14, 0, 1)*.75*usura; pl = np.array([.79, .73, .62])*(1+.06*b)[..., None]; I = I*(1-k[..., None])+pl*k[..., None]
    e = np.abs(rum(h, w, w*.11, seme+7, 4)); m = rum(h, w, w*.2, seme+8, 2) > .28; k = np.clip((.006-e)*200, 0, 1)*m*.5*usura; I *= (1-k)[..., None]
    if oro is not None: I = np.where((oro > .5)[..., None], im*(1+.06*b)[..., None], I)
    return np.clip(I, 0, 1)
