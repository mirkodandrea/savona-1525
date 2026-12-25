"""Banco di strumenti veri per la musica del gioco: campioni CC0 di Versilian Studios (VSCO 2 CE e VCSL).
Ogni campione viene accordato misurandone l'altezza (i nomi dei file non concordano sull'ottava) e ripulito del silenzio iniziale."""
import os, re, glob, numpy as np
from scipy.io import wavfile
from scipy.ndimage import map_coordinates
SR = 44100; NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}; hz = lambda m: 440*2**((m-69)/12)
VS, VC = 'VSCO-2-CE/', 'VCSL/'; AE = VC+'Aerophones/Edge-blown_Aerophones/Baroque_'
# nome: cartella, ottava da aggiungere (None = si misura), intervallo dell'ambito, livello
CART = {'violini': VS+'Strings/Violin_Section/susVib', 'violini_c': VS+'Strings/Violin_Section/Spic', 'viole': VS+'Strings/Viola_Section/susvib', 'viole_c': VS+'Strings/Viola_Section/spic', 'celli': VS+'Strings/Cello_Section/susvib', 'celli_c': VS+'Strings/Cello_Section/spic', 'celli_p': VS+'Strings/Cello_Section/pizzT', 'basso': VS+'Strings/Solo_Contrabass/SusVib', 'basso_p': VS+'Strings/Solo_Contrabass/Pizz', 'corno': VS+'Brass/F_Horn/sus', 'corno_c': VS+'Brass/F_Horn/stac', 'tromba': VS+'Brass/Trumpet/sus', 'trombone': VS+'Brass/Tenor_Trombone/sus', 'trombone_c': VS+'Brass/Tenor_Trombone/stac', 'oboe': VS+'Woodwinds/Oboe/Vib', 'violino': VS+'Strings/Solo_Violin/Arco_Vib',
        'flauto': AE+'Alto_Recorder/SusVib', 'flauto_c': AE+'Alto_Recorder/Staccato', 'flauto_t': AE+'Tenor_Recorder/SusVib', 'flautino': AE+'Soprano_Recorder/Sustain', 'flautino_c': AE+'Soprano_Recorder/Staccato', 'arpa': VC+'Chordophones/Composite_Chordophones/Folk_Harp', 'liuto': VC+'Chordophones/Composite_Chordophones/Strumstick/Finger', 'salterio': VC+'Chordophones/Zithers/Psaltery,_Bowed_and_Plucked/Pluck', 'campane': VC+'Idiophones/Struck_Idiophones/Tubular_Bells_1'}
PERC = {'tamburo': (VC+'Membranophones/Struck_Membranophones/Frame_Drum', 'HDrumL_Hit_'), 'tamburo_m': (VC+'Membranophones/Struck_Membranophones/Frame_Drum', 'HDrumL_HitMuted'), 'tamburino': (VC+'Membranophones/Struck_Membranophones/Frame_Drum', 'HDrumS_Hit_'), 'tamburino_m': (VC+'Membranophones/Struck_Membranophones/Frame_Drum', 'HDrumS_HitMuted'), 'sonagli': (VC+'Idiophones/Struck_Idiophones/Tambourine_1', 'Tamb1_Hit'), 'sonagli_s': (VC+'Idiophones/Struck_Idiophones/Tambourine_1', 'Tamb1_Shake'), 'rullante': (VC+'Membranophones/Struck_Membranophones/Snare_Drum,_Rope_Tension/Low', 'RopeSnare_low_ns'), 'grancassa': (VC+'Membranophones/Struck_Membranophones/Bass_Drum_2', 'bassdrum_hit'), 'piatto': (VC+'Idiophones/Struck_Idiophones/Suspended_Cymbal_1', 'susCymb1_cresc_2s')}
def leggi(p):
    sr, x = wavfile.read(p); x = x.astype(np.float64)/(2**31 if x.dtype == np.int32 else 2**15 if x.dtype == np.int16 else 1)
    if x.ndim == 1: x = np.stack([x, x], 1)
    x = x[:int(sr*11), :2]
    if sr != SR: x = map_coordinates(x, np.stack(np.meshgrid(np.arange(0, len(x)-1, sr/SR), [0, 1], indexing='ij')), order=1)
    e = np.abs(x).max(1); pk = e.max()+1e-12; x = x[max(0, int(np.argmax(e > pk*.02))-60):].copy(); x[:80] *= np.linspace(0, 1, 80)[:, None]**2; return x      # niente schiocco se il file parte a suono gia' iniziato
def altezza(x, pc):
    """altezza vera (midi con decimali) fra quelle con lo stesso nome. L'ottava giusta e' la piu' bassa che ha armoniche dispari proprie; il fine si legge dalle armoniche piu' forti"""
    m = x.mean(1); e = np.convolve(np.abs(m), np.ones(2000)/2000, 'same'); i = max(0, min(int(np.argmax(e > e.max()*.5))+1200, len(m)-22050)); s = m[i:i+22050]; s = s*np.hanning(len(s)); K = 1 << 18; F = np.abs(np.fft.rfft(s, K)); tocca = lambda f: (lambda a, b: (F[a:b].max(), a+int(np.argmax(F[a:b]))))(int(f*2**(-.55/12)*K/SR), int(f*2**(.55/12)*K/SR)+2)
    for o in range(0, 9):
        c = 12*(o+1)+pc
        if not 26 <= c <= 103: continue
        H = [tocca(hz(c)*h) for h in range(1, 13) if hz(c)*h < 9000]; E = np.array([a*a for a, _ in H])
        if E[::2].sum() < .04*E.sum() or E.sum() < .1*(F**2).max(): continue
        w = E/E.sum(); d = [12*np.log2(k*SR/K/(hz(c)*(h+1))) for h, (_, k) in enumerate(H)]; k = int(np.argmax(E)); return c+d[k], float(w[k])
    return float(pc+60), 0.
class Banco:
    def __init__(s, base): s.base = base; s.c = {}; s.p = {}; s.g = np.random.default_rng(1525); s.giro = {}
    def carica(s, n):
        if n in s.c: return s.c[n]
        L = []
        for f in sorted(glob.glob(os.path.join(s.base, glob.escape(CART[n]), '*.wav'))):
            q = re.findall(r'_([A-G])(#?)(-?\d)(?=[_.])', os.path.basename(f))
            if not q: continue
            pc = (NOTE[q[-1][0]]+(q[-1][1] == '#')) % 12; x = leggi(f); m, v = altezza(x, pc) if n != 'campane' else (12*(int(q[-1][2])+1)+pc, 1); e = np.abs(x).max(1); r = np.convolve(np.abs(x.mean(1)), np.ones(800)/800, 'same')
            if e.max() < 1e-4 or len(x) < 3000: continue
            L.append(dict(f=os.path.basename(f), x=x, m=m, v=v, forza=np.sqrt((x[:SR]**2).mean()), at=int(np.argmax(r > r[:SR].max()*.45)), nome=12*(int(q[-1][2])+1)+pc))
        o = [round((l['m']-l['nome'])/12) for l in L]; k = max(set(o), key=o.count)       # l'ottava e' la stessa in tutta la cartella: decide la maggioranza
        for l, oo in zip(L, o):
            l['m'] = l['m']+12*(k-oo); g = l['m']-l['nome']-12*k; l['m'] -= g-np.clip(g, -.25, .25)      # oltre un quarto di semitono la misura non e' affidabile
            t = max(0, l['at']-int(.09*SR)); l['x'] = l['x'][t:].astype(np.float32); l['at'] -= t                 # gli archi che crescono piano entrano gia' avviati
            if t: q = int(.05*SR); l['x'][:q] *= np.linspace(0, 1, q, dtype=np.float32)[:, None]
        s.c[n] = L; s.ott = getattr(s, 'ott', {}); s.ott[n] = (k, o.count(k), len(o), [round(100*((l['m']-l['nome']+6) % 12-6)) for l in L]); return L
    def nota(s, n, m, dur, f, ril=.22, stacca=False):
        """nota intonata: campione piu' vicino, strato secondo la forza; torna (suono, anticipo dell'attacco in campioni)"""
        L = s.carica(n); d = min(abs(l['m']-m) for l in L); V = sorted((l for l in L if abs(l['m']-m) < d+.6), key=lambda l: l['forza']); k = min(len(V)-1, int(f*len(V))); l = V[k]
        gir = s.giro[(n, m)] = s.giro.get((n, m), 0)+1; al = [q for q in V if abs(q['forza']/l['forza']-1) < .3]; l = al[gir % len(al)]
        r = 2**((m-l['m'])/12); N = int(min((dur+ril)*SR, (len(l['x'])-4)/r)); t = np.arange(N)*r; i = t.astype(int); q = (t-i)[:, None]; x = l['x']; a, b, c, e = x[np.maximum(i-1, 0)], x[i], x[i+1], x[i+2]
        y = b+.5*q*(c-a+q*(2*a-5*b+4*c-e+q*(3*(b-c)+e-a))); y = y/(l['forza']+1e-9)*.1*(.25+.75*f)**1.5
        j = int(ril*SR); w = np.ones(N); w[-min(j, N):] = np.cos(np.linspace(0, np.pi/2, min(j, N)))**2; return y*w[:, None], min(int(l['at']/r), int(.10*SR))
    def colpo(s, n, f, rate=1.):
        if n not in s.p: d, pre = PERC[n]; s.p[n] = sorted((leggi(q) for q in glob.glob(os.path.join(s.base, glob.escape(d), pre+'*.wav'))), key=lambda x: np.abs(x).max()); assert s.p[n], n
        V = s.p[n]; k = min(len(V)-1, max(0, int(f*len(V)+s.g.uniform(-.8, .8)))); x = V[k]; x = x[:int(SR*2.6)]; y = x/np.abs(x).max()*.5*f
        if rate != 1: t = np.arange(0, len(y)-2, rate); i = t.astype(int); y = y[i]+(y[i+1]-y[i])*(t-i)[:, None]
        j = int(.2*SR); y = y.copy(); y[-j:] *= np.linspace(1, 0, j)[:, None]; return y
