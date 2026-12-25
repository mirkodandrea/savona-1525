"""Orizzonte reale: rilievo fino a 60 km (Terrarium, zoom 11), isole di Bergeggi e Gallinara dal contorno OpenStreetMap, curvatura terrestre con rifrazione."""
import os, math
import numpy as np, cv2
from scipy.ndimage import map_coordinates, distance_transform_edt, gaussian_filter
from dati import *
import terreno as TR
G = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'geo', 'lontano.npz')); HL = G['H'].astype(np.float32)
PX, PY = 4285*256+float(TR.DEM['tx']), 2965*256+float(TR.DEM['ty']); MPP = float(TR.DEM['mpp']); Q0 = M((865, 440)); ca, sa = math.cos(TR.AZ), math.sin(TR.AZ)   # pixel zoom 13 della darsena

def geo(lat, lon):
    """latitudine e longitudine -> metri scena"""
    n = 256*2**13; e = ((lon+180)/360*n-PX)*MPP; nd = (PY-(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n)*MPP
    return Q0[0]+e*ca+nd*sa, Q0[1]+e*sa-nd*ca

def cala(x, z): return (np.asarray(x)**2+np.asarray(z)**2)/(2*6371e3*7/6)

def quota(x, z):
    """quota reale con curvatura; sotto il mare -> -6"""
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); dx, dz = x-Q0[0], z-Q0[1]; e = (dx*ca+dz*sa)/MPP; n = (dx*sa-dz*ca)/MPP
    lon = map_coordinates(HL, [(PY-n)/4-int(G['y0'])*256, (PX+e)/4-int(G['x0'])*256], order=1, mode='nearest')
    i, j = float(TR.DEM['tx'])+e, float(TR.DEM['ty'])-n; Hv = TR.DEM['H']; b = np.clip(np.minimum.reduce([i, j, Hv.shape[1]-1-i, Hv.shape[0]-1-j])/40, 0, 1)
    h = np.where(b > 0, map_coordinates(Hv, [j, i], order=1, mode='nearest')*b+lon*(1-b), lon)
    return np.where(h < 1.2, -6, np.maximum(h-cala(x, z), -6))

def corona(x0, x1, z0, z1, r, buco=None, gonna=120.):
    """griglia senza le celle interamente in mare, con un orlo verso il basso lungo il buco"""
    xs, zs = np.arange(x0, x1+r/2, r), np.arange(z0, z1+r/2, r); X, Z = np.meshgrid(xs, zs); h = quota(X, Z); W, H = len(xs), len(zs)
    gz, gx = np.gradient(np.maximum(h, 0), r); N = np.stack([-gx, np.ones_like(X), -gz], -1).reshape(-1, 3); N /= np.linalg.norm(N, axis=1)[:, None]
    i = np.arange(W*H).reshape(H, W); a, b, c, d = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel(); P = np.stack([X, h, Z], -1).reshape(-1, 3); y = P[:, 1]
    k = np.maximum.reduce([y[a], y[b], y[c], y[d]]) > -5.9
    if buco is not None: cx, cz = (P[a, 0]+P[c, 0])/2, (P[a, 2]+P[c, 2])/2; k &= ~((cx > buco[0]) & (cx < buco[1]) & (cz > buco[2]) & (cz < buco[3]))
    a, b, c, d = a[k], b[k], c[k], d[k]; T = np.stack([a, d, c, a, c, b], 1).ravel()
    if buco is not None:     # orlo che chiude la giunta con la griglia piu' fitta
        E = [(p, q) for p, q, fuori in ((b, a, np.isclose(P[a, 2], buco[3])), (c, d, np.isclose(P[c, 2], buco[2])), (a, d, np.isclose(P[a, 0], buco[1])), (b, c, np.isclose(P[c, 0], buco[0]))) for p, q in [(p[fuori], q[fuori])]]
        p = np.concatenate([e[0] for e in E]); q = np.concatenate([e[1] for e in E]); n0 = len(P); P = np.r_[P, P[p]-[0, gonna, 0], P[q]-[0, gonna, 0]]; N = np.r_[N, N[p], N[q]]; m = np.arange(len(p)); T = np.r_[T, np.stack([p, q, n0+len(p)+m, p, n0+len(p)+m, n0+m], 1).ravel(), np.stack([p, n0+len(p)+m, q, p, n0+m, n0+len(p)+m], 1).ravel()]
    u, inv = np.unique(T, return_inverse=True); return P[u], N[u], inv

def isola(cont, alt, r, seme):
    """isola dal contorno reale; quota della cima nota, forma del rilievo interpolata"""
    p = np.array([geo(*c) for c in cont]); x0, z0 = p.min(0)-6*r; W, H = (np.ceil((p.max(0)-p.min(0))/r)+13).astype(int); s = 4
    im = np.zeros((H*s, W*s), np.uint8); cv2.fillPoly(im, [np.round((p-[x0, z0])/r*s).astype(np.int32)], 1); d = cv2.resize((distance_transform_edt(im)*r/s-distance_transform_edt(1-im)*r/s).astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)
    t = np.clip(d/d.max(), 0, 1); h = alt*t**.62; h *= 1+.13*TR.rumore((H, W), 9, seme, 3)*np.clip(t*3, 0, 1)*(1-t); h = np.where(d > 0, h+.8, np.maximum(d*.7, -6)); X, Z = np.meshgrid(x0+np.arange(W)*r, z0+np.arange(H)*r); h = h-cala(X, Z)*(h > -3)
    gz, gx = np.gradient(h, r); N = np.stack([-gx, np.ones_like(X), -gz], -1).reshape(-1, 3); N /= np.linalg.norm(N, axis=1)[:, None]; i = np.arange(W*H).reshape(H, W); a, b, c, e = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel()
    return np.stack([X, h, Z], -1).reshape(-1, 3), N, np.stack([a, e, c, a, c, b], 1).ravel()

def aggiungi(g):
    A = (-11090, 9910, -11290, 8710); B = (A[0]-15000, A[1]+15000, A[2]-15000, A[3]+15000); bia = lambda P, r=0: np.c_[np.zeros(len(P)), np.full(len(P), r), np.zeros(len(P)), np.ones(len(P))]
    for n, q in (('terra4', corona(*B, 125., A)), ('terra5', corona(B[0]-40000, B[1]+40000, B[2]-40000, B[3]+40000, 500., B, 260.))): print(n, g.mesh(n, 'terra', q[0], q[1], bia(q[0]), None, q[2]))
    for n, c, alt, r, s in (('terra6', G['bergeggi'], 53., 4., 5),): q = isola(c, alt, r, s); print(n, g.mesh(n, 'terra', q[0], q[1], bia(q[0], .6), None, q[2]), 'cima %.0f m' % q[0][:, 1].max(), 'centro', q[0][q[0][:, 1].argmax()].round())
if __name__ == '__main__':
    for n, la, lo in (('Bergeggi', 44.2344, 8.4449), ('Beigua', 44.433392, 8.5657), ('Capo Noli', 44.19556, 8.42513), ('Settepani', 44.24576, 8.19769), ('Carmo di Loano', 44.17727, 8.18766), ('Portofino', 44.3267, 9.1689), ('Reixa', 44.45095, 8.66722), ('Gallinara', 44.0252, 8.2265)): x, z = geo(la, lo); print(n, round(x), round(z), 'quota', float(quota(x, z)[0]), 'km %.1f' % (math.hypot(x, z)/1e3), 'azimut %.0f' % (math.degrees(math.atan2(x, -z)) % 360))
