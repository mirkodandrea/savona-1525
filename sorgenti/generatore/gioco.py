"""Il gioco: tavoli con carte, dadi e monete, come se i giocatori si fossero appena alzati. Abate (circa 1570) ricorda che al Brandale si giocava a carte e a dadi
e che alla Maddalena i nobili avevano una loggia per giocare e una per conversare. Mobili e oggetti sono ipotesi; le carte (semi italiani, primo Cinquecento) sono disegnate da Codex: web/tex/carte_diff."""
import math, random
from maglia import Maglia
BRANDALE, MADDALENA = Maglia(), Maglia()      # modelli a parte: dentro quello delle chiese, largo un chilometro, i vertici si arrotondano a 7 cm e le scranne si sbriciolano
OSSO, NOCE = (.95, .90, .76), (.40, .29, .21); VUOTI = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, 1), (-1, 1), (1, -1)], 5: [(-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)], 6: [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)]}

def _gira(F, a, b, t):
    c, s = math.cos(t), math.sin(t); return lambda u, y, v: F(a+u*c-v*s, y, b+u*s+v*c)

def carta(m, F, a, y, b, t, k, w=.072, h=.108):
    """una carta posata: k 0-11 figure, 12-15 dorsi"""
    G = _gira(F, a, b, t); P = [G(-w/2, y, h/2), G(w/2, y, h/2), G(w/2, y, -h/2), G(-w/2, y, -h/2)]; u = [P[1][i]-P[0][i] for i in range(3)]; v = [P[3][i]-P[0][i] for i in range(3)]
    if u[2]*v[0]-u[0]*v[2] < 0: P = [P[1], P[0], P[3], P[2]]
    m.quadro(f'carta{k}', *P, [(0., 1., 0.)]*4, (1.25, 1.25, 1.25), .9)

def dado(m, F, a, y, b, t, n, l=.017):
    G = _gira(F, a, b, t); m.box('cera', G, -l/2, l/2, y, y+l, -l/2, l/2, OSSO, .9)
    for i, j in VUOTI[n]: m.box('buio', G, i*l*.27-.0017, i*l*.27+.0017, y+l, y+l+.0004, j*l*.27-.0017, j*l*.27+.0017, (1, 1, 1), .9)
    for i, j in VUOTI[7-n if n > 3 else n+2]: m.box('buio', G, i*l*.27-.0017, i*l*.27+.0017, y+l/2+j*l*.27-.0017, y+l/2+j*l*.27+.0017, l/2, l/2+.0004, (1, 1, 1), .9)

def monete(m, F, a, y, b, n, R, sparse=.05):
    for _ in range(n):
        p = F(a+R.gauss(0, sparse), 0, b+R.gauss(0, sparse)); r = R.uniform(.010, .015); q = y+R.choice((0, 0, .002)); c = R.choice([(.95, .78, .36), (.80, .79, .74), (.62, .44, .28)]); m.tornito('ferro', (p[0], p[2]), [(r, q), (r, q+.0022), (0, q+.0024)], 10, c, .9)

def coppa(m, F, a, y, b, h=.10, col=(.72, .70, .66), vino=True):
    p = F(a, 0, b); c = (p[0], p[2]); m.tornito('ferro', c, [(h*.34, y), (h*.32, y+.005), (h*.09, y+h*.12), (h*.08, y+h*.42), (h*.30, y+h*.55), (h*.38, y+h*.78), (h*.40, y+h), (h*.37, y+h), (h*.34, y+h*.78)], 14, col, .9)
    if vino: m.tornito('buio', c, [(h*.35, y+h*.80), (0, y+h*.80)], 12, (6., 1.2, 1.4), .9)

def brocca(m, F, a, y, b, h=.24, col=(.62, .36, .24)):
    p = F(a, 0, b); r = h*.30; m.tornito('coccio', (p[0], p[2]), [(r*.6, y), (r*.95, y+h*.2), (r, y+h*.42), (r*.72, y+h*.68), (r*.46, y+h*.82), (r*.50, y+h), (r*.42, y+h), (r*.36, y+h*.84)], 14, col, .9)
    for i in range(6):
        t0, t1 = math.pi*i/6, math.pi*(i+1)/6; f = lambda t: (a+r*.48+math.sin(t)*r*.62, y+h*(.55+.17*(1-math.cos(t))), b)
        A, B = f(t0), f(t1); d = .009; m.quad('coccio', F(A[0], A[1], b-d), F(B[0], B[1], b-d), F(B[0], B[1], b+d), F(A[0], A[1], b+d), col, .9); m.quad('coccio', F(A[0], A[1], b+d), F(B[0], B[1], b+d), F(B[0], B[1], b-d), F(A[0], A[1], b-d), col, .9)

def candeliere(m, F, a, y, b):
    p = F(a, 0, b); c = (p[0], p[2]); m.tornito('ferro', c, [(.062, y), (.060, y+.010), (.018, y+.022), (.012, y+.05), (.020, y+.07), (.011, y+.09), (.014, y+.15), (.030, y+.155), (.030, y+.162), (.013, y+.165), (.013, y+.18)], 14, (.86, .66, .32), .9); m.tornito('cera', c, [(.0105, y+.165), (.0100, y+.27), (.004, y+.274), (0, y+.274)], 10, (.98, .92, .76), .9)

def sgabello(m, F, a, y, b, t, R, h=.46):
    G = _gira(F, a, b, t); c = tuple(x*R.uniform(.85, 1.15) for x in NOCE); m.box('legno', G, -.20, .20, y+h-.035, y+h, -.15, .15, c, .7, True); m.box('legno', G, -.13, .13, y+h*.38, y+h*.38+.035, -.012, .012, c, .6, True)
    for s in (-1, 1): m.box('legno', G, s*.14-.014, s*.14+.014, y, y+h-.03, -.13, .13, c, .6)

def _bez(P, n):
    return [tuple(sum(k*p[i] for k, p in zip(((1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3), P)) for i in (0, 1)) for t in (j/n for j in range(n+1))]

def _stecca(m, G, y, Q, v, larga, spessa, c, ao=.75, lungo=False):
    """asta curva a spigoli smussati. Q: punti (u, quota); v: posto in profondita'; spessa(t): spessore nel piano della curva. lungo = la curva corre in profondita' e v sta di fianco"""
    P = (lambda q, d: G(d, y+q[1], q[0])) if lungo else (lambda q, d: G(q[0], y+q[1], d)); n = len(Q)-1; A = []
    for i, q in enumerate(Q):
        a, b = Q[max(0, i-1)], Q[min(n, i+1)]; l = math.hypot(b[0]-a[0], b[1]-a[1]); nx, ny = -(b[1]-a[1])/l, (b[0]-a[0])/l; h, w = spessa(i/n)/2, larga/2; s = min(h, w)*.38
        A.append([((q[0]+nx*e, q[1]+ny*e), v+d, (nx, ny)) for e, d in ((h, -w+s), (h, w-s), (h-s, w), (-h+s, w), (-h, w-s), (-h, -w+s), (-h+s, -w), (h-s, -w))])
    N = [(1, 0), (.7, .7), (0, 1), (-.7, .7), (-1, 0), (-.7, -.7), (0, -1), (.7, -.7)]
    def faccia(X, nl):      # nl: normali locali (nel piano, di fianco) punto per punto
        W = [P(x[0], x[1]) for x in X]; K = []
        for x, w_, (e, f) in zip(X, W, nl): z = P((x[0][0]+x[2][0]*e, x[0][1]+x[2][1]*e), x[1]+f); K.append(tuple(z[i]-w_[i] for i in range(3)))
        u, z = [W[1][i]-W[0][i] for i in range(3)], [W[2][i]-W[0][i] for i in range(3)]; g = (u[1]*z[2]-u[2]*z[1], u[2]*z[0]-u[0]*z[2], u[0]*z[1]-u[1]*z[0])
        if sum(a*b for a, b in zip(g, K[0])) < 0: W, K = W[::-1], K[::-1]
        m.quad('legno', *W, c, ao, K)
    for X, Y in zip(A, A[1:]):
        for k in range(8): j = (k+1) % 8; faccia([X[k], X[j], Y[j], Y[k]], [N[k]]*4)
    for X, o in ((A[0], Q[1]), (A[-1], Q[-2])):      # le due teste
        W = [P(x[0], x[1]) for x in X]; g = P(((X[0][0][0]+X[4][0][0])/2, (X[0][0][1]+X[4][0][1])/2), v); d = [a-b for a, b in zip(g, P(o, v))]; u, z = [W[1][i]-W[0][i] for i in range(3)], [W[3][i]-W[0][i] for i in range(3)]
        if sum(a*b for a, b in zip((u[1]*z[2]-u[2]*z[1], u[2]*z[0]-u[0]*z[2], u[0]*z[1]-u[1]*z[0]), d)) < 0: W = W[::-1]
        for k in range(1, 7): m.tri('legno', W[0], W[k], W[k+1], c, ao)

def sedia(m, F, a, y, b, t, R):
    """scranna pieghevole di noce, a stecche curve incrociate (la «savonarola»): misure e forma dalle sedie del Metropolitan (1975.1.1984: alta 98 cm, larga 64, profonda 55) e del Victoria and Albert (7191-1860)"""
    G = _gira(F, a, b, t); tinta = lambda k: (lambda f: tuple(x*f for x in k))(R.uniform(.9, 1.1)); c = tinta(NOCE); n = 6; passo = .073; PELLE = (.30, .10, .07)
    giu, su = _bez([(.265, .035), (.285, .24), (.13, .30), (0, .375)], 6), _bez([(0, .375), (-.13, .45), (-.295, .47), (-.285, .715)], 7); Q = giu+su[1:]
    for i in range(n):
        for s in (-1, 1): _stecca(m, G, y, [(s*u, h) for u, h in Q], -.20+passo*i+(passo/2 if s > 0 else 0), .027, lambda t: .026+.014*math.exp(-((t-.46)/.16)**2), tinta(c))
    for s in (-1, 1):
        _stecca(m, G, y, [(-.262, .020), (-.235, .030), (-.12, .024), (.0, .022), (.12, .024), (.235, .030), (.262, .020)], s*.265, .046, lambda t: .040, c, .6, True)      # i pattini a terra
        _stecca(m, G, y, [(-.292, .690), (-.300, .712), (-.285, .734), (-.245, .738), (-.12, .728), (.05, .726), (.215, .732)], s*.285, .056, lambda t: .030, c, .85, True)      # i braccioli, col ricciolo davanti
    for k in range(5): z = -.165+.082*k; m.box('legno', G, -.178, .178, y+.452, y+.466, z-.034, z+.034, tinta(c), .7, True)
    # il cuscino di cuoio, gonfio al centro
    lato = lambda t: math.copysign(abs(t)**.72, t); K = 10
    for v_ in (1, -1):
        X = [[(.195*lato(-1+2*i/K), .492+v_*.030*(max(0, 1-abs(-1+2*i/K)**4)*max(0, 1-abs(-1+2*j/K)**4))**.45, .185*lato(-1+2*j/K)+.0) for i in range(K+1)] for j in range(K+1)]
        for A, B in zip(X, X[1:]):
            for i in range(K):
                W = [G(p[0], y+p[1], p[2]) for p in (A[i], A[i+1], B[i+1], B[i])]; u, z = [W[2][k]-W[0][k] for k in range(3)], [W[3][k]-W[1][k] for k in range(3)]
                if (u[2]*z[0]-u[0]*z[2])*v_ < 0: W = W[::-1]
                m.quad('stoffa', *W, PELLE, .85)
    # lo schienale: una tavola sagomata, ad arco sotto e col colmo sopra, e la fascia di cuoio
    M_ = 16; sopra = lambda x: .905+.062*math.exp(-(x/.115)**2)+.020*math.exp(-((abs(x)-.235)/.035)**2); sotto = lambda x: .800+.030*math.cos(x/.30*math.pi/2); curva = lambda x: .222+.022*(1-(x/.30)**2)
    X = [-.30+.60*i/M_ for i in range(M_+1)]
    def due(q, nn, co, mat='legno'):
        W = [G(p[0], y+p[1], p[2]) for p in q]; o = G(q[0][0]+nn[0], y+q[0][1]+nn[1], q[0][2]+nn[2]); d = [i-j for i, j in zip(o, W[0])]; u, z = [W[1][i]-W[0][i] for i in range(3)], [W[2][i]-W[0][i] for i in range(3)]
        if sum(i*j for i, j in zip((u[1]*z[2]-u[2]*z[1], u[2]*z[0]-u[0]*z[2], u[0]*z[1]-u[1]*z[0]), d)) < 0: W = W[::-1]
        m.quad(mat, *W, co, .85)
    for p, q in zip(X, X[1:]):
        for d, s in ((-.011, -1), (.011, 1)): due([(p, sotto(p), curva(p)+d), (q, sotto(q), curva(q)+d), (q, sopra(q), curva(q)+d), (p, sopra(p), curva(p)+d)], (0, 0, s), c)
        for f, s in ((sotto, -1), (sopra, 1)): due([(p, f(p), curva(p)-.011), (q, f(q), curva(q)-.011), (q, f(q), curva(q)+.011), (p, f(p), curva(p)+.011)], (0, s, 0), c)
        if abs(p+q)/2 < .235: due([(p, sotto(p)+.022, curva(p)-.0135), (q, sotto(q)+.022, curva(q)-.0135), (q, .888, curva(q)-.0135), (p, .888, curva(p)-.0135)], (0, 0, -1), PELLE, 'stoffa')
    for s in (-1, 1): due([(s*.30, sotto(.3), .211), (s*.30, sotto(.3), .233), (s*.30, sopra(.3), .233), (s*.30, sopra(.3), .211)], (s, 0, 0), c); _stecca(m, G, y, [(s*.285, .735), (s*.286, .78), (s*.287, .84), (s*.287, .90)], .205, .024, lambda t: .030, c)      # i montanti

def tavolo(m, F, y, w=1.5, d=.86, ricco=True, seme=1):
    """F: riferimento centrato sul tavolo. ricco = tappeto verde, coppe di peltro, candeliere, scranne; altrimenti tavola nuda e sgabelli"""
    R = random.Random(seme); h = .76; c = tuple(x*1.05 for x in NOCE) if ricco else (.58, .46, .35)
    for i in range(4): m.box('legno', F, -w/2, w/2, y+h-.04, y+h, -d/2+d*i/4+.002, -d/2+d*(i+1)/4-.002, tuple(x*R.uniform(.88, 1.1) for x in c), .8, True)
    for s in (-1, 1): m.box('legno', F, s*(w/2-.22)-.03, s*(w/2-.22)+.03, y, y+h-.04, -d*.30, d*.30, c, .6); m.box('legno', F, s*(w/2-.22)-.045, s*(w/2-.22)+.045, y, y+.06, -d*.42, d*.42, c, .6, True)
    m.box('legno', F, -w/2+.2, w/2-.2, y+.24, y+.29, -.02, .02, c, .6, True); t = y+h+.0005
    if ricco:
        V = (.115, .235, .135); t += .012; m.box('stoffa', F, -w/2-.006, w/2+.006, y+h-.002, t, -d/2-.006, d/2+.006, V, .9)
        def cade(P, Q, n):      # il lembo del tappeto, con le pieghe
            k = 26; X = []
            for i in range(k+1):
                u = i/k; o = .012+.016*(.5+.5*math.sin(u*math.pi*2*n+seme)); l = .20+.012*math.sin(u*9+seme); a, b = P[0]+(Q[0]-P[0])*u, P[1]+(Q[1]-P[1])*u; nx, nb = (Q[1]-P[1]), -(Q[0]-P[0]); q = math.hypot(nx, nb); nx, nb = nx/q, nb/q
                if nx*(P[0]+Q[0])+nb*(P[1]+Q[1]) < 0: nx, nb = -nx, -nb
                X.append((F(a+nx*.006, t, b+nb*.006), F(a+nx*o*.6, t-l*.5, b+nb*o*.6), F(a+nx*o, t-l, b+nb*o)))
            for A, B in zip(X, X[1:]):
                for j in (0, 1): m.quad('stoffa', A[j], B[j], B[j+1], A[j+1], V, .8); m.quad('stoffa', A[j+1], B[j+1], B[j], A[j], tuple(x*.7 for x in V), .6)
        a, b = w/2, d/2; cade((-a, b), (a, b), 7); cade((a, -b), (-a, -b), 7); cade((a, b), (a, -b), 4); cade((-a, -b), (-a, b), 4)
    # quattro mani lasciate a meta': carte scoperte, a ventaglio e coperte; il mazzo; i dadi; le poste
    F_ = list(range(12)); R.shuffle(F_); n = iter(F_+F_+F_); z = [t]
    def posa(a, b, g, k): z[0] += .00045; carta(m, F, a, z[0], b, g, k)
    for a, b, g in ((-w*.30, .02, math.pi/2), (.02, d*.30, .1), (w*.31, -.03, -math.pi/2+.1), (-.06, -d*.30, math.pi)):
        k = R.choice((3, 4)); aperte = R.random() < .7
        for i in range(k): q = (i-(k-1)/2); posa(a+q*.047*math.cos(g)+R.gauss(0, .004), b+q*.047*math.sin(g)+R.gauss(0, .004), g+q*.17+R.gauss(0, .04), next(n) if aperte else 12+i % 4)
    for i in range(4): posa(-.05+.052*i, .015*math.sin(i*2.), R.uniform(-.5, .5), next(n))
    m.box('stoffa', _gira(F, .27, .10, .35), -.034, .034, t, t+.013, -.059, .059, (.86, .80, .66), .9); carta(m, F, .27, t+.0136, .10, .35, 12)
    for a, b, g, k in ((-.22, .17, .4, 5), (-.185, .20, 1.1, 3), (-.25, .205, .8, 6)): dado(m, F, a, t, b, g, k)
    monete(m, F, .13, t, -.17, 9, R, .028); monete(m, F, -.28, t, -.14, 5, R, .02); monete(m, F, .46, t, .16, 6, R, .022); monete(m, F, -.50, t, .19, 4, R, .02)
    m.tornito('legno', (F(-.36, 0, .27)[0], F(-.36, 0, .27)[2]), [(.030, t), (.032, t+.004), (.027, t+.04), (.034, t+.085), (.030, t+.085), (.024, t+.04), (0, t+.012)], 14, (.62, .38, .22), .9)      # il bossolo dei dadi
    if ricco: coppa(m, F, -.60, t, -.24); coppa(m, F, .58, t, -.29, .095); coppa(m, F, .34, t, .32, .10, (.86, .68, .34)); candeliere(m, F, .62, t, .30); brocca(m, F, .03, t, -.36, .23, (.86, .84, .74))
    else: brocca(m, F, .56, t, .26); [brocca(m, F, a, t, b, .10, (.66, .40, .27)) for a, b in ((-.56, -.24), (.44, -.28))]
    sede = sedia if ricco else sgabello
    for a, b, g in ((-w/2-.42, .06, -math.pi/2+.12), (w/2+.46, -.05, math.pi/2-.25)): (sede if ricco else sgabello)(m, F, a, y, b, -g if ricco else g, R)
    for a, b, g in ((-.36, d/2+.36, .12), (.40, d/2+.52, -.45), (-.30, -d/2-.44, math.pi+.3), (.42, -d/2-.34, math.pi-.1)): sede(m, F, a, y, b, g, R)

def conversazione(m, F, y, seme=2):
    """scranne in cerchio, una panca a spalliera e un tavolino col vino: la loggia dove si parla"""
    R = random.Random(seme); c = NOCE
    for a, b, g in ((-1.15, .75, .5), (-1.25, -.55, 2.3), (.05, 1.25, -.1), (1.2, .55, -.9), (.95, -.75, -2.2)): sedia(m, F, a, y, b, g, R)
    m.tornito('legno', (F(0, 0, .1)[0], F(0, 0, .1)[2]), [(.20, y), (.20, y+.03), (.045, y+.06), (.04, y+.30), (.06, y+.36), (.045, y+.42), (.05, y+.60), (.30, y+.62), (.31, y+.65), (0, y+.65)], 18, c, .8)
    brocca(m, F, .08, y+.65, .16, .24, (.86, .84, .74)); [coppa(m, F, a, y+.65, b) for a, b in ((-.13, .20), (-.02, -.06), (.18, .0))]
