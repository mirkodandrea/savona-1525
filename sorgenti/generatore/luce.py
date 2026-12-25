"""Prepara la geometria della cattedrale per luce.cpp e scrive web/data/luce.bin (mezza precisione, 5 componenti RGBA)."""
import os, json, subprocess, struct
import numpy as np, cv2
Q = os.path.dirname(os.path.abspath(__file__)); TMP = os.environ.get('SAVONA_TMP', os.path.join(Q, 'cache')); W = os.path.join(Q, '..', 'web')
O = np.array([-14.5, 27.3, -14.5]); R = np.array([[.671, 0, .742], [0, 1, 0], [.742, 0, -.671]])
ALB = dict(calce=.58, marmo=.58, strisce=.32, scacchi=.27, scacchi_e=.27, legno=.17, doratura=.42, porta=.13, tetto=.1, pietra=.25, cera=.8, stoffa_i=.7, ferro=.1, selciato=.2, intonaco=.5, buio=.01, erba=.1)
if __name__ == '__main__':
    z = np.load(os.path.join(TMP, 'cattedrale.npz'), allow_pickle=True); L = []; im = {}
    for k in z.files:
        if not k.endswith('|P'): continue
        m = k[:-2]; P = (z[k].reshape(-1, 3)-O)@R.T; C = z[m+'|C']; al = ALB.get(m, .4)*np.clip(C.mean(1), .05, 1.2); kind = 1 if m == 'vet' else 2 if m in ('vetrata', 'vetro', 'vetf') else 0
        f = os.path.join(W, 'tex', m+'_diff.jpg')
        if m[:3] in ('aff', 'ril', 'fot') and os.path.exists(f):
            t = (cv2.resize(cv2.imread(f), (512, 512), interpolation=cv2.INTER_AREA).astype(float)/255)**2.2; U = z[m+'|U'].mean(1); a = t[np.clip(((1-U[:, 1])*512).astype(int), 0, 511), np.clip((U[:, 0]*512).astype(int), 0, 511)].mean(1); al = a
        P = P.reshape(-1, 9); ok = np.isfinite(P).all(1); L.append(np.column_stack([P, np.broadcast_to(al, len(P)), np.full(len(P), kind)])[ok])
    A = np.concatenate(L).astype(np.float32); G = json.load(open(os.path.join(TMP, 'cattedrale.json'))); cn = np.array(G.get('luci', []), float).reshape(-1, 4); cn[:, :3] = (cn[:, :3]-O)@R.T
    # direzioni del sole (mondo, verso il sole) in ordine di ora: da soli.json se c'e', altrimenti le tre luci storiche
    fs = os.path.join(Q, 'soli.json'); mondo = json.load(open(fs)) if os.path.exists(fs) else [[.491, .741, .458], [-.663, .741, .105], [-.88, .292, -.374]]
    sole = np.array(mondo, float)@R.T; sole /= np.linalg.norm(sole, axis=1, keepdims=True); K = len(sole)+2; pa = .55; o = (-.2, -1.3, -9.6); n = (int(57.8/pa)+1, int(18.6/pa)+1, int(31.6/pa)+1)
    b = struct.pack('i', len(A))+A.tobytes()+struct.pack('i', len(cn))+cn.astype(np.float32).tobytes()+struct.pack('i', len(sole))+sole.astype(np.float32).tobytes()+struct.pack('3f', *o)+struct.pack('f', pa)+struct.pack('4i', *n, int(os.environ.get('RAGGI', 384)))
    open(os.path.join(TMP, 'luce.in'), 'wb').write(b); e = os.path.join(TMP, 'luce')
    if not os.path.exists(e) or os.path.getmtime(e) < os.path.getmtime(os.path.join(Q, 'luce.cpp')): subprocess.check_call(['clang++', '-O3', '-ffast-math', '-march=native', '-std=c++17', os.path.join(Q, 'luce.cpp'), '-o', e])
    print(subprocess.check_output([e, os.path.join(TMP, 'luce.in'), os.path.join(TMP, 'luce.out')], text=True).strip())
    d = np.fromfile(os.path.join(TMP, 'luce.out'), np.float32).reshape(n[2], n[1], n[0], K, 4); print('medie', [round(float(d[..., k, 0].mean()), 4) for k in range(K)], 'nan', int((~np.isfinite(d)).sum()))
    # lieve sfocatura normalizzata fra sonde piene: toglie il rumore senza spegnere i bordi
    from scipy.ndimage import gaussian_filter as gf
    v = (np.abs(d).sum((3, 4)) > 0).astype(np.float32); q = gf(v, .7)+1e-6; d = np.stack([np.stack([gf(d[..., k, j], .7)/q*v for j in range(4)], -1) for k in range(K)], 3)
    t = os.path.join(W, 'data', 'luce.bin'); np.moveaxis(d, 3, 0).astype(np.float16).tofile(t+'.tmp'); os.replace(t+'.tmp', t); os.remove(os.path.join(TMP, 'luce.in')); os.remove(os.path.join(TMP, 'luce.out')); json.dump(dict(o=o, passo=pa, n=n, soli=mondo), open(os.path.join(W, 'data', 'luce.json'), 'w'))
