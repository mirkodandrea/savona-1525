"""passaggio al logo disegnato: il profilo ricalca il campanile vero, si allontana, le lettere si scrivono. python scrive.py"""
import re,subprocess as s,numpy as np
from PIL import Image,ImageDraw
from shapely.geometry import Polygon
from shapely.ops import unary_union
from fine import q,traccia,e,W,H
S=4; t=open('../../logo/segno.svg').read()
def pt(d): return [np.array([[float(v) for v in p.split()] for p in re.split('[ML]',z.strip('Z ')) if p.strip()]) for z in d.split('Z') if z.strip()]
PR=pt(re.search(r'<path transform="translate\(10 388\)[^>]*? d="([^"]+)"',t)[1])[0]; PR=np.c_[10+1.34*(PR[:,0]-226),388+1.34*(PR[:,1]-357)]; SP=3.3*1.34
LE=[]
for g in re.finditer(r'<g transform="translate\(([\d.]+) 0\)" fill="(#\w+)"><g transform="translate\(0.0 ([\d.]+)\) scale\(([\d.]+)\)">(.*?)</g>',t,re.S):
    gx,c,gy,k=float(g[1]),g[2],float(g[3]),float(g[4]); col=tuple(int(c[i:i+2],16) for i in (1,3,5))
    for p in re.finditer(r'translate\(([-\d.]+) 0\)" d="([^"]+)"',g[5]):
        A=[np.c_[gx+k*(float(p[1])+a[:,0]),gy+k*a[:,1]] for a in pt(p[2])]; ar=lambda a:np.sum(a[:,0]*np.roll(a[:,1],-1)-np.roll(a[:,0],-1)*a[:,1])/2; m=np.sign(ar(max(A,key=lambda a:abs(ar(a)))))
        U=unary_union([Polygon(a).buffer(0) for a in A if ar(a)*m>0]); B=[Polygon(a).buffer(0) for a in A if ar(a)*m<0]; U=U.difference(unary_union(B)) if B else U
        G=list(U.geoms) if hasattr(U,'geoms') else [U]; an=[]
        for x in G:
            if x.area<3: continue
            for r in (x.exterior,*x.interiors):
                o=np.array(r.coords)[:-1]; i=np.argmin(o[:,1]*1.0+o[:,0]*.6); o=np.roll(o,-i,0); an.append(np.r_[o,o[:1]])
        LE.append((col,an))
print('lettere',len(LE),[len(a) for _,a in LE])
def taglia(P,f):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; l=d[-1]*min(1,max(0,f)); n=np.searchsorted(d,l); 
    if n==0: return P[:1]
    u=(l-d[n-1])/(d[n]-d[n-1]+1e-9); return np.r_[P[:n],[P[n-1]+(P[n]-P[n-1])*u]]
ap=int(np.argmin(PR[:,1])); SX,DX=PR[:ap+1][::-1],PR[ap:]
def tratto(D,P,k,x,y,w,c):
    if len(P)<2: return
    Z=[(float(a*k+x)*S,float(b*k+y)*S) for a,b in P]; D.line(Z,fill=c,width=max(1,round(w*S)))
    r=w*S/2
    for a,b in Z[1:-1]: D.ellipse((a-r,b-r,a+r,b+r),fill=c)
KF=.68*W/973; XF,YF=W/2-486.5*KF,H/2-200*KF; TX,TY=PR[ap]
def disegna(sf,k,x,y,fp,tl):
    im=Image.fromarray(np.clip(sf,0,255).astype('uint8')).resize((W*S,H*S),Image.BICUBIC); D=ImageDraw.Draw(im); w=max(1.15,SP*k)
    tratto(D,SX,k,x,y,w,(255,)*3); 
    return im,D,w
def quadro(sf,k,x,y,fp,tl):
    im=Image.fromarray(np.clip(sf,0,255).astype('uint8')).resize((W*S,H*S),Image.BICUBIC); D=ImageDraw.Draw(im); w=max(1.2,SP*k)
    for P in (SX,DX): tratto(D,taglia(P,fp),k,x,y,w,(255,)*3)
    for j,(c,an) in enumerate(LE):
        u=(tl-j*PASSO)/DURA
        if u<=0: continue
        f=e((u-.72)/.5)
        if f>0:
            M=Image.new('L',im.size,0); m=ImageDraw.Draw(M)
            for n,P in enumerate(an): m.polygon([(float(a*k+x)*S,float(b*k+y)*S) for a,b in P],fill=255)
            if len(an)>1:   # O: il buco e' l'anello interno
                for P in an[1:]: m.polygon([(float(a*k+x)*S,float(b*k+y)*S) for a,b in P],fill=0)
            im.paste(Image.new('RGB',im.size,c),(0,0),M.point(lambda v:int(v*f)))
        if f<1:
            for P in an: tratto(D,taglia(P,min(1,u)),k,x,y,.75,c)
    return im.resize((W*2,H*2),Image.BOX)
PASSO,DURA=5.5,30
def film(i0,iT,iN,q=q,trc=None,coda=45,rit=60):
    """i0 primo quadro, iT inizio del tratto, iN ultimo quadro della ripresa"""
    PX,PY=trc or traccia(); k0=59/382*6000/973; n0=iN-iT
    for i in range(i0,iT): yield Image.fromarray(q(i).astype("uint8")).resize((W*2,H*2),Image.BICUBIC)
    for i in range(iT,iN):
        j=i-iT; z=(k0,np.polyval(PX,i)-TX*k0,np.polyval(PY,i)-TY*k0-1); yield quadro(q(i)*(1-e((j-24)/(n0-26))),*z,e(j/46)**.9 if j else 0,-1)
    v=(np.polyval(PX,1)-np.polyval(PX,0)); N=np.zeros((H,W,3)); fin=int(rit*.35+PASSO*(len(LE)-1)+DURA*1.25)+coda
    for j in range(fin):
        t=e((j+1)/rit); k=z[0]*(KF/z[0])**t; u=(z[0]-k)/(z[0]-KF); yield quadro(N,k,z[1]+v*min(j,rit)*(1-u)+(XF-z[1])*u,z[2]+(YF-z[2])*u,1,j-rit*.35)
if __name__=='__main__':
    p=s.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1280x720 -r 30 -i - -c:v libx264 -crf 14 -pix_fmt yuv420p -movflags +faststart scritto.mp4'.split(),stdin=s.PIPE); n=0
    for f in film(20,76,138): p.stdin.write(f.tobytes()); n+=1
    p.stdin.close(); p.wait(); print(n,'quadri',round(n/30,2),'s')
