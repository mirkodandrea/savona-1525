"""Nomi di vie e piazze attorno al 1525 -> web/data/vie.json. Fonti e gradi: ricerca/confronto.md (Noberasco 1921, Besio 1959 e 1968, Abate, Varaldo, Nicolini, atti notarili).
Solo nomi attestati entro il Cinquecento, o poco dopo quando la via e' la stessa; quelli senza nome trovato restano fuori. python toponimi.py"""
import json, os
from dati import STRADE, PIAZZE, M
S = lambda i, a=None, b=None: STRADE[i][1][a:b]
# (nome, [tratti], riga IT, riga EN, grado)
VIE = [
 ('Contrada di Fossavaria', [S(0, 0, 8)], 'oggi via Mistrangelo e via Pia', 'now Via Mistrangelo and Via Pia', 'D'),
 ('Contrada dei Nattoni', [S(0, 7)], 'drappieri, oggi via Pia', 'drapers, now Via Pia', 'D'),
 ('Contrada del Monticello', [S(1)], 'filatori, oggi vico Spinola', 'spinners, now Vico Spinola', 'D'),
 ('Contrada della Pellicceria', [S(2, 0, 6)], 'pellicciai, oggi via degli Orefici', 'furriers, now Via degli Orefici', 'P'),
 ('Contrada della Chiappinata', [S(2, 6)], 'ospedali e torri, sale al Duomo', 'hospitals and towers, climbing to the cathedral', 'D'),
 ('Contrada della Quarda superiore', [S(3)], 'fabbri, oggi via Quarda superiore', 'smiths, now Via Quarda superiore', 'D'),
 ('Contrada della Quarda inferiore', [S(4, 0, 7), S(5)], 'fabbri e cantieri, oggi via Quarda inferiore', 'smiths and shipyards, now Via Quarda inferiore', 'D'),
 ('Drapperia inferiore', [S(4, 6)], 'berrettai', 'cap makers', 'P'),
 ('Strada dei Formaggiai', [S(6)], 'scomparsa', 'vanished', 'P'),
 ('Contrada dei Macelli', [S(7)], 'macello, guantai e osteria, scomparsa', 'slaughterhouse, glovers and inn, vanished', 'D'),
 ('Archivolto dei Berrettai', [S(9)], 'esiste ancora', 'still standing', 'P'),
 ('Vico delle Ortolane', [S(10)], 'qui vendevano le ortolane', 'where market-garden women sold their produce', 'P'),
 ('Coceria', [S(12)], 'la strada delle Erbe, scomparsa', 'the street of the Erbe, vanished', 'P'),
 ('Strada di piazza dei Pesci', [S(13)], 'scomparsa', 'vanished', 'P'),
 ("Contrada dell'Untoria", [S(20)], 'conciatori, oggi via Untoria', 'tanners, now Via Untoria', 'D'),
 ('Contrada della Scarzeria', [S(21, 0, 6)], 'cardatori di lana', 'wool carders', 'D'),
 ('Contrada dei Cerisola', [S(21, 5, 9)], 'oggi via dei Vacciuoli', 'now Via dei Vacciuoli', 'D'),
 ('Vico di Torre', [S(21, 8)], 'oggi via dei Forni', 'now Via dei Forni', 'P'),
 ('Contrada di San Giuliano', [S(22, 0, 5)], 'lanaioli, oggi via dei Cassari', 'wool workers, now Via dei Cassari', 'D'),
 ('Archivolto del Brandale', [S(22, 4)], 'oggi archivolto Guglielmo Savonese', 'now Archivolto Guglielmo Savonese', 'P'),
 ('Vico della Cera', [S(25)], 'cerai, oggi vico dei Cera', 'wax chandlers, now Vico dei Cera', 'P'),
 ('Vico di casa Della Chiesa', [S(27)], 'oggi vico dei Gallico', 'now Vico dei Gallico', 'P'),
 ('Vico dei Sansoni', [S(37)], 'oggi via dei Sansoni', 'now Via dei Sansoni', 'P'),
 ("Contrada della Madonna dell'Olmo", [S(38)], "oggi via Nostra Signora dell'Olmo", "now Via Nostra Signora dell'Olmo", 'D'),
 ('Strada nuova da San Domenico al Castello', [S(39)], 'aperta nel 1519', 'opened in 1519', 'D'),
 ('Vico di San Domenico', [S(42)], 'oggi via San Domenico il Vecchio', 'now Via San Domenico il Vecchio', 'P'),
 ('Strada degli oratori', [S(45)], 'dieci confraternite', 'ten confraternities', 'P'),
 ('Vico del Molino', [S(46)], 'oggi via Paleocapa', 'now Via Paleocapa', 'P'),
 ("Vico Sant'Antonio", [S(49)], 'oggi via Schienacoste', 'now Via Schienacoste', 'P'),
 ('Vico della Matrucca', [S(51)], 'oggi vico dei Pico', 'now Vico dei Pico', 'P'),
 ('Carrubeo degli Ebrei', [S(53)], 'lanieri, oggi vico dei Crema', 'wool merchants, now Vico dei Crema', 'P'),
 ('Vico degli Amandola', [S(54)], 'oggi vico dei Mandorla', 'now Vico dei Mandorla', 'P'),
 ('Vico della Maestaretta', [S(55)], 'oggi vico del Marmo', 'now Vico del Marmo', 'D'),
 ('Contrada dei Fraticelli', [S(56)], 'il Monte di Pietà, oggi via Aonzo', 'the Monte di Pietà, now Via Aonzo', 'D'),
 ("Contrada di Sant'Andrea", [S(57)], 'pescatori', 'fishermen', 'P'),
 ('Carrubeo della Maddalena', [S(60)], 'banchi sporgenti, oggi via dei Sacco', 'jutting stalls, now Via dei Sacco', 'D'),
 ('Carrubeo delle Ancore', [S(62)], 'fabbri di ancore, oggi via delle Ancore', 'anchor smiths, now Via delle Ancore', 'D'),
]
LARGHI = [(0, 'Piazza del Duomo', 'il sagrato della cattedrale perduta', 'before the lost cathedral'), (1, 'Piazza del Brandale', 'o di San Pietro', 'or of San Pietro'), (2, 'Piazza della Maddalena', 'la prima piazza, con le due logge', 'the first square, with its two loggias'),
 (3, 'Piazza dei Pesci', 'pescatori e bottai', 'fishermen and coopers'), (6, 'Piazza Colombo', 'dogana e canapa', 'customs house and hemp'), (7, 'Piazza delle Erbe', 'ortaggi, pane e grano', 'vegetables, bread and grain')]
g = lambda l: [round(float(v), 1) for p in l for v in M(p)]
if __name__ == '__main__':
    from maglia import TMP; from dati import TORRI; json.dump([[*map(float, M((t[0], t[1]))), t[3], t[4]] for t in TORRI], open(os.path.join(TMP, 'torri.json'), 'w'))      # serve a covoni.mjs
    from dati import STRADE as SV; json.dump([[w, [list(map(float, M(p))) for p in l]] for w, l in SV if w and len(l) > 1], open(os.path.join(TMP, 'assi.json'), 'w'))      # assi delle vie: un covone non le deve chiudere
    d = dict(vie=[dict(n=n, it=a, en=b, g=q, l=STRADE[next(i for i, r in enumerate(STRADE) if all(p in r[1] for p in t[0]))][0], p=[g(l) for l in t]) for n, t, a, b, q in VIE], piazze=[dict(n=n, it=a, en=b, g='D', p=g(PIAZZE[i])) for i, n, a, b in LARGHI])
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'data', 'vie.json'); json.dump(d, open(f, 'w'), ensure_ascii=False, separators=(',', ':')); print('vie', len(d['vie']), 'piazze', len(d['piazze']), os.path.getsize(f))
