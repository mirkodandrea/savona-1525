"""Tende di mercato e di bottega: teli di canapa o lino greggio, a strisce cucite larghe quanto il telaio (circa 70 cm), rattoppati, gettati su due pertiche e legati agli angoli. Pertiche storte, telo che si affossa, lembo davanti che pende disuguale. Forma e colori sono ipotetici."""
import math, random, numpy as np
from maglia import stessa
CANAPA = [(.50, .43, .31), (.44, .37, .26), (.56, .50, .38), (.40, .35, .27), (.48, .40, .27), (.52, .47, .37)]
TINTE = [(.40, .22, .15), (.25, .29, .32), (.44, .33, .15), (.29, .31, .20)]      # robbia, guado, reseda e bigio, slavati dal sole
def telone(s, F, dietro, davanti, R, lembo=.22, fossa=.16, tinte=.16, fianco=.20, retro=.12):
    """dietro e davanti: ((a, y, b), (a, y, b)) capi delle due pertiche, da sinistra a destra. Il telo sporge oltre le pertiche su ogni lato; in uv.y, oltre ai metri, 100*k dice quanto quel punto e' libero di muoversi al vento (k 0-10)"""
    D0, D1, A0, A1 = [np.array(p, float) for p in (*dietro, *davanti)]; col = np.array(R.choice(TINTE if R.random() < tinte else CANAPA))*R.uniform(.9, 1.08); w = np.linalg.norm(A1-A0); prof = np.linalg.norm((D0+D1-A0-A1)/2)
    n = max(8, int(w/.19)); fa, fb, fc, fd = (R.uniform(0, 6.3) for _ in range(4)); stringe = R.uniform(.012, .04); pende = R.uniform(-.45, .45); L = [fianco*R.uniform(.45, 1.5), fianco*R.uniform(.45, 1.5)]; Lr = retro*R.uniform(.6, 1.4)
    U = [-1, -.66, -.33]+[i/n for i in range(n+1)]+[1.33, 1.66, 2]; V = [-1, -.5, 0, .1, .26, .42, .58, .74, .9, 1, 1.25, 1.5, 1.75, 2]; X = np.zeros((len(U), len(V), 3)); K = np.zeros((len(U), len(V)), int); lu = np.zeros((len(U), len(V))); lv = np.zeros((len(U), len(V)))
    for i, uu in enumerate(U):
        u = min(1, max(0, uu)); tu = abs(uu-u); lato = 0 if uu < 0 else 1
        for j, vv in enumerate(V):
            k = min(1, max(0, vv)); tv = abs(vv-k); e = math.sin(math.pi*k); q = u+(.5-u)*2*stringe*e; p = (D0+(D1-D0)*q)*(1-k)+(A0+(A1-A0)*q)*k
            p[1] += .056-fossa*e*(.5+.5*math.sin(math.pi*u))-.022*e*math.sin(u*9+fa+2*k)-.012*e*math.sin(u*23+fb); l = 0
            if vv > 1: l = lembo*(1+pende*(2*u-1)+.24*math.sin(u*5.1+fc)+.12*math.sin(u*17+fd)); p[1] -= l*tv**1.15; p[2] += .036*min(1, tv*3)+.030*tv*math.sin(u*13+fa)
            if vv < 0: l = Lr*(1+.3*math.sin(u*6+fd)); p[1] -= l*tv**1.15; p[2] -= .036*min(1, tv*2)+.02*tv*math.sin(u*11+fb)
            m = L[lato]*(1+.30*math.sin(k*4.3+fc+lato)+.12*math.sin(k*15+fa)) if tu else 0
            if tu: p[0] += (1 if lato else -1)*m*tu*(.62-.24*tu)+(1 if lato else -1)*.022*tu*math.sin(k*12+fb); p[1] -= m*.86*tu**1.35
            X[i, j] = p; K[i, j] = round(10*max(.10+.9*max(tu, tv) if tu or tv else 0, .30*e*math.sin(math.pi*u))); lu[i, j] = w*u+(1 if lato else -1)*m*tu; lv[i, j] = prof*k+(1 if vv > 0 else -1)*l*tv
    W = np.array([[F(*p) for p in r] for r in X], float); du = np.gradient(W, axis=0); dv = np.gradient(W, axis=1); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=2, keepdims=True)+1e-9
    if N[len(U)//2, 5, 1] < 0: N = -N
    S = W-N*.014; o = R.randint(1, 9)*1.44+R.random(); r = R.randint(1, 9)*1.44+R.random(); uv = lambda i, j: (o+lu[i, j], r+lv[i, j]+100*int(K[i, j]))
    for i in range(len(U)-1):
        for j in range(len(V)-1):
            q = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]; g = np.cross(W[q[1]]-W[q[0]], W[q[3]]-W[q[0]]); q = q if g@N[q[0]] > 0 else q[::-1]; k = stessa(q); c = tuple(col)
            s.m.quad('tenda', *[tuple(W[z]) for z in q], c, .92, [tuple(N[z]) for z in q], uv=[uv(*z) for z in q]); s.m.quad('tenda', *[tuple(S[z]) for z in k], tuple(col*.62), .55, [tuple(-N[z]) for z in k], uv=[uv(*z) for z in k])
    for (a, b, c_), e in ((D0, -1), (D1, 1), (A0, -1), (A1, 1)):      # i lacci: due giri attorno alla pertica e un capo che pende
        s.asta(F(a+e*.05, b+.035, c_+.03), F(a+e*.05, b-.035, c_+.03), .008, 'stoffa', (.42, .34, .22)); s.asta(F(a+e*.05, b-.03, c_+.034), F(a+e*(.06+R.uniform(0, .04)), b-R.uniform(.18, .34), c_+.03), .006, 'stoffa', (.42, .34, .22))
