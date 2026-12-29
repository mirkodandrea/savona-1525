"""Tessuto urbano: isolati ricavati dalle strade storiche, lottizzazione a schiera, case con aperture vere."""
import math, random, json, os
import numpy as np, cv2
from shapely.geometry import Polygon, LineString, Point, MultiPolygon, box
from shapely.ops import unary_union, split
from shapely.strtree import STRtree
from shapely import affinity
from dati import *
from maglia import *
from torri import torre_quadra
import tetti, strade, infissi, interni
# Sedi delle mostre scolpite. Le coordinate corrispondono ai battenti di portali.js.
# Centro XZ, quota soglia, semilarghezza e altezza della sede nel telaio 1.20 x 2.10, calce ipotizzata.
SEDI = [(159.443,-531.327,5.668,.94,2.77,(1.06,.86,.61)),
        (111.353,-471.702,5.946,.818,2.77,(1.,.87,.69)),
        (88.827,-437.483,6.209,.95,3.15,(1.0,.76,.64)),
        (62.233,-447.797,7.173,.855,2.71,(1.05,.72,.49))]

def incasso(o,A,u,L,ap,yt):
    if o.get('fondo')!='legno' or o.get('cieco'): return
    c=(o['s0']+o['s1'])/2
    for x,z,y,r,h,calce in SEDI:
        if math.hypot(A[0]+c*u[0]-x,A[1]+c*u[1]-z)>.05: continue
        sx=(o['s1']-o['s0'])/1.2
        sy=(o['ys']-y)/2.1
        a,b=c-r*sx,c+r*sx
        alto=y+h*sy
        print('sede portale',x,z,'margini',a,L-b,yt-alto,'vano',o['tipo'],sx,sy,flush=True)
        assert a>0 and b<L and all(q is o or q.get('cieco') or q['s1']<=a or q['s0']>=b for q in ap)
        o['sede']=(a,b,min(alto,yt-.012),y-.09)
        return calce

FRONTI = []; CAMINI = []; PARETI = []      # PARETI: ogni muro all'aperto con le sue aperture, serve a chi ci attacca le corde

R = random.Random(1525)
T = Terreno()
INTONACI = [(1.06,.92,.70),(1.10,.86,.56),(1.08,.74,.52),(1.04,.64,.50),(1.04,.98,.86),(1.0,.84,.62),(1.10,.92,.62),(.98,.72,.50),(1.10,.80,.62),(1.0,.90,.74)]
MATTONI = [(1.0,.95,.90),(1.1,.95,.85),(.95,.88,.84),(1.15,1.02,.92)]
PIETRE = [(1.0,.97,.92),(.95,.94,.92),(1.05,1.0,.92),(.9,.88,.85)]

def poligono(p): return Polygon(M(p)).buffer(0)

def cinta():
    c = MURA_TERRA+[(540,100),(597,72),(606,135)]+MURA_NORD+MURA_PORTO+[(862,1085),(800,1142)]+MURA_LEVANTE+[(650,1400),(500,1520),(480,1620),(440,1690),(345,1660)]+MURA_PONENTE[::-1]
    return poligono(c)

def isolati(STRADE=STRADE, PIAZZE=PIAZZE, RISERVATE=RISERVATE):
    dentro = cinta().buffer(-6.0)
    vie = unary_union([LineString(M(l)).buffer(w/2, cap_style=2, join_style=1) for w, l in STRADE if w])
    piazze = unary_union([poligono(p) for p in PIAZZE]); ris = unary_union([poligono(p) for p in RISERVATE])
    libero = dentro.difference(vie).difference(piazze).difference(ris)
    return [g for g in (libero.geoms if hasattr(libero, 'geoms') else [libero]) if g.area > 45], vie, piazze

def dividi(pg, vie, out, amax, liv=0):
    """bisezione ricorsiva lungo il lato lungo: lotti stretti con fronte su strada"""
    pg = pg.buffer(0)
    if pg.geom_type != 'Polygon':
        for g in pg.geoms: dividi(g, vie, out, amax, liv)
        return
    if pg.area < 14: return
    r = pg.minimum_rotated_rectangle; c = list(r.exterior.coords)
    e0 = math.dist(c[0], c[1]); e1 = math.dist(c[1], c[2])
    if (pg.area <= amax and max(e0, e1) < 17) or liv > 12: out.append(pg); return
    i = 0 if e0 >= e1 else 1
    a, b = np.array(c[i]), np.array(c[i+1]); d = b-a; f = R.uniform(.42, .58)
    m = a+d*f; q = np.array([-d[1], d[0]]); q /= np.hypot(*q)
    try: parti = split(pg, LineString([m-q*400, m+q*400])).geoms
    except Exception: out.append(pg); return
    for g in parti: dividi(g, vie, out, amax, liv+1)

def semplifica(pg):
    p = pg.simplify(.5).convex_hull; largo = pg.buffer(.12)
    for _ in range(4):        # l'involucro convesso non deve invadere torri, vie o vicini: si taglia lungo i lati veri del lotto
        if p.difference(largo).area < .5: break
        best = None; e = list(pg.simplify(.2).exterior.coords)
        for a, b in zip(e, e[1:]):
            d = np.subtract(b, a); L = np.hypot(*d)
            if L < .4: continue
            d = d/L; n = np.array([-d[1], d[0]]); a = np.array(a)
            for s in (1, -1):
                r = p.intersection(Polygon([a-d*200, a+d*200, a+d*200+n*s*200, a-d*200+n*s*200]))
                if r.geom_type != 'Polygon' or r.area < 5: continue
                v = r.area-5*r.difference(largo).area
                if best is None or v > best[0]: best = (v, r)
        if best is None or best[1].equals(p): break
        p = best[1]
    pts = list(p.exterior.coords)[:-1]
    k = []
    for i, q in enumerate(pts):
        if not k or math.dist(k[-1], q) > .7: k.append(q)
    if len(k) > 2 and math.dist(k[0], k[-1]) < .7: k.pop()
    p = Polygon(k)
    return k if p.exterior.is_ccw else k[::-1]

def regolare(k):
    """smussa gli spigoli acuti a un fronte di 3,2 m; None se resta un triangolo o una scheggia"""
    p = Polygon(k)
    for _ in range(3):
        v = [np.array(q) for q in list(p.exterior.coords)[:-1]]; n = len(v); fatto = True
        for i in range(n):
            a, b = v[i-1]-v[i], v[(i+1) % n]-v[i]; a = a/np.hypot(*a); b = b/np.hypot(*b); t = math.acos(max(-1, min(1, float(a@b))))
            if t < math.radians(62):
                s = a+b; s = s/np.hypot(*s); d = np.array([-s[1], s[0]]); m = v[i]+s*(1.6/math.tan(t/2)); r = p.intersection(Polygon([m-d*99, m+d*99, m+d*99+s*99, m-d*99+s*99]))
                if r.geom_type != 'Polygon' or r.area < 18: return None
                p = r; fatto = False; break
        if fatto: break
    k = semplifica(p); p = Polygon(k)
    if len(k) < 4 or p.area < 18: return None
    c = list(p.minimum_rotated_rectangle.exterior.coords); w = min(math.dist(c[0], c[1]), math.dist(c[1], c[2]))
    if w < 3.4 or p.area/p.minimum_rotated_rectangle.area < .72: return None
    return k if p.exterior.is_ccw else k[::-1]

R2 = lambda a, b: math.sin(a*12.9898+b*78.233)*43758.5453 % 1       # caso che non sposta la sequenza di R
def finestra(s, w, y, h, tipo, ricca):
    r = R.random()
    if r < .50: f, c = 'vetro', (1, 1, 1)
    elif r < .82: f, c = 'legno', R.choice([(.75,.62,.5),(.6,.5,.42),(.85,.75,.62),(.5,.45,.4)])
    else: f, c = 'tela', (.93, .86, .70)
    return dict(s0=s-w/2, s1=s+w/2, y0=y, ys=y+h-(alt_arco(w, tipo) if tipo != 'retto' else 0), tipo=tipo, prof=.26, fondo=f, col_fondo=c, n=6,
                dav=R.random() < .75, bifora=ricca and w > 1.2, ricco=ricca or R2(s, y) < .12)

def quote(poly, zona):
    """piani e altezze di una casa: le prime estrazioni dopo il seme, cosi' main le conosce per tutte prima di costruire"""
    gmax = max(float(T(*p)) for p in poly)
    piani = {'porto': R.choice([4,4,5,5,6]), 'centro': R.choice([3,4,4,5]), 'monte': R.choice([3,3,4,4]), 'borgo': R.choice([2,2,3]), 'nord': R.choice([2,3,3,4])}[zona]
    hp0 = R.uniform(3.3, 4.2); hp = R.uniform(2.75, 3.25)
    gronda = math.ceil((gmax+hp0+hp*(piani-1)+R.uniform(.3, .9))/.9)*.9      # case accostate: gronda in linea oppure un salto netto
    return gmax, piani, hp0, hp, gronda

def ciechi(A, u, nn, me, ap, ostacoli):
    """segna le aperture che darebbero contro un altro muro (vicino in obliquo, torre, passaggio coperto): restano nelle liste per non spostare le estrazioni, ma non si costruiscono"""
    for o in ap:
        m = (o['s0']+o['s1'])/2
        for s, d in ((o['s0'], .5), (m, .85), (o['s1'], .5)):
            p = (A[0]+u[0]*s, A[1]+u[1]*s); l = LineString([(p[0]+nn[0]*.05, p[1]+nn[1]*.05), (p[0]+nn[0]*d, p[1]+nn[1]*d)])
            if any(h > o['y0']+.4 for h in ostacoli(l, me)): o['cieco'] = True; break

def casa(MM, poly, vicini, zona, libero):
    """una casa a schiera su poligono convesso ccw"""
    pg = Polygon(poly); c = np.array(pg.centroid.coords[0])
    if pg.area < 16: return
    gmax, piani, hp0, hp, gronda = quote(poly, zona)
    r = R.random(); nobile = R.random() < (.10 if zona in ('centro', 'porto') else .04) and not (zona == 'borgo' and c[0] > 235)      # al Molo, bottai e marinai: niente palazzi
    if r < .52: mat, col = ('intonaco' if R.random() < .72 else 'intonaco2'), R.choice(INTONACI)
    elif r < .78: mat, col = 'mattone', R.choice(MATTONI)
    else: mat, col = 'muratura', R.choice(PIETRE)
    if nobile: mat, col = R.choice([('mattone', MATTONI[1]), ('strisce', (1, 1, 1)), ('pietra', PIETRE[0])])
    k = R.uniform(.80, 1.06); col = tuple(x*k for x in col)
    mat0, col0 = (('pietra', R.choice(PIETRE)) if (R.random() < .45 or nobile) else (mat, tuple(x*.93 for x in col)))
    rr = pg.minimum_rotated_rectangle.exterior.coords
    e0 = np.subtract(rr[1], rr[0]); e1 = np.subtract(rr[2], rr[1]); asse = e0 if np.hypot(*e0) > np.hypot(*e1) else e1
    R.random(); chiusi = []; fr = None       # colmo parallelo alla strada, come nelle schiere
    for A, B in zip(poly, poly[1:]+poly[:1]):
        L = math.dist(A, B)
        if L < .3: continue
        n = np.array([(B[1]-A[1])/L, -(B[0]-A[0])/L])
        if vicini.tocca(A, B, n, pg) > .5: chiusi.append((A, B))
        else:
            v = L*(3 if libero.contains(Point((A[0]+B[0])/2+n[0], (A[1]+B[1])/2+n[1])) else 1)
            if fr is None or v > fr[0]: fr = (v, np.subtract(B, A))
    if fr is not None and fr[0] > 6: asse = fr[1]
    q_ = np.array([-asse[1], asse[0]])/np.hypot(*asse); pr = [float(np.dot(p, q_)) for p in poly]; largo = max(pr)-min(pr)
    R.uniform(.34, .50); pend = .41; tipo = 'capanna' if largo > 4.2 and R.random() < .82 else 'falda'
    tk = R.uniform(.82, 1.12); h, geo = tetto_falde(MM, poly, asse, gronda, pend, 'tetto', (tk, tk*R.uniform(.97, 1.0), tk*R.uniform(.94, 1.0)), tipo=tipo, sporto=.34, chiusi=chiusi)
    n = len(poly); lati = []
    for i in range(n):
        A, B = poly[i], poly[(i+1) % n]; L = math.dist(A, B)
        if L < .3: continue
        nx, nz = (B[1]-A[1])/L, -(B[0]-A[0])/L; m = ((A[0]+B[0])/2+nx*1.0, (A[1]+B[1])/2+nz*1.0)
        chiuso = vicini(Point(m), pg)
        lati.append((L, A, B, (nx, nz), chiuso, m))
    fronti = [l for l in lati if not l[4]]
    princ = max(fronti, key=lambda l: l[0]*(2 if libero.contains(Point(l[5])) else 1), default=None)
    porticata = princ is not None and (nobile or (zona in ('porto', 'centro') and R.random() < .13)) and princ[0] > 5.5
    tf = 'tondo' if R.random() < .35 else 'retto'
    if nobile: tf = 'tondo'
    interni.inizio(None, princ[1:4] if porticata else None)
    for l in lati:
        L, A, B, nn, chiuso, _ = l; cima = cima_parete(A, B, h, geo) if tipo == 'capanna' else [(0, h(*A)+.06), (L, h(*B)+.06)]
        yb = min(float(T(*A)), float(T(*B)))-1.2; yg = max(float(T(*A)), float(T(*B)), (float(T(*A))+float(T(*B)))/2)
        y1 = gmax+hp0
        if chiuso is not None and chiuso is not False or L < 1.7:
            muro(MM, A, B, yb, [(yb, min(s[1] for s in cima), mat, col, [])], cima, mat, col, nn); continue
        ap0 = []
        strada = libero.contains(Point(l[5]))
        if porticata and l is princ:
            na = max(1, int(L//3.4)); w = min(2.6, L/na-.75); ta = R.choice(['acuto', 'acuto', 'tondo'])
            hh = alt_arco(w, ta); ys = min(gmax+2.0, y1-.5-hh)
            for q in range(na): ap0.append(dict(s0=L*(q+.5)/na-w/2, s1=L*(q+.5)/na+w/2, y0=yb, ys=ys, tipo=ta, prof=R.uniform(1.7, 2.5) if na > 1 else .5, portico=na > 1, fondo='intonaco2' if na > 1 else 'legno', col_fondo=(.50, .43, .36), ao_fondo=.34, mostra='pietra', col_mostra=(.9, .88, .84)))
        elif strada and L > 2.2:
            na = 1 if L < 5.5 else 2 if L < 9 else 3
            for q in range(na):
                porta = q == 0 or R.random() < .6; w = R.uniform(1.05, 1.35) if porta else R.uniform(1.4, 2.2); w = min(w, L/na-.6)
                ta = R.choice(['tondo', 'acuto', 'tondo', 'retto']); hh = alt_arco(w, ta); ys = min(yg+R.uniform(1.9, 2.3), y1-.35-hh); x = L*(q+.5)/na+R.uniform(-.2, .2)
                ap0.append(dict(s0=x-w/2, s1=x+w/2, y0=yb, ys=ys, tipo=ta, **(dict(prof=1.7, bottega=True, fondo='intonaco2', col_fondo=(.46, .38, .30), ao_fondo=.32) if w > 1.38 and R.random() < (.72 if zona in ('porto', 'centro', 'nord') else .4) else dict(prof=.34, fondo='legno', col_fondo=R.choice([(.55,.42,.33),(.45,.38,.32),(.62,.5,.4)]))), mostra='pietra', col_mostra=(.92, .9, .86), n=8))
        u_ = ((B[0]-A[0])/L, (B[1]-A[1])/L); [o.__setitem__('y0', yg) for o in ap0]; ciechi(A, u_, nn, pg, ap0, vicini.ostacoli); [o.__setitem__('y0', yb) for o in ap0]
        if strada: interni.prova(pg, A, B, nn, [o for o in ap0 if not o.get('cieco')], T, zona, y1, vicini)
        f = [(yb, y1, mat0, col0, ap0)]; tutte = []
        nf = max(1, int(round(L/R.uniform(2.5, 3.3)))); y = y1; salta = 0 if strada else .35
        top = min(s[1] for s in cima)
        for p in range(piani-1):
            ap = []; ult = p == piani-2; w0 = R.uniform(.80, 1.02)*(1.0 if not ult else .8); hf = R.uniform(1.35, 1.75)*(.7 if ult else 1)
            if nobile and p == 0: w0, hf = 1.5, 2.1
            for q in range(nf):
                if R.random() < salta+.06: continue
                w = min(w0, L/nf-.5)
                if w < .45: continue
                ap.append(finestra(L*(q+.5)/nf, w, y+(.85 if hf < 2 else .55), hf, tf if not ult else 'retto', nobile and p == 0)); ap[-1]['ricco'] |= nobile; infissi.vetri(ap[-1], R2(L*q+y, A[0]))
            ciechi(A, u_, nn, pg, ap, vicini.ostacoli); f.append((y, min(y+hp, top), mat, col, ap)); y += hp; tutte += [o for o in ap if o['ys']+.3 < top]
            if y >= top-.2: break
        if strada:
            for o in ap0:
                calce=incasso(o,A,u_,L,ap0,y1)
                if calce:
                    # Intonaco continuo sul fronte fotografato, fino al marcapiano.
                    f[0]=(yb,y1,'intonaco',calce,ap0)
        f = [(*z[:4], [o for o in z[4] if not o.get('cieco')]) for z in f]; PARETI.append((A, B, nn, L, [o for z in f for o in z[4]], top)); muro(MM, A, B, yb, f, cima, mat, col, nn); FI = telaio((A[0], 0, A[1]), ((B[0]-A[0])/L, (B[1]-A[1])/L), nn); [infissi.finestra(FI, o, nn) for z in f[1:] for o in z[4]]
        [interni.soglia(MM, FI, o) for o in ap0 if o.get('stanza') and not o.get('cieco')]
        if strada: FRONTI.append((A, B, nn, L, ap0, tutte, y1, min(gronda, top), zona, nobile))
        if nobile or R.random() < .55:     # marcapiano
            F = telaio((A[0], 0, A[1]), (B[0]-A[0], B[1]-A[1]), nn); MM.box('pietra', F, 0, L, y1-.09, y1+.09, -.02, .10, (.95, .93, .88), fondo=True)
    # le estrazioni restano nell'ordine di sempre (la citta' non si rimescola); i pezzi si posano dopo, dove c'e' posto
    com = None
    if R.random() < .78: a = R.uniform(0, math.pi); com = (a, c+np.array([R.uniform(-1, 1), R.uniform(-1, 1)])*largo*.2, R.uniform(1.15, 1.9), R.uniform(.30, .44), R.random())
    alt_ = R.random() < .05 and zona in ('centro', 'porto') and largo > 5
    occ = tetti.accessori(MM, R, poly, c, asse, largo, gronda, pend, h, geo, tipo, zona, mat, col, piani)
    if alt_:      # altana di legno
        F = telaio((c[0], 0, c[1]), asse); y = gronda+pend*largo/2; z = tetti.pianta(F, -2, 2, -1.7, 1.7)
        if not any(z.intersects(o) for o in occ):
            occ.append(z)
            for a in (-1.4, 1.4):
                for b in (-1.1, 1.1): MM.box('legno', F, a-.08, a+.08, y-1.6, y+2.1, b-.08, b+.08, (.6, .5, .42))
            MM.box('tetto', F, -1.8, 1.8, y+2.1, y+2.25, -1.5, 1.5, fondo=True)
    if com:       # comignolo: mai sotto una tettoia, addosso a un abbaino o fuori dal tetto
        a, p, q, w, t = com; r2 = random.Random(int(abs(c[0])*100)*7919+int(abs(c[1])*100)); dentro = Polygon(poly).buffer(-.55)
        for _ in range(40):
            z = Point(*p).buffer(w+.22)
            if dentro.contains(Point(*p)) and not any(z.intersects(o) for o in occ): break
            p = c+np.array([r2.uniform(-1, 1), r2.uniform(-1, 1)])*max(math.dist(c, v) for v in poly)*.85
        else: com = None
    if com:
        y = h(*p); F = telaio((p[0], 0, p[1]), (math.cos(a), math.sin(a))); MM.box(mat if t < .5 else 'intonaco', F, -w, w, y-.6, y+q, -.30, .30, col); MM.box('pietra', F, -w-.05, w+.05, y+q-.10, y+q+.012, -.35, .35, (.85, .82, .76), fondo=True)      # la lastra copre la testa del camino: a filo sfarfallerebbero
        for e in (-1, 1): MM.box('mattone', F, e*(w-.07)-.07, e*(w-.07)+.07, y+q, y+q+.30, -.28, .28, (.9, .82, .75))
        if t < .55: [MM.quad('tetto', F(e*(w+.12), y+q+.28, -.40), F(e*(w+.12), y+q+.28, .40), F(0, y+q+.58, .40), F(0, y+q+.58, -.40)) if e < 0 else MM.quad('tetto', F(e*(w+.12), y+q+.28, .40), F(e*(w+.12), y+q+.28, -.40), F(0, y+q+.58, -.40), F(0, y+q+.58, .40)) for e in (-1, 1)]
        MM.box('tetto', F, -w-.10, w+.10, y+q+.28, y+q+.35, -.38, .38, (.8, .8, .8), fondo=True); CAMINI.append((p[0], y+q+.4, p[1]))

def main():
    def lottizza(isos, vie, piazze, ut):
        """una lista (isolato, [(lotto, zona, orto)])"""
        out = []
        for iso in isos:
            iso = iso.difference(ut)
            ls = []; dividi(iso, vie, ls, R.uniform(58, 100)); q = []
            for l in ls:
                x, y = np.array(l.centroid.coords[0])*2+ORIG
                fronte = l.exterior.distance(vie) < .9 or l.exterior.distance(piazze) < .9
                zona = 'porto' if x > 590 and y > 480 else 'nord' if y < 560 else 'monte' if y > 1130 else 'centro'
                pg = 0.0 if fronte else (.90 if zona != 'porto' else .72)      # cortili e orti dietro le schiere
                if x < 285 and 300 < y < 830: pg = .93
                elif y > 1130 and x < 330: pg = max(pg, .40)
                elif y < 560 and x < 600: pg = max(pg, .30)
                elif y < 330: pg = max(pg, .5)
                q.append((l, zona, R.random() < pg))
            out.append((iso, q))
        return out
    unione = lambda TT: unary_union([Point(M((t[0], t[1]))).buffer(t[2]*.62, cap_style=3) for t in TT])
    MM = Maglia(); prima = lottizza(*isolati(STRADE_V, PIAZZE_V, RISERVATE_V), unione(TORRI_V)); stato = R.getstate()
    isos, vie, piazze = isolati(); torri = [Point(M((t[0], t[1]))).buffer(t[2]*.62, cap_style=3) for t in TORRI]; ut = unary_union(torri); lotti = []; orti = []; tenuti = 0
    for iso in isos:         # gli isolati che le correzioni non toccano tengono le case di prima, gli altri si rilottizzano
        netto = iso.difference(ut); q = next((v for g, v in prima if g.symmetric_difference(netto).area < .5), None)
        if q is None: c = netto.centroid; R.seed(int(abs(c.x)*10)*7919+int(abs(c.y)*10)); q = lottizza([iso], vie, piazze, ut)[0][1]
        else: tenuti += 1
        for l, zona, orto in q: (orti if orto else lotti).append((l, zona))
    R.setstate(stato); print('isolati', len(isos), 'invariati', tenuti)
    # borghi fuori le mura (B6, B11): Borgo Inferiore, Borgo Superiore, Borgo del Molo
    borghi = [([(80,985),(-40,980),(-170,985),(-300,990)], 3.0), ([(-318,994),(-440,1046),(-530,1116)], 3.0), ([(292,250),(240,175),(180,100),(110,20),(40,-60)], 3.0)]
    for l, w in borghi:
        ls = LineString(M(l))
        for lato in (1, -1):
            s = 9.0
            while s < ls.length-6:
                d = R.uniform(5, 8.5); a, b = ls.interpolate(s), ls.interpolate(s+d); s += d+(.02 if R.random() < .72 else R.uniform(3, 10))
                v = np.array([b.x-a.x, b.y-a.y]); v /= np.hypot(*v); q = np.array([-v[1], v[0]])*lato; pr = R.uniform(7.5, 10.5)
                o = np.array([a.x, a.y])+q*w; e = o+v*d
                lotti.append((Polygon([o, e, e+q*pr, o+q*pr]), 'borgo'))
    # Borgo del Molo: due file lunghe ai lati di una via dritta, con un generatore a parte; due vicoli per lato e il posto della cappella nella fila verso il porto
    import chiese_minori as cm; sacri = cm.aree(); (xa, za), (xb, zb), lv = BORGO_MOLO; rb = random.Random(1419); LB = math.hypot(xb-xa, zb-za); ub = np.array([(xb-xa)/LB, (zb-za)/LB]); qb = np.array([-ub[1], ub[0]])
    for lato, vicoli in ((-1, (34., 104.)), (1, (47., 98.))):
        s = 0.
        while s < LB-4.6:
            d = min(rb.uniform(4.4, 5.5), LB-s); v = next((v for v in vicoli if s < v < s+d+1.5), None)
            if v is not None: s = v+rb.uniform(2.4, 3.2); vicoli = tuple(w for w in vicoli if w != v); continue
            pr = rb.uniform(7.4, 9.2); a = np.array([xa, za])+ub*s+qb*lato*lv/2; l = Polygon([a, a+ub*d, a+ub*d+qb*lato*pr, a+qb*lato*pr]); s += d+.02
            if not l.intersects(sacri): lotti.append((l, 'borgo'))
    import roccia
    fisso = roccia.occupato(T, ('cattedrale', 'chiese', 'fortificazioni')); jj, ii = np.nonzero(fisso); edif = STRtree([p for p in (Point(i+T.x0, j+T.z0) for i, j in zip(ii, jj)) if not sacri.buffer(1.5).contains(p)]); buoni = []; via = [0, 0, 0]      # le chiese minori non contano qui: tolgono solo le case che toccano davvero, cosi' le altre restano com'erano
    for l, z in lotti:        # niente case a triangolo o a cuneo, ne' addosso agli edifici maggiori: resta uno slargo o un orto
        p = regolare(semplifica(l))
        if p is None: via[0] += 1; orti.append((l, z)); continue
        if len(edif.query(Polygon(p).buffer(1.3), predicate='intersects')) > 0: via[1] += 1; orti.append((l, z)); continue
        if Polygon(p).intersects(sacri): via[2] += 1; continue
        buoni.append((l, z, p))
    print('lotti scartati: forma', via[0], 'a ridosso di edifici', via[1], 'al posto delle chiese minori', via[2]); resto = lambda o: (lambda g: g if g.buffer(-.4).area > 1 else o.centroid.buffer(.7))(max(getattr(d := o.difference(sacri), 'geoms', [d]), key=lambda k: k.area)); orti = [(resto(o) if o.intersects(sacri) else o, z) for o, z in orti]; lotti = [b[:2] for b in buoni]
    polys = [b[2] for b in buoni]; geo = [Polygon(p) for p in polys]; tree = STRtree(geo+torri)
    tutti = geo+torri; libero = unary_union([vie, piazze]).buffer(.6)
    def vicini(pt, me):
        for i in tree.query(pt):
            if tutti[i] is not me and tutti[i].contains(pt) and not tutti[i].equals(me): return True
        return False
    def tocca(A, B, n, me):
        """metri del lato A-B a contatto con un vicino"""
        A, B = np.array(A), np.array(B); s = LineString([A+n*.25, B+n*.25]); return sum(s.intersection(tutti[i]).length for i in tree.query(s) if not tutti[i].equals(me))
    vicini.tocca = tocca
    seme = lambda p: R.seed(int(abs(p[0][0])*1000)*31+int(abs(p[0][1])*1000)); import voltoni; vlt = voltoni.impronte(T); alte = []
    for (l, zona), p in zip(lotti, polys): seme(p); alte.append(quote(p, zona)[4])
    sol = tutti+[v[0] for v in vlt]; alte += [999.]*len(torri)+[v[2] for v in vlt]; tsol = STRtree(sol)
    vicini.ostacoli = lambda l, me: [alte[i] for i in tsol.query(l, predicate='intersects') if not sol[i].equals(me)]
    for (l, zona), p in zip(lotti, polys): seme(p); casa(MM, p, vicini, zona, libero if zona != 'borgo' else Polygon([(-9e3,-9e3),(9e3,-9e3),(9e3,9e3),(-9e3,9e3)]))
    voltoni.costruisci(MM, T)
    for x, y, lato, alt, fonte in TORRI:
        p = M((x, y)); r2 = random.Random(int(x*y)); br = fonte == 'Torre del Brandale'
        mat = 'mattone' if r2.random() < .7 else 'pietra'; k = r2.uniform(.85, 1.05); zo = r2.uniform(.2, .5)
        if br: continue                                   # modellata in brandale.py
        if fonte == 'Torre Riario': mat = 'pietra'        # come oggi: tutta in conci di pietra
        if fonte == 'Torre Corsi minore': mat = 'pietra'      # le due davanti al Brandale, come nelle foto di oggi: una tutta di pietra, l'altra di mattone su base di pietra
        if fonte == 'Torre Corsi': mat, zo = 'mattone', .5   # come oggi: meta' pietra e meta' mattone
        torre_quadra(MM, T, p[0], p[1], lato, alt, r2, mat, (k, k*.96, k*.92), ang=r2.uniform(-.25, .1), zoccolo=zo, ghib=False)
    ar = strade.Arredo(MM, T); ar.pareti = PARETI; ar.voltoni = vlt; ar.edif = edif; ar.arreda(FRONTI, tutti, tree, [poligono(p) for p in PIAZZE]); np.array([c for c in CAMINI if R.random() < .15], np.float32).tofile(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'data', 'fumi.bin'))
    infissi.salva(); interni.salva(); MM.salva('citta')
    import maglia as _mg; json.dump(dict(aperti=[[round(float(v), 2) for v in a] for a in _mg.APERTI], terrazzi=[[round(float(v), 3) for v in a] for a in tetti.TERRAZZI], vasi=tetti.VASI), open(os.path.join(TMP, 'aperture.json'), 'w')); print('pergole sui tetti', len(tetti.TERRAZZI))
    json.dump(dict(case=[[list(q) for q in p] for p in polys], n=len(polys)), open(os.path.join(TMP, 'case.json'), 'w'))
    # maschera dei suoli: R lastricato, G orto/giardino, B terra battuta
    x0, z0, r, N = -260., -780., .45, 2048
    im = np.zeros((N, N, 3), np.uint8)
    def riempi(g, ch, v=255):
        for q in (g.geoms if hasattr(g, 'geoms') else [g]):
            if q.geom_type != 'Polygon': continue
            e = (np.array(q.exterior.coords)-[x0, z0])/r; t = im[..., ch].copy(); cv2.fillPoly(t, [np.round(e*8).astype(np.int32)], v, cv2.LINE_AA, 3)
            for hol in q.interiors: cv2.fillPoly(t, [np.round((np.array(hol.coords)-[x0, z0])/r*8).astype(np.int32)], 0, cv2.LINE_AA, 3)
            im[..., ch] = np.maximum(im[..., ch], t)
    riempi(cinta(), 2, 200)
    for o, z in orti: riempi(o.buffer(-.3), 1)
    riempi(unary_union([vie, piazze]), 0)
    calata = [(706,700),(704,760),(713,860),(757,942),(816,1038),(836,1012),(1012,992),(896,674),(898,652),(1006,586),(1016,602),(916,660),(916,672),(1035,990),(1200,1006),(1406,1018),(1418,1036),(1400,1052),(1240,1080),(1100,1030),(830,1045),(745,945),(690,860),(690,700),(740,575),(830,470),(862,440),(890,460),(792,580),(884,534),(890,548),(802,600),(768,640),(750,700),(747,780),(757,860),(792,945),(832,1012),(816,1038),(757,942),(713,860),(704,760)]
    for l, w in (([(832,1012),(792,945),(757,860),(747,780),(750,700),(768,640),(802,600),(870,470)], 24), ([(1012,992),(906,670),(1010,594)], 14), ([(836,1022),(1035,999),(1200,1014),(1410,1032)], 24)):
        riempi(LineString(M(l)).buffer(w/2), 0)
    for l, w in borghi: riempi(LineString(M(l)).buffer(w), 2, 255)
    riempi(LineString(BORGO_MOLO[:2]).buffer(BORGO_MOLO[2]/2+1), 2, 255); [riempi(q, 2, 255) for q in cm.sagrati()]
    import arsenale as ars        # viali e piazzali battuti nell'arsenale
    for l, w in (([(26, -6), (26, 48)], 9), ([(129, 69), (108, 64), (60, 55), (24, 52)], 4.5), ([(34, 57), (120, 57)], 2.6), ([(24, 52), (18, 72)], 5), ([(66, 66), (66, 56)], 4), ([(46, 6), (64, 52)], 14), ([(28, 28), (40, 30)], 10)): riempi(LineString([ars.xz(*q) for q in l]).buffer(w/2), 2, 255)
    im[..., 0] = np.maximum(im[..., 0], 0); import costa; costa.suoli(im, x0, z0, r)      # calata in terra battuta con lastre al ciglio, strade a levante
    cv2.imwrite(os.path.join(TMP, 'suoli.png'), im[..., ::-1])
    json.dump(dict(orti=[[list(c) for c in o.exterior.coords] for o, z in orti if o.geom_type == 'Polygon']), open(os.path.join(TMP, 'orti.json'), 'w'))
    print('case', len(polys), 'orti', len(orti), 'torri', len(TORRI))

if __name__ == '__main__': main()
