"""Tende di mercato e di bottega: teli di canapa o lino greggio, a strisce cucite larghe quanto il telaio (circa 70 cm), rattoppati, gettati su due pertiche e legati agli angoli. Pertiche storte, telo che si affossa, lembo davanti che pende disuguale. Forma e colori sono ipotetici."""
import math, random, numpy as np
from maglia import stessa
CANAPA = [(.50, .43, .31), (.44, .37, .26), (.56, .50, .38), (.40, .35, .27), (.48, .40, .27), (.52, .47, .37)]
TINTE = [(.40, .22, .15), (.25, .29, .32), (.44, .33, .15), (.29, .31, .20)]      # robbia, guado, reseda e bigio, slavati dal sole
def telone(s, F, dietro, davanti, pali, R, lembo=.22, fossa=.16, tinte=.16, fianco=.20, retro=.12, oltre=0., ritti=()):
    """dietro e davanti: ((a, y, b), (a, y, b)) capi delle due pertiche, da sinistra a destra. pali: (punti, raggi) delle due pertiche, come li rende legname.palo: il telo ci poggia sopra, li scavalca e ricade fuori; dietro sporge almeno di `oltre` (i ritti). ritti: (punti, raggi) degli altri legni sotto il telo: vicino al legno il vento lo muove meno. Il telo sporge oltre le pertiche su ogni lato; in uv.y, oltre ai metri, 100*k dice quanto quel punto e' libero di muoversi al vento (k 0-10)"""
    D0, D1, A0, A1 = [np.array(p, float) for p in (*dietro, *davanti)]; col = np.array(R.choice(TINTE if R.random() < tinte else CANAPA))*R.uniform(.9, 1.08); w = np.linalg.norm(A1-A0); prof = np.linalg.norm((D0+D1-A0-A1)/2)
    O = np.array(F(0, 0, 0), float); Mi = np.linalg.inv(np.array([np.subtract(F(*e), O) for e in np.eye(3)], float).T); PP = [((P_-O)@Mi.T, q_) for P_, q_ in pali]; PP = [(P_[o_], q_[o_]) for P_, q_ in PP for o_ in [np.argsort(P_[:, 0])]]
    def palo(i, x): P_, q_ = PP[i]; return np.interp(x, P_[:, 0], P_[:, 1]), np.interp(x, P_[:, 0], P_[:, 2]), float(np.interp(x, P_[:, 0], q_))
    n = max(8, int(w/.19)); fa, fb, fc, fd = (R.uniform(0, 6.3) for _ in range(4)); stringe = R.uniform(.012, .04); pende = R.uniform(-.45, .45); L = [fianco*R.uniform(.45, 1.5), fianco*R.uniform(.45, 1.5)]; Lr = retro*R.uniform(.6, 1.4)
    U = [-1, -.66, -.33, -.12]+[i/n for i in range(n+1)]+[1.12, 1.33, 1.66, 2]; g = .065/prof; V = [-1, -.5, -.2, 0, g, .1, .26, .42, .58, .74, .9, 1-g, 1, 1.2, 1.45,  1.75, 2]; X = np.zeros((len(U), len(V), 3)); K = np.zeros((len(U), len(V)), int); lu = np.zeros((len(U), len(V))); lv = np.zeros((len(U), len(V)))
    for i, uu in enumerate(U):
        u = min(1, max(0, uu)); tu = abs(uu-u); lato = 0 if uu < 0 else 1
        for j, vv in enumerate(V):
            k = min(1, max(0, vv)); tv = abs(vv-k); e = math.sin(math.pi*k); q = u+(.5-u)*2*stringe*e; Q = [D0+(D1-D0)*q, A0+(A1-A0)*q]; Z = [palo(z, Q[z][0]) for z in (0, 1)]
            for z in (0, 1): Q[z] = np.array((Q[z][0], Z[z][0]+1.06*Z[z][2]+.032, Z[z][1]))      # la pelle di sotto resta due centimetri sopra il legno
            p = Q[0]*(1-k)+Q[1]*k
            p[1] -= fossa*e*(.5+.5*math.sin(math.pi*u))+.022*e*math.sin(u*9+fa+2*k)+.012*e*math.sin(u*23+fb); l = 0
            if j in (V.index(g), V.index(1-g)): p[1] = max(p[1], Q[int(k > .5)][1]-.006)      # appena passata la pertica il telo non scende ancora
            if vv > 1: l = lembo*(1+pende*(2*u-1)+.24*math.sin(u*5.1+fc)+.12*math.sin(u*17+fd)); p[1] -= l*(max(0., tv-.2)/.8)**1.15; p[2] += (Z[1][2]*1.12+.036)*min(1, tv/.2)+.015*tv*(1+math.sin(u*13+fa))
            if vv < 0: l = Lr*(1+.3*math.sin(u*6+fd)); p[1] -= l*(max(0., tv-.2)/.8)**1.15; p[2] -= max(oltre, Z[0][2]*1.12+.036)*min(1, tv/.2)+.012*tv*(1+math.sin(u*11+fb))
            m = L[lato]*(1+.30*math.sin(k*4.3+fc+lato)+.12*math.sin(k*15+fa)) if tu else 0
            es = 0
            if tu:      # prima si scavalcano le teste delle pertiche, poi si ricade
                es = max(0., max((1 if lato else -1)*(P_[-1 if lato else 0, 0]-p[0]) for P_, _ in PP))*(1-k if vv < 0 else 1)+.02; es *= min(1, tu/.12)
                p[0] += (1 if lato else -1)*(es+m*tu*(.62-.24*tu)+.011*tu*(1+math.sin(k*12+fb))); p[1] -= m*.86*(max(0., tu-.12)/.88)**1.35
            X[i, j] = p; K[i, j] = round(10*max(.10+.7*max(tu, tv) if tu or tv else 0, .30*e*math.sin(math.pi*u))); lu[i, j] = w*u+(1 if lato else -1)*(es+m*tu); lv[i, j] = prof*k+(1 if vv > 0 else -1)*l*tv
    W = np.array([[F(*p) for p in r] for r in X], float)
    d = np.full(W.shape[:2], 9.)      # distanza di ogni punto dal legno: l'ondeggiare non deve mai arrivarci
    for P_, q_ in (*pali, *ritti):
        for a_, b_, r_ in zip(P_, P_[1:], np.maximum(q_[1:], q_[:-1])): t_ = np.clip((W-a_)@(b_-a_)/((b_-a_)@(b_-a_)+1e-12), 0, 1); d = np.minimum(d, np.linalg.norm(W-a_-t_[..., None]*(b_-a_), axis=2)-1.12*r_)
    K = np.minimum(K, (10*np.sqrt(np.maximum(d-.02, 0)/(.105*1.38*.9))).astype(int))
    du = np.gradient(W, axis=0); dv = np.gradient(W, axis=1); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=2, keepdims=True)+1e-9
    if N[len(U)//2, V.index(.42), 1] < 0: N = -N
    S = W-N*.014; o = R.randint(1, 9)*1.44+R.random(); r = R.randint(1, 9)*1.44+R.random(); uv = lambda i, j: (o+lu[i, j], r+lv[i, j]+100*int(K[i, j]))
    for i in range(len(U)-1):
        for j in range(len(V)-1):
            q = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]; g = np.cross(W[q[1]]-W[q[0]], W[q[3]]-W[q[0]]); q = q if g@N[q[0]] > 0 else q[::-1]; k = stessa(q); c = tuple(col)
            s.m.quad('tenda', *[tuple(W[z]) for z in q], c, .92, [tuple(N[z]) for z in q], uv=[uv(*z) for z in q]); s.m.quad('tenda', *[tuple(S[z]) for z in k], tuple(col*.62), .55, [tuple(-N[z]) for z in k], uv=[uv(*z) for z in k])
    for z, (a, b, c_), e in ((0, D0, -1), (0, D1, 1), (1, A0, -1), (1, A1, 1)):      # i lacci: due giri attorno alla pertica e un capo che pende
        y_, z_, r_ = palo(z, a+e*.02); zz = z_+(r_*1.1+.006)*(1 if z else -1)
        s.asta(F(a+e*.02, y_+r_, zz), F(a+e*.02, y_-r_, zz), .008, 'stoffa', (.42, .34, .22)); s.asta(F(a+e*.02, y_-r_, zz), F(a+e*(.03+R.uniform(0, .04)), y_-R.uniform(.18, .34), zz), .006, 'stoffa', (.42, .34, .22))
