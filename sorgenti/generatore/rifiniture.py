"""Rifiniture esterne della cattedrale: tetti in lastre d'ardesia irregolari, colmi, archetti pensili, cornici, conci sporgenti, buche pontaie,
capochiave, doccioni. Forme per analogia con il romanico ligure (ipotesi): le fonti descrivono solo le fasce bianche e nere."""
import math, random
import numpy as np
MA, FE, LA = (.93, .91, .86), (.22, .18, .15), (.86, .86, .88)

def blocco(m, mat, O, ex, ey, ez, col=MA, ao=-1.0, fondo=True):
    """parallelepipedo: spigolo O e tre vettori; facce con normale verso l'esterno"""
    O, ex, ey, ez = (np.asarray(v, float) for v in (O, ex, ey, ez)); c = O+(ex+ey+ez)/2
    for a, b, d in ((ex, ey, ez), (ey, ez, ex), (ez, ex, ey)):
        for o in (O, O+d):
            q = [o, o+a, o+a+b, o+b]; n = np.cross(a, b)
            if n@(o+(a+b)/2-c) < 0: q = q[::-1]
            m.quad(mat, *[tuple(p) for p in q], col, ao)

def falda(m, A, B, D, C, seme=0, sporge=.0, sag=.09, passo=.8, smosse=.16, gronda=True):
    """falda di tetto: A-B gronda, D-C colmo (D sopra A, C sopra B). Superficie ondulata, gronda di lastre disuguali, lastre smosse"""
    g = random.Random(seme); A, B, C, D = (np.asarray(p, float) for p in (A, B, C, D)); L = max(np.linalg.norm(B-A), np.linalg.norm(C-D)); H = np.linalg.norm((D+C)/2-(A+B)/2); nu, nv = max(1, round(L/passo)), max(2, round(H/.6)); f = [g.uniform(0, 6.28) for _ in range(5)]
    N0 = np.cross(B-A, (D+C)/2-A); N0 = N0/np.linalg.norm(N0); N0 = N0 if N0[1] > 0 else -N0; lungo = L > 6
    def p(s, t):
        q = (A+(B-A)*s)*(1-t)+(D+(C-D)*s)*t; x, z = q[0], q[2]; bordo = min(1, 6*s*(1-s)) if lungo else 4*s*(1-s)*.5; o = .024*(math.sin(x*1.25+z*.8+f[0])+math.sin(z*1.7-x*.9+f[1])+.7*math.sin(x*2.9+z*2.3+f[2]))
        return q+np.array([0, (o*min(1, 8*(1-t)+.25)-sag*4*s*(1-s)*t*(.6+.4*math.sin(s*9+f[3])))*bordo, 0])
    def nn(s, t):
        e = .01; a = p(min(s+e, 1), t)-p(max(s-e, 0), t); b = p(s, min(t+e, .995))-p(s, max(t-e, 0)); n = np.cross(a, b); l = np.linalg.norm(n); n = n/l if l > 1e-9 else N0; return tuple(n if n[1] > 0 else -n)
    P = [[(tuple(p(i/nu, j/nv)), nn(i/nu, j/nv)) for j in range(nv+1)] for i in range(nu+1)]
    for i in range(nu):
        for j in range(nv): q = [P[i][j], P[i+1][j], P[i+1][j+1], P[i][j+1]]; m.quad('tetto', *[v[0] for v in q], (1, 1, 1), n=tuple(v[1] for v in q))
    def lastra(s, t, w, l, alza, gira, sp, col):
        o = p(s, t); u = p(min(s+.004, 1), t)-p(max(s-.004, 0), t); u = u/max(np.linalg.norm(u), 1e-9); v = p(s, min(t+.03, 1))-p(s, max(t-.03, 0)); v = v/max(np.linalg.norm(v), 1e-9); n = np.cross(u, v); n = n/np.linalg.norm(n); n = n if n[1] > 0 else -n; ca, sa = math.cos(gira), math.sin(gira); u, v = u*ca+v*sa, v*ca-u*sa
        blocco(m, 'tetto', o-u*w/2+n*(alza-sp*.5), u*w, v*l-n*alza*.75, n*sp, col)
    if gronda:       # due file di lastre in gronda, larghe e sporgenti in modo diverso
        for fila, (t0, dy) in enumerate(((0, .012), (.0, .052))):
            x = 0; W_ = np.linalg.norm(B-A)
            while x < W_-.08:
                w = min(g.uniform(.30, .62), W_-x); k = g.uniform(.72, 1.05); s = (x+w/2)/W_; o = p(s, 0); u = (B-A)/W_; v = (p(s, .2)-o); v = v/np.linalg.norm(v); n = np.cross(u, v); n = n if n[1] > 0 else -n; av = g.uniform(.05, .13)-fila*.03
                blocco(m, 'tetto', o-u*w/2+u*.008-v*av+n*(dy+g.uniform(-.006, .012)), u*(w-.016), v*(.42+av)+n*g.uniform(-.02, .01), n*.032, (k, k, k*1.01)); x += w
    for _ in range(int(L*H*smosse)):
        s, t = g.uniform(.02, .98), g.uniform(.06, .93)
        if np.linalg.norm(p(min(s+.01, 1), t)-p(max(s-.01, 0), t))*50 < 1.2: continue
        k = g.uniform(.62, 1.12); lastra(s, t, g.uniform(.28, .55), g.uniform(.35, .6), g.uniform(.022, .055), g.gauss(0, .07), .025, (k, k, k*1.02))
    return p

def colmo(m, P, Q, r=.17, seme=0, cedi=0.0):
    """colmo o displuvio: coppi di pietra accostati, uno diverso dall'altro"""
    g = random.Random(seme); P, Q = np.asarray(P, float), np.asarray(Q, float); L = np.linalg.norm(Q-P); u = (Q-P)/L; s = np.cross(u, (0, 1, 0)); s /= np.linalg.norm(s); n = np.cross(s, u); n = n if n[1] > 0 else -n; k = max(1, round(L/.52))
    for i in range(k):
        t0, t1 = i/k, (i+1.12)/k; h = [np.array([0, -cedi*4*t*(1-min(t, 1)), 0]) for t in (t0, t1)]; a = P+(Q-P)*t0+h[0]+s*g.gauss(0, .012); b = P+(Q-P)*min(t1, 1)+h[1]+s*g.gauss(0, .012); q = r*g.uniform(.9, 1.1); c = g.uniform(.72, 1.05); E = 6; al = .02+g.uniform(0, .02)
        for e in range(E):
            w0, w1 = math.pi*e/E, math.pi*(e+1)/E; R = lambda w: s*q*math.cos(w)+n*(q*.62*math.sin(w)); na, nb = (tuple((s*math.cos(w)*.62+n*math.sin(w))) for w in (w0, w1))
            m.quad('tetto', tuple(a+R(w0)+n*al), tuple(b+R(w0)), tuple(b+R(w1)), tuple(a+R(w1)+n*al), (c, c*.98, c*.95), n=(na, na, nb, nb)); m.tri('tetto', tuple(a+n*al), tuple(a+R(w0)+n*al), tuple(a+R(w1)+n*al), (c*.6,)*3)

def parete(A, B, n):
    """riferimento su un muro: (lungo il muro, quota, in fuori) -> punto"""
    A, B = np.asarray(A, float), np.asarray(B, float); L = np.hypot(*(B-A)); u = (B-A)/L; n = np.asarray(n, float)/np.hypot(*n); return L, lambda s, y, d: np.array([A[0]+u[0]*s+n[0]*d, y, A[1]+u[1]*s+n[1]*d])

def archetti(m, A, B, n, y, passo=.66, sp=.17, seme=0, s0=0, s1=None):
    """archetti pensili su mensoline, sotto la gronda; y = quota di sopra"""
    L, q = parete(A, B, n); g = random.Random(seme); s1 = s1 or L; k = max(1, round((s1-s0)/passo)); w = (s1-s0)/k; E = 7
    for i in range(k):
        a = s0+i*w; r = w/2-.055; d = sp*g.uniform(.93, 1.05); k_ = .84+.2*g.random(); c = tuple(v*k_ for v in MA); yi = y-.20-r; Y = lambda x: yi+math.sqrt(max(0, r*r-(x-a-w/2)**2)); xs = [a, a+.055]+[a+w/2-r*math.cos(math.pi*e/E) for e in range(1, E)]+[a+w-.055, a+w]
        ys = [yi-.06, yi]+[Y(x) for x in xs[2:-2]]+[yi, yi-.06]
        for j in range(len(xs)-1):
            f = [q(xs[j], ys[j], d), q(xs[j+1], ys[j+1], d), q(xs[j+1], y, d), q(xs[j], y, d)]; v = np.cross(f[1]-f[0], f[2]-f[0]); w_ = q(0, 0, 1)-q(0, 0, 0); f = f if v@w_ > 0 else f[::-1]; m.quad('marmov', *map(tuple, f), c)
            m.quad('marmov', *map(tuple, (q(xs[j], ys[j], 0), q(xs[j+1], ys[j+1], 0), q(xs[j+1], ys[j+1], d), q(xs[j], ys[j], d))), tuple(v*.8 for v in c), .45)
        if g.random() > .04:       # qualche mensolina manca
            u = q(1, 0, 0)-q(0, 0, 0); N = q(0, 0, 1)-q(0, 0, 0); blocco(m, 'marmov', q(a-.06, yi-.22, 0), u*.12, N*d*.55+np.array([0, .0, 0]), (0, .18, 0), c); blocco(m, 'marmov', q(a-.075, yi-.06, 0), u*.15, N*(d+.015), (0, .075, 0), c)
    fascia(m, A, B, n, y-.02, .10, sp+.05, seme+1, s0, s1)

def fascia(m, A, B, n, y, h, sp, seme=0, s0=0, s1=None, mat='marmov', salta=()):
    """cornice di pezzi lunghi disuguali, non perfettamente allineati"""
    L, q = parete(A, B, n); g = random.Random(seme); s1 = s1 or L; x = s0; u = q(1, 0, 0)-q(0, 0, 0); N = q(0, 0, 1)-q(0, 0, 0)
    while x < s1-.05:
        w = min(g.uniform(.7, 1.6), s1-x); w = s1-x if s1-x-w < .25 else w
        if not any(a < x+w and x < b for a, b in salta):
            k = .82+.22*g.random(); d = sp+g.uniform(-.014, .012); e = g.uniform(-.008, .008); blocco(m, mat, q(x+.004, y+e, -.03), u*(w-.008), N*(d+.03), (0, h, 0), tuple(v*k for v in MA))
        x += w

def conci(m, A, B, n, y0, y1, dens, seme, fori=(), s0=0, s1=None):
    """conci che sporgono o si sono staccati dal filo del muro, allineati ai corsi disegnati dal materiale"""
    L, q = parete(A, B, n); g = random.Random(seme); s1 = s1 or L; u = q(1, 0, 0)-q(0, 0, 0); N = q(0, 0, 1)-q(0, 0, 0)
    for _ in range(int((s1-s0)*(y1-y0)*dens)):
        x, w = g.uniform(s0+.1, s1-1), g.uniform(.4, .85); j = round((g.uniform(y0, y1)/1.24+.02)*4); y = (j/4-.02)*1.24
        if y < y0 or y+.31 > y1 or any(a-.25 < x+w and x < b+.25 and c-.3 < y+.31 and y < d+.3 for a, b, c, d in fori): continue
        d = g.uniform(.012, .034); blocco(m, 'strisce', q(x, y+.006, -.02), u*w+N*g.uniform(-.008, .008), N*(d+.02), (0, .298, 0), (1, 1, 1))

def buche(m, A, B, n, ys, seme, fori=(), passo=2.45, s0=0, s1=None):
    L, q = parete(A, B, n); g = random.Random(seme); s1 = s1 or L; u = q(1, 0, 0)-q(0, 0, 0); N = q(0, 0, 1)-q(0, 0, 0)
    for y in ys:
        x = s0+1.1
        while x < s1-.4:
            a, b, r = x+g.gauss(0, .06), y+g.gauss(0, .03), g.uniform(.055, .075)
            if g.random() > .12 and not any(k-.3 < a < l+.3 and c-.3 < b < d+.4 for k, l, c, d in fori):
                blocco(m, 'buio', q(a-r, b-r, -.02), u*2*r, N*.024, (0, 2*r, 0), (1, 1, 1)); blocco(m, 'marmov', q(a-r-.05, b+r, -.02), u*(2*r+.1), N*.045, (0, .06, 0), tuple(v*.8 for v in MA))
            x += passo

def ghiera(m, A, B, n, s, w, yb, ys, seme):
    """finestra: ghiera di cunei sfalsati, stipiti e davanzale sporgente"""
    L, q = parete(A, B, n); g = random.Random(seme); u = q(1, 0, 0)-q(0, 0, 0); N = q(0, 0, 1)-q(0, 0, 0); K = 9; r0 = w/2+.012
    for i in range(K):
        a, b = math.pi*i/K+.012, math.pi*(i+1)/K-.012; r1 = r0+g.uniform(.20, .27); d = g.uniform(.035, .06); k = (.84+.18*g.random()) if i % 2 else .20; c = tuple(v*k for v in MA); pt = lambda t, r, e: tuple(q(s-r*math.cos(t), ys+r*math.sin(t), e))
        f = [pt(a, r0, d), pt(b, r0, d), pt(b, r1, d), pt(a, r1, d)]; v = np.cross(np.subtract(f[1], f[0]), np.subtract(f[2], f[0])); f = f if v@N > 0 else f[::-1]; m.quad('marmov', *f, c)
        for (t0, z0), (t1, z1) in (((a, r1), (b, r1)), ((a, r0), (a, r1)), ((b, r0), (b, r1)), ((a, r0), (b, r0))): m.quad('marmov', pt(t0, z0, -.02), pt(t1, z1, -.02), pt(t1, z1, d), pt(t0, z0, d), c)
    y = yb
    while y < ys-.05:
        h = min(g.uniform(.28, .42), ys-y); h = ys-y if ys-y-h < .12 else h
        for e in (-1, 1): l = g.choice((.13, .24)); x = s+e*r0-(l if e < 0 else 0); k = .82+.2*g.random(); blocco(m, 'marmov', q(x, y+.004, -.02), u*l, N*(.05+g.uniform(-.01, .01)), (0, h-.008, 0), tuple(v*k for v in MA))
        y += h
    blocco(m, 'marmov', q(s-w/2-.26, yb-.15, -.02), u*(w+.52), N*.17+np.array([0, -.02, 0]), (0, .14, 0), MA)

def doccione(m, O, n, seme):
    """gocciolatoio di pietra che sporge dalla gronda"""
    g = random.Random(seme); n = np.array([n[0], 0, n[1]]); n /= np.linalg.norm(n); u = np.array([n[2], 0, -n[0]]); l = g.uniform(.65, .85); blocco(m, 'marmov', np.asarray(O)-u*.12-n*.1, u*.24, n*(l*.55), (0, .22, 0), MA); blocco(m, 'marmov', np.asarray(O)-u*.09+n*(l*.55-.1)+np.array([0, -.02, 0]), u*.18, n*l*.5+np.array([0, -.05, 0]), (0, .19, 0), tuple(v*.85 for v in MA)); blocco(m, 'buio', np.asarray(O)-u*.04+n*(l*1.05-.125)+np.array([0, -.02, 0]), u*.08, n*.03, (0, .08, 0), (1, 1, 1))

def capochiave(m, A, B, n, s, y, seme):
    L, q = parete(A, B, n); g = random.Random(seme); u = q(1, 0, 0)-q(0, 0, 0); N = q(0, 0, 1)-q(0, 0, 0); a = g.gauss(.5, .15)
    for t in (a, a+1.57): d = u*math.cos(t)+np.array([0, math.sin(t), 0]); e = np.cross(d, N); blocco(m, 'ferro', q(s, y, .0)-d*.36-e*.03, d*.72, e*.06, N*.06, FE)
    blocco(m, 'ferro', q(s, y, 0)-u*.06-np.array([0, .06, 0]), u*.12, N*.10, (0, .12, 0), FE)

def cattedrale(m, F, y0, W, N, HL, HC, yl, yc, U1, Uc):
    p2 = lambda a, b: (F(a, 0, b)[0], F(a, 0, b)[2]); nr = lambda a, b: tuple(np.subtract(p2(a, b), p2(0, 0)))
    for s in (-1, 1):
        A, B, n = p2(0, s*(N+.4)), p2(U1, s*(N+.4)), nr(0, s); f = [(3.8+i*5-.75, 3.8+i*5+.75, y0+11.2, y0+14.3) for i in range(9)]
        archetti(m, A, B, n, y0+HC-.04, seme=10+s); conci(m, A, B, n, y0+10.6, y0+13.9, .22, 20+s, f); buche(m, A, B, n, (y0+11.0, y0+13.7), 30+s, f)
        fascia(m, A, B, n, y0+yl(N+.4)+.06, .16, .13, 40+s)       # scossalina di pietra fra tetto e muro
        for i in range(9): ghiera(m, A, B, n, 3.8+i*5, .9, y0+11.6, y0+13.4, 50+i+s*20); (i < 8) and capochiave(m, A, B, n, 6.3+i*5, y0+12.6, i+s*30)
        A, B = p2(0, s*W), p2(U1, s*W); fi = [i for i in range(9) if not (s > 0 and i in (1, 2, 4))]; f = [(3.3+i*5-.75, 3.3+i*5+.75, y0+4.2, y0+7.7) for i in fi]+[(.45+i*5, 1.15+i*5, 0, 99) for i in range(10)]
        tratti = [(0, U1)] if s < 0 else [(0, 4.3), (14.7, 16.8)]
        for a, b in tratti:
            archetti(m, A, B, n, y0+HL-.02, seme=60+s, s0=a, s1=b); fascia(m, A, B, n, y0+.02, .62, .13, 70+s, a, b, salta=[]); fascia(m, A, B, n, y0+.64, .09, .08, 75+s, a, b); conci(m, A, B, n, y0+.9, y0+HL-1.1, .20, 80+s, f, a, b); buche(m, A, B, n, (y0+3.4, y0+6.1), 90+s, f, s0=a, s1=b)
        for i in fi: ghiera(m, A, B, n, 3.3+i*5, .8, y0+4.6, y0+6.8, 100+i+s*20)
        for i in (k for k in range(10) if not (s > 0 and k in (1, 2, 4, 5))):       # testa inclinata dei contrafforti e doccioni
            L, q = parete(A, B, n); u = q(1, 0, 0)-q(0, 0, 0); v = q(0, 0, 1)-q(0, 0, 0); blocco(m, 'marmov', q(.38+i*5, y0+HL-.52, -.02), u*.84, v*.52+np.array([0, -.20, 0]), (0, .11, 0), MA)
            doccione(m, q(.8+i*5, y0+yl(W)-.28, .1), n, i+s*40)
        # copertine di pietra sugli spioventi della facciata, posate a mano
        for b0, b1, fy, a in ((N+.5, W+.35, yl, 0), (0, N+.75, yc, 0)):
            g = random.Random(int(b0*10)+s); k = round((b1-b0)/.72)
            for i in range(k):
                x0, x1 = b0+(b1-b0)*i/k, b0+(b1-b0)*(i+1)/k; P0, P1 = np.array(F(-.40+g.uniform(-.02, .02), fy(x0)+.13+g.uniform(-.008, .012), s*x0)), np.array(F(-.40, fy(x1)+.13, s*x1)); c = .84+.2*g.random(); blocco(m, 'marmov', P0, np.array(F(.72, 0, 0))-np.array(F(0, 0, 0)), (P1-P0)*.985, (0, .13, 0), tuple(v*c for v in MA))
    colmo(m, F(-.3, yc(0)+.13, 0), F(U1+.3, yc(0)+.13, 0), .20, 7, .09)
    # abside
    K = 22; pa = [p2(Uc+4.8*math.cos(-math.pi/2+math.pi*i/K), 4.8*math.sin(-math.pi/2+math.pi*i/K)) for i in range(K+1)]
    for i in range(K):
        t = -math.pi/2+math.pi*(i+.5)/K; n = nr(math.cos(t), math.sin(t)); archetti(m, pa[i], pa[i+1], n, y0+HL+.3+.82, seme=200+i)

def anello(m, F0, r, y, h, sp, seme):
    """cornice su una torre quadrata; F0 = telaio al centro, r = semilato"""
    q = [F0(a*r, 0, b*r) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; c = F0(0, 0, 0)
    for i in range(4): a, b = q[i], q[(i+1) % 4]; n = ((a[0]+b[0])/2-c[0], (a[2]+b[2])/2-c[2]); u = np.array([b[0]-a[0], b[2]-a[2]])/(2*r); fascia(m, np.array([a[0], a[2]])-u*sp, np.array([b[0], b[2]])+u*sp, n, y, h, sp, seme+i)

def invecchia(m):
    """il marmo esposto prende il materiale invecchiato; quello interno (ombra forzata) resta lucido"""
    d = m.d.get('marmo'); 
    if not d: return
    k = [a < 0 for a in d[2]]; e = m._m('marmov')
    for j in range(5): e[j].extend(v for v, t in zip(d[j], k) if t)
    m.d['marmo'] = tuple([v for v, t in zip(d[j], k) if not t] for j in range(5))
