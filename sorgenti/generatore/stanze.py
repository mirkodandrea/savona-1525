"""Atlante delle pareti di fondo delle stanze (interior mapping): riga alta case ricche, riga bassa case povere. Uso: stanze.py cartella_png"""
import sys, os, numpy as np, cv2
D = sys.argv[1]; W, H = 2048, 1024; A = np.zeros((H, W, 3), np.uint8)
for r, p in enumerate(('ric', 'pov')):
    for k in range(3):
        x0, x1 = round(W*k/3), round(W*(k+1)/3); A[r*H//2:(r+1)*H//2, x0:x1] = cv2.resize(cv2.imread(os.path.join(D, f'{p}{k}.png')), (x1-x0, H//2), interpolation=cv2.INTER_AREA)
cv2.imwrite(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'tex', 'stanze_diff.jpg'), A, [cv2.IMWRITE_JPEG_QUALITY, 88])
