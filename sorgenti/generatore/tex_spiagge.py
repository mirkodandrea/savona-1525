"""Texture delle spiagge (dipinte con Codex): le rende ripetibili con un taglio a costo minimo e ne ricava i rilievi. uso: tex_spiagge.py <cartella>"""
import sys, os, numpy as np, cv2
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'tex'); O = 200; N = 1024
def cuci(a):
    b, c = a[:, :O].astype(np.float32), a[:, -O:].astype(np.float32); e = cv2.GaussianBlur(((b-c)**2).sum(2), (0, 0), 1.5); D = e.copy()
    for i in range(1, len(e)): p = np.pad(D[i-1], 1, constant_values=1e12); D[i] += np.minimum(np.minimum(p[:-2], p[1:-1]), p[2:])
    k = int(D[-1].argmin()); m = np.zeros(e.shape, np.float32)
    for i in range(len(e)-1, -1, -1):
        m[i, k:] = 1
        if i: lo = max(k-1, 0); k = lo+int(D[i-1][lo:k+2].argmin())
    m = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None]; r = a[:, :-O].copy(); r[:, :O] = np.clip(c*(1-m)+b*m, 0, 255); return r
D, R = [], []
for n, forza, largo in (('sabbia', 1.6, 2.5), ('ghiaia', 4.2, 2.4), ('ciottoli', 6.0, 4.5), ('battigia', 2.2, 1.6)):
    a = cv2.imread(os.path.join(sys.argv[1], n+'.png')); a = cuci(a); a = cuci(a.transpose(1, 0, 2)).transpose(1, 0, 2); a = cv2.resize(a, (N, N), interpolation=cv2.INTER_AREA)
    f = a.astype(np.float32); g = lambda x, s: cv2.GaussianBlur(np.tile(x, (3, 3, 1)[:x.ndim]), (0, 0), s)[N:2*N, N:2*N]
    f *= f.mean((0, 1))/np.maximum(g(f, 130), 1)*.7+.3; a = np.clip(f, 0, 255).astype(np.uint8); D.append(a)      # toglie le macchie larghe che tradirebbero la ripetizione
    l = f.mean(2); h = g(l, largo)*.7+g(l, .9)*.3; h = h-g(h, 40); h /= h.std()
    dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*forza*.5; dy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*forza*.5; v = np.stack([-dx, -dy, np.ones_like(h)], -1); v /= np.linalg.norm(v, axis=-1)[..., None]; v[..., 2] = np.clip((h-np.percentile(h, 1))/(np.percentile(h, 99)-np.percentile(h, 1)), 0, 1)*2-1; R.append(((v*.5+.5)*255).astype(np.uint8)[..., ::-1])      # blu = altezza
cv2.imwrite(os.path.join(W, 'spiaggia_diff.jpg'), np.vstack(D), [1, 88]); cv2.imwrite(os.path.join(W, 'spiaggia_nor.jpg'), np.vstack(R), [1, 88]); cv2.imwrite(os.path.join(sys.argv[1], '..', 'prova.jpg'), np.hstack([cv2.resize(np.tile(q, (2, 2, 1)), (700, 700), interpolation=3) for q in D[1:3]]))
