"""riunisce i quadri definitivi in fotogrammi/%05d.jpg (posa: indice 698+quadro, quindi 698-701 mancano)"""
import subprocess as s,shutil,os
Q=os.path.dirname(os.path.abspath(__file__)); D=Q+'/../../montaggio/prove12/q/'; T='eq=contrast=1.13:brightness=-0.035:saturation=1.16,colorbalance=rs=.03:bs=-.04:rm=.03:bm=-.05'
E=Q+'/../../montaggio/prove12/q/'
for p,a,b,o in (('torre5',0,220,0),('bra6',0,95,221),('corda7',0,94,317),('vic6',0,217,412),('corsa8',12,79,630),('fin8',4,190,702)):
    D=E if p in('vic6','fin8') else Q+'/../../montaggio/prove12/q/'
    if p in('corsa8','fin8'): s.run(['ffmpeg','-v','error','-y','-start_number',str(a),'-i',D+p+'_%04d.jpg','-frames:v',str(b-a+1),'-vf',T,'-q:v','1','-start_number',str(o),Q+'/fotogrammi/%05d.jpg'],check=True)
    else: [shutil.copy(f'{D}{p}_{i:04d}.jpg',f'{Q}/fotogrammi/{o+i-a:05d}.jpg') for i in range(a,b+1)]
