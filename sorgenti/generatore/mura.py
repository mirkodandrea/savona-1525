"""Cinta muraria: cortine con conci smossi, rappezzi, buche pontaie, feritoie, cordolo su mensole e merli consumati; porte turrite con cunei, battenti,
saracinesca, piombatoio e stemma; fosso con ponte levatoio a Bellaria (documentato, SSSP XXX 1959); edera che sale per rami da terra.
Il tracciato e le porte sono documentati, le forme minute sono ipotesi per analogia con le cinte liguri del Trecento."""
import math, random, json, os
import numpy as np
from maglia import telaio
from rifiniture import parete
from torri import blocco, _filare, _sc, PIE
LEG, FER = (.50, .38, .27), (.16, .13, .11)
EDERA = []            # x, y, z, scala, rotazione, tipo (1 erbaccia, 5 edera)

def semi(*v): return random.Random(int(sum(abs(float(a))*k for a, k in zip(v, (131.7, 71.3, 17.9))) * 10))

def merlo(m, mat, F, a, w, y, h, b0, b1, col, g, feritoia=False):
    """merlo consumato: sommita' irregolare a gradini di conci, copertina di lastra, qualche spigolo caduto"""
    c = _sc(col, g.uniform(.84, 1.06)); rotto = g.random() < .10
    if rotto: h *= g.uniform(.35, .7)
    if feritoia and not rotto:
        q = .07; m.box(mat, F, a, a+w/2-q, y, y+h, b0, b1, c); m.box(mat, F, a+w/2+q, a+w, y, y+h, b0, b1, c); m.box(mat, F, a+w/2-q, a+w/2+q, y, y+.25, b0, b1, c); m.box(mat, F, a+w/2-q, a+w/2+q, y+h-.28, y+h, b0, b1, c)
    else: m.box(mat, F, a, a+w, y, y+h, b0, b1, c)
    if rotto or g.random() < .30:          # conci superstiti in cima
        x = a+.02
        while x < a+w-.12:
            l = min(g.uniform(.18, .36), a+w-.02-x); m.box(mat, F, x, x+l-.015, y+h-.01, y+h+g.uniform(.04, .24), b0+g.uniform(.0, .07), b1-g.uniform(.0, .07), _sc(col, g.uniform(.75, 1.05))); x += l
    else: e = g.uniform(.03, .07); m.box('pietra', F, a-e, a+w+e, y+h-.005, y+h+g.uniform(.07, .11), b0-.05, b1+.05, _sc(PIE, g.uniform(.72, .98)))

def merlatura(m, F, L, y, b0, b1, mat, col, g, w=.95, gap=.85, h=1.25):
    n = max(1, int((L+gap)//(w+gap))); p = (L-w)/max(n-1, 1) if n > 1 else 0
    for i in range(n): merlo(m, mat, F, i*p, w*g.uniform(.95, 1.04) if 0 < i < n-1 else w, y+.42, (h-.42)*g.uniform(.94, 1.06), b0, b1, col, g, i % 3 == 1)
    m.box(mat, F, 0, L, y, y+.42, b0, b1, col)         # parapetto continuo sotto i merli

def stemma(m, q, s, y, d, r=.42):
    """stemma di Savona: di rosso al palo d'argento, scudo di marmo dipinto"""
    n = q(0, 0, 1)-q(0, 0, 0); prof = lambda t: r*(1 if t > .1 else math.sqrt(max(0, 1-((.1-t)/.75)**2)))      # t: quota relativa in unita' r
    K = 14; ts = [-.65+1.45*i/K for i in range(K+1)]
    for a0, a1, c, e in ((-1, -.34, (.60, .05, .04), 0), (-.34, .34, (.92, .90, .84), .03), (.34, 1, (.60, .05, .04), 0)):
        for t0, t1 in zip(ts, ts[1:]):
            f = lambda a, t: tuple(q(s+max(-prof(t), min(prof(t), a*r)), y+t*r*1.25, d+.10+e)); Q = [f(a0, t0), f(a1, t0), f(a1, t1), f(a0, t1)]; v = np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0])); m.quad('marmov', *(Q if v@n > 0 else Q[::-1]), c)
    u = q(1, 0, 0)-q(0, 0, 0); blocco(m, 'marmov', q(s-r-.12, y-r*.95, -.02), u*(2*r+.24), n*(d+.09), (0, r*2.15, 0), (.80, .78, .72))

def veste(m, A, B, n, yb, g0, g1, yt, mat, col, g, sp0=0.0):
    """rilievo della faccia esterna; g0,g1 = terreno ai due capi, yt = camminamento, sp0 = quota di fine scarpa"""
    L, q = parete(A, B, n); u = q(1, 0, 0)-q(0, 0, 0); N = q(0, 0, 1)-q(0, 0, 0); T_ = lambda s: g0+(g1-g0)*s/L; ys = max(g0, g1)+2.75; H = yt-ys
    if L < 1.2 or H < 1: return
    _filare(m, q, u, N, 0, L, sp0+.02, .15, .09, 'pietra', PIE, g)                                  # cordolo in cima alla scarpa
    k = max(2, round(L/.95)); w = L/k                                                              # cordolo sotto i merli, su mensoline
    _filare(m, q, u, N, 0, L, yt-.10, .15, .17, 'pietra', PIE, g)
    for j in range(k):
        if g.random() > .07: blocco(m, 'pietra', q(j*w+w/2-.09, yt-.34, -.02), u*.18, N*g.uniform(.13, .17), (0, .24, 0), _sc(PIE, g.uniform(.72, 1)))
    fori = []
    if L > 5:
        for s in ([L/2] if L < 12 else [L*.3, L*.7]):                                              # feritoie
            s += g.uniform(-1, 1); y = ys+H*g.uniform(.30, .42); fori.append((s-.5, s+.5, y-.4, y+1.7)); blocco(m, 'buio', q(s-.055, y, -.02), u*.11, N*.028, (0, 1.25, 0), (1, 1, 1)); blocco(m, 'buio', q(s-.17, y+.55, -.02), u*.34, N*.027, (0, .11, 0), (1, 1, 1))
            yy = y
            while yy < y+1.2:
                h = g.uniform(.25, .36)
                for e in (-1, 1):
                    l = g.choice((.22, .36)); o = .06 if not y+.42 < yy+h/2 < y+.78 else .18; blocco(m, 'pietra', q(s-o-l if e < 0 else s+o, yy, -.02), u*l, N*g.uniform(.045, .065), (0, h-.01, 0), _sc(PIE, g.uniform(.76, 1)))
                yy += h
            for yy in (y-.2, y+1.27): blocco(m, 'pietra', q(s-.34, yy, -.02), u*.68, N*.075, (0, .18, 0), _sc(PIE, .92))
    libero = lambda a, b, c, d: not any(a < f[1] and b > f[0] and c < f[3] and d > f[2] for f in fori)
    if g.random() < .30 and L > 4:                                                                  # rappezzo di mattoni dai bordi dentellati
        s, y, w_, h_ = g.uniform(1, L-2.6), ys+g.uniform(.1, max(.2, H-2.2)), g.uniform(1.2, 2.6), g.uniform(.8, 1.9); r = 0; R = random.Random('rappezzo%.2f,%.2f' % (s, y)); sa, sb = s+R.uniform(0, .3), s+w_-R.uniform(0, .3); piu = R.random() < .55
        while r*.155 < h_:              # filari di mattoni ammorsati nella pietra: i fianchi seguono i conci tolti, a gradini di due o tre filari, con i denti alternati
            t = r*.155/h_; e = math.sin(math.pi*min(1, max(.12, t)))**.5; a, b = s+w_*(1-e)/2+g.uniform(0, .28), s+w_*(1+e)/2-g.uniform(0, .28); b = min(b, L-.05); c_ = b-a > .3 and libero(a, b, y+r*.155, y+r*.155+.155); sp, k_ = (g.uniform(0, .012), g.uniform(.82, 1.05)) if c_ else (0, 1)      # i sorteggi restano gli stessi: il resto del muro non cambia
            if r % R.choice((2, 3)) == 0: sa = min(max(sa+R.uniform(-.34, .34), s-.15), s+w_*.42); sb = max(min(sb+R.uniform(-.34, .34), s+w_+.15, L-.05), s+w_*.58)
            x, fine = sa+(.13 if r % 2 else 0), sb-(0 if r % 2 else .13); yb = y+r*.155
            while piu and x < fine-.08:
                l = min(R.choice((.27, .27, .28, .14)), fine-x)
                if R.random() > .06 and libero(x, x+l, yb, yb+.155): blocco(m, 'mattone', q(x, yb+R.uniform(-.006, .006), -.03), u*(l-.012), N*R.uniform(.032, .046), (0, .066, 0), _sc((.95, .86, .78), R.uniform(.66, 1.08))); blocco(m, 'mattone', q(x+R.uniform(0, .02), yb+.077, -.03), u*(l-.012), N*R.uniform(.030, .046), (0, .066, 0), _sc((.95, .86, .78), R.uniform(.66, 1.08)))
                x += l
            r += 1
        fori.append((s, s+w_, y, y+h_))
    for _ in range(int(L*(H+2.5)*.30)):                                                             # conci sporgenti o smossi
        x, w_, h_ = g.uniform(.05, max(.1, L-.75)), g.uniform(.28, .68), g.uniform(.17, .32); y = g.uniform(ys-.1, yt-.75)
        if libero(x, x+w_, y, y+h_): blocco(m, mat if g.random() < .6 else 'pietra', q(x, y, -.02), u*w_+N*g.uniform(-.015, .015), N*g.uniform(.035, .085), (0, h_, 0), _sc(col, g.uniform(.72, 1.10)))
    for _ in range(int(L*(H+1)*.055)):                                                              # vuoti dove il concio e' caduto
        x, y, w_ = g.uniform(.1, max(.2, L-.6)), g.uniform(ys, yt-.8), g.uniform(.16, .42)
        if libero(x, x+w_, y, y+.2): blocco(m, 'buio', q(x, y, -.02), u*w_, N*.025, (0, g.uniform(.09, .17), 0), (1, 1, 1))
    y = ys+.7
    while y < yt-.9:                                                                                # buche pontaie in file
        x = 1.0+g.uniform(0, .3)
        while x < L-.4:
            r = g.uniform(.055, .08)
            if g.random() > .22 and libero(x-.2, x+.2, y-.2, y+.2): blocco(m, 'buio', q(x-r, y-r, -.02), u*2*r, N*.027, (0, 2*r, 0), (1, 1, 1))
            x += 2.3+g.gauss(0, .08)
        y += 1.85
    if g.random() < .5:                                                                             # doccione del camminamento
        x = g.uniform(.5, L-.7); blocco(m, 'pietra', q(x, yt+.05, 0), u*.26, N*.62+np.array([0, -.06, 0]), (0, .17, 0), _sc(PIE, .85))

def edera(m, A, B, n, g0, g1, yt, g, forza=1.0):
    """rami che partono da terra e si allargano; sui rami i ciuffi di foglie"""
    L, q = parete(A, B, n); T_ = lambda s: g0+(g1-g0)*min(1, max(0, s/L)); rot = math.atan2(n[0], n[1]); H = yt-min(g0, g1)
    from navi import palo
    s0 = g.uniform(.25, .75)*L; rami = [(s0+g.uniform(-.5, .5), 0., g.gauss(math.pi/2, .25), H*g.uniform(.45, 1.02)*forza, .045, 0) for _ in range(g.randint(2, 4))]; tot = 0
    while rami and tot < 420:
        s, h, d, resto, r, liv = rami.pop(); pa = None
        while resto > 0:
            p = min(.38, resto+.01); s1, h1 = s+math.cos(d)*p, h+math.sin(d)*p
            if not .1 < s1 < L-.1 or h1 > yt+1.0-T_(s1) or h1 < .02: break
            sca = h < 2.6 and .8*(1-h/2.6) or 0; sc1 = h1 < 2.6 and .8*(1-h1/2.6) or 0
            P0, P1 = q(s, T_(s)+h, .04+sca), q(s1, T_(s1)+h1, .04+sc1)
            if r > .012: palo(m, tuple(P0), tuple(P1), r, r*.93, (.42, .34, .25), 'legno', 5)
            for _ in range(2 if liv else 3):
                a = g.gauss(0, .22+.10*liv); b = g.gauss(0, .2); x_, y_ = s1+a, h1+b
                if .15 < x_ < L-.15 and .05 < y_ < yt+1.1-T_(x_): k = y_ < 2.6 and .8*(1-y_/2.6) or 0; c = q(x_, T_(x_)+y_, .05+k+g.uniform(0, .07)); EDERA.append((c[0], c[1], c[2], g.uniform(.65, 1.25), rot+g.gauss(0, .12), 5)); tot += 1
            s, h = s1, h1; resto -= p; r *= .955; d += g.gauss(0, .24)+(math.pi/2-d)*.10
            if g.random() < .34 and liv < 3: rami.append((s, h, d+g.choice((-1, 1))*g.uniform(.5, 1.15), resto*g.uniform(.35, .75), r*.7, liv+1))

def battente(m, F, a0, a1, b, y0, h, verso):
    """anta aperta contro il fianco dell'androne: tavole, traverse, chiodi e bandelle di ferro"""
    n = max(4, round((a1-a0)/.24)); w = (a1-a0)/n
    for i in range(n): m.box('legno', F, a0+i*w+.006, a0+(i+1)*w-.006, y0+.04, y0+h-.02*(i % 3), b, b+verso*.07, _sc(LEG, .82+.07*((i*7) % 4))) if verso > 0 else m.box('legno', F, a0+i*w+.006, a0+(i+1)*w-.006, y0+.04, y0+h-.02*(i % 3), b-.07, b, _sc(LEG, .82+.07*((i*7) % 4)))
    e = sorted((b+verso*.07, b+verso*.10))
    for t in (.14, .5, .86): m.box('ferro', F, a0+.03, a1-.05, y0+h*t-.045, y0+h*t+.045, *e, FER)
    e = sorted((b+verso*.09, b+verso*.125))
    for t in (.14, .32, .5, .68, .86):
        for i in range(n): c = a0+(i+.5)*w; m.box('ferro', F, c-.025, c+.025, y0+h*t-.025, y0+h*t+.025, *e, FER)

def arco_acuto(w, k=9):
    """punti dell'intradosso (s da -w/2 a w/2, y sopra l'imposta) con raggio pari alla luce, come le aperture 'acuto'"""
    P = []
    for i in range(k+1): t = math.pi/3*i/k; P.append((w/2-w*math.cos(t), w*math.sin(t)))
    return P+[(-a, b) for a, b in P[-2::-1]]

def ornamenti(m, F, g, w, prof, alt, luce, nome, u, v, rnd, gotica=False):
    """tutto cio' che sta sui muri della porta. F(a lungo il passaggio, y, b lungo il muro); a = +prof/2 e' il lato di fuori"""
    P = lambda a, b: F(a, 0, b)[::2]; c0 = PIE
    for lato, s in ((1, 1), (-1, -1)):
        L, q = parete(P(s*prof/2, -w/2), P(s*prof/2, w/2), tuple(u*s)); U = q(1, 0, 0)-q(0, 0, 0); N = q(0, 0, 1)-q(0, 0, 0); mid = L/2; ys = g+3.2
        arco = arco_acuto(luce); est = arco_acuto(luce+.86)                                          # ghiera di cunei bicroma
        K = len(arco)-1
        for i in range(K):
            d = rnd.uniform(.05, .08); c = _sc(c0, rnd.uniform(.88, 1.04) if i % 2 else rnd.uniform(.42, .55)); pt = lambda r, e: tuple(q(mid+r[0], ys+r[1], e)); a_, b_, A_, B_ = arco[i], arco[i+1], est[i], est[i+1]
            f = [pt(a_, d), pt(b_, d), pt(B_, d), pt(A_, d)]; vv = np.cross(np.subtract(f[1], f[0]), np.subtract(f[2], f[0])); m.quad('pietra', *(f if vv@N > 0 else f[::-1]), c)
            for p0, p1 in ((A_, B_), (a_, b_)): m.quad('pietra', pt(p0, -.02), pt(p1, -.02), pt(p1, d), pt(p0, d), c)
        for e in (-1, 1):                                                                           # stipiti e capitello d'imposta
            y = g-.2
            while y < ys-.05:
                h = min(rnd.uniform(.34, .5), ys-y); l = rnd.choice((.42, .62)); blocco(m, 'pietra', q(mid+e*luce/2-(l if e < 0 else 0), y, -.02), U*l, N*rnd.uniform(.05, .08), (0, h-.01, 0), _sc(c0, rnd.uniform(.8, 1.02))); y += h
            blocco(m, 'marmov', q(mid+e*luce/2-(.55 if e < 0 else -.0), ys-.10, -.02), U*.55, N*.15, (0, .16, 0), (.82, .80, .74))
            blocco(m, 'pietra', q(mid+e*(luce/2+.28)-.16, g-.3, 0), U*.32, N*.34, (0, .85, 0), _sc(c0, .8))   # paracarro
            y = g-1
            while y < g+alt-1.2:                                                                    # cantonali
                h = rnd.uniform(.34, .48); l = rnd.choice((.45, .75)); blocco(m, 'pietra', q(0 if e < 0 else L-l, y, -.02), U*l, N*rnd.uniform(.035, .06), (0, h-.012, 0), _sc(c0, rnd.uniform(.80, 1.04))); y += h
        for y, z in ((g+6.9, .10), (g+alt-3.1, .09)): _filare(m, q, U, N, -.08, L+.08, y, .18, z, 'pietra', c0, rnd)
        for _ in range(int(L*alt*.16)):
            x, y = rnd.uniform(.6, L-1.2), rnd.uniform(g+.4, g+alt-1.6)
            if abs(x+.25-mid) > luce/2+.9 or y > g+8.6: blocco(m, 'pietra', q(x, y, -.02), U*rnd.uniform(.3, .6), N*rnd.uniform(.03, .07), (0, rnd.uniform(.18, .3), 0), _sc(c0, rnd.uniform(.74, 1.08)))
        for y in np.arange(g+7.9, g+alt-1.6, 1.9):
            for x in (L*.14, L*.5, L*.86):
                if abs(x-mid) > .4 or y > g+12.2: blocco(m, 'buio', q(x-.07, y, -.02), U*.14, N*.027, (0, .14, 0), (1, 1, 1))
        k = max(5, round(L/.8)); wm = L/k                                                           # corona: mensole a due sbalzi
        for j in range(k+1):
            x = min(max(j*wm, .11), L-.11); c = _sc(c0, rnd.uniform(.78, 1.02)); gotica or (blocco(m, 'pietra', q(x-.11, g+alt-1.0, -.02), U*.22, N*.18, (0, .36, 0), c), blocco(m, 'pietra', q(x-.11, g+alt-.66, -.02), U*.22, N*.36, (0, .37, 0), c))
        if s > 0:                                                                                   # fuori: piombatoio, stemma, asole delle catene
            y0 = g+9.0; wp = 2.5
            for x in (mid-wp/2, mid-.13, mid+wp/2-.26): blocco(m, 'pietra', q(x, y0-.95, -.02), U*.26, N*.34, (0, .5, 0), _sc(c0, .8)); blocco(m, 'pietra', q(x, y0-.47, -.02), U*.26, N*.72, (0, .49, 0), _sc(c0, .9))
            blocco(m, 'pietra', q(mid-wp/2, y0, .56), U*wp, N*.18, (0, 1.75, 0), _sc(c0, .95), dietro=True)
            for x in (mid-wp/2, mid+wp/2-.2): blocco(m, 'pietra', q(x, y0, 0), U*.2, N*.58, (0, 1.75, 0), _sc(c0, .88))
            for x in (mid-.62, mid+.5): blocco(m, 'buio', q(x, y0+.45, .72), U*.12, N*.035, (0, .8, 0), (1, 1, 1))
            t = [q(mid-wp/2-.14, y0+1.75, .92), q(mid+wp/2+.14, y0+1.75, .92), q(mid+wp/2+.14, y0+2.45, 0), q(mid-wp/2-.14, y0+2.45, 0)]; vv = np.cross(t[1]-t[0], t[2]-t[0]); m.quad('tetto', *[tuple(x) for x in (t if vv[1] > 0 else t[::-1])], (.95, .95, .97)); blocco(m, 'tetto', q(mid-wp/2-.14, y0+1.68, .74), U*(wp+.28), N*.18, (0, .07, 0), (.8, .8, .82))
            stemma(m, q, mid, g+7.72 if luce < 3.6 else g+7.9, .0, .36)
        else: blocco(m, 'legno', q(mid-luce/2-1.5, ys-.2, .02), U*.08, N*.5, (0, .08, 0), LEG)
    # androne: battenti aperti, saracinesca alzata, travi, lanterna
    for e in (-1, 1): battente(m, F, -prof/2+.55, -prof/2+.55+luce/2-.08, e*(luce/2-.01), g+.02, 3.25, -e)
    a = prof/2-1.15; y1 = g+3.2
    for i in range(9):
        b = -luce/2+.12+i*(luce-.24)/8; m.box('legno', F, a-.05, a+.05, y1+.34, y1+luce*.95, b-.045, b+.045, _sc(LEG, .8)); o = F(a, 0, b); m.tornito('ferro', (o[0], o[2]), [(0, y1+.10), (.055, y1+.36)], 5, FER)
    for y in np.arange(y1+.55, y1+luce*.9, .42): m.box('legno', F, a-.075, a+.075, y-.045, y+.045, -luce/2+.05, luce/2-.05, _sc(LEG, .72))
    for e in (-1, 1): m.box('pietra', F, a-.22, a-.09, g-.2, y1+.3, *sorted((e*luce/2, e*(luce/2-.11))), _sc(c0, .8)); m.box('pietra', F, a+.09, a+.22, g-.2, y1+.3, *sorted((e*luce/2, e*(luce/2-.11))), _sc(c0, .8))      # guide
    # corpo di guardia: panca, rastrelliera di picche, barile, lanterna sulla mensola
    b = -w/2-.0; from navi import palo
    pz = lambda a, y, b: tuple(F(a, y, b)); bb = luce/2+.55
    m.box('legno', F, -prof/2-.62, -prof/2-.22, g+.40, g+.47, bb, bb+1.7, LEG)
    for k in (.12, 1.5): m.box('legno', F, -prof/2-.58, -prof/2-.26, g-.2, g+.40, bb+k, bb+k+.08, _sc(LEG, .8))
    for i in range(5): x = -luce/2-.72-.17*i; palo(m, pz(-prof/2-.42, g-.05, x), pz(-prof/2-.07, g+2.75, x+.03), .02, .017, (.62, .5, .36), 'legno', 5); palo(m, pz(-prof/2-.07, g+2.75, x+.03), pz(-prof/2-.05, g+3.05, x+.03), .03, .003, (.5, .5, .52), 'ferro', 4)
    m.box('legno', F, -prof/2-.2, -prof/2-.02, g+1.75, g+1.83, -luce/2-1.55, -luce/2-.6, LEG)

FOSSO = dict(mezzo=3.6, fondo=2.6, scarto=8.4)          # fosso davanti a Bellaria
def ponte_levatoio(m, F, g, prof, luce):
    """tavolato abbassato sul fosso, catene, spallette di pietra e pila"""
    from navi import palo
    a0, a1 = prof/2+.15, prof/2+9.4; am = a0+4.4; w = luce/2-.12
    for lo, hi, dy in ((a0, am, .08), (am+.03, a1, .05)):
        n = round((hi-lo)/.26); p = (hi-lo)/n
        for i in range(n): r = random.Random(i*7+int(lo*10)); m.box('legno', F, lo+i*p+.008, lo+(i+1)*p-.008, g+dy-.09, g+dy+r.uniform(-.008, .012), -w-r.uniform(0, .05), w+r.uniform(0, .05), _sc(LEG, r.uniform(.72, 1.08)))
        for b in (-w+.2, 0, w-.2): m.box('legno', F, lo, hi, g+dy-.34, g+dy-.09, b-.11, b+.11, _sc(LEG, .7))
    m.box('pietra', F, am-.35, am+.35, g-4.5, g-.27, -w-.35, w+.35, _sc(PIE, .8))
    for e in (-1, 1):
        m.box('ferro', F, am-.22, am-.08, g+.05, g+.24, e*w-.05, e*w+.05, FER)
        A, B = np.array(F(am-.15, g+.2, e*w)), np.array(F(prof/2+.02, g+6.3, e*(luce/2-.15))); K = 44
        for i in range(K):
            f = lambda t: tuple(A+(B-A)*t+np.array([0, -.35*math.sin(math.pi*t), 0])); palo(m, f((i+.08)/K), f((i+.92)/K), .028, .028, FER, 'ferro', 4)
        m.box('buio', F, prof/2-.02, prof/2+.03, g+6.1, g+6.6, e*(luce/2-.15)-.08, e*(luce/2-.15)+.08, (1, 1, 1))
        for k in range(5): a = am+.3+k*1.1; m.box('legno', F, a-.05, a+.05, g, g+1.02, e*(w-.0)-.05, e*(w-.0)+.05, _sc(LEG, .85))
        palo(m, tuple(F(am+.2, g+1.0, e*w)), tuple(F(a1-.1, g+.98, e*w)), .05, .045, _sc(LEG, .95), 'legno', 6)

def salva(tmp): json.dump([[round(float(v), 3) for v in e] for e in EDERA], open(os.path.join(tmp, 'edera.json'), 'w')); print('ciuffi d\'edera', len(EDERA))
