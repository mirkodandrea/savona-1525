// Luce degli interni della cattedrale: sonde precalcolate (generatore/luce.cpp), sole colorato dalle vetrate, raggi, fiamme.
import { vv } from './versione.js'; import * as THREE from 'three';
const O=new THREE.Vector3(-14.5,27.3,-14.5);
const tex3=(d,n)=>{ const t=new THREE.Data3DTexture(d,n[0],n[1],n[2]); t.format=THREE.RGBAFormat; t.type=THREE.HalfFloatType; t.minFilter=t.magFilter=THREE.LinearFilter; t.unpackAlignment=1; t.needsUpdate=true; return t; };
export const vF={m:null};
const vuota=tex3(new Uint16Array(4),[1,1,1]);
export const uD={ uLc:{value:vuota}, uLs:{value:vuota}, uLt:{value:vuota}, uKt:{value:0}, uLf:{value:vuota}, uKc:{value:new THREE.Color(0,0,0)}, uKs:{value:new THREE.Color(0,0,0)}, uKf:{value:new THREE.Color(0,0,0)}, uLo:{value:new THREE.Vector3()}, uLn:{value:new THREE.Vector3(1,1,1)}, uLp:{value:1}, uDuomo:{value:0}, uSoleF:{value:new THREE.Vector3(0,1,0)}, uVetri:{value:null}, uVR:{value:Array.from({length:9},()=>new THREE.Vector4())}, uAmbL:{value:1}, uT:{value:0}, uH:{value:860}, uCu0:{value:null}, uCu1:{value:null}, uCu2:{value:null}, uCuK:{value:0} };
export const GLSL_TESTA=`
uniform highp sampler3D uLc, uLs, uLt, uLf; uniform float uKt; uniform vec3 uKc,uKs,uKf,uLo,uLn,uSoleF; uniform float uLp,uDuomo,uAmbL,uT; uniform sampler2D uVetri; uniform vec4 uVR[9];
vec3 inF(vec3 w){ vec3 d=w-vec3(-14.5,27.3,-14.5); return vec3(.671*d.x+.742*d.z,d.y,.742*d.x-.671*d.z); }
bool dentroD(vec3 q){ float b=abs(q.z); if(uDuomo<.5||q.x<.52||q.x>57.2||q.y<-1.35||q.y>17.6) return false;
 if(b<4.75&&q.y<15.24+.42*(5.1-b)&&(q.x<53.||length(q.xz-vec2(53.,0.))<4.4)) return true;
 if(b<9.56&&q.x<47.7&&q.y<8.98+.36*(10.-b)) return true;
 if(q.z>9.4&&q.y<7.4&&abs(q.x-9.5)<4.5&&(q.z<14.||length(q.xz-vec2(9.5,14.))<4.55)) return true;
 if(q.z>9.4&&q.z<11.2&&abs(q.x-23.5)<2.1&&q.y<5.8) return true;
 vec2 o=abs(q.xz-vec2(23.5,16.3)); return max(max(o.x,o.y),(o.x+o.y)*.7071)<5.62&&q.y<11.2; }
// facce rivolte all'esterno comprese nel volume: falde dei tetti, abside e battistero visti da fuori non prendono la luce interna
bool esternoD(vec3 q,vec3 g){ if(g.y>.25&&q.y>(q.z>9.4?6.4:8.4)) return true;
 if(abs(q.z)<4.9&&q.x>47.2&&q.y>8.&&g.x>.5&&q.x<53.) return true;
 vec2 r=q.xz-vec2(53.,0.); if(q.x>53.&&length(r)>3.5&&dot(g.xz,normalize(r))>.25) return true;
 if(q.x>48.&&q.x<=53.&&abs(q.z)>3.6&&g.z*sign(q.z)>.5) return true;
 r=q.xz-vec2(23.5,16.3); if(q.z>11.2&&length(r)>4.9&&length(r)<6.5&&dot(g.xz,normalize(r))>.5) return true;
 r=q.xz-vec2(9.5,14.); return q.z>14.&&length(r)>4.1&&length(r)<5.5&&dot(g.xz,normalize(r))>.5; }
vec3 cella(int i,vec2 u){ vec4 r=uVR[i]; return texture2D(uVetri,vec2(mix(r.x,r.z,u.x),mix(r.y,r.w,u.y))).rgb; }
// colore del sole attraverso la vetrata che il raggio incontra
vec3 vetrata(vec3 q){ vec3 L=uSoleF; float s=sign(L.z);
 if(L.x<-.05){ float t=(.45-q.x)/L.x; vec3 h=q+L*t; if(abs(h.z)<1.3&&h.y<4.7) return vec3(1.); vec2 r=(h.zy-vec2(0.,11.3))/2.; if(dot(r,r)<1.) return 2.6*cella(8,vec2(.5-.5*r.x,.5+.5*r.y)); }
 if(abs(q.z)<4.75){ vec3 h=q+L*((4.7*s-q.z)/L.z); if(h.y>11.5&&h.y<14.){ float i=floor((h.x-3.8)/5.+.5); vec2 u=vec2((h.x-3.8-5.*i)/.9+.5,(h.y-11.6)/2.25); if(abs(u.x-.5)<.62) return 2.6*cella(int(mod(i+(s>0.?3.:0.),8.)),clamp(u,.02,.98)); } }
 { vec3 h=q+L*((9.55*s-q.z)/L.z); float i=floor((h.x-3.3)/5.+.5); vec2 u=vec2((h.x-3.3-5.*i)/.8+.5,(h.y-4.6)/2.6); if(abs(u.x-.5)<.62&&u.y>-.1&&u.y<1.1) return 2.6*cella(int(mod(i+(s>0.?4.:0.),8.)),clamp(u,.02,.98)); }
 return vec3(.62,.50,.36); }
vec4 sonda(sampler3D t,vec3 q){ return texture(t,((q-uLo)/uLp+.5)/uLn); }
float irr(vec4 s,vec3 n){ return max(s.x*.12,s.x+2.*dot(s.yzw,n)); }
#ifdef CUBI
uniform samplerCube uCu0,uCu1,uCu2; uniform float uCuK;
// il riflesso parte dal punto vero della superficie e finisce sulle pareti: cosi' le cose riflesse stanno al loro posto
vec3 cubo(samplerCube t,vec3 q,vec3 r,vec3 c,vec3 lo,vec3 hi,float lod){ vec3 iv=1./(r+vec3(1e-5)), m=max((lo-q)*iv,(hi-q)*iv), p=q+r*max(min(m.x,min(m.y,m.z)),0.)-c; vec3 cc=textureLod(t,vec3(.671*p.x+.742*p.z,p.y,.742*p.x-.671*p.z),lod).rgb; uvec3 nb=floatBitsToUint(cc)&uvec3(0x7f800000u); return nb.x==0x7f800000u||nb.y==0x7f800000u||nb.z==0x7f800000u?vec3(.1):min(cc,vec3(5.)); }
vec3 riflesso(vec3 q,vec3 r,float ro){ float lod=6.8*ro*(1.7-.7*ro); if(q.z>10.6&&q.x>17.) return cubo(uCu2,q,r,vec3(23.5,3.8,16.3),vec3(18.1,0.,10.9),vec3(28.9,11.,21.7),lod);
 float w=smoothstep(26.,36.,q.x); vec3 a=vec3(0.); if(w<1.) a+=(1.-w)*cubo(uCu0,q,r,vec3(15.,4.,0.),vec3(.5,0.,-9.5),vec3(57.,15.4,9.5),lod); if(w>0.) a+=w*cubo(uCu1,q,r,vec3(43.5,4.6,0.),vec3(.5,min(q.y,1.35),-9.5),vec3(57.,15.4,9.5),lod); return a; }
#endif
`;
export const GLSL_LUCE=`
 { vec3 qF=inF(vW); if(dentroD(qF)){ vec3 nw=inverseTransformDirection(normal,viewMatrix); vec3 gN=normalize(vNW)*(dot(vNW,nw)<0.?-1.:1.); vec3 nF=vec3(.671*nw.x+.742*nw.z,nw.y,.742*nw.x-.671*nw.z), gF=vec3(.671*gN.x+.742*gN.z,gN.y,.742*gN.x-.671*gN.z); vec3 gV=dot(gN,cameraPosition-vW)<0.?-gF:gF; if(!esternoD(qF,gV)){ vec3 qs=qF+gF*.30;
  vec4 a=sonda(uLc,qs), b=mix(sonda(uLs,qs),sonda(uLt,qs),uKt), c=sonda(uLf,qs); float tr=1.+.05*sin(uT*7.+qF.x)+.03*sin(uT*17.3+qF.z*2.);
  vec3 E=uKc*(irr(a,nF)+.0016*(1.+.35*nF.y))+uKs*irr(b,nF)+uKf*irr(c,nF)*tr;
  reflectedLight.indirectDiffuse=diffuseColor.rgb*(1.-metalnessFactor)*E;
  vec3 vd=normalize(cameraPosition-vW), rf=reflect(-vd,nw); vec3 rF=vec3(.671*rf.x+.742*rf.z,rf.y,.742*rf.x-.671*rf.z); vec3 S=uKc*(irr(a,rF)+.0011)+uKs*irr(b,rF)+uKf*irr(c,rF)*tr;
  reflectedLight.indirectSpecular=S*mix(vec3(.04),diffuseColor.rgb,metalnessFactor)*(1.+.8*pow(1.-max(0.,dot(vd,nw)),4.))*(.55+.45*clamp(dot(reflectedLight.indirectSpecular,vec3(.33))/(uAmbL*.12),0.,2.5));
  #ifdef CUBI
  { float ro=material.roughness, nv=clamp(dot(vd,nw),0.,1.); vec3 F0=mix(vec3(.04),diffuseColor.rgb,metalnessFactor); vec4 rb=ro*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04); float a4=min(rb.x*rb.x,exp2(-9.28*nv))*rb.x+rb.y; vec2 ab=vec2(-1.04,1.04)*a4+rb.zw;
    vec3 L0=mix(S,riflesso(qs,rF,ro),(1.-smoothstep(.70,.95,ro))*(1.-.5*metalnessFactor)); L0*=1.+.7*metalnessFactor; float so=clamp(pow(nv+aoV,exp2(-16.*ro-1.))-1.+aoV,0.,1.); reflectedLight.indirectSpecular=mix(reflectedLight.indirectSpecular,L0*(F0*ab.x+ab.y)*so*smoothstep(-.15,.12,dot(rF,gV)),uCuK);
    // lampi: la direzione prevalente di fiamme e finestre, ricavata dalle sonde, accende un riflesso stretto
    vec3 vF=vec3(.671*vd.x+.742*vd.z,vd.y,.742*vd.x-.671*vd.z); float al=ro*ro+.10, a2=al*al;
    for(int i=0;i<2;i++){ vec3 g=i==0?c.yzw:a.yzw; float lg=length(g)+1e-5; vec3 l=g/lg, h=normalize(l+vF); float nl=max(dot(nF,l),0.), nh=max(dot(nF,h),0.), k=nh*nh*(a2-1.)+1., D=a2/(3.1416*k*k), V=.25/mix(max(nl*nv,.02),1.,al); vec3 Fr=F0+(1.-F0)*pow(1.-max(dot(h,vF),0.),5.);
     reflectedLight.indirectSpecular+=min(D*V,6.)*Fr*nl*lg*2.*(i==0?uKf*tr:uKc)*so*uCuK*mix(.55,1.6,metalnessFactor); } }
  #endif
  vec3 vt=vetrata(qF); reflectedLight.directDiffuse*=vt; reflectedLight.directSpecular*=vt; } } }
`;
const F=(a,y,b)=>new THREE.Vector3(O.x+.671*a+.742*b,O.y+y,O.z+.742*a-.671*b);
let soli=[], ultima=new THREE.Vector3(), D=null, comp=[], raggi, fiamme;
let lucePromessa=null; export const lucePronta=()=>uD.uDuomo.value>.5;
// le sonde pesano: si scaricano avvicinandosi alla cattedrale; fino ad allora le fiamme ci sono e il resto si vede con la luce di fuori
export const luceDuomo=()=>lucePromessa??=porta().catch(e=>{ console.warn('luce della cattedrale non arrivata',e.message); setTimeout(()=>lucePromessa=null,20000); });
async function porta(){ const [j,buf,at]=await Promise.all([fetch(vv('data/luce.json')).then(r=>r.json()),fetch(vv('data/luce.bin')).then(r=>r.arrayBuffer()),fetch(vv('data/atlante.json')).then(r=>r.json())]); const n=j.n, q=n[0]*n[1]*n[2]*4; const nc=j.soli.length+2; for(let k=0;k<nc;k++) comp.push(tex3(new Uint16Array(buf,k*q*2,q),n));
  uD.uLc.value=comp[0]; uD.uLf.value=comp[nc-1]; uD.uLs.value=uD.uLt.value=comp[1]; soli=j.soli.map(v=>new THREE.Vector3(...v).normalize()); uD.uLo.value.set(...j.o); uD.uLn.value.set(...n); uD.uLp.value=j.passo; for(let i=0;i<9;i++) uD.uVR.value[i].set(...at[i<8?'vetro'+i:'rosone'].slice(1)); const t=new THREE.TextureLoader().load('tex/vet_diff.jpg'); t.colorSpace=THREE.SRGBColorSpace; uD.uVetri.value=t; D=j; uD.uDuomo.value=1; }
export async function preparaDuomo(S,luci){
  // i raggi si rifanno a ogni passo del sole: due campioni mai disegnati tengono vivo il loro programma, che altrimenti si ricompilerebbe ogni volta
  for(const lato of [THREE.FrontSide,THREE.BackSide]){ const o=new THREE.Mesh(new THREE.BoxGeometry(1,1,1),raggio(new THREE.Matrix4(),lato,new THREE.Color())); o.visible=false; o.name='campione'; S.add(o); }
  // fiamme: sprite con alone
  const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(luci.flatMap(l=>l.slice(0,3)),3)); g.setAttribute('k',new THREE.Float32BufferAttribute(luci.map(l=>l[3]),1));
  fiamme=new THREE.Points(g,new THREE.ShaderMaterial({uniforms:{uT:uD.uT,uH:uD.uH},transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,vertexShader:`attribute float k; uniform float uT,uH; varying float vK; void main(){ vec4 p=modelViewMatrix*vec4(position,1.); vK=(.86+.14*sin(uT*9.+position.x*31.)*sin(uT*5.3+position.z*17.))*smoothstep(170.,60.,-p.z); gl_Position=projectionMatrix*p; gl_PointSize=clamp(uH*.62*projectionMatrix[1][1]*.5/-p.z,2.,420.); }`,fragmentShader:`varying float vK; void main(){ vec2 u=gl_PointCoord*2.-1.; float r=length(u); vec2 f=vec2(u.x*(1.+.6*max(0.,-u.y*6.)),u.y+.02); float c=exp(-dot(f*vec2(34.,13.),f*vec2(34.,13.))); float a=exp(-r*r*26.)*.10+exp(-r*r*6.)*.022*(1.-r); gl_FragColor=vec4((vec3(1.,.72,.34)*c*6.+vec3(1.,.50,.18)*max(0.,a)*1.6)*vK,1.); }`})); fiamme.frustumCulled=false; fiamme.userData.fiamme=true; S.add(fiamme); }
// raggi: prismi obliqui dalle finestre lungo la direzione del sole, spessore attraversato calcolato nel frammento
const FIN=[]; for(const s of [-1,1]) for(let i=0;i<9;i++){ FIN.push({c:[3.8+5*i,12.7,4.32*s],w:.9,h:2.2,n:[0,0,s],k:1,v:(i+(s>0?3:0))%8}); if(!(s>0&&[1,2,4].includes(i))) FIN.push({c:[3.3+5*i,5.9,9.12*s],w:.8,h:2.5,n:[0,0,s],k:.8,v:(i+(s>0?4:0))%8}); } FIN.push({c:[.98,11.3,0],w:3.3,h:3.3,n:[-1,0,0],k:.7,asse:1,v:8},{c:[.98,2.1,0],w:2.4,h:4.1,n:[-1,0,0],k:.6,asse:1});
// sceglie le due direzioni precalcolate vicine e il peso fra loro
function sfuma(dir){ const d=soli.map(s=>Math.acos(Math.min(1,s.dot(dir)))); let b=0,mi=1e9; for(let k=0;k+1<soli.length;k++){ const e=d[k]+d[k+1]-Math.acos(Math.min(1,soli[k].dot(soli[k+1]))); if(e<mi){ mi=e; b=k; } } const q=Math.min(b+1,soli.length-1); uD.uLs.value=comp[1+b]; uD.uLt.value=comp[1+q]; uD.uKt.value=q===b?0:d[b]/Math.max(1e-4,d[b]+d[q]); }
// i (indice d'ora) non serve piu': conta solo dir, il verso del sole nel mondo
// Il fascio porta i colori della sua vetrata (uV: riquadro nell'atlante; uV.z=0: porta aperta, luce bianca). Il prisma prosegue sotto il pavimento e lo si taglia qui: finendo prima, restava troncato a mezz'aria.
// Si disegnano le facce davanti, cosi' una colonna in mezzo al fascio non lo cancella; con l'occhio dentro il fascio si passa a quelle dietro, senza confronto di profondita' (animaDuomo)
const raggio=(M,side,colore,vetro=new THREE.Vector4())=>new THREE.ShaderMaterial({uniforms:{M:{value:M},uC:{value:colore},uT:uD.uT,uV:{value:vetro},uVetri:uD.uVetri},side,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,vertexShader:`varying vec3 w; void main(){ w=position; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }`,
     fragmentShader:`uniform mat4 M; uniform vec3 uC; uniform vec4 uV; uniform sampler2D uVetri; uniform float uT; varying vec3 w; float h(vec3 p){ p=fract(p*.3183+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); } float n3(vec3 x){ vec3 i=floor(x),f=fract(x); f=f*f*(3.-2.*f); return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z); }
      void main(){ vec3 rd=w-cameraPosition; float l=length(rd); rd/=l; vec3 o=(M*vec4(cameraPosition,1.)).xyz, d=mat3(M)*rd; vec3 a=(vec3(-.5,-.5,0.)-o)/d,b=(vec3(.5,.5,1.)-o)/d,mn=min(a,b),mx=max(a,b); float t0=max(0.,max(mn.x,max(mn.y,mn.z))),t1=min(mx.x,min(mx.y,mx.z)); if(rd.y<-1e-4) t1=min(t1,(27.32-cameraPosition.y)/rd.y); if(t1<=t0) discard; vec3 s=vec3(0.); const int K=7; float j=h(vec3(gl_FragCoord.xy,1.)); for(int i=0;i<K;i++){ float t=mix(t0,t1,(float(i)+j)/float(K)); vec3 q=o+d*t, W=cameraPosition+rd*t; float e=smoothstep(.5,.30,abs(q.x))*smoothstep(.5,.34,abs(q.y)); vec3 v=vec3(1.); if(uV.z!=0.){ v=textureLod(uVetri,uV.xy+uV.zw*clamp(q.xy+.5,.03,.97),4.5).rgb*vec3(.80,1.25,2.6); /* l'atlante e' dipinto caldo e il sole scalda ancora: senza bilanciare, blu e rossi diventano ambra */ float g=dot(v,vec3(.3,.5,.2)); v=max(vec3(0.),mix(vec3(g),v,2.0))*3.6+.08; }
        s+=v*e*(.45+1.1*n3(W*1.3+vec3(uT*.05,-uT*.03,0.)))*(1.-.55*q.z)*smoothstep(1.,.88,q.z); }
       gl_FragColor=vec4(uC*s/float(K)*(t1-t0),1.); }`});
export function soleDuomo(S,i,dir,col,amb){ if(!D) return; const L=new THREE.Vector3(.671*dir.x+.742*dir.z,dir.y,.742*dir.x-.671*dir.z).normalize(); uD.uSoleF.value.copy(L); sfuma(dir); const la=(amb.r+amb.g+amb.b)/3; uD.uAmbL.value=la; uD.uKc.value.copy(amb).lerp(new THREE.Color(la*1.12,la*1.0,la*.86),.6).multiplyScalar(26); uD.uKs.value.copy(col).multiply(new THREE.Color(1.05,.92,.76)).multiplyScalar(26); uD.uKf.value.setRGB(6.2,3.6,1.65);
  if(raggi&&ultima.distanceTo(L)<.004){ raggi.children.forEach(o=>o.material.uniforms.uC.value.copy(col).multiply(new THREE.Color(1,.88,.68)).multiplyScalar(o.userData.k)); return; } ultima.copy(L);
  if(raggi){ S.remove(raggi); raggi.traverse(o=>{o.geometry?.dispose(); o.material?.dispose();}); } raggi=new THREE.Group(); for(const f of FIN){ if(L.x*f.n[0]+L.z*f.n[2]<.06) continue; const d=L.clone().negate(); let t=(f.c[1]+f.h/2)/Math.max(.02,-d.y)*1.14; t=Math.min(t,30,f.asse?(47-f.c[0])/Math.max(.01,d.x):18.2/Math.max(.05,Math.abs(d.z))); if(!f.asse&&Math.abs(f.c[2])<5) t=Math.min(t,8.7/Math.max(.05,Math.abs(d.z))); const E1=f.asse?[0,0,1]:[1,0,0], P=(a,y,b)=>[f.c[0]+E1[0]*a*f.w+d.x*b*t,f.c[1]+y*f.h+d.y*b*t,f.c[2]+E1[2]*a*f.w+d.z*b*t];
    const g=new THREE.BoxGeometry(1,1,1), p=g.attributes.position, u=new Float32Array(p.count*3); for(let q=0;q<p.count;q++){ const a=p.getX(q),y=p.getY(q),b=p.getZ(q)+.5; u.set([a,y,b],q*3); p.setXYZ(q,...F(...P(a,y,b)).toArray()); } g.setAttribute('loc',new THREE.BufferAttribute(u,3)); g.computeBoundingSphere();
    const o=F(...P(0,0,0)), M=new THREE.Matrix4().makeBasis(F(...P(1,0,0)).sub(o),F(...P(0,1,0)).sub(o),F(...P(0,0,1)).sub(o)).setPosition(o); const det=M.determinant(); M.invert(); const r=f.v===undefined?null:uD.uVR.value[f.v], uv=r?new THREE.Vector4(f.asse?r.z:r.x,r.y,(r.z-r.x)*(f.asse?-1:1),r.w-r.y):undefined;
    raggi.add(Object.assign(new THREE.Mesh(g,raggio(M,det>0?THREE.FrontSide:THREE.BackSide,new THREE.Color().copy(col).multiply(new THREE.Color(1,.88,.68)).multiplyScalar(.018*f.k),uv)),{frustumCulled:true,userData:{k:.018*f.k,lato:det>0?0:1}})); } S.add(raggi); raggi.visible=false; }
export const raggiDi=()=>raggi;
const occhio=new THREE.Vector3();
export function animaDuomo(T,dentro,vicino,cam){ uD.uT.value=T; if(raggi){ raggi.visible=dentro>.02; if(raggi.visible) for(const o of raggi.children){ const m=o.material, q=occhio.copy(cam).applyMatrix4(m.uniforms.M.value), in_=Math.abs(q.x)<.85&&Math.abs(q.y)<.75&&q.z>-.06&&q.z<1.06; m.side=in_===(o.userData.lato===0)?THREE.BackSide:THREE.FrontSide; m.depthTest=!in_; } } if(fiamme) fiamme.visible=vicino; }
