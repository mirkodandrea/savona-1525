"""Scarica le immagini di partenza dell'atlante delle piante (tutte CC0). Uso: python3 -I scarica.py <cartella>, poi VERDE_SRC=<cartella> python3 atlante.py
ambientCG: un archivio per voce, si tengono solo colore e trasparenza. Poly Haven: singole immagini, dall'elenco pubblico dei file."""
import sys, os, json, zipfile, urllib.request
ACG = 'LeafSet002 LeafSet004 LeafSet009 LeafSet010 LeafSet013 LeafSet014 LeafSet016 LeafSet017 LeafSet018 LeafSet019 LeafSet020 LeafSet022 LeafSet023 LeafSet025 LeafSet026 LeafSet029 Foliage001 Foliage002 Foliage003 Foliage004 Foliage006 Foliage007 Foliage008 PineNeedles001'.split(); DUE = {'LeafSet013', 'LeafSet018', 'LeafSet020', 'LeafSet026', 'Foliage006', 'Foliage008'}
PH = dict(fern_02='ph_fern_02', moss_01='ph_moss_01', planter_pot_clay='ph_planter_pot_clay', bark_willow='ph_bark')
def prendi(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=600).read()
def immagini(d, via=()):
    if isinstance(d, dict):
        if 'url' in d and str(d['url']).endswith(('.png', '.jpg')): yield via, d['url']
        for k, v in d.items(): yield from immagini(v, via+(k,))
if __name__ == '__main__':
    base = sys.argv[1]
    for n in ACG:
        d = os.path.join(base, n); os.makedirs(d, exist_ok=True); f = os.path.join(d, 'a.zip'); open(f, 'wb').write(prendi(f'https://ambientcg.com/get?file={n}_{"2K" if n in DUE else "1K"}-PNG.zip')); z = zipfile.ZipFile(f)
        for i in z.infolist():
            b = os.path.basename(i.filename)
            if b == i.filename and b.endswith('.png') and ('Color' in b or 'Opacity' in b) and i.file_size < 9e7: open(os.path.join(d, b), 'wb').write(z.read(i))
        os.remove(f); print(n)
    for n, c in PH.items():
        d = os.path.join(base, c); os.makedirs(d, exist_ok=True)
        for via, u in immagini(json.loads(prendi('https://api.polyhaven.com/files/'+n))):
            s = '/'.join(via).lower()
            if '1k' in s and ('diff' in s or 'alpha' in s or 'mask' in s) and u.startswith('https://dl.polyhaven.org/') and '/gltf/' not in s and '/blend/' not in s: open(os.path.join(d, os.path.basename(u) if c != 'ph_bark' else 'bark_willow.jpg'), 'wb').write(prendi(u)); print(n, os.path.basename(u))
