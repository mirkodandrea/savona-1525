"""Ritaglia dalle foto delle ardesie la fila di colmo, che altrimenti si ripete in mezzo alle falde: python ardesie.py cartella_originali"""
import sys, os, cv2, numpy as np
I = sys.argv[1]; O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../web/tex'); d = cv2.imread(os.path.join(I, 'roof_diff.jpg')); H = d.shape[0]
g = cv2.cvtColor(d, cv2.COLOR_BGR2GRAY).astype(float).mean(1); g -= cv2.GaussianBlur(g[:, None], (1, 0), 25)[:, 0] if False else np.convolve(g, np.ones(71)/71, 'same')
def riga(y, r=22): a = int(y)-r; return a+int(np.argmin(g[a:a+2*r]))
y0 = riga(H*.0668); p = H*.03452; y1 = riga(y0+26*p); print('righe', y0, y1, 'corsi da', (y1-y0)/26, 'px; altezza reale %.3f m' % (3.4*(y1-y0)/H))
for f in os.listdir(I):
    m = cv2.imread(os.path.join(I, f)); k = m.shape[0]/H; cv2.imwrite(os.path.join(O, f), cv2.resize(m[int(y0*k):int(y1*k)], (m.shape[1], m.shape[0]), interpolation=cv2.INTER_CUBIC), [cv2.IMWRITE_JPEG_QUALITY, 92])
