"""La merce dei banchi, modellata sui disegni di riferimento (ricerca/banchi: sei tavole e misure): ceste di vimini colme, sacchi aperti, cavoli, porri, pani, pesci, pezze di lana, terraglie, laggioni. Alcuni banchi sono ordinati, altri no.
Tutto usa il materiale 'merce': un atlante di sedici superfici ripetibili (colore, normali, ruvidita'). uv = (8*colonna+4+u, 8*riga+4+v), con u e v in riquadri (web/src/materiali.js, merce).
Niente piante americane: siamo intorno al 1525."""
import math, random
import numpy as np

NOMI = ['cavolo', 'cipolle', 'rape', 'mele', 'castagne', 'fave', 'erbe', 'agrumi', 'pane', 'pesci', 'squame', 'vimini', 'sacco', 'lana', 'assi', 'paglia']; IND = {n: i for i, n in enumerate(NOMI)}
LARGO = dict(cavolo=.55, cipolle=.50, rape=.60, mele=.55, castagne=.32, fave=.20, erbe=.50, agrumi=.55, pane=.34, pesci=.40, squame=.16, vimini=.36, sacco=.30, lana=.40, assi=1.0, paglia=.40)      # metri coperti da un riquadro
CENTRI = {'cipolle': ([(0.3857, 0.8018), (0.8906, 0.3643), (0.749, 0.2354), (0.6963, 0.4248), (0.3955, 0.3271), (0.2021, 0.4502), (0.6562, 0.1113), (0.502, 0.6367), (0.1279, 0.3154)], 0.0188671875), 'rape': ([(0.5762, 0.3613), (0.2725, 0.5645), (0.6162, 0.168), (0.0742, 0.4043), (0.0684, 0.5547), (0.2197, 0.7236), (0.5967, 0.5488), (0.7207, 0.5381), (0.3887, 0.8945)], 0.0188671875), 'mele': ([(0.6338, 0.5801), (0.2725, 0.3984), (0.3301, 0.248), (0.0918, 0.7441), (0.7266, 0.3193), (0.6758, 0.5898), (0.4678, 0.4727), (0.8662, 0.582), (0.2314, 0.1631)], 0.018046875), 'castagne': ([(0.4531, 0.4609), (0.0684, 0.8711), (0.5166, 0.8066), (0.2217, 0.2783), (0.8564, 0.7451), (0.1475, 0.8984), (0.8857, 0.542), (0.6963, 0.7285), (0.2373, 0.7939)], 0.0139453125), 'agrumi': ([(0.625, 0.2676), (0.3555, 0.4414), (0.9307, 0.2607), (0.9219, 0.9131), (0.7871, 0.749), (0.542, 0.7539), (0.1982, 0.2725), (0.7959, 0.1094), (0.6562, 0.5967)], 0.021328125), 'cavolo': ([(0.7686, 0.6113), (0.4219, 0.2012), (0.6768, 0.5117), (0.7402, 0.5488), (0.0791, 0.5459), (0.3418, 0.4287), (0.5146, 0.457), (0.4766, 0.1777), (0.7529, 0.9043)], 0.024609375)}      # frutti interi dentro le superfici: (centri, raggio) in frazioni di riquadro
LANE = [(.36, .075, .050), (.045, .075, .16), (.42, .25, .075), (.11, .135, .060), (.44, .40, .34), (.20, .13, .085), (.24, .050, .055)]      # robbia, guado, reseda, verde, bigio, moretto, panno rosso cupo (lineari)
COTTO = [(.46, .19, .095), (.52, .24, .13), (.38, .15, .08), (.50, .27, .15)]

class Mano:
    """disegna in un riferimento locale F(a, y, b): a lungo il banco, b verso chi compra"""
    def __init__(s, m, F, R): s.m, s.F, s.R = m, F, R
    def maglia(s, nome, X, U, col=(1, 1, 1), ao=-1.0, dentro=None, V=None):
        """X (n, k, 3) punti locali, U (n, k, 2) metri. dentro = punto da cui la superficie guarda in fuori"""
        X = np.asarray(X, float); W = np.array([[s.F(*p) for p in r] for r in X], float); i = IND[nome]; L = LARGO[nome]; V = V if V is not None else (lambda V: np.clip(V-np.floor(V.reshape(-1, 2).min(0)), -3.9, 3.9))(np.asarray(U, float)/L); V = V+[8*(i % 4)+4, 8*(i//4)+4]
        N = np.cross(np.gradient(W, axis=0), np.gradient(W, axis=1)); l = np.linalg.norm(N, axis=2, keepdims=True); N = N/np.maximum(l, 1e-9); K = l[..., 0] < 1e-8
        if dentro is not None:
            d = W-np.array(s.F(*dentro)); verso = np.sign(np.sum(N*d)) or 1; N = N*verso
            if K.any(): e = d/np.maximum(np.linalg.norm(d, axis=2, keepdims=True), 1e-9); N[K] = e[K]
        elif N[..., 1].sum() < 0: N = -N
        if K.any() and dentro is None: N[K] = (0, 1, 0)
        c = np.asarray(col, float); c = np.broadcast_to(c, W.shape) if c.ndim == 1 else c
        for a in range(len(W)-1):
            for b in range(W.shape[1]-1):
                q = [(a, b), (a+1, b), (a+1, b+1), (a, b+1)]; g = np.cross(W[q[2]]-W[q[0]], W[q[3]]-W[q[1]]); q = q if g@(N[q[0]]+N[q[2]]) > 0 else q[::-1]; k = tuple(float(x) for x in (c[q[0]]+c[q[2]])/4)
                for t in ((0, 1, 2), (0, 2, 3)):
                    P = [tuple(map(float, W[q[z]])) for z in t]
                    if P[0] == P[1] or P[1] == P[2] or P[0] == P[2]: continue
                    s.m.tri('merce', *P, k, ao, tuple(tuple(map(float, N[q[z]])) for z in t), tuple(tuple(map(float, V[q[z]])) for z in t))
    def giro(s, nome, c, prof, lati=12, col=(1, 1, 1), ao=-1.0, storto=0., inclina=None, conc=False, schiaccia=1.0):
        """superficie di rotazione attorno a c=(a, y, b); prof = [(raggio, altezza)]; inclina = (verso, angolo) la corica"""
        R = s.R; f1, f2 = R.uniform(0, 6.3), R.uniform(0, 6.3); X, U = [], []; v = 0; rm = max(r for r, _ in prof); u0 = R.random()
        for k, (r, y) in enumerate(prof):
            if k: v += math.hypot(r-prof[k-1][0], y-prof[k-1][1])
            t = np.linspace(0, 2*math.pi, lati+1); q = r*(1+storto*(np.sin(2*t+f1)+.6*np.sin(3*t+f2+y*4))); X.append(np.c_[q*np.cos(t), np.full(lati+1, y), q*np.sin(t)*schiaccia]); U.append(np.c_[t*rm+u0, np.full(lati+1, v)])
        X = np.array(X); 
        if inclina:
            z, an = inclina; e = np.array([math.cos(z), 0, math.sin(z)]); n = np.array([-e[2], 0, e[0]]); q = X@e; w = X@n; h = X[..., 1]; X = (q*math.cos(an)+h*math.sin(an))[..., None]*e+w[..., None]*n+(-q*math.sin(an)+h*math.cos(an))[..., None]*np.array([0, 1, 0]); s.ass = e*math.sin(an)+np.array([0, math.cos(an), 0])
        X = X+np.array(c, float); m_ = X.reshape(-1, 3).mean(0); s.maglia(nome, X, np.array(U), col, ao, m_); return X
    def uovo(s, nome, c, r, col=(1, 1, 1), ry=None, rz=None, giro=0., su=0., lati=8, ao=-1.0, punta=0.):
        """ellissoide: r lungo l'asse girato di 'giro' attorno alla verticale e alzato di 'su'"""
        ry = ry or r; rz = rz or r; j = max(4, lati//2+1); f = np.linspace(-math.pi/2, math.pi/2, j); t = np.linspace(0, 2*math.pi, lati+1); X = np.zeros((j, lati+1, 3)); o = s.R.random()*3
        x = r*np.sin(f)[:, None]*np.ones(lati+1); k = np.cos(f)[:, None]*(1-punta*np.sin(f)[:, None]); y = ry*k*np.cos(t); z = rz*k*np.sin(t); cg, sg, cs, ss = math.cos(giro), math.sin(giro), math.cos(su), math.sin(su); a, h = x*cs-y*ss, x*ss+y*cs
        X = np.stack([a*cg-z*sg, h, a*sg+z*cg], 2)+np.array(c, float); U = np.stack([f[:, None]*r*np.ones(lati+1)+o, np.ones((j, 1))*t*max(ry, rz)+o], 2); V = None
        if nome in CENTRI and r < .12:      # un frutto solo: si proietta dall'alto un frutto intero della superficie
            q, g = CENTRI[nome]; q = np.array(s.R.choice(q)); z_ = s.R.uniform(0, 6.3); d = (X-np.array(c, float))[..., [0, 2]]/max(r, rz); d = np.stack([d[..., 0]*math.cos(z_)-d[..., 1]*math.sin(z_), d[..., 0]*math.sin(z_)+d[..., 1]*math.cos(z_)], 2); V = q+d*g
        if nome == 'rape' and V is not None: k_ = np.clip((np.cos(f)[:, None]*np.cos(t)*cs+np.sin(f)[:, None]*ss)*1.6-.1, 0, 1)[..., None]; col = np.array(col)*(1-k_)+np.array(col)*k_*np.array([.62, .22, .50])      # il colletto viola
        s.maglia(nome, X, U, col, ao, c, V)
    def foglia(s, nome, p, verso, l, w, piega=.6, su=.3, col=(1, 1, 1), onda=.12):
        """foglia o mazzo: striscia arcuata che parte da p, sale e ricade"""
        e = np.array([math.cos(verso), 0, math.sin(verso)]); n = np.array([-e[2], 0, e[0]]); X, U = [], []; o = s.R.random()*3; f = s.R.uniform(0, 6)
        for i in range(5):
            t = i/4; c = np.array(p, float)+e*l*t+np.array([0, l*(su*t-piega*t*t), 0]); q = w*(.35+1.25*math.sin(math.pi*min(1, .18+.80*t)))/1.6
            X.append([c+n*q*z+np.array([0, onda*w*math.sin(3*z+5*t+f)-abs(z)*w*.10, 0]) for z in (-1, -.35, .35, 1)]); U.append([(o+l*t, o+q*z) for z in (-1, -.35, .35, 1)])
        s.maglia(nome, X, U, col, .9)
    # ---- contenitori
    def colmo(s, nome, c, r, h, col=(1, 1, 1), schiaccia=1.0, orlo=0.):
        """mucchio a cupola"""
        X, U = [], []; f = [s.R.uniform(0, 6.3) for _ in range(3)]; t = np.linspace(0, 2*math.pi, 13); o = s.R.random()*2
        for q in (1, .82, .55, .28, 0): y = h*(1-q**2.2)+orlo+.10*h*np.sin(3*t+f[0]+q*5)*q; x, z = r*q*np.cos(t), r*q*np.sin(t)*schiaccia; X.append(np.c_[x, y, z]+np.array(c)); U.append(np.c_[x+o, z+o])
        s.maglia(nome, X, U, col, .85)
    def cesta(s, c, r, h, colma=None, manico=False, coricata=None, schiaccia=1.0, tinta=None):
        k = tinta or s.R.uniform(.8, 1.1); col = (k, k*.97, k*.9); P = [(r*.02, .004), (r*.76, .004), (r*.88, h*.4), (r*.97, h*.93), (r*1.03, h*.96), (r*1.045, h), (r*1.0, h*1.035), (r*.94, h*.99), (r*.86, h*.55), (r*.72, .02), (0, .018)]
        X = s.giro('vimini', c, P, 14, col, -1.0, .012, coricata, schiaccia=schiaccia)
        if manico:
            z = s.R.uniform(-.4, .4); q = [np.array([r*math.cos(t)*math.cos(z), h+r*.95*math.sin(t), r*math.cos(t)*math.sin(z)*schiaccia]) for t in np.linspace(0, math.pi, 8)]; s.corda([np.array(c)+x for x in q], .011, 'vimini', col)
        return X
    def corda(s, Q, r, nome='sacco', col=(1, 1, 1), lati=5):
        X, U = [], []; v = 0
        for i, q in enumerate(Q):
            d = np.subtract(Q[min(i+1, len(Q)-1)], Q[max(0, i-1)]); d = d/max(1e-9, np.linalg.norm(d)); n = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)); n /= np.linalg.norm(n); e = np.cross(n, d); v += np.linalg.norm(np.subtract(q, Q[i-1])) if i else 0
            X.append([np.array(q)+r*(n*math.cos(t)+e*math.sin(t)) for t in np.linspace(0, 2*math.pi, lati+1)]); U.append([(t*r, v) for t in np.linspace(0, 2*math.pi, lati+1)])
        X = np.array(X); W = X.mean(1, keepdims=True); N = X-W
        for i in range(len(Q)-1): s.maglia(nome, X[i:i+2], np.array(U[i:i+2]), col, -1.0, tuple((W[i, 0]+W[i+1, 0])/2))
    def sacco(s, c, r, h, dentro=None, col=None, grana=(1, 1, 1)):
        k = s.R.uniform(.8, 1.12); col = col or (k, k*.97, k*.9); st = s.R.uniform(.03, .06)
        if dentro:
            s.giro('sacco', c, [(r*.80, 0), (r*1.04, h*.10), (r*1.10, h*.34), (r*.98, h*.66), (r*.90, h*.84), (r*1.02, h*.90), (r*1.08, h*.955), (r*1.02, h), (r*.90, h*.985), (r*.84, h*.90)], 12, col, -1.0, st); s.colmo(dentro, (c[0], c[1]+h*.90, c[2]), r*.88, h*.13, grana)
        else:
            s.giro('sacco', c, [(r*.80, 0), (r*1.05, h*.10), (r*1.12, h*.34), (r*.98, h*.60), (r*.62, h*.77), (r*.24, h*.845), (r*.20, h*.87), (r*.34, h*.95), (r*.42, h), (r*.20, h*.985), (0, h*.95)], 11, col, -1.0, st+.02); s.giro('sacco', (c[0], c[1]+h*.835, c[2]), [(r*.27, 0), (r*.29, .012), (r*.26, .026)], 8, tuple(x*.6 for x in col))
    # ---- merce
    def tondi(s, nome, c, r, h, n, d, col=(1, 1, 1), ry=.9, schiaccia=1.0, fuori=0.):
        """pezzi veri sopra il colmo, in spirale; col puo' essere una lista di tinte"""
        for k in range(n):
            t = 2.39996*k+s.R.uniform(-.25, .25); q = r*math.sqrt((k+.4)/n)*(1+fuori); y = c[1]+h*(1-(q/r)**2.2 if q < r else 0)+d*s.R.uniform(.18, .42); z = s.R.choice(col) if isinstance(col, list) else col; e = s.R.uniform(.86, 1.14); u = s.R.uniform(.85, 1.1)
            s.uovo(nome, (c[0]+q*math.cos(t), y, c[2]+q*math.sin(t)*schiaccia), d*e/2, tuple(x*u for x in z), d*e/2*ry, None, s.R.uniform(0, 6.3), s.R.uniform(-.6, .6), 7)
    def cavolo(s, c, d, foglie=5):
        k = s.R.uniform(.85, 1.15); g = (k, k*s.R.uniform(.98, 1.1), k*.92); s.uovo('cavolo', (c[0], c[1]+d*.40, c[2]), d*.46, g, d*.41, None, s.R.uniform(0, 6), 0, 9); o = s.R.uniform(0, 6)
        for i in range(foglie): t = o+2*math.pi*i/foglie; s.foglia('cavolo', (c[0]+.16*d*math.cos(t), c[1]+d*.10, c[2]+.16*d*math.sin(t)), t+s.R.uniform(-.2, .2), d*s.R.uniform(.62, .85), d*.36, s.R.uniform(.25, .7), s.R.uniform(.55, 1.0), tuple(x*.72 for x in g), .2)
    def mazzo(s, c, verso, l, w, n=5, piega=.6, su=.35, col=(1, 1, 1)):
        for i in range(n): s.foglia('erbe', (c[0]+s.R.uniform(-.02, .02), c[1]+.006*i, c[2]+s.R.uniform(-.02, .02)), verso+(i-(n-1)/2)*.30+s.R.uniform(-.1, .1), l*s.R.uniform(.8, 1.1), w*s.R.uniform(.7, 1.1), piega*s.R.uniform(.8, 1.3), su*s.R.uniform(.7, 1.3), tuple(x*s.R.uniform(.8, 1.1) for x in col), .3)
    def radici(s, c, verso, n, l, d, tinta, ciuffo=True):
        """carote o rape lunghe affiancate, punta verso chi compra"""
        e = (math.cos(verso), math.sin(verso)); p = (-e[1], e[0])
        for i in range(n):
            q = (i-(n-1)/2)*d*1.02; r = i % 2; k = s.R.uniform(.8, 1.15); x, z = c[0]+p[0]*q, c[2]+p[1]*q; s.uovo('lana', (x+e[0]*l*.5, c[1]+d*(.5+.45*r), z+e[1]*l*.5), l*.5*k, tuple(v*k for v in tinta), d*.5, None, verso+s.R.uniform(-.1, .1), -.05, 6, -1.0, .72)
            if ciuffo and i % 2 == 0: s.mazzo((x, c[1]+d, z), verso+math.pi, l*.8, .05, 2, .4, .45)
    def porri(s, c, verso, n, l):
        for i in range(n):
            q = (i-(n-1)/2)*.036; r = i % 3*.018; o = verso+s.R.uniform(-.09, .09); e = (math.cos(o), math.sin(o)); x, z = c[0]-e[1]*q, c[2]+e[0]*q; s.corda([(x, c[1]+.02+r, z), (x+e[0]*l*.28, c[1]+.022+r, z+e[1]*l*.28), (x+e[0]*l*.5, c[1]+.03+r, z+e[1]*l*.5)], .016, 'lana', (1.9, 1.95, 1.55)); [s.foglia('erbe', (x+e[0]*l*.44, c[1]+.03+r, z+e[1]*l*.44), o+a, l*.62, .045, .28, .30, (.72, .95, .85), .1) for a in (-.16, .14)]
    def treccia(s, c, l, n=9):
        for i in range(n): s.uovo('lana', (c[0]+(.026 if i % 2 else -.026), c[1]-l*i/n, c[2]+.01*(i % 3)), .025, (2.0, 1.85, 1.6), .025, None, 0, 1.2, 6)
        s.corda([(c[0], c[1]+.16, c[2]), (c[0], c[1]-l, c[2])], .010, 'paglia')
    def pagnotta(s, c, d, k=None):
        k = k or s.R.uniform(.72, 1.12); s.uovo('pane', (c[0], c[1]+d*.24, c[2]), d*.5*s.R.uniform(.94, 1.1), (k, k*.97, k*.92), d*.27, d*.48, s.R.uniform(0, 6), s.R.uniform(-.08, .08), 10)
    def lastra(s, nome, c, w, d, h, giro, col, tondo=.4, su=0.):
        """parallelepipedo con gli spigoli molli: focaccia, pezza piegata, laggione"""
        t = h*min(.5, tondo); P = [(w/2-t+t*math.sin(x), h/2-(h/2)*math.cos(x)) for x in np.linspace(0, math.pi, 6)]+[(-w/2+t-t*math.sin(x), h/2+(h/2)*math.cos(x)) for x in np.linspace(0, math.pi, 6)]; P.append(P[0]); cg, sg = math.cos(giro), math.sin(giro); o = s.R.random()*2; cs, ss = math.cos(su), math.sin(su)
        def g(x, y, z): z, y = z*cs-y*ss, z*ss+y*cs; return (c[0]+x*cg-z*sg, c[1]+y, c[2]+x*sg+z*cg)
        X = [[g(x, y, z) for x, y in P] for z in (-d/2, d/2)]; v = np.cumsum([0]+[math.dist(a, b) for a, b in zip(P, P[1:])]); U = [[(o+q, o+z) for q in v] for z in (0, d)]
        # con le normali spianate gli spigoli restano dolci; le due teste si chiudono a ventaglio
        s.maglia(nome, X, U, col, -1.0, g(0, h/2, 0))
        for z in (-d/2, d/2): lo, hi = P[:6], P[6:12][::-1]; s.maglia(nome, [[g(*q, z) for q in lo], [g(*q, z) for q in hi]], [[(o+q[0], o+q[1]) for q in lo], [(o+q[0], o+q[1]) for q in hi]], tuple(x*.80 for x in col), -1.0, g(0, h/2, 0))
    def pezze(s, c, n, w=.50, d=.34, giro=0., sbieco=.02):
        y = c[1]; t = s.R.choice(LANE)
        for i in range(n): h = s.R.uniform(.05, .08); t = t if s.R.random() < .45 else s.R.choice(LANE); k = s.R.uniform(1.5, 1.95); s.lastra('lana', (c[0]+s.R.uniform(-sbieco, sbieco), y, c[2]+s.R.uniform(-sbieco, sbieco)), w*s.R.uniform(.9, 1.03), d*s.R.uniform(.92, 1.04), h, giro+s.R.uniform(-sbieco, sbieco)*3, tuple(x*k for x in t), .5); y += h*.97
        return y
    def rotolo(s, c, verso, l, d, su=0., tinta=None):
        t = tinta or s.R.choice(LANE); k = s.R.uniform(1.5, 1.95); col = tuple(x*k for x in t); e = np.array([math.cos(verso)*math.cos(su), math.sin(su), math.sin(verso)*math.cos(su)]); n = np.cross(e, (0, 1, 0)); n /= np.linalg.norm(n); q = np.cross(n, e); a = np.linspace(0, 2*math.pi, 13); r = d/2; c = np.array(c, float)+(0, r*math.cos(su), 0)
        ring = lambda z, r_: np.array([c+e*z+r_*(n*math.cos(x)+q*math.sin(x)) for x in a]); s.maglia('lana', [ring(0, r*.97), ring(.02, r), ring(l-.02, r), ring(l, r*.97)], [[(x*r, z) for x in a] for z in (0, .02, l-.02, l)], col, -1.0, tuple(c+e*l/2))
        for z, g in ((0, -1), (l, 1)):      # la spirale della testa
            for j, (r0, r1) in enumerate(((.97, .72), (.72, .46), (.46, .20), (.20, 0))): s.maglia('lana', [ring(z-g*.012*(j % 2), r*r0), ring(z-g*.012*((j+1) % 2), r*r1)], [[(x*r*r0, 0) for x in a], [(x*r*r0, .05) for x in a]], tuple(v*(.55 if j % 2 else .9) for v in col), -1.0, tuple(c+e*l/2))
    def telo(s, p, w, giu, col, y0):
        """pezza che scende dal bordo del piano fino a terra, a cannelli"""
        a, y, b = p; f = s.R.uniform(0, 6); X, U = [], []; n = 16; H = y-y0
        for v in np.linspace(0, 1, 12):
            z = v*giu; r = []
            for i in range(n+1):
                u = i/n; x = a+(u-.5)*w*(1-.10*math.sin(math.pi*v))
                if z < .34: q = (x, y+.012+.010*math.sin(u*14+f)*v*3, b-.34+z)
                else:
                    h = z-.34; o = .035*math.sin(u*19+f)*min(1, h*3)+.02*math.sin(u*31+f*2)*min(1, h*2); q = (x, y-h, b+.045+o+.05*h) if h < H-.03 else (x+.05*math.sin(u*9+h*9), y0+.018+.022*(1+math.sin(u*17+h*23+f)), b+.045+.05*H+o+(h-H)*.8)
                r.append(q)
            X.append(r); U.append([(u*w, z) for u in np.linspace(0, 1, n+1)])
        s.maglia('lana', X, U, col, -1.0)
    def pesce(s, c, l, verso, su=0., k=1., grosso=.13):
        s.uovo('squame', (c[0], c[1]+l*grosso*.5, c[2]), l*.44, (k*1.12, k*1.05, k*.95), l*grosso, l*grosso*.55, verso, su, 7, -1.0, .30); e = (math.cos(verso), math.sin(verso)); X = [[(c[0]+e[0]*l*q-e[1]*l*z*w, c[1]+l*grosso*.55+l*q*su*.8, c[2]+e[1]*l*q+e[0]*l*z*w) for z in (-1, 0, 1)] for q, w in ((.38, .015), (.45, .05), (.56, .10))]; s.maglia('squame', X, [[(q, z) for z in (0, .03, .06)] for q in (0, .04, .1)], (k*.6,)*3, .9)
    def polpo(s, c, r):
        col = (1.35, .72, .60); s.uovo('lana', (c[0], c[1]+r*.36, c[2]-r*.3), r*.40, col, r*.34, r*.36, 1.4, .25, 9)
        for i in range(8): t = .4+math.pi*2*i/8; f = s.R.uniform(-.8, .8); Q = [(c[0]+r*q*math.cos(t+f*q*q), max(c[1]+.012, c[1]+r*.22*(1-q)**2+.012), c[2]+r*q*math.sin(t+f*q*q)) for q in (.12, .35, .6, .82, 1.0)]; [s.corda(Q[j:j+2], r*z, 'lana', col, 5) for j, z in enumerate((.095, .075, .052, .030))]
    def vaso(s, c, h, tipo=0, k=1., col=None):
        """tornito di terracotta o invetriato: il materiale e' la terra liscia, non l'atlante"""
        r = h*(.30, .36, .24)[tipo % 3]*s.R.uniform(.9, 1.1); P = s.F(*c); col = col or s.R.choice(COTTO); q = [(r*.55, 0), (r*.92, h*.22), (r, h*.46), (r*.80, h*.70), (r*.42, h*.84), (r*.40, h*.90), (r*.54, h), (r*.44, h), (r*.32, h*.88), (0, h*.80)]
        s.m.tornito('coccio', (P[0], P[2]), [(a, c[1]+y) for a, y in q], 11, tuple(x*s.R.uniform(.88, 1.1) for x in col))
        if tipo != 1 and h > .15: t = s.R.uniform(0, 6.3); W = [(c[0]+x*math.cos(t), c[1]+y, c[2]+x*math.sin(t)) for x, y in ((r*.46, h*.93), (r*1.0, h*.92), (r*1.22, h*.76), (r*.96, h*.52))]; s.corda(W, max(.006, h*.022), 'lana', tuple(x*2.4 for x in col), 5)
    def scodella(s, c, d, n=1, col=(.80, .78, .70)):
        P = s.F(*c); r = d/2; y = c[1]
        for i in range(n): s.m.tornito('coccio', (P[0], P[2]), [(r*.42, y), (r*.46, y+.008), (r*.80, y+d*.13), (r, y+d*.22), (r*.96, y+d*.225), (r*.72, y+d*.12), (0, y+.018)], 13, tuple(x*(1, .72)[i % 2 and 1] for x in col) if i % 2 == 0 else (.12, .20, .42)); y += d*.085
    def candele(s, c, verso, l, n):
        e = (math.cos(verso), math.sin(verso))
        for i in range(n): r = int((math.sqrt(8*i+1)-1)/2); q = (i-r*(r+1)/2-r/2)*.024; y = c[1]+.012+.021*(3-min(r, 3)); p = (c[0]-e[1]*q, y, c[2]+e[0]*q); s.corda([p, (p[0]+e[0]*l, y, p[2]+e[1]*l)], .010, 'lana', (2.1, 1.9, 1.35), 5)

BIANCHE, VIOLA, VERDE, INTONSO = (1.75, 1.6, 1.12), (.42, .13, .30), (.7, .85, .55), (1, 1, 1)
FRUTTA = [('cipolle', .065, INTONSO, .95), ('rape', .08, INTONSO, .9), ('mele', .072, INTONSO, .92), ('agrumi', .07, INTONSO, .9), ('castagne', .032, INTONSO, .8), ('mele', .07, (.75, .95, .45), 1.15)]
def cestacolma(M, c, r, h, tipo=None, manico=False, schiaccia=1.0, n=None):
    nome, d, col, ry = tipo or M.R.choice(FRUTTA); M.cesta(c, r, h, manico=manico, schiaccia=schiaccia); p = (c[0], c[1]+h*.84, c[2]); M.colmo(nome, p, r*.92, h*.36 if h < .2 else r*.36, col, schiaccia); M.tondi(nome, p, r*.80, (h*.36 if h < .2 else r*.36), n or (15 if d > .05 else 20), d, col, ry, schiaccia)
def rovesciata(M, c, r, h, verso, tipo, n):
    """cesta caduta col suo contenuto sparso davanti"""
    nome, d, col, ry = tipo; M.cesta((c[0], c[1]+r*1.0, c[2]), r, h, coricata=(verso, 1.45)); e = (math.cos(verso), math.sin(verso)); M.colmo(nome, (c[0]+e[0]*h*.8, c[1]+.01, c[2]+e[1]*h*.8), r*.85, r*.62, col)
    for k in range(n): t = verso+M.R.gauss(0, .62); q = h*.75+abs(M.R.gauss(0, .30))+.05; u = M.R.uniform(.85, 1.1); M.uovo(nome, (c[0]+q*math.cos(t), c[1]+d*.42+max(0, r*.55*(1-(q-h*.75)/.28)), c[2]+q*math.sin(t)), d/2*M.R.uniform(.85, 1.15), tuple(x*u for x in col), d/2*ry, None, M.R.uniform(0, 6), M.R.uniform(-1, 1), 7)

# ---- i banchi. w, d, h: larghezza, profondita' e quota del piano; ordine 0..1. Davanti si resta entro mezzo metro, lasciando libero il posto di chi compra (a fra .32 e .95)
def ortaggi(M, w, d, h, o):
    R = M.R; n = max(4, round(w/.46)); p = w/n; bene = o > .5; stile = R.sample(['cavoli', 'carote', 'erbe', 'porri', 'colma', 'colma', 'colma', 'pasti'], min(8, n)) + ['colma']*max(0, n-8)
    for i in range(n):
        a = -w/2+p*(i+.5)+(0 if bene else R.uniform(-.05, .05)); k = stile[i]; b = d*.70
        if k == 'cavoli': [M.cavolo((a+x*.115+R.uniform(-.01, .01), h+y, d*.42+z*.19), R.uniform(.19, .24)) for x, z, y in ((-1, 0, 0), (1, 0, 0), (-1, 1.35, 0), (1, 1.35, 0), (0, .65, .15))]; continue
        if k == 'carote': t = R.choice((VIOLA, BIANCHE)); M.radici((a, h, d*.62), math.pi/2+R.uniform(-.1, .1), 8 if bene else 6, .24, .038, t); M.radici((a, h+.05, d*.60), math.pi/2+R.uniform(-.2, .2), 5, .22, .036, t)
        elif k == 'erbe': [M.mazzo((a+x, h+.01, d*.55+z), math.pi/2+R.uniform(-.5, .5), .26, .09, 5, .55 if z < .1 else 1.1, .40, R.choice([(1, 1, 1), (.75, .95, .85), (.9, .85, .6)])) for x in (-.12, 0, .12) for z in (0, .16)]
        elif k == 'porri': M.porri((a+.02, h, d*.88), -math.pi/2+R.uniform(-.12, .12), 9, .50); continue
        elif k == 'pasti': M.cesta((a, h, b-.02), .19, .07); M.colmo('fave', (a, h+.055, b-.02), .175, .06, (1, .95, .8))
        else: cestacolma(M, (a, h, b-.02), min(.20, p*.44), .11)
        if bene or R.random() < .5: cestacolma(M, (a, h, d*.24), min(.20, p*.44), .19)
        else: M.cavolo((a, h, d*.22), R.uniform(.20, .25), 6)
    # a terra
    if bene: 
        for i, a in enumerate((-w/2+.28, -w/2+.74)): cestacolma(M, (a, 0, d+.20), .21, .30, FRUTTA[(int(w*10)+i*2+R.randrange(2)) % 4])
        M.sacco((w/2-.55, 0, d*.62), .17, .44, 'fave', None, (1, .95, .8)); M.sacco((w/2-.17, 0, d*.55), .16, .42, 'castagne')
    else:
        rovesciata(M, (-w/2+.34, 0, d+.02), .20, .32, 1.3+R.uniform(-.3, .3), R.choice(FRUTTA[:2]), 17); M.sacco((-w/2-.12, 0, d*.45), .18, .55); M.sacco((w/2-.42, 0, d*.60), .18, .42, 'castagne'); cestacolma(M, (.02, 0, d*.72), .20, .27, FRUTTA[2]); M.sacco((w/2-.02, 0, d*.40), .17, .52)
        for _ in range(9): t = R.uniform(0, 6.3); M.foglia('cavolo', (R.uniform(-w/2, w/2), .012, d+R.uniform(.05, .75)), t, R.uniform(.14, .26), R.uniform(.07, .12), .05, .06, (R.uniform(.7, 1), R.uniform(.8, 1), .6), .22)
        for a in (-w/2+.06, w/2-.08): [M.mazzo((a+R.uniform(-.05, .05), h+.03, d*z), 0 if a > 0 else math.pi, .30, .08, 4, 1.3, .3) for z in (.3, .65)]
def pani(M, w, d, h, o):
    R = M.R; bene = o > .5; m = w*.52; q = .27
    for y, (n0, n1, off) in enumerate(((int(m/q), 3, 0), (int(m/q)-1, 2, .5), (int(m/q)-2, 1, 1))):
        for i in range(n0):
            for j in range(n1):
                if not bene and R.random() < .14: continue
                M.pagnotta((-w/2+.15+q*(i+off)+R.uniform(-.02, .02)*(1 if bene else 2.2), h+y*.125, d*.18+(j+off)*.255+R.uniform(-.02, .02)), R.uniform(.23, .29))
    for k in range(9 if bene else 16): M.pagnotta((-w/2+.10+R.uniform(0, m), h, d-.07+R.uniform(-.03, .02)), R.uniform(.09, .14))
    a = w/2-.42
    for x, z, n in ((-.17, .24, 5), (.19, .24, 4), (-.17, .62, 3), (.19, .62, 5)):
        y = h
        for i in range(n if bene else R.randint(1, 5)): g = R.uniform(.026, .034); k = R.uniform(.9, 1.2); M.lastra('pane', (a+x+R.uniform(-.015, .015)*(1 if bene else 2.5), y, d*z+.05), .31, .23, g, R.uniform(-.08, .08)*(1 if bene else 3), (k*1.02, k*.98, k*.88), .5); y += g
    cestacolma_pane(M, (-w/2+.26, 0, d+.18), .25, .32, .24, 6); cestacolma_pane(M, (-w/2+.80, 0, d+.15), .19, .28, .12, 13); M.sacco((.05, 0, d*.55), .21, .46); M.sacco((w/2-.30, 0, d*.58), .20, .56, 'sacco', None, (1.9, 1.95, 2.0))
    if not bene: cestacolma_pane(M, (w/2+.16, 0, d*.5), .20, .36, .22, 5)
def cestacolma_pane(M, c, r, h, d, n):
    M.cesta(c, r, h, manico=M.R.random() < .5); M.colmo('pane', (c[0], c[1]+h*.72, c[2]), r*.9, .05)
    for k in range(n): t = 2.4*k; q = r*.66*math.sqrt(k/max(1, n-1)); M.pagnotta((c[0]+q*math.cos(t), c[1]+h*.78+(.10*(1-k/n) if n > 7 else .04*(k == 0)), c[2]+q*math.sin(t)), d*M.R.uniform(.9, 1.1))
def pesci(M, w, d, h, o):
    R = M.R; bene = o > .5
    def bassa(a, b, r, n):
        M.cesta((a, h, b), r, .10); [M.foglia('cavolo', (a+r*.6*math.cos(t), h+.085, b+r*.6*math.sin(t)), t, r*.62, r*.24, .3, .25, (.45, .75, .35), .2) for t in np.linspace(0, 5.6, 7)]; M.colmo('pesci', (a, h+.082, b), r*.92, .045)
        for k in range(n): t = R.uniform(0, 6.3); q = r*.72*math.sqrt(R.random()); M.pesce((a+q*math.cos(t), h+.10+.03*(1-q/r), b+q*math.sin(t)), R.uniform(.11, .17), R.uniform(0, 6.3), R.uniform(-.15, .15), R.uniform(.9, 1.35))
    bassa(-w/2+.31, d*.66, .27, 13); bassa(-w/2+.24, d*.18, .19, 8); bassa(.12, d*.76, .21, 11); bassa(w/2-.22, d*.60, .18, 8)
    for i in range(4): M.pesce((-.10+R.uniform(-.03, .03), h+.02+.05*(i % 2), d*(.14+.10*i)), R.uniform(.46, .58), R.uniform(-.12, .12)+(0 if bene else R.uniform(-.4, .4)), .02, R.uniform(.85, 1.1), .085)
    M.polpo((w/2-.52, h, d*.70), .22); M.polpo((w/2-.30, h, d*.20), .19)
    P = M.F(w/2-.62, 0, d*.16); M.m.tornito('legno', (P[0], P[2]), [(.20, h), (.235, h+.24), (.215, h+.24), (.20, h+.17), (0, h+.17)], 16, (.50, .40, .30)); [M.m.tornito('ferro', (P[0], P[2]), [(r, h+y), (r+.012, h+y+.002), (r+.012, h+y+.03), (r, h+y+.032)], 16, (.2, .18, .16)) for r, y in ((.207, .05), (.226, .17))]
    M.sacco((-w/2+.30, 0, d*.60), .18, .46, 'sacco', None, (2.1, 2.2, 2.3)); M.sacco((-w/2+.72, 0, d*.62), .17, .42, 'pesci'); M.sacco((.35, 0, d*.45), .18, .52)
    for y in range(4): t = np.linspace(0, 2*math.pi, 13); r = .17-.012*y; M.corda([(-.02+r*math.cos(x), .018+.030*y, d+.14+r*math.sin(x)) for x in t], .015, 'sacco', (.8, .75, .6))
    if not bene: rovesciata(M, (-w/2-.02, 0, d+.05), .17, .14, .9, ('pesci', .05, (1, 1, 1), .5), 0); [M.pesce((-w/2+.25+R.uniform(-.2, .3), .012, d+.28+R.uniform(-.15, .25)), .14, R.uniform(0, 6)) for _ in range(9)]
def stoffe(M, w, d, h, o):
    R = M.R; bene = o > .5; n = max(3, int(w*.62/.42))
    for i in range(n):
        for j in range(2): M.pezze((-w/2+.26+.44*i, h, d*(.72-.46*j)), (R.randint(2, 4) if j == 0 else R.randint(3, 5)), .40, .33, 0 if bene else R.uniform(-.25, .25), .008 if bene else .035)
    for i in range(4): M.rotolo((w/2-.72+.21*i, h, d*.93-(0 if bene else R.uniform(0, .10))), -math.pi/2, .62, R.uniform(.17, .20))
    for i in range(3): M.rotolo((w/2-.60+.20*i, h+.17, d*.88), -math.pi/2, .56, R.uniform(.15, .18))
    t = R.choice(LANE[:3]); M.telo((-w/2+.92 if n > 3 else -.1, h+.14, d), .46, 1.55, tuple(x*1.7 for x in t), 0) if R.random() < .75 else None
    M.lastra('assi', (0, .20, d*.45), w*.72, d*.6, .035, 0, (.62, .58, .55), .1)
    for i in range(6): M.rotolo((-w*.30+.23*i, .235, d*.78), -math.pi/2, .52, R.uniform(.19, .22))
    for i in range(4): M.rotolo((-w*.25+.23*i, .42, d*.74), -math.pi/2, .5, R.uniform(.17, .20))
    for a, b in ((-w/2-.02, d+.16), (-w/2+.42, d+.24)): M.cesta((a, 0, b), .19, .30); k = R.choice(LANE); M.colmo('lana', (a, .25, b), .19, .13, tuple(x*1.7 for x in k)); [M.foglia('lana', (a, .33, b), R.uniform(0, 6.3), .26, .10, 1.1, .25, tuple(x*1.7 for x in k), .3) for _ in range(3)]
    M.sacco((w/2+.05, 0, d*.55), .18, .50)
def terraglie(M, w, d, h, o):
    R = M.R; bene = o > .5; VI = [(.045, .085, .035), (.055, .10, .05), (.19, .145, .05)]
    for i in range(int(w/.21)): M.vaso((-w/2+.13+.21*i, h, d*.15), R.uniform(.26, .46), R.randrange(3), col=R.choice(COTTO+COTTO+VI[:2]))
    for i in range(int(w/.19)): M.vaso((-w/2+.12+.19*i+R.uniform(-.02, .02), h, d*.42+R.uniform(-.03, .03)), R.uniform(.14, .25), R.randrange(3), col=R.choice(COTTO+COTTO+VI))
    for i in range(int(w*.6/.24)): M.scodella((-w*.18+.25*i, h, d*.68), R.uniform(.17, .24), R.randint(3, 6))
    for i in range(int(w/.15)): M.vaso((-w/2+.08+.15*i, h, d*.91), R.uniform(.07, .14), 1+R.randrange(2)) if R.random() < .72 else None
    M.candele((-w/2+.08, h, d*.60), .12, .28, 10); M.candele((-w/2+.10, h, d*.78), -.05, .28, 10)
    M.cesta((w/2-.22, h, d*.60), .16, .13, manico=True); M.colmo('paglia', (w/2-.22, h+.11, d*.60), .15, .03); M.tondi('lana', (w/2-.22, h+.12, d*.60), .11, .02, 11, .052, [(2.0, 1.75, 1.45), (1.7, 1.2, .8)], .78)
    for i in range(8): M.vaso((-w/2+.24+.26*(i % 8)*w/2.3, 0, d*(.30+.32*(i % 2))), R.uniform(.38, .62), R.randrange(3), col=R.choice(COTTO+COTTO+VI))
    M.cesta((-w/2+.16, 0, d+.18), .20, .25, manico=True); [M.scodella((-w/2+.16+x, .16+y, d+.18+z), .17, 3) for x, z, y in ((-.07, 0, 0), (.08, .03, .02))]
    for a, b, k in ((-w/2+.47, d+.10, .30), (-w/2+.63, d+.24, .22), (-w/2+.75, d+.06, .34), (.08, d+.22, .19)): M.vaso((a, 0, b), k, R.randrange(3))
    if not bene: M.sacco((-w/2-.14, 0, d*.5), .17, .50); [M.foglia('paglia', (R.uniform(-w/2, w/2), .010, d+R.uniform(.05, .6)), R.uniform(0, 6), .22, .08, .02, .03) for _ in range(8)]; M.cesta((w/2+.10, 0, d*.75), .18, .28); M.colmo('paglia', (w/2+.10, .24, d*.75), .17, .06)

MERCI = dict(ortaggi=ortaggi, pani=pani, pesci=pesci, stoffe=stoffe, terraglie=terraglie)
class Vuoto:       # le vecchie merci si disegnano a vuoto: consumano le stesse estrazioni, cosi' piazze e botteghe restano dove sono
    def __getattr__(s, k): return lambda *a, **q: None
