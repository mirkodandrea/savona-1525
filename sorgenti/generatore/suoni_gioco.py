"""Suoni del gioco da registrazioni CC0 (vedi FONTI). Uso: python -I suoni_gioco.py CARTELLA_REGISTRAZIONI CARTELLA_USCITA
passi, atterraggi, stoffa e pietre stanno in un solo file (effetti.flac, tempi in effetti.json); brusio, chiacchiere, rondini e vento sono ad anello: la coda del file ripete l'inizio e il lettore gira fra 0,25 s e la durata + 0,25 s."""
import sys, os, json, subprocess, glob, numpy as np
from scipy.signal import butter, sosfiltfilt
E, U = sys.argv[1:3]; SR = 44100; FF = 'ffmpeg'
def leggi(f, c=1): r = subprocess.run([FF, '-v', 'error', '-i', os.path.join(E, f), '-ac', str(c), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; x = np.frombuffer(r, 'f4').astype(float); return x.reshape(-1, c) if c > 1 else x
def scrivi(f, x, *op): x = np.atleast_2d(x.T).T; subprocess.run([FF, '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(x.shape[1]), '-i', '-', *op, os.path.join(U, f)], input=x.astype('f4').tobytes(), check=True)
fil = lambda x, f, t, o=2: sosfiltfilt(butter(o, f, t, fs=SR, output='sos'), x, axis=0); rms = lambda x: np.sqrt((x**2).mean())
def taglia(x, dur=.6):      # via il silenzio prima del colpo, coda sfumata
    x = fil(x, 40, 'highpass'); e = np.abs(x); i = max(0, int(np.argmax(e > e.max()*.06))-int(.004*SR)); y = x[i:i+int(dur*SR)].copy(); a = int(.002*SR); y[:a] *= np.linspace(0, 1, a); b = min(len(y)//3, int(.10*SR)); y[-b:] *= np.linspace(1, 0, b)**1.5; return y
F_ = 'fanto/x/Fantozzi-footsteps/flac/Fantozzi-'; K_ = 'rpg/x/OGG/'; P_ = 'passi/x/'
coc = leggi('fs/734610.ogg'); b10 = np.array([np.abs(coc[i:i+441]).max() for i in range(0, len(coc), 441)]); pz = []      # cocci: l'attacco dei colpi isolati, senza la frana che segue
for i in range(20, len(b10)-30):
    if b10[i] > .25 and b10[i-14:i-1].max() < .03 and (not pz or i-ult > 40): pz.append(fil(coc[(i-1)*441:(i-1)*441+int(.16*SR)], 700, 'highpass')); ult = i
pz = pz[:5]; print('cocci', len(pz))
def somma(*q):
    L = [(taglia(leggi(f), .6), g, int(r*SR)) for f, g, r in q]; y = np.zeros(int(.7*SR))
    for x, g, r in L: x = fil(x, 70, 'highpass'); x = x/np.abs(x).max()*g; y[r:r+len(x)] += x[:len(y)-r]
    return y
G = {'pietra': ([F_+f'Stone{l}{k}.flac' for k in (1, 2, 3) for l in 'LR'], .30, .42), 'terra': ([F_+f'Sand{l}{k}.flac' for k in (1, 2, 3) for l in 'LR'], .24, .42), 'legno': ([K_+f'footstep0{k}.ogg' for k in (0, 2, 5, 7, 9)], .28, .4), 'erba': ([P_+f'leaves0{k}.ogg' for k in (1, 2)], .20, .45),
     'atterra': ([somma(('salto/jl.wav', 1, 0), (F_+a, .45, .004), (F_+b, .35, .030), (K_+c, .35, .05)) for a, b, c in (('StoneL1.flac', 'StoneR2.flac', 'cloth1.ogg'), ('StoneR1.flac', 'StoneL3.flac', 'dropLeather.ogg'), ('StoneL2.flac', 'SandR1.flac', 'cloth4.ogg'), ('StoneR3.flac', 'SandL2.flac', 'cloth2.ogg'))], .55, .6), 'stoffa': ([K_+f'cloth{k}.ogg' for k in (1, 2, 3, 4)], .22, .6), 'cuoio': ([K_+f for f in ('handleSmallLeather.ogg', 'handleSmallLeather2.ogg', 'dropLeather.ogg')], .24, .4), 'coccio': (pz, .20, .16)}
T = {}; tot = [np.zeros(int(.1*SR))]; t = .1
for n, (ff, pk, du) in G.items():
    T[n] = []
    for f in ff:
        y = taglia(leggi(f) if isinstance(f, str) else f, du); y *= pk/np.abs(y).max(); T[n].append([round(t, 4), round(len(y)/SR, 4)]); v = np.zeros(int(.06*SR)); tot += [y, v]; t += (len(y)+len(v))/SR
scrivi('effetti.flac', np.concatenate(tot), '-sample_fmt', 's16'); json.dump(T, open(os.path.join(U, 'effetti.json'), 'w'), separators=(',', ':'))
def anello(x, D, sf=2.):     # fonde la coda sull'inizio
    n, k = int(D*SR), int(sf*SR); w = np.sin(np.linspace(0, np.pi/2, k)); w = w if x.ndim == 1 else w[:, None]; y = x[:n].copy(); y[:k] = x[:k]*w+x[n:n+k]*w[::-1]; return np.concatenate([y, y[:SR]])
def calmo(x, dur, passo=1.):  # la finestra piu' regolare: niente colpi, motori o musica in primo piano
    m = x if x.ndim == 1 else x.mean(1); L = np.array([rms(m[int(i*SR/4):int((i+1)*SR/4)])+1e-6 for i in range(int(len(m)/SR*4))]); k = int(dur*4); v = [(np.log(L[i:i+k]).std()+.6*np.log(L[i:i+k].max()/np.median(L[i:i+k])), i) for i in range(0, len(L)-k, int(passo*4))]; i = min(v)[1]; return x[int(i*SR/4):int((i+k)*SR/4)], i/4
def voce(x): return fil(fil(x, 230, 'highpass', 3), 4200, 'lowpass', 2)       # resta la voce: via traffico e ronzii
D = 28.; b = np.zeros((int((D+2)*SR), 2))
for j, (id_, g) in enumerate(((843240, 1), (832691, .9), (384052, .8), (786665, .7))):
    q, i = calmo(voce(leggi(f'fs/{id_}.ogg', 2)), D+2); q = q/rms(q)*g; q = q[:, ::-1] if j % 2 else q; b += q[:len(b)]; print('brusio', id_, i)
b = np.tanh(b/rms(b)*.10*1.2)/1.2; scrivi('brusio.mp3', anello(b, D), '-b:a', '96k')
D2 = 24.; q1, i1 = calmo(voce(leggi('fs/861594.ogg')), D2+2); q2, i2 = calmo(voce(leggi('fs/832691.ogg'))[60*SR:], D2+2); print('chiacchiere', i1, i2+60); c = q1/rms(q1)+.6*q2/rms(q2); c = np.tanh(c/rms(c)*.10*1.2)/1.2; scrivi('chiacchiere.mp3', anello(c, D2), '-b:a', '64k')
D3 = 22.; m = 0     # rondini: un gruppo in una cascina piu' quelle di un castello, versi vicini e pochi vuoti
for f, i, g, r in (('fs/819880.mp3', 17.2, 1, 0), ('fs/865746.mp3', 14.5, .55, 5)): q = fil(fil(leggi(f), 1300, 'highpass'), 1300, 'highpass')[int(i*SR):int((i+D3+1)*SR)]; q = anello(q, D3, 1.)[:int(D3*SR)]; m = m+np.roll(q, int(r*SR))/rms(q)*g
m = np.tanh(m/rms(m)*.063/.8)*.8; scrivi('rondini.mp3', np.concatenate([m, m[:SR]]), '-b:a', '64k')
v = fil(leggi('fs/865746.mp3'), 1300, 'highpass')[int(27.6*SR):int(36.6*SR)].copy()      # le rondini che si alzano tutte insieme, in allarme
 v *= .5/np.abs(v).max(); r = int(.6*SR); v[:r] *= np.linspace(0, 1, r); v[-5*SR:] *= np.linspace(1, 0, 5*SR)**1.3; scrivi('volano.mp3', v, '-b:a', '64k')
w = np.concatenate([fil(leggi(f'vento/x/wind/{f}.ogg'), 60, 'highpass') for f in ('Wind', 'Wind2')]); w1 = w[:int(6.4*SR)]; print('vento', rms(w1)); w1 = w1/rms(w1)*.10; scrivi('vento.mp3', anello(np.tanh(w1), 5.2, 1.), '-b:a', '64k')
