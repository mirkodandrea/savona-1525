"""Narrazione del tour con Gemini TTS. Uso: OPENROUTER_API_KEY=... (oppure GEMINI_API_KEY=...) python voce.py [id ...], con VOCE_OUT per scrivere altrove. La chiave non viene mai scritta nel progetto."""
import os, sys, json, re, base64, subprocess, urllib.request, urllib.error, time
from concurrent.futures import ThreadPoolExecutor
Q = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('VOCE_OUT', os.path.join(Q, '../web/tour')); C = json.load(open(os.path.join(Q, os.environ.get('COPIONE', 'copione.json')))); TMP = os.environ['TOUR_TMP']; MOD = os.environ.get('TTS', 'gemini-3.8-flash-tts')
def chiama(mod, corpo, t=100):
    for k in range(4):
        try:
            r = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{mod}:generateContent', json.dumps(corpo).encode(), {'Content-Type': 'application/json', 'x-goog-api-key': os.environ['GEMINI_API_KEY']}); return json.load(urllib.request.urlopen(r, timeout=t))
        except urllib.error.HTTPError as e:
            m = e.read().decode()[:400]
            if e.code not in (500, 503) or k == 3: raise SystemExit(f'{mod} {e.code} {m}')
            time.sleep(8*(k+1))
def openrouter(testo, regia, voce, mod):
    """Le indicazioni di tono vanno nel campo a parte: nel testo verrebbero lette ad alta voce."""
    b = dict(model='google/'+mod, input=testo, voice=voce, response_format='pcm', instructions=regia)
    for k in range(6):
        try: return urllib.request.urlopen(urllib.request.Request('https://openrouter.ai/api/v1/audio/speech', json.dumps(b).encode(), {'Content-Type': 'application/json', 'Authorization': 'Bearer '+os.environ['OPENROUTER_API_KEY']}), timeout=90).read()
        except urllib.error.HTTPError as e:
            m = e.read().decode()[:300]
            if k == 5 or not (e.code in (429, 500, 502, 503) or 'in_flight' in m): raise SystemExit(f'{e.code} {m}')
            time.sleep(5)
def capitolo_or(c):
    f = os.path.join(TMP, c['id']); d = openrouter('\n\n'.join(r[1] for r in c['righe']), C['stile']+c.get('regia', ''), C['voce'], MOD)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 's16le', '-ar', '24000', '-ac', '1', '-i', '-', '-af', 'loudnorm=I=-17:TP=-1.5:LRA=14', '-ar', '44100', f+'.wav'], input=d, check=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f+'.wav', '-c:a', 'libmp3lame', '-b:a', '96k', os.path.join(OUT, c['id']+'.mp3')], check=True); return c['id']+' %.1f s' % (len(d)/48000)
def capitolo(c):
    testo = '\n\n'.join(r[1] for r in c['righe']); d = chiama(MOD, dict(contents=[dict(parts=[dict(text=testo)])], generationConfig=dict(responseModalities=['AUDIO'], speechConfig=dict(voiceConfig=dict(prebuiltVoiceConfig=dict(voiceName=C['voce']))))))
    p = next(x['inlineData'] for x in d['candidates'][0]['content']['parts'] if 'inlineData' in x); hz = re.search(r'rate=(\d+)', p['mimeType']); f = os.path.join(TMP, c['id'])
    open(f+'.raw', 'wb').write(base64.b64decode(p['data'])); ing = ['-f', 's16le', '-ar', hz.group(1) if hz else '24000', '-ac', '1'] if 'wav' not in p['mimeType'] else []
    subprocess.run(['ffmpeg', '-y', '-v', 'error', *ing, '-i', f+'.raw', '-af', 'loudnorm=I=-17:TP=-1.5:LRA=9', '-ar', '44100', f+'.wav'], check=True); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f+'.wav', '-c:a', 'libmp3lame', '-b:a', '96k', os.path.join(OUT, c['id']+'.mp3')], check=True); return c['id']
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); sel = [c for c in C['capitoli'] if not sys.argv[1:] or c['id'] in sys.argv[1:]]
    with ThreadPoolExecutor(int(os.environ.get('PARALLELI', 3))) as e: print(*e.map(capitolo_or if 'OPENROUTER_API_KEY' in os.environ else capitolo, sel), sep='\n')
