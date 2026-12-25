"""Forme delle piante: alberi cresciuti con la colonizzazione dello spazio (rami veri, rametti a carte orientate), ortaggi, pergole, erbe da crepa, edera, vasi.
Scrive web/data/piante.bin (vertici compatti) e web/data/piante.json (tipi, livelli di dettaglio, distanze). Tutto deterministico. Le texture vengono da atlante.py."""
import os, json, math, struct, numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(QUI, '..', '..', 'web', 'data'); CAS = json.load(open(os.path.join(QUI, 'caselle.json'))); [CAS.setdefault(k, CAS['vite']) for k in ('olmo', 'quercia', 'olivo', 'fico')]      # questi alberi vengono dalle scansioni
V = lambda *a: np.array(a, float)
def unit(v): v = np.asarray(v, float); return v/max(1e-9, np.linalg.norm(v))

class Pianta:
    def __init__(s): s.P, s.N, s.U, s.A, s.I, s.n = [], [], [], [], [], 0
    def metti(s, P, N, U, A, I):
        """A: (ombra 0-1, vento 0-1, corteccia 0/1, traslucenza 0-1) per vertice"""
        P = np.asarray(P, float); s.P.append(P); s.N.append(np.asarray(N, float)); s.U.append(np.asarray(U, float)); s.A.append(np.broadcast_to(np.asarray(A, float), (len(P), 4))); s.I.append(np.asarray(I, int)+s.n); s.n += len(P)
    def carta(s, cella, o, d, l, w, su, ao=1., vento=(0., 1.), cupola=None, piega=.35, righe=1, curva=0., spicchio=(0., 0., 1., 1.), tra=1., misto=.75):
        """riquadro della casella: base al centro in o, lungo d per l, largo w; su = verso della faccia; piegato lungo il mezzo e curvato in punta"""
        d = unit(d); su = np.asarray(su, float); su = su-d*np.dot(su, d); su = unit(su if np.linalg.norm(su) > 1e-4 else np.cross(d, V(.3, .9, .2))); b = np.cross(d, su); x, y, q = CAS[cella]; m = .004*q/.25; a0, b0, a1, b1 = spicchio
        P, N, U, A = [], [], [], []; col = (-1, 0, 1) if piega else (-1, 1); K = len(col)
        for r in range(righe+1):
            t = r/righe; c = o+d*(l*t)-su*(curva*l*t*t)
            for k in col: p = c+b*(k*w/2)+su*((0 if k else 1)*piega*w*.25); n = unit(su+b*k*piega*.8-d*0+d*curva*t); P.append(p); N.append(n if cupola is None else unit(cupola(p)*misto+n*(1-misto)*(1 if np.dot(n, cupola(p)) > 0 else -1))); U.append((x+m+(q-2*m)*(a0+(a1-a0)*(k*.5+.5)), y+m+(q-2*m)*(1-(b0+(b1-b0)*t)))); A.append((ao if np.isscalar(ao) else ao(p), vento[0]+(vento[1]-vento[0])*t, 0, tra))
        I = []
        for r in range(righe):
            for k in range(K-1): i = r*K+k; I += [i, i+1, i+K+1, i, i+K+1, i+K]
        s.metti(P, N, U, A, I)
    def tubo(s, L, raggi, lati=6, ao=.8, vento=0., giro=2., casella=None, vmax=None):
        """ramo: polilinea con raggi, corteccia"""
        L = np.asarray(L, float); n = len(L); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]+1e-9; ref = V(1, 0, 0) if abs(T[0, 0]) < .8 else V(0, 0, 1); P, N, U, A = [], [], [], []; h = 0.; ve = vento if hasattr(vento, '__len__') else [vento]*n
        for i in range(n):
            ref = unit(ref-T[i]*np.dot(ref, T[i])); b = np.cross(T[i], ref); h += np.linalg.norm(L[i]-L[i-1]) if i else 0
            for k in range(lati+1):
                a = 2*math.pi*k/lati; q = ref*math.cos(a)+b*math.sin(a); P.append(L[i]+q*raggi[i]); N.append(q); A.append((ao if np.isscalar(ao) else ao[i], ve[i], 0 if casella else 1, 0))
                if casella: x, y, l = CAS[casella]; U.append((x+l*(.04+.92*k/lati), y+l*(.96-.92*min(1, h/(vmax or 1)))))
                else: U.append((k/lati*max(1, round(raggi[0]*giro*3)), h*.9))
        I = []
        for i in range(n-1):
            for k in range(lati): a = i*(lati+1)+k; I += [a, a+lati+1, a+1, a+1, a+lati+1, a+lati+2]
        s.metti(P, N, U, A, I)
    def chiudi(s): return [np.concatenate(q) if q else np.zeros((0, 3)) for q in (s.P, s.N, s.U, s.A, s.I)]
    @property
    def tri(s): return sum(len(i) for i in s.I)//3

def cresci(seme, tronco, chiome, n, passo=.38, presa=2.6, morte=.75, tropo=.06, base=.0, ondula=.10, vuoto=.45):
    """colonizzazione dello spazio. chiome = [(centro, raggi)]; restituisce nodi, padri"""
    g = np.random.default_rng(seme); A = []
    while len(A) < n:
        c, r = chiome[g.integers(len(chiome))]; p = g.normal(size=3); p /= np.linalg.norm(p); p *= g.uniform(vuoto, 1)**(1/2.2); A.append(np.array(c)+p*np.array(r))
    A = np.array(A); P = [V(0, base, 0)]; pa = [-1]; y = base; x = z = 0.
    while y < tronco: y += passo; x += g.normal(0, ondula)*passo; z += g.normal(0, ondula)*passo; P.append(V(x, y, z)); pa.append(len(P)-2)
    vivi = np.ones(len(A), bool); fermi = 0
    for _ in range(160):
        Q = np.array(P); D = np.linalg.norm(A[:, None]-Q[None], axis=2); j = D.argmin(1); d = D[np.arange(len(A)), j]; vivi &= d > morte; k = vivi & (d < presa if _ > 4 else True)
        if not k.any(): break
        nuovi = 0
        for i in np.unique(j[k]):
            v = ((A[k & (j == i)]-Q[i])/d[k & (j == i)][:, None]).sum(0); v = unit(unit(v)+V(0, tropo, 0)+g.normal(0, ondula, 3)); p = Q[i]+v*passo
            if np.linalg.norm(Q-p, axis=1).min() < passo*.42: continue
            P.append(p); pa.append(int(i)); nuovi += 1
        fermi = fermi+1 if not nuovi else 0
        if fermi > 2 or len(P) > 1500: break
    return np.array(P), np.array(pa)

def raggi_(P, pa, punta, esp=2.4):
    r = np.zeros(len(P)); f = [[] for _ in P]
    for i in range(len(P)-1, 0, -1): r[i] = max(punta, r[i]**(1/esp) if r[i] > 0 else punta); r[pa[i]] += r[i]**esp; f[pa[i]].append(i)
    r[0] = r[0]**(1/esp); return r, f

def albero(cella, seme, tronco, chiome, n, foglia, r_tronco, carte=(300, 80, 26), scale=(1., 1.75, 3.0), punta=.012, giu=.0, tropo=.06, largo=1., corona=None, verticale=0., radici=1.35, frutti=None, passo=.38, presa=2.6, piega=.35, tralucido=1., morte=.75, ondula=.10):
    """tre livelli: da vicino, a media distanza, per le ombre"""
    P, pa = cresci(seme, tronco, chiome, n, passo, presa, morte, tropo, ondula=ondula); r, figli = raggi_(P, pa, punta); r = punta*(r/punta)**(math.log(r_tronco/punta)/math.log(max(r[1]/punta, 1.5))); r = np.maximum(r, punta*.7); sotto = np.ones(len(P)); [sotto.__setitem__(pa[i], sotto[pa[i]]+sotto[i]) for i in range(len(P)-1, 0, -1)]; C = np.mean([c for c, _ in chiome], 0); E = np.max([np.abs(np.array(c)-C)+np.array(q) for c, q in chiome], 0); g = np.random.default_rng(seme+9); y0 = C[1]-E[1]
    def cupola(p): return unit((p-C+V(0, E[1]*.55, 0))/E)
    def ao(p): q = np.linalg.norm((p-C)/E); return float(np.clip(.40+.50*q**1.5+.16*(p[1]-y0)/(2*E[1]), .36, 1.))
    vento = lambda i: float(np.clip((.02/r[i])*.35, 0, .45)); liv = []
    sottili = [i for i in range(1, len(P)) if sotto[i] <= 5 and P[i][1] > tronco*.75]; punte = [i for i in sottili if not figli[i]]; ordine = list(g.permutation(punte))+list(g.permutation([i for i in sottili if figli[i]]))
    for li, (nc, sc) in enumerate(zip(carte, scale)):
        m = Pianta(); soglia = (0, r_tronco*.16, r_tronco*.38)[li]; via = np.zeros(len(P), bool)
        # catene: dal padre lungo il figlio piu' grosso
        pile = [0]
        while pile:
            i = pile.pop(); L = [pa[i], i] if pa[i] >= 0 else [i]
            while figli[L[-1]]:
                f = sorted(figli[L[-1]], key=lambda q: -r[q]); pile += [q for q in f[1:] if r[q] > soglia]; 
                if r[f[0]] <= soglia: break
                L.append(f[0])
            if len(L) < 2: continue
            sal = (1, 2, 3)[li]; K = L[:1]+L[1:-1:sal]+L[-1:]; R_ = [r[q] for q in K]; R_[0] = min(R_[0], R_[1]*1.15) if L[0] != 0 else R_[0]
            if L[0] == 0 and radici: R_[0] *= radici
            m.tubo(P[K], R_, ((8 if r[L[-1 if len(L) < 3 else 1]] > r_tronco*.5 else 5 if r[L[1]] > r_tronco*.18 else 3), 5 if L[0] == 0 else 3, 4 if L[0] == 0 else 3)[li], [ao(P[q])*.9 if P[q][1] > y0 else .85 for q in K], [vento(q) if P[q][1] > tronco else 0 for q in K])
        for k in range(nc):
            i = ordine[k % len(ordine)] if ordine else len(P)-1; p = P[i]; d = P[i]-P[pa[i]]; fu = cupola(p); s_ = foglia*sc*g.uniform(.78, 1.22); dd = unit(unit(d)*.7+fu*.65+g.normal(0, .45, 3)+V(0, verticale-giu, 0)); 
            if k >= len(ordine): p = p+g.normal(0, .25*foglia, 3)
            su = fu*.8+V(0, .5, 0)+g.normal(0, .55, 3); o = p-dd*s_*.18; m.carta(cella, o, dd, s_, s_*largo, su, ao, (vento(i), .55+.3*g.random()), cupola, piega if li == 0 else 0., 1, 0., tra=tralucido)
        if frutti and li < 2:
            cf, nf, df = frutti
            for i in g.choice(ordine, nf if li == 0 else nf//2): p = P[i]+unit(cupola(P[i]))*foglia*.35+V(0, -.05, 0); [m.carta(cf, p-V(0, df/2, 0), V(0, 1, 0), df, df, V(math.cos(a), 0, math.sin(a)), .9, (.3, .3), None, 0., tra=0.) for a in (g.uniform(0, 3), )]; a = g.uniform(0, 3); m.carta(cf, p-V(0, df/2, 0), V(0, 1, 0), df, df, V(-math.sin(a), 0, math.cos(a)), .9, (.3, .3), None, 0., tra=0.)
        liv.append(m)
    return liv

def ortaggio(tipo, seme, lod):
    """un pezzo d'aiuola di 1,2 x 0,9 m: x lungo l'aiuola"""
    m = Pianta(); g = np.random.default_rng(seme)
    def ciuffo(x, z, k):
        s = k*g.uniform(.75, 1.2); a0 = g.uniform(0, 6.28)
        if tipo == 'cavolo':
            n = 11 if lod == 0 else 5
            for i in range(n): a = a0+i*2.4; e = i/n; d = V(math.cos(a)*(1.1-.9*e), .35+.95*e, math.sin(a)*(1.1-.9*e)); l = s*.34*(1.05-.35*e)*(1 if lod == 0 else 1.25); m.carta('cavolo', V(x, .02+.05*e, z), d, l, l*.92, V(-math.cos(a)*.6, 1, -math.sin(a)*.6), .45+.55*(1-e*.4), (0, .15), None, .5, 2 if lod == 0 else 1, .28-.42*e, tra=.6)
        elif tipo in ('lattuga', 'bietola'):
            b = tipo == 'bietola'; n = (9 if b else 12) if lod == 0 else 4
            for i in range(n): a = a0+i*2.4; e = i/n; k_ = .95 if b else 1.15; d = V(math.cos(a)*(k_-.6*e), .8 if b else .30+.8*e, math.sin(a)*(k_-.6*e)); l = s*(.29 if b else .23)*(1.05-.3*e)*(1 if lod == 0 else 1.2); m.carta(tipo, V(x, .0, z), d, l, l*(.80 if b else .80), V(-math.cos(a)*.6, 1, -math.sin(a)*.6), .5+.4*e, (0, .35 if b else .1), None, .45, 2 if lod == 0 else 1, .62 if b else .18, tra=.7)
        elif tipo == 'cipolla': [m.carta('cipolla', V(x+g.normal(0, .02), -.01, z), V(g.normal(0, .12), 1, g.normal(0, .12)), s*.42, s*.36, V(math.cos(a0+i*1.57), 0, math.sin(a0+i*1.57)), .8, (0, .5), None, 0., 1, tra=.7) for i in range(2)]
        elif tipo == 'fava': [m.carta('fava', V(x+g.normal(0, .03), -.01, z), V(g.normal(0, .14), 1, g.normal(0, .14)), s*.72, s*.48, V(math.cos(a0+i*1.05), .2, math.sin(a0+i*1.05)), .85, (0, .5), None, .3 if lod == 0 else 0, 1, tra=.9) for i in range(3 if lod == 0 else 2)]
    passo, file_ = dict(cavolo=(.44, 2), lattuga=(.27, 3), bietola=(.32, 2), cipolla=(.17, 4), fava=(.30, 2))[tipo]; n = round(1.2/passo)
    for r in range(file_):
        for i in range(n):
            if g.random() < .09: continue
            x, z = -.6+(i+.5+(.5 if r % 2 else 0)*.8)*1.2/n+g.normal(0, .035), ((r+.5)/file_-.5)*.80+g.normal(0, .03)
            if lod and tipo == 'cipolla' and i % 2: continue
            ciuffo(x, z, 1.)
    if tipo == 'fava' and lod == 0:
        for x in (-.4, .3): m.tubo([(x, -.1, 0), (x+.02, 1.15, .02)], [.012, .010], 4)
    return m

def erbe(tipo, seme, lod=0):
    """piante da crepa: piccole, a gruppi. Quelle di muro guardano verso +z e nascono dal piano z=0"""
    m = Pianta(); g = np.random.default_rng(seme); alto = V(0, 1, 0)
    def ciuffo(c, x, z, h, w, n=2, ao=.75, storto=.25): a0 = g.uniform(0, 3.14); [m.carta(c, V(x, -.008, z), V(g.normal(0, storto), 1, g.normal(0, storto)), h, w, V(math.cos(a0+i*math.pi/n), .15, math.sin(a0+i*math.pi/n)), ao, (0, .5), lambda p: unit(V(0, 1, .25)), 0., 1, tra=.8, misto=.7) for i in range(n)]
    def rosa(x, y, z, d, su=alto):
        a = g.uniform(0, 6.28); t = unit(np.cross(su, V(math.cos(a), .1, math.sin(a)))); m.carta('rosetta', V(x, y, z)-t*d/2, t, d, d, su, .8, (0, 0), None, -.55, 2, 0., tra=.6)
    if tipo == 'erba':
        for _ in range(9 if lod == 0 else 3): r = abs(g.normal(0, .13)); a = g.uniform(0, 6.28); k = g.uniform(.05, .15)*(1.15-min(1, r/.35)*.5); ciuffo('erba', r*math.cos(a), r*math.sin(a), k*1.15, k*1.25)
    elif tipo == 'bordo':          # striscia al piede del muro, lungo x: fitta contro la pietra, rada verso la via
        for _ in range(17 if lod == 0 else 5): x = g.uniform(-.5, .5); z = abs(g.normal(0, .055))+.012; k = g.uniform(.035, .125)*(1-.25*abs(x)/.5); ciuffo('erba' if g.random() < .80 else 'secca', x, z, k*1.2, k*1.3, 2 if lod == 0 else 1, .62)
        if lod == 0: rosa(g.uniform(-.35, .35), .012, .10, g.uniform(.09, .15)); rosa(g.uniform(-.4, .4), .010, .15, g.uniform(.06, .10))
    elif tipo == 'secca':
        for _ in range(6 if lod == 0 else 2): ciuffo('secca', g.normal(0, .10), g.normal(0, .10), g.uniform(.10, .28), g.uniform(.13, .22), 2, .85, .22)
        if lod == 0: [ciuffo('erba', g.normal(0, .12), g.normal(0, .12), g.uniform(.06, .12), .11) for _ in range(4)]
    elif tipo == 'rosetta': [rosa(g.normal(0, .13), .010+.004*i, g.normal(0, .13), g.uniform(.07, .19)) for i in range(4 if lod == 0 else 2)]
    elif tipo == 'parietaria':
        for i in range(10 if lod == 0 else 4): x = g.normal(0, .15); a = g.uniform(-1.2, 1.2); h = g.uniform(.10, .27)*(1-.5*min(1, abs(x)/.35)); m.carta('parietaria', V(x, -.01, .015+g.uniform(0, .04)), V(math.sin(a)*.75, 1, .25+.5*g.random()), h, h*.95, V(g.normal(0, .5), .5, 1), .7, (0, .45), lambda p: unit(V(0, .8, .6)), .3 if lod == 0 else 0, 1, .25, misto=.6)
    elif tipo == 'felce':
        for i in range(8 if lod == 0 else 3): a = (i/7-.5)*2.7+g.normal(0, .1); l = g.uniform(.11, .22); m.carta('felce', V(g.normal(0, .02), 0, .01), V(math.sin(a), .55, .55+.35*math.cos(a)), l, l*.95, V(-math.sin(a)*.3, 1, -.1), .75, (0, .35), None, 0., 3 if lod == 0 else 1, .55, tra=.9)
    elif tipo == 'ombelico':       # sul muro
        for i in range(4 if lod == 0 else 1): d = g.uniform(.09, .20) if lod == 0 else .26; x, y = g.normal(0, .08), g.normal(0, .08); m.carta('ombelico', V(x, y-d/2, .012+.006*i), V(g.normal(0, .3), 1, .12), d, d, V(0, .35, 1), .8, (0, .1), None, 0., 1, tra=.4)
    elif tipo == 'muschio':        # cuscinetti a terra
        for i in range(5 if lod == 0 else 2): d = g.uniform(.08, .26); a = g.uniform(0, 6.28); t = V(math.cos(a), 0, math.sin(a)); m.carta('muschio', V(g.normal(0, .16), .006+.0015*i, g.normal(0, .07))-t*d/2, t, d, d*g.uniform(.5, 1), alto, .72, (0, 0), None, 0., 1, tra=0.)
    elif tipo == 'cappero':        # ricade dal muro
        for i in range(16 if lod == 0 else 6): a = g.uniform(-1.3, 1.3); l = g.uniform(.24, .46); m.carta('parietaria', V(g.normal(0, .10), g.normal(0, .06), .03), V(math.sin(a), -.35+.6*g.random(), .8), l, l*.85, V(0, 1, .5), .7+.3*g.random(), (0, .8), lambda p: unit(V(p[0], .7, .7)), .3, 2 if lod == 0 else 1, .55, misto=.6)
        if lod == 0:
            for i in range(4): p = V(g.normal(0, .18), g.uniform(-.2, .02), g.uniform(.20, .34)); m.carta('fiore', p, V(0, 1, .2), .055, .055, V(0, .4, 1), 1., (.6, .6), None, 0., tra=.8)
    elif tipo == 'edera':          # ciuffo d'edera di mezzo metro, a strati
        if lod == 0:
            for i in range(5): l = g.uniform(.40, .62); a = g.normal(0, .55); d = V(math.sin(a), math.cos(a)*(1 if g.random() < .7 else -1), .03+.10*g.random()); m.carta('edera', V(g.normal(0, .09), g.normal(0, .09), .015+.028*i)-d*l/2, d, l, l*.95, V(g.normal(0, .28), g.normal(.25, .2), 1), .50+.11*i, (.05, .18), None, .35, 1, .10, tra=.5)
        else: m.carta('edera', V(0, -.36, .06), V(0, 1, 0), .72, .72, V(0, .25, 1), .8, (0, .1), None, 0., tra=.4)
    elif tipo == 'canna':
        for i in range(12 if lod == 0 else 4): a = g.uniform(0, 6.28); h = g.uniform(1.5, 2.9); m.carta('erba', V(g.normal(0, .28), -.05, g.normal(0, .28)), V(math.cos(a)*.14, 1, math.sin(a)*.14), h, h*.34*(1 if lod == 0 else 1.8), V(math.cos(a), .2, math.sin(a)), .8, (0, 1.), None, .3 if lod == 0 else 0, 2 if lod == 0 else 1, .22)
    return m

def cespuglio(cella, seme, h, w, n, foglia, lod, tronchi=3, frutti=None, base=0.):
    m = Pianta(); g = np.random.default_rng(seme); C = V(0, base+h*.55, 0); E = V(w/2, h*.5, w/2); cup = lambda p: unit((p-C+V(0, h*.25, 0))/E); ao = lambda p: float(np.clip(.32+.6*np.linalg.norm((p-C)/E)**1.4+.12*(p[1]-base)/h, .25, 1)); n = (n, n//4)[lod]; sc = (1., 1.9)[lod]
    if lod == 0:
        for k in range(tronchi): a = k*2.1+g.uniform(0, .8); m.tubo([(0.02*math.cos(a), base-.06, .02*math.sin(a)), (w*.13*math.cos(a), base+h*.32, w*.13*math.sin(a)), (w*.24*math.cos(a), base+h*.68, w*.24*math.sin(a))], [.012+.013*h, .008+.008*h, .006], 4, .5)
    for i in range(n):
        p = g.normal(size=3); p /= np.linalg.norm(p); p = C+p*E*g.uniform(.35, .84); p[1] = max(p[1], base+.04*h); d = unit(cup(p)+V(0, .35, 0)+g.normal(0, .4, 3)); l = foglia*sc*g.uniform(.8, 1.2); m.carta(cella, p-d*l*.45, d, l, l*.9, cup(p)+g.normal(0, .5, 3)+V(0, .4, 0), ao, (.1, .5), cup, .35 if lod == 0 else 0)
    if frutti and lod == 0:
        cf, nf, df = frutti
        for i in range(nf): p = g.normal(size=3); p = C+unit(p*V(1, .8, 1))*E*.86; a = g.uniform(0, 3); [m.carta(cf, p-V(0, df/2, 0), V(0, 1, 0), df, df, V(math.cos(a+b), 0, math.sin(a+b)), .95, (.3, .3), None, 0., tra=0.) for b in (0, 1.57)]
    return m

def pergola(seme, lod):
    """modulo di 2,4 m lungo il muro (x), 2,3 m di profondita' (z), pali e pertiche con la vite"""
    m = Pianta(); g = np.random.default_rng(seme); H = 2.25; W, D = 2.4, 2.3; ld = 6 if lod == 0 else 3
    m.tubo([(-W/2+.08, -.3, D-.1), (-W/2+.10, H/2, D-.08), (-W/2+.08, H+.10, D-.1)], [.055, .05, .045], ld, .8); m.tubo([(-W/2-.1, H, D-.12), (0, H-.03, D-.12), (W/2+.1, H, D-.12)], [.042, .042, .04], ld, .7); m.tubo([(-W/2-.1, H+.12, .07), (W/2+.1, H+.12, .07)], [.045, .045], ld, .7)
    for i in range(5 if lod == 0 else 3): x = -W/2+W*(i+.5)/(5 if lod == 0 else 3)+g.normal(0, .04); m.tubo([(x, H+.19, .02), (x+g.normal(0, .03), H+.05, D+.12)], [.026, .020], 5 if lod == 0 else 3, .7)
    if lod == 0: [m.tubo([(-W/2-.08, H+.17-.10*z/D, z), (W/2+.08, H+.17-.10*z/D, z)], [.013, .013], 3, .7) for z in (.6, 1.15, 1.7)]; m.tubo([(.5, -.1, .22), (.44, .6, .20), (.52, 1.3, .25), (.40, 1.9, .30), (.2, H+.16, .6)], [.045, .036, .030, .026, .018], 6, .7)
    n = 100 if lod == 0 else 30; up = lambda p: unit(V(.25*(p[0]), 1, .35*(p[2]-D/2)))
    for i in range(n):
        x, z = g.uniform(-W/2-.05, W/2+.05), g.uniform(.05, D+.1); a = g.uniform(0, 6.28); l = g.uniform(.42, .68)*(1 if lod == 0 else 1.75); y = H+.17-.10*z/D+g.uniform(-.03, .13); cade = (z > D-.25 and g.random() < .6) or g.random() < .10
        d = V(math.cos(a)*.35, -1, math.sin(a)*.35+.2) if cade else V(math.cos(a), g.normal(.05, .16), math.sin(a)); m.carta('vite', V(x, y, z)-(0 if cade else d*l*.5), d, l, l*.95, V(math.cos(a), .2, math.sin(a)+.3) if cade else V(g.normal(0, .3), 1, g.normal(0, .3)), .55 if cade else .72+.28*g.random(), (.1, .6), up, .35 if lod == 0 else 0, tra=1.)
    return m

def filare(seme, lod):
    """vite bassa su paletto, 1,3 m"""
    m = Pianta(); g = np.random.default_rng(seme); m.tubo([(0, -.2, 0), (.02, 1.45, .01)], [.024, .018], 4 if lod == 0 else 3, .8); lod == 0 and m.tubo([(.10, -.05, .03), (.07, .35, .04), (.09, .62, .0)], [.035, .028, .018], 5, .7); C = V(0, .85, 0); E = V(.55, .55, .38)
    cup = lambda p: unit((p-C+V(0, .3, 0))/E)
    for i in range(22 if lod == 0 else 7): p = unit(g.normal(size=3))*E*g.uniform(.3, .9)+C; d = unit(cup(p)+g.normal(0, .5, 3)); l = g.uniform(.34, .50)*(1 if lod == 0 else 1.7); m.carta('vite', p-d*l*.45, d, l, l*.95, cup(p)+g.normal(0, .5, 3), .6+.4*g.random(), (.1, .5), cup, .35 if lod == 0 else 0)
    return m

def fronda(specie, seme, lod, piatta=False):
    """un cespo di circa 80 cm fatto di rami interi: contro il muro (guarda verso +z), oppure disteso su una pergola (piatta)"""
    m = Pianta(); g = np.random.default_rng(seme); cella = lambda i: 'vite' if specie == 'vite' and i % 5 else 'vite_uva' if specie == 'vite' else specie; n = (8 if piatta else 7) if lod == 0 else 3; k = 1. if lod == 0 else 1.35; a0 = g.uniform(0, 6.28)
    for i in range(n):
        r = .30*math.sqrt((i+.3)/n); a = a0+i*2.4+g.uniform(-.5, .5); u, v = r*math.cos(a), r*math.sin(a); l = g.uniform(.52, .82)*k; b = a+g.uniform(-.7, .7); c = 'vite' if piatta else cella(i+seme)
        if piatta: d = V(math.cos(b), g.normal(-.04, .16), math.sin(b)); su = V(g.normal(0, .25), 1, g.normal(0, .25)); p = V(u*1.3, g.uniform(-.03, .09), v*1.3); cu = lambda p: unit(V(p[0]*.4, 1, p[2]*.4))
        else:
            d = unit(V(math.cos(b)*.8, math.sin(b)*.55+.40, g.uniform(.04, .34))) if c != 'vite_uva' else unit(V(g.normal(0, .22), 1, .10)); su = V(g.normal(0, .30), .30, 1); p = V(u, v, g.uniform(.03, .13)); cu = lambda p: unit(V(p[0]*.7, .35+p[1]*.3, .8))
        m.carta(c, p-d*l*.45, d, l, l*(1. if i % 2 else -1.), su, (.62 if piatta else .52)+.40*g.random(), (.04, .40), cu, .42 if lod == 0 else 0, 2 if lod == 0 else 1, .16, tra=1., misto=.6)
    if piatta and seme % 2:
        for _ in range(2 if lod == 0 else 1): a = g.uniform(0, 3); l = .50; p = V(g.uniform(-.3, .3), -.42, g.uniform(-.3, .3)); m.carta('vite_uva', p, V(0, 1, 0), l, l, V(math.sin(a), 0, math.cos(a)), .7, (.3, .1), None, .3, tra=.5)
    return m
def ceppo(seme, lod):
    """tronco vecchio che sale contro il muro: 2,4 m, ritorto, con uno o due getti intrecciati"""
    m = Pianta(); g = np.random.default_rng(seme); y = np.linspace(-.15, 2.4, 13 if lod == 0 else 5); f = g.uniform(0, 6.3, 3); x = .10*np.sin(y*2.1+f[0])+.045*np.sin(y*5.3+f[1]); x = (x-x[-1])*np.clip((2.4-y)*2, 0, 1); z = .06+.035*np.abs(np.sin(y*2.7+f[2])); r = np.linspace(.052, .018, len(y))*(1+.16*np.sin(y*9+f[1])); r[0] *= 1.5; m.tubo(np.c_[x, y, z], r, 7 if lod == 0 else 3, .7)
    if lod == 0:
        for k in range(1+seme % 2): t = y*(3.2+k)+f[k]; m.tubo(np.c_[x+.055*np.sin(t), y, z+.030+.030*np.cos(t)], np.linspace(.020, .009, len(y)), 4, .7)
    return m
def tralcio(seme, lod):
    """legno lungo il muro, mezzo metro"""
    m = Pianta(); g = np.random.default_rng(seme); x = np.linspace(-.30, .30, 4 if lod == 0 else 2); m.tubo(np.c_[x, g.normal(0, .018, len(x)), .045+g.normal(0, .010, len(x))], np.full(len(x), .013), 4 if lod == 0 else 3, .7); return m

def cocci(m, r, h, lati, terra=.86):
    P, N, U, A, I = [], [], [], [], []; x, y, l = CAS['cotto']; pr = [(r*.60, 0), (r*.66, h*.04), (r*.90, h*.78), (r*1.04, h*.80), (r*1.06, h*.99), (r*.93, h), (r*.90, h*terra)]
    for i, (a, b) in enumerate(pr):
        for k in range(lati+1): t = 2*math.pi*k/lati; q = V(math.cos(t), 0, math.sin(t)); P.append(q*a+V(0, b, 0)); N.append(unit(q+V(0, .8 if i == 5 else -.1, 0)) if i < 6 else unit(-q+V(0, .6, 0))); U.append((x+l*(.03+.94*k/lati), y+l*(.97-.94*min(1, i/5)))); A.append((.55+.45*min(1, b/h) if i < 6 else .4, 0, 0, 0))
    for i in range(len(pr)-1):
        for k in range(lati): a = i*(lati+1)+k; I += [a, a+lati+1, a+1, a+1, a+lati+1, a+lati+2]
    m.metti(P, N, U, A, I); m.carta('terra', V(-r*.66, h*terra, 0), V(1, 0, 0), r*1.32, r*1.32, V(0, 1, 0), .6, (0, 0), None, 0., tra=0.) if lati > 8 else None

def vaso(tipo, seme, lod):
    r, h = dict(erbe=(.115, .20), rosmarino=(.16, .27), agrume=(.27, .46))[tipo]; f = cespuglio(*dict(erbe=('parietaria', seme, .24, .30, 34, .13), rosmarino=('rosmarino', seme, .42, .40, 44, .22), agrume=('agrume', seme, .95, .85, 90, .34))[tipo], lod, 2 if tipo != 'agrume' else 1, ('arancia', 7, .072) if tipo == 'agrume' else None, base=h*.88+(.32 if tipo == 'agrume' else 0)); m = f
    if tipo == 'agrume': m.tubo([(0, h*.8, 0), (.01, h+.35, .01), (0, h+.75, 0)], [.022, .018, .012], 5, .7)
    cocci(m, r, h, (14, 8)[lod]); return m

def canniccio(lod):
    """pannello di 2 m, alto 1,45, con due paletti"""
    m = Pianta(); m.carta('canne', V(0, -.12, 0), V(0, 1, 0), 1.50, 2.04, V(0, 0, 1), .9, (0, .02), None, 0., 1, tra=.25)
    for x in (-.98, ): m.tubo([(x, -.35, .035), (x+.01, 1.42, .04)], [.034, .028], 5 if lod == 0 else 3, .8)
    return m

# alberi dalle scansioni (scansioni.py): quale, scala, giro, specchio, tinta delle foglie
SCANSIONI = dict(olmo=('island_tree_01', 2.35, 4.2, 1, (.88, 1.05, .80)), quercia=('island_tree_01', 1.75, 2.1, -1, (.80, .92, .85)), olivo=('island_tree_01', 1.02, 0., 1, (1.05, 1.16, 1.55)), fico=('island_tree_02', 1.22, .6, 1, (.92, 1.10, .85)), melo=('tree_small_02', 1.18, 3.4, -1, (1.25, 1.12, .80)), arancio=('island_tree_02', .92, 3.9, -1, (.66, .86, .62)))
class Scansione:
    def __init__(s, nome, li):
        n, k, g, sp, _ = SCANSIONI[nome]; F = Scansione.F = getattr(Scansione, 'F', None) or np.load(os.path.join(QUI, 'scansioni.npz')); P, N, U, A, I = [F[f'{n}_{li}_{q}'].astype(float) for q in 'PNUAI']; I = I.astype(int); R = np.array([[math.cos(g), 0, math.sin(g)], [0, 1, 0], [-math.sin(g), 0, math.cos(g)]])@np.diag([sp, 1., 1.])
        if sp < 0: I = I.reshape(-1, 3)[:, ::-1]
        s.q = [P@R.T*k, N@R.T, U, A, I.ravel()]
        if nome == 'arancio' and li < 2:      # frutti: due carte in croce, ultima casella dell'atlante
            P, N, U, A, I = s.q; g = np.random.default_rng(5); f = np.flatnonzero(A[:, 2] < .5); m = P[f].mean(0)
            for i in g.choice(f, 46 if li == 0 else 22, replace=False):
                c = P[i]+unit(P[i]-m)*.02-V(0, .05, 0); a = g.uniform(0, 3)
                for a in (a, a+1.57): x = V(math.cos(a), 0, math.sin(a))*.042; y = V(0, .042, 0); n = len(P); P = np.r_[P, [c-x-y, c+x-y, c+x+y, c-x+y]]; N = np.r_[N, [unit(c-m)]*4]; U = np.r_[U, [(u, w) for u, w in ((.877, .998), (.998, .998), (.998, .752), (.877, .752))]]; A = np.r_[A, [(.9, .3, 0, 0)]*4]; I = np.r_[I, [n, n+1, n+2, n, n+2, n+3]]
            s.q = [P, N, U, A, I]
        s.tri = len(s.q[4])//3
    def chiudi(s): return s.q
# tipo: (livelli, distanze dei passaggi, impostore o -1, getta ombra, urto = raggio del tronco)
def tutte():
    T = {}; due = lambda f, *a: [f(*a, 0), f(*a, 1)]
    T['olmo'] = (albero('olmo', 11, 2.7, [((.2, 8.2, .2), (4.3, 3.4, 4.1)), ((-2.6, 6.4, 1.3), (3.0, 1.9, 2.8)), ((2.8, 6.1, -1.5), (3.0, 1.8, 2.8)), ((.6, 6.0, 2.8), (2.5, 1.6, 2.3)), ((-.4, 11.0, -.4), (2.9, 2.0, 2.9))], 1300, .98, .40, (1350, 330, 80), (1., 1.9, 3.2), tropo=.10, passo=.48, presa=5.5, morte=.85), (42, 150), 0, 1, .42)
    T['quercia'] = (albero('quercia', 23, 2.4, [((0, 6.0, 0), (3.6, 2.4, 3.4)), ((-1.7, 5.2, .8), (2.4, 1.7, 2.4)), ((1.8, 5.0, -.9), (2.4, 1.6, 2.4))], 720, .92, .33, (760, 150, 50), (1., 1.9, 3.1), passo=.42, presa=5., morte=.8, tropo=.04, ondula=.16), (38, 130), 1, 1, .35)
    T['olivo'] = (albero('olivo', 31, 1.3, [((.9, 3.3, .4), (1.3, 1.1, 1.2)), ((-1.0, 3.2, -.3), (1.3, 1.1, 1.3)), ((.1, 3.9, -.8), (1.2, 1.0, 1.2)), ((0, 3.3, 1.0), (1.1, .9, 1.0))], 620, .70, .24, (430, 115, 40), (1., 1.9, 3.1), passo=.26, presa=3.2, morte=.42, ondula=.22, radici=1.5, giu=.10), (34, 115), 2, 1, .26)
    T['pino'] = (albero('pino', 41, 7.6, [((0, 10.6, 0), (3.6, 1.15, 3.5)), ((1.8, 10.2, .8), (2.4, .9, 2.4)), ((-1.8, 10.3, -.8), (2.4, .9, 2.4))], 700, .85, .31, (620, 170, 55), (1., 1.9, 3.1), passo=.42, presa=5., morte=.7, tropo=.05, verticale=.55), (40, 140), 3, 1, .33)
    T['cipresso'] = (albero('cipresso', 53, 1.2, [((0, 2.6, 0), (.80, 1.6, .80)), ((0, 4.8, 0), (.82, 1.9, .82)), ((0, 7.0, 0), (.62, 1.7, .62)), ((0, 8.8, 0), (.34, 1.2, .34))], 420, .66, .17, (640, 150, 46), (1., 1.9, 3.2), passo=.34, presa=2.4, morte=.55, tropo=.55, verticale=1.5, largo=.62, tralucido=.3), (36, 130), 4, 1, .2)
    T['arancio'] = (albero('agrume', 61, .85, [((0, 2.05, 0), (1.10, .95, 1.10)), ((.3, 2.3, .2), (.9, .8, .9))], 420, .52, .075, (330, 85, 28), (1., 1.9, 3.1), passo=.24, presa=1.5, morte=.42, frutti=('arancia', 42, .078)), (30, 95), 5, 1, .12)
    T['fico'] = (albero('fico', 71, .75, [((.7, 2.6, .3), (1.5, 1.2, 1.4)), ((-.9, 2.4, -.2), (1.4, 1.1, 1.3)), ((0, 3.2, -.4), (1.3, .9, 1.3))], 300, .82, .13, (270, 85, 28), (1., 1.7, 2.9), punta=.018, passo=.30, presa=3., morte=.5, ondula=.24), (32, 100), 6, 1, .18)
    T['melo'] = (albero('frutto', 83, 1.5, [((.3, 3.2, 0), (1.5, 1.2, 1.4)), ((-.5, 2.9, .4), (1.3, 1.0, 1.3)), ((.1, 3.9, -.3), (1.0, .8, 1.0))], 480, .68, .11, (360, 95, 32), (1., 1.9, 3.1), passo=.30, presa=2.8, morte=.45, ondula=.18), (32, 100), 7, 1, .15)
    T['melograno'] = (due(cespuglio, 'melograno', 91, 2.4, 1.9, 190, .46), (30,), -1, 1, .15); T['melograno'][0][0] and None
    T['alloro'] = (due(cespuglio, 'alloro', 97, 2.7, 1.8, 210, .48), (30,), -1, 1, .2)
    T['rosmarino'] = (due(cespuglio, 'rosmarino', 101, .75, .95, 90, .30), (22,), -1, 1, 0)
    T['rovo'] = (due(cespuglio, 'frutto', 103, 1.0, 1.7, 120, .42), (24,), -1, 1, 0)
    T['pergola'] = (due(pergola, 111), (32,), -1, 1, .07); T['filare'] = (due(filare, 113), (26,), -1, 1, 0); T['canniccio'] = (due(lambda l: canniccio(l)), (30,), -1, 1, 0)
    for i, o in enumerate(('cavolo', 'lattuga', 'bietola', 'cipolla', 'fava')): T[o] = (due(ortaggio, o, 121+i), (14,), -1, 0, 0)
    for i, o in enumerate(('erba', 'bordo', 'secca', 'rosetta', 'parietaria', 'felce', 'ombelico', 'muschio', 'cappero', 'edera', 'canna')): T[o] = (due(erbe, o, 141+i), (dict(edera=26, canna=34, cappero=16).get(o, 11),), -1, int(o in ('canna',)), 0)
    for i, o in enumerate(('erbe', 'rosmarino', 'agrume')): T['vaso_'+o] = (due(vaso, o, 161+i), ((9, 11, 18)[i],), -1, int(o == 'agrume'), .28 if o == 'agrume' else 0)
    for i, o in enumerate(('vite', 'rosa', 'gelsomino', 'caprifoglio', 'edera')):
        for h in range(3 if o == 'vite' else 2): T[o+'_muro'+('', 'b', 'c')[h]] = (due(fronda, o, 181+i*7+h), (17,), -1, 1, 0)
    T['vite_tetto'] = (due(lambda s, l: fronda('vite', s, l, True), 187), (17,), -1, 1, 0); T['vite_tettob'] = (due(lambda s, l: fronda('vite', s, l, True), 188), (17,), -1, 1, 0); T['ceppo'] = (due(ceppo, 189), (20,), -1, 1, 0); T['ceppob'] = (due(ceppo, 192), (20,), -1, 1, 0); T['tralcio'] = (due(tralcio, 190), (16,), -1, 0, 0)
    for n, r in dict(olmo=.80, quercia=.60, olivo=.36, fico=.38, melo=.17, arancio=.29).items(): T[n] = ([Scansione(n, l) for l in range(3)], *T[n][1:-1], r)
    return T
VISTA = dict(olmo=1e4, quercia=1e4, olivo=1e4, pino=1e4, cipresso=1e4, arancio=1e4, fico=1e4, melo=1e4, melograno=230, alloro=230, rosmarino=110, rovo=170, pergola=260, filare=420, canniccio=230, cavolo=100, lattuga=75, bietola=90, cipolla=80, fava=110, erba=42, bordo=46, secca=55, rosetta=30, parietaria=50, felce=36, ombelico=34, muschio=34, cappero=70, edera=420, canna=190, vaso_erbe=60, vaso_rosmarino=75, vaso_agrume=130, **{o+'_muro'+h: 230 for o in ('vite', 'rosa', 'gelsomino', 'caprifoglio', 'edera') for h in ('', 'b', 'c')}, vite_tetto=280, vite_tettob=280, ceppo=130, ceppob=130, tralcio=60)

def scrivi():
    T = tutte(); buf = bytearray(); J = []
    for nome, (liv, dist, imp, ombra, urto) in T.items():
        q = dict(n=nome, d=list(dist), v=VISTA[nome], imp=imp, ombra=ombra, urto=urto, l=[]); nome in SCANSIONI and q.update(sc=1, t=SCANSIONI[nome][4])
        for m in liv:
            P, N, U, A, I = m.chiudi(); s = float(np.abs(P).max()); n = len(P); assert n < 65536
            while len(buf) % 4: buf.append(0)
            q['l'].append(dict(o=len(buf), n=n, i=len(I), s=round(s, 5)))
            buf += np.c_[np.round(P/s*32767), np.zeros(n)].astype('<i2').tobytes(); buf += np.c_[np.round(N/np.maximum(1e-9, np.linalg.norm(N, axis=1))[:, None]*127), np.zeros(n)].astype('i1').tobytes()
            cort = (A[:, 2] > .5) & (nome not in SCANSIONI); UU = np.where(cort[:, None], U/16, U); buf += np.round(np.clip(UU, 0, 1)*65535).astype('<u2').tobytes(); buf += np.round(np.clip(A, 0, 1)*255).astype('u1').tobytes(); buf += I.astype('<u2').tobytes()
        J.append(q); print(nome.ljust(15), [m.tri for m in liv])
    open(os.path.join(OUT, 'piante.bin'), 'wb').write(buf); json.dump(dict(tipi=J), open(os.path.join(OUT, 'piante.json'), 'w'), separators=(',', ':')); print('piante KB', len(buf) >> 10)
if __name__ == '__main__': scrivi()
