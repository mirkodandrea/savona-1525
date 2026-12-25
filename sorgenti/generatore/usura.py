"""usura.png: quanto e' rovinato l'intonaco di ogni casa (0 curato, 128 medio, 255 in rovina), un valore solo per casa.
Dipende dal quartiere: case curate dove i documenti mettono nobili, drappieri e uffici del Comune; trascurate verso le mura, sui vicoli stretti e nei borghi. I quartieri ricchi vengono dalle carte (ricerca/confronto.md), il grado di ogni casa e' un'ipotesi: una bottega ricca puo' stare accanto a una casa misera."""
import json, os, math, random, numpy as np, cv2
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from dati import *
from maglia import TMP
QUI = os.path.dirname(os.path.abspath(__file__)); X0, Z0, W, H = -400, -1200, 1020, 1300      # la stessa griglia di passo.bin (impacchetta.py), un metro per punto

def main():
    case = json.load(open(os.path.join(TMP, 'case.json')))['case']; vie = json.load(open(os.path.join(QUI, '..', 'web', 'data', 'vie.json')))
    RICCHE = ('Fossavaria', 'Nattoni', 'Pellicceria', 'Quarda superiore', 'Drapperia', 'Sansoni', 'Della Chiesa', 'Chiappinata')      # palazzi Della Rovere, Pavese e Sansoni, drappieri, orefici, torri nobiliari
    linee = lambda v: [LineString(np.array(q).reshape(-1, 2)) for q in v['p'] if len(q) >= 4]
    ricche = [l for v in vie['vie'] if any(n in v['n'] for n in RICCHE) for l in linee(v)]; from citta import cinta; dentro = cinta(); mu = dentro.exterior
    R_ = unary_union(ricche); P = unary_union([Polygon(M(PIAZZE[i])) for i in (1, 2, 6, 7)])
    im = np.full((H, W), 128, np.uint8); val = []
    for p in case:
        g = Polygon(p); c = g.centroid; r = random.Random(int(abs(p[0][0])*1000)*17+int(abs(p[0][1])*1000)*3)
        ric = math.exp(-(max(0, min(g.distance(R_), 99)-3)/13)**2); ric = max(ric, math.exp(-(g.distance(P)/16)**2)*.95)
        pov = math.exp(-(g.distance(mu)/26)**2)*.8; fuori = not dentro.contains(c); pov = max(pov, .75 if fuori else 0)
        t = .52-.40*ric+.30*pov*(1-ric)+r.gauss(0, .13)
        if r.random() < .06: t += r.choice([-.30, .30])      # l'eccezione: il palazzo appena rifatto, la casa abbandonata
        t = min(.97, max(.03, t)); val.append((t, ric, pov))
        cv2.fillPoly(im, [np.round((np.array(p)-[X0+.5, Z0+.5])*8).astype(np.int32)], int(t*255), cv2.LINE_8, 3)
    import chiese_minori as cm      # chiese e convento si tengono meglio delle case intorno
    for i, p in enumerate(cm.impronte()): cv2.fillPoly(im, [np.round((np.array(p.exterior.coords)-[X0+.5, Z0+.5])*8).astype(np.int32)], 62 if i < 6 else 78 if i == 6 else 96 if i < 9 else 140, cv2.LINE_8, 3)
    # un pixel di bordo: il muro sta sul filo della pianta
    k = np.ones((3, 3), np.uint8); vuoto = im == 128; alto = cv2.dilate(np.where(vuoto, 0, im).astype(np.uint8), k); im = np.where(vuoto & (alto > 0), alto, im).astype(np.uint8)
    cv2.imwrite(os.path.join(QUI, '..', 'web', 'data', 'usura.png'), im, [cv2.IMWRITE_PNG_COMPRESSION, 9]); v = np.array(val)
    print('usura case', len(v), 'ricche', len(ricche), 'curate', int((v[:, 0] < .3).sum()), 'medie', int(((v[:, 0] >= .3) & (v[:, 0] < .65)).sum()), 'rovinate', int((v[:, 0] >= .65).sum()))
if __name__ == '__main__': main()
