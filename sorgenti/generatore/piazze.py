"""Che cosa sta nelle piazze, secondo il loro mestiere: ortaggi, pane e grano alle Erbe; pesce, bottai e reti ai Pesci; canapa, bilancia e banco del cambio in piazza Colombo; banchi e panche alla Maddalena, notaio e panche al Brandale.
I mestieri sono documentati (Abate, statuti, atti: ricerca/confronto.md); forma, numero e posto degli arredi sono ipotetici. I banchi si montavano al mattino: tavole su cavalletti e tende di tela greggia, senza niente di fisso.
Tutto si dispone da solo: ogni oggetto cerca nel poligono della piazza un posto lontano da case, porte, pozzi, alberi e dagli altri oggetti, lasciando sempre il passaggio."""
import legname
import math, random, numpy as np
from shapely.geometry import Point, Polygon, LineString
from shapely import affinity
from maglia import telaio, stessa
from teloni import telone
import banchi

LEGNI = [(.62, .50, .40), (.52, .42, .33), (.72, .60, .48), (.46, .38, .31)]
TELE = [(.86, .80, .68), (.80, .72, .58), (.90, .86, .76), (.62, .34, .26), (.44, .50, .52), (.70, .58, .36)]      # greggio, e poche tinte da robbia, guado e reseda

def rovescio(X, e=.008):
    """il dietro di una faccia, scostato di pochi millimetri: le superfici si disegnano da tutt'e due i lati e due tinte sullo stesso piano sfarfallano"""
    n = np.cross(np.subtract(X[1], X[0]), np.subtract(X[2], X[0])); n = n/np.linalg.norm(n)*e; return [tuple(np.subtract(p, n)) for p in stessa(X)]
def palla(m, mat, p, r, col, sy=.6, sx=1.0, th=0.0, lati=7):
    """sasso, pagnotta, cavolo o pesce: un ellissoide"""
    c, s = math.cos(th), math.sin(th); P = [[None]*lati for _ in range(4)]; N = 4
    f = lambda i, j: (lambda a, t: (lambda x, z: (p[0]+x*c-z*s, p[1]+r*sy*math.sin(a), p[2]+x*s+z*c))(r*sx*math.cos(a)*math.cos(t), r*math.cos(a)*math.sin(t)))(-math.pi/2+math.pi*i/N, 2*math.pi*j/lati)
    for i in range(N):
        for j in range(lati):
            a, b, d, e = f(i, j), f(i, j+1), f(i+1, j+1), f(i+1, j); nn = lambda q: tuple((np.array(q)-p)/max(1e-6, np.linalg.norm(np.array(q)-p)))
            if i > 0: m.tri(mat, a, d, b, col, -1, (nn(a), nn(d), nn(b)))
            if i < N-1: m.tri(mat, a, e, d, col, -1, (nn(a), nn(e), nn(d)))

# ---- merci: su un tavolo largo w e profondo d, piano a quota y. F(a, y, b)
def ortaggi(s, F, w, y, d, R):
    n = max(3, int(w/.42))
    for i in range(n):
        a = -w/2+w*(i+.5)/n; col, r, e = R.choice([((.30, .42, .18), .085, .85), ((.46, .52, .24), .08, .8), ((.62, .30, .16), .035, .8), ((.74, .70, .56), .045, .9), ((.42, .20, .26), .04, .9), ((.66, .52, .20), .045, .85)])     # cavoli, verze, carote, rape, cipolle, mele
        c = F(a, 0, d*.5); s.m.tornito('legno', (c[0], c[2]), [(.12, y), (.17, y+.10), (.18, y+.11), (.16, y+.11), (.13, y+.05), (0, y+.05)], 9, (.90, .74, .50))
        for k in range(5 if r > .06 else 11): t = 2.4*k; q = .115*math.sqrt(k/(5 if r > .06 else 11)); g = F(a+q*math.cos(t), y+.10+R.uniform(0, .03), d*.5+q*math.sin(t)); palla(s.m, 'stoffa', g, r, tuple(x*R.uniform(.85, 1.1) for x in col), e, 1, t, 6)
def pani(s, F, w, y, d, R):
    for i in range(int(w/.25)):
        for j in range(2):
            if R.random() < .12: continue
            a = -w/2+.13+.25*i; k = R.uniform(.85, 1.1); palla(s.m, 'stoffa', F(a, y+.045, d*(.3+.4*j)), .105, (.66*k, .44*k, .22*k), .5, R.choice([1, 1, 1.3]), 0, 8)
def pesci(s, F, w, y, d, R):
    for i in range(int(w/.11)):
        a = -w/2+.07+.11*i; k = R.uniform(.7, 1.05); col = R.choice([(.52, .56, .60), (.44, .50, .56), (.62, .42, .36), (.58, .58, .54)]); L = R.uniform(.10, .19); p = F(a, y+.025, d*R.uniform(.42, .58)); q = F(a, y+.025, d*.5+1); th = math.atan2(q[2]-F(a, 0, d*.5)[2], q[0]-F(a, 0, d*.5)[0]); palla(s.m, 'stoffa', p, .036, tuple(x*k for x in col), .62, L/.036, th+R.uniform(-.25, .25), 6)
        t = F(a, y+.025, d*.5); v = np.array([math.cos(th), 0, math.sin(th)]); e = np.array(p)-v*L; z = np.array([-v[2], 0, v[0]])*.035; s.m.tri('stoffa', tuple(e+v*.03+[0, .012, 0]), tuple(e-v*.045+z+[0, .012, 0]), tuple(e-v*.045-z+[0, .012, 0]), tuple(x*k*.8 for x in col), -1, ((0, 1, 0),)*3)
def stoffe(s, F, w, y, d, R):
    for i in range(int(w/.36)):
        a = -w/2+.2+.36*i; h = y
        for j in range(R.randint(2, 5)): t = R.uniform(.045, .07); c = R.choice(TELE+[(.42, .20, .18), (.24, .30, .38)]); o = R.uniform(-.02, .02); s.m.box('stoffa', F, a-.15+o, a+.15+o, h, h+t, d*.18, d*.84, c); h += t
def terraglie(s, F, w, y, d, R):
    for i in range(int(w/.24)):
        a = -w/2+.14+.24*i; p = F(a, 0, d*R.uniform(.3, .7)); s.orcio((p[0], p[2]), y, R.uniform(.18, .34))
def monete(s, F, w, y, d, R):
    s.m.box('stoffa', F, -w/2+.02, w/2-.02, y, y+.012, .04, d-.02, (.13, .20, .12)); s.m.box('stoffa', F, -w/2+.02, w/2-.02, y-.24, y+.01, d-.015, d+.005, (.13, .20, .12))      # il tappeto verde del banchiere
    s.m.box('legno', F, .22, .62, y+.012, y+.16, .16, .44, (.44, .34, .26)); s.m.box('stoffa', F, -.55, -.20, y+.012, y+.05, .18, .44, (.60, .44, .28)); s.m.box('marmo', F, -.52, -.22, y+.05, y+.055, .20, .42, (.92, .88, .78))
    for k in range(9): p = F(-.05+.055*(k % 3), 0, .36+.055*(k//3)); s.m.tornito('ferro', (p[0], p[2]), [(.02, y+.012), (.02, y+.02+.006*(k*7 % 5)), (0, y+.02+.006*(k*7 % 5))], 7, (.9, .78, .42))
def candele(s, F, w, y, d, R):
    col = (.86, .76, .52)
    for i in range(int(w/.30)):       # fasci di candele coricate, e ceri ritti in un ceppo
        a = -w/2+.17+.30*i
        if i % 3 == 1:
            s.m.box('legno', F, a-.12, a+.12, y, y+.07, d*.35, d*.62, LEGNI[1])
            for k in range(3): p = F(a-.07+.07*k, 0, d*.48); s.m.tornito('stoffa', (p[0], p[2]), [(.016, y+.05), (.014, y+.30+.05*k), (0, y+.31+.05*k)], 7, col)
        else:
            for k in range(9): j = k % 5; q = F(a-.055+.028*j, y+.016+.026*(k//5), d*.22); e = F(a-.055+.028*j, y+.016+.026*(k//5), d*.74); s.asta(q, e, .013, 'stoffa', tuple(x*R.uniform(.92, 1.05) for x in col))
MERCI = dict(candele=candele, ortaggi=ortaggi, pani=pani, pesci=pesci, stoffe=stoffe, terraglie=terraglie, monete=monete)

def tavolo(s, F, w, d, h, col):
    """tavole su due cavalletti"""
    n = 4
    for i in range(n): s.m.box('legno', F, -w/2, w/2, h-.045, h, d*i/n+.008, d*(i+1)/n-.004, tuple(x*(.9+.05*(i*3 % 4)) for x in col), -1, True)
    for a in (-w/2+.28, w/2-.28):
        s.m.box('legno', F, a-.04, a+.04, h-.12, h-.045, .06, d-.06, col)
        for e, b in ((-1, .12), (1, d-.12)): legname.palo(s.m, F(a+.04*e, h-.06, b), F(a-.06*e, -.05, b+e*.15), .034, random.Random(repr(F(a, 0, b))), tuple(x*.85 for x in col), .012)
        s.asta(F(a, h*.42, .07), F(a, h*.42, d-.07), .02, 'legno', tuple(x*.8 for x in col))
def banco(s, F, tipo, R, tenda=True, w=2.3, d=.85):
    """banco di mercato: il cliente sta dalla parte di b positivo, chi vende dietro"""
    s.banchi.append((tipo, F(0, 0, -.42), F(0, 0, d+.42), F(.62, 0, d+.40)))      # chi vende e chi compra (mercato.json)
    col = R.choice(LEGNI); h = .80; tavolo(s, F, w, d, h, col)
    if tipo in banchi.MERCI:
        vero = s.m, s.asta; s.m = banchi.Vuoto(); s.asta = lambda *a, **k: None; MERCI[tipo](s, F, w, h, d, R); s.m, s.asta = vero; del s.asta
        T_ = random.Random('merce'+repr(F(0, 0, 0))); banchi.MERCI[tipo](banchi.Mano(s.m, F, T_), w, d, h, T_.random())
    else: MERCI[tipo](s, F, w, h, d, R)
    if tenda:
        a, b0, b1, yd, ya = w/2+.12, -.85, d+.35, 2.62, 2.18
        _ = R.choice(TELE[:3]) if R.random() < .72 else R.choice(TELE[3:])
        T = random.Random(repr(F(0, 0, 0))); capo = lambda e, y, b: (e*(a+T.uniform(-.07, .05)), y+T.uniform(-.13, .11), b+T.uniform(-.05, .05)); D = [capo(e, yd, b0) for e in (-1, 1)]; A = [capo(e, ya, b1-.08) for e in (-1, 1)]
        for i_, q in enumerate(D+A): e_ = -1 if q[0] < 0 else 1; r_ = T.uniform(.036, .048); legname.palo(s.m, F(q[0]+e_*T.uniform(.02, .16), -.1, q[2]+(T.uniform(-.16, .02) if i_ < 2 else T.uniform(-.02, .18))), F(q[0], q[1]+T.uniform(.10, .26), q[2]), r_, T); legname.legatura(s.m, F(q[0], q[1], q[2]+.02), np.subtract(F(0, 1, 0), F(0, 0, 0)), r_+.012, T)
        for q in (D, A): legname.palo(s.m, F(q[0][0]-T.uniform(.10, .24), q[0][1], q[0][2]+.055), F(q[1][0]+T.uniform(.10, .24), q[1][1], q[1][2]+.055), T.uniform(.028, .036), T)
        telone(s, F, [(q[0], q[1]+.02, q[2]+.03) for q in D], [(q[0], q[1]+.02, q[2]+.03) for q in A], T, T.uniform(.18, .36), T.uniform(.10, .20), .16, T.uniform(.16, .30), .16)
    s.conta('banchi')
def panca(s, F, R, w=1.7, pietra=False):
    if pietra: s.m.box('pietra', F, -w/2, w/2, .36, .47, -.22, .22, (.84, .80, .74), -1, True); [s.m.box('pietra', F, a-.13, a+.13, -.2, .36, -.17, .17, (.76, .72, .66)) for a in (-w/2+.3, w/2-.3)]
    else: col = R.choice(LEGNI); s.m.box('legno', F, -w/2, w/2, .41, .46, -.16, .16, col, -1, True); [s.asta(F(a, .42, b*.6), F(a+e, -.05, b), .028, 'legno', col) for a, e in ((-w/2+.22, -.07), (w/2-.22, .07)) for b in (-.15, .15)]
    s.conta('panche')
def stadera(s, F, R):
    """la bilancia pubblica: treppiede, braccio di ferro, piatto da una parte e romano dall'altra"""
    col = (.50, .41, .33); H = 2.45; [s.asta(F(.95*math.cos(t), -.05, .95*math.sin(t)), F(.03*math.cos(t), H, .03*math.sin(t)), .045, 'legno', col) for t in (.3, 2.4, 4.5)]
    s.asta(F(0, H-.06, 0), F(0, 1.86, 0), .014); s.asta(F(-.34, 1.83, 0), F(1.05, 1.89, 0), .020); p = F(.62, 0, 0); s.asta(F(.62, 1.86, 0), F(.62, 1.62, 0), .008); palla(s.m, 'ferro', F(.62, 1.55, 0), .085, (.2, .19, .18), 1)
    for t in (0, 2.1, 4.2): s.asta(F(-.34, 1.83, 0), F(-.34+.30*math.cos(t), .60, .30*math.sin(t)), .007)
    p = F(-.34, 0, 0); s.m.tornito('ferro', (p[0], p[2]), [(.0, .55), (.28, .57), (.33, .61), (.31, .61), (0, .59)], 14, (.52, .40, .24)); s.sacco((p[0], p[2]), .59, .19, .46); s.conta('bilance')
def stanga(s, F, R, w=3.2):
    """sbarra per legare i muli, con la mangiatoia"""
    col = R.choice(LEGNI); [s.m.box('legno', F, a-.06, a+.06, -.3, 1.12, -.06, .06, col) for a in (-w/2, 0, w/2)]; s.asta(F(-w/2-.2, 1.04, 0), F(w/2+.2, 1.04, 0), .045, 'legno', col)
    for b0, b1, y0, y1 in ((.25, .75, .36, .42), (.25, .29, .42, .66), (.71, .75, .42, .66)): s.m.box('legno', F, -w/2+.3, w/2-.5, y0, y1, b0, b1, col)
    for a in (-w/2+.3, w/2-.54): s.m.box('legno', F, a, a+.04, .42, .66, .25, .75, col); s.m.box('legno', F, a, a+.10, -.1, .36, .34, .66, col)
    s.m.box('stoffa', F, -w/2+.36, w/2-.56, .42, .58, .30, .70, (.62, .54, .30)); s.conta('stanghe')
def bottaio(s, F, R):
    """banco del bottaio all'aperto: una botte in lavoro senza coperchio, doghe in piedi, cerchi appesi"""
    col = LEGNI[2]; c = F(0, 0, 0); r = .42
    for k in range(18):
        t0, t1 = 2*math.pi*k/18+.01, 2*math.pi*(k+1)/18-.01; e = 1.0+R.uniform(-.03, .05); A, B = [(F(q*math.cos(t), y, q*math.sin(t))) for q, y, t in ((r*.9, 0, t0), (r*.9, 0, t1))]; C, D = [F(q*math.cos(t), y, q*math.sin(t)) for q, y, t in ((r*1.16, e, t1), (r*1.16, e, t0))]; k_ = R.uniform(.85, 1.1); s.m.quad('legno', A, D, C, B, tuple(x*k_ for x in col)); s.m.quad('legno', *rovescio([A, D, C, B], .022), tuple(x*k_*.55 for x in col))
    for y, q in ((.18, .955), (.42, 1.02)): s.m.tornito('ferro', (c[0], c[2]), [(r*q-.01, y-.022), (r*q+.018, y-.02), (r*q+.024, y+.02), (r*q-.005, y+.022)], 18, (.18, .16, .15))
    for k in range(16): a = 1.25+.075*(k % 8); s.asta(F(a+R.uniform(-.02, .02), -.03, .30+.10*(k//8)), F(a+R.uniform(-.04, .04), 1.05, -.05+.08*(k//8)), .028, 'legno', tuple(x*R.uniform(.8, 1.1) for x in col))      # doghe appoggiate al cavalletto
    s.m.box('legno', F, 1.12, 1.95, .80, .88, -.14, -.05, LEGNI[1]); [s.m.box('legno', F, a-.04, a+.04, -.1, .80, -.14, -.05, LEGNI[1]) for a in (1.18, 1.89)]
    for k in range(4): p = F(-.95, 0, .1+.05*k); q = .34-.03*k; s.m.tornito('ferro', (p[0], p[2]), [(q-.012, .01+.035*k), (q, .01+.035*k), (q, .04+.035*k), (q-.012, .04+.035*k)], 16, (.20, .18, .16))
    s.conta('bottai')
def reti_al_sole(s, F, R):
    """reti ad asciugare su due pali: festoni di canapa scura"""
    w = 4.2; col = (.50, .42, .34); [s.asta(F(a, -.2, 0), F(a, 2.25, 0), .05, 'legno', col) for a in (-w/2, w/2)]; s.asta(F(-w/2-.2, 2.12, 0), F(w/2+.2, 2.12, 0), .035, 'legno', col)
    f = lambda u, v: F(-w/2+.15+(w-.3)*u, 2.12-v*(1.55+.16*math.sin(u*9)), .06*math.sin(u*23)*v+.28*v*v); K, J = 26, 12
    for e in (0, 1):
        for i in range(-J, K+1):
            P = [f(min(1, max(0, (i+(j if not e else J-j))/K)), j/J) for j in range(J+1) if 0 <= i+(j if not e else J-j) <= K]
            for a, b in zip(P, P[1:]): s.asta(a, b, .0045, 'legno', (.40, .30, .22))
    for i in range(12): palla(s.m, 'stoffa', f(i/11, 1), .035, (.60, .46, .32), .8, 1, 0, 6)      # sugheri
    s.conta('reti')
def chiapa(s, F, R):
    """la chiapa dei pesci: tettoia chiusa da un muretto, coi lastroni dove si esponeva il pescato (Abate); dentro entrava solo chi vendeva"""
    a, b, PI = 3.4, 1.9, (.86, .83, .78)
    for x in (-a, 0, a):
        for z in (-b, b): s.m.box('pietra', F, x-.22, x+.22, -1.2, 2.65, z-.22, z+.22, PI); s.m.box('pietra', F, x-.28, x+.28, 2.65, 2.78, z-.28, z+.28, PI)
    for z in (-b, b): s.m.box('legno', F, -a-.35, a+.35, 2.78, 2.98, z-.11, z+.11, LEGNI[1])
    for z in (-b, b): [s.m.box('pietra', F, x0, x1, -1.2, .86, z-.16, z+.16, PI) for x0, x1 in ((-a, -.1), (.1, a))]; s.m.box('marmo', F, -a+.25, a-.25, .86, .93, z-.40, z+.40, (.80, .82, .82), -1, True)
    s.m.box('pietra', F, -a-.16, -a+.16, -1.2, .95, -b, b, PI); s.m.box('pietra', F, a-.16, a+.16, -1.2, .95, .55, b, PI)       # un solo ingresso, sul fianco
    y0, y1, ea, eb = 2.98, 4.05, a+.55, b+.6; T_ = lambda x, y, z: F(x, y, z)
    for X in ([T_(-ea, y0, eb), T_(ea, y0, eb), T_(ea-1.6, y1, 0), T_(-ea+1.6, y1, 0)], [T_(ea, y0, -eb), T_(-ea, y0, -eb), T_(-ea+1.6, y1, 0), T_(ea-1.6, y1, 0)], [T_(ea, y0, eb), T_(ea, y0, -eb), T_(ea-1.6, y1, 0)], [T_(-ea, y0, -eb), T_(-ea, y0, eb), T_(-ea+1.6, y1, 0)]):
        n = np.cross(np.subtract(X[1], X[0]), np.subtract(X[2], X[0])); X = X if n[1] > 0 else X[::-1]; G = [(p[0], p[1]-.07, p[2]) for p in X][::-1]
        if len(X) == 4: s.m.quad('tetto', *X, (.92, .92, .94)); s.m.quad('legno', *G, (.42, .34, .28))
        else: s.m.tri('tetto', *X, (.92, .92, .94)); s.m.tri('legno', *G, (.42, .34, .28))
    for z, e in ((-b, -1), (b, 1)): G = lambda x, y, d, z=z: F(x, y, z-.36+d); pesci(s, G, 2*a-.7, .93, .72, R)
    s.conta('chiapa')

def arreda(s, piazze, case, tree, fissi):
    """piazze: poligoni in metri; fissi: [(x, z, raggio)] di pozzi e alberi"""
    # davanti a una porta e in mezzo a un vicolo che sbocca in piazza non si mette niente
    import interni; from dati import STRADE, M; porte_id = {s.id[n, k]: n for n in ('porta', 'bottega', 'portale', 'retro') for k in range(s.var[n])}; vani = [Point(l[1]+math.sin(l[4])*-.7, l[3]-math.cos(l[4])*.7) for l in s.L if l[0] in porte_id]+[Point(q['c']) for q in interni.PRESE]
    from shapely.strtree import STRtree; vani = STRtree([p.buffer(.5) for p in vani]); vicoli = STRtree([LineString([M(p) for p in l]).buffer(.55) for w, l in STRADE if w and w < 3.6 and len(l) > 1])
    from shapely.ops import unary_union
    T = s.T; s.dove = []; s.banchi = []; R = random.Random(1525); presi = [Point(x, z).buffer(r) for x, z, r in fissi]
    def libera(i): p = piazze[i]; v = [case[k] for k in tree.query(p.buffer(6))]; return p.buffer(.5).difference(unary_union(v).buffer(.01)) if v else p, unary_union(v)
    def metti(i, f, w, d, mur, ang=None, aria=1.5, verso=None, n=500, disl=.6):
        """cerca il posto: impronta w x d, a 'mur' metri dalle case (o quasi contro il muro se mur < 0: |mur|), 'aria' metri dagli altri; ang: angolo, None = lato lungo della piazza; verso: punto cui rivolgersi"""
        P, C = libera(i); q = np.array(P.minimum_rotated_rectangle.exterior.coords) if P.geom_type == 'Polygon' else np.array(max(P.geoms, key=lambda g: g.area).minimum_rotated_rectangle.exterior.coords); L = [q[1]-q[0], q[2]-q[1]]; l = max(L, key=lambda v: np.hypot(*v)); asse = math.atan2(l[1], l[0]); x0, z0, x1, z1 = P.bounds; cen = P.centroid; best = None
        for _ in range(n):
            x, z = R.uniform(x0, x1), R.uniform(z0, z1); o = Point(x, z)
            if not P.contains(o): continue
            if mur < 0:        # schiena al muro piu' vicino
                if C.is_empty: continue
                v = C.exterior.interpolate(C.exterior.project(o)) if C.geom_type == 'Polygon' else min((g.exterior.interpolate(g.exterior.project(o)) for g in C.geoms), key=o.distance); e = np.array([x-v.x, z-v.y]); D = np.hypot(*e)
                if D < 1e-3: continue
                nn = e/D; x, z = v.x+nn[0]*(-mur+d/2), v.y+nn[1]*(-mur+d/2); o = Point(x, z); t = math.atan2(nn[1], nn[0])-math.pi/2
            else: t = (asse if ang is None else ang)+R.choice([0, math.pi])+R.uniform(-.10, .10)
            if verso is not None: t = math.atan2(verso[1]-z, verso[0]-x)-math.pi/2+R.uniform(-.15, .15)
            g = affinity.translate(affinity.rotate(Polygon([(-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2)]), t, origin=(0, 0), use_radians=True), x, z)
            if not P.buffer(.8).contains(g) or C.distance(g) < (abs(mur)-.25 if mur < 0 else mur) or any(k.distance(g) < aria for k in presi): continue
            h = [float(T(*p)) for p in list(g.exterior.coords)[:4]+[(x, z)]]
            if max(h)-min(h) > disl or min(h) < .5: continue
            c = o.distance(cen)*.05+(max(h)-min(h))*3+R.random()*.6
            if (best is None or c < best[0]) and not len(vani.query(g, predicate='intersects')) and not len(vicoli.query(g, predicate='intersects')): best = (c, x, z, t, g, min(h)*.5+h[4]*.5)
        if best is None: s.conta('senza posto'); print('  senza posto', i, w, d, mur, aria); return None
        _, x, z, t, g, y = best; presi.append(g); u = np.array([math.cos(t), math.sin(t)]); v = np.array([-u[1], u[0]]); F0 = telaio((x, y, z), u, v); s.m = s.MM
        if f: m = s.m; F1 = lambda a, yy, b: F0(a, yy, b-d/2 if f.__name__ == 'b_' else b); s.y0 = y; f(F1)
        s.dove.append((i, f.__name__ if f else '', round(float(x), 1), round(float(z), 1))); return x, y, z, u, v
    class Quota:       # i torniti chiedono la quota assoluta: qui il suolo e' zero
        def __init__(q, m, y): q.m, q.y = m, y
        def __getattr__(q, k): return getattr(q.m, k)
        def tinta(q, mat, a, i):       # i colori qui sopra sono scritti come si vedono: la stoffa li vuole lineari
            a = list(a)
            if mat == 'stoffa' and len(a) > i: a[i] = tuple(x**1.9 for x in a[i])
            return a
        def tornito(q, mat, c, prof, *a, **k): return q.m.tornito(mat, c, [(r, yy+q.y) for r, yy in prof], *q.tinta(mat, a, 1), **k)
        def tri(q, mat, *a, **k): return q.m.tri(mat, *q.tinta(mat, a, 3), **k)
        def quad(q, mat, *a, **k): return q.m.quad(mat, *q.tinta(mat, a, 4), **k)
        def box(q, mat, *a, **k): return q.m.box(mat, *q.tinta(mat, a, 7), **k)
    def con(f, bordo=False):
        def g(F): s.m = Quota(s.MM, s.y0); f(F); s.m = s.MM
        g.__name__ = 'b_' if bordo else 'c_'; return g
    B = lambda i, tipo, tenda=True, w=2.3, mur=2.3, aria=1.7, **k: metti(i, con(lambda F: banco(s, F, tipo, R, tenda, w), True), w+.4, 1.9 if tenda else 1.0, mur, aria=aria, **k)
    def merci(q, cosa, n, r=1.3, a0=0, b0=-1.0):
        """sacchi, ceste e botti attorno a un punto, dalla parte di chi vende"""
        if q is None: return
        x, y, z, u, v = q
        for k in range(n): a, b = a0+(k-(n-1)/2)*.62+R.uniform(-.08, .08), b0+R.uniform(-.12, .12); p = (x+u[0]*a+v[0]*b, z+u[1]*a+v[1]*b); s.posa(cosa if isinstance(cosa, str) else R.choice(cosa), p, float(T(*p)))
    def carretto(q):
        """il pezzo va da -.85 a 2 lungo il muro e da 0 a 1.05 in fuori: si centra nel riquadro. posa() vuole u con l'uscita a (u1, -u0), qui v = (-u1, u0): quindi -u"""
        a = (-q[3][0], -q[3][1]); s.posa('carretto', (q[0]-a[0]*.575-q[4][0]*.52, q[2]-a[1]*.575-q[4][1]*.52), q[1], a)
    s.stretto = None
    # le Erbe: file di banchi di ortolane, due di fornai, la bilancia e i sacchi del grano, il carretto e i muli dei mugnai
    for k, t in enumerate(['ortaggi', 'ortaggi', 'pani', 'ortaggi', 'ortaggi', 'pani', 'ortaggi', 'terraglie', 'ortaggi', 'ortaggi']): q = B(7, t, k % 3 != 1); merci(q, ['cesta', 'sacco'] if t == 'ortaggi' else 'sacco', 2)
    q = metti(7, con(lambda F: stadera(s, F, R)), 2.2, 2.2, 1.6); merci(q, 'sacco', 4, b0=1.4); metti(7, con(lambda F: stanga(s, F, R)), 3.6, 1.2, -.7, aria=1.2)
    q = metti(7, None, 3.2, 1.4, 1.6); q and carretto(q); [merci(metti(7, None, 1.4, .9, -.35, aria=.9), ['cesta', 'cesta', 'sacco'], 2, b0=0) for _ in range(4)]
    # i Pesci: la chiapa, i bottai, le reti
    metti(3, con(lambda F: chiapa(s, F, R)), 7.8, 4.8, 1.8, aria=1.4, n=4000, disl=1.3); [metti(3, con(lambda F: bottaio(s, F, R)), 3.4, 1.4, .8, aria=1.2, disl=.8) for _ in range(2)]
    for _ in range(2): q = metti(3, None, 1.4, 2.6, 1.0); q and s.posa('catasta', (q[0]-q[4][0]*1.2, q[2]-q[4][1]*1.2), q[1], (-q[3][0], -q[3][1]))
    metti(3, con(lambda F: reti_al_sole(s, F, R)), 4.8, .9, 1.0, aria=1.2, disl=.8); [merci(B(3, 'pesci', k == 0), 'cesta', 3) for k in range(2)]; [merci(metti(3, None, 1.6, .9, 1, aria=.9), t, 3, b0=0) for t in ('botte', 'cesta')]
    # piazza Colombo: canapa in balle, cordami, il banco del cambio, la bilancia della dogana, i muli
    q = B(6, 'monete', False, 1.6, 1.7, aria=1.4)
    for _ in range(3): q = metti(6, None, 1.7, 1.3, -.4, aria=1.2); q and s.posa('balle', (q[0]-q[4][0]*.5, q[2]-q[4][1]*.5), q[1], (-q[3][0], -q[3][1]))
    metti(6, con(lambda F: stadera(s, F, R)), 2.2, 2.2, 1.3, aria=1.3); metti(6, con(lambda F: stanga(s, F, R)), 3.6, 1.2, -.6, aria=1.2); q = metti(6, None, 3.2, 1.4, 1.3, aria=1.3); q and carretto(q)
    for t in (['corda'], ['cassa'], ['botte', 'cassa'], ['sacco'], ['corda']): merci(metti(6, None, 1.5, .9, -.35, aria=.8), t, 2, b0=0)
    # la Maddalena: ritrovo dei nobili, banchi di stoffe, panche attorno all'olmo
    [B(2, t, True) for t in ('stoffe', 'stoffe', 'terraglie', 'pani', 'stoffe')]; q = metti(2, None, 3.2, 1.4, 1.3); q and carretto(q); [merci(metti(2, None, 1.5, .9, -.35, aria=.9), t, 2, b0=0) for t in ('botte', ['cassa', 'cesta'])]; [metti(2, con(lambda F: panca(s, F, R)), 1.8, .4, -.3, aria=1) for _ in range(2)]; olmo = fissi[1]
    for t in (.4, 2.5, 4.6): x, z = olmo[0]+1.75*math.cos(t), olmo[1]+1.75*math.sin(t); y = float(T(x, z)); s.y0 = y; con(lambda F: panca(s, F, R, 1.7, True))(telaio((x, y, z), (-math.sin(t), math.cos(t)), (math.cos(t), math.sin(t))))
    # il Brandale: il notaio al suo tavolo, panche, un banco di pane
    metti(1, con(lambda F: (tavolo(s, F, 1.5, .7, .78, LEGNI[1]), monete(s, F, 1.5, .78, .7, R), panca(s, lambda a, y, b: F(a, y, b-.55), R, 1.3)), True), 1.7, 1.6, 1.4); [metti(1, con(lambda F: panca(s, F, R, 1.9, True)), 2.0, .5, -.3, aria=1.2) for _ in range(3)]; B(1, 'pani', True); merci(metti(1, None, 1.5, .9, -.35, aria=.8), ['botte', 'cesta'], 2, b0=0); q = metti(1, None, 3.2, 1.4, .9, aria=1.0); q and carretto(q)
    # il Duomo resta libero davanti alla facciata: due ceraie ai lati e panche di pietra. Altrove quello che serve a chi abita
    [metti(0, con(lambda F: banco(s, F, 'candele', R, True, 1.7), True), 2.1, 1.9, 1.6, aria=2) for _ in range(2)]; [metti(0, con(lambda F: panca(s, F, R, 1.9, True)), 2.0, .5, .6, aria=2.5) for _ in range(4)]
    for i in (4, 5, 8):
        if piazze[i].area > 90: B(i, R.choice(['ortaggi', 'pani']), True); q = metti(i, None, 3.2, 1.4, 1.2, aria=1.2); q and carretto(q)
        metti(i, con(lambda F: panca(s, F, R, 1.8, True)), 2.0, .5, -.3, aria=1.0); merci(metti(i, None, 1.5, .9, -.35, aria=.8), ['botte', 'cesta'], 2, b0=0)
    import json, os; from maglia import TMP
    def suolo(p, dx=0, dz=0): return [round(float(p[0]+dx), 2), round(float(T(p[0]+dx, p[2]+dz)), 2), round(float(p[2]+dz), 2)]
    M = []
    for t, chi, cl, lato in s.banchi: e = (lato[0]-cl[0], lato[2]-cl[2]); M.append(dict(t=t, v=suolo(chi), c=[suolo(cl, e[0]*k, e[1]*k) for k in (-1, 0, 1)]))
    json.dump(M, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'data', 'mercato.json'), 'w'), separators=(',', ':'))
    json.dump(s.dove, open(os.path.join(TMP, 'piazze.json'), 'w')); s.m = s.MM; print('piazze', {k: s.n[k] for k in ('banchi', 'panche', 'bilance', 'stanghe', 'bottai', 'reti', 'chiapa', 'senza posto') if k in s.n})
