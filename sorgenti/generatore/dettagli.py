"""Dettagli del suolo: campi di distanza per lo shader del terreno e semina di erba, sassi e ortaggi.
Tutto ipotetico: densita' e specie sono plausibili, non documentate."""
import os, json, math
import numpy as np, cv2
from scipy.ndimage import distance_transform_edt as edt, maximum_filter, gaussian_filter
from maglia import *
from dati import *
import terreno as TR

X0, Z0, R, N = -260., -780., .45, 2048

def scheletro(b):
    """assottigliamento di Zhang-Suen: l'asse delle vie, continuo e largo un pixel"""
    b = b.astype(np.uint8).copy(); b[[0, -1]] = 0; b[:, [0, -1]] = 0
    while True:
        tolti = 0
        for passo in (0, 1):
            j, i = np.nonzero(b); p = [b[j+a, i+c] for a, c in ((-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1))]; n = sum(q.astype(int) for q in p); t = sum(((p[k] == 0) & (p[(k+1) % 8] == 1)).astype(int) for k in range(8))
            c1, c2 = (p[0]*p[2]*p[4], p[2]*p[4]*p[6]) if passo == 0 else (p[0]*p[2]*p[6], p[0]*p[4]*p[6]); k = (n >= 2) & (n <= 6) & (t == 1) & (c1 == 0) & (c2 == 0); b[j[k], i[k]] = 0; tolti += k.sum()
        if not tolti: return b > 0

def campi(T, H, out):
    """suoli2.png: R distanza dall'asse della via (0-6 m), G distanza dai muri (0-6 m), B direzione dei solchi negli orti"""
    m = cv2.imread(os.path.join(TMP, 'suoli.png'))[..., ::-1]; via = m[..., 0] > 128
    d = edt(via)*R; liscia = gaussian_filter(via.astype(np.float32), 3) > .5; cresta = scheletro(liscia) & (d > .5) & (d < 4.6); asse = gaussian_filter(edt(~cresta)*R, 1.0)
    gx, gz = np.meshgrid(X0+(np.arange(N)+.5)*R, Z0+(np.arange(N)+.5)*R); i = np.clip(((gx-T.x0)).round().astype(int), 0, H.shape[1]-1); j = np.clip((gz-T.z0).round().astype(int), 0, H.shape[0]-1)
    casa = np.zeros((N, N), np.uint8)
    for p in json.load(open(os.path.join(TMP, 'case.json')))['case']: cv2.fillPoly(casa, [np.round((np.array(p)-[X0, Z0])/R*8).astype(np.int32)], 1, 8, 3)
    casa = (casa > 0) | ((H-T.h)[j, i] > 1.2); muro = edt(~casa)*R
    ang = np.zeros((N, N), np.uint8)
    for k, o in enumerate(json.load(open(os.path.join(TMP, 'orti.json')))['orti']):
        q = np.array(o); e = np.diff(q, axis=0); a = e[np.argmax(np.hypot(*e.T))]; t = math.atan2(a[1], a[0]) % math.pi
        if k % 3 == 1: t = (t+math.pi/2) % math.pi
        cv2.fillPoly(ang, [np.round((q-[X0, Z0])/R*8).astype(np.int32)], int(8+t/math.pi*240), 8, 3)
    q = lambda a: np.clip(a/6*255, 0, 255).astype(np.uint8)
    cv2.imwrite(os.path.join(out, 'suoli2.png'), np.stack([ang, q(muro), q(asse)], -1)); import selciati; selciati.rifai(); return m, casa, muro, asse, ang

def semina(T, m, casa, muro, asse, ang, out):
    """ciuffi.bin: x, y, z, scala, rotazione, tipo (0 erba, 1 erbaccia, 2 sasso, 3 cavolo, 4 fascina di canne)"""
    g = np.random.default_rng(1525); L = []
    def prova(n, f, tipo, s0, s1):
        x = g.uniform(X0+2, X0+N*R-2, n); z = g.uniform(Z0+2, Z0+N*R-2, n); i = ((x-X0)/R).astype(int); j = ((z-Z0)/R).astype(int); y = T(x, z); ok = (g.random(n) < f(i, j, x, z, y)) & ~casa[j, i] & (y > 1.0); k = ok.sum()
        L.append(np.c_[x[ok], y[ok], z[ok], g.uniform(s0, s1, k), g.uniform(0, 6.28, k), np.full(k, tipo)])
    db = TR.linea(BANCHINE); chi = gaussian_filter(g.standard_normal((N, N)), 9); chi /= chi.std()
    D = np.load(os.path.join(TMP, 'dist.npz'))['dc']
    def riva(x, z): return D[np.clip(np.round(z-T.z0).astype(int), 0, D.shape[0]-1), np.clip(np.round(x-T.x0).astype(int), 0, D.shape[1]-1)].astype(float)
    def quai(x, z): return db[np.clip(np.round(z-T.z0).astype(int), 0, db.shape[0]-1), np.clip(np.round(x-T.x0).astype(int), 0, db.shape[1]-1)]
    dentro = lambda j, i: m[j, i, 2] > 100; via = lambda j, i: m[j, i, 0] > 100; orto = lambda j, i: m[j, i, 1] > 100
    prova(2200000, lambda i, j, x, z, y: np.where((muro[j, i] < 1.1) & (muro[j, i] > .25), np.where(via(j, i), .10, .30), 0)*(chi[j, i] > -.4), 1, .5, 1.15)
    prova(4200000, lambda i, j, x, z, y: np.where(~via(j, i) & (riva(x, z) > 34) & (quai(x, z) > 7), np.where(dentro(j, i), .06, np.where(orto(j, i), .10, .07)), 0)*np.clip(.5+chi[j, i], 0, 1.4), 0, .6, 1.35)
    prova(260000, lambda i, j, x, z, y: np.where(via(j, i), .012, np.where(dentro(j, i), .07, .025))*np.where(muro[j, i] < 2, 1.8, 1), 2, .35, 1.5)
    for k, o in enumerate(json.load(open(os.path.join(TMP, 'orti.json')))['orti']):      # filari
        if g.random() > .80: continue
        q = np.array(o); c = q[:-1].mean(0); e = np.diff(q, axis=0); a = e[np.argmax(np.hypot(*e.T))]; t = math.atan2(a[1], a[0])+(math.pi/2 if k % 3 == 1 else 0); u = np.array([math.cos(t), math.sin(t)]); v = np.array([-u[1], u[0]]); r = np.abs(q-c).max()*1.5
        tipo = 3 if g.random() < .7 else 4; pa, pb = (.55, 1.2) if tipo == 3 else (1.1, 2.4); A, B = np.meshgrid(np.arange(-r, r, pa), np.arange(-r, r, pb)); P = c+A.reshape(-1, 1)*u+B.reshape(-1, 1)*v+g.normal(0, .07, (A.size, 2))
        i = ((P[:, 0]-X0)/R).astype(int).clip(0, N-1); j = ((P[:, 1]-Z0)/R).astype(int).clip(0, N-1); dd = cv2.pointPolygonTest; ok = np.array([dd(q.astype(np.float32), (float(p[0]), float(p[1])), True) > .8 for p in P]) & ~casa[j, i] & (muro[j, i] > .7) & (g.random(len(P)) < .86); P = P[ok]
        if len(P): L.append(np.c_[P[:, 0], T(P[:, 0], P[:, 1]), P[:, 1], g.uniform(.9, 1.5, len(P))*(1 if tipo == 3 else .62), g.uniform(0, 6.28, len(P)), np.full(len(P), tipo)])
    L.append(np.array(json.load(open(os.path.join(TMP, 'vasi.json')))).reshape(-1, 6))
    L.append(np.array(json.load(open(os.path.join(TMP, 'edera.json')))).reshape(-1, 6)); q = os.path.join(TMP, 'erbe_rocca.npy'); L.append(np.load(q)) if os.path.exists(q) else None
    A = np.concatenate(L).astype(np.float32); A.tofile(os.path.join(out, 'ciuffi.bin')); import spiagge; spiagge.minuzie(T, os.path.join(out, 'ciuffi.bin')); print('ciuffi', len(A), np.bincount(A[:, 5].astype(int)))
