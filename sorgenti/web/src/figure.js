// Le figure umane: corpi, stoffe e movimenti disegnati dalla scheda video. Ogni ossatura ha i suoi fotogrammi gia' calcolati in una tessitura; ogni persona ne legge due e li sfuma.
import * as THREE from 'three'; import { lamine, arrotonda } from './unghie.js'; import { vv } from './versione.js'; import { leggera, piena } from './qualita.js'; import { uD, GLSL_TESTA } from './duomo.js'; import { NODI, nodi, ossatura, creaVincoli } from './vincoli.js'; import { maglia, BATTITO, VISO_V, VISO_F } from './viso.js'; import { VESTI, STOFFA, DRAPPO } from './vesti.js'; import { panniEroe } from './panni_eroe.js';
export const OMB={uOmbP:{value:null},uOmbM:{value:new THREE.Matrix4()},uOmbK:{value:0},uOmqM:{value:new THREE.Matrix4()},uOmqK:{value:0},uOmqD:{value:new THREE.Vector2()},uOmcP:{value:null},uOmcC:{value:new THREE.Vector4(0,0,0,0)},uPie:{value:Array.from({length:20},()=>new THREE.Vector4())},uPieN:{value:0}};      // ombre delle persone: una mappa piccola e fitta che segue chi guarda
const RC=14, RQ=11, LQ_=80, GOMB=`uniform highp sampler2DShadow uOmbP; uniform mat4 uOmbM; uniform float uOmbK; uniform mat4 uOmqM; uniform float uOmqK; uniform vec2 uOmqD;
float ombraP(vec3 w,vec3 n){ if(uOmbK<.01) return 1.; vec4 q=uOmbM*vec4(w+n*.012,1.); vec3 c=q.xyz*.5+.5; if(any(lessThan(c.xy,vec2(.002)))||any(greaterThan(c.xy,vec2(.998)))||c.z>1.) return 1.; float a=6.2832*fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))), s=0.; for(int i=0;i<${leggera?4:8};i++){ float r=sqrt((float(i)+.5)/${leggera?'4.':'8.'})*${leggera?'1.6':'2.4'}/float(textureSize(uOmbP,0).y), t=a+float(i)*2.39996; s+=texture(uOmbP,vec3((c.xy+r*vec2(cos(t),sin(t)))*vec2(.6666667,1.),c.z-.0006)); } s/=${leggera?'4.':'8.'}; vec2 e=smoothstep(vec2(0.),vec2(.06),min(c.xy,1.-c.xy)); return mix(1.,s,uOmbK*e.x*e.y); }
bool presso(vec3 w);
// l'ombra di chi sta fuori dal sole: la luce arriva dal pezzo di cielo aperto e dai muri accesi. Netta ai piedi, sempre piu' sfumata verso la testa: tre distanze, tre larghezze
float qoc(vec3 c,float a,float r,float t0,float t1,int n){ float s=0., z0=c.z-.0004-t0/79., z1=c.z-t1/79.; for(int i=0;i<n;i++){ float q=sqrt((float(i)+.5)/float(n))*r/22., t=a+float(i)*2.39996; vec2 u=clamp(c.xy+q*vec2(cos(t),sin(t)),.004,.996)*vec2(.1666667,.25)+vec2(.6666667,0.); float o=texture(uOmbP,vec3(u,z0)); s+=t1>0.?max(0.,texture(uOmbP,vec3(u,z1))-o):1.-o; } return s/float(n); }
float ombraQ(vec3 w){ if(uOmqK<.01) return 1.; vec3 c=(uOmqM*vec4(w,1.)).xyz*.5+.5; vec2 e=smoothstep(vec2(0.),vec2(.08),min(c.xy,1.-c.xy)); float f=e.x*e.y; if(f<=0.||c.z>1.) return 1.; float a=6.2832*fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
 if(!presso(w)) return 1.; /* lontano da tutti non serve altro */ float o=qoc(c,a,.05,.0,.40,${leggera?3:4})+qoc(c,a,.14,.40,1.1,${leggera?5:9})+qoc(c,a,.30,1.1,0.,${leggera?8:16}); return 1.-uOmqK*f*min(1.,o); }
uniform sampler2D uOmcP; uniform vec4 uOmcC; // cielo coperto dalle persone: altezza di chi sta attorno, vista da sopra, letta ad anelli sempre piu' larghi e sfocati
bool presso(vec3 w){ vec2 c=(w.xz+uOmqD*.85-uOmcC.xz)*vec2(1.,-1.)/${(2*RC).toFixed(1)}+.5; return uOmcC.w>.01&&textureLod(uOmcP,c,5.).y>.0008; }
float ombraC(vec3 w,float dist0){ if(uOmcC.w<.01) return 1.; vec2 c=(w.xz-uOmcC.xz)*vec2(1.,-1.)/${(2*RC).toFixed(1)}+.5; vec2 e=smoothstep(vec2(0.),vec2(.12),min(c,1.-c)); float f=e.x*e.y; if(f<=0.||textureLod(uOmcP,c,5.5).y<.002) return 1.; float o=0., y=w.y-uOmcC.y+dist0;
 for(int k=0;k<3;k++){ float r=k==0?.11:k==1?.30:.72, l=k==0?1.:k==1?2.3:3.6, p=k==0?.34:k==1?.36:.34, s=0.; for(int i=0;i<${leggera?4:6};i++){ float a=float(i)*${leggera?'1.5708':'1.0472'}+float(k)*.6; vec2 q=textureLod(uOmcP,c+vec2(cos(a),sin(a))*r/${(2*RC).toFixed(1)},l).xy; float h=q.x/max(q.y,.001)-y; if(h>0.){ h/=r; s+=q.y*h*h/(1.+h*h); } } o+=p*s/${leggera?'4.':'6.'}; }
 return 1.-uOmcC.w*f*min(.74,o*1.15); }`;
const GPIE=`uniform vec4 uPie[20]; uniform int uPieN;
bool presso(vec3 w){ for(int i=0;i<uPieN;i++){ vec2 d=w.xz+uOmqD*.85-uPie[i].xz; if(dot(d,d)<4.) return true; } return false; }
float ombraC(vec3 w,float d0){ float o=1.; for(int i=0;i<uPieN;i++){ vec3 d=w-uPie[i].xyz; float q=dot(d.xz,d.xz); if(q>1.4||d.y<-.4||d.y>1.5) continue; float a=(1.-smoothstep(.1,1.5,d.y))*uPie[i].w; o*=1.-a*(.42*exp(-q/.045)+.34*exp(-q/.30)); } return o; }`;
// da aggiungere a ogni materiale che puo' ricevere l'ombra di una persona
export function riceve(m){ if(!m||m.userData?.omb||!(m.isMeshStandardMaterial||m.isMeshPhysicalMaterial)) return m; m.userData.omb=1; const ob=m.onBeforeCompile, kb=m.customProgramCacheKey; m.onBeforeCompile=(s,r)=>{ ob.call(m,s,r); ombreggia(s); }; m.customProgramCacheKey=()=>'omb'+kb.call(m); return m; }
function ombreggia(s,norm='vec3(0.)',cie='ombraC(vFogW,.02)'){ let f=s.fragmentShader; if(!f.includes('#include <lights_fragment_begin>')||!f.includes('#include <fog_pars_fragment>')) return; const troppi=f.includes('#define CUBI'); /* questi muri usano gia' tutte le 16 immagini ammesse */ Object.assign(s.uniforms,OMB);
  const L=THREE.ShaderChunk.lights_fragment_begin.replace(/(directLight\.color \*= \( directLight\.visible && receiveShadow \) \? getShadow\([^;]*directionalShadowMap[^;]*;)/,`$1\n directLight.color*=ombraP(vFogW,${norm});${cie==='1.'?' gSole+=directLight.color;':''}`);
  s.fragmentShader=f.replace('#include <fog_pars_fragment>','#include <fog_pars_fragment>\n'+(troppi?GOMB.slice(0,GOMB.indexOf('uniform sampler2D uOmcP'))+GPIE:GOMB)).replace('#include <lights_fragment_begin>',L).replace('vec3 totalDiffuse =',`{ float oc=${cie}${cie==='1.'?'':'*ombraQ(vFogW)'}; reflectedLight.indirectDiffuse*=oc; reflectedLight.indirectSpecular*=oc; float od=mix(1.,oc,.45); reflectedLight.directDiffuse*=od; reflectedLight.directSpecular*=od; }\n vec3 totalDiffuse =`); }
const VPAR=`attribute vec4 aP; attribute vec4 aN; attribute vec2 aU; attribute vec4 aJ; attribute vec4 aW; attribute vec4 iPos; attribute vec4 iMov; attribute vec4 iCol; attribute vec4 iVar; attribute vec4 iLuc; attribute vec4 iVit; uniform sampler2D uMov; uniform float uTe;
mat3x4 osso(int j,float f){ int y=int(f); float k=f-float(y); ivec2 p=ivec2(j*3,y); vec4 a=texelFetch(uMov,p,0),b=texelFetch(uMov,p+ivec2(1,0),0),c=texelFetch(uMov,p+ivec2(2,0),0);
#ifdef SFUMA
 if(k>.001){ p.y+=1; a=mix(a,texelFetch(uMov,p,0),k); b=mix(b,texelFetch(uMov,p+ivec2(1,0),0),k); c=mix(c,texelFetch(uMov,p+ivec2(2,0),0),k); }
#endif
 return mat3x4(a,b,c); }
mat3x4 pelle(){ mat3x4 m=mat3x4(0.); for(int i=0;i<OSSI;i++){ float w=aW[i]; if(w<.004) continue; int j=int(aJ[i]+.5); mat3x4 o=osso(j,iMov.x);
#ifdef SFUMA
 if(iMov.z>.004) o=o*(1.-iMov.z)+osso(j,iMov.y)*iMov.z;
#endif
 m+=o*w; } return m; }
#ifdef CAPPELLO
 // copricapi sciolti: una forma sola per tutti, portata sul capo di ognuno (misure nella tinta: quota e centro, larghezza e lunghezza)
 vec3 capo(vec3 p){ vec2 a=vec2(floor(iCol.y/4096.),mod(iCol.y,4096.))/2000., b=vec2(floor(iCol.z/4096.),mod(iCol.z,4096.))/2000.; return vec3(p.x*b.x,p.y+a.x,p.z*b.y+a.y-1.); }
#endif
#ifdef VESTE
#define DIR(x) (vec4(x,0.)*mP)
${STOFFA}#endif
vec3 volgi(vec3 v){ float s=sin(iPos.w),c=cos(iPos.w); return vec3(v.x*c+v.z*s,v.y,-v.x*s+v.z*c); }`;
// ---- il volto. uOc: occhio (x,y,z) e mezza larghezza del cranio; uBo: bocca y, mento y, naso y, naso z; uCr: cima y, centro z; uCh: donna, bambino, eta', taglio (1 tonsura, 2 calvizie)
// chi guardano: posizione della testa di chi gioca (w=1 se c'e')
export const GUARDA={value:new THREE.Vector4(0,0,0,0)};
export const OCCHI={value:new THREE.Vector4(0,0,0,0)}; const NIENTE={value:new THREE.Vector4(0,0,0,0)};
const VOLTO=`uniform vec4 uOc,uBo,uCr,uCh,uPe;
float giu(float a,float b,float x){ return 1.-smoothstep(a,b,x); }
vec4 sorte(float a,float b,float c,float k){ vec4 q=fract((fract(a/1009.)+b*7.13+c*13.37+k)*vec4(.1031,.1030,.0973,.1099)*31.7); q+=dot(q,q.wzxy+33.33); return fract((q.xxyz+q.yzzw)*q.zywx); }
// barba: guance basse, mascella, mento, baffi; le labbra restano libere
float barba(vec3 p){ float ax=abs(p.x), y=p.y-uBo.x, z=p.z-uOc.z; if(y>.07||y<uBo.y-uBo.x-.05||z<-.11||ax>.085) return 0.;
 float su=-.012+.95*max(0.,ax-.028)+.030*smoothstep(.056,.072,ax); float g=giu(su-.022,su+.012,y)*smoothstep(uBo.y-uBo.x-.040,uBo.y-uBo.x-.004,y)*smoothstep(-.105,-.070,z);
 float baffi=smoothstep(.0030,.0080,y)*giu(.0135,.0215,y+.20*ax)*giu(.027,.040,ax)*smoothstep(-.025,-.005,z);
 float angoli=exp(-(pow((ax-.029)/.008,2.)+pow((y+.002)/.012,2.)))*smoothstep(-.04,-.01,z); g=max(max(g,baffi),angoli*.55);
 float labbra=giu(.85,1.25,length(vec2(ax/.0245,(y+.001)/.0088))); return g*(1.-labbra)*(1.-giu(.8,1.15,length(vec3((ax-uOc.w-.004)/.022,(p.y-uOc.y+.014)/.036,(p.z-uCr.y+.004)/.027)))); }
// attaccatura dei capelli: quota sopra gli occhi, a seconda di dove si guarda attorno al capo
float attacco(vec3 p){ float ax=abs(p.x), f=atan(ax,p.z-uCr.y); float st=uCh.z*(1.-uCh.x)*(1.-uCh.y);
 float h=.064+.003*uCh.x-.006*uCh.y;
 h=mix(h,h+.004+.016*st,smoothstep(.30,.62,f));             // stempiatura
 h=mix(h,.030,smoothstep(.74,.98,f));                        // tempia
 h=mix(h,mix(-.008,.004,uCh.x),smoothstep(.96,1.14,f));     // basetta
 h=mix(h,.030,smoothstep(1.18,1.34,f));                      // sopra l'orecchio
 h=mix(h,-.040,smoothstep(1.75,2.15,f));
 h=mix(h,-.070,smoothstep(2.2,2.9,f)); if(uCh.w>.5&&uCh.w<1.5) h=mix(h,.050+.004*sin(f*9.),giu(1.0,1.2,f)); return h; }
float cranio(vec3 p){ float y=p.y-uOc.y; if(y<-.09||abs(p.x)>.12) return 0.; float a=attacco(p); float c=smoothstep(a-.006,a+.014,y)*(1.-.45*smoothstep(.9,1.1,atan(abs(p.x),p.z-uCr.y))*giu(1.25,1.5,atan(abs(p.x),p.z-uCr.y)));
 c*=1.-giu(.82,1.12,length(vec3((abs(p.x)-uOc.w-.004)/.022,(y+.014)/.036,(p.z-uCr.y+.004)/.027)));   // le orecchie restano nude
 if(uCh.w>.5&&uCh.w<1.5) c*=1.-smoothstep(.086,.094,y+.06*max(0.,uCr.y-p.z));                             // tonsura
 return c; }
`;
const NASU=IX=>`
// chi e' rivolto verso qualcuno che si arrampica alza il capo: x = quanto, y = parte del vertice che segue il capo
vec2 insu(){ if(uGu.w<1.01) return vec2(0.); float w=0.; for(int i=0;i<OSSI;i++){ int j=int(aJ[i]+.5); w+=aW[i]*(j==${IX.head}?1.:j==${IX.neck_01}?.45:0.); } if(w<.01) return vec2(0.); float sn=sin(iPos.w),cs=cos(iPos.w); vec3 d=uGu.xyz-iPos.xyz; d=vec3(d.x*cs-d.z*sn,d.y-1.5*iMov.w,d.x*sn+d.z*cs); float o=length(d.xz); return vec2(clamp(atan(d.y,o)*.8,0.,.62)*(uGu.w-1.)*smoothstep(.5,.85,d.z/max(o,.01))*(1.-smoothstep(23.,28.,o)),w); }
vec3 chinasu(vec3 p,vec2 q,bool punto){ float a=q.x*q.y; if(a<.001) return p; vec3 c=vec3(0.), e=normalize(vec4(1.,0.,0.,0.)*osso(${IX.head},iMov.x)); if(punto) c=vec4(PERNO,1.)*osso(${IX.neck_01},iMov.x); p-=c; float s=sin(a),k=cos(a); return c+p*k-cross(e,p)*s+e*dot(e,p)*(1.-k); }
`;
const DEFORMA=VOLTO+`
// ogni persona ha il suo viso: la stessa testa, un poco diversa (mascella, mento, naso, bocca, zigomi, larghezza); cappelli e veli seguono
vec3 volto(vec3 p,vec3 n,int t){ float segni=floor(iVar.x*.5), via=mod(segni,2.), gr=floor(segni*.5);
 if(via>.5&&(((t==5||t==10)&&p.y>uBo.z)||(t==2&&p.y>uCr.x-.092+.12*(p.z-uCr.y)))) return vec3(0.,uCr.x-.085,uCr.y);      // porta un altro copricapo: il suo e i capelli che ci stanno sotto rientrano nel capo
 if(gr>.5&&uPe.y>0.){ float H=uCr.x, a=(gr-8.)/7.; a=(a>0.?a*.017:a*.0065)*min(1.,uPe.y*1.6); float m=smoothstep(.05,.12,p.y/H)*(1.-smoothstep(.18,.25,abs(p.x)/H))*(1.-smoothstep(uBo.y-.10,uBo.y-.055,p.y)); p+=n*a*m*(1.+.9*max(0.,n.z)*exp(-pow((p.y/H-.60)/.075,2.))*step(0.,a)); }      // corporatura: chi e' piu' asciutto e chi piu' pieno
 if(p.y<uBo.y-.07||abs(p.x)>.20) return p;
 vec4 s=(sorte(iCol.w,iVar.y,iVar.z,1.)*2.-1.)*uPe.y*1.35; vec4 r=(sorte(iCol.w,iVar.y,iVar.z,2.)*2.-1.)*uPe.y*1.35;
 vec3 q=p; float ax=abs(p.x), k=smoothstep(uBo.y-.06,uBo.y-.015,p.y)*giu(.11,.17,ax), davanti=smoothstep(uOc.z-.075,uOc.z-.02,p.z);
 q.x*=1.+k*(s.x*.040);
 q.x*=1.+k*davanti*(s.y*.085*exp(-pow((p.y-uBo.x+.016)/.030,2.))+r.x*.05*exp(-pow((p.y-uOc.y+.034)/.020,2.)));   // mascella e zigomi
 q.y+=k*davanti*s.z*.0065*giu(uBo.x-.030,uBo.x-.004,p.y)*giu(.035,.075,ax);                                        // mento lungo o corto
 float na=exp(-(pow(ax/.020,2.)+pow((p.y-uBo.z-.006)/.017,2.)))*smoothstep(uBo.w-.035,uBo.w-.008,p.z);
 q.x*=1.+na*s.w*.30; q.y+=na*r.y*.0045; q.z+=na*r.z*.0048;
 float bo=exp(-(pow((p.y-uBo.x)/.011,2.)))*davanti*giu(.03,.055,ax); q.x*=1.+bo*r.w*.12;

#ifdef VESTE
 const float pelo_=0.;
#else
 const float pelo_=1.4;
#endif
 if(t==0){ float b=max(0.,iVar.w*uPe.z-.25)*pelo_*barba(p)*smoothstep(.014,.034,length(vec2(p.x*.6,p.y-uBo.x))); float c=cranio(p)*smoothstep(uOc.y+.05,uOc.y+.085,p.y)*(uCh.w>1.5?0.:1.); q+=n*(b*.0055+c*.0022); }
 return q; }`;
// il portamento (portamento.js): iVit = testa (giro), busto (giro), fianchi (spostamento in metri), respiro (metri). Si applica al corpo gia' posato, nello spazio del personaggio.
// I fianchi si spostano in proporzione all'altezza, quindi i piedi restano dove sono; la testa torna un po' sopra l'appoggio.
const VITA=(IX,NB,perno)=>`
#define PERNO_V vec3(0.,${perno[1].toFixed(3)},${perno[2].toFixed(3)})
vec3 gira_(vec3 p,vec3 c,float a,float peso){ float s=sin(a*peso),k=cos(a*peso); p-=c; return c+vec3(p.x*k+p.z*s,p.y,p.z*k-p.x*s); }
vec2 parti(){ vec2 r=vec2(0.); for(int i=0;i<OSSI;i++){ int j=int(aJ[i]+.5); float w=aW[i];
 r.x+=w*(j==${IX.head}?1.:j==${IX.neck_01}?.5:0.);
 r.y+=w*((j>=${IX.spine_03}&&j<=${IX.head})||(j>=${NB}&&j<${NB+4})||(j>=${NB+6}&&j<${NB+10})?1.:j==${IX.spine_02}?.65:j==${IX.spine_01}?.3:0.); }
 return r; }
void vivi(inout vec3 p,inout vec3 n){ if(dot(abs(iVit),vec4(1.))<1e-4) return; vec2 q=parti();
 vec3 cT=vec4(PERNO_V,1.)*osso(${IX.neck_01},iMov.x);
 if(q.x>0.){ p=gira_(p,cT,iVit.x,q.x); n=gira_(n,vec3(0.),iVit.x,q.x); }
 if(q.y>0.){ p=gira_(p,cT,iVit.y,q.y); n=gira_(n,vec3(0.),iVit.y,q.y); p.y+=iVit.w*q.y; p.z+=iVit.w*.45*q.y*(1.-q.x*2.); }
 float anca=PERNO_V.y*.62; p.x+=iVit.z*(clamp(p.y/anca,0.,1.)-.5*clamp((p.y-anca)/(PERNO_V.y-anca),0.,1.)); }
`;
const PONI=`mat3x4 mP=pelle(); vec3 rP=aP.xyz/16000.;
#ifdef CAPPELLO
 rP=capo(rP);
#endif
 vec3 qP=vec4(rP,1.)*mP;
 { float t=aN.w; if((t>3.5&&t<5.5)&&rP.y<1.){ float k=(1.-rP.y)*(1.-rP.y); qP.xz+=k*.016*vec2(sin(uTe*2.1+iPos.x*3.+rP.x*9.+rP.y*5.),cos(uTe*1.7+iPos.z*3.+rP.z*9.)); } }
#ifdef VESTE
 vec3 nS=aN.xyz/127.; int tS=int(aN.w+.5), kS=int(floor(aP.w/256.))+128;
${DRAPPO}#endif
 vec3 transformed=volgi(qP*iMov.w)+iPos.xyz;`;
export async function creaFigure({R,uni}){
  const [J,B,Mb]=await Promise.all([fetch(vv('data/gente.json')).then(r=>r.json()),fetch(vv('data/gente.bin')).then(r=>r.arrayBuffer()),fetch(vv('data/gente_mov.bin')).then(r=>r.arrayBuffer())]);
  const NB=J.ossa.length, NF=J.nf, IX=Object.fromEntries(J.ossa.map((n,i)=>[n,i])), MOV=Object.fromEntries(J.mov.map(m=>[m.n,{...m,d:(m.f-1)/J.fps}])), ORD=[]; while(ORD.length<NB) for(let i=0;i<NB;i++) if(!ORD.includes(i)&&(J.padri[i]<0||ORD.includes(J.padri[i]))) ORD.push(i);
  const RM=48, NX=NB+NODI, LQ=NF*NB*8, LP=NF*6, sch={}; 
  // da rotazioni a matrici 3x4: posizione dell'osso per composizione, poi pelle = T(p) D T(-riposo)
  function matrici(out,o,D,d,px,py,pz,rip,T,nd){ for(const i of ORD){ const p=J.padri[i], k=i*3, r=rip[i]; let x,y,z; if(p<0){ T[k]=T[k+1]=T[k+2]=0; x=y=z=0; } else if(i===IX.pelvis){ x=px;y=py;z=pz; } else { const a=rip[p], vx=r[0]-a[0],vy=r[1]-a[1],vz=r[2]-a[2], q=d+p*4, nn=1/Math.hypot(D[q],D[q+1],D[q+2],D[q+3]), qx=D[q]*nn,qy=D[q+1]*nn,qz=D[q+2]*nn,qw=D[q+3]*nn, tx=2*(qy*vz-qz*vy),ty=2*(qz*vx-qx*vz),tz=2*(qx*vy-qy*vx); x=T[p*3]+vx+qw*tx+qy*tz-qz*ty; y=T[p*3+1]+vy+qw*ty+qz*tx-qx*tz; z=T[p*3+2]+vz+qw*tz+qx*ty-qy*tx; } T[k]=x;T[k+1]=y;T[k+2]=z;
      const q=d+i*4; let qx=D[q],qy=D[q+1],qz=D[q+2],qw=D[q+3]; const n=1/Math.hypot(qx,qy,qz,qw); qx*=n;qy*=n;qz*=n;qw*=n; const a00=1-2*(qy*qy+qz*qz),a01=2*(qx*qy-qw*qz),a02=2*(qx*qz+qw*qy),a10=2*(qx*qy+qw*qz),a11=1-2*(qx*qx+qz*qz),a12=2*(qy*qz-qw*qx),a20=2*(qx*qz-qw*qy),a21=2*(qy*qz+qw*qx),a22=1-2*(qx*qx+qy*qy), w=o+i*12;
      out[w]=a00;out[w+1]=a01;out[w+2]=a02;out[w+3]=x-(a00*r[0]+a01*r[1]+a02*r[2]); out[w+4]=a10;out[w+5]=a11;out[w+6]=a12;out[w+7]=y-(a10*r[0]+a11*r[1]+a12*r[2]); out[w+8]=a20;out[w+9]=a21;out[w+10]=a22;out[w+11]=z-(a20*r[0]+a21*r[1]+a22*r[2]); } nd?.scrivi(out,o,D,d,T); }
  const quat=[0,1].map(k=>new Int16Array(Mb,k*(LQ+LP),NF*NB*4)), bac=[0,1].map(k=>new Int16Array(Mb,k*(LQ+LP)+LQ,NF*3));
  // le riprese, adattate a questi corpi, piegavano i gomiti di lato e torcevano i polsi: si raddrizzano una volta sola, qui
  const inizi=new Set(J.mov.map(m=>m.i)); for(const k of [0,1]){ const rip=J.riposo[k?'donna':'uomo'].map(r=>new THREE.Vector3(...r)), O=ossatura({rip,PAD:J.padri,ORD,IX}), VI=creaVincoli({rip,IX,...O}), o={D:new Float32Array(NB*4),p:new THREE.Vector3()}, X=quat[k]; for(let f=0;f<NF;f++){ const z=f*NB*4; for(let i=0;i<NB;i++){ const e=z+i*4, n=1/Math.hypot(X[e],X[e+1],X[e+2],X[e+3]); for(let c=0;c<4;c++) o.D[i*4+c]=X[e+c]*n; } o.p.set(bac[k][f*3],bac[k][f*3+1],bac[k][f*3+2]).divideScalar(8000); VI.applica(o,1/J.fps,inizi.has(f)); /* da un fotogramma all'altro il gomito non puo' scattare */ for(let i=0;i<NB*4;i++) X[z+i]=Math.round(o.D[i]*32767); if(f%400===399) await new Promise(r=>setTimeout(r,0)); } }
  for(const [n,k,sc] of [['uomo',0,1],['donna',1,1],['bimbo',0,J.riposo.bimbo[IX.pelvis][1]/J.riposo.uomo[IX.pelvis][1]]]){ const a=new Float32Array((NF+RM)*NX*12), T=new Float32Array(NB*3), rip=J.riposo[n], nd=nodi(rip,IX,NB); for(let f=0;f<NF;f++){ matrici(a,f*NX*12,quat[k],f*NB*4,bac[k][f*3]/8000*sc,bac[k][f*3+1]/8000*sc,bac[k][f*3+2]/8000*sc,rip,T,nd); if(f%500===499) await new Promise(r=>setTimeout(r,0)); }
    const t=new THREE.DataTexture(a,NX*3,NF+RM,THREE.RGBAFormat,THREE.FloatType); t.needsUpdate=true; sch[n]={t,rip,m:a,nodi:nd,k,sc,T,n:0,pronta:false}; t.onUpdate=()=>{ sch[n].pronta=true; }; }
  // due gesti a meta' strada: la media delle matrici schiaccia gomiti e polsi. Per chi e' vicino si mescolano le rotazioni, si ricompone lo scheletro con le ossa della loro misura e la posa va in una riga libera in fondo alla tessitura
  const Dm=new Float32Array(NB*4), leggiQ=(Q,f,j,o)=>{ const a=Math.floor(f), w=f-a, p=(a*NB+j)*4; let x=Q[p],y=Q[p+1],z=Q[p+2],v=Q[p+3]; if(w>.001){ const q=p+NB*4, s=x*Q[q]+y*Q[q+1]+z*Q[q+2]+v*Q[q+3]<0?-w:w; x=x*(1-w)+Q[q]*s; y=y*(1-w)+Q[q+1]*s; z=z*(1-w)+Q[q+2]*s; v=v*(1-w)+Q[q+3]*s; } const n=1/Math.hypot(x,y,z,v); o[0]=x*n; o[1]=y*n; o[2]=z*n; o[3]=v*n; }, leggiB=(B_,f,e)=>{ const a=Math.floor(f), w=f-a; return w>.001?B_[a*3+e]*(1-w)+B_[a*3+3+e]*w:B_[a*3+e]; }, qA=[0,0,0,0], qB=[0,0,0,0];
  function fonde(n,f1,f2,bl){ const s=sch[n]; if(s.n>=RM) return -1; const Q=quat[s.k], b=bac[s.k], r=NF+s.n++; for(let j=0;j<NB;j++){ leggiQ(Q,f1,j,qA); leggiQ(Q,f2,j,qB); const w=qA[0]*qB[0]+qA[1]*qB[1]+qA[2]*qB[2]+qA[3]*qB[3]<0?-bl:bl; for(let e=0;e<4;e++) Dm[j*4+e]=qA[e]*(1-bl)+qB[e]*w; }
    const p=e=>(leggiB(b,f1,e)*(1-bl)+leggiB(b,f2,e)*bl)/8000*s.sc; matrici(s.m,r*NX*12,Dm,0,p(0),p(1),p(2),s.rip,s.T,s.nodi); return r; }
  const fuse=()=>{ for(const n in sch){ const s=sch[n]; if(s.n){ if(s.pronta) for(let i=0;i<s.n;i++) s.t.addUpdateRange((NF+i)*NX*12,NX*12); s.t.needsUpdate=true; } s.n=0; } };
  // immagini a strati
  const tela=document.createElement('canvas'), cx=tela.getContext('2d',{willReadFrequently:true}), strati=async(nome,n,w,h,srgb)=>{ const d=new Uint8Array(w*h*4*n); tela.width=w; tela.height=h; for(let i=0;i<n;i++){ const b=await createImageBitmap(await (await fetch(vv(`tex/gente/${nome}${i}.webp`))).blob(),{premultiplyAlpha:'none'}); cx.clearRect(0,0,w,h); cx.drawImage(b,0,0,w,h); d.set(cx.getImageData(0,0,w,h).data,w*h*4*i); b.close(); } const t=new THREE.DataArrayTexture(d,w,h,n); t.format=THREE.RGBAFormat; t.colorSpace=srgb?THREE.SRGBColorSpace:THREE.NoColorSpace; t.generateMipmaps=true; t.minFilter=THREE.LinearMipmapLinearFilter; t.magFilter=THREE.LinearFilter; t.anisotropy=4; t.wrapS=t.wrapT=nome==='materia'?THREE.RepeatWrapping:THREE.ClampToEdgeWrapping; t.needsUpdate=true; R.initTexture(t); t.image={data:null,width:w,height:h,depth:n}; return t; };
  const g=piena?1:.5, tP=await strati('pelle',8,1024*g,1728*g,true), tV=await strati('varie',12,piena?1024:512,piena?1024:512,false), tM=await strati('materia',6,piena?1024:512,piena?1024:512,false);
  const tE=await new THREE.TextureLoader().loadAsync(vv('tex/gente/viso_eroe.webp')); tE.flipY=false; tE.colorSpace=THREE.SRGBColorSpace; tE.anisotropy=8;      // il viso di chi gioca, tutto suo
  const tH=await new THREE.TextureLoader().loadAsync(vv('tex/gente/mani_eroe.webp')); tH.flipY=false; tH.colorSpace=THREE.SRGBColorSpace; tH.anisotropy=8;      // e le sue mani: dorso e palmo dipinti sulle due viste del modello (.lavoro/mani), non con le coordinate del corpo
  const U={uPel:{value:tP},uVar:{value:tV},uViE:{value:tE},uMaE:{value:tH},uMat:{value:tM},uTe:uni.uTempo,uSD:uni.uSoleDir,uSC2:uni.uSoleCol};
  function geo(c,l){ const [o,n,i,ni]=c.liv[l], b=new THREE.InterleavedBuffer(new Int16Array(B,o,n*12),12), g=new THREE.InstancedBufferGeometry(), i8=new Int8Array(B,o,n*24), u8=new Uint8Array(B,o,n*24), u16=new Uint16Array(B,o,n*12), N=new Int8Array(n*4), Uv=new Uint16Array(n*2), Jj=new Uint8Array(n*4), W=new Uint8Array(n*4), P=new Int16Array(n*4); for(let k=0;k<n;k++){ P.set(b.array.subarray(k*12,k*12+4),k*4); N.set(i8.subarray(k*24+8,k*24+12),k*4); Uv.set(u16.subarray(k*12+6,k*12+8),k*2); Jj.set(u8.subarray(k*24+16,k*24+20),k*4); W.set(u8.subarray(k*24+20,k*24+24),k*4); sch[c.s].nodi.pesi(P[k*4]/16000,P[k*4+1]/16000,P[k*4+2]/16000,Jj,W,k*4,l>1); }
    g.setAttribute('aP',new THREE.BufferAttribute(P,4)); g.setAttribute('aN',new THREE.BufferAttribute(N,4)); g.setAttribute('aU',new THREE.BufferAttribute(Uv,2,true)); g.setAttribute('aJ',new THREE.BufferAttribute(Jj,4)); g.setAttribute('aW',new THREE.BufferAttribute(W,4,true)); g.setAttribute('position',g.attributes.aP); g.setAttribute('normal',g.attributes.aN); g.setIndex(new THREE.BufferAttribute(new Uint16Array(B,i,ni),1)); if(l<2) visoGeo(g,c,n,l); if(c.n==='eroe'&&l===0){ maniGeo(g); unghieGeo(g); } g.boundingSphere=new THREE.Sphere(new THREE.Vector3(),1e6); return g; }
  function maniGeo(g){ const {M,I}=arrotonda(g,new Set(Object.keys(IX).filter(k=>/^(hand|index|middle|ring|pinky|thumb)_/.test(k)).map(k=>IX[k]))), A=g.attributes, n=A.aP.count; for(const k of ['aP','aN','aU','aJ','aW','aF']){ const a=A[k]; if(!a) continue; const s=a.itemSize, x=new a.array.constructor((n+M.length)*s); x.set(a.array); if(k!=='aF') M.forEach((q,i)=>x.set(q[k],(n+i)*s)); g.setAttribute(k,new THREE.BufferAttribute(x,s,a.normalized)); } g.setAttribute('position',g.attributes.aP); g.setAttribute('normal',g.attributes.aN); g.setIndex(new THREE.BufferAttribute(new Uint16Array(I),1)); }
  // le unghie: in fondo agli altri vertici, legate all'ultima falange. Le coordinate stanno in un angolo vuoto della pelle, che lo shader riconosce
  function unghieGeo(g){ const {P,I}=lamine(), A=g.attributes, n=A.aP.count, m=P.length, lungo=(nome,fai)=>{ const a=A[nome], s=a.itemSize, x=new a.array.constructor((n+m)*s); x.set(a.array); if(fai) P.forEach((q,i)=>x.set(fai(q),(n+i)*s)); g.setAttribute(nome,new THREE.BufferAttribute(x,s,a.normalized)); };
    lungo('aP',q=>[...q.p.map(v=>Math.round(v*16000)),-32768+255]); lungo('aN',q=>[...q.n.map(v=>Math.round(v*127)),0]); lungo('aU',q=>[q.u*1900,65535-q.v*900]); lungo('aJ',q=>[IX[q.osso],0,0,0]); lungo('aW',()=>[255,0,0,0]); if(A.aF) lungo('aF'); g.setAttribute('position',g.attributes.aP); g.setAttribute('normal',g.attributes.aN); const x=new Uint16Array(g.index.count+I.length); x.set(g.index.array); x.set(I.map(i=>i+n),g.index.count); g.setIndex(new THREE.BufferAttribute(x,1)); }
  // il viso: quanto ogni vertice segue la mandibola e il fondale dietro i denti (viso.js)
  function visoGeo(g,c,n,l){ const A=g.attributes, {F,nv,tri,fondo,arretra}=maglia(A.aP.array,n,k=>A.aN.array[k*4+3],g.index.array,c.viso,l===0&&!leggera,c.n==='eroe'), m=nv.length, lungo=(nome,fai)=>{ const a=A[nome], s=a.itemSize, x=new a.array.constructor((n+m)*s); x.set(a.array); nv.forEach((q,i)=>x.set(fai(q),(n+i)*s)); g.setAttribute(nome,new THREE.BufferAttribute(x,s,a.normalized)); }, testa=IX.head;
    lungo('aP',q=>[...q.p.map(v=>Math.round(v*16000)),-32768+Math.round(q.ao*255)]); lungo('aN',q=>{ const h=127/Math.hypot(...q.n); return [...q.n.map(v=>Math.round(v*h)),q.t]; }); lungo('aU',()=>[0,0]); lungo('aJ',()=>[testa,0,0,0]); lungo('aW',()=>[255,0,0,0]); for(const k of fondo) g.attributes.aP.array[k*4+2]-=Math.round(arretra*16000); g.setAttribute('position',g.attributes.aP); g.setAttribute('normal',g.attributes.aN); g.setAttribute('aF',new THREE.BufferAttribute(F,4,true)); const I=new Uint16Array(g.index.count+tri.length); I.set(g.index.array); I.set(tri,g.index.count); g.setIndex(new THREE.BufferAttribute(I,1)); }
  const istanze=(g,max)=>{ for(const k of ['iPos','iMov','iCol','iVar','iLuc','iEsU','iVit']){ const a=new THREE.InstancedBufferAttribute(new Float32Array(max*4),4); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k,a); } g.instanceCount=0; return g; };
  // eta' (0 giovane, 1 vecchio), sole preso, taglio (1 tonsura, 2 calvo sopra)
  const CHI={popolano:[.3,.35,0],marinaio:[.25,.9,0],artigiano:[.55,.35,0],mercante:[.6,.1,0],nobile:[.45,0,0],frate:[.65,.15,1],soldato:[.4,.55,0],contadino:[.7,1,0],vecchio:[1,.35,2],popolana:[.45,.3,0],giovane:[.1,.15,0],anziana:[1,.25,0],dama:[.15,0,0],lavandaia:[.55,.45,0],bimbo:[0,.25,0],bimba:[0,.15,0],eroe:[.2,.4,0],mendico:[.85,.8,0,1],mendica:[.8,.55,0,1],pellegrino:[.5,.7,0,.18],camallo:[.4,.8,0],pescivendola:[.6,.6,0],togato:[.7,0,0],garzone:[0,.2,0]};
  const volti=c=>{ const v=c.viso, q=CHI[c.n], donna=c.s==='donna'||c.n==='bimba'?1:0, bim=c.n.startsWith('bimb')?1:0, V=(a,b,d,e)=>({value:new THREE.Vector4(a,b,d,e)}); return { uOc:V(v[0],v[1],v[2],v[10]), uBo:V(v[3],v[5],v[6],v[7]), uCr:V(v[8],v[9],0,0), uCh:V(donna,bim,q[0],q[2]), uPe:V(q[1],c.n==='eroe'?0:bim?.5:1,c.n==='eroe'?.55:1,q[3]||0) }; };
  // un punto della guancia, sotto l'occhio: da li' viene il colore della palpebra
  const palpebra=c=>{ const [o,n]=c.liv[0], a=new Int16Array(B,o,n*12), b=new Uint16Array(B,o,n*12), t=new Int8Array(B,o,n*24), v=c.viso; let m=1e9,k0=0; for(let k=0;k<n;k++){ if(t[k*24+11]!==0) continue; const d=Math.hypot(a[k*12]/16000-v[0],a[k*12+1]/16000-v[1]+.026,a[k*12+2]/16000-v[2]-.004); if(d<m){ m=d; k0=k; } } return new THREE.Vector2(b[k0*12+6]/65535,b[k0*12+7]/65535); };
  // chi esce da una porta aperta sta ancora dietro il muro: finche' non ha passato la soglia si vede solo attraverso il vano (intro.js). uPv: acceso, distacco dal piano, luce nella stanza; uPg: quanto e' girato il battente (cerniera a x=+.54); fuori: quanto pesa la sua ombra a terra, che dal di dentro non deve filtrare in strada
  const PORTA={uPm:{value:new THREE.Matrix4()},uPv:{value:new THREE.Vector3(0,0,1)},uPg:{value:0},fuori:1};
  function materia(c,l,mov,stoffe=[0,0],cappello=false){ const m=new THREE.MeshStandardMaterial({color:0xffffff,roughness:.8,metalness:0,side:THREE.DoubleSide}), def=(cappello?'#define CAPPELLO\n':'')+(c.n==='eroe'?'#define VESTE\n#define PALP\n':'')+(l<2?'#define SFUMA\n':'')+`#define OSSI ${l<2?4:2}\n`+(l<2&&!cappello?`#define VISO ${l===0&&!leggera?2:1}\n`:''), vic=l===0;
    m.onBeforeCompile=s=>{ Object.assign(s.uniforms,uD,U,{uMov:{value:mov},uGu:GUARDA,uOcchi:c.n==='eroe'?OCCHI:NIENTE,uPal:{value:palpebra(c)}},volti(c),c.n==='eroe'?{...PORTA,...VESTI}:{}); s.vertexShader=def+s.vertexShader.replace('#include <common>',`#include <common>\n${VPAR}\n${DEFORMA}\n${BATTITO}\n${VISO_V}\nvarying vec3 vRip,vRn; varying vec2 vUv2; varying vec3 vInf; flat varying ivec2 vTip; flat varying vec4 vC; flat varying vec4 vVa; flat varying vec4 vL; varying vec4 vSuo; flat varying vec4 vSg,vLm; uniform vec4 uGu; uniform vec3 uSD;\n#define PERNO vec3(0.,${(sch?.uomo?.rip?.[IX.neck_01]?.[1]??1.45).toFixed(3)},${(sch?.uomo?.rip?.[IX.neck_01]?.[2]??0).toFixed(3)})\n${NASU(IX)}\n${VITA(IX,NB,sch.uomo.rip[IX.neck_01])}`)
        .replace('#include <beginnormal_vertex>',`\n#ifdef VISO\n scompatta();\n#endif\n${PONI.replace('vec3 qP=vec4(rP,1.)*mP;','vec3 nV=aN.xyz/127.; vec3 qV=volto(rP,nV,int(aN.w+.5));\n#ifdef VISO\n qV=espressione(rP,qV,nV,int(aN.w+.5));\n#endif\n vec3 qP=vec4(qV,1.)*mP; vec2 su_=insu(); qP=chinasu(qP,su_,true);')}\nvec3 rN=nV;
#ifdef VESTE
 if(tS==5&&kS==10) rN=nS;
#endif
 vec3 nP=chinasu(vec4(rN,0.)*mP,su_,false); vivi(qP,nP); transformed=volgi(qP*iMov.w)+iPos.xyz; vec3 objectNormal=volgi(nP); vRip=rP; vRn=rN; vUv2=aU; vC=iCol; vVa=vec4(mod(iVar.x,2.),iVar.yzw); vL=iLuc; vSuo=vec4(0.); vSg=vec4(0.,uOc.y,9.,0.); vLm=vec4(0.);
 if(int(aN.w+.5)==1){ // lo sguardo, nello spazio della testa: verso chi gioca se e' vicino, altrimenti qua e la'; ogni tanto le palpebre battono
  mat3x4 T=osso(${IX.head},iMov.x); float sn=sin(iPos.w),cs=cos(iPos.w); vec4 h=sorte(iCol.w,iVar.y,iVar.z,7.); if(uPe.y<.5&&uCh.y<.5) h=vec4(.31,.62,.17,.5);
  #define TESTA_(v) (T[0].xyz*(v).x+T[1].xyz*(v).y+T[2].xyz*(v).z)
  #define GIRA_(v) vec3((v).x*cs-(v).z*sn,(v).y,(v).x*sn+(v).z*cs)
  vec3 tr=vec3(T[0].w,T[1].w,T[2].w), oc=vec3(0.,uOc.y,uOc.z);
  vec3 ca=TESTA_(GIRA_(cameraPosition-iPos.xyz)/iMov.w-tr)-oc, er=TESTA_(GIRA_(uGu.xyz-iPos.xyz)/iMov.w-tr)-oc, so=TESTA_(GIRA_(uSD));
  float te=uTe*(.55+.35*h.x)+h.y*50., n=floor(te), k=smoothstep(0.,.06,fract(te)); vec4 a=sorte(n,h.x,h.z,1.), b=sorte(n+1.,h.x,h.z,1.); vec2 g0=(a.xy-.5)*vec2(.62,.26)*step(.35,a.z), g1=(b.xy-.5)*vec2(.62,.26)*step(.35,b.z);
  float d=length(er), an=er.z/max(d,.01); float vede=min(1.,uGu.w)*step(.6,d)*(1.-smoothstep(5.,7.,d))*smoothstep(.70,.80,an); float sa=vede*step(a.w,.72), sb=vede*step(b.w,.72);
  vec3 lo=vec3(g0.x,g0.y-.05,1.)*6., hi=vec3(g1.x,g1.y-.05,1.)*6.; vSg.xyz=mix(mix(lo,er,sa),mix(hi,er,sb),k)+oc;
  float ba=battito(h);
  if(uOcchi.w>0.){ vec3 mi=TESTA_(GIRA_(uOcchi.xyz-iPos.xyz)/iMov.w-tr)-oc; vSg.xyz=mix(vSg.xyz,mi+oc,uOcchi.w); } float cam=step(.5,abs(sa-sb)+step(.22,length(g0-g1))*step(.6,h.w))*smoothstep(.0,.05,fract(te))*(1.-smoothstep(.08,.17,fract(te))); vSg.w=max(ba,cam*.8)*(1.-uOcchi.w);
  vec3 lu=normalize(normalize(so)*.7+vec3(0.,.75,0.)+normalize(ca)*.8), hh=normalize(lu+normalize(ca)); vLm=vec4(clamp(hh.xy,vec2(-.55,-.2),vec2(.55,.6)),0.,1.); }
#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
 vSuo=directionalShadowMatrix[0]*vec4(iPos.xyz+vec3(0.,.12,0.)+vec3(1.,0.,1.)*normalize(objectNormal+vec3(1e-4))*.8,1.);
#endif
 { int k=int(floor(aP.w/256.))+128; vInf=vec3(float(int(aP.w)&255)/255.,0.,0.); vTip=ivec2(int(aN.w+.5),k);
#ifdef VESTE
  // la vecchia fascia non c'e' piu': via l'ombra che lasciava sul corpetto; ne resta un filo sopra la cintura e sotto l'orlo
  if(vTip.x==4){ float y=aP.y/16000.; vInf.x=max(vInf.x,smoothstep(.98,1.02,y)*(1.-smoothstep(1.15,1.20,y))*mix(.55,.90,smoothstep(1.055,1.10,y))); }
#endif
 }`).replace('#include <begin_vertex>','')
        // la gonna e' fatta di strati vicini, e correndo uno buca l'altro. Chi sta sotto si disegna qualche centimetro piu' lontano, nello stesso punto dello schermo: davanti resta il telo rosso, poi la gonnella, la sua fodera, le cosce
        .replace('#include <project_vertex>',`#include <project_vertex>
#ifdef VESTE
 { float k=0.; if(tS==6) k=.075*smoothstep(.56,.72,rP.y); else if((tS==4||tS==5)&&rP.y<1.) k=(dot(nS.xz,rP.xz-vec2(0.,.02))<-.02*length(rP.xz)?.045:tS==4?.02:0.)*(1.-smoothstep(.93,1.,rP.y)); if(k>0.){ vec4 m=mvPosition; m.xyz*=1.+k*(uPv.x>.5?.3:1.)/max(.3,length(m.xyz)); vec4 g=projectionMatrix*m; if(uPv.x>.5){ vec4 o=projectionMatrix*mvPosition; gl_Position.z+=(g.z/g.w-o.z/o.w)*gl_Position.w; } /* sulla porta la profondita' e' gia' portata davanti alla stanza: si aggiunge solo lo scarto, altrimenti gonna e cosce finiscono dietro il fondale */ else gl_Position=g; } }
#endif`);
      ombreggia(s,'geometryNormal*0.','1.'); s.fragmentShader=(l<2&&!cappello?`#define VISO ${l===0&&!leggera?2:1}\n${c.n==='eroe'?'#define PALP\n':''}`:'')+s.fragmentShader.replace('#include <common>',`#include <common>\nvarying vec3 vRip,vRn; varying vec2 vUv2; varying vec3 vInf; flat varying ivec2 vTip; flat varying vec4 vC; flat varying vec4 vVa; flat varying vec4 vL; varying vec4 vSuo; flat varying vec4 vSg,vLm; uniform vec2 uPal; ${GLSL_TESTA}
${VOLTO}
${VISO_F}
uniform highp sampler2DArray uPel,uVar,uMat; uniform sampler2D uViE,uMaE; uniform vec3 uSD,uSC2;
vec3 apri(float f){ vec3 c=vec3(floor(f/65536.),floor(mod(f/256.,256.)),mod(f,256.))/255.; return c*c; }
float hg(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); vec4 h=vec4(0,157,113,270)+dot(i,vec3(1,157,113)); vec4 a=fract(sin(h)*43758.5453),b=fract(sin(h+1.)*43758.5453); vec4 m=mix(a,b,f.x); vec2 q=mix(m.xz,m.yw,f.y); return mix(q.x,q.y,f.z); }
float pieghe(vec3 p){ p+=.05*vec3(hg(p*7.),0.,hg(p*7.+9.)); float a=1.-abs(2.*hg(p*vec3(13.,6.,13.))-1.), b=1.-abs(2.*hg(p*vec3(27.,17.,27.)+4.)-1.); a=a*a*(3.-2.*a); b=b*b*(3.-2.*b); return a*.62+b*.2+.35*hg(p*vec3(34.,24.,34.)); }
vec3 rilP(vec3 N,vec3 vp,vec2 uv,vec2 m){ vec3 q0=dFdx(vp),q1=dFdy(vp); vec2 s0=dFdx(uv),s1=dFdy(uv); vec3 a=cross(q1,N),b=cross(N,q0); vec3 T=a*s0.x+b*s1.x,Bt=a*s0.y+b*s1.y; float d=max(dot(T,T),dot(Bt,Bt)); return d>0.?(T*m.x+Bt*m.y)*inversesqrt(d):vec3(0.); }
#define PELLE_ ${c.pelle}.
float gR,gM,gPelle,gOcchio,gRil,gOlio=.3,gFine=0.,gMano=0.; vec3 gN,gSole=vec3(0.),gLuc=vec3(0.);
// la testa: pelle viva, sopracciglia, ciglia, barba e capelli disegnati sul volto
vec2 gVu=vec2(-1.);
void testa(inout vec3 c,vec3 p){
#ifdef VISO
 float chiusi=clamp(vSg.w+max(-vEx.w,0.),0.,1.);
#endif
 float ax=abs(p.x), y=p.y-uOc.y, z=p.z-uOc.z; float px=length(fwidth(p)), det=giu(.0006,.0022,px), det2=giu(.0015,.006,px);
 float d=step(-.09,y)*step(p.y,uCr.x+.03);
 vec4 s=sorte(vC.w,vVa.y,vVa.z,3.); if(uPe.y<.5) s=vec4(.5,.3,.6,.4);
 vec3 capello=apri(vC.w)*.85+.0015; bool foto=gVu.x>0.; vec3 c0=c;      // chi gioca ha una pelle fotografica sua: chiazze, labbra, sopracciglia e barba sono gia' li'
 // carnagione: chiazze, rossori, sole preso
 float m1=hg(p*48.+s.x*9.)-.5, m2=hg(p*150.+3.)-.5, m3=mix(.5,hg(p*620.),det)-.5;
 c=mix(vec3(dot(c,vec3(.3,.6,.1))),c,.84);
 c*=1.+m1*.13*vec3(.7,1.,1.1)+m2*.10+m3*.11;
 float orec=giu(.8,1.3,length(vec3((ax-uOc.w-.004)/.022,(y+.014)/.036,(p.z-uCr.y+.004)/.027)));
 float rossi=exp(-(pow((ax-.036)/.020,2.)+pow((y+.038)/.018,2.)))*.55+exp(-(pow(ax/.014,2.)+pow((p.y-uBo.z-.004)/.013,2.)+pow((p.z-uBo.w)/.02,2.)))*.75+orec*.6;
 // zone unte (fronte, naso) e zone sottili dove la luce passa (orecchie, ali del naso)
 gOlio=.26+.50*exp(-(pow(ax/.030,2.)+pow((y-.042)/.022,2.)))+.55*exp(-(pow(ax/.011,2.)+pow((p.y-uBo.z-.012)/.024,2.)))*step(0.,z); gFine=orec+.35*giu(.6,1.2,length(vec3((ax-.014)/.008,(p.y-uBo.z)/.010,(p.z-uBo.w+.012)/.014)));
 c*=mix(vec3(1.),vec3(1.06,.84,.82),rossi*(.45+.7*s.y)*step(-.02,z+.09));
 c*=mix(vec3(1.),vec3(.87,.79,.73),uPe.x*(.45+.5*s.z)*(.8+.4*hg(p*30.+7.)));
 if(s.w>.62&&uCh.z<.7) c*=1.-.22*smoothstep(.70,.82,hg(p*430.+11.))*exp(-pow((y+.026)/.030,2.))*det*vec3(.6,1.,1.2);
 // occhiaie e ombra delle orbite
 float orb=exp(-(pow((ax-uOc.x+.002)/.014,2.)+pow((y+.0115)/.0045,2.)))*smoothstep(-.015,.0,z); c*=mix(vec3(1.),vec3(.88,.81,.82),orb*(.35+.65*uCh.z)*(1.-uCh.y));
 // labbra: un poco piu' accese nelle donne, smorzate negli uomini
 float yb=p.y-uBo.x, lb=giu(.75,1.15,length(vec2(ax/.025,(yb+.0005)/.0095)))*smoothstep(-.02,-.004,z);
 c=mix(c,mix(vec3(dot(c,vec3(.35,.55,.1))),c,mix(.78,1.12,uCh.x))*mix(vec3(1.),vec3(1.,.90,.92),.5*uCh.x),lb);
c=mix(c,c*vec3(.95,.76,.75),lb*smoothstep(-.001,.002,yb)*(1.-.4*uCh.x));
 c*=1.-.40*lb*exp(-pow((yb+.0004+.9*ax*ax)/.0012,2.)); if(foto) c=mix(vec3(dot(c0,vec3(.3,.6,.1))),c0,.90)*1.10*(1.+m3*.04);
 gOlio=mix(gOlio,.85,lb); gR=mix(.56+.14*m2-.08*exp(-(pow(ax/.022,2.)+pow((y-.045)/.03,2.)))-.08*rossi,.40,lb);
 // rughe della fronte e del contorno occhi
 if(uCh.z>.35&&det2>0.){ float eta=(uCh.z-.35)*1.5; float fr=smoothstep(.026,.034,y)*giu(.054,.062,y)*giu(.028,.05,ax)*smoothstep(-.02,.0,z);
   float l=pow(.5+.5*sin((y+ (hg(p*55.)-.5)*.006+p.x*p.x*1.4)*780.),6.); float a=atan(y+.002,ax-uOc.x-.012); float zampe=pow(.5+.5*sin(a*11.+hg(p*90.)*2.),5.)*giu(.008,.020,abs(ax-uOc.x-.022))*giu(.012,.020,abs(y+.002));
   c*=1.-(fr*l*.20+zampe*.20)*eta*det2; }
 float fit=mix(.5,hg(p*vec3(1500.,700.,1500.)),det);
 // sopracciglia
 { float u=clamp((ax-.009)/.043,0.,1.); float yc=.0172+.0040*sin(u*2.35)-.0034*smoothstep(.72,1.,u)+.0018*uCh.x+(s.x-.5)*.0026+(hg(p*170.)-.5)*.0018; float sp=mix(.0056,.0038,max(uCh.x,uCh.y*.6))*(1.-.60*smoothstep(.5,1.,u))*(.8+.5*s.y);
   float m=giu(sp*.15,sp*1.45,abs(y-yc))*smoothstep(.0065,.014,ax)*giu(.045,.055,ax)*smoothstep(-.01,.004,z);
   if(foto) m=0.; if(m>0.){ float pelo=mix(.55,hg(vec3((ax*.75+y*.66)*520.,(y*.75-ax*.66)*2600.,p.z*300.)),det); m*=smoothstep(.10,.78,pelo+.42*m-.12)*(.90-.22*uCh.x*s.z-.22*uCh.y); c=mix(c,capello*.75+c*.06,m); gR=mix(gR,.62,m); } }
 // palpebre: piega di sopra e orlo delle ciglia
 { float u=(ax-uOc.x)/.0150; if(abs(u)<1.25&&z>-.004){ float arco=max(0.,1.-u*u); float su=y-(.0012+.0052*arco), sot=y-(-.0008-.0048*arco);
#ifdef PALP
   { float v=(ax-.0312)/.0150, a=max(0.,1.-v*v); su=y-(-.0020+.0042*a); sot=y-(-.0022-.0050*a); }
#endif
   float cig=exp(-pow(su/.00095,2.))*(.80+.15*uCh.x)+exp(-pow(sot/.0010,2.))*(.35+.2*uCh.x); cig*=giu(1.0,1.22,abs(u));
#ifdef VISO
     cig*=1.-.8*chiusi*step(0.,su+.002);
#endif
    
   c=mix(c,capello*.28+.006,clamp(cig*(.75+.5*fit)*(foto?.7:1.),0.,.92));
   c*=1.-.20*exp(-pow((y-(.0050+.0058*arco))/.0014,2.))*giu(.9,1.2,abs(u));
#ifdef VISO
     c*=1.-.14*chiusi*arco*smoothstep(-.001,.004,y);
#endif
   } }
 // barba e ombra di barba
#ifdef PALP
 { float v=(ax-.0312)/.0158, a=max(0.,1.-v*v); if(a>0.&&z>-.012){ float orlo=-.0020+.0042*a, d=y-orlo-(.0030+.0022*a); c*=1.-.34*exp(-pow(d/.0011,2.))*smoothstep(0.,.35,a); gRil-=.00045*exp(-pow(d/.0012,2.))*a; c*=1.+.10*exp(-pow((y-orlo-.0017)/.0011,2.))*a; gRil+=.00030*exp(-pow((y-orlo-.0014)/.0014,2.))*a; } }
#endif
 float bw=${c.n==='eroe'?'0.':'foto?0.:vVa.w*uPe.z'}; if(bw>.02&&uCh.x<.5){ vec3 dp=vec3(hg(p*210.)-.5,hg(p*190.+7.)-.5,0.)*.0042+vec3(hg(p*640.+2.)-.5,hg(p*590.+9.)-.5,0.)*.0030*det2; float g=barba(p+dp*smoothstep(.006,.016,abs(p.y-uBo.x)+abs(p.x)*.5)); if(g>0.){ float n=mix(.5,hg(p*vec3(1100.,330.,1100.)),det), n2=hg(p*vec3(230.,110.,230.)+5.), n3=hg(p*70.+2.);
     float omb=g*min(1.,bw*2.6); c=mix(c,c*vec3(.66,.66,.69)+capello*.10,omb*(.62+.45*(n-.5)));
     float folta=smoothstep(.16,.62,bw); float pelo=mix(.5,hg(vec3(p.x*1500.+(hg(p*160.)-.5)*7.+p.y*(hg(p*90.+2.)-.5)*500.,p.y*520.,p.z*1500.)),det);
     float dens=g*(.55+.65*folta)*(1.+(n2-.5)*.35+(n3-.5)*.20); float cop=folta*clamp(smoothstep(.04,.85,dens)*(1.+(pelo-.5)*2.4)+(pelo-.55)*.5*smoothstep(.0,.35,dens),0.,1.)*smoothstep(.0,.16,g);
     vec3 pel=capello*(.40+1.1*pelo*pelo+.5*(n-.5)+.45*(n2-.5))*(1.+.7*step(.72,hg(p*900.+1.))*uCh.z); if(uCh.z>.5) pel=mix(pel,vec3(.20,.19,.17)*(.4+pelo),(uCh.z-.5)*step(.45,hg(p*700.+4.)));
     c=mix(c,pel,cop*.93); gR=mix(gR,.72,cop); gRil+=cop*(pelo*.00022+n2*.0004); } }
 // capelli sul cranio e attaccatura
 { float m=cranio(p+vec3(0.,((hg(vec3(p.x*260.,p.y*40.,p.z*260.))-.5)*.008+(hg(vec3(p.x*800.,p.y*90.,p.z*800.)+3.)-.5)*.0045*det2)*(1.-.55*uCh.x),0.)); if(m>0.){ float n=mix(.5,hg(vec3(p.x*1500.,p.y*260.+p.z*140.,p.z*380.)),det), n2=hg(vec3(p.x*330.,p.y*90.+p.z*60.,p.z*110.)+3.), n3=hg(p*520.+8.);
     float cop=smoothstep(.02,.98,m+(n-.5)*.9*(1.-.3*uCh.x)+(n3-.5)*.45*det2)*(.55+.45*smoothstep(.3,1.,m)); if(uCh.w>1.5) cop*=1.-.82*smoothstep(.052,.085,y)*(.6+.8*n2);
     vec3 cc=capello*(.42+1.35*n2*n2+.9*(n-.5)*(n-.5)*2.); cc*=1.-.55*uCh.x*exp(-pow(p.x/.0022,2.))*smoothstep(.07,.09,y);
     c=mix(c,c*.72+capello*.2,m*.55); c=mix(c,cc,cop*.95); gR=mix(gR,.55,cop); gRil+=cop*(n*.0008+n2*.0012); } }
 gRil+=m3*.00012*det+(hg(p*330.+4.)-.5)*.00022*det2+m2*.00018*det2; if(foto){ const vec3 K=vec3(.3,.6,.1); gRil+=clamp(dot(texture2D(uViE,gVu).rgb-texture2D(uViE,gVu,3.5).rgb,K),-.10,.10)*.0017*det2; }      // pori, labbra e peli danno anche il rilievo
#ifdef VISO
 pieghe_viso(c,gRil,p);
#endif
}
// l'occhio si ridisegna: bulbo umido, iride che segue lo sguardo, palpebre rilassate che battono, riflesso del cielo
vec3 occhio(vec3 p){ float sg=sign(p.x), ax=abs(p.x), y=p.y-uOc.y; vec4 s=sorte(vC.w,vVa.y,vVa.z,4.); if(uPe.y<.5) s=vec4(.3,.5,.5,.5);
 vec3 dg=vSg.xyz-vec3(uOc.x*sg,uOc.y,uOc.z-.010); dg/=max(length(dg),.01); vec2 gz=clamp(dg.xy*.0125,vec2(-.0052,-.0034),vec2(.0052,.0026));
 #ifdef PALP
 gz=vec2(gz.x*.70+.0013*sg,clamp(gz.y,-.0022,.0000)-.0013);   // l'iride poggia sulla palpebra di sotto e sta un poco coperta da quella di sopra
#endif
 vec2 q0=vec2((ax-uOc.x)*sg,y-.0002), q=q0-gz; float r=length(q); float px=max(fwidth(r),1e-5);
 float u=(ax-uOc.x)/.0140, arco=max(0.,1.-u*u);
 // bulbo: avorio, non bianco; piu' rosa verso gli angoli, qualche venuzza
 vec3 sc=mix(vec3(.56,.50,.455),vec3(.44,.375,.31),uCh.z*.6); sc=mix(sc,vec3(.38,.235,.20),smoothstep(.45,1.05,abs(u))); sc*=.94+.12*hg(p*900.); sc=mix(sc,vec3(.42,.15,.12),smoothstep(.66,.92,-u)*.65);
 vec3 ir=s.x<.50?vec3(.125,.050,.016):s.x<.72?vec3(.150,.075,.028):s.x<.86?vec3(.120,.100,.050):s.x<.94?vec3(.095,.118,.084):vec3(.100,.128,.150);
 float ang=atan(q.y,q.x); float raggi=hg(vec3(cos(ang)*7.+9.,sin(ang)*7.+9.,r*500.+s.w*30.)); ir*=.60+.85*raggi; ir=mix(ir,ir*vec3(1.6,1.3,1.0)+.008,giu(.0022,.0042,r)*.55);
 vec2 lm=vLm.xy; ir*=1.+1.1*smoothstep(-.1,.9,dot(q/.0058,-normalize(lm+1e-4)));      // la luce entra dalla cornea e accende il lato opposto
 ir*=1.-.80*smoothstep(.0044,.0059,r);
 #ifdef PALP
 sc*=.80; ir*=.72;
#endif
 float R=.0058, pu=.0019+.0005*s.y; vec3 c=mix(sc,ir,giu(R-max(px,.0004),R+max(px,.0004),r)); c=mix(c,vec3(.003,.002,.002),giu(pu-px,pu+px,r));
 // palpebre: a riposo coprono la cima dell'iride e seguono lo sguardo in basso
 float su=.0010+.0044*arco-.0006*s.z-.0004*uCh.z+gz.y*.42, gi=-.0008-.0046*arco, pl=mix(su,gi+.0003,vSg.w);
 
#ifdef VISO
 { float ch=max(-vEx.w,0.), sq=max(vEx.z,0.), sp=max(vEx.w,0.); su+=sp*.0013-sq*.0007; gi+=sq*.0017-sp*.0004; pl=mix(su,gi+.0001,clamp(vSg.w+ch*(.92+.08*step(.97,ch)),0.,1.)); }
#endif
#ifdef PALP
 // qui le palpebre sono pelle vera: sul bulbo resta solo la loro ombra
 { float v=(ax-.0318)/.0130, a=max(0.,1.-v*v), K=clamp(.13+max(vSg.w,max(-vEx.w,0.))*.9,0.,1.); su=.05; gi=-.0021-.0043*a; pl=mix(-.0024+.0042*a,gi,K); }
#endif
 float ombra=smoothstep(pl-.0040,pl,y); c*=1.-.50*ombra;
#ifdef PALP
 c*=1.-.30*smoothstep(pl-.0030,pl-.0006,y);   // l'ombra della palpebra e delle ciglia sul bulbo
#endif
 c*=1.-.15*giu(gi,gi+.0018,y);
 float lac=exp(-pow((y-gi-.0005)/.00045,2.))*arco;                                   // il filo umido sulla palpebra di sotto
 float ri=giu(.0010,.0010+max(px,.0005),length((q-lm*.0062)*vec2(1.,.82))), ri2=giu(.0003,.0016,length(q+lm*.0052))*.10;
 gLuc=vec3(.92,.96,1.)*(ri*1.5+ri2+lac*.20)*(1.-.35*ombra);
 float py=max(fwidth(y),1e-5), co=smoothstep(pl-py,pl+py,y);
#ifdef VISO
 float chiuso=smoothstep(.80,1.,clamp(vSg.w+max(-vEx.w,0.),0.,1.)); co=max(co,chiuso);   // a occhio chiuso, sotto il filo delle ciglia c'e' la palpebra di sotto
#endif
#ifdef PALP
 co=0.;
#endif
 if(co>0.){ vec3 pe=textureLod(uPel,vec3(uPal,PELLE_),2.).rgb*vVa.x; pe=mix(vec3(dot(pe,vec3(.3,.6,.1))),pe,.84)*mix(vec3(1.),vec3(.87,.79,.73),uPe.x*.6)*vec3(.93,.86,.85)*(.90+.2*hg(p*500.)); 
#ifdef VISO
 { float ch=clamp(vSg.w+max(-vEx.w,0.),0.,1.); pe*=1.-ch*(.10+.14*smoothstep(-.001,.004,y)+.06*hg(p*260.)); pe=mix(pe,apri(vC.w)*.25+.006,max(giu(.0002,.0013,y-pl)*step(pl-py,y)*.85,chiuso*exp(-pow((y-pl)/(.00065+py),2.))*.88)); }
#else
 pe=mix(pe,apri(vC.w)*.25+.006,giu(.0002,.0013,y-pl)*.85);
#endif
 c=mix(c,pe,co); gLuc*=1.-co; if(co>.5){ gOcchio=0.; gPelle=1.; gR=.55; } }
 return c; }`)
        .replace('#include <map_fragment>',`{ int t=vTip.x; vec3 c; gR=.85; gM=0.; gPelle=0.; gN=vec3(0.); float vic=1.-smoothstep(6.,22.,length(vViewPosition)); vec3 NN=normalize(vNormal)*(gl_FrontFacing?1.:-1.);
  gOcchio=0.; gRil=0.;
#ifdef VISO
  if(t==25){ c=vec3(.016,.010,.007); gR=.62; }
  else if(t>21){ vec4 q=denti(t,hg(vRip*900.)); c=q.rgb; gR=q.a; }
#ifndef PALP
  else if(t==0&&vBoc.w>.5){ c=bocca(); gBocca=1.; gR=.5; }
#endif
  else
#endif
  if(t==0){ c=texture(uPel,vec3(vUv2,${c.pelle}.)).rgb;${c.n==='eroe'?' { vec2 vu=vec2(974.-vUv2.y*1728.,vUv2.x*1024.-225.)/512.; vec2 e=min(vu,1.-vu); if(vUv2.x<.73&&min(e.x,e.y)>.002) { c=texture2D(uViE,vu).rgb; gVu=vu; } /* sotto la mandibola la fotografia finisce: gola e collo continuano con la stessa pelle */ if(vRip.y>1.36&&vRip.y<1.66&&vRip.z<.14){ float gi=smoothstep(.016,-.001,vRip.y-(1.511+(.093-vRip.z)*.92)); if(gi>0.){ vec3 b=textureLod(uViE,vec2(.5+vRip.x*2.4,.86),6.).rgb; b*=.93+.10*hg(vRip*95.)+.07*hg(vRip*vec3(700.,900.,700.)); b=mix(b,b*vec3(.86,.84,.86),.5*smoothstep(1.475,1.52,vRip.y)*smoothstep(.35,.75,hg(vRip*vec3(1500.,700.,1500.)))); c=mix(c,b,gi); if(gi>.5) gVu=vec2(-1.); } } } { vec3 q=vec3(abs(vRip.x),vRip.yz)-vec3(.5235,1.02987,.27822); float x=dot(q,vec3(.36456,-.60586,.70712)), y=dot(q,vec3(.63268,-.39603,-.66549)), z=dot(q,vec3(.68324,.69,.23894)), km=smoothstep(-.135,-.105,x)*step(abs(y),.12)*step(abs(z),.09); if(km>0.){ vec3 n=normalize(vRn); n.x*=sign(vRip.x); float d=smoothstep(-.22,.22,dot(n,vec3(.68324,.69,.23894))); vec2 a=vec2(.25+y/.48,.5-x/.24), b=vec2(.75-y/.48,a.y); const vec3 K=vec3(.3,.6,.1); vec3 ca=texture2D(uMaE,a).rgb, cb=texture2D(uMaE,b).rgb; c=mix(c,mix(cb,ca,d),km); gMano=km; gRil+=km*clamp(dot(mix(cb-texture2D(uMaE,b,3.5).rgb,ca-texture2D(uMaE,a,3.5).rgb,d),K),-.10,.10)*.0021; if(vUv2.x<.0295&&vUv2.y>.986){ float nu=vUv2.x*65535./1900., nv=(1.-vUv2.y)*65535./900., nq=(2.*nu-1.)*(2.*nu-1.); c=texture2D(uMaE,vec2(mix(0.00994,0.06676,nu),mix(0.98011,0.86222,nv)+nq*mix(-.0227,.0426,nv))).rgb; gMano=2.; gRil=0.; } } }':''} c*=vVa.x; gR=.52+.16*hg(vRip*260.)*vic; if(gMano>1.5) gR=.30; gPelle=1.; c*=mix(vec3(1.),vec3(.80,.68,.58),.55*smoothstep(.35,0.,vRip.y)); gFine=.55*smoothstep(.095,.045,length(vec3(abs(vRip.x),vRip.yz)-vec3(${[...sch[c.s||'uomo'].rip[IX.middle_03_l]].map(q=>q.toFixed(4)).join()})));
   bool capo_=vRip.y>uBo.y-.075&&abs(vRip.x)<.16&&length(vViewPosition)<60.; if(capo_||gMano>0.){ if(capo_) testa(c,vRip); vec3 vp=-vViewPosition; float h0=gRil; vec3 sx=dFdx(vp),sy=dFdy(vp), R1=cross(sy,NN),R2=cross(NN,sx); float dt=dot(sx,R1); vec2 dh=clamp(vec2(dFdx(h0),dFdy(h0)),-.0006,.0006); gN-=(sign(dt)*(dh.x*R1+dh.y*R2))/max(abs(dt),1e-9)*.9*vic; } }
  else if(t==1){ gR=.20; gOcchio=1.; c=occhio(vRip); }
  else if(t<4){ vec4 h=texture(uVar,vec3(vUv2,float(vTip.y))); if(h.a<${l<2?'.40+(hg(vRip*vec3(1300.,500.,1300.))-.5)*.55':'.3'}) discard; { float ya=vRip.y-uOc.y; if(atan(abs(vRip.x),vRip.z-uCr.y)<1.05&&ya<attacco(vRip)+(hg(vRip*vec3(330.,60.,330.))-.5)*.014+(hg(vRip*vec3(1100.,120.,1100.))-.5)*.009) discard; } float lu=dot(h.rgb,vec3(.3,.6,.1)); float fili=hg(vec3(vRip.x*900.+vRip.z*300.,vRip.y*90.,vRip.z*900.)); c=apri(vC.w)*(.35+1.9*lu)*(.70+.60*fili); gR=.66; }
  else { vec3 col; int mat=0; float sc=2.6; if(t==4){ col=apri(vC.x); mat=${stoffe[0]}; } else if(t==5){ col=apri(vC.y); mat=${stoffe[1]}; } else if(t==6){ col=apri(vC.z); sc=3.; } else if(t==7){ col=vec3(.115,.058,.030)*(.7+.6*vVa.y); mat=2; sc=2.5; } else if(t==8){ col=vec3(.50,.455,.375)*(.70+.34*vVa.z); mat=1; sc=3.; } else if(t==9){ col=vec3(.33,.315,.29); mat=4; sc=4.; gM=1.; } else if(t==10){ col=vec3(.56,.40,.17); mat=5; sc=6.; } else if(t==11){ col=vec3(.42,.33,.20); mat=1; sc=26.; } else { float q=t==12?vC.z:vC.y; col=q<.5?vec3(.50,.455,.375)*(.70+.34*vVa.z):apri(q); mat=1; sc=3.; } /* veli e grembiuli: lino, tinto o no */
   vec3 p=vRip*sc, w=pow(abs(vRn),vec3(6.)); w/=w.x+w.y+w.z; float me=float(mat); vec4 a=texture(uMat,vec3(p.zy,me)),b=texture(uMat,vec3(p.xz,me)),d=texture(uMat,vec3(p.xy,me)); vec4 q=a*w.x+b*w.y+d*w.z; gR=t==9?.46+.30*q.a:q.a; float lu=q.b*2.; c=col*mix(1.,lu,mat<2?.75:.8);
   ${vic?`{ vec3 vp=-vViewPosition; float k=vic*(mat==4?.5:1.15); gN+=rilP(NN,vp,p.zy,(a.xy*2.-1.))*w.x+rilP(NN,vp,p.xz,(b.xy*2.-1.))*w.y+rilP(NN,vp,p.xy,(d.xy*2.-1.))*w.z; gN*=k;
    if(mat<2||mat==3){ float h0=pieghe(vRip); float hx=pieghe(vRip+dFdx(vRip))-h0, hy=pieghe(vRip+dFdy(vRip))-h0; vec3 sx=dFdx(vp),sy=dFdy(vp), R1=cross(sy,NN),R2=cross(NN,sx); float dt=dot(sx,R1); gN-=(sign(dt)*(hx*R1+hy*R2))/max(abs(dt),1e-9)*.0068*vic; } }`:''}
   if(vTip.y>9&&vTip.y<12){ vec4 h=texture(uVar,vec3(vUv2,float(vTip.y))); c*=mix(1.,h.b*2.,.8); ${vic?'gN+=rilP(NN,-vViewPosition,vUv2,(h.xy*2.-1.)*vec2(1.,-1.))*1.2;':''} }
   if(uPe.w>0.&&(t==4||t==5)){ /* toppe: pezze d'altro panno cucite a punti lunghi */ vec2 g=vec2(vRip.x*7.5+vRip.z*2.+vVa.z*3.,vRip.y*6.5+vVa.z*7.), ce=floor(g), f=fract(g)-.5; vec3 h=fract(sin(vec3(dot(ce,vec2(12.99,78.23)),dot(ce,vec2(39.35,11.14)),dot(ce,vec2(73.16,52.24)))+vVa.z*40.+step(0.,vRn.z)*9.+float(t))*43758.55); if(h.x<uPe.w*.42){ f+=(h.yz-.5)*.22; float an=(h.z-.5)*.7; f=mat2(cos(an),-sin(an),sin(an),cos(an))*f; vec2 me_=vec2(.20+.12*h.y,.18+.13*h.z), q=abs(f+.03*vec2(sin(f.y*19.+h.x*50.),sin(f.x*17.+h.y*50.)))-me_; float bo=max(q.x,q.y), px=max(fwidth(bo),.004); vec3 pz=mix(vec3(.17,.14,.105),vec3(.10,.095,.095),step(.5,h.y))*(.75+.7*h.z); c=mix(c,pz*mix(1.,lu,.8),(1.-smoothstep(-px,px,bo))*.85); float pu=step(.45,fract((q.x>q.y?f.y:f.x)*17.)); c*=1.-.45*exp(-pow((bo+.025)/.016,2.))*pu*(1.-smoothstep(.02,.06,px)); c*=1.-.25*exp(-pow(bo/.02,2.)); } }
	   float us=hg(vRip*vec3(9.,7.,9.)+vVa.y*20.); c*=.90+.18*us; float fa=smoothstep(.42,.02,vRip.y+.18*us-.09)*(t==9?0.:.62)*(.4+.8*vVa.y); c=mix(c,vec3(.16,.115,.075),fa); if(gM<.5) c=c*.94+vec3(.0105,.0092,.0077)*(.6+.8*us); /* nessuna lana e' nera: polvere e pelo rimandano sempre un po' di luce */ }

#ifdef PALP
  if(t==0){ gBocca=orloBocca(); c=mix(c,vec3(.30,.105,.090)*(.6+c),smoothstep(0.,.35,gBocca)); c=mix(c,bocca(),smoothstep(.25,1.,gBocca)); gR=mix(gR,.45,gBocca); }
#endif
  diffuseColor.rgb=c; }`).replace('#include <roughnessmap_fragment>','float roughnessFactor=gR;').replace('#include <metalnessmap_fragment>','float metalnessFactor=gM;').replace('#include <normal_fragment_maps>','normal=normalize(normal+gN);')
        .replace('#include <lights_physical_fragment>',`#include <lights_physical_fragment>
 if(gPelle>.5){ material.specularColor=vec3(.028); material.specularColorBlended=vec3(.028); }`)
        .replace('#include <lights_fragment_end>',`#include <lights_fragment_end>
 { float om=gOcchio>.5?.80:vInf.x; float ndl=dot(normal,normalize((viewMatrix*vec4(uSD,0.)).xyz)); if(gPelle>.5){
#if NUM_DIR_LIGHTS > 0
    // la luce entra, si sparpaglia e riesce tinta: il rosso viaggia piu' lontano del verde e del blu. Percio' ogni colore ha la sua normale (il rosso non vede i pori) e il suo passaggio dalla luce all'ombra
    vec3 Lv=normalize((viewMatrix*vec4(uSD,0.)).xyz), Vv=normalize(vViewPosition), N0=normalize(vNormal)*(gl_FrontFacing?1.:-1.), Ls=directionalLights[0].color; float n0=dot(N0,Lv), nv=saturate(dot(normal,Vv)), sh=clamp(gSole.g/max(Ls.g,1e-4),0.,1.);
    vec3 nl=mix(vec3(ndl),vec3(n0),vec3(.85,.50,.25)), w=vec3(.50,.19,.10)*(1.+.5*gFine), xx=clamp(nl,-w,w)+w, lu=mix(xx*xx/(4.*w),nl,step(w,nl));
    vec3 sh3=vec3(sh)+sh*(1.-sh)*vec3(.55,.0,-.12); reflectedLight.directDiffuse+=diffuseColor.rgb*RECIPROCAL_PI*(Ls*sh3*lu-gSole*max(ndl,0.))*mix(.6,1.,om);
    // secondo riflesso, piu' stretto: il velo di sebo su fronte, naso e labbra
    if(ndl>0.){ vec3 Hh=normalize(Lv+Vv); float al=pow2(max(.24,gR*.60)), D=D_GGX(al,saturate(dot(normal,Hh))), G=V_GGX_SmithCorrelated(al,ndl,max(nv,.02)), Fr=.028+.972*pow(1.-saturate(dot(Vv,Hh)),5.); reflectedLight.directSpecular=reflectedLight.directSpecular*.80+gSole*ndl*D*G*Fr*gOlio*.75; }
    // peluria: un filo chiaro sui bordi
    reflectedLight.indirectDiffuse*=1.+.45*pow(1.-nv,4.);
  #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
    // controluce: orecchie, ali del naso e dita si accendono di rosso
    if(gFine>.02){ DirectionalLightShadow dF=directionalLightShadows[0]; float so=receiveShadow?getShadow(directionalShadowMap[0],dF.shadowMapSize,dF.shadowIntensity,dF.shadowBias,dF.shadowRadius,vSuo):1.; float tr=pow(saturate(dot(Vv,-normalize(Lv+N0*.35))),3.)*1.1+.30*saturate(-n0); reflectedLight.directDiffuse+=(diffuseColor.rgb*.6+.12)*vec3(1.,.21,.075)*Ls*so*RECIPROCAL_PI*gFine*tr; }
  #endif
#endif
  } else if(gM<.5){ float fr=pow(1.-saturate(dot(normal,normalize(vViewPosition))),3.); reflectedLight.indirectDiffuse+=diffuseColor.rgb*fr*reflectedLight.indirectDiffuse*.9; }
   vec3 wN=inverseTransformDirection(normal,viewMatrix); float su=wN.y*.5+.5, fo=mix(.10+1.45*su*su,.42+.72*su,vL.x)*(1.+dot(wN.xz,vL.zw)*.95), oc=ombraC(vFogW+vec3(wN.x,0.,wN.z)*.24,.10); om*=.35+.65*om; oc=mix(1.,oc,.75);
   reflectedLight.indirectDiffuse*=vL.x*max(fo,.04)*oc; reflectedLight.indirectSpecular*=vL.x*oc*min(1.,fo+.2);
   if(vL.y>.001){ vec3 lF=normalize(vec3(vL.z,-.12,vL.w)+1e-4); float nl=dot(wN,lF); reflectedLight.indirectDiffuse+=diffuseColor.rgb*vec3(1.,.50,.19)*vL.y*(.10+max(0.,(nl+.25)/1.25))*(gPelle>.5?1.15:1.); }
   #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
   // Bordo della stoffa in controluce, attenuato dalla stessa ombra del corpo.
   if(gPelle<.5 && gM<.5 && uSD.y>.02 && length(vViewPosition)<20.){
     vec3 V=normalize(vViewPosition);
     float bordo=pow(1.-saturate(dot(normal,V)),3.)*smoothstep(.15,.95,dot(-V,directionalLights[0].direction));
     float k=1.-smoothstep(10.,20.,length(vViewPosition));
     reflectedLight.indirectDiffuse+=sqrt(max(diffuseColor.rgb,vec3(0.)))*directionalLights[0].color*bordo*k*oc*.065;
   }
   { float gi=(1.-su); gi*=gi;

#ifdef VISO
   if(vTip.x>21&&vTip.x<25){ reflectedLight.directDiffuse*=.7; reflectedLight.indirectSpecular*=.4; }
   if(gBocca>0.){ 
#ifdef PALP
 reflectedLight.directDiffuse*=1.-.35*gBocca; reflectedLight.indirectDiffuse=reflectedLight.indirectDiffuse*(1.-.2*gBocca)+diffuseColor.rgb*.32*gBocca;
#else
 reflectedLight.directDiffuse*=1.-.70*gBocca; reflectedLight.indirectDiffuse*=1.-.55*gBocca;
#endif
 reflectedLight.directSpecular*=1.-gBocca; reflectedLight.indirectSpecular*=1.-.9*gBocca; }
#endif
   if(uSD.y>.02&&gi>.01){ DirectionalLightShadow dL=directionalLightShadows[0]; float so=receiveShadow?getShadow(directionalShadowMap[0],dL.shadowMapSize,dL.shadowIntensity,dL.shadowBias,dL.shadowRadius,vSuo):1.; reflectedLight.indirectDiffuse+=diffuseColor.rgb*(1.-gM)*directionalLights[0].color*uSD.y*so*gi*vec3(.30,.255,.195)*RECIPROCAL_PI*oc; } }
   #endif
   { vec3 qF=inF(vFogW); if(dentroD(qF)){ /* in cattedrale, la stessa luce calcolata per pareti e pavimento */ vec3 nF=vec3(.671*wN.x+.742*wN.z,wN.y,.742*wN.x-.671*wN.z), qs=qF+nF*.25; vec4 a=sonda(uLc,qs), b=mix(sonda(uLs,qs),sonda(uLt,qs),uKt), c=sonda(uLf,qs); vec3 E=uKc*(irr(a,nF)+.0016)+uKs*irr(b,nF)+uKf*irr(c,nF);
     reflectedLight.indirectDiffuse=diffuseColor.rgb*(1.-gM)*E*oc; reflectedLight.directDiffuse*=vetrata(qF); } }
   reflectedLight.indirectDiffuse*=gPelle>.5?pow(vec3(.16+.84*om),vec3(.88,1.,1.05)):vec3(.16+.84*om); /* nelle pieghe della pelle l'ombra e' calda, non grigia */ reflectedLight.indirectSpecular*=om*om; reflectedLight.directDiffuse*=mix(.72,1.,om); reflectedLight.directSpecular*=om;
   if(gOcchio>.5){ reflectedLight.indirectSpecular*=.25; reflectedLight.directSpecular*=.35; reflectedLight.indirectSpecular+=gLuc*(.16+.75*min(1.,dot(reflectedLight.indirectDiffuse+reflectedLight.directDiffuse,vec3(2.5)))); } }`); };
    if(c.n==='eroe'){ const prima=m.onBeforeCompile; m.onBeforeCompile=s=>{ prima(s); panniEroe(s); const cambia=(k,a,b)=>s[k]=s[k].replace(a,()=>b); cambia('vertexShader','#include <common>','#include <common>\nuniform mat4 uPm; uniform vec3 uPv; varying vec3 vPd,vPo;'); cambia('vertexShader','#include <project_vertex>',`#include <project_vertex>
 vPd=vec3(0.,0.,-9.); vPo=vec3(0.); if(uPv.x>.5){ vPd=(uPm*vec4(transformed,1.)).xyz; vPo=(uPm*vec4(cameraPosition,1.)).xyz; float d=vPd.z-.19, z=.19-(d>0.?uPv.y*(.4+.6*exp(-d)):uPv.y-d); vec4 q=projectionMatrix*viewMatrix*vec4(mix(transformed,cameraPosition,clamp((vPd.z-z)/max(vPd.z-vPo.z,.1),0.,.9)),1.); gl_Position.z=q.z/q.w*gl_Position.w; }`);
      cambia('fragmentShader','#include <common>','#include <common>\nuniform vec3 uPv; uniform mat4 uPm; uniform float uPg; varying vec3 vPd,vPo;'); cambia('fragmentShader','#include <clipping_planes_fragment>',`#include <clipping_planes_fragment>
 if(vPd.z>.19){ vec3 d=vPd-vPo; vec2 p=vPo.xy+d.xy*(.19-vPo.z)/d.z; if(abs(p.x)>.535||p.y<.13||p.y>2.10) discard; vec2 u=vec2(-cos(uPg),sin(uPg)), m=vec2(u.y,-u.x), o=vec2(.54,.25); float t=dot(o-vPo.xz,m)/dot(d.xz,m); vec3 q=vPo+d*t; float s=dot(q.xz-o,u); if(t>0.&&t<1.&&s>0.&&s<1.08) discard; }`); cambia('fragmentShader','#include <opaque_fragment>','if(uPv.x>.5){ float d=smoothstep(-.30,.62,vPd.z-.19+.52*(vPd.y-.75)); vec3 l=vec3(-1.15,.62,2.95)-vPd, n=mat3(uPm)*(vec4(normal,0.)*viewMatrix).xyz; float r=dot(l,l); outgoingLight=mix(outgoingLight,min(outgoingLight,vec3(.35))*uPv.z,d)+diffuseColor.rgb*vec3(1.,.40,.13)*d*1.5*pow(max(dot(n,l)/sqrt(r),0.),1.3)/(r+.35); }\n#include <opaque_fragment>'); }; }
    m.customProgramCacheKey=()=>(c.n==='eroe'?'e':'')+'fig'+(cappello?'c':'')+l+c.pelle+(c.s||'')+stoffe; return m; }
  // ---- ombra propria: camera ortogonale lungo il sole
  const lato=piena?2048:1024, sO=new THREE.Scene(), cO=new THREE.OrthographicCamera(-26,26,26,-26,1,220), rt=new THREE.WebGLRenderTarget(lato*1.5,lato,{depthTexture:new THREE.DepthTexture(lato*1.5,lato,THREE.UnsignedIntType)}), cQ=new THREE.OrthographicCamera(-RQ,RQ,RQ,-RQ,1,LQ_); rt.depthTexture.compareFunction=THREE.LessEqualCompare; rt.depthTexture.minFilter=rt.depthTexture.magFilter=THREE.LinearFilter; OMB.uOmbP.value=rt.depthTexture;
  const rc=new THREE.WebGLRenderTarget(512,512,{type:THREE.HalfFloatType,generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter,magFilter:THREE.LinearFilter}), cC=new THREE.OrthographicCamera(-RC,RC,RC,-RC,1,60), uY0={value:0}, nero=new THREE.Color(0,0,0), cp0=new THREE.Color(); OMB.uOmcP.value=rc.texture; /* pronte da subito: finche' nessuno e' vicino non vengono disegnate, e una mappa d'ombra mai nata fa saltare chi la legge */ R.initRenderTarget(rt); R.initRenderTarget(rc); cC.up.set(0,0,-1);
  const mO=(mov,os=2,cappello,veste)=>new THREE.ShaderMaterial({uniforms:{uMov:{value:mov},uTe:uni.uTempo,uY0,...(veste?VESTI:{})},defines:{OSSI:os,...(cappello?{CAPPELLO:1}:{}),...(veste?{VESTE:1}:{})},side:THREE.DoubleSide,vertexShader:VPAR+VITA(IX,NB,sch.uomo.rip[IX.neck_01])+`\nvarying float vY; uniform float uY0; void main(){ ${PONI} vec3 nP=vec3(0.,1.,0.); vivi(qP,nP); transformed=volgi(qP*iMov.w)+iPos.xyz; vY=transformed.y-uY0; gl_Position=projectionMatrix*viewMatrix*vec4(transformed,1.); }`,fragmentShader:'varying float vY; void main(){ gl_FragColor=vec4(vY,1.,0.,1.); }'});
  const STO={nobile:[3,0],dama:[3,3],mercante:[0,3],eroe:[0,0],soldato:[1,0]}, corpi={};
  function monta(c,max,mov,scena){ const q={c,liv:[0,1,2,3].map(l=>{ const me=new THREE.Mesh(istanze(geo(c,l),max),materia(c,l,mov,STO[c.n])); me.frustumCulled=false; me.receiveShadow=true; me.castShadow=false; me.matrixAutoUpdate=false; me.name='gente'; me.visible=false; scena.add(me); return me; })}; q.omb=new THREE.Mesh(istanze(geo(c,max===1?1:2),max),mO(mov,max===1?4:2,false,c.n==='eroe')); q.omb.frustumCulled=false; q.omb.visible=false; q.omb.userData.eroe=c.n==='eroe'; sO.add(q.omb); return q; }
  // ---- copricapi che ognuno puo' portare al posto del suo: profilo girato attorno al capo (raggio e quota, capo di raggio .1), tipo 4 = tinta, 10 = paglia
  const FOGGE={tagliere:[4,[[.093,-.012],[.104,-.014],[.109,.004],[.108,.022],[.124,.030],[.134,.042],[.126,.060],[.062,.082],[.022,.086],[.001,.084]],-.13,.022], cuffia:[4,[[.0965,-.030],[.0990,-.031],[.1000,-.014],[.1000,.012],[.0965,.044],[.084,.073],[.058,.093],[.028,.101],[.001,.103]],-.17,.014], feltro:[4,[[.0985,-.004],[.140,-.016],[.182,-.012],[.186,-.005],[.142,-.008],[.112,.004],[.104,.020],[.099,.055],[.088,.090],[.054,.106],[.001,.106]],-.09,.030], paglia:[10,[[.0985,-.004],[.160,-.016],[.222,-.024],[.227,-.017],[.175,-.004],[.128,.006],[.105,.014],[.099,.050],[.083,.086],[.046,.101],[.001,.104]],-.08,.020], berretto:[4,[[.097,-.018],[.103,-.021],[.106,-.010],[.103,.002],[.101,.008],[.107,.034],[.105,.060],[.090,.083],[.060,.097],[.024,.098],[.001,.094]],-.19,.036]};
  const capi={}, misure={}; function foggia(n){ const [tipo,pr,inc,onda]=FOGGE[n], K=36, M=pr.length, P=new Float32Array(M*K*3), I=[]; for(let i=0;i<M;i++) for(let k=0;k<K;k++){ const a=k/K*Math.PI*2, r=pr[i][0]*(1+onda*(Math.sin(a*5+i*.7)*Math.min(1,i/3)+.7*Math.sin(a*3+i*.5+n.length)*Math.min(1,i/3))), x=r*Math.sin(a), y=pr[i][1]+onda*.10*Math.sin(a*3+1)*Math.min(1,i/2), z=r*Math.cos(a), o=(i*K+k)*3; P[o]=x; P[o+1]=y*Math.cos(inc)-z*Math.sin(inc); P[o+2]=y*Math.sin(inc)+z*Math.cos(inc); if(i<M-1){ const q=i*K+(k+1)%K, u=i*K+k; I.push(u,q,q+K,u,q+K,u+K); } }
    const g0=new THREE.BufferGeometry(); g0.setAttribute('position',new THREE.BufferAttribute(P,3)); g0.setIndex(I); g0.computeVertexNormals(); const N=g0.attributes.normal.array, n_=M*K, g=new THREE.InstancedBufferGeometry(), aP=new Int16Array(n_*4), aN=new Int8Array(n_*4), aU=new Uint16Array(n_*2), aJ=new Uint8Array(n_*4), aW=new Uint8Array(n_*4); for(let i=0;i<n_;i++){ for(let k=0;k<3;k++){ aP[i*4+k]=Math.round(P[i*3+k]*16000); aN[i*4+k]=Math.round(N[i*3+k]*127); } aP[i*4+3]=127*256+(i<K*2?120:242); aN[i*4+3]=tipo; aU[i*2]=(i%K)/K*65535; aU[i*2+1]=Math.floor(i/K)/M*65535; aJ[i*4]=IX.head; aW[i*4]=255; }
    g.setAttribute('aP',new THREE.BufferAttribute(aP,4)); g.setAttribute('aN',new THREE.BufferAttribute(aN,4)); g.setAttribute('aU',new THREE.BufferAttribute(aU,2,true)); g.setAttribute('aJ',new THREE.BufferAttribute(aJ,4)); g.setAttribute('aW',new THREE.BufferAttribute(aW,4,true)); g.setAttribute('position',g.attributes.aP); g.setAttribute('normal',g.attributes.aN); g.setIndex(I); g.boundingSphere=new THREE.Sphere(new THREE.Vector3(),1e6); return g; }
  function preparaCapi(S,max){ const c0=J.corpi.find(c=>c.n==='popolano'), mov=sch.uomo.t; for(const n in FOGGE){ const g=foggia(n), me=new THREE.Mesh(istanze(g,max),materia(c0,0,mov,[0,0],true)), om=new THREE.Mesh(istanze(g.clone(),max),mO(mov,2,true)); me.name='gente'; me.receiveShadow=true; for(const o of [me,om]){ o.frustumCulled=false; o.matrixAutoUpdate=false; o.visible=false; } S.add(me); om.userData.eroe=false; sO.add(om); capi[n]={me,om}; }
    // quanto e' largo e lungo ogni capo, letto dalla maglia all'altezza della fronte
    for(const c of J.corpi){ if(c.s!=='uomo') continue; const [o,n]=c.liv[0], a=new Int16Array(B,o,n*12), t=new Int8Array(B,o,n*24), y0=c.viso[8]-.095; let x=0,z0=9,z1=-9; for(let k=0;k<n;k++){ if(t[k*24+11]!==0||Math.abs(a[k*12+1]/16000-y0)>.014) continue; const X=Math.abs(a[k*12]/16000), Z=a[k*12+2]/16000; if(X>.12) continue; x=Math.max(x,X); z0=Math.min(z0,Z); z1=Math.max(z1,Z); } const q=v=>Math.max(0,Math.min(4095,Math.round(v*2000))); misure[c.n]=[q(y0+.017)*4096+q((z0+z1)/2-.004+1),q((x*1.05+.007)/.1)*4096+q(((z1-z0)/2+.007)/.1)]; } }
  const F={PORTA,uY0,istanze,capi,misure,GUARDA,OCCHI,SP:1/8000,J,IX,MOV,NB,NX,ORD,sch,quat,bac,LQ,matrici,fonde,fuse,corpi,sO,monta,def:Object.fromEntries(J.corpi.map(c=>[c.n,c])),
    prepara(S,max){ for(const c of J.corpi) if(c.n!=='eroe') corpi[c.n]=monta(c,max,sch[c.s].t,S); preparaCapi(S,max); },
    scrivi(me,n,a){ const g=me.geometry; me.visible=n>0; g.instanceCount=n; if(!n) return; const metti=(nome,da)=>{ const t=g.attributes[nome]; t.array.set(da.subarray(0,n*4)); t.clearUpdateRanges(); t.addUpdateRange(0,n*4); t.needsUpdate=true; };
      ['iPos','iMov','iCol','iVar','iLuc'].forEach((nome,k)=>{ if(a[k]) metti(nome,a[k]); }); if(a[7]) metti('iVit',a[7]);
      if(a[5]){ /* umore: due quartetti in un attributo (vedi scompatta in viso.js) */ const t=g.attributes.iEsU, x=t.array, e=a[5], f=a[6], q=v=>Math.max(-2048,Math.min(2047,Math.round(v*1024))); for(let i=0;i<n*4;i++) x[i]=q(e[i])+4096*q(f[i]); t.clearUpdateRanges(); t.addUpdateRange(0,n*4); t.needsUpdate=true; } },
    mostraOmbre(gente,io){ for(const o of sO.children) if(!(o.userData.eroe?io:gente)) o.visible=false; },
    contatto(c,vicini){ OMB.uOmcC.value.w=c?1:0; if(!c){ OMB.uPieN.value=0; return; } if(vicini){ const V=OMB.uPie.value, n=Math.min(V.length,vicini.length); for(let i=0;i<n;i++) V[i].set(vicini[i].x,vicini[i].y,vicini[i].z,i?1:PORTA.fuori); OMB.uPieN.value=n; } const p=2*RC/512, x=Math.round(c.x/p)*p, z=Math.round(c.z/p)*p; uY0.value=c.y; OMB.uOmcC.value.set(x,c.y,z,PORTA.fuori); cC.position.set(x,c.y+30,z); cC.lookAt(x,c.y,z); cC.updateMatrixWorld(); const v=R.getRenderTarget(), am=R.shadowMap.needsUpdate, ae=R.autoClear, al=R.getClearAlpha(); R.getClearColor(cp0); R.shadowMap.needsUpdate=false; R.autoClear=true; R.setClearColor(nero,0); R.setRenderTarget(rc); R.clear(); R.render(sO,cC); R.setRenderTarget(v); R.setClearColor(cp0,al); R.autoClear=ae; R.shadowMap.needsUpdate=am; },
    // due viste nella stessa immagine: a sinistra dal sole, a destra dalla parte da cui arriva la luce quando il sole non c'e'
    ombre(cen,dir,forza,raggio=26,cie=null){ OMB.uOmbK.value=forza; OMB.uOmqK.value=cie?cie.k:0; if(cie) OMB.uOmqD.value.set(cie.d.x,cie.d.z).divideScalar(Math.max(.3,cie.d.y)); if(forza<.01&&!(cie?.k>.01)) return; const v=R.getRenderTarget(), am=R.shadowMap.needsUpdate, ae=R.autoClear; R.shadowMap.needsUpdate=false; R.autoClear=false; rt.viewport.set(0,0,lato*1.5,lato); R.setRenderTarget(rt); R.clear();
      const vista=(c,d,cn,L,M,x,l)=>{ c.position.copy(cn).addScaledVector(d,L); c.up.set(0,1,0); c.lookAt(cn); c.updateMatrixWorld(); c.updateProjectionMatrix(); M.multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse); rt.viewport.set(x,0,l,l); R.setRenderTarget(rt); R.render(sO,c); };
      if(forza>=.01){ cO.left=cO.bottom=-raggio; cO.right=cO.top=raggio; vista(cO,dir,cen,110,OMB.uOmbM.value,0,lato); } if(cie?.k>.01) vista(cQ,cie.d,cie.c,40,OMB.uOmqM.value,lato,lato/4);
      rt.viewport.set(0,0,lato*1.5,lato); R.setRenderTarget(v); R.autoClear=ae; R.shadowMap.needsUpdate=am; } };
  return F; }
export const tinta=(r,g,b)=>{ const f=v=>Math.round(Math.sqrt(Math.min(1,Math.max(0,v)))*255); return f(r)*65536+f(g)*256+f(b); };      // colore lineare in un solo numero
