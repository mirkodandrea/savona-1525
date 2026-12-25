"""Atlante delle piante: rametti, foglie, erbe, canniccio e cotto in un'unica immagine con trasparenza (web/tex/verde.webp, 2048; tex/m/ a meta' lato).
Le foglie sono fotografie CC0 (ambientCG, Poly Haven: elenco e indirizzi in scarica.py), ritagliate una per una e ricomposte qui in rametti di ogni specie.
Uso: VERDE_SRC=cartella_scaricata python atlante.py"""
import os, glob, math, json, numpy as np, cv2
QUI = os.path.dirname(os.path.abspath(__file__)); SRC = os.environ.get('VERDE_SRC', os.path.join(QUI, '..', 'cache', 'verde_src')); TEX = os.path.join(QUI, '..', '..', 'web', 'tex')
N, C, SS = 2048, 512, 2                                  # lato, casella grande, sovracampionamento
R = np.random.default_rng(1525)
# caselle: nome -> (x, y, lato) in pixel dell'atlante da 2048
CASE = dict(vite_uva=(0, 0, 512), rosa=(512, 0, 512), gelsomino=(1024, 0, 512), pino=(1536, 0, 512), agrume=(0, 512, 512), caprifoglio=(512, 512, 512), frutto=(1024, 512, 512), vite=(1536, 512, 512),
            edera=(0, 1024, 512), cipresso=(512, 1024, 512), alloro=(1024, 1024, 512), cavolo=(1536, 1024, 256), lattuga=(1792, 1024, 256), bietola=(1536, 1280, 256), rosmarino=(1792, 1280, 256),
            parietaria=(0, 1536, 256), felce=(256, 1536, 256), erba=(0, 1792, 256), secca=(256, 1792, 256), rosetta=(512, 1536, 256), ombelico=(768, 1536, 256), muschio=(512, 1792, 256), fava=(768, 1792, 256),
            canne=(1024, 1536, 512), cotto=(1536, 1536, 256), melograno=(1792, 1536, 256), arancia=(1536, 1792, 128), melagrana=(1664, 1792, 128), fiore=(1536, 1920, 128), terra=(1664, 1920, 128), cipolla=(1792, 1792, 256))

def leggi(n):
    d = os.path.join(SRC, n); c = (glob.glob(d+'/*Color*.png')+glob.glob(d+'/*diff*.png'))[0]; a = (glob.glob(d+'/*Opacity*.png')+glob.glob(d+'/*alpha*.png'))[0]
    c = cv2.imread(c)[..., ::-1].astype(np.float32)/255; a = cv2.imread(a, 0).astype(np.float32)/255; return c, (a if a.shape == c.shape[:2] else cv2.resize(a, c.shape[1::-1]))

def foglie(n, su='su', minimo=.0012, box=None):
    """ritaglia le foglie, punta in alto; su = dove guarda la punta nella foto"""
    c, a = leggi(n)
    if box: h, w = a.shape; x0, y0, x1, y1 = (int(v*q) for v, q in zip(box, (w, h, w, h))); c, a = c[y0:y1, x0:x1], a[y0:y1, x0:x1]
    k, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate((a > .35).astype(np.uint8), np.ones((3, 3), np.uint8))); out = []
    for i in range(1, k):
        x, y, w, h, ar = st[i]
        if ar < minimo*a.size: continue
        m = (lab[y:y+h, x:x+w] == i); q = np.dstack([c[y:y+h, x:x+w], a[y:y+h, x:x+w]*m]); e = cv2.erode((q[..., 3] > .9).astype(np.uint8), np.ones((3, 3), np.uint8), iterations=max(1, int(min(w, h)*.012))); z_ = espandi(q[..., :3], e.astype(np.float32)) if min(w, h) > 60 and e.any() else q; q[..., :3] = z_[..., :3]; r = dict(su=0, destra=1, giu=2, sinistra=3)[su]; q = np.rot90(q, r).copy(); med = q[q[..., 3] > .8][:, :3].mean(0) if (q[..., 3] > .8).any() else np.array([.3, .4, .2]); q[..., :3] = np.where(q[..., 3:] > .5, q[..., :3], med); out.append(q)
    return out

def tinta(q, col, contrasto=1.):
    """porta il colore medio della foglia a col (sRGB 0-255), tenendo nervature e macchie"""
    q = q.copy(); k = q[..., 3] > .8; med = q[k][:, :3].mean(0); q[..., :3] = np.clip(np.array(col)/255*np.power(np.clip(q[..., :3], .004, 1)/med, contrasto), 0, 1); return q

class Tela:
    def __init__(s, lato): s.n = lato*SS; s.im = np.zeros((s.n, s.n, 4), np.float32)
    def posa(s, q, x, y, ang, lung, stretta=1., luce=1., ombra=.35, piega=0.):
        """foglia con il picciolo in (x, y) (0-1, y in alto), punta verso ang (0 = su, orario), lunga lung"""
        h, w = q.shape[:2]; k = lung*s.n/h; ca, sa = math.cos(ang), math.sin(ang); px, py = x*s.n, (1-y)*s.n
        A = np.array([[k*stretta*ca, -k*sa, 0], [k*stretta*sa, k*ca, 0]], np.float32); o = A[:, :2]@np.array([w/2, h*.985]); A[:, 2] = (px-o[0], py-o[1])
        # solo il riquadro toccato
        P = (A[:, :2]@np.array([[0, w, w, 0], [0, 0, h, h]], float)).T+A[:, 2]; x0, y0 = np.floor(P.min(0)-3).astype(int); x1, y1 = np.ceil(P.max(0)+9).astype(int); x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, s.n), min(y1, s.n)
        if x1-x0 < 2 or y1-y0 < 2: return
        B = A.copy(); B[:, 2] -= (x0, y0); p = np.dstack([q[..., :3]*q[..., 3:], q[..., 3]]); z = p
        if k < .5: f = max(k*1.0, .02); z = cv2.resize(p, None, fx=f, fy=f, interpolation=cv2.INTER_AREA); B[:, :2] /= f
        t = cv2.warpAffine(z, B, (x1-x0, y1-y0), flags=cv2.INTER_LINEAR); D = s.im[y0:y1, x0:x1]
        if ombra: om = cv2.GaussianBlur(np.roll(t[..., 3], (int(.004*s.n), int(.002*s.n)), (0, 1)), (0, 0), .005*s.n)*ombra; D[..., :3] *= (1-om)[..., None]
        a = t[..., 3:]; D[..., :3] = D[..., :3]*(1-a)+t[..., :3]*luce; D[..., 3:] = D[..., 3:]*(1-a)+a
    def ramo(s, P, w0, w1, col=(96, 80, 58)):
        P = np.array(P, float)
        for i in range(len(P)-1):
            t = i/max(1, len(P)-1); a, b = P[i], P[i+1]; m = np.zeros((s.n, s.n), np.float32); w = max(1, round((w0+(w1-w0)*t)*s.n)); cv2.line(m, (int(a[0]*s.n), int((1-a[1])*s.n)), (int(b[0]*s.n), int((1-b[1])*s.n)), 1., w, cv2.LINE_AA); m = m[..., None]; c = np.array(col)/255*R.uniform(.8, 1.15); s.im[..., :3] = s.im[..., :3]*(1-m)+c*m; s.im[..., 3:] = np.maximum(s.im[..., 3:], m)
    def fine(s, lato):
        t = cv2.resize(s.im, (lato, lato), interpolation=cv2.INTER_AREA); a = t[..., 3:]; c = np.where(a > .003, t[..., :3]/np.maximum(a, .003), 0); return espandi(c, a[..., 0])

def espandi(c, a):
    """il colore delle foglie continua sotto il trasparente: niente aloni nei livelli piu' piccoli"""
    w = (a > .25).astype(np.float32); acc = c*w[..., None]; tot = w.copy(); val = np.where(w[..., None] > 0, c, 0); fatto = w > 0
    for r in (1, 2, 4, 8, 16, 32, 64, 160):
        b = cv2.GaussianBlur(acc, (0, 0), r); t = cv2.GaussianBlur(tot, (0, 0), r); k = (~fatto) & (t > 1e-3); val[k] = b[k]/t[k][:, None]; fatto |= k
    val[~fatto] = c[w > 0].mean(0) if (w > 0).any() else .3; return np.dstack([val, a])

def rametto(L, col, lato=512, n=9, lungh=.30, ang=.95, rami=((0., 0., 1.),), curva=.12, stretta=(.55, 1.), legno=(98, 82, 60), var=.16, picciolo=0., contrasto=1., spesso=.010, opposte=False, giu=0., vuoto=0.):
    """rametto alterno: rami = (altezza di partenza, direzione, lunghezza)"""
    t = Tela(lato); fogl = []; rami = [(h*.86, d, l*.86) for h, d, l in rami]; lungh *= .92
    for (h0, d0, lr) in rami:
        x, y = .5+curva*math.sin(h0*3)*.5, .02+h0; d = d0; P = [(x, y)]; m = max(3, int(n*lr)); passo = lr*.80/m; lato_ = 1
        for i in range(m+1):
            d += R.normal(0, .06)+curva*.12; x += math.sin(d)*passo; y += math.cos(d)*passo; P.append((x, y)); u = i/m
            for l_ in ((1, -1) if opposte else (lato_,)):
                if R.random() < vuoto: continue
                a = d+l_*(ang*(1-.55*u)+R.normal(0, .16))+giu*(l_ if abs(d) < 1.6 else 0); q = (x, y); fogl.append((i+R.random()*.8, q, a, lungh*(.70+.38*math.sin(math.pi*min(1, u*.85+.18)))*R.uniform(.82, 1.12), R.uniform(*stretta)))
            lato_ = -lato_
        fogl.append((m+2, P[-1], d, lungh*.8, R.uniform(*stretta))); t.ramo(P, spesso*(1 if h0 == 0 else .7), spesso*.35, legno)
    for _, (x, y), a, l, st in sorted(fogl, key=lambda f: f[0]*.3+R.random()*3):
        q = L[R.integers(len(L))]; c = np.array(col[R.integers(len(col))] if isinstance(col[0], (tuple, list)) else col)*R.uniform(1-var, 1+var)*R.uniform(.96, 1.04, 3)
        if picciolo: t.ramo([(x, y), (x+math.sin(a)*picciolo, y+math.cos(a)*picciolo)], .005, .004, (120, 124, 60)); x += math.sin(a)*picciolo; y += math.cos(a)*picciolo
        t.posa(tinta(q[:, ::-1] if R.random() < .5 else q, c, contrasto), x, y, a, l, st)
    return t

def sagoma(kind, tex, lato=512):
    """foglia di fico o di vite: contorno disegnato, superficie da una foglia vera, nervature palmate"""
    n = lato; yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)/n; ox, oy = .5, .80 if kind == 'fico' else .72; dx, dy = xx-ox, oy-yy; r = np.hypot(dx, dy); th = np.arctan2(dx, dy)
    if kind == 'fico': lobi = [(0, .74, .36), (.78, .64, .35), (-.78, .64, .35), (1.66, .46, .44), (-1.66, .46, .44)]; base = .34
    else: lobi = [(0, .62, .50), (.92, .56, .50), (-.92, .56, .50), (1.95, .46, .60), (-1.95, .46, .60)]; base = .36
    rm = np.full_like(r, base)
    for a, l, w in lobi: d = (th-a)/w; rm = np.maximum(rm, l*(np.exp(-d*d*.9) if kind == 'fico' else np.clip(1-np.abs(d)**1.5*.50, 0, 1)))
    dente = .007*np.sin(th*17)+.004*np.sin(th*31+1) if kind == 'fico' else .018*(np.abs(((th*7.5) % 1)-.5)*4-1); rm = rm+dente; rm *= np.clip((math.pi-np.abs(th))/.30, .10, 1); a = np.clip((rm-r)*n/1.5+.5, 0, 1)
    h, w = tex.shape[:2]; t = cv2.resize(tex[int(h*.18):int(h*.80), int(w*.22):int(w*.78), :3], (n, n)); lum = t.mean(-1); lum = lum/cv2.GaussianBlur(lum, (0, 0), n*.12); vena = np.zeros_like(r)
    for ang, l, _ in lobi:
        px, py = math.sin(ang), math.cos(ang); u = dx*px+dy*py; v = -dx*py+dy*px; vena = np.maximum(vena, np.exp(-(v/(.0065*(1.15-np.clip(u/l, 0, 1))))**2)*(u > 0)*(u < l)); s = (u/.075-np.abs(v)*9.) % 1.; vena = np.maximum(vena, .45*np.exp(-((s-.5)/.075)**2)*(np.abs(v) < .14)*(u > .03)*(np.abs(th-ang) < .42))
    q = np.ones((n, n, 4), np.float32); q[..., :3] = (np.array([.30, .42, .16])*(lum[..., None]))*(1+.45*vena[..., None]); q[..., 3] = a; ys, xs = np.nonzero(a > .02); q = q[ys.min():ys.max()+1, xs.min():xs.max()+1]
    return q

def frutto(col, buccia, corona=False):
    n = 128*SS; yy, xx = (np.mgrid[0:n, 0:n].astype(np.float32)+.5)/n*2-1; r = np.hypot(xx, yy); z = np.sqrt(np.clip(1-(r/.86)**2, 0, 1)); g = cv2.GaussianBlur(R.standard_normal((n, n)).astype(np.float32), (0, 0), 1.6); g /= g.std(); a = np.clip((.86-r)*n/4+.5, 0, 1); l = .60+.40*z+.05*g*buccia
    c = np.array(col)/255*l[..., None]; im = np.dstack([c*a[..., None], a])
    t = Tela(128); t.im = im.astype(np.float32); return t

DISEGNI = os.path.join(QUI, '..', '..', 'ricerca', 'piante')      # rami interi generati da Codex (richiesta e note nella cartella)
RAMI = dict(vite='vite_tralcio', vite_uva='vite_uva', edera='edera_ramo', rosa='rosa_ramo', gelsomino='gelsomino_ramo', caprifoglio='caprifoglio_ramo')
def rampicanti(metti):
    """vite con e senza uva, edera, rosa, gelsomino e caprifoglio: rami interi con la loro trasparenza"""
    for n, f in RAMI.items():
        q = cv2.cvtColor(cv2.imread(os.path.join(DISEGNI, f+'.png'), cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA).astype(np.float32)/255; a = np.clip((q[..., 3]-.45)/.40, 0, 1); l = CASE[n][2]; w = cv2.resize(a, (l, l), interpolation=cv2.INTER_AREA); c = cv2.resize(q[..., :3]*a[..., None], (l, l), interpolation=cv2.INTER_AREA)/np.maximum(w, .003)[..., None]; metti(n, espandi(np.clip(c, 0, 1)*LUCE.get(n, .86), w))
LUCE = dict(gelsomino=.84, caprifoglio=.84)

def ritocca():
    """senza le fotografie di partenza: apre l'atlante gia' fatto e rimette i rami di Codex"""
    A = cv2.cvtColor(cv2.imread(os.path.join(TEX, 'verde.webp'), cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA).astype(np.float32)/255
    def metti(n, q): x, y, l = CASE[n]; A[y:y+l, x:x+l] = q
    rampicanti(metti); return A

def costruisci():
    A = np.zeros((N, N, 4), np.float32)
    def metti(n, q):
        if n not in CASE: return          # olmo, quercia, olivo e fico vengono dalle scansioni
        x, y, l = CASE[n]; A[y:y+l, x:x+l] = q if q.shape[0] == l else cv2.resize(q, (l, l), interpolation=cv2.INTER_AREA)
    olmo, rovere, stretta_, agr, larga, ov = foglie('LeafSet014'), foglie('LeafSet016'), foglie('LeafSet013'), foglie('LeafSet022'), foglie('LeafSet018'), foglie('LeafSet009'); cuore = foglie('LeafSet023', 'destra')
    ventaglio = ((0., 0., 1.), (.10, -.75, .55), (.16, .72, .60), (.34, -.62, .46), (.42, .60, .42)); folto = ventaglio+((.04, -1.05, .36), (.06, 1.05, .38), (.55, -.6, .36), (.60, .62, .32))
    metti('olmo', rametto(olmo, [(84, 104, 44), (74, 95, 40), (98, 114, 52)], n=15, lungh=.17, rami=folto, stretta=(.55, .95)).fine(512))
    metti('quercia', rametto(rovere, [(82, 98, 44), (92, 104, 50), (70, 88, 40)], n=10, lungh=.22, rami=folto, stretta=(.55, .95)).fine(512))
    metti('olivo', rametto(stretta_[1:4], [(104, 114, 80), (122, 130, 98), (142, 148, 122), (90, 102, 68)], n=15, lungh=.185, ang=.8, rami=((0., 0., 1.08), (.08, -.60, .72), (.12, .62, .74), (.30, -.50, .62), (.36, .52, .58), (.56, -.3, .36)), stretta=(.50, .85), contrasto=.45, opposte=True, legno=(120, 112, 96), spesso=.008).fine(512))
    metti('agrume', rametto(agr[1:3]+agr[4:], [(52, 78, 34), (62, 88, 38), (44, 68, 32), (80, 104, 46)], n=12, lungh=.19, rami=folto, stretta=(.50, .95), legno=(80, 88, 48)).fine(512))
    metti('alloro', rametto(agr[1:3]+agr[4:], [(50, 70, 36), (60, 80, 40), (74, 92, 46)], n=13, lungh=.18, ang=.7, rami=folto, stretta=(.36, .60), legno=(84, 80, 50)).fine(512))
    metti('frutto', rametto(olmo, [(78, 100, 48), (70, 90, 44), (92, 110, 56)], n=14, lungh=.145, rami=folto, stretta=(.75, 1.15), picciolo=.02, legno=(92, 74, 60)).fine(512))
    fic = [sagoma('fico', ov[i]) for i in (0, 2, 3)]; metti('fico', rametto(fic, [(78, 102, 44), (90, 112, 50), (68, 92, 42)], n=5, lungh=.31, ang=1.15, rami=((0., 0., .92), (.06, -.95, .30), (.10, .95, .30)), picciolo=.07, stretta=(.70, 1.), legno=(130, 124, 108), spesso=.018).fine(512))
    vit = [sagoma('vite', ov[i]) for i in (0, 2, 3)]; metti('vite', rametto(vit, [(94, 116, 48), (108, 126, 56), (80, 104, 44), (126, 132, 58)], n=6, lungh=.26, ang=1.2, rami=((0., 0., .96), (.06, -.9, .42), (.12, .9, .40), (.42, -.8, .32), (.48, .8, .30)), picciolo=.05, stretta=(.65, 1.), legno=(112, 88, 58), spesso=.010).fine(512))
    # pino domestico: ciuffi di aghi a pennello
    ag = foglie('PineNeedles001', 'destra', .0008); t = Tela(512); t.ramo([(.5, .0), (.5, .3), (.52, .62)], .022, .012, (96, 70, 50))
    for x, y, d, m in ((.5, .30, -.7, 26), (.5, .34, .75, 26), (.51, .50, -.35, 30), (.52, .56, .45, 30), (.52, .62, 0, 40)):
        for _ in range(m): t.posa(tinta(ag[R.integers(len(ag))], np.array([74, 92, 46])*R.uniform(.7, 1.35)), x, y, d+R.normal(0, .55), R.uniform(.24, .36), R.uniform(.5, 1.1)*R.choice([-1, 1]) if False else R.uniform(.5, 1.1), ombra=.12)
    metti('pino', t.fine(512))
    cip = foglie('LeafSet019', 'sinistra', .004); t = Tela(512)
    for i in range(26): u = i/25; s_ = 1 if i % 2 else -1; t.posa(tinta(cip[R.integers(len(cip))], np.array([48, 66, 38])*R.uniform(.72, 1.3)), .5+s_*.03, .02+.62*u, s_*R.uniform(.25, .75)*(1-.6*u), R.uniform(.34, .46)*(1-.25*u), R.uniform(.6, 1.), ombra=.30)
    metti('cipresso', t.fine(512))
    # edera: tappeto di foglie, piu' fitto al centro
    e1, e2 = foglie('LeafSet017', 'su', .003), foglie('LeafSet029', 'destra', .004)[:7]; t = Tela(512)
    for k in range(5): a = R.uniform(-.9, .9); t.ramo([(.5+.05*k-.1, .04), (.5+.2*a, .45), (.5+.36*a, .9)], .007, .004, (92, 74, 54))
    P = [(R.normal(.5, .20), R.normal(.52, .21)) for _ in range(150)]; P = [p for p in P if .10 < p[0] < .90 and .12 < p[1] < .92]
    for x, y in P: sc = R.random() < .78; q = tinta((e1 if sc else e2)[R.integers(6)], np.array((48, 68, 36) if sc else (84, 108, 44))*R.uniform(.75, 1.25), .8); t.posa(q, x, y, math.pi+R.normal(0, .65), R.uniform(.085, .15), R.uniform(.75, 1.05), ombra=.5)
    metti('edera', t.fine(512))
    # ortaggi: una foglia per casella
    def foglia(q, col, lato=256, contrasto=1., stretta=1., nerv=None):
        t = Tela(lato); h, w = q.shape[:2]; l = min(.96, .92*h/w/stretta); t.posa(tinta(q, col, contrasto), .5, .02, 0, l, stretta, ombra=0)
        if nerv: t.ramo([(.5, .02), (.5, .2), (.5, .4), (.5, .6), (.5, .8)], .030, .004, nerv)
        return t.fine(lato)
    ca = foglia(larga[2], (98, 120, 92), contrasto=1., stretta=1.12, nerv=(150, 164, 136)); ca[..., 2] = np.minimum(ca[..., 2], ca[..., 1]*.86); metti('cavolo', ca); metti('lattuga', foglia(foglie('LeafSet020')[3], (124, 148, 62), stretta=1.75, contrasto=1.3)); metti('bietola', foglia(larga[0], (70, 100, 42), contrasto=1.4, stretta=.72, nerv=(196, 200, 170)))
    metti('rosmarino', rametto(stretta_[1:5], [(74, 90, 62), (92, 104, 78), (60, 76, 50)], lato=256, n=20, lungh=.11, ang=.75, rami=((0., 0., 1.15), (.02, -.35, 1.), (.04, .38, 1.), (.2, -.5, .6), (.24, .5, .6)), stretta=(.35, .55), contrasto=.5, opposte=True, spesso=.012).fine(256))
    metti('melograno', rametto(stretta_[1:4], [(88, 112, 44), (102, 122, 52), (120, 116, 52)], lato=256, n=12, lungh=.17, rami=ventaglio, stretta=(.7, 1.), contrasto=.5, opposte=True, legno=(120, 90, 66)).fine(256))
    metti('parietaria', rametto(cuore, [(76, 100, 44), (88, 112, 52), (66, 88, 40)], lato=256, n=9, lungh=.20, ang=1.15, rami=((0., 0., 1.12), (.02, -.55, .75), (.03, .55, .78)), stretta=(.50, .75), legno=(136, 84, 62), spesso=.014).fine(256))
    fe = foglie('ph_fern_02', 'su', .004); t = Tela(256); t.posa(tinta(fe[int(np.argmax([q.shape[0] for q in fe]))], (78, 104, 44)), .5, .0, 0, .98, 1.55, ombra=0); metti('felce', t.fine(256))
    # erbe fini: lame vere, assottigliate, a ventaglio
    la = foglie('Foliage001', 'su', .0015)[:8]+foglie('Foliage006', 'su', .0008)[:6]; sp = foglie('Foliage002', 'su', .002)+foglie('Foliage003', 'su', .001)+foglie('Foliage004', 'su', .0004)
    t = Tela(256); [t.posa(tinta(la[R.integers(len(la))], np.array((92, 116, 50) if R.random() < .8 else (150, 142, 84))*R.uniform(.7, 1.25)), .5+R.normal(0, .07), .0, R.normal(0, .42), R.uniform(.35, .95), R.uniform(.45, .9), ombra=.25) for _ in range(46)]; metti('erba', t.fine(256))
    t = Tela(256); [t.posa(tinta(la[R.integers(len(la))], np.array((160, 144, 92))*R.uniform(.65, 1.15)), .5+R.normal(0, .06), .0, R.normal(0, .62), R.uniform(.30, .85), R.uniform(.35, .6), ombra=.2) for _ in range(30)]; [t.posa(tinta(sp[R.integers(len(sp))], np.array((172, 152, 104))*R.uniform(.75, 1.15)), .5+R.normal(0, .05), .0, R.normal(0, .36), R.uniform(.65, 1.), 1.1, ombra=.1) for _ in range(6)]; metti('secca', t.fine(256))
    ro = foglie('LeafSet020')+foglie('LeafSet026', 'destra'); t = Tela(256); [t.posa(tinta(ro[R.integers(len(ro))], np.array((82, 106, 44))*R.uniform(.72, 1.2)), .5+.02*math.sin(a), .5+.02*math.cos(a), a, R.uniform(.34, .47)*(1 if k < 11 else .6), R.uniform(.7, 1.), ombra=.45) for k, a in enumerate(np.r_[np.arange(11)*.571+R.normal(0, .12, 11), np.arange(8)*.785+R.normal(0, .2, 8)])]; metti('rosetta', t.fine(256))
    # ombelico di Venere: dischi carnosi con la fossetta
    def disco(col):
        n = 160; yy, xx = (np.mgrid[0:n, 0:n].astype(np.float32)+.5)/n*2-1; r = np.hypot(xx, yy); th = np.arctan2(yy, xx); b = .90+.035*np.sin(th*11); a = np.clip((b-r)*n/3+.5, 0, 1); l = .72+.42*np.clip(r/.9, 0, 1)**.7-.25*np.exp(-(r/.13)**2)+.10*np.exp(-((r-.86)/.06)**2)+.04*np.sin(th*11)*r; return np.dstack([np.clip(np.array(col)/255*l[..., None], 0, 1), a]).astype(np.float32)
    t = Tela(256); [t.posa(disco(np.array((96, 124, 58))*R.uniform(.75, 1.2)), .5+.33*math.sqrt(q)*math.sin(k*2.4), .46+.33*math.sqrt(q)*math.cos(k*2.4)-l/2, 0, l, R.uniform(.75, 1.), ombra=.55) for k in range(26) for q, l in [((k+.5)/26, R.uniform(.12, .25))]]; metti('ombelico', t.fine(256))
    # muschio: cuscinetti irregolari
    mu = foglie('ph_moss_01', 'su', .0010); n = 256*SS; yy, xx = (np.mgrid[0:n, 0:n].astype(np.float32)+.5)/n*2-1; g = sum(cv2.GaussianBlur(R.standard_normal((n, n)).astype(np.float32), (0, 0), s_)*s_*k for s_, k in ((40, 1.), (16, .8), (6, .6))); m = 1-np.hypot(xx, yy)*1.12+.42*g/g.std()*.55; t = Tela(256); base = np.clip(m*7, 0, 1); fg = cv2.GaussianBlur(R.standard_normal((n, n)).astype(np.float32), (0, 0), 1.3); l = 1+.30*fg/fg.std(); c = np.array((70, 84, 34))/255*l[..., None]; t.im = np.dstack([np.clip(c, 0, 1)*base[..., None], base]).astype(np.float32)
    for _ in range(420):
        x, y = R.uniform(.05, .95, 2)
        if m[int((1-y)*(n-1)), int(x*(n-1))] > .10: t.posa(tinta(mu[R.integers(len(mu))], np.array((88, 104, 40))*R.uniform(.65, 1.35)), x, y, R.uniform(0, 6.28), R.uniform(.05, .10), 1.2, ombra=.3)
    metti('muschio', t.fine(256))
    metti('fava', rametto(foglie('LeafSet002')[:3]+cuore[:2], [(98, 120, 72), (84, 108, 60)], lato=256, n=9, lungh=.24, ang=1.05, rami=((0., 0., 1.15),), stretta=(.7, 1.), legno=(120, 140, 80), spesso=.02).fine(256))
    ci = foglie('Foliage008', 'destra', .002); t = Tela(256); [t.posa(tinta(ci[R.integers(len(ci))], np.array((86, 118, 66))*R.uniform(.8, 1.2)), .5+R.normal(0, .025), .0, R.normal(0, .26), R.uniform(.6, .97), R.uniform(.9, 1.4), ombra=.3) for _ in range(9)]; metti('cipolla', t.fine(256))
    # canniccio: canne verticali legate da tre file di vimini
    n = 512*SS; im = np.zeros((n, n, 4), np.float32); x = 0
    while x < n:
        w = int(R.uniform(8, 15)*SS); u = (np.arange(w)+.5)/w*2-1; l = np.sqrt(np.clip(1-u*u*.9, 0, 1)); top = int(R.uniform(0, .085)*n); c = np.array((170, 146, 100))/255*R.uniform(.55, 1.05)*R.uniform(.95, 1.05, 3); g = cv2.GaussianBlur(R.standard_normal((n, 1)).astype(np.float32), (1, 0), sigmaX=.01, sigmaY=30); g = g/g.std()*.09; col = c*(l[None, :, None]*(1+g[..., None])); e = min(n, x+w); im[top:, x:e, :3] = np.broadcast_to(col, (n, w, 3))[top:, :e-x]; im[top:, x:e, 3] = 1
        for y in np.arange(R.uniform(0, .15), 1, R.uniform(.16, .26)): yy = int(y*n); im[max(yy, top):yy+4*SS, x:e, :3] *= .62
        x += w+(int(R.uniform(2, 7)*SS) if R.random() < .30 else 0)
    for y in (.17, .50, .83):
        for x in range(n): yy = int((y+.004*math.sin(x*.013))*n); f = .75+.25*math.sin(x*.16); im[yy-5*SS:yy+5*SS, x, :3] = np.array((120, 96, 62))/255*f; im[yy-5*SS:yy+5*SS, x, 3] = 1
    im[..., :3] = im[..., :3]*.50+im[..., :3].mean(2, keepdims=True)*.44; t = Tela(512); t.im = im; metti('canne', t.fine(512))      # canne ingrigite dal sole
    po = cv2.imread(glob.glob(os.path.join(SRC, 'ph_planter_pot_clay', '*diff*'))[0])[..., ::-1].astype(np.float32)/255; h = po.shape[0]; po = cv2.resize(po[int(h*.67):, :int(h*.6)], (256, 256), interpolation=cv2.INTER_AREA); po = np.clip(po/po.mean((0, 1))*np.array((158, 98, 68))/255, 0, 1); metti('cotto', np.dstack([po, np.ones((256, 256), np.float32)]))
    g = cv2.GaussianBlur(R.standard_normal((128, 128)).astype(np.float32), (0, 0), 1.5); g /= g.std(); metti('terra', np.dstack([np.clip(np.array((78, 60, 44))/255*(1+.25*g[..., None]), 0, 1), np.ones((128, 128))]).astype(np.float32))
    metti('arancia', frutto((206, 122, 34), 1.).fine(128)); metti('melagrana', frutto((160, 62, 44), .6).fine(128))
    t = Tela(128); [t.posa(np.dstack([np.full((60, 40, 3), 1.)*np.array((224, 214, 196))/255, cv2.GaussianBlur(cv2.ellipse(np.zeros((60, 40), np.float32), (20, 30), (17, 27), 0, 0, 360, 1., -1), (0, 0), 1)]).astype(np.float32), .5, .5, k*1.2566, .42, 1., R.uniform(.85, 1.), ombra=.4) for k in range(5)]; metti('fiore', t.fine(128))
    rampicanti(metti)
    return A

if __name__ == '__main__':
    A = costruisci() if os.path.isdir(SRC) else ritocca(); im = (np.clip(A, 0, 1)*255+.5).astype(np.uint8); os.makedirs(os.path.join(TEX, 'm'), exist_ok=True); W = lambda f, i, q: cv2.imwrite(f, cv2.cvtColor(i, cv2.COLOR_RGBA2BGRA), [cv2.IMWRITE_WEBP_QUALITY, q])
    W(os.path.join(TEX, 'verde.webp'), im, 84); p = A.copy(); p[..., :3] *= 1; W(os.path.join(TEX, 'm', 'verde.webp'), cv2.resize(im, (N//2, N//2), interpolation=cv2.INTER_AREA), 86)
    if os.path.isdir(SRC): b = cv2.imread(os.path.join(SRC, 'ph_bark', 'bark_willow.jpg')); cv2.imwrite(os.path.join(TEX, 'corteccia.webp'), cv2.resize(b, (512, 512), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 82])
    json.dump({k: [x/N, y/N, l/N] for k, (x, y, l) in CASE.items()}, open(os.path.join(QUI, 'caselle.json'), 'w')); print('atlante KB', [os.path.getsize(os.path.join(TEX, f)) >> 10 for f in ('verde.webp', 'm/verde.webp', 'corteccia.webp')])
