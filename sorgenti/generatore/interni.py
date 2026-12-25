"""Botteghe e case in cui si entra: sceglie le case adatte (citta.py), assegna il mestiere, e scrive web/data/interni.json e interni.glb.
Le stanze sono modellate in blender/botteghe.py; qui si decide dove stanno. Regola: la stanza sta tutta dentro il lotto, il suolo non buca il pavimento."""
import math, random, json, os
import numpy as np
from shapely.geometry import Polygon, Point
from maglia import TMP, alt_arco, telaio
QUI = os.path.dirname(os.path.abspath(__file__)); W, D, PROF = 3.7, 4.9, .36; PRESE = []; _occ = {}
# mestieri e quante botteghe, per zona. Berrettai e calzolai erano i piu' numerosi; fabbri e fornai pochi e lontani fra loro
PESI = {'porto': dict(taverna=5, fondaco=6, bottaio=4, berrettaio=3, barbiere=2, calzolaio=2, pignattaro=2, speziale=1, fornaio=1, lanaiolo=2, ferraro=1),
        'centro': dict(berrettaio=6, lanaiolo=5, calzolaio=5, speziale=3, barbiere=3, fornaio=2, pignattaro=2, taverna=2, fondaco=2, bottaio=1, ferraro=1),
        'altro': dict(berrettaio=5, calzolaio=4, lanaiolo=4, ferraro=4, fornaio=2, bottaio=3, taverna=3, barbiere=2, pignattaro=2)}
LONTANI = dict(fornaio=55, ferraro=50, speziale=60, taverna=32, pignattaro=32, barbiere=32, bottaio=26, fondaco=18, lanaiolo=14, calzolaio=14, berrettaio=11, casa=20)
def lotto(k, A, u, nn, a, b, p): q = lambda s, d: (A[0]+u[0]*s-nn[0]*d, A[1]+u[1]*s-nn[1]*d); return Polygon([q(a, -.1), q(b, -.1), q(b, p), q(a, p)])
def inizio(chiave, portico=None):
    """nuova casa: portico = (A, B, nn) del fronte porticato, che occupa 2,6 m"""
    _occ.clear(); _occ['k'] = chiave; _occ['v'] = []
    if portico: A, B, nn = portico; L = math.dist(A, B); _occ['v'].append(lotto(0, A, ((B[0]-A[0])/L, (B[1]-A[1])/L), nn, 0, L, 2.75))
def prova(pg, A, B, nn, ap, T, zona, y1, vicino):
    """per ogni porta del fronte prova a mettere una stanza; chi non ci sta resta com'era"""
    L = math.dist(A, B); u = np.subtract(B, A)/L; A = np.array(A); n = np.array(nn); dentro = pg.buffer(-.36, join_style=2)
    for o in ap:
        if o.get('portico'): continue
        c = (o['s0']+o['s1'])/2; w = o['s1']-o['s0']; p = A+u*c; r = random.Random(int(abs(p[0])*100)*7919+int(abs(p[1])*100)); bott = bool(o.get('bottega')); ok = None
        if bott or (w > 1.12 and zona != 'borgo' and r.random() < .16): ok = cerca(o, A, u, n, c, w, dentro, T, y1, r)
        if ok:
            x = [q for q in PRESE if q['m'] == 'casa'] if not bott else PRESE
            if bott:
                P_ = dict(PESI.get(zona, PESI['altro'])); 
                for q in PRESE:
                    if q['m'] in P_ and math.dist(q['c'], p) < LONTANI[q['m']]: P_[q['m']] = 0
                P_ = {k: v for k, v in P_.items() if v} or dict(berrettaio=1, calzolaio=1, lanaiolo=1); m = r.choices(list(P_), list(P_.values()))[0]
            else: m = 'casa'
            if m == 'casa' and any(math.dist(q['c'], p) < LONTANI['casa'] for q in x): ok = None
        if ok:
            g, X = ok; _occ['v'].append(g); X.update(m=m, c=[float(p[0]), float(p[1])]); PRESE.append(X); o.update(stanza=X, bottega=bott, prof=PROF, fondo=None, n=12)
        else:
            z = lotto(0, A, u, nn, o['s0'], o['s1'], o['prof'])
            if bott and any(z.intersects(v) for v in _occ['v']): o.update(bottega=False, prof=.34, fondo='legno', col_fondo=(.5, .42, .34)); continue       # la nicchia bucherebbe una stanza gia' messa
            _occ['v'].append(z)
def cerca(o, A, u, n, c, w, dentro, T, y1, r):
    q = lambda s, d: A+u*s-n*d; strada = max(float(T(*q(c+e, -.4))) for e in (-w*.3, 0, w*.3))
    for e in (0, .12, -.12, .25, -.25, .38, -.38, .5, -.5):
        for sx in (1.08, 1, .93, .87):
            for sz in (1.08, 1, .92, .85):
                a = W*sx/2; x0, x1, d1 = c+e-a, c+e+a, PROF+D*sz
                if x0 > o['s0']-.12 or x1 < o['s1']+.12: continue
                R_ = Polygon([q(x0, PROF), q(x1, PROF), q(x1, d1), q(x0, d1)])
                if not dentro.contains(R_.buffer(-.02)) or any(R_.buffer(.12).intersects(v) for v in _occ['v']): continue
                g = max(float(T(*q(s, d))) for s in np.linspace(x0, x1, 9) for d in np.linspace(-.05, d1, 12)); y = max(g, strada)+.05
                sy = min(1.04, (y1-.12-y)/3.2); alto = o['ys']+alt_arco(w, o['tipo'])
                if y-strada > .30 or o['ys']-y < 1.86 or sy < .93 or alto > y+3.02*sy: continue
                mano = r.choice((-1, 1)); ux = np.array([n[1], -n[0]]); segno = 1 if float(ux@u) > 0 else -1       # asse x della stanza
                return R_, dict(p=[*[round(float(v), 3) for v in q(c+e, PROF)]], y=round(y, 3), st=round(strada, 3), th=math.atan2(n[0], n[1]), s=[round(mano*sx, 3), round(sy, 3), round(sz, 3)], a=[round(-e*segno, 3), round(w/2, 3), round(o['ys']-y, 3), ['retto', 'tondo', 'acuto'].index(o['tipo'])])
    return None
def soglia(MM, F, o):
    X = o['stanza']; q = F(o['s0'], 0, 0); lav = int(abs(q[0]*31.7+q[2]*17.3)) % 5 < 2; MM.box('lavagna' if lav else 'pietra', F, o['s0']-.02, o['s1']+.02, X['st']-.6, X['y'], -PROF, .05 if X['y']-X['st'] < .12 else .20, (.95, .97, 1.) if lav else (.86, .83, .78), fondo=False)
def salva(): json.dump(PRESE, open(os.path.join(TMP, 'interni.json'), 'w')); d = {}; [d.__setitem__(q['m'], d.get(q['m'], 0)+1) for q in PRESE]; print('interni', len(PRESE), d)

if __name__ == '__main__':
    from impacchetta import GLB, T
    P = json.load(open(os.path.join(TMP, 'interni.json'))); ST = os.path.join(QUI, 'blender', 'stanze'); nomi = sorted(f[:-4] for f in os.listdir(ST) if f.endswith('.npz')); G = GLB(); info = {}; tri = 0
    for f in nomi:
        z = np.load(os.path.join(ST, f+'.npz')); nome = f.split('_', 2)[2]; info[nome] = {k: v for k, v in json.load(open(os.path.join(ST, f+'.json'))).items() if k != 'nome'}
        for mt in sorted({k.split('|')[0] for k in z.files}):
            q = {k: z[f'{mt}|{k}'] for k in 'PNUCL'}; luce = np.stack([np.sqrt(np.clip(q['L'][:, 0]/.5, 0, 1)), np.sqrt(np.clip(q['L'][:, 1]/8, 0, 1))], 1).astype(np.float32)
            C = np.clip(q['C']/1.6, 0, 1)**(1/2.2); C = np.concatenate([C, np.ones((len(C), 1))], 1); U = q['U']-np.floor(q['U'].min(0)) if mt not in ('albarelli', 'graffita', 'pane', 'scritti') else q['U']
            key = np.c_[np.round(q['P']*1000), np.round(q['N']*40), np.round(U*400), np.round(C*60), np.round(luce*200)].astype(np.int32); key = np.ascontiguousarray(key); v = key.view(np.dtype((np.void, key.dtype.itemsize*key.shape[1]))).ravel(); _, i1, inv = np.unique(v, return_index=True, return_inverse=True)
            nv, nt = G.mesh(f'{nome}|{mt}', mt, q['P'][i1], q['N'][i1], C[i1], U[i1], inv.ravel()); tri += nt; at = G.j['meshes'][-1]['primitives'][0]['attributes']; at['TEXCOORD_1'] = G.acc(luce[i1], 34962, 'VEC2', 5126)
    G.salva(os.path.join(TMP, 'interni.glb')); peggio = 0
    for X in P:       # il suolo definitivo (dune, cigli) puo' essere cambiato: si controlla
        c, s = math.cos(X['th']), math.sin(X['th']); w, d = W*abs(X['s'][0])/2, D*X['s'][2]; g = max(float(T(X['p'][0]+c*a-s*b, X['p'][1]-s*a-c*b)) for a in np.linspace(-w, w, 9) for b in np.linspace(0, d, 12)); peggio = max(peggio, g-X['y'])
    json.dump(dict(stanze=info, posti=[[X['m'], *X['p'], X['y'], round(X['th'], 4), *X['s'], *X['a']] for X in P]), open(os.path.join(QUI, '..', 'web', 'data', 'interni.json'), 'w'), separators=(',', ':')); print('stanze', len(nomi), 'triangoli', tri, 'posti', len(P), 'suolo sopra il pavimento al massimo di', round(peggio, 3))
