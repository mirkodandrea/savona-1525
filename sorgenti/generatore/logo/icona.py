"""Icona del sito (campanile e rocca, presi dal profilo del logo) e immagine di condivisione 1200x630.
Uso: PYTHONPATH=. python icona.py, dalla cartella generatore/logo; serve node con playwright-core (png.mjs)."""
import os, re, subprocess, tempfile
from PIL import Image
W='../../web/'
# silhouette piena su una tessera nera: si legge a 16 px e vale su schede chiare e scure. Il campanile e' piu' largo che nel logo
P=[(5,55),(9,49),(14,46),(17,41),(17,36),(22,33),(24,33),(24,17),(22.6,15.4),(31,2),(39.4,15.4),(38,17),(38,33),(46,33),(49,35),(49,43),(59,43),(59,55)]
def icona(r,s):   # r: raggio degli angoli; s: scala del disegno dentro la tessera
    d='M'+'L'.join(f'{x} {y}' for x,y in P)+'Z'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="{r}" fill="#000"/>'
            f'<path transform="translate(32 32) scale({s}) translate(-32 -31)" fill="#fff" d="{d}"/><path transform="translate(32 32) scale({s}) translate(-32 -31)" fill="#d0202b" d="M5 55h54v4H5z"/></svg>')
def png(svg,out,w,h):
    with tempfile.NamedTemporaryFile('w',suffix='.svg',delete=False) as f: f.write(svg)
    subprocess.run(['node','png.mjs',f.name,out,str(w),str(h)],check=True); os.unlink(f.name)
open(W+'logo/icona.svg','w').write(icona(12,1))
png(icona(0,.86),W+'logo/icona-180.png',180,180)          # iOS arrotonda da se'
# condivisione: la veduta della copertina, scurita perche' il filo del profilo si veda tutto
v=Image.open(W+'film/copertina.jpg').convert('RGB'); v=v.resize((1200,675),Image.LANCZOS).crop((0,22,1200,652))
v=Image.blend(v,Image.new('RGB',v.size,(0,0,0)),.68).convert('RGBA')
with tempfile.TemporaryDirectory() as t:
    s=open(W+'logo/segno.svg').read(); vb=re.search(r'viewBox="0 0 (\d+) (\d+)"',s); lw=1040; lh=round(lw*int(vb[2])/int(vb[1]))
    png(s,t+'/l.png',lw,lh)
    l=Image.open(t+'/l.png').convert('RGBA'); v.alpha_composite(l,((1200-lw)//2,(630-lh)//2-6))
v.convert('RGB').save(W+'logo/condivisione.jpg',quality=90)
