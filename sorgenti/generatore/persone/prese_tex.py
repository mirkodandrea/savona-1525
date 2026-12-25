# dalle superfici dei muri ricava i contorni delle pietre e dei mattoni che possono fare da appiglio
import numpy as np, json, sys
from PIL import Image, ImageDraw
from scipy import ndimage as nd; from scipy.spatial import ConvexHull
from skimage import measure, segmentation, filters, color
import os; R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','web',''); N=1024; out={}; tav=[]
for n,mis,alt_min,alt_max,larg_min,larg_max in (('stone',2.6,.10,.34,.18,.62),('rubble',3.0,.10,.36,.17,.62),('brick',2.2,.045,.10,.17,.32)):
    D=np.asarray(Image.open(R+f'tex/{n}_diff.jpg').convert('RGB').resize((N,N),Image.LANCZOS))/255.; A=np.asarray(Image.open(R+f'tex/{n}_arm.jpg').convert('RGB').resize((N,N)))/255.
    D3=np.tile(D,(3,3,1))[N//2:N//2+2*N,N//2:N//2+2*N]; L=color.rgb2lab(D3); s=2 if n!='brick' else 1.2; L=np.stack([nd.gaussian_filter(L[...,i],s) for i in range(3)],-1)
    # malta: due famiglie di colore, la piu' chiara (meno satura per il mattone) e' malta
    from sklearn.cluster import KMeans
    X=L.reshape(-1,3); k=KMeans(4 if n!='rubble' else 3,n_init=3,random_state=1).fit(X[::97]); C=k.cluster_centers_; lab=k.predict(X).reshape(L.shape[:2]); mal=np.argmax(C[:,0]) if n!='brick' else np.argmin(C[:,1]); pi=lab!=mal
    pi=nd.binary_opening(pi,iterations=2 if n!='brick' else 1); dist=nd.distance_transform_edt(pi); pk=measure.label(dist>np.maximum(4 if n!='brick' else 2.4,nd.maximum_filter(dist,31 if n!='brick' else 11)*.62)); W=segmentation.watershed(-dist,pk,mask=pi)
    px=mis/N; L_=[]
    for q in measure.regionprops(W):
        y0,x0,y1,x1=q.bbox; cy,cx=q.centroid
        if not(N//2<=cy<N//2+N and N//2<=cx<N//2+N): continue
        w,h=(x1-x0)*px,(y1-y0)*px
        if not(larg_min<w<larg_max and alt_min*.8<h<alt_max) or q.solidity<.86 or w<h*.95: continue
        m=np.pad(q.image,3); m=nd.gaussian_filter(m.astype(float),1.6); c=max(measure.find_contours(m,.5),key=len); c=measure.approximate_polygon(c,1.6 if n!='brick' else 1.1)[:-1]
        if len(c)<5 or len(c)>26: c=measure.approximate_polygon(np.vstack([c,c[:1]]),3)[:-1]
        P=np.stack([(c[:,1]-3+x0-N//2+.5)*px, mis-(c[:,0]-3+y0-N//2+.5)*px],1); a=.5*np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]); P=P if a>0 else P[::-1]; H=ConvexHull(P); P=P[H.vertices]
        while len(P)>10:      # si tolgono i vertici che contano meno
            e=P-np.roll(P,1,0); f=np.roll(P,-1,0)-P; q=np.abs(e[:,0]*f[:,1]-e[:,1]*f[:,0]); P=np.delete(P,int(np.argmin(q)),0)
        g=P.mean(0); P=g+(P-g)*(.95 if n!='brick' else .97); L_.append(P.round(3).tolist())
    out[n]={'mis':mis,'p':L_}; im=Image.fromarray((D*255).astype('uint8')); d=ImageDraw.Draw(im)
    for P in L_: d.polygon([(x/px,(mis-y)/px) for x,y in P],outline=(255,0,0),width=3)
    tav.append(im.resize((700,700))); print(n,len(L_),np.mean([len(p) for p in L_]))
json.dump(out,open(R+'data/prese.json','w'),separators=(',',':')); o=Image.new('RGB',(2100,700)); [o.paste(t,(i*700,0)) for i,t in enumerate(tav)]; o.save(sys.argv[1])
