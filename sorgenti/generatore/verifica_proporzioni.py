"""Controllo: proporzione di ogni immagine posata contro quella del riquadro d'atlante. Uso: python verifica_proporzioni.py"""
import json, os, collections
import numpy as np, cv2
import maglia
Q = os.path.dirname(os.path.abspath(__file__)); R = collections.defaultdict(list); D = {}
def cella(n, r):
    m, u0, v0, u1, v1 = maglia.atl(n)
    if m not in D: D[m] = cv2.imread(os.path.join(Q, '..', 'web', 'tex', m+'_diff.jpg')).shape
    h, w = D[m][:2]; return abs((u1-u0)*w*(r[2]-r[0]))/max(1e-9, abs((v1-v0)*h*(r[3]-r[1])))
def segna(n, larg, alt, r): R[n].append((larg/alt)/cella(n, r))
q0, s0 = maglia.Maglia.quadro, maglia.Maglia.superficie
def quadro(s, nome, a, b, c, d, *k, **kw):
    r = kw.get('r', k[3] if len(k) > 3 else (0, 0, 1, 1)); segna(nome, np.linalg.norm(np.subtract(b, a)), np.linalg.norm(np.subtract(d, a)), r); return q0(s, nome, a, b, c, d, *k, **kw)
def superficie(s, mat, f, nu, nv, *k, atlante=None, r=(0, 0, 1, 1), **kw):
    if atlante:
        P = lambda u, v: np.array(f(u, v)); T = np.linspace(0, 1, 13); L = sum(np.linalg.norm(P(a, .5)-P(b, .5)) for a, b in zip(T, T[1:])); A = sum(np.linalg.norm(P(.5, a)-P(.5, b)) for a, b in zip(T, T[1:])); segna(atlante, L, A, r)
    return s0(s, mat, f, nu, nv, *k, atlante=atlante, r=r, **kw)
if __name__ == '__main__':
    maglia.Maglia.quadro, maglia.Maglia.superficie = quadro, superficie
    import monumenti; m = maglia.Maglia(); monumenti.cattedrale(m)
    print('rapporto l/a posato : l/a immagine (1 = giusto, <1 = allungata in altezza)')
    for n, v in sorted(R.items()):
        v = np.array(v); f = v[(v < .9) | (v > 1.1)]
        if len(f): print(f'{n:14s} {len(f)}/{len(v)} fuori  min {v.min():.2f} max {v.max():.2f}')
