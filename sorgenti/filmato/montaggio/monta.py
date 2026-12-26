"""filmato definitivo 1920x1080: riprese, logo disegnato, musica. python quadri.py, poi python monta.py"""
import subprocess as s,numpy as np,cv2,sys,os
from PIL import Image,ImageDraw
Q=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,Q+'/../../foto/fine'); os.chdir(Q+'/../../foto/fine')
import scrive as Z
from scrive import S,W,H,LE,PR,ap,taglia,tratto,e
Z.S=6; os.chdir(Q); D=Q+'/fotogrammi/%05d.jpg'; leggi=lambda i:np.array(Image.open(D%i).convert('RGB'),float)
# profilo vero sul quadro 800 a 1920
SX=[(135,347),(72,490),(62,531),(68,546),(68,845),(40,846),(4,882),(-70,890),(-75,940),(-130,1010),(-190,1090)]
DX=[(135,347),(200,490),(205,535),(195,547),(195,793),(876,793),(879,867),(1265,866),(1285,880),(1340,878),(1340,803),(1408,803),(1408,782),(1519,782),(1519,801),(1548,801),(1548,769),(1835,769),(1835,798),(1925,806),(1960,870),(2030,960),(2060,1090)]
RS,RD=[np.array(P,float)/3 for P in (SX,DX)]
# logo: il profilo di prima, col campanile nelle proporzioni vere
i0=int(np.argmin(PR[:,1])); u=lambda x,y:(10+1.34*(x-226),388+1.34*(y-357))
LS=np.array([u(453.5,66),u(429.4,117),u(432,121),u(432,190)]+[tuple(p) for p in PR[:i0-1][::-1]]); LD=np.array([u(453.5,66),u(477.6,117),u(475,121),u(475,189.5)]+[tuple(p) for p in PR[i0+3:]])
def res(P,n):
    P=np.array(P,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; t=np.linspace(0,d[-1],n); return np.c_[np.interp(t,d,P[:,0]),np.interp(t,d,P[:,1])]
def pez(R,L): 
    o=[(res(R[a:b+1],n),res(L[c:d+1],n)) for a,b,c,d,n in ((0,1 if R is RS else 2,0,1,40),(1 if R is RS else 2,4,1,3,60),(4,len(R)-1,3,len(L)-1,500))]; return [np.vstack([x[k] for x in o]) for k in (0,1)]
RS=np.delete(RS,1,0); RD=np.delete(RD,1,0)   # guglia: due soli punti
def pez(R,L):
    o=[(res(R[a:b+1],n),res(L[c:d+1],n)) for a,b,c,d,n in ((0,1,0,1,40),(1,3,1,3,60),(3,len(R)-1,3,len(L)-1,500))]; return [np.vstack([x[k] for x in o]) for k in (0,1)]
MS,MD=pez(RS,LS),pez(RD,LD)
# inseguimento della macchina: similitudine dal quadro 800, stimata sulla parte bassa e resa liscia
def segui():
    g0=cv2.resize(cv2.imread(D%800,0),(640,360),interpolation=cv2.INTER_AREA); m=np.zeros_like(g0); m[110:300,5:440]=255; m[:215,130:]=0; p0=cv2.goodFeaturesToTrack(g0,300,.01,4,mask=m); I=list(range(706,889,6)); A=[]
    for i in I:
        g=cv2.resize(cv2.imread(D%i,0),(640,360),interpolation=cv2.INTER_AREA); p,st,_=cv2.calcOpticalFlowPyrLK(g0,g,p0,None,winSize=(31,31),maxLevel=4); k=st[:,0]==1; M,_=cv2.estimateAffinePartial2D(p0[k],p[k],ransacReprojThreshold=.6); A.append([np.hypot(M[0,0],M[1,0]),M[0,2],M[1,2]])
    A=np.array(A); C=[np.polyfit(I,A[:,k],2) for k in range(3)]; print('scala',A[[0,-1],0].round(4),'scarti',[np.abs(np.polyval(C[k],I)-A[:,k]).max().round(3) for k in range(3)]); return lambda i:[np.polyval(c,i) for c in C]
G=6
from shapely.geometry import LineString
def segno(im,P,w,c):
    """tratto di spessore esatto, giunti tondi: contorno calcolato e riempito, coi vuoti lasciati liberi"""
    if len(P)<2: return
    U=LineString(np.asarray(P,float)*G).buffer(w*G/2,8)
    for g in (U.geoms if hasattr(U,'geoms') else [U]):
        x0,y0,x1,y1=[int(v) for v in g.bounds]; x0,y0=max(x0-2,0),max(y0-2,0); x1,y1=min(x1+3,im.width),min(y1+3,im.height)
        if x1<=x0 or y1<=y0: continue
        k=np.zeros((y1-y0,x1-x0),np.uint8); cv2.fillPoly(k,[np.round((np.array(r.coords)-[x0,y0])*16).astype(np.int32) for r in (g.exterior,*g.interiors)],255,cv2.LINE_AA,4)
        im.paste(Image.new('RGB',(x1-x0,y1-y0),c),(x0,y0),Image.fromarray(k))
def quadro(sf,shape,w,fp,let,tl):
    """linee e lettere disegnate a 3840x2160, ridotte e posate sul quadro a piena risoluzione"""
    im=Image.new('RGB',(W*G,H*G))
    for P in shape: segno(im,taglia(P,fp),w,(255,)*3)
    a,bx,by=let; X=lambda P:[(float(p*a+bx)*G,float(r*a+by)*G) for p,r in P]
    for j,(c,an) in enumerate(LE):
        v=(tl-j*4.5)/30
        if v<=0: continue
        f=e((v-.62)/.38)
        if f>0:
            M=Image.new('L',im.size,0); m=ImageDraw.Draw(M); m.polygon(X(an[0]),fill=255); [m.polygon(X(P),fill=0) for P in an[1:]]; im.paste(Image.new('RGB',im.size,c),(0,0),M.point(lambda q:int(q*f)))
        if f<1: [segno(im,taglia(P,min(1,v/.7))*a+[bx,by],.8,c) for P in an]
    l=np.asarray(im.resize((1920,1080),Image.BOX),float)
    if sf is not None: l=l+np.asarray(sf,float)*(1-l.max(2,keepdims=True)/255)
    return np.clip(l+.5,0,255).astype('uint8').tobytes()
TAGLIO=(575,630); LIN,FAD,RIT,LET,FINE=655,(688,738),(730,68),806,966
vecchio=lambda n:n if n<TAGLIO[0] else n+55 if n<643 else n+59
pts=np.vstack([LS,LD]); lo,hi=pts.min(0),pts.max(0); KF=.68*W/(hi[0]-lo[0]); F=np.array([W/2,H/2])-(lo+hi)/2*KF
def uno(x):
    n,(sc,tx,ty)=x; o=min(vecchio(n),888)
    if n<LIN: return leggi(o).astype('uint8').tobytes()
    lum=1-e((n-FAD[0])/(FAD[1]-FAD[0])); sf=leggi(o)*lum if lum>0 else None; t=e((n-RIT[0])/RIT[1])
    sh=[(m[0]*sc+[tx,ty])*(1-t)+(m[1]*KF+F)*t for m in (MS,MD)]
    return quadro(sf,sh,2.5+(1.55-2.5)*t,e((n-LIN)/60)**.9 if n>LIN else 0,(KF,*F),n-LET)
if __name__=='__main__':
    M='../../musica_film/lyria/n_h.mp3'; a,b=18.22,14.584   # si ripetono otto battiti (3,636 s)
    s.run(['ffmpeg','-v','error','-y','-i',M,'-i',M,'-filter_complex',f'[0:a]atrim=0:{a+.03},asetpts=PTS-STARTPTS[x];[1:a]atrim=start={b},asetpts=PTS-STARTPTS[y];[x][y]acrossfade=d=0.03:c1=tri:c2=tri,adelay=30:all=1,loudnorm=I=-15:TP=-1.5:LRA=14,aresample=48000,afade=t=out:st=31.2:d=1,apad[a]','-map','[a]','-t','32.2','musica.wav'],check=True)
    from multiprocessing import Pool
    T=segui(); X=[(n,[float(v) for v in T(vecchio(min(n,RIT[0])))]) for n in range(FINE)]
    p=s.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 30 -i - -i musica.wav -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -crf 14 -preset medium -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 256k -shortest -movflags +faststart savona1525_gioco.mp4'.split(),stdin=s.PIPE)
    with Pool(6) as P:
        for f in P.imap(uno,X,2): p.stdin.write(f)
    p.stdin.close(); p.wait(); print(FINE/30,'s')
