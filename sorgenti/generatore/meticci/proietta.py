# Porta i fogli dipinti (viste ortografiche) sulle UV: ogni punto della pelle prende il colore dalle viste che lo guardano di faccia.
# Uso: proietta.py <cartella di lavoro (geo.npz, viste.json, p_*.png)> <cartella dei fogli (mantello_X.png)> nome...
import numpy as np, cv2, json, sys, os
Q_,M_=sys.argv[1],sys.argv[2]; J=json.load(open(Q_+'/viste.json')); G=np.load(Q_+'/geo.npz'); S=J['S']; R=1024; LW,LH=J['foglio']
def raster(pts,attr,W,H,depth=None):
    out=np.zeros((H,W,attr.shape[2]),np.float32); zb=np.full((H,W),-1e9,np.float32)
    for k in range(len(pts)):
        p=pts[k]; x0,y0=np.floor(p.min(0)-.5).astype(int); x1,y1=np.ceil(p.max(0)+.5).astype(int)
        x0=max(x0,0); y0=max(y0,0); x1=min(x1,W-1); y1=min(y1,H-1)
        if x1<x0 or y1<y0: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5); a,b,c=p
        d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d)<1e-9: continue
        l0=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/d; l1=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/d; l2=1-l0-l1
        m=(l0>=-.02)&(l1>=-.02)&(l2>=-.02)
        if not m.any(): continue
        v=l0[...,None]*attr[k][0]+l1[...,None]*attr[k][1]+l2[...,None]*attr[k][2]
        sub=zb[y0:y1+1,x0:x1+1]
        if depth: z=v[...,0]; m&=z>sub; sub[m]=z[m]
        else: sub[m]=1
        out[y0:y1+1,x0:x1+1][m]=v[m]
    return out,zb>-1e8
P,T,N,U=G['P'],G['T'],G['N'],G['U']
uvp=np.stack([U[...,0]*R,(1-U[...,1])*R],-1)
mappa,pieno=raster(uvp,np.concatenate([P[T],N[T]],-1),R,R)
pos=mappa[...,:3]; nor=mappa[...,3:]; nor=nor/np.maximum(np.linalg.norm(nor,axis=-1,keepdims=True),1e-6)
viste={}
for n,v in J['v'].items():
    d,r,u,c=[np.array(v[k],float) for k in ('d','r','u','c')]; x,y,w,h=v['q']
    pr=lambda Q,r=r,u=u,c=c,w=w,h=h: np.stack([w/2+(Q-c)@r*S,h/2-(Q-c)@u*S],-1)
    depth,ok=raster(pr(G['Ph'])[G['Th']],(G['Ph']@d)[G['Th']][...,None],w,h,depth=True)
    viste[n]=(pr,np.where(ok,depth[...,0],-1e9),d,v['q'])
masche=np.zeros((LH,LW),np.float32)
for n,v in J['v'].items():
    x,y,w,h=v['q']; a=cv2.imread(f'{Q_}/p_{n}.png',-1); masche[y:y+h,x:x+w]=cv2.erode((a[:,:,3]>250).astype(np.uint8),np.ones((3,3))).astype(np.float32)
def allarga(f):
    # il fondo del foglio si riempie col colore vicino: ai bordi delle sagome non entra grigio
    out=f.copy(); m=(masche>0).astype(np.uint8); out[m==0]=0
    for i in range(24):
        dl=cv2.dilate(out,np.ones((3,3))); nm=cv2.dilate(m,np.ones((3,3))); out[(nm>0)&(m==0)]=dl[(nm>0)&(m==0)]; m=nm
    out[m==0]=f[m==0]; return out
def mescola(foglio):
    foglio=allarga(foglio); somma=np.zeros((R,R,3)); peso=np.zeros((R,R))
    for n,sp in [(n,1) for n in viste]+[('fianco',-1)]:      # il fianco vale anche specchiato per l'altro lato
        pr,depth,d,(x,y,w,h)=viste[n]; Q=pos*np.array([sp,1,1],np.float32); Nn=nor*np.array([sp,1,1],np.float32)
        xy=pr(Q).astype(np.float32); F=foglio[y:y+h,x:x+w]; M=masche[y:y+h,x:x+w]
        col=cv2.remap(F,xy[...,0]-.5,xy[...,1]-.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(float)
        dentro=cv2.remap(M,xy[...,0]-.5,xy[...,1]-.5,cv2.INTER_LINEAR)>.9
        ix=np.clip(xy[...,0].astype(int),0,w-1); iy=np.clip(xy[...,1].astype(int),0,h-1)
        visto=(Q@d)>=cv2.dilate(depth.astype(np.float32),np.ones((3,3)))[iy,ix]-.025
        k=np.clip(Nn@d,0,1)**4*visto*dentro+((1e-4*np.abs(Nn@d)+1e-6)*(dentro+1e-3) if n=='fianco' else 0)
        somma+=col*k[...,None]; peso+=k
    out=(somma/np.maximum(peso,1e-12)[...,None]).astype(np.uint8); m=pieno.astype(np.uint8)
    for i in range(8):
        dl=cv2.dilate(out*m[...,None],np.ones((3,3))); nm=cv2.dilate(m,np.ones((3,3))); out[(nm>0)&(m==0)]=dl[(nm>0)&(m==0)]; m=nm
    out[m==0]=out[pieno].mean(0); return out
for nome in sys.argv[3:]:
    f=cv2.imread(f'{M_}/mantello_{nome}.png'); f=cv2.resize(f,(LW,LH),interpolation=cv2.INTER_AREA)
    grigio=np.median(f[-20:,-20:].reshape(-1,3),0); sag=(np.abs(f.astype(int)-grigio).sum(2)>30); print(nome,'sagome fuori %.3f'%((masche>0)&~sag).mean(),'su %.3f'%(masche>0).mean())
    cv2.imwrite(f'{M_}/{nome}-colore.png',mescola(f))
# normali cotte e occlusione; le orecchie sono sottili e la cottura sbaglia faccia: li' normale piatta e niente occlusione
if os.path.exists(Q_+'/normale.png'):
    orec,_=raster(uvp,G['E'][T][...,None].astype(np.float32),R,R); orec=cv2.dilate((orec[...,0]>.35).astype(np.uint8),np.ones((9,9)))>0
    nm=cv2.imread(Q_+'/normale.png'); nm[orec|(nm[...,0]<215)]=(255,128,128); cv2.imwrite(M_+'/cane-normale.png',nm)
    occ=cv2.resize(cv2.imread(Q_+'/occlusione.png',0),(R,R)); occ=np.maximum(occ,165).astype(np.uint8); occ[orec]=235; ao=cv2.resize(occ,(512,512))
    cv2.imwrite(M_+'/cane-arm.png',np.dstack([np.zeros_like(ao),np.full_like(ao,225),ao]))
