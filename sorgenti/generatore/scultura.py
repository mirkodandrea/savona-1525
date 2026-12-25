"""Atlante dei rilievi scolpiti: normali ad alta definizione di cio' che la geometria morbida non puo' dire (immagini/h_*.jpg -> web/tex/scu_nor.jpg)."""
import cv2, os, numpy as np
Q = os.path.dirname(os.path.abspath(__file__)); W, H = 2560, 2816
RIQ = dict(predica=(0, 0, 640, 768), giovanni=(640, 0, 640, 768), marco=(1280, 0, 640, 768), luca=(1920, 0, 640, 768), angelo=(0, 768, 256, 768), atlante=(256, 768, 384, 768), foglie=(1024, 768, 1536, 512), capitello=(1024, 1280, 1536, 512), profeti=(0, 1536, 1024, 512), vescovi1=(0, 2048, 1152, 768), vescovi2=(1152, 2048, 1152, 768))
# larghezza reale dell'immagine intera (m), profondita' (m), passo dei vertici (m)
MIS = dict(predica=(.92, .085, .0095), giovanni=(.92, .085, .0095), marco=(.92, .085, .0095), luca=(.92, .085, .0095), angelo=(.27, .11, .010), atlante=(.52, .13, .0085), foglie=(1.25, .05, .0095), capitello=(1.4, .06, .010), profeti=(.475, .04, .006), vescovi1=(2.4, .19, .0145), vescovi2=(2.4, .19, .0145))
def uv(nome, u, v):
    """u da sinistra, v dal basso, dell'immagine intera"""
    x, y, w, h = RIQ[nome]; return ((x+1+u*(w-2))/W, 1-(y+1+(1-v)*(h-2))/H)
def crea():
    out = np.zeros((H, W, 3), np.float32); out[..., 2] = 1
    for n, (x, y, w, h) in RIQ.items():
        a = cv2.imread(os.path.join(Q, 'immagini', 'h_'+n+'.jpg'), 0).astype(np.float32)/255; a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA); lo, hi = np.percentile(a, 2), np.percentile(a, 99.5); a = np.clip((np.clip((a-lo)/(hi-lo), 0, 1)-.06)/.94, 0, 1); a = cv2.GaussianBlur(a, (0, 0), .7)
        L, p, passo = MIS[n]; pm = w/L; b = cv2.GaussianBlur(a, (0, 0), 1.7*passo*pm); r = (a-b)*p*pm*1.25
        gx, gy = np.gradient(r, axis=1), np.gradient(r, axis=0); m = np.hypot(gx, gy); k = np.tanh(m/1.5)*1.5/np.maximum(m, 1e-6); v = np.dstack([-gx*k, gy*k, np.ones_like(gx)]); out[y:y+h, x:x+w] = v/np.linalg.norm(v, axis=2, keepdims=True)
    cv2.imwrite(os.path.join(Q, '..', 'web', 'tex', 'scu_nor.jpg'), np.clip((out[..., ::-1]*.5+.5)*255+.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
if __name__ == '__main__': crea()
