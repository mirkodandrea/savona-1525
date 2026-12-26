#!/usr/bin/env python3
"""provino.py : provino_salto3.mp4 (rincorsa + salto fino al fermo) e foglio attorno al taglio, dai quadri di ../prove12/q, con la tinta della posa finale."""
import os,shutil,subprocess,tempfile
qui=os.path.dirname(os.path.abspath(__file__)); q=f'{qui}/../prove12/q'; T='eq=contrast=1.13:brightness=-0.035:saturation=1.16,colorbalance=rs=.03:bs=-.04:rm=.03:bm=-.05'
S=[('corsa8',12,80),('fin8',4,126)]
F=lambda *a: subprocess.run(['ffmpeg','-v','error','-y',*a],check=True)
with tempfile.TemporaryDirectory() as t:
    n=0
    for nome,a,b in S:
        F('-start_number',str(a),'-i',f'{q}/{nome}_%04d.jpg','-frames:v',str(b-a),'-vf',T,'-q:v','1','-start_number',str(n),f'{t}/%04d.jpg'); n+=b-a
    F('-framerate','30','-i',f'{t}/%04d.jpg','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-an','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:v','libx264','-preset','slow','-crf','17','-movflags','+faststart',f'{qui}/provino_salto3.mp4')
    F('-start_number',str(68-12),'-i',f'{t}/%04d.jpg','-frames:v','1','-vf','scale=480:-1,tile=6x4:padding=3','-q:v','2',f'{qui}/../prove12/taglio.jpg')
print(n,'quadri',round(n/30,2),'s; taglio al quadro 68 (2,27 s)')
