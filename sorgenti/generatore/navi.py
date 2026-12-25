"""Naviglio del primo Cinquecento: galea, nave (caracca), leudo/barca latina, gozzo."""
import math, random
from maglia import *

LG = (.62, .48, .36); LS = (.40, .30, .23); VE = (.93, .88, .76)
VS = (.50, .42, .31); VT = (.44, .31, .21); VG = (.46, .43, .36)      # tela serrata sul pennone: canapa cruda, all'ombra delle sue pieghe, piu' scura di una vela spiegata; tinta con la corteccia; ingrigita

def scafo(m, L, B, D, bordo, poppa=.62, prua=.0, alza=(1.2, .9), n=22, col=LG, cint=True, cinte=None):
    """x lungo la nave (prua +), y=0 galleggiamento"""
    def sez(t):
        x = -L/2+L*t
        b = B/2*(1-abs(2*t-.92)**3.2*(1 if t > .46 else (1-poppa))) if t < .985 else .04
        b = max(b*(1-(max(0, t-.6)/.4)**2.2*.96), .03) if t > .6 else b
        sh = bordo+alza[0]*max(0, (.45-t)/.45)**2+alza[1]*max(0, (t-.5)/.5)**2
        k = -D*(1-max(0, (t-.72)/.28)**2.4*1.15)*(1-.5*max(0, (.1-t)/.1)**2)
        return x, b, sh, k
    from scipy.interpolate import PchipInterpolator as PC
    ku = np.linspace(0, 1, 6); fw, fh = PC(ku, (0, .34, .66, .88, .98, .93)), PC(ku, (1, .96, .72, .38, .12, 0)); NU = 14; W_ = [float(fw(u)) for u in np.linspace(0, 1, 201)]; H_ = [(1-u)**1.35 for u in np.linspace(0, 1, 201)]
    def pt(t, u, s):       # u: 0 chiglia -> 1 bordo
        x, b, sh, k = sez(t); u = min(max(u, 0), 1); f = 1-u; y = k+(sh-k)*(1-f)**1.35; return (x, y, s*b*float(np.interp(u, np.linspace(0, 1, 201), W_)))
    def largo(x, y):       # mezza larghezza del fasciame a quota y
        t = min(max(x/L+.5, 0), 1); _, b, sh, k = sez(t); v = min(max((y-k)/(sh-k), 0), 1); return b*float(np.interp(v**(1/1.35), np.linspace(0, 1, 201), W_))
    n = int(n*1.7); us = np.linspace(0, 1, NU+1); G = [0.0]
    for j in range(NU): G.append(G[-1]+math.dist(pt(.45, us[j], 1), pt(.45, us[j+1], 1)))      # sviluppo dello scafo: i corsi di tavole seguono la fiancata
    def nor(t, u, s):
        a = np.subtract(pt(min(t+.01, 1), u, s), pt(max(t-.01, 0), u, s)); b = np.subtract(pt(t, u+.03, s), pt(t, u-.03, s)); v = np.cross(a, b)*-s; l = np.linalg.norm(v); v = v/l if l > 1e-9 else np.array([0, -1., 0]); return tuple(v if v[2]*s > -1e-6 else -v)
    gr = {(i, j, s): (pt(i/n, us[j], s), nor(i/n, us[j], s)) for i in range(n+1) for j in range(NU+1) for s in (-1, 1)}
    for i in range(n):
        t0, t1 = i/n, (i+1)/n
        for s in (-1, 1):
            for j in range(NU):
                q = [gr[i, j, s], gr[i+1, j, s], gr[i+1, j+1, s], gr[i, j+1, s]]; U = [(G[j], L*t0+s*50), (G[j], L*t1+s*50), (G[j+1], L*t1+s*50), (G[j+1], L*t0+s*50)]
                if s < 0: q, U = q[::-1], U[::-1]
                m.quad('scafo', *[p[0] for p in q], tuple(c*(.8 if j > NU*.8 else 1) for c in col), n=tuple(p[1] for p in q), uv=U)
            if cint:       # cinte in rilievo, aderenti al fasciame
                for h, al, sp in cinte or ((-.05, .15, .11), (.42, .16, .09)):
                    e = []
                    for t in (t0, t1): x, b, sh, k = sez(t); y = sh-h; z0, z1 = largo(x, y), largo(x, y-al); e.append([(x, y, s*(z0-.05)), (x, y, s*(z0+sp)), (x, y-al, s*(z1+sp)), (x, y-al, s*(z1-.05))])
                    for a in range(3): q = [e[0][a], e[1][a], e[1][a+1], e[0][a+1]]; u_ = [(a*.2+h*3, L*t0), (a*.2+h*3, L*t1), (a*.2+.2+h*3, L*t1), (a*.2+.2+h*3, L*t0)]; m.quad('scafo', *(q if s < 0 else q[::-1]), LS, uv=u_ if s < 0 else u_[::-1])
        d = .55; a, b, c, e = pt(t0, 1, -1), pt(t1, 1, -1), pt(t1, 1, 1), pt(t0, 1, 1)
        m.quad('coperta', *[(p[0], p[1]-d, p[2]*.97) for p in (e, c, b, a)], (.92, .84, .74), uv=[(p[2], p[0]) for p in (e, c, b, a)])
        for s in (-1, 1): p, q = (a, b) if s < 0 else (e, c); m.quad('scafo', p, q, (q[0], q[1]-d, q[2]*.97), (p[0], p[1]-d, p[2]*.97), LG, uv=[(0, p[0]), (0, q[0]), (d, q[0]), (d, p[0])])
    tr = [pt(0, u, 1) for u in us]+[pt(0, u, -1) for u in us[::-1]]; m.fan('scafo', tr, LS)
    largo.bordo = lambda x: sez(min(max(x/L+.5, 0), 1))[2]; return largo

def disco(m, x, y, z, s, r, col=(.30, .24, .18)):
    """bigotta: disco di legno con la faccia rivolta fuori bordo"""
    K = 9; e = [(x+r*math.cos(6.2832*i/K), y+r*math.sin(6.2832*i/K)) for i in range(K)]; m.fan('trave', [(a, b, z+s*.05) for a, b in (e if s > 0 else e[::-1])], col)
    for i in range(K): a, b = e[i], e[(i+1) % K]; m.quad('trave', (a[0], a[1], z-s*.05), (b[0], b[1], z-s*.05), (b[0], b[1], z+s*.05), (a[0], a[1], z+s*.05), col)

def sartie(m, xs, base, xm, h, k=1.0, landra=None, gris=True):
    """sartie tese dall'albero alle murate: parasartie, bigotte, corridori, landre di ferro e griselle. base(x) -> (y, z) del bordo"""
    for s in (-1, 1):
        B_ = [(x, *base(x)) for x in xs]; pu = .34*k; top = []
        for (x0, y0, z0), (x1, y1, z1) in zip(B_, B_[1:]):
            for q in ([(x0, y0, s*(z0-.1)), (x1, y1, s*(z1-.1)), (x1, y1, s*(z1+pu+.07)), (x0, y0, s*(z0+pu+.07))], [(x0, y0-.09*k, s*(z0+pu+.07)), (x1, y1-.09*k, s*(z1+pu+.07)), (x1, y1, s*(z1+pu+.07)), (x0, y0, s*(z0+pu+.07))]): m.quad('scafo', *(q[::-1] if s > 0 else q), LS, uv=[(0, x0), (0, x1), (.2, x1), (.2, x0)][::-1 if s > 0 else 1])
        for x, y, z in B_:
            zb = s*(z+pu); disco(m, x, y+.14*k, zb, s, .10*k); disco(m, x, y+.66*k, zb-s*.03, s, .10*k)
            for e in (-.05, 0, .05): cima(m, (x+e*k, y+.18*k, zb+s*.02), (x+e*k, y+.62*k, zb), .009*k)
            if landra: cima(m, (x, y, zb), (x+.05, y-landra, s*(base(x, y-landra)[1]+.03)), .022*k)
            a = (x, y+.72*k, zb-s*.03); cima(m, a, (xm, h, s*.12), .026*k); top.append(a)
        if gris:
            a, b = np.array(top[0]), np.array(top[-1]); T_ = np.array([xm, h, s*.12]); y = max(a[1], b[1])+.4
            while y < h-.9: p, q = (v+(T_-v)*(y-v[1])/(h-v[1]) for v in (a, b)); cima(m, tuple(p), tuple(q), .010*k); y += .42

def palo(m, a, b, r0, r1, col=(.6, .48, .36), mat='trave', n=7):
    a, b = np.array(a, float), np.array(b, float); d = b-a; d /= np.linalg.norm(d); u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u)
    for i in range(n):
        t0, t1 = 2*math.pi*i/n, 2*math.pi*(i+1)/n; e0, e1 = u*math.cos(t0)+v*math.sin(t0), u*math.cos(t1)+v*math.sin(t1)
        m.quad(mat, tuple(a+e1*r0), tuple(a+e0*r0), tuple(b+e0*r1), tuple(b+e1*r1), col, -1, tuple(map(tuple, (e1, e0, e0, e1))))

def cima(m, a, b, r=.022): palo(m, a, b, r, r, (.25, .21, .17), 'ferro', 3)

def serrata(m, P, r, col, seme=0, passo=.95):
    """vela raccolta sul pennone: fagotto di pieghe strozzato dalle gerle (i cavi che lo legano). P(t) = punto del pennone, r = raggio medio"""
    P = [np.array(P(i/60)) for i in range(61)]; L = [0.0]
    for p, q in zip(P, P[1:]): L.append(L[-1]+math.dist(p, q))
    T = L[-1]; n = max(3, round(T/passo)); at = lambda l: np.array([np.interp(l, L, [p[k] for p in P]) for k in range(3)]); ls = [T*(k+f)/n for k in range(n) for f in (0, .22, .5, .78)]+[T]; K = 9
    d = (P[-1]-P[0])/T; u = np.cross(d, (0, 1, 0)); u /= np.linalg.norm(u); v = np.cross(u, d); h = lambda a, b: math.sin(a*12.9898+b*78.233+seme)*43758.5453 % 1
    def anello(j):
        l = ls[j]; g = j % 4 == 0; cap = min(1, .35+min(l, T-l)/.9); c = at(l)-v*(.10 if g else .20)*r/.2; return [(c+(u*math.cos(t)*(.85+.3*h(j, k))+v*math.sin(t)*(1.0+.35*h(j, k+9)))*r*(.62 if g else 1.0+.35*(h(j//4, 3)-.5))*cap) for k, t in ((k % K, 2*math.pi*k/K) for k in range(K+1))]
    A = [anello(j) for j in range(len(ls))]
    for j in range(len(ls)-1):
        w = .82+.32*h(j//4, 5)
        for k in range(K): z = w*(.72 if k % 3 == 0 else 1.); m.quad('vela', *(tuple(x) for x in (A[j][k], A[j+1][k], A[j+1][k+1], A[j][k+1])), tuple(c*z for c in col), uv=[(k*.12, ls[j]), (k*.12, ls[j+1]), (k*.12+.12, ls[j+1]), (k*.12+.12, ls[j])])
    for j in range(4, len(ls)-1, 4):
        c = sum(A[j][:K])/K
        for k in range(0, K, 1): a, b = (c+(A[j][q]-c)*1.12 for q in (k, k+1)); cima(m, tuple(a), tuple(b), .016)

def latina(m, x, h, La, inc=.62, chiusa=True, z=.25, scotta=None, mura=None, tela=VS):
    # vela latina: il car (estremo basso dell'antenna) murato a prua, la penna alta verso poppa, la bugna tesa dalla scotta vicino al bordo
    if not chiusa: La *= 1.2
    q = .42 if chiusa else .47; c = np.array([x, h, z]); d = np.array([-math.cos(inc), math.sin(inc), 0]); a, b = c-d*La*q, c+d*La*(1-q); palo(m, a, b, .12, .055, (.42, .33, .24))
    if chiusa: serrata(m, lambda t: a+(b-a)*(.05+.90*t), .17 if La > 8 else .11, tela, La)
    else:
        N = 14; LV, HV = La, La*.62; s = np.array([a[0]-La*.70, a[1]-.25, z+1.3])
        P = lambda i, j: (lambda k, l: tuple((a+(b-a)*k)*(1-l)+s*l+np.array([0, 0, 1.9*math.sin(math.pi*l)*math.sin(math.pi*min(1, k*1.05))*1.0])))(i/N, j/N)
        for i in range(N):
            for j in range(N): m.quad('vela', P(i, j), P(i+1, j), P(i+1, j+1), P(i, j+1), VE, uv=[(a*LV/N, b*HV/N) for a, b in ((i, j), (i+1, j), (i+1, j+1), (i, j+1))])
        if scotta: cima(m, tuple(s), scotta)
        if mura: cima(m, tuple(a), mura)

def quadra(m, x, y, w, h, gonfia=0.0, chiusa=True):
    palo(m, (x, y, -w/2), (x, y, w/2), .13, .13)
    if chiusa: serrata(m, lambda t: (x, y+.30, (-.46+.92*t)*w), .24 if w > 12 else .18, VS, w)
    else:
        N = 14; LV, HV = w, h; P = lambda i, j: (x+.2+gonfia*math.sin(math.pi*(j/N)**.8)*(.35+.65*math.sin(math.pi*i/N)), y-h*j/N, -w/2*.95*(1+.06*j/N)+w*.95*(1+.06*j/N)*i/N)
        for i in range(N):
            for j in range(N): m.quad('vela', P(i, j), P(i+1, j), P(i+1, j+1), P(i, j+1), VE, uv=[(a*LV/N, b*HV/N) for a, b in ((i, j), (i+1, j), (i+1, j+1), (i, j+1))])

def galea():
    m = Maglia(); lg = scafo(m, 41, 5.4, 1.5, 1.3, .45, alza=(1.4, .5), n=26); F = telaio((0, 0, 0), (1, 0))
    m.box('trave', F, -13, 13.5, 1.15, 1.5, -3.6, 3.6, (.72, .58, .44), fondo=True)
    for s in (-1, 1): m.box('trave', F, -13, 13.5, 1.5, 2.2, s*3.45-.06, s*3.45+.06, (.62, .20, .14))
    m.box('trave', F, -13, 13, 1.5, 1.95, -.4, .4, LS)
    for i in range(24):
        x = -12+i*1.04
        for s in (-1, 1): palo(m, (x, 1.85, s*1.2), (x-.5, 2.9, s*9.2), .06, .05, (.75, .62, .48)); m.box('trave', F, x-.13, x+.13, 1.5, 1.85, *sorted((s*.5, s*3.2)), LG)
        for s in (-1, 1): m.quad('scafo', (x-.40, 2.8, s*9.0), (x-.62, 2.8, s*9.0), (x-.72, 3.05, s*10.6), (x-.42, 3.05, s*10.6), (.78, .66, .5))
    palo(m, (20, 1.6, 0), (26.5, 2.4, 0), .22, .10); m.box('trave', F, 13.5, 18, 1.4, 3.0, -2.2, 2.2, LG)
    K = 10
    for i in range(K):     # tenda di poppa
        t0, t1 = math.pi*i/K, math.pi*(i+1)/K; g = lambda x, t: (x, 2.2+1.9*math.sin(t), 2.3*math.cos(t)); m.quad('stoffa', g(-20, t0), g(-13.4, t0), g(-13.4, t1), g(-20, t1), (.72, .10, .07) if i % 2 else (.86, .74, .42))
    palo(m, (2.5, 0, 0), (2.5, 14.5, 0), .27, .14); latina(m, 2.5, 13.6, 27, .55)
    sartie(m, (-.4, .5, 1.4, 2.3), lambda x, y=None: (2.2, 3.45), 2.5, 13.6, .8, None, False)
    cima(m, (2.5, 14.2, 0), (21, 2.2, 0)); m.salva('n_galea')

def attrezzi(m, F, L, B, y, R, reti=False):
    """roba di bordo: botti, casse, cime, reti; per analogia, come tutto il naviglio"""
    for k in range(R.randint(3, 6)):
        x, z = R.uniform(-L*.18, L*.26), R.uniform(-B*.22, B*.22); t = R.random()
        if t < .45: m.tornito('trave', (x, z), [(.22, y), (.31, y+.38), (.22, y+.78), (0, y+.78)], 9, (.62, .46, .33))
        elif t < .75: m.box('legno', F, x-.4, x+.4, y, y+.5, z-.3, z+.3, (.75, .60, .45))
        else: m.tornito('ferro', (x, z), [(.42, y), (.45, y+.10), (.40, y+.2), (.16, y+.2), (.14, y+.05)], 10, (.62, .52, .36))
    if reti:
        for k in range(3): x = R.uniform(-L*.25, 0); m.tornito('vela', (x, R.uniform(-.3, .3)), [(.55, y), (.48, y+.18), (.2, y+.34), (0, y+.38)], 9, R.choice([(.42, .30, .20), (.50, .40, .26), (.30, .33, .26)]))

def timone(m, x, y0, y1, l=.9): F = telaio((x, 0, 0), (-1, 0)); m.box('trave', F, 0, l, y0, (y0+y1)*.5, -.09, .09, LS, fondo=True); m.box('trave', F, 0, l*.6, (y0+y1)*.5, y1, -.09, .09, LS)

def ancora(m, x, y, s, k=1.0):
    palo(m, (x, y, s), (x-.2*k, y-1.9*k, s*1.02), .07*k, .06*k, (.16, .14, .13), 'ferro', 5); palo(m, (x-.45*k, y-.1*k, s), (x+.45*k, y-.1*k, s), .07*k, .07*k, LS, 'scafo', 5)
    for e in (-1, 1): palo(m, (x-.2*k, y-1.9*k, s*1.02), (x-.2*k+e*.75*k, y-1.35*k, s*1.02), .07*k, .03*k, (.16, .14, .13), 'ferro', 5)

def caravella():
    m = Maglia(); lg = scafo(m, 19, 5.8, 1.9, 1.9, .66, alza=(1.5, 1.1), n=24, col=(.60, .45, .31)); F = telaio((0, 0, 0), (1, 0))
    m.box('trave', F, -9.5, -4.6, 2.2, 4.1, -2.1, 2.1, (.58, .30, .20), fondo=True)
    for s in (-1, 1):
        m.box('trave', F, -9.5, -4.6, 4.85, 4.97, s*2.1-.06, s*2.1+.06, LS, fondo=True); ancora(m, 7.4, 3.0, s*1.5, .7)
        for i in range(8): m.box('trave', F, -9.5+i*.69, -9.42+i*.69, 4.1, 4.9, s*2.1-.04, s*2.1+.04, LS)
        for k in range(3): m.box('buio', F, -8.6+k*1.4, -8.25+k*1.4, 3.0, 3.45, s*2.1-.03, s*2.1+.03)
    for x, h, r in ((2.2, 15.5, .27), (-5.6, 11.0, .17)):
        palo(m, (x, .6, 0), (x+.5, h, 0), r, r*.45)
        xt = x+.5*(h*.86-.6)/(h-.6)
        if x > 0: sartie(m, (.3, .95, 1.6, 2.25, 2.9), lambda q, y=None: (lg.bordo(q)-.12, lg(q, lg.bordo(q)-.12)) if y is None else (y, lg(q, y)), xt, h*.86, .85, .8)
        else: sartie(m, (-7.0, -6.4, -5.8, -5.2), lambda q, y=None: (4.1, 2.1), xt, h*.86, .7, None)
    latina(m, 2.6, 14.2, 19, .70); latina(m, -5.2, 10.2, 11, .72); cima(m, (2.7, 15.2, 0), (9.2, 3.2, 0)); timone(m, -9.5, -1.0, 2.6); attrezzi(m, F, 19, 5.8, 1.45, random.Random(5))
    drappo(m, lambda a, b: (2.7-a, 15.3+b, 0), 2.4, lambda a: (.05+.14*a/2.4, .6-.3*a/2.4), lambda t: (.92, .90, .84) if .3 < t < .6 else (.72, .06, .05), 18, 5); m.salva('n_caravella')

def nave(vele, nome, col=(.50, .37, .27), cas=((.55, .40, .29), (.60, .44, .32)), mezza=False):
    """nave tonda mercantile (caracca), forme dalle vedute del primo Cinquecento; dettagli per analogia"""
    m = Maglia(); lg = scafo(m, 27, 8.6, 3.0, 2.8, .72, alza=(1.6, 1.6), n=28, col=col, cinte=((-.06, .17, .14), (.55, .20, .13), (1.15, .20, .13), (1.8, .22, .12))); F = telaio((0, 0, 0), (1, 0)); timone(m, -13.5, -1.6, 3.4, 1.2); attrezzi(m, F, 27, 6, 2.27, random.Random(len(nome)))
    bo = lambda x, y=None: (lg.bordo(x)-.15, lg(x, lg.bordo(x)-.15)) if y is None else (y, lg(x, y)); FE = (.16, .14, .13)
    for s in (-1, 1):
        ancora(m, 11.4, 4.3, s*2.55); cima(m, (11.2, 4.35, s*2.5), (12.1, 3.5, s*(lg(12.1, 3.5)+.02)), .05); disco(m, 12.1, 3.5, s*lg(12.1, 3.5), s, .20, (.10, .09, .08))
        for x in np.arange(-10.2, 10.3, 1.7):       # bottazzi verticali sopra le cinte
            p = [lg.bordo(x)-.1-k*.42 for k in range(6)]
            for y0, y1 in zip(p, p[1:]): z0, z1 = lg(x, y0)+.15, lg(x, y1)+.15; q = [(x-.09, y1, s*z1), (x+.09, y1, s*z1), (x+.09, y0, s*z0), (x-.09, y0, s*z0)]; m.quad('scafo', *(q if s > 0 else q[::-1]), LS); [m.quad('scafo', *[(x+e, y0, s*z0), (x+e, y1, s*z1), (x+e, y1, s*(z1-.17)), (x+e, y0, s*(z0-.17))][::1 if e*s > 0 else -1], LS) for e in (-.09, .09)]
        for x in (-3.4, -.6, 3.6, 6.2): y = lg.bordo(x)-.82; z = lg(x, y); m.box('trave', F, x-.34, x+.34, y-.32, y+.32, *sorted((s*(z-.1), s*(z+.07))), LS); m.box('buio', F, x-.24, x+.24, y-.22, y+.22, *sorted((s*z, s*(z+.074)))); G = telaio((x, 0, s*(z+.08)), (1, 0)); m.box('trave', G, -.27, .27, y+.24, y+.30, *sorted((0, s*.50)), (.62, .18, .12))      # portelli
        for i in range(11): x = -5.1+i*1.13; y = lg.bordo(x)+.06; z = lg(x, lg.bordo(x))+.02; w = .40; C = ((.70, .10, .07), (.90, .86, .76))[i % 2]; m.fan('trave', [(x+a*w, y+b, s*(z+.10)) for a, b in (((-1, .70), (-1, .25), (-.6, -.05), (0, -.22), (.6, -.05), (1, .25), (1, .70)) if s > 0 else ((1, .70), (1, .25), (.6, -.05), (0, -.22), (-.6, -.05), (-1, .25), (-1, .70)))], C); m.box('trave', F, x-.05, x+.05, y-.1, y+.75, *sorted((s*z, s*(z+.08))), LS)      # pavesi dipinti lungo la murata
    m.box('trave', F, 2.6, 5.2, 2.2, 2.62, -1.1, 1.1, LS)
    for a in np.arange(2.75, 5.1, .30): m.box('buio', F, a, a+.16, 2.6, 2.635, -.95, .95)
    for b in np.arange(-.8, .9, .32): m.box('trave', F, 2.65, 5.15, 2.62, 2.66, b-.04, b+.04, LG)
    m.tornito('trave', (-3.2, 0), [(.42, 2.2), (.30, 2.5), (.26, 3.0), (.44, 3.1), (.44, 3.3), (0, 3.34)], 12, LG)      # argano con le aspe
    for a in (0, 1.05, 2.1): palo(m, (-3.2-1.2*math.cos(a), 3.2, -1.2*math.sin(a)), (-3.2+1.2*math.cos(a), 3.2, 1.2*math.sin(a)), .05, .05, LG)
    for t in range(12):       # schifo di bordo sui morsi
        a, b = -1.0+t*.28, -.72+t*.28; f = lambda x: .62*max(0, 1-abs((x-.68)/1.75)**2.6)
        for s in (-1, 1): q = [(a, 2.45, 2.2), (b, 2.45, 2.2), (b, 3.0, 2.2+s*f(b)), (a, 3.0, 2.2+s*f(a))]; m.quad('scafo', *(q if s > 0 else q[::-1]), (.62, .48, .34), uv=[(0, a), (0, b), (.6, b), (.6, a)][::1 if s > 0 else -1])
    m.box('trave', F, -13.6, -5.5, 3.2, 6.0, -3.0, 3.0, cas[0], fondo=True); m.box('trave', F, -13.8, -9.0, 6.0, 8.0, -2.6, 2.6, cas[1], fondo=True)
    for a0, a1, y0, y1, b in ((-13.6, -5.5, 3.2, 6.0, 3.0), (-13.8, -9.0, 6.0, 8.0, 2.6)):      # ossatura e cornici dei castelli
        for s in (-1, 1):
            for x in np.arange(a0+.05, a1, 1.0): m.box('trave', F, x-.07, x+.07, y0, y1, *sorted((s*b, s*(b+.10))), LS)
            for y in (y0+.05, (y0+y1)/2-.35, y1-.10): m.box('trave', F, a0-.06, a1+.06, y, y+.14, *sorted((s*b, s*(b+.13))), LS, fondo=True)
        for y in (y0+.05, y1-.10):
            for x in (a0-.13, a1): m.box('trave', F, x, x+.13, y, y+.14, -b-.1, b+.1, LS, fondo=True)
    m.box('trave', F, -5.52, -5.42, 3.3, 5.0, -.5, .5, (.42, .30, .22)); [m.box('trave', F, -5.4+k*.26, -5.1+k*.26, 2.25, 4.0-k*.32, 1.2, 2.2, LG) for k in range(5)]
    for z in (-1.5, -.5, .5, 1.5): m.box('trave', F, -13.98, -13.8, 6.35, 7.55, z-.36, z+.36, LS); m.box('stanza', F, -14.0, -13.9, 6.45, 7.45, z-.28, z+.28, (.14, .25, 1.0))      # finestre di poppa
    m.box('trave', F, -14.7, -13.6, 5.86, 6.0, -2.5, 2.5, LS, fondo=True)
    for z in np.arange(-2.4, 2.5, .4): m.box('trave', F, -14.68, -14.60, 6.0, 6.7, z-.04, z+.04, LG)
    m.box('trave', F, -14.72, -14.56, 6.7, 6.78, -2.5, 2.5, LS, fondo=True); palo(m, (-13.9, 8.0, 0), (-14.5, 9.3, 0), .06, .05, FE, 'ferro', 5); m.tornito('doratura', (-14.5, 0), [(.10, 9.3), (.26, 9.45), (.30, 9.95), (.12, 10.2), (0, 10.45)], 8)
    for (a0, a1, y, b) in ((-13.6, -5.5, 6.0, 3.0), (-13.8, -9, 8.0, 2.6), (8.0, 12.5, 6.6, 2.25)):
        for s in (-1, 1):
            m.box('trave', F, a0, a1, y+.75, y+.87, s*b-.07, s*b+.07, LS, fondo=True)
            for i in range(int((a1-a0)/.7)+1): m.box('trave', F, a0+i*.7, a0+i*.7+.09, y, y+.8, s*b-.05, s*b+.05, LS)
    P = [(8.0, -2.4), (12.5, -2.1), (15.4, 0), (12.5, 2.1), (8.0, 2.4)]
    for i in range(5):
        a, b = P[i], P[(i+1) % 5]; m.quad('scafo', (a[0], 4.0, a[1]*.8), (b[0], 4.0, b[1]*.8), (b[0], 6.6, b[1]), (a[0], 6.6, a[1]), cas[0]); L_ = math.dist(a, b); d = ((b[0]-a[0])/L_, (b[1]-a[1])/L_); G = telaio((a[0], 0, a[1]), d); o = (d[1], -d[0])
        for y, w in ((4.2, .82), (5.2, .91), (6.5, 1.0)): p, q = (a[0]+o[0]*.08, y, a[1]*w+o[1]*.08), (b[0]+o[0]*.08, y, b[1]*w+o[1]*.08); palo(m, p, q, .09, .09, LS, n=5)
        for k in range(int(L_/.9)+1): x, z = a[0]+d[0]*k*.9, a[1]+d[1]*k*.9; palo(m, (x, 4.0, z*.8), (x, 6.6, z), .07, .07, LS, n=5)
    m.fan('trave', [(p[0], 6.5, p[1]) for p in P], LG)
    for i in range(5):
        for s in (-1, 1): m.box('trave', F, -12.5+i*1.4, -11.9+i*1.4, 4.3, 5.1, *sorted((s*3.0, s*3.07)), LS); m.box('buio', F, -12.4+i*1.4, -12.0+i*1.4, 4.4, 5.0, s*3.0-.085, s*3.0+.085)
    for x, h, r in ((1.0, 25, .42), (9.6, 17.5, .27), (-9.6, 15.5, .22)):
        palo(m, (x, 1, 0), (x, h, 0), r, r*.45, n=10); hs = h*.775
        for y in np.arange(4 if x == 1 else 8.8, h*.7, 1.5): R_ = r*(1-.55*(y-1)/(h-1))+.025; m.tornito('ferro', (x, 0), [(R_, y), (R_, y+.16)], 10, (.40, .33, .24))      # trincature di cima
        if x > -5:
            g = 1.1 if x < 5 else .85; m.tornito('trave', (x, 0), [(.35, h*.76), (g*.95, h*.80), (g, h*.845), (g*.92, h*.845), (g*.86, h*.80)], 14, LG); [m.tornito('trave', (x, 0), [(g*w, h*q), (g*w+.05, h*q), (g*w+.05, h*q+.09), (g*w, h*q+.09)], 14, LS) for w, q in ((.95, .80), (1.0, .84))]
    sartie(m, tuple(-1.9+k*.52 for k in range(8)), bo, 1.0, 25*.775, 1.15, 1.25)
    sartie(m, tuple(8.15+k*.55 for k in range(5)), lambda x, y=None: (6.35, 2.4-.0667*(x-8)), 9.6, 17.5*.775, .9)
    sartie(m, tuple(-11.4+k*.55 for k in range(5)), lambda x, y=None: (7.9, 2.6), -9.6, 15.5*.775, .8)
    palo(m, (13, 5.8, 0), (21.5, 10.5, 0), .25, .12); [cima(m, a, b, .045) for a, b in (((9.6, 17, 0), (21, 10.4, 0)), ((1, 24, 0), (12.6, 6.8, 0)), ((1, 19, 0), (9.0, 6.7, 0)), ((-9.6, 15, 0), (1, 12, 0)))]; [cima(m, (18.5, 8.9, 0), (13.2, 3.2, s*lg(13.2, 3.2)), .03) for s in (-1, 1)]
    ym = 17.5 if vele else 16.5; quadra(m, 1.45, ym, 15.5, 12, 3.2, not vele); quadra(m, 10.0, 13.0, 9.5, 6.5, 1.1 if mezza else 1.9, not (vele or mezza)); latina(m, -9.6, 12.5, 12, .72, not vele)
    for s in (-1, 1):       # mantigli e bracci dei pennoni
        cima(m, (1.45, ym, s*7.6), (1.0, 22.6, 0), .022); cima(m, (1.45, ym, s*3.8), (1.0, 22.6, 0), .018); cima(m, (1.45, ym, s*7.6), (-9.2, 8.8, s*2.5), .022); cima(m, (10, 13, s*4.6), (9.6, 16.6, 0), .02); cima(m, (10, 13, s*4.6), (1.2, 12.4, s*.3), .02)
    for x, h in ((1.0, 25), (9.6, 17.5)):
        drappo(m, lambda a, b: (x-a, h+b, 0), 3.8, lambda a: (.05+.20*a/3.8, .85-.42*a/3.8), lambda t: (.92, .90, .84) if .3 < t < .6 else (.72, .06, .05), 26, 6)
    m.salva(nome)

def leudo(aperta, nome, col=(.56, .42, .30), seme=1, reti=False, ormeggio=(2.35, .07), tela=VS):
    # all'ormeggio l'antenna si ammaina quasi in coperta, con la vela serrata: ormeggio = (quota, inclinazione)
    m = Maglia(); lg = scafo(m, 12.5, 3.7, 1.0, 1.0, .5, alza=(.5, .7), n=18, col=col); FF = telaio((0, 0, 0), (1, 0)); timone(m, -6.2, -.5, 1.5, .6); attrezzi(m, FF, 12.5, 3.2, .48, random.Random(seme), reti); palo(m, (1.0, 0, 0), (1.9, 8.6, 0), .16, .08); latina(m, 1.8, 8.0, 14, .72, False, scotta=(-5.7, 1.35, .7), mura=(6.0, 1.45, 0)) if aperta else (latina(m, 1.45, ormeggio[0], 13, ormeggio[1], tela=tela), cima(m, (1.45, ormeggio[0]+.1, .25), (1.85, 8.1, .05), .03), cima(m, (1.5, ormeggio[0]+.1, .2), (1.86, 8.2, 0), .02)); palo(m, (5.8, 1.6, 0), (8.6, 2.4, 0), .1, .05)
    sartie(m, (-.6, 0, .6), lambda x, y=None: (lg.bordo(x)-.05, lg(x, lg.bordo(x)-.05)-.12) if y is None else (y, lg(x, y)), 1.88, 8.3, .55, .4, False)
    cima(m, (1.9, 8.4, 0), (8.4, 2.3, 0)); m.salva(nome)

def gozzo(nome='n_gozzo', col=(.60, .47, .34), reti=False, vela=False):
    m = Maglia(); scafo(m, 6.0, 1.9, .45, .55, .1, alza=(.25, .35), n=14, col=col, cint=vela); F = telaio((0, 0, 0), (1, 0))
    for x in (-1.5, 0, 1.4): m.box('trave', F, x-.14, x+.14, .34, .40, -.8, .8, LG, fondo=True)
    for s in (-1, 1): palo(m, (-1.8, .5, s*.35), (1.9, .55, s*.45), .035, .03, (.75, .62, .48))
    if reti: attrezzi(m, F, 6.0, 1.2, .08, random.Random(9), True)
    if vela: palo(m, (.6, 0, 0), (.9, 4.2, 0), .07, .04); latina(m, .9, 3.9, 6, .74, z=.1, scotta=(-2.6, .75, .3), mura=(2.8, .75, 0))
    m.salva(nome)

if __name__ == '__main__': galea(); nave(False, 'n_nave'); nave(True, 'n_nave_vele'); leudo(False, 'n_leudo'); leudo(True, 'n_leudo_vele'); gozzo(); nave(False, 'n_nave_b', (.30, .23, .18), ((.62, .27, .17), (.66, .52, .34)), True); caravella(); leudo(False, 'n_leudo_b', (.34, .27, .21), 2, ormeggio=(4.6, .30), tela=VT); leudo(False, 'n_leudo_c', (.66, .50, .34), 3, True, (2.2, .12), VG); gozzo('n_gozzo_b', (.40, .32, .25), True); gozzo('n_gozzo_c', (.62, .34, .22), False, True)
