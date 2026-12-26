"""Arredo delle strade: porte, imposte, botteghe, insegne, panni stesi, archivolti, ballatoi, edicole, merci. Tutto ipotetico, per analogia con altri borghi liguri."""
import json, math, os, random
import numpy as np
from shapely.geometry import LineString, Point, Polygon
from maglia import *
from teloni import telone
import panni, infissi, legname

LEGNI = [(.62,.50,.40),(.50,.40,.32),(.72,.60,.48),(.44,.36,.30),(.80,.68,.54)]
TELE = [(.93,.90,.82),(.88,.84,.74),(.96,.94,.90),(.72,.30,.22),(.32,.40,.52),(.80,.66,.38),(.55,.60,.44),(.86,.80,.70)]
F_ = (.16,.15,.14)
lin = lambda c: tuple(x**1.9 for x in c)      # TELE e' scritta come si vede; la stoffa vuole colori lineari (come in piazze.py), se no le pezze sembrano di polistirolo
class Contato(random.Random):
    """Random che conta le parole estratte. In semi_arredo.json c'e' il conto a cui stava ogni fronte: cosi' una casa in piu' o in meno non rimescola porte, merci e panni di tutte le altre"""
    n = 0; FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'semi_arredo.json')
    def random(s): s.n += 2; return super().random()
    def getrandbits(s, k): s.n += -(-k//32); return super().getrandbits(k)
    def salta(s, k):
        """si porta dov'era la sequenza al fronte k; un fronte nuovo ha un seme suo"""
        if not hasattr(s, 'SEMI'): s.reg = 'REGISTRA_SEMI' in os.environ; s.SEMI = {} if s.reg else json.load(open(s.FILE)); s.qui = (s.getstate(), s.n)
        if s.reg: s.SEMI[k] = s.n
        elif k in s.SEMI:
            st, n = s.qui; s.setstate(st); d = s.SEMI[k]-n; d > 0 and super().getrandbits(32*d); s.n = max(n, s.SEMI[k]); s.qui = (s.getstate(), s.n)
        else: s.setstate(random.Random('fronte'+k).getstate())
    def fine(s): s.salta('fine'); s.reg and json.dump(s.SEMI, open(s.FILE, 'w'), separators=(',', ':'))

class Arredo:
    def __init__(s, MM, T, seme=77): s.viste = []; s.m = s.MM = MM; s.T = T; s.R = Contato(seme); s.n = {}; s.L = []; s.nomi = []; s.stretto = None; s.fila = []; s.muto = False; s.su = {}; s.dentro = []; s.pareti = []; s.voltoni = []; s.tesi = []      # tesi: corde e archi gia' messi fra due case, (linea, quota bassa, quota alta)
    def conta(s, k): s.n[k] = s.n.get(k, 0)+1
    # ---- oggetti da terra: c = (x, z), y = quota del suolo
    def botte(s, c, y, h=.95, r=.34, col=None, piena=True):
        col = col or s.R.choice(LEGNI); s.m.tornito('legno', c, [(r*.80, y), (r*.94, y+h*.22), (r, y+h*.5), (r*.94, y+h*.78), (r*.80, y+h), (r*.72, y+h), (r*.72, y+h*.93), (0, y+h*.93)], 10, col)
        T = random.Random('botte'+str(s.n.get('botti', 0))); legno_ = T.random() < .6      # cerchi di nocciolo spaccato, a volte di ferro
        for q in ((.07, .115, .16, .26, .74, .84, .885, .93) if legno_ else (.10, .27, .73, .90)): w = r*(1-.8*(q-.5)**2)+.012+T.uniform(0, .004); z = .016 if legno_ else .02; q += T.uniform(-.004, .004); s.m.tornito('legno' if legno_ else 'ferro', c, [(w-.02, y+h*q-z), (w-.002, y+h*q-z*.8), (w+.003, y+h*q), (w-.002, y+h*q+z*.8), (w-.02, y+h*q+z)] if legno_ else [(w-.02, y+h*q-.022), (w, y+h*q-.02), (w, y+h*q+.02), (w-.02, y+h*q+.022)], 10, tuple(x*T.uniform(.85, 1.15) for x in (.44, .30, .19)) if legno_ else F_)
        s.conta('botti')
    def cassa(s, F, a, b, y, w, h, p, col=None):
        col = col or s.R.choice(LEGNI); s.m.box('legno', F, a-w/2, a+w/2, y, y+h, b, b+p, col)
        for e in (-1, 1): s.m.box('legno', F, a+e*(w/2-.05)-.035, a+e*(w/2-.05)+.035, y, y+h+.012, b+p, b+p+.018, tuple(x*.8 for x in col))
        for q in (.06, h-.08): s.m.box('legno', F, a-w/2, a+w/2, y+q-.03, y+q+.03, b+p, b+p+.014, tuple(x*.86 for x in col))
        s.conta('casse')
    def sacco(s, c, y, r=.24, h=.62):
        k = s.R.uniform(.8, 1.05); s.m.tornito('tela', c, [(r*.85, y), (r*1.08, y+h*.16), (r*1.02, y+h*.5), (r*.80, y+h*.78), (r*.30, y+h*.90), (r*.42, y+h), (0, y+h*.96)], 9, (k, k*.95, k*.85)); s.conta('sacchi')
    def cesta(s, c, y, r=.27):
        s.m.tornito('legno', c, [(r*.72, y), (r*.92, y+.16), (r, y+.27), (r*1.05, y+.29), (r*.95, y+.30), (r*.88, y+.22), (0, y+.22)], 10, (.98, .80, .52)); col = s.R.choice([(.48,.20,.11),(.55,.42,.14),(.24,.30,.12),(.42,.28,.16)])
        for k in range(9):
            t = 2.4*k; q = r*.75*math.sqrt(k/9); p = (c[0]+q*math.cos(t), c[1]+q*math.sin(t)); s.m.tornito('stoffa', p, [(.0, y+.20), (.065, y+.25), (.055, y+.31), (0, y+.33)], 5, col)
        s.conta('ceste')
    def orcio(s, c, y, h=.75):
        T = random.Random('orcio'+str(s.n.get('orci', 0))); r = h*T.uniform(.29, .35); p = T.uniform(.48, .64); b_ = T.uniform(.36, .50); col = s.R.choice([(.80, .46, .30), (.70, .42, .28), (.62, .50, .34), (.46, .40, .30)]); col = tuple(x*.62 for x in col); P_ = [(r*.52, y), (r*.60, y+h*.03), (r*.88, y+h*p*.52), (r*.99, y+h*p*.85), (r, y+h*p), (r*.95, y+h*(p+.10)), (r*.72, y+h*.83), (r*b_, y+h*.90), (r*b_*.98, y+h*.95), (r*(b_+.13), y+h*.985), (r*(b_+.12), y+h), (r*b_*.86, y+h*.99), (r*b_*.8, y+h*.9), (0, y+h*.86)]
        if T.random() < .4 or s.n.get('orci', 0) == 1:       # orcio da olio: spalla e bocca invetriate di verde, il corpo resta di terracotta
            s.m.tornito('coccio', c, P_[:6], 14, col); q_ = [(P_[5][0]+.002, P_[5][1]-h*.05)]+P_[5:]; s.m.tornito('invetriata', c, q_, 14, (1, 1, 1))
        else: s.m.tornito('coccio', c, P_, 14, col)
        if h > .3 and T.random() < .6:       # due anse a nastro, dal collo alla spalla
            t0 = T.uniform(0, 3.1)
            for e in (0, math.pi): t = t0+e; q = lambda rr, yy: (c[0]+rr*math.cos(t), yy, c[1]+rr*math.sin(t)); legname.tubo(s.m, 'coccio', [q(r*b_*.95, y+h*.93), q(r*(b_+.26), y+h*.955), q(r*(b_+.44), y+h*.90), q(r*(b_+.46), y+h*.82), q(r*.84, y+h*(p+.13))], h*.022, col, 6, False)
        s.conta('orci')
    def legnaia(s, F, a0, a1, b, y, h):
        """catasta contro il muro: teste dei ceppi in vista"""
        d = .13; col = .55
        for j in range(max(2, int(h/(d*.86)))):
            for i in range(int((a1-a0)/d)):
                a = a0+d*(i+.5+(j % 2)*.5); r = d*.5*s.R.uniform(.82, 1.0); yy = y+d*.5+j*d*.86; b1 = b+.55+s.R.uniform(-.05, .05); k = s.R.uniform(.7, 1.1); P = [(a+r*math.cos(t), yy+r*math.sin(t)) for t in (math.pi/3*q for q in range(6))]
                s.m.fan('legno', [F(p[0], p[1], b1) for p in P], (1.05*k, .85*k, .60*k)); [s.m.quad('legno', F(p[0], p[1], b), F(p[0], p[1], b1), F(q[0], q[1], b1), F(q[0], q[1], b), (.5*k, .42*k, .34*k)) for p, q in zip(P[1:4], P[2:5])]
        for a in (a0-.05, a1+.10): s.m.box('legno', F, a-.05, a+.05, y-.2, y+h+.25, b+.12, b+.22, (.5, .42, .34))
        s.conta('legnaie')
    def carretto(s, F, a, b, y):
        col = s.R.choice(LEGNI); B = s.m.box; B('legno', F, a-.85, a+.85, y+.62, y+.68, b+.12, b+.92, col); [B('legno', F, a-.85, a+.85, y+.68, y+.98, q, q+.035, col) for q in (b+.12, b+.885)]; [B('legno', F, a+.82, a+2.0, y+.60, y+.66, q, q+.05, col) for q in (b+.2, b+.79)]; B('legno', F, a+1.6, a+1.66, y, y+.62, b+.22, b+.27, col)
        for q in (b+.03, b+1.01):
            for k in range(14):
                t0, t1 = 2*math.pi*k/14, 2*math.pi*(k+1)/14; P = lambda t, r, d: F(a+r*math.cos(t), y+.48+r*math.sin(t), q+d)
                for d, o in ((-.03, 1), (.03, 0)): X = [P(t0, .40, d), P(t1, .40, d), P(t1, .48, d), P(t0, .48, d)]; s.m.quad('legno', *(X[::-1] if o else X), (.5, .4, .32)); s.m.quad('legno', *(X if o else X[::-1]), (.5, .4, .32))
                s.m.quad('ferro', P(t0, .48, -.03), P(t0, .48, .03), P(t1, .48, .03), P(t1, .48, -.03), F_); s.m.quad('ferro', P(t1, .48, -.03), P(t1, .48, .03), P(t0, .48, .03), P(t0, .48, -.03), F_)
            for k in range(8):
                t = math.pi*k/8; e = .02
                X = [F(a+.42*math.cos(t)-e*math.sin(t), y+.48+.42*math.sin(t)+e*math.cos(t), q), F(a+.42*math.cos(t)+e*math.sin(t), y+.48+.42*math.sin(t)-e*math.cos(t), q), F(a-.42*math.cos(t)+e*math.sin(t), y+.48-.42*math.sin(t)-e*math.cos(t), q), F(a-.42*math.cos(t)-e*math.sin(t), y+.48-.42*math.sin(t)+e*math.cos(t), q)]; s.m.quad('legno', *X, (.55, .44, .35)); s.m.quad('legno', *X[::-1], (.55, .44, .35))
        for k in range(s.R.randint(1, 3)): q = F(a-.5+.5*k, 0, b+.5); s.sacco((q[0], q[2]), y+.68, .22, .5)
        s.conta('carretti')
    # ---- appesi alle pareti: F(s, y, d)
    def porta(s, F, o, y):
        s0, s1, ys = o['s0'], o['s1'], o['ys']; m = s.m; c = (s0+s1)/2; d = -.30; w = s1-s0; col = tuple(x*.55 for x in s.R.choice(LEGNI))
        T = random.Random('soglia'+str(s.n.get('soglie', 0))); s.conta('soglie'); m.box('pietra', F, s0-.02, s1+.02, y-.6, y+.125, -.34, -.02, (.9, .88, .84)); k_ = T.random(); legname.gradino(m, F, s0-T.uniform(.02, .16), s1+T.uniform(.02, .16), y-.6, y+.13, -.10, T.uniform(.07, .16) if k_ < .5 else T.uniform(.22, .32), T, T.choice([(.46, .42, .35), (.36, .35, .33), (.52, .46, .36), (.40, .36, .31)]))
        for q in (.55, max(1.0, (ys-y)*.92)): m.box('legno', F, s0+.06, s1-.06, y+q, y+q+.055, d, d+.03, (.20, .17, .15))
        n = max(3, int(w/.22)); [m.box('legno', F, s0+w*k/n-.012, s0+w*k/n+.012, y+.13, ys, d, d+.022, col) for k in range(1, n)]
        a = F(s0+w*.78, 0, d+.05); m.tornito('ferro', (a[0], a[2]), [(0, y+1.12), (.045, y+1.15), (.045, y+1.21), (0, y+1.24)], 6, F_)
    def imposte(s, F, o, solo=None):
        w = (o['s1']-o['s0'])/2; col = s.R.choice([(.62,.50,.40),(.50,.40,.32),(.72,.60,.48),(.55,.52,.46)]); y0, y1 = o['y0'], o['ys']
        for e, q in ((-1, o['s0']), (1, o['s1'])):
            if s.R.random() < .22: continue
            a0, a1 = sorted((q+e*.03, q+e*(w+.03))); s.m.box('legno', F, a0, a1, y0, y1, .015, .055, col, -1, True); [s.m.box('legno', F, a0+.03, a1-.03, yy, yy+.07, .055, .08, tuple(x*.8 for x in col)) for yy in (y0+.14, y1-.22)]
        s.conta('imposte')
    def vaso(s, F, a, y, d=.12):
        p = F(a, 0, d); s.m.tornito('marmo', (p[0], p[2]), [(.07, y), (.11, y+.19), (.12, y+.20), (.10, y+.20), (0, y+.18)], 8, (.78, .45, .30))
        for k in range(7):
            t = 2*math.pi*k/7+s.R.random(); r = s.R.uniform(.10, .20); h = s.R.uniform(.14, .34); q = lambda u, v: F(a+math.cos(t)*u-math.sin(t)*v, y+.18+h*(u/r if u > 0 else 0), d+(math.sin(t)*u+math.cos(t)*v)*.7); g = s.R.uniform(.7, 1.1); X = [q(0, -.015), q(r, -.05), q(r*1.1, .04), q(0, .015)]; s.m.quad('stoffa', *X, (.20*g, .34*g, .12*g)); s.m.quad('stoffa', *X[::-1], (.20*g, .34*g, .12*g))
        s.conta('vasi')
    def tenda(s, F, s0, s1, y, spor=1.25):
        c0, c1 = s.R.choice([(TELE[0], TELE[3]), (TELE[1], TELE[4]), (TELE[1], TELE[1]), (TELE[2], TELE[5])]); T = random.Random(repr(F(s0, y, 0))); y += .02; h = T.uniform(.42, .66); D = [(q, y+T.uniform(-.03, .03), .06) for q in (s0, s1)]; A = [(q+T.uniform(-.06, .06), y-h+T.uniform(-.08, .08), spor+T.uniform(-.14, .06)) for q in (s0, s1)]
        P = [legname.palo(s.m, F(q[0][0]-.25*T.uniform(.08, .20), *q[0][1:]), F(q[1][0]+.25*T.uniform(.08, .20), *q[1][1:]), T.uniform(.028, .036), T) for q in (D, A)]
        lembi = (T.uniform(.18, .36), T.uniform(.12, .24), .16, T.uniform(.10, .20), .02); ritti = []
        for e, q in ((s0+.05, A[0]), (s1-.05, A[1])): yb = y-T.uniform(1.0, 1.25); a_, b_ = np.array(F(e, yb, .05)), np.array(F(q[0], q[1]-.065, q[2])); ritti.append(legname.palo(s.m, a_, b_, T.uniform(.030, .038), T)); s.m.box('legno', F, e-.055, e+.055, yb-.09, yb+.07, -.02, .10, (.42, .34, .27), -1, True); legname.legatura(s.m, b_, np.subtract(F(1, 0, 0), F(0, 0, 0)), .050, T); legname.legatura(s.m, a_+(b_-a_)*.07, b_-a_, .040, T, T.random() < .5)
        telone(s, F, D, A, P, T, *lembi, 0., ritti)
        s.conta('tende')
    def asta(s, a, b, r=.015, mat='ferro', col=F_):
        a, b = np.array(a, float), np.array(b, float); d = b-a; d /= np.linalg.norm(d)+1e-9; u = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); P = [u*r, v*r, -u*r, -v*r]
        for p, q in zip(P, P[1:]+P[:1]): s.m.quad(mat, tuple(a+q), tuple(a+p), tuple(b+p), tuple(b+q), col); s.m.quad(mat, tuple(b+q), tuple(b+p), tuple(a+p), tuple(a+q), col) if r > .03 and 0 else None
    def bottega(s, F, o, y, spazio):
        s0, s1 = o['s0'], o['s1']; m = s.m; col = s.R.choice(LEGNI); prof = min(.75, max(.35, spazio-1.9)); a0, a1 = s0-.05, s0+(s1-s0)*.62; w = s1-s0; P = o['prof']
        for h in (.75, 1.25, 1.75):      # scaffali in fondo, con la merce
            if y+h+.3 > o['ys']+.2: break
            m.box('legno', F, s0+.05, s1-.05, y+h, y+h+.04, -P+.02, -P+.34, tuple(x*.7 for x in col), .4, True)
            for i in range(int((w-.2)/.26)):
                a = s0+.2+.26*i; t = s.R.random(); p = F(a, 0, -P+.18); k = s.R.uniform(.5, .8)
                if t < .35: m.tornito('marmo', (p[0], p[2]), [(.05, y+h+.04), (.09, y+h+.14), (.05, y+h+.24), (.06, y+h+.27), (0, y+h+.26)], 8, (.95*k, .56*k, .36*k), .4)
                elif t < .7: c = lin(s.R.choice(TELE)); m.box('stoffa', F, a-.10, a+.10, y+h+.04, y+h+s.R.uniform(.12, .24), -P+.05, -P+.30, tuple(x*k for x in c), .4)
        for e, q in ((0, s0), (1, s1)):      # battenti aperti contro le spalle
            b0, b1 = (q+.01, q+.055) if e == 0 else (q-.055, q-.01); m.box('legno', F, b0, b1, y+.05, o['ys'], -.10-w*.48, -.10, col, .6, True); [m.box('ferro', F, *((b1, b1+.012) if e == 0 else (b0-.012, b0)), y+z, y+z+.05, -.08-w*.44, -.12, F_, .6) for z in (.4, o['ys']-y-.4)]
        if spazio < 2.5: s.conta('botteghe'); return
        m.box('pietra' if s.R.random() < .5 else 'legno', F, a0+.08, a1-.08, y-.4, y+.72, .02, prof-.10, (.86, .82, .76)); m.box('legno', F, a0, a1, y+.72, y+.79, -.10, prof, col, -1, True); k = s.R.random(); n = int((a1-a0)/.36)
        for i in range(n):
            a = a0+(a1-a0)*(i+.5)/n; p = F(a, 0, prof*.5); c = (p[0], p[2])
            if k < .4: s.cesta(c, y+.79, .16)
            elif k < .7: q = s.R.choice(TELE); [m.box('stoffa', F, a-.15, a+.15, y+.79+.055*j, y+.84+.055*j, prof*.2, prof*.85, tuple(v*.7 for v in lin(s.R.choice(TELE)))) for j in range(s.R.randint(2, 5))]
            else: s.orcio(c, y+.79, s.R.uniform(.22, .38))
        s.R.random()       # la tenda la mette arreda, all'altezza giusta per ogni porta: qui sarebbe la seconda
        s.conta('botteghe')
    # insegne modellate in blender/insegne.py, dipinte per mestiere; dove non si entra il mestiere e' estratto fra quelli minuti
    INSEGNE = dict(berrettaio=('berrettaio', 'berrettaio', 'o_berretto'), lanaiolo=('drappiere',), calzolaio=('calzolaio', 'calzolaio', 'o_stivale'), bottaio=('bottaio', 'o_botte'), speziale=('speziale',), barbiere=('barbiere', 'o_bacile'), ferraro=('ferraro', 'o_ferro'), fornaio=('fornaio',), taverna=('o_frasca', 'sole', 'nave', 'o_frasca'), pignattaro=('pignattaro',), merciaio=('merciaio',), sarto=('sarto',), beccaio=('beccaio',), candelaio=('candelaio',))
    def modello(s, nome, tipo, var):
        """un pezzo modellato in Blender diventa un prototipo dell'arredo"""
        z = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'blender', 'pezzi', f'ins_{var}.npz')); out = {}
        for mt in {k.split('|')[0] for k in z.files}: P, N, C, U = (z[f'{mt}|{k}'] for k in 'PNCU'); n = len(P)//3; C = C*(np.array(F_) if mt == 'ferro' else np.array((.66, .66, .70))); out.update({mt+'|P': P.reshape(n, 3, 3), mt+'|N': N.reshape(n, 3, 3), mt+'|C': C[::3], mt+'|A': np.full(n, -1, np.float32), mt+'|U': U.reshape(n, 3, 2)})
        np.savez(os.path.join(TMP, nome+'.npz'), **out)
    def edicola(s, F, a, y, i):
        m = s.m; m.box('marmo', F, a-.46, a+.46, y-.12, y, 0, .20, (.9, .87, .8), -1, True); [m.box('marmo', F, a+e*.40-.05, a+e*.40+.05, y, y+1.12, 0, .13, (.9, .87, .8)) for e in (-1, 1)]; m.box('marmo', F, a-.50, a+.50, y+1.12, y+1.22, 0, .22, (.9, .87, .8), -1, True)
        T_ = [F(a-.52, y+1.22, .2), F(a+.52, y+1.22, .2), F(a, y+1.58, .2)]; n = np.cross(np.subtract(T_[1], T_[0]), np.subtract(T_[2], T_[0])); f = np.dot(n, np.subtract(F(0, 0, 1), F(0, 0, 0))) > 0; m.tri('marmo', *(T_ if f else T_[::-1]), (.9, .87, .8)); 
        for e in (0, 1): X = [T_[e], F(a+(-.52, .52)[e], y+1.22, 0), F(a, y+1.58, 0), T_[2]]; m.quad('tetto', *X); m.quad('tetto', *[(p_[0], p_[1]-.02, p_[2]) for p_ in X[::-1]])
        Q = [F(a-.35, y, .03), F(a+.35, y, .03), F(a+.35, y+1.10, .03), F(a-.35, y+1.10, .03)]; Q = Q if f else [Q[1], Q[0], Q[3], Q[2]]; m.quadro('edicola%d' % i, *Q); s.asta(F(a, y-.2, 0), F(a, y-.2, .42), .012); p = F(a, 0, .42); m.tornito('ferro', (p[0], p[2]), [(0, y-.52), (.07, y-.48), (.09, y-.28), (.02, y-.20), (0, y-.18)], 6, (.4, .3, .15)); s.conta('edicole')
    def ballatoio(s, F, a0, a1, y, spor=.85):
        m = s.m; col = s.R.choice(LEGNI); m.box('legno', F, a0, a1, y-.07, y, 0, spor, col, -1, True); n = max(2, int((a1-a0)/1.3)); k = max(4, int((a1-a0)/.22))
        for i in range(n+1): a = a0+.08+(a1-a0-.16)*i/n; m.box('legno', F, a-.06, a+.06, y-.20, y-.07, 0, spor-.05, tuple(x*.8 for x in col), -1, True); s.asta(F(a, y-.75, 0), F(a, y-.15, spor*.8), .035, 'legno', col); m.box('legno', F, a-.04, a+.04, y, y+1.02, spor-.09, spor-.01, col)
        for i in range(k): a = a0+(a1-a0)*(i+.5)/k; m.box('legno', F, a-.015, a+.015, y, y+.94, spor-.06, spor-.03, col)
        m.box('legno', F, a0, a1, y+.94, y+1.0, spor-.10, spor, col, -1, True); s.conta('ballatoi')
    def panni(s, a, b, teso=False):
        """corda con panni: a, b estremi nel mondo"""
        L = float(np.linalg.norm(np.subtract(b, a))); s.np = getattr(s, 'np', 0)+1; panni.stesa(s.m, a, b, 0 if teso else .035*L, random.Random(1525+s.np), lambda p, q: s.asta(p, q, .006, 'ferro', (.55, .5, .42))); s.conta('stese')
    CORDE = [2.3, 2.9, 3.6, 4.5, 5.6, 7.0]      # lunghezze modellate: i capi non si stirano, si sceglie la corda piu' vicina
    def corda_di(s, lung, teso=False):
        q = s.CORDE[:3] if teso else s.CORDE; i = min(range(len(q)), key=lambda j: abs(math.log(q[j]/lung))); return i*3+s.R.randrange(3)+(18 if teso else 0), lung/q[i]
    def archivolto(s, A, B, y, w, col, mat):
        """arco di contrasto fra due case, da A a B (xz), largo w"""
        A, B = np.array(A), np.array(B); L = np.linalg.norm(B-A); F = telaio((A[0], 0, A[1]), (B-A)/L); K = 10; r = L/2; fr = min(.5, .28*L)/r
        inf = lambda t: (r-r*math.cos(t), y+r*fr*2*math.sin(t)); top = y+r*fr*2+.55
        for i in range(K):
            (x0, y0), (x1, y1) = inf(math.pi*i/K), inf(math.pi*(i+1)/K)
            for e in (-1, 1): X = [F(x0, y0, e*w/2), F(x1, y1, e*w/2), F(x1, top, e*w/2), F(x0, top, e*w/2)]; n = np.cross(np.subtract(X[1], X[0]), np.subtract(X[3], X[0])); o = np.subtract(F(0, 0, e), F(0, 0, 0)); s.m.quad(mat, *(X if np.dot(n, o) > 0 else X[::-1]), col)
            X = [F(x0, y0, -w/2), F(x1, y1, -w/2), F(x1, y1, w/2), F(x0, y0, w/2)]; n = np.cross(np.subtract(X[1], X[0]), np.subtract(X[3], X[0])); s.m.quad(mat, *(X if n[1] < 0 else X[::-1]), col)
        s.m.box('tetto', F, 0, L, top, top+.08, -w/2-.08, w/2+.08, (.9, .9, .9), -1, True); s.conta('archivolti')
    def pozzo(s, c, y, tipo=0): import pozzi; pozzi.pozzo(s.m, c, y, tipo, (1, 0)); s.conta('pozzi')
    # ---- prototipi: ogni oggetto ripetuto e' modellato una volta e poi posato come istanza (arredo.bin)
    def prototipi(s):
        F = telaio((0, 0, 0), (1, 0), (0, -1)); ap = lambda w, ys, P: dict(s0=-w/2, s1=w/2, ys=ys, prof=P); C0 = (0, 0)
        D = dict(botte=(3, lambda k: s.botte(C0, 0)), cassa=(4, lambda k: s.cassa(F, 0, 0, 0, .7, .5, .5)), sacco=(3, lambda k: s.sacco(C0, 0)), cesta=(4, lambda k: s.cesta(C0, 0)), orcio=(2, lambda k: s.orcio(C0, 0)),
            legnaia=(2, lambda k: s.legnaia(F, -.8, .8, 0, 0, (.8, 1.15)[k])), carretto=(2, lambda k: s.carretto(F, 0, 0, 0)), porta=(4, lambda k: s.porta(F, ap(1.2, 2.1, .34), 0)), imposta=(3, lambda k: s.imposta(F, k)), vaso=(4, lambda k: s.vaso(F, 0, 0, 0)),
            tenda=(5, lambda k: s.tenda(F, -1, 1, 0)), bottega=(6, lambda k: s.bottega(F, ap(1.8, 2.0, 1.7), 0, 3.4)), retro=(3, lambda k: s.bottega(F, ap(1.8, 2.0, 1.7), 0, 1.0)), edicola=(3, lambda k: s.edicola(F, 0, 0, k)),
            ballatoio=(3, lambda k: s.ballatoio(F, -1.75, 1.75, 0)), panni=(27, lambda k: (lambda l: s.panni((-l/2, 0, 0), (l/2, 0, 0), k >= 18))(s.CORDE[k//3 % 6])), portale=(3, lambda k: s.portale(F, k)),
            davanzale=(3, lambda k: s.davanzale(F, k)), cornice=(2, lambda k: s.cornice(F, k)), cantonale=(4, lambda k: s.cantonale(F, k)), archetti=(2, lambda k: s.archetti(F, k)), contrafforte=(2, lambda k: s.contrafforte(F, k)), murato=(3, lambda k: s.murato(F, k)), catasta=(2, lambda k: s.catasta(F, k)), balle=(3, lambda k: s.balle(F, k)), rete=(2, lambda k: s.rete(F, k)), remi=(2, lambda k: s.remi(F, k)), corda=(2, lambda k: s.corda(F, k)), ancora=(1, lambda k: s.ancora(F, k)), travi=(2, lambda k: s.travi(F, k)), gru=(1, lambda k: s.gru(F, k)), scala=(2, lambda k: s.scala(F, k)))
        s.id = {}
        for n, (q, f) in D.items():
            for k in range(q):
                s.m = Maglia(); f(k); s.id[n, k] = len(s.nomi); nome = 'pr%03d' % len(s.nomi); s.nomi.append([nome, n]); s.m.salva(nome)
        s.var = {n: q for n, (q, _) in D.items()}; s.tav = {}
        for tipo, var in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'blender', 'pezzi', 'insegne.json'))): k = s.var.get(tipo, 0); s.var[tipo] = k+1; s.tav[var] = k; s.id[tipo, k] = len(s.nomi); nome = 'pr%03d' % len(s.nomi); s.nomi.append([nome, tipo]); s.modello(nome, tipo, var)
        s.m = s.MM; s.n = {}
    def imposta(s, F, k):
        col = LEGNI[k]; s.m.box('scuro', F, 0, .45, 0, 1.3, .015, .055, col, -1, True); [s.m.box('scuro', F, .03, .42, y, y+.07, .055, .08, tuple(x*.8 for x in col)) for y in (.14, 1.08)]; [s.m.box('scuro', F, x, x+.012, 0, 1.3, .054, .058, tuple(x_*.55 for x_ in col)) for x in (.15, .30)]
    def davanzale(s, F, k):
        c = [(.86, .84, .78), (.62, .60, .58), (.92, .84, .74)][k]; s.m.box('pietra' if k else 'marmo', F, -.5, .5, -.07, 0, -.05, .15, c, -1, True); s.m.box('pietra' if k else 'marmo', F, -.46, .46, -.13, -.07, 0, .09, c, -1, True)
    def cornice(s, F, k):
        '''mostra di pietra attorno alla finestra, luce 1 x 1.4'''
        c = [(.84, .81, .75), (.60, .58, .56)][k]; [s.m.box('pietra', F, *x, 0, 1.4, 0, .035, c) for x in ((-.62, -.5), (.5, .62))]; s.m.box('pietra', F, -.62, .62, 1.4, 1.52, 0, .04, c, -1, True); s.m.box('pietra', F, -.68, .68, 1.52, 1.585, 0, .11, c, -1, True)
    def cantonale(s, F, k):
        '''3 m di conci alternati, dallo spigolo verso l'interno della facciata'''
        for i in range(9):
            w = (.52, .30)[(i+k) % 2]; q = (.92, .84, .98, .88)[(i*3+k) % 4]; x0, x1 = (-.02, w) if k < 2 else (-w, .02); y0, y1 = i/3+.008, (i+1)/3-.008; c = (.86*q, .83*q, .77*q); D = .028; O = np.array(F(0, 0, 0)); fr = np.subtract(F(0, 0, 1), O); s._lato('pietra', [F(x0, y0, D), F(x1, y0, D), F(x1, y1, D), F(x0, y1, D)], fr, c); s._lato('pietra', [F(x0, y1, 0), F(x1, y1, 0), F(x1, y1, D), F(x0, y1, D)], (0, 1, 0), c); xx = x1 if k < 2 else x0; s._lato('pietra', [F(xx, y0, 0), F(xx, y1, 0), F(xx, y1, D), F(xx, y0, D)], np.subtract(F(1 if k < 2 else -1, 0, 0), O), c)
    def archetti(s, F, k):
        '''cinque archetti pensili su peducci, modulo 2.1 m; y = 0 alla sommita' '''
        c = [(.95, .90, .84), (.80, .77, .72)][k]; mt = ('mattone', 'pietra')[k]; w = .42; r = .15; d = .14; s.m.box(mt, F, -1.05, 1.05, -.12, 0, 0, d+.04, c, -1, True)
        for i in range(5):
            a = -1.05+w*(i+.5); P = [(a-r*math.cos(t), -.34+r*math.sin(t)) for t in (math.pi*j/8 for j in range(9))]
            for (x0, y0), (x1, y1) in zip(P, P[1:]):
                f = lambda *X: s.m.quad(mt, *(X if np.dot(np.cross(np.subtract(X[1], X[0]), np.subtract(X[3], X[0])), np.subtract(F(0, 0, 1), F(0, 0, 0))) > 0 else X[::-1]), c); f(F(x0, y0, d), F(x1, y1, d), F(x1, -.12, d), F(x0, -.12, d)); X = [F(x0, y0, 0), F(x1, y1, 0), F(x1, y1, d), F(x0, y0, d)]; n = np.cross(np.subtract(X[1], X[0]), np.subtract(X[3], X[0])); s.m.quad(mt, *(X if n[1]*(-1) + n[0]*(a-(x0+x1)/2) > 0 else X[::-1]), c, .45)
        for i in range(6): a = -1.05+w*i; x0, x1 = max(-1.05, a-.06), min(1.05, a+.06); s.m.box(mt, F, x0, x1, -.34, -.12, 0, d, c); s.m.box('pietra', F, x0, x1, -.44, -.34, 0, d*.7, (.8, .77, .7), -1, True)
    def contrafforte(s, F, k):
        '''sperone a scarpa, 3.4 m'''
        c = [(.90, .87, .82), (.80, .76, .70)][k]; mt = ('pietra', 'muratura')[k]; P = [(.0, -.8), (.85, -.8), (.62, 1.4), (.34, 3.0), (0, 3.45)]
        for (d0, y0), (d1, y1) in zip(P[1:], P[2:]): X = [F(-.38, y0, d0), F(.38, y0, d0), F(.38, y1, d1), F(-.38, y1, d1)]; s.m.quad(mt, *(X if np.dot(np.cross(np.subtract(X[1], X[0]), np.subtract(X[3], X[0])), np.subtract(F(0, 0, 1), F(0, 0, 0))) > 0 else X[::-1]), c); [s._lato(mt, [F(e*.38, y0, 0), F(e*.38, y0, d0), F(e*.38, y1, d1), F(e*.38, y1, 0)], np.subtract(F(e, 0, 0), F(0, 0, 0)), c) for e in (-1, 1)]
    def _lato(s, mt, X, n, c): s.m.quad(mt, *(X if np.dot(np.cross(np.subtract(X[1], X[0]), np.subtract(X[2], X[0])), n) > 0 else X[::-1]), c)
    def murato(s, F, k):
        '''traccia di un arco tamponato: conci a filo e tamponatura rincassata di pochi millimetri'''
        w, ys = [(.7, 1.0), (.55, 1.2), (.95, .9)][k]; n = np.subtract(F(0, 0, 1), F(0, 0, 0)); N = 11; f = lambda t, r: (-r*math.cos(t), ys+r*math.sin(t)*(1.15 if k == 1 else 1))
        for i in range(N):
            t0, t1 = math.pi*i/N+.012, math.pi*(i+1)/N-.012; q = (.95, .82, 1., .88)[i*3 % 4]; X = [F(*f(t0, w), .022), F(*f(t1, w), .022), F(*f(t1, w+.24), .022), F(*f(t0, w+.24), .022)]; s._lato(('mattone', 'pietra', 'pietra')[k], X, n, (.9*q, .86*q, .8*q))
        s.m.fan('muratura', (lambda P: P if np.dot(np.cross(np.subtract(P[1], P[0]), np.subtract(P[3], P[0])), n) > 0 else P[::-1])([F(-w, 0, .010)]+[F(*f(math.pi*i/N, w), .010) for i in range(N+1)]+[F(w, 0, .010)]), (.78, .73, .66))
        for e in (-1, 1): [s.m.box('pietra', F, *sorted((e*w, e*(w+(.24, .15)[j % 2]))), ys*j/4+.01, ys*(j+1)/4-.01, 0, .022, (.86, .82, .76)) for j in range(4)]
    def scala(s, F, k):
        '''scala esterna in pietra addossata al muro: 14 alzate e pianerottolo con la porta'''
        c = (.84, .80, .74); e = 1 if k else -1; N = 14; a = lambda i: e*(-2.0+.27*i)
        for i in range(N): s.m.box('pietra', F, *sorted((a(i), a(i+1))), -.6, .185*(i+1), 0, 1.0, c)
        s.m.box('muratura', F, *sorted((a(N), a(N)+e*1.2)), -.6, .185*N, 0, 1.0, c); s.m.box('pietra', F, *sorted((a(N)-e*.05, a(N)+e*1.25)), .185*N-.06, .185*N+.01, 0, 1.06, c, -1, True)
        for i in range(0, N): s.m.box('muratura', F, *sorted((a(i), a(i+1))), .185*(i+1), .185*(i+1)+.82, .86, 1.0, (.9, .86, .8), -1)
        s.m.box('muratura', F, *sorted((a(N), a(N)+e*1.2)), .185*N, .185*N+.86, .86, 1.0, (.9, .86, .8)); s.m.box('muratura', F, *sorted((a(N)+e*1.08, a(N)+e*1.2)), .185*N, .185*N+.86, 0, .86, (.9, .86, .8)); s.m.box('legno', F, *sorted((a(N)+e*.18, a(N)+e*.95)), .185*N, .185*N+1.9, .0, .05, (.42, .33, .27), .5)
    # ---- porto
    def giro(s, F, mt, prof, c, col, n=12):
        '''solido di rotazione con asse orizzontale lungo a: prof = [(raggio, a)], c = (y, b)'''
        for (r0, a0), (r1, a1) in zip(prof, prof[1:]):
            for i in range(n): t0, t1 = 2*math.pi*i/n, 2*math.pi*(i+1)/n; P = lambda r, a, t: F(a, c[0]+r*math.sin(t), c[1]+r*math.cos(t)); X = [P(r0, a0, t0), P(r0, a0, t1), P(r1, a1, t1), P(r1, a1, t0)]; tm = (t0+t1)/2; O = np.array(F(0, 0, 0)); nn = np.subtract(F(-(r1-r0), math.sin(tm)*abs(a1-a0), math.cos(tm)*abs(a1-a0)), O); s._lato(mt, X, nn, col)
    def catasta(s, F, k):
        '''botti coricate a piramide'''
        for j, m in enumerate((3, 2, 1)[:3-k]):
            for i in range(m): b = .5+(i+j*.5)*.72; y = .34+j*.60; col = s.R.choice(LEGNI); s.giro(F, 'legno', [(0, -.44), (.26, -.44), (.27, -.48), (.33, -.2), (.345, 0), (.33, .2), (.27, .48), (.26, .44), (0, .44)], (y, b), col); [s.giro(F, 'legno', [(.33-.05*abs(q)*2, q-.025), (.352-.05*abs(q)*2, q-.02), (.352-.05*abs(q)*2, q+.02), (.33-.05*abs(q)*2, q+.025)], (y, b), (.2, .18, .16)) for q in (-.3, .3)]
        for e in (-.3, .3):         # due travetti e i cunei che tengono ferma la fila di sotto
            s.m.box('legno', F, e-.05, e+.05, -.03, .055, 0, 2.5, (.45, .38, .32), -1, True)
            for b, g in ((.14, 1), (2.30, -1)): b0, b1 = b, b+g*.20; Q = [F(e-.05, .055, b0), F(e+.05, .055, b0), F(e+.05, .055, b1), F(e-.05, .055, b1)]; U = [F(e-.05, .17, b0), F(e+.05, .17, b0)]; O = lambda x, y_, z: np.subtract(F(x, y_, z), F(0, 0, 0)); s._lato('legno', [U[0], U[1], Q[2], Q[3]], O(0, 1, .3*g), (.5, .42, .34)); s._lato('legno', [Q[0], Q[1], U[1], U[0]], O(0, 0, -g), (.5, .42, .34)); s.m.tri('legno', *((Q[1], Q[2], U[1]) if g < 0 else (Q[2], Q[1], U[1])), (.46, .38, .3)); s.m.tri('legno', *((Q[3], Q[0], U[0]) if g < 0 else (Q[0], Q[3], U[0])), (.46, .38, .3))
    def balle(s, F, k):
        '''balle di lana e panni legate'''
        for j in range(2+(k > 0)):
            for i in range(3-j): a = (i-(2-j)/2)*.82; c = s.R.choice([(.72, .64, .50), (.62, .55, .44), (.78, .72, .60)]); y = j*.5; b = .1+.06*j; w = .37; s.m.box('tela', F, a-w, a+w, y+.03, y+.47, b, b+.95, c); s.m.box('tela', F, a-w+.05, a+w-.05, y, y+.50, b+.05, b+.90, c, -1, True); [s.m.box('legno', F, a+q-.012, a+q+.012, y-.004, y+.505, b-.006, b+.956, (.35, .28, .2)) for q in (-.17, .17)]
    def rete(s, F, k):
        '''reti stese ad asciugare fra i pali'''
        n = 3+k; col = [(.40, .28, .20), (.30, .30, .26)][k]
        for i in range(n+1): s.asta(F(i*2.2-n*1.1, -.3, 0), F(i*2.2-n*1.1, 1.95, 0), .045, 'legno', (.55, .46, .38))
        for i in range(n):
            f = lambda u, v: F((i+u)*2.2-n*1.1, 1.85-.45*math.sin(math.pi*u)-v*(1.15+.15*math.sin(u*5+i)), .10*math.sin(u*8+i*2)*v+.25*v*v)
            for p in range(9):       # maglie: strisce sottili incrociate
                for q in range(5):
                    for A, B in ((f(p/9, q/5), f((p+1)/9, (q+1)/5)), (f((p+1)/9, q/5), f(p/9, (q+1)/5))): s.asta(A, B, .008, 'stoffa', col)
            for p in range(8): A, B = f(p/8, 0), f((p+1)/8, 0); s.asta(A, B, .018, 'stoffa', col)
    def remi(s, F, k):
        for e in (-1.6, 1.6): [s.asta(F(e, 0, q*.45+.4), F(e, .95, -q*.2+.4), .04, 'trave', (.45, .37, .3)) for q in (-1, 1)]; s.m.box('trave', F, e-.05, e+.05, .72, .80, 0, .85, (.45, .37, .3), -1, True)
        for i in range(5): b = .07+i*.17; e = s.R.uniform(-.4, .4); s.asta(F(-2.9+e, .84, b), F(2.4+e, .84, b), .035, 'trave', (.72, .60, .46)); s.m.box('trave', F, 2.4+e, 3.2+e, .82, .86, b-.07, b+.07, (.72, .60, .46), -1, True)
    def corda(s, F, k):
        """gomena addugliata: giri concentrici un poco storti, a due o tre strati, col capo che resta fuori"""
        r = .026; g = random.Random(1500+k); fase = g.uniform(0, 6.28); P = []; strati = 3+k
        for j in range(strati):
            giri = 4-j*.55; n = int(giri*18); verso = 1 if j % 2 == 0 else -1
            for i in range(n+1):
                q = i/n; q = q if verso > 0 else 1-q; a = fase+j*2.1+i/18*2*math.pi; R_ = .27+j*.012+q*giri*r*1.95+.012*math.sin(a*2+j)+.008*math.sin(a*3.3+j*2)
                P.append(F(R_*math.cos(a), r+j*r*1.75+.004*math.sin(a*2.7+j), R_*math.sin(a)))
        c = g.uniform(.86, 1.0); legname.tubo(s.m, 'tela', P, r, (.50*c, .425*c, .33*c), 6, False)
        a = fase+.3; T = [F((.50+.13*i)*math.cos(a+.10*i*i*.35), r, (.50+.13*i)*math.sin(a+.10*i*i*.35)) for i in range(7)]; legname.tubo(s.m, 'tela', T, r, (.48*c, .41*c, .32*c), 6, False)
    def ancora(s, F, k):
        c = (.20, .17, .15); s.asta(F(-1.1, .1, .3), F(.9, .55, .3), .05, 'legno', c); [s.asta(F(.9, .55, .3), F(.55, .12+.0*e, .3+e*.62), .05, 'legno', c) for e in (-1, 1)]; [s.asta(F(.55, .12, .3+e*.62), F(.30, .30, .3+e*.62), .06, 'legno', c) for e in (-1, 1)]; s.asta(F(-.9, .14, -.5), F(-.9, .14, 1.1), .07, 'legno', (.5, .4, .32))
    def travi(s, F, k):
        for j in range(3):
            for i in range(4-j): b = .18+(i+j*.5)*.34; e = s.R.uniform(-.25, .25); q = s.R.uniform(.8, 1.05); s.giro(F, 'legno', [(0, -2.2+e), (.16, -2.2+e), (.15, 2.2+e), (0, 2.2+e)], (.16+j*.29, b), (.62*q, .50*q, .38*q), 9)
    def gru(s, F, k):
        '''gru a ruota calcatoria: castello di travi, ruota doppia, braccio e carico'''
        L_ = (.52, .42, .34); B = lambda *q, c=L_: s.m.box('legno', F, *q, c, -1, True)
        for a in (-1.6, 1.6):
            for b in (-1.3, 1.3): B(a-.13, a+.13, -.4, 4.6, b-.13, b+.13)
            B(a-.10, a+.10, 4.4, 4.65, -1.6, 1.6); s.asta(F(a, .2, -1.2), F(a, 4.3, 1.2), .08, 'legno', L_)
        for b in (-1.3, 1.3): B(-1.9, 1.9, 4.6, 4.85, b-.12, b+.12); B(-1.7, 1.7, .05, .28, b-.12, b+.12)
        for i in range(12): B(-1.8+i*.30, -1.53+i*.30, 4.85, 4.91, -1.6, 1.6, c=(.6, .5, .4))
        N = 20; R_ = 1.75; yc = 2.15      # ruota
        for b0 in (-.75, .65):
            for i in range(N):
                t0, t1 = 2*math.pi*i/N, 2*math.pi*(i+1)/N; P = lambda r, t, b: F(r*math.cos(t), yc+r*math.sin(t), b)
                for q, e in ((b0, -1), (b0+.10, 1)): s._lato('legno', [P(R_-.22, t0, q), P(R_-.22, t1, q), P(R_, t1, q), P(R_, t0, q)], np.subtract(F(0, 0, e), F(0, 0, 0)), L_)
                tm = (t0+t1)/2; s._lato('legno', [P(R_, t0, b0), P(R_, t1, b0), P(R_, t1, b0+.1), P(R_, t0, b0+.1)], np.subtract(F(math.cos(tm), math.sin(tm), 0), F(0, 0, 0)), L_)
            for i in range(4): t = math.pi*i/4; s.asta(F(R_*.9*math.cos(t), yc+R_*.9*math.sin(t), b0+.05), F(-R_*.9*math.cos(t), yc-R_*.9*math.sin(t), b0+.05), .05, 'legno', L_)
        for i in range(N): t = 2*math.pi*(i+.5)/N; w = .26; P = lambda u, b, r: F(r*math.cos(t)-u*math.sin(t), yc+r*math.sin(t)+u*math.cos(t), b); X = [P(-w, -.70, R_-.06), P(w, -.70, R_-.06), P(w, .70, R_-.06), P(-w, .70, R_-.06)]; nn = np.subtract(F(math.cos(t), math.sin(t), 0), F(0, 0, 0)); s._lato('legno', X, nn, (.6, .5, .4)); s._lato('legno', X, -nn, (.6, .5, .4))
        s.giro(F, 'legno', [(0, -1.7), (.14, -1.7), (.14, 1.7), (0, 1.7)], (yc, 0), L_) if 0 else s.asta(F(0, yc, -1.5), F(0, yc, 1.5), .14, 'legno', L_)
        s.asta(F(0, 4.8, 0), F(0, 6.6, 0), .16, 'legno', L_); s.asta(F(0, 5.0, -.6), F(0, 8.6, 5.2), .15, 'legno', L_); s.asta(F(0, 6.5, 0), F(0, 8.4, 4.9), .03, 'legno', (.4, .32, .24)); s.asta(F(0, 8.5, 5.1), F(0, 3.4, 5.1), .02, 'legno', (.4, .32, .24)); s.asta(F(0, 8.5, 5.1), F(0, yc, .2), .02, 'legno', (.4, .32, .24))
        s.m.box('tela', F, -.45, .45, 2.5, 3.2, 4.75, 5.45, (.74, .66, .52), -1, True); [s.asta(F(e*.45, 3.2, 5.1), F(0, 3.5, 5.1), .015, 'legno', (.4, .32, .24)) for e in (-1, 1)]
    def porto(s, banchina, terra, vietato):
        '''merci sulle calate, fra il ciglio e le mura; terra(x, z) quota'''
        R = s.R; l = banchina; q = 4.0; gru = []
        while q < l.length-4:
            p, p1 = l.interpolate(q), l.interpolate(q+.5); u = np.array([p1.x-p.x, p1.y-p.y]); u /= np.hypot(*u)
            for e in (-1, 1):
                nn = np.array([u[1], -u[0]])*e; w = -nn     # nn verso terra, w verso l'acqua
                pt = lambda d, a=0: (p.x+nn[0]*d+u[0]*a, p.y+nn[1]*d+u[1]*a)
                if not all(.9 < terra(*pt(d)) < 4 for d in (3.2, 5, 7)) or terra(*pt(-3)) > .3: continue
                d = R.uniform(3.4, 6.5); c = pt(d); uu = (-w[1], w[0]); 
                if vietato(Point(c).buffer(2.6)): d = 3.2; c = pt(d)
                if vietato(Point(c).buffer(1.4)): continue
                y = terra(*c); t = R.random(); v = lambda a: (math.cos(a)*uu[0]-math.sin(a)*uu[1], math.sin(a)*uu[0]+math.cos(a)*uu[1]); g = v(R.uniform(-.35, .35))
                if len(gru) < 3 and q > 60 and all(abs(q-z) > 130 for z in gru) and not vietato(Point(pt(3.4)).buffer(2.6)): gru.append(q); s.posa('gru', pt(3.4), terra(*pt(3.4)), uu); continue
                if t < .20: s.posa('catasta', c, y, g)
                elif t < .40: s.posa('balle', c, y, g)
                elif t < .50: s.posa('rete', c, y, uu)
                elif t < .58: s.posa('remi', c, y, g)
                elif t < .66: s.posa('travi', c, y, g)
                elif t < .72: s.posa('ancora', c, y, None)
                elif t < .86: [s.posa('botte', pt(d+R.uniform(-.8, .8), R.uniform(-1.3, 1.3)), y) for _ in range(R.randint(2, 4))]
                else: s.posa('cassa', c, y, g); s.posa('cassa', pt(d, 1.0), y, g); s.posa('sacco', pt(d+.6, .4), y); s.posa('cesta', pt(d-.7, .6), y)
                if R.random() < .5: k = pt(2.3, R.uniform(-1, 1)); s.posa('corda', k, terra(*k), None)
            q += R.uniform(3.2, 7.5)
    def portale(s, F, k):
        col = tuple(x*.7 for x in LEGNI[k]); s.m.box('pietra', F, -.66, .66, -.3, 2.25, 0, .05, (.8, .76, .7), .4); s.m.box('legno', F, -.52, .52, 0, 2.1, .03, .09, col, .4); [s.m.box('legno', F, -.5, .5, q, q+.09, .09, .115, tuple(x*.75 for x in col), .4) for q in (.3, 1.05, 1.8)]
    def posa(s, n, p, y, u=None, sc=(1, 1, 1), k=None):
        """p = (x, z); u = direzione del muro (None: rotazione libera)"""
        if s.stretto is not None and n in ('botte', 'cassa', 'sacco', 'cesta', 'orcio', 'legnaia', 'carretto'):     # nei vicoli stretti la merce sta da una parte sola: due file di fronte chiudono il passaggio
            if any((p[0]-q[0])**2+(p[1]-q[1])**2 < 7 and v[0]*s.stretto[0]+v[1]*s.stretto[1] < -.3 for q, v in s.fila): return
            s.fila.append((p, s.stretto))
        k = s.R.randrange(s.var[n]) if k is None else k; th = s.R.uniform(0, 6.283) if u is None else math.atan2(-u[1], u[0])
        if s.muto: return       # apertura cieca: si estrae come sempre, non si posa niente
        s.L.append((s.id[n, k], p[0], y, p[1], th, *sc)); s.conta(n)
    def regge(s, P, nn, y, lb):
        """la corda che parte da P a quota y trova di fronte un muro vero, senza finestre o scuri nel punto dell'anello, e in mezzo ne' case piu' basse ne' passaggi coperti"""
        C = (P[0]+nn[0]*lb, P[1]+nn[1]*lb); l = LineString([P, C])
        if any(v[0].intersects(l) and y-1.5 < v[2]+1 for v in s.voltoni) or any(z0 < y+.2 and z1 > y-1.6 and g.distance(l) < 1.2 for g, z0, z1 in s.tesi) or len(s.edif.query(l.buffer(.35), predicate='intersects')): return False
        for i in s.albero_pareti.query(Point(C).buffer(.2)):
            A, B, n2, L, ap, top = s.pareti[i]; t = (C[0]-A[0])*(B[0]-A[0])/L+(C[1]-A[1])*(B[1]-A[1])/L; d = abs((C[0]-A[0])*n2[0]+(C[1]-A[1])*n2[1])
            if d < .06 and .15 < t < L-.15 and top > y+.35 and n2[0]*nn[0]+n2[1]*nn[1] < -.6 and not any(o['s0']-.62 < t < o['s1']+.62 and o['y0']-.25 < y < o['ys']+(o['s1']-o['s0'])/2+.3 for o in ap): return True
        return False
    def gettato(s, W, q, nn, L, a, y, lb, gronda, vuoto, di_fronte, P, w, col, mat):
        """arco fra due case: deve posare su muro pieno da tutt'e due le parti, lontano da finestre, spigoli e gronde; se no si cerca un altro punto, o uno piu' stretto, o si rinuncia"""
        r = random.Random(int(abs(P(a)[0])*100)*7+int(abs(P(a)[1])*100))
        def sta(a, y, lb, w):
            m, top = w/2+.18, y+2*min(.5, .28*lb)+.65
            if not (m < a < L-m and 1.8 < lb < 5 and top < gronda-.2 and vuoto(a-m, a+m, y-.15, top)): return False
            C = (P(a)[0]+nn[0]*lb, P(a)[1]+nn[1]*lb)
            l = LineString([P(a), C])
            if any(v[0].buffer(w/2).intersects(l) for v in s.voltoni) or any(z0 < top+.3 and z1 > y-.3 and g.distance(l) < w/2+.7 for g, z0, z1 in s.tesi): return False
            for i in s.albero_pareti.query(Point(C).buffer(.2)):
                A, B, n2, L2, ap, t2 = s.pareti[i]; t = (C[0]-A[0])*(B[0]-A[0])/L2+(C[1]-A[1])*(B[1]-A[1])/L2; d = abs((C[0]-A[0])*n2[0]+(C[1]-A[1])*n2[1])
                if d < .06 and m < t < L2-m and t2 > top+.2 and n2[0]*nn[0]+n2[1]*nn[1] < -.87 and not any(o['s0']-m < t < o['s1']+m and o['y0']-.2 < top and y-.15 < o['ys']+(o['s1']-o['s0'])/2+.1 for o in ap): return True
            return False
        for k in range(160):
            if k: a = L*r.uniform(.05, .95); lb = di_fronte(P(a), nn); y = q(a)+r.uniform(4.0, 5.6 if k < 40 else max(5.6, min(10, gronda-q(a)-2.4)))
            if k == 60: w = min(w, .6)
            if sta(a, y, lb, w): p = np.array(P(a)); s.archivolto(p-np.array(nn)*.05, p+np.array(nn)*(lb+.05), y, w, col, mat); s.tesi.append((LineString([p, p+np.array(nn)*lb]), y, y+2*min(.5, .28*lb)+.65)); return
        s.conta('archi senza appoggio')
    def tesa(s, F, W, q, nn, L, a, y, lb, y1, gronda, vuoto, di_fronte, P):
        """corda fra due case: se il punto estratto non regge se ne cerca un altro sulla stessa facciata, con un generatore a parte per non spostare il resto"""
        ck, cs = s.corda_di(lb); r = random.Random(int(abs(P(a)[0])*100)*13+int(abs(P(a)[1])*100))
        for k in range(40):
            if k: a = L*r.uniform(.12, .88); lb = di_fronte(P(a), nn); y = y1+r.uniform(.8, max(1.0, gronda-y1-.7)); ck = min(range(len(s.CORDE)), key=lambda j: abs(math.log(s.CORDE[j]/max(lb, .1))))*3+ck % 3; cs = lb/s.CORDE[ck//3]
            if 2.0 < lb < 7.6 and y-q(a) > 4.3 and vuoto(a-.12, a+.12, y-.12, y+.12) and s.regge(P(a), nn, y, lb): s.posa('panni', W(a, lb/2), y, nn, (cs, 1, 1), ck); s.tesi.append((LineString([P(a), W(a, lb)]), y-1.5, y+.1)); return
        s.conta('corde senza appiglio')
    def arreda(s, fronti, case, tree, piazze):
        from shapely.strtree import STRtree; s.albero_pareti = STRtree([LineString([p[0], p[1]]) for p in s.pareti])
        s.prototipi(); R, T = s.R, s.T; polys = case; usati = []; ultime = []
        def di_fronte(P, nn, lung=9.0):
            """distanza libera davanti a un punto della parete"""
            l = LineString([(P[0]+nn[0]*.12, P[1]+nn[1]*.12), (P[0]+nn[0]*lung, P[1]+nn[1]*lung)]); best = lung; o = Point(P[0]+nn[0]*.12, P[1]+nn[1]*.12)
            for i in tree.query(l):
                k = polys[i].intersection(l)
                if not k.is_empty: best = min(best, k.distance(o)+.12)
            return best
        for f in fronti:
            R.salta('%.1f,%.1f,%.1f,%.1f' % (*f[0], *f[1]))
            A, B, nn, L, porte, fin, y1, gronda, zona, nobile = f; u = ((B[0]-A[0])/L, (B[1]-A[1])/L); F = telaio((A[0], 0, A[1]), u, nn); P = lambda a: (A[0]+u[0]*a, A[1]+u[1]*a); q = lambda a, d=.4: float(T(P(a)[0]+nn[0]*d, P(a)[1]+nn[1]*d)); W = lambda a, d=0: (lambda p: (p[0], p[2]))(F(a, 0, d)); lib = di_fronte(P(L/2), nn); ric = zona in ('centro', 'porto', 'nord'); occ = []
            ing = []; vuoto = lambda a0, a1, b0, b1: not any(z[0] < a1 and z[1] > a0 and z[2] < b1 and z[3] > b0 for z in ing)      # ingombri di porte, finestre e scuri: niente ci va sopra
            alto_ = lambda o: o['ys']+((o['s1']-o['s0'])/2 if o['tipo'] != 'retto' else 0); cor = nobile or R.random() < .22
            for o in porte: ing.append((o['s0']-.12, o['s1']+.12, q((o['s0']+o['s1'])/2)-.5, alto_(o)+.12))
            for o in fin: ing.append((o['s0']-(.2 if cor else .1), o['s1']+(.2 if cor else .1), o['y0']-.16, alto_(o)+(.22 if cor else .08)))
            for o in fin:
                w = (o['s1']-o['s0'])/2; h = o['ys']-o['y0']
                if not cor and o['tipo'] == 'retto' and o['fondo'] in ('vetro', 'tela') and w < .575 and R.random() < .36:
                    k = R.randrange(3)
                    for e, s_ in ((-1, o['s0']), (1, o['s1'])):
                        z = sorted((s_+e*.12, s_+e*(w+.07)))      # l'anta aperta deve stare sul muro: ne' oltre lo spigolo ne' sulla finestra accanto
                        if z[0] < .04 or z[1] > L-.04 or not vuoto(*z, o['y0'], o['ys']) or R.random() < .12: continue
                        s.muto = o.get('cieco', False); s.posa('imposta', W(s_-w-.012 if e < 0 else s_+.012), o['y0'], u, (w/.45, h/1.3, 1), k); nv = len(infissi.VOCI); infissi.scuro(F, s_+e*.012, o['y0'], -e*(w-.008), h, nn, k, R); s.muto and infissi.VOCI.__delitem__(slice(nv, None)); s.muto = False; ing.append((z[0]-.02, z[1]+.02, o['y0']-.05, o['ys']+.05))
                if o['ys'] < gronda and R.random() < .09: s.muto = o.get('cieco', False); s.posa('vaso', W((o['s0']+o['s1'])/2+R.uniform(-.2, .2), .12), o['y0']+.03, u); s.muto = False
            for o in porte:
                s.muto = o.get('cieco', False); c = (o['s0']+o['s1'])/2; w = o['s1']-o['s0']; y = q(c); h = o['ys']-y; occ.append((o['s0']-.35, o['s1']+.35))
                if h < 1.2: continue
                if o.get('portico'):
                    d = -o['prof']
                    if R.random() < .75: s.posa('portale', W(c+R.uniform(-.3, .3), d+.01), y, u, (1, min(1, (h+.4)/2.3), 1))
                    if R.random() < .7: nl = len(s.L); e = R.choice([o['s0']+.45, o['s1']-.45]); s.posa('botte', W(e, d+.45), y-.02) if R.random() < .5 else s.posa('cassa', W(e, d+.1), y-.02, u); s.dentro += range(nl, len(s.L))
                elif o.get('bottega'):
                    if o.get('stanza'): R.randrange(6 if lib > 2.6 else 3)       # si entra: niente banco davanti alla porta; l'estrazione resta per non rimescolare il resto
                    else: s.posa('bottega' if lib > 2.6 else 'retro', W(c), y, u, (w/1.8, h/2.0, 1))
                    yt = next((v for v in (min(o['ys']+.8, y+3.3), alto_(o)+.32, alto_(o)+.18) if vuoto(o['s0']-.25, o['s1']+.25, v-.05, v+.12)), None)
                    tenda = False
                    if lib > 2.6 and yt is not None and R.random() < .72: tenda = True; s.posa('tenda', W(c), yt, u, ((w+.5)/2, 1, min(1.05, max(.6, lib*.32))))
                elif o.get('stanza'): R.randrange(4)
                elif o.get('prof', 0) < .6: yp = max(y, min(max(q(o['s0']), q(o['s1'])), o['ys']-1.7)); s.posa('porta', W(c), yp, u, (w/1.2, (o['ys']-yp)/2.1, 1))      # in salita la soglia sta sul lato alto, se no finisce sotto terra
                if w > 1.2 and ric and lib > 2.8 and R.random() < .30: R.randrange(6)
                if o.get('bottega') and lib > 2.3:      # insegna del mestiere: accanto alla porta, sopra la testa di chi passa
                    p_ = W(c); r2 = random.Random(int(abs(p_[0])*100)*31+int(abs(p_[1])*100)); X = o.get('stanza'); mest = X['m'] if X else r2.choice(('merciaio', 'sarto', 'beccaio', 'candelaio', 'merciaio', 'sarto', 'calzolaio', 'berrettaio'))
                    if mest in s.INSEGNE and r2.random() < (.86 if X else .26) and not any(v_ == mest and math.dist(p_, t_) < 70 for v_, t_ in s.viste):
                        s.viste.append((mest, p_)); var = r2.choice(s.INSEGNE[mest]); hb = .98 if var in ('berrettaio', 'drappiere', 'speziale', 'ferraro', 'nave', 'merciaio', 'candelaio') else .78; yi = max(y+2.35+hb/2, min(o['ys']+.2, y+3.4))
                        z = next(((a, v) for v, d_ in (((yi, .66), (yi+.25, .66), (yt+.18+hb/2, .1), (yt+.18+hb/2, -.4), (yi+.5, .66)) if tenda else ((yi, .38), (yi+.25, .38), (yi+.5, .38), (yi+.8, .38))) for a in (o['s1']+d_, o['s0']-d_) if .25 < a < L-.25 and vuoto(a-.10, a+.10, v-hb/2, v+hb/2+.22) and all(math.dist(W(a), t) > 1.6 for t in ultime)), None)
                        if z and not s.muto: s.posa('insegna', W(z[0]), z[1], u, k=s.tav[var]); ing.append((z[0]-.2, z[0]+.2, z[1]-hb/2, z[1]+hb/2+.25)); ultime.append(W(z[0]))
            s.muto = False
            if R.random() < (.8 if nobile else .20) and vuoto(0, .54, y1, gronda) and vuoto(L-.54, L, y1, gronda):       # cantonali
                k = R.randrange(2); y0 = q(.2)-.3; m = max(1, round((gronda-.1-y0)/3)); [s.posa('cantonale', W(0 if e == 0 else L), y0+(gronda-.1-y0)/m*j, u, (1, (gronda-.1-y0)/m/3, 1), k+2*e) for j in range(m) for e in (0, 1)]
            if nobile or R.random() < .10: m = max(1, round(L/2.1)); k = R.randrange(2); [s.posa('archetti', W(L*(j+.5)/m), gronda-.02, u, (L/m/2.1, 1, 1), k) for j in range(m)]
            kd = R.randrange(3); kc = R.randrange(2)
            for o in fin:
                if o.get('cieco'): continue
                w = o['s1']-o['s0']; c = (o['s0']+o['s1'])/2
                if o.get('dav'): s.posa('davanzale', W(c), o['y0'], u, (w+.22, 1, 1), kd)
                if cor and o['tipo'] == 'retto': s.posa('cornice', W(c), o['y0'], u, (w, (o['ys']-o['y0'])/1.4, 1), kc)
            lb_ = [(-.1, .1)]+sorted(occ)+[(L-.1, L+.1)]
            for (_, a0), (a1, _) in zip(lb_, lb_[1:]):
                if a1-a0 > 4.6 and lib > 3.8 and R.random() < .6: s.posa('scala', W((a0+a1)/2), q((a0+a1)/2)-.02, u); occ.append((a0, a1))
                elif a1-a0 > 1.3 and lib > 3.2 and y1-q(a0) > 3.2 and R.random() < .10: s.posa('contrafforte', W((a0+a1)/2), q((a0+a1)/2), u, (1, min(1.3, (y1-q(a0))/3.45), min(1, lib*.2))); occ.append(((a0+a1)/2-.45, (a0+a1)/2+.45))
                elif a1-a0 > 2.2 and R.random() < .30 and vuoto((a0+a1)/2-.7, (a0+a1)/2+.7, q((a0+a1)/2), q((a0+a1)/2)+2.6): s.posa('murato', W((a0+a1)/2), q((a0+a1)/2)+R.uniform(-.1, .5), u)
            s.stretto = nn if lib < 3.6 else None
            if lib > 2.2:       # merci e attrezzi nei tratti liberi del muro
                a = .35
                while a < L-.5:
                    k = next((z for z in occ if z[0] < a+.45 and z[1] > a-.35), None)
                    if k: a = k[1]+.4; continue
                    if R.random() < (.36 if ric else .26):
                        g = lambda da: q(a+da)-.02; t = R.random(); spazio = min([z[0] for z in occ if z[0] > a]+[L])-a; e = R.uniform(.9, 1.1)
                        if t < .26:
                            s.posa('botte', W(a, .42), g(0), None, (e, e, e))
                            if R.random() < .5 and spazio > 1.2: s.posa('botte', W(a+.76, .40), g(.76), None, (.9, .8, .9))
                        elif t < .44:
                            s.posa('cassa', W(a, .06), g(0), u, (e, e, 1))
                            if R.random() < .5: nl = len(s.L); s.posa('cassa', W(a+.05, .10), g(0)+.5*e, u, (.75, .7, .85)); s.su.update({nl: nl-1} if len(s.L) > nl else {})
                        elif t < .58: [s.posa('sacco', W(a+.54*j, .33+.08*(j % 2)), g(.54*j)) for j in range(R.randint(1, 3)) if .46*j < spazio-.3]
                        elif t < .72: s.posa('cesta', W(a, .38), g(0)); R.random() < .5 and spazio > .9 and s.posa('orcio', W(a+.6, .36), g(.6))
                        elif t < .80: s.posa('orcio', W(a, .36), g(0), None, (e, e*R.uniform(.7, 1.2), e))
                        elif t < .92 and spazio > 2.0: s.posa('legnaia', W(a+.85, .03), g(.85), u); a += 1.6
                        elif lib > 4.2 and spazio > 3.0: s.posa('carretto', W(a+.7, .15), g(.7), u); a += 2.4
                        a += R.uniform(1.1, 2.2)
                    a += R.uniform(.6, 1.8)
            s.stretto = None
            if nobile and L > 4: X = [F(.05, y1+.10, .012), F(L-.05, y1+.10, .012), F(L-.05, y1+.50, .012), F(.05, y1+.50, .012)]; X = X if np.dot(np.cross(np.subtract(X[1], X[0]), np.subtract(X[3], X[0])), (nn[0], 0, nn[1])) > 0 else [X[1], X[0], X[3], X[2]]; s.m.quadro('fregio2' if R.random() < .5 else 'fregio', *X); s.conta('fregi')
            if L > 3.4 and lib > 3.0 and R.random() < .07:
                y = y1+(2.9 if gronda-y1 > 6 else 0); k = L*.76/3.5; b = min(.95, lib*.22)/.85
                if vuoto(L*.12, L*.88, y-.30, y+.02):
                    s.posa('ballatoio', W(L/2), y, u, (k, 1, b)); ing.append((L*.1, L*.9, y-.8, y+1.1))
                    if R.random() < .7: ck, cs = s.corda_di(min(4, k*3.3), True); s.posa('panni', W(L/2, .85*b+.05), y+.99, u, (cs, 1, 1), ck)
            if L > 2.6 and R.random() < .035 and ric:
                z = next(((a, q(a)+v) for v in (2.9, 2.5, 3.3, 2.1, 1.8, 3.7, 4.2, 4.7) for a in R.sample((.75, L-.75), 2) if vuoto(a-.55, a+.55, q(a)+v-.55, q(a)+v+1.62) and not q(a)+v-.75 < y1 < q(a)+v+1.75), None)
                if z: s.posa('edicola', W(z[0]), z[1], u); ing.append((z[0]-.6, z[0]+.6, z[1]-.6, z[1]+1.7))
            if zona in ('centro', 'porto') and lib > 3.5 and L > 3:       # bandi affissi ad altezza d'occhi, vicino alle piazze
                m_ = P(L/2); r3 = random.Random(int(abs(m_[0])*100)*17+int(abs(m_[1])*100)); vicino = min(z.distance(Point(*m_)) for z in piazze) < 3
                if r3.random() < (.34 if vicino else .03):
                    z = next((a for a in r3.sample([L*f for f in (.12, .25, .38, .5, .62, .75, .88)], 7) if vuoto(a-.28, a+.28, q(a)+1.2, q(a)+2.0) and not any(e[0]-.1 < a < e[1]+.1 for e in occ)), None)
                    if z: s.posa('grida', W(z), q(z)+1.62, u, k=0); r3.random() < .3 and vuoto(z+.1, z+.75, q(z)+1.2, q(z)+2.0) and z+.7 < L and s.posa('grida', W(z+.40), q(z)+1.55, u, (.8, .8, 1), 0)
            alto = gronda-y1
            if 2.2 < lib < 7.0 and alto > 2 and R.random() < .24:      # panni tesi fino alla casa di fronte
                for _ in range(6):      # l'anello della corda sta nel muro, non davanti a una finestra o a uno scuro
                    a = L*R.uniform(.2, .8); lb = di_fronte(P(a), nn); y = y1+R.uniform(1.0, max(1.2, alto-1.2))
                    if lb < 7.6 and y-q(a) > 4.3 and vuoto(a-.12, a+.12, y-.12, y+.12): s.tesa(F, W, q, nn, L, a, y, lb, y1, gronda, vuoto, di_fronte, P); ing.append((a-.7, a+.7, y-1.4, y+.1)); break
            if 1.8 < lib < 4.6 and alto > 1.5 and R.random() < .20:
                am = next((a for a in (L*.5, L*.3, L*.7) if vuoto(a-.6, a+.6, q(a)+4.2, q(a)+6.6)), None); p = np.array(P(am or L*.5)); lb = di_fronte(p, nn); y = q(am or L*.5)+R.uniform(4.2, 5.2)
                if am and lb < 5 and all(np.hypot(*(p-v)) > 16 for v in usati): usati.append(p); s.gettato(W, q, nn, L, am, y, lb, gronda, vuoto, di_fronte, P, R.uniform(.5, 1.1) if R.random() < .8 else 2.6, R.choice([(1, .95, .9), (.92, .86, .80)]), R.choice(['mattone', 'intonaco2', 'muratura']))
        R.fine()
        import brandale; from dati import M; fissi = [(*brandale.OLMO, 1.6), (*map(float, M((551, 626))), 2.4)]      # gli alberi delle piazze: vedi impacchetta.py
        for ip, p in enumerate(piazze):
            if ip in (6, 7): continue        # alle Erbe il pozzo fu chiuso nel 1404 e riaperto nel 1631; in piazza Colombo nessuna fonte ne parla
            # il pavimento di marmo del duomo resta sgombro: Giordano non vi descrive pozzi
            p = p.difference(Polygon([(-14.5+.671*a+.742*b, -14.5+.742*a-.671*b) for a, b in ((-24, -16), (-24, 16), (-2, 16), (-2, -16))]))
            if p.geom_type == 'MultiPolygon': p = max(p.geoms, key=lambda z: z.area)
            import brandale; bz = p.contains(Point(brandale.POZZO))
            if p.area > 180: c = Point(brandale.POZZO) if bz else p.representative_point(); print('pozzo', round(c.x, 1), round(c.y, 1)); s.pozzo((c.x, c.y), float(T(c.x, c.y)), 0 if bz else 1); fissi.append((c.x, c.y, 2.0))
        import piazze as pz; pz.arreda(s, piazze, polys, tree, fissi+[(-14.5-.742*0-.671*13, -14.5-.742*13, 14)])      # e lo spazio davanti alla facciata
        import arsenale; arsenale.arreda(s)
        from dati import BANCHINE, MURA_PORTO, M; mura = LineString(M(MURA_PORTO)).buffer(1.6); cs = [polys[i] for i in range(len(polys))]
        s.porto(LineString(M(BANCHINE)), lambda x, z: max(float(T(x, z)), 0) if float(T(x, z)) > 0 else -1, lambda g: g.intersects(mura) or len([i for i in tree.query(g) if polys[i].intersects(g)]) > 0)
        import json, os; json.dump(dict(nomi=s.nomi, L=s.L, su=list(s.su.items()), dentro=s.dentro, voltoni=[[list(map(list, g.exterior.coords)) for g in v[1]] for v in s.voltoni]), open(os.path.join(TMP, 'arredo.json'), 'w')); print('arredo', len(s.L), s.n)
