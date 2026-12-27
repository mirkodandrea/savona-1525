"""La rocca del Priamar come volume: campo di densita' (terreno + strati, fratture, sporgenze, massi) ed estrazione della
superficie con surface nets. Il ciglio e il piede seguono il terreno; la forma minuta della roccia e' ipotetica."""
import os, numpy as np, cv2
from scipy.ndimage import map_coordinates, gaussian_filter
from maglia import *
from dati import *
import terreno as TR

VOX = .47
_c = {}
def n3(x, y, z, s, k):
    """rumore tridimensionale liscio, periodico, tra -1 e 1"""
    if k not in _c: _c[k] = np.random.default_rng(k).random((48, 48, 48)).astype(np.float32)*2-1
    q = [np.asarray(v, np.float32)/s for v in (x, y, z)]; f = [np.floor(v) for v in q]; q = [a+(b := v-a)*b*(3-2*b) for v, a in zip(q, f)]
    return map_coordinates(_c[k], np.broadcast_arrays(*q), order=1, mode='grid-wrap')
def ls(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)

def rumore2(sh, s, k):
    a = np.random.default_rng(k).random((int(sh[0]/s)+4, int(sh[1]/s)+4)).astype(np.float32)*2-1; return cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)[:sh[0], :sh[1]]
def occupato(T, nomi):
    """celle di 1 m dove un edificio o un muro tocca terra"""
    h = T.h; sh = h.shape; occ = np.zeros(sh, np.uint8); r = np.random.default_rng(5)
    for nome in nomi:
        z = np.load(os.path.join(TMP, nome+'.npz'))
        for k in z.files:
            if not k.endswith('|P'): continue
            P = z[k]; A = np.linalg.norm(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]), axis=1)/2; P = np.repeat(P, np.clip(np.ceil(A*2.5), 1, 250).astype(int), 0); u = r.random((len(P), 2)); f = u.sum(1) > 1; u[f] = 1-u[f]; q = P[:, 0]+(P[:, 1]-P[:, 0])*u[:, :1]+(P[:, 2]-P[:, 0])*u[:, 1:]
            i, j = np.round(q[:, 0]-T.x0).astype(int), np.round(q[:, 2]-T.z0).astype(int); ok = (i >= 0) & (j >= 0) & (i < sh[1]) & (j < sh[0]); i, j, y = i[ok], j[ok], q[ok, 1]; b = y < h[j, i]+4; occ[j[b], i[b]] = 1
    return occ
def ciglio(T):
    """orlo eroso del pianoro: si arrotonda, scende a gradoni e solchi, con roccia affiorante; mai a ridosso di muri e case. Forma ipotetica"""
    h = T.h.astype(np.float32); gz, gx = np.gradient(gaussian_filter(h, 1.0)); p = np.hypot(gx, gz); sh = h.shape; occ = occupato(T, ('cattedrale', 'chiese', 'fortificazioni')); T.saldo = gaussian_filter(1-ls(1.5, 5.0, cv2.distanceTransform(1-occ, cv2.DIST_L2, 5)), 1.0).astype(np.float32)
    z, x = np.mgrid[0:sh[0], 0:sh[1]]; X, Z = x+T.x0, z+T.z0; area = (X > -200) & (X < 262) & (Z > -285) & (Z < 95); rip = (p > .95) & area & (h > 5); rip &= cv2.dilate(h, np.ones((13, 13), np.uint8)) > 13
    dist = cv2.distanceTransform((~rip).astype(np.uint8), cv2.DIST_L2, 5); lib = ls(1.2, 5.0, cv2.distanceTransform(1-occ, cv2.DIST_L2, 5)); alto = ls(-3.5, -1.0, h-gaussian_filter(cv2.dilate(h, np.ones((15, 15), np.uint8)), 1.5))*area*(h > 9)
    n1, n2, n3_ = rumore2(sh, 13, 1), rumore2(sh, 5, 2), rumore2(sh, 8, 3); d = np.maximum(dist+2.6*n1+1.1*n2, 0); giu = (1.9+.9*n1)*(1-ls(0, 9, d))**1.4+.45*(1-ls(5, 15, d))+1.7*ls(.80, .97, 1-np.abs(n3_))*(1-ls(1, 8, dist))
    T.h -= gaussian_filter(giu*lib*alto, .8).astype(T.h.dtype)
    T.affiora = gaussian_filter(ls(.02, .45, n2*.6+n1*.45+.35-.075*dist)*lib*alto*(1-ls(9, 17, dist)), .7).astype(np.float32); print('ciglio: abbassamento massimo', round(float((giu*lib*alto).max()), 2), 'affioramenti m2', int((T.affiora > .3).sum()))

class Rocca:
    def __init__(s, T):
        s.T = T; h = gaussian_filter(T.h, 1.2); gz, gx = np.gradient(h); s.pend = np.hypot(gx, gz); vic = TR.linea(RUPE)
        z, x = np.mgrid[0:h.shape[0], 0:h.shape[1]]; X, Z = x+T.x0, z+T.z0; la = (X+14.5)*.671+(Z+14.5)*.742; lb = (X+14.5)*.742-(Z+14.5)*.671
        spr = (la > -20) & (la < 85) & (np.abs(lb) < 55) & (la-np.abs(lb)*.2 > 40); w = ls(.62, 1.15, gaussian_filter(s.pend, 1.0))*np.maximum(ls(48, 34, vic), spr); w *= (X > -200) & (X < 262) & (Z > -285) & (Z < 95)
        s.w = np.maximum(gaussian_filter(np.where(w > .02, w, 0), .8), .62*T.affiora).astype(np.float32); s.h = T.h.astype(np.float32); s.pend = gaussian_filter(s.pend, 1.0).astype(np.float32); s.cima = gaussian_filter(cv2.dilate(T.h.astype(np.float32), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19))), 2.0)+.55*T.affiora      # il ciglio non supera il pianoro
        # massi crollati al piede e scogli in acqua bassa
        g = np.random.default_rng(1542); forte = cv2.dilate((s.w > .55).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))) > 0; vicino = cv2.dilate((s.w > .55).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (45, 45))) > 0
        piede = forte & (s.h < 4.5) & (s.h > -.5) & (s.w < .7); mare = vicino & (s.h < .5) & (s.h > -2.2); M_ = []
        for mk, dens, r0, r1 in ((piede, .10, .30, 1.65), (mare, .045, .6, 2.6)):
            j, i = np.nonzero(mk); k = g.random(len(j)) < dens; j, i = j[k], i[k]; r = r0+(r1-r0)*g.random(len(j))**2.6; M_.append(np.c_[i+T.x0+g.uniform(-.5, .5, len(i)), s.h[j, i]+r*g.uniform(-.25, .25, len(i)), j+T.z0+g.uniform(-.5, .5, len(i)), r, g.uniform(.65, 1.35, (len(i), 2)), g.uniform(0, 3.14, len(i))])
        s.massi = np.concatenate(M_)
    def c(s, F, x, z): return map_coordinates(F, [np.asarray(z)-s.T.z0, np.asarray(x)-s.T.x0], order=1, mode='nearest')
    def affonda(s, x, z): w = s.c(s.w, x, z); return 2.6*ls(.10, .45, w)+9*ls(.35, .8, w)
    def campo(s, x, y, z):
        """densita' (>0 dentro la roccia), in metri circa"""
        h, w, p = (s.c(F, x, z)[None] for F in (s.h, s.w, s.pend)); X, Z = x[None], z[None]; Y = y[:, None, None]; d = (h-Y)/np.sqrt(1+p*p)
        X3, Y3, Z3 = np.broadcast_arrays(X, Y, Z); gr = n3(X3, Y3*.55, Z3, 15., 1); me = n3(X3, Y3*.8, Z3, 5.2, 2); pi = n3(X3, Y3, Z3, 1.9, 3)
        # Supporto arretrato per le scansioni, continuo fino alle fondazioni.
        dis = -.36+1.1*gr+.65*me+.19*pi
        sal = s.c(s.T.saldo, x, z)[None]; dis = np.where(dis < 0, dis*(1-.9*sal), dis); dis = np.clip(dis, -3.0, 4.6)      # niente scavi sotto le fondazioni
        return np.minimum(d+dis*w-(1-ls(.02, .12, w))*.7, s.c(s.cima, x, z)[None]-.25+.35*me-Y3)
    pieni = None
    def tampona(s, P, superfici):
        """le scansioni sono gusci aperti posati fino a qualche metro davanti al nucleo (P, i suoi vertici): ci si entrava dietro e si vedeva il vuoto.
        Si segna da riempire cio' che sta fra le scansioni e il nucleo, solo dove davanti c'e' ancora pietra: non si passa mai davanti alla pelle; superfici = [(vertici, normali, facce)]"""
        from scipy.spatial import cKDTree
        from scipy import ndimage as ndi
        S, Ns = [], []
        for V, Nv, F in superfici:
            F = np.asarray(F).reshape(-1, 3); a, b, c = V[F].transpose(1, 0, 2); na, nb, nc = Nv[F].transpose(1, 0, 2); L = np.maximum.reduce([np.linalg.norm(q, axis=1) for q in (b-a, c-a, c-b)]); n = np.clip(np.ceil(L/(.8*VOX)), 1, 16).astype(int)
            for q in np.unique(n):
                u, v = (w.ravel()/q for w in np.meshgrid(np.arange(q+1), np.arange(q+1))); k = u+v <= 1+1e-6; u, v = u[k][None, :, None], v[k][None, :, None]
                for dove, (p0, p1, p2) in ((S, (a, b, c)), (Ns, (na, nb, nc))): dove.append((p0[n == q][:, None]*(1-u-v)+p1[n == q][:, None]*u+p2[n == q][:, None]*v).reshape(-1, 3))
        S, Ns = np.concatenate(S), np.concatenate(Ns); i = np.unique(np.floor(S/(.6*VOX)).astype(np.int64), axis=0, return_index=True)[1]; S, Ns = S[i], Ns[i]/np.maximum(np.linalg.norm(Ns[i], axis=1), 1e-6)[:, None]
        d, j = cKDTree(P).query(S, distance_upper_bound=12.); k = np.isfinite(d) & (d > 1.5*VOX); A, B, d = P[j[k]], S[k], d[k]
        n = int(np.ceil(d.max()/(.5*VOX))); t = np.linspace(0, 1, n)[None, :]*(1-.6*VOX/d)[:, None]; Q = (A[:, None]+(B-A)[:, None]*t[..., None]).reshape(-1, 3)
        # in una griglia, chiuso dei vuoti rimasti fra un raggio e l'altro (il nucleo fa da parete)
        Q = np.round(Q/VOX).astype(np.int64); o = Q.min(0)-6; M = np.zeros(Q.max(0)-o+7, bool); M[tuple((Q-o).T)] = True
        M = ndi.binary_closing(ndi.binary_dilation(M), iterations=3)
        N_ = np.round(P/VOX).astype(np.int64)-o; N_ = N_[((N_ >= 0) & (N_ < M.shape)).all(1)]; muro = M.copy(); muro[tuple(N_.T)] = True; M |= ndi.binary_fill_holes(muro) & ~muro
        # pietra in griglia; un voxel resta solo se guardando in fuori (dalla parete, un poco in su) c'e' una scansione davanti, in quasi tutto il cono
        G = np.zeros(M.shape, bool); g_ = np.round(S/VOX).astype(np.int64)-o; G[tuple(g_[((g_ >= 0) & (g_ < G.shape)).all(1)].T)] = True
        q = np.argwhere(M); W = (q+o)*VOX; gz, gx = np.gradient(gaussian_filter(s.T.h.astype(np.float32), 5.)); n_ = -np.c_[s.c(gx, W[:, 0], W[:, 2]), np.zeros(len(q)), s.c(gz, W[:, 0], W[:, 2])]; n_ /= np.maximum(np.linalg.norm(n_, axis=1), 1e-6)[:, None]; n_[:, 1] = .4; n_ /= np.linalg.norm(n_, axis=1)[:, None]
        t1 = np.cross(n_, [0, 1, .013]); t1 /= np.linalg.norm(t1, axis=1)[:, None]; t2 = np.cross(n_, t1); visti = np.zeros(len(q), np.int8)
        for u, v in ((0, 0), (.55, 0), (-.55, 0), (0, .55), (0, -.55)):
            dr = n_+u*t1+v*t2; dr /= np.linalg.norm(dr, axis=1)[:, None]; colpo = np.zeros(len(q), bool)
            for t in np.arange(1.2*VOX, 12., .5*VOX):
                c = np.round((W+dr*t)/VOX).astype(np.int64)-o; ok = ((c >= 0) & (c < G.shape)).all(1); colpo[ok] |= G[tuple(c[ok].T)]
            visti += colpo
        via = (visti < 4) | (cKDTree(S).query(W, distance_upper_bound=.8*VOX)[0] <= .8*VOX) | (W[:, 1] > s.c(s.cima, W[:, 0], W[:, 2])-.25); M[tuple(q[via].T)] = False
        muro = M.copy(); muro[tuple(N_.T)] = True; M |= ndi.binary_fill_holes(muro) & ~muro
        s.pieni = (o, M); print('tamponatura: m3', round(M.sum()*VOX**3))
    def dentro(s, P):
        """punti finiti dentro il riempimento"""
        o, M = s.pieni; k = np.round(P/VOX).astype(np.int64)-o; ok = ((k >= 0) & (k < M.shape)).all(1); r = np.zeros(len(P), bool); r[ok] = M[tuple(k[ok].T)]; return r
    def estrai(s, lato=44):
        P_, N_, A_, F_ = [], [], [], []; n0 = 0; T = s.T; J, I = np.nonzero(s.w > .02); xs0, xs1, zs0, zs1 = I.min()+T.x0-9, I.max()+T.x0+9, J.min()+T.z0-9, J.max()+T.z0+9; q = lato
        for ax in np.arange(int(xs0/VOX)-1, xs1/VOX, q):
            for az in np.arange(int(zs0/VOX)-1, zs1/VOX, q):
                e = 4; ix = np.arange(ax-e, ax+q+e+1); iz = np.arange(az-e, az+q+e+1); x, z = np.meshgrid(ix*VOX, iz*VOX); wl = s.c(s.w, x, z); M_ = s.massi[(np.abs(s.massi[:, 0]-(ax+q/2)*VOX) < q*VOX/2+4) & (np.abs(s.massi[:, 2]-(az+q/2)*VOX) < q*VOX/2+4)]
                R_ = None
                if s.pieni is not None:
                    o, M = s.pieni; a = np.asarray(ix, int)-o[0]; c = np.asarray(iz, int)-o[2]; ka = (a >= 0) & (a < M.shape[0]); kc = (c >= 0) & (c < M.shape[2])
                    if ka.any() and kc.any():
                        sub = M[a[ka]][:, :, c[kc]]; i_, j_, k_ = np.nonzero(sub); R_ = np.c_[a[ka][i_]+o[0], j_+o[1], c[kc][k_]+o[2]] if len(i_) else None
                if wl.max() < .03 and not len(M_) and R_ is None: continue
                hl = s.c(s.h, x, z); y0 = np.floor((hl.min()-2)/VOX); y1 = np.ceil((hl.max()+4.5)/VOX)
                if R_ is not None: y0 = min(y0, R_[:, 1].min()-3); y1 = max(y1, R_[:, 1].max()+3)
                y = np.arange(y0, y1+1)*VOX; D = s.campo(x, y, z).astype(np.float32); Y = y[:, None, None]
                for m in M_:
                    u, v = x-m[0], z-m[2]; ca, sa = np.cos(m[6]), np.sin(m[6]); a, b = u*ca+v*sa, v*ca-u*sa; jj = (np.abs(u) < m[3]*2) & (np.abs(v) < m[3]*2)
                    if not jj.any(): continue
                    aa_, bb_, yy_ = np.abs(a/m[4]+.25*b)[None], np.abs(b/m[5]-.2*a)[None], np.abs((Y-m[1])/.74+.22*(a-b)[None]); r = np.maximum(np.maximum(np.maximum(aa_, bb_), yy_)*1.10, (aa_+bb_+yy_)*.66); D = np.maximum(D, np.where(jj[None], m[3]-r+.22*m[3]*n3(*np.broadcast_arrays(x[None], Y, z[None]), max(.9, m[3]*.8), 6), -9))
                D = gaussian_filter(D, .42, mode='nearest')      # chiude i fori di un solo voxel
                if R_ is not None: in_ = (R_[:, 1]-int(y0), R_[:, 2]-int(iz[0]), R_[:, 0]-int(ix[0])); D[in_] = np.maximum(D[in_], .3)      # dopo la lisciatura, che cancellerebbe il riempimento sottile
                occ = gaussian_filter((D > 0).astype(np.float32), 2.4, mode='nearest'); S = D > 0; som = sum(S[a:S.shape[0]-1+a, b:S.shape[1]-1+b, c:S.shape[2]-1+c].astype(np.int8) for a in (0, 1) for b in (0, 1) for c in (0, 1)); att = (som > 0) & (som < 8)
                cj = np.argwhere(att)
                if not len(cj): continue
                acc = np.zeros((len(cj), 3), np.float32); cnt = np.zeros(len(cj), np.float32); K, Jz, Ix = cj.T
                for ax_ in range(3):
                    for o1 in (0, 1):
                        for o2 in (0, 1):
                            o = [o1, o2]; o.insert(ax_, 0); p = [K+o[0], Jz+o[1], Ix+o[2]]; r_ = [p[i]+(i == ax_) for i in range(3)]; d0, d1 = D[tuple(p)], D[tuple(r_)]; cr = (d0 > 0) != (d1 > 0); t = np.where(cr, d0/np.where(cr, d0-d1, 1), 0)
                            for i in range(3): acc[:, i] += np.where(cr, o[i]+(t if i == ax_ else 0), 0)
                            cnt += cr
                V = cj+acc/cnt[:, None]; idv = np.full(att.shape, -1, np.int64); idv[K, Jz, Ix] = np.arange(len(cj)); Gd = np.gradient(D, VOX); N = -np.stack([map_coordinates(Gd[i], V.T, order=1, mode='nearest') for i in (2, 0, 1)], 1); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-6)[:, None]
                Pw = np.c_[ix[0]*VOX+V[:, 2]*VOX, y[0]+V[:, 0]*VOX, iz[0]*VOX+V[:, 1]*VOX]; oc = map_coordinates(occ, V.T, order=1, mode='nearest')
                tri = []
                for ax_ in range(3):       # un quadrilatero per ogni spigolo attraversato, solo se appartiene a questa tessera
                    o1, o2 = [i for i in range(3) if i != ax_]; sl0 = [slice(1, -1)]*3; sl1 = [slice(1, -1)]*3; sl0[ax_] = slice(0, -1); sl1[ax_] = slice(1, None); a, b = S[tuple(sl0)], S[tuple(sl1)]; c = np.argwhere(a != b); 
                    if not len(c): continue
                    verso = a[tuple(c.T)]; base = c+1; base[:, ax_] -= 1; mio = (base[:, 2] >= e) & (base[:, 2] < e+q) & (base[:, 1] >= e) & (base[:, 1] < e+q); base, verso = base[mio], verso[mio]
                    if not len(base): continue
                    def v(da, db): r = base.copy(); r[:, o1] -= da; r[:, o2] -= db; return idv[tuple(r.T)]
                    A, B, C, E = v(1, 1), v(0, 1), v(0, 0), v(1, 0); Q = np.stack([A, B, C, A, C, E], 1); Q = np.where(verso[:, None], Q, Q[:, ::-1]); tri.append(Q.reshape(-1, 3))
                if not tri: continue
                F = np.concatenate(tri); F = F[(F >= 0).all(1)]; nf = np.cross(Pw[F[:, 1]]-Pw[F[:, 0]], Pw[F[:, 2]]-Pw[F[:, 0]]); inv = (nf*N[F].mean(1)).sum(1) < 0; F[inv] = F[inv][:, ::-1]
                gh = s.c(s.h, Pw[:, 0], Pw[:, 2]); sotto = Pw[:, 1] < gh-np.where(s.c(s.w, Pw[:, 0], Pw[:, 2]) > .06, 40, 3.2); F = F[~sotto[F].all(1)]; us = np.unique(F); mp = np.full(len(Pw), -1); mp[us] = np.arange(len(us))
                P_.append(Pw[us]); N_.append(N[us]); A_.append(np.clip(1.0-2.9*(oc[us]-.47), .16, 1)); F_.append(mp[F]+n0); n0 += len(us)
        P, N, A, F = np.concatenate(P_), np.concatenate(N_), np.concatenate(A_), np.concatenate(F_)
        # via i frammenti sospesi: resta cio' che e' unito alla rocca o poggia davvero a terra
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        _, w = np.unique(np.round(P*200).astype(np.int64), axis=0, return_inverse=True); w = w.ravel(); e = w[F]; n = w.max()+1; nc, lab = connected_components(coo_matrix((np.ones(len(e)*2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 2]])), (n, n)), directed=False); l = lab[w]
        area = np.bincount(l[F[:, 0]], np.linalg.norm(np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]]), axis=1)/2, nc); terra = s.c(s.h, P[:, 0], P[:, 2])-s.affonda(P[:, 0], P[:, 2]); gio = np.full(nc, 99.); np.minimum.at(gio, l, P[:, 1]-terra)
        ok = (area > .04*area.max()) | ((gio < -.05) & (area > .5)); print('rocca: corpi', nc, 'sospesi tolti', int((~ok).sum()), 'm2', round(float(area[~ok].sum()), 1)); F = F[ok[l[F[:, 0]]]]; us = np.unique(F); mp = np.full(len(P), -1); mp[us] = np.arange(len(us)); return P[us], N[us], A[us], mp[F]
def aggiungi(g, R):
    import scogli
    P, N, A, F = R.estrai(); pareti = scogli.aggiungi(g, R.massi, (P, N, R.c(R.T.saldo, P[:, 0], P[:, 2])))
    # secondo giro: il nucleo riempie il vuoto dietro le scansioni; il verde resta dov'era, salvo dove ora e' sepolto
    P0, N0 = P, N; R.tampona(P0, pareti); P, N, A, F = R.estrai(); w = R.c(R.w, P[:, 0], P[:, 2]); ao = A*(.42+.58*np.clip(.5+.5*N[:, 1]+.35, 0, 1)); g.mesh('rocca|roccia', 'roccia', P, N, np.c_[w, np.zeros(len(P)), np.zeros(len(P)), ao], None, F.ravel()); print('rocca', len(P), len(F), 'massi', len(R.massi))
    P, N = P0, N0; w = R.c(R.w, P[:, 0], P[:, 2]); libero = ~R.dentro(P+.3*N)
    r = np.random.default_rng(3); k = (N[:, 1] > .55) & (w > .12) & (P[:, 1] > 3.5) & (r.random(len(P)) < np.where(P[:, 1] > 15, .032, .022)); k2 = (N[:, 1] > .1) & (w > .4) & (P[:, 1] > 6) & (r.random(len(P)) < .005); k |= k2; k &= libero; n = k.sum(); q = r.random(len(P)); e = (N[:, 1] > .42) & (w > .10) & (P[:, 1] > 3); t_ = np.where(q < .045, 1, np.where(q < .125, 0, np.where(q < .165, 2, -1))); e &= (t_ >= 0) & libero; E_ = np.c_[P[e], r.uniform(.45, 1.5, e.sum()), r.uniform(0, 6.28, e.sum()), t_[e]]; print('erbe sulla rocca', e.sum()); la = .45+1.5*r.random(n)**1.7; C_ = np.c_[P[k, 0], P[k, 1]-.3*la, P[k, 2], la, la*r.uniform(.5, .85, n), np.full(n, 4), r.random(n)]
    # verde nelle fessure delle pareti scolpite: solo dove la roccia fa un gradino o una piega e niente la copre da sopra
    from scipy.spatial import cKDTree
    V, M = (np.concatenate([q[j] for q in pareti]) for j in (0, 1)); r = np.random.default_rng(31); al = cKDTree(V); s = (M[:, 1] > .38) & (V[:, 1] > 3.5) & (V[:, 1] < 25); V1, M1 = V[s], M[s]; piega = ((V[al.query(V1, k=12)[1]].mean(1)-V1)*M1).sum(1); s = piega > .03
    for su in (1.4, 2.6, 4.): s &= ~np.isfinite(al.query(V1+[0, su, 0], distance_upper_bound=.8)[0])
    s &= R.c(R.w, V1[:, 0], V1[:, 2]) > .02; V1 = V1[s]; q = r.random(len(V1)); e = q < .30; k = q > .965; E1 = np.c_[V1[e]-[0, .04, 0], r.uniform(.4, 1.1, e.sum()), r.uniform(0, 6.28, e.sum()), r.choice([0, 1, 1, 2], e.sum())]; n1 = k.sum(); la = .35+.9*r.random(n1)**1.7; C1 = np.c_[V1[k, 0], V1[k, 1]-.3*la, V1[k, 2], la, la*r.uniform(.5, .85, n1), np.full(n1, 4), r.random(n1)]
    np.save(os.path.join(TMP, 'erbe_rocca.npy'), np.r_[E_, E1].astype(np.float32)); np.save(os.path.join(TMP, 'cespugli.npy'), np.r_[C_, C1].astype(np.float32)); print('cespugli', n, '+', n1, 'erbe nelle fessure', len(E1))
