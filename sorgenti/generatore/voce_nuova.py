"""Voci del tour nuovo. Ogni capoverso si registra da solo con le pause del copione; le 'ancore' legano i secondi veri a quelli di progetto (data/tour-prova.json) su cui e' scritta la regia, e il tour converte gli uni negli altri (web/src/ancore.js).
Uso: OPENROUTER_API_KEY=... TOUR_TMP=... python voce_nuova.py it|en [id ...]     (RIFAI=1 richiede di nuovo le registrazioni). Scrive web/tour/<id>.mp3 (web/tour/en) e i tempi veri dei sottotitoli in web/data/tour-nuovo[.en].json."""
import os, sys, json, subprocess, numpy as np
from concurrent.futures import ThreadPoolExecutor
os.environ.setdefault('COPIONE', 'copione_en.json' if sys.argv[1] == 'en' else 'copione.json')
import voce
Q = voce.Q; L = sys.argv[1]; HZ = 24000; W = os.path.join(Q, '..', 'web'); TMP = os.path.join(voce.TMP, 'nuovo_'+L); os.makedirs(TMP, exist_ok=True); D = json.load(open(os.path.join(W, 'data', 'tour-prova.json')))
P0 = {c['id']: json.loads(json.dumps(c['righe'])) for c in D}      # tempi di progetto, su cui e' scritta la regia
NOMI = {(e['id'], e['r'], e['f']): e['t'] for e in json.load(open(os.path.join(W, 'data', 'regia.json')))['ELENCHI']}      # le targhe di scene/tour.scena: ogni nome ha la sua ancora
REGIA = dict(n1_mare='Calmo, quasi sottovoce, evocativo; meraviglia contenuta.', n2_porto='Respiro marino, curiosita\'.', n3_brandale='Vivace e complice; alla fine si fa grave.', n4_marmo='Ammirazione crescente, stupore di chi vede per la prima volta.', n5_dentro='Raccolto, intimo, come dentro una chiesa.', n6_loggia='Quieto, contemplativo.', n7_novembre='Grave e trattenuto, dolore sobrio, senza enfasi.', n8_ritorno='Pacato, malinconico, luminoso nel finale.')
if L == 'en':
    E = json.load(open(os.path.join(Q, 'copione_nuovo_en.json')))
    for c in D:
        c['titolo'], R = E[c['id']]; assert len(R) == len(c['righe']), c['id']
        for r, f in zip(c['righe'], R): r['frasi'] = [[r['frasi'][0][0], q, r['c']] for q in f]
def pulisci(x):
    """toglie il silenzio in testa e in coda"""
    n = 240; e = np.sqrt(np.convolve(x**2, np.ones(n)/n, 'same')); i = np.nonzero(e > .012)[0]; return x[max(0, i[0]-600):i[-1]+2400]
def leggi(c, i):
    r = c['righe'][i]; f = os.path.join(TMP, f"{c['id']}_{i}.pcm")
    if not os.path.exists(f) or os.environ.get('RIFAI'):
        d = voce.openrouter(' '.join(q[1] for q in r['frasi']), voce.C['stile']+REGIA[c['id']]+' Ritmo naturale, senza trascinare.', voce.C['voce'], voce.MOD); open(f, 'wb').write(d)
    x = pulisci(np.frombuffer(open(f, 'rb').read(), '<i2').astype(np.float32)/32768); return x*(.09/max(1e-4, np.sqrt(np.mean(x[np.abs(x) > .01]**2))))
def pause(x):
    """[(fine della pausa, durata)] in secondi"""
    n = 480; e = np.sqrt(np.convolve(x**2, np.ones(n)/n, 'same')) < .012; P = []; i = 0
    while i < len(e):
        if e[i]:
            j = i
            while j < len(e) and e[j]: j += 1
            if j-i > .09*HZ: P.append((j/HZ, (j-i)/HZ))
            i = j
        else: i += 1
    return P
def tempi(x, frasi):
    """inizio di ogni frase dentro la registrazione: fra le pause vere si prende quella piu' vicina alla posizione attesa per numero di lettere"""
    P = pause(x)
    tot = sum(len(f) for f in frasi); T = [0.]; s = 0
    for a in frasi[:-1]:
        s += len(a); att = s/tot*len(x)/HZ; q = [p for p in P if p[0] > T[-1]+.4]; T.append(min(q, key=lambda p: abs(p[0]-att)-1.2*min(p[1], .8))[0] if q else att)
    return T
if __name__ == '__main__':
    sel = [c for c in D if not sys.argv[2:] or c['id'] in sys.argv[2:]]
    with ThreadPoolExecutor(int(os.environ.get('PARALLELI', 2))) as e: V = {k: v for k, v in zip([(c['id'], i) for c in sel for i in range(len(c['righe']))], e.map(lambda q: leggi(*q), [(c, i) for c in sel for i in range(len(c['righe']))]))}
    dove = os.path.join(W, 'tour', *(['en'] if L == 'en' else [])); os.makedirs(dove, exist_ok=True)
    for c in sel:
        R = c['righe']; prog = [(r['frasi'][0][0], r['fine']) for r in R]; dp = c['durata']; X = [V[(c['id'], i)] for i in range(len(R))]; t = prog[0][0]; ini = []
        for i, x in enumerate(X):      # le pause fra i capoversi restano quelle scritte nel copione
            ini.append(t); t += len(x)/HZ+(max(.55, prog[i+1][0]-prog[i][1]) if i+1 < len(X) else 0)
        c['durata'] = round(ini[-1]+len(X[-1])/HZ+max(.2, dp-prog[-1][1]), 2); y = np.zeros(int((c['durata']+1)*HZ), np.float32); A = [[-1.1, -1.1]]; q0 = [[f[0] for f in r['frasi']] for r in P0[c['id']]]
        for i, (r, x) in enumerate(zip(R, X)):
            a = int(ini[i]*HZ); y[a:a+len(x)] += x[:len(y)-a]; T = tempi(x, [q[1] for q in r['frasi']]); r['frasi'] = [[round(ini[i]+u, 2), f[1], f[2]] for u, f in zip(T, r['frasi'])]; r['fine'] = round(ini[i]+len(x)/HZ, 2)
            if c['id'] != 'n1_mare' or i == len(R)-1: A += [[f[0], q] for f, q in zip(r['frasi'], q0[i])] if len(q0[i]) == len(r['frasi']) else [[r['frasi'][0][0], q0[i][0]]]      # in mare la nave tiene un passo uguale: una sola ancora, la Torretta
        for (cid, i, f), prog_ in NOMI.items():      # elenchi: ogni nome ha la sua ancora, sulle pause delle virgole
            if cid == c['id']: P = [p for p, d in pause(X[i]) if d > .3 and p+ini[i] > R[i]['frasi'][f][0]+.5][:len(prog_)]; assert len(P) == len(prog_), (cid, P); A += [[p+ini[i], q-1.1] for p, q in zip(P, prog_)]; A.sort()
        c['ancore'] = [[round(a+1.1, 2), round(b+1.1, 2)] for a, b in A]+[[round(c['durata']+2.6, 2), round(dp+2.6, 2)]]; c['progetto'] = dp      # [secondi veri, secondi di progetto] dall'inizio del capitolo
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(HZ), '-ac', '1', '-i', '-', '-af', 'alimiter=limit=.84:level=false', '-ar', '44100', '-c:a', 'libmp3lame', '-b:a', '96k', os.path.join(dove, c['id']+'.mp3')], input=y.astype('<f4').tobytes(), check=True); print(c['id'], dp, '->', c['durata'])
    f = os.path.join(W, 'data', 'tour-nuovo'+('.en' if L == 'en' else '')+'.json'); vecchio = {c['id']: c for c in json.load(open(f))} if os.path.exists(f) else {}; json.dump([c if c in sel else vecchio.get(c['id'], c) for c in D], open(f, 'w'), ensure_ascii=False)
