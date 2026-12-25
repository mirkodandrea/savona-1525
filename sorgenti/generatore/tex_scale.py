"""legno delle scale a pioli (web/src/scale.js): da ricerca/superfici/pertica (generate da Codex) a una sola immagine, 0-80% pertica srotolata (40 x 80 cm, si ripete in verticale), 80-100% teste tagliate. Si rifa' solo a mano"""
import cv2, numpy as np
D, O = '../ricerca/superfici/pertica/', '../web/tex/i_pertica_'
W, H, L = 1024, 2048, 820
def unisci(p, teste): return np.hstack([cv2.resize(p, (L, H), interpolation=cv2.INTER_AREA), teste])
q = W-L; t = np.vstack([cv2.resize(cv2.imread(f'{D}testa_{i%4+1}.jpg'), (q, H//10+(1 if i < H%10 else 0)), interpolation=cv2.INTER_AREA) for i in range(10)])
cv2.imwrite(O+'diff.webp', unisci(cv2.imread(D+'pertica_diff.jpg'), t), [cv2.IMWRITE_WEBP_QUALITY, 88])
# la normale delle teste resta piana; quella della pertica si rinforza: la fibra spaccata dal sole si deve sentire
n = cv2.imread(D+'pertica_nor.png').astype(np.float32)/127.5-1; n[..., 1:] *= 2.6; n[..., 0] = 1; n /= np.linalg.norm(n, axis=2, keepdims=True)
cv2.imwrite(O+'nor.jpg', unisci(((n+1)*127.5).round().clip(0, 255).astype(np.uint8), np.full((H, q, 3), (255, 128, 128), np.uint8)), [cv2.IMWRITE_JPEG_QUALITY, 93, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
