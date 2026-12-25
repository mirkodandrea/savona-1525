"""Organo della cattedrale con cantoria, scala e mantici.
Documentato: l'organo c'era. Giuliano della Rovere, vescovo dal 1499, spese 1000 scudi "tra l'organo e tabernacolo figurato"; il Comune
pago' riparazioni e accordature, per esempio il 18 settembre 1521 e il 15 giugno 1527 (Verzellino e deliberazioni, in SSSP XXX, 1959).
Ipotetico: posizione (parete libera del presbiterio, accanto al coro) e forma. Cassa piana a cinque campate con canne a cuspide
e organetti morti, per analogia con gli organi italiani fra Quattro e Cinquecento e con la cassa di Albenga (ICCD 0700011740, piu' tarda)."""
import math

Y0, A0, A1 = 4.90, 43.86, 46.34                    # piano della cantoria, cassa
BM, BC, BR = 4.30, 3.66, 2.82                      # muro, fronte della cassa, parapetto
NO, SC, ORO, STAGNO = (.44, .27, .15), (.30, .17, .09), (.95, .75, .36), (.80, .82, .84)

def canna(s, a, b, y, piede, corpo, r, col=STAGNO):
    """canna labiale: piede conico, bocca con labbri schiacciati, corpo cilindrico aperto"""
    c = s.F(a, 0, b); Y = s.y0+y; h = piede+corpo
    s.m.tornito('stagno', (c[0], c[2]), [(r*.28, Y), (r*.55, Y+piede*.45), (r*.98, Y+piede*.97), (r, Y+piede), (r, Y+h), (r*.90, Y+h), (r*.88, Y+h-.03)], 14, col, .5)
    l, t = r*.72, y+piede; m, F, n = s.m, s.F, s.n(0, -1); z = b-r*.99
    s._f('buio', [F(a-l, t+.004, z), F(a+l, t+.004, z), F(a+l, t+r*.42, z), F(a-l, t+r*.42, z)], n)
    for q in ([(a-l, t+r*.42), (a+l, t+r*.42), (a, t+r*3.0)], [(a+l, t+.004), (a-l, t+.004), (a, t-r*2.2)]):       # scudi del labbro superiore e inferiore, a mitria
        P = [F(x, y_, z-.004 if k < 2 else b-r*1.0) for k, (x, y_) in enumerate(q)]; s._f('stagno', [P[0], P[1], P[2], P[2]], n, tuple(e*1.08 for e in col))

def campata(s, a0, a1, y0, y1, n, base, cresc, piede=.24):
    """canne a cuspide fra due lesene, chiuse in alto da un traforo dorato"""
    w = (a1-a0)/n; mid = (n-1)/2; s.lato('noce_fondo' if 0 else 'fregio', a0, a1, y1-.20, y1, BC+.02, -1, (0, 0, .5, 1))
    s._f('buio', [s.F(a0, y0, BC+.34), s.F(a1, y0, BC+.34), s.F(a1, y1, BC+.34), s.F(a0, y1, BC+.34)], s.n(0, -1))
    for i in range(n):
        k = 1-abs(i-mid)/max(mid, 1); f = piede*(.80+.5*k); h = min(base+cresc*k, y1-.12-y0-f); canna(s, a0+w*(i+.5), BC+.13, y0, f, h, w*(.455+.03*k))
    s.scatola('doratura', a0, a1, y0-.035, y0+.012, BC-.01, BC+.26, ORO)
    K = 18; giu = lambda x: y1-.20-(.05+.34*(a1-a0)*abs(2*(x-a0)/(a1-a0)-1)**2.4+.012*(1+math.cos(12*math.pi*(x-a0)/(a1-a0))))       # archetto intagliato, con piccoli lobi
    for i in range(K):
        x0, x1 = a0+(a1-a0)*i/K, a0+(a1-a0)*(i+1)/K; g0, g1 = giu(x0), giu(x1); F = s.F
        s._f('doratura', [F(x0, g0, BC+.004), F(x1, g1, BC+.004), F(x1, y1-.19, BC+.004), F(x0, y1-.19, BC+.004)], s.n(0, -1), ORO); s._f('doratura', [F(x0, g0, BC+.004), F(x1, g1, BC+.004), F(x1, g1, BC+.03), F(x0, g0, BC+.03)], (0, -1, 0), ORO)

def cassa(s):
    sc = s.scatola; y = Y0; W = A1-A0
    sc('legno', A0-.05, A1+.05, y, y+.10, BC-.05, BM, SC); sc('legno', A0, A1, y+.10, y+1.18, BC, BM, NO)
    for i in range(4):                                # specchi intarsiati dello zoccolo, ai lati della tastiera
        x = A0+.06+(0, .42, W-.90, W-.48)[i]; s.lato('tarsia%d' % (i % 3), x, x+.36, y+.22, y+1.04, BC-.006, -1)
        for q in ((x-.03, x, y+.19, y+1.07), (x+.36, x+.39, y+.19, y+1.07), (x, x+.36, y+.19, y+.22), (x, x+.36, y+1.04, y+1.07)): sc('legno', *q, BC-.022, BC, SC)
    m0 = (A0+A1)/2; sc('buio', m0-.33, m0+.33, y+.70, y+1.10, BC-.004, BC+.01); sc('legno', m0-.36, m0+.36, y+.64, y+.70, BC-.24, BC+.02, NO)       # tastiera a finestra
    for i in range(27): x = m0-.297+.022*i; sc('avorio', x, x+.0205, y+.70, y+.718, BC-.20, BC-.04, (.90, .84, .70))
    for i in range(26):
        if i % 7 not in (2, 6): x = m0-.297+.022*(i+1); sc('noce_v', x-.006, x+.006, y+.718, y+.732, BC-.14, BC-.04, (.10, .06, .04))
    for q in (-1, 1): sc('legno', *sorted((m0+q*.33, m0+q*.36)), y+.64, y+.80, BC-.24, BC, NO)
    for i in range(7): c = s.F(m0+.42, 0, BC-.03); sc('ferro', m0+.40, m0+.425, y+.56+.075*i, y+.585+.075*i, BC-.07, BC, (.5, .5, .5))               # registri a tiro
    s.modanatura('legno', A0-.02, A1+.02, BC, -1, y+1.18, [(0, 0), (.05, .02), (.05, .05), (.09, .08), (.09, .11), (0, .13)], NO)
    # cinque campate fra sei lesene
    L = [.40, .36, .60, .36, .40]; p = (W-sum(L))/6; x = A0; yb, yt = y+1.34, y+4.02
    for k in range(6):
        sc('legno', x, x+p, y+1.18, yt+.06, BC-.02, BM, NO); sc('doratura', x+p*.36, x+p*.64, yb+.10, yt-.22, BC-.036, BC-.02, ORO); sc('doratura', x-.015, x+p+.015, yt-.12, yt+.02, BC-.045, BC+.02, ORO); sc('doratura', x-.012, x+p+.012, y+1.30, yb+.02, BC-.04, BC+.02, ORO)
        if k < 5:
            a0, a1 = x+p, x+p+L[k]
            if k in (1, 3): campata(s, a0, a1, yb, yb+1.50, 7, .72, .28, .16); sc('legno', a0, a1, yb+1.50, yb+1.60, BC-.01, BC+.30, NO); campata(s, a0, a1, yb+1.62, yt, 9, .42, .24, .11)      # sopra: organetto morto
            else: campata(s, a0, a1, yb, yt, 7 if k == 2 else 5, 1.35 if k == 2 else 1.20, .82 if k == 2 else .62, .30)
            x = a1
    # trabeazione, dentelli, lunetta con sole e volute
    sc('legno', A0-.02, A1+.02, yt+.02, yt+.14, BC-.03, BM, NO)
    for j in range(2): s.lato('fregio2', A0+W*j/2, A0+W*(j+1)/2, yt+.14, yt+.44, BC-.012, -1)
    sc('legno', A0, A1, yt+.14, yt+.44, BC-.008, BM, NO)
    for i in range(41): x = A0+W*(i+.25)/41; sc('doratura', x, x+W/82, yt+.44, yt+.50, BC-.05, BC, ORO)
    s.modanatura('legno', A0-.04, A1+.04, BC, -1, yt+.50, [(0, 0), (.07, .0), (.07, .04), (.12, .09), (.16, .12), (.16, .16), (0, .18)], NO); sc('legno', A0, A1, yt+.50, yt+.67, BC, BM, NO)
    yl, r, K = yt+.68, .70, 20; F, m = s.F, s.m
    for i in range(K):
        t0, t1 = math.pi*i/K, math.pi*(i+1)/K; P = lambda t, q, b: F(m0+q*math.cos(t), yl+q*math.sin(t), b)
        s._f('stoffa_i', [P(t0, r*.80, BC+.04), P(t1, r*.80, BC+.04), F(m0, yl, BC+.04), F(m0, yl, BC+.04)], s.n(0, -1), (.10, .16, .36)); s._f('doratura', [P(t0, r*.80, BC), P(t1, r*.80, BC), P(t1, r, BC), P(t0, r, BC)], s.n(0, -1), ORO)
        e = s.n(math.cos((t0+t1)/2), 0); s._f('legno' if 0 else 'noce_v', [P(t0, r, BC), P(t1, r, BC), P(t1, r, BM), P(t0, r, BM)], (e[0], math.sin((t0+t1)/2), e[2]), NO); s._f('doratura', [P(t0, r*.80, BC), P(t1, r*.80, BC), P(t1, r*.80, BC+.04), P(t0, r*.80, BC+.04)], (-e[0], -math.sin((t0+t1)/2), -e[2]), ORO)
    for i in range(9):                                # raggi
        t = math.pi*(i+.5)/9; d = .045; s._f('doratura', [F(m0+.17*math.cos(t-d*4), yl+.17*math.sin(t-d*4), BC+.03), F(m0+.17*math.cos(t+d*4), yl+.17*math.sin(t+d*4), BC+.03), F(m0+.50*math.cos(t), yl+.50*math.sin(t), BC+.03), F(m0+.50*math.cos(t), yl+.50*math.sin(t), BC+.03)], s.n(0, -1), ORO)
    for x in (A0+.13, A1-.13, m0):                    # vasi torniti
        c = F(x, 0, BC+.18); yy = s.y0+yl+(r if x == m0 else 0); m.tornito('doratura', (c[0], c[2]), [(.10, yy), (.10, yy+.05), (.04, yy+.09), (.11, yy+.20), (.12, yy+.28), (.05, yy+.36), (.07, yy+.40), (.0, yy+.54)], 14, ORO, .5)

def cantoria(s):
    """palco su mensole di legno, parapetto a specchi, porta verso la scala"""
    sc = s.scatola; a0, a1, y = 43.62, 47.26, Y0; F = s.F
    sc('legno', a0, a1, y-.06, y, BR, BM, NO); sc('legno', a0, a1, y-.20, y-.06, BR+.03, BR+.17, NO); sc('legno', a0, a1, y-.20, y-.06, BM-.14, BM, NO)
    for x in (43.80, 44.62, 45.45, 46.27, 47.08):     # travetti e saette
        sc('legno', x-.06, x+.06, y-.18, y-.06, BR+.04, BM, NO); sc('legno', x-.06, x+.06, y-1.15, y-.18, BM-.13, BM, NO)
        P = [(BM-.13, y-1.05), (BR+.16, y-.18), (BR+.32, y-.18), (BM-.13, y-.83)]
        for e in (-1, 1): s._f('noce_v', [F(x+e*.05, yy, b) for b, yy in P], s.n(e, 0), NO)
        s._f('noce_v', [F(x-.05, P[0][1], P[0][0]), F(x+.05, P[0][1], P[0][0]), F(x+.05, P[1][1], P[1][0]), F(x-.05, P[1][1], P[1][0])], tuple(q*.7-(.7 if i == 1 else 0) for i, q in enumerate(s.n(0, -1))), NO)
    s.modanatura('legno', a0, a1, BR+.02, -1, y-.20, [(0, 0), (.03, .03), (.03, .07), (.07, .13), (.07, .20), (0, .22)], NO)
    n = 6; w = (a1-a0)/n                              # parapetto
    sc('legno', a0, a1, y, y+.92, BR, BR+.04, NO); sc('legno', a0-.02, a1, y+.92, y+.98, BR-.06, BR+.10, NO); sc('legno', a0, a0+.04, y, y+.92, BR, BM, NO); sc('legno', a0-.02, a0+.06, y+.92, y+.98, BR, BM, NO)
    for i in range(n):
        x0, x1 = a0+w*i+.07, a0+w*(i+1)-.07; s.lato('rorn%d' % (i % 2) if 0 else 'tarsia%d' % (i % 3), x0+.04, x1-.04, y+.14, y+.80, BR-.004, -1)
        for q in ((x0, x0+.04, y+.10, y+.84), (x1-.04, x1, y+.10, y+.84), (x0, x1, y+.10, y+.14), (x0, x1, y+.80, y+.84)): sc('doratura', *q, BR-.02, BR, ORO)
    for i in range(n+1): x = min(max(a0+w*i, a0+.04), a1-.04); sc('legno', x-.035, x+.035, y+.02, y+.92, BR-.03, BR, NO)
    # porta della cantoria sulle due facce del muro
    for b, v in ((BM, -1), (5.10, 1)):
        x0, x1 = 46.50, 47.14; sc('marmo', x0-.10, x0, y, y+1.86, *sorted((b, b+v*.05)), (.80, .78, .74)); sc('marmo', x1, x1+.10, y, y+1.86, *sorted((b, b+v*.05)), (.80, .78, .74)); sc('marmo', x0-.10, x1+.10, y+1.86, y+2.0, *sorted((b, b+v*.06)), (.80, .78, .74))
        for j in range(3): sc('legno', x0+.213*j+.004, x0+.213*(j+1)-.004, y+.01, y+1.86, *sorted((b, b+v*.025)), NO)
        for h in (.35, 1.45): sc('ferro', x0+.02, x1-.10, y+h, y+h+.05, *sorted((b+v*.025, b+v*.032)), (.35, .34, .33))
    sc('legno', 44.92, 45.28, y+.42, y+.47, BC-.62, BC-.34, SC)           # panca dell'organista
    for x in (44.95, 45.21):
        for b in (BC-.60, BC-.40): sc('legno', x, x+.04, y, y+.42, b, b+.04, SC)

def scala(s):
    """in navatella: scala ripida di legno, pianerottolo e due mantici a cuneo"""
    sc = s.scatola; F = s.F; H = 1.21; a0, a1, b0, b1 = 42.75, 46.35, 5.12, 5.86; n = 17; r = (Y0-H)/n; g = (a1-a0)/n
    for i in range(n): sc('legno', a0+g*i-.03, a0+g*(i+1)+.03, H+r*(i+1)-.045, H+r*(i+1), b0+.03, b1-.03, NO)
    for b in (b0, b1-.05):                            # fiancate
        P = [F(a0-.10, H, b), F(a0+.22, H, b), F(a1+.05, Y0-.30, b), F(a1+.05, Y0, b)]; Q = [F(a0-.10, H, b+.05), F(a0+.22, H, b+.05), F(a1+.05, Y0-.30, b+.05), F(a1+.05, Y0, b+.05)]
        s._f('noce_v', P, s.n(0, -1), NO); s._f('noce_v', Q, s.n(0, 1), NO); s._f('noce_v', [P[1], P[2], Q[2], Q[1]], (0, -1, 0), NO); s._f('noce_v', [P[0], P[3], Q[3], Q[0]], (0, 1, 0), NO)
    sc('legno', a1, 47.24, Y0-.07, Y0, b0, b1+.10, NO)
    for x, b in ((a1+.04, b1), (47.18, b1), (a1+.04, b0+.05), (47.18, b0+.05)): sc('legno', x-.05, x+.05, H, Y0-.07, b-.05, b+.05, NO)
    for x in (a1+.04, 47.18): sc('legno', x-.035, x+.035, Y0, Y0+.95, b1, b1+.07, NO)
    sc('legno', a1, 47.24, Y0+.90, Y0+.96, b1-.01, b1+.08, NO); sc('legno', a1, 47.24, Y0+.45, Y0+.50, b1+.01, b1+.06, NO)
    for i in (0, 6, 12): x = a0+g*i+.05; y = H+r*(i+1); sc('legno', x-.03, x+.03, y-.05, y+.90, b1-.06, b1, NO)
    P = [F(a0, H+r+.86, b1-.065), F(a0, H+r+.93, b1-.065), F(a1+.05, Y0+.93, b1-.065), F(a1+.05, Y0+.86, b1-.065)]; Q = [F(a0, H+r+.86, b1+.005), F(a0, H+r+.93, b1+.005), F(a1+.05, Y0+.93, b1+.005), F(a1+.05, Y0+.86, b1+.005)]
    for q, nn in ((P, s.n(0, -1)), (Q, s.n(0, 1)), ([P[1], P[2], Q[2], Q[1]], (0, 1, 0)), ([P[0], P[3], Q[3], Q[0]], (0, -1, 0))): s._f('noce_v', q, nn, NO)
    # mantici su due mensole nel muro, aperti a cuneo, col portavento
    yb = Y0+.55; sc('legno', 43.0, 45.7, yb-.08, yb, b0, b0+.80, NO)
    for x in (43.2, 44.35, 45.5): sc('legno', x-.05, x+.05, yb-.20, yb-.08, 5.10, b0+.78, NO)
    for k, ap in ((0, .42), (1, .20)):
        x0 = 43.1+1.3*k; x1 = x0+1.15; q0, q1 = b0+.06, b0+.72; sc('legno', x0, x1, yb, yb+.04, q0, q1, NO); top = lambda x: yb+.06+ap*(x-x0)/(x1-x0)
        T = [F(x0, top(x0), q0), F(x1, top(x1), q0), F(x1, top(x1), q1), F(x0, top(x0), q1)]; U = [F(x0, top(x0)+.04, q0), F(x1, top(x1)+.04, q0), F(x1, top(x1)+.04, q1), F(x0, top(x0)+.04, q1)]; s._f('noce_v', U, (0, 1, 0), NO)
        for i, nn in ((0, s.n(0, -1)), (1, s.n(1, 0)), (2, s.n(0, 1)), (3, s.n(-1, 0))): j = (i+1) % 4; s._f('noce_v', [T[i], T[j], U[j], U[i]], nn, NO)
        N = 6                                          # pieghe di cuoio
        for j in range(N):
            z = lambda x, u: yb+.04+(top(x)-yb-.04)*u; e0, e1 = (.0 if j % 2 else .05), (.05 if j % 2 else .0); u0, u1 = j/N, (j+1)/N; CU = (.42, .27, .16)
            s._f('stoffa_i', [F(x0, z(x0, u0), q1-e0), F(x1, z(x1, u0), q1-e0), F(x1, z(x1, u1), q1-e1), F(x0, z(x0, u1), q1-e1)], s.n(0, 1), CU); s._f('stoffa_i', [F(x1-e0, z(x1, u0), q0), F(x1-e0, z(x1, u0), q1-e0), F(x1-e1, z(x1, u1), q1-e1), F(x1-e1, z(x1, u1), q0)], s.n(1, 0), CU)
        sc('ferro', x1-.30, x1-.10, top(x1)+.0, top(x1)+.12, q0+.2, q0+.45, (.45, .44, .42))
    sc('legno', 45.55, 45.75, yb-.10, yb+.14, 5.10, b0+.30, NO)

def costruisci(s): cassa(s); cantoria(s); scala(s)
