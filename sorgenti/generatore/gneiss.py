"""Compila il materiale del Priamar. Altezza e rugosità stimate, non misurate."""
from pathlib import Path
import cv2
import numpy as np
from scipy.ndimage import gaussian_filter
import sys

root = Path(__file__).resolve().parents[1]
out = Path(sys.argv[1]) if len(sys.argv)>1 else root/'web/tex'
im = cv2.imread(str(root/'riferimenti/priamar/gneiss.png'))
l = cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
def blur(x,s):
    return gaussian_filter(x,s,mode='wrap')
def save(name,channels,quality):
    a = np.clip(np.dstack(channels[::-1])*255+.5,0,255).astype(np.uint8)
    if name.endswith('.jpg'):
        opts = [cv2.IMWRITE_JPEG_QUALITY,quality,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]
    else:
        a = cv2.resize(a,(512,512),interpolation=cv2.INTER_AREA)
        opts = [cv2.IMWRITE_WEBP_QUALITY,quality]
    assert cv2.imwrite(str(out/name),a,opts)

# Elimina le variazioni di tono ampie prima di stimare il microrilievo.
# Altezze in texel. Le derivate periodiche tengono conto del verso V di OpenGL.
h = 1.8*(l-blur(l,1.3))+6*(blur(l,1.3)-blur(l,6))+15*(blur(l,6)-blur(l,28))
dx = .5*(np.roll(h,-1,1)-np.roll(h,1,1))
dy = .5*(np.roll(h,-1,0)-np.roll(h,1,0))
norm = np.sqrt(1+dx*dx+dy*dy)
save('gneiss_nor.jpg',[.5-.5*dx/norm,.5+.5*dy/norm,.5+.5/norm],93)
ao = np.exp(-.6*np.maximum(blur(h,6)-h,0))
rough = np.clip(.76+.56*blur(np.abs(l-blur(l,2)),4)-.35*(blur(l,2)-.55),.55,.97)
save('gneiss_arm.webp',[ao,rough,np.zeros_like(h)],92)
cv2.imwrite(str(out/'gneiss_diff.webp'),im,[cv2.IMWRITE_WEBP_QUALITY,91])
for name in ['gneiss_diff.webp','gneiss_nor.jpg']:
    a = cv2.imread(str(out/name))
    a = cv2.resize(a,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(out/'m'/name),a,[cv2.IMWRITE_WEBP_QUALITY,88] if name.endswith('webp') else [cv2.IMWRITE_JPEG_QUALITY,92,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
