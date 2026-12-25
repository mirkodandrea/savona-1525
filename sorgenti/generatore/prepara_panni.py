"""immagini/panni.png (3x3 capi su verde, dipinti con Codex) -> web/tex/panni_diff.webp con trasparenza, web/src/panni.js e generatore/panni.json con le misure vere"""
import json, os, numpy as np, cv2
Q = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); im = cv2.imread(Q+'/generatore/immagini/panni.png')[..., ::-1].astype(np.float32)/255
ALTI = [1.45, 1.35, .62, .95, .86, 1.05, .95, 1.10, .55]      # metri, dal bordo appeso al punto piu' basso
r, g, b = im[..., 0], im[..., 1], im[..., 2]; ecc = g-np.maximum(r, b); a = 1-np.clip((ecc-.10)/.25, 0, 1); a = np.where(a > .98, 1, a)
im2 = im.copy(); im2[..., 1] = np.minimum(g, (r+b)/2*1.02+.004)      # via il riflesso verde
n = im.shape[0]; N = 1536; C = N//3; out = np.zeros((N, N, 4), np.float32); capi = []
lab, k, st, ce = None, *(lambda t: (t[0], t[2], t[3]))(cv2.connectedComponentsWithStats((a > .5).astype(np.uint8), 8)); lab = cv2.connectedComponents((a > .5).astype(np.uint8), connectivity=8)[1]
for i in range(9):
    c = [j for j in range(1, k) if st[j, 4] > n*n*3e-5 and int(ce[j][1]*3/n)*3+int(ce[j][0]*3/n) == i]; c = [max(c, key=lambda j: st[j, 4])] if i == 8 else c; m = cv2.dilate(np.isin(lab, c).astype(np.uint8), np.ones((5, 5))); ys, xs = np.where(np.isin(lab, c)); x0, x1, y0, y1 = xs.min(), xs.max()+1, ys.min(), ys.max()+1; h, w = y1-y0, x1-x0
    s = (C-24)/max(h, w); W, H = round(w*s), round(h*s); al = (a*m)[y0:y1, x0:x1]; co = im2[y0:y1, x0:x1]
    for _ in range(24):      # colore allargato oltre il bordo: niente aloni quando la trama si rimpicciolisce
        p = (al > .9).astype(np.float32) if _ == 0 else pp; bl = cv2.blur(co*p[..., None], (5, 5)); bp = cv2.blur(p, (5, 5)); nu = (p < .5) & (bp > .01); co = np.where(nu[..., None], bl/np.maximum(bp, 1e-4)[..., None], co); pp = np.maximum(p, nu.astype(np.float32))
    fo = co[al > .9].mean(0); co = np.where(pp[..., None] > .5, co, fo); X, Y = (i % 3)*C+12, (i//3)*C+12; cel = np.dstack([np.full((C, C, 3), fo, np.float32), np.zeros((C, C), np.float32)]); cel[12:12+H, 12:12+W] = cv2.resize(np.dstack([co, al]).astype(np.float32), (W, H), interpolation=cv2.INTER_AREA); out[(i//3)*C:(i//3+1)*C, (i % 3)*C:(i % 3+1)*C] = cel
    top = np.where((al[:max(4, int(h*.05))] > .5).any(0))[0]; alt = ALTI[i]; capi.append(dict(w=round(alt*w/h, 4), h=alt, p=[round(float(top.min()/w)+.03, 3), round(float(top.max()/w)-.03, 3)], uv=[X/N, 1-Y/N, W/N/(alt*w/h), H/N/alt]))
cv2.imwrite(os.environ.get('TMPDIR', '/tmp')+'/panni_rgba.png', (np.clip(out, 0, 1)*255+.5).astype(np.uint8)[..., [2, 1, 0, 3]]); os.system(f"magick {os.environ.get('TMPDIR', '/tmp')}/panni_rgba.png -quality 86 -define webp:exact=true -define webp:method=6 {Q}/web/tex/panni_diff.webp")
json.dump(capi, open(Q+'/generatore/panni.json', 'w')); open(Q+'/web/src/panni.js', 'w').write('// scritto da generatore/prepara_panni.py: angolo alto a sinistra e trame per metro di ogni capo\nexport const CAPI='+json.dumps([[round(v, 6) for v in c['uv']] for c in capi])+';\n'); print(*[(i, c['w'], c['h'], c['p']) for i, c in enumerate(capi)], sep='\n')
