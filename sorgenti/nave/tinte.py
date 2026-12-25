"""Dalle superfici di Codex (cartella dell'argomento) ai JPEG del modello in nave/tex: solo correzione di tono e misura, nessun disegno aggiunto."""
import sys, cv2, numpy as np
from pathlib import Path
A = Path(sys.argv[1]); B = Path(__file__).with_name('tex')
# saturazione, guadagno per canale (rosso, verde, blu), contrasto
G = {'fasciame': (.80, (1.04, 1.0, .97), 1.), 'pece': (.75, (1.0, .97, .94), 1.), 'trave': (.46, (.92, .90, .88), 1.08), 'coperta': (.65, (1.0, .99, .96), 1.), 'vela': (.50, (1.16, 1.15, 1.14), .92)}
for n, (sat, k, c) in G.items():
    d = cv2.imread(str(A/f'{n}_diff.png')).astype('f4')/255; g = d.mean(2, keepdims=True); d = (g+(d-g)*sat)*np.array(k[::-1], 'f4'); m = d.mean((0, 1)); d = m+(d-m)*c
    rug = cv2.imread(str(A/f'{n}_rug.png'), 0); arm = np.dstack([np.zeros_like(rug), rug, np.full_like(rug, 255)]); nor = cv2.imread(str(A/f'{n}_nor.png'))
    for s, im, q in (('diff', np.clip(d*255, 0, 255).astype('u1'), 93), ('nor', nor, 95), ('arm', cv2.resize(arm, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), 90)): cv2.imwrite(str(B/f'{n}_{s}.jpg'), im, [1, q])
