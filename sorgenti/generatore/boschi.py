"""Boschi, oliveti e siepi fuori dalle mura e sui colli: posizioni per gli impostori (web/src/boschi.js).
Distribuzione ipotetica: macchia e castagni in alto, ulivi e frutteti sui pendii bassi, siepi lungo i campi. Fitti vicino, a gruppi lontano."""
import os, json, numpy as np, cv2
from maglia import *
from dati import *
import terreno as TR

def rumore(x, z, scala, seme):
    g = np.random.default_rng(seme).random((257, 257)); u, v = (x/scala) % 256, (z/scala) % 256; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u-i, v-j; a, b = a*a*(3-2*a), b*b*(3-2*b)
    return (g[j, i]*(1-a)+g[j, i+1]*a)*(1-b)+(g[j+1, i]*(1-a)+g[j+1, i+1]*a)*b
def fbm(x, z, s, k): return rumore(x, z, s, k)*.55+rumore(x, z, s*.45, k+1)*.29+rumore(x, z, s*.2, k+2)*.16
def liscia(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)

def superficie(T, lont):
    """quota della superficie disegnata: triangoli da 60 m lontano, terreno fine vicino"""
    passo = 60.; xs = np.arange(-11090, 9911, passo); zs = np.arange(-11290, 8711, passo); X, Z = np.meshgrid(xs, zs); H = lont(X, Z).astype(np.float32); C = (-1090, 1090, -1290, 490)
    def alt(x, z):
        u, v = (x+11090)/passo, (z+11290)/passo; i, j = np.clip(u.astype(int), 0, len(xs)-2), np.clip(v.astype(int), 0, len(zs)-2); a, b = u-i, v-j; h = np.where(b >= a, H[j, i]*(1-b)+H[j+1, i]*(b-a)+H[j+1, i+1]*a, H[j, i]*(1-a)+H[j, i+1]*(a-b)+H[j+1, i+1]*b)
        d = (x > C[0]) & (x < C[1]) & (z > C[2]) & (z < C[3]); return np.where(d, T(np.clip(x, C[0], C[1]), np.clip(z, C[2], C[3])), h), d
    return alt

def semina(T, lont, out):
    """boschi.bin: x, y, z, larghezza, altezza, tipo (0 latifoglia, 1 olivo, 2 pino, 3 cipresso, 4 gruppo di chiome), tinta"""
    from shapely.geometry import Polygon
    from shapely import contains_xy
    g = np.random.default_rng(77); L = []; mu = Polygon(M(MURA_TERRA+MURA_NORD+[(1040, 1000), (904, 1095), (650, 1408), (447, 1702), (222, 1565)])).buffer(0).convex_hull.buffer(24); D = np.load(os.path.join(TMP, 'dist.npz'))['dc'].astype(np.float32)
    su = cv2.imread(os.path.join(TMP, 'suoli.png'))[..., ::-1]; su = cv2.dilate(su.max(2), np.ones((9, 9), np.uint8))
    passo = 60.; xs = np.arange(-11090, 9911, passo); zs = np.arange(-11290, 8711, passo); X, Z = np.meshgrid(xs, zs); H = lont(X, Z).astype(np.float32); C = (-1090, 1090, -1290, 490)
    def alt(x, z):      # stessa superficie disegnata: triangoli da 60 m lontano, terreno fine vicino
        u, v = (x+11090)/passo, (z+11290)/passo; i, j = np.clip(u.astype(int), 0, len(xs)-2), np.clip(v.astype(int), 0, len(zs)-2); a, b = u-i, v-j; h = np.where(b >= a, H[j, i]*(1-b)+H[j+1, i]*(b-a)+H[j+1, i+1]*a, H[j, i]*(1-a)+H[j, i+1]*(a-b)+H[j+1, i+1]*b)
        d = (x > C[0]) & (x < C[1]) & (z > C[2]) & (z < C[3]); return np.where(d, T(x, z), h), d
    from scipy.spatial import cKDTree; PAESI = cKDTree(np.load(os.path.join(TMP, 'paesi.npy')))
    cx, cz = 40., -330.
    def anello(r0, r1, area, largo, gruppo):
        n = int(np.pi*(r1*r1-r0*r0)/area); r = np.sqrt(g.uniform(r0*r0, r1*r1, n)); t = g.uniform(0, 6.2832, n); x, z = cx+r*np.cos(t), cz+r*np.sin(t); k = (x > -11000) & (x < 9850) & (z > -11200) & (z < 8650); x, z = x[k], z[k]; y, d = alt(x, z)
        mare = np.minimum.reduce([alt(x+a, z+b)[0] for a, b in ((30, 0), (-30, 0), (0, 30), (0, -30))]); i, j = np.clip((x-T.x0).round().astype(int), 0, D.shape[1]-1), np.clip((z-T.z0).round().astype(int), 0, D.shape[0]-1)
        ok = np.where(d, (D[j, i] > 46) & (y > 2), (y > 4) & (mare > 1.5)); a, b = ((x+260)/.45).astype(int), ((z+780)/.45).astype(int); q = (a >= 0) & (a < 2048) & (b >= 0) & (b < 2048); ok &= ~(q & (su[np.clip(b, 0, 2047), np.clip(a, 0, 2047)] > 60)) & ~contains_xy(mu, x, z); import costa; ok &= costa.libera(T, x, z)      # fasce coltivate di Valloria
        ga, gb = (x-391.6)*.7785-(z+929.1)*.6277, (x-391.6)*.6277+(z+929.1)*.7785; ok &= ~((ga > -30) & (ga < 47) & (np.abs(gb) < 15)) & ~((ga > 0) & (ga < 34) & (gb > 0) & (gb < 40)) & ~((ga > -190) & (ga < 0) & (np.abs(gb-6*np.sin(ga/30)) < 5))      # sagrato, convento e salita di S. Giacomo
        dp_ = PAESI.query(np.c_[x, z])[0]; ok &= (dp_ > 14+largo*.62+90*g.random(len(x))) & ((dp_ > 520) | (y > 45) | (g.random(len(x)) < .02+.40*np.clip((dp_-260)/260, 0, 1)))      # campi e vigne attorno ai paesi
        f = fbm(x, z, 420, 5); m = fbm(x, z, 90, 9); colle = liscia(14, 60, y); bosco = liscia(.40, .50, f+.16*colle+.10*liscia(200, 600, y)-.03); radura = liscia(.36, .46, m); bosco = bosco*np.where(np.hypot(x-cx, z-cz) < 1700, liscia(9, 26, y), 1)      # la piana e' coltivata
        import fiume; dentro_ = d & (x > -1090) & (z < 480); ok &= ~dentro_ | fiume.libero(T, x, z, 2); ulivi = liscia(.50, .56, fbm(x, z, 260, 21))*(1-liscia(120, 260, y))*(1-bosco)
        s = np.array([.95, .31]); w1, w2 = (.95*x-.31*z)/46, (.31*x+.95*z)/31; siepe = ((np.abs(w1-np.round(w1)) < .045) | (np.abs(w2-np.round(w2)) < .055))*(rumore(np.floor(w1)*7.3, np.floor(w2)*5.1, 1., 31) > .38)*(1-colle)*(r_ := np.hypot(x-cx, z-cz) < 1500)
        if not gruppo:      # nella finestra fine decide il terreno: rive, confini, boschetti
            aj, ai = np.clip((z-T.z0).round().astype(int), 0, D.shape[0]-1), np.clip((x-T.x0).round().astype(int), 0, D.shape[1]-1); campo = T.kp[aj, ai]*d; siepe = np.where(d, np.maximum(T.conf[aj, ai], T.riva[aj, ai]*.8), siepe); ulivi = ulivi*(1-campo); bosco = bosco*(1-campo); sparsi = np.where(d, T.alb[aj, ai]*.9, .02*liscia(.5, .62, m)); ok &= ~d | (T.dmura[aj, ai] > 200+60*g.random(len(x)))
        else: sparsi = np.full(len(x), .035)
        p = np.maximum.reduce([bosco*(.35+.65*radura), ulivi*.62, siepe*.95, sparsi]); ok &= g.random(len(x)) < p; x, z, y, bo, ul, si = x[ok], z[ok], y[ok], bosco[ok], ulivi[ok], siepe[ok]; n = len(x); u = g.random(n)
        tipo = np.where(ul > np.maximum(bo, si), 1, np.where(si > bo, np.where(u < .12, 3, 0), np.where(u < .20, 2, 0))).astype(float); la = g.uniform(.75, 1.3, n)*largo; al = la*np.array([.95, .80, 1.05, 3.3])[tipo.astype(int)]
        la = np.where(tipo == 1, la*.72, np.where(tipo == 3, la*.30, la)); al = np.where(tipo == 1, al*.72, np.where(tipo == 3, la*4.2, al)); 
        if gruppo: tipo[:] = 4; la = g.uniform(.8, 1.35, n)*largo; al = la*g.uniform(.34, .46, n)
        L.append(np.c_[x, y-(.25 if not gruppo else al*.10), z, la, al, tipo, np.clip(fbm(x, z, 130, 41)*.7+g.uniform(0, .3, n), 0, 1)])
    anello(230, 1250, 42, 7.0, False); anello(1250, 2400, 170, 11., False); anello(2300, 4600, 520, 36., True); anello(4500, 9800, 2300, 74., True)
    import fiume, costa
    def buono(x, z):
        i, j = (x-T.x0).round().astype(int), (z-T.z0).round().astype(int); a, b = ((x+260)/.45).astype(int), ((z+780)/.45).astype(int); q = (a >= 0) & (a < 2048) & (b >= 0) & (b < 2048); y = T(x, z)
        return (D[j, i] > 48) & (y > 1.5) & (y < 24) & ~(q & (su[np.clip(b, 0, 2047), np.clip(a, 0, 2047)] > 60)) & ~contains_xy(mu, x, z) & costa.libera(T, x, z)
    L.append(fiume.filari(T, buono)); L.append(np.load(os.path.join(TMP, 'cespugli.npy')))
    A = np.concatenate(L).astype(np.float32); A.tofile(os.path.join(out, 'boschi.bin')); print('boschi', [len(q) for q in L], len(A), 'MB', A.nbytes/1e6)
