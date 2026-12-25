# Corpi, movimenti e immagini nei file che legge il visualizzatore: data/gente.json, gente.bin, gente_mov.bin, tex/gente/*.webp
import sys, json, glob, os, numpy as np
from PIL import Image
LAV,WEB=sys.argv[1],sys.argv[2]; QUI=os.path.dirname(os.path.abspath(__file__)); MH=LAV+'/../mh/'
import types; ns={'MH':MH}; exec(open(QUI+'/tipi.py').read(),ns); PERS=ns['PERSONE']
J=json.load(open(LAV+'/mov.json')); B=bytearray(); J['corpi']=[]
LW,LH=1024,1728; HX,HY0,HY1=.633,.165,.868
def pelle_uv(u):      # testa a grandezza piena, mani e piedi sotto, il resto (quasi sempre coperto) piccolo a lato
    x,y=u[...,0],1-u[...,1]; cx,cy=x.mean(1,keepdims=True),y.mean(1,keepdims=True); testa=(cx>HX)&(cy<HY1); mani=(cy>.825)&~testa
    X=np.where(testa,(x-HX)/(1-HX)*748,np.where(mani,x/.64*1020+2,752+x/.64*270)); Y=np.where(testa,(y-HY0)/(HY1-HY0)*1434,np.where(mani,1440+(y-.825)/.175*284,y/.83*1430)); return np.stack([np.clip(X/LW,0,1),np.clip(Y/LH,0,1)],-1)
HAIR=['short01','short02','short03','short04','bob01','braid01','long01']      # strati dell'immagine "varie": 0-6 capelli, 7 occhio, 8-9 sopracciglia, 10 saio, 11 stivali
for n,q in PERS.items():
    z=np.load(f'{LAV}/corpo_{n}.npz'); c=dict(n=n,viso=[round(float(v),4) for v in z['viso']],s='bimbo' if n.startswith('bimb') else 'uomo' if q['corpo']['gender']>.5 else 'donna',alt=round(float(z['alt']),3),pelle=q['pelle'],liv=[])
    for l in range(4):
        P,N,U,K,A,Jn,W,I=[z[k+str(l)] for k in 'pnukajwi']; t=K[:,0].astype(int); st=K[:,1].astype(int); UV=np.stack([U[:,0]%1.0001,1-U[:,1]%1.0001],1); d=t==0
        tri=I[t[I[:,0]]==0]
        if len(tri): UV[tri]=pelle_uv(U[tri])
        ly=np.where(t==0,0,np.where(t==1,7,np.where(t==2,st,np.where(t==3,8+st,np.where(st==1,10,np.where(st==3,11,255))))))
        v=np.zeros(len(P),np.dtype([('p','<i2',4),('n','i1',4),('u','<u2',2),('j','u1',4),('w','u1',4)])); v['p'][:,:3]=np.round(P*16000).clip(-32767,32767); v['p'][:,3]=(ly.astype(int)-128)*256+np.round(A*255).astype(int); v['n'][:,:3]=np.round(N*127); v['n'][:,3]=t; v['u']=np.round(UV*65535).clip(0,65535); v['j']=Jn; w=np.round(W*255).astype(int); w[:,0]+=255-w.sum(1); v['w']=w.clip(0,255)
        assert len(P)<65536; o=len(B); B+=v.tobytes(); i=len(B); B+=I.astype('<u2').tobytes(); B+=b'\0'*(-len(B)%4); c['liv'].append([o,len(P),i,I.size])
    J['corpi'].append(c)
open(WEB+'/data/gente.bin','wb').write(B); json.dump(J,open(WEB+'/data/gente.json','w'),separators=(',',':')); os.replace(LAV+'/gente_mov.bin',WEB+'/data/gente_mov.bin') if os.path.exists(LAV+'/gente_mov.bin') else None
T=WEB+'/tex/gente'; os.makedirs(T,exist_ok=True)
for i,f in enumerate(sorted(glob.glob(MH+'skins/*/*diffuse*.png'))):
    im=Image.open(f).convert('RGB'); S=im.size[0]; o=Image.new('RGB',(LW,LH),im.getpixel((S//3,S//3))); cr=lambda a,b,c,d,w,h:im.crop((int(a*S),int(b*S),int(c*S),int(d*S))).resize((w,h),Image.LANCZOS)
    o.paste(cr(HX,HY0,1,HY1,748,1434),(0,0)); o.paste(cr(0,0,.64,.83,270,1430),(752,0)); o.paste(cr(0,.825,.64,1,1020,284),(2,1440)); o.save(f'{T}/pelle{i}.webp',quality=88)
def col(f): return Image.open(f).convert('RGBA').resize((1024,1024),Image.LANCZOS)
def sbava(im):      # il colore continua sotto le parti trasparenti: niente aloni chiari
    a=np.asarray(im).astype(float); w=(a[...,3:]>40).astype(float); q=a[...,:3]*w; k=w.copy(); from PIL import ImageFilter
    m=q.sum((0,1))/max(1,w.sum()); a[...,:3]=np.where(w>0,a[...,:3],m); return Image.fromarray(a.astype(np.uint8),'RGBA')
L=[sbava(col(glob.glob(MH+f'hair/{h}/*diffuse.png')[0])) for h in HAIR]+[col(MH+'eyes/materials/brown_eye.png')]+[sbava(col(glob.glob(MH+f'eyebrows/eyebrow00{k}/*.png')[0])) for k in (1,2)]
def rilievo(nor,dif): n=np.asarray(Image.open(nor).convert('RGB').resize((1024,1024),Image.LANCZOS)) if nor else np.full((1024,1024,3),128,np.uint8); g=np.asarray(Image.open(dif).convert('L').resize((1024,1024),Image.LANCZOS)).astype(float); g=np.clip(g/np.median(g[g>8])*128,0,255); return Image.fromarray(np.dstack([n[...,0],n[...,1],g,np.full_like(g,255)]).astype(np.uint8),'RGBA')
L+=[rilievo(MH+'clothes/donitz_monk_robe/robe__normal_gl.png',MH+'clothes/donitz_monk_robe/robe_brown__diffuse.png'),rilievo(None,MH+'clothes/rehmanpolanski_viking_boots/BootsViking.png')]
for i,im in enumerate(L): im.save(f'{T}/varie{i}.webp',quality=90,exact=True)
# materie: normale (rg), chiaroscuro (b), ruvidita' (a), ripetibili
N=512; y,x=np.mgrid[0:N,0:N]/N; r=np.random.default_rng(5); per=lambda s,ax=1.,ay=1.:np.fft.ifft2(np.fft.fft2(r.standard_normal((N,N)))*np.exp(-((np.fft.fftfreq(N)[:,None]*N/ay)**2+(np.fft.fftfreq(N)[None]*N/ax)**2)/(2*s*s))).real
def un(a): return (a-a.mean())/a.std()
s2=lambda a:np.sin(2*np.pi*a)
def tela(f,sl):
    u,v=x*f+sl*un(per(5))*.05,y*f+sl*un(per(5))*.05; o=np.abs(np.cos(np.pi*v))**.7; w=np.abs(np.cos(np.pi*u))**.7; k=(np.floor(u+.5)+np.floor(v+.5))%2; return np.where(k>0,o*.7+w*.3,w*.7+o*.3)*(1+.12*un(per(40,1,.05)))
def spina(f): u,v=x*f,y*f; return .5+.5*s2(u+v)+.25*s2(u*3-v*0)
def grana():
    pt=r.random((900,2)); from scipy.spatial import cKDTree; P=np.concatenate([pt+[a,b] for a in(-1,0,1) for b in(-1,0,1)]); d,_=cKDTree(P).query(np.stack([x.ravel(),y.ravel()],1),k=2); return np.clip((d[:,1]-d[:,0]).reshape(N,N)*38,0,1)**.5+.10*un(per(4))
def treccia(f): u,v=x*f,y*f; k=np.floor(u); z=(v+.5*(k%2)+(np.abs(u-k-.5))*.9)%1; return np.sin(np.pi*z)**.6*np.sin(np.pi*(u-k))**.4
M=[('lana',.45*un(per(26))+.5*un(per(70,.35,1.4))+.35*spina(48),.8,.95),('lino',tela(64,1)*2.2+.25*un(per(6)),.9,.85),('cuoio',grana()*1.5+.35*un(per(9)),.7,.55),('velluto',.5*un(per(90))+.25*un(per(12)),.4,.75),('metallo',.12*un(per(8))+.25*un(per(120,3,.03)),.25,.32),('paglia',treccia(26)*2.4+.3*un(per(80,.1,2)),1.1,.75)]
for i,(n,h,am,ru) in enumerate(M):
    h=h-h.mean(); gx=(np.roll(h,-1,1)-np.roll(h,1,1))*am*.5; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*am*.5; k=1/np.sqrt(1+gx*gx+gy*gy); b=.5+.16*np.clip(un(h),-2.4,2.4); a=np.clip(ru+.05*un(per(10)),.05,1); Image.fromarray((np.dstack([.5-.5*gx*k,.5+.5*gy*k,b,a]).clip(0,1)*255).astype(np.uint8),'RGBA').save(f'{T}/materia{i}.webp',quality=92,exact=True)
# stoffe vere fotografate (Poly Haven, CC0): rilievo, tono, ruvidezza; la tinta la da' la persona
SF=sys.argv[1]+'/../dl/stoffe/'
for i,n in enumerate(('caban','rough_linen','brown_leather','velour_velvet')):
    im=lambda k:np.asarray(Image.open(f'{SF}{n}_{k}.jpg').convert('RGB').resize((1024,1024),Image.LANCZOS)).astype(float)/255
    d=im('diff'); l=(d**2.2)@np.array([.3,.6,.1]); low=np.asarray(Image.fromarray((l*255).astype(np.uint8)).resize((8,8),Image.BOX).resize((1024,1024),Image.BICUBIC)).astype(float)/255; l=l/np.maximum(low,.004); ao=im('ao')[...,0] if os.path.exists(f'{SF}{n}_ao.jpg') else 1.; nn=im('nor'); b=np.clip(.5*(l/l.mean())**.8*(.4+.6*ao/np.mean(ao)),0,1)
    Image.fromarray((np.dstack([nn[...,0],nn[...,1],b,im('ru')[...,0]]).clip(0,1)*255).astype(np.uint8),'RGBA').save(f'{T}/materia{i}.webp',quality=90,exact=True)
print('corpi',len(B)/1e6,'MB; immagini',sum(os.path.getsize(f) for f in glob.glob(T+'/*'))/1e6,'MB')
