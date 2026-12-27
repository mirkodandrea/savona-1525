# dalle immagini commissionate a Codex (commissioni/) alle texture del gioco: colore, normali dall'altezza, ruvidita'. uso: materiali.py CARTELLA_TEX
import cv2,sys,os,numpy as np
D=os.path.dirname(os.path.abspath(__file__))+'/commissioni/'; O=sys.argv[1]+'/'
def nor(h,k,s=1.,giro=True):
    b=cv2.BORDER_WRAP if giro else cv2.BORDER_REFLECT; n=8; h=cv2.copyMakeBorder(h.astype(np.float32)/255,n,n,n,n,b); h=cv2.GaussianBlur(h,(0,0),s); x=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)*k; y=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)*k; q=np.dstack([-x,y,np.ones_like(h)])[n:-n,n:-n]; q/=np.linalg.norm(q,axis=2,keepdims=True); return ((q*.5+.5)*255)[...,::-1].astype(np.uint8)
def w(n,i,q=88): cv2.imwrite(O+n,i,[cv2.IMWRITE_WEBP_QUALITY if n.endswith('webp') else cv2.IMWRITE_JPEG_QUALITY,q])
def ripeti(i,b=64):      # chiude la giunta fra un bordo e l'altro: sfuma gli ultimi b pixel sull'inizio spostato
    for a in (0,1):
        i=np.moveaxis(i,a,0).astype(np.float32); k=np.linspace(0,1,b).reshape(-1,*[1]*(i.ndim-1)); t=i[:-b].copy(); t[:b]=i[-b:]*(1-k)+i[:b]*k; i=np.moveaxis(t,0,a)
    return i
for n,k in (('lana',2.6),('lino',2.0)):
    c=ripeti(cv2.imread(D+n+'.png')); h=ripeti(cv2.imread(D+n+'_alt.png',0)); w(f'cat_{n}_diff.webp',cv2.resize(c,(512,512),interpolation=cv2.INTER_AREA)); w(f'cat_{n}_nor.jpg',nor(cv2.resize(h,(512,512),interpolation=cv2.INTER_AREA),k,.7))
c=cv2.resize(cv2.imread(D+'grembiule.png'),(768,1152),interpolation=cv2.INTER_AREA); h=cv2.resize(cv2.imread(D+'grembiule_alt.png',0),(768,1152),interpolation=cv2.INTER_AREA); w('cat_grembiule_diff.webp',c); w('cat_grembiule_nor.jpg',nor(h,3.,1.,False)); r=np.clip(.95-(np.clip(h.astype(np.float32)-95,0,110)/110)*.5,.4,1)*255; w('cat_grembiule_ruv.jpg',np.dstack([np.zeros_like(r),r,np.full_like(r,255)]).astype(np.uint8))      # dove c'e' cera e' liscio
def fuori(i,t=14):      # allarga il colore oltre il contorno, sopra il fondo grigio
    f=i.astype(np.int32); g=np.abs(f-np.median(f[:40,:40].reshape(-1,3),0)).sum(2)<t*3; g=cv2.erode(cv2.morphologyEx(g.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3))),np.ones((1,1))); g=cv2.dilate(g,np.ones((9,9))); s=cv2.distanceTransformWithLabels(g,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)[1]; ys,xs=np.nonzero(g==0); L=np.zeros(s.max()+1,int); L[s[ys,xs]]=np.arange(len(ys)); k=L[s]; return i[ys[k],xs[k]]
def pelle(n,o,m,verso=None,k=0):      # verso: media di un'altra pelle a cui avvicinare questa (il palmo era troppo rosso)
    c=fuori(cv2.resize(cv2.imread(D+n+'.png'),(m,m),interpolation=cv2.INTER_AREA),20)
    if verso is not None: f=c.astype(np.float32); z=f[m//3:-m//4,m//2:-m//5].reshape(-1,3).mean(0); c=np.clip(f*(1+(verso/z-1)*k),0,255).astype(np.uint8)
    MED.append(c[m//3:-m//4,m//2:-m//5].reshape(-1,3).mean(0)); g=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY).astype(np.float32); a=np.clip(128+(cv2.GaussianBlur(g,(0,0),1)-cv2.GaussianBlur(g,(0,0),9))*2.2,0,255); w(o+'_diff.webp',c,92); w(o+'_nor.jpg',nor(a,1.7,.8,False))
MED=[]
pelle('viso_fronte','cat_viso',1024); pelle('mano_dorso','cat_dorso',512); pelle('mano_palmo','cat_palmo',512,MED[1],.8)
for a in ('diff.webp','nor.jpg'):      # dorso e palmo in un'immagine sola
    w('cat_mani_'+a,np.hstack([cv2.imread(O+'cat_dorso_'+a),cv2.imread(O+'cat_palmo_'+a)]),92); [os.remove(O+f'cat_{k}_'+a) for k in ('dorso','palmo')]
