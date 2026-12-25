"""S. Giacomo in Valloria, dei Minori Osservanti: esiste ancora, sul colle sopra il porto (restaurata nel 2023-26).
Posizione e asse dall'edificio attuale (OpenStreetMap). Terreno donato nel 1470, chiesa finita verso il 1476 (vetrata del rosone di Oberto D'Oria).
Misure e volumi da G.B.M. Venturino, "La chiesa fantasma": larga 19 m e lunga 43, navata larga 10 e alta 10 alle mensole, colmo a 15, dieci cappelle laterali,
presbiterio di 10 m, abside semiottagonale di 7, facciata a ponente in mattoni con rosone, campanile di circa 22 m a cuspide.
Ipotetici: finiture, finestre delle cappelle, chiostro e dormitori (documentati, ma senza rilievo antico)."""
import math, random
import numpy as np
from maglia import *
C0, U = np.array([391.6, -929.1]), np.array([.7785, -.6277])        # centro della facciata, verso l'abside
MAT = (1, .93, .86); G = 36.0
LUNGA = 43.0

def costruisci(m, T, mon):
    edificio, BI, PI, MA = mon.edificio, mon.BI, mon.PI, mon.MA; F = telaio((C0[0], 0, C0[1]), U); g = G; P = lambda a, b: F(a, 0, b)[::2]
    n = lambda a, b: tuple(np.array(F(a, 0, b)[::2])-np.array(F(0, 0, 0)[::2])); wn, w, L, H, HC = 5.6, 9.5, 26.0, 10.6, 4.9; col = MAT
    lato = lambda s: 1 if s > 0 else -1
    # navata: fianchi alti con finestre, capriate coperte da tetto a due falde
    def falde(a0, a1, b, y, yk, sp=.45):
        k = (yk-y)/b
        for s in (-1, 1):
            q = [F(a0, y-k*sp, s*(b+sp)), F(a1, y-k*sp, s*(b+sp)), F(a1, yk, 0), F(a0, yk, 0)]; nv = np.cross(np.subtract(q[1], q[0]), np.subtract(q[3], q[0])); m.quad('tetto', *(q if nv[1] > 0 else q[::-1]))
            z = [F(a0, y-k*sp-.16, s*(b+sp)), F(a1, y-k*sp-.16, s*(b+sp)), F(a1, y-k*sp, s*(b+sp)), F(a0, y-k*sp, s*(b+sp))]; nv = np.cross(np.subtract(z[1], z[0]), np.subtract(z[3], z[0])); d = n(0, s); m.quad('legno', *(z if nv[0]*d[0]+nv[2]*d[1] > 0 else z[::-1]), (.5, .38, .28))
            z = [F(a0, y-k*sp-.16, s*(b+sp)), F(a1, y-k*sp-.16, s*(b+sp)), F(a1, y-.10, s*b), F(a0, y-.10, s*b)]; nv = np.cross(np.subtract(z[1], z[0]), np.subtract(z[3], z[0])); m.quad('legno', *(z if nv[1] < 0 else z[::-1]), (.45, .34, .25))
        for i in range(int((a1-a0)/.5)): x = a0+.5*i; c = F(x+.25, yk, 0); m.box('tetto', telaio((c[0], 0, c[2]), U), -.26, .26, yk-.05, yk+.07+.02*(i % 3), -.16, .16, (.8, .8, .82))
    for s in (-1, 1):
        ap = [dict(s0=x-.42, s1=x+.42, y0=g+7.7, ys=g+9.3, tipo='tondo', prof=.45, fondo='vetrata', n=8) for x in (2.9, 7.9, 12.9, 17.9, 23.0)]
        muro(m, P(0, s*wn), P(L, s*wn), g+CP(HC), [(g+CP(HC), g+H, 'mattone', col, ap)], [], 'mattone', col, n(0, s))
        # cappelle: corpo basso, contrafforti fra l'una e l'altra
        q0, q1 = sorted((s*wn, s*w)); ap = [dict(s0=x-.38, s1=x+.38, y0=g+2.6, ys=g+3.7, tipo='tondo', prof=.4, fondo='vetrata', n=8) for x in (2.7, 7.4, 12.0, 16.6, 21.2)]
        muro(m, P(.3, s*w), P(L-(0 if s < 0 else 2.2), s*w), g-7, [(g-7, g+.6, 'pietra', PI, []), (g+.6, g+HC, 'mattone', col, ap if s < 0 else ap[:4])], [], 'mattone', col, n(0, s))
        for x in (.62, 5.05, 9.7, 14.3, 18.9, 23.4): m.box('mattone', F, x-.32, x+.32, g-7, g+HC-.7, *sorted((s*w, s*(w+.42))), col, fondo=False); a_ = [F(x-.36, g+HC-.75, s*(w+.46)), F(x+.36, g+HC-.75, s*(w+.46)), F(x+.36, g+HC-.35, s*w), F(x-.36, g+HC-.35, s*w)]; nv = np.cross(np.subtract(a_[1], a_[0]), np.subtract(a_[3], a_[0])); m.quad('tetto', *(a_ if nv[1] > 0 else a_[::-1]))
        a1 = L-(0 if s < 0 else 2.2); yt = g+7.35; q = [F(-.05, g+HC-.18, s*(w+.45)), F(a1+.2, g+HC-.18, s*(w+.45)), F(a1+.2, yt, s*wn), F(-.05, yt, s*wn)]; nv = np.cross(np.subtract(q[1], q[0]), np.subtract(q[3], q[0])); m.quad('tetto', *(q if nv[1] > 0 else q[::-1]))
        muro(m, P(a1, s*wn), P(a1, s*w), g-7, [(g-7, g+HC, 'mattone', col, [])], [(0, g+yt-g), (w-wn, g+HC)], 'mattone', col, n(1, 0))
    falde(-.35, L+.25, wn, g+H, g+15)
    # facciata a ponente: mattoni, rosone, portale archiacuto di marmo, lesene e archetti
    ap = [dict(s0=w-1.15, s1=w+1.15, y0=g-.1, ys=g+3.3, tipo='tondo', prof=.75, fondo='porta', mostra='marmo', col_mostra=MA, n=16)]+[dict(s0=w+x-.45, s1=w+x+.45, y0=g+2.4, ys=g+3.9, tipo='tondo', prof=.45, fondo='vetrata', n=8) for x in (-7.5, 7.5)]
    alto = lambda b: g+(H+4.4*(1-abs(b)/wn) if abs(b) <= wn+.001 else 7.35-(abs(b)-wn)*(7.35-HC)/(w-wn))+.02
    muro(m, P(0, -w), P(0, w), g-4, [(g-4, g+.6, 'pietra', PI, []), (g+.6, g+7.4, 'mattone', col, ap)] if False else [(g-4, g+HC, 'mattone', col, ap)], [(0, alto(-w)), (w-wn, alto(-wn-.01)), (w-wn+.01, alto(-wn-.01)), (w+wn-.01, alto(wn+.01)), (w+wn, alto(wn+.01)), (2*w, alto(w))], 'mattone', col, n(-1, 0))
    b0 = -wn; base = alto(wn+.01); R = 1.75; yr = g+9.0; K = 40       # timpano con il foro del rosone
    def fronte(b, y): return F(0, y, b)
    ang = sorted([2*math.pi*i/K for i in range(K+1)]+[math.atan2(y-yr, b) % (2*math.pi) for y, b in ((base, wn), (base, -wn), (g+H+.02, wn), (g+H+.02, -wn))])          # con gli spigoli del timpano
    def bordo(t):                                     # raggio dal centro del rosone al contorno del timpano
        c, s_ = math.cos(t), math.sin(t); best = 99
        if c: best = min(best, wn/abs(c))
        if s_ < 0: best = min(best, (yr-base)/-s_)
        d = 4.4/wn; den = s_+d*abs(c); num = g+H+4.42-yr
        if den > 1e-6: best = min(best, num/den)
        return best
    for t0, t1 in zip(ang, ang[1:]):
        q = lambda t, r, a=0: F(a, yr+r*math.sin(t), r*math.cos(t)); r0, r1 = bordo(t0), bordo(t1); Q = [q(t0, R), q(t1, R), q(t1, r1), q(t0, r0)]; nv = np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0])); d = n(-1, 0); m.quad('mattone', *(Q if nv[0]*d[0]+nv[2]*d[1] > 0 else Q[::-1]), col)
        for ra, rb, aa, ab, mt, cc in ((R+.16, R-.02, -.06, -.06, 'marmo', MA), (R-.02, R-.30, -.06, .30, 'marmo', (.92, .90, .86))):
            Q = [q(t0, rb, ab), q(t1, rb, ab), q(t1, ra, aa), q(t0, ra, aa)]; nv = np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0])); m.quad(mt, *(Q if nv[0]*d[0]+nv[2]*d[1] > 0 else Q[::-1]), cc)
        Q = [q(t0, R-.28, .32), q(t1, R-.28, .32), F(.32, yr, 0)]; nv = np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0])); m.tri('vetrata', *(Q if nv[0]*d[0]+nv[2]*d[1] > 0 else Q[::-1]))
    for i in range(12): t = 2*math.pi*i/12; c, s_ = math.cos(t), math.sin(t); A, B = F(.24, yr+.30*s_, .30*c), F(.24, yr+(R-.3)*s_, (R-.3)*c); mon.torri.palo(m, A, B, .055, .055, MA, 'marmo', 6) if hasattr(mon, 'torri') and hasattr(mon.torri, 'palo') else asta(m, A, B, .055, MA)
    # presbiterio e abside semiottagonale
    a0, a1, bp, hp = L, L+10.1, 4.45, 9.3
    for s in (-1, 1): muro(m, P(a0, s*bp), P(a1, s*bp), g-7, [(g-7, g+.6, 'pietra', PI, []), (g+.6, g+hp, 'mattone', col, [dict(s0=x-.5, s1=x+.5, y0=g+4.2, ys=g+6.8, tipo='tondo', prof=.45, fondo='vetrata', n=8) for x in (3.0, 7.0)])], [], 'mattone', col, n(0, s))
    falde(a0, a1+.1, bp, g+hp, g+12.7)
    muro(m, P(L, -wn), P(L, wn), g-7, [(g-7, g+H, 'mattone', col, [])], [(0, g+H), (wn, g+15), (2*wn, g+H)], 'mattone', col, n(1, 0))
    V = [(a1, -3.9), (a1+3.2, -3.9), (a1+6.9, -1.7), (a1+6.9, 1.7), (a1+3.2, 3.9), (a1, 3.9)]; ha = 8.6; c = (a1+2.6, 0)
    muro(m, P(a1, -bp), P(a1, bp), g-7, [(g-7, g+hp, 'mattone', col, [])], [(0, g+hp), (bp, g+12.7), (2*bp, g+hp)], 'mattone', col, n(1, 0))
    for p, q in zip(V, V[1:]):
        d = (q[1]-p[1], -(q[0]-p[0])); l = math.dist(p, q); muro(m, P(*p), P(*q), g-8, [(g-8, g+.6, 'pietra', PI, []), (g+.6, g+ha, 'mattone', col, [dict(s0=l/2-.5, s1=l/2+.5, y0=g+3.8, ys=g+6.4, tipo='tondo', prof=.45, fondo='vetrata', n=8)] if l > 3 and p[0] != q[0]-3.2 else [])], [], 'mattone', col, n(*d))
        o = lambda v: F(c[0]+(v[0]-c[0])*1.1, g+ha-.12, v[1]*1.1); Q = [o(p), o(q), F(c[0], g+11.4, 0)]; nv = np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0])); m.tri('tetto', *(Q if nv[1] > 0 else Q[::-1]))
    # campanile a cuspide con quattro pinnacoli, fra presbiterio e abside, a sinistra
    ca = F(a1-1.6, 0, -6.35); mon.torre_quadra(m, T, ca[0], ca[2], 3.7, 18, random.Random(76), 'mattone', col, 'pietra', PI, ang=math.atan2(U[1], U[0]), tetto=4.6, zoccolo=.15, y0=g-1)
    for i in (-1, 1):
        for j in (-1, 1): q = F(a1-1.6+i*1.75, 0, -6.35+j*1.75); m.tornito('mattone', (q[0], q[2]), [(.26, g+17), (.26, g+17.9), (0, g+19.4)], 6, col)
    m.tornito('ferro', (ca[0], ca[2]), [(.04, g+21.4), (.04, g+23.2)], 5); m.box('ferro', telaio((ca[0], 0, ca[2]), U), -.45, .45, g+22.5, g+22.58, -.04, .04)
    # chiostro e dormitori verso il mare (documentati; pianta ipotetica), su muri di sostruzione
    q0, d, W = 11.6, 5.4, 25.0; o = 1.2; gc = g-1.4; A0, A1 = 3.0, 31.0
    edificio(m, F, A0, A1, q0+W-d, q0+W, gc, 7.6, 'muratura', (.97, .92, .80), 2, 'a', giu=17, portico=[0], passo=3.0, w=.8, hf=1.3)
    edificio(m, F, A0, A0+d, q0, q0+W-d, gc, 7.3, 'muratura', (.98, .93, .82), 2, 'b', giu=13, portico=[1], passo=3.0, w=.8, hf=1.3)
    edificio(m, F, A1-d, A1, q0, q0+W-d, gc, 7.3, 'muratura', (.97, .91, .80), 2, 'b', giu=13, portico=[3], passo=3.0, w=.8, hf=1.3)
    m.quad('selciato', *[F(a, gc+.04, b) for a, b in ((A0+d-.1, q0-2.2), (A1-d+.1, q0-2.2), (A1-d+.1, q0+W-d+.1), (A0+d-.1, q0+W-d+.1))][::-1]) if sopra(F, gc, A0, A1, q0) else m.quad('selciato', *[F(a, gc+.04, b) for a, b in ((A0+d-.1, q0-2.2), (A1-d+.1, q0-2.2), (A1-d+.1, q0+W-d+.1), (A0+d-.1, q0+W-d+.1))])
    for a0_, a1_ in ((A0+d, A1-d),): muro(m, P(a0_, q0-2.1), P(a1_, q0-2.1), gc-8, [(gc-8, gc+.05, 'pietra', PI, [])], [], 'pietra', PI, n(0, -1))
    z = F((A0+A1)/2, 0, q0+8); m.tornito('marmo', (z[0], z[2]), [(.95, gc), (.95, gc+.12), (.80, gc+.14), (.74, gc+.75), (.86, gc+.82), (.86, gc+.92), (.62, gc+.92), (.60, gc+.3), (0, gc+.3)], 16, (.86, .84, .80))
    return dict(centro=[round(float(x), 1) for x in F(18, g+8, 0)], fronte=[round(float(x), 1) for x in F(-26, g+6, -9)])

def CP(h): return h+1.2
def sopra(F, y, a0, a1, b):
    q = [np.array(F(a, y, z)) for a, z in ((a0, b), (a1, b), (a1, b+5))]; return np.cross(q[1]-q[0], q[2]-q[0])[1] < 0
def asta(m, A, B, r, col, k=6):
    A, B = np.array(A), np.array(B); d = B-A; d /= np.linalg.norm(d); e = np.cross(d, [0, 1, 0] if abs(d[1]) < .9 else [1, 0, 0]); e /= np.linalg.norm(e); f = np.cross(d, e); p = lambda X, t: tuple(X+r*(math.cos(t)*e+math.sin(t)*f))
    for i in range(k):
        t0, t1 = 2*math.pi*i/k, 2*math.pi*(i+1)/k; q = [p(A, t0), p(A, t1), p(B, t1), p(B, t0)]; nv = np.cross(np.subtract(q[1], q[0]), np.subtract(q[3], q[0])); o = math.cos((t0+t1)/2)*e+math.sin((t0+t1)/2)*f; m.quad('marmo', *(q if np.dot(nv, o) > 0 else q[::-1]), col)
