"""Finestre e scuri: qui solo posizione, misure e apertura; la geometria la costruisce web/src/infissi.js attorno a chi guarda (grado I).
Persiane a stecche mai: a Savona nel 1525 non c'erano ancora. Scuri a doghe, impannate, vetri a piombo nelle case agiate."""
import math, os, random
import numpy as np
VOCI = []
def _seme(p): return int(abs(p[0]*131+p[1]*977+p[2]*613)*10) % 30000
def voce(p, n, w, h, tipo, col=0, apre=0.): VOCI.append([round(p[0]*100), round(p[1]*100), round(p[2]*100), round(math.atan2(n[1], n[0])*1e4), round(w*1e3), round(h*1e3), tipo+16*col, round(apre*1e4), _seme(p)])
def finestra(F, o, n):
    """dopo muro(): telaio nel vano. Prima di muro() va chiamata vetri(), che dice al materiale stanza se la finestra ha il telaio"""
    t = {'vetro': 0, 'tela': 3, 'legno': 4}.get(o['fondo'])
    if t is None or (t == 0 and o.get('inf') in (.3, .8)): return
    p = F((o['s0']+o['s1'])/2, o['y0'], -o['prof']+.004); voce(p, n, o['s1']-o['s0'], o['ys']-o['y0'], t, _seme(p) % 5)
def vetri(o, k):
    if o['fondo'] == 'vetro': o['inf'] = (.9 if k > .12 else .8) if o.get('ricco') else (.5 if k > .5 else .3)
def scuro(F, s, y, w, h, n, col, R):
    """anta esterna incernierata in s, larga |w| (segno: verso il vano), quasi sempre aperta contro il muro"""
    d = np.subtract(F(1, 0, 0), F(0, 0, 0)); v = 1 if d[0]*-n[1]+d[2]*n[0] > 0 else -1; a = R.random(); voce(F(s, y, .050), n, w*v, h, 2, col, math.pi-(R.uniform(.25, .9) if a < .16 else R.uniform(.01, .07)))
def salva(): np.array(VOCI, np.int32).tofile(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'data', 'infissi.bin')); print('infissi', len(VOCI))
