"""Pavimentazioni delle strade: quale materiale in quale via, e in che verso corrono i filari.

Tutto si ricava dai dati (STRADE, PIAZZE, BANCHINE, TORRI, case, quote): se cambia il tracciato basta rigenerare.
Fonti (D documentato, P probabile, I ipotesi), in breve: lo scavo di S. Domenico (1971) ha trovato la strada del Trecento in
mattoni a spina di pesce e, 70 cm piu' su, quella del Quattrocento in mattoni posati in costa con un canaletto in mezzo (D).
Lastre sulla Chiappinata (P, dal nome), ciottoli nei vicoli ai margini, riquadri nelle piazze e lastre sulla calata (I).

Scrive  web/data/vie.png    1024x1024, due numeri di tratto da 12 bit per punto: R + 4 bit alti di B = tratto principale, G + 4 bit bassi = secondo
        web/data/vie.bin    16 float per tratto: ax az bx bz | mitria in a, mitria in b | u0, lunghezza, mezza larghezza, tipo+16*capi | pendenza, seme, 0, 0
uso:    selciati.py            rifa' vie.png e vie.bin dai dati in cache (non serve rigenerare la scena)
        selciati.py texture    rifa' anche web/tex/selciati_rilievo.jpg e selciati_toni.png (procedurali, nessuna immagine esterna)
"""
import os, sys, ast, json, math
import numpy as np, cv2
from dati import *
from maglia import TMP, Terreno

QUI = os.path.dirname(os.path.abspath(__file__)); WEB = os.path.join(QUI, '..', 'web')
X0, Z0, LATO, N = -260., -780., 921.6, 1024
CARRUGGIO, PRINCIPALE, LASTRE, CIOTTOLI, PIAZZA, CALATA, TERRA = 1, 2, 3, 4, 5, 6, 7
NOMI = {1: 'mattoni in costa o a spina, canaletto', 2: 'mattoni, canaletto in pietra', 3: 'lastre', 4: 'ciottoli', 5: 'piazza a riquadri', 6: 'calata', 7: 'terra battuta'}

# ------------------------------------------------------------------ assi delle vie
def raccorda(P, taglio=2.0):
    """arrotonda appena i gomiti: i filari girano con la via invece di spezzarsi; lo scarto dall'asse resta sotto mezzo metro"""
    P = [np.array(p, float) for p in P]
    for _ in range(2):
        Q = [P[0]]
        for a, b, c in zip(P, P[1:], P[2:]):
            la, lc = np.hypot(*(b-a)), np.hypot(*(c-b)); da, dc = min(.25*la, taglio), min(.25*lc, taglio); Q += [b+(a-b)*da/max(la, 1e-6), b+(c-b)*dc/max(lc, 1e-6)]
        P = Q+[P[-1]]; taglio *= .5
    R = [P[0]]
    for p in P[1:]:
        if np.hypot(*(p-R[-1])) > .25: R.append(p)
    return np.array(R)

def tratti(P, hw, tipo, seme, T, chiusi=False):
    """una riga di 16 numeri per tratto; la mitria (bisettrice) nei vertici tiene continua la coordinata lungo l'asse"""
    d = np.diff(P, axis=0); L = np.hypot(*d.T); d = d/L[:, None]; s = np.r_[0, np.cumsum(L)]; out = []
    m = np.vstack([d[:1], d[:-1]+d[1:], d[-1:]]); m /= np.maximum(np.hypot(*m.T), 1e-6)[:, None]
    f = lambda t: np.array([np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])])
    for i in range(len(d)):
        c = (s[i]+s[i+1])/2; p, q = f(max(c-5, 0)), f(min(c+5, s[-1])); pend = abs(float(T(*q))-float(T(*p)))/max(np.hypot(*(q-p)), .5)
        capi = (0 if chiusi else (i == 0)+2*(i == len(d)-1)); out.append([*P[i], *P[i+1], *m[i], *m[i+1], s[i], L[i], hw, tipo+16*capi, pend, seme, 0, 0])
    return out

def borghi_di_terra():
    """le strade dei borghi sono scritte dentro citta.py: si leggono da li', senza ricopiarle"""
    try:
        for n in ast.walk(ast.parse(open(os.path.join(QUI, 'citta.py')).read())):
            if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'borghi': return [(w*2, l) for l, w in ast.literal_eval(n.value)]
    except Exception as e: print('selciati: borghi non letti', e)
    return []

def tipi(T, muro):
    """che pavimento va in ogni via: regole sui dati, mai coordinate"""
    c = lambda q: M(np.array(q)).mean(0); br = [t for t in TORRI if t[4] == 'Torre del Brandale']; cat = np.array([-14.5, -14.5])
    pc = [c(p) for p in PIAZZE]; bra = min(pc, key=lambda p: np.hypot(*(p-M(br[0][:2])))) if br else pc[0]; duo = min(pc, key=lambda p: np.hypot(*(p-cat))); out = []
    vicino = lambda P, q: np.hypot(*(P-q).T)
    for s in STRADE:
        w, l = float(s[0]), s[1]; P = M(np.array(l, float)); den = np.linspace(0, 1, 60); k = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; F = np.c_[np.interp(den*k[-1], k, P[:, 0]), np.interp(den*k[-1], k, P[:, 1])]
        g = np.gradient(F, axis=0); g /= np.maximum(np.hypot(*g.T), 1e-6)[:, None]; n = np.c_[-g[:, 1], g[:, 0]]
        b = [muro(*(F+e*n*w/2).T) for e in (-1, 1)]; fronti = float(np.mean(np.r_[b[0], b[1]] < 1.5))     # quota di lati con una casa addosso
        h = T(F[:, 0], F[:, 1]); pend = float(np.abs(np.gradient(h, k[-1]/59)).mean())
        if w >= 4.5: t = PRINCIPALE
        elif fronti < .50 and pend < .09: t = CIOTTOLI      # pochi frontisti: lo statuto affidava a loro il lastrico
        else: t = CARRUGGIO
        # la Chiappinata: dal Brandale al Duomo
        da = None
        if w >= 4 and vicino(F, duo).min() < 25 and vicino(F, bra).min() < 25: da = (int(vicino(F, bra).argmin()), int(vicino(F, duo).argmin()))
        out.append((w, P, t, da, fronti, F))
    return out

# ------------------------------------------------------------------ maschera e tratti
def vie(T, muro, suoli):
    """muro(x, z) = distanza dalla casa piu' vicina; suoli = maschera R lastricato, G orti, B terra"""
    R = LATO/N; gx, gz = np.meshgrid(X0+(np.arange(N)+.5)*R, Z0+(np.arange(N)+.5)*R); A = np.zeros((N, N), np.int32); B = A.copy(); seg = [[0.]*16]
    def posa(righe, raggio, entro=None, scambia=True, due=False):
        nonlocal A, B
        o = len(seg); seg.extend(righe); q = np.array(righe); lo = np.minimum(q[:, :2], q[:, 2:4]).min(0)-raggio; hi = np.maximum(q[:, :2], q[:, 2:4]).max(0)+raggio
        i0, i1 = np.clip(((np.array([lo[0], hi[0]])-X0)/R).astype(int)+[0, 2], 0, N); j0, j1 = np.clip(((np.array([lo[1], hi[1]])-Z0)/R).astype(int)+[0, 2], 0, N)
        if i1 <= i0 or j1 <= j0: return
        x, z = gx[j0:j1, i0:i1], gz[j0:j1, i0:i1]; best = np.full(x.shape, 1e9); chi = np.zeros(x.shape, np.int32); sec = best.copy(); chi2 = chi.copy()
        for k, r in enumerate(q):
            d = (r[2:4]-r[:2])/r[9]; t = np.clip((x-r[0])*d[0]+(z-r[1])*d[1], 0, r[9]); e = np.hypot(x-r[0]-t*d[0], z-r[1]-t*d[1]); m = e < best
            if due: sec = np.where(m, best, np.minimum(sec, e)); chi2 = np.where(m, chi, np.where(e <= sec, o+k, chi2))
            best = np.where(m, e, best); chi = np.where(m, o+k, chi)
        ok = best < raggio+R*.71
        if entro is not None: ok &= entro[j0:j1, i0:i1]
        a, b = A[j0:j1, i0:i1], B[j0:j1, i0:i1]
        if due: b[ok] = chi2[ok]
        else: b[ok] = a[ok]
        a[ok] = chi[ok]
    sm = cv2.resize(suoli, (N, N), interpolation=cv2.INTER_AREA)
    # calata e moli: filari paralleli al ciglio della banchina
    P = M(np.array(BANCHINE)).astype(np.float32); P = cv2.approxPolyDP(P.reshape(-1, 1, 2), 1.2, False).reshape(-1, 2).astype(float); righe = []
    for i, (a, b) in enumerate(zip(P, P[1:])):
        L = np.hypot(*(b-a))
        if L > 2.5: d = (b-a)/L; righe.append([*a, *b, *d, *d, 0, L, 99, CALATA, 0, i, 0, 0])
    posa(righe, 34, due=True)
    for k, (w, l) in enumerate(borghi_di_terra()): posa(tratti(raccorda(M(np.array(l, float))), w/2, TERRA, 200+k, T), w/2+1.3)
    for k, p in enumerate(PIAZZE):
        q = M(np.array(p, float)); e = np.roll(q, -1, 0)-q; i = int(np.argmax(np.hypot(*e.T))); d = e[i]/np.hypot(*e[i]); mk = np.zeros((N*2, N*2), np.uint8); cv2.fillPoly(mk, [np.round((q-[X0, Z0])/R*2*16).astype(np.int32)], 255, 8, 4)
        mk = cv2.dilate(mk, np.ones((5, 5), np.uint8)); L = np.hypot(*e[i]); posa([[*q[i], *(q[i]+d*L), *d, *d, 0, L, 99, PIAZZA, 0, 100+k, 0, 0]], 80, entro=cv2.resize(mk, (N, N), interpolation=cv2.INTER_AREA) > 60)
    S = tipi(T, muro); conta = {}
    # l'ultima posata vince agli incroci: prima i vicoli, poi le vie larghe e lunghe
    for k in sorted(range(len(S)), key=lambda k: (S[k][0], np.hypot(*np.diff(S[k][1], axis=0).T).sum())):
        w, P, t, da, fr, F = S[k]; Q = raccorda(P); r = tratti(Q, w/2, t, k, T)
        if da:      # solo il tratto dal Brandale in su
            s = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; f0, f1 = sorted(np.array(da)/59*s[-1])
            for x in r:
                if f0-1 <= x[8]+x[9]/2 <= f1+30: x[11] = x[11]-t+LASTRE
        for x in r: conta[int(x[11]) % 16] = conta.get(int(x[11]) % 16, 0)+x[9]
        posa(r, w/2+1.3)
    if len(seg) > 4095: raise SystemExit('selciati: troppi tratti per 12 bit')
    im = np.stack([A & 255, B & 255, ((A >> 8) << 4) | (B >> 8)], -1).astype(np.uint8)
    cv2.imwrite(os.path.join(WEB, 'data', 'vie.png'), im[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 9]); np.array(seg, np.float32).tofile(os.path.join(WEB, 'data', 'vie.bin'))
    print('selciati: tratti', len(seg)-1, {NOMI[k]: f'{v:.0f} m' for k, v in sorted(conta.items())}); return S, A, B, seg

def rifai():
    """dai dati in cache, senza rigenerare la scena"""
    T = Terreno(); im = cv2.imread(os.path.join(TMP, 'suoli.png'))[..., ::-1]; s2 = cv2.imread(os.path.join(WEB, 'data', 'suoli2.png'))[..., 1]; r = LATO/s2.shape[0]
    muro = lambda x, z: s2[np.clip(((z-Z0)/r).astype(int), 0, s2.shape[0]-1), np.clip(((x-X0)/r).astype(int), 0, s2.shape[1]-1)]/255*6.
    return vie(T, muro, im)

# ------------------------------------------------------------------ rilievi procedurali
PX, SS = 512, 3; PASSO = .0625*math.sqrt(2)*24      # 2,121 m: 24 mattoni a spina
ALT = (.016, .016, .034, .007)                      # altezza massima in metri dei quattro strati
def rumore(n, s, g):
    """rumore periodico: s = scala in campioni"""
    a = g.standard_normal((n, n)).astype(np.float32); f = np.fft.rfft2(a); k = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None]); b = np.fft.irfft2(f*np.exp(-.5*(k*s*2*math.pi/2.2)**2), (n, n)); return (b/b.std()).astype(np.float32)

def texture():
    n = PX*SS; g = np.random.default_rng(1525); x = (np.arange(n)+.5)/n*PASSO; U, V = np.meshgrid(x, x); n1, n2, n3, n4 = rumore(n, 40, g), rumore(n, 40, g), rumore(n, 9, g), rumore(n, 2.6, g); strati, toni = [], []
    def finito(h, tono, alt):
        h = np.clip(h, 0, 1).astype(np.float32); h = cv2.resize(h, (PX, PX), interpolation=cv2.INTER_AREA); p = PASSO/PX; dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*alt/(2*p); dy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*alt/(2*p)
        q = lambda a: np.clip(a/3.+.5, 0, 1); strati.append(np.stack([q(dx), q(dy), h], -1)); toni.append(tono[SS//2::SS, SS//2::SS])
    def mattone(bordo, asse, trav, cod, consumo):
        """bordo = distanza dal giunto in metri; asse/trav = posizione nel pezzo (-1..1); cod = numero casuale 0..1 del pezzo"""
        r2 = (cod*7919) % 1; r3 = (cod*104729) % 1; r4 = (cod*1299709) % 1; b = bordo-.0045-.0022*n3*(.5+r3)-.0012*n4; spig = np.clip(b/(.006+.007*r2), 0, 1); top = 1-(1-spig)**2.2
        h = top*(.72+.20*r3)+.06*asse*(r4-.5)*2+.05*trav*(r2-.5)*2+.035*n3*top+.02*n4*top; h -= consumo*np.clip(asse*asse*1.1-.45, 0, 1)*.35*top      # teste piu' consumate del mezzo
        rotto = (r4 > .93) & (n1 > .2); h = np.where(rotto, h*.55, h); return np.clip(np.where(b < 0, .03+.02*n3, h), 0, 1)
    # 0: spina di pesce; le file di mattoni corrono lungo la via, un giro di mattone ogni 8,8 cm
    w = .0625; u, v = U+.0035*n1, V+.0035*n2; X, Y = (v+u)/math.sqrt(2)/w, (u-v)/math.sqrt(2)/w; i, j = np.floor(X), np.floor(Y); m = np.mod(i-j, 8); oriz = m < 4
    i0 = np.where(oriz, i-m, i); j0 = np.where(oriz, j, j-(7-m)); lx = np.where(oriz, X-i0, Y-j0)*w; ly = np.where(oriz, Y-j0, X-i0)*w; bordo = np.minimum(np.minimum(lx, 4*w-lx), np.minimum(ly, w-ly))
    cx, cy = np.where(oriz, i0+2, i0+.5)*w, np.where(oriz, j0+.5, j0+2)*w; cu, cv_ = np.mod((cx+cy)/math.sqrt(2), PASSO-1e-6), np.mod((cx-cy)/math.sqrt(2), PASSO-1e-6)
    def codice(a, b, s): q = np.sin(np.round(a*200)*12.9898+np.round(b*200)*78.233+s)*43758.5453; return q-np.floor(q)
    # i centri arrotondati a 5 mm e riportati nel riquadro danno lo stesso numero sui due lati del bordo
    pu, pv = np.mod(np.round(cu/PASSO*96), 96), np.mod(np.round(cv_/PASSO*96), 96); cod = codice(pu/200, pv/200, 1.); finito(mattone(bordo, lx/(2*w)-1, ly/(w/2)-1, cod, .5), 1+np.floor(cod*254), ALT[0])
    # 1: mattoni in costa a file attraverso la via, pezzi interi, tre quarti e mezzi
    nr = 34; a = PASSO/nr; u, v = U+.004*n1, V+.004*n2; ri = np.floor(u/a).astype(int); rm = ri % nr; du = u-ri*a; bordo = np.minimum(du, a-du); asse = np.zeros_like(U); cod = np.zeros_like(U)
    for k in range(nr):
        tagli = [0.]
        while tagli[-1] < PASSO-.10: tagli.append(tagli[-1]+g.choice([.26, .255, .25, .19, .13, .125], p=[.25, .2, .15, .12, .14, .14]))
        t = np.array(tagli)*PASSO/tagli[-1]; o = g.uniform(0, PASSO); s = rm == k; q = np.mod(v[s]-o, PASSO); c = np.searchsorted(t, q, 'right')-1; c = np.clip(c, 0, len(t)-2); d0, d1 = q-t[c], t[c+1]-q; bordo[s] = np.minimum(bordo[s], np.minimum(d0, d1)); asse[s] = d0/(d0+d1)*2-1; cod[s] = g.random(len(t))[c]
    finito(mattone(bordo, asse, du/a*2-1, cod, .3), 1+np.floor(cod*254), ALT[1])
    # 2: ciottoli di torrente e di mare piantati di taglio, il lato lungo attraverso la via
    su, sv = .074, .108; nu, nv = round(PASSO/su), round(PASSO/sv); P = np.array([[(a_+.5*(b_ % 2)+g.uniform(-.30, .30))*PASSO/nu, (b_+g.uniform(-.30, .30))*PASSO/nv] for a_ in range(nu) for b_ in range(nv)]); P = np.mod(P, PASSO)
    from scipy.spatial import cKDTree
    Pp = np.vstack([P+[a_*PASSO, b_*PASSO] for a_ in (-1, 0, 1) for b_ in (-1, 0, 1)]); idx = np.tile(np.arange(len(P)), 9); tr = cKDTree(Pp*[1, su/sv]); q = np.stack([U+.004*n1+.0015*n3, V+.004*n2-.0015*n3], -1).reshape(-1, 2)*[1, su/sv]; d, k = tr.query(q, k=2)
    d1, d2 = d[:, 0].reshape(n, n), d[:, 1].reshape(n, n); cod = g.random(len(P))[idx[k[:, 0]]].reshape(n, n); r2 = (cod*7919) % 1; b = np.minimum((d2-d1)*.5, .046-d1)-.0035-.004*r2*.6; dome = np.sqrt(np.clip(b/.026, 0, 1)*(2-np.clip(b/.026, 0, 1))); h = dome*(.62+.34*((cod*104729) % 1))+.012*n4*dome; finito(np.where(b < 0, .05+.03*n3, np.maximum(h, .05)), 1+np.floor(cod*254), ALT[2])
    # 3: faccia di una lastra di pietra: puntinatura consumata, avvallamenti; il tono e' una nuvola, non un pezzo
    pt = rumore(n, 5, g); lar = rumore(n, 90, g); vena = rumore(n, 22, g); h = .62+.10*lar+.07*vena-.16*np.clip(pt-.9, 0, 1.4)+.03*n4; finito(h, np.clip(128+38*lar+26*vena+18*n4, 1, 255), ALT[3])
    im = np.vstack(strati); cv2.imwrite(os.path.join(WEB, 'tex', 'selciati_rilievo.jpg'), np.round(im[..., ::-1]*255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    cv2.imwrite(os.path.join(WEB, 'tex', 'selciati_toni.png'), np.vstack(toni).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 9]); print('selciati: rilievi rifatti', im.shape)

if __name__ == '__main__':
    if 'texture' in sys.argv[1:]: texture()
    if 'solo' not in sys.argv[1:]: rifai()
