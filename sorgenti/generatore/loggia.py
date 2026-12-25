"""Loggia attorno all'abside. Fonti: notaio Giordano (corridoio in cima alla rocca attorno alla cappella maggiore, cinque colonne di marmo molto grosse,
vescovi scolpiti, porta dal lato del presbiterio e dalle case dei canonici); scavi 1956-58 (arcate sul mare, quattro colonne con capitelli). Volte, sedili, scale e terrazza: ipotesi."""
import math, random, numpy as np
import interno, arredi_duomo as AD, rifiniture as rf
from maglia import telaio, atl
MA = (.95, .92, .86); NERO = (.15, .16, .17); PI = (.92, .90, .86); LEG = (.40, .27, .18); FE = (.10, .09, .085); BI = (1, 1, 1)
U1, UC, RI, RE = 48.0, 53.0, 4.8, 7.8; IMP, FR = 3.1, 1.70       # imposta e freccia degli archi
OM = .72                                                       # ombra del portico

def loggia(m, F, y0):
    D = interno.Duomo(m, F, y0); D.luci = []; f_ = D._f; g = random.Random(1507); sc = D.scatola
    # campate: (u lungo l'arcata, r dal centro, quota) -> punto; s = -1 dritta, quattro curve, dritta
    def dritta(e): return lambda u, r, y: F(U1+5*(u if e < 0 else 1-u), y, e*r)
    def curva(i): return lambda u, r, y: (lambda t: F(UC+r*math.cos(t), y, r*math.sin(t)))(-math.pi/2+math.pi/4*(i+u))
    CA = [dritta(-1)]+[curva(i) for i in range(4)]+[dritta(1)]
    verso = lambda B, u, dr=1, dy=0: np.subtract(B(u, 6+dr, dy), B(u, 6, 0))
    lung = lambda B, r: 5.0 if B in (CA[0], CA[-1]) else math.pi/4*r

    for c, B in enumerate(CA):
        curvo = 0 < c < 5; ns = 12 if curvo else 4; U = np.linspace(0, 1, ns+1); L = lung(B, RE); dx = lambda x: x/L
        # -- pavimento a scacchi di marmo e ardesia, a raggiera
        f_('marmo', [B(0, RI, .0), B(1, RI, .0), B(1, 7.62, .0), B(0, 7.62, .0)], (0, 1, 0), (.3, .3, .3), OM) if not curvo else [f_('marmo', [B(a, RI-.05, .0), B(b, RI-.05, .0), B(b, 7.62, .0), B(a, 7.62, .0)], (0, 1, 0), (.3, .3, .3), OM) for a, b in zip(U, U[1:])]
        nt, nr = 10, 6
        for i in range(nt):
            for j in range(nr):
                r0, r1 = RI+.04+j*.46+.005, RI+.04+(j+1)*.46-.005; e = .005/(lung(B, (r0+r1)/2)); a, b = i/nt+e, (i+1)/nt-e; k = g.uniform(.86, 1.04); h = .012+g.uniform(-.002, .003); co = MA if (i+j) % 2 else (.20, .22, .24)
                f_('marmo', [B(a, r0, h), B(b, r0, h), B(b, r1, h), B(a, r1, h)], (0, 1, 0), tuple(x*k for x in co), OM)
        # -- sedile di marmo lungo il muro dell'abside, con dossale
        def fascia(prof, mat='marmo', col=MA, ao=OM, u0=0, u1=1, seg=ns, giu=1):
            """modanatura continua lungo la campata: profilo [(r, y)]"""
            X = np.linspace(u0, u1, seg+1)
            for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
                for a, b in zip(X, X[1:]): f_(mat, [B(a, r0, h0), B(b, r0, h0), B(b, r1, h1), B(a, r1, h1)], verso(B, (a+b)/2, giu*(h1-h0), 0)+np.array([0, -(r1-r0)*giu, 0]), col, ao)
        su0, su1 = (0, 1) if curvo else ((.66, 1) if c == 0 else (0, .34))
        fascia([(5.16, .012), (5.16, .36), (5.20, .38), (5.24, .40), (5.24, .455), (5.225, .47), (4.86, .47), (4.86, 1.0), (4.90, 1.02), (4.93, 1.06), (4.93, 1.10), (4.79, 1.115)], u0=su0, u1=su1, seg=ns if curvo else 2)
        if curvo:      # mensole scolpite sotto la seduta, un gradino d'appoggio per i piedi
            for q in np.linspace(.06, .94, 7): [f_('marmo', p, n, tuple(x*.96 for x in MA), OM) for p, n in [([B(q+e*.011, 5.16, .012), B(q+e*.011, 5.23, .40), B(q+e*.011, 5.16, .40)]+[B(q+e*.011, 5.16, .2)], np.subtract(B(q+e, 6, 0), B(q, 6, 0))) for e in (-1, 1)]+[([B(q-.011, 5.165, .06), B(q+.011, 5.165, .06), B(q+.011, 5.235, .40), B(q-.011, 5.235, .40)], verso(B, q))]]
        # -- volta a crociera: cielo stellato, costoloni, chiave
        n = 16; W_ = -np.cos(np.pi*np.arange(n+1)/n); r0, r1 = RI-.02, 7.56; rr = lambda v: r0+(r1-r0)*(v+1)/2; mt, a0, b0, a1, b1 = atl('stelle')
        hu = lambda u: IMP+FR*math.sqrt(max(0, 1-u*u)); P = lambda u, v, reg, d=0: B((u+1)/2, rr(v), (hu(u) if reg == 0 else hu(v))+d)
        def nor(u, v, reg):
            e = 1e-3; u, v = min(.995, max(-.995, u)), min(.995, max(-.995, v)); k = np.cross(np.subtract(P(u+e, v, reg), P(u-e, v, reg)), np.subtract(P(u, v+e, reg), P(u, v-e, reg))); k = k/np.linalg.norm(k); return tuple(k if k[1] < 0 else -k)
        spec = lambda x: abs(((x*1.0) % 2)-1); uvs = lambda u, v: (a0+(a1-a0)*(.02+.96*spec((u+1)*(1 if not curvo else 1.0))), b0+(b1-b0)*(.02+.96*(v+1)/2))
        for i in range(n):
            for j in range(n):
                q = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]
                if (i < n/2) != (j < n/2): q = q[1:]+q[:1]
                for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                    X = [(W_[a], W_[b]) for a, b in t]; cu, cv = np.mean(X, 0); reg = 0 if abs(cu) < abs(cv) else 1; p = [P(u, v, reg) for u, v in X]; nn = [nor(u, v, reg) for u, v in X]; uu = [uvs(u, v) for u, v in X]
                    if np.dot(np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0])), nn[0]) < 0: p, nn, uu = p[::-1], nn[::-1], uu[::-1]
                    m.tri(mt, *p, BI, OM, tuple(nn), uu)
        for i in range(0, n, 2):      # dorso della volta, chiude la vista da lontano
            for j in range(0, n, 2): X = [(W_[i], W_[j]), (W_[i+2], W_[j]), (W_[i+2], W_[j+2]), (W_[i], W_[j+2])]; f_('calce', [P(u, v, 0 if abs(u) < abs(v) else 1, .16) for u, v in X], (0, -1, 0), (.42, .47, .58), OM)
        for e in (-1, 1):             # costoloni diagonali a toro
            def cos_(w, t, e=e): u = -math.cos(math.pi*w); p = np.array(P(u*.995, e*u*.995, 0)); k = math.cos(2*math.pi*t); l = math.sin(2*math.pi*t); d = np.subtract(P(.1, -e*.1, 0), P(-.1, e*.1, 0)); d[1] = 0; d = d/np.linalg.norm(d); return tuple(p+d*.065*l+np.array([0, -.03-.06*k, 0]))
            q = np.array(cos_(.5, .0)); k = np.cross(np.subtract(cos_(.51, 0), q), np.subtract(cos_(.5, .01), q)); m.superficie('marmo', cos_, 22, 8, tuple(x*.93 for x in MA), OM, inv=k[1] > 0)
        z = B(.5, rr(0), 0); m.tornito('marmo', (z[0], z[2]), [(0, y0+IMP+FR-.20), (.07, y0+IMP+FR-.19), (.10, y0+IMP+FR-.16), (.17, y0+IMP+FR-.13), (.19, y0+IMP+FR-.08), (.19, y0+IMP+FR-.02), (.12, y0+IMP+FR+.02)], 20, MA, OM)
        if c in (1, 3, 5): pass
        # -- arcata sul mare: ghiera di conci bianchi e neri, muro a fasce, cornice
        x0 = dx(.43); xe = lambda t: .5-(.5-x0)*math.cos(t); K = 21; an = .31; NS = 2
        for k in range(K):
            co = MA if k % 2 == 0 else NERO
            for j in range(NS):
                t0, t1 = math.pi*(k+j/NS)/K, math.pi*(k+(j+1)/NS)/K; I = lambda t: (xe(t), IMP+FR*math.sin(t)); O = lambda t: (.5-(.5-x0+dx(an))*math.cos(t), IMP+(FR+an)*math.sin(t)); tm = (t0+t1)/2
                for r, d in ((8.09, 1), (7.51, -1)): f_('marmo', [B(*(I(t0)[0], r, I(t0)[1])), B(I(t1)[0], r, I(t1)[1]), B(O(t1)[0], r, O(t1)[1]), B(O(t0)[0], r, O(t0)[1])], verso(B, I(tm)[0], d), co, -1 if d > 0 else OM)
                f_('marmo', [B(I(t0)[0], 7.51, I(t0)[1]), B(I(t1)[0], 7.51, I(t1)[1]), B(I(t1)[0], 8.09, I(t1)[1]), B(I(t0)[0], 8.09, I(t0)[1])], np.subtract(B(.5, 7.8, IMP), B(I(tm)[0], 7.8, I(tm)[1])), co, .85)
                for r, d in ((8.09, 8.04), (7.51, 7.56)): f_('marmo', [B(O(t0)[0], r, O(t0)[1]), B(O(t1)[0], r, O(t1)[1]), B(O(t1)[0], d, O(t1)[1]), B(O(t0)[0], d, O(t0)[1])], np.subtract(B(O(tm)[0], 7.8, O(tm)[1]), B(.5, 7.8, IMP)), co, -1)
        X = sorted(set([0, 1]+[.5-(.5-x0+dx(an))*math.cos(math.pi*k/24) for k in range(25)])); e_ = .5-x0+dx(an); yo = lambda u: IMP+(FR+an)*math.sqrt(max(0, 1-((u-.5)/e_)**2)); TOP = 5.34
        for a, b in zip(X, X[1:]):
            for r, d in ((8.04, 1), (7.56, -1)): f_('strisce', [B(a, r, yo(a)), B(b, r, yo(b)), B(b, r, TOP), B(a, r, TOP)], verso(B, (a+b)/2, d), BI, -1 if d > 0 else OM)
        fascia([(8.04, 5.16), (8.08, 5.17), (8.10, 5.21), (8.17, 5.26), (8.20, 5.30), (8.30, 5.33), (8.34, 5.40), (8.34, 5.46), (8.0, 5.47)], ao=-1)
        for q in np.linspace(0, 1, int(L/.42)+1)[:-1]+.5/int(L/.42): w = dx(.055); [f_('marmo', p, nn, MA, -1) for p, nn in (([B(q-w, 8.05, 5.04), B(q+w, 8.05, 5.04), B(q+w, 8.17, 5.22), B(q-w, 8.17, 5.22)], verso(B, q, 1, -.6)), ([B(q-w, 8.04, 5.04), B(q-w, 8.17, 5.22), B(q-w, 8.04, 5.24), B(q-w, 8.04, 5.1)], np.subtract(B(q-1, 8, 0), B(q, 8, 0))), ([B(q+w, 8.04, 5.04), B(q+w, 8.17, 5.22), B(q+w, 8.04, 5.24), B(q+w, 8.04, 5.1)], np.subtract(B(q+1, 8, 0), B(q, 8, 0))))]
        # -- tetto
        ks = 5 if curvo else 1
        for k in range(ks): a, b = k/ks, (k+1)/ks; rf.falda(m, B(a, 8.52, 5.42), B(b, 8.52, 5.42), B(a, 4.76, 6.26), B(b, 4.76, 6.26), 900+c*10+k, sag=.0 if curvo else .02, smosse=.12); f_('legno', [B(a, 8.30, 5.38), B(b, 8.30, 5.38), B(b, 8.52, 5.34), B(a, 8.52, 5.34)], (0, -1, 0), LEG, .7)
        fascia([(4.80, 6.20), (4.93, 6.22), (4.93, 6.32), (4.80, 6.37)], 'marmov', MA, -1)
        # -- parapetto con specchiature d'ardesia e cimasa consumata dai gomiti; nelle campate dritte resta il passaggio alla terrazza
        tr = [(dx(.40), 1-dx(.40))] if curvo else ([(.07, .58)] if c == 0 else [(.42, .93)])
        for a, b in tr:
            sg = max(1, round((b-a)*ns)); Lp = (b-a)*L; ao = -1
            fascia([(8.0, -.02), (8.0, .10), (7.97, .13), (7.97, .80), (8.0, .83), (8.04, .86), (8.04, .94), (8.02, .965), (7.58, .955), (7.56, .93), (7.56, .86), (7.60, .83), (7.63, .80), (7.63, .012)], u0=a, u1=b, seg=sg)
            for q, d in ((a, -1), (b, 1)): f_('marmo', [B(q, 7.63, 0), B(q, 7.97, 0), B(q, 7.97, .86), B(q, 7.63, .86)], np.subtract(B(q+d, 7, 0), B(q, 7, 0)), MA, ao); f_('marmo', [B(q, 7.56, .86), B(q, 8.04, .86), B(q, 8.02, .96), B(q, 7.58, .955)], np.subtract(B(q+d, 7, 0), B(q, 7, 0)), MA, ao)
            np_ = int(Lp/1.05)
            for k in range(np_):
                p0, p1 = a+(b-a)*(k+.10)/np_, a+(b-a)*(k+.90)/np_; pm = (p0+p1)/2; w = dx(.05)
                for r, d in ((7.97, 1), (7.63, -1)):
                    f_('lavagna', [B(p0, r+d*.004, .22), B(p1, r+d*.004, .22), B(p1, r+d*.004, .72), B(p0, r+d*.004, .72)], verso(B, pm, d), (.92, .95, 1.), -1 if d > 0 else OM)
                    for s0, s1, h0, h1 in ((p0, p1, .19, .24), (p0, p1, .70, .75), (p0-w*.4, p0+w*.6, .19, .75), (p1-w*.6, p1+w*.4, .19, .75)): f_('marmo', [B(s0, r+d*.022, h0), B(s1, r+d*.022, h0), B(s1, r+d*.022, h1), B(s0, r+d*.022, h1)], verso(B, pm, d), MA, -1 if d > 0 else OM)
                    R_ = .15; pt = [(pm+dx(R_)*math.cos(z)*(1.0 if z_ % 2 == 0 else .62), .47+R_*math.sin(z)*(1.0 if z_ % 2 == 0 else .62)) for z_, z in enumerate(np.linspace(0, 2*math.pi, 17)[:-1])]
                    for (x_, y_), (x2, y2) in zip(pt, pt[1:]+pt[:1]): t = [B(pm, r+d*.03, .47), B(x_, r+d*.012, y_), B(x2, r+d*.012, y2)]; t = t if np.dot(np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0])), verso(B, pm, d)) > 0 else t[::-1]; m.tri('marmo', *t, MA, -1 if d > 0 else OM)
        # -- vescovi: due per campata curva, entro edicole sopra il sedile
        if curvo:
            for h, q in enumerate((.27, .73)):
                o = B(q, 4.80, 0); v = verso(B, q); v = (v[0], v[2]); u_ = (v[1], -v[0]); E = interno.Duomo(m, telaio((o[0], y0+0, o[2]), u_, v), y0); X = E.scatola; ao = OM; i = (c-1)*2+h; sc_ = lambda *z, col=MA: X('marmo', *z, col, ao)
                sc_(-.56, .56, 1.10, 1.18, 0, .27); sc_(-.52, .52, 1.18, 1.24, 0, .23); sc_(-.41, .41, 1.24, 2.98, 0, .022, col=(.20, .23, .27))
                for e in (-1, 1): sc_(*sorted((e*.41, e*.53)), 1.24, 2.86, 0, .15); sc_(*sorted((e*.395, e*.545)), 1.24, 1.33, 0, .17); sc_(*sorted((e*.385, e*.555)), 2.80, 2.92, 0, .18); [sc_(*sorted((e*(.445+z*.025), e*(.457+z*.025))), 1.42, 2.70, .15, .156, col=(.62, .60, .56)) for z in (0, 1, 2)]
                sc_(-.55, .55, 2.92, 2.99, 0, .17); sc_(-.60, .60, 2.99, 3.06, 0, .23)
                for z in range(12):      # lunetta a conchiglia e ghiera
                    t0, t1 = math.pi*z/12, math.pi*(z+1)/12; pp = lambda R, t, d: E.F(R*math.cos(t), 3.06+R*math.sin(t), d); k = 1 if z % 2 else .82
                    E._f('marmo', [pp(.02, t0, .05), pp(.44, t0, .10), pp(.44, (t0+t1)/2, .055), pp(.02, t1, .05)], E.n(0, 1), tuple(x*k for x in MA), ao); E._f('marmo', [pp(.02, t0, .05), pp(.44, (t0+t1)/2, .055), pp(.44, t1, .10), pp(.02, t1, .05)], E.n(0, 1), tuple(x*k*.95 for x in MA), ao)
                    E._f('marmo', [pp(.43, t0, .17), pp(.53, t0, .17), pp(.53, t1, .17), pp(.43, t1, .17)], E.n(0, 1), MA, ao); E._f('marmo', [pp(.53, t0, .17), pp(.53, t1, .17), pp(.53, t1, 0), pp(.53, t0, 0)], np.subtract(pp(1, t0, 0), pp(0, t0, 0)), MA, ao); E._f('marmo', [pp(.43, t0, .17), pp(.43, t1, .17), pp(.43, t1, .04), pp(.43, t0, .04)], np.subtract(pp(0, t0, 0), pp(1, t0, 0)), MA, ao)
                G = lambda x, y, d, E=E: E.F(x, y, .045+d); sx = AD.destra(E, (0, 1)); fl = i in (4, 6); AD.rilievo(E, 'vescovi1' if i % 2 == 0 else 'vescovi2', G, .80, 1.60, 1.25, .19, .0145, r=((i//2 % 3)/3+.004, .0, (i//2 % 3+1)/3-.004, 1), sfuma=2, sx=sx*(-1 if fl else 1))

    # -- arconi trasversali, cinque colonne grosse, semicolonne al muro
    for c in range(7):
        B, u = (CA[c], 0) if c < 6 else (CA[5], 1); fin = c in (0, 6); w = .20; Lm = lung(B, 6.2)
        S_ = lambda x, r, y: (lambda p, q: tuple(np.array(p)+(np.array(q))*x))(B(u, r, y), (lambda t: t/np.linalg.norm(t))(np.subtract(B(u+.01, r, 0), B(u-.01, r, 0))))
        x0, x1 = (-w, w) if not fin else ((0, .30) if c == 0 else (-.30, 0)); fr = FR-.15; ce, mz = (RI+7.56)/2, (7.56-RI)/2
        for k in range(13):
            for j in range(2):
                t0, t1 = math.pi*(k+j/2)/13, math.pi*(k+(j+1)/2)/13; co = MA if k % 2 == 0 else NERO; pt = lambda x, t, up=0: S_(x, ce-mz*math.cos(t), IMP+(fr+up)*math.sin(t)+(.0 if up == 0 else 0)); tm = (t0+t1)/2
                f_('marmo', [pt(x0, t0), pt(x1, t0), pt(x1, t1), pt(x0, t1)], np.subtract(S_(0, ce, IMP), pt(0, tm)), co, OM)
                for x, d in ((x0, -1), (x1, 1)): f_('marmo', [pt(x, t0), pt(x, t1), pt(x, t1, .22), pt(x, t0, .22)], np.subtract(S_(d, 6, 0), S_(0, 6, 0)), co, OM)
        if not fin:
            p = S_(0, RE, 0); a = lambda pp: (((pp[0]+14.5)*.671+(pp[2]+14.5)*.742), ((pp[0]+14.5)*.742-(pp[2]+14.5)*.671)); A_, B_ = a(p); T = lambda rc, h0, h1, q: [(rc+q*math.sin(math.pi*k/8), h0+(h1-h0)*(1-math.cos(math.pi*k/8))/2) for k in range(9)]
            pr = [(.56, -.02), (.56, .13), (.545, .145)]+T(.47, .145, .27, .07)+[(.465, .285)]+[(.465-.04*math.sin(math.pi*k/6), .285+.075*k/6) for k in range(1, 7)]+T(.425, .37, .455, .045)+[(.42, .47)]+[(.385+.035*(1-k/5)**2, .47+.09*k/5) for k in range(1, 6)]+[(.385-.035*t**1.7, .56+1.85*t) for t in np.linspace(0, 1, 10)[1:]]+T(.352, 2.42, 2.49, .035)
            m.tornito('marmo', (p[0], p[2]), [(r, y0+y) for r, y in pr], 48, MA, -1); D.capitello(A_, B_, 2.48, IMP-2.48+.015, .345, .43, MA, -1)
            p = S_(0, RI+.10, 0); A_, B_ = a(p); m.tornito('marmo', (p[0], p[2]), [(r, y0+y) for r, y in [(.20, 1.10), (.20, 1.18)]+T(.165, 1.18, 1.25, .035)+[(.145, 1.27), (.135, 2.74)]+T(.135, 2.74, 2.78, .018)], 20, MA, OM); D.capitello(A_, B_, 2.78, .33, .135, .20, MA, OM)
    for e in (-1, 1):      # lesene contro la testata delle navatelle
        for b0, b1 in ((7.50, 8.10), (4.80, 5.05)): lo, hi = sorted((e*b0, e*b1)); [sc('marmo', U1, U1+d, h0, h1, lo-o, hi+o, MA, -1 if b0 > 6 else OM) for d, h0, h1, o in ((.34, 0, .30, .04), (.28, .30, 2.82, 0), (.33, 2.82, 2.90, .03), (.38, 2.90, IMP, .06))]

    porta_coro(D, m, F, sc, f_); terrazza(D, m, F, y0, sc, f_, g); arredo(D, m, F, y0, CA, sc, f_, g)

def battente(D, a, b0, b1, y, h, verso, ao=-1):
    """porta a due battenti di noce con specchi, chiodi e anelli, su un piano ad a costante"""
    sc = D.scatola; s = lambda d0, d1: sorted((a+verso*d0, a+verso*d1)); bm = (b0+b1)/2
    for x0, x1 in ((b0, bm-.006), (bm+.006, b1)):
        sc('legno', *s(0, .035), y+.01, y+h, x0, x1, LEG, ao); w = (x1-x0-.10)/1
        for k in range(4): z0, z1 = y+.10+k*(h-.14)/4, y+.04+(k+1)*(h-.14)/4; sc('legno', *s(.035, .055), z0, z1, x0+.07, x1-.07, tuple(q*.86 for q in LEG), ao); sc('legno', *s(.055, .068), z0+.05, z1-.05, x0+.12, x1-.12, LEG, ao)
        for z in (y+.30, y+h-.35): sc('ferro', *s(.035, .062), z, z+.05, x0, x1-.05, FE, ao)
    for e in (-1, 1): sc('ferro', *s(.068, .10), y+1.0, y+1.10, bm+e*.10-.02, bm+e*.10+.02, FE, ao)

def scala(sc, mat_b0, mat_b1, lungo, x0, y1, n, alz, ped, dirz, col=MA, sponde=True, fondo=-2.6):
    """rampa: parte da x0 a quota y1 e scende di n alzate verso dirz. lungo='a' o 'b' = asse della corsa; mat_b0..b1 = larghezza"""
    def box(m_, p0, p1, h0, h1, q0, q1, c=col): p0, p1 = sorted((p0, p1)); sc(m_, p0, p1, h0, h1, q0, q1, c, -1) if lungo == 'a' else sc(m_, q0, q1, h0, h1, p0, p1, c, -1)
    g = random.Random(int(x0*31+mat_b0*7))
    for k in range(n-1):
        h = y1-(k+1)*alz; x = x0+dirz*k*ped; q = mat_b0
        while q < mat_b1-.02: w = min(mat_b1-q, g.uniform(.9, 1.5)); w = mat_b1-q if mat_b1-q-w < .4 else w; c = g.uniform(.84, 1.0); box('marmov', x-dirz*.02, x+dirz*(ped+.03)+g.uniform(-.008, .008), h-.06, h+g.uniform(-.006, .002), q+.003, q+w-.003, tuple(z*c for z in col)); q += w
        box('pietra', x, x+dirz*ped, fondo, h-.055, mat_b0+.01, mat_b1-.01, PI)
    if sponde:
        for q in (mat_b0-.30, mat_b1):
            for k in range(n): h = y1-k*alz; x = x0+dirz*(k-1)*ped if k else x0; box('pietra', x, x+dirz*ped, fondo, h+.62, q, q+.30, PI) if k else None; box('marmov', x, x+dirz*(ped+.02), h+.62, h+.71, q-.04, q+.34) if k else None

def porta_coro(D, m, F, sc, f_):
    """porta dal presbiterio (piu' alto di sette gradini) alla loggia, sui due lati"""
    H = 1.19
    for e in (-1, 1):
        lo, hi = sorted((e*5.45, e*6.85)); A = U1
        sc('marmo', A, A+.95, 0, H, lo-.12, hi+.12, MA, OM)
        for k in range(6): h = H-(k+1)*.17; sc('marmo', A+.95+k*.29-.02, A+.95+(k+1)*.29, 0, h, lo-.12+.004*k, hi+.12, tuple(q*(.92+.05*(k % 2)) for q in MA), OM)
        for q in ((lo-.24, lo-.12), (hi+.12, hi+.24)):      # sponde a scendere
            for k in range(6): sc('marmo', A+.95+k*.29, A+.95+(k+1)*.29, 0, H-(k+1)*.17+.20, *q, MA, OM)
            sc('marmo', A, A+.95, 0, H+.20, *q, MA, OM)
        l2, h2 = lo+.18, hi-.18; battente(D, A+.01, l2, h2, H, 2.0, 1, OM)
        for q in ((l2-.17, l2), (h2, h2+.17)): sc('marmo', A, A+.12, H, H+2.0, *q, MA, OM); sc('marmo', A, A+.15, H, H+.14, q[0]-.015, q[1]+.015, MA, OM)
        sc('marmo', A, A+.13, H+2.0, H+2.17, l2-.17, h2+.17, MA, OM); D.scatola('marmo', A, A+.20, H+2.17, H+2.25, l2-.23, h2+.23, MA, OM)
        n = (1, 0); G = AD.piano(D, A+.005, (lo+hi)/2, n); AD.rilievo(D, 'foglie', G, 1.0, .12, H+2.025, .02, .012, sx=AD.destra(D, n)) if 0 else None

def terrazza(D, m, F, y0, sc, f_, g):
    """terrazza dei canonici: pavimento, basamento a scarpa col cordone, parapetti, due rampe verso terra"""
    BT, AT = 11.2, 60.5; rampe = {-1: (54.4, 57.0), 1: (50.4, 53.0)}
    for e in (-1, 1): f_('selciato', [F(48, .004, e*8.0), F(AT, .004, e*8.0), F(AT, .004, e*BT), F(48, .004, e*BT)], (0, 1, 0), (.92,)*3, -1); f_('selciato', [F(55, .003, e*2), F(AT, .003, e*2), F(AT, .003, e*8.0), F(55, .003, e*8.0)], (0, 1, 0), (.92,)*3, -1)
    # scarpa e cordone
    def faccia(p, q, n, s0=0, s1=0):
        p, q, n = (np.array(z, float) for z in (p, q, n)); t = (q-p)/np.linalg.norm(q-p); sp = .62; pr = [(0, -.30), (sp*.45, -1.5), (sp, -3.0), (sp+.5, -6.5)]
        for (d0, h0), (d1, h1) in zip(pr, pr[1:]): a = [p+n*d0-t*s0*d0, q+n*d0+t*s1*d0, q+n*d1+t*s1*d1, p+n*d1-t*s0*d1]; f_('pietra', [F(z[0], h, z[1]) for z, h in zip(a, (h0, h0, h1, h1))], np.array(D.n(*n))+np.array([0, .2, 0]), PI, -1)
        for k in range(6): a0, a1 = (-math.pi/2+math.pi*k/6), (-math.pi/2+math.pi*(k+1)/6); z = [(p-t*s0*.05, a0), (q+t*s1*.05, a0), (q+t*s1*.05, a1), (p-t*s0*.05, a1)]; f_('marmov', [F(*(lambda w: (w[0], -.24+.085*math.sin(a), w[1]))(b+n*.085*math.cos(a))) for b, a in z], np.array(D.n(*n))*math.cos((a0+a1)/2)+np.array([0, math.sin((a0+a1)/2), 0]), MA, -1)
    for e in (-1, 1): a0 = 52.45 if e < 0 else 48.0; faccia((a0, e*BT), (AT, e*BT), (0, e), 0, 1)
    faccia((AT, -BT), (AT, BT), (1, 0), 1, 1)
    for k in range(24):      # la scarpa gira anche sotto l'emiciclo
        t0, t1 = -math.pi/2+math.pi*k/24, -math.pi/2+math.pi*(k+1)/24; q = lambda t, r, y: F(UC+r*math.cos(t), y, r*math.sin(t)); n = np.array(D.n(math.cos((t0+t1)/2), math.sin((t0+t1)/2)))
        for (r0, h0), (r1, h1) in (((8.0, 0), (8.0, -.32)), ((8.0, -.32), (8.35, -1.7)), ((8.35, -1.7), (8.75, -3.4)), ((8.75, -3.4), (9.1, -9))): f_('pietra', [q(t0, r0, h0), q(t1, r0, h0), q(t1, r1, h1), q(t0, r1, h1)], n+np.array([0, .1, 0]), PI, -1)
        for i in range(5): a0, a1 = -math.pi/2+math.pi*i/5, -math.pi/2+math.pi*(i+1)/5; f_('marmov', [q(t0, 8+.085*math.cos(a0), -.24+.085*math.sin(a0)), q(t1, 8+.085*math.cos(a0), -.24+.085*math.sin(a0)), q(t1, 8+.085*math.cos(a1), -.24+.085*math.sin(a1)), q(t0, 8+.085*math.cos(a1), -.24+.085*math.sin(a1))], n*math.cos((a0+a1)/2)+np.array([0, math.sin((a0+a1)/2), 0]), MA, -1)
    # parapetti
    def para(lungo, fisso, a, b):
        k = max(1, round((b-a)/1.3)); bx = lambda M, p0, p1, h0, h1, o0, o1, c: sc(M, p0, p1, h0, h1, o0, o1, c, -1) if lungo == 'a' else sc(M, o0, o1, h0, h1, p0, p1, c, -1); bx('pietra', a, b, -.02, .72, fisso-.17, fisso+.17, PI)
        for i in range(k): c = g.uniform(.84, 1); bx('marmov', a+(b-a)*i/k+.004, a+(b-a)*(i+1)/k-.004, .72, .83+g.uniform(-.008, .008), fisso-.225, fisso+.225, tuple(z*c for z in MA))
    def pilastro(a, b): sc('marmov', a-.23, a+.23, -.02, .95, b-.23, b+.23, MA, -1); sc('marmov', a-.28, a+.28, .95, 1.04, b-.28, b+.28, MA, -1)
    for e in (-1, 1):
        r0, r1 = rampe[e]; a0 = 52.7 if e < 0 else 48.1; fb = e*(BT-.18); para('a', fb, a0, r0-.23); para('a', fb, r1+.23, AT-.18); para('b', AT-.18, *sorted((e*3.35, e*(BT-.35))))
        for a in (r0-.1, r1+.1, AT-.2): pilastro(a, fb)
        scala(sc, r0+.13, r1-.13, 'b', e*BT, 0, 8, .175, .32, e)

def vaso(D, m, a, b, y, r, g, alto=False):
    """vaso di terracotta con pianta: agrumi tondi o erbe"""
    p = D.F(a, 0, b); c = (p[0], p[2]); Y = D.y0+y; h = r*1.55; k = g.uniform(.85, 1.1); TC = (.74*k, .43*k, .29*k); m.tornito('marmo', c, [(r*.62, Y), (r*.66, Y+.02), (r*.92, Y+h*.62), (r*.95, Y+h*.82), (r*1.08, Y+h*.84), (r*1.10, Y+h*.98), (r*1.0, Y+h), (r*.93, Y+h*.93), (0, Y+h*.93)], 20, TC, -1)
    return (p[0], Y+h*.9, p[2], r)

PIANTE = []
def arredo(D, m, F, y0, CA, sc, f_, g):
    """segni d'uso: leggio con libro, panche, lanterne, vasi"""
    for c in (1, 2, 3, 4):       # lanterne di ferro alla chiave
        p = CA[c](.5, (4.78+7.56)/2, 0); a, b = ((p[0]+14.5)*.671+(p[2]+14.5)*.742), ((p[0]+14.5)*.742-(p[2]+14.5)*.671); t = IMP+FR-.19; l = 2.95; q = lambda *z, col=FE, M='ferro': sc(M, *z, col, OM)
        q(a-.008, a+.008, l+.40, t, b-.008, b+.008); q(a-.13, a+.13, l, l+.02, b-.13, b+.13); q(a-.13, a+.13, l+.32, l+.34, b-.13, b+.13); q(a-.07, a+.07, l+.34, l+.40, b-.07, b+.07); q(a-.025, a+.025, l+.02, l+.16, b-.025, b+.025, col=(.92, .86, .70), M='marmo')
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): q(a+i*.12-.01, a+i*.12+.01, l+.02, l+.32, b+j*.12-.01, b+j*.12+.01)
    def panca(E, L=1.3):
        X = E.scatola; X('legno', -L/2, L/2, .41, .455, -.17, .17, LEG, OM); [X('legno', e*(L/2-.16)-.03, e*(L/2-.16)+.03, .012, .41, -.14, .14, LEG, OM) for e in (-1, 1)]; X('legno', -L/2+.14, L/2-.14, .20, .27, -.02, .02, LEG, OM)
    def locale(c, u, r): p = CA[c](u, r, 0); v = np.subtract(CA[c](u, r+1, 0), p); return interno.Duomo(m, telaio((p[0], y0, p[2]), (v[2], -v[0]), (v[0], v[2])), y0)
    panca(locale(2, .30, 7.25)); panca(locale(4, .62, 7.25)); E = locale(3, .24, 6.9); X = E.scatola      # tavolo da scrittura rivolto al mare
    X('legno', -.62, .62, .74, .785, -.34, .34, LEG, OM); [X('legno', x-.035, x+.035, .012, .74, z-.035, z+.035, LEG, OM) for x in (-.54, .54) for z in (-.27, .27)]; X('legno', -.54, .54, .63, .74, -.29, -.26, LEG, OM); X('legno', -.54, .54, .63, .74, .26, .29, LEG, OM)
    G = lambda x, v, d: E.F(x-.08, .80+.24*v+d, .20-v); AD.libro(E, G, .19, .26, .03); X('legno', -.27, .11, .785, .80, -.08, .21, LEG, OM)
    p = E.F(.36, 0, .05); m.tornito('ferro', (p[0], p[2]), [(.03, y0+.785), (.035, y0+.80), (.03, y0+.84), (.02, y0+.845), (.018, y0+.80), (0, y0+.80)], 12, FE, OM); E2 = locale(3, .24, 6.25); X = E2.scatola; X('legno', -.21, .21, .44, .48, -.18, .18, LEG, OM); [X('legno', x-.025, x+.025, .012, .44, z-.025, z+.025, LEG, OM) for x in (-.16, .16) for z in (-.13, .13)]
    PIANTE.clear()
    for a, b, r in ((58.9, -9.9, .30), (59.2, -5.6, .24), (59.2, 5.6, .24), (58.9, 9.9, .30), (53.6, -10.4, .26), (49.0, 10.3, .28), (54.3, 10.3, .22)): PIANTE.append(vaso(D, m, a, b, .004, r, g))
    import json, os; json.dump([[x+g.gauss(0, r*.35), y, z+g.gauss(0, r*.35), g.uniform(.5, .8)*r/.26, g.uniform(0, 6.28), 4] for x, y, z, r in PIANTE for _ in range(4)], open(os.path.join(os.environ['SAVONA_TMP'], 'vasi.json'), 'w'))

def chiostro(m, F, y0, a0, a1, b0, b1, y, alto, lati, D):
    """muri perimetrali delle gallerie: senza, i tetti restavano a sbalzo. lati = {'a0'|'a1'|'b0': [(centro porta, larghezza)]}"""
    TOP = y+alto+1.62; S = .42; rg = random.Random(int(a0*7+a1))
    for lato, porte in lati.items():
        lungo_a = lato == 'b0'; fisso = dict(a0=a0, a1=a1, b0=b0)[lato]; est = dict(a0=-1, a1=1, b0=1)[lato]; p, q = (a0, a1) if lungo_a else sorted((b0, b1))
        bx = lambda M, s0, s1, h0, h1, d0, d1, c, ao=-1: (lambda z: D.scatola(M, s0, s1, h0, h1, *z, c, ao) if lungo_a else D.scatola(M, *z, h0, h1, s0, s1, c, ao))(sorted((fisso+est*d0, fisso+est*d1)))
        P = [(c-w/2, c+w/2) for c, w in porte]; x = p
        for s0, s1 in P+[(q, q)]:
            if s0-x > .05: bx('muratura', x, s0, -4.5, TOP, 0, S, PI); bx('pietra', x, s0, -4.5, y-.1, -.02, S+.10, PI)
            if s1 > s0:
                bx('muratura', s0, s1, y+2.35, TOP, 0, S, PI); bx('pietra', s0, s1, -4.5, y, 0, S+.02, PI); bx('marmov', s0, s1, y, y+.02, -.05, S+.06, MA)
                for e, z in ((-1, s0), (1, s1)): bx('marmov', *sorted((z, z+e*.20)), y, y+2.35, -.04, S+.06, MA)
                bx('marmov', s0-.28, s1+.28, y+2.35, y+2.60, -.05, S+.07, MA); bx('marmov', s0-.34, s1+.34, y+2.60, y+2.68, -.09, S+.13, MA)
                bx('legno', s0+.02, s0+.07, y+.02, y+2.33, -(s1-s0)+.02, .04, LEG)      # battente aperto verso la galleria
            x = s1
        k = max(1, round((q-p)/.9))
        for i in range(k): c = rg.uniform(.80, .98); bx('marmov', p+(q-p)*i/k+.004, p+(q-p)*(i+1)/k-.004, TOP, TOP+.10+rg.uniform(-.01, .01), -.10, S+.09, tuple(z*c for z in MA))
