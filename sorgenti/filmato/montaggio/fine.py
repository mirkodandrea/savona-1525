"""quattro passaggi dal salto al logo, 640x360. python fine.py"""
import subprocess as s, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D='.lavoro/montaggio/prove5/q/fin5_%04d.jpg'; W,H=640,360; K=2
L=Image.open('logo.png').convert('RGBA'); a=np.array(L); tx=np.zeros(a.shape[:2],bool); tx[1780:2330,1000:4900]=True
nome=a.copy(); nome[~tx]=0; prof=a.copy(); prof[tx]=0; nome=Image.fromarray(nome); prof=Image.fromarray(prof)
SF=.5*W/5915; XF,YF=W/2-2985*SF,H/2-1240*SF   # logo a riposo: meta' quadro, centrato
def e(t): t=min(1,max(0,t)); return t*t*(3-2*t)
def e5(t): t=min(1,max(0,t)); return 1-(1-t)**4
def lay(im,k,x,y,al=1,mask=None):
    M=im.transform((W*K,H*K),Image.AFFINE,(1/(k*K),0,-x/k,0,1/(k*K),-y/k),Image.BICUBIC) if k*K>.45 else im.reduce(4).transform((W*K,H*K),Image.AFFINE,(.25/(k*K),0,-x/k/4,0,.25/(k*K),-y/k/4),Image.BICUBIC)
    M=np.array(M.resize((W,H),Image.BOX),float); A=M[...,3:]/255*al
    if mask is not None: A=A*mask[...,None]
    return M[...,:3],A
def su(b,l): return b*(1-l[1])+l[0]*l[1]
import subprocess
def q(i):
    im=Image.open(D%min(i,135 if i<1000 else 0)).convert('RGB'); x=np.array(im,float)/255; x=np.clip((x-.5)*1.13+.5-.035,0,1); g=x.mean(2,keepdims=True); return np.clip(g+(x-g)*1.16+np.array([.04,0,-.05]),0,1)*255
def torre(f):   # centro del campanile e punta
    d=f.mean(2)<95; c=np.where(d[95:130,330:].mean(0)>.75)[0]+330; g=np.split(c,np.where(np.diff(c)>2)[0]+1); g=max(g,key=len); xc=(g[0]+g[-1])/2; col=np.where(d[:,int(round(xc))])[0]; return xc,len(g),col[0]
def traccia():
    I=list(range(90,130,3)); X=[];Y=[]
    for i in I:
        d=q(i).mean(2)<100; r=[y for y in range(5,60) if d[y,340:470].sum()>=3]; Y.append(r[0]); c=np.where(d[r[0]+45,340:470])[0]+340; X.append((c[0]+c[-1])/2)
    x=np.polyfit(I,X,1); y=np.polyfit(I,Y,1); print('scarto',np.abs(np.polyval(x,I)-X).max().round(2),np.abs(np.polyval(y,I)-Y).max().round(2)); return x,y
def sole(f):
    m=(f.min(2)>150); ys,xs=np.where(m[:200]); x0,x1=np.percentile(xs,[.5,99.5]); return (x0+x1)/2,ys.min()+(x1-x0)/2,(x1-x0)/2
Yg,Xg=np.mgrid[0:H,0:W]; N=np.zeros((H,W,3))
A0=56
def v1():
    PX,PY=traccia(); k0=59/382
    for i in range(A0,104): yield q(i)
    for j in range(26):
        f=q(104+j); xt,yt=np.polyval(PX,104+j),np.polyval(PY,104+j)-1; k=k0; r=e(j/18)*620
        yield su(f*(1-e((j-8)/14)),lay(prof,k,xt-1941*k,yt-1-72*k,1,np.clip((r-abs(Xg-xt))/12,0,1))); z=(k,xt-1941*k,yt-1-72*k)
    for j in range(26):
        t=e((j+1)/26); k=z[0]*(SF/z[0])**t; u=(z[0]-k)/(z[0]-SF); b=su(N,lay(prof,k,z[1]+(XF-z[1])*u,z[2]+(YF-z[2])*u)); yield su(b,lay(nome,SF,XF,YF,e((j-16)/10))) if j>16 else b
    for j in range(54): yield su(N,lay(L,SF,XF,YF))
def v2():
    for i in range(A0,118): yield q(i)
    for j in range(5): yield N
    for j in range(80): k=SF*(1.05-.05*e5(j/40)); yield su(N,lay(L,k,W/2-2985*k,H/2-1240*k))
def v3():
    for i in range(A0,104): yield q(i)
    for j in range(34):
        f=q(min(104+j,122)); cx,cy,r=sole(q(min(104+j,122))); t=e((j-12)/22); tr=33*SF*5.4; R=r*(tr/r)**t; ox,oy=XF+2384*SF,YF+2077*SF; u=(r-R)/(r-tr); X,Y=cx+(ox-cx)*u,cy+(oy-cy)*u; d=np.hypot(Xg-X,Yg-Y)
        z=r/R; im=Image.fromarray(f.astype('uint8')).transform((W,H),Image.AFFINE,(z,0,cx-X*z,0,z,cy-Y*z),Image.BICUBIC); m=np.clip(R-d,0,1); o=1-e(j/11); yield np.array(im,float)*(m+(1-m)*o)[...,None]
    fin=np.array(im,float)*m[...,None]
    for j in range(20):
        t=e(j/8); r=e(j/20)*420; yield su(fin*(1-t),lay(L,SF,XF,YF,1,np.clip((r-abs(Xg-ox))/14,0,1)*np.where(np.hypot(Xg-ox,Yg-oy)<13,t,1)))
    for j in range(56): yield su(N,lay(L,SF,XF,YF))
def v4():
    for i in range(A0,108): yield q(i)
    for j in range(22):
        f=q(108+j//2); g=f.mean(2); cx,cy,r=sole(f); d=np.hypot(Xg-cx,Yg-cy); luce=np.clip((g-104)/14,0,1); luce[262:]=0
        P=(np.array([208,32,43])*(1-np.clip(r+2-d,0,1))[...,None]+255*np.clip(r+2-d,0,1)[...,None])*luce[...,None]; o=e((j+1)/3); yield f*(1-o)+P*o
    for j in range(82): yield su(N,lay(L,SF,XF,YF))
F=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',22)
from concurrent.futures import ProcessPoolExecutor
def fai(c):
    n,fn,ti=c; p=s.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','640x360','-r','30','-i','-','-c:v','libx264','-crf','15','-pix_fmt','yuv420p',f'v{n}.mp4'],stdin=s.PIPE); k=0; pr=[]
    for f in fn():
        im=Image.fromarray(np.clip(f,0,255).astype('uint8')); 
        if k>=44 and (k-44)%6==0: pr.append(im.resize((320,180)))
        d=ImageDraw.Draw(im); d.text((14,326),f'{n}  {ti}',font=F,fill='white',stroke_width=2,stroke_fill='black'); p.stdin.write(im.tobytes()); k+=1
    p.stdin.close(); p.wait(); S=Image.new('RGB',(320*5,180*3)); [S.paste(x,(i%5*320,i//5*180)) for i,x in enumerate(pr[:15])]; S.save(f'v{n}.jpg'); return n,k
if __name__=='__main__':
    V=[(1,v1,'Il campanile diventa il logo'),(2,v2,'Stacco secco'),(3,v3,'Il sole diventa la O'),(4,v4,'Manifesto rosso')]
    with ProcessPoolExecutor(4) as ex: print(list(ex.map(fai,V)))
    open('l.txt','w').write(''.join(f"file 'v{i}.mp4'\n" for i in (1,2,3,4))); s.run('ffmpeg -v error -y -f concat -i l.txt -c copy -movflags +faststart finali_logo.mp4; ffmpeg -v error -y -i v1.jpg -i v2.jpg -i v3.jpg -i v4.jpg -filter_complex vstack=4 tutti.jpg',shell=True)
