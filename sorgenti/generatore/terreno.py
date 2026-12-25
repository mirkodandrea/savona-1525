"""Quota del terreno: orografia di Besio (tav. I) + costa e rupe storiche + colline reali (DEM)."""
import os, math, sys
import numpy as np, cv2
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from dati import *
from maglia import TMP

PASSO = 1.0
SAGR, SAGR_B = 27.3-1.26, 13.3      # quota e semilarghezza del pavimento del sagrato (vedi monumenti.py)
X0, X1, Z0, Z1 = -1100, 1100, -1300, 500      # finestra ad alta risoluzione (m)

def rumore(shape, scala, seed, ott=4):
    rng = np.random.default_rng(seed); out = np.zeros(shape, np.float32); a = 1
    for o in range(ott):
        n = (max(2, int(shape[0]/scala)+2), max(2, int(shape[1]/scala)+2))
        out += a*cv2.resize(rng.standard_normal(n).astype(np.float32), (shape[1], shape[0]), interpolation=cv2.INTER_CUBIC)
        a *= .5; scala = max(1.5, scala/2)
    return out

def maschera(poly, r=PASSO):
    W, H = int((X1-X0)/r)+1, int((Z1-Z0)/r)+1
    p = M(poly); q = np.c_[(p[:, 0]-X0)/r, (p[:, 1]-Z0)/r]
    im = np.zeros((H, W), np.uint8); cv2.fillPoly(im, [np.round(q*16).astype(np.int32)], 1, shift=4); return im

def linea(poly, r=PASSO, chiusa=False):
    W, H = int((X1-X0)/r)+1, int((Z1-Z0)/r)+1
    p = M(poly); q = np.c_[(p[:, 0]-X0)/r, (p[:, 1]-Z0)/r]
    im = np.ones((H, W), np.uint8); cv2.polylines(im, [np.round(q*16).astype(np.int32)], chiusa, 0, 1, shift=4)
    return distance_transform_edt(im)*r

DEM = np.load(os.path.join(TMP, 'dem.npz'))
AZ = math.radians(11.0)
def dem(x, z):
    """quota reale odierna in coordinate scena"""
    q = M((865, 440)); dx, dz = x-q[0], z-q[1]
    est = dx*math.cos(AZ)+dz*math.sin(AZ); nord = dx*math.sin(AZ)-dz*math.cos(AZ)
    i = float(DEM['tx'])+est/float(DEM['mpp']); j = float(DEM['ty'])-nord/float(DEM['mpp'])
    return map_coordinates(DEM['H'], [np.asarray(j), np.asarray(i)], order=1, mode='nearest')

def costruisci():
    W, H = int((X1-X0)/PASSO)+1, int((Z1-Z0)/PASSO)+1
    xs = X0+np.arange(W)*PASSO; zs = Z0+np.arange(H)*PASSO; X, Z = np.meshgrid(xs, zs)
    q = np.array(QUOTE, float); p = M(q[:, :2])
    g = 10; Xc, Zc = np.meshgrid(xs[::g], zs[::g])
    rb = RBFInterpolator(p, q[:, 2], kernel='linear', smoothing=1.0)
    hs = rb(np.c_[Xc.ravel(), Zc.ravel()]).reshape(Xc.shape).astype(np.float32)
    hs = cv2.resize(hs, (W, H), interpolation=cv2.INTER_CUBIC); hs = gaussian_filter(hs, 5)
    # lontano dal centro prevale il terreno reale
    D = np.clip(gaussian_filter(dem(X[::4, ::4], Z[::4, ::4]), 2), 0, None); D = cv2.resize(D.astype(np.float32), (W, H))
    r = np.hypot(X+20, (Z+330)*.9); t = np.clip((r-430)/330, 0, 1); t = t*t*(3-2*t)
    h = hs*(1-t)+np.maximum(D, 2.5)*t
    # costa
    terra = maschera(COSTA_CHIUSA).astype(bool)
    dc = distance_transform_edt(terra)*PASSO; dm = distance_transform_edt(~terra)*PASSO
    db = linea(BANCHINE)
    rupe = maschera(RUPE_CHIUSA).astype(bool); dr = distance_transform_edt(rupe)*PASSO
    n1 = rumore((H, W), 14, 1); n2 = rumore((H, W), 5, 2, 3)
    spiaggia = .15+dc*.055+.9*(1-np.exp(-dc/25))
    ruvido = np.clip(1-abs(dr-7)/12, 0, 1)
    parete = 1.4+np.clip(dr-(1.5+n1*1.6), 0, None)*(2.6+.7*np.clip(n1, -1, 1))+n2*.7*ruvido
    vicino_rupe = linea(RUPE) < 40
    out = np.where(rupe, np.where(vicino_rupe, np.minimum(h, np.maximum(parete, spiaggia)), np.minimum(h, spiaggia+dc*.14+np.clip(260-linea(RUPE), 0, None)*.5)), np.minimum(h, spiaggia))
    # banchine verticali
    porto = maschera([(700, 420), (930, 420), (1040, 560), (1060, 985), (1440, 1000), (1440, 1060), (1240, 1140), (1030, 1010), (820, 1030), (700, 860), (690, 700)]).astype(bool)
    out = np.where(terra & (db < 16) & (porto | (db < 3)) & ~(rupe & (dr > 3) & (h > 6)), np.where(db < 3, 1.88, np.minimum(np.maximum(out, 1.88), 1.88+.12*(db-3))), out)
    mare = -.25-np.minimum(dm*.07+dm*dm*.0009, 36)-np.where(db < 25, 1.8, 0)
    # scogli al piede della rupe
    # sperone di roccia sotto cattedrale, loggia e chiostri: l'abside sta sul ciglio della rupe
    oo = np.array([-14.5, -14.5]); uu, vv = np.array([.671, .742]), np.array([.742, -.671]); la = (X+14.5)*uu[0]+(Z+14.5)*uu[1]; lb = (X+14.5)*vv[0]+(Z+14.5)*vv[1]
    fuori = np.hypot(np.maximum(np.maximum(-2-la, la-59), 0), np.maximum(np.maximum(-24-lb, lb-19), 0))
    spr = np.where(fuori < 4.5, 25.9, 25.9-(fuori-4.5)*(2.7+.8*n1)+n2*1.1); lontano = fuori < 17; out = np.where(lontano, np.maximum(out, np.minimum(spr-np.clip(26-la, 0, None)*.9, 25.9)), out)
    sc = np.clip(n2*1.2+n1*.6-.35, 0, None)*np.exp(-(linea(RUPE)/9)**2)*np.exp(-np.clip(X-120, 0, None)/30)
    out = np.where(terra, out+np.where(vicino_rupe & (out < 3.5), sc*.9, 0), mare+sc*2.2*np.exp(-dm/8))
    liscio = gaussian_filter(out, 1.1); ww = np.clip(1.5-linea(RUPE)/40, 0, 1)*np.clip((out-.8)/2, 0, 1); out = out*(1-ww)+liscio*ww     # ciglio della rupe senza dentature
    # battigia continua: la quota segue la distanza smussata dalla riva e passa per lo zero senza gradino
    s_ = gaussian_filter(np.where(terra, dc, -dm), 3.0); prf = np.where(s_ > 0, .055*s_+.9*(1-np.exp(-np.maximum(s_, 0)/25)), .091*s_-.0009*s_*s_)
    w_ = np.clip((db-10)/10, 0, 1)*np.clip((26-np.abs(s_))/14, 0, 1)*np.where(terra, np.clip(2.2-(out-prf), 0, 1), 1); out = out*(1-w_)+prf*w_
    # sagrato a filo: attorno il suolo arriva alla pari del pavimento a scacchi (quota SAGR) e poi si raccorda dolcemente; sotto il marmo scende, cosi' non affiora mai
    ds = np.hypot(np.maximum(np.maximum(-21.6-la, la+3.5), 0), np.maximum(np.abs(lb)-SAGR_B, 0)); k = np.where(ds < 1.5, 0, ds-1.5)
    dentro = np.clip(np.minimum(np.minimum(la+21.3, -4.4-la), SAGR_B-np.abs(lb))/1.3, 0, 1); filo = SAGR-.045-.36*dentro
    piano = np.clip(out, filo-k*.3, filo+k*.22); out = np.where((ds < 14) & (la < -1), piano, out)
    import sandomenico; out = sandomenico.terreno(X, Z, out)      # piano del chiostro di S. Domenico
    # fosso di porta Bellaria (documentato con ponte levatoio e saracinesca; larghezza, profondita' e lunghezza ipotetiche)
    q = np.array([M(p) for p in ((88, 1130), (92, 985), (118, 906))], float); best = np.full(out.shape, 1e9); lungo_ = np.zeros(out.shape); s0 = 0.; tot = sum(np.hypot(*(b-a)) for a, b in zip(q, q[1:]))
    for a, b in zip(q, q[1:]):
        l = np.hypot(*(b-a)); u = (b-a)/l; t = np.clip((X-a[0])*u[0]+(Z-a[1])*u[1], 0, l); dd = np.hypot(X-a[0]-t*u[0], Z-a[1]-t*u[1]); fuori_ = (X-a[0])*u[1]-(Z-a[1])*u[0] > 0; k = dd < best; best = np.where(k, np.where(fuori_, dd, 99), best); lungo_ = np.where(k, s0+t, lungo_); s0 += l
    sez = np.clip((4.4-np.abs(best+.75*n1+.30*n2-8.4))/(2.0+.5*np.clip(n1, -1, 1)), 0, 1); sez = sez*sez*(3-2*sez); capo = np.clip(np.minimum(lungo_, tot-lungo_)/9, 0, 1); out = out-(2.6+.25*n2)*sez*capo*np.clip(out-1, 0, 1); print('fosso m2', int((sez*capo > .5).sum()))
    import costa; out, sriva = costa.riva(X, Z, out, h, spiaggia, dc, dm, rumore)      # scogliera, spiaggetta della Quarda, piede della Torretta, strade di Valloria
    np.savez(os.path.join(TMP, 'quota.npz'), h=out.astype(np.float32), x0=X0, z0=Z0, r=PASSO)
    np.savez_compressed(os.path.join(TMP, 'dist.npz'), dc=sriva.astype(np.float16), dr=np.where(rupe, dr, 0).astype(np.float16))
    v = np.clip((out+8)/60*255, 0, 255).astype(np.uint8)
    cv2.imwrite(os.path.join(TMP, 'quota.png'), cv2.applyColorMap(v[::2, ::2], cv2.COLORMAP_TURBO))
    print('quota ok', out.min(), out.max(), 'cattedrale', out[int((-14-Z0)), int((-14-X0))])

if __name__ == '__main__': costruisci()
