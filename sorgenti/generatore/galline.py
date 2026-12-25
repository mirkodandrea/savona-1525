"""Gallina e gallo: forma, scheletro e movimenti, scritti qui. Il piumaggio e' un'immagine (vedi animali.mjs); becco, cresta, occhi e zampe hanno il colore nei vertici.
Il muso guarda verso -Z, y in alto, metri. Uso: galline.py <uscita.json>"""
import json, sys, numpy as np
PI = np.pi
OSSA = ['corpo', 'collo', 'testa', 'coda', 'ala.L', 'ala.R', 'coscia.L', 'tarso.L', 'piede.L', 'coscia.R', 'tarso.R', 'piede.R']
B = {n: i for i, n in enumerate(OSSA)}
GIALLO, CORNO, ROSSO, NERO = (.55, .30, .05), (.62, .42, .10), (.45, .025, .02), (.008, .006, .005)


class Maglia:
    def __init__(s): s.p, s.u, s.j, s.w, s.c, s.i = [], [], [], [], [], []

    def anelli(s, centri, raggi, lati, pesi, colore=None, uv=(0, 1, 0, 1), assi=None):
        """un tubo ad anelli: centri (n,3), raggi (n,2: di lato e in altezza), pesi per anello {osso:peso}; i capi si chiudono"""
        centri = np.array(centri, float); n = len(centri); base = len(s.p)
        for k in range(n):
            t = centri[min(k + 1, n - 1)] - centri[max(k - 1, 0)]; t /= np.linalg.norm(t) or 1
            X = np.array([1., 0, 0]) if assi is None else np.array(assi, float)
            X = X - t * (X @ t); X /= np.linalg.norm(X) or 1; Y = np.cross(t, X)
            if Y[1] < 0 and abs(Y[1]) > .3: Y = -Y
            for q in range(lati + 1):
                a = 2 * PI * q / lati
                s.p.append(centri[k] + X * np.sin(a) * raggi[k][0] + Y * np.cos(a) * raggi[k][1])
                # l'immagine si specchia da un fianco all'altro: nessuna cucitura
                m = 1 - abs(1 - 2 * q / lati)
                s.u.append((uv[0] + (uv[1] - uv[0]) * m, uv[2] + (uv[3] - uv[2]) * k / (n - 1)))
                pp = sorted(pesi[k].items(), key=lambda e: -e[1])[:4]; tot = sum(v for _, v in pp)
                s.j.append([B[o] for o, _ in pp] + [0] * (4 - len(pp))); s.w.append([round(v / tot * 255) for _, v in pp] + [0] * (4 - len(pp)))
                s.c.append([255] * 4 if colore is None else [round(x ** .5 * 255) for x in colore] + [0])
        for k in range(n - 1):
            for q in range(lati):
                a = base + k * (lati + 1) + q; b = a + 1; c = a + lati + 1; d = c + 1
                s.i += [a, c, b, b, c, d]

    def normali(s):
        P = np.array(s.p); N = np.zeros_like(P); I = np.array(s.i).reshape(-1, 3)
        fn = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])
        # vertici sovrapposti (cuciture, capi) con la stessa normale
        chiavi = {}; q = [chiavi.setdefault(tuple(np.round(p / .0015).astype(int)), len(chiavi)) for p in P]
        M = np.zeros((len(chiavi), 3))
        for c in range(3): np.add.at(M, np.array(q)[I[:, c]], fn)
        N = M[q]
        N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; return N


def verso_fuori(m, da):
    """raddrizza il giro dei triangoli di un pezzo (dall'indice da) perche' le normali guardino fuori"""
    I = np.array(m.i[da:]).reshape(-1, 3); P = np.array(m.p)
    c = P[np.unique(I)].mean(0); fn = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])
    if (fn * (P[I].mean(1) - c)).sum() < 0: m.i[da:] = I[:, ::-1].ravel().tolist()


def forma(gallo, liv):
    m = Maglia(); g = 1.0 if not gallo else 1.1
    lati = (16, 10, 6)[liv]
    def pezzo(*a, **k):
        da = len(m.i); m.anelli(*a, **k); verso_fuori(m, da)
    def curva(punti, n):
        P = np.array(punti, float); t = np.linspace(0, 1, len(P)); u = np.linspace(0, 1, n)
        return np.stack([np.interp(u, t, P[:, c]) for c in range(P.shape[1])], 1)
    # corpo a goccia: petto pieno davanti, groppa che sale alla coda
    n = (13, 8, 5)[liv]
    cz = curva([(0, .175, -.125), (0, .170, -.105), (0, .172, -.060), (0, .180, .000), (0, .192, .060), (0, .212, .105), (0, .232, .130)], n)
    rr = curva([(.010, .012), (.050, .056), (.076, .080), (.080, .078), (.060, .062), (.038, .040), (.008, .010)], n)
    pezzo(cz * [1, g, g], rr * g, lati, [{'corpo': 1}] * n, uv=(.02, .98, .05, .98))
    # collo e testa, dal petto in su
    n = (11, 7, 4)[liv]
    cz = curva([(0, .185, -.070), (0, .215, -.106), (0, .248, -.124), (0, .274, -.134), (0, .288, -.146), (0, .290, -.166), (0, .286, -.180)], n)
    rr = curva([(.056, .060), (.044, .047), (.033, .035), (.027, .028), (.028, .029), (.022, .023), (.006, .007)], n)
    pesi = []
    for k in range(n):
        u = k / (n - 1)
        pesi.append({'corpo': 1} if u < .08 else {'corpo': .5, 'collo': .5} if u < .2 else {'collo': 1} if u < .48 else {'collo': .5, 'testa': .5} if u < .62 else {'testa': 1})
    alto = .02 if gallo else 0
    cz = cz * [1, g, g] + np.linspace(0, 1, n)[:, None] * [0, alto, 0]
    pezzo(cz, rr * g, max(6, lati - 4), pesi, uv=(.15, .85, 0, .45))
    T = np.array([0, .289 * g + alto * .9, -.162 * g])      # centro della testa
    testa = lambda *d: T + np.array(d) * g
    pt = [{'testa': 1}]
    # becco
    pezzo([testa(0, -.002, -.016), testa(0, -.006, -.032), testa(0, -.013, -.045)], [(.011 * g, .010 * g), (.006 * g, .006 * g), (.0008, .0008)], (8, 6, 4)[liv], pt * 3, CORNO)
    # cresta e bargigli
    h = 1.9 if gallo else 1.0
    nc = (9, 6, 3)[liv]
    cr = curva([(0, .018, -.022), (0, .026, -.012), (0, .027, .004), (0, .020, .020)], nc)
    onda = np.array([1 if k % 2 == 0 else .55 for k in range(nc)]) if liv < 2 else np.ones(nc)
    pezzo([testa(*(c + [0, (h - 1) * .008, 0])) for c in cr], [(.0035 * g, max(.002, .012 * h * onda[k] * (1 - .5 * (k in (0, nc - 1)))) * g) for k in range(nc)], (6, 4, 4)[liv], pt * nc, ROSSO)
    if liv < 2:
        for sg in (-1, 1):
            pezzo([testa(sg * .006, -.014, -.018), testa(sg * .008, -.028 * h ** .6, -.016), testa(sg * .008, -.040 * h ** .6, -.012)], [(.003 * g, .004 * g), (.005 * g, .008 * g), (.001, .001)], 6, pt * 3, ROSSO)
            # faccia nuda e occhio
            pezzo([testa(sg * .019, .001, -.004), testa(sg * .0235, .001, -.004), testa(sg * .0245, .001, -.004)], [(.011 * g, .012 * g), (.009 * g, .009 * g), (.001, .001)], 8, pt * 3, ROSSO, assi=(0, 0, 1))
            pezzo([testa(sg * .022, .004, -.008), testa(sg * .0265, .004, -.008), testa(sg * .0275, .004, -.008)], [(.0052 * g, .0052 * g), (.004 * g, .004 * g), (.0005, .0005)], 6, pt * 3, NERO, assi=(0, 0, 1))
    # coda: ventaglio di penne; il gallo ha le falci
    radice = np.array([0, .215, .095]) * g
    penne = []
    if gallo:
        for k, (sg, alt, lun) in enumerate(((0, .21, .23), (-1, .17, .24), (1, .17, .24), (-1, .12, .21), (1, .12, .21))):
            penne.append([(sg * .006, 0, 0), (sg * .016, alt * .62, .055), (sg * .024, alt * .86, .13), (sg * .032, alt * .60, lun * .84), (sg * .036, alt * .18, lun)])
        for sg in (-1, 0, 1): penne.append([(sg * .010, -.01, 0), (sg * .022, .06, .05), (sg * .030, .085, .10)])
    else:
        for sg, alt, lun in ((0, .105, .105), (-.5, .095, .100), (.5, .095, .100), (-1, .070, .092), (1, .070, .092)):
            penne.append([(sg * .012, -.012, -.01), (sg * .024, alt * .55, lun * .45), (sg * .034, alt, lun * .85)])
    if liv == 2: penne = penne[:3]
    for q, f in enumerate(penne):
        n = (8, 5, 3)[liv]; c = curva(f, n) * g + radice
        w = [(.0045 * g, .004 * g)] + [(.0045 * g, (.030 if not gallo else .021) * g * np.sin(PI * (.2 + .72 * k / (n - 1))) + .002) for k in range(1, n - 1)] + [(.001, .002)]
        pezzo(c, w, (6, 4, 4)[liv], [{'corpo': .5, 'coda': .5}] + [{'coda': 1}] * (n - 1), uv=(.3, .7, .2, 1))
    # ali chiuse sui fianchi
    for sg, osso in ((-1, 'ala.L'), (1, 'ala.R')):
        n = (8, 5, 4)[liv]
        c = curva([(sg * .060, .212, -.070), (sg * .080, .198, -.030), (sg * .081, .186, .025), (sg * .064, .188, .075), (sg * .040, .200, .118)], n)
        rr = curva([(.006, .014), (.014, .046), (.012, .043), (.008, .028), (.002, .004)], n)
        pezzo(c * g, rr * g, (10, 6, 4)[liv], [{osso: 1}] * n, uv=(0, 1, .15, 1))
    # zampe
    for sg, s_ in ((-1, 'L'), (1, 'R')):
        anca, garretto, piede = np.array([sg * .036, .135, .005]), np.array([sg * .038, .072, .024]), np.array([sg * .040, .010, .004])
        c, t, p = 'coscia.' + s_, 'tarso.' + s_, 'piede.' + s_
        nl = (8, 6, 4)[liv]
        pezzo([anca * g + [0, .02, -.004], anca * .5 * g + garretto * .5 * g, garretto * g], [(.030 * g, .036 * g), (.019 * g, .022 * g), (.007 * g, .007 * g)], nl, [{'corpo': .5, c: .5}, {c: 1}, {c: .6, t: .4}], uv=(.1, .9, .4, 1))
        pezzo([garretto * g, piede * g], [(.0065 * g, .0065 * g), (.0058 * g, .0058 * g)], nl, [{t: 1}, {t: .7, p: .3}], GIALLO)
        dita = ((0, -.048), (-.026, -.036), (.026, -.036), (0, .026)) if liv < 2 else ((0, -.045), (0, .022))
        for dx, dz in dita:
            pezzo([piede * g, (piede + [dx * .6, -.006, dz * .6]) * g, (piede + [dx, -.0085, dz]) * g], [(.0050 * g, .0045 * g), (.0036 * g, .0032 * g), (.0009, .0009)], (6, 4, 4)[liv], [{p: 1}] * 3, GIALLO)
    return m


# ---------------- movimenti
def Rx(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1.]])
def Ry(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1.]])
def Rz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]])
def Tr(v): M = np.eye(4); M[:3, 3] = v; return M
def attorno(p, R): return Tr(p) @ R @ Tr(-np.array(p))


def posa(g, st):
    """st: corpo (dy,dz,pitch), collo, testa (angoli), testa_dz, gira, coda, ali, piedi [(dz,dy),(dz,dy)]"""
    M = [None] * len(OSSA)
    piv = np.array([0, .165, .005]) * g
    dy, dz, bp = st.get('corpo', (0, 0, 0))
    corpo = Tr([0, dy * g, dz * g]) @ attorno(piv, Rx(bp)); M[0] = corpo
    base = np.array([0, .200, -.090]) * g; gola = np.array([0, .270, -.133]) * g
    collo = corpo @ Tr([0, 0, st.get('testa_dz', 0) * g]) @ attorno(base, Rx(st.get('collo', 0))); M[1] = collo
    M[2] = collo @ attorno(gola, Ry(st.get('gira', 0)) @ Rx(st.get('testa', 0)))
    M[3] = corpo @ attorno(np.array([0, .215, .095]) * g, Rx(st.get('coda', 0)))
    for k, sg in ((4, -1), (5, 1)):
        a = st.get('ali', 0)
        M[k] = corpo @ attorno(np.array([sg * .066, .220, -.040]) * g, Rz(sg * a) @ Ry(sg * a * .35))
    piedi = st.get('piedi', [(0, 0), (0, 0)])
    for k, sg, (fz, fy) in ((6, -1, piedi[0]), (9, 1, piedi[1])):
        a0, h0, f0 = np.array([sg * .036, .135, .005]) * g, np.array([sg * .038, .072, .024]) * g, np.array([sg * .040, .010, .004]) * g
        a = (corpo @ np.r_[a0, 1])[:3]; f = f0 + np.array([0, fy, fz]) * g
        l1, l2 = np.linalg.norm(h0 - a0), np.linalg.norm(f0 - h0)
        d = f - a; L = np.linalg.norm(d); Lc = np.clip(L, abs(l1 - l2) + 1e-4, l1 + l2 - 1e-4); u = d / L
        f = a + u * Lc
        x = (l1 * l1 - l2 * l2 + Lc * Lc) / (2 * Lc); hh = np.sqrt(max(0, l1 * l1 - x * x))
        lato = np.array([0, 0, 1.]) - u * u[2]; lato /= np.linalg.norm(lato)      # il garretto piega all'indietro
        h = a + u * x + lato * hh
        ang = lambda v: np.arctan2(v[2], v[1])
        M[k] = Tr(a) @ Rx(ang(h - a) - ang(h0 - a0)) @ Tr(-a0)
        M[k + 1] = Tr(h) @ Rx(ang(f - h) - ang(f0 - h0)) @ Tr(-h0)
        M[k + 2] = Tr(f) @ Rx(-min(.9, fy * 14)) @ Tr(-f0)
    return np.stack([m[:3].ravel() for m in M])


def passo(u, v, durata, stacco, alzata, sfasato):
    """piede al momento u del ciclo: a terra scorre indietro (verso +z) alla velocita' del corpo"""
    ph = (u + sfasato) % 1; corsa = v * durata * stacco
    if ph < stacco: return (-corsa / 2 + corsa * ph / stacco, 0)
    k = (ph - stacco) / (1 - stacco); e = k * k * (3 - 2 * k)
    return (corsa / 2 - corsa * e, alzata * np.sin(PI * k))


def clip(nome, g, gallo):
    liscio = lambda a, b, t: (lambda k: k * k * (3 - 2 * k))(np.clip((t - a) / (b - a), 0, 1))
    V, D = {'ferma': (0, 2.4), 'passo': (.35, .6), 'corsa': (1.5, .34), 'becca': (0, 2.4), 'raspa': (0, 2.0), 'ali': (0, .34), 'salto_laterale': (0, .6), 'canta': (0, 2.5)}[nome]
    def st(u):
        t = u * D
        if nome == 'ferma':
            gira = .55 * (liscio(.3, .36, t) - liscio(1.1, 1.16, t)) - .5 * (liscio(1.5, 1.55, t) - liscio(2.1, 2.16, t))
            return dict(gira=gira, testa=.06 * np.sin(2 * PI * u), corpo=(.0015 * np.sin(4 * PI * u), 0, 0))
        if nome == 'passo':
            # la testa resta ferma nel mondo mentre il corpo avanza, poi scatta avanti: una volta per passo
            k = (u * 2) % 1; corsa = v_testa = V * D / 2
            dz = -corsa / 2 + corsa * (k / .68 if k < .68 else 1 - liscio(0, 1, (k - .68) / .32))
            return dict(piedi=[passo(u, V / g, D, .62, .030, 0), passo(u, V / g, D, .62, .030, .5)], testa_dz=dz / g * .75, corpo=(.004 * abs(np.sin(2 * PI * u)), 0, -.03), coda=.05 * np.sin(4 * PI * u))
        if nome == 'corsa':
            return dict(piedi=[passo(u, V / g, D, .36, .050, 0), passo(u, V / g, D, .36, .050, .5)], corpo=(-.006 + .012 * abs(np.sin(2 * PI * u)), 0, -.22), collo=-.45, testa=.5, coda=.15)
        if nome == 'becca':
            giu = liscio(.05, .45, t) - liscio(1.95, 2.35, t)
            colpo = sum(np.exp(-((t - c) / .07) ** 2) for c in (.65, 1.15, 1.65))
            return dict(corpo=(-.022 * giu, 0, -.55 * giu), collo=-(.95 + .35 * colpo) * giu, testa=(-.15 - .3 * colpo) * giu, coda=-.1 * giu)
        if nome == 'raspa':
            k = liscio(.1, .25, t) - liscio(1.25, 1.4, t); q = ((t - .15) / .5) % 1
            fz = (-.035 + .09 * min(1, q / .55) if q < .55 else .055 - .09 * (q - .55) / .45) if k > 0 else 0
            fy = .032 * np.sin(PI * max(0, (q - .55) / .45)) + .004
            guarda = liscio(1.35, 1.55, t) - liscio(1.75, 1.95, t)
            return dict(piedi=[(0, 0), (fz * k, fy * k)], corpo=(-.008 * guarda, 0, -.12 * k - .45 * guarda), collo=-1.05 * guarda - .1 * k, testa=-.2 * guarda)
        if nome == 'ali':
            a = .65 + .65 * np.sin(2 * PI * u)
            return dict(ali=a, corpo=(.012 + .008 * np.sin(2 * PI * u), 0, -.12), collo=-.25, testa=.3, coda=.2, piedi=[passo(u, 1.0, D, .4, .04, 0), passo(u, 1.0, D, .4, .04, .5)])
        if nome == 'salto_laterale':
            su = np.sin(PI * np.clip((t - .06) / .48, 0, 1))
            return dict(corpo=(.085 * su - .012 * (1 - su) * np.sin(PI * u), 0, 0), ali=1.1 * su * (1 + .35 * np.sin(t * 40)), piedi=[(0, .055 * su), (0, .055 * su)], collo=.15 * su, coda=.2 * su)
        su = liscio(.15, .6, t) - liscio(1.9, 2.4, t)
        trema = .03 * np.sin(t * 55) * (liscio(.6, .8, t) - liscio(1.6, 1.8, t))
        return dict(corpo=(0, 0, .28 * su), collo=.30 * su + trema, testa=.45 * su, coda=-.15 * su, ali=.12 * su)
    n = round(D * 30)
    pose = [posa(g, st(f / n)) for f in range(n + 1)]
    return dict(n=n, durata=D, velocita=V, pose=[round(float(x), 5) for x in np.stack(pose).ravel()])


out = {}
for nome, gallo in (('gallina', False), ('gallo', True)):
    g = 1.1 if gallo else 1.0
    lod = []
    for liv in range(3):
        m = forma(gallo, liv); N = m.normali(); r = lambda a: [round(float(x), 5) for x in np.array(a).ravel()]
        lod.append(dict(p=r(m.p), n=r(N), u=r(m.u), j=np.array(m.j).ravel().tolist(), w=np.array(m.w).ravel().tolist(), c=np.array(m.c).ravel().tolist(), i=m.i))
    out[nome] = dict(ossa=len(OSSA), mantelli=['dorato', 'nero', 'avorio'], lod=lod, clips={c: clip(c, g, gallo) for c in ('ferma', 'passo', 'corsa', 'becca', 'raspa', 'ali', 'salto_laterale', 'canta')})
    print(nome, 'vertici', [len(l['p']) // 3 for l in lod], 'triangoli', [len(l['i']) // 3 for l in lod])
json.dump(out, open(sys.argv[1], 'w'))
