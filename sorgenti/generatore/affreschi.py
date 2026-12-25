"""Atlanti dipinti e scolpiti (tutti ipotetici: nessuna decorazione interna della cattedrale e' documentata)."""
import os, sys, json
from concurrent.futures import ProcessPoolExecutor
from pittura import *
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'tex')
VEC = (.80, .78, .74); BIO = (.66, .46, .20); CAS = (.30, .18, .10); RAM = (.48, .24, .10)
def vv(k, **o):
    b = {'vecchio': dict(barba=VEC, capelli=VEC, copri='calvo', eta=1), 'vec2': dict(barba=VEC, capelli=VEC, eta=1), 'uomo': dict(barba='corta', capelli=CAS), 'giovane': dict(capelli=BIO, lunghi=True), 'giov2': dict(capelli=CAS), 'maria': dict(donna=True, copri='velo', col=AZZ, capelli=BIO), 'donna': dict(donna=True, copri='velo', col=BIA), 'santa': dict(donna=True, capelli=BIO, copri='corona'), 'angelo': dict(donna=True, capelli=BIO), 'vescovo': dict(copri='mitra', barba=VEC, capelli=VEC, eta=1), 'frate': dict(capelli=CAS, copri='calvo'), 'cristo': dict(barba='corta', capelli=RAM, lunghi=True, croce=True), 're': dict(barba=VEC, capelli=VEC, copri='corona', eta=1), 'ricco': dict(capelli=CAS, copri='berretto', col=ROS, nimb=False), 'popolo': dict(capelli=CAS, copri='cuffia', nimb=False), 'soldato': dict(capelli=CAS, copri='berretto', col=GRI, nimb=False, barba='corta')}[k]; b = dict(b); b.update(o); return b
GIU = lambda y, x=0: [(x-.02, y, 'giunta', -1.35), (x+.02, y, 'giunta', -1.75)]
def F_(T, x, y, h, k, v=ROS, m=AZZ, **o): vk = o.pop('vk', {}); return figura(T, x, y, h, v, m, viso=vv(k, **vk), **o)

# ----------------------------------------------------------------- scene della navata (1024x640)
def scena(i):
    W, H = 1024, 640; T = Tela(W, H, seme=100+i); f = lambda x, k, *a, y=600, h=440, **o: F_(T, x, y, h, k, *a, **o)
    def casa(orizz=.55): cielo_(T, orizz); pavimento(T, orizz+.1)
    def campo(orizz=.6): cielo_(T, orizz); colli(T, orizz)
    ang = lambda x, y, h, d=0, v=BIA, m=ROS, **o: F_(T, x, y, h, 'angelo', v, m, d=d, ali_=True, **o)
    if i == 0:   # Nascita della Vergine
        casa(); edificio(T, 40, 480, 860, 400, (.74, .58, .48), 3, None, .08); T.forma([[330, 380], [780, 350], [800, 470], [340, 510]], ROS, pieghe=cadute(12, 9, 3, 350, 510)); F_(T, 470, 470, 380, 'donna', BIA, VER, posa='seduto', seme=3); f(180, 'donna', VER, OCR, d=1, seme=1); f(880, 'giov2', ROA, VIO, d=-1, seme=2, vk=dict(donna=True, nimb=False)); F_(T, 650, 625, 380, 'donna', GIA, AZZ, posa='ginocchio', d=-1, vk=dict(nimb=False)); bimbo(T, 545, 575, 120)
    elif i == 1:   # Presentazione di Maria
        casa(); edificio(T, 560, 500, 380, 420, (.86, .78, .64), 2, TER); [T.forma([[420+s*45, 600-s*32], [980, 600-s*32], [980, 632-s*32], [420+s*45, 632-s*32]], (.84, .78, .68), contorno=.6) for s in range(5)]; F_(T, 560, 540, 260, 'maria', ROS, AZZ, d=1, mani=GIU(.62, .06)); F_(T, 800, 470, 390, 'vescovo', BIA, ROS, d=-1, seme=2); f(110, 'vec2', OCR, VER, d=1, seme=4); f(260, 'donna', ROA, VIO, d=1, seme=5)
    elif i == 2:   # Sposalizio
        casa(); edificio(T, 330, 440, 360, 260, (.88, .80, .66), 3, (.36, .44, .52)); f(510, 'vescovo', BIA, OCR, seme=3); f(350, 'maria', ROS, AZZ, d=1, mani=[(.05, .62, 'aperta', None), (.17, .64, 'aperta', None)]); f(675, 'vec2', AZZ, OCR, d=-1, attr='giglio', seme=2); f(210, 'donna', VER, ROA, d=1, seme=8, vk=dict(nimb=False)); f(80, 'donna', GIA, VIO, d=1, seme=9, vk=dict(nimb=False)); f(820, 'popolo', ROS, VER, d=-1, seme=11); f(945, 'ricco', OCR, NER, d=-1, seme=12)
    elif i == 3:   # Annunciazione
        casa(); edificio(T, 520, 540, 420, 470, (.84, .70, .58), 1, None, .1); ang(270, 620, 520, 1, BIA, ROS, posa='ginocchio', attr='giglio', mani=[(.13, .52, 'benedice', -.6), (.16, .36, 'pugno', None)]); f(735, 'maria', ROS, AZZ, d=-1, h=470, mani=[(-.03, .68, 'aperta', None), (.06, .64, 'aperta', None)]); [T.linea([[250, 40], [670+j*8, 190+j*6]], 2, ORO, .8) for j in range(-3, 4)]; T.piatto(nastro([[430, 105], [470, 122], [500, 130]], [5, 13, 5]), BIA); T.piatto(nastro([[445, 80], [468, 118]], [4, 10]), BIA)
    elif i == 4:   # Visitazione
        campo(); edificio(T, 620, 470, 260, 330, (.86, .72, .60), 1, TER); f(430, 'maria', ROS, AZZ, d=1, mani=[(.06, .70, 'aperta', None), (.20, .72, 'aperta', None)]); f(580, 'donna', OCR, VER, d=-1, mani=[(.06, .64, 'aperta', None), (.20, .66, 'aperta', None)]); f(220, 'donna', ROA, GIA, d=1, seme=6, vk=dict(nimb=False)); f(850, 'vecchio', AZZ, ROS, d=-1, seme=7)
    elif i == 5:   # Nativita'
        campo(); [T.linea([[x, 520], [x, 190]], 16, TER) for x in (330, 760)]; T.forma([[270, 200], [540, 70], [820, 200], [780, 215], [540, 108], [310, 215]], (.62, .48, .24)); T.forma(spl([[470, 600], [500, 545], [620, 545], [650, 600], [560, 618]]), GIA, pieghe=raggi(560, 540, 14, 6, 2)); T.forma(nastro([[510, 570], [560, 566], [610, 572]], [20, 22, 13]), BIA); testa(T, 500, 560, 26, croce=True, capelli=BIO, incl=-1.1); f(400, 'maria', ROS, AZZ, posa='ginocchio', d=1, mani=GIU(.44, .16)); F_(T, 760, 600, 440, 'vecchio', VER, OCR, posa='seduto', d=-1); f(170, 'popolo', BIA, TER, posa='ginocchio', d=1, seme=3); ang(520, 260, 210, 0, ROA, GIA); f(930, 'popolo', GRI, VER, d=-1, seme=5, h=400)
    elif i == 6:   # Magi
        campo(); [T.linea([[790+60*math.cos(a)*s, 90+60*math.sin(a)*s] for s in (.2, 1)], 4, ORO) for a in np.arange(12)*math.pi/6]; edificio(T, 740, 500, 220, 330, (.70, .54, .38), 1, (.56, .42, .2)); F_(T, 770, 600, 450, 'maria', ROS, AZZ, posa='seduto', d=-1); bimbo(T, 745, 425, 125, -1); f(560, 're', OCR, ROS, posa='ginocchio', d=1, attr='dono', mani=[(.14, .40, 'aperta', None), (.18, .43, 'aperta', None)], vk=dict(nimb=False)); f(360, 're', VER, OCR, d=1, attr='dono', seme=4, vk=dict(barba='corta', capelli=CAS, nimb=False, eta=0)); f(210, 're', ROS, VIO, d=1, attr='dono', seme=5, vk=dict(barba=None, capelli=NER, nimb=False, eta=0, pelle=(.42, .28, .20))); f(75, 'popolo', AZZ, GIA, d=1, seme=9); f(930, 'vecchio', AZZ, OCR, d=-1, seme=2)
    elif i == 7:   # Presentazione al tempio
        casa(); edificio(T, 300, 480, 420, 420, (.80, .74, .66), 1, (.34, .42, .5), .12); T.forma([[430, 600], [430, 470], [600, 470], [600, 600]], BIA, pieghe=cadute(8, 6, 2, 470, 600)); T.piatto([[425, 470], [605, 470], [605, 480], [425, 480]], ORO); f(350, 'maria', ROS, AZZ, d=1, mani=[(.10, .66, 'aperta', None), (.19, .62, 'aperta', None)]); f(690, 'vecchio', BIA, ROS, d=-1, mani=[(.10, .66, 'aperta', None), (.19, .62, 'aperta', None)]); bimbo(T, 515, 465, 120); f(170, 'vec2', OCR, VER, d=1, seme=3); f(870, 'donna', VIO, GIA, d=-1, seme=5)
    elif i == 8:   # Disputa
        casa(); edificio(T, 380, 460, 260, 400, (.84, .72, .60), 1, None, .1); F_(T, 510, 500, 370, 'giovane', ROS, AZZ, posa='seduto', vk=dict(croce=True), mani=[(-.16, .62, 'benedice', -1.7), (.10, .45, 'aperta', None)]); [F_(T, x, 620, 430, k, a, b, posa='seduto', d=d, seme=s, attr=at, vk=dict(nimb=False)) for x, k, a, b, d, s, at in ((130, 'vec2', OCR, VER, 1, 1, 'libro'), (300, 'ricco', VIO, ROA, 1, 2, None), (720, 'vecchio', ROS, OCR, -1, 3, 'libro'), (895, 'popolo', VER, BIA, -1, 4, None))]
    elif i == 9:   # Battesimo
        campo(.55); T.piatto(spl([[330, 640], [420, 520], [470, 400], [560, 400], [620, 520], [720, 640]]), (.40, .56, .62)); [T.linea(spl([[360+j*12, 625-j*24], [510, 615-j*24], [690-j*12, 625-j*24]], 6, False), 2, (.80, .86, .84), .7) for j in range(7)]; nudo(T, 520, 600, 440, 'giunte'); f(330, 'uomo', (.56, .42, .26), ROS, d=1, mani=[(.08, .62, 'aperta', None), (.27, .97, 'aperta', None)]); T.forma(T.ell(480, 172, 26, 9), ORO, oro=1); ang(750, 610, 420, -1, BIA, VER, seme=2); ang(900, 600, 420, -1, ROA, AZZ, seme=3); T.piatto(nastro([[500, 60], [520, 85], [522, 110]], [4, 13, 4]), BIA)
    elif i in (10, 11):   # Cana / Ultima Cena
        casa(.4); T.piatto([[0, 60], [W, 60], [W, 330], [0, 330]], (.60, .46, .40)); [T.piatto([[x, 330], [x, 160], [x+70, 160], [x+70, 330]], (.34, .44, .56)) for x in (70, 260, 440, 620, 800)]; [T.linea([[x, 335], [x, 60]], 16, (.82, .74, .62)) for x in (20, 210, 400, 575, 760, 950)]
        n = 9 if i == 11 else 7; cc = [ROS, VER, OCR, VIO, ROA, TER, CEL, GIA, AZZ]
        for j in list(range(n)): 
            x = 512+(j-(n-1)/2)*(900/n); cr = j == n//2; F_(T, x, 690, 440, 'cristo' if cr else ['vec2', 'uomo', 'giov2', 'vecchio'][j % 4] if i == 11 else ['donna', 'ricco', 'uomo', 'maria'][j % 4], ROS if cr else cc[j], AZZ if cr else cc[(j+4) % 9], posa='seduto', d=0 if cr else (1 if j < n//2 else -1), seme=j, mani=[(-.12, .43, 'benedice' if cr else 'aperta', None), (.10, .42, 'aperta', None)])
        T.forma([[20, 505], [1004, 505], [1015, 620], [8, 620]], BIA, pieghe=cadute(26, 6, 3, 500, 620)); T.piatto([[20, 492], [1004, 492], [1008, 520], [16, 520]], (.95, .92, .84)); [T.forma(T.ell(80+j*78, 505, 24, 7), (OCR if j % 2 else (.7, .5, .3)), contorno=.7) for j in range(12)]
        for j in range(6): attributo(T, 'calice', 118+j*156, 506, 330, 1, 0)
        if i == 10: [T.forma(spl([[x-26, 632], [x-34, 590], [x-14, 560], [x+14, 560], [x+34, 590], [x+26, 632]]), TER) for x in (220, 330, 440, 700)]
    elif i == 12:   # Orto
        campo(); T.forma(spl([[520, 470], [600, 330], [760, 280], [900, 340], [980, 500], [900, 640], [560, 640]]), (.62, .54, .42), pieghe=raggi(760, 280, 9, 16, 3)); F_(T, 610, 560, 450, 'cristo', ROS, AZZ, posa='ginocchio', d=1, mani=GIU(.46, .17)); ang(860, 220, 230, -1, BIA, GIA, attr='calice'); F_(T, 180, 625, 400, 'vecchio', AZZ, OCR, posa='seduto', d=1, vk=dict(incl=.5)); F_(T, 330, 630, 380, 'giovane', ROS, VER, posa='seduto', d=-1, vk=dict(incl=-.5)); F_(T, 60, 620, 390, 'uomo', VER, ROA, posa='seduto', d=1, vk=dict(incl=.4))
    elif i == 13:   # Crocifissione
        campo(.66); T.forma([[498, 610], [498, 40], [526, 40], [526, 610]], TER); T.forma([[290, 108], [290, 132], [734, 132], [734, 108]], TER); T.piatto([[480, 45], [544, 45], [544, 72], [480, 72]], BIA); scritta(T, 'INRI', 512, 58, 20); nudo(T, 512, 520, 450, 'croce'); f(260, 'maria', ROS, AZZ, d=1, mani=GIU(.66, .03)); f(770, 'giovane', VER, ROS, d=-1, mani=GIU(.66, .03), seme=2); f(620, 'santa', ROS, ROS, posa='ginocchio', d=-1, mani=GIU(.46, .16), vk=dict(copri=None, lunghi=True)); f(120, 'donna', VIO, OCR, d=1, seme=3); f(920, 'soldato', GRI, ROS, d=-1, attr='croce', seme=4)
    elif i == 14:   # Resurrezione
        campo(); T.forma([[330, 600], [330, 430], [700, 430], [700, 600]], (.86, .80, .72)); T.piatto([[318, 430], [712, 430], [700, 408], [332, 408]], (.95, .90, .82)); [T.piatto([[x, 575], [x, 455], [x+100, 455], [x+100, 575]], c) for x, c in ((350, ROS), (465, VER), (580, ROS))]; T.disco(515, 215, 200, ORO, .5, 230, 14); nudo(T, 515, 420, 390, 'alto', perizoma=BIA); T.linea([[640, 420], [640, 40]], 7, TER); T.forma(spl([[643, 50], [760, 40], [800, 80], [740, 110], [643, 110]]), BIA); T.linea([[643, 80], [780, 75]], 11, ROS); T.linea([[690, 48], [690, 110]], 11, ROS); [F_(T, x, 632, 400, 'soldato', a, b, posa='seduto', d=d, seme=s, vk=dict(incl=.45*d)) for x, a, b, d, s in ((190, OCR, ROS, 1, 1), (840, VER, GRI, -1, 2), (940, ROS, OCR, -1, 4))]
    else:   # Pentecoste
        casa(.4); edificio(T, 60, 470, 860, 400, (.72, .60, .52), 3, None, .06); cc = [VER, OCR, ROS, VIO, ROA, GIA, CEL, TER]
        for j in range(8): x = 95+j*119; F_(T, x, 520 if j % 2 else 560, 410, ['vec2', 'uomo', 'giov2', 'vecchio'][j % 4], cc[j], cc[(j+3) % 8], d=1 if j < 4 else -1, seme=j)
        F_(T, 512, 625, 460, 'maria', ROS, AZZ, posa='seduto', mani=GIU(.52)); [T.linea([[512, 50], [95+j*119, 135]], 2, ORO, .8) for j in range(8)]; T.piatto(nastro([[512, 30], [512, 52], [512, 74]], [5, 16, 5]), BIA)
    b = 26; o = Tela(W, H, (.60, .20, .14)); im = affresco(T.im, i, .42); 
    for k, c in ((0, (.55, .17, .12)), (8, (.86, .80, .66)), (12, (.20, .28, .24)), (22, (.86, .80, .66))): im[k:H-k, k:W-k][[*range(3), *range(-3, 0)] if 0 else slice(None)] if 0 else None
    fr = np.zeros((H, W), np.float32); Y, X = np.mgrid[0:H, 0:W]; d = np.minimum.reduce([X, Y, W-1-X, H-1-Y]); C = np.select([(d < 4), (d < 7), (d < 20), (d < 24)], [np.float32(0), 1, 2, 3], 4); pal = np.array([[.50, .15, .11], [.88, .82, .68], [.22, .32, .30], [.88, .82, .68]], np.float32); m = C < 4; im[m] = (pal[C[m].astype(int)]*(1+.07*rum(H, W, 9, 2))[m][:, None]); t = (((X+Y) % 36) < 10) & (d >= 9) & (d < 18); im[t] = [.80, .62, .30]
    return im, None

SANTI = [('vecchio', AZZ, OCR, 'chiavi'), ('uomo', VER, ROS, 'spada'), ('vescovo', BIA, ROS, 'pastorale'), ('santa', ROS, VER, 'ruota'), ('giovane', VER, ROS, 'calice'), ('frate', (.42, .32, .24), (.36, .27, .20), 'croce'), ('santa', OCR, AZZ, 'torre'), ('uomo', (.56, .42, .26), ROS, 'cartiglio'), ('vec2', ROS, AZZ, 'libro'), ('santa', BIA, VER, 'palma'), ('vescovo', ROA, VER, 'pastorale'), ('giov2', OCR, ROS, 'freccia'), ('frate', BIA, NER, 'libro'), ('donna', VIO, OCR, 'libro'), ('vecchio', VER, ROA, 'croce'), ('uomo', ROS, AZZ, 'libro')]
def figmani(a): return [(-.10, .73, 'benedice', -1.5), (.17, .62, 'pugno', None)] if a in ('pastorale', 'croce') else [(-.06, .68, 'aperta', None), (.09, .62, 'pugno', None)]
def patina(T, i):
    im = T.im*(1+.05*rum(T.h, T.w, 5, i)+.06*rum(T.h, T.w, 90, i+3))[..., None]; g = im.mean(-1, keepdims=True); m = np.where(T.oro > .5, 1, .78)[..., None]; return np.clip((g+(im-g)*m)*np.array([1.0, .975, .90]), 0, 1)
def santo(i, w=480, h=1080):
    k, a, b, at = SANTI[i % 16]; T = Tela(w, h, seme=200+i); nicchia(T, [(.82, .68, .52), (.74, .62, .54), (.70, .70, .60), (.84, .74, .58)][i % 4], [(.18, .25, .46), (.46, .14, .12), (.16, .30, .24)][i % 3], i % 2 == 1); figura(T, w/2, h*.905, h*.735, a, b, viso=vv(k), attr=at, mani=figmani(at), seme=i); im = affresco(T.im, 40+i, .5); return im[:, ::-1].copy() if i % 3 == 1 else im, None
def apostolo(i, w=400, h=900):
    k, a, b, at = SANTI[(i*5+3) % 16]; k = {'santa': 'uomo', 'donna': 'vec2', 'vescovo': 'vec2', 'frate': 'vecchio'}.get(k, k); T = Tela(w, h, seme=300+i); oro_(T, w/9); T.piatto([[0, h*.9], [w, h*.9], [w, h], [0, h]], VER); figura(T, w/2, h*.955, h*.86, STOFFE[(i*3) % 10], STOFFE[(i*7+2) % 10], viso=vv(k), attr=at if at not in ('pastorale', 'ruota', 'torre') else 'libro', mani=figmani('libro'), seme=i+30, d=0); return patina(T, 3), T.oro
def tavola(i, w=400, h=900):
    """scomparto di polittico su fondo oro"""
    k, a, b, at = SANTI[i % 16]; T = Tela(w, h, seme=400+i); oro_(T, w/10); T.piatto([[0, h*.86], [w, h*.86], [w, h], [0, h]], [(.62, .22, .18), (.30, .42, .36), (.75, .66, .52)][i % 3]); figura(T, w/2, h*.94, h*.80, a, b, viso=vv(k), attr=at, mani=figmani(at), seme=i+60); return patina(T, i), T.oro
def madonna(i, w=560, h=1000):
    T = Tela(w, h, seme=500+i); oro_(T, w/12); c = [(.80, .74, .66), (.72, .62, .56), (.84, .78, .64)][i % 3]; T.forma([[w*.16, h*.95], [w*.16, h*.30], [w*.26, h*.16], [w*.5, h*.08], [w*.74, h*.16], [w*.84, h*.30], [w*.84, h*.95]], c, R=30); r = Tela(w, h); damasco(r, [(.50, .10, .10), (.12, .26, .20), (.14, .18, .40)][i % 3], ORO, w/7); P = [[w*.23, h*.95], [w*.23, h*.32], [w*.5, h*.17], [w*.77, h*.32], [w*.77, h*.95]]; q, k = T.maschera(P); T.im[q] = T.im[q]*(1-k[..., None])+r.im[q]*k[..., None]; T.oro[q] *= 1-k
    T.forma([[w*.06, h], [w*.10, h*.93], [w*.90, h*.93], [w*.94, h]], c); H = h*1.02; F_(T, w/2, h*.95, H, 'maria', ROS, AZZ, posa='seduto', mani=[(-.13, .42, 'aperta', None), (.10, .44, 'aperta', None)], seme=i, vk=dict(volto=.3, incl=.12)); bimbo(T, w*.66, h*.95-H*.30, H*.24); return patina(T, i), T.oro
def profeta(i, w=512):
    T = Tela(w, w, (.72, .60, .48), seme=600+i); racemi_(T, (.20, .27, .40), (.80, .70, .52)); r = w*.36; T.piatto(T.ell(w/2, w/2, r*1.16, r*1.16), (.86, .74, .52)); T.piatto(T.ell(w/2, w/2, r*1.10, r*1.10), (.50, .16, .12)); T.piatto(T.ell(w/2, w/2, r, r), [(.16, .24, .44), (.18, .32, .26)][i % 2]); c = Tela(w, w); c.im[:] = T.im; k, *_ = SANTI[(i*3) % 16]; figura(c, w/2, w*.38+w*1.02, w*1.1, STOFFE[i % 10], STOFFE[(i*3+4) % 10], viso=vv(['vec2', 'vecchio', 're', 'uomo'][i % 4], nimb=False), attr='cartiglio', mani=[(-.07, .72, 'aperta', None), (.10, .69, 'pugno', None)], seme=i, d=(-1, 1)[i % 2]); q, k = T.maschera(T.ell(w/2, w/2, r, r)); T.im[q] = T.im[q]*(1-k[..., None])+c.im[q]*k[..., None]; return affresco(T.im, 60+i, .5), None
def racemi_(T, fondo, col, p=None):
    """girali d'acanto simmetrici"""
    w, h = T.w, T.h; T.im[:] = fondo; p = p or min(w, h)/2
    for gx in np.arange(0, w+p, p):
        for gy in np.arange(0, h+p, p):
            s = 1 if (round(gx/p)+round(gy/p)) % 2 else -1; t = np.linspace(0, 4.4*math.pi/2*1.15, 40); r = p*.44*(1-t/t[-1]*.86); L = np.stack([gx+s*r*np.cos(t), gy+r*np.sin(t)], 1); T.linea(L, max(2, p*.045), np.array(col)*.75); T.linea(L-[1, 1], max(1, p*.02), np.array(col)*1.12)
            for j in range(3, 38, 5):
                d = L[j+1]-L[j-1]; d /= np.hypot(*d)+1e-6; n = np.array([-d[1], d[0]])*(1 if j % 2 else -1); a = L[j]; T.forma(spl([a, a+(d*.10+n*.07)*p, a+(d*.20+n*.17)*p, a+(d*.05+n*.19)*p, a+(-d*.03+n*.10)*p], 6), col, contorno=.5)
            T.forma(T.ell(*L[-1], p*.07, p*.07), np.array(col)*[1.05, .75, .55], contorno=.5)
def racemi(w=1024, h=1024, f=(.78, .70, .56), c=(.40, .46, .34), us=.5): T = Tela(w, h); racemi_(T, f, c, 256); return affresco(T.im, 71, us), None
def fregio(w=1024, h=192, k=0):
    T = Tela(w, h, (.16, .24, .36) if k == 0 else (.50, .15, .12)); racemi_(T, T.im[0, 0].copy(), (.86, .74, .50), h*.86); 
    for y0, y1, c in ((0, .05, (.88, .82, .68)), (.05, .12, (.55, .17, .12)), (.12, .15, (.88, .82, .68)), (.85, .88, (.88, .82, .68)), (.88, .95, (.55, .17, .12)), (.95, 1, (.88, .82, .68))): T.piatto([[0, h*y0], [w, h*y0], [w, h*y1], [0, h*y1]], c)
    return affresco(T.im, 72+k, .4), None
def velario(w=1024, h=768):
    T = Tela(w, h, (.70, .58, .46)); n = 4
    for i in range(n):
        a, b = w*i/n, w*(i+1)/n; t = np.linspace(0, 1, 16); top = np.stack([a+(b-a)*t, h*.10+h*.13*np.sin(math.pi*t)], 1); P = np.vstack([top, [[b, h*.93], [a, h*.93]]]); f = raggi(a, h*.08, 9, 11, i, .35, 30); g = raggi(b, h*.08, 9, 11, i+7, .35, 30); T.forma(P, BIA, R=60, pieghe=lambda X, Y, k, f=f, g=g, m=(a+b)/2: np.where(X < m, f(X, Y, k), g(X, Y, k)), contorno=.5)
        for y in (.80, .86): T.linea([[a+4, h*y], [b-4, h*y]], h*.018, (.55, .17, .12)); 
        for j in range(8): x = a+(b-a)*(j+.5)/8; T.piatto([[x-9, h*.83], [x, h*.815], [x+9, h*.83], [x, h*.845]], AZZ)
        for j in range(3): x = a+(b-a)*(j+.5)/3; T.linea([[x-14, h*.5], [x+14, h*.5]], 7, (.62, .42, .20)); T.linea([[x, h*.5-14], [x, h*.5+14]], 7, (.62, .42, .20))
        T.forma(T.ell(a if i else 2, h*.08, 13, 13), ORO)
    T.piatto([[0, 0], [w, 0], [w, h*.045], [0, h*.045]], (.55, .17, .12)); T.piatto([[0, h*.045], [w, h*.045], [w, h*.06], [0, h*.06]], (.88, .82, .68)); return affresco(T.im, 77, .6), None
def marmi(w=1024, h=512):
    T = Tela(w, h, (.84, .78, .68)); cc = [(.52, .22, .18), (.24, .36, .30), (.70, .54, .34), (.34, .34, .42)]
    for i in range(4):
        x0, x1 = w*i/4+18, w*(i+1)/4-18; r = rum(h, w, 60, 80+i, 5); v = np.clip(1-np.abs(r)*9, 0, 1); C = np.array(cc[i])*(1+.35*r)[..., None]; C = C+(np.array([.92, .88, .80])-C)*(v*.55)[..., None]; q, k = T.maschera([[x0, 40], [x1, 40], [x1, h-40], [x0, h-40]]); T.im[q] = T.im[q]*(1-k[..., None])+C[q]*k[..., None]; T.linea([[x0, 40], [x1, 40], [x1, h-40], [x0, h-40], [x0, 40]], 6, (.45, .36, .28)); T.disco((x0+x1)/2, h/2, 62, (.88, .82, .70)); T.disco((x0+x1)/2, h/2, 52, cc[(i+1) % 4])
    return affresco(T.im, 78, .3), None
def stelle(w=1024, h=1024):
    T = Tela(w, h, (.10, .20, .44)); T.im *= (1+.16*rum(h, w, 90, 5, 4))[..., None]
    for i in range(12):
        for j in range(12):
            x, y = (i+.5+.5*(j % 2))*w/12 % w, (j+.5)*h/12
            P = []; [P.append([x+math.cos(a*math.pi/8-math.pi/2)*(19 if a % 2 == 0 else 7), y+math.sin(a*math.pi/8-math.pi/2)*(19 if a % 2 == 0 else 7)]) for a in range(16)]; T.piatto(P, ORO); q, k = T.maschera(P); T.oro[q] = np.maximum(T.oro[q], k)
    return affresco(T.im, 79, .25, T.oro), T.oro
def conca(w=2048, h=1024):
    """catino: x = azimut, y = elevazione (0 = sommita')"""
    T = Tela(w, h, seme=9); oro_(T, 40); T.im *= (1+.12*(((np.mgrid[0:h, 0:w][0]//5+np.mgrid[0:h, 0:w][1]//5) % 2)-.5))[..., None]; Y = np.linspace(0, 1, h)
    for k in range(24): a, b = w*k/24, w*(k+1)/24; T.piatto([[a, 0], [b, 0], [(a+b)/2+20, h*.13], [(a+b)/2-20, h*.13]], (AZZ, BIA)[k % 2], .9); T.oro[:int(h*.13)] = 0
    T.piatto([[0, h*.13], [w, h*.13], [w, h*.15], [0, h*.15]], ROS); T.piatto([[0, h*.90], [w, h*.90], [w, h], [0, h]], (.24, .40, .22)); T.oro[int(h*.9):] = 0
    for i in range(160): x, y = T.R.uniform(0, w), T.R.uniform(.91, .99)*h; T.disco(x, y, 5, T.R.choice([ROS, BIA, GIA]), 1); T.linea([[x, y], [x+2, y+16]], 2, VER)
    cx = w/2; t = np.linspace(0, 2*math.pi, 60)
    for r, c in ((1.0, ROS), (.95, GIA), (.90, (.20, .34, .56)), (.70, (.34, .50, .66)), (.52, (.60, .72, .78))): T.piatto(np.stack([cx+330*r*np.sign(np.cos(t))*np.abs(np.cos(t))**1.15, h*.555+390*r*np.sin(t)], 1), c)
    T.oro[int(h*.17):int(h*.94), int(cx-300):int(cx+300)] = 0; T.forma([[cx-250, h*.90], [cx-250, h*.66], [cx+250, h*.66], [cx+250, h*.90]], ORO, oro=1); [T.forma([[cx+e*252, h*.92], [cx+e*252, h*.44], [cx+e*228, h*.41], [cx+e*204, h*.44], [cx+e*204, h*.92]], ORO, oro=1) for e in (-1, 1)]
    F_(T, cx-105, h*.90, 690, 'cristo', ROS, AZZ, posa='seduto', d=1, mani=[(.05, .50, 'aperta', None), (.27, .80, 'aperta', None)]); F_(T, cx+112, h*.90, 660, 'maria', BIA, AZZ, posa='seduto', d=-1, mani=GIU(.54, .06), vk=dict(incl=-.2)); T.forma([[cx+50, 268], [cx+42, 226], [cx+68, 246], [cx+84, 216], [cx+100, 246], [cx+126, 226], [cx+118, 268]], ORO, oro=1)
    for i, (dx, hh) in enumerate(((410, 600), (560, 640), (720, 640), (880, 620))):
        for e in (-1, 1):
            if i == 0: F_(T, cx+e*dx, h*.93, 600, 'angelo', (ROA, CEL)[e > 0], (BIA, GIA)[e > 0], posa='ginocchio', d=-e, ali_=True, mani=GIU(.46, .16), seme=i)
            else: k, a, b, at = SANTI[(i*2+(e > 0)*3+5) % 16]; F_(T, cx+e*dx, h*.95, hh, k, a, b, d=-e, attr=at, mani=[(.02, .68, 'aperta', None), (.13, .62, 'pugno', None)], seme=i+5)
    [F_(T, cx+e*470, h*.40, 230, 'angelo', BIA, ROS, d=-e, ali_=True, mani=GIU(.7, .1), seme=3) for e in (-1, 1)]; n = rum(h, w, 4, 3, 1); T.im *= (1+.10*n)[..., None]; return patina(T, 5), T.oro
def arcotr(k, w=768, h=1408):
    T = Tela(w, h, seme=20+k)
    if k < 2:
        cielo_(T, .5); pavimento(T, .78); edificio(T, 60 if k else 380, h*.80, 420, 760, (.86, .72, .60), 1, None, .12)
        if k == 0: F_(T, w*.44, h*.90, 980, 'angelo', BIA, ROS, d=1, ali_=True, attr='giglio', mani=[(.10, .86, 'benedice', -.9), (.13, .62, 'pugno', None)])
        else: F_(T, w*.55, h*.90, 960, 'maria', ROS, AZZ, d=-1, mani=[(-.02, .69, 'aperta', None), (.07, .64, 'aperta', None)]); T.forma([[60, h*.90], [80, h*.62], [250, h*.62], [270, h*.90]], TER); T.forma([[90, h*.62], [70, h*.58], [165, h*.60], [260, h*.58], [240, h*.62]], BIA)
        return affresco(T.im, 90+k, .5), None
def eterno(w=1024, h=640):
    T = Tela(w, h, (.12, .22, .46), seme=33); [T.disco(w/2, h*.52, r, c, 1, r*.80, 6) for r, c in ((340, ROS), (300, GIA), (250, CEL))]; F_(T, w/2, h*1.38, 900, 'vec2', BIA, ROS, mani=[(-.19, .80, 'benedice', -1.6), (.18, .74, 'pugno', None)], attr='calice', vk=dict(croce=True, volto=0, incl=0)); [F_(T, w/2+e*400, h*.98, 420, 'angelo', (ROA, VER)[e > 0], GIA, d=-e, ali_=True, mani=GIU(.70, .08)) for e in (-1, 1)]
    for i in range(60): a = T.R.uniform(0, 6.28); T.disco(w/2+math.cos(a)*350+T.R.uniform(-15, 15), h*.97+T.R.uniform(-30, 20), 34, (.80, .84, .86), .7, 22, 5)
    return affresco(T.im, 95, .4), None
def evangelista(i, w=512):
    T = Tela(w, w, seme=50+i); T.im[:] = stelle(w, w)[0]; T.piatto(T.ell(w/2, w/2, w*.46, w*.46), ORO); T.piatto(T.ell(w/2, w/2, w*.43, w*.43), (.55, .17, .12)); T.piatto(T.ell(w/2, w/2, w*.40, w*.40), (.70, .72, .62)); F_(T, w/2, w*.86, w*.92, ['uomo', 'giov2', 'vec2', 'giovane'][i], STOFFE[i*2], STOFFE[i*2+3], posa='seduto', attr='libro', seme=i); return affresco(T.im, 97+i, .3), None
def soffitto(w=1024, h=1536):
    """tavolato dipinto: file di lacunari con rosette, stemmi e girali"""
    T = Tela(w, h, (.36, .22, .13)); nx, ny = 4, 6; a = w/nx; cc = [(.50, .13, .10), (.13, .22, .36), (.16, .30, .22)]
    for i in range(nx):
        for j in range(ny):
            x0, y0 = i*a, j*a; q = lambda P: np.array(P)*a+[x0, y0]; c = cc[(i+j) % 3]; T.forma(q([[.03, .03], [.97, .03], [.97, .97], [.03, .97]]), (.44, .27, .15), R=10); T.piatto(q([[.09, .09], [.91, .09], [.91, .91], [.09, .91]]), (.82, .66, .40)); T.piatto(q([[.12, .12], [.88, .12], [.88, .88], [.12, .88]]), c)
            for k in range(8): an = k*math.pi/4; T.forma(spl([q([[.5, .5]])[0], q([[.5+.17*math.cos(an-.25), .5+.17*math.sin(an-.25)]])[0], q([[.5+.31*math.cos(an), .5+.31*math.sin(an)]])[0], q([[.5+.17*math.cos(an+.25), .5+.17*math.sin(an+.25)]])[0]], 6), (.90, .80, .58) if k % 2 else (.80, .40, .26), contorno=.6)
            T.forma(T.ell(*q([[.5, .5]])[0], a*.07, a*.07), ORO); [T.disco(*q([[u, v]])[0], a*.035, (.90, .80, .58)) for u in (.19, .81) for v in (.19, .81)]
    g = rum(h, w, 14, 6, 3)*.5+np.repeat(rum(8, w, 3, 7, 2)[:1], h, 0)*.5; return np.clip(T.im*(.92+.16*g)[..., None], 0, 1), None
def trave(w=1024, h=128):
    T = Tela(w, h, (.38, .22, .12)); 
    for i in range(8): x = w*i/8; T.piatto([[x+8, h*.2], [x+w/8-8, h*.2], [x+w/8-8, h*.8], [x+8, h*.8]], [(.50, .13, .10), (.86, .76, .54), (.13, .22, .36), (.86, .76, .54)][i % 4]); T.piatto([[x+w/16-26, h*.5], [x+w/16, h*.27], [x+w/16+26, h*.5], [x+w/16, h*.73]], [(.86, .76, .54), (.50, .13, .10), (.86, .76, .54), (.16, .30, .22)][i % 4])
    T.linea([[0, h*.1], [w, h*.1]], 6, (.86, .76, .54)); T.linea([[0, h*.9], [w, h*.9]], 6, (.86, .76, .54)); return np.clip(T.im*(1+.12*rum(h, w, 20, 6, 3))[..., None], 0, 1), None
def tarsia(i, w=512, h=768):
    """tarsia lignea prospettica"""
    T = Tela(w, h, (.40, .24, .12), seme=i); g = lambda c: np.array(c)*(1); L, M_, D = (.74, .54, .30), (.52, .33, .17), (.20, .11, .06); T.piatto([[30, 30], [w-30, 30], [w-30, h-30], [30, h-30]], L); T.piatto([[44, 44], [w-44, 44], [w-44, h-44], [44, h-44]], D)
    t = np.linspace(math.pi, 0, 24); r = w*.32; T.piatto(np.vstack([[[w/2-r, h-60]], np.stack([w/2+r*np.cos(t), h*.34-r*np.sin(t)], 1), [[w/2+r, h-60]]]), M_)
    if i % 3 == 0:
        for k in range(5): T.piatto([[w*.22+k*9, h*.66+k*22], [w*.78-k*9, h*.66+k*22], [w*.78-k*9, h*.66+k*22+11], [w*.22+k*9, h*.66+k*22+11]], L if k % 2 else D)
        edificio(T, w*.30, h*.66, w*.26, h*.30, L, 1, M_); edificio(T, w*.60, h*.66, w*.12, h*.38, (.62, .42, .22), 1, D)
    elif i % 3 == 1:
        T.piatto([[w*.2, h*.58], [w*.8, h*.58], [w*.8, h*.61], [w*.2, h*.61]], L); [T.piatto([[w*(.24+j*.085), h*.58], [w*(.24+j*.085), h*(.42+.03*(j % 3))], [w*(.31+j*.085), h*(.42+.03*(j % 3))], [w*(.31+j*.085), h*.58]], [L, D, (.62, .42, .22)][j % 3]) for j in range(6)]; T.forma(spl(np.array([[.38, .90], [.30, .78], [.42, .70], [.46, .66], [.54, .66], [.58, .70], [.70, .78], [.62, .90]])*[w, h]), L)
    else:
        for a in range(8):
            for b_ in range(12):
                x, y = w*.5+(a-4)*40, h*.26+b_*40; P = [[x, y], [x+20, y-12], [x+40, y], [x+20, y+12]]; T.piatto(P, L); T.piatto([[x, y], [x+20, y+12], [x+20, y+36], [x, y+24]], D); T.piatto([[x+40, y], [x+20, y+12], [x+20, y+36], [x+40, y+24]], (.62, .42, .22))
    v = np.repeat(rum(8, w, 4, 8+i, 2)[:1], h, 0); return np.clip(T.im*(.95+.10*v+.06*rum(h, w, 30, 5))[..., None], 0, 1), None
def vetrata(i, w=256, h=768):
    T = Tela(w, h, (.10, .16, .55), seme=i); T.contorno = 2.2; b = 26; cc = [(.80, .06, .05), (.06, .20, .80), (.95, .72, .12), (.05, .50, .16), (.90, .88, .80)]
    for j in range(int(h/b/1.5)+1): [T.piatto(np.array(P), cc[(j+e) % 4]) for e, P in enumerate(([[0, j*b*1.5], [b, j*b*1.5], [b, j*b*1.5+b*1.4], [0, j*b*1.5+b*1.4]], [[w-b, j*b*1.5], [w, j*b*1.5], [w, j*b*1.5+b*1.4], [w-b, j*b*1.5+b*1.4]]))]
    Y, X = np.mgrid[0:h, 0:w]; m = (X > b) & (X < w-b); d = ((X+Y)//34+(X-Y)//34) % 2 == 0; T.im[m & d] = (.05, .11, .42)
    if i % 2 == 0: k, a, c, at = SANTI[(i*3+1) % 16]; T.contorno = 2.5; figura(T, w/2, h*.86, h*.58, STOFFE[(i*3+1) % 10], STOFFE[(i*5) % 10], viso=vv(k), attr=at, mani=figmani(at), seme=i); T.piatto([[b, h*.87], [w-b, h*.87], [w-b, h], [b, h]], cc[2]); T.piatto([[b+8, h*.89], [w-b-8, h*.89], [w-b-8, h*.98], [b+8, h*.98]], cc[0])
    else:
        for j in range(5):
            y = h*(j+.5)/5
            for r, c in ((78, 0), (62, 2), (50, 1), (26, 0), (14, 4)): T.disco(w/2, y, r, cc[(c+j*(c > 0)) % 5]); T.linea(T.ell(w/2, y, r, r), 5, NER)
            [T.linea([[w/2, y], [w/2+78*math.cos(a), y+78*math.sin(a)]], 4, NER) for a in np.arange(8)*math.pi/4]
    for y in np.arange(0, h, 96): T.linea([[0, y], [w, y]], 5, (.02, .02, .02))
    T.linea([[b, 0], [b, h]], 5, NER); T.linea([[w-b, 0], [w-b, h]], 5, NER); T.im[(X % 34 == 0) & m & (np.abs(rum(h, w, 40, 2)) > .2)] *= .2
    k = T.im*(.75+.45*rum(h, w, 26, i, 3)+.1)[..., None]; g = k.mean(-1, keepdims=True); return np.clip(g+(k-g)*1.25, 0, 1), None
def rosone(w=1024):
    T = Tela(w, w, (.06, .12, .5)); c = w/2; cc = [(.85, .07, .05), (.06, .22, .85), (.95, .75, .15), (.05, .5, .18)]
    for i in range(16):
        a0, a1 = 2*math.pi*(i)/16, 2*math.pi*(i+1)/16; am = (a0+a1)/2; 
        for r0, r1, k in ((.25, .47, 0), (.47, .62, 2), (.62, .82, 1), (.82, 1, 3)): t = np.linspace(a0, a1, 8); T.piatto(np.vstack([np.stack([c+c*r0*np.cos(t), c+c*r0*np.sin(t)], 1), np.stack([c+c*r1*np.cos(t), c+c*r1*np.sin(t)], 1)[::-1]]), cc[(k+i) % 4])
        T.disco(c+c*.72*math.cos(am), c+c*.72*math.sin(am), c*.10, cc[(i+2) % 4]); T.linea(T.ell(c+c*.72*math.cos(am), c+c*.72*math.sin(am), c*.10, c*.10), 5, NER); T.linea([[c, c], [c+c*math.cos(a0), c+c*math.sin(a0)]], 6, NER)
    for r in (.25, .47, .62, .82): T.linea(T.ell(c, c, c*r, c*r), 6, NER)
    T.disco(c, c, c*.24, cc[2]); F_(T, c, c+c*.62, c*.88, 'maria', ROS, AZZ, vk=dict(volto=0)); return np.clip(T.im*(.85+.4*rum(w, w, 40, 3, 3))[..., None], 0, 1), None

# ----------------------------------------------------------------- rilievi (marmo): colore + normali
def rilievo(T, forza=.9, tinta=(.84, .80, .73), sfondo=None, oro=False):
    a = cv2.GaussianBlur(T.alt, (0, 0), 1.0); gx = cv2.Sobel(a, cv2.CV_32F, 1, 0, ksize=3)/8*forza; gy = cv2.Sobel(a, cv2.CV_32F, 0, 1, ksize=3)/8*forza; n = np.stack([-gx, gy, np.ones_like(a)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); cav = np.clip((cv2.GaussianBlur(a, (0, 0), 9)-a)/14, -.5, 1); h, w = a.shape
    c = np.array(tinta)*(1-.55*np.clip(cav, 0, 1)+.12*np.clip(-cav*2, 0, 1))[..., None]*(1+.06*rum(h, w, 50, 3, 4))[..., None]; g = T.im.mean(-1); c = c*(.86+.14*np.clip(g/.5, 0, 1.3))[..., None]; return np.clip(c, 0, 1), n*.5+.5
def ril_scena(i, w=512, h=640):
    T = Tela(w, h, (.5,)*3, seme=i); T.contorno = 0; c = BIA
    if i == 0: F_(T, w/2, h*.95, h*1.0, 'maria', c, c, posa='seduto'); bimbo(T, w*.60, h*.58, h*.26)
    else: k, a, b, at = SANTI[[8, 0, 1, 2, 4, 3][i % 6]]; figura(T, w/2, h*.95, h*.86, c, c, viso=vv(k), attr=at, mani=figmani(at), seme=i)
    b = 34
    for P in ([[0, 0], [w, 0], [w, b], [0, b]], [[0, h-b], [w, h-b], [w, h], [0, h]], [[0, 0], [b, 0], [b, h], [0, h]], [[w-b, 0], [w, 0], [w, h], [w-b, h]]): T.forma(P, c, R=14, z=10)
    return rilievo(T)
def ril_lunetta(w=1024, h=512):
    T = Tela(w, h, (.5,)*3, seme=2); T.contorno = 0; c = BIA; F_(T, w/2, h*.99, h*1.15, 'maria', c, c, posa='seduto', vk=dict(copri='velo')); bimbo(T, w*.55, h*.56, h*.30); [F_(T, w/2+e*230, h*.99, h*.92, 'angelo', c, c, posa='ginocchio', d=-e, ali_=True, mani=GIU(.46, .16)) for e in (-1, 1)]; [F_(T, w/2+e*375, h*.99, h*.50, 'vec2', c, c, posa='ginocchio', d=-e, mani=GIU(.46, .16)) for e in (-1, 1)]; return rilievo(T)
def ril_ornato(k, w=1024, h=256):
    T = Tela(w, h, (.5,)*3); T.contorno = 0; c = BIA
    if k == 0:       # acanto per capitelli: due ordini di foglie
        for riga, (y, hh, off) in enumerate(((h*.62, h*.62, .5), (h, h*.66, 0))):
            for i in range(-1, 9):
                x = (i+off+.5)*w/8; ww = w/16*1.02
                T.forma(spl([[x-ww*.5, y], [x-ww*.95, y-hh*.35], [x-ww*.8, y-hh*.72], [x-ww*.35, y-hh*.95], [x, y-hh*1.0], [x+ww*.35, y-hh*.95], [x+ww*.8, y-hh*.72], [x+ww*.95, y-hh*.35], [x+ww*.5, y]]), c, pieghe=raggi(x, y+hh*.25, 22, 5, 3), z=6+8*riga); T.forma(nastro([[x, y], [x, y-hh*.5], [x, y-hh*.97]], [5, 4, 9]), c)
                for e in (-1, 1): T.forma(T.ell(x+e*ww*.45, y-hh*.90, 15, 13), c)
    elif k == 1: racemi_(T, (.5,)*3, c, h*.92); [T.forma([[0, y], [w, y], [w, y+16], [0, y+16]], c, R=8) for y in (0, h-16)]
    elif k == 2:     # ovoli e fuseruole
        for i in range(16): x = (i+.5)*w/16; T.forma(T.ell(x, h*.36, 23, h*.26), c); T.forma(T.ell(x, h*.36, 14, h*.18), c); T.forma(nastro([[x+32, h*.12], [x+32, h*.55]], [6, 3]), c); T.forma(T.ell(x, h*.80, 20, 14), c); T.forma(T.ell(x+32, h*.80, 6, 15), c)
        [T.forma([[0, y], [w, y], [w, y+14], [0, y+14]], c, R=7) for y in (0, h*.64, h-16)]
    else:            # tralcio di vite con uva
        L = np.stack([np.linspace(-20, w+20, 90), h/2+h*.27*np.sin(np.linspace(0, 8*math.pi, 90))], 1); T.forma(nastro(L[::4], np.full(len(L[::4]), 7.)), c)
        for i in range(8):
            x = (i+.5)*w/8; e = 1 if i % 2 else -1; y = h/2+e*h*.12; T.forma(spl([[x+42*r*math.cos(a), y+42*r*math.sin(a)] for a, r in ((k*math.pi/5, 1.0 if k % 2 else .55) for k in range(10))], 5), c, pieghe=raggi(x, y, 9, 4, 2)) if i % 2 else [T.forma(T.ell(x+dx*12+(dy % 2)*6-18, y-34+dy*13, 8, 8), c) for dy in range(6) for dx in range(max(1, 4-dy//2))]
        [T.forma([[0, y], [w, y], [w, y+14], [0, y+14]], c, R=7) for y in (0, h-14)]
    return rilievo(T, 1.1)
def ril_lapide(i, w=512, h=1024):
    T = Tela(w, h, (.5,)*3, seme=i); T.contorno = 0; c = BIA; b = 56; T.forma([[0, 0], [w, 0], [w, h], [0, h]], c, R=10); T.piatto([[b, b], [w-b, b], [w-b, h-b], [b, h-b]], (.42,)*3); T.alt[b:h-b, b:w-b] = 0
    if i % 2 == 0: figura(T, w/2, h*.86, h*.72, c, c, viso=vv(['vescovo', 'ricco'][i//2 % 2], nimb=False, volto=0, incl=0), mani=[(-.03, .62, 'aperta', None), (.03, .60, 'aperta', None)], seme=i); T.forma(T.ell(w/2, h*.185, 95, 40), c) if i else None
    else:
        x, y = w/2, h*.36; T.forma(spl([[x-110, y-130], [x+110, y-130], [x+105, y+30], [x, y+150], [x-105, y+30]], 8), c, R=12); T.forma(nastro([[x, y+100], [x, y]], [12, 9]), c, z=14); [T.forma(spl([[x, y], [x+60*math.cos(a), y+60*math.sin(a)-10], [x+88*math.cos(a+.3), y+88*math.sin(a+.3)-10], [x+50*math.cos(a+.5), y+50*math.sin(a+.5)-10]]), c, z=14) for a in np.linspace(-math.pi, 0, 6)]
        T.piatto(T.ell(0, 0, 1, 1), c)
    for s, yy in (('HIC IACET', h*.655 if i % 2 else h*.93), ('MCCCCLXXX', h*.72 if i % 2 else h*.965), ('REQVIESCAT', h*.785), ('IN PACE', h*.85)):
        if yy < h*.9 and i % 2 == 0: continue
        if i % 2: scritta(T, s, w/2, yy, 46, (.12, .10, .09))
    e = rum(h, w, 60, 90+i, 4); T.alt *= np.clip(.72+.35*cv2.GaussianBlur(e, (0, 0), 14), .35, .9); return rilievo(T, .55, [(.80, .77, .70), (.66, .65, .63), (.72, .62, .56)][i % 3])
def stemma(i, w=384, h=480):
    T = Tela(w, h, (.62, .60, .56)); P = spl([[w*.08, h*.06], [w*.92, h*.06], [w*.90, h*.58], [w*.5, h*.96], [w*.10, h*.58]], 10); c = [(.12, .22, .50), (.90, .88, .82), (.90, .88, .82), (.62, .12, .10)][i]; T.forma(P, c, R=14); x, y = w/2, h*.46
    if i == 0: T.forma(nastro([[x, h*.82], [x, h*.45]], [13, 10]), ORO); [T.forma(nastro([[x, h*.5], [x+70*math.cos(a), h*.42+70*math.sin(a)], [x+110*math.cos(a+.2), h*.42+110*math.sin(a+.2)]], [9, 14, 16]), ORO) for a in np.linspace(-math.pi+.1, -.1, 7)]
    elif i == 1: T.forma([[x-w*.13, h*.07], [x+w*.13, h*.07], [x+w*.13, h*.86], [x, h*.95], [x-w*.13, h*.86]], (.66, .10, .08), R=8)
    elif i == 2: T.forma([[x-w*.07, h*.07], [x+w*.07, h*.07], [x+w*.07, h*.90], [x-w*.07, h*.90]], (.66, .10, .08), R=8); T.forma([[w*.09, h*.36], [w*.91, h*.36], [w*.91, h*.50], [w*.09, h*.50]], (.66, .10, .08), R=8)
    else: [T.forma([[w*.1, h*(.16+.2*j)], [w*.9, h*(.16+.2*j)], [w*.9, h*(.25+.2*j)], [w*.1, h*(.25+.2*j)]], ORO, R=6) for j in range(3)]; 
    r, k = T.maschera(P); m = np.zeros((h, w), np.float32); m[r] = k; T.alt *= m; col, n = rilievo(T, .8, (1, 1, 1)); T.im = T.im*(m[..., None])+np.array([.62, .60, .56])*(1-m[..., None]); return np.clip(T.im*(.6+.4*col.mean(-1, keepdims=True))*(1+.10*rum(h, w, 20, i))[..., None], 0, 1), n
# ----------------------------------------------------------------- esterni
def lunetta(i, w=1024, h=512):
    T = Tela(w, h, seme=700+i); T.im[:] = (.14, .24, .44); F_(T, w/2, h*1.05, h*1.22, 'maria', ROS, AZZ, posa='seduto') if i == 0 else None
    if i == 0: bimbo(T, w*.55, h*.57, h*.32)
    else: k, a, b, at = SANTI[(0, 1)[i-1]]; figura(T, w/2, h*1.72, h*1.6, a, b, viso=vv(k), attr=at, mani=[(-.07, .72, 'aperta', None), (.10, .69, 'pugno', None)], seme=i)
    [F_(T, w/2+e*230, h*1.02, h*.95, 'angelo', BIA, (ROS, VER)[e > 0], posa='ginocchio', d=-e, ali_=True, mani=GIU(.46, .16)) for e in (-1, 1)]; return affresco(T.im, 110+i, .8), None
def edicola(i, w=384, h=512): im, o = madonna(i, w, h); return affresco(im, 120+i, .7), None
def insegna(i, w=256):
    T = Tela(w, w, [(.60, .16, .12), (.16, .30, .22), (.84, .74, .52), (.15, .24, .42), (.84, .74, .52), (.40, .22, .12)][i]); c = w/2; T.linea([[10, 10], [w-10, 10], [w-10, w-10], [10, w-10], [10, 10]], 9, ORO)
    if i == 0: attributo(T, 'calice', c, c+70, 1100, 1, 0)
    elif i == 1: [T.forma(T.ell(c+dx*30-45+(dy % 2)*15, 70+dy*28, 17, 17), (.36, .16, .34)) for dy in range(5) for dx in range(max(1, 4-dy*3//4))]
    elif i == 2: T.forma(spl([[90, 40], [150, 40], [145, 120], [215, 185], [205, 215], [90, 210], [85, 120]]), TER)
    elif i == 3: T.forma(spl([[40, 130], [90, 85], [160, 90], [195, 125], [230, 90], [225, 165], [195, 138], [150, 170], [85, 172]]), (.74, .78, .80), pieghe=raggi(40, 130, 5, 4, 2, .9, 9)); T.disco(75, 122, 7, NER)
    elif i == 4: T.linea([[c, 40], [c, 200]], 16, GRI); T.linea([[c-55, 72], [c+55, 72]], 12, GRI); T.linea(spl([[50, 150], [80, 200], [c, 218], [176, 200], [206, 150]], 8, False), 16, GRI)
    else: T.forma(spl([[60, 200], [70, 90], [100, 60], [156, 60], [186, 90], [196, 200]]), (.74, .50, .26)); T.piatto(T.ell(c, 62, 30, 10), NER)
    return np.clip(T.im*(1+.16*rum(w, w, 26, i, 4))[..., None], 0, 1), None
def facciata(i, w=1024, h=1024):
    """partiti dipinti per facciate (modulo 4 x 4 m)"""
    T = Tela(w, h, [(.86, .74, .56), (.80, .62, .52), (.84, .80, .70), (.74, .58, .42)][i], seme=i); u = 128
    if i == 0:       # finto bugnato a punta di diamante
        for a in range(8):
            for b in range(16): x, y = a*u+(b % 2)*u/2-u/2, b*u/2; c = np.array((.84, .72, .55)); m = [x+u/2, y+u/4]; [T.piatto([p, q, m], c*k) for p, q, k in (((x, y), (x+u, y), 1.12), ((x+u, y), (x+u, y+u/2), .70), ((x+u, y+u/2), (x, y+u/2), .58), ((x, y+u/2), (x, y), .98))]; T.linea([[x, y], [x+u, y], [x+u, y+u/2]], 4, (.90, .84, .72))
    elif i == 1:     # losanghe e fregio
        for a in range(-1, 9):
            for b in range(-1, 9): x, y = (a+.5*(b % 2))*u, b*u; T.piatto([[x, y-u*.46], [x+u*.46, y], [x, y+u*.46], [x-u*.46, y]], (.88, .80, .66)); T.piatto([[x, y-u*.26], [x+u*.26, y], [x, y+u*.26], [x-u*.26, y]], (.46, .20, .16) if (a+b) % 2 else (.26, .34, .36))
    elif i == 2:     # finti conci e lesene
        for a in range(-1, 8):
            for b in range(16): x, y = (a+.5*(b % 2))*u*1.0, b*u/2; T.piatto([[x+3, y+3], [x+u-3, y+3], [x+u-3, y+u/2-3], [x+3, y+u/2-3]], np.array((.82, .76, .66))*(T.R.uniform(.88, 1.08)))
        [T.linea([[0, y], [w, y]], 5, (.62, .28, .22)) for y in np.arange(0, h, u/2)]
    else:            # fasce rosse e chiare
        for b in range(8): T.piatto([[0, b*u], [w, b*u], [w, b*u+u/2], [0, b*u+u/2]], (.88, .80, .66)); T.linea([[0, b*u], [w, b*u]], 4, (.40, .18, .14)); T.linea([[0, b*u+u/2], [w, b*u+u/2]], 4, (.40, .18, .14))
    return affresco(T.im, 130+i, 1.5), None
def tappeto(i, w=512, h=768):
    T = Tela(w, h, (.45, .10, .09)); f = [(.45, .10, .09), (.12, .16, .28)][i]; Y, X = np.mgrid[0:h, 0:w]; d = np.minimum.reduce([X, Y, w-1-X, h-1-Y]); T.im[:] = f; T.im[(d < 70)] = [(.12, .16, .28), (.45, .10, .09)][i]; T.im[(d < 12) | ((d > 64) & (d < 72))] = (.82, .72, .50)
    for a in range(3):
        for b in range(5): x, y = w*(.26+.24*a), h*(.17+.165*b); [T.piatto([[x+r*52*math.cos(k*math.pi/4), y+r*52*math.sin(k*math.pi/4)] for k in range(8)], c) for r, c in ((1, (.82, .72, .50)), (.86, f), (.6, (.24, .36, .28)), (.34, (.82, .72, .50)))]
    for k in range(0, w, 32): [T.piatto([[k+4, y], [k+16, y-10], [k+28, y], [k+16, y+10]], (.82, .72, .50)) for y in (38, h-38)]
    for k in range(0, h, 32): [T.piatto([[x, k+4], [x-10, k+16], [x, k+28], [x+10, k+16]], (.82, .72, .50)) for x in (38, w-38)]
    return np.clip(T.im*(1+.14*rum(h, w, 5, i, 2))[..., None], 0, 1), None

def candelabra(w=256, h=832):
    T = Tela(w, h, (.17, .24, .36)); c = (.86, .74, .50)
    for a, b, k in ((0, 10, (.88, .82, .68)), (10, 22, (.55, .17, .12))): T.piatto([[a, 0], [b, 0], [b, h], [a, h]], k); T.piatto([[w-b, 0], [w-a, 0], [w-a, h], [w-b, h]], k)
    y = h-30; x = w/2
    while y > 40:
        for q, (dw, dh) in enumerate(((46, 14), (14, 34), (58, 26), (22, 40), (36, 12), (8, 30))):
            T.piatto([[x+dw*math.cos(t), y-dh/2+dh/2*math.sin(t)] for t in np.linspace(0, 2*math.pi, 20)[:-1]], c if q % 3 else (.72, .32, .22))
            if q in (1, 3, 5):
                for e in (-1, 1): L = [[x+e*(10+70*t*math.cos(1.6*t)), y-dh/2-46*t*math.sin(2.2*t)] for t in np.linspace(0, 1, 14)]; T.linea(L, 7, (.52, .60, .42)); T.piatto([[L[-1][0]+9*math.cos(t), L[-1][1]+9*math.sin(t)] for t in np.linspace(0, 6.28, 10)[:-1]], (.80, .36, .26))
            y -= dh*.92
    return affresco(T.im, 79, .4), None

ELENCO = {'aff1': [(f'scena{i}', scena, (i,)) for i in range(16)]+[(f'prof{i}', profeta, (i,)) for i in range(8)]+[('eterno', eterno, ())],
 'aff2': [('conca', conca, ()), ('arcoS', arcotr, (0,)), ('arcoD', arcotr, (1,)), ('soffitto', soffitto, ())]+[(f'evang{i}', evangelista, (i,)) for i in range(4)]+[('trave', trave, ()), ('fregio', fregio, ()), ('fregio2', fregio, (1024, 192, 1))]+[(f'tavola{i}', tavola, (i,)) for i in range(8)],
 'aff3': [(f'santo{i}', santo, (i,)) for i in range(16)]+[(f'apo{i}', apostolo, (i,)) for i in range(12)]+[(f'madonna{i}', madonna, (i,)) for i in range(3)],
 'aff4': [('racemi', racemi, ()), ('velario', velario, ()), ('marmi', marmi, ()), ('candelabra', candelabra, ()), ('stelle', stelle, ())]+[(f'tarsia{i}', tarsia, (i,)) for i in range(3)]+[(f'facciata{i}', facciata, (i,)) for i in range(4)]+[(f'lunetta{i}', lunetta, (i,)) for i in range(3)]+[(f'edicola{i}', edicola, (i,)) for i in range(3)]+[(f'insegna{i}', insegna, (i,)) for i in range(6)]+[(f'tappeto{i}', tappeto, (i,)) for i in range(2)],
 'ril': [('rlunetta', ril_lunetta, ())]+[(f'rfig{i}', ril_scena, (i,)) for i in range(6)]+[(f'rorn{i}', ril_ornato, (i,)) for i in range(4)]+[(f'rcand{i}', ril_ornato, (0, 256, 960)) for i in range(2)]+[(f'lapide{i}', ril_lapide, (i,)) for i in range(4)]+[(f'stemma{i}', stemma, (i,)) for i in range(4)],
 'vet': [(f'vetro{i}', vetrata, (i,)) for i in range(8)]+[('rosone', rosone, ())]}
ELENCO['aff5'] = [(n, None, ()) for n in ('antifonario', 'paliotto', 'tovaglia', 'tarsieL0', 'tarsieL1', 'tarsieL2')]+[(f'ot{i}', scena, (i+6,)) for i in range(4)]+[('sangiov', scena, (9,)), ('erode', scena, (11,))]+[(f'vesc{i}', profeta, (i,)) for i in range(6)]
ELENCO['foto'] = [(f[:-4], None, ()) for f in sorted(os.listdir(os.path.join(TEX, '..', '..', 'riferimenti', 'derivate'))) if f.endswith('.png') and f != 'fasolo.png']
IMM = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'immagini'); DER = os.path.join(TEX, '..', '..', 'riferimenti', 'derivate')
def oro_di(a):          # maschera dell'oro (fondi e nimbi) per tinta e saturazione
    h = cv2.cvtColor(a.astype(np.float32), cv2.COLOR_RGB2HSV); m = np.clip(1-np.abs(h[..., 0]-41)/14, 0, 1)*np.clip((h[..., 1]-.42)*5, 0, 1)*np.clip((h[..., 2]-.45)*4, 0, 1); return cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.2)
def apri(f, w, h, r=(0, 0, 1, 1)):
    a = cv2.imread(f)[..., ::-1].astype(np.float32)/255; H, W = a.shape[:2]; a = a[int(H*r[1]):int(H*r[3]), int(W*r[0]):int(W*r[2])]; return cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA if a.shape[1] > w else cv2.INTER_CUBIC).clip(0, 1)
PALE = ['fasolo', 'palaB', 'palaC', 'palaD', 'palaE', 'palaF', 'palaG', 'palaB']
def immagine(n):
    """immagine generata (immagini/) o foto raddrizzata (derivate/) al posto di quella procedurale; None se manca"""
    g = lambda x: os.path.join(IMM, x+'.jpg'); i = int(''.join(c for c in n if c.isdigit()) or 0); k = n.rstrip('0123456789'); S = None
    if k == 'scena': S = (g(n), 1152, 768)
    elif k == 'ot' or n in ('sangiov', 'erode'): S = (g(n), 1152, 768)
    elif k == 'vesc': S = (g('vescA'), 448, 448, ((i % 3)/3+.004, (i//3)/2+.006, (i % 3+1)/3-.004, (i//3+1)/2-.006))
    elif k == 'santo': S = (g(n), 624, 936)
    elif k == 'tavola': S = (os.path.join(DER, 'fasolo.png'), 720, 924) if i == 0 else (g(PALE[i]), 640, 960)
    elif k == 'apo': j = i % 6; S = (g('apoA' if i < 6 else 'apoB'), 400, 800, (j/6, 0, (j+1)/6, 1))
    elif k == 'prof': j = i % 6; S = (g('profA'), 448, 448, ((j % 3)/3+.004, (j//3)/2+.006, (j % 3+1)/3-.004, (j//3+1)/2-.006))
    elif k == 'evang': S = (g('evangA'), 640, 640, ((i % 2)/2+.004, (i//2)/2+.004, (i % 2+1)/2-.004, (i//2+1)/2-.004))
    elif k == 'vetro': S = (g('vetro'+'ABCB'[i//2]), 256, 768, ((i % 2)/2+.006, 0, (i % 2+1)/2-.006, 1))
    elif k == 'facciata' and i < 3: S = (g(n), 1024, 1024)
    elif k == 'lunetta' and i < 2: S = (g(n), 1024, 512, (0, 0, 1, .75))
    elif k == 'edicola': S = (g('edicola0' if i == 0 else 'palaB' if i == 1 else 'lunetta0'), 384, 512, (0, 0, 1, 1) if i < 2 else (.28, .05, .72, 1))
    elif k == 'tappeto': S = (g('paliotto2'), 1024, 560, (.19, 0, .81, 1) if i == 0 else (0, 0, .62, 1))
    elif n == 'antifonario': S = (g(n), 1536, 1024)
    elif n == 'paliotto': S = (g(n), 2048, 682)
    elif n == 'tovaglia': S = (g(n), 1536, 192)
    elif k == 'tarsieL': S = (g('tarsie'), 480, 860, (i/3+.012, .02, (i+1)/3-.012, .98))
    elif n == 'conca': S = (g('conca2'), 2048, 1024, (0, .0, 1, .90))
    elif n in ('arcoS', 'arcoD'): S = (g(n), 768, 922, (0, 0, 1, .80))
    elif n == 'eterno': S = (g(n), 1024, 683)
    elif n == 'racemi': S = (g(n), 1024, 1024)
    elif n == 'fregio' : S = (g('fregioest'), 1024, 192, (.02, .02, .98, .31))
    elif n == 'fregio2': S = (g('fregioest'), 1024, 192, (.02, .355, .98, .645))
    elif n == 'rosone': S = (g(n), 1024, 1024)
    elif k[:4] in ('coro', 'pol_', 'pul_') or n in ('transenna', 'fonte_vasca', 'crocifisso'): f = os.path.join(DER, n+'.png'); h, w = cv2.imread(f).shape[:2]; S = (f, w, h)
    if not S or not os.path.exists(S[0]): return None
    a = apri(*S); return a, (oro_di(a) if k == 'tavola' and i > 0 or k[:4] == 'pol_' else oro_di(a)*.75 if n in ('paliotto', 'antifonario') or k == 'tappeto' else None)
RIL = {'rlunetta': ('rlunetta', 1024, 512, (0, .12, 1, 1), .55), 'rorn0': ('rgrott', 1024, 256, (0, 0, 1, .53), .5), 'rorn1': ('rgrott', 1024, 256, (0, .54, 1, 1), .5), 'rorn2': ('rgrott', 1024, 256, (0, .54, 1, 1), .5), 'rcand0': ('rcand', 300, 960, (.0, 0, .5, 1), .6), 'rcand1': ('rcand', 300, 960, (.5, 0, 1, 1), .6), 'lapide0': ('rlapide', 512, 768, (0, 0, 1, 1), .5), 'lapide1': ('rlapide2', 512, 768, (0, 0, 1, 1), .5), 'lapide2': ('rlapide2', 512, 768, (0, 0, 1, 1), .5), 'lapide3': ('rlapide', 512, 768, (0, 0, 1, 1), .5)}
def da_profondita(n):
    """rilievo di marmo da mappa di profondita' generata: normali e ombra di cavita'"""
    f, w, h, q, k = RIL[n]; f = os.path.join(IMM, f+'.jpg')
    if not os.path.exists(f): return None
    z = cv2.GaussianBlur(apri(f, w, h, q).mean(2), (0, 0), 1.0); zz = z*w*.10*k; gy, gx = np.gradient(zz); N = np.stack([-gx, gy, np.ones_like(z)], -1); N /= np.linalg.norm(N, axis=2, keepdims=True); cav = np.clip(1-(cv2.GaussianBlur(z, (0, 0), 10)-z)*2.2, .35, 1.12)*(.72+.28*z)
    if n.startswith('lapide'): cav = .55+.45*cav; N[..., :2] *= .6; N /= np.linalg.norm(N, axis=2, keepdims=True)
    return np.clip(np.array([.86, .82, .75])*(cav*(1+.08*rum(h, w, 30, 5)))[..., None], 0, 1), N*.5+.5
def lavora(a):
    if a[1] in RIL and (r := da_profondita(a[1])) is not None: return a[0], a[1], r[0], r[1]
    p, n, f, k = a; r = immagine(n) or f(*k); return p, n, r[0], r[1]
def impagina(L, W=4096):
    """scaffali; margine di 6 px replicato"""
    m = 6; L = sorted(L, key=lambda q: (-q[1].shape[0], -q[1].shape[1])); x = y = rh = 0; pos = []; H = 0
    for n, a, b in L:
        h, w = a.shape[:2]
        if x+w+2*m > W: x = 0; y += rh; rh = 0
        pos.append((n, a, b, x, y)); x += w+2*m; rh = max(rh, h+2*m); H = max(H, y+rh)
    H = int(np.ceil(H/256)*256); return pos, W, H, m
if __name__ == '__main__':
    from time import time; t0 = time(); solo = sys.argv[1:]; atl = json.load(open(os.path.join(TEX, '..', 'data', 'atlante.json'))) if solo else {}; J = [(p, n, f, k) for p, L in ELENCO.items() for n, f, k in L if not solo or p in solo]
    with ProcessPoolExecutor(10) as ex: R = list(ex.map(lavora, J))
    for p in ELENCO:
        L = [(n, a, b) for q, n, a, b in R if q == p]
        if not L: continue
        pos, W, H, m = impagina(L, 2816 if p == 'vet' else 4096); C = np.full((H, W, 3), .5, np.float32); B = np.zeros((H, W, 3), np.float32)
        if p == 'ril': B[:] = (.5, .5, 1)
        ha = False
        for n, a, b, x, y in pos:
            h, w = a.shape[:2]; q = (slice(y, y+h+2*m), slice(x, x+w+2*m)); C[q] = np.pad(a, ((m, m), (m, m), (0, 0)), 'edge')
            if b is not None:
                ha = True; B[q] = np.pad(b, ((m, m), (m, m), (0, 0)), 'edge') if b.ndim == 3 else np.pad(np.stack([b*0, .88-.50*b, b], -1), ((m, m), (m, m), (0, 0)), 'edge')
            elif p != 'ril': B[q] = (0, .88, 0)
            atl[n] = [p, (x+m)/W, 1-(y+m+h)/H, (x+m+w)/W, 1-(y+m)/H]
        cv2.imwrite(os.path.join(TEX, p+'_diff.jpg'), (np.clip(C, 0, 1)[..., ::-1]*255+.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 91])
        if ha or p == 'aff5': cv2.imwrite(os.path.join(TEX, p+('_nor.jpg' if p == 'ril' else '_arm.jpg')), (np.clip(B if p == 'ril' else cv2.resize(B, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), 0, 1)[..., ::-1]*255+.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
        print(p, W, H, len(L))
    json.dump(atl, open(os.path.join(TEX, '..', 'data', 'atlante.json'), 'w')); print('affreschi', round(time()-t0, 1), 's')
