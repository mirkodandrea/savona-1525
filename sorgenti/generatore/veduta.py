# Veduta a penna acquerellata della citta', ricavata dalla fotografia assonometrica di veduta.js.   uso: python veduta.py cartella_dei_bin web/tex/mappa
import sys, numpy as np; from PIL import Image; from scipy import ndimage as nd
D,OUT=sys.argv[1]+'/',sys.argv[2]+'/'; W,HH,N=3200,700,6; H=HH*N; R=np.random.default_rng(1525)
def leggi(p): 
    f=lambda c,k:np.concatenate([np.fromfile(f'{D}{p}{c}_{i}.bin',np.uint8).reshape(HH,W,k)[::-1] for i in range(N-1,-1,-1)])
    a=f(0,4).astype(np.float32); return a[...,0]/127.5-1,a[...,1]/127.5-1,(a[...,2]*256+a[...,3])/65535*160-20,f(1,1)[...,0]
nx,nz,y,m=leggi('a'); nb=leggi('b')[3]; ny=np.sqrt(np.clip(1-nx*nx-nz*nz,0,1)); G=lambda a,s:nd.gaussian_filter(a.astype(np.float32),s)
def rum(s,seme): r=np.random.default_rng(seme).normal(size=(H//8,W//8)).astype(np.float32); r=nd.gaussian_filter(r,s/8); r/=r.std(); return nd.zoom(r,8,order=1)[:H,:W]
cinta=m==10; m=np.where(cinta,3,m); terra=m==1; roc=m==2; muro=m==3; tetto=m==4; barca=m==5; suolo=m==6; foro=m==7; casa=muro|tetto|foro
mare=(terra|(m==0))&(y<.15); mare=nd.binary_opening(mare,iterations=2); lab,n=nd.label(mare); gr=np.bincount(lab.ravel()); mare=(gr[lab]>30000)&mare
# ---- contorni: salti di quota (= profondita'), spigoli fra facce, cambio di materia
def salto(a,k=1): return np.maximum(np.abs(a-np.roll(a,k,0)),np.abs(a-np.roll(a,k,1)))
sagoma=(salto(y)>1.6)&~mare; tipo=np.where(casa,np.where(tetto,2,1),np.where(roc,3,np.where(barca,4,np.where(suolo,5,0)))); mat=salto(tipo.astype(np.int16))>0
nn=np.maximum(np.maximum(salto(nx),salto(nz)),salto(ny)); spig=(nn>.5)&casa&~sagoma
forte=G(sagoma&(casa|np.roll(casa,1,0)|np.roll(casa,1,1)|suolo|barca),.9)*2.3; medio=G((mat&(casa|suolo|barca|np.roll(casa,1,0))),.8)*1.6; fine=G(spig,.7)*.8+G(foro,.8)*.9
rocl=G(roc&(nn>.45),.8)*.75
chiuso=nd.binary_opening(nd.binary_closing(mare|(m==5),iterations=6),iterations=6); sola=G(nd.binary_dilation(chiuso,iterations=2)&~chiuso,1.0)*1.3; costa=nd.binary_dilation(mare,iterations=2)&~mare; costal=G(costa,1.0)*1.3
# ---- ombra: luce da ponente e dall'alto, tratteggio obliquo sui muri in ombra
luce=nx*-.62+ny*.62+nz*.48; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); on=rum(60,3)*2.2
tr=lambda a,b,p,w:np.clip(1-np.abs(((xx*a+yy*b+on)%p)-p/2)/w,0,1)
buio=np.clip((.30-luce)/.7,0,1); t1=tr(.80,.60,7,1.25)*np.clip(buio*2.4,0,1)*muro*.75
# ombra portata sul suolo, corta, verso levante
om=np.zeros((H,W),bool); hb=np.where(casa,y,-99)
for d in range(4,40,4): om|=(np.roll(hb,(d//5,d),(0,1))>y+d/5*.75+1.)
om&=(terra|suolo)&~mare; om=G(om,1.2); t2=tr(.80,.60,8,1.3)*om*.55
# tetti: file di lastre lungo la pendenza
inc=np.hypot(nx,nz)+1e-3; q=(xx*(-nz/inc)+yy*(nx/inc)*.88); t3=np.clip(1-np.abs((q+on*.5)%9-4.5)/1.0,0,1)*tetto*(inc>.12)*np.where(luce<.45,.52,.24)*np.clip(.75+rum(24,7)*.5,0,1.2)
# mare: onde parallele alla riva, che si diradano
dm=nd.distance_transform_edt(nd.binary_closing(mare|(m==5),iterations=3)[::2,::2]); dm=nd.zoom(dm,2,order=1)[:H,:W]*2+rum(40,9)*3; fas=7*np.sqrt(np.clip(dm,0,None)/7)*1.0
on1=np.clip(1-np.abs((np.sqrt(np.clip(dm,0,None))*2.1)%3.2-1.6)*np.sqrt(np.clip(dm,1,None))/2.1/1.3*.9,0,1)*np.clip(1-dm/330,0,1)*mare*np.clip(.7+rum(30,11)*.55,0,1)*.6
rig=yy+rum(50,13)*5; onde=np.clip(1-np.abs(rig%46-23)/1.2,0,1)*(np.clip(rum(36,17)-.55,0,1)*1.3)*mare*np.clip((dm-120)/120,0,1)*.6
# rilievo del terreno: tratti lungo la pendenza dove ripido
ys=G(np.where(casa|barca,0,y),9)/np.maximum(G(~(casa|barca),9),.05); gy,gx=np.gradient(ys); pe=np.hypot(gx,gy)*5; dirz=xx*(-gy/(np.hypot(gx,gy)+1e-6))+yy*(gx/(np.hypot(gx,gy)+1e-6))
liv=np.clip(1-np.abs((ys*1.0+rum(40,19)*.15)%4-2)/np.clip(pe*.35,.02,1.2),0,1)*(terra)*~mare*.30
# alberi: macchie tonde con contorno e ombra a destra
alb=(nb==8)&~(casa|barca|mare); lab,n=nd.label(nd.binary_opening(alb,iterations=3)); gr=np.bincount(lab.ravel()); gr[0]=0; ch=gr[lab]>260; ch=G(ch,3)>.5; ca=G(nd.binary_dilation(ch,iterations=1)&~nd.binary_erosion(ch,iterations=1),.7)*1.0; da=nd.distance_transform_edt(ch); alo=np.clip(1-np.abs((da+rum(16,23)*3)%11-5.5)/1.1,0,1)*ch*.30; os_=(ch&~np.roll(ch,(-6,-9),(0,1))); os_=G(os_,1.5)*.55+alo
orti=G((nb==8)&~ch&terra&~mare,1.1)*.30
penna=np.clip(np.maximum.reduce([forte,medio,fine,rocl,costal,t1,t2,t3,on1,onde,liv,ca,os_,orti]),0,1); penna*=np.clip(.90+rum(14,29)*.10,.55,1)      # la penna si scarica e si ricarica
# ---- acquerello: campiture larghe, un po' fuori registro
c=lambda *v:np.array(v,np.float32); lav=np.zeros((H,W,3),np.float32)+1
def campo(ma,col,s=2.2,k=1.,seme=41): 
    global lav; a=(G(np.roll(ma,(2,-2),(0,1)),s)*k*np.clip(.82+rum(46,seme)*.16,.4,1.1))[...,None]; lav*=1-a*(1-col)
campo(terra&~mare&~ch,c(.90,.90,.76),4,.75); campo(ch,c(.70,.75,.57),2.5,.95,43); campo(mare,c(.70,.82,.82),3,.55+.45*np.clip(1-dm/200,0,1),47); campo(roc,c(.80,.74,.64),2.5,1,53); campo(tetto&(luce>=.45),c(.72,.73,.76),1.2,1,59); campo(tetto&(luce<.45),c(.54,.56,.62),1.2,1,59); campo(muro&(buio<.2),c(1,.95,.85),1.2,1,61); campo(muro&(buio>=.2),c(.86,.76,.64),1.2,1,61); campo(barca,c(.80,.60,.42),1.2,1,67); campo(suolo,c(.93,.88,.78),2,1,71); lav*=(1-om*.20)[...,None]
fib=G(R.normal(size=(H,W)),1.0); fib/=fib.std(); macc=rum(150,83)*.013+rum(45,89)*.006; carta=c(.925,.872,.752)*(1+macc[...,None]+fib[...,None]*.008)
ink=c(.205,.135,.085); im=carta*lav; im=im*(1-penna[...,None]*.90)+ink*penna[...,None]*.90
# schizzo delle zone ignote: solo la riva e la cinta, a matita
riva=np.maximum(sola*.7,G(sagoma&(cinta|np.roll(cinta,1,0)|np.roll(cinta,1,1)),.9)*1.5); mat_=carta*(1-np.clip(riva,0,1)[...,None]*.6*(1-c(.45,.36,.28)))
def scala(a): a=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)); return a.resize((1600,2100),Image.LANCZOS)
scala(im).save(OUT+'veduta.webp',quality=80,method=6); scala(mat_).save(OUT+'ignota.webp',quality=70,method=6); scala(im).save(D+'veduta.png')
