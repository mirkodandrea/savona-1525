// Pavimentazioni delle vie: ogni punto sa a quale tratto di strada appartiene (vie.png) e da li' ricava la distanza dall'asse e lungo l'asse, cosi' i filari girano con la via.
// Tipi e regole in generatore/selciati.py, fonti in generatore/selciati.py: 1 carruggio, 2 via principale, 3 Chiappinata in lastre, 4 ciottoli, 5 piazza, 6 calata, 7 borgo in terra.
import * as THREE from 'three'; import { vv } from './versione.js';
export const vieU={uVie:{value:null}};
// una sola texture (lo shader del terreno e' gia' al limite dei campionatori): 1024 righe di maschera, sotto la tabella dei tratti, 5 punti ciascuno con due numeri da 16 bit
export async function caricaVie(TL){ const [t,b]=await Promise.all([TL.loadAsync(vv('data/vie.png')),fetch(vv('data/vie.bin')).then(r=>r.arrayBuffer())]), N=1024, a=new Float32Array(b), n=a.length/16, H=Math.ceil(n/200), d=new Uint8Array(N*(N+H)*4);
  const c=document.createElement('canvas'); c.width=c.height=N; const x=c.getContext('2d',{willReadFrequently:true}); x.drawImage(t.image,0,0); d.set(x.getImageData(0,0,N,N).data); t.dispose(); c.width=c.height=1;
  const q=v=>Math.max(0,Math.min(65535,Math.round(v*65535))), g=(z,x)=>(Math.atan2(z,x)/(2*Math.PI)+1)%1;
  for(let i=0;i<n;i++){ const s=a.subarray(i*16,i*16+16), o=((N+Math.floor(i/200))*N+(i%200)*5)*4, V=[(s[0]+700)/1400,(s[1]+1000)/1400,(s[2]+700)/1400,(s[3]+1000)/1400,g(s[5],s[4]),g(s[7],s[6]),s[8]/1024,s[10]/128].map(q); V.forEach((v,k)=>{ d[o+k*2]=v>>8; d[o+k*2+1]=v&255; }); d[o+16]=s[11]; d[o+17]=Math.min(255,s[12]*500); d[o+18]=s[13]; }
  const r=new THREE.DataTexture(d,N,N+H,THREE.RGBAFormat,THREE.UnsignedByteType); r.minFilter=r.magFilter=THREE.NearestFilter; r.generateMipmaps=false; r.needsUpdate=true; vieU.uVie.value=r; }
// quattro strati da 512 (2,12 m): spina, costa, ciottoli, faccia della lastra. RG pendenza, B altezza, A numero del pezzo
let _s=null; export function stratiSelciato(L,manda){ if(_s) return _s; const t=_s=new THREE.DataArrayTexture(new Uint8Array(16),1,1,4); t.wrapS=t.wrapT=THREE.RepeatWrapping; t.minFilter=THREE.LinearMipmapLinearFilter; t.magFilter=THREE.LinearFilter; t.generateMipmaps=true; t.anisotropy=8; t.needsUpdate=true;
  const px=n=>new Promise((ok,no)=>L.load('tex/'+n,q=>{ const w=q.image.width, h=q.image.height, c=document.createElement('canvas'); c.width=w; c.height=h; const x=c.getContext('2d',{willReadFrequently:true}); x.drawImage(q.image,0,0); const d=x.getImageData(0,0,w,h).data; q.dispose(); c.width=c.height=1; ok([d,w]); },undefined,no));
  Promise.all([px('selciati_rilievo.jpg'),px('selciati_toni.png')]).then(([[a,w],[b]])=>{ const d=new Uint8Array(a.buffer); for(let i=0;i<d.length;i+=4) d[i+3]=b[i]; t.dispose(); t.image={data:d,width:w,height:w,depth:4}; t.needsUpdate=true; manda(t); }).catch(console.error); return t; }
export const GLSL_VIE=`
uniform sampler2D uVie; uniform highp sampler2DArray uSel;
// un tratto: uv = metri lungo l'asse e di lato, dr = direzione; dv = distanza dal bordo (positiva dentro); inf = tipo, mezza larghezza, pendenza, seme
vec4 due16(ivec2 k){ vec4 v=floor(texelFetch(uVie,k,0)*255.+.5); return vec4((v.x*256.+v.y)/65535.,(v.z*256.+v.w)/65535.,v.x,v.y); }
void tratto(int id,vec2 p,out vec2 uv,out vec2 dr,out float dv,out vec4 inf){ ivec2 k=ivec2((id%200)*5,1024+id/200); vec2 a=due16(k).xy*1400.-vec2(700.,1000.), b=due16(k+ivec2(1,0)).xy*1400.-vec2(700.,1000.), g=due16(k+ivec2(2,0)).xy*6.2831853, q=due16(k+ivec2(3,0)).xy*vec2(1024.,128.); vec3 r=floor(texelFetch(uVie,k+ivec2(4,0),0).rgb*255.+.5);
  float L=max(length(b-a),.01); dr=(b-a)/L; vec2 e=p-a, m=vec2(cos(g.x),sin(g.x)), n=vec2(cos(g.y),sin(g.y)); float dA=dot(e,m)/dot(dr,m), dB=dot(b-p,n)/dot(dr,n), t=dA/max(dA+dB,.05), ti=mod(r.x,16.), ca=floor(r.x/16.);
  uv=vec2(q.x+t*L,dr.x*e.y-dr.y*e.x); dv=q.y-abs(uv.y); if(ca==1.||ca==3.) dv=min(dv,t*L+.02); if(ca>=2.) dv=min(dv,(1.-t)*L+.02);
  if(ti==6.) dv=-length(e-dr*clamp(dot(e,dr),0.,L)); inf=vec4(ti,q.y,r.y/500.,r.z); }
// lastre a corsi irregolari attraverso la via: distanza dal giunto, numero della lastra, verso dello smusso
vec4 lastra(vec2 q,float L,float W,float s){ q+=.030*(vec2(vn(q*3.1+s),vn(q*3.1+s+17.))-.5)*2.+.009*(vec2(vn(q*13.+s),vn(q*13.+s+9.))-.5)*2.; float i=floor(q.x/L), f=q.x/L-i, a=.50*(h21(vec2(i,s))-.5), b=1.+.50*(h21(vec2(i+1.,s))-.5); if(f<a){ i-=1.; b=a+1.; a=.50*(h21(vec2(i,s))-.5); f+=1.; } else if(f>b){ i+=1.; a=b-1.; b=1.+.50*(h21(vec2(i+1.,s))-.5); f-=1.; }
  float o=q.y/W+h21(vec2(i,s+5.))*3., j=floor(o), g=o-j, c=.60*(h21(vec2(j,i+s))-.5), d=1.+.60*(h21(vec2(j+1.,i+s))-.5); if(g<c){ j-=1.; d=c+1.; c=.60*(h21(vec2(j,i+s))-.5); g+=1.; } else if(g>d){ j+=1.; c=d-1.; d=1.+.60*(h21(vec2(j+1.,i+s))-.5); g-=1.; }
  float x0=(f-a)*L, x1=(b-f)*L, y0=(g-c)*W, y1=(d-g)*W, k=h21(vec2(i+s,j*1.7+3.)), z=0.; if(k>.62&&W<2.){ float t=(k-.62)*1.2+.27, m=k>.80?(d-c)*W*t+.25*(f-.5)*L:(b-a)*L*t; if(k>.80){ if(y0<m){ y1=m-y0; z=.37; } else y0-=m; } else if(L<2.){ if(x0<m){ x1=m-x0; z=.61; } else x0-=m; } }      // pezzi spezzati
  float x=min(x0,x1), y=min(y0,y1), h=fract(h21(vec2(i*3.7+j,j+s))+z); return vec4(min(x,y)-.016*smoothstep(.09,.0,x+y),h,x<y?(x0<x1?1.:2.):(y0<y1?3.:4.),fract(h*7.13+k)); }
// colori dei mattoni savonesi visti nello scavo: ocra pallido, rosa, rosso, ferrioli bruni troppo cotti; mz sposta la mescola da una partita all'altra
vec3 mattoneC(float t,float mz){ t=clamp(t*1.02+(mz-.5)*.50,0.,1.); vec3 a=vec3(.318,.255,.165), b=vec3(.300,.192,.133), c=vec3(.205,.106,.074), d=vec3(.112,.082,.072); return t<.40?mix(a,b,smoothstep(.18,.40,t)):t<.80?mix(b,c,smoothstep(.50,.74,t)):mix(c,d,smoothstep(.82,.94,t)); }
vec3 ciottoloC(float t){ return t<.55?mix(vec3(.200,.205,.190),vec3(.290,.272,.232),t/.55):t<.9?mix(vec3(.250,.215,.165),vec3(.165,.180,.158),(t-.55)/.35):vec3(.40,.385,.35); }
vec3 pietraC(float t){ return mix(mix(vec3(.105,.110,.098),vec3(.205,.193,.163),smoothstep(.05,.80,t)),vec3(.160,.132,.100),step(.88,t)); }
`;
export const GLSL_SELCIATO=piena=>`
      { ivec2 vk=ivec2(floor(su*1024.)); vec3 vm=(su.x>0.&&su.x<1.&&su.y>0.&&su.y<1.)?floor(texelFetch(uVie,vk,0).rgb*255.+.5):vec3(0.); int iA=int(vm.r)+(int(vm.b)>>4)*256, iB=int(vm.g)+(int(vm.b)&15)*256;
      float px=max(length(gx),length(gy)), lastr=max(sm.r,quai); if(iA>0||lastr>.02){
      vec2 uv=p, dr=vec2(1.,0.), uv2, dr2; float dv=-9., dv2; vec4 vi=vec4(4.,9.,0.,3.), vi2; if(iA>0){ tratto(iA,p,uv,dr,dv,vi); if(iB>0&&(dv<0.||vi.x==6.)){ tratto(iB,p,uv2,dr2,dv2,vi2); if(dv2>dv&&(vi.x==6.||vi2.x!=6.)||(vi.x!=6.&&vi2.x==6.&&dv<-.6)){ uv=uv2; dr=dr2; dv=dv2; vi=vi2; } } }
      vec2 nr=vec2(-dr.y,dr.x); float ti=vi.x, hw=vi.y, av=abs(uv.y), lt=sign(uv.y), se=vi.w, muro=s2.g*6., n1=vn(p*2.3+5.), n2=vn(p*7.1), n3=fbm(p*.55+13.), n4=fbm(p*1.7+41.), vicP=1.-smoothstep(.006,.024,px);
      if(ti==7.){ // borgo in terra: due solchi di carro che si perdono e si ritrovano, colmo d'erba in mezzo
        float on=.22*(fbm(vec2(uv.x*.13,se))-.5)*2., so=abs(abs(uv.y-on)-.64), fo=smoothstep(.25,.55,vn(vec2(uv.x*.11,lt+se)))*smoothstep(-.6,.2,dv), k=smoothstep(.20,.03,so)*fo*sm.b; c*=1.-.38*k; vec2 ds=vec2(0.,-sign(abs(uv.y-on)-.64)*sign(uv.y-on)*.42*smoothstep(.0,.07,so)*smoothstep(.24,.12,so)*fo*sm.b); vieM-=nr*ds.y*(1.-smoothstep(40.,120.,dist)); viR.y=k*.35*smoothstep(.55,.7,n4); c=mix(c,prato*vec3(.8,1.,.7),smoothstep(.30,.10,abs(uv.y-on))*smoothstep(.42,.62,n4)*sm.b*.6);
      } else {
      // fin dove arriva: bordo sbrecciato; se tra il filo della via e il muro resta una striscia, il lastrico arriva al muro
      if(ti>=5.||iA==0) sel=max(smoothstep(.35,.65,sm.r+.35*(n2-.5)),ti==6.||iA==0?quai:0.); else { float e=dv+.16*(n1-.5)+.06*(n2-.5); sel=max(smoothstep(-.03,.05,e),smoothstep(1.35,1.15,muro-min(e,0.))*step(dv,.2)*step(.25,sm.r+sm.b)); }
      if(sel>.004){
      vec2 gX2=vec2(dot(gx,dr),dot(gx,nr)), gY2=vec2(dot(gy,dr),dot(gy,nr)), q=uv; float lay=0., pie=0., slo=0., gir=0., can=0., mz=.5, ced=0.; vec4 la=vec4(1.);
      // ogni frontista lastricava il suo pezzo: posa e partita di mattoni cambiano da una casa all'altra e sui due lati
      float ce=uv.x/6.4+se*.37, ci=floor(ce+.22*sin(ce*2.3+lt)), hc=h21(vec2(ci+se*7.,lt+2.)), hd=h21(vec2(ci+se*3.+40.,lt+5.));
      mz=mix(.20,.80,hd);
      if(ti==1.) lay=hc<.60||vi.z>.09?1.:0.; else if(ti==2.) lay=hc<.70?0.:1.; else if(ti==3.) pie=1.; else if(ti==4.) lay=2.;
      if(ti==4.) mz=.5;
      float cw=ti==1.?.155:ti==2.||ti==3.?.17:0.;
      if(ti==5.){ vec2 pa=vec2(uv.x,uv.y)+.05*(n1-.5), pc=pa/4.4, pf=abs(fract(pc)-.5)*4.4; float gu=max(pf.x,pf.y); mz=mix(.25,.7,h21(floor(pc)+se)); if(gu>2.04){ pie=1.; slo=1.; gir=pf.y>pf.x?0.:1.; } else lay=0.; }
      if(ti==6.){ pie=smoothstep(.40,.44,fbm(p*.10+3.)+.30*smoothstep(9.,3.,-dv))>.5?1.:0.; lay=2.; }
      // rappezzi: riquadri rifatti con quel che c'era
      if(ti<=5.&&ti!=4.&&av>cw+.2&&slo<.5){ vec2 rw=uv+vec2(vn(p*5.3)-.5,vn(p*5.3+7.)-.5)*.34, rc=vec2(rw.x/1.35+.3*floor(rw.y/.95),rw.y/.95), ri=floor(rc); float hr=h21(ri+se*11.); if(hr>(ti==3.?.975:.945)){ pie=0.; lay=hr>.982?2.:lay==0.?1.:0.; mz=h21(ri+3.); ced=.5; } }
      // cordonata: nelle salite forti un corso di pietra di traverso ogni tanto, piu' alto del piano
      if(ti<=4.&&vi.z>.09){ float co=uv.x+.05*(n1-.5)*2., cf=abs(fract(co/1.55)-.5)*1.55; if(cf<.075){ pie=1.; slo=2.; } float cp=smoothstep(.16,.0,cf); vieM+=dr*sign(fract(co/1.55)-.5)*-.16*smoothstep(.0,.07,cf)*smoothstep(.22,.08,cf)*vicP; }
      // canaletta in mezzo e corsia di guida che la chiude
      float cA=9.; if(cw>0.&&slo<1.5){ float cv=uv.y+.20*(vn(vec2(uv.x*.21,se))-.5)+.05*(vn(vec2(uv.x*.9,se+3.))-.5), cl=cw*(.92+.30*vn(vec2(floor(uv.x/.46),se+7.))); cA=abs(cv); can=smoothstep(cw+.03,cw-.05,cA); if(cA<cl+.015*n2){ pie=1.; slo=1.; gir=0.; uv.y=cv; }      // lastre di misura diversa, che serpeggiano appena
        vieM+=nr*(sign(cv)*.95*smoothstep(.0,cw*.7,cA)*smoothstep(cw+.05,cw-.03,cA)+lt*.035)*(1.-smoothstep(.05,.20,px)); }
      if(gir>.5){ q=uv.yx; gX2=gX2.yx; gY2=gY2.yx; }
      if(pie>.5) lay=3.; const float SP=.471405; vec2 sg=vec2(floor(se*3.)*.31,0.);
      ${piena?`if(px<.007){ vec3 Vd=normalize(cameraPosition-vW); vec2 o=Vd.xz/max(Vd.y,.30); o=vec2(dot(o,dr),dot(o,nr)); if(gir>.5) o=o.yx; float A=(lay==2.?.030:lay==3.?.004:.014)*smoothstep(.007,.004,px); vec2 q0=q; for(int i=0;i<2;i++) q=q0-o*A*(1.-textureGrad(uSel,vec3(q*SP+sg,lay),gX2*SP,gY2*SP).b); }`:''}
      vec4 t4=textureGrad(uSel,vec3(q*SP+sg,lay),gX2*SP,gY2*SP); vec2 pn=(t4.rg-.5)*3.; float h=t4.b, id=t4.a; if(px<.005) id=texelFetch(uSel,ivec3(ivec2(floor(fract(q*SP+sg)*512.)),int(lay)),0).a;
      float to=abs(fract(id*.5+.8*vn(p*.21+se)+.35)*2.-1.), gi, alt; vec3 cs; to=mix(.5,to,.25+.75*vicP);
      if(lay==3.) vicP=1.-smoothstep(.014,.050,px);      // le lastre sono grandi: i giunti si leggono da piu' lontano
      if(lay==3.){ float L=slo>1.5?9.:slo>.5?.52:ti==6.?.50:.40, W=slo>1.5?.62:slo>.5?.27:ti==6.?.66:.50; la=lastra(slo>1.5?uv:gir>.5?uv.yx:uv,L,W,se+slo*3.); if(slo>1.5) la.x=min(la.x,.075-abs(fract((uv.x+.05*(n1-.5)*2.)/1.55)-.5)*1.55); float bo=la.x-.006-.012*n2*n2, sm_=smoothstep(.0,.022,bo); gi=1.-smoothstep(-.002,.007,bo); h=mix(.1,.72+.25*(la.w-.5)+.2*(h-.5),sm_); pn*=.95; float bs=.75*smoothstep(-.004,.003,bo)*smoothstep(.024,.004,bo); vec2 bz=la.z<1.5?vec2(bs,0.):la.z<2.5?vec2(-bs,0.):la.z<3.5?vec2(0.,bs):vec2(0.,-bs); pn+=bz+(vec2(la.y,la.w)-.5)*.075; gi*=vicP; h=mix(.7,h,vicP);
        cs=pietraC(mix(.4,la.y,.35+.65*vicP))*(.62+.76*id)*(ti==6.?1.12:1.)*(slo>1.5?.86:1.); }
      else { gi=smoothstep(.34,.12,h); cs=lay==2.?ciottoloC(to)*(.80+.35*h):mattoneC(to,mz)*(.80+.30*h); }
      if(gir>.5) pn=pn.yx;
      // polvere, terra nei giunti, consumo dove si cammina, umido e muschio lungo i muri
      float pas=ti<=4.?smoothstep(hw-.15,hw*.55,av)*smoothstep(cw,cw+.35,av):.7, um=smoothstep(1.05,.05,muro+.5*(n3-.5)), terG=mix(.55,1.,n4); vec3 terS=terrac*vec3(.86,.80,.72);
      cs*=mix(1.,1.12,pas); cs=mix(cs,terS*.85,(.20+.30*smoothstep(.35,.70,n4)+.14*(1.-pas))*(1.-.45*h*vicP)); cs=mix(cs,mix(terS*.42,vec3(.045,.058,.022),um*smoothstep(.40,.62,n2*.5+n3*.5)),gi*.92); cs*=mix(1.,.62+.42*h,vicP); cs*=mix(vec3(1.),vec3(.90,.90,.80),um*.5);
      float mu=um*smoothstep(.50,.70,n3*.6+n2*.4)*smoothstep(.75,.35,h); cs=mix(cs,vec3(.060,.080,.026)*(.6+.8*n4),mu*.75);
      // dove la terra ha vinto: chiazze, piu' larghe ai bordi e nei vicoli di ciottoli
      float so_=(ti==4.?.045:ti==6.?.02:ti==3.?-.045:0.)+.05*smoothstep(.7,.0,dv)*step(ti,4.5)-ced*.02; cop=smoothstep(.615,.665,n3+so_+.10*(n4-.5)+.16*(.45-h)*vicP)*(1.-.8*can); cs=mix(cs,terrac*vec3(.80,.74,.66)*(.85+.3*n2),cop*.93);
      // l'acqua sporca nella canaletta
      float ac=can*smoothstep(.40,.60,vn(vec2(uv.x*.23+se,2.))+.12*(n1-.5)); cs=mix(cs,cs*vec3(.46,.42,.36),can*(.10+.62*smoothstep(cw*.62,cw*.08,cA)));
      c=mix(c,cs,sel); float vn_=(1.-cop*.88)*(1.-.75*smoothstep(.006,.035,px))*(1.-smoothstep(.06,.25,px)); vieP=(dr*pn.x+nr*pn.y)*sel*vn_*mix(1.,.74,pas); vieM*=sel; vieM*=1.-.7*cop;
      viR=vec3(mix(mix(lay==3.?.66:.80,lay==3.?.46:.60,pas*smoothstep(.45,.85,h)),.95,max(gi,cop)),ac*.55*sel*smoothstep(.75,.35,h+.2*(1.-vicP)),can*sel); cop*=sel;
      } } } }`;
