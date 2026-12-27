// Le stoffe e il cuoio addosso al protagonista (figure.js li chiama solo per lui): scala della trama in metri, rilievo, ruvidezza, pelo e usura.
// Nessuna tessitura nuova: sono i quattro panni fotografati di tex/gente (0 lana, 1 lino, 2 cuoio, 3 velluto), letti a due scale.
const GLSL=`
// tre facce del corpo a riposo, scala in giri al metro
vec4 panno(vec3 p,vec3 w,float sc,float s){ vec3 q=p*sc; return texture(uMat,vec3(q.zy,s))*w.x+texture(uMat,vec3(q.xz,s))*w.y+texture(uMat,vec3(q.xy,s))*w.z; }
// quale stoffa: 0 sovramaglia e cappuccio, 1 corpetto e gonnella (lana grossa), 2 calze, 3 lino, 4 stivali
int capoE(int t,int s){ return t==5?0:t==4?1:t==6?2:t==7?4:3; }
float scalaE(int c){ return c==0?5.6:c==1?4.2:c==2?7.5:c==3?3.6:6.5; }      // giri al metro: la lana grossa ha il punto piu' largo
float rilievoE(int c){ return c==0?2.1:c==1?1.7:c==2?1.9:c==3?1.35:1.5; }
void usuraE(inout vec3 c,inout float r,int k,vec3 p,vec3 w,float lu){
  vec4 m=panno(p+.37,w,k==4?3.1:1.3,2.); float chiazza=m.b*2.-1., fine=lu-1.;      // chiazze larghe dal cuoio fotografato
  if(k<2){ c*=1.+chiazza*(k==1?.05:.12)+clamp(fine,-.5,.5)*(k==1?.14:.20); r=clamp(.93+(r-.85)*.5,.80,1.);
    float orlo=k==0?(1.-smoothstep(.004,.030,abs(p.y-1.192)))*step(abs(p.x),.24)*step(p.y,1.25):1.-smoothstep(.0,.045,p.y-.700); // gli orli si sbiadiscono e si impolverano
    c=mix(c,c*1.22+vec3(.010,.008,.006),orlo*clamp(.45+chiazza,0.,1.)); }
  else if(k==2){ float gin=exp(-pow((p.y-.515)/.055,2.))*smoothstep(.0,.04,p.z); c*=1.+chiazza*.14+fine*.18; c=mix(c,c*1.7+vec3(.016,.012,.009),gin*clamp(.55+chiazza*1.5,0.,1.)); r=mix(.92,.78,gin); }
  else if(k==3){ float ax=abs(p.x), polso=smoothstep(.440,.500,ax), gomito=exp(-pow((ax-.335)/.035,2.))*smoothstep(.0,.03,-p.z+.04); c*=1.+chiazza*.05+clamp(fine,-.4,.4)*.10; c*=mix(vec3(1.),vec3(.84,.79,.70),max(polso*.7,gomito*.6)*clamp(.6+chiazza*1.5,0.,1.)); r=clamp(r+.04,.70,.90); }
  else { float punta=smoothstep(.150,.215,p.z)*(1.-smoothstep(.045,.085,p.y)), tacco=(1.-smoothstep(-.050,-.020,p.z))*(1.-smoothstep(.030,.060,p.y)), graffi=clamp(.35+m.b*4.-1.9,0.,1.), suola=1.-smoothstep(.008,.016,p.y), piega=exp(-pow((p.y-.105)/.030,2.)), bocca=smoothstep(.325,.355,p.y);
    c*=1.+chiazza*.42; r=clamp(.40+(1.-m.a)*-.25+m.a*.35,.42,.72);
    float liso=clamp((punta+tacco)*graffi+bocca*.45,0.,1.); c=mix(c,c*1.75+vec3(.022,.014,.008),liso); r=mix(r,.82,liso);
    c*=1.-piega*clamp(.2-chiazza,0.,1.)*.45; c=mix(c,c*.38,suola); r=mix(r,.9,suola); } }
// ---- cuciture, fettucce e finiture. Si disegna solo DOVE stanno (misure in metri a riposo); la trama resta quella fotografata. Ogni cosa piu' sottile di un pixel sfuma nella sua media, cosi' da lontano non sfarfalla.
// vOr.x: ORLO (.08) meno la distanza dall'orlo della stoffa, 0 se lontano o ignoto; vOr.y: cammino lungo l'orlo, zero davanti (cintura.js, orli)
float gAl=0.;      // rilievo della finitura (m), diventa normale in fondo
float lineaE(float d,float w,float px){ return clamp((w-abs(d))/px+.5,0.,1.)*min(1.,2.*w/px); }
float fasciaE(float d,float a,float b,float px){ return clamp((d-a)/px+.5,0.,1.)*clamp((b-d)/px+.5,0.,1.); }
// punti a mano: trattini lunghi 'pieno' (0-1) ogni 'passo' lungo s, a distanza d dalla riga, appena irregolari
float puntiE(float d,float s,float passo,float pieno,float w,float px){ float u=s/passo, i=floor(u), f=fract(u)-.5, a=sin(i*12.9898)*.5; d+=a*w*.5; float q=px/passo, t=clamp((pieno*(.5+a*.10)-abs(f))/max(q,.02)+.5,0.,1.); return mix(t,pieno,smoothstep(.25,.7,q))*lineaE(d,w,px); }
// una cucitura: solco dove i due lembi si incontrano, lana che si increspa a ogni punto
void cucituraE(inout vec3 c,float d,float s,float px,float vi,vec3 filo){ if(abs(d)>.02) return; float sol=lineaE(d,.0009,px); c*=1.-.50*sol; c*=1.-.14*exp(-d*d/2.5e-5); gAl+=vi*(-.0011*exp(-d*d/2.2e-6)+.00055*exp(-pow((abs(d)-.005)/.0035,2.))*(.65+.35*sin(s*6.2832/.0085))); c=mix(c,filo,.75*puntiE(abs(d)-.0032,s,.0085,.52,.00055,px)); }
// fettuccia tessuta, cucita sull'orlo a sopraggitto: a..b dalla fine della stoffa
void fettucciaE(inout vec3 c,inout float r,float d,float s,float a,float b,float px,float vi,vec3 tinta,vec3 vivo,float tela){ float k=fasciaE(d,a,b,px); if(k>0.){ float m=(a+b)*.5, h=(b-a)*.5; vec3 t=tinta*mix(.70,1.25,clamp(tela,0.,1.)); t=mix(t,vivo*mix(.75,1.2,tela),fasciaE(abs(d-m),h*.50,h*.74,px)); t*=1.-.10*(1.-smoothstep(.25,.7,px/.0022))*step(.5,fract(s/.0022+d/.0030)); c=mix(c,t,k); r=mix(r,.93,k); } gAl+=vi*.0008*smoothstep(a-.0004,a+.0008,d)*(1.-smoothstep(b-.0008,b+.0004,d)); float om=exp(-pow((d-b-.0007)/.0012,2.))+exp(-pow((d-a+.0005)/.0010,2.)); c*=1.-.40*om*min(1.,.0024/px); c=mix(c,vivo*.9,.65*(puntiE(d-b,s,.0062,.34,.0010,px)+puntiE(d-a,s+.003,.0062,.34,.0010,px))); }
void ornaE(inout vec3 c,inout float r,int t,int kv,vec3 p,vec3 n){
  float px=max(length(fwidth(p))*.72,1e-5), vi=1.-smoothstep(.0009,.0030,px), d=vOr.x>.0005?.08-vOr.x:1., s=vOr.y; float salto=1.-smoothstep(2.2,3.5,fwidth(s)/px); /* dove il cammino ricomincia da capo non si disegna */ bool capp=kv==10, pan=t==5&&!capp&&p.y<1.10;
  vec3 w=pow(abs(n),vec3(6.)); w/=w.x+w.y+w.z; float tela=clamp(panno(p,w,9.,1.).b*2.-.5,0.,1.);
  const vec3 OCRA=vec3(.205,.118,.047), GUADO=vec3(.034,.046,.058), CRUDO=vec3(.42,.36,.25); vec3 stesso=c*1.55+vec3(.012,.008,.006);
  float th=atan(p.x,p.z-.02), qc=1.049-.007*cos(th)+.0025*sin(th);      // la mezzeria della cinta, come in cintura.js
  if(t==4||t==5&&pan){ // contatto: la stoffa si infossa sotto la cinta, e da li' la gonnella parte arricciata
    float e=max(abs(p.y-qc)-.0125,0.); c*=1.-.55*exp(-e/.0055)*(1.-smoothstep(.004,.010,px)*.4); if(p.y<qc){ float g=exp(-e/.030)*smoothstep(0.,.004,e), a=th*31.+1.3*sin(th*5.)+.6*sin(th*11.+2.); float f=sin(a); c*=1.-.26*g*smoothstep(.1,-1.,f); gAl+=.0020*g*f*(1.-smoothstep(.004,.012,px)); } }
  if(capp){
    fettucciaE(c,r,d,s,.0025,.0095,px,vi,OCRA,OCRA*.55,tela);
    // l'unico ricamo: una spina di losanghe a punto filza e un punto di guado in mezzo
    if(d<.030){ float P=.0150, f=abs(fract(s/P)-.5)*2., k=salto*(1.-smoothstep(.30,.75,px/P)); float y=(d-.0185)/.0052; float ro=abs(f+abs(y)-1.)*.0052, lo=lineaE(ro,.00085,px)*step(abs(y),1.02), pt=lineaE((f+abs(y)*1.0)*.0052,.0016,px), tr=mix(1.,step(.22,fract((f*.0075+abs(y)*.0052)/.0026)),1.-smoothstep(.0006,.0016,px)); vec3 z=mix(c,OCRA*1.55,.90*lo*tr); z=mix(z,GUADO*1.5,.90*pt); c=mix(mix(c,OCRA,.22*step(abs(y),1.)),z,k); gAl+=vi*.0004*(lo+pt); }
    if(n.y>-.3||p.z<0.) cucituraE(c,p.x,p.y+p.z,px,vi*step(.03,d),stesso); }
  else if(pan){ float ds=.0905-.0800*(p.y-.730)-abs(s), db=p.y-.7295; d=min(ds,db); s=ds<db?p.y:s; fettucciaE(c,r,d,s,.0040,.0115,px,vi,OCRA,OCRA*.50,tela); }
  else if(t==5){ // sovramaglia
    if(abs(p.x)<.19&&p.y<1.24){ d=p.y-1.1255-.0015*sin(th*3.+1.); s=th*.165; }
    fettucciaE(c,r,d,s,.0050,.0160,px,vi,OCRA,GUADO,tela);
    c=mix(c,stesso,.6*puntiE(d-.0215,s,.0075,.5,.0005,px));
    if(d>.024){ float ax=abs(p.x); if(n.y>.25&&p.y>1.33) cucituraE(c,p.z-.018-.03*smoothstep(.10,.03,ax),ax,px,vi,stesso); else if(p.y<1.30&&ax<.19) cucituraE(c,(p.z-.030)+step(.5,1.-abs(n.x))*.1,p.y,px,vi,stesso);
      float g=ax-.172-.055*smoothstep(1.28,1.42,p.y)*(1.-smoothstep(1.42,1.49,p.y)*1.1)+.02; if(p.y>1.29&&p.y<1.50) cucituraE(c,g,p.y+p.z,px,vi,stesso); } }
  else if(t==4&&p.y<qc){ // gonnella: balza d'orlo riportata, cuciture ai fianchi, un rammendo
    float b=fasciaE(d,-.01,.0200,px); c=mix(c,c*vec3(.50,.50,.54),b); gAl+=vi*.0007*b; c*=1.-.30*exp(-pow((d-.0208)/.0011,2.))*min(1.,.0022/px); c=mix(c,OCRA*.95,.80*puntiE(d-.0172,s,.0080,.55,.00065,px));
    if(d>.022&&abs(n.x)>.45) cucituraE(c,p.z-.020,p.y,px,vi,stesso);
    vec2 q=vec2((th-.74)*.225,p.y-.800); q=mat2(.985,-.174,.174,.985)*q; q+=.0012*vec2(sin(q.y*170.),sin(q.x*140.+1.)); vec2 a=abs(q)-vec2(.0235,.0270); float o=max(a.x,a.y), z=clamp(-o/px+.5,0.,1.); if(o<.008){ vec4 m=panno(p.yxz*1.0+.21,w,3.1,0.); c=mix(c,vec3(.092,.060,.037)*mix(.6,1.4,m.b),z*.92); gAl+=vi*.0011*z; c*=1.-.38*exp(-pow((o-.0006)/.0012,2.))*min(1.,.0024/px); float l=a.x>a.y?q.y:q.x, f=puntiE(o+.0018,l,.0068,.30,.0024,px); c=mix(c,CRUDO*.75,.85*f); gAl-=vi*.0004*f; } }
  else if(t==4){ // corpetto: trapunta a coste larghe, chiuso davanti da un laccio (il cordoncino e' in cintura.js)
    float u=th*.158, P=.0235, i=abs(u)-.0235, f=(fract(i/P+.5)-.5)*P; float ko=smoothstep(.0165,.0215,abs(u)); { gAl+=vi*ko*(-.0013*exp(-f*f/6.5e-6)+.0005*cos(f/P*6.2832)); c*=1.-.24*ko*exp(-f*f/3.0e-6)*min(1.,.003/px); c=mix(c,stesso,.60*ko*puntiE(f,p.y,.0055,.55,.0005,px)); }
    if(p.z>.05&&abs(u)<.03){ float al=smoothstep(1.062,1.10,p.y), ap=.0024+.0042*al, z=clamp((ap-abs(u))/px+.5,0.,1.); vec4 m=panno(p,w,3.6,1.); vec3 li=vec3(.36,.33,.27)*mix(.55,1.15,m.b)*(.45+.55*smoothstep(ap,ap*.3,abs(u))); c=mix(c,li,z); gAl-=vi*.0014*z; c*=1.-.35*exp(-pow((abs(u)-ap-.0008)/.0010,2.))*min(1.,.002/px); c=mix(c,stesso,.75*puntiE(abs(u)-ap-.0030,p.y,.0055,.5,.0005,px));
      float y=p.y-1.078, j=clamp(floor(y/.017+.5),0.,4.); vec2 q=vec2(abs(u)-.0125,y-j*.017); float R=length(q), an=lineaE(R-.0024,.0010,px); c=mix(c,OCRA*.8,an*.85); gAl+=vi*.0005*an; c*=1.-.85*clamp((.0014-R)/px+.5,0.,1.); } }
  else if(t==8&&abs(p.x)>.30){ // polsino: fascetta cucita, la manica ci entra arricciata, un bottoncino di peltro
    float po=1.-smoothstep(.0195,.0215,d), g=salto*smoothstep(.0205,.024,d)*(1.-smoothstep(.028,.072,d)), a=s*6.2832/.0078+.9*sin(s*70.); c*=mix(1.,1.06,po); gAl+=vi*(.0009*po+.0013*g*sin(a)); c*=1.-.30*g*smoothstep(0.,-1.,sin(a))*(1.-smoothstep(.0025,.006,px)); c*=1.-.42*exp(-pow((d-.0208)/.0011,2.))*min(1.,.0024/px); c=mix(c,c*.52,.8*(puntiE(d-.0176,s,.0058,.5,.0005,px)+puntiE(d-.0034,s,.0058,.5,.0005,px)));
    vec2 q=vec2(s,d-.0105); float R=length(q), b=clamp((.0048-R)/px+.5,0.,1.); c*=1.-.5*exp(-pow(max(R-.0048,0.)/.0016,2.))*step(d,.08); if(b>0.){ float cu=1.-R*R/2.3e-5; c=mix(c,vec3(.235,.225,.205)*(.65+.5*clamp(cu,0.,1.)),b); r=mix(r,.42,b); gM=max(gM,b*.85); gAl+=vi*.0022*sqrt(max(cu,0.)); } }
  else if(t==6){ if(n.z<-.2&&p.y<.80){ float gx=mix(.186,.105,smoothstep(.30,.85,p.y)); cucituraE(c,abs(p.x)-gx,p.y,px,vi*.7,stesso); } }
  else if(t==7){ // stivali: guardolo e suola, cucitura dietro, risvolto alto
    vec3 spago=vec3(.23,.165,.090); float sb=length(p.xz-vec2(p.x>0.?.185:-.185,.02))*.0+atan(p.x-(p.x>0.?.185:-.185),p.z-.075)*.10;
    c*=1.-.55*lineaE(p.y-.0165,.0013,px); c=mix(c,spago,.85*puntiE(p.y-.0205,sb,.0075,.58,.0008,px)*step(abs(n.y),.92)); gAl-=vi*.0010*exp(-pow((p.y-.0165)/.0014,2.));
    if(p.y>.125){ float cx=p.x>0.?1.:-1.; if(n.z<-.15&&p.y<.318) cucituraE(c,(p.x*cx-.183-.02*(p.y-.12)),p.y,px,vi,spago*.9);
      float ri=smoothstep(.3165,.3185,p.y); c=mix(c,c*vec3(1.30,1.22,1.12)+vec3(.010,.006,.003),ri*.75); c*=1.-.62*exp(-pow((p.y-.3155)/.0022,2.))-.22*smoothstep(.300,.316,p.y)*(1.-ri); gAl+=vi*.0016*ri; float an=atan(p.z-.03,p.x*cx-.185)*.066; c=mix(c,spago,.85*(puntiE(p.y-.3225,an,.0082,.55,.0007,px)+puntiE(p.y-.3480,an,.0082,.55,.0007,px))); } }
}
`;
export function panniEroe(s){
  const cambia=(a,b)=>{ if(!s.fragmentShader.includes(a)){ console.warn('panni_eroe: non trovo '+a.slice(0,40)); return; } s.fragmentShader=s.fragmentShader.replace(a,()=>b); };
  cambia('void main() {','varying vec2 vOr;\n'+GLSL+'void main() {');
  // quanto manca all'orlo viaggia in aF (misure del viso, che sulla stoffa non servono): gli attributi liberi sono finiti. x: distanza, yz: cammino a 16 bit; tutto zero dove non e' misurato, e non si disegna nulla
  s.vertexShader=s.vertexShader.replace(/\baF\.([xyzw])/g,'(aN.w<3.5||aN.w>21.?aF.$1:0.)').replace('#include <common>','#include <common>\nvarying vec2 vOr;').replace('vRip=rP;',()=>`vRip=rP; vOr=vec2(0.);
#ifdef VISO
 if(aN.w>3.5&&aN.w<21.) vOr=vec2(aF.x*.08,dot(aF.yz,vec2(255.*256.,255.))/32767.5-1.);
#endif
`);
  // la gonna che si ripiega su se stessa in corsa mostra per un attimo il rovescio di qualche triangolo: con la normale girata sembrava uno strappo nero. Qui la faccia si decide da come guarda la stoffa, non dal verso del triangolo
  cambia('vec3 NN=normalize(vNormal)*(gl_FrontFacing?1.:-1.);','bool gonna=(vTip.x==4||vTip.x==5&&vTip.y!=10)&&vRip.y<1.; bool piega=vTip.x==8&&vRip.y>1.&&abs(vRip.x)>.22&&abs(vRip.x)<.45; vec3 NN=normalize(vNormal)*(piega?(dot(vNormal,vViewPosition)>=0.?1.:-1.):gl_FrontFacing||gonna&&dot(vNormal,vViewPosition)>=0.?1.:-1.);');
  cambia('#include <normal_fragment_begin>','#include <normal_fragment_begin>\n if((vTip.x==4||vTip.x==5&&vTip.y!=10)&&vRip.y<1.||(vTip.x==8&&vRip.y>1.&&abs(vRip.x)>.22&&abs(vRip.x)<.45)){ normal=normalize(vNormal)*(!(vTip.x==8&&vRip.y>1.&&abs(vRip.x)>.22&&abs(vRip.x)<.45)&&gl_FrontFacing||dot(vNormal,vViewPosition)>=0.?1.:-1.); nonPerturbedNormal=normal; }');
  cambia('vec3 p=vRip*sc, w=pow(abs(vRn),vec3(6.)); w/=w.x+w.y+w.z;','int kE=capoE(t,vTip.y); sc=scalaE(kE); vec3 p=vRip*sc, w=pow(abs(vRn),vec3(6.)); w/=w.x+w.y+w.z;');
  cambia('float lu=q.b*2.; c=col*mix(1.,lu,mat<2?.75:.8);','float lu=q.b*2.; if(kE==4) col*=vec3(1.12,1.,.90); c=col*mix(1.,lu,kE<2?1.15:kE==4?.85:1.);');
  if(s.fragmentShader.includes('float k=vic*')) /* da lontano il rilievo non c'e' */ cambia('float k=vic*(mat==4?.5:1.15);','float k=vic*rilievoE(kE);');
  cambia('  diffuseColor.rgb=c; }',`  if(t>=4&&t<=8) usuraE(c,gR,capoE(t,vTip.y),vRip,pow(abs(vRn),vec3(6.))/dot(pow(abs(vRn),vec3(6.)),vec3(1.)),texture(uMat,vec3(vRip.xy*scalaE(capoE(t,vTip.y)),float(t==8?1:t==7?2:0))).b*2.);
  // le finiture, e il loro rilievo
  if(t>=4&&t<=8){ ornaE(c,gR,t,vTip.y,vRip,normalize(vRn)); vec3 vp=-vViewPosition, sx=dFdx(vp), sy=dFdy(vp), R1=cross(sy,NN), R2=cross(NN,sx); float dt=dot(sx,R1), pm=max(length(sx),1e-6); vec2 dh=clamp(vec2(dFdx(gAl),dFdy(gAl)),-.9*pm,.9*pm); gN-=(sign(dt)*(dh.x*R1+dh.y*R2))/max(abs(dt),1e-9); }
  diffuseColor.rgb=c; }`);
  cambia('if(gPelle>.5){ material.specularColor=vec3(.028); material.specularColorBlended=vec3(.028); }','if(gPelle>.5){ material.specularColor=vec3(.028); material.specularColorBlended=vec3(.028); }\n else if(vTip.x>=4&&vTip.x<=8){ float f0=vTip.x==7?.04:.018; material.specularColor=vec3(f0); material.specularColorBlended=vec3(f0); material.specularF90=vTip.x==7?1.:.35; }      // il panno non luccica di taglio');
}
