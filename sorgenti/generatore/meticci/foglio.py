# compone le viste piatte in un foglio solo su fondo grigio. Uso: foglio.py <cartella di lavoro> <foglio.png>
import cv2,numpy as np,json,sys
Q=sys.argv[1]; J=json.load(open(Q+'/viste.json')); W,H=J['foglio']; F=np.full((H,W,3),(178,170,165),np.uint8)
for n,v in J['v'].items():
    x,y,w,h=v['q']; a=cv2.imread(f'{Q}/p_{n}.png',-1); k=a[:,:,3:]/255.; F[y:y+h,x:x+w]=(a[:,:,:3]*k+F[y:y+h,x:x+w]*(1-k)).astype(np.uint8)
cv2.imwrite(sys.argv[2],F)
