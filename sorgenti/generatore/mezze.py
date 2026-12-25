"""superfici a meta' lato (tex/m) per la qualita' media e leggera e per partire in quella piena; copie a un ottavo (tex/p) dei dipinti e dei rilievi, che si caricano solo da vicino (web/src/trame.js). Si rifanno solo se l'originale e' piu' recente"""
import cv2, glob, os, re
for f in sorted(glob.glob('tex/*_diff.jpg')+glob.glob('tex/*_nor.jpg')+glob.glob('tex/aff*_arm.jpg')+glob.glob('tex/foto*_arm.jpg')+['tex/insegne_diff.webp']):
    n = os.path.splitext(os.path.basename(f))[0]
    if re.match('(stanze|i)_', n): continue
    o = f'tex/m/{n}.'+('jpg' if n.endswith('_nor') else 'webp')
    if os.path.exists(o) and os.path.getmtime(o) >= os.path.getmtime(f): continue
    im = cv2.imread(f); im = cv2.resize(im, (im.shape[1]//2, im.shape[0]//2), interpolation=cv2.INTER_AREA)
    cv2.imwrite(o, im, [cv2.IMWRITE_JPEG_QUALITY, 92, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444] if o.endswith('jpg') else [cv2.IMWRITE_WEBP_QUALITY, 88])
os.makedirs('tex/p', exist_ok=True)
for f in sorted(glob.glob('tex/aff*_diff.jpg')+glob.glob('tex/foto_*.jpg')+glob.glob('tex/ril_*.jpg')+glob.glob('tex/scu_nor.jpg')):
    o = 'tex/p/'+os.path.splitext(os.path.basename(f))[0]+'.webp'
    if os.path.exists(o) and os.path.getmtime(o) >= os.path.getmtime(f): continue
    im = cv2.imread(f); cv2.imwrite(o, cv2.resize(im, (im.shape[1]//8, im.shape[0]//8), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 88])
