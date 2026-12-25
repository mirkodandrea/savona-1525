"""Superfici di interni e insegne: dalle immagini generate (immagini/interni) a colore, normali e AO/ruvidita', con i bordi che combaciano."""
import os, json, numpy as np, cv2
Q = os.path.dirname(os.path.abspath(__file__)); I = os.path.join(Q, 'immagini', 'interni'); W = os.path.join(Q, '..', 'web', 'tex'); leggi = lambda n: cv2.imread(os.path.join(I, n+'.webp'))
def combacia(a, m=.09):
    """sfuma i bordi con la copia spostata di mezzo lato, senza toccare il disegno al centro"""
    h, w = a.shape[:2]; a = a.astype(np.float32)
    for ax in (0, 1):
        n = a.shape[ax]; k = int(n*m); t = np.linspace(0, 1, k); t = t*t*(3-2*t); sh = [1, 1, 1]; sh[ax] = k; t = t.reshape(sh); s = [slice(None)]*3; e = [slice(None)]*3; s[ax] = slice(0, k); e[ax] = slice(n-k, n); a[tuple(s)] = a[tuple(s)]*t+a[tuple(e)]*(1-t); r = [slice(None)]*3; r[ax] = slice(0, n-k); a = a[tuple(r)]
    return a
def piano(a, s):
    """toglie le macchie larghe: la ripetizione non si nota"""
    m = a.mean((0, 1)); g = cv2.GaussianBlur(np.tile(a, (3, 3, 1)), (0, 0), s)[a.shape[0]:2*a.shape[0], a.shape[1]:2*a.shape[1]]; return np.clip(a*(m/np.maximum(g, 8)*.75+.25), 0, 255)
def normale(h, k):
    h = np.pad(h, 8, mode='wrap'); gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3)/8*k; gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3)/8*k; n = np.stack([np.ones_like(h), gy, -gx], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return ((n*.5+.5)*255)[8:-8, 8:-8]
def salva(n, col, nor=None, arm=None, q=86):
    f = os.path.join(W, n); cv2.imwrite(f+'_diff.webp', col.astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, q])
    if nor is not None: cv2.imwrite(f+'_nor.jpg', nor.astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    if arm is not None: cv2.imwrite(f+'_arm.webp', np.clip(arm, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 90])
# nome: lato, rilievo, ruvidita' media, quanto cambia con la luminosita', macchie
for n, L, k, r, dr, bordi in (('cotto', 1024, 5, .74, -.35, 0), ('lana', 512, 3, .97, 0, 1), ('cuoio', 512, 4, .56, -.5, 1), ('vimini', 512, 7, .80, -.2, 1), ('ferro', 512, 6, .55, -.4, 1), ('ardesia', 1024, 4, .60, -.3, 1), ('legnami', 1024, 3.5, .58, -.5, 1)):
    a = leggi('at_legnami' if n == 'legnami' else 'tx_'+n); a = combacia(a) if bordi else a.astype(np.float32); a = cv2.resize(a, (L, L), interpolation=cv2.INTER_AREA); a = piano(a, L*.22); l = cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)/255
    t = np.tile(l, (3, 3)); b = cv2.GaussianBlur(t, (0, 0), L*.02)[L:2*L, L:2*L]; h = cv2.GaussianBlur(t, (0, 0), .8)[L:2*L, L:2*L]; d = h-b; ao = np.clip(1+d*2.2, .45, 1); salva('i_'+n, a, normale(h, k), np.stack([l*0, np.clip(r+dr*(l-l.mean())-.25*d, .2, 1), ao], -1)*255)       # BGR: blu metallo, verde ruvidita', rosso cavita'
a = leggi('at_laggioni'); h, w = a.shape[:2]; a = a[:h//2, :w//2]; salva('i_laggioni', cv2.resize(a, (512, 512), interpolation=cv2.INTER_AREA))
b = leggi('at_albarelli'); salva('i_albarelli', cv2.resize(b, (1536, 1024), interpolation=cv2.INTER_AREA))
g = leggi('at_graffita'); salva('i_graffita', cv2.resize(g, (1024, 1024), interpolation=cv2.INTER_AREA)); g = leggi('at_pane').astype(np.float32); k = g.shape[0]//2; q = g[:k, :k]; g[:k, :k] = (q*.55+q.mean((0, 1))*.45)*np.array([.80, .84, .82]); g = g.astype(np.uint8); salva('i_pane', cv2.resize(g, (1024, 1024), interpolation=cv2.INTER_AREA))
c = leggi('at_carte'); salva('i_scritti', cv2.resize(c, (1536, 1024), interpolation=cv2.INTER_AREA), q=88)
A = json.load(open(os.path.join(Q, 'blender', 'atlante_insegne.json'))); T = np.zeros((2560, 2048, 3), np.float32)
for n, (f, (x, y, w, h)) in A.items():
    i = leggi('ins_'+n); m = int(min(i.shape[:2])*.004); T[y:y+h, x:x+w] = cv2.resize(i[m:i.shape[0]-m, m:i.shape[1]-m], (w, h), interpolation=cv2.INTER_AREA)
l = cv2.cvtColor(T.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)/255; d = cv2.GaussianBlur(l, (0, 0), .7)-cv2.GaussianBlur(l, (0, 0), 5); salva('insegne', T, normale(np.clip(d, -.10, .10), 3.0), q=88)
