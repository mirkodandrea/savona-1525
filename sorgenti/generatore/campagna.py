"""Modellato del suolo fuori dai muri: ondulazioni della piana, solchi d'acqua, particelle spianate con scarpate, fasce sui pendii,
strade incavate. La forma generale segue Besio e il DEM; questo rilievo minuto e' ipotetico."""
import os, numpy as np, cv2
from scipy.ndimage import gaussian_filter, map_coordinates
from maglia import *
from dati import *
import terreno as TR
from roccia import ls, rumore2, occupato
import fiume as FI
RIQ = (-300, 520, -800, 100)      # dove la maglia del terreno e' fitta

def modella(T):
    h = T.h.astype(np.float32); sh = h.shape; z, x = np.mgrid[0:sh[0], 0:sh[1]].astype(np.float32); X, Z = x+T.x0, z+T.z0
    occ = occupato(T, ('citta', 'chiese', 'cattedrale', 'fortificazioni')); lib = ls(3.5, 15, cv2.distanceTransform(1-occ, cv2.DIST_L2, 5))
    cin = TR.maschera(MURA_TERRA+[(540, 100), (597, 72), (606, 135)]+MURA_NORD+MURA_PORTO+[(862, 1085), (800, 1142)]+MURA_LEVANTE+[(650, 1400), (500, 1520), (480, 1620), (440, 1690), (345, 1660)]+MURA_PONENTE[::-1])
    fuori = gaussian_filter((1-cin).astype(np.float32), 3); dc = np.load(os.path.join(TMP, 'dist.npz'))['dc'].astype(np.float32); bordo = np.minimum.reduce([x, z, sh[1]-1-x, sh[0]-1-z])
    w = lib*ls(30, 70, dc)*ls(1.6, 2.6, h)*ls(5, 80, bordo)*ls(22, 45, np.hypot(X-FI.XP, Z-FI.ZP)); fitto = ls(0, 30, np.minimum.reduce([X-RIQ[0], RIQ[1]-X, Z-RIQ[2], RIQ[3]-Z]))
    hl = gaussian_filter(h, 9); gz, gx = np.gradient(hl); pend = gaussian_filter(np.hypot(gx, gz), 4)
    # 1 ondulazioni larghe e gobbe minori
    onda = 1.75*rumore2(sh, 85, 71)+.80*rumore2(sh, 31, 72)+.20*rumore2(sh, 10, 73)*fitto
    # 2 solchi d'acqua sinuosi
    n = rumore2(sh, 110, 74)+.22*rumore2(sh, 24, 75); solco = np.exp(-(n/.055)**2); onda -= 1.5*solco*ls(.02, .07, pend+.03)+.45*solco
    nu = h+onda*w*(fuori+.0*lib)
    # 3 particelle spianate: ognuna ha la sua quota, i confini diventano scarpate (stesse particelle dello shader)
    a, b = .95*X-.31*Z, .31*X+.95*Z; ci, cj = np.floor(a/46), np.floor(b/31); ca, cb = (ci+.5)*46, (cj+.5)*31; D = .95**2+.31**2; cx, cz = (.95*ca+.31*cb)/D, (-.31*ca+.95*cb)/D
    lis = gaussian_filter(nu, 7); hc = map_coordinates(lis, [np.clip(cz-T.z0, 0, sh[0]-1), np.clip(cx-T.x0, 0, sh[1]-1)], order=1); gg = np.random.default_rng(76).random(4096).astype(np.float32); cas = gg[((ci*131+cj*57) % 4096).astype(int)]*2-1
    camp = ls(230, 400, np.hypot(X-80, Z+350)); kp = camp*(1-ls(.05, .09, pend))*w*fuori*fitto; pian = hc+.38*(nu-hc)+.75*cas
    ea, eb = np.minimum(a-ci*46, ci*46+46-a), np.minimum(b-cj*31, cj*31+31-b); marg = np.minimum(ea, eb)+.5*rumore2(sh, 6, 77)
    pian = pian-.30*np.exp(-((marg-1.6)/.7)**2)+.16*np.exp(-(marg/.8)**2); nu = nu+(gaussian_filter(pian, .8)-nu)*kp
    # 4 fasce sui pendii: gradoni lungo le curve di livello, ciglio appena rialzato
    q = (nu+1.1*rumore2(sh, 45, 78)+.25*rumore2(sh, 12, 79))/1.55; f = q-np.floor(q); grad = (np.floor(q)+.16*f+.84*ls(.74, .97, f)+.05*np.exp(-((f-.03)/.05)**2)-q)*1.55; kf = ls(.075, .12, pend)*(1-ls(.42, .60, pend))*w*fuori*fitto*ls(-.7, -.1, rumore2(sh, 70, 80)); nu = nu+gaussian_filter(grad, .6)*kf*.92
    # 5 strade battute, incavate, con ciglio
    su = cv2.imread(os.path.join(TMP, 'suoli.png'))[..., 2]; n_ = su.shape[0]; R_ = 921.6/n_; via = cv2.remap(gaussian_filter((su > 128).astype(np.float32), 1.5), ((X+260)/R_-.5).astype(np.float32), ((Z+780)/R_-.5).astype(np.float32), cv2.INTER_LINEAR, borderValue=0); nu -= (.42*ls(.35, .8, via)-.14*ls(.02, .2, via)*(1-ls(.2, .5, via)))*fuori*ls(1, 5, cv2.distanceTransform(1-occ, cv2.DIST_L2, 5))*ls(1.6, 2.6, h)
    # 6 pianoro del Priamar e spiazzi: suolo calpestato, mai piatto
    nu += (.20*rumore2(sh, 17, 81)+.07*rumore2(sh, 5, 82))*(1-fuori)*lib*ls(1.9, 2.6, h)*(1-.8*ls(.1, .5, via))*ls(.0, .3, cin.astype(np.float32))
    import costa; nu = costa.fasce(T, h, nu, X, Z, cv2.distanceTransform(1-cin, cv2.DIST_L2, 5)); kp = kp*(1-T.val)      # fasce di Valloria
    print('campagna: scarto medio %.2f massimo %.2f; fasce m2 %d, particelle m2 %d' % (np.abs(nu-h)[w > .5].mean(), np.abs(nu-h).max(), (kf > .5).sum(), (kp > .5).sum())); T.h = nu.astype(T.h.dtype)
    # dove crescono gli alberi: rive dei solchi, confini dei campi a tratti, boschetti nei pascoli; niente su campi arati, fosso e spalto delle mura
    T.dmura = cv2.distanceTransform(1-cin, cv2.DIST_L2, 5); tipo = np.mod(ci*37+cj*91, 101)/101; T.marg = marg; T.kp = kp; tratto = ls(-.15, .25, rumore2(sh, 38, 83)); riva = np.exp(-((np.abs(n)-.075)/.035)**2)
    gruppi = ls(.75, 1.25, rumore2(sh, 42, 84)+.35*rumore2(sh, 14, 85)); coltivo = kp*((tipo < .86) | (tipo > 2)); conf = np.exp(-((marg-.6)/1.6)**2)*tratto*kp
    alto = ls(9, 16, h)*(.30+.70*ls(-.3, .3, rumore2(sh, 55, 86)))
    T.alb = np.clip(np.maximum.reduce([.75*riva*w, .95*conf, gruppi*.60*(1-coltivo), .5*alto*(1-kp), .006*np.ones(sh, np.float32)]), 0, 1)*ls(24, 34, T.dmura)*ls(3, 7, cv2.distanceTransform(1-occ, cv2.DIST_L2, 5))*(via < .05)*(1-T.val)*(costa.scogli(X, Z) < .05); T.riva, T.gruppi, T.conf = riva*w, gruppi, conf
def muretti(m, T):
    """muretti a secco lungo una parte dei confini dei campi, con crolli e varchi (ipotetici)"""
    g = np.random.default_rng(87); D = .95**2+.31**2; tot = 0; c = lambda F, x, z: F[int(np.clip(round(z-T.z0), 0, F.shape[0]-1)), int(np.clip(round(x-T.x0), 0, F.shape[1]-1))]
    for lato, (p, q) in enumerate(((46, 31), (31, 46))):
        for i in range(-40, 41):
            for j in range(-50, 51):
                if g.random() > .5: continue
                f = lambda t, s=0.: ((.95*A+.31*B)/D, (-.31*A+.95*B)/D) if (A := (i*46+s if lato == 0 else j*46+t*46)) is not None and (B := (j*31+t*31 if lato == 0 else i*31+s)) is not None else None
                x, z = f(.5)
                if not (RIQ[0]+20 < x < RIQ[1]-20 and RIQ[2]+20 < z < RIQ[3]-20) or c(T.kp, x, z) < .5 or c(T.dmura, x, z) < 40: continue
                n = int(q/.58); hh = g.uniform(.55, .95); b = lambda t: .5+.5*np.sin(t*2.1+fase); fase = g.uniform(0, 6)
                hn = hh*(.80+.16*np.sin(np.arange(n+1)*.33+fase))*g.uniform(.90, 1.08, n+1)          # altezza ai nodi, continua da un tratto all'altro
                for _ in range(g.integers(1, 4)): c0 = g.uniform(0, n); hn *= 1-g.uniform(.5, .95)*np.exp(-((np.arange(n+1)-c0)/g.uniform(1.5, 4.5))**2)      # crolli che degradano
                hn *= np.clip(np.abs(np.arange(n+1)/n-.5)*n/2.5-.4, 0, 1)*np.clip(np.minimum(np.arange(n+1), n-np.arange(n+1))/2., .25, 1); sp = g.uniform(-.05, .05, n+1)
                for k in range(n):
                    t0, t1 = k/n, (k+1)/n; (x0, z0), (x1, z1) = f(t0), f(t1)
                    if max(hn[k], hn[k+1]) < .08 or c(T.kp, x0, z0) < .35: continue
                    y0, y1 = float(T(x0, z0)), float(T(x1, z1)); e = 1+.07*np.sin(k*1.7+fase); d = np.array([x1-x0, z1-z0]); d /= np.hypot(*d); nn = np.array([-d[1], d[0]]); col = (.92*e, .88*e, .80*e); tot += 1
                    P = lambda q_, s, su: ((x0, x1)[q_]+nn[0]*(s+sp[k+q_]), (y0, y1)[q_]+su, (z0, z1)[q_]+nn[1]*(s+sp[k+q_])); a, a_ = hn[k], hn[k+1]
                    for s in (1, -1):
                        lato_ = [P(0, .34*s, -.5), P(1, .34*s, -.5), P(1, .25*s, a_*.86), P(0, .25*s, a*.86)]; cima = [P(0, .25*s, a*.86), P(1, .25*s, a_*.86), P(1, 0, a_), P(0, 0, a)]
                        for Q in (lato_, cima): m.quad('muratura', *(Q if s > 0 else Q[::-1]), col)
                    for q_, h_ in ((0, a), (1, a_)):
                        if (k+q_ in (0, n)) or hn[max(0, min(n, k+(1 if q_ else -1)+q_*1))] < .08: Q = [P(q_, -.34, -.5), P(q_, .34, -.5), P(q_, .25, h_*.86), P(q_, -.25, h_*.86)]; m.quad('muratura', *(Q if q_ else Q[::-1]), col)
                    for _ in range(int(g.integers(0, 3))):      # sassi di cresta e sassi caduti al piede
                        su = g.random() < .75; r_ = g.uniform(.09, .20); t = g.random(); s = g.uniform(-.17, .17) if su else g.choice([-1, 1])*g.uniform(.45, .95); cx = x0+(x1-x0)*t+nn[0]*s; cz = z0+(z1-z0)*t+nn[1]*s; cy = float(T(cx, cz))+((a+(a_-a)*t)*.93 if su else .02); an = g.uniform(0, 3)
                        an_ = np.arange(6)*np.pi/3+an; R1 = r_*g.uniform(.8, 1.25, 6); R2 = R1*.62; hy = r_*g.uniform(.45, .8); B_ = [(cx+R1[w]*np.cos(an_[w]), cy-.05, cz+R1[w]*np.sin(an_[w])) for w in range(6)]; C_ = [(cx+R2[w]*np.cos(an_[w]), cy+hy, cz+R2[w]*np.sin(an_[w])) for w in range(6)]; cs = tuple(v*g.uniform(.85, 1.12) for v in col)
                        for w in range(6): v = (w+1) % 6; m.quad('muratura', B_[v], B_[w], C_[w], C_[v], cs)
                        m.quad('muratura', C_[3], C_[2], C_[1], C_[0], cs); m.quad('muratura', C_[5], C_[4], C_[3], C_[0], cs)
    print('muretti a secco m', round(tot*.58))
