"""Torri quadrate: base di pietra ammorsata nel mattone, cantonali, marcapiani, buche pontaie, feritoie con stipiti, cella aperta con bifore,
corona su mensole e archetti, merli disuguali e consumati. Forme per analogia con le torri liguri medievali (ipotesi)."""
import math, random
import numpy as np
from maglia import muro, telaio
from rifiniture import parete, capochiave
PIE, LEG = (.92, .89, .84), (.62, .5, .4)

def blocco(m, mat, O, ex, ey, ez, col=PIE, dietro=False):
    """concio appoggiato al muro: ex lungo il muro, ey in fuori, ez in alto; senza la faccia nascosta contro il muro"""
    O, ex, ey, ez = (np.asarray(v, float) for v in (O, ex, ey, ez)); c = O+(ex+ey+ez)/2; F = [(O+ey, ex, ez), (O, ex, ey), (O+ez, ex, ey), (O, ey, ez), (O+ex, ey, ez)]
    if mat == 'buio': F = F[:1]
    if dietro: F.append((O, ex, ez))
    for o, a, b in F:
        q = [o, o+a, o+a+b, o+b]; n = np.cross(a, b); m.quad(mat, *[tuple(v) for v in (q if n@(o+(a+b)/2-c) > 0 else q[::-1])], col)

def _sc(c, k): return tuple(v*k for v in c)

def _ghiera(m, q, u, N, s, w, ys, mat, col, g, alt=.26, K=None):
    """arco di cunei a filo sporgente"""
    r0 = w/2+.005; K = K or max(7, int(w*9)) | 1
    for i in range(K):
        a, b = math.pi*i/K+.01, math.pi*(i+1)/K-.01; r1 = r0+alt*g.uniform(.92, 1.08); d = g.uniform(.03, .05); c = _sc(col, g.uniform(.78, 1.04)); pt = lambda t, r, e: tuple(q(s-r*math.cos(t), ys+r*math.sin(t), e))
        f = [pt(a, r0, d), pt(b, r0, d), pt(b, r1, d), pt(a, r1, d)]; v = np.cross(np.subtract(f[1], f[0]), np.subtract(f[2], f[0])); m.quad(mat, *(f if v@N > 0 else f[::-1]), c)
        for (t0, z0), (t1, z1) in (((a, r1), (b, r1)), ((b, r0), (a, r0))): m.quad(mat, pt(t0, z0, -.02), pt(t1, z1, -.02), pt(t1, z1, d), pt(t0, z0, d), c)

def _filare(m, q, u, N, a, b, y, h, sp, mat, col, g, lung=(.6, 1.3)):
    """cornice di pezzi disuguali"""
    x = a
    while x < b-.03:
        w = min(g.uniform(*lung), b-x); w = b-x if b-x-w < .25 else w
        blocco(m, mat, q(x+.004, y+g.uniform(-.008, .008), -.03), u*(w-.008), N*(sp+.03+g.uniform(-.015, .01)), (0, h, 0), _sc(col, g.uniform(.8, 1.05))); x += w

def corona_gotica(M, pts, y0, y1, sp, mat, col, g, ordini=2):
    """ordini di archetti acuti sovrapposti, uno piu' in fuori dell'altro, come sulla Torretta: girano su quattro lati e portano il coronamento. pts = angoli (x, z) del corpo sotto"""
    c = np.mean(pts, 0); ho = (y1-y0)/ordini
    def Q(p, N, cc, ao=-1.0): v = np.cross(p[1]-p[0], p[2]-p[0]); M.quad(mat, *map(tuple, p if v@N > 0 else p[::-1]), cc, ao)
    for i in range(4):
        A, B = np.array([pts[i][0], 0, pts[i][1]], float), np.array([pts[(i+1) % 4][0], 0, pts[(i+1) % 4][1]], float); u = (B-A)/np.linalg.norm(B-A); N = np.array([-u[2], 0, u[0]]); N = N if N@((A+B)/2-[c[0], 0, c[1]]) > 0 else -N; k = max(5, round(np.linalg.norm(B-A)/.72))
        for t in range(ordini):
            o = sp*(t+1); P0 = A-u*o+N*o; L = np.linalg.norm(B-A)+2*o; w = L/k; m = .11; r = w-2*m; b0, b1 = y0+ho*t, y0+ho*(t+1); hi = b0+.16; p = lambda x, y, e=0.: P0+u*x+N*e+np.array([0, y, 0])
            for j in range(k):
                x = j*w; cc = _sc(col, g.uniform(.84, 1.04)); pf = [(0, b0), (m, b0), (m, hi)]+[(m+r*f, hi+(ho-.26)*math.sin(math.pi/2*min(1, 2*min(f, 1-f)))**.8) for f in (.14, .3, .5, .7, .86)]+[(w-m, hi), (w-m, b0), (w, b0)]
                for (xa, ya), (xb, yb) in zip(pf, pf[1:]):
                    if xb-xa > 1e-4: Q([p(x+xa, ya), p(x+xb, yb), p(x+xb, b1), p(x+xa, b1)], N, cc)
                    d = p(x+xb, yb)-p(x+xa, ya); nn = np.cross(d, N); Q([p(x+xa, ya), p(x+xb, yb), p(x+xb, yb, -sp), p(x+xa, ya, -sp)], nn if nn[1] <= 0 and abs(nn[1]) > 1e-6 else (u if xa < w/2 else -u), _sc(cc, .75), .55)

def torre_quadra(M, T, cx, cz, lato, alt, rng, mat='mattone', col=(1, 1, 1), base='pietra', col_base=(.9, .88, .84), ang=0.0, tetto=None, ghib=False, zoccolo=0.35, celle=True, y0=None, gotica=False):
    ca, sa = math.cos(ang), math.sin(ang); s = lato/2; g = random.Random(int(abs(cx*131+cz*17)*10)); P2 = lambda a, b: (cx+ca*a-sa*b, cz+sa*a+ca*b)
    pts = [P2(a, b) for a, b in ((-s, -s), (s, -s), (s, s), (-s, s))]; gr = min(float(T(*p)) for p in pts) if y0 is None else y0
    yb, yz, yt = gr-1.5, gr+alt*zoccolo, gr+alt; piani = max(1, int((yt-yz)//5.5)); hp = (yt-yz)/piani; sp = .62; bif = celle and g.random() < .55; due = celle and alt > 40 and piani > 2; csto = PIE if base == 'pietra' else col_base; toni = [g.uniform(.93, 1.05) for _ in range(piani)]
    cella = lambda p: celle and (p == piani-1 or due and p == piani-2)
    def luci(y):
        if bif: w = lato*.40; return [dict(s0=lato/2-w/2, s1=lato/2+w/2, y0=y+hp*.22, ys=y+hp*.22+min(hp*.38, 2.6), tipo='tondo', n=14)]
        w = lato*.23; return [dict(s0=lato*k-w/2, s1=lato*k+w/2, y0=y+hp*.22, ys=y+hp*.22+min(hp*.40, 2.6), tipo='tondo', n=12) for k in (.315, .685)]
    for i in range(4):
        A, B = pts[i], pts[(i+1) % 4]; n = np.array([(A[0]+B[0])/2-cx, (A[1]+B[1])/2-cz]); n = n/np.hypot(*n); n = (float(n[0]), float(n[1])); L, q = parete(A, B, n); u = q(1, 0, 0)-q(0, 0, 0); N = q(0, 0, 1)-q(0, 0, 0); fori = []
        f = [(yb, yz, base, col_base, [])]; y = yz
        for p in range(piani):
            ap = []; ct = _sc(col, toni[p])
            if cella(p):
                for o in luci(y): ap.append(dict(o, prof=sp, bifora=bif, mostra=mat, col_mostra=_sc(ct, .9)))
            elif rng.random() < .62:
                c = lato*g.uniform(.34, .66); h0 = y+hp*g.uniform(.30, .48); w = g.choice((.30, .5, .56)); ap.append(dict(s0=c-w/2, s1=c+w/2, y0=h0, ys=h0+g.uniform(.9, 1.25), tipo='tondo', prof=.5, fondo='buio', n=5, mostra=base, col_mostra=csto))
            for o in ap:
                c, w = (o['s0']+o['s1'])/2, o['s1']-o['s0']; fori.append((o['s0']-.35, o['s1']+.35, o['y0']-.35, o['ys']+w/2+.4)); gr_ = w > .8
                _ghiera(M, q, u, N, c, w, o['ys'], mat if gr_ and mat == 'mattone' else base, _sc(col, .82) if gr_ and mat == 'mattone' else csto, g, .30 if gr_ else .2)
                blocco(M, base, q(o['s0']-.16, o['y0']-.15, -.04), u*(w+.32), N*.17, (0, .15, 0), _sc(csto, g.uniform(.85, 1)))
                if not gr_:                       # stipiti di pietra della feritoia
                    yy = o['y0']
                    while yy < o['ys']-.05:
                        h = min(g.uniform(.28, .4), o['ys']-yy)
                        for e in (-1, 1): l = g.choice((.16, .28)); blocco(M, base, q(c-w/2-l if e < 0 else c+w/2, yy+.004, -.02), u*l, N*g.uniform(.035, .055), (0, h-.008, 0), _sc(csto, g.uniform(.82, 1.04)))
                        yy += h
            f.append((y, y+hp, mat, ct, ap)); y += hp
        muro(M, A, B, yb, f, [], mat, col, n)
        # interno della cella: dalle bifore si vede dall'altra parte
        for p in range(piani):
            if not cella(p): continue
            y = yz+p*hp; I = lambda z: (z[0]+(cx-z[0])*2*sp/lato, z[1]+(cz-z[1])*2*sp/lato); ap = [dict(o, s0=o['s0']-sp, s1=o['s1']-sp, prof=.02, soglia=False) for o in luci(y)]
            muro(M, I(A), I(B), y, [(y+.4, y+hp-.5, mat, _sc(col, .7), ap)], [], mat, col, (-n[0], -n[1]), ao=.45)
        # marcapiani e passaggio pietra-mattone con ammorsature
        for p in range(1, piani):
            if cella(p) or g.random() < .75: _filare(M, q, u, N, -.07, L+.07, yz+p*hp-.09, .17, .07, base, csto, g)
        if mat != base:
            x = 0.
            while x < L-.1:
                w = min(g.uniform(.35, .85), L-x)
                if g.random() < .6: blocco(M, base, q(x, yz-.02, -.02), u*w, N*g.uniform(.03, .045), (0, g.choice((.16, .30, .30, .44)), 0), _sc(csto, g.uniform(.8, 1.02)))
                x += w
        # conci sporgenti nella base, buche pontaie allineate, capichiave
        for _ in range(int(L*(yz-gr)*.16)):
            x, w = g.uniform(.6, L-1.2), g.uniform(.35, .7); blocco(M, base, q(x, g.uniform(gr+.3, max(gr+.4, yz-.6)), -.02), u*w, N*g.uniform(.035, .06), (0, g.uniform(.22, .32), 0), _sc(csto, g.uniform(.78, 1.05)))
        y = gr+2.6+g.uniform(0, .6); file = [L*k for k in ((.2, .5, .8) if lato > 5.8 else (.24, .76))]
        while y < yt-1.4:
            for x in file:
                x += g.gauss(0, .05); r = g.uniform(.06, .08)
                if g.random() > .15 and not any(a < x < b and c < y < d for a, b, c, d in fori): blocco(M, 'buio', q(x-r, y-r, -.02), u*2*r, N*.026, (0, 2*r, 0), (1, 1, 1)); blocco(M, base, q(x-r-.05, y+r, -.02), u*(2*r+.1), N*.045, (0, .06, 0), _sc(csto, .85))
            y += g.uniform(1.75, 2.0)
        if g.random() < .5 and piani > 1: x, y = L*g.uniform(.3, .7), yz+hp*g.randint(1, piani-1)-.5; any(a < x < b and c < y < d for a, b, c, d in fori) or capochiave(M, A, B, n, x, y, g.randint(0, 999))
        # corona: mensole a due sbalzi, archetti, parapetto
        k = 0 if gotica else max(4, round(L/.86)); w = L/max(1, k); ag = .36; ya = yt-.30; r = w/2-.11
        for j in range(k and k+1):
            x = j*w; c = _sc(csto, g.uniform(.8, 1.04))
            blocco(M, base, q(x-.11, yt-1.06, -.03), u*.22, N*.17, (0, .24, 0), c); blocco(M, base, q(x-.12, yt-.83, -.03), u*.24, N*(ag-.02), (0, .24, 0), c)
        for j in range(k):
            a = j*w; yi = yt-.60; xs = [a, a+.11]+[a+w/2-r*math.cos(math.pi*e/6) for e in range(1, 6)]+[a+w-.11, a+w]; yy = [yi, yi]+[yi+r*.8*math.sin(math.pi*e/6) for e in range(1, 6)]+[yi, yi]; c = _sc(col, g.uniform(.86, 1.0))
            for (x0, h0), (x1, h1) in zip(zip(xs, yy), zip(xs[1:], yy[1:])):
                fr = [q(x0, h0, ag), q(x1, h1, ag), q(x1, ya+.02, ag), q(x0, ya+.02, ag)]; v = np.cross(fr[1]-fr[0], fr[2]-fr[0]); M.quad(mat, *map(tuple, fr if v@N > 0 else fr[::-1]), c)
                sb = [q(x0, h0, 0), q(x1, h1, 0), q(x1, h1, ag), q(x0, h0, ag)]; v = np.cross(sb[1]-sb[0], sb[2]-sb[0]); M.quad(mat, *map(tuple, sb if v[1] < 0 else sb[::-1]), _sc(c, .75), .5)
        F = telaio((A[0], 0, A[1]), (B[0]-A[0], B[1]-A[1]), n); M.box(mat, F, -.36, L+.36, ya, yt+.62, -.10, .36, col, fondo=True); _filare(M, q, u, N, -.41, L+.41, yt-.28, .13, .41, base, csto, g)
        if tetto is None:        # merli: larghezze e altezze un po' diverse, copertina di pietra, qualcuno mozzato
            H = L+.72; km = max(3, round((H+.8)/(1.05+.8))); wm = 1.05; ps = (H-wm)/(km-1); ym = yt+.62
            for j in range(km):
                an = j in (0, km-1); a = -.36+j*ps; w_ = wm if an else wm*g.uniform(.9, 1.05); h = 1.28 if an else 1.28+g.uniform(-.07, .06); rotto = not an and g.random() < .14; h = h*g.uniform(.35, .7) if rotto else h; c = _sc(col, g.uniform(.88, 1.04)); c = _sc(col, .96) if an else c      # il merlo d'angolo lo disegnano due lati: con due tinte sfarfalla
                M.box(mat, F, a, a+w_, ym, ym+h, -.10, .36, c)
                if rotto:
                    for e in range(3): z = w_*g.uniform(.2, .36); blocco(M, mat, q(a+e*w_/3, ym+h, -.08), u*z, N*.4, (0, g.uniform(.06, .26), 0), c, True)
                elif not an or i % 2 == (j > 0): blocco(M, base, q(a-.05, ym+h, -.15), u*(w_+.1), N*.56, (0, .09, 0), _sc(csto, g.uniform(.82, 1.02)), True)
                if ghib and not rotto: M.box(mat, F, a, a+w_*.3, ym+h, ym+h+.45, -.10, .36, c); M.box(mat, F, a+w_*.7, a+w_, ym+h, ym+h+.45, -.10, .36, c)
            for j in range(km-1):
                if g.random() < .85: blocco(M, base, q(-.36+j*ps+wm+.02, ym, -.13), u*(ps-wm-.04), N*.52, (0, .06, 0), _sc(csto, g.uniform(.8, 1)), True)
    if gotica: corona_gotica(M, pts, yt-1.36, yt-.28, .175, mat, col, g)
    # cantonali: conci alternati di testa e di taglio; nel mattone si diradano salendo
    for i in range(4):
        c = np.array([pts[i][0], 0, pts[i][1]]); a, b = (np.array([pts[(i+e) % 4][0]-pts[i][0], 0, pts[(i+e) % 4][1]-pts[i][1]])/lato for e in (1, -1)); y = gr-.4; j = i
        while y < yt-1.15:
            h = g.uniform(.34, .46); t = (y-yz)/max(1, yt-yz); d = .82 if t < 0 or mat != 'mattone' else .85-.75*t
            if g.random() < d: l0, l1 = (g.uniform(.6, .85), g.uniform(.3, .42))[::1 if j % 2 else -1]; o = g.uniform(.022, .045); blocco(M, base, c-(a+b)*o+np.array([0, y, 0]), a*(l0+o), b*(l1+o), (0, h-.012, 0), _sc(csto, g.uniform(.78, 1.06)), True)
            y += h; j += 1
    for p in range(piani):
        if cella(p):            # solaio e travi della cella
            y = yz+p*hp; e = s-sp+.02; Z = [P2(a, b) for a, b in ((-e, -e), (e, -e), (e, e), (-e, e))]
            M.quad('legno', *[(z[0], y+.45, z[1]) for z in Z[::-1]], LEG, .5); M.quad('legno', *[(z[0], y+hp-.55, z[1]) for z in Z], _sc(LEG, .7), .35); O = P2(0, 0); F = telaio((O[0], 0, O[1]), (ca, sa))
            for k in (-.55, 0, .55): M.box('legno', F, -e, e, y+hp-.8, y+hp-.56, k*e*1.2-.1, k*e*1.2+.1, LEG)
    if tetto is None:
        O = P2(0, 0); F = telaio((O[0], 0, O[1]), (ca, sa)); M.quad('selciato', *[(p[0], yt+.1, p[1]) for p in (pts if False else pts[::-1])], (.7, .68, .65)); k = g.random()
        if k < .30 and celle and alt < 45:        # copertura bassa d'ardesia dentro i merli
            e = s-.45; hq = yt+1.55; q4 = [P2(a, b) for a, b in ((-e, -e), (e, -e), (e, e), (-e, e))]
            for a in (-1, 1):
                for b in (-1, 1): M.box('legno', F, a*(e-.25)-.09, a*(e-.25)+.09, yt+.1, hq+.05, b*(e-.25)-.09, b*(e-.25)+.09, LEG)
            for i in range(4): j = (i+1) % 4; t = [(q4[j][0], hq, q4[j][1]), (q4[i][0], hq, q4[i][1]), (O[0], hq+lato*.34, O[1])]; M.tri('tetto', *t); M.tri('legno', t[1], t[0], (t[2][0], t[2][1]-.05, t[2][2]), _sc(LEG, .6))
        elif k < .75: a, b = g.uniform(-.25, .25)*lato, g.uniform(-.25, .25)*lato; M.box('muratura', F, a-.65, a+.65, yt+.1, yt+1.15, b-.55, b+.55, col_base); M.box('legno', F, a-.72, a+.72, yt+1.15, yt+1.24, b-.62, b+.62, LEG)      # botola
    else:
        e = s+.62; Z = [P2(a, b) for a, b in ((-e, -e), (e, -e), (e, e), (-e, e))]
        for i in range(4): j = (i+1) % 4; M.tri('tetto', (Z[j][0], yt+.62, Z[j][1]), (Z[i][0], yt+.62, Z[i][1]), (cx, yt+.62+tetto, cz))
    M.coperture.append((pts, yt)); return gr, yt

def torre_quarda(M, T, cx, cz, lato, alt, ang=0.0):
    """Torre della Quarda, la Torretta di oggi. Dal vero: circa 6 m di lato e 23 di altezza, scarpa su tre lati, a due terzi una cornice di tre ordini di archetti acuti che manca sul lato d'ingresso, un tempo aperto e coperto a botte.
    Mattone a vista come nell'acquerello del 19 marzo 1860 (Wikimedia Commons, DV307 n. 84). Orologio, stemma dipinto ed edicola sono del Sei-Settecento: qui non ci sono. Merli e feritoie: ipotesi. Rende la quota del terreno e quella della cima."""
    ca, sa = math.cos(ang), math.sin(ang); s = lato/2; g = random.Random(1392); mat, col, base = 'mattone', (1.0, .95, .90), 'pietra'
    W = lambda a, y, b: np.array([cx+ca*a-sa*b, y, cz+sa*a+ca*b]); D = lambda a, b: np.array([ca*a-sa*b, 0, sa*a+ca*b]); ang4 = lambda o: [(-s, -s-o), (s+o, -s-o), (s+o, s+o), (-s, s+o)]; NN = [D(0, -1), D(1, 0), D(0, 1), D(-1, 0)]
    gr = min(float(T(*W(a, 0, b)[::2])) for a, b in ang4(0)); gr = max(gr, 1.9); yb, ys, yc, yt = -4.5, gr+4.6, gr+alt*.61, gr+alt-1.35; ORD, SP, HO = 3, .17, .66; o3 = ORD*SP; yu = yc+ORD*HO
    def Q(m, pts, N, c, ao=-1.0):
        v = np.cross(pts[1]-pts[0], pts[2]-pts[0]); p = pts if v@N > 0 else pts[::-1]; (M.quad if len(p) == 4 else M.tri)(m, *map(tuple, p), c, ao)
    lista = lambda i, o0, y0, o1, y1: [W(ang4(o0)[i][0], y0, ang4(o0)[i][1]), W(ang4(o0)[(i+1) % 4][0], y0, ang4(o0)[(i+1) % 4][1]), W(ang4(o1)[(i+1) % 4][0], y1, ang4(o1)[(i+1) % 4][1]), W(ang4(o1)[i][0], y1, ang4(o1)[i][1])]
    # scarpa di pietra fino al cordone, poi il fusto di mattone
    for i in range(3): Q(base, lista(i, .95*(ys-yb)/6.1, yb, 0, ys), NN[i]+np.array([0, .16, 0]), PIE)
    for b in (-1, 1): Q(base, [W(-s, yb, b*s), W(-s, yb, b*(s+.95*(ys-yb)/6.1)), W(-s, ys, b*s)], NN[3], PIE)
    for i in range(3):
        A, B = (W(ang4(0)[k][0], 0, ang4(0)[k][1]) for k in (i, i+1)); n = (float(NN[i][0]), float(NN[i][2])); L, q = parete(tuple(A[::2]), tuple(B[::2]), n); u, N = q(1, 0, 0)-q(0, 0, 0), q(0, 0, 1)-q(0, 0, 0)
        ap = [dict(s0=L*k-.17, s1=L*k+.17, y0=gr+h, ys=gr+h+1.15, tipo='tondo', prof=.6, fondo='buio', n=5, mostra=base, col_mostra=PIE) for k, h in (((.5, 9.6),) if i == 1 else ((.36, 7.9),))]
        muro(M, tuple(A[::2]), tuple(B[::2]), ys, [(ys, yc, mat, col, ap)], [], mat, col, n); _filare(M, q, u, N, -.05, L+.05, ys-.10, .20, .06, base, PIE, g)
        for o in ap: _ghiera(M, q, u, N, (o['s0']+o['s1'])/2, .34, o['ys'], base, PIE, g, .2); blocco(M, base, q(o['s0']-.14, o['y0']-.15, -.04), u*.62, N*.15, (0, .15, 0), PIE)
        for y in np.arange(ys+1.5, yc-.6, 2.05):              # buche pontaie
            for k in (.18, .5, .82):
                x = L*k+g.gauss(0, .05); r = g.uniform(.055, .075)
                if all(abs(x-(o['s0']+o['s1'])/2) > .5 or not o['y0']-.4 < y < o['ys']+.6 for o in ap): blocco(M, 'buio', q(x-r, y-r, -.02), u*2*r, N*.026, (0, 2*r, 0), (1, 1, 1))
    # lato verso la citta': gola aperta, volta a botte
    A, B = W(-s, 0, s), W(-s, 0, -s); n = (float(NN[3][0]), float(NN[3][2])); L, q = parete(tuple(A[::2]), tuple(B[::2]), n); u, N = q(1, 0, 0)-q(0, 0, 0), q(0, 0, 1)-q(0, 0, 0); wg = L-2.3
    muro(M, tuple(A[::2]), tuple(B[::2]), yb, [(yb, gr+.05, base, PIE, []), (gr+.05, yc, mat, col, [dict(s0=1.15, s1=L-1.15, y0=gr+.05, ys=gr+7.4, tipo='tondo', n=22, prof=L-1.5, fondo=mat, col_fondo=_sc(col, .82), ao_fondo=.5, mostra=mat, col_mostra=_sc(col, .92), ao_mostra=.7)])], [], mat, col, n)
    _ghiera(M, q, u, N, L/2, wg, gr+7.4, mat, _sc(col, .86), g, .42, 41); [blocco(M, base, q(L/2-wg/2-.30 if e < 0 else L/2+wg/2-.05, gr+7.18, -.03), u*.35, N*.12, (0, .22, 0), PIE) for e in (-1, 1)]
    # tre ordini di archetti acuti, uno piu' in fuori dell'altro; sul lato della gola il muro sale dritto
    for t in range(ORD):
        a0, a1, y0, y1 = SP*t, SP*(t+1), yc+HO*t, yc+HO*(t+1); Q(mat, lista(3, a1, y0, a1, y1), NN[3], col)
        for i in range(3):
            E0, E1 = ang4(a1)[i], ang4(a1)[i+1]; P0, P1 = W(E0[0], 0, E0[1]), W(E1[0], 0, E1[1]); L = np.linalg.norm(P1-P0); u = (P1-P0)/L; N = NN[i]; k = round((lato+.2)/.62); w = L/k; m = .085; p = lambda x, y, e=0.: P0+u*x+N*e+np.array([0, y, 0])
            Q('intonaco2', lista(i, a0, y0, a0, y1), N, (.93, .88, .80), .75)      # fondo chiaro fra gli archetti, come si vede oggi
            for j in range(k):
                x = j*w; r = w-2*m; c = _sc(col, g.uniform(.84, 1.05)); hi = y0+.20; pf = [(0, y0), (m, y0), (m, hi)]+[(m+r*f, hi+(HO-.20-.12)*math.sin(math.pi/2*min(1, 2*min(f, 1-f)))**.8) for f in (.12, .27, .5, .73, .88)]+[(w-m, hi), (w-m, y0), (w, y0)]
                for (xa, ya), (xb, yb_) in zip(pf, pf[1:]):
                    if xb-xa > 1e-4: Q(mat, [p(x+xa, ya), p(x+xb, yb_), p(x+xb, y1), p(x+xa, y1)], N, c)
                    d = p(x+xb, yb_)-p(x+xa, ya); nn = np.cross(d, N); Q(mat, [p(x+xa, ya), p(x+xb, yb_), p(x+xb, yb_, -SP), p(x+xa, ya, -SP)], nn if nn[1] <= 0 and abs(nn[1]) > 1e-6 else (u if xa < w/2 else -u), _sc(c, .75), .55)
    # corpo alto, piu' largo del fusto: parapetto, merli, copertine
    for i in range(4):
        e0, e1 = ang4(o3)[i], ang4(o3)[(i+1) % 4]; A, B = W(e0[0], 0, e0[1]), W(e1[0], 0, e1[1]); n = (float(NN[i][0]), float(NN[i][2])); L, q = parete(tuple(A[::2]), tuple(B[::2]), n); u, N = q(1, 0, 0)-q(0, 0, 0), q(0, 0, 1)-q(0, 0, 0)
        ap = [dict(s0=L*k-.3, s1=L*k+.3, y0=yu+1.5, ys=yu+2.5, tipo='tondo', prof=.6, fondo='buio', n=7, mostra=mat, col_mostra=_sc(col, .85)) for k in ((.3, .7) if i == 1 else (.5,))]
        muro(M, tuple(A[::2]), tuple(B[::2]), yu, [(yu, yt, mat, _sc(col, 1.02), ap)], [], mat, col, n); _filare(M, q, u, N, -.05, L+.05, yu-.02, .13, .06, mat, _sc(col, .9), g, (.24, .3)); _filare(M, q, u, N, -.05, L+.05, yt-1.05, .12, .06, base, PIE, g)
        for o in ap: _ghiera(M, q, u, N, (o['s0']+o['s1'])/2, .6, o['ys'], mat, _sc(col, .82), g, .24)
        F = telaio((A[0], 0, A[2]), (B[0]-A[0], B[2]-A[2]), n); km = 4; wm = 1.02; ps = (L-wm)/(km-1); Q(mat, [q(0, yt-.95, -.46), q(L, yt-.95, -.46), q(L, yt, -.46), q(0, yt, -.46)], -N, _sc(col, .85))
        Q(base, [q(0, yt, 0), q(L, yt, 0), q(L, yt, -.46), q(0, yt, -.46)], np.array([0, 1., 0]), PIE)
        for j in range(km):
            an = j in (0, km-1); w_ = wm if an else wm*g.uniform(.93, 1.04); h = 1.3 if an else 1.3+g.uniform(-.09, .05); c = _sc(col, .96) if an else _sc(col, g.uniform(.88, 1.04)); M.box(mat, F, j*ps, j*ps+w_, yt, yt+h, -.46, 0, c)
            if not an or i % 2 == (j > 0): blocco(M, base, q(j*ps-.05, yt+h, -.51), u*(w_+.1), N*.56, (0, .09, 0), _sc(PIE, g.uniform(.85, 1.02)), True)
    Z = [W(a, yt-.95, b) for a, b in ang4(o3)]; Q('selciato', Z, np.array([0, 1., 0]), (.7, .68, .65))
    # corpo superiore, piu' stretto, merlato e senza guglia: cosi' la tarsia di Giuliano della Serra, 1504, che da' anche la proporzione (alto circa .65 del corpo sotto); la guglia di Lamberti e' un'aggiunta del Seicento. Abate dice la torre abbassata il 30 giugno 1527. Misure e finestre: ipotesi
    pv = yt-.95; _, y2 = torre_quadra(M, T, cx, cz, 4.1, 14, random.Random(1527), mat, col, base, PIE, ang=ang, zoccolo=.05, y0=pv, gotica=True)
    M.coperture.append(([tuple(W(a, 0, b)[::2]) for a, b in ang4(0)], yt)); return gr, y2
