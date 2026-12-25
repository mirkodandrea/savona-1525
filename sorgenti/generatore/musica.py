"""Tappeto musicale del tour: liuto (corda pizzicata), bordone di viole e riverbero, in re dorico. Composizione originale sintetizzata, circa 96 s, ad anello."""
import os, numpy as np, wave
from scipy.signal import lfilter, fftconvolve, butter, sosfilt
SR = 32000; D = 96.; n = int(SR*D); g = np.random.default_rng(1525); L = np.zeros((n+SR*8, 2))
hz = lambda m: 440*2**((m-69)/12)
def corda(m, dur, f):
    p = SR/hz(m); N = int(p); k = int(dur*SR); x = np.zeros(k); b = g.uniform(-1, 1, N); b = np.convolve(np.r_[b, b], np.ones(5)/5, 'same')[:N]; x[:N] = b-b.mean(); a = np.zeros(N+2); a[0] = 1; fr = p-N; d = .9965 if m < 60 else .994; a[N] = -d*(1-fr)*.5-d*.25; a[N+1] = -d*fr*.5-d*.25; return lfilter([1], a, x)*f*np.minimum(1, np.linspace(0, dur*3, k)[::-1])
def viola(m, dur, f):
    t = np.arange(int(dur*SR))/SR; v = 2*np.pi*hz(m)*t+.012*hz(m)/5*np.sin(2*np.pi*4.7*t)*np.minimum(1, t/2); s = sum(np.sin(v*h+g.uniform(0, 6))/h**1.7*(1+.1*np.sin(2*np.pi*.3*t+h)) for h in range(1, 9)); return s*f*np.clip(t/2.8, 0, 1)*np.clip((dur-t)/3.2, 0, 1)
def metti(s, t, pan):
    i = int(t*SR); L[i:i+len(s), 0] += s[:len(L)-i]*np.cos(pan*np.pi/2); L[i:i+len(s), 1] += s[:len(L)-i]*np.sin(pan*np.pi/2)
B = 8.; acc = [(50, 57, 62, 65), (48, 55, 60, 64), (53, 57, 60, 65), (55, 59, 62, 67), (50, 57, 62, 65), (46, 53, 58, 62), (45, 52, 57, 60), (50, 57, 62, 69), (53, 60, 65, 69), (48, 55, 64, 67), (45, 52, 57, 64), (50, 57, 62, 66)]
mel = [(0, 74), (3, 72), (4.5, 69), (8, 67), (11, 69), (12.5, 72), (16, 69), (20, 65), (24, 71), (27, 69), (28.5, 67), (32, 69), (40, 70), (43, 69), (44.5, 65), (48, 64), (52, 60), (56, 69), (59, 72), (60.5, 74), (64, 77), (67, 76), (68.5, 72), (72, 71), (76, 67), (80, 69), (83, 67), (84.5, 64), (88, 66), (92, 62)]
for i, a in enumerate(acc):
    t = i*B
    for v, m in enumerate(a[:3]): metti(viola(m-(12 if v == 0 else 0), B+3, .05/(1+.4*v)), t, .3+.2*v)
    for q in range(8): m = a[(0, 2, 1, 3, 2, 1, 3, 2)[q]]; metti(corda(m, 4, .30 if q % 4 == 0 else .19), t+q+.03+g.uniform(-.018, .018), .42)
for t, m in mel: metti(corda(m, 5, .42), t+.05, .6)
r = g.standard_normal((SR*5, 2))*np.exp(-np.arange(SR*5)/SR*1.35)[:, None]; r = sosfilt(butter(2, 3200, fs=SR, output='sos'), r, axis=0); r /= np.sqrt((r**2).sum(0)); w = np.stack([fftconvolve(L[:, c], r[:, c])[:len(L)] for c in (0, 1)], 1); y = L*.55+w*.85
y[:SR*8] += y[n:n+SR*8]; y = y[:n]; y = sosfilt(butter(1, 6500, fs=SR, output='sos'), y, axis=0); y *= .6/np.abs(y).max()
f = wave.open(os.path.join(os.environ['TOUR_TMP'], 'musica.wav'), 'wb'); f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((y*32767).astype('<i2').tobytes()); f.close()
