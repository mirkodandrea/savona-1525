"""Legname tondo, legature e pietre lavorate a mano per tende, banchi e soglie: niente e' dritto, niente e' uguale. Forme prese dai riferimenti disegnati da Codex (ricerca/ispezione); tutto ipotetico, per analogia."""
import math, random, numpy as np
def _ass(d):
    u = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)); u = u/np.linalg.norm(u); return u, np.cross(d, u)
def tubo(M, mat, P, r, col, n=7, tappi=True, R=None, ao=-1.):
    """polilinea P con raggi r; con R la sezione e' un poco irregolare"""
    P = np.array(P, float); r = np.broadcast_to(np.asarray(r, float), (len(P),)); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]+1e-9; u, v = _ass(T[len(T)//2]); k = [1+(R.uniform(-.12, .12) if R else 0) for _ in range(n)]; A, N = [], []
    for p, t, q in zip(P, T, r):
        a = u-t*np.dot(u, t); a /= np.linalg.norm(a); b = np.cross(t, a); d = np.array([a*math.cos(2*math.pi*i/n)+b*math.sin(2*math.pi*i/n) for i in range(n)]); N.append(d); A.append(p+d*q*np.array(k)[:, None])
    for i in range(len(P)-1):
        for j in range(n):
            z = (j+1) % n; Q = [(i, j), (i, z), (i+1, z), (i+1, j)]; g = np.cross(A[i][z]-A[i][j], A[i+1][j]-A[i][j]); Q = Q if g@N[i][j] > 0 else Q[::-1]; M.quad(mat, *[tuple(A[a][b]) for a, b in Q], tuple(col), ao, [tuple(N[a][b]) for a, b in Q])
    if tappi:
        for i, s in ((0, -1), (-1, 1)): Q = [tuple(x) for x in A[i]]; g = np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0])); M.fan(mat, Q if g@(T[i]*s) > 0 else Q[::-1], tuple(min(1., x*1.45) for x in col))
def palo(M, a, b, r, R, col=None, storto=.022):
    """palo di castagno scortecciato: si assottiglia, fa la pancia, ha qualche nodo"""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b-a); u, v = _ass((b-a)/L); f, g = R.uniform(0, 6.3), R.uniform(0, 6.3); m = 6 if L > 1.2 else 4; t = np.linspace(0, 1, m+1); w = storto*min(L, 2.6); col = col or R.choice([(.50, .40, .30), (.44, .35, .27), (.56, .46, .35), (.40, .33, .27)])
    P = [a+(b-a)*x+u*w*(math.sin(3.1*x+f)-math.sin(f)*(1-x)-math.sin(3.1+f)*x)+v*w*(math.sin(4.7*x+g)-math.sin(g)*(1-x)-math.sin(4.7+g)*x) for x in t]; q = [r*(1.10-.24*x)*R.uniform(.93, 1.10) for x in t]; tubo(M, 'legno', P, q, col, 7, True, R); return np.array(P), np.array(q)
def legatura(M, p, asse, r, R, capo=True):
    """tre giri di canapa attorno a due pali che si incrociano in p, e un capo che pende"""
    p = np.array(p, float); d = np.array(asse, float); d /= np.linalg.norm(d); u, v = _ass(d); c = tuple(x*R.uniform(.85, 1.1) for x in (.56, .45, .28)); g = 3
    P = [p+d*(.034*(i/10-g/2))+(u*math.cos(i*math.pi/5)+v*math.sin(i*math.pi/5))*(r+.010+.006*math.sin(i*1.7)) for i in range(g*10+1)]; tubo(M, 'stoffa', P, .0085, c, 4, False)
    if capo: q = P[-1]; h = R.uniform(.10, .30); tubo(M, 'stoffa', [q, q+np.array([R.uniform(-.02, .02), -h*.5, R.uniform(-.02, .02)])+u*.03, q+np.array([R.uniform(-.04, .04), -h, R.uniform(-.04, .04)])+u*.02], [.007, .006, .009], c, 4, False)
def gradino(M, F, x0, x1, y0, y1, b0, b1, R, col=(.46, .42, .35)):
    """soglia di un pezzo solo: fronte e spigoli arrotondati, incavata nel mezzo dal passaggio, un angolo scheggiato. b1 e' il lato verso la via"""
    n = 9; X = np.linspace(x0, x1, n); f = R.uniform(0, 6.3); ch = R.randrange(4); r = .035; W = x1-x0; k = R.uniform(.82, 1.12); c = tuple(x*k for x in col); pr = [(b0, 0), (b1-r*2.2, 0), (b1-r, -.006), (b1-.008, -r*.6), (b1, -r*1.5), (b1+.006, None)]; G = []
    for i, x in enumerate(X):
        s = (x-x0)/W; us = .017*math.exp(-((s-.5-.06*math.sin(f))/.23)**2); e = .5+.5*math.cos(f+i*1.9); an = (.030 if ch < 2 and i == (0 if ch else n-1) else .012 if i in (0, n-1) else 0); G.append([(x+(.008*math.sin(f+j) if 0 < i < n-1 else 0), (y1-us*(1 if j < 4 else .4)+(d or 0)-an*(j > 0)-.004*e) if d is not None else y0, b-us*.8*(j > 1)-an*.7*(j > 1)+.007*e*(j > 2)) for j, (b, d) in enumerate(pr)])
    A = np.array([[F(*p) for p in q] for q in G], float); N = np.cross(np.gradient(A, axis=0), np.gradient(A, axis=1)); N /= np.linalg.norm(N, axis=2, keepdims=True)+1e-9; N = N if N[n//2, 1, 1] > 0 else -N; m = len(pr); I = lambda i, j: tuple(A[i, j])
    for i in range(n-1):
        for j in range(m-1): Q = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]; g = np.cross(A[Q[1]]-A[Q[0]], A[Q[3]]-A[Q[0]]); Q = Q if g@N[Q[0]] > 0 else Q[::-1]; M.quad('concio', *[I(*q) for q in Q], c, -1, [tuple(N[q]) for q in Q])
    for i, s in ((0, -1), (n-1, 1)): Q = [I(i, j) for j in range(m)]+[tuple(F(X[i], y0, b0))]; o = np.subtract(F(s, 0, 0), F(0, 0, 0)); g = np.cross(np.subtract(Q[1], Q[-1]), np.subtract(Q[2], Q[-1])); M.fan('concio', Q if g@o > 0 else Q[::-1], c)
