"""Le consegne del gioco ricavate dalla citta': fra le botteghe vere (data/interni.json) sceglie, per ogni coppia di mestieri, quelle alla distanza voluta, misurata a piedi sulla griglia dei passi.
Scrive web/data/consegne.json, che consegne.js include. Uso: python consegne.py"""
import json, os, zlib, numpy as np; from scipy import sparse as sp, ndimage as nd; from scipy.sparse.csgraph import dijkstra
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'data')+'/'
# id, chi affida, chi riceve, metri voluti: prima brevi e poi lunghe, per imparare le strade
VOGLIO = [('pane', 'fornaio', 'taverna', 105), ('unguento', 'speziale', 'barbiere', 270), ('scarpe', 'calzolaio', 'fondaco', 275), ('lana', 'lanaiolo', 'berrettaio', 450), ('lettera', 'fondaco', 'taverna', 540)]
W, H, X0, Z0 = 1480, 1840, -290, -790; C = np.frombuffer(zlib.decompress(open(R+'passi.bin', 'rb').read()), np.uint8)[:W*H].reshape(H, W)
lib = C >= 11; lab, n = nd.label(lib, np.ones((3, 3))); g = np.bincount(lab.ravel()); g[0] = 0; lib = lab == g.argmax()
lib[:, :180] = 0; lib[:, 1080:] = 0; lib[:60] = 0; lib[1500:] = 0            # basta la citta'
ix = np.full((H, W), -1); ix[lib] = np.arange(lib.sum()); A = []; B = []; D = []
for dj, di in ((0, 1), (1, 0), (1, 1), (1, -1)):
    a = ix[:H-dj, max(0, -di):W-max(0, di)]; b = ix[dj:, max(0, di):W-max(0, -di)]; m = (a >= 0) & (b >= 0); A.append(a[m]); B.append(b[m]); D.append(np.full(m.sum(), .5*np.hypot(dj, di)))
G = sp.csr_matrix((np.concatenate(D), (np.concatenate(A), np.concatenate(B))), shape=(lib.sum(),)*2); P = np.argwhere(lib)
posti = {}
for q in json.load(open(R+'interni.json'))['posti']:
    if q[0] == 'casa': continue
    d = np.hypot(X0+(P[:, 1]+.5)*.5-q[1], Z0+(P[:, 0]+.5)*.5-q[2]); k = d.argmin()
    if d[k] < 4: posti.setdefault(q[0], []).append((q[1], q[2], int(k)))
usate, out = set(), {}
k_ = lambda x, z: int(np.hypot(X0+(P[:, 1]+.5)*.5-x, Z0+(P[:, 0]+.5)*.5-z).argmin())
for id, da, a, vuole in VOGLIO:
    L = [p for p in posti.get(da, []) if p[2] not in usate]; T = [p for p in posti.get(a, []) if p[2] not in usate]; assert L and T, (id, da, a)
    M = dijkstra(G, directed=False, indices=[p[2] for p in L], limit=vuole*2)[:, [p[2] for p in T]]; i, j = np.unravel_index(np.abs(M-vuole).argmin(), M.shape); assert np.isfinite(M[i, j]), id
    usate |= {L[i][2], T[j][2]}; out[id] = dict(da=[da, round(L[i][0], 1), round(L[i][1], 1)], a=[a, round(T[j][0], 1), round(T[j][1], 1)], strada=round(float(M[i, j]))); print(id, out[id])
# all'aperto: ai banchi del mercato, alle porte dei conventi, sulla banchina. Un posto e' [nome, x, z, dx, dz]: dove sta la persona e da che parte guarda
banchi = json.load(open(R+'mercato.json')); reti = [a for a in json.load(open(R+'passi.json'))['arredo'] if a[0] == 'rete']
def banco(t, x, z):
    m = min((b for b in banchi if b['t'] == t), key=lambda b: np.hypot(b['v'][0]-x, b['v'][2]-z)); v, c = m['v'], m['c'][1]; return ['banco', v[0], v[2], c[0]-v[0], c[2]-v[2]]
def fuori(nome, x, z, dx, dz, largo=13):      # il punto libero piu' vicino, con un po' di spazio attorno
    q = np.hypot(X0+(P[:, 1]+.5)*.5-x, Z0+(P[:, 0]+.5)*.5-z)+(C[P[:, 0], P[:, 1]] < largo)*50; k = int(q.argmin()); assert q[k] < 6, (nome, q[k]); return [nome, round(X0+(P[k, 1]+.5)*.5, 2), round(Z0+(P[k, 0]+.5)*.5, 2), dx, dz]
def bottega(m, x, z): p = min(posti[m], key=lambda p: np.hypot(p[0]-x, p[1]-z)); return [m, round(p[0], 1), round(p[1], 1)]
# [x, z, verso]: Castello Nuovo, S. Giorgio, darsena, Sperone, porta della Foce, Quarda, piede del Brandale, Torretta
CN = 20, -116, 0, -1; SG = 172, -192, 0, 1; DA = 188, -497, -.6, .8; SP = 62, -712, 0, 1; FO = -178, -66, 1, 0; QU = 205, -600, -.7, .7; BR = 88, -327, 1, 0; TO = 214, -552, -.5, .85
rete = min(reti, key=lambda a: np.hypot(a[1]-160, a[3]+420))
for id, a, b in (('ceri', banco('candele', -23, -44), fuori('convento', -38.2, -156.6, -.714, -.70)), ('laggioni', bottega('pignattaro', 13, -302), fuori('palazzo', 62, -449, 0, -1)),
                 ('pesce', fuori('banchina', rete[1], rete[3], 0, 1, 11), banco('pesci', 172, -296)), ('semplici', fuori('convento', -11.5, -410, 1, 0), bottega('speziale', 25, -229)),
                 # una almeno per ogni torre che si scala: prima qui sotto non c'era nessuno
                 ('stivali', fuori('convento', *CN), bottega('calzolaio', -15, -301)), ('chiodi', fuori('banchina', *SG), fuori('banchina', *DA)), ('avviso', fuori('convento', *SP), bottega('fondaco', 97, -445)),
                 ('verdura', fuori('banchina', *FO), banco('ortaggi', 122, -342)), ('libro', fuori('convento', *QU), fuori('palazzo', *BR)), ('pepe', fuori('banchina', *TO), bottega('speziale', 35, -498))):
    out[id] = dict(da=a, a=b, strada=round(float(dijkstra(G, directed=False, indices=k_(a[1], a[2]))[k_(b[1], b[2])]))); print(id, out[id])
json.dump(out, open(R+'consegne.json', 'w'))
