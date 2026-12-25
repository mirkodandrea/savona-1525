"""Decorazione e arredi interni della cattedrale. Pitture, soffitto, vetrate, altari minori: ipotesi.
Coro, polittico, pulpito, fonte, transenne, crocifisso: pezzi autentici, vedi RIFERIMENTI.md."""
import math, random
import numpy as np
from maglia import *
import arredi_duomo as AD
CAL = (.98, .93, .82); MA = (.95, .92, .86); ROSSO = (.62, .24, .19); NERO = (.13, .14, .14); LEG = (.70, .50, .34); NOCE = (.34, .20, .12)
HL, HC, W, N, U1, UC = 8.6, 15.2, 10.0, 4.7, 48.0, 53.0
US = [3.8+5.0*i for i in range(9)]

class Duomo:
    def __init__(s, m, F, y0): s.m, s.F, s.y0, s.R = m, F, y0, random.Random(77); s.luci = []
    def n(s, a, b): F = s.F; p, q = F(a, 0, b), F(0, 0, 0); return (p[0]-q[0], 0, p[2]-q[2])
    # quadro su parete: asse 'a' (pareti laterali, b costante, verso dell'interno v=+-1) oppure 'b' (pareti di testa)
    def lato(s, nome, a0, a1, y0, y1, b, v, r=(0, 0, 1, 1), ao=.5):
        """parete a b costante; v = segno della normale lungo b"""
        F = s.F; i, j = (a0, a1) if v > 0 else (a1, a0); s._q(nome, F(i, y0, b), F(j, y0, b), F(j, y1, b), F(i, y1, b), s.n(0, v), r, ao)
    def testa(s, nome, b0, b1, y0, y1, a, v, r=(0, 0, 1, 1), ao=.5):
        F = s.F; i, j = (b1, b0) if v > 0 else (b0, b1); s._q(nome, F(a, y0, i), F(a, y0, j), F(a, y1, j), F(a, y1, i), s.n(v, 0), r, ao)
    def _q(s, nome, a, b, c, d, n, r, ao):
        k = np.cross(np.subtract(b, a), np.subtract(d, a))
        if np.dot(k, n) < 0: a, b, c, d = b, a, d, c     # guardata di fronte la sinistra resta a sinistra
        s.m.quadro(nome, a, b, c, d, None, (1, 1, 1), ao, r)
    def _vena(s, asse):
        """materiale di noce con la vena lungo l'asse del pezzo, riferito agli assi della cattedrale"""
        if asse == 'y': return 'noce_v'
        d = s.n(1, 0) if asse == 'a' else s.n(0, 1); return 'noce_a' if abs(d[0]*.671+d[2]*.742) > .7 else 'noce_b'
    def scatola(s, mat, a0, a1, y0, y1, b0, b1, col=MA, ao=.5):
        if mat == 'legno':
            L = dict(a=abs(a1-a0), y=abs(y1-y0), b=abs(b1-b0)); mat = s._vena(max(L, key=L.get)); k = .86+.28*((abs(a0*7.13+y0*3.71+b0*5.19)*13.7) % 1); q = .95+.10*((abs(a1*3.3+b1*9.7)*11.3) % 1); col = (col[0]*k, col[1]*k*q, col[2]*k*q*q)
        s.m.box(mat, s.F, a0, a1, y0, y1, b0, b1, col, ao, True)
    def modanatura(s, mat, a0, a1, b, v, y, prof, col=MA, ao=.5):
        """cornice lungo a: profilo [(sporgenza, dy)]"""
        F = s.F; mat = s._vena('a') if mat == 'legno' else mat
        for (d0, h0), (d1, h1) in zip(prof, prof[1:]):
            q = [F(a0, y+h0, b+v*d0), F(a1, y+h0, b+v*d0), F(a1, y+h1, b+v*d1), F(a0, y+h1, b+v*d1)]; k = np.cross(np.subtract(q[1], q[0]), np.subtract(q[3], q[0])); t = np.add(np.array(s.n(0, v))*(h1-h0), [0, -(d1-d0), 0]); s.m.quad(mat, *(q if np.dot(k, t) >= 0 else q[::-1]), col, ao)
    CORNICE = [(0, 0), (.05, .0), (.05, .05), (.09, .09), (.14, .13), (.14, .17), (.20, .20), (.20, .25), (0, .27)]
    def colonna(s, a, b, col=MA, ao=.5):
        """base attica su plinto, fusto monolitico con entasi, collarino"""
        Y = s.y0; c = s.F(a, 0, b); toro = lambda rc, y0, y1, g: [(rc+g*math.sin(math.pi*k/8), y0+(y1-y0)*(1-math.cos(math.pi*k/8))/2) for k in range(9)]
        P = toro(.475, .22, .345, .075)+[(.468, .345), (.468, .365)]+[(.468-.045*math.sin(math.pi*.62*k/6), .365+.075*k/6) for k in range(1, 7)]+[(.440, .445), (.440, .460)]+toro(.425, .460, .545, .048)+[(.418, .545), (.418, .565)]+[(.386+.032*(1-k/5)**2, .565+.10*k/5) for k in range(1, 6)]
        P += [(.386-.034*t**1.7, .665+(4.285-.665)*t) for t in np.linspace(0, 1, 13)[1:]]+[(.366, 4.300), (.366, 4.312)]+toro(.358, 4.312, 4.38, .034); s.m.tornito('marmo', (c[0], c[2]), [(r, Y+y) for r, y in P], 44, col, ao)
    def capitello(s, a, b, y, h, r0, r1, col=MA, ao=.5):
        """capitello a foglie d'acanto scolpito in un solo blocco: campana, due ordini di foglie con punta rovesciata, caulicoli, volute, abaco a lati concavi"""
        m, F, Y = s.m, s.F, s.y0; NU = int(np.clip(r1*230, 48, 112)); NV = int(np.clip(h*62, 26, 46)); sm = lambda p, q, x: (lambda t: t*t*(3-2*t))(np.clip((x-p)/(q-p), 0, 1))
        t = np.arange(NU+1)*2*math.pi/NU; v = np.linspace(0, 1, NV+1); Tt, V = np.meshgrid(t, v); bell = r0*1.01+(r1*.90-r0*1.01)*V**2.6; ril = np.zeros_like(bell)
        for v0, v1, ph, amp in ((-.03, .50, 0, .15), (.0, .80, math.pi/8, .115)):
            u = (V-v0)/(v1-v0); d = np.abs((Tt-ph+math.pi/8) % (math.pi/4)-math.pi/8)/(math.pi/8); lob = .5+.5*np.abs(np.sin(math.pi*(3.1*u+.15))); lar = .98*(.70+.30*np.sin(math.pi*np.clip(u*1.05, 0, 1)))*(1-.62*sm(.74, 1.0, u))*(.80+.20*lob); q = d/np.maximum(lar, 1e-3)
            f = r1*amp*(.42+1.75*sm(.45, .98, u)**1.6)*(1-.42*q*q)*sm(1.02, .84, q)*sm(1.03, .965, u); nerv = np.exp(-(d/.07)**2); f = f*(1-.20*nerv*(u < .9)-.16*(.5+.5*np.cos(2*math.pi*(3.1*q+1.3*u)))*sm(.12, .3, q)); ril = np.where(u > 0, np.maximum(ril, f), ril)
        from scipy.ndimage import gaussian_filter as gf_; ril[:, -1] = ril[:, 0]; ril = gf_(ril[:, :-1], (.8, .9), mode=('nearest', 'wrap')); ril = np.c_[ril, ril[:, :1]]
        R_ = bell+ril; P = np.array([[F(a+R_[j, i]*math.cos(t[i]), y+.86*h*v[j], b+R_[j, i]*math.sin(t[i])) for i in range(NU+1)] for j in range(NV+1)], float)
        du = np.roll(P[:, :-1], -1, 1)-np.roll(P[:, :-1], 1, 1); du = np.concatenate([du, du[:, :1]], 1); N = np.cross(du, np.gradient(P, axis=0)); N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-12); C0 = np.array(F(a, 0, b)); est = P-C0; est[..., 1] = 0; inv = (N*est).sum(-1).mean() < 0; N = -N if inv else N
        omb = np.clip(.52+.62*ril/(r1*.20), .5, 1)
        for j in range(NV):
            for i in range(NU): k = ((j, i), (j, i+1), (j+1, i+1), (j+1, i)); k = k[::-1] if inv else k; o = float(omb[j:j+2, i:i+2].mean()); m.quad('marmo', *(tuple(P[q]) for q in k), tuple(e*o for e in col), ao, tuple(tuple(N[q]) for q in k))
        for k in range(4):      # caulicolo che sale dalla campana e si avvolge in voluta sotto lo spigolo dell'abaco
            tt = math.pi/4+k*math.pi/2; rq = h*.125; xc, yc = r1*1.17-rq*.55, y+h*.86-rq*1.02
            g_ = [(r1*.80, y+h*.50), (r1*.88, y+h*.62), (r1*.97, y+h*.74)]+[(xc+rq*(1-.80*w)*math.cos(math.pi*.62-w*2.6*2*math.pi), yc+rq*(1-.80*w)*math.sin(math.pi*.62-w*2.6*2*math.pi)) for w in np.linspace(0, 1, 40)]; g_ = np.array(g_); n_ = len(g_)-1; tg = np.gradient(g_, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]
            def g(u, w, tt=tt): i = min(int(round(u*n_)), n_); an = 2*math.pi*w; sp = .020*h/.72*(1-.45*u); la = .058*h/.72*(1-.30*u); x_ = g_[i][0]-tg[i][1]*sp*math.cos(an); y_ = g_[i][1]+tg[i][0]*sp*math.cos(an); e = la*math.sin(an); return F(a+x_*math.cos(tt)-e*math.sin(tt), y_, b+x_*math.sin(tt)+e*math.cos(tt))
            m.superficie('marmo', g, n_, 8, tuple(e*.94 for e in col), ao)
        K = 32; base, cima = [], []
        for k in range(K): t = 2*math.pi*k/K; q = abs(((t/(math.pi/2)) % 1)-.5)*2; r = r1*(1.10+.28*q**2.2); base.append((r, t))
        for (ra, ta), (rb, tb) in zip(base, base[1:]+base[:1]):
            A = lambda r, t, yy, e=0: F(a+(r+e)*math.cos(t), yy, b+(r+e)*math.sin(t)); y1, y2 = y+h*.86, y+h
            m.quad('marmo', A(rb, tb, y1), A(ra, ta, y1), A(ra, ta, y2, .03), A(rb, tb, y2, .03), col, ao); m.tri('marmo', A(ra, ta, y2, .03), F(a, y2, b), A(rb, tb, y2, .03), col, ao); m.tri('marmo', A(rb, tb, y1), F(a, y1, b), A(ra, ta, y1), col, ao)
    def archivolto(s, a0, a1, y, b, v, larg=.34, sp=.05, K=17, ao=.5, tutti=('marmo', 'marmo'), fondo=0):
        """conci alternati bianchi e neri attorno a un arco lungo a"""
        F = s.F; c = (a0+a1)/2; r = (a1-a0)/2; B = b+v*sp
        for k in range(K):
            t0, t1 = math.pi*k/K, math.pi*(k+1)/K; col = MA if k % 2 == 0 else NERO
            for j in range(2):
                u0, u1 = t0+(t1-t0)*j/2, t0+(t1-t0)*(j+1)/2; p = lambda t, q, d: F(c+q*math.cos(t), y+q*math.sin(t), d)
                q = [p(u0, r, B), p(u1, r, B), p(u1, r+larg, B), p(u0, r+larg, B)]; n = np.cross(np.subtract(q[1], q[0]), np.subtract(q[3], q[0])); s.m.quad('marmo', *(q if np.dot(n, s.n(0, v)) > 0 else q[::-1]), col, ao)
                if fondo: q = [p(u0, r-.012, B), p(u1, r-.012, B), p(u1, r-.012, b-v*fondo), p(u0, r-.012, b-v*fondo)]; n = np.cross(np.subtract(q[1], q[0]), np.subtract(q[3], q[0])); e = np.subtract(p(u0, r, B), p(u0, r+1, B)); s.m.quad('marmo', *(q if np.dot(n, e) > 0 else q[::-1]), tuple(z*.93 for z in col), ao)      # sottarco: gli stessi conci girano nello spessore
                q = [p(u0, r+larg, B), p(u1, r+larg, B), p(u1, r+larg, b), p(u0, r+larg, b)]; n = np.cross(np.subtract(q[1], q[0]), np.subtract(q[3], q[0])); s.m.quad('marmo', *(q if np.dot(n, np.subtract(p(u0, r+1, B), p(u0, r, B))) > 0 else q[::-1]), col, ao)

    def controfacciata(s):
        """parete d'ingresso: velario, storie (ipotesi) e battenti aperti della porta maestra"""
        F, a = s.F, .965; T = lambda n, b0, b1, y0, y1, r=(0, 0, 1, 1): s.testa(n, b0, b1, y0, y1, a, 1, r)
        for e in (-1, 1):
            Z = lambda x0, x1: sorted((e*x0, e*x1))
            for x0, x1 in ((1.62, 4.0), (4.0, 6.25), (8.15, 9.05)): T('velario', *Z(x0, x1), .32, 1.85, (0, 0, (x1-x0)/2.4, 1)); T('fregio', *Z(x0, x1), 1.85, 2.18, (0, 0, (x1-x0)/2.4, 1))
            T('scena12' if e > 0 else 'scena10', *Z(1.9, 5.9), 2.35, 5.0); T('fregio2', *Z(1.62, 4.2), 5.05, 5.45); T('fregio2', *Z(4.2, 6.6), 5.05, 5.45)
            T('racemi', *Z(1.43, 4.28), 5.5, 8.5); T('racemi', *Z(5.12, 6.70), 5.5, 8.4); T('racemi', *Z(7.70, 9.08), 5.5, 7.9); T('racemi', *Z(6.70, 7.70), 8.0, 8.3); T('fregio2', *Z(0, 4.28), 8.5, 8.92); T('fregio2', *Z(0, 4.28), 13.98, 14.4); T('racemi', *Z(0, 4.28), 14.4, 15.15)
            for y, k in ((9.72, 0), (13.18, 1)): s.ovale('prof%d' % (k*2+(e > 0)), (a, e*3.52), (1, 0), y, .60, .60)
            s.scatola('porta', .97, 2.20, .03, 3.45, *Z(1.27, 1.35), (.85, .72, .6)); [s.scatola('ferro', 1.0, 2.15, y, y+.08, *Z(1.255, 1.27), (.12, .11, .1)) for y in (.5, 1.6, 2.8)]
        T('racemi', -1.43, 1.43, 5.5, 8.5); mt, u0, v0, u1, v1 = atl('stelle')
        for i in range(48):       # cielo stellato attorno al rosone, dal bordo dei conci al riquadro
            t0, t1 = 2*math.pi*i/48, 2*math.pi*(i+1)/48; bo = lambda t: (lambda c, z: min(4.28/max(1e-6, abs(c)), (2.68 if z > 0 else 2.38)/max(1e-6, abs(z))))(math.cos(t), math.sin(t)); G = lambda t, q: (q*math.cos(t), q*math.sin(t)); P = [G(t0, 2.36), G(t1, 2.36), G(t1, bo(t1)), G(t0, bo(t0))]
            s._f(mt, [F(a, 11.3+p[1], p[0]) for p in P], s.n(1, 0), (1, 1, 1), .5, [(u0+(u1-u0)*(.5+p[0]/8.8), v0+(v1-v0)*(.5+p[1]/8.8)) for p in P])
        for i in range(24):       # mostra dipinta della porta
            t0, t1 = math.pi*i/24, math.pi*(i+1)/24; s._f('marmo', [F(a+.01, 3.4+q*math.sin(t), q*math.cos(t)) for t, q in ((t0, 1.25), (t1, 1.25), (t1, 1.6), (t0, 1.6))], s.n(1, 0), MA if (i//2) % 2 else NERO)
        for e in (-1, 1): [s._f('marmo', [F(a+.01, .02+y, e*1.25), F(a+.01, .02+y, e*1.6), F(a+.01, min(3.4, .02+y+.5), e*1.6), F(a+.01, min(3.4, .02+y+.5), e*1.25)], s.n(1, 0), MA if int(y*2) % 2 else NERO) for y in np.arange(0, 3.4, .5)]
        for k in range(9):        # chiodature dei battenti
            for q in range(4): [s.scatola('ferro', 1.15+.28*q, 1.18+.28*q, .3+.35*k, .33+.35*k, *sorted((e*1.25, e*1.27)), (.15, .14, .12)) for e in (-1, 1)]
    def navata(s):
        F, m = s.F, s.m; k = 0
        for v in (-1, 1):                      # v = verso della normale; parete a b = -v*4.3
            b = -v*(N-.4); bb = b+v*.015
            s.modanatura('marmo', 2.2, U1-.7, b, v, 7.86, s.CORNICE); s.modanatura('marmo', 2.2, U1-.7, b, v, 11.02, s.CORNICE); s.modanatura('marmo', 2.2, U1-.7, b, v, 14.42, s.CORNICE)
            s.lato('marmi', 2.2, US[0]-.0, 8.12, 11.02, bb, v, (.51, .04, .74, .96)); s.lato('marmi', US[8]-.36, U1-.7, 8.12, 11.02, bb, v, (.51, .04, .74, .96))
            for i in range(8):
                c = US[i]+2.5; s.archivolto(US[i]+.42, US[i+1]-.42, 5.3, b, v, fondo=.8); s.archivolto(US[i]+.42, US[i+1]-.42, 5.3, -v*(N+.4), -v)
                s.lato(SCENE[k % len(SCENE)], c-2.04, c+2.04, 8.27, 10.90, bb, v); k += 1; s.riga(1, c-2.04, c+2.04, 8.13, 8.27, bb, v); s.riga(1, c-2.04, c+2.04, 10.90, 11.03, bb, v)
                for e in (0, 1): s.lato('fregio', US[i]+2.5*e, US[i]+2.5*(e+1), 14.02, 14.42, bb+v*.004, v); s.lato('fregio2', US[i]+2.5*e, US[i]+2.5*(e+1), 7.46, 7.86, bb+v*.004, v)
                s.pennacchi(US[i]+2.5, 2.08+.34, 5.3, 2.5, 7.46, b, v); s.pennacchi(US[i]+2.5, 2.08+.34, 5.3, 2.5, 7.46, -v*(N+.4), -v)
                x0, x1 = US[i]+.47, US[i+1]-.47     # finte specchiature fra le finestre
                for q0, q1, w in ((x0, x0+1.55, 0), (x1-1.55, x1, 1)): s.lato('marmi', q0, q1, 11.30, 14.02, bb, v, (.02, .04, .23, .96) if w else (.52, .04, .73, .96))
                s.lato('racemi', x0+1.55, x1-1.55, 11.30, 14.02, bb, v, (.02+.12*(i % 4), .04, .32+.12*(i % 4), .96))
            for i in range(9):
                a = US[i]; s.riga(0, a-.47, a+.47, 11.29, 11.58, bb, v)
                if 0 < i < 8: s.lato(f'prof{(i+(4 if v > 0 else 0)) % 6}', a-.62, a+.62, 6.08, 7.32, bb+v*.006, v); s.lato('candelabra', a-.46, a+.46, 8.13, 11.03, bb+v*.004, v, (0, .02, 1, .98))
        # tavolato dipinto, travetti e capriate
        yk = lambda b: HC+.42*(N+.4-abs(b))+.12-.19; tr = [2.2+3.4*i for i in range(14)]
        for v in (-1, 1):
            for a0, a1 in zip([.95]+tr, tr+[U1-.7]):
                n = 2 if a1-a0 > 2 else 1
                for j in range(n):
                    q0, q1 = a0+(a1-a0)*j/n, a0+(a1-a0)*(j+1)/n; P = [F(q0, yk(N-.35), v*(N-.35)), F(q1, yk(N-.35), v*(N-.35)), F(q1, yk(0), 0), F(q0, yk(0), 0)]; r = (0, 0, .5, 1) if n == 2 else (0, 0, 1, 1); m.quadro('soffitto', *(P if v < 0 else [P[1], P[0], P[3], P[2]]), None, (1, 1, 1), .5, r)
                for j in range(5): b = v*(N-.4)*(j+.5)/5; s.scatola('legno', a0, a1, yk(b)-.16, yk(b)-.01, b-.07, b+.07, LEG)
        for a in tr:
            yb = HC-.15; s.scatola('legno', a-.15, a+.15, yb-.24, yb+.16, -N+.35, N-.35, LEG); s.scatola('legno', a-.12, a+.12, yb+.1, HC+1.7, -.13, .13, LEG)
            for e in (-1, 1):
                for j in range(3): b0, b1 = -4.3+8.6*j/3, -4.3+8.6*(j+1)/3; s.testa('trave', b0, b1, yb-.20, yb+.12, a+e*.156, e)
                m.quadro('trave', F(a-.13, yb-.245, -4.3), F(a+.13, yb-.245, -4.3), F(a+.13, yb-.245, 4.3), F(a-.13, yb-.245, 4.3), None, (1, 1, 1), .5, (0, .2, .1, .8))
                P = [F(a-.12, yb+.12, e*(N-.4)), F(a+.12, yb+.12, e*(N-.4)), F(a+.12, HC+1.62, 0), F(a-.12, HC+1.62, 0)]; Q = [F(a-.12, yb+.36, e*(N-.4)), F(a+.12, yb+.36, e*(N-.4)), F(a+.12, HC+1.86, 0), F(a-.12, HC+1.86, 0)]
                m.quad('noce_v', *P, LEG, .5); m.quad('noce_v', P[0], P[3], Q[3], Q[0], LEG, .5); m.quad('noce_v', P[1], P[2], Q[2], Q[1], LEG, .5)
                m.quad('noce_v', F(a-.1, yb+.5, e*1.9), F(a+.1, yb+.5, e*1.9), F(a+.1, HC+.55, e*.1), F(a-.1, HC+.55, e*.1), LEG, .5)
                s.scatola('legno', a-.14, a+.14, yb-.52, yb-.24, e*(N-.4), e*(N-1.05), LEG); s.scatola('legno', a-.14, a+.14, yb-.78, yb-.52, e*(N-.4), e*(N-.75), LEG)

    def navatelle(s):
        """navate laterali: velario, santi, altari, racemi, tavolato dipinto"""
        F, m = s.F, s.m; k = 0; yl = lambda b: HL+.36*(W-abs(b))-.09
        for v in (-1, 1):
            e = -v; b = e*(W-.9); bb = b+v*.015
            for u0, u1 in s.fuori(.95, 39.9, [(c-w, c+w) for c, w, _ in VARCHI] if e > 0 else []): s.scatola('marmo', u0, u1, 0, .32, *sorted((b, b+v*.07)), (.72, .70, .68))
            X = VARCHI if e > 0 else [(23.3, 1.05, 2.6)]
            for c, r_, ys in X:
                if e > 0: s.archivolto(c-r_, c+r_, ys, b, v); [s.scatola('marmo', *sorted((c+q*r_, c+q*(r_+.34))), .0, ys, *sorted((b, b+v*.06))) for q in (-1, 1)]; s.pennacchi(c, r_+.34, ys, r_+.34, 7.10, b, v)
            for i in range(9):
                a0, a1 = 3.3+5*i-2.5, 3.3+5*i+2.5; a0 = max(a0, .95); a1 = min(a1, 43.0 if i == 8 else a1); c = 3.3+5*i
                altare = i in ((5, 7) if e > 0 else (1, 3, 5, 7)); fin = not (e > 0 and i in (1, 2, 4)); cl = [(q-w-.34, q+w+.34) for q, w, _ in X]
                def L(nome, x0, x1, y0, y1, r=(0, 0, 1, 1), b_=bb):       # ritaglia sui varchi
                    P = [(x0, x1)]
                    for p, q in cl:
                        P = [z for u0, u1 in P for z in ((u0, min(u1, p)), (max(u0, q), u1)) if z[1]-z[0] > .02]
                    for u0, u1 in P: f = lambda x: r[0]+(r[2]-r[0])*(x-x0)/(x1-x0); s.lato(nome, u0, u1, y0, y1, b_, v, (f(u0), r[1], f(u1), r[3]))
                for j in range(2): x0, x1 = a0+(a1-a0)*j/2, a0+(a1-a0)*(j+1)/2; L('velario', x0, x1, .32, 1.85); L('fregio', x0, x1, 1.85, 2.18); s.lato('fregio2', x0, x1, 7.62, 8.0, bb, v); s.lato('fregio', x0, x1, 7.25, 7.62, bb, v); s.riga(1, x0, x1, 7.10, 7.25, bb, v)
                if altare: s.altare(c, b, v, TAVOLE[(i, e)])
                for j, x in enumerate((c-1.667, c, c+1.667)):
                    x0, x1 = max(a0, x-.833), min(a1, x+.833)
                    if altare and j == 1 or x1-x0 < .3: continue
                    if any(x0 < q-.05 and x1 > p+.05 for p, q in cl) or x1-x0 < 1.5: L('racemi', x0, x1, 2.18, 4.60, (.1, .1, .1+(x1-x0)/3.4, .85)); continue
                    s.lato('santo%d' % (k*5 % 16), x0, x1, 2.18, 4.60, bb, v); k += 1
                L('riga', a0, a1, 4.60, 4.74) if 0 else [s.riga(1, u0, u1, 4.60, 4.74, bb+v*.003, v) for u0, u1 in s.fuori(a0, a1, cl if e > 0 else [])]
                for x0, x1, q in (((a0, c-.42, 0), (c+.42, a1, 1)) if fin else ((a0, a1, 0),)):
                    L('racemi', x0, x1, 4.74, 7.10, (.02+.33*q, .02+.1*(i % 3), .02+.33*q+(x1-x0)/3.4*.6, .72+.1*(i % 3))) if e > 0 else s.lato('racemi', x0, x1, 4.74, 7.10, bb, v, (.02+.33*q, .02+.1*(i % 3), .02+.33*q+(x1-x0)/3.4*.6, .72+.1*(i % 3)))
                if fin: s.finestra_dipinta(c, b, v)
                if e < 0 and i == 4: s.porta_laterale(c, b, v)
                n = 2
                for j in range(n):
                    x0, x1 = a0+(a1-a0)*j/n, a0+(a1-a0)*(j+1)/n; P = [F(x0, yl(W-.9), b), F(x1, yl(W-.9), b), F(x1, yl(N+.4), e*(N+.4)), F(x0, yl(N+.4), e*(N+.4))]; m.quadro('soffitto', *(P if e < 0 else [P[1], P[0], P[3], P[2]]), None, (1, 1, 1), .5, (0, 0, .5, .66))
                a = a0
                m.quad('noce_v', F(a-.11, yl(W-.9)-.24, b), F(a+.11, yl(W-.9)-.24, b), F(a+.11, yl(N+.4)-.24, e*(N+.4)), F(a-.11, yl(N+.4)-.24, e*(N+.4)), LEG, .5)
                for d in (-1, 1): q = [F(a+d*.11, yl(W-.9)-.24, b), F(a+d*.11, yl(N+.4)-.24, e*(N+.4)), F(a+d*.11, yl(N+.4)+.02, e*(N+.4)), F(a+d*.11, yl(W-.9)+.02, b)]; m.quadro('trave', *q, None, (1, 1, 1), .5)
                s.scatola('legno', a-.13, a+.13, yl(W-.9)-.62, yl(W-.9)-.24, *sorted((b, b+v*.45)), LEG)

    def fuori(s, x0, x1, cl):
        P = [(x0, x1)]
        for p, q in cl: P = [z for u0, u1 in P for z in ((u0, min(u1, p)), (max(u0, q), u1)) if z[1]-z[0] > .02]
        return P
    def porta_laterale(s, c, b, v):
        B = lambda d0, d1: sorted((b+v*d0, b+v*d1))
        for q in (-1, 1): s.scatola('marmo', *sorted((c+q*.98, c+q*1.30)), 0, 2.7, *B(0, .16)); s.scatola('porta', *sorted((c+q*.02, c+q*.98)), .02, 2.6, *B(.0, .07), (.8, .7, .6)); [s.scatola('ferro', *sorted((c+q*.1, c+q*.9)), y, y+.07, *B(.07, .085), (.1, .1, .1)) for y in (.5, 1.3, 2.1)]
        s.scatola('marmo', c-1.38, c+1.38, 2.6, 2.95, *B(0, .20)); s.modanatura('marmo', c-1.42, c+1.42, b, v, 2.95, s.CORNICE); s.m.quadro('rorn1', s.F(c-1.2*v, 2.66, b+v*.21), s.F(c+1.2*v, 2.66, b+v*.21), s.F(c+1.2*v, 2.9, b+v*.21), s.F(c-1.2*v, 2.9, b+v*.21), None, (1, 1, 1), .5)
    def riga(s, tipo, a0, a1, y0, y1, b, v):
        """listello dipinto: 1 bianco-rosso-bianco, 0 tinta piena"""
        h = y1-y0
        for f0, f1, c in (((0, .22, (.90, .85, .74)), (.22, .74, (.58, .20, .15)), (.74, 1, (.90, .85, .74))) if tipo else ((0, 1, (.58, .20, .15)),)): s._pieno(a0, a1, y0+h*f0, y0+h*f1, b, v, c)
    def _pieno(s, a0, a1, y0, y1, b, v, col, mat='calce', ao=.5): F = s.F; s._f(mat, [F(a0, y0, b), F(a1, y0, b), F(a1, y1, b), F(a0, y1, b)], s.n(0, v), col, ao)
    def _f(s, mat, q, n, col=(1, 1, 1), ao=.5, uv=None):
        k = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))
        if np.dot(k, n) < 0: q = q[::-1]; uv = uv and uv[::-1]
        s.m.quad(mat, *q, col, ao, None, uv)
    def pennacchi(s, c, r, ys, mezza, ytop, b, v):
        """campitura a racemi fra l'estradosso di un arco e un fregio"""
        K = 10; F = s.F; mt, u0, v0, u1, v1 = atl('racemi'); L = 5.6
        for e in (-1, 1):
            Q = [(c+e*r*math.cos(math.pi/2*i/K), ys+r*math.sin(math.pi/2*i/K)) for i in range(K+1)]
            if mezza > r+.01: Q = [(c+e*mezza, ys)]+Q
            for (xa, ya), (xb, yb) in zip(Q, Q[1:]):
                if abs(xa-xb) < 1e-4: continue
                q = [(xa, ya), (xb, yb), (xb, ytop), (xa, ytop)]; s._f(mt, [F(x, y, b+v*.012) for x, y in q], s.n(0, v), (1, 1, 1), .5, [(u0+(u1-u0)*(.5+(x-c)/L*.9), v0+(v1-v0)*(.08+(y-ys)/L)) for x, y in q])
    def finestra_dipinta(s, c, b, v):
        F = s.F; B = b+v*.016; G = lambda r: [(c-r, 4.74), (c-r, 6.8)]+[(c-r*math.cos(math.pi*i/12), 6.8+r*math.sin(math.pi*i/12)) for i in range(1, 12)]+[(c+r, 6.8), (c+r, 4.74)]
        for r0, r1, col in ((.40, .47, (.90, .85, .74)), (.47, .60, (.58, .20, .15)), (.60, .66, (.90, .85, .74))):
            P, Q = G(r0), G(r1)
            for p0, p1, q0, q1 in zip(P, P[1:], Q, Q[1:]): s._f('calce', [F(*p0, B), F(*p1, B), F(*q1, B), F(*q0, B)], s.n(0, v), col)

    def altare(s, a, b, v, tavola):
        """altare laterale: gradini, mensa con paliotto, ancona dorata, candelieri"""
        F, m = s.F, s.m; B = lambda d0, d1: sorted((b+v*d0, b+v*d1))
        s.scatola('marmo', a-1.15, a+1.15, 0, .16, *B(0, 1.55)); s.scatola('marmo', a-.85, a+.85, .16, 1.10, *B(.02, .82)); s.scatola('marmo', a-.95, a+.95, 1.10, 1.19, *B(0, .90)); fo = getattr(s, 'forma', int(a/5) % 3); s.lato(('tappeto0', 'rorn0', 'tappeto1')[fo], a-.84, a+.84, .18 if fo != 1 else .42, 1.08 if fo != 1 else .84, b+v*.835, v)
        if fo == 1: [s.scatola('marmo', a+x-.05, a+x+.05, .20, 1.06, *B(.82, .86), (.72, .55, .48)) for x in (-.8, 0, .8)]
        s.scatola('stoffa_i', a-.96, a+.96, 1.19, 1.20, *B(.3, .91), (.96, .94, .88)); s.scatola('legno', a-.8, a+.8, 1.19, 1.42, *B(.02, .30), (.55, .38, .2)); s.lato('fregio2', a-.78, a+.78, 1.22, 1.41, b+v*.31, v)
        s.ancona(a, b, v, 1.42, 1.12, 2.45, tavola)
        for x in (-.72, .72): s.candeliere(a+x, b+v*.52, 1.20, .42)
    def ancona(s, a, b, v, y, w, h, tavola):
        F, m = s.F, s.m; O = (.95, .75, .36); B = lambda d0, d1: sorted((b+v*d0, b+v*d1))
        if tavola[:3] == 'tav': h = 2.10 if tavola != 'tavola0' else 1.92; w = (h-.1)*(.779 if tavola == 'tavola0' else .6667)   # la cornice segue la proporzione del dipinto
        elif tavola[:5] == 'santo': h = 2.2; w = 2.1*.6667
        s.scatola('doratura', a-w/2-.16, a+w/2+.16, y, y+.10, *B(0, .24), O)
        s.lato(tavola, a-w/2, a+w/2, y+.1, y+h, b+v*.09, v)
        for e in (-1, 1):
            c = F(a+e*(w/2+.07), 0, b+v*.13); m.tornito('doratura', (c[0], c[2]), [(.08, s.y0+y+.1), (.08, s.y0+y+.16), (.05, s.y0+y+.2), (.055, s.y0+y+h*.35), (.045, s.y0+y+h-.18), (.075, s.y0+y+h-.06), (.09, s.y0+y+h)], 12, O, .5)
        s.modanatura('doratura', a-w/2-.2, a+w/2+.2, b, v, y+h, [(0, 0), (.2, 0), (.2, .12), (.26, .16), (.28, .24), (0, .26)], O)
        fo = getattr(s, 'forma', int(a/5) % 3); T = y+h+.26
        if fo:            # timpano o cimasa piana con busto di profeta
            H = .62 if fo == 1 else .50; X = w/2+.16; top = [(-X, 0), (X, 0), (0, H)] if fo == 1 else [(-w*.32, 0), (w*.32, 0), (w*.32, H), (-w*.32, H)]
            g = lambda p, d: F(a+p[0], T+p[1], b+v*d); s._f('doratura', [g(p, .06) for p in (top if len(top) == 4 else top+[top[2]])], s.n(0, v), O)
            for p, q in zip(top, top[1:]+top[:1]):
                L = math.dist(p, q); k = ((p[1]-q[1])/L*.07, (q[0]-p[0])/L*.07); p2, q2 = (p[0]+k[0], p[1]+k[1]), (q[0]+k[0], q[1]+k[1]); s._f('doratura', [g(p, .16), g(q, .16), g(q2, .16), g(p2, .16)], s.n(0, v), O); s._f('doratura', [g(p2, .16), g(q2, .16), g(q2, .06), g(p2, .06)], np.subtract(g(p2, 0), g(p, 0)), O); s._f('doratura', [g(p, .16), g(q, .16), g(q, 0), g(p, 0)], np.subtract(g(p, 0), g(p2, 0)), O)
            s.ovale('prof%d' % (int(abs(a*3+b)) % 6), (a, b), (0, v), T+(.22 if fo == 1 else .25), .17, .17, .075)
            for x in ((-X, X) if fo == 1 else (-X, -w*.32, w*.32, X)): c = F(a+x, 0, b+v*.11); m.tornito('doratura', (c[0], c[2]), [(.05, s.y0+T), (.03, s.y0+T+.06), (.055, s.y0+T+.14), (.02, s.y0+T+.24), (0, s.y0+T+.30)], 10, O, .5)
            return
        K = 14; r = w/2+.05
        for i in range(K):
            t0, t1 = math.pi*i/K, math.pi*(i+1)/K; g = lambda t, q, d: F(a+q*math.cos(t), y+h+.26+q*.62*math.sin(t), b+v*d)
            for (q0, d0), (q1, d1) in (((r-.13, .06), (r-.10, .16)), ((r-.10, .16), (r, .16)), ((r, .16), (r+.02, 0))):
                q = [g(t0, q0, d0), g(t1, q0, d0), g(t1, q1, d1), g(t0, q1, d1)]; m.quad('doratura', *q, O, .5)
            mt, u0, v0, u1, v1 = atl('lunetta%d' % (int(a) % 2)); U = lambda t, q: (u0+(u1-u0)*(.5+.5*q*math.cos(t)*(1 if v > 0 else -1)), v0+(v1-v0)*(.02+.96*q*math.sin(t))); m.tri(mt, g(t0, r-.12, .05), g(t1, r-.12, .05), g(0, 0, .05), (1, 1, 1), .5, None, (U(t0, 1), U(t1, 1), U(0, 0)))
    def candeliere(s, a, b, y, h, col=(.95, .76, .4)):
        c = s.F(a, 0, b); Y = s.y0+y; s.m.tornito('doratura', (c[0], c[2]), [(.0, Y), (.085, Y+.0), (.075, Y+.03), (.03, Y+.07), (.022, Y+h*.35), (.04, Y+h*.45), (.02, Y+h*.55), (.02, Y+h*.88), (.055, Y+h*.95), (.055, Y+h)], 10, col, .5)
        s.m.tornito('cera', (c[0], c[2]), [(.019, Y+h), (.017, Y+h+.24), (0, Y+h+.25)], 7, (.97, .93, .8), .9); s.luci.append([*s.F(a, y+h+.28, b), .5])

    def arco_e_abside(s):
        F, m = s.F, s.m; a = U1-.7-.015
        s.fondo_arco(a); s.testa('arcoS', 2.02, 4.28, 12.42, 15.06, a-.004, -1); s.testa('arcoD', -4.28, -2.02, 12.42, 15.06, a-.004, -1); s.testa('eterno', -1.38, 1.38, 13.24, 15.06, a-.004, -1)
        for j in range(2): s.testa('fregio2', -4.28+8.56*j/2, -4.28+8.56*(j+1)/2, 15.08, 15.45, a, -1)
        K = 28
        for i in range(K):         # archivolto dipinto e conci
            t0, t1 = math.pi*i/K, math.pi*(i+1)/K; col = MA if i % 2 else NERO; p = lambda t, r, d: F(a-d, HL+.3+r*math.sin(t), r*math.cos(t))
            m.quad('marmo', p(t0, 4, .05), p(t1, 4, .05), p(t1, 4.32, .05), p(t0, 4.32, .05), col, .5); m.quad('marmo', p(t0, 4.32, .05), p(t1, 4.32, .05), p(t1, 4.32, 0), p(t0, 4.32, 0), col, .5)
        for e in (-1, 1):          # testate delle navatelle, con altare dipinto
            for j in range(2): x0 = 5.15+3.9*j/2; s.testa('velario', *sorted((e*x0, e*(x0+1.95))), 1.19, 2.7, a, -1); s.testa('fregio', *sorted((e*x0, e*(x0+1.95))), 2.7, 3.0, a, -1)
            for j in range(3): x = e*(5.80+1.3*j); s.testa('santo%d' % (3+j+(5 if e > 0 else 0)), x-.65, x+.65, 3.0, 5.0, a, -1)
            s.testa('racemi', *sorted((e*5.15, e*9.05)), 5.5, 8.4, a, -1, (.0, .0, 1, .72)); s.testa('fregio2', *sorted((e*5.15, e*9.05)), 5.0, 5.5, a, -1)
        # catino, volta e registri dell'abside
        H = HL+.3; R = 3.97; mt, cu0, cv0, cu1, cv1 = atl('conca')
        # proiezione azimutale equidistante sull'asse della chiesa: la composizione a semicerchio non si stira ai lati
        f = lambda u, v: F(UC+R*math.cos(v*math.pi/2), H+R*math.sin(v*math.pi/2)*math.sin(u*math.pi), R*math.sin(v*math.pi/2)*math.cos(u*math.pi))
        uvc = lambda u, v: (cu0+(cu1-cu0)*(.5-.497*v*math.cos(u*math.pi)), cv0+(cv1-cv0)*(.004+.99*v*math.sin(u*math.pi)))
        m.superficie(mt, f, 48, 18, (1, 1, 1), .5, uv=uvc, inv=not s.dentro(f, .5, .6))
        for i in range(4):         # volta a botte: evangelisti su cielo stellato
            e = 1 if i % 2 else -1; q = i//2; a0, a1 = U1-.7+2.85*q, U1-.7+2.85*(q+1)
            g = lambda u, v, a0=a0, a1=a1, e=e: F(a0+(a1-a0)*u, H+R*math.sin(v*math.pi/2), e*R*math.cos(v*math.pi/2)); inv = not s.dentro(g, .5, .3)
            m.superficie(None, g, 6, 12, (1, 1, 1), .5, atlante='stelle', inv=inv)
            # riquadro quadrato di 1,95 m sull'arco, con cornice dorata e listello rosso
            vm = .43; am_ = (a0+a1)/2; arco = R*math.pi/2; Z = lambda h, d, e=e, am_=am_: (lambda u, v: F(am_-h+2*h*u, H+(R-d)*math.sin((vm+(2*v-1)*h/arco)*math.pi/2), e*(R-d)*math.cos((vm+(2*v-1)*h/arco)*math.pi/2)))
            m.superficie('calce', Z(1.17, .012), 1, 8, (.56, .19, .14), .5, inv=inv); m.superficie('doratura', Z(1.10, .02), 1, 8, (.95, .75, .36), .5, inv=inv); m.superficie('calce', Z(1.02, .028), 1, 8, (.90, .85, .74), .5, inv=inv); m.superficie(None, Z(.975, .036), 6, 10, (1, 1, 1), .5, atlante='evang%d' % i, inv=inv, r=(0, 0, 1, 1) if e < 0 else (1, 0, 0, 1))
        TT = 22
        def curva(nome, t0, t1, y0, y1, rr=(0, 0, 1, 1), R=3.975):
            g = lambda u, v: F(UC+R*math.cos(t1+(t0-t1)*u), y0+(y1-y0)*v, R*math.sin(t1+(t0-t1)*u)); m.superficie(None, g, 6, 1, (1, 1, 1), .5, atlante=nome, inv=not s.dentro(g, .5, .5), r=rr)
        q = math.pi/TT; L = lambda i: -math.pi/2+math.pi*i/TT
        for i in range(8): curva('fregio2', L(i*2.75), L((i+1)*2.75), H-.42, H-.04)
        for i in range(8): curva('fregio', L(i*2.75), L((i+1)*2.75), 5.98, 6.3)
        for i0, i1 in ((0, 3), (4, 7), (8, 11), (11, 14), (15, 18), (19, 22)): curva('racemi', L(i0), L(i1), 6.34, 8.44, (.02+.05*(i0 % 7), .05, .02+.05*(i0 % 7)+(i1-i0)*.17, .75))
        fin = 0
        for i in range(12): curva('apo%d' % i, L(i*22/12), L((i+1)*22/12), 3.92, 5.98, (0, .02, 1, .98))
        for e in (-1, 1):
            for j in range(2):
                x0, x1 = U1-.7+2.85*j, U1-.7+2.85*(j+1); b = e*3.985; s.lato('fregio2', x0, x1, H-.42, H-.04, b, -e); s.lato('racemi', x0, x1, 6.34, 8.44, b, -e, (.05, .05, .9, .75)); s.lato('fregio', x0, x1, 5.98, 6.3, b, -e)
                s.lato('ot%d' % (j+(2 if e > 0 else 0)), x0, x1, 4.08, 5.98, b, -e); s.riga(1, x0, x1, 3.92, 4.08, b, -e)
    def fondo_arco(s, a):
        """fondo azzurro continuo sopra l'arco, tagliato sull'archivolto"""
        F = s.F; K = 36; r = 4.32; H = HL+.3; q = lambda t: max(-4.3, min(4.3, r*math.cos(t)))
        for i in range(K): t0, t1 = math.pi*i/K, math.pi*(i+1)/K; s._f('calce', [F(a, H+r*math.sin(t1), q(t1)), F(a, H+r*math.sin(t0), q(t0)), F(a, 15.08, q(t0)), F(a, 15.08, q(t1))], s.n(-1, 0), (.30, .40, .62))
    def dentro(s, f, u, v):
        d = 1e-3; p = np.array(f(u, v)); n = np.cross(np.array(f(u+d, v))-p, np.array(f(u, v+d))-p); c = s.F(UC-2 if f(u, v) else 0, HL-1, 0); c = (c[0], c[1], c[2]); return np.dot(n, np.subtract(c, p)) > 0

    # ------------------------------------------------ cappella di San Giovanni (posizione documentata, forme ipotetiche)
    def giro(s, P, ap=lambda i: []):
        """pareti interne su una poligonale (a,b): restituisce normali verso l'interno"""
    def pannello(s, nome, p, q, y0, y1, n, r=(0, 0, 1, 1), d=.015):
        """pannello d'atlante sulla corda p->q (coordinate a,b), normale n verso l'interno"""
        F = s.F; g = lambda z, y: F(z[0]+n[0]*d, y, z[1]+n[1]*d); s._q(nome, g(p, y0), g(q, y0), g(q, y1), g(p, y1), s.n(*n), r, .5)
    def fascia(s, mat, p, q, y0, y1, n, col, d=.0): F = s.F; g = lambda z, y: F(z[0]+n[0]*d, y, z[1]+n[1]*d); s._f(mat, [g(p, y0), g(q, y0), g(q, y1), g(p, y1)], s.n(*n), col)
    def san_giovanni(s, m):
        F, Y = s.F, s.y0; r = 4.4; cb = W+4.0; K = 14; m.quad('scacchi', F(4.9, .021, W-.9), F(14.1, .021, W-.9), F(14.1, .021, cb), F(4.9, .021, cb), (1, 1, 1), .5)
        P = [(9.5+r, W+.02)]+[(9.5+r*math.cos(math.pi*i/K), cb+r*math.sin(math.pi*i/K)) for i in range(K+1)]+[(9.5-r, W+.02)]; co = (9.5, W+3)
        for i, (p, q) in enumerate(zip(P, P[1:])):
            L = math.dist(p, q); n = ((q[1]-p[1])/L, -(q[0]-p[0])/L); md = ((p[0]+q[0])/2, (p[1]+q[1])/2)
            if n[0]*(co[0]-md[0])+n[1]*(co[1]-md[1]) < 0: n = (-n[0], -n[1])
            A, B = F(p[0], 0, p[1]), F(q[0], 0, q[1]); nn = s.n(*n); fin = i in (4, 11)
            muro(m, (A[0], A[2]), (B[0], B[2]), Y, [(Y, Y+5.6, 'calce', CAL, [dict(s0=L/2-.3, s1=L/2+.3, y0=Y+3.2, ys=Y+5, tipo='tondo', prof=.12, fondo='vetrata', n=6, atl='vetro%d' % (i % 8))] if fin else [])], [], 'calce', CAL, (nn[0], nn[2]), ao=.5)
            u0, u1 = i/len(P), (i+1)/len(P); s.pannello('velario', p, q, .3, 1.7, n, (u0*4 % 1*.7, 0, u0*4 % 1*.7+.3, 1)); s.pannello('fregio', p, q, 1.7, 2.0, n, (0, 0, L/2.2 if L < 2.2 else 1, 1)); s.pannello('fregio2', p, q, 5.2, 5.6, n, (0, 0, min(1, L/2.2), 1)); s.fascia('marmo', p, q, 0, .3, n, (.72, .7, .68), .05)
            if 0 < i < len(P)-2:
                k3, f3 = (i-1)//3, (i-1) % 3; um = lambda x: (lambda t: t if k3 % 2 == 0 else 1-t)((f3+x)/3)*.98+.01; vm = lambda y: .01+(y-2.0)/3.2*.98; at = lambda x: (p[0]+(q[0]-p[0])*x, p[1]+(q[1]-p[1])*x); rac = lambda x0, x1, y0, y1, d=.015: s.pannello('racemi', at(x0), at(x1), y0, y1, n, (um(x0), vm(y0), um(x1), vm(y1)), d)
                if not fin: rac(0, 1, 2.0, 5.2)
                else:
                    c0, c1 = .5-.36/L, .5+.36/L; e0, e1 = .5-.42/L, .5+.42/L; rac(0, e0, 2.0, 5.2); rac(e1, 1, 2.0, 5.2); rac(e0, e1, 2.0, 3.02)
                    for x0, x1, y0, y1, col in ((e0, c0, 3.02, 5.2, (.58, .20, .15)), (c1, e1, 3.02, 5.2, (.58, .20, .15)), (e0, e1, 3.02, 3.09, (.58, .20, .15)), (c0, c1, 3.09, 3.18, (.90, .85, .74))): s.fascia('calce', at(x0), at(x1), y0, y1, n, col, .016)
            m.tri('scacchi', F(*(p[0], .021, p[1])), F(*(q[0], .021, q[1])), F(9.5, .021, cb), (1, 1, 1), .5) if 0 < i < len(P)-2 else None
        for nome, b0, b1, a, n in (('sangiov', W+.1, W+3.9, 13.9, (-1, 0)), ('erode', W+.1, W+3.9, 5.1, (1, 0))): s.pannello(nome, (a, b0), (a, b1), 2.35, 4.88, n); s.fascia('calce', (a, b0), (a, b1), 2.0, 2.35, n, (.58, .20, .15), .012); s.fascia('calce', (a, b0), (a, b1), 4.88, 5.2, n, (.58, .20, .15), .012)
        # parete sopra e ai lati del varco, dentro la cappella
        A, B = F(5.1, 0, W+.02), F(13.9, 0, W+.02); nn = s.n(0, 1); muro(m, (A[0], A[2]), (B[0], B[2]), Y, [(Y, Y+6.3, 'calce', CAL, [dict(s0=1.9, s1=6.9, y0=Y, ys=Y+3.6, tipo='tondo', prof=.0, n=20, soglia=False)])], [(4.4-4.4*math.cos(math.pi*i/16), Y+5.6+1.55*math.sin(math.pi*i/16)) for i in range(17)], 'calce', CAL, (nn[0], nn[2]), ao=.5)
        # semicupola a stelle sull'emiciclo e volta sul tratto dritto (ribassate: stanno sotto il tetto)
        h = 1.55; f = lambda u, v: F(9.5+r*math.cos(v*math.pi/2)*math.cos(u*math.pi), 5.6+h*math.sin(v*math.pi/2), cb+r*math.cos(v*math.pi/2)*math.sin(u*math.pi)); inv = lambda g: not s.sotto(g)
        for k in range(4): g = lambda u, v, k=k: f((k+u)/4, v); m.superficie(None, g, 8, 8, (1, 1, 1), .5, atlante='stelle', inv=inv(g))
        for k in range(4): g = lambda u, v, k=k: F(9.5+r*math.cos((k+u)/4*math.pi), 5.6+h*math.sin((k+u)/4*math.pi), W+.02+(cb-W-.02)*v); m.superficie(None, g, 6, 2, (1, 1, 1), .5, atlante='stelle', inv=inv(g))
        # altare nell'emiciclo
        s.altare_libero(9.5, cb+r-.35, (0, -1), 'santo4', 1.0)
    # ------------------------------------------------ battistero (ottagono, sette altari, fonte e grata documentati; forme ipotetiche)
    def battistero(s, m):
        F, Y = s.F, s.y0; ca, cb = 23.5, W+6.3; R0, R1 = 6.4, 5.70; an = lambda i: math.pi/8+math.pi/4*i; V = lambda r, i: (ca+r*math.cos(an(i)), cb+r*math.sin(an(i)))
        LU = ['lunetta0', 'lunetta1']; na = 0; PA = ['palaD', 'palaE', 'tavola6', 'tavola3', 'tavola1', 'tavola5', 'tavola2']; TV = ['tavola3', 'tavola4', 'tavola6', 'tavola1', 'tavola5', 'tavola2', 'tavola7']
        for i in range(8):
            p, q = V(R1, i), V(R1, i+1); t = an(i)+math.pi/8; n = (-math.cos(t), -math.sin(t)); L = math.dist(p, q); A, B = F(p[0], 0, p[1]), F(q[0], 0, q[1]); nn = s.n(*n); varco = n[1] > .95; grata = n[0] < -.95; dx = ((q[0]-p[0])/L, (q[1]-p[1])/L); at = lambda x: (p[0]+dx[0]*x, p[1]+dx[1]*x)
            m.tri('scacchi', F(p[0], .021, p[1]), F(q[0], .021, q[1]), F(ca, .021, cb), (1, 1, 1), .5)
            if varco:
                muro(m, (A[0], A[2]), (B[0], B[2]), Y, [(Y, Y+8.2, 'calce', CAL, [dict(s0=L/2-2, s1=L/2+2, y0=Y, ys=Y+3.6, tipo='tondo', prof=.10, n=20, soglia=False, mostra='strisce', col_mostra=(1, 1, 1))])], [], 'calce', CAL, (nn[0], nn[2]), ao=.5)
                # intradosso continuo fra il muro della navatella e il battistero, soglia compresa
                b0, b1 = W-.88, cb-R1*math.cos(math.pi/8)-.05; E = 20; g = [(ca-1.985, 0), (ca-1.985, 3.6)]+[(ca-1.985*math.cos(math.pi*k/E), 3.6+1.985*math.sin(math.pi*k/E)) for k in range(1, E)]+[(ca+1.985, 3.6), (ca+1.985, 0)]
                for e in (-1, 1):
                    for k in range(6): s._f('marmo', [F(ca+1.985*e, .6*k, b0), F(ca+1.985*e, .6*k+.6, b0), F(ca+1.985*e, .6*k+.6, b1), F(ca+1.985*e, .6*k, b1)], s.n(-e, 0), (.13, .14, .15) if k % 2 == 0 else (.92, .90, .86))
                for k, ((x0, y0_), (x1, y1_)) in enumerate(zip(g[1:], g[2:-1])):
                    md = ((x0+x1)/2, (y0_+y1_)/2); s._f('marmo', [F(x0, y0_, b0), F(x1, y1_, b0), F(x1, y1_, b1), F(x0, y0_, b1)], np.subtract(F(ca, 2, b0), F(md[0], md[1], b0)), (.13, .14, .15) if (k//2) % 2 == 0 else (.92, .90, .86))
                m.quad('scacchi', F(ca-2, .021, W-.9), F(ca+2, .021, W-.9), F(ca+2, .021, b1+.1), F(ca-2, .021, b1+.1), (1, 1, 1), .5)
            else:
                # nicchia con altare: arco nel muro profondo 45 cm
                fin = [dict(s0=L/2-.5, s1=L/2+.5, y0=Y+5.3, ys=Y+7.2, tipo='tondo', prof=.08, fondo='vetrata', atl='vetro%d' % i)]; w = 1.15
                muro(m, (A[0], A[2]), (B[0], B[2]), Y, [(Y, Y+4.6, 'calce', CAL, [dict(s0=L/2-w, s1=L/2+w, y0=Y, ys=Y+3.2, tipo='tondo', prof=.45, n=14, fondo='calce', col_fondo=(.42, .50, .68), soglia=False)]), (Y+4.6, Y+8.2, 'calce', CAL, fin)], [], 'calce', CAL, (nn[0], nn[2]), ao=.5)
                for x0, x1 in ((.12, L/2-w-.1), (L/2+w+.1, L-.12)): s.pannello('velario', at(x0), at(x1), .3, 1.7, n, (0, 0, .5, 1)); s.pannello('candelabra', at(x0+.12), at(x1-.12), 2.05, 4.55, n)
                for x0, x1 in ((.12, L/2-.6), (L/2+.6, L-.12)): s.pannello('marmi', at(x0), at(x1), 5.1, 7.5, n, (.02, .05, .20, .95)); s.ovale('prof%d' % ((2*i+(x0 > 1)) % 6), at((x0+x1)/2), n, 6.3, min(.5, (x1-x0)/2-.12), .62)
                if grata:           # grata verso il monastero delle Recluse, nella parete a fianco dell'altare
                    pass
                s.altare_libero(*(np.add(at(L/2), np.multiply(n, -.30))), n, TV[na % 7], 1.0, na % 3) if not grata else s.altare_basso(at(L/2), n); na += 1
                if grata: s.grata_recluse(at(L/2), n, w)
            for x0, x1, k in ((0, L/2, 0), (L/2, L, 1)):
                if not varco: s.pannello('fregio', at(x0), at(x1), 4.62, 5.05, n) if True else None
                s.pannello('fregio2', at(x0), at(x1), 7.72, 8.2, n)
            c = V(R1-.10, i); G = F(c[0], 0, c[1]); m.tornito('marmo', (G[0], G[2]), [(.20, Y), (.20, Y+.12), (.13, Y+.22), (.125, Y+7.6), (.22, Y+7.95), (.24, Y+8.2)], 12, (.80, .62, .55), .5)
            # volta a otto spicchi, stellata, con costoloni
            H = 2.7; P0, P1 = np.array(p), np.array(q); O = np.array((ca, cb)); f = lambda u, v, P0=P0, P1=P1: (lambda z: F(z[0], 8.2+H*math.sin(v*math.pi/2), z[1]))(O+(P0+(P1-P0)*u-O)*math.cos(v*math.pi/2)); m.superficie(None, f, 6, 10, (1, 1, 1), .5, atlante='stelle', inv=not s.sotto(f), r=(0, 0, .98, .98))
            for k in range(10):
                t0, t1 = k/10*math.pi/2, (k+1)/10*math.pi/2; e = (-math.sin(an(i)), math.cos(an(i))); z = lambda t, w, d: F(ca+(R1-d)*math.cos(t)*math.cos(an(i))+e[0]*w, 8.2+(H-d)*math.sin(t), cb+(R1-d)*math.cos(t)*math.sin(an(i))+e[1]*w); m.quad('marmo', z(t0, -.09, .12), z(t0, .09, .12), z(t1, .09, .12), z(t1, -.09, .12), (.82, .66, .58), .5); [m.quad('marmo', z(t0, w, .12), z(t0, w, 0), z(t1, w, 0), z(t1, w, .12), (.82, .66, .58), .5) for w in (-.09, .09)]
        s.fonte(ca, cb)
        for q in (-1, 1): s.lampada(ca+q*2.6, cb, 5.2, 9.6)
    def altare_basso(s, p, n): pass
    def grata_recluse(s, p, n, w):
        """altare con grata di ferro soprastante: dietro, il monastero"""
        a = np.subtract(p, np.multiply(n, .30)); q = s.F(a[0], 0, a[1]); d = s.n(*n); G = telaio((q[0], s.y0, q[2]), (-d[2], d[0]), (d[0], d[2])); D = Duomo(s.m, G, s.y0); D.scatola('marmo', -.85, .85, 0, 1.05, .02, .75); D.scatola('marmo', -.95, .95, 1.05, 1.14, 0, .82); D.lato('tappeto1', -.84, .84, .1, 1.02, .765, 1)
        for x in (-.7, .7): D.candeliere(x, .5, 1.14, .4)
        s.m.quad('buio', *[G(x, y, .02) for x, y in ((-.85, 1.4), (.85, 1.4), (.85, 3.3), (-.85, 3.3))], (1, 1, 1), .5)
        for i in range(12): x = -.85+1.7*i/11; D.scatola('ferro', x-.012, x+.012, 1.4, 3.3, .09, .115, (.16, .15, .14))
        for i in range(12): y = 1.4+1.9*i/11; D.scatola('ferro', -.87, .87, y-.012, y+.012, .085, .11, (.16, .15, .14))
        for x in (-.95, .85): D.scatola('marmo', x, x+.10, 1.3, 3.4, .0, .16)
        for y in (1.3, 3.3): D.scatola('marmo', -.95, .95, y, y+.10, .0, .16)
    def lampada(s, a, b, y, ytop, acc=.9):
        """lampada pensile a olio, ottone"""
        c = s.F(a, 0, b); Y = s.y0+y; s.m.tornito('doratura', (c[0], c[2]), [(0, Y-.16), (.03, Y-.14), (.05, Y-.10), (.14, Y-.02), (.16, Y+.06), (.13, Y+.12), (.15, Y+.14)], 12, (.95, .74, .38), .5)
        for k in range(3): t = 2*math.pi*k/3; q = lambda r, yy, w: s.F(a+r*math.cos(t)-w*math.sin(t), yy, b+r*math.sin(t)+w*math.cos(t)); s.m.quad('ferro', q(.14, y+.13, -.006), q(.14, y+.13, .006), q(.01, y+.75, .006), q(.01, y+.75, -.006), (.3, .24, .14), .5)
        s.scatola('ferro', a-.007, a+.007, y+.75, ytop, b-.007, b+.007, (.25, .2, .13)); s.luci.append([*s.F(a, y+.17, b), acc])
        if s.luci is not s.m.luci: s.m.luci.append(s.luci.pop())
    def fonte(s, a, b): import fonte; fonte.fonte(s, a, b)
    def sotto(s, f): d = 1e-3; p = np.array(f(.5, .5)); return np.cross(np.array(f(.5+d, .5))-p, np.array(f(.5, .5+d))-p)[1] < 0
    def altare_libero(s, a, b, n, tavola, k=1.0, forma=0):
        """altare orientato liberamente: n verso chi guarda (coordinate a,b)"""
        p = s.F(a, 0, b); q = s.n(*n); t = (-q[2], q[0]); G = telaio((p[0], s.y0, p[2]), t, (q[0], q[2])); D = Duomo(s.m, G, s.y0); D.forma = forma; D.altare(0, 0, 1, tavola); s.m.luci += D.luci; return D
    def arredi(s): s.coro(); s.cripta(); s.presbiterio(); AD.pulpito(s); s.crocifisso(); s.lampade(); import organo; organo.costruisci(s)
    # ------------------------------------------------ coro al centro della navata (scavo e Giordano); stalli autentici, disposizione ipotetica
    def coro(s):
        F, m = s.F, s.m; A0, A1, BB, H = 24.4, 42.1, 3.95, 1.19; sc = s.scatola
        m.quad('scacchi', F(A0, H+.021, -BB), F(A0, H+.021, BB), F(A1, H+.021, BB), F(A1, H+.021, -BB), (1, 1, 1), .5)
        for e in (-1, 1):
            s._f('marmo', [F(A0, 0, e*BB), F(39.9, 0, e*BB), F(39.9, H+.02, e*BB), F(A0, H+.02, e*BB)], s.n(0, e), MA)
            for k in range(8): x = A0+.05+1.92*k; s.lato('rorn%d' % (k % 2), x, x+1.88, .42, .92, e*(BB+.006), e)
            sc('marmo', A0, 39.9, 0, .16, *sorted((e*BB, e*(BB+.07)))); sc('marmo', A0-.05, 39.9, H-.10, H+.03, *sorted((e*(BB-.05), e*(BB+.09))))
            # discese alla cripta: sette gradini, pareti e parapetti
            b0, b1 = sorted((e*1.75, e*3.68))
            for i in range(7): sc('marmo', 22.75+.36*i, 22.75+.36*(i+1)+.02, -1.7, -.17*(i+1), b0, b1, (.86, .84, .80))
            sc('marmo', 22.4, 22.76, -1.7, .02, b0-.1, b1+.1, MA); sc('marmo', 22.4, A0, -1.7, .92, *sorted((e*3.66, e*3.86)), MA); sc('marmo', 22.3, A0, .90, 1.0, *sorted((e*3.62, e*3.90)), MA); sc('marmo', 21.8, A0, -1.7, .30, *sorted((e*1.55, e*1.76)), MA)
            sc('marmo', A0-.02, A0+.18, H-.22, H+.02, b0, b1, MA)
        import scala_coro; scala_coro.costruisci(s)
        sc('marmo', A0, A0+.2, -1.7, H, -1.76, 1.76, MA)
        # stalli
        W_ = .60; SA = ['coro_pietro', 'coro_paolo', 'coro_mattia', 'coro_simone', 'coro_bartolomeo', 'coro_giacomo', 'coro_martino', 'coro_agostino', 'coro_gregorio', 'coro_maria', 'coro_papa', 'coro_cristo']; k = 0
        for e in (-1, 1):
            p = F(25.95, 0, e*3.80); d = s.n(0, -e); G = telaio((p[0], s.y0+H, p[2]), tuple(np.subtract(F(1, 0, 0), F(0, 0, 0))[[0, 2]]), (d[0], d[2]))
            D = Duomo(m, G, s.y0+H); D.scatola('legno', -.05, 16*W_+.05, 0, .34, 0, 1.12, NOCE)
            for i in range(16): D.stallo(i*W_, W_, .34, SA[(k*5) % 12] if e < 0 or i else 'coro_cristo'); k += 1
            D.coronamento(0, 16*W_, .34)
            for xa, vv in ((-.056, -1), (16*W_+.056, 1)):       # fianchi delle testate: candelabre e tarsie
                D.testa('tarsia1', .06, .46, .60, 1.30, xa, vv); D.testa('candelabra', .16, .36, 1.45, 2.75, xa, vv, (.1, 0, .9, 1)); D.testa('fregio2', .02, .50, 2.86, 3.14, xa, vv, (0, 0, .4, 1))
            for i in range(14): D.stallo_basso(.6+i*W_, W_, 0, 1.12, i)
        for e in (-1, 1):          # stalli di ritorno contro il cancello
            p = F(24.78, 0, e*2.55); d = s.n(1, 0); t = np.subtract(F(0, 0, 1), F(0, 0, 0)); G = telaio((p[0], s.y0+H, p[2]), (t[0], t[2]), (d[0], d[2])); D = Duomo(m, G, s.y0+H); D.scatola('legno', -W_, W_, 0, .34, 0, 1.0, NOCE)
            for j in range(2): D.stallo(j*W_-W_, W_, .34, SA[(3+j+2*e) % 12], False)
            D.modanatura('legno', -W_-.05, W_+.05, 0, 1, 2.34, [(0, 0), (.10, .02), (.10, .08), (.16, .12), (0, .16)], (.40, .23, .13)); D.modanatura('legno', -W_-.05, W_+.05, 0, -1, 2.34, [(0, 0), (.06, .02), (.06, .08), (.10, .12), (0, .16)], (.40, .23, .13))
            for j in range(3): x = -.40+.40*j; D.lato('pol_candelabra' if 0 else 'tarsia%d' % j, x-.16, x+.16, 1.28, 1.92, -.008, -1); D.lato('fregio2', x-.2, x+.2, 2.08, 2.28, -.008, -1, (.1*j, 0, .1*j+.4, 1)); [D.scatola('legno', x+q-.018, x+q+.018, 1.10, 2.06, -.03, 0, (.40, .23, .13)) for q in (-.2, .2)]
        AD.leggio(s, 33.6, 0, H); s.seggio_vescovo(36.4, 3.5, H)
    def ovale(s, nome, c, n, y, rx, ry, d=.028):
        """tondo o ovale dipinto con cornice, centrato in c=(a,b) su una parete di normale n"""
        F = s.F; t = (-n[1], n[0]); K = 24; g = lambda k, q, e=d: F(c[0]+t[0]*q*rx*math.cos(k)+n[0]*e, y+q*ry*math.sin(k), c[1]+t[1]*q*rx*math.cos(k)+n[1]*e); mt, u0, v0, u1, v1 = atl(nome)
        A, B, C = (np.array(g(0, 0)), np.array(g(0, 1)), np.array(g(math.pi/2, 1))); f = np.dot(np.cross(B-A, C-A), s.n(*n)) > 0; sx = 1 if f else -1; U = lambda k: (u0+(u1-u0)*(.5+.47*sx*math.cos(k)), v0+(v1-v0)*(.5+.47*math.sin(k)))
        for i in range(K):
            a, b = 2*math.pi*i/K, 2*math.pi*(i+1)/K; X, V = [g(0, 0), g(a, 1), g(b, 1)], [(.5*(u0+u1), .5*(v0+v1)), U(a), U(b)]; X, V = (X, V) if f else (X[::-1], V[::-1]); s.m.tri(mt, *X, (1, 1, 1), .5, None, tuple(V)); s._f('doratura', [g(a, 1, d+.014), g(b, 1, d+.014), g(b, 1.12, d+.004), g(a, 1.12, d+.004)], s.n(*n), (.95, .75, .36))
    def scudo(s, a, b, y, w, h, k):
        """stemma ritagliato sul contorno dello scudo, su parete rivolta alla facciata"""
        F = s.F; mt, u0, v0, u1, v1 = atl('stemma%d' % k); P = [(-.42, -.44), (0, -.46), (.42, -.44)]+[(.40*math.cos(t*.5*math.pi)**.55, .08+.38*math.sin(t*.5*math.pi)) for t in (0, .25, .5, .7, .85)]+[(0, .46)]+[(-.40*math.cos(t*.5*math.pi)**.55, .08+.38*math.sin(t*.5*math.pi)) for t in (.85, .7, .5, .25, 0)]
        g = lambda p, d: F(a-d, y-p[1]*2*h, b-p[0]*2*w); U = lambda p: (u0+(u1-u0)*(.5+p[0]), v0+(v1-v0)*(.5-p[1]))
        for p, q in zip(P, P[1:]+P[:1]):
            X = [g((0, 0), .035), g(p, .02), g(q, .02)]; V = [U((0, 0)), U(p), U(q)]; f = np.dot(np.cross(np.subtract(X[1], X[0]), np.subtract(X[2], X[0])), s.n(-1, 0)) > 0; X, V = (X, V) if f else (X[::-1], V[::-1]); s.m.tri(mt, *X, (1, 1, 1), .5, None, tuple(V)); s._f('marmo', [g(p, .02), g(q, .02), g(q, -.01), g(p, -.01)], np.subtract(g(p, 0), g((0, 0), 0)), MA)
    def stallo(s, a, w, y, santo, alto=True):
        """stallo superiore: sedile, braccioli, dossale intarsiato, arco e baldacchino (380x55 cm ca.)"""
        sc = s.scatola; N1 = (.40, .23, .13); D = lambda n, x0, x1, y0, y1, b, r=(0, 0, 1, 1): s.lato(n, x0, x1, y0, y1, b, 1, r)
        sc('legno', a, a+w, y, y+(3.3 if alto else 2.0), 0, .05, NOCE); sc('legno', a+.03, a+w-.03, y+.42, y+.47, .05, .50, N1); sc('legno', a+.03, a+w-.03, y, y+.42, .05, .12, NOCE)
        D(santo, a+.10, a+w-.10, y+1.12, y+1.86, .056); D('tarsia%d' % (int(round(a/w)) % 3), a+.12, a+w-.12, y+.52, y+.98, .056, (0, .1, 1, .7)); D('fregio2', a+.05, a+w-.05, y+1.0, y+1.09, .06, (.0, 0, .5, 1))
        for x0, x1, y0, y1 in ((a+.055, a+.10, 1.09, 1.90), (a+w-.10, a+w-.055, 1.09, 1.90), (a+.055, a+w-.055, 1.86, 1.91), (a+.055, a+w-.055, 1.07, 1.12)): sc('legno', x0, x1, y+y0, y+y1, .05, .085, N1)
        # bracciolo sagomato
        for xa in (a, a+w):
            P = [(.05, .0), (.60, .0), (.58, .30), (.48, .46), (.46, .60), (.56, .70), (.60, .80), (.52, .86), (.30, .84), (.16, .92), (.05, 1.05)]
            for (b0, h0), (b1, h1) in zip(P[1:], P[2:]): s.m.quad('noce_v', *[s.F(xa+q, y+h, b) for q, h, b in ((-.03, h0, b0), (.03, h0, b0), (.03, h1, b1), (-.03, h1, b1))], N1, .5)
            for q in (-.03, .03):
                for (b0, h0), (b1, h1) in zip(P[1:], P[2:]): s.m.tri('noce_v', s.F(xa+q, y+.4, .05), s.F(xa+q, y+h0, b0), s.F(xa+q, y+h1, b1), N1, .5)
            c = s.F(xa, 0, .10); s.m.tornito('noce_v', (c[0], c[2]), [(.035, s.y0+y+1.05), (.022, s.y0+y+1.15), (.024, s.y0+y+1.9), (.04, s.y0+y+2.0)], 7, N1, .5)
            if not alto: continue
            # mensola a foglia sotto il baldacchino
            f = lambda u, v: s.F(xa+(u-.5)*.09*(1-.5*v), y+2.0+.42*v, .08+.40*v**2.2); s.m.superficie('noce_v', f, 2, 6, (.20, .13, .09), .5)
        if not alto: return
        c, r_ = a+w/2, w/2-.03; K = 10
        for i in range(K):          # archivolto e volticina intarsiata
            t0, t1 = math.pi*i/K, math.pi*(i+1)/K; g = lambda t, r, b: s.F(c+r*math.cos(t), y+2.42+r*math.sin(t), b); nf = s.n(0, 1); s._f('noce_v', [g(t0, r_, .50), g(t1, r_, .50), g(t1, r_+.05, .50), g(t0, r_+.05, .50)], nf, (.62, .42, .24)); s.m.quad('noce_v', g(t0, r_, .50), g(t1, r_, .50), g(t1, r_, .05), g(t0, r_, .05), (.55, .33, .18), .5)
            x0, x1 = c+(r_+.05)*math.cos(t0), c+(r_+.05)*math.cos(t1); s._f('noce_v', [s.F(x0, y+2.42+(r_+.05)*math.sin(t0), .49), s.F(x1, y+2.42+(r_+.05)*math.sin(t1), .49), s.F(x1, y+2.86, .49), s.F(x0, y+2.86, .49)], nf, NOCE)
    def coronamento(s, a0, a1, y):
        s.scatola('legno', a0-.03, a1+.03, y+2.84, y+3.18, 0, .50, NOCE); n = max(1, int(round((a1-a0)/2.0))); w = (a1-a0)/n
        for i in range(n): s.lato('tarsiafregio' if 0 else 'fregio2', a0+i*w, a0+(i+1)*w, y+2.90, y+3.12, .508, 1)
        s.modanatura('legno', a0-.05, a1+.05, .50, 1, y+3.18, [(0, 0), (.05, .02), (.05, .07), (.12, .12), (.15, .20), (.15, .25), (0, .27)], (.40, .23, .13)); s.m.quad('noce_v', s.F(a0-.05, y+3.45, 0), s.F(a1+.05, y+3.45, 0), s.F(a1+.05, y+3.43, .5), s.F(a0-.05, y+3.43, .5), NOCE, .5)
        for x in (a0-.03, a1+.03): s.scatola('legno', x-.02, x+.02, y, y+3.2, 0, .5, NOCE)
    def stallo_basso(s, a, w, y, b, i):
        """stallo inferiore, 140x70x60 cm: fronte intarsiata, sedile verso il centro"""
        sc = s.scatola; N1 = (.40, .23, .13); sc('legno', a, a+w, y, y+1.02, b, b+.06, NOCE); sc('legno', a+.03, a+w-.03, y+.40, y+.45, b+.06, b+.46, N1); sc('legno', a-.02, a+w+.02, y+1.0, y+1.06, b-.16, b+.12, N1); s.lato('tarsia%d' % (i % 3), a+.08, a+w-.08, y+.50, y+.96, b+.066, 1, (0, .3, 1, .9))
        for xa in (a, a+w): sc('legno', xa-.025, xa+.025, y, y+.62, b+.06, b+.52, N1); sc('legno', xa-.035, xa+.035, y+.62, y+.68, b+.04, b+.56, N1)
    def seggio_vescovo(s, a, b, y):
        """seggio del vescovo, sopra il coro a sinistra (Giordano); forma ipotetica"""
        sc = s.scatola; b0, b1 = b-.75, b+.35; sc('marmo', a-.75, a+.75, y, y+.18, b0-.3, b1, MA); sc('marmo', a-.6, a+.6, y+.18, y+.34, b0, b1, MA); sc('legno', a-.42, a+.42, y+.34, y+.82, b0+.35, b1, NOCE); sc('legno', a-.45, a+.45, y+.34, y+2.9, b1-.08, b1, NOCE)
        [sc('legno', x-.05, x+.05, y+.34, y+1.15, b0+.35, b1, NOCE) for x in (a-.42, a+.42)]; s.lato('coro_cristo', a-.24, a+.24, y+1.25, y+2.1, b1-.086, -1); sc('stoffa_i', a-.55, a+.55, y+2.9, y+3.0, b0+.1, b1, (.52, .10, .10)); s.lato('fregio2', a-.55, a+.55, y+2.66, y+2.9, b0+.1, -1)
        sc('stoffa_i', a-.36, a+.36, y+.82, y+.92, b0+.4, b1-.1, (.52, .10, .10))
    def cripta(s):
        """cripta della SS. Trinita' sotto il coro (Giordano): posizione documentata, forme ipotetiche"""
        F, m = s.F, s.m; a0, a1, b, y0, y1 = 24.6, 36.3, 3.72, -1.19, .98
        m.quad('selciato', F(22.6, y0, -3.7), F(22.6, y0, 3.7), F(a1, y0, 3.7), F(a1, y0, -3.7), (.9, .88, .84), .5)
        for e in (-1, 1): s._f('calce', [F(a0, y0, e*b), F(a1, y0, e*b), F(a1, y1, e*b), F(a0, y1, e*b)], s.n(0, -e), CAL, .5)
        s._f('calce', [F(a1, y0, -b), F(a1, y0, b), F(a1, y1, b), F(a1, y1, -b)], s.n(-1, 0), CAL, .5)
        m.quad('calce', F(a0, .96, -b), F(a0+.9, .96, -b), F(a0+.9, .96, b), F(a0, .96, b), (.93, .88, .78), .5); s._f('calce', [F(a0+.9, .56, -b), F(a0+.9, .56, b), F(a0+.9, .96, b), F(a0+.9, .96, -b)], s.n(-1, 0), (.93, .88, .78)) if 0 else None; a0 += .9; nx, nz = 4, 3; wx, wz = (a1-a0)/nx, 2*b/nz                       # volte a vela basse su colonnine
        for i in range(nx):
            for k in range(nz): g = lambda u, v, i=i, k=k: F(a0+wx*(i+u), .56+.38*max(0, math.sin(math.pi*u)*math.sin(math.pi*v))**.5, -b+wz*(k+v)); m.superficie('calce', g, 8, 8, (.93, .88, .78), .5, inv=not s.sotto(g))
        for i in range(1, nx):
            for k in range(1, nz): c = F(a0+wx*i, 0, -b+wz*k); m.tornito('marmo', (c[0], c[2]), [(.19, s.y0+y0), (.19, s.y0+y0+.1), (.12, s.y0+y0+.17), (.11, s.y0+.12), (.20, s.y0+.48), (.22, s.y0+.58)], 12, (.80, .76, .70), .5)
        s.scatola('marmo', a1-.75, a1-.05, y0, y0+.95, -.8, .8); s.scatola('marmo', a1-.8, a1, y0+.95, y0+1.03, -.9, .9); s.testa('eterno', -.75, .75, y0+1.08, y0+2.08, a1-.02, -1)
        for e in (-1, 1): s.candeliere(a1-.45, e*.65, y0+1.03, .3); s.lampada(a1-2.4, e*1.24, -.15, .5, .35)
    def rilievo(s, nome, G, w, h, prof, soglia=None, passo=.014, y=0, col=(1, 1, 1), scuro=False):
        """bassorilievo da fotografia raddrizzata: sagoma dalla soglia di luminosita', spessore dal bordo e dal chiaroscuro. G(x,y,d)"""
        import cv2, os
        if soglia == 'bianco': soglia = .30; blu = True
        else: blu = False
        a = cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'riferimenti', 'derivate', nome+'.png'))[..., ::-1].astype(np.float32)/255; nx, ny = int(w/passo), int(h/passo); g = cv2.resize(a, (nx, ny), interpolation=cv2.INTER_AREA).mean(2)
        if blu: gb = cv2.resize(a, (nx, ny), interpolation=cv2.INTER_AREA); gb = gb[..., 2]-.55*np.clip(gb[..., 0]-gb[..., 2]-.05, 0, 1)*2
        M = (cv2.GaussianBlur(gb, (0, 0), .7) > soglia) if blu else np.ones_like(g, bool) if soglia is None else (g < soglia if scuro else g > soglia)
        if soglia is not None: M = cv2.morphologyEx(M.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)) > 0
        D = cv2.distanceTransform(np.pad(M.astype(np.uint8), 1), cv2.DIST_L2, 5)[1:-1, 1:-1]*passo if soglia is not None else np.full_like(g, prof)
        lo = cv2.GaussianBlur(g, (0, 0), 5); mi = cv2.GaussianBlur(g, (0, 0), 1.1); Z = np.clip(np.sqrt(np.clip(D/(prof*1.2), 0, 1)), 0, 1)*prof*(.55+.45*np.clip((lo-lo.min())/(np.ptp(lo)+1e-6), 0, 1))+(mi-lo)*prof*.9; Z = np.where(M, np.maximum(Z, .004), 0)
        zz = np.pad(Z, ((0, 1), (0, 1)), 'edge'); Zv = (zz+np.roll(zz, 1, 0)+np.roll(zz, 1, 1)+np.roll(np.roll(zz, 1, 0), 1, 1))/4; mt, u0, v0, u1, v1 = atl(nome); gy, gx = np.gradient(Zv, passo)
        P = lambda r, c: G(-w/2+c*w/nx, y+h-r*h/ny, float(Zv[r, c])); O = np.array(G(0, 0, 0)); X, Yv, N = (np.array(G(1, 0, 0))-O, np.array(G(0, 1, 0))-O, np.array(G(0, 0, 1))-O)
        def nr(r, c): q = N-X*float(gx[r, c])+Yv*float(gy[r, c]); return tuple(q/np.linalg.norm(q))
        U = lambda r, c: (u0+(u1-u0)*c/nx, v1-(v1-v0)*r/ny); fl = np.dot(np.cross(X, Yv), N) < 0
        for r in range(ny):
            for c in range(nx):
                if not M[r, c]: continue
                k = [(r+1, c), (r+1, c+1), (r, c+1), (r, c)]; k = k[::-1] if fl else k; s.m.quad(mt, *[P(*q) for q in k], col, .5, tuple(nr(*q) for q in k), tuple(U(*q) for q in k))
    def quadro_g(s, nome, G, x0, x1, y0, y1, d, r=(0, 0, 1, 1)):
        q = [G(x0, y0, d), G(x1, y0, d), G(x1, y1, d), G(x0, y1, d)]; O = np.array(G(0, 0, 0)); s._q(nome, *q, np.array(G(0, 0, 1))-O, r, .5)
    def presbiterio(s):
        """due gradini, transenna a girali, quattro colonne con ciborio, altare, ancona Foppa-Brea (ordine: Giordano)"""
        F, m, sc = s.F, s.m, s.scatola; H = 1.19; y = H+.34; sc('marmo', 44.4, 54.4, H, H+.17, -3.98, 3.98); sc('marmo', 44.75, 54.4, H+.17, y, -3.98, 3.98); O = (.95, .75, .36)
        m.quad('scacchi', F(44.8, y+.01, -3.9), F(44.8, y+.01, 3.9), F(54.4, y+.01, 3.9), F(54.4, y+.01, -3.9), (1, 1, 1), .5); tk = math.asin(3.9/4.3); pk = [(53+4.3*math.cos(tk*(1-k/9)), 4.3*math.sin(tk*(1-k/9))) for k in range(19)]; pk = [(54.4, 3.9)]+pk+[(54.4, -3.9)]; [m.tri('scacchi', *((F(54.4, y+.01, 0), F(p[0], y+.01, p[1]), F(q[0], y+.01, q[1]))), (1, 1, 1), .5, tuple((0, 1, 0) for _ in range(3))) for p, q in zip(pk, pk[1:])]      # il piano segue la curva dell'abside: prima bucava il muro verso la loggia
       
        for e in (-1, 1):          # transenne del 1518 (64x121x12 cm): pezzi autentici, posizione ipotetica
            for x in (1.02, 2.33, 3.64): sc('marmo', 43.72, 43.88, H, H+.80, *sorted((e*x-.09, e*x+.09))); s.testa('pol_candelabra', e*x-.07, e*x+.07, H+.08, H+.72, 43.715, -1) if 0 else None
            sc('marmo', 43.70, 43.90, H, H+.12, *sorted((e*.93, e*3.73))); sc('marmo', 43.68, 43.92, H+.74, H+.86, *sorted((e*.90, e*3.76)))
            for x in (1.675, 2.985):
                for v in (-1, 1): p = F(43.80, 0, e*x); d = s.n(v, 0); t = np.subtract(F(0, 0, 1), F(0, 0, 0)); G = telaio((p[0], s.y0+H+.12, p[2]), (t[0], t[2]), (d[0], d[2])); s.rilievo('transenna', G, 1.13, .62, .05, .80, .016, scuro=True)
            for x in (1.02, 3.64): c = F(43.80, 0, e*x); m.tornito('marmo', (c[0], c[2]), [(.09, s.y0+H+.86), (.05, s.y0+H+.92), (.10, s.y0+H+1.0), (.08, s.y0+H+1.1), (0, s.y0+H+1.16)], 10, MA, .5)
        ca, r = 47.6, 1.9                                                      # quattro grosse colonne e ciborio
        for a in (ca-r, ca+r):
            for b in (-2.3, 2.3):
                c = F(a, 0, b); m.tornito('marmo', (c[0], c[2]), [(.42, s.y0+y), (.42, s.y0+y+.12), (.36, s.y0+y+.2), (.38, s.y0+y+.3), (.27, s.y0+y+.38), (.25, s.y0+y+4.3)], 20, (.66, .40, .36), .5); s.capitello(a, b, y+4.3, .50, .25, .33); sc('marmo', a-.36, a+.36, y+4.8, y+5.0, b-.36, b+.36)
        for e in (-1, 1): sc('doratura', ca-r-.3, ca+r+.3, y+5.0, y+5.4, *sorted((e*2.05, e*2.55)), O); sc('doratura', *sorted((ca+e*(r-.25), ca+e*(r+.25))), y+5.0, y+5.4, -2.5, 2.5, O); s.testa('fregio', -2.3, 2.3, y+5.05, y+5.35, ca+e*(r+.256), e)
        K, J = 24, 8; f = lambda t, q: F(ca+2.0*math.cos(q)*math.cos(t), y+5.4+1.35*math.sin(q), 2.2*math.cos(q)*math.sin(t))       # cupoletta a costoloni
        for k in range(8):
            t = 2*math.pi*(k+.5)/8
            for j in range(J): q0, q1 = math.pi/2*j/J, math.pi/2*(j+1)/J; w = .035; m.quad('doratura', f(t-w, q0), f(t+w, q0), f(t+w/max(.2, math.cos(q1)), q1), f(t-w/max(.2, math.cos(q1)), q1), O, .5)
        c = F(ca, 0, 0); m.tornito('doratura', (c[0], c[2]), [(.25, s.y0+y+6.70), (.3, s.y0+y+6.8), (.12, s.y0+y+6.95), (.16, s.y0+y+7.1), (.0, s.y0+y+7.3)], 12, O, .5)
        AD.altare(s, ca, y)
        s.polittico(51.3, y); s.seggi(y)
    def seggi(s, y):
        """seggi di marmo attorno all'abside, con statue di santi (Giordano); forme ipotetiche"""
        F, m = s.F, s.m; n = 11
        for i in range(n):
            t = -math.pi/2+math.pi*(i+.5)/n; c, si = math.cos(t), math.sin(t); p = F(UC+3.95*c, 0, 3.95*si); d = s.n(-c, -si); tt = (-d[2], d[0]); D = Duomo(m, telaio((p[0], s.y0+y, p[2]), tt, (d[0], d[2])), s.y0+y); w = .5
            D.scatola('marmo', -w, w, 0, .45, 0, .55); D.scatola('marmo', -w-.03, w+.03, .45, .52, 0, .60); [D.scatola('marmo', x-.05, x+.05, .45, .92, 0, .52) for x in (-w, w)]
            for x in (-w+.02, w-.02): q = D.F(x, 0, .10); m.tornito('marmo', (q[0], q[2]), [(.07, s.y0+y+.92), (.045, s.y0+y+1.0), (.04, s.y0+y+1.75), (.08, s.y0+y+1.85)], 8, (.8, .6, .54), .5)
            D.scatola('marmo', -w-.06, w+.06, 1.85, 2.05, 0, .26); D.modanatura('marmo', -w-.06, w+.06, .2, 1, 2.05, [(0, 0), (.08, .02), (.10, .10), (0, .12)]); s2 = 'pol_nicchie'; j = i % 3
            D.lato(s2, -.36, .36, .98, 1.80, .02, 1, (j/3+.02, .03, (j+1)/3-.02, .97)); D.scatola('marmo', -w, w, .52, .98, 0, .06, (.75, .55, .5))
    def polittico(s, a, y):
        """Polittico Della Rovere (Foppa e Brea, 1490): pezzo autentico, dipinti da fotografia di pubblico dominio; cornice modellata"""
        p = s.F(a, 0, 0); d = s.n(-1, 0); D = Duomo(s.m, telaio((p[0], s.y0+y, p[2]), (d[2], -d[0]), (d[0], d[2])), s.y0+y); O = (.95, .74, .38); sc = lambda *q: D.scatola('doratura', *q, O); L = D.lato; m = s.m
        D.scatola('marmo', -1.6, 1.6, 0, .85, -.35, .30); D.scatola('legno', -1.45, 1.45, .85, 5.3, -.30, .0, (.45, .30, .18)); sc(-1.55, 1.55, .85, .93, 0, .26)
        for n, x0, x1 in (('pol_cena', -1.18, -.52), ('pol_magi', -.44, .44), ('pol_patmos', .52, 1.18)): L(n, x0, x1, .96, 1.26, .05, 1)
        def corn(x0, x1, y, k=1.0): D.modanatura('doratura', x0, x1, 0, 1, y, [(0, 0), (.10*k, 0), (.10*k, .03), (.16*k, .06), (.18*k, .11), (.24*k, .13), (.24*k, .17), (0, .18)], O); [L('pol_cornice', x0+(x1-x0)*q/2, x0+(x1-x0)*(q+1)/2, y-.10, y, .035, 1) for q in range(2)]
        def pil(x, y0, y1, w=.07, d=.10): D.scatola('doratura', x-w, x+w, y0, y1, 0, d, O); L('pol_candelabra', x-w*.85, x+w*.85, y0+.05, y1-.10, d+.003, 1); D.scatola('doratura', x-w-.02, x+w+.02, y1-.09, y1, 0, d+.03, O)
        corn(-1.52, 1.52, 1.29); B0, B1 = 1.47, 3.02
        for n, c, w, h in (('pol_battista', -.80, .33, 1.38), ('pol_madonna', 0, .39, 1.55), ('pol_evangelista', .80, .33, 1.38)):
            L(n, c-w, c+w, B0, B0+h, .02, 1); r = w+.035; ys = B0+h-w*.98
            for i in range(14):
                t0, t1 = math.pi*i/14, math.pi*(i+1)/14; g = lambda t, q, z: D.F(c+q*math.cos(t), ys+q*math.sin(t), z); s_ = D.n(0, 1)
                D._f('doratura', [g(t0, r-.045, .10), g(t1, r-.045, .10), g(t1, r+.03, .10), g(t0, r+.03, .10)], s_, O); m.quad('doratura', g(t0, r-.045, .10), g(t1, r-.045, .10), g(t1, r-.045, .02), g(t0, r-.045, .02), O, .5)
                x0, x1 = c+(r+.03)*math.cos(t0), c+(r+.03)*math.cos(t1); D._f('calce', [D.F(x0, ys+(r+.03)*math.sin(t0), .09), D.F(x1, ys+(r+.03)*math.sin(t1), .09), D.F(x1, 3.04, .09), D.F(x0, 3.04, .09)], s_, (.30, .46, .52))
        for x in (-1.20, -.43, .43, 1.20): pil(x, B0, 2.55 if abs(x) < 1 else B1)
        L('pol_nsx', -1.44, -1.28, B0+.02, B1, .03, 1); L('pol_ndx', 1.28, 1.44, B0+.02, B1, .03, 1); [D.scatola('doratura', x-.02, x+.02, B0, B1, 0, .08, O) for x in (-1.47, 1.47)]
        corn(-1.52, 1.52, 3.05); [L('pol_sibille', x0, x0+.98, 3.24, 3.46, .03, 1) for x0 in (-1.45, -.49, .47)]; corn(-1.52, 1.52, 3.46, .8)
        for n, c in (('pol_dottori1', -.82), ('pol_dottori2', .82)): L(n, c-.33, c+.33, 3.66, 4.20, .02, 1)
        L('pol_nicchie', -.42, .42, 3.66, 4.20, .06, 1); L('pol_nsu', -1.40, -1.24, 3.66, 4.20, .03, 1); L('pol_ndu', 1.24, 1.40, 3.66, 4.20, .03, 1); [pil(x, 3.64, 4.24, .05, .09) for x in (-1.19, -.46, .46, 1.19)]; corn(-1.46, 1.46, 4.26)
        L('pol_sebastiano', -.17, .17, 4.46, 4.96, .10, 1); D.scatola('doratura', -.30, .30, 4.44, 5.0, 0, .095, O); corn(-.34, .34, 5.0)
        for n, c in (('pol_lun1', -.80), ('pol_lun2', .80)): L(n, c-.36, c+.36, 4.45, 4.82, .02, 1); [D._f('doratura', [D.F(c+q*math.cos(t), 4.45+q*1.0*math.sin(t), .07) for q, t in ((.36, t0), (.36, t1), (.44, t1), (.44, t0))], D.n(0, 1), O) for t0, t1 in ((math.pi*i/12, math.pi*(i+1)/12) for i in range(12))]
        for x in (-1.32, -.55, .55, 1.32): c = D.F(x, 0, .02); m.tornito('doratura', (c[0], c[2]), [(.07, D.y0+4.44), (.05, D.y0+4.5), (.075, D.y0+4.62), (.055, D.y0+4.78), (.03, D.y0+4.85), (.045, D.y0+4.93), (0, D.y0+5.0)], 9, (.85, .52, .34), .5)
    def crocifisso(s, a=43.35, y=5.80):
        """crocifisso marmoreo autentico (oggi nella cattedrale nuova): croce traforata spessa 8 cm, corpo modellato sulla fotografia.
        Collocazione ipotetica su una trave davanti al presbiterio: Giordano cita un grande crocifisso 'con lo ornamento' senza dire dove"""
        import cv2, os
        from shapely.geometry import Point, box as rett; from shapely.ops import unary_union; from shapely import constrained_delaunay_triangles
        F, m = s.F, s.m; im = cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'riferimenti', 'derivate', 'crocifisso.png')).astype(np.float32)/255; H, W_ = im.shape[:2]; px = 2.0/H; g = im.mean(2); mi = np.clip(cv2.GaussianBlur(g, (0, 0), 1.8)-cv2.GaussianBlur(g, (0, 0), 8), -.12, .12)
        G = lambda x, z, d: F(a-d, y+2.0-z*px, (W_/2-x)*px); fronte = s.n(-1, 0); T = .08; CR = (.62, .55, .46)
        # croce: solo geometria, terminazioni trilobe; forme ipotetiche dove la foto non e' leggibile
        hw = 47; cx, cz = 412, 396; lobo = lambda x, z, r: Point(x, z).buffer(r, 12); capo = lambda x, z, dx, dz: [lobo(x, z, 52), lobo(x+dx*48, z+dz*48, 40), lobo(x-dx*4+dz*50, z-dz*4+dx*50, 36), lobo(x-dx*4-dz*50, z-dz*4-dx*50, 36)]
        croce = unary_union([rett(cx-hw, 118, cx+hw, H), rett(118, cz-hw, 706, cz+hw)]+capo(cx, 108, 0, -1)+capo(114, cz, -1, 0)+capo(710, cz, 1, 0)+[rett(cx-78, H-60, cx+78, H)]).buffer(5).buffer(-5)
        def lastra(pg, d0, d1, col):
            for t in constrained_delaunay_triangles(pg).geoms:
                if t.area > 0:
                    P = [G(p[0], p[1], d1) for p in list(t.exterior.coords)[:3]]; P = P if np.dot(np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0])), fronte) > 0 else P[::-1]; m.tri('marmo', *P, col, .6)
                    if d0 == 0: Q = [G(p[0], p[1], 0) for p in list(t.exterior.coords)[:3]]; Q = Q if np.dot(np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0])), fronte) < 0 else Q[::-1]; m.tri('marmo', *Q, col, .6)
            for an in [pg.exterior]+list(pg.interiors):
                c = list(an.coords)
                for p, q in zip(c, c[1:]):
                    n = np.array([q[1]-p[1], -(q[0]-p[0])]); M_ = Point((p[0]+q[0])/2+n[0]*.02/max(.02, np.hypot(*n))*50, (p[1]+q[1])/2+n[1]*.02/max(.02, np.hypot(*n))*50); n = -n if pg.contains(M_) else n
                    w = np.subtract(G(n[0], n[1], 0), G(0, 0, 0)); X = [G(p[0], p[1], d0), G(q[0], q[1], d0), G(q[0], q[1], d1), G(p[0], p[1], d1)]; X = X if np.dot(np.cross(np.subtract(X[1], X[0]), np.subtract(X[3], X[0])), w) > 0 else X[::-1]; m.quad('marmo', *X, col, .55)
        croce = croce.segmentize(30); lastra(croce, 0, T-.022, CR); lastra(croce.difference(croce.buffer(-13)).buffer(0), T-.022, T, CR); lastra(croce.buffer(-20).difference(croce.buffer(-25)).buffer(0), T-.022, T-.010, CR)
        for x, z in ((cx, 104), (110, cz), (714, cz)): lastra(lobo(x, z, 30).difference(lobo(x, z, 23)), T-.022, T-.006, CR); [lastra(lobo(x+15*math.cos(t), z+15*math.sin(t), 8), T-.022, T-.002, CR) for t in (math.pi*2*k/5+.3 for k in range(5))]; lastra(lobo(x, z, 7), T-.022, T, CR)
        lastra(rett(cx-34, 268, cx+34, 304), T-.022, T+.012, CR)
        # corpo dalla fotografia: solo forma, il colore e' del marmo
        # corpo: unione morbida di capsule (pixel della foto): x0, y0, raggio, sporgenza, x1, y1, raggio, sporgenza
        K = [(350, 372, 44, 22, 352, 380, 44, 24), (358, 388, 36, 70, 362, 408, 27, 82), (374, 430, 20, 52, 396, 462, 24, 50), (384, 488, 38, 40, 424, 488, 38, 42), (396, 520, 38, 38, 416, 556, 36, 40), (388, 612, 34, 42, 440, 616, 34, 42), (384, 650, 36, 40, 446, 652, 36, 40),
             (366, 464, 22, 42, 290, 440, 16, 32), (290, 440, 16, 32, 160, 396, 11, 16), (160, 396, 12, 16, 143, 390, 13, 16), (440, 462, 22, 42, 505, 428, 16, 32), (505, 428, 16, 32, 612, 372, 11, 16), (612, 372, 12, 16, 636, 364, 13, 16),
             (386, 670, 26, 40, 384, 712, 23, 56), (384, 712, 23, 56, 402, 848, 13, 26), (434, 670, 26, 40, 434, 712, 23, 58), (434, 712, 23, 58, 424, 848, 13, 28), (404, 852, 14, 30, 412, 880, 15, 34)]
        ps = 3.2; xx, zz = np.meshgrid(np.arange(120, 662, ps), np.arange(322, 902, ps)); S = np.zeros_like(xx, np.float32)
        for x0, w0, r0, d0, x1, w1, r1, d1 in K:
            dx, dz = x1-x0, w1-w0; t = np.clip(((xx-x0)*dx+(zz-w0)*dz)/max(1, dx*dx+dz*dz), 0, 1); d2 = (xx-x0-dx*t)**2+(zz-w0-dz*t)**2; rr = r0+(r1-r0)*t; h = np.where(d2 < rr*rr, d0+(d1-d0)*t+np.sqrt(np.maximum(rr*rr-d2, 0)), 0); k = 9; e = np.clip(.5+.5*(S-h)/k, 0, 1); S = np.where((S > 0) & (h > 0), h*(1-e)+S*e+k*e*(1-e), np.maximum(S, h))
        B = S > 4; f = cv2.GaussianBlur(B.astype(np.float32), (0, 0), 2.2); S = cv2.GaussianBlur(S.astype(np.float32), (0, 0), 1.3)*px+cv2.remap(mi, xx.astype(np.float32), zz.astype(np.float32), cv2.INTER_LINEAR)*.13*np.clip(f*2-1, 0, 1); lat = np.array(F(0, 0, -1))-np.array(F(0, 0, 0)); fr = np.array(fronte, float); vert = np.array([0., 1., 0.])
        C = (f[:-1, :-1]+f[1:, 1:]+f[1:, :-1]+f[:-1, 1:])/4 > .5; gz, gx = np.gradient(f); g2 = gx*gx+gz*gz+1e-6; ny_, nx_ = C.shape; pad = np.pad(C, 1); bordo = ~(pad[:-1, :-1] & pad[1:, :-1] & pad[:-1, 1:] & pad[1:, 1:]); dx = np.where(bordo, np.clip((.5-f)*gx/g2, -.9, .9), 0)*ps; dz = np.where(bordo, np.clip((.5-f)*gz/g2, -.9, .9), 0)*ps; X = xx+dx; Z = zz+dz
        luce = np.clip(1+(cv2.remap(cv2.GaussianBlur(g, (0, 0), 2), xx.astype(np.float32), zz.astype(np.float32), cv2.INTER_LINEAR)-.6)*.9, .62, 1.06); hz, hx = np.gradient(S, ps*px); Nn = fr-lat*hx[..., None]+vert*hz[..., None]; Nn /= np.linalg.norm(Nn, axis=-1, keepdims=True); base = T-.024
        for j in range(ny_):
            for i in range(nx_):
                if not C[j, i]: continue
                k = [(j+1, i), (j+1, i+1), (j, i+1), (j, i)]; P = [G(X[q], Z[q], T-.01+float(S[q])) for q in k]; N = [tuple(Nn[q]) for q in k]; c = float(luce[j, i]); col = (.80*c, .74*c, .65*c)
                if np.dot(np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0])), fronte) < 0: P, N = P[::-1], N[::-1]
                m.quad('marmo', *P, col, .62, tuple(N))
                for (dj, di), (p, q) in (((1, 0), ((j+1, i), (j+1, i+1))), ((-1, 0), ((j, i), (j, i+1))), ((0, 1), ((j, i+1), (j+1, i+1))), ((0, -1), ((j, i), (j+1, i)))):
                    if pad[j+1+dj, i+1+di]: continue
                    s._f('marmo', [G(X[p], Z[p], base), G(X[q], Z[q], base), G(X[q], Z[q], T-.01+float(S[q])), G(X[p], Z[p], T-.01+float(S[p]))], lat*di-vert*dj, (.9, .85, .77), .5)
        s.scatola('marmo', a-.14, a+.06, y-.14, y+.04, -.30, .30); s.scatola('legno', a-.16, a+.10, y-.42, y-.14, -4.32, 4.32, NOCE); s.testa('fregio2', -4.3, 4.3, y-.40, y-.16, a-.165, -1); s.testa('fregio2', -4.3, 4.3, y-.40, y-.16, a+.105, 1)
        for e in (-1, 1): s.scatola('legno', a-.13, a+.07, y-1.0, y-.42, *sorted((e*4.02, e*4.32)), NOCE); [s.candeliere(a, e*q, y-.14, .42) for q in (1.5, 2.3)]

    def lampade(s):
        for a in (6.3, 16.3): [s.lampada(a, e*2.9, 5.6, 14.4, .8) for e in (-1, 1)]
        for a in (6.3, 16.3, 26.3, 36.3):
            for e in (-1, 1): s.lampada(a, e*7.0, 4.4, 9.3, .7)
        for a in (28.0, 35.0): [s.lampada(a, e*2.9, 5.4, 14.4, .6) for e in (-1, 1)]
        s.lampada(45.0, 0, 5.4, 12.8, .8)

VARCHI = [(9.5, 2.5, 3.6), (23.5, 2.0, 3.6)]       # San Giovanni, battistero: posizione documentata, forma dell'arco ipotetica
TAVOLE = {(5, 1): 'tavola1', (7, 1): 'tavola2', (1, -1): 'tavola0', (3, -1): 'tavola3', (5, -1): 'tavola4', (7, -1): 'tavola5'}
SCENE = ['scena0', 'scena1', 'scena2', 'scena3', 'scena4', 'scena5', 'scena6', 'scena7', 'scena9', 'scena11', 'scena13', 'scena14', 'scena15', 'scena8', 'scena10', 'scena12']
