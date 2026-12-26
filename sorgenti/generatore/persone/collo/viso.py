# Il viso del protagonista: ritaglio dalla pelle condivisa, rifacimento con un modello di immagini, riallineamento e sfumatura dei bordi.
# uso: viso.py ritaglia | rifai NOME (chiave in OPENROUTER_API_KEY) | posa NOME
import sys, os, json, base64, urllib.request, numpy as np
from PIL import Image, ImageFilter
Q=os.path.dirname(os.path.abspath(__file__))+'/'; W=Q+'../copia/web/tex/gente/'; X0,Y0,S=460,225,512; N=2048
MOD='google/gemini-3-pro-image-preview'
TESTO='''This is the front part of a UV-unwrapped skin color texture (albedo) for a 3D game head of a fictional young man. Repaint it as a high resolution photographic skin scan. Keep the EXACT same layout and proportions: eyes, eyelid corners, nostrils, nose, mouth outline, jaw and hairline must stay at exactly the same pixel positions and sizes, including the flattened, stretched look of the unwrap; do not turn it into a normal portrait, do not add eyeballs, ears, hair or background. Change only the surface: Mediterranean man about 24, light olive skin slightly tanned by sun and sea wind, visible fine pores, subtle redness on nose, cheeks and around the nostrils, a few small freckles and tiny moles, slight asymmetries, natural full dark brown eyebrows with individual hairs above the eye slits, faint short stubble on upper lip, chin and jaw, natural slightly dry lips with fine vertical lines and muted pink-brown color. Perfectly flat even lighting, no shadows, no highlights, no text.'''
def rit(): Image.open(W+'pelle6.webp').convert('RGB').crop((0,0,748,1434)).rotate(-90,expand=True).crop((X0,Y0,X0+S,Y0+S)).resize((1024,1024),Image.LANCZOS).save(Q+'viso_prima.png')
def rifai(n):
    img=base64.b64encode(open(Q+'viso_prima.png','rb').read()).decode()
    c={'model':MOD,'modalities':['image','text'],'image_config':{'aspect_ratio':'1:1','image_size':'2K'},'messages':[{'role':'user','content':[{'type':'text','text':TESTO},{'type':'image_url','image_url':{'url':'data:image/png;base64,'+img}}]}]}
    r=urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',json.dumps(c).encode(),{'Authorization':'Bearer '+os.environ['OPENROUTER_API_KEY'],'Content-Type':'application/json'})
    d=json.load(urllib.request.urlopen(r,timeout=170)); m=d['choices'][0]['message']; print('costo',d.get('usage',{}).get('cost')); u=m['images'][0]['image_url']['url']; open(f'{Q}{n}.png','wb').write(base64.b64decode(u.split(',',1)[1])); print(Image.open(f'{Q}{n}.png').size)
# punto nell'immagine rifatta -> dove sta sul modello (2048 px)
PUNTI=[((575,795),(668,754)),((855,780),(858,786)),((710,732),(760,724)),((710,797),(757,803)),((1190,780),(1192,786)),((1465,785),(1382,754)),((1330,730),(1290,724)),((1330,797),(1293,803)),
 ((910,605),(938,625)),((670,585),(765,600)),((430,675),(615,648)),((1130,605),(1112,625)),((1390,585),(1286,600)),((1610,685),(1436,648)),
 ((852,1070),(892,1066)),((1197,1070),(1159,1066)),((935,1100),(960,1103)),((1108,1100),(1088,1103)),((1023,1025),(1026,1020)),((1023,880),(1026,880)),
 ((770,1398),(858,1352)),((1285,1398),(1192,1352)),((970,1278),(978,1246)),((1075,1278),(1074,1246)),((1023,1363),(1025,1355)),((1023,1465),(1026,1478)),((900,1440),(935,1440)),((1150,1440),(1117,1440)),((1023,1590),(1026,1600)),((1023,400),(1026,400)),((560,1050),(560,1050)),((1490,1050),(1490,1050)),((560,1500),(560,1500)),((1490,1500),(1490,1500)),((700,400),(700,400)),((1350,400),(1350,400))]
def riporta(im):
    from scipy.interpolate import RBFInterpolator; from scipy.ndimage import map_coordinates, zoom
    e=np.linspace(0,N-1,9); bordo=[(x,y) for x in e for y in e if x in (0,N-1) or y in (0,N-1)]; src=np.array([a for a,_ in PUNTI]+bordo,float); dst=np.array([b for _,b in PUNTI]+bordo,float)
    G=np.linspace(0,N-1,129); gx,gy=np.meshgrid(G,G); d=RBFInterpolator(dst,src-dst,kernel='thin_plate_spline',smoothing=5)(np.stack([gx.ravel(),gy.ravel()],1)).reshape(129,129,2)
    y,x=np.mgrid[0:N,0:N].astype(float); q=[y/(N-1)*128,x/(N-1)*128]; dx,dy=[map_coordinates(d[...,i],q,order=1) for i in (0,1)]; A=np.asarray(im,float)
    return Image.fromarray(np.stack([map_coordinates(A[...,c],[y+dy,x+dx],order=3,mode='nearest') for c in range(3)],-1).clip(0,255).astype(np.uint8))
def posa(n):
    a=Image.open(Q+'viso_prima.png').convert('RGB').resize((N,N),Image.LANCZOS); b=Image.open(f'{Q}{n}.png').convert('RGB').resize((N,N),Image.LANCZOS)
    if n!='viso_prima': b=riporta(b)
    # sul bordo la tinta torna quella della pelle condivisa: nessuna cucitura con tempie e collo
    A,B=[np.asarray(i,float) for i in (a,b)]; g=lambda i,r:np.asarray(i.filter(ImageFilter.GaussianBlur(r)),float); y,x=np.mgrid[0:N,0:N]/(N-1)*2-1
    r=np.maximum(abs(x),abs(y)); k=np.clip((.96-r)/.34,0,1); k=(k*k*(3-2*k))[...,None]; tinta=g(a,90)-g(b,90); o=B+tinta*(1-k); f=np.clip((1-r)/.05,0,1)[...,None]; o=A*(1-f)+o*f
    Image.fromarray(o.clip(0,255).astype(np.uint8)).save(W+'viso_eroe.webp',quality=90); print('posato',os.path.getsize(W+'viso_eroe.webp'))
{'ritaglia':rit,'rifai':lambda:rifai(sys.argv[2]),'posa':lambda:posa(sys.argv[2])}[sys.argv[1]]()
