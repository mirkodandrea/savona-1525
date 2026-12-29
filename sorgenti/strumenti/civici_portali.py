"""Incrocia il repertorio con lo ZIP INDIR_LIGU di ANNCSU, senza geocodifica approssimata.

Dalla radice: python3 sorgenti/strumenti/civici_portali.py .lavoro/portali/civici.zip
I punti rappresentano gli accessi moderni. Il trasferimento alla pianta del 1525 resta manuale.
"""
import csv
import re
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

RIF = Path(__file__).resolve().parents[1] / 'riferimenti'
NOMI = {
    'VIA QUARDA SUPERIORE': 'VIA SUPERIORE QUARDA',
    'VIA QUARDA INFERIORE': 'VIA INFERIORE QUARDA',
    'VIA OREFICI': 'VIA DEGLI OREFICI',
    'VIA SACCO': 'VIA DEI SACCO',
    'VIA AONZO': 'VIA AMBROGIO AONZO',
    'VIA CABOTO': 'VIA GIOVANNI CABOTO',
    'VIA MISTRANGELO': 'VIA ALFONSO MISTRANGELO',
    'VIA GIURIA': 'VIA PIETRO GIURIA',
    'VIA SPINOLA': 'VIA FRANCESCO SPINOLA',
    'VIA PERTINACE': 'VIA ELVIO PERTINACE',
    'PIAZZA DELLA ROVERE': 'PIAZZA DEI DELLA ROVERE',
}


def indirizzi(path):
    accessi = defaultdict(list)
    with zipfile.ZipFile(path) as z:
        nome, = [n for n in z.namelist() if re.search(r'INDIR_LIGU_\d{8}\.csv$', n)]
        with z.open(nome) as f:
            righe = (r.decode('latin1') for r in f if r.startswith((b'CODICE_COMUNE;', b'I480;')))
            for r in csv.DictReader(righe, delimiter=';'):
                numero = r['CIVICO']
                if r['ESPONENTE']:
                    numero += '/' + r['ESPONENTE']
                if r['SPECIFICITA']:
                    numero += 'R' if r['SPECIFICITA']=='ROSSO' else ' '+r['SPECIFICITA']
                accessi[r['ODONIMO'],numero].append(r)
    return nome, accessi


def abbina(via, numero, accessi):
    v = via.upper()
    key = NOMI.get(v,v), numero.upper()
    righe = accessi.get(key, [])
    if len(righe)!=1:
        return ['ambiguo' if righe else 'da verificare','','','','']
    r = righe[0]
    lon, lat = [r['COORD_'+k+'_COMUNE'].replace(',','.') for k in 'XY']
    if not (8.3<float(lon or 0)<8.6 and 44.2<float(lat or 0)<44.5):
        return ['senza coordinate',key[0],r['PROGRESSIVO_ACCESSO'],'','']
    return ['civico presente',key[0],r['PROGRESSIVO_ACCESSO'],lat,lon]


def main(path):
    sys.path.insert(0,str(RIF.parent/'generatore'))
    from lontano import geo
    fonte, accessi = indirizzi(path)
    righe = []
    tabella = False
    for linea in (RIF/'portali.md').read_text().splitlines():
        if not linea.startswith('|'):
            tabella = False
            continue
        campi = [s.strip() for s in linea.strip('|').split('|')]
        if campi[:2]==['Via','Civico']:
            tabella = True
        elif tabella and not campi[0].startswith(('-',':')):
            via, numero = campi[:2]
            esito=abbina(via,numero,accessi)
            lat,lon=esito[-2:]
            punto=['','']
            if lat and lon:
                punto=[f'{v:.2f}' for v in geo(float(lat),float(lon))]
            righe.append([via,numero,*esito,*punto,fonte])
    if not righe:
        raise ValueError('Nessuna tabella Via | Civico nel repertorio')
    with (RIF/'portali_civici.csv').open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['via','civico','riscontro','odonimo_anncsu','id_accesso','lat','lon','x_proiezione_m','z_proiezione_m','fonte'])
        out.writerows(righe)
    print(sum(r[2]=='civico presente' for r in righe),'accessi con coordinate su',len(righe),'righe')


if __name__=='__main__':
    main(sys.argv[1])
