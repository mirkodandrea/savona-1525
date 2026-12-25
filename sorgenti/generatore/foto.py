"""Raddrizza e ritaglia le foto dei pezzi autentici (riferimenti/foto, crediti.json) in riferimenti/derivate.
Solo omografie, esposizione e bilanciamento: nessuna figura ridisegnata. Le derivate da CC BY-SA restano CC BY-SA."""
import os, cv2, json
import numpy as np
Q = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'riferimenti'); D = os.path.join(Q, 'derivate'); os.makedirs(D, exist_ok=True)
def sc(P, s, dy=0, dx=0): return [(x/s+dx, y/s+dy) for x, y in P]
# nome: (foto, quattro angoli TL TR BR BL, larghezza, altezza)
C = {}
for n, f, P, s, dy in [
    ('coro_mattia', 'coro_2', [(108,106),(388,140),(410,606),(140,620)], .5, 400), ('coro_simone', 'coro_2', [(487,150),(722,172),(742,605),(510,610)], .5, 400),
    ('coro_bartolomeo', 'coro_2', [(823,165),(1062,165),(1060,608),(828,608)], .5, 400), ('coro_giacomo', 'coro_2', [(1152,165),(1400,145),(1400,605),(1155,605)], .5, 400),
    ('coro_martino', 'coro_3', [(207,208),(505,225),(508,738),(210,728)], .8, 300), ('coro_agostino', 'coro_3', [(605,238),(865,262),(878,738),(612,735)], .8, 300),
    ('coro_gregorio', 'coro_3', [(960,282),(1203,288),(1200,742),(968,740)], .8, 300), ('coro_cristo', 'coro_4', [(487,393),(728,398),(722,820),(482,818)], .5, 300),
    ('coro_maria', 'coro_4', [(865,488),(1105,485),(1105,918),(850,918)], .5, 300), ('coro_paolo', 'coro_4', [(1212,465),(1475,440),(1490,918),(1205,920)], .5, 300),
    ('coro_pietro', 'coro_1', [(340,333),(650,345),(640,905),(322,900)], .6, 400), ('coro_papa', 'coro_1', [(770,335),(1090,330),(1090,915),(765,915)], .6, 400)]: C[n] = (f, sc(P, s, dy), 340, 620)
C['coro_cembalo'] = ('coro_4', [(540,3265),(1290,3275),(1315,3940),(410,3945)], 420, 340)
for n, P, w, h in [('pol_battista', [(212,785),(400,795),(388,1208),(158,1185)], 420, 880), ('pol_madonna', [(478,705),(700,705),(732,1190),(452,1190)], 560, 960), ('pol_evangelista', [(765,785),(955,768),(1028,1165),(808,1205)], 420, 880),
    ('pol_dottori1', [(268,455),(438,468),(428,618),(243,603)], 420, 340), ('pol_dottori2', [(705,452),(875,425),(905,565),(725,605)], 420, 340), ('pol_lun1', [(287,272),(432,280),(437,352),(285,345)], 340, 170), ('pol_lun2', [(695,268),(838,250),(848,332),(697,352)], 340, 170),
    ('pol_sebastiano', [(533,238),(593,238),(590,332),(533,332)], 160, 240), ('pol_nicchie', [(455,425),(702,425),(700,552),(450,552)], 560, 290), ('pol_cena', [(165,1240),(375,1265),(372,1355),(160,1340)], 480, 200), ('pol_magi', [(470,1255),(720,1250),(722,1345),(472,1352)], 560, 210),
    ('pol_patmos', [(812,1230),(1030,1205),(1040,1300),(815,1335)], 480, 200), ('pol_nsx', [(112,745),(168,748),(130,1120),(48,1112)], 130, 760), ('pol_ndx', [(1000,715),(1055,710),(1135,1075),(1078,1085)], 130, 760), ('pol_nsu', [(172,430),(222,432),(212,585),(150,575)], 130, 340), ('pol_ndu', [(925,395),(970,390),(1000,540),(945,550)], 130, 340),
    ('pol_candelabra', [(408,890),(456,890),(450,1175),(396,1180)], 110, 640), ('pol_sibille', [(228,648),(430,682),(428,728),(218,712)], 420, 110), ('pol_cornice', [(425,598),(742,592),(735,632),(432,640)], 640, 84)]: C[n] = ('polittico', P, w, h)
C['fasolo'] = ('fasolo', [(57,60),(1875,60),(1875,2394),(57,2394)], 620, 796)
k = 2.4
for n, f, P, w, h in [('pul_predica', 'pulpito_3', [(190,290),(585,240),(580,860),(145,905)], 520, 620), ('pul_evangelista', 'pulpito_1', [(108,285),(222,215),(222,560),(92,605)], 380, 620), ('pul_cariatide', 'pulpito_1', [(222,138),(362,143),(338,560),(222,562)], 220, 640),
    ('pul_tamburo', 'pulpito_2', [(60,60),(325,5),(325,262),(75,312)], 420, 300), ('pul_foglie', 'pulpito_1', [(262,592),(715,628),(690,668),(270,655)], 720, 90), ('pul_iscrizione', 'pulpito_1', [(365,92),(712,142),(710,178),(365,150)], 720, 80), ('pul_putto', 'pulpito_2', [(225,505),(515,505),(515,1040),(225,1040)], 420, 760)]: C[n] = (f, [(x*k, y*k) for x, y in P], w, h)
C['transenna'] = ('fonte', [(213,748),(706,748),(706,1045),(213,1013)], 520, 280); C['fonte_vasca'] = ('fonte', [(597,440),(1285,440),(1285,752),(597,752)], 640, 290); C['crocifisso'] = ('crocifisso', [(60,60),(1880,60),(1880,2300),(60,2300)], 840, 1034)

def carica(f): return cv2.imread(os.path.join(Q, 'foto', f+'.jpg'))
def fai(n):
    f, P, w, h = C[n]; I = carica(f); a = cv2.warpPerspective(I, cv2.getPerspectiveTransform(np.float32(P), np.float32([(0,0),(w,0),(w,h),(0,h)])), (w, h), flags=cv2.INTER_AREA).astype(np.float32)/255
    if n.startswith('coro_') or n.startswith('pul') or n in ('transenna', 'fonte_vasca'):      # esposizione: toglie la macchia di luce del faretto
        L = a.mean(2); m = cv2.GaussianBlur(L, (0, 0), w*.22); t = .30 if n[0] == 'c' else .58; a = a*np.clip(t/(m[..., None]+.03), .45, 2.6 if n[0] == 'c' else 3.2)
        if n[0] == 'c': a = a/(1+.35*np.maximum(a-.75, 0)); a *= np.array([.92, .90, .88])
        else: g = a.mean(2, keepdims=True); a = (g*.82+a*.18)*np.array([.93, .98, 1.02])
    a = np.clip(a, 0, 1); cv2.imwrite(os.path.join(D, n+'.png'), (a*255+.5).astype(np.uint8)); return a
if __name__ == '__main__':
    for n in C: fai(n)
    cr = json.load(open(os.path.join(Q, 'foto', 'crediti.json'))); cr = {c['file'][:-4]: c for c in cr}
    json.dump([dict(file=n+'.png', da=C[n][0]+'.jpg', titolo=cr[C[n][0]]['titolo'], autore=cr[C[n][0]]['autore'], licenza=cr[C[n][0]]['licenza'], url_licenza=cr[C[n][0]]['url_licenza'], modifiche='ritaglio, raddrizzamento prospettico, correzione di esposizione') for n in C], open(os.path.join(D, 'crediti.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(C), 'derivate')
