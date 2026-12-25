"""Allinea i sottotitoli del tour alle pause reali della voce e scrive web/data/tour.json (copione + tempi)."""
import json, os, re, subprocess
Q = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(Q, '../web'); EN = os.environ.get('LINGUA') == 'en'; SUF = '_en' if EN else ''; C = json.load(open(os.path.join(Q, f'copione{SUF}.json')))      # LINGUA=en per la versione inglese
FISSI = json.load(open(os.path.join(Q, f'tempi{SUF}.json')))      # corretti a orecchio dove le pause non bastano
NUM = {'millecinquecentoventotto': '1528', 'millecinquecentoventicinque': '1525', 'millecinquecentocinquantadue': '1552', 'millecinquecentosette': '1507', 'millequattrocentonovanta': '1490', 'millecinquecentoventotto': '1528', 'millecinquecentoquarantadue': '1542', 'millecinquecentoquarantatré': '1543', 'milleseicentoquarantotto': '1648', 'milleottocentotrentuno': '1831', 'milleottocentotrenta': '1830', 'millenovecentocinquantasei': '1956', 'millecinquecento': '1500', 'Luigi dodicesimo': 'Luigi XII', 'Giulio secondo': 'Giulio II', "L'undici novembre": "L'11 novembre", 'Il due agosto': 'Il 2 agosto', 'Il ventiquattro aprile': 'Il 24 aprile'}
def tempi(fr, D, P, nome=''):
    N = len(fr); parlato = lambda x: x-sum(q[1] for q in P if q[0] <= x+1e-6)
    T = [(0., 0.)]+P+[(D, 0.)]; Z = [parlato(q[0]) for q in T]; peso = [len(s) for _, s in fr]; U = Z[-1]/sum(peso); INF = 1e9     # programmazione dinamica: ogni frase inizia dopo una pausa, col parlato proporzionale al testo
    M = [[INF]*len(T) for _ in range(N+1)]; B = [[0]*len(T) for _ in range(N+1)]; M[0][0] = 0
    for n in range(1, N+1):
        for j in range(1, len(T)):
            if (n == N) != (j == len(T)-1): continue
            for h in range(j):
                if M[n-1][h] < INF:
                    at = U*peso[n-1]; v = M[n-1][h]+((Z[j]-Z[h]-at)**2)/(at+.6)-(1.1*min(T[j][1], 1.1) if j < len(T)-1 else 0)
                    if v < M[n][j]: M[n][j], B[n][j] = v, h
    if M[N][-1] >= INF: raise SystemExit('pause insufficienti: '+nome)
    t, j = [], len(T)-1
    for n in range(N, 0, -1): j = B[n][j]; t.append(round(max(T[j][0], .1), 2))
    t.reverse()
    return t
def pause(f):
    D = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f])); e = subprocess.run(['ffmpeg', '-v', 'info', '-i', f, '-af', 'silencedetect=n=-42dB:d=0.28', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return D, [q for q in ((float(x), float(y)) for x, y in re.findall(r'silence_end: ([\d.]+) \| silence_duration: ([\d.]+)', e)) if .5 < q[0] < D-.5]
if __name__ == '__main__':
    out = []
    for c in C['capitoli']:
        f = os.path.join(W, 'tour/en' if EN else 'tour', c['id']+'.mp3'); D, P = pause(f); fr = [(i, s) for i, r in enumerate(c['righe']) for s in re.findall(r'[^.:]+[.:]["”]?', r[1])]; t = FISSI.get(c['id']) or tempi(fr, D, P, c['id']); assert len(t) == len(fr), c['id']
        def pul(s):
            for a, b in ({'the Twelfth': 'XII', 'the Second': 'II'} if EN else NUM).items(): s = s.replace(a, b)
            return s.strip()
        out.append(dict(id=c['id'], titolo=c['titolo'], durata=round(D, 2), righe=[dict(c=r[0], frasi=[[t[n], pul(s), r[2][sum(1 for h, _ in fr[:n] if h == i)]] for n, (j, s) in enumerate(fr) if j == i]) for i, r in enumerate(c['righe'])])); print(c['id'], round(D, 1), t)
    json.dump(out, open(os.path.join(W, 'data/tour.en.json' if EN else 'data/tour.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
