"""Registra piu' capitoli in una sola richiesta e li separa sulle pause: python registra.py id id ... (stesse variabili di voce.py)"""
import sys, os, re, subprocess
import voce, allinea
ids = sys.argv[1:]; K = {c['id']: c for c in voce.C['capitoli']}; nome = 'gruppo_'+ids[0]
if not os.path.exists(os.path.join(voce.TMP, nome+'.wav')) or os.environ.get('RIFAI'):
    voce.OUT = voce.TMP; voce.capitolo(dict(id=nome, righe=[[0, r[1]] for i in ids for r in K[i]['righe']]))
f = os.path.join(voce.TMP, nome+'.wav'); D, P = allinea.pause(f); fr = [(i, s) for i in ids for r in K[i]['righe'] for s in re.findall(r'[^.:]+[.:]', r[1])]; t = allinea.tempi(fr, D, P, nome)
for i in ids:
    q = [n for n, x in enumerate(fr) if x[0] == i]; a = max(0, t[q[0]]-.12); b = D
    if q[-1]+1 < len(fr): e = t[q[-1]+1]; b = e-min(next((p[1] for p in P if abs(p[0]-e) < .02), .3), 1.2)+.25
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{a:.3f}', '-i', f, '-t', f'{b-a:.3f}', '-af', 'afade=t=in:d=0.05', '-c:a', 'libmp3lame', '-b:a', '96k', os.path.join(allinea.W, 'tour', i+'.mp3')], check=True); print(i, round(a, 2), round(b, 2))
