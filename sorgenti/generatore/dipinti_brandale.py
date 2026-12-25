"""storie dei Romani del palazzo degli Anziani (immagini generate): python dipinti_brandale.py cartella -> tex/aff6_diff.jpg e voci dell'atlante. Da rilanciare dopo affreschi.py"""
import sys, os, json, cv2, numpy as np
Q = os.path.dirname(os.path.abspath(__file__)); W, H, Z = 2048, 2736, 3072; T = np.full((H, Z, 3), 128, np.uint8); a = os.path.join(Q, '..', 'web', 'data', 'atlante.json'); d = json.load(open(a)); h = 1364
for k in range(2):
    im = cv2.resize(cv2.imread(os.path.join(sys.argv[1], f'romani{k}.png')), (W, h), interpolation=cv2.INTER_AREA); y = k*(H-h); T[y:y+h, :W] = im; e = 4
    d[f'romani{k}'] = ['aff6', e/Z, 1-(y+h-e)/H, (W-e)/Z, 1-(y+e)/H]
im = cv2.resize(cv2.imread(os.path.join(sys.argv[1], 'madonna_torre.png')), (1020, 1530), interpolation=cv2.INTER_AREA); T[:1530, W+4:] = im; d['madonna_torre'] = ['aff6', (W+8)/Z, 1-1526/H, (Z-4)/Z, 1-4/H]
cv2.imwrite(os.path.join(Q, '..', 'web', 'tex', 'aff6_diff.jpg'), T, [cv2.IMWRITE_JPEG_QUALITY, 88]); json.dump(d, open(a, 'w'))
