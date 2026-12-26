import os,gzip,json,subprocess,re,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as nd
# ---- sagoma: dalla ricostruzione vista da levante (raggi paralleli, 25 cm a punto)
d=json.load(gzip.open('sagoma.json.gz','rt')); W,H=d['W'],d['H']; z=np.array(d['z'],float).reshape(H,W)/20; m=z>0; j,i=np.mgrid[:H,:W]
MARE=357; m&=(j<MARE)
roccia=Image.new('1',(W,H)); ImageDraw.Draw(roccia).polygon([(0,H),(0,0),(577,0),(577,258),(592,259),(606,252),(618,253),(634,259),(650,256),(668,262),(700,260),(742,263),(790,260),(826,264),(846,262),(858,272),(868,288),(880,297),(887,313),(899,324),(904,338),(918,346),(935,357),(935,H)],fill=1); R=np.array(roccia)
m&=R; m|=R&(i>=560)&(j>262)&(j<MARE); m|=(i>240)&(i<900)&(j>330)&(j<MARE)&R
m&=~((i<230)&(j<352)&(i<150)); lab,n=nd.label(m); g=np.bincount(lab.ravel()); g[0]=0; m=lab==g.argmax(); m=nd.binary_fill_holes(m)
S=6; big=np.array(Image.fromarray((m*255).astype('uint8')).resize((W*S,H*S),Image.BICUBIC).filter(ImageFilter.GaussianBlur(3.2)))>127
# fasce di marmo e bifore del campanile
X0,X1=433,472
for k in range(7): y=139+k*0+0
def togli(x0,y0,x1,y1): big[int(y0*S):int(y1*S),int(x0*S):int(x1*S)]=False
fasce=[165+k*13.2 for k in range(7)]
for y in fasce: togli(434.5,y,473,y+5.2)
for x in (443,458.5): togli(x,134,x+5.2,148)
for y in (202,215.2,228.4,241.6): togli(478,y,560,y+5.2)
Image.fromarray(np.where(big,0,255).astype('uint8')).convert('1').save('s.pbm'); subprocess.run(['potrace','s.pbm','-b','svg','--flat','-O','.6','-a','.9','-t','12','-o','s.svg'],check=True)
t=open('s.svg').read(); p=re.search(r'<path d="([^"]+)"',t,re.S)[1].replace('\n',' '); tr=re.search(r'transform="([^"]+)"',t)[1]
ROCCA=f'<path transform="scale({1/S}) {tr}" d="{p}"/>'      # unita': punti della sagoma, x 150..935, y 78..357
# ---- lettere: capitali "alla greca", aste svasate. Altezza 100, y in su
def poli(P,gira=True):
    if gira and sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(P,list(P[1:])+[P[0]]))<0: P=list(P)[::-1]
    return 'M'+'L'.join(f'{x:.2f} {100-y:.2f}' for x,y in P)+'Z'
def curva(C,w,n=60):   # nastro lungo una linea, larghezza w(t)
    C=np.array(C,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(C,axis=0).T))]; u=np.linspace(0,s[-1],n); q=np.stack([np.interp(u,s,C[:,k]) for k in (0,1)],1); T=np.gradient(q,axis=0); T/=np.hypot(*T.T)[:,None]; N=np.stack([-T[:,1],T[:,0]],1); h=np.array([w(a) for a in u/s[-1]])[:,None]/2; return poli(list(q+N*h)+list((q-N*h)[::-1]))
def asta(a,b,w,f=1.55): return curva([a,b],lambda t:w*(1+(f-1)*abs(2*t-1)**3.2))
def bez(*P,n=40):
    o=[]; 
    for k in range(0,len(P)-1,3):
        a,b,c,e=[np.array(x,float) for x in P[k:k+4]]; o+= [(1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*e for t in np.linspace(0,1,n)][0 if k==0 else 1:]
    return o
def anello(cx,cy,rx,ry,s0,s1):
    a=np.linspace(0,2*np.pi,90); e=[(cx+rx*np.cos(t),cy+ry*np.sin(t)) for t in a]; i=[(cx+(rx-s1)*np.cos(t+.0),cy+(ry-s0)*np.sin(t)) for t in a[::-1]]; return poli(e)+poli(i,False)
G={}
G['A']=(84,asta((40,98),(6,0),9,1.6)+asta((43,98),(78,0),15,1.4)+asta((22,97),(62,97),7,1.7)+curva([(20,43),(41.5,27),(63,43)],lambda t:6.5))
G['V']=(80,asta((5,98),(39,3),15,1.4)+asta((75,98),(41,3),9,1.6))
G['O']=(88,anello(44,50,42,50,8,15))
G['N']=(84,asta((10,0),(10,100),9,1.6)+asta((74,0),(74,100),9,1.6)+poli([(5.5,100),(17,100),(78.5,0),(67,0)]))
G['S']=(62,curva(bez((55,84),(46,99),(9,101),(9,74),(9,52),(54,54),(54,27),(54,-2),(14,-1),(5,17)),lambda t:8+7.5*np.sin(np.pi*t)**2+4.5*abs(2*t-1)**10))
G['1']=(38,asta((24,0),(24,100),13,1.5)+poli([(24,100),(16,100),(2,83),(7,76),(24,88)]))
G['5']=(60,poli([(13,100),(53,100),(53,91),(22,91),(20.6,58),(20,55),(11.5,49)])+curva(bez((17,57.5),(33,67),(53,57),(53,31),(53,5),(26,-5),(5,11)),lambda t:6.5+8.5*np.sin(np.pi*t)**1.5+3.5*max(0,2*t-1)**10))
G['2']=(62,curva(bez((8,78),(12,104),(52,105),(51,73),(50,50),(24,30),(9,4)),lambda t:8+7*np.sin(np.pi*min(1,t*1.15))**2)+poli([(3,0),(58,0),(58,9),(9,9)]))
G['·']=(30,poli([(15,60),(24,50),(15,40),(6,50)]))
def scritta(s,x,y,h,sp=16,anchor='m'):
    K={('A','V'):-22,('V','O'):-8,('O','N'):2,('N','A'):-4,('S','A'):-6,('1','5'):0}; w=0; o=''
    for k,c in enumerate(s):
        if c==' ': w+=44; continue
        o+=f'<path transform="translate({w:.1f} 0)" d="{G[c][1]}"/>'; w+=G[c][0]+sp+K.get((c,s[k+1] if k+1<len(s) else ''),0)
    w-=sp; q=h/100; return f'<g transform="translate({x-(w*q/2 if anchor=="m" else 0):.1f} {y-h:.1f}) scale({q:.4f})">{o}</g>', w*q
ROSSO,BIANCO,NOTTE='#b4232a','#f6efe0','#101617'
def svg(n,w,h,c): open(n,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}">{c}</svg>')
def rocca(x,y,k): return f'<g transform="translate({x} {y}) scale({k}) translate(-226 -357)">{ROCCA}</g>'
if __name__=='__main__':
    f=rocca(112,440,1.44)+scritta('SAVONA',600,650,152,30)[0]+scritta('1525',600,762,72,30)[0]
    a0,a1=400,800; band=f'<rect width="1200" height="820" fill="{ROSSO}"/><rect x="{a0}" width="{a1-a0}" height="820" fill="{BIANCO}"/>'
    svg('A.svg',1200,820,f'<defs><clipPath id="c"><rect x="{a0}" width="{a1-a0}" height="820"/></clipPath><g id="f">{f}</g></defs>{band}<mask id="l"><rect width="1200" height="820" fill="#fff"/><rect x="{a0}" width="{a1-a0}" height="820" fill="#000"/></mask><g fill="{BIANCO}" mask="url(#l)"><use href="#f"/></g><g fill="{ROSSO}" clip-path="url(#c)"><use href="#f"/></g>')
    k=1.55; x=52; y=600; anno=scritta('1525',x+k*(745-226),y-k*108,104,24)[0]; nome=lambda sp,h: scritta('SAVONA',x+k*(566-226),y-18,h,sp)[0]
    for n,fondo,corpo,dentro,data in (('C',BIANCO,ROSSO,BIANCO,ROSSO),('D',NOTTE,ROSSO,BIANCO,BIANCO),('E',ROSSO,BIANCO,ROSSO,BIANCO)):
        svg(n+'.svg',1200,820,f'<rect width="1200" height="820" fill="{fondo}"/><g fill="{corpo}">{rocca(x,y,k)}</g><g fill="{dentro}">{nome(46,108)}</g><g fill="{data}">{anno}</g>')
    svg('logo_trasparente.svg',1200,470,f'<g transform="translate(0 -150)"><g fill="{ROSSO}">{rocca(x,y,k)}</g><g fill="{BIANCO}">{nome(46,108)}{anno}</g></g>')
