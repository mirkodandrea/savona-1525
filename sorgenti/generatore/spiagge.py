"""Spiagge: berma di ciottoli, dune basse, legni portati dal mare, ciuffi e sassi. Forme minute ipotetiche."""
import os, json, numpy as np, cv2
from scipy.ndimage import gaussian_filter
from maglia import *
from dati import *
import terreno as TR
from roccia import ls, rumore2, occupato
def dune(T):
    h = T.h.astype(np.float32); sh = h.shape; dc = np.load(os.path.join(TMP, 'dist.npz'))['dc'].astype(np.float32); occ = occupato(T, ('cattedrale', 'chiese', 'fortificazioni', 'citta'))
    for l in json.load(open(os.path.join(TMP, 'arredo.json')))['L']:
        i, j = int(round(l[1]-T.x0)), int(round(l[3]-T.z0))
        if 0 <= i < sh[1] and 0 <= j < sh[0]: occ[j, i] = 1
    lib = ls(2, 7, cv2.distanceTransform(1-occ, cv2.DIST_L2, 5))*(h < 6)*(h > .12)*ls(10, 18, TR.linea(BANCHINE)); import costa; zz, xx = np.mgrid[0:sh[0], 0:sh[1]]; lib *= (1-costa.nord(xx+T.x0, zz+T.z0))*~costa.calata(xx+T.x0, zz+T.z0)*ls(2, 6, costa.dtorre(xx+T.x0, zz+T.z0)); n1, n2, n3 = rumore2(sh, 37, 21), rumore2(sh, 11, 22), rumore2(sh, 4, 23)
    e = ls(8, 16, dc)*ls(48, 32, dc); cr = np.sin(dc/12.5*6.283+3.4*n1+1.1*n2)*.5+.5; T.h += (lib*(e*(1.25*cr**1.6*np.clip(.55+.75*n2, 0, 1.2)+.10*n3)+.30*np.exp(-((dc-6.3-1.6*n2)/1.5)**2)*(1+.5*n3)*ls(3.5, 6, dc))).astype(T.h.dtype)
    b = gaussian_filter((np.abs(T.h) < 1.0)*ls(14, 26, TR.linea(BANCHINE))*ls(6, 14, TR.linea(RUPE))*(1-costa.scogli(xx+T.x0, zz+T.z0)), 2.0); T.h += ((gaussian_filter(T.h, 3.2)-T.h)*b).astype(T.h.dtype)      # riva senza denti
    T.lido = (lib > .5) & (dc < 42) & (dc > 1); T.dc = dc; print('spiaggia m2', int(T.lido.sum()))
def legni(T):
    from navi import palo
    r = np.random.default_rng(77); m = Maglia(); j, i = np.nonzero(T.lido & (T.dc > 3.5) & (T.dc < 11)); k = r.choice(len(j), 190); 
    for a, b in zip(i[k], j[k]):
        x, z = a+T.x0+r.uniform(-.5, .5), b+T.z0+r.uniform(-.5, .5); L = .5+3.2*r.random()**2.5; g = r.uniform(0, 6.28); ra = .025+.035*L*r.uniform(.6, 1.2); p = np.array([x, z]); c = r.uniform(.75, 1.15); col = (1.9*c, 1.85*c, 1.72*c); q = None
        for s in range(3):
            d = np.array([np.cos(g), np.sin(g)])*L/3; f = p+d; u = lambda w: (w[0], float(T(*w))+ra*.6, w[1]); palo(m, u(p), u(f), ra*(1-.25*s), ra*(.75-.25*s), col, 'legno', 6); p = f; g += r.uniform(-.45, .45)
            if s == 1 and r.random() < .5: palo(m, u(p), (p[0]+.25*L*np.cos(g+1), float(T(*p))+.22*L, p[1]+.25*L*np.sin(g+1)), ra*.5, ra*.2, col, 'legno', 5)
    m.salva('legni')
def minuzie(T, f):
    r = np.random.default_rng(78); j, i = np.nonzero(T.lido); n1 = rumore2(T.h.shape, 9, 31); dc = T.dc[j, i]; A = []
    for n, tipo, pes, s0, s1 in ((6500, 0, ls(15, 26, dc)*ls(-.05, .5, n1[j, i]), .8, 2.1), (900, 1, ls(18, 30, dc)*ls(-.1, .4, n1[j, i]), .7, 1.5), (9000, 2, ls(9, 4, dc)+.10, .35, 1.9), (110, 4, ls(26, 36, dc), .35, .7)):
        pes = np.maximum(pes, 0); k = r.choice(len(j), n, p=pes/pes.sum()); x, z = i[k]+T.x0+r.uniform(-.5, .5, n), j[k]+T.z0+r.uniform(-.5, .5, n); y = np.array([float(T(a, b)) for a, b in zip(x, z)]); A.append(np.c_[x, y, z, s0+(s1-s0)*r.random(n)**2, r.uniform(0, 6.28, n), np.full(n, tipo)])
    A = np.concatenate([np.fromfile(f, np.float32).reshape(-1, 6)]+A).astype(np.float32); A.tofile(f); print('ciuffi con spiaggia', len(A))
