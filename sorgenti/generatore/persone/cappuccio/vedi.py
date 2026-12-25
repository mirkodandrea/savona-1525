# disegno rapido di maglie con ombreggiatura: vedi.py per controllare le forme
import numpy as np, cv2
def disegna(pezzi,az,el=0.1,c=(0,1.55,0.03),s=900,px=520):
    im=np.full((px,px,3),40,np.uint8); z=np.full((px,px),-1e9); ca,sa=np.cos(az),np.sin(az); ce,se=np.cos(el),np.sin(el)
    R=np.array([[ca,0,-sa],[ -sa*se,ce,-ca*se],[sa*ce,se,ca*ce]]); T=[]
    for V,F,col in pezzi:
        q=(V-np.array(c))@R.T; n=np.cross(q[F[:,1]]-q[F[:,0]],q[F[:,2]]-q[F[:,0]]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12
        l=.25+.75*np.abs(n@np.array([.3,.5,.81])); d=q[F].mean(1)[:,2]; T+= [(d[i],np.stack([q[F[i],0]*s+px/2,px/2-q[F[i],1]*s],1),np.array(col)*l[i]*(1 if n[i,2]>0 else .55)) for i in range(len(F))]
    T.sort(key=lambda t:t[0])
    for d,p,k in T: cv2.fillConvexPoly(im,np.round(p*8).astype(np.int32),tuple(float(x) for x in k),shift=3)
    return im
def tavola(pezzi,f,**k): cv2.imwrite(f,np.hstack([disegna(pezzi,a,**k) for a in (0,np.pi/4,np.pi/2,np.pi*.75,np.pi)]))
