"""La partitura del gioco: spezzoni di 8 battute in 6/8 che si agganciano in qualunque ordine. Composizione originale.
Regole che li rendono compatibili: stesso tempo (108 battiti), stesso ambito (re minore, coi modi vicini), solo note della scala (niente do diesis ne' si naturale: un la maggiore seguito da un fa suona come un cambio di tono), accordo aperto (do o la minore) alla quarta e all'ottava battuta.
Il fondo e' comune a tutta la fase (arpa, archi, basso pizzicato; in missione anche tamburi e ostinato) e ogni strumento sta sempre nello stesso posto: da uno spezzone all'altro cambia chi canta, non la stanza.
Ogni file ha un battito di levare prima e la coda del riverbero dopo: chi suona li sovrappone, e la giuntura non si sente.
Uso: python spezzoni.py CARTELLA_CAMPIONI USCITA [nomi...]"""
import sys, os, re, json, zlib, wave, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from strumenti import Banco, SR, NOTE
from scipy.signal import fftconvolve, butter, sosfilt
BPM = 108; OTT = 60/BPM/3; BAT = OTT*6; LEV = OTT*3; CODA = 2.6
Q = {'': (0, 4, 7), 'm': (0, 3, 7), 'sus': (0, 5, 7), '5': (0, 7, 12)}
def acc(s): m = re.match(r'([A-G][b#]?)(m|sus|5)?$', s); r = (NOTE[m[1][0]]+m[1].count('#')-m[1].count('b')) % 12; return r, [(r+x) % 12 for x in Q[m[2] or '']]
def mel(s):
    """'d5:2 e5:1 | r:3' -> [(ottavo, durata, nota)]; ogni battuta deve fare 6"""
    o = []; t = 0
    for i, b in enumerate(s.split('|')):
        n = 0
        for w in b.split():
            a, d = w.split(':'); d = float(d); q = re.match(r'([a-g])([b#]?)(\d)$', a)
            if q: o.append((t+n, d, 12*(int(q[3])+1)+NOTE[q[1].upper()]+(q[2] == '#')-(q[2] == 'b')))
            n += d
        assert abs(n-6) < 1e-6, (i, b, n); t += 6
    return o
POSTO = dict(arpa=-0.14, liuto=0.14, salterio=0.17, violini=-0.15, violini_c=-0.15, violino=-0.10, viole=-0.03, viole_c=-0.06, celli=0.10, celli_c=0.10, celli_p=0.07, basso=0.05, basso_p=0.05, corno=0.11, trombone=0.15, trombone_c=0.15, tromba=0.10, oboe=0.06, flauto=-0.06, flauto_c=-0.06, flauto_t=-0.06, flautino=0.04, campane=-0.05)
class Spezzone:
    def __init__(s, b, nome, giro, batt=8): s.b = b; s.g = np.random.default_rng(zlib.crc32(nome.encode())); s.nome = nome; s.A = [acc(a) for a in giro.split()]; s.batt = batt; assert len(s.A) == batt, nome; s.L = np.zeros((int((LEV+batt*BAT+CODA+1.5)*SR), 2)); s.K = np.zeros_like(s.L); s.canta = False; s.note = []; s.voci = s.conduci()
    def mix(s, y, t, pan, ant=0): i = int((LEV+t)*SR)-ant; y = y[max(0, -i):]; i = max(0, i); k = min(len(y), len(s.L)-i); D = s.K if s.canta else s.L; D[i:i+k, 0] += y[:k, 0]*min(1, 1.0-pan); D[i:i+k, 1] += y[:k, 1]*min(1, 1.0+pan)
    def suona(s, st, t, d, m, f, pan=0, ril=.22, um=.007): pan = POSTO.get(st, pan); y, ant = s.b.nota(st, m, max(.06, d*OTT), float(np.clip(f*s.g.uniform(.93, 1.05), .05, 1)), ril); s.mix(y, t*OTT+s.g.uniform(-um, um), pan, ant)
    def conduci(s):           # tre voci di mezzo che si muovono il meno possibile
        V = []; p = [57, 62, 65]
        for r, c in s.A:
            b = None
            for i in range(3):
                for o in range(4, 6):
                    v = sorted([12*o+c[i]+(0), 12*o+c[(i+1) % 3]+(12 if c[(i+1) % 3] < c[i] else 0), 12*o+c[(i+2) % 3]+(12 if c[(i+2) % 3] < c[i] else 0)]); k = sum(abs(x-y) for x, y in zip(v, p))+3*max(0, 53-v[0])+3*max(0, v[2]-72)
                    if b is None or k < b[0]: b = (k, v)
            V.append(b[1]); p = b[1]
        return V
    def fond(s, r, giu=36): return giu+(r-giu) % 12
    # -- parti
    def canto(s, st, m, f=.6, pan=0, ott=0, legato=1.05, da=0, a=99, peso=1):
        N = [(t, d, n) for t, d, n in mel(m) if da <= t < a]
        s.canta = True
        for t, d, n in N:
            if peso: s.note.append((t, d, n+ott))
            forte = 1.08 if t % 3 == 0 else .93; s.suona(st, t, d*legato, n+ott, f*forte*(1+.05*np.sin(np.pi*(t % 24)/24)), pan, .12 if d <= 1 else .26)
        s.canta = False
    def terza(s, st, m, f, pan, ott=0):        # seconda voce sotto il canto, sempre nota dell'accordo sui tempi forti
        for t, d, n in mel(m):
            c = s.A[int(t//6)][1]; k = next(x for x in range(n+ott-3, n+ott-12, -1) if x % 12 in c); s.suona(st, t, d*1.05, k, f, pan, .2)
    def tappeto(s, f=.4, strum=('celli', 'viole', 'viole'), pan=(.25, -.1, -.3), ott=0, bat=None):
        for i, v in enumerate(s.voci):
            if bat and i not in bat: continue
            for st, m, p in zip(strum, v, pan): s.suona(st, i*6, 6.2, m+ott, f, p, 1.1 if i == s.batt-1 else .55, .015)
    def basso(s, st='basso_p', f=.5, fig=((0, 3, 0), (3, 3, 7)), giu=36, pan=.12):
        for i, (r, c) in enumerate(s.A):
            for t, d, q in fig: s.suona(st, i*6+t, d, s.fond(r, giu)+q, f*(1 if t == 0 else .85), pan, .2)
    def arpeggio(s, st='arpa', f=.4, fig=(0, 1, 2, 3, 2, 1), pan=-.25, ott=0, suono=5, bat=None):
        for i, (v, (r, c)) in enumerate(zip(s.voci, s.A)):
            if bat and i not in bat: continue
            S = [v[0]-12 if v[0] > 60 else v[0], v[1], v[2], v[0]+12, v[1]+12, v[2]+12]
            for k, q in enumerate(fig):
                if q is not None: s.suona(st, i*6+k*6/len(fig), suono, S[q]+ott, f*(1.1 if k == 0 else .9), pan, .5)
    def cuci(s, f=.4):
        r, c = s.A[-1]; su = (67, 69, 72) if r == 0 else (64, 67, 69)
        for k, m in enumerate(su): s.suona('arpa', s.batt*6-3+k, 4, m, f*(.85+.1*k), ril=.6)
        s.suona('basso_p', s.batt*6-1, 1, 40 if r == 0 else 43, f*.9)
    def ostinato(s, f=.5, fig=(0, 9, 2, 0, 2, 1), strum='celli_c', pan=.2, giu=50, bat=None):     # 9 = pausa
        for i, (r, c) in enumerate(s.A):
            if bat and i not in bat: continue
            R = s.fond(r, giu); S = sorted([R]+[R+(x-R) % 12 for x in c if x != r])
            for k, q in enumerate(fig):
                if q < 9: s.suona(strum, i*6+k, .8, S[q % 3]+12*(q//3), f*(1.15 if k % 3 == 0 else .85), pan, .12, .004)
    def colpi(s, st, fig, f=.5, pan=0, bat=None, rate=1.):
        """fig = 6 (o 12, 48) caratteri: X forte, x medio, . piano, - pausa"""
        F = {'X': 1., 'x': .68, '.': .38}
        for i in range(s.batt*6):
            c = fig[i % len(fig)]
            if c in F and (not bat or i//6 in bat): s.mix(s.b.colpo(st, F[c]*f*s.g.uniform(.92, 1.05), rate*s.g.uniform(.985, 1.015)), i*OTT+s.g.uniform(-.004, .004), pan)
    def fuori(s, liv, um=.30, sec=1.9):
        k = int(SR*2.6); g = np.random.default_rng(7); t = np.arange(k)/SR; r = g.standard_normal((k, 2)); fil = lambda x, f, q: sosfilt(butter(2, f, q, fs=SR, output='sos'), x, axis=0)
        r = fil(r, 5200, 'lowpass')*np.exp(-t*6.9/sec)[:, None]*.35+fil(r, 1700, 'lowpass')*np.exp(-t*6.9/(sec*1.15))[:, None]; r = fil(r, 170, 'highpass'); r[:int(.014*SR)] = 0
        for q in range(9): i = int(SR*(.011+.007*q+.003*g.random())); r[i, q % 2] += 2.6*.8**q
        r /= np.sqrt((r**2).sum(0)); s.eq = None
        if s.K.any():         # il canto sta un poco sopra l'accompagnamento, misurato dove l'orecchio lo cerca e solo mentre canta
            a, b = (fil(fil(v, 350, 'highpass'), 4200, 'lowpass')**2 for v in (s.K, s.L)); q = 11025; a, b = (np.add.reduceat(v.sum(1), np.arange(0, len(v), q)) for v in (a, b)); w = a > a.max()*.08; s.eq = 10*np.log10(a[w].sum()/(b[w].sum()+1e-9)); s.L = s.L+s.K*np.clip(10**((s.sopra-s.eq)/20), .4, 2.6)
        x = fil(s.L, 38, 'highpass'); w = np.stack([fftconvolve(x[:, c], r[:, c])[:len(x)] for c in (0, 1)], 1); y = x+um*w; n = int((LEV+s.batt*BAT+CODA)*SR); y = y[:n]
        corpo = y[int(LEV*SR):int((LEV+s.batt*BAT)*SR)]; e = np.array([(fil(corpo, 150, 'highpass')[i:i+17640]**2).mean() for i in range(0, len(corpo)-17639, 8820)]); e = np.sqrt(e[e > e.max()*.03].mean()); y = y*liv/e
        c = .72; a = np.abs(y); y = np.where(a > c, np.sign(y)*(c+(1-c)*np.tanh((a-c)/(1-c))*.9), y); j = int(1.2*SR); y[-j:] *= (np.cos(np.linspace(0, np.pi, j))*.5+.5)[:, None]; return y
# ---------------------------------------------------------------- i temi
T = dict(
 t1='d5:3 a4:2 d5:1 | e5:3 c5:2 d5:1 | f5:2 e5:1 d5:2 f5:1 | e5:6 | d5:3 a4:2 d5:1 | f5:2 g5:1 a5:3 | g5:2 f5:1 d5:2 f5:1 | e5:6',
 t2='a4:2 c5:1 f5:3 | e5:2 d5:1 c5:3 | d5:2 e5:1 f5:2 d5:1 | e5:3 c5:3 | d5:2 c5:1 bb4:3 | a4:2 bb4:1 c5:3 | bb4:2 c5:1 d5:2 bb4:1 | c5:6',
 t3='d5:2 e5:1 f5:2 e5:1 | d5:2 a4:1 a4:2 c5:1 | e5:2 f5:1 g5:2 f5:1 | e5:2 c5:1 c5:3 | d5:2 e5:1 f5:2 g5:1 | a5:2 f5:1 d5:3 | g5:1 f5:1 e5:1 c5:2 d5:1 | e5:3 a4:3',
 t4='a5:4 g5:1 f5:1 | g5:4 f5:1 e5:1 | f5:3 a5:3 | g5:6 | f5:4 e5:1 d5:1 | c5:3 a4:3 | bb4:2 c5:1 d5:3 | e5:6',
 t5='d4:5 e4:1 | f4:3 a4:3 | bb4:4 a4:1 f4:1 | g4:6 | bb4:4 a4:1 g4:1 | f4:3 a4:3 | bb4:3 f4:3 | e4:6',
 t6='d5:2 a5:1 a5:3 | g5:2 e5:1 c5:3 | f5:2 c5:1 a4:2 c5:1 | e5:2 d5:1 c5:3 | d5:2 f5:1 bb5:3 | g5:2 a5:1 c6:2 g5:1 | a5:4 g5:1 f5:1 | e5:6',
 t7='f5:1 e5:1 d5:1 a4:3 | e5:1 d5:1 c5:1 a4:3 | d5:1 c5:1 bb4:1 f4:2 g4:1 | g4:3 c5:3 | bb4:1 c5:1 d5:1 g5:3 | f5:1 e5:1 d5:1 a4:2 d5:1 | bb4:2 d5:1 f5:2 d5:1 | c5:3 e5:3',
 t8='c5:2 f5:1 a5:3 | g5:2 f5:1 e5:3 | d5:2 g5:1 bb5:2 g5:1 | a5:4 e5:2 | f5:2 g5:1 f5:2 d5:1 | c5:2 f5:1 a5:3 | g5:2 a5:1 bb5:2 g5:1 | g5:4 e5:2',
 m1='d5:1 d5:1 a4:1 d5:2 e5:1 | f5:1 e5:1 d5:1 a4:3 | bb4:1 d5:1 f5:1 f5:2 d5:1 | e5:2 d5:1 c5:3 | d5:1 d5:1 a4:1 d5:2 e5:1 | f5:2 g5:1 a5:3 | bb5:1 a5:1 g5:1 d5:2 g5:1 | a5:3 e5:3',
 m2='a4:3 d5:3 | g4:3 e5:3 | f4:3 d5:3 | e4:3 c5:3 | f5:3 d5:3 | e5:3 g5:3 | f5:3 bb4:3 | c5:3 e5:3',
 m3='d5:2 d5:1 f5:2 d5:1 | d5:2 c5:1 bb4:3 | a4:2 d5:1 f5:2 a5:1 | g5:3 e5:3 | d5:2 d5:1 f5:2 d5:1 | f5:2 g5:1 bb5:3 | a5:2 g5:1 f5:2 d5:1 | e5:2 d5:1 c5:3',
 m4='a5:1 g5:1 e5:1 f5:1 e5:1 d5:1 | a4:1 d5:1 e5:1 f5:3 | g5:1 f5:1 d5:1 e5:1 d5:1 c5:1 | g4:1 c5:1 d5:1 e5:3 | a5:1 g5:1 e5:1 f5:1 e5:1 d5:1 | a4:1 d5:1 f5:1 a5:3 | g5:1 f5:1 d5:1 e5:1 f5:1 g5:1 | a5:3 a4:3',
 m5='f5:3 c5:2 f5:1 | g5:3 e5:3 | bb5:3 g5:2 d5:1 | c5:3 e5:3 | bb5:3 f5:2 d5:1 | c5:3 f5:2 a5:1 | g5:3 d5:3 | e5:2 d5:1 c5:3',
 m6='bb4:2 d5:1 f5:3 | e5:2 d5:1 c5:3 | d5:2 e5:1 f5:2 g5:1 | a5:3 e5:3 | bb5:2 a5:1 f5:3 | g5:2 f5:1 e5:3 | f5:2 e5:1 c5:2 f5:1 | e5:3 c5:3',
 m7='d5:2 f5:2 a5:2 | e5:2 c5:2 a4:2 | bb4:2 d5:2 f5:2 | e5:4 c5:2 | g5:2 d5:2 bb4:2 | a4:2 d5:2 f5:2 | e5:2 a5:2 c5:2 | e5:4 a4:2',
 m8='a4:1 d5:1 f5:1 a5:3 | bb5:1 a5:1 g5:1 d5:3 | f5:1 g5:1 f5:1 d5:2 f5:1 | g5:1 f5:1 e5:1 c5:3 | a4:1 d5:1 f5:1 a5:2 d6:1 | d6:2 bb5:1 g5:3 | d6:2 bb5:1 f5:3 | g5:3 e5:3')
def fondo(z, f=1., arpa=(0, 1, 2, 3, 2, 1), pieno=1.):      # il fondo comune dell'esplorazione
    z.tappeto(.36*pieno*f); z.basso('basso_p', .5*f); z.arpeggio('arpa', .42*f, arpa); z.cuci(.40*f)
def esplora1(z):   fondo(z); z.canto('flauto', T['t1'], .62); z.canto('viole', T['t1'], .42, 0, -12, da=24, peso=0)
def esplora2(z):   fondo(z, 1., (0, 2, 3, 1, 3, 2)); z.canto('corno', T['t2'], .60, 0, -12); z.canto('flauto', T['t2'], .45, da=24, peso=0)
def esplora3(z):   fondo(z, .9); z.arpeggio('liuto', .42, (0, 2, 1, 0, 3, 2), suono=3); z.canto('flauto', T['t3'], .55); z.canto('salterio', T['t3'], .35, 0, 12, peso=0); z.colpi('tamburino_m', 'x-.x-.', .30, .15)
def esplora4(z):   fondo(z, 1., (0, 1, 2, 3, 4, 3), 1.1); z.canto('violini', T['t4'], .58); z.canto('flauto', T['t4'], .42, peso=0)
def esplora5(z):   fondo(z, .95); z.canto('celli', T['t5'], .62); z.canto('flauto_t', T['t5'], .40, 0, 12, da=24, peso=0)
def esplora6(z):   fondo(z); z.canto('corno', T['t6'], .60, 0, -12, da=0, a=12); z.canto('flauto', T['t6'], .6, da=12, a=24); z.canto('corno', T['t6'], .60, 0, -12, da=24, a=36); z.canto('flauto', T['t6'], .62, da=36)
def esplora7(z):   fondo(z, .95); z.canto('flauto', T['t7'], .56, 0, 0, .8); z.canto('liuto', T['t7'], .45, 0, -12, 1.6, peso=0); z.colpi('tamburino_m', 'x--.-.', .26, -.1)
def esplora8(z):   fondo(z, 1.05, (0, 1, 2, 3, 4, 3), 1.2); z.canto('violini', T['t8'], .64); z.canto('corno', T['t8'], .5, 0, -12, peso=0)
def quieto1(z):    fondo(z, .72, (0, None, 2, 3, None, 1)); z.canto('flauto', 'r:6 | r:3 a4:2 d5:1 | e5:6 | r:6 | r:6 | c5:3 a4:2 c5:1 | d5:6 | r:6', .45)
def quieto2(z):    fondo(z, .72, (0, None, 2, 1, None, 3)); z.canto('violini', 'r:6 | r:6 | f5:3 e5:2 d5:1 | e5:6 | r:6 | r:6 | bb4:3 d5:3 | c5:6', .36)
def quieto3(z):    fondo(z, .72, (0, None, 2, 3, None, 1)); z.canto('celli', 'd4:6 | r:6 | f4:3 d4:3 | e4:6 | r:6 | a3:3 c4:3 | bb3:4 d4:2 | e4:6', .42)
def quieto4(z):    fondo(z, .72, (0, None, 2, 1, None, 3)); z.canto('flauto', 'a4:2 d5:1 d5:3 | r:6 | r:6 | c5:4 d5:2 | f5:3 c5:3 | r:6 | r:6 | e5:6', .42)
def cima1(z):      fondo(z, 1.1, (0, 1, 2, 3, 4, 5), 1.3); z.canto('violini', T['t8'], .60); z.canto('flauto', T['t8'], .5, peso=0)
def cima2(z):      fondo(z, 1.1, (0, 1, 2, 3, 4, 3), 1.3); z.canto('corno', T['t2'], .62, 0, -12); z.canto('violini', 'f5:6 | g5:6 | f5:6 | e5:6 | f5:6 | f5:6 | g5:6 | g5:6', .42, peso=0)
def tamb(z, k=0, f=1.):      # il tamburo grande non cambia mai, cambia quello che gli risponde sopra
    z.colpi('tamburo', 'X--x-.X--xx-', .62*f); z.colpi('tamburino', ('x-.x-x', 'x--x-x', '-.x-.x', '-x--x-')[k], .38*f, .25); z.colpi('sonagli', '---x--', .28*f, -.3); z.colpi('grancassa', 'x-----------', .42*f)
def corsa(z, k=0, f=1., fig=(0, 9, 2, 0, 2, 1)):      # il fondo comune delle missioni
    tamb(z, k, f); z.tappeto(.34); z.ostinato(.62, fig); z.ostinato(.42, (2, 9, 1, 2, 1, 0), 'viole_c', giu=57); z.basso('basso_p', .7); z.cuci(.42)
def missione1(z):  corsa(z); z.canto('violini', T['m1'], .66, legato=.95); z.canto('oboe', T['m1'], .45, peso=0)
def missione2(z):  corsa(z, 1); z.canto('corno', T['m2'], .72); z.canto('violini', T['m2'], .45, da=24, peso=0)
def missione3(z):  corsa(z, 2, 1., (0, 9, 2, 0, 0, 1)); z.canto('viole', T['m3'], .62, 0, -12); z.canto('violini', T['m3'], .62, peso=0)
def missione4(z):  corsa(z, 3); z.canto('violini_c', T['m4'], .62); z.canto('flauto_c', T['m4'], .55, peso=0)
def missione5(z):  corsa(z); z.canto('corno', T['m5'], .75, 0, -12); z.canto('violini', T['m5'], .6, da=24, peso=0)
def missione6(z):  corsa(z, 1); z.canto('violini', T['m6'], .60); z.canto('oboe', T['m6'], .5, peso=0); z.terza('viole', T['m6'], .45, .1)
def missione7(z):  corsa(z, 2); z.canto('violini', T['m7'], .66, legato=.9); z.canto('corno', T['m7'], .5, 0, -12, peso=0)
def missione8(z):  corsa(z, 3, 1.05, (0, 2, 3, 0, 2, 1)); z.canto('violini', T['m8'], .68, legato=.95); z.canto('corno', T['m8'], .45, 0, -12, da=24, peso=0)
def ritmo1(z):     z.colpi('tamburo', 'X--x-.X--x-xX--x-.X-xx-.', .50); z.colpi('tamburino_m', 'x-.x-.', .40, .25); z.colpi('sonagli', '---x--', .30, -.3); z.colpi('sonagli', '--.--.', .24, .3)
def ritmo2(z):     z.colpi('tamburo_m', 'X-.x--X-.x-.', .52); z.colpi('tamburino', '-.x-.x', .36, .25); z.colpi('sonagli_s', 'x-----', .34, -.3); z.colpi('sonagli', '---x-.', .30, .2)
def torre(z):      # si e' disegnato un pezzo di mappa
    z.colpi('piatto', '-'*8+'X'+'-'*15, .5, .2); z.colpi('grancassa', 'x-----X-----X-----------', .7); z.tappeto(.62, ('trombone', 'corno', 'viole')); z.basso('basso', .6, ((0, 6, 0),)); z.canto('corno', 'f5:1 d5:1 f5:1 bb5:3 | g5:1 e5:1 g5:1 c6:3 | c6:6 | r:6', .72, .2, -12); z.canto('violini', 'f5:1 d5:1 f5:1 bb5:3 | g5:1 e5:1 g5:1 c6:3 | c6:6 | r:6', .74, -.3, peso=0); z.canto('flautino', 'r:6 | r:6 | r:1 a5:1 c6:1 f6:3 | r:6', .5, .1); z.arpeggio('arpa', .6, (0, 1, 2, 3, 4, 5), .3); z.canto('campane', 'r:6 | r:6 | c4:6 | r:6', .5, -.1, peso=0)
def consegna(z):   z.tappeto(.5, ('celli', 'corno', 'viole')); z.basso('basso_p', .7); z.arpeggio('arpa', .55, (0, 1, 2, 3, 4, 5), .3); z.canto('flautino', 'd5:1 f5:1 a5:1 bb5:3 | g5:1 a5:1 bb5:1 c6:3 | c6:6', .56, .1); z.canto('violini', 'd5:1 f5:1 a5:1 bb5:3 | g5:1 a5:1 bb5:1 c6:3 | a5:6', .62, -.3, peso=0); z.colpi('sonagli', 'x-xX--x-xX--X-----', .5, .2); z.colpi('tamburo', 'X-----X-----X-----', .55)
def tardi(z):      z.arpeggio('liuto', .5, (0, 1, 2, 3, 2, 1), -.2); z.tappeto(.3); z.canto('flauto_t', 'c5:2 d5:1 e5:2 c5:1 | d5:6 | r:6', .55, .15)
def via(z):        z.colpi('tamburo', 'X-xX-xX.x.xX', .8); z.colpi('grancassa', 'X-----X-----', .7); z.basso('trombone', .62, ((0, 2.5, 0), (3, 2.5, 7)), 38, .25); z.ostinato(.7, (0, 0, 2, 0, 2, 3)); z.canto('corno', 'a4:1 a4:1 a4:1 d5:3 | e5:1 e5:1 e5:1 g5:3', .8, .2)
def finale(z):     # tutta la mappa e' disegnata
    m = 'd5:3 a4:2 d5:1 | e5:3 c5:2 d5:1 | f5:2 e5:1 d5:2 f5:1 | e5:3 g5:3 | bb5:3 f5:2 bb5:1 | c6:3 g5:2 bb5:1 | c6:6 | r:6'; tamb(z, 0, 1.); z.colpi('piatto', '-'*32+'X'+'-'*15, .5, .2); z.tappeto(.66, ('trombone', 'corno', 'viole')); z.basso('basso', .62, ((0, 6, 0),)); z.arpeggio('arpa', .6, (0, 1, 2, 3, 4, 5), .3); z.canto('violini', m, .8, -.3); z.canto('corno', m, .7, .2, -12, peso=0); z.canto('flautino', m, .42, .1, peso=0); z.canto('campane', 'r:6 | r:6 | r:6 | r:6 | r:6 | r:6 | c4:6 | r:6', .5, -.1, peso=0)
P = {   # nome: (giro, funzione, livello, fase)
 'esplora1': ('Dm C Bb C Dm F Gm Am', esplora1, .090), 'esplora2': ('F C Dm Am Bb F Gm C', esplora2, .090), 'esplora3': ('Dm Dm C C Dm Dm C Am', esplora3, .088), 'esplora4': ('Dm C Dm C Bb F Gm Am', esplora4, .092), 'esplora5': ('Dm Dm Bb C Gm Dm Bb C', esplora5, .086), 'esplora6': ('Dm C F C Bb C Dm Am', esplora6, .090), 'esplora7': ('Dm Am Bb C Gm Dm Bb C', esplora7, .088), 'esplora8': ('F C Gm Am Bb F Gm C', esplora8, .096),
 'quieto1': ('Dm Dm C C F F Gm Am', quieto1, .056), 'quieto2': ('Dm Am Bb C Dm F Gm C', quieto2, .056), 'quieto3': ('Dm Bb Dm C F Am Gm Am', quieto3, .056), 'quieto4': ('Dm Bb Dm C F C Bb Am', quieto4, .056), 'cima1': ('F C Gm Am Bb F Gm C', cima1, .092), 'cima2': ('F C Dm Am Bb F Gm C', cima2, .092),
 'missione1': ('Dm Dm Bb C Dm Dm Gm Am', missione1, .116), 'missione2': ('Dm C Bb Am Dm C Bb C', missione2, .116), 'missione3': ('Dm Bb Dm C Dm Bb Dm C', missione3, .116), 'missione4': ('Dm Dm C C Dm Dm C Am', missione4, .114), 'missione5': ('F C Gm C Bb F Gm C', missione5, .118), 'missione6': ('Bb C Dm Am Bb C F Am', missione6, .116), 'missione7': ('Dm Am Bb C Gm Dm Am Am', missione7, .116), 'missione8': ('Dm Gm Bb C Dm Gm Bb C', missione8, .119),
 'ritmo1': ('Dm '*8, ritmo1, .048), 'ritmo2': ('Dm '*8, ritmo2, .048), 'torre': ('Bb C F F', torre, .120), 'consegna': ('Bb C F', consegna, .112), 'tardi': ('C Dm Dm', tardi, .075), 'via': ('Dm C', via, .125), 'finale': ('Dm C Bb C Bb C F F', finale, .125)}
def fai(b, n): g, f, liv = P[n]; z = Spezzone(b, n, g.strip(), len(g.split())); z.sopra = 1.5 if n[:4] in ('miss', 'via', 'fina', 'torr') else 3.; f(z); return z, z.fuori(liv)
def scrivi(p, y): w = wave.open(p, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1)*32767).astype('<i2').tobytes()); w.close()
def controlla(z):     # note del canto sui tempi forti fuori dall'accordo
    return [f"b{int(t//6)+1}.{int(t%6)} {'C C# D Eb E F F# G G# A Bb B'.split()[m % 12]}" for t, d, m in z.note if t % 3 == 0 and m % 12 not in z.A[int(t//6)][1]]
NOTA = lambda z: [int(min(z.note)[2]), int(max(z.note)[2])] if z.note else [69, 69]      # prima e ultima nota del canto: il gioco preferisce passaggi vicini
if __name__ == '__main__':
    b = Banco(sys.argv[1]); os.makedirs(sys.argv[2], exist_ok=True)
    for n in sys.argv[3:] or P:
        z, y = fai(b, n); scrivi(os.path.join(sys.argv[2], n+'.wav'), y); print(f"{n:10s} {len(y)/SR:5.1f}s picco {np.abs(y).max():.2f} medio {np.sqrt((y**2).mean()):.3f}  canto era {z.eq if z.eq is not None else 0:+.1f} dB  fuori accordo: {' '.join(controlla(z)) or '-'}", flush=True)
