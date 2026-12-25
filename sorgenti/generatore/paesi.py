"""Paesi della costa e delle valli vicine, a bassa risoluzione: Albissola Marina, Albisola Superiore, Celle, Lavagnola, Legino, Zinola, Valleggia, Quiliano, Vado.
Posizione: chiese di oggi per Albisola Superiore, Celle e Vado; per gli altri il nucleo odierno, approssimato. Esistenza documentata prima del 1525; forma e numero delle case ipotetici.
Appigli: Legino 275 fuochi sparsi con torri e quattro chiese (Giustiniani, 1537); castellaro di Albisola (1121-22) e S. Nicolo'; ponte di Zinola del 1434; S. Salvatore di Valleggia ricostruito nel Quattrocento;
castello di Quiliano. Le fortificazioni di Celle del tardo Cinquecento e le ville settecentesche non ci sono ancora."""
import os, math, random
import numpy as np
from maglia import *
import lontano as LO
# nome, lat, lon, case, forma, raggio (m), chiesa, castello (dlat, dlon) o torri sparse
P = [('albissola_marina', 44.3273, 8.5032, 74, 'riva', 210, True, None, 0), ('albisola_superiore', 44.34006, 8.50882, 84, 'nucleo', 130, True, 'monte', 0), ('celle', 44.34642, 8.54381, 104, 'riva', 270, True, None, 1),
     ('lavagnola', 44.3190, 8.4640, 46, 'nucleo', 120, True, None, 0), ('legino', 44.2990, 8.4600, 92, 'sparso', 620, True, None, 7), ('zinola', 44.2875, 8.4470, 16, 'sparso', 170, False, None, 1),
     ('valleggia', 44.2830, 8.4270, 42, 'nucleo', 110, True, None, 0), ('quiliano', 44.2925, 8.4130, 62, 'nucleo', 140, True, 'monte', 0), ('vado', 44.26945, 8.43530, 52, 'nucleo', 150, True, None, 1)]
INT = [(1, .92, .78), (1, .86, .68), (.98, .80, .64), (1, .96, .88), (.96, .88, .76), (1, .90, .72)]

def posa(alt):
    """sagome delle case per paese: (x, z, angolo, larghezza, profondita', altezza, tipo)"""
    out = {}
    for k, (nome, la, lo, n, forma, raggio, chiesa, cast, torri) in enumerate(P):
        R = random.Random(500+k); cx, cz = (float(v) for v in LO.geo(la, lo)); q = lambda x, z: float(alt(np.array([x]), np.array([z]))[0][0]); ok = lambda x, z: min(q(x+a, z+b) for a, b in ((0, 0), (16, 0), (-16, 0), (0, 16), (0, -16))) > 2.2
        mx = mz = 0.                                    # direzione del mare (o della discesa)
        for i in range(24):
            for d in (120, 240, 380, 560): a = i*math.pi/12; h = q(cx+d*math.cos(a), cz+d*math.sin(a)); w = max(0, 6-h)/d; mx += w*math.cos(a); mz += w*math.sin(a)
        if forma == 'riva' and not (mx or mz): forma = 'nucleo'
        v = np.array([mx, mz])/(math.hypot(mx, mz) or 1) if mx or mz else np.array([1., 0.]); u = np.array([-v[1], v[0]]); C = []; pieno = []
        def metti(x, z, ang, w, d, h, tipo, spazio=0.):
            r = math.hypot(w, d)/2
            if not ok(x, z): return False
            c, s = math.cos(ang), math.sin(ang)
            for (x1, z1, a1, w1, d1, *_ ) in pieno:                     # assi separatori: due case non si toccano mai
                if math.hypot(x-x1, z-z1) > r+math.hypot(w1, d1)/2+spazio: continue
                sep = False; c1, s1 = math.cos(a1), math.sin(a1); dx, dz = x1-x, z1-z
                for ax, az in ((c, s), (-s, c), (c1, s1), (-s1, c1)):
                    ra = abs(ax*c+az*s)*w/2+abs(-ax*s+az*c)*d/2+abs(ax*c1+az*s1)*w1/2+abs(-ax*s1+az*c1)*d1/2
                    if abs(ax*dx+az*dz) >= ra+spazio-.02: sep = True; break
                if not sep: return False
            pieno.append((x, z, ang, w, d, h, tipo)); return True
        if forma == 'riva':                             # la linea del mare vera, poi file di case addossate parallele alla spiaggia
            riva = lambda s: next((t for t in range(-420, 620, 12) if q(cx+u[0]*s+v[0]*t, cz+u[1]*s+v[1]*t) < .5), 200)
            Sg = np.arange(-raggio, raggio+1, 30); Rv = np.convolve(np.pad([riva(s) for s in Sg], 2, 'edge'), np.ones(5)/5, 'valid')
        if chiesa:
            x, z = (cx, cz) if forma != 'riva' else (cx-v[0]*20, cz-v[1]*20)
            for t in range(40):
                if metti(x, z, math.atan2(u[1], u[0]), 24, 12, 10.5, 'chiesa', 2): break
                x, z = cx-v[0]*12*t+R.uniform(-20, 20), cz-v[1]*12*t+R.uniform(-20, 20)
        if cast:                                        # in cima al colle piu' alto entro 450 m
            g = [(q(cx+r*math.cos(a), cz+r*math.sin(a))-r*.05, r, a) for r in range(150, 451, 50) for a in np.arange(0, 6.28, .26)]; h, r, a = max(g); metti(cx+r*math.cos(a), cz+r*math.sin(a), a, 26, 20, 9, 'castello')
        for t in range(torri*30):
            if sum(c[-1] == 'torre' for c in pieno) >= torri: break
            a, r = R.uniform(0, 6.28), raggio*math.sqrt(R.random()); metti(cx+r*math.cos(a), cz+r*math.sin(a), a, 5.5, 5.5, R.uniform(13, 18), 'torre', 3)
        if forma == 'riva':
            for fila, arretra in enumerate((46, 62, 82, 99)):
                s = -raggio*(1-.13*fila)
                while s < raggio*(1-.13*fila) and len(pieno) < n:
                    w = R.uniform(5.2, 8.6)
                    if R.random() < .07: s += R.uniform(3, 7); continue
                    f = lambda s_: np.array([cx, cz])+u*s_+v*(np.interp(s_, Sg, Rv)-arretra); p, t_ = f(s+w/2), f(s+w)-f(s); metti(p[0], p[1], math.atan2(t_[1], t_[0]), w, R.uniform(9.5, 11.5), R.uniform(7.5, 11.5), 'casa', -.25); s += w
        elif forma == 'nucleo':                         # schiere curve attorno alla chiesa, seguendo il pendio
            giri = 0
            for r in np.arange(24, raggio, 19.5):
                a = R.uniform(0, .6); fine = a+6.283*(1 if r < raggio*.6 else .72)
                while a < fine and len(pieno) < n:
                    w = R.uniform(5.2, 8.2); da = w/r
                    if R.random() < .09: a += 5/r; continue
                    b = a+da/2; e = r*(1+.13*math.sin(2*b+k)); metti(cx+e*math.cos(b)*1.35, cz+e*math.sin(b)*.8, math.atan2(.8*math.cos(b), -1.35*math.sin(b)), w, R.uniform(8.5, 10.5), R.uniform(6.5, 10.5), 'casa', -.2); a += da*(1.0/max(.8, math.hypot(1.35*math.sin(b), .8*math.cos(b))))
        else:                                           # case sparse fra le vigne, a gruppetti
            for t in range(n*14):
                if len(pieno) >= n: break
                a, r = R.uniform(0, 6.28), raggio*math.sqrt(R.random()); x, z, g = cx+r*math.cos(a), cz+r*math.sin(a), R.uniform(0, 3.14)
                for i in range(R.choice((1, 1, 2, 3))): w = R.uniform(6, 10); metti(x, z, g, w, R.uniform(7, 9), R.uniform(5.5, 8), 'casa', -.2 if i else 6); x += (w+R.uniform(0, .4)+1)*math.cos(g); z += (w+1)*math.sin(g)
        out[nome] = pieno
    return out

def casa(m, alt, c, R):
    x, z, ang, w, d, h, tipo = c; U = (math.cos(ang), math.sin(ang)); F = telaio((x, 0, z), U); an = [F(a, 0, b) for a in (-w/2, w/2) for b in (-d/2, d/2)]; H = [float(v) for v in alt(np.array([a[0] for a in an]), np.array([a[2] for a in an]))[0]]; g = max(H)*.5+min(H)*.5; y0 = min(H)-3
    pietra = tipo in ('castello', 'torre'); mat = 'pietra' if pietra else 'intonaco' if tipo == 'chiesa' or R.random() < .8 else 'muratura'; col = (.95, .92, .86) if pietra else (1, .95, .84) if tipo == 'chiesa' else R.choice(INT); yt = g+h
    def q(mt, P_, n, cc=(1, 1, 1)):
        nv = np.cross(np.subtract(P_[1], P_[0]), np.subtract(P_[2], P_[0])); m.quad(mt, *(P_ if np.dot(nv, n) > 0 else P_[::-1]), cc)
    N = lambda a, b: (U[0]*a+F.v[0]*b, 0, U[1]*a+F.v[1]*b) if hasattr(F, 'v') else tuple(np.subtract(F(a, 0, b), F(0, 0, 0)))
    def corpo(a0, a1, b0, b1, y, top, mt, cc):
        for s, a in ((-1, a0), (1, a1)): q(mt, [F(a, y, b0), F(a, y, b1), F(a, top, b1), F(a, top, b0)], N(s, 0), cc)
        for s, b in ((-1, b0), (1, b1)): q(mt, [F(a0, y, b), F(a1, y, b), F(a1, top, b), F(a0, top, b)], N(0, s), cc)
    def luci(a0, a1, b, s, ya, piani, hp):
        k = max(1, int((a1-a0)/2.9))
        for p in range(piani):
            for i in range(k): c_ = a0+(a1-a0)*(i+.5)/k; y = ya+hp*p+hp*.38; q('buio', [F(c_-.45, y, b+s*.05), F(c_+.45, y, b+s*.05), F(c_+.45, y+1.4, b+s*.05), F(c_-.45, y+1.4, b+s*.05)], N(0, s))
    corpo(-w/2, w/2, -d/2, d/2, y0, yt, mat, col)
    if tipo == 'castello':                               # recinto con mastio
        q('pietra', [F(-w/2, yt-1.2, -d/2), F(w/2, yt-1.2, -d/2), F(w/2, yt-1.2, d/2), F(-w/2, yt-1.2, d/2)], (0, 1, 0), (.8, .78, .72)); corpo(-4, 4, -4, 4, yt-2, yt+9, 'pietra', col); q('tetto', [F(-4, yt+9, -4), F(4, yt+9, -4), F(4, yt+9, 4), F(-4, yt+9, 4)], (0, 1, 0))
        for i in range(8):
            for s in (-1, 1): m.box('pietra', F, -w/2+w*i/8+.4, -w/2+w*i/8+2.0, yt, yt+1.3, *((-d/2, -d/2+.7) if s < 0 else (d/2-.7, d/2)), col)
        return
    if tipo == 'torre': q('tetto', [F(-w/2, yt-.8, -d/2), F(w/2, yt-.8, -d/2), F(w/2, yt-.8, d/2), F(-w/2, yt-.8, d/2)], (0, 1, 0)); luci(-w/2, w/2, d/2, 1, g+h*.5, 2, h*.22); luci(-w/2, w/2, -d/2, -1, g+h*.5, 2, h*.22); [m.box('pietra', F, a, a+1.1, yt, yt+1.2, b, b+.6, col) for a in (-w/2, -.55, w/2-1.1) for b in (-d/2, d/2-.6)]; return
    k = .46; e = .35; yk = yt+k*d/2                       # tetto a due falde, colmo lungo la facciata
    for s in (-1, 1): q('tetto', [F(-w/2-.05, yt-k*e, s*(d/2+e)), F(w/2+.05, yt-k*e, s*(d/2+e)), F(w/2+.05, yk, 0), F(-w/2-.05, yk, 0)], (0, 1, 0))
    for s in (-1, 1): T_ = [F(s*w/2, yt, -d/2), F(s*w/2, yt, d/2), F(s*w/2, yk, 0)]; nv = np.cross(np.subtract(T_[1], T_[0]), np.subtract(T_[2], T_[0])); m.tri(mat, *(T_ if np.dot(nv, N(s, 0)) > 0 else T_[::-1]), col)
    if tipo == 'chiesa':
        luci(-w/2, w/2, d/2, 1, g+4, 1, 4); luci(-w/2, w/2, -d/2, -1, g+4, 1, 4); a = w/2-2.4; corpo(a-2.1, a+2.1, d/2-.1, d/2+4.1, y0, g+19, 'pietra', (.98, .93, .85)); b = d/2+2; ap = F(a, g+24, b); V = [F(a+i*2.3, g+19, b+j*2.3) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4): T_ = [V[i], V[(i+1) % 4], ap]; nv = np.cross(np.subtract(T_[1], T_[0]), np.subtract(T_[2], T_[0])); m.tri('tetto', *(T_ if nv[1] > 0 else T_[::-1]))
        for s, b_ in ((-1, d/2-.1), (1, d/2+4.1)): q('buio', [F(a-.8, g+14.5, b_+s*.05), F(a+.8, g+14.5, b_+s*.05), F(a+.8, g+17.5, b_+s*.05), F(a-.8, g+17.5, b_+s*.05)], N(0, s))
        for s in (-1, 1): q('buio', [F(a+s*2.15, g+14.5, b-.8), F(a+s*2.15, g+14.5, b+.8), F(a+s*2.15, g+17.5, b+.8), F(a+s*2.15, g+17.5, b-.8)], N(s, 0))
        return
    piani = max(2, int(h/3)); luci(-w/2, w/2, d/2, 1, g, piani, h/piani); luci(-w/2, w/2, -d/2, -1, g, piani, h/piani)

def costruisci(alt):
    D = posa(alt); tot = 0
    for i, (n, L) in enumerate(D.items()):
        m = Maglia(); R = random.Random(900+i); [casa(m, alt, c, R) for c in L]; m.salva('paese_'+n); print(n, 'case', len(L), 'quota', round(float(np.mean([alt(np.array([c[0]]), np.array([c[1]]))[0][0] for c in L])), 1) if L else '')
    np.save(os.path.join(TMP, 'paesi.npy'), np.array([c[:2] for L in D.values() for c in L])); return ['paese_'+n for n in D]
