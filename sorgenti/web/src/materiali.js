import { bagna } from './bagnato.mjs';
import * as THREE from 'three';
import { trama, tramaStrati, gemella } from './trame.js';
import { vF, uD, GLSL_TESTA, GLSL_LUCE } from './duomo.js';
import { leggera, piena, via, manda, conCaustiche } from './qualita.js'; import { vieU, GLSL_VIE, GLSL_SELCIATO, stratiSelciato } from './selciati.js'; import { CAPI } from './panni.js';
const L = new THREE.TextureLoader(); const est=n=>/_(diff|arm)$/.test(n)?'.webp':'.jpg';   // le normali restano in JPEG 4:4:4: WebP ne dimezzerebbe la definizione
// un solo pixel non numerico, sfumato dalle riprese dei riflessi, diventa una macchia bianca: si azzera all'uscita di ogni materiale
THREE.ShaderChunk.opaque_fragment+=`
 { uvec3 nb=floatBitsToUint(gl_FragColor.rgb)&uvec3(0x7f800000u); if(nb.x==0x7f800000u||nb.y==0x7f800000u||nb.z==0x7f800000u) gl_FragColor.rgb=vec3(0.); else { float lm=max(gl_FragColor.r,max(gl_FragColor.g,gl_FragColor.b)); gl_FragColor.rgb*=min(1.,12./max(lm,12.)); } }      // tetto: un lampo isolato, sfumato nelle riprese dei riflessi, sbiancava il coro
`;
export const uni = { uSoleDir:{value:new THREE.Vector3(0,1,0)}, uSoleCol:{value:new THREE.Color(1,.9,.8)}, uFoschia:{value:new THREE.Color(.6,.7,.8)}, uDens:{value:1.1e-4}, uTempo:{value:0}, uGrezzo:{value:0}, uSpR:{value:null}, uSpM:{value:new THREE.Matrix4()}, uSpK:{value:0}, uSera:{value:0}, uInf:{value:0}, uTrasp:{value:new THREE.Color(.05,.05,.05)}, uVetro:[], uSuoli:{value:null}, uSuoli2:{value:null}, uUsura:{value:null}, uQuota:{value:null}, uQuotaBox:{value:new THREE.Vector4(0,0,1,1)}, uFondale:{value:null}, uFondBox:{value:new THREE.Vector4()} };
export function tex(n, srgb, rep=true){ const t=trama(n); if(srgb) t.colorSpace=THREE.SRGBColorSpace; t.wrapS=t.wrapT=THREE.RepeatWrapping; t.anisotropy=8; return t; }
// prospettiva aerea: foschia piu' densa in basso, dorata verso il sole
THREE.ShaderChunk.fog_pars_vertex = `#ifdef USE_FOG\n varying vec3 vFogW;\n#endif`;
THREE.ShaderChunk.fog_vertex = `#ifdef USE_FOG\n vFogW = (inverse(viewMatrix)*mvPosition).xyz;\n#endif`;
THREE.ShaderChunk.fog_pars_fragment = `#ifdef USE_FOG
 varying vec3 vFogW; uniform vec3 fogColor; uniform float fogDensity;
 vec3 foschia(vec3 c, vec3 w){ vec3 d=w-cameraPosition; float l=length(d); d/=l; float hm=max(.0,.5*(w.y+cameraPosition.y)); float f=1.-exp(-pow(l*fogDensity*exp(-hm/900.),1.15));
  return mix(c,fogColor,f); }
#endif`;
THREE.ShaderChunk.fog_fragment = `#ifdef USE_FOG\n gl_FragColor.rgb = foschia(gl_FragColor.rgb, vFogW);\n#endif`;

// molte superfici hanno la normale rovesciata (materiali a due facce): lo scostamento delle ombre va sempre verso il sole, altrimenti la superficie si ombreggia da sola a righe
THREE.ShaderChunk.shadowmap_vertex = THREE.ShaderChunk.shadowmap_vertex.replace('shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * directionalLightShadows[ i ].shadowNormalBias, 0 );','shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * ( dot( shadowWorldNormal, vec3( directionalShadowMatrix[ i ][ 0 ][ 2 ], directionalShadowMatrix[ i ][ 1 ][ 2 ], directionalShadowMatrix[ i ][ 2 ][ 2 ] ) ) > 0. ? -1. : 1. ) * directionalLightShadows[ i ].shadowNormalBias, 0 );');
const RUMORE = `
float lungo(vec3 w,vec3 n){ float a=(floor(atan(n.z,n.x)/.7853982+.63)-.0)*.7853982-.0; return w.z*cos(a)-w.x*sin(a); }   // coordinata lungo il muro: la direzione segue la parete, cosi' i disegni non si stirano

float h21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float h2f(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }      // per la grana fine: h21 su numeri interi ripete un disegno a righe oblique
float vnf(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2f(i),h2f(i+vec2(1,0)),f.x),mix(h2f(i+vec2(0,1)),h2f(i+vec2(1,1)),f.x),f.y); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ return vn(p)*.5+vn(p*2.13+7.)*.27+vn(p*4.31+3.)*.15+vn(p*9.1)*.08; }
`;
const MAREA=`
// fasce di marea sulle opere in acqua, dal basso: alghe brune viscide, lattuga di mare, cirripedi e serpule, patina scura, salsedine
float marea(vec3 w,vec3 n,inout vec3 c){ if(w.y>1.7) return 0.; float l=lungo(w,n), n1=fbm(vec2(l,w.y)*vec2(.55,.9)+31.), n2=fbm(vec2(l,w.y)*vec2(3.1,2.6)+7.), n3=fbm(vec2(l,w.y)*11.+3.), y=w.y-.42*(n1-.5)-.16*(n2-.5), lu=dot(c,vec3(.3,.59,.11));
  float col=smoothstep(.42,.70,fbm(vec2(l*2.3,w.y*.22)+17.)); c=mix(c,c*vec3(1.16,1.15,1.10)+.018,smoothstep(1.45,1.0,y)*smoothstep(.45,.62,n2)*.55);                                   // salsedine
  c*=mix(vec3(1.),vec3(.40,.39,.33),smoothstep(1.55,.70,y+.40*(1.-col)));                                                                                                       // pietra annerita, a colature
  float cir=smoothstep(1.12,.80,y)*smoothstep(.16,.42,y), mc=smoothstep(.47,.62,n2*.65+n3*.35), gu=0., bo=0., px=length(fwidth(w))*30.;
  if(cir*mc>.01){ vec2 q=(vec2(l,w.y)+.05*(vec2(n2,n3)-.5))*29.; for(int a=0;a<2;a++){ vec2 iq=floor(q); for(int k=0;k<4;k++){ vec2 g=iq+vec2(float(k&1),float(k>>1))-.5+step(.5,fract(q))-.5; vec2 ce=g+vec2(h21(g+1.7),h21(g+5.3)); float ra=.18+.30*h21(g+9.1), d=length(q-ce)/ra; if(h21(g+3.)>.45){ gu=max(gu,smoothstep(1.,.7,d)*(.55+.45*h21(g+7.))); bo=max(bo,smoothstep(.38,.18,d)); } } q=mat2(.8,.6,-.6,.8)*q*1.9+13.; } }
  float vi_=smoothstep(1.4,.5,px); gu=mix(.42,gu,vi_)*mc; bo*=vi_; c=mix(c,vec3(.31,.295,.25)*(.75+.5*n3)*(1.-.7*bo),cir*gu*.8);      // cirripedi a chiazze, col cratere scuro
  float ver=smoothstep(.82,.36,y)*smoothstep(-.35,-.05,y)*smoothstep(.40,.58,n2*.6+n1*.4+.06*n3); c=mix(c,mix(vec3(.040,.085,.016),vec3(.095,.150,.030),n3)*(.7+1.2*lu),ver*.88);   // lattuga di mare
  float bru=smoothstep(.36,.02,y+.10*(n3-.5)); c=mix(c,mix(vec3(.022,.026,.010),vec3(.060,.050,.018),n2)*(.6+.8*n3),bru*.94); return max(smoothstep(.62,.05,y),bru); }
`;
function base(m, o={}){   // AO nel canale alfa del colore, sporco e variazione a grande scala
  m.vertexColors=true; m.side=THREE.DoubleSide; m.shadowSide=THREE.DoubleSide;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, {uSuoli:uni.uSuoli,uQuota:uni.uQuota,uQuotaBox:uni.uQuotaBox}, uD);
    s.vertexShader = s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vW; varying vec3 vNW; varying float vA; uniform sampler2D uQuota; uniform vec4 uQuotaBox;').replace('#include <project_vertex>',`#include <project_vertex>
      vec4 ww=vec4(transformed,1.); vec3 nn=objectNormal;
      #ifdef USE_INSTANCING
       ww=instanceMatrix*ww; nn=mat3(instanceMatrix)*nn;
      #endif
      vW=(modelMatrix*ww).xyz; vNW=normalize(mat3(modelMatrix)*nn); { vec2 uq=(vW.xz-uQuotaBox.xy+.5)/uQuotaBox.zw; vA=(uq.x>0.&&uq.x<1.&&uq.y>0.&&uq.y<1.)?vW.y-textureLod(uQuota,uq,0.).r:9.; }`);
    const ril=o.ril&&(!leggera||o.riUv);      // in qualita' leggera il rilievo resta solo ai panni
    let f = s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vW; varying vec3 vNW; varying float vA;\n'+(o.cubi?'#define CUBI\n':'')+RUMORE+(o.marea?MAREA:'')+(ril?`float riA(vec2 q,vec2 u){ vec2 w=mat2(.8,.6,-.6,.8)*q+3.7; return ${o.ril}; }\n`:'')+(o.fuori?'':GLSL_TESTA));
    if (m.map && o.tinta!==undefined) f=f.replace('#include <map_fragment>',`vec3 tx=texture2D(map,vMapUv).rgb; vec3 md=textureLod(map,vec2(.5),20.).rgb; float lm=dot(md,vec3(.3,.59,.11));
      vec3 tz=mix(vec3(dot(tx,vec3(.3,.59,.11))/lm), tx/lm, ${o.tinta.toFixed(2)}); ${o.macchie?'tz=mix(tz,vec3(dot(tz,vec3(.33)))*.35+vec3(.72,.70,.66),smoothstep(.36,.56,fbm(vec2(lungo(vW,vNW),vW.y)*.23+9.)));':''} diffuseColor.rgb*=mix(vec3(1.),tz,${(o.forza??1).toFixed(2)})*${(o.liv??.6).toFixed(3)};`);
    f=f.replace('#include <color_fragment>',`float aoV=vColor.a; vec3 cv=vColor.rgb*1.25; diffuseColor.rgb*=cv; diffuseColor.a=1.;
      vec2 mp=abs(vNW.y)>.7?vW.xz:vec2(lungo(vW,vNW),vW.y);
      float mac=fbm(mp*.16+3.), fin=fbm(mp*vec2(1.3,.35)+11.);
      diffuseColor.rgb*=mix(1.,.72+.56*mac,${(o.macro??.8).toFixed(2)});
      diffuseColor.rgb*=mix(1.,.74+.45*fin,${(o.colature??.5).toFixed(2)});
      diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(.62,.58,.50),${(o.sporco??.6).toFixed(2)}*smoothstep(.55,.1,aoV));
      ${o.vecchio?`{ // muri vissuti: umidita' e muffa al piede, schizzi di fango, colature sotto cornici e finestre, fumo
        float vv=1.-smoothstep(.35,.7,abs(vNW.y)); vec2 mu=vec2(lungo(vW,vNW),vW.y); float casa_=vn(floor(vW.xz/9.)+.5), n1=fbm(mu*vec2(.55,.8)+20.), n2=fbm(mu*vec2(2.6,.22)+5.), n3=fbm(mu*2.4+40.);
        float um=vv*smoothstep(.4+3.6*n1*n1+1.2*casa_,.0,vA-.25*n3); diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(.50,.50,.42),um*.85);
        float muf=vv*smoothstep(.50,.72,n3+.35*n1)*smoothstep(3.2,.0,vA); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.060,.072,.034),muf*.45);
        float fan=vv*smoothstep(.75,.0,vA+.5*n3-.2); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.16,.125,.085),fan*.55);
        float col=vv*smoothstep(.50,.74,n2)*smoothstep(.25,.65,vn(mu*vec2(.31,.13)+casa_*30.)); diffuseColor.rgb*=mix(vec3(1.),vec3(.52,.50,.46),col*${o.vecchio.toFixed(2)});
        float sale=vv*smoothstep(.60,.75,fbm(mu*vec2(.9,1.6)+70.))*smoothstep(4.,1.2,vA)*smoothstep(.6,1.4,vA); diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*1.22+.02,sale*.6);
        diffuseColor.rgb*=mix(vec3(.86,.84,.80),vec3(1.07,1.05,1.0),casa_); }`:''}
      ${o.sporco===0||o.fuori?'':`{ vec3 qV=inF(vW); if(dentroD(qV)){ // interno vissuto: zoccolo unto, fumo di candele e lampade, colature d'umido, crepe sottili
        float hV=qV.y, pV=1.-smoothstep(.35,.7,abs(vNW.y)); vec2 mv=vec2(qV.x*.83+qV.z*.97,qV.y); float s1=fbm(mv*.55+50.), s2=fbm(mv*2.7+8.), s3=vn(mv*vec2(2.6,.17)+3.), s4=fbm(mv*.21+77.);
        diffuseColor.rgb*=mix(vec3(1.),vec3(.52,.46,.38),pV*smoothstep(.55+1.5*s1,.0,hV-.25*s2)*.75);
        diffuseColor.rgb*=mix(vec3(1.),vec3(.70,.63,.53),smoothstep(.34,.66,s1*.6+s2*.4)*.80);
        diffuseColor.rgb*=mix(vec3(1.),vec3(.50,.45,.39),pV*smoothstep(.56,.80,s3)*smoothstep(.35,.65,s4)*smoothstep(.6,3.,hV)*.55);
        diffuseColor.rgb*=mix(vec3(1.),vec3(.66,.60,.52),smoothstep(4.5,14.,hV+5.*(s4-.5))*.55);
        ${o.crepe?`float zc=smoothstep(.52,.66,fbm(mp*.33+13.))*smoothstep(.45,.62,vn(mp*1.7+5.)), cr1=abs(fbm(mp*.62+vec2(1.9,.7)*vn(mp*1.1)+3.)-.5), cr2=abs(fbm(mp*2.3+31.)-.5), px=fwidth(mp.x)+fwidth(mp.y), vc=1.-smoothstep(.01,.05,px); diffuseColor.rgb*=1.-vc*zc*(.48*smoothstep(.0032,.0006,cr1)+.35*smoothstep(.006,.001,cr2));
        float per=smoothstep(.700,.722,fbm(mp*1.35+61.)+.10*vn(mp*17.))*smoothstep(7.,.6,hV)*pV*step(9.38,abs(qV.z))*step(abs(qV.z),10.2); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.40,.35,.27)*(.75+.5*s2),per*.85);`:''} } }`}
      ${o.colore||''}
      ${o.marea?'float mrW=marea(vW,vNW,diffuseColor.rgb);':''}`);
    if(m.roughnessMap&&o.tinta!==undefined&&!o.lastre&&o.fis!==0){ // cavita' misurata (canale R) e ruvidita' vera: fughe opache, spigoli e pietre consunti piu' lisci, umido lucido al piede
      f=f.replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
      vec3 arm=texture2D(roughnessMap,vRoughnessMapUv).rgb, armM=textureLod(roughnessMap,vec2(.5),20.).rgb; float caV=clamp(1.+(arm.r-armM.r)*1.25,.35,1.18), luV=clamp(dot(tx,vec3(.3,.59,.11))/lm-1.,-.8,.8);
      { float pxR=1.-smoothstep(.02,.12,fwidth(mp.x)+fwidth(mp.y)), usu=fbm(mp*.9+23.), ver=1.-smoothstep(.35,.7,abs(vNW.y)); roughnessFactor+=(arm.g-armM.g)*1.6*pxR+.34*(1.-caV)*pxR-.12*luV*pxR-.22*smoothstep(.45,.72,usu)*smoothstep(.92,1.05,caV);
        roughnessFactor-=ver*.20*smoothstep(1.4,.0,vA+usu*.8-.3); roughnessFactor=clamp(roughnessFactor,.30,1.); }`);
      f=f.replace('#include <aomap_fragment>',`reflectedLight.indirectDiffuse*=caV; reflectedLight.indirectSpecular*=caV*caV; reflectedLight.directDiffuse*=mix(1.,caV,.35);\n#include <aomap_fragment>`); }
    if(o.metal) f=f.replace('#include <metalnessmap_fragment>','#include <metalnessmap_fragment>\n'+o.metal);
    if(o.ruvido) f=f.replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\n'+o.ruvido);
    if(o.marea) f=f.replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.34,mrW*.8);');
    if(o.lastre) f=f.replace('vec3 tx=texture2D(map,vMapUv).rgb;',o.lastre+' vec3 tx=textureGrad(map,uvL,dLx,dLy).rgb;').replace('#include <roughnessmap_fragment>','float roughnessFactor=roughness*textureGrad(roughnessMap,uvL,dLx,dLy).g;');
    f=f.replace('#include <aomap_fragment>',`float aoI=.10+.90*(aoV*aoV*.45+aoV*.55); reflectedLight.indirectDiffuse*=aoI; reflectedLight.indirectSpecular*=clamp(aoV*1.2-.1,0.,1.);`+(o.fuori?'':GLSL_LUCE));
    // rilievo proprio del materiale: altezza in metri, differenze fra pixel vicini, stessa formula del bump mapping
    if(ril) f=f.replace('#include <aomap_fragment>','#include <aomap_fragment>').replace('#include <emissivemap_fragment>',`{ vec2 u_=${o.riUv?'vTe':'vec2(0.)'}, qx=dFdx(mp), qy=dFdy(mp), ux=dFdx(u_), uy=dFdy(u_); float pq=length(qx)+length(qy), viR=1.-smoothstep(${(o.riF??[.012,.09])[0]},${(o.riF??[.012,.09])[1]},pq); if(viR>.01){ float h0=riA(mp,u_), hx=(riA(mp+qx,u_+ux)-h0)*viR, hy=(riA(mp+qy,u_+uy)-h0)*viR; vec3 dpx=dFdx(-vViewPosition), dpy=dFdy(-vViewPosition), r1=cross(dpy,normal), r2=cross(normal,dpx); float dt=dot(dpx,r1); vec3 gr=sign(dt)*(hx*r1+hy*r2)*${(o.riK??1.6).toFixed(2)}; float gl=length(gr), li=abs(dt)*1.3; if(gl>li) gr*=li/gl; normal=normalize(abs(dt)*normal-gr); } }
      #include <emissivemap_fragment>`);
    if(o.norma) f=f.replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\n'+o.norma);
    s.fragmentShader=f;
  };
  m.customProgramCacheKey=()=>JSON.stringify(o)+m.type; return m;
}
const cache={};
const T=(n,k)=>cache[n+k]??=tex(n+'_'+k,k==='diff');
// per gli interni: le tre immagini di una superficie, ripetute ogni tanti metri
export function superficie(m,n,mis){ for(const [k,slot] of [['diff','map'],['nor','normalMap'],['arm','roughnessMap']]) (m[slot]=gemella(T(n,k))).repeat.set(1/mis,1/mis); return m; }      // stessa immagine sulla scheda video, cambia solo la ripetizione
export const dipinta=n=>atlante(n+'_diff',true);
// le tavole di queste immagini corrono in orizzontale, le maglie delle barche hanno la lunghezza lungo V: un quarto di giro
const giraFibra=(m,l,h)=>{ for(const s of ['map','normalMap','roughnessMap']){ m[s].rotation=Math.PI/2; m[s].repeat.set(1/l,1/h); } return m; };
function pbr(n,mis,o={}){ const m=new THREE.MeshStandardMaterial({color:o.col??0xffffff,roughness:o.r??1,metalness:0});
  for(const [k,slot] of [['diff','map'],['nor','normalMap'],['arm','roughnessMap']]) (m[slot]=gemella(T(n,k))).repeat.set(1/mis,1/(o.alt??mis));
  m.normalScale.setScalar(o.n??1); return base(m,o); }
const liscio=(col,r,o={})=>base(new THREE.MeshStandardMaterial({color:col,roughness:r,metalness:o.met??0,emissive:o.em??0,emissiveIntensity:o.ei??1}),{macro:.3,colature:.2,...o});

function conUv(m,uu={},dich=''){ const ob=m.onBeforeCompile, kb=m.customProgramCacheKey; m.onBeforeCompile=s=>{ ob(s); Object.assign(s.uniforms,uu); s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec2 vTe;').replace('#include <begin_vertex>','#include <begin_vertex>\nvTe=uv;'); s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec2 vTe;'+dich); }; m.customProgramCacheKey=()=>'uv'+kb(); return m; }
// capi dipinti (panni.js): quale capo e dove, dalle coordinate della stoffa
const DICAPI=`uniform sampler2D uPanni; uniform vec4 uCapi[9]; vec2 capo(vec2 t){ int i=int(clamp(floor(t.x/10.),0.,8.)); vec4 c=uCapi[i]; return vec2(c.x+(t.x-10.*float(i))*c.z,c.y-t.y*c.w); }`;
export const ombraCapi=()=>{ const m=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,side:THREE.DoubleSide}), u={uPanni:{value:atlante('panni_diff',true)},uCapi:{value:CAPI.map(c=>new THREE.Vector4(...c))}}; m.onBeforeCompile=s=>{ Object.assign(s.uniforms,u); s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec2 vTe;').replace('#include <begin_vertex>','#include <begin_vertex>\nvTe=vec2(uv.x,mod(uv.y,10.));').replace('#include <project_vertex>','#include <project_vertex>\ngl_Position.z+=.0018;'); s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec2 vTe;'+DICAPI).replace('#include <map_fragment>','if(texture2D(uPanni,capo(vTe)).a<.5) discard;'); }; return m; };
const conCapi=m=>{ const ob=m.onBeforeCompile, kb=m.customProgramCacheKey; m.onBeforeCompile=s=>{ ob(s); s.uniforms.uPanni={value:atlante('panni_diff',true)}; s.uniforms.uCapi={value:CAPI.map(c=>new THREE.Vector4(...c))}; s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\n'+DICAPI); }; m.customProgramCacheKey=()=>'capi'+kb(); return m; };
export const ombraTelo=()=>{ const m=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,side:THREE.DoubleSide}); m.onBeforeCompile=s=>{ s.vertexShader=s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\ngl_Position.z+=.0018;'); }; return m; };      // i panni fanno ombra ma non su se stessi
const conInf=m=>{ const ob=m.onBeforeCompile, kb=m.customProgramCacheKey; m.onBeforeCompile=s=>{ ob(s); s.uniforms.uInf=uni.uInf; s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform float uInf;'); }; m.customProgramCacheKey=()=>'inf'+kb(); return m; };
// stoffe al vento: la maglia e' piana, uv = metri dall'asta (o lungo la corda) e metri in altezza; spostamento e normali si calcolano qui
function vento(m,telo){ const ob=m.onBeforeCompile, kb=m.customProgramCacheKey; m.onBeforeCompile=s=>{ ob(s); s.uniforms.uTe=uni.uTempo; s.uniforms.uSL=uni.uSoleDir; s.uniforms.uSC=uni.uSoleCol;
  const OND=telo?`float ond(vec2 q,float f){ float b=max(q.y,0.), raf=.45+.55*sin(uTe*.55+f*.7)*sin(uTe*.23+f), s=min(b*1.5,1.); return s*(.030*sin(q.x*13.+f)+.018*sin(q.x*23.+f*2.+b*1.5))+b*.10*raf*(1.+.35*sin(uTe*1.9+f))+s*.035*(.5+raf)*sin(q.x*4.2+b*3.4-uTe*3.6+f)+s*.012*sin(q.x*9.-b*5.+uTe*5.3+f); }`
   :`float ond(vec2 q,float f){ float a=max(q.x,0.), w=a/(a+.9), raf=.75+.25*sin(uTe*.6+f)*sin(uTe*.37+f*1.7); return w*raf*(.24*sin(a*2.5-uTe*4.6+q.y*.55+f)+.10*sin(a*4.9-uTe*7.1-q.y*1.1+f*2.3)+.035*sin(a*10.3-uTe*10.7+q.y*2.3+f))+.10*a*sin(uTe*.8+f)*w; }`;
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nuniform float uTe; varying vec2 vTe;\n'+OND)
   .replace('#include <beginnormal_vertex>',`#include <beginnormal_vertex>
    vec3 nV=normalize(objectNormal), bV=vec3(0.,${telo?'-1.':'1.'},0.), tV=normalize(cross(bV,nV)); vec2 qV=vec2(uv.x,mod(uv.y,10.)); vTe=qV; mat4 mV=modelMatrix; vec3 perno=vec3(0.), giro=vec3(0.);
    #ifdef USE_INSTANCING
     mV=modelMatrix*instanceMatrix;
    #endif
    ${telo?'':`
    #ifdef USE_INSTANCING
     { vec3 wV=inverse(mat3(mV))*vec3(.84,0.,.54); wV=normalize(wV-bV*dot(wV,bV)); perno=tV; giro=wV; tV=wV; nV=normalize(cross(tV,bV)); objectNormal=nV; } // le bandiere delle barche girano attorno all'asta: il vento e' lo stesso per tutte
    #endif`}
    float fV=floor(uv.y/10.)*2.4+mV[3].x*.31+mV[3].z*.17, dV=ond(qV,fV), dA=(ond(qV+vec2(.02,0.),fV)-dV)/.02, dB=(ond(qV+vec2(0.,.02),fV)-dV)/.02;
    objectNormal=normalize(nV-tV*dA-bV*dB);`)
   .replace('#include <begin_vertex>',`#include <begin_vertex>
    transformed+=(giro-perno)*qV.x/length(mat3(mV)*nV); transformed+=nV*dV/length(mat3(mV)*nV); ${telo?'':`transformed-=(tV*(dA*dA)*.18*min(qV.x,3.)+vec3(0.,1.,0.)*(.028*qV.x*qV.x*(1.+.5*sin(uTe*.6+fV))))/length(mat3(mV)*nV);`}`);
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec2 vTe; uniform vec3 uSL,uSC;')
   .replace('float aoI=.10',`{ vec2 tr=vTe*420.; float lon=smoothstep(.25,.02,length(fwidth(tr))*.12); diffuseColor.rgb*=1.; reflectedLight.directDiffuse*=1.-lon*.16*(.5+.5*sin(tr.x)*sin(tr.y)); ${telo?'':`vec3 lV=normalize((viewMatrix*vec4(uSL,0.)).xyz); reflectedLight.directDiffuse+=diffuseColor.rgb*uSC*max(-dot(normal,lV),0.)*(.13+.075*pow(max(0.,dot(-normalize(vViewPosition),lV)),4.));`} }
   float aoI=.10`); }; m.customProgramCacheKey=()=>'vento'+telo+kb(); return m; }

// teloni di banchi e botteghe: canapa cucita a strisce, controluce, lembi che si muovono. uv in metri; le centinaia di uv.y dicono quanto il punto e' libero (generatore/teloni.py)
function tenda(){ const m=liscio(0xffffff,.92,{fuori:1,macro:.25,colature:.12,sporco:.35,
   colore:`float viF=1.-smoothstep(.0006,.0035,length(fwidth(vTe))); diffuseColor.rgb*=texture2D(uTela,vTe/1.44).rgb/.60*mix(vec3(1.),texture2D(uFilo,vTe/.06).rgb*2.,viF*.8);`,
   norma:`{ vec3 mN=texture2D(uTelaN,vTe/1.44).xyz*2.-1.; vec3 fN=texture2D(uFiloN,vTe/.06).xyz*2.-1.; mN.xy=mN.xy*1.3+fN.xy*viF*.6; vec3 q0=dFdx(-vViewPosition), q1=dFdy(-vViewPosition), a1=cross(q1,normal), a0=cross(normal,q0); vec2 s0=dFdx(vTe), s1=dFdy(vTe);
     vec3 tT=a1*s0.x+a0*s1.x, tB=a1*s0.y+a0*s1.y; float dt=max(dot(tT,tT),dot(tB,tB)), sc=dt==0.?0.:inversesqrt(dt); normal=normalize(tT*(mN.x*sc)+tB*(mN.y*sc)+normal*max(mN.z,.2)); }`}), ob=m.onBeforeCompile, kb=m.customProgramCacheKey;
  const u={uTela:{value:tex('tela_diff',true)},uTelaN:{value:tex('tela_nor')},uFilo:{value:tex('filo_diff')},uFiloN:{value:tex('filo_nor')},uTe:uni.uTempo,uSL:uni.uSoleDir,uSC:uni.uSoleCol};
  m.onBeforeCompile=s=>{ ob(s); Object.assign(s.uniforms,u); s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>
uniform float uTe; varying vec2 vTe;
float ondT(vec3 p){ float a=p.x*.31+p.z*.17, raf=.55+.45*sin(uTe*.47+a)*sin(uTe*.21+a*1.7); return raf*(.55*sin(p.x*3.7+p.z*3.1+p.y*5.-uTe*3.7)+.28*sin(p.x*7.9-p.z*6.7+p.y*9.-uTe*6.1)+.10*sin(p.x*15.+p.z*17.-uTe*10.3)+.45); }`)
   .replace('#include <beginnormal_vertex>',`#include <beginnormal_vertex>
    float kT=floor(uv.y/100.)/10.; vTe=vec2(uv.x,mod(uv.y,100.)); mat3 mT=mat3(modelMatrix); float scT=dot(mT[0],mT[0]); vec3 pT=(modelMatrix*vec4(position,1.)).xyz, dirT=vec3(.62,.38,-.48); float amT=.105*kT*kT, d0=ondT(pT);
    if(kT>0.){ vec3 gT=vec3(ondT(pT+vec3(.03,0.,0.)),ondT(pT+vec3(0.,.03,0.)),ondT(pT+vec3(0.,0.,.03)))-d0; vec3 nT=normalize(mT*objectNormal); nT=normalize(nT-dot(nT,dirT)*gT*(amT/.03)); objectNormal=normalize(nT*mT); }`)
   .replace('#include <begin_vertex>','#include <begin_vertex>\ntransformed+=(dirT*mT)*(amT*d0/scT);');
   s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec2 vTe; uniform sampler2D uTela,uTelaN,uFilo,uFiloN; uniform vec3 uSL,uSC;')
   .replace('float aoI=.10',`{ vec3 lV=normalize((viewMatrix*vec4(uSL,0.)).xyz); reflectedLight.directDiffuse+=diffuseColor.rgb*uSC*max(-dot(normal,lV),0.)*.10; }
   float aoI=.10`); }; m.customProgramCacheKey=()=>'tenda'+kb(); return m; }

// merce dei banchi: sedici superfici in una texture a strati (colore; normali in xy e ruvidita' in z). uv = 8*cella+4+riquadri (generatore/banchi.py); le tinte dei vertici sono scritte a meta'
function merce(){ const m=liscio(0xffffff,.8,{macro:.12,colature:0,sporco:.12,
   colore:`vec2 cM=floor(vTe/8.), gx=dFdx(vTe), gy=dFdy(vTe); float sM=cM.x+4.*cM.y; vec2 tM=vTe-8.*cM; vec3 cTm=textureGrad(uMeD,vec3(tM.x,-tM.y,sM),gx*vec2(1.,-1.),gy*vec2(1.,-1.)).rgb, nTm=textureGrad(uMeN,vec3(tM.x,-tM.y,sM),gx*vec2(1.,-1.),gy*vec2(1.,-1.)).xyz; diffuseColor.rgb*=cTm*2.;`,
   ruvido:'roughnessFactor=clamp(nTm.z,.16,1.);',
   norma:`{ vec2 mN=(nTm.xy*2.-1.)*1.25; vec3 q0=dFdx(-vViewPosition), q1=dFdy(-vViewPosition), a1=cross(q1,normal), a0=cross(normal,q0); vec3 tT=a1*gx.x+a0*gy.x, tB=a1*gx.y+a0*gy.y; float dt=max(dot(tT,tT),dot(tB,tB)), sc=dt==0.?0.:inversesqrt(dt); normal=normalize(tT*(mN.x*sc)+tB*(mN.y*sc)+normal); }`});
  return conUv(m,{uMeD:{value:strati_('banchi_diff',true,16)},uMeN:{value:strati_('banchi_nor',false,16)}},'precision highp sampler2DArray; uniform sampler2DArray uMeD,uMeN;'); }

// acqua ferma di pozzi, vasche e abbeveratoi: una superficie sola, ma lo sguardo rifratto scende fino al fondo e alle pareti calcolate sotto (generatore/maglia.py, acqua). Il cielo si specchia, le increspature sono minute
function pozza(){ const m=new THREE.MeshStandardMaterial({color:0xffffff,roughness:.035,metalness:0,vertexColors:true,side:THREE.DoubleSide}), t=L.load('data/onde.png'); t.wrapS=t.wrapT=THREE.RepeatWrapping;
  m.onBeforeCompile=s=>{ s.uniforms.uTe=uni.uTempo; s.uniforms.tO={value:t}; s.uniforms.tP={value:T('stone','diff')}; s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec2 vTe;').replace('#include <begin_vertex>','#include <begin_vertex>\nvTe=uv-100.;');
   s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec2 vTe; uniform float uTe; uniform sampler2D tO,tP;')
   .replace('#include <color_fragment>',`vec2 onP; { vec3 q0=dFdx(-vViewPosition), q1=dFdy(-vViewPosition), Nq=normalize(cross(q0,q1)); if(Nq.z<0.) Nq=-Nq; vec2 s0=dFdx(vTe), s1=dFdy(vTe); vec3 r1=cross(q1,Nq), r0=cross(Nq,q0); float de=dot(q0,r1); vec3 tA=(r1*s0.x+r0*s1.x)/de, tB=(r1*s0.y+r0*s1.y)/de;
     vec4 kP=vColor.a>0.?vec4(vColor.rgb,1.):vec4(0.); float ha=max(kP.r*2.,.05), hb=kP.g*2., H=max(kP.b*4.,.05); bool to=hb<.03; if(to) hb=ha;
     onP=(texture2D(tO,vTe*.55+vec2(uTe*.013,uTe*.009)).xy+texture2D(tO,vTe.yx*.83-vec2(uTe*.011,-uTe*.007)).xy-1.);
     vec3 vD=normalize(-vViewPosition); vec3 d=vec3(dot(vD,normalize(tA)),dot(vD,normalize(tB)),-abs(dot(vD,Nq))); d.xy+=onP*.10; vec3 r=vec3(d.xy/1.33,0.); r.z=-sqrt(max(.05,1.-dot(r.xy,r.xy)));   // sotto il pelo dell'acqua il raggio si raddrizza
     float tf=H/-r.z, tw; vec2 uvP; float parete=0.; if(to){ float A=dot(r.xy,r.xy)+1e-6, B=dot(vTe,r.xy), C=dot(vTe,vTe)-ha*ha; tw=(-B+sqrt(max(0.,B*B-A*C)))/A; } else { vec2 l=(sign(r.xy)*vec2(ha,hb)-vTe)/(abs(r.xy)+1e-5)*sign(r.xy); tw=min(max(l.x,0.),max(l.y,0.)); }
     float tt=min(tf,tw); vec3 P=vec3(vTe,0.)+r*tt; if(tw<tf){ parete=1.; uvP=to?vec2(atan(P.y,P.x)*ha,P.z):vec2(abs(abs(P.x)-ha)<.004?P.y:P.x,P.z); } else uvP=P.xy;
     vec3 pie=textureGrad(tP,uvP/1.7,dFdx(vTe)/1.7,dFdy(vTe)/1.7).rgb; pie=mix(vec3(dot(pie,vec3(.33))),pie,.55)*vec3(.84,.88,.76); float bordo=to?length(vTe)/ha:max(abs(vTe.x)/ha,abs(vTe.y)/hb);
     float luce=(parete>.5?exp(P.z*(to?.85:1.5)):exp(-H*(to?.85:1.)))*mix(1.,.62,smoothstep(.75,1.,bordo)); vec3 alga=mix(vec3(1.),vec3(.58,.66,.44),smoothstep(-.02,-.10,P.z)*(parete)*.7); vec3 torb=vec3(.030,.046,.032); float fo=1.-exp(-tt*(to?.55:1.5));
     diffuseColor.rgb=mix(pie*alga*luce,torb,fo); }`)
   .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\n{ vec3 u0=normalize((viewMatrix*vec4(1.,0.,0.,0.)).xyz), u1=normalize((viewMatrix*vec4(0.,0.,1.,0.)).xyz); normal=normalize(normal+u0*onP.x*.045+u1*onP.y*.045); }'); }; m.customProgramCacheKey=()=>'pozza'; return m; }

// atlanti dipinti (uv esplicite): colore, oro come metallo, rilievi con normali
const _str={}; function strati(n,srgb){ return _str[n]??=strati_(n,srgb); }       // la stessa immagine serve a piu' terreni: una copia sola
function strati_(n,srgb,k=4){       // striscia verticale di 4 riquadri -> texture a strati (un solo sampler)
  const t=new THREE.DataArrayTexture(new Uint8Array(4*k),1,1,k); t.wrapS=t.wrapT=THREE.RepeatWrapping; t.minFilter=THREE.LinearMipmapLinearFilter; t.magFilter=THREE.LinearFilter; t.generateMipmaps=true; t.anisotropy=8; if(srgb) t.colorSpace=THREE.SRGBColorSpace; t.needsUpdate=true;
  return tramaStrati(t,via(n)+n+est(n),k); }
const _atl={}; function atlante(n,srgb){ return _atl[n]??=(()=>{ const t=trama(n); if(srgb) t.colorSpace=THREE.SRGBColorSpace; t.anisotropy=8; return t; })(); }
function dipinto(n,oro,ril){ const m=new THREE.MeshStandardMaterial({map:atlante(n+'_diff',true),roughness:ril?.62:.9,metalness:0});
  if(oro){ const a=atlante(n+'_arm'); m.metalnessMap=a; m.roughnessMap=a; m.metalness=.85; m.roughness=1; }
  if(ril) m.normalMap=atlante('ril_nor'); const parete=!ril&&n!=='foto'; return base(m,{cubi:1,macro:.25,colature:.12,sporco:.3,crepe:ril?0:1,...(parete?{colore:'float frH=0.;',metal:`{ float g=smoothstep(.22,.6,metalnessFactor), px=fwidth(mp.x)+fwidth(mp.y), v1=1.-smoothstep(.004,.03,px), v2=1.-smoothstep(.02,.12,px); vec2 w=mp+.25*vec2(vn(mp*.7),vn(mp*.7+9.));
      float on=fbm(w*vec2(1.5,2.2)+17.), fr=vn(w*vec2(7.,19.)+on*4.), gr=vn(mp*170.), gio=abs(vn(w*vec2(.42,.55)+63.)-.5), po=fbm(mp*2.3+5.); frH=v2*(.0100*on+.0011*fr)+v1*.00030*gr-v2*.0009*smoothstep(.012,.0,gio);
      roughnessFactor=mix(mix(.62,.92,smoothstep(.30,.68,po))-.06*fr*v2,.22+.14*gr*v1+.12*po,g); metalnessFactor=mix(metalnessFactor*.5,.95,g); frH+=g*(.0012+.0005*vn(mp*43.))*v1; diffuseColor.rgb*=1.-.16*v2*smoothstep(.010,.0,gio)*(1.-g); }`,norma:`{ vec3 dpx=dFdx(-vViewPosition), dpy=dFdy(-vViewPosition); float hx=dFdx(frH), hy=dFdy(frH); vec3 r1=cross(dpy,normal), r2=cross(normal,dpx); float dt=dot(dpx,r1); normal=normalize(abs(dt)*normal-sign(dt)*(hx*r1+hy*r2)); }`}:{})}); }
// vetro colorato: la luce lo attraversa. dentro=visto dall'interno (cielo e sole dietro), fuori=vetro scuro che riflette, con il chiarore dell'interno
const TRASPARE=dentro=>`{ vec3 nv=normalize(vNW), dv=normalize(vW-cameraPosition); nv*=dot(nv,dv)>0.?1.:-1.; float so=max(dot(nv,uSL),0.), al=smoothstep(-.03,.12,uSL.y), gio=mix(.05,1.,smoothstep(-.14,.10,uSL.y)), co=pow(max(dot(dv,uSL),0.),20.); vec2 pz=vec2(lungo(vW,vNW),vW.y); float on=.80+.36*vn(pz*vec2(17.,13.))+.10*vn(pz*61.); vec3 gl=totalEmissiveRadiance, sc=uSC/max(max(uSC.r,uSC.g),max(uSC.b,.001));
   ${dentro?`gl=pow(max(gl,0.),vec3(1.12))*1.15; totalEmissiveRadiance=gl*on*(vec3(.62)*gio+sc*al*(.95*so+3.*co));`:`float l=dot(gl,vec3(.33)); vec3 cl=mix(vec3(l),gl,1.35); totalEmissiveRadiance=max(cl,0.)*on*(vec3(1.)+sc*al*9.*co)*uTrasp;`} }`;
function traspare(m,dentro){ const ob=m.onBeforeCompile, kb=m.customProgramCacheKey; m.onBeforeCompile=s=>{ ob(s); s.uniforms.uSL=uni.uSoleDir; s.uniforms.uSC=uni.uSoleCol; s.uniforms.uTrasp=uni.uTrasp; s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform vec3 uSL,uSC; uniform vec3 uTrasp;').replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\n'+TRASPARE(dentro)).replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\n{ vec2 pz=vec2(lungo(vW,vNW),vW.y), c=vec2(pz.x+pz.y,pz.x-pz.y)/.17, id=floor(c); float a=floor(atan(vNW.z,vNW.x)/.7853982+.63)*.7853982; vec3 T=(viewMatrix*vec4(-sin(a),0.,cos(a),0.)).xyz, U=(viewMatrix*vec4(0.,1.,0.,0.)).xyz; vec2 g=(vec2(h21(id),h21(id+7.))-.5)*.16+(vec2(vn(pz*23.),vn(pz*23.+9.))-.5)*.10; normal=normalize(normal+T*g.x+U*g.y); }'); }; m.customProgramCacheKey=()=>'tr'+dentro+kb(); return m; }
function vetri(){ const m=new THREE.MeshStandardMaterial({color:0x0c1014,roughness:.25,emissive:0xffffff,emissiveMap:atlante('vet_diff',true)}); uni.uVetro.push(m); return traspare(base(m,{macro:0,colature:0,sporco:0}),true); }
export function materiali(){
  const M={};
  M.tetto=pbr('roof',3.4,{alt:3.053,colore:`{ vec2 q=vW.xz; float l1=fbm(q*.55+8.), l2=fbm(q*3.1+3.), ca=vn(floor(q/8.)+.5); float t=vn(q*1.7+4.); diffuseColor.rgb*=.70+.62*t*t+.25*ca; diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(1.35,1.12,.88),smoothstep(.45,.8,ca)*.55);
    float li=smoothstep(.50,.62,l1*.6+l2*.45); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.20,.175,.075),li*.42); float mu_=smoothstep(.56,.68,fbm(q*.31+30.)*.65+l2*.38); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.055,.068,.026),mu_*.62); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.33,.33,.30),smoothstep(.66,.74,l2)*.35); }`,liv:0.105,tinta:.35,n:1.2,macro:1,sporco:.3});
  // intonaco caduto: bordo spesso e frastagliato, arriccio grezzo, sotto la muratura vera (texture con rilievo) e l'ombra del labbro
  const SCAG=`uniform sampler2D uMu,uMuN,uQuota; uniform vec4 uQuotaBox; uniform vec3 uSLm; vec2 scG=vec2(0.); float scH=0.; vec2 scT=vec2(0.);
   float sca(vec2 m){ return fbm(m*.42+3.)+.22*(fbm(m*2.1)-.5)+.075*(vn(m*7.3)-.5)+.036*(vn(m*19.)-.5)+.016*(vn(m*47.)-.5); }`;
  const CADUTO=`{ vec2 mu=vec2(lungo(vW,vNW),vW.y); float vv=step(abs(vNW.y),.5), us=texelFetch(uQuota,ivec2(clamp(vW.xz-vNW.xz*.9-uQuotaBox.xy,vec2(0.),uQuotaBox.zw-1.)),0).g, ba=.16*smoothstep(3.5,.0,vA)*(.35+1.3*us)+(us-.5)*.30, q=sca(mu)+ba, di=length(vW-cameraPosition), px=max(.0035,.0009*di*.35);
     float gi=vv*smoothstep(.650-px,.650+px,q), ar=vv*smoothstep(.628-px,.628+px,q)*(1.-gi);
     if(q>.56&&vv>.5){ vec2 w1=mu/2.7; vec3 st=texture2D(uMu,w1).rgb; float ls=dot(st,vec3(.3,.59,.11)); st=mix(vec3(ls),st,.75)*vec3(.98,.90,.78)*.62; float pol=fbm(mu*1.3+31.); st*=.62+.75*pol; st=mix(st,vec3(.34,.30,.24)*(.7+.5*vn(mu*31.)),smoothstep(.56,.70,vn(mu*2.7+8.))*.45);
       vec3 arr=diffuseColor.rgb*vec3(.66,.60,.52)*(.66+.55*vn(mu*37.)*vn(mu*17.)+.25*vn(mu*83.)); vec3 c=mix(diffuseColor.rgb,arr,ar); c=mix(c,st,gi);
       if(di<90.){ float vi=1.-smoothstep(45.,90.,di); const float E=.012; vec2 g=vec2(sca(mu+vec2(E,0.)),sca(mu+vec2(0.,E)))+ba-q; float bo=(smoothstep(.612,.628,q)-smoothstep(.634,.640,q))+(smoothstep(.640,.650,q)-smoothstep(.658,.668,q)); scG=-g/max(length(g),.0012)*clamp(bo,0.,1.)*.85*vi;
         float a=floor(atan(vNW.z,vNW.x)/.7853982+.63)*.7853982; vec2 sd=vec2(-sin(a)*uSLm.x+cos(a)*uSLm.z,uSLm.y); vec3 nf=normalize(vNW); float ne=max(abs(dot(nf,uSLm)),.25); vec2 o=sd/ne*.030; o*=min(1.,.075/max(length(o),.001)); float qs=sca(mu+o)+ba; float om=gi*(1.-smoothstep(.640,.652,qs)); om=max(om,.55*ar*(1.-smoothstep(.618,.630,qs))); c*=1.-.55*om*vi; c*=1.-.35*gi*(1.-smoothstep(.650,.674,q))*vi;
         scT=(texture2D(uMuN,w1).xy*2.-1.)*gi*1.5*vi; }
       scH=max(gi,ar*.8); c=mix(c,c*vec3(1.10,1.08,1.04)+.01,vv*smoothstep(.600,.626,q)*(1.-ar)*(1.-gi)*.8); diffuseColor.rgb=c; }
     vec2 cw=mu+.10*vec2(vn(mu*5.),vn(mu*5.+9.))+.03*vec2(vn(mu*23.),vn(mu*21.+4.)); float fe=abs(vn(cw*vec2(.55,.38)+50.)-.5), cr=vv*smoothstep(.0045,.0008,fe)*smoothstep(.48,.62,vn(mu*.6+70.))*(1.-gi)*(1.-smoothstep(25.,60.,di)); diffuseColor.rgb*=1.-.55*cr*smoothstep(.15,.6,us); }`;      // us: quanto e' trascurata la casa (usura.png, nel secondo canale delle quote per non occupare un'altra texture), .5 = come prima
  const N_CAD=`{ float a=floor(atan(vNW.z,vNW.x)/.7853982+.63)*.7853982; vec3 T=(viewMatrix*vec4(-sin(a),0.,cos(a),0.)).xyz, U=(viewMatrix*vec4(0.,1.,0.,0.)).xyz; normal=normalize(mix(normal,nonPerturbedNormal,step(.99,scH))+T*(scG.x+scT.x)+U*(scG.y+scT.y)); }`;
  const scrostato=m=>{ const ob=m.onBeforeCompile, kb=m.customProgramCacheKey; m.onBeforeCompile=s=>{ ob(s); s.uniforms.uMu={value:T('rubble','diff')}; s.uniforms.uMuN={value:T('rubble','nor')}; s.uniforms.uSLm=uni.uSoleDir; s.uniforms.uQuota=uni.uUsura; s.fragmentShader=s.fragmentShader.replace('void main() {',SCAG+'\nvoid main() {'); }; m.customProgramCacheKey=()=>'sc'+kb(); return m; };
  M.intonaco=scrostato(pbr('plaster',4.2,{ril:'.020*fbm(w*.85)+.0070*fbm(w*3.7+9.)+.0008*vnf(w*57.)+.0005*vnf(w.yx*91.)',riF:['.03','.22'],colore:CADUTO,norma:N_CAD,vecchio:.75,liv:0.62,tinta:.12,forza:.85,n:.7,macro:.7,colature:.8})); M.intonaco2=scrostato(pbr('plaster2',4.6,{ril:'.020*fbm(w*.85)+.0070*fbm(w*3.7+9.)+.0008*vnf(w*57.)+.0005*vnf(w.yx*91.)',riF:['.03','.22'],colore:CADUTO,norma:N_CAD,vecchio:.8,macchie:1,liv:0.58,tinta:.38,forza:.9,n:1,colature:.7}));
  M.pietra=pbr('stone',2.6,{marea:1,vecchio:.55,liv:0.25,tinta:.45,n:1.1}); M.muratura=pbr('rubble',3.0,{marea:1,vecchio:.7,liv:0.27,tinta:.5,n:1.2}); M.mattone=pbr('brick',2.2,{vecchio:.6,liv:0.23,tinta:.55,n:1});
  // marmo pieno: nuvole e vene calcolate nello spazio, continue su fusti e intagli; nessuna lastra o fuga della foto
  const MAR={cubi:1,macro:.22,colature:.18,sporco:.7,colore:`float maR=.45, maH=0.; { vec3 q=vW; float nero=1.-smoothstep(.16,.34,dot(cv,vec3(.33)));
    vec2 a=vec2(q.x+.62*q.z,q.y*.92+.48*q.z-.21*q.x), b=vec2(q.z-.55*q.x,q.y*.88+.41*q.x+.33*q.z); vec2 to=vec2(fbm(a*.9+3.),fbm(b*.9+11.))-.5; float px=length(fwidth(q));
    float nu=.5*(fbm(a*.75+to*1.4+7.)+fbm(b*.62-to*1.2+19.)), v1=abs(fbm(a*1.15+to*1.9+31.)-.5), v2=abs(fbm(b*2.4+to*2.3+47.)-.5), gr=mix(.5,vn(a*190.)*.5+vn(b*170.)*.5,1.-smoothstep(.002,.010,px));
    float ve=smoothstep(.022,.0,v1)*smoothstep(.38,.60,fbm(b*.5+61.))+.45*smoothstep(.022,.0,v2)*smoothstep(.44,.64,fbm(a*.8+71.));
    vec3 c=diffuseColor.rgb*.66; vec3 chiaro=c*mix(vec3(.80,.80,.80),vec3(1.10,1.07,1.00),smoothstep(.32,.66,nu)); chiaro=mix(chiaro,c*vec3(.47,.49,.52),clamp(ve,0.,1.)*.40); chiaro*=.93+.14*gr;
    vec3 scuro=c*(.75+.7*nu)*(.9+.2*gr); scuro=mix(scuro,vec3(.30,.30,.28),clamp(ve,0.,1.)*.45); c=mix(chiaro,scuro,nero);
    float pa=smoothstep(.46,.70,fbm(a*2.1+81.)); c=mix(c,c*vec3(.90,.80,.62),pa*.42*(1.-nero)); float fo=smoothstep(.80,.93,vn(a*38.)*.6+vn(b*41.)*.4)*(1.-smoothstep(.004,.016,px)); c*=1.-.45*fo;
    diffuseColor.rgb=c; maR=.36+.22*pa+.16*(1.-gr)+.25*fo; maH=.0022*vn(a*9.)+.0011*vn(b*23.)-.0016*fo; }`,ruvido:'{ vec3 qR=inF(vW); if(dentroD(qR)) maR-=.15; } roughnessFactor=clamp(maR,.17,.85);',
    norma:`{ vec3 dpx=dFdx(-vViewPosition), dpy=dFdy(-vViewPosition); float hx=dFdx(maH), hy=dFdy(maH); vec3 r1=cross(dpy,normal), r2=cross(normal,dpx); float dt=dot(dpx,r1); normal=normalize(abs(dt)*normal-sign(dt)*(hx*r1+hy*r2)); }`};
  M.marmo=liscio(0xffffff,.45,MAR); M.scolpito=liscio(0xffffff,.45,{...MAR,colore:MAR.colore+'\n { float zS=texture2D(normalMap,vNormalMapUv).b*2.-1.; diffuseColor.rgb*=mix(.58,1.03,smoothstep(.45,.97,zS)); }'}); M.scolpito.normalMap=atlante('scu_nor');
  // insegne dipinte e i loro pezzi (blender/insegne.py)
  { const m=new THREE.MeshStandardMaterial({map:atlante('insegne_diff',true),normalMap:atlante('insegne_nor'),roughness:.58}); m.normalScale.setScalar(.9); M.insegna=base(m,{macro:.25,colature:.35,sporco:.2,fuori:1}); M.scritti=base(new THREE.MeshStandardMaterial({map:atlante('i_scritti_diff',true),roughness:.95}),{macro:.2,colature:.2,sporco:.2,fuori:1}); }
  M.lana=pbr('i_lana',.42,{liv:.62,tinta:.2,forza:.7,fis:0,fuori:1}); M.cuoio=pbr('i_cuoio',.7,{liv:.30,tinta:.6,forza:.8,fis:0,fuori:1}); M.vimini=pbr('i_vimini',.26,{liv:.36,tinta:.6,forza:.8,fis:0,fuori:1}); M.ottone=liscio(0x9a7430,.36,{met:1,fuori:1}); M.foglia=liscio(0x33421a,.68,{fuori:1});
  M.legno=pbr('wood',2.0,{marea:1,liv:.2,tinta:.35,forza:.9,n:1}); M.porta=pbr('wood',1.6,{liv:.13,tinta:.4,n:1.2}); M.trave=giraFibra(pbr('trave',1.3,{liv:.27,tinta:.22,forza:1,n:1,macro:.5,colature:.35}),1.3,1.3); M.coperta=giraFibra(pbr('coperta',2.1,{liv:.36,tinta:.4,forza:.9,n:.9,macro:.35}),2.1,2.1); M.scafo=giraFibra(pbr('scafo',4.2,{liv:.30,tinta:.55,forza:1,n:1,macro:.4,colore:`{ // fasciame: corsi di tavole, legno ingrigito, colature, salsedine, pece e alghe alla linea d'acqua
    vec2 q=vMapUv*vec2(4.2,-2.1); float cq=-vMapUv.y*8., y=vW.y, fuo=step(y,3.2)*step(abs(vNW.y),.8), fi=floor(cq), as_=h21(vec2(fi*.37+3.,floor(q.x/3.1+h21(vec2(fi,2.))*5.)*.71+1.)); diffuseColor.rgb*=.90+.18*as_;
    float n1=fbm(q*vec2(.7,1.6)+9.), n2=fbm(q*vec2(3.,.35)+21.); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(dot(diffuseColor.rgb,vec3(.33)))*vec3(1.22,1.18,1.10),smoothstep(.30,.74,n1)*.45); diffuseColor.rgb*=1.-.35*fuo*smoothstep(.44,.76,n2);
    diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.36,.35,.31),fuo*smoothstep(1.7,.8,y)*smoothstep(.46,.66,fbm(q*vec2(1.4,3.)+40.))*.5);
    diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.026,.022,.019),fuo*smoothstep(.95,.60,y+.5*n1)*.88); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.032,.050,.018),fuo*smoothstep(.42,.15,y+.35*n2)*.75); }`,ruvido:'roughnessFactor*=mix(1.,.45,smoothstep(.55,.1,vW.y));'}),4.2,2.1);
  // muratura a fasce: conci di lunghezza diversa in corsi da 31 cm, giunti di malta, spigoli sbrecciati, colature; tutto in metri veri
  const CONCI=`float stN=step(abs(vNW.y),.8); vec2 sm=vec2(lungo(vW,vNW),vW.y), stG=vec2(0.); float stR=.62; { float est=smoothstep(.50,.60,aoV);
    float yy=sm.y+.012*(vn(sm*vec2(.8,.5)+3.)-.5)+.005*(vn(sm*7.)-.5), cr=(yy/1.24+.02)*4., cj=floor(cr), fy=cr-cj, la=.62+.42*h21(vec2(cj,3.)), xx=sm.x/la+17.*h21(vec2(cj,9.)); xx+=.12*sin(6.2832*xx+cj*2.3); float cx=floor(xx), fx=xx-cx; vec2 id=vec2(cx,cj);
    float t1=h21(id+.37), t2=h21(id*1.7+5.1), px=fwidth(sm.y)+fwidth(sm.x), vic=1.-smoothstep(.006,.035,px), nero=step(mod(cj,4.),1.5);
    float dx=min(fx,1.-fx)*la, dy=min(fy,1.-fy)*.31, rug=vn(sm*31.), sb=smoothstep(.55,.95,vn(id*3.1+sm*5.))*.030; float dd=min(dx,dy)-sb*smoothstep(.05,.0,abs(dx-dy))-.004*rug; float gi=stN*smoothstep(.0085,.0025,dd)*vic;
    vec3 b=diffuseColor.rgb; float mac2=fbm(sm*.55+t1*9.), gr=vn(sm*63.);
    vec3 bi=b*mix(.70,1.04,t1); bi*=mix(vec3(1.),vec3(1.03,.93,.76),smoothstep(.35,.95,t2)*.75); bi=mix(bi,b*vec3(.66,.66,.62),step(.93,t2)*.8); bi*=.90+.16*gr*vic; bi=mix(bi,bi*vec3(.80,.72,.55),smoothstep(.55,.75,mac2)*.6*est);
    vec3 ne=vec3(.036,.041,.040)*(.65+1.35*t1)*(.75+.5*fin); ne=mix(ne,vec3(.085,.095,.078),smoothstep(.72,.95,t2)*.7); ne=mix(ne,vec3(.15,.15,.14),smoothstep(.60,.80,fbm(sm*1.9+40.))*.45*est); ne*=.82+.36*gr*vic;
    vec3 c=mix(b,mix(bi,ne,nero),stN); if(stN<.5) c=b;
    vec3 malta=mix(vec3(.30,.28,.24),vec3(.13,.125,.11),nero); c=mix(c,malta*(.7+.5*rug),gi*.85); c*=1.-.30*stN*vic*smoothstep(.030,.006,dd)*(1.-gi);
    float fo=smoothstep(.62,.80,vn(sm*83.+t1*40.)*.6+vn(sm*37.+5.)*.4)*smoothstep(.40,.65,fbm(sm*2.7+t1*20.))*stN*vic; c*=1.-.38*fo;      // vaiolature
    float co=smoothstep(.47,.72,fbm(vec2(sm.x*2.3,sm.y*.17)+5.))*smoothstep(.30,.62,vn(vec2(sm.x*.33,sm.y*.12)+30.)); c*=mix(vec3(1.),mix(vec3(.50,.47,.40),vec3(.80,.80,.74),nero),co*stN*est*.80);
    float um=est*stN*smoothstep(2.6,.0,vA+1.6*(vn(sm*vec2(.7,1.))-.5)); c=mix(c,c*vec3(.58,.57,.45),um*.75); c=mix(c,vec3(.050,.062,.028),um*smoothstep(.55,.72,fbm(sm*2.3+60.))*.55);
    diffuseColor.rgb=c; float bx=smoothstep(.022,.004,dx)*(fx<.5?-1.:1.), by=smoothstep(.022,.004,dy)*(fy<.5?-1.:1.);
    vec2 e=vec2(.02,0.); float r0=vn(sm*21.); stG=(vec2(bx,by)*.55+vec2(t1-.5,h21(id+8.)-.5)*.10+vec2(r0-vn((sm+e.xy)*21.),r0-vn((sm+e.yx)*21.))*.42+vec2(0.,.0))*vic*stN*(1.-.6*gi); stR=mix(.55+.25*t2,.95,max(gi,co*.7)); stR=mix(1.,stR,stN); }`;
  const N_CONCI=`{ float a=(floor(atan(vNW.z,vNW.x)/.7853982+.63))*.7853982; vec3 T=(viewMatrix*vec4(-sin(a),0.,cos(a),0.)).xyz, U=(viewMatrix*vec4(0.,1.,0.,0.)).xyz; normal=normalize(normal+T*stG.x+U*stG.y); }`;
  M.strisce=pbr('marble',2.4,{cubi:1,liv:.6,tinta:.12,forza:.55,n:.6,macro:.35,colature:.45,colore:CONCI,norma:N_CONCI,ruvido:'roughnessFactor=max(roughnessFactor*.8,stR);'});
  M.marmov=pbr('marble',2.4,{liv:.56,tinta:.15,forza:.7,n:.9,macro:.55,colature:.8,vecchio:.35,colore:`{ vec2 q=mp; float a=fbm(q*1.6+12.), g=vn(q*47.); diffuseColor.rgb*=mix(vec3(1.),vec3(.96,.86,.68),smoothstep(.42,.70,a)*.8); diffuseColor.rgb*=.86+.24*g; float su=smoothstep(.25,.9,vNW.y); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.16,.155,.12)*(.6+.8*a),su*smoothstep(.40,.62,fbm(vW.xz*2.1+3.))*.65); }`,ruvido:'roughnessFactor=max(.62,roughnessFactor*.9);'});
  // scacchiera: la foto del marmo contiene gia' lastre e fughe, quindi ogni mattonella usa l'interno di UNA lastra, orientato con la griglia
  M.scacchi=pbr('marble',2.4,{cubi:1,liv:.5,tinta:.1,forza:.6,macro:.25,colature:0,
   lastre:`vec2 qS=vec2(.671*(vW.x+14.5)+.742*(vW.z+14.5),.742*(vW.x+14.5)-.671*(vW.z+14.5))/.62+vec2(0.,.5), iS=floor(qS), fS=fract(qS); vec2 dSx=dFdx(qS), dSy=dFdy(qS); float cS=floor(h21(iS+5.)*11.99), gS=floor(h21(iS+31.)*3.99), rS=floor(cS/3.), kS=cS-3.*rS;
     vec2 oS=rS<.5?vec2(60.+295.*kS,10.):rS<1.5?vec2(kS<.5?120.:kS<1.5?438.:660.,212.):rS<2.5?vec2(60.+265.*kS,426.):vec2(90.+220.*kS,680.);
     mat2 mS=gS<.5?mat2(1.,0.,0.,1.):gS<1.5?mat2(0.,1.,-1.,0.):gS<2.5?mat2(-1.,0.,0.,-1.):mat2(0.,-1.,1.,0.); vec2 uvL=vec2(oS.x,900.-oS.y-162.)/900.+(mS*(fS-.5)+.5)*.18, dLx=mS*dSx*.18, dLy=mS*dSy*.18;
     vec2 wS=abs(fS-.5); float fuga=smoothstep(.488,.496,max(wS.x,wS.y))*clamp(1.-12.*max(length(dSx),length(dSy)),0.,1.);`,
   colore:`float calp=0.; { float lonS=smoothstep(.40,1.1,max(length(dSx),length(dSy))), b=mix(mod(iS.x+iS.y,2.),.5,lonS), v=dot(tx,vec3(.3,.59,.11))/lm; diffuseColor.rgb=mix(diffuseColor.rgb*vec3(.98,.95,.9),vec3(.075,.08,.08)*(.5+.5*v*v),b); { float an=6.283*h21(iS+8.); vec2 qv=mat2(cos(an),sin(an),-sin(an),cos(an))*(fS-.5)+h21(iS)*40.; float vv=fbm(vec2(qv.x*3.2+.9*fbm(qv*5.),qv.y*.8)); diffuseColor.rgb+=b*(.055*smoothstep(.016,.0,abs(vv-.5))+.018*smoothstep(.05,.0,abs(vv-.42)))*smoothstep(.35,.8,vn(qv*2.6+9.)); } diffuseColor.rgb*=1.-.5*fuga; { // calpestio, fughe annerite, spigoli scheggiati, lastre incrinate o sostituite
      vec3 qP=inF(vW); float inn=dentroD(qP)?1.:0., vz=1.-smoothstep(.004,.03,length(dSx)+length(dSy)), t1=h21(iS+41.), bd=.5-max(wS.x,wS.y), n1=fbm(vW.xz*.42+5.), n2=fbm(vW.xz*3.1+19.); diffuseColor.rgb*=mix(vec3(1.),mix(vec3(.74,.70,.63),vec3(1.05,1.03,.98),t1),.8);
      calp=(.35+.65*exp(-qP.z*qP.z/5.))*smoothstep(.30,.62,n1*.65+n2*.35)*(1.-.7*lonS); diffuseColor.rgb=mix(diffuseColor.rgb,mix(diffuseColor.rgb*vec3(.66,.60,.52),vec3(.15,.135,.115),b*.55),calp*mix(.35,.62,inn)); diffuseColor.rgb*=1.-.40*smoothstep(.055,.0,bd)*n2;
      float sch=smoothstep(.0,.004,(.020+.075*smoothstep(.62,.90,vn(vW.xz*7.3+3.)))*vn(vW.xz*31.)-bd)*step(.30,h21(iS+61.))*vz; diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.13,.12,.10),sch*.7);
      float an=6.283*h21(iS+71.); vec2 k=mat2(cos(an),sin(an),-sin(an),cos(an))*(fS-.5); float cr=smoothstep(.0085,.002,abs(k.x+.10*(fbm(k*5.+iS)-.5)*2.))*step(.84,h21(iS+81.))*vz; diffuseColor.rgb*=1.-.65*cr; calp=max(calp*.8,max(sch,cr)); } }`,
   ruvido:`roughnessFactor*=.6; if(vW.y<26.3) roughnessFactor=mix(.10+.10*h21(iS)+.16*fbm(vW.xz*.9),.75,fuga); roughnessFactor=mix(roughnessFactor,.62,calp*.75);`,
   norma:`if(vW.y<26.3){ vec3 pt=vec3(h21(iS+3.)-.5,0.,h21(iS+19.)-.5)*.022; normal=normalize(normal+(viewMatrix*vec4(pt,0.)).xyz); }`}); M.scacchi.normalMap=null;
  { const m=M.scacchi, ob=m.onBeforeCompile, kb=m.customProgramCacheKey; m.onBeforeCompile=s=>{ ob(s); s.uniforms.uSpR=uni.uSpR; s.uniforms.uSpM=uni.uSpM; s.uniforms.uSpK=uni.uSpK;      // il sagrato riflette davvero cio' che gli sta intorno (sagrato.js)
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform sampler2D uSpR; uniform mat4 uSpM; uniform float uSpK;').replace('#include <opaque_fragment>',`if(uSpK>0.&&vW.y<26.3){ float ne=mod(iS.x+iS.y,2.), ro=mix(material.roughness,min(material.roughness,.30),ne); vec3 V=normalize(cameraPosition-vW); vec3 nwS=normalize((vec4(normal,0.)*viewMatrix).xyz);
       vec4 pS=uSpM*vec4(vW+vec3(nwS.x,0.,nwS.z)*.7,1.); vec2 uS=pS.xy/pS.w; float cS1=max(V.y,.02), F=.05+.035*ne+(max(1.-ro,.05)-.05)*pow(1.-cS1,5.); float lS=clamp(ro*7.5,1.1,5.); vec2 pxS=exp2(lS)*.45/vec2(textureSize(uSpR,0));
       vec3 rS1=(textureLod(uSpR,uS,lS).rgb*2.+textureLod(uSpR,uS+pxS*vec2(1.,.6),lS).rgb+textureLod(uSpR,uS+pxS*vec2(-.6,1.),lS).rgb+textureLod(uSpR,uS+pxS*vec2(-1.,-.6),lS).rgb+textureLod(uSpR,uS+pxS*vec2(.6,-1.),lS).rgb)/6.;
       rS1=clamp(rS1,vec3(0.),vec3(60.)); rS1/=1.+max(0.,max(rS1.r,max(rS1.g,rS1.b))-2.)*.35; vec3 altro=reflectedLight.indirectSpecular; outgoingLight+=uSpK*(rS1*F*mix(1.,2.,ne)*(1.-.5*calp*(1.-.6*ne))*(1.-fuga)-altro); }
      { float mS=max(outgoingLight.r,max(outgoingLight.g,outgoingLight.b)); outgoingLight=mS<30.?outgoingLight:vec3(30.); }      // il sole nel marmo lucido supera cio' che il fotogramma sa scrivere: senza un tetto diventava una macchia nera
      #include <opaque_fragment>`); }; m.customProgramCacheKey=()=>'specchio'+kb(); }
  M.selciato=pbr('cobble',2.2,{liv:0.22,tinta:.5,n:1.2}); M.erba=pbr('grass',3,{liv:0.2,tinta:.7}); M.tela=liscio(0xb8a27a,.95,{});
  M.stanza=conUv(liscio(0xffffff,1,{macro:0,colature:0,sporco:0,ruvido:'roughnessFactor=mix(1.,.07,veG);',norma:`{ float a=floor(atan(vNW.z,vNW.x)/.7853982+.63)*.7853982; vec3 T=(viewMatrix*vec4(-sin(a),0.,cos(a),0.)).xyz, U=(viewMatrix*vec4(0.,1.,0.,0.)).xyz; normal=normalize(normal+(T*veT.x+U*veT.y)*veG); }`,colore:`float veG=0.; vec2 veT=vec2(0.); { // interior mapping: il raggio di vista prosegue in una stanza virtuale dietro la finestra
    float id=floor(vTe.x/2.+.001); vec2 q=vec2(vTe.x-id*2.,vTe.y); float w=max(cv.r*4.,.3), h=max(cv.g*4.,.4);
    vec3 N=normalize(vNW), T=normalize(cross(vec3(0.,1.,0.),N)), D=normalize(vW-cameraPosition); vec3 d=vec3(dot(D,T),D.y,max(-dot(D,N),.02)), p=vec3((q.x-.5)*w,(q.y-.5)*h,0.);
    vec2 sm=vec2(id,floor(dot(vW,T)/2.7+.37)+floor(vW.y/2.9)*17.); sm=vec2(id*1.37+floor(w*50.),floor(h*50.)); float r1=h21(sm+1.7), r2=h21(sm+9.1), r3=h21(sm+23.3), r4=h21(sm+41.9), r5=h21(sm+57.);
    // vetro antico nelle case agiate: losanghe o rulli soffiati legati a piombo; ogni pezzo e' inclinato e ondulato a modo suo, e devia lo sguardo
    float urbF=step(.045,min(abs(cv.b-.4),abs(cv.b-1.))), conT=max(step(abs(cv.b-.5),.045),step(abs(cv.b-.9),.045)), ricc=step(.7,cv.b), vet=ricc*mix(step(.12,r5),conT,urbF), lucV=1.-smoothstep(.006,.05,fwidth(q.x)*w), pio=0., rul=step(.55,r4), scu=1.; vec2 qm=vec2((q.x-.5)*w,(q.y-.5)*h), tl=vec2(0.);
    if(vet>.5){ vec2 on=vec2(vn(qm*17.+sm)-.5,vn(qm*15.+sm+9.)-.5)+.45*vec2(vn(qm*49.)-.5,vn(qm*43.+5.)-.5);
      if(rul>.5){ const float R=.058; vec2 g=vec2(2.*R,R*3.4641), a1=mod(qm,g)-g*.5, a2=mod(qm+g*.5,g)-g*.5; vec2 e=dot(a1,a1)<dot(a2,a2)?a1:a2; vec2 id2=floor((qm-e)*40.+.5); float ra=length(e)/R; pio=smoothstep(.86,.93,ra); tl=(vec2(h21(id2),h21(id2+5.))-.5)*.16+e/R*(.24*sin(ra*9.)+.10)*lucV+on*.10; scu=(.80+.20*smoothstep(.0,.30,ra))*(.86+.2*h21(id2+3.)); }
      else { vec2 c=vec2(qm.x/.105+qm.y/.15,qm.x/.105-qm.y/.15), f=abs(fract(c)-.5), id2=floor(c); pio=smoothstep(.448,.468,max(f.x,f.y)); tl=(vec2(h21(id2),h21(id2+5.))-.5)*.20+on*.16; scu=.80+.28*h21(id2+3.); }
      pio=mix(rul>.5?.22:.12,pio,lucV); d=normalize(vec3(d.xy+tl*.75*lucV,d.z)); veG=1.-pio; veT=tl*.55; }
    float W=2.7+1.9*r1, Z=2.3+2.2*r2, sx=(r3-.5)*(W-w-.5), y0=-h*.5-.85, y1=h*.5+.35+.4*r4; vec3 iv=1./(abs(d)+1e-4)*sign(d+1e-6);
    float tx=((d.x>0.?sx+W*.5:sx-W*.5)-p.x)*iv.x, ty=((d.y>0.?y1:y0)-p.y)*iv.y, tz=Z*iv.z, t=min(tx,min(ty,tz)); vec3 s=p+d*t, a, n;
    float vic=1.-smoothstep(.004,.03,fwidth(q.x)*w), ric=step(.7,cv.b); vec2 ub=fract(q); vec2 gx=dFdx(q)*vec2(w/W,h/(y1-y0)), gy=dFdy(q)*vec2(w/W,h/(y1-y0));
    if(t==tz){ n=vec3(0.,0.,-1.); vec2 c=vec2((s.x-sx)/W+.5,(s.y-y0)/(y1-y0)); if(r3>.5) c.x=1.-c.x; float qi=min(floor(r5*3.),2.); vec2 k=vec2(1./3.,.5)*.985; a=textureGrad(uStanze,(vec2(qi,ric)+.0075+c*.985)*vec2(1./3.,.5),gx*k,gy*k).rgb*1.15; }      // parete di fondo dipinta: riga bassa case povere, alta case ricche
    else if(t==tx){ n=vec3(-sign(d.x),0.,0.); vec2 c=vec2(s.z,s.y-y0); a=mix(mix(vec3(.50,.43,.33),vec3(.40,.33,.25),r5),mix(vec3(.55,.42,.24),vec3(.30,.36,.30),r5),ric)*(.72+.42*fbm(c*1.7+sm+5.)); a*=mix(vec3(.55,.40,.32),vec3(1.),smoothstep(.93,.97,c.y)); vec2 m=abs(c-vec2(1.35,1.55)); float qu=step(m.x,.36)*step(m.y,.46); a=mix(a,mix(vec3(.30,.07,.05),vec3(.08,.13,.20),r2)*(.6+.8*vn(c*7.+sm)),qu*step(.45,r3)*ric); a=mix(a,vec3(.16,.10,.05),step(m.x,.40)*step(m.y,.50)*(1.-qu)*step(.45,r3)*ric); }       // quadro o panno appeso alla parete
    else if(d.y<0.){ n=vec3(0.,1.,0.); vec2 c=s.xz/.24; c.x+=.5*mod(floor(c.y),2.); vec2 fr=abs(fract(c)-.5); a=mix(vec3(.22,.15,.10),vec3(.36,.17,.095),max(ric,step(.4,r4)))*(.7+.5*h21(floor(c)+sm)); a*=1.-.45*vic*smoothstep(.45,.49,max(fr.x,fr.y)); }                      // cotto
    else { n=vec3(0.,-1.,0.); float tr=step(abs(fract(s.z/.62)-.5),.13); a=mix(vec3(.17,.115,.07),vec3(.075,.048,.03),tr)*(.75+.5*vn(s.xz*vec2(9.,1.5))); }                                                                    // travi
    for(int k=0;k<2;k++){ // cassapanca o tavolo, e un letto: due solidi veri, con la loro parallasse
      float l=k==0?1.:-1.; vec3 b=k==0?vec3(.55,.40,.30):vec3(.62,.30,.95), c=k==0?vec3(sx+l*(W*.5-.75)*(r4<.5?1.:-1.),y0+.40,Z*.45):vec3(sx-(r4<.5?1.:-1.)*(W*.5-.66),y0+.30,Z-1.); if(k==1) break;
      vec3 A=(c-b-p)*iv, B=(c+b-p)*iv, lo=min(A,B), hi=max(A,B); float i0=max(lo.x,max(lo.y,lo.z)), i1=min(hi.x,min(hi.y,hi.z)); if(i0>0.&&i0<i1&&i0<t){ t=i0; s=p+d*t; n=i0==lo.y?vec3(0.,-sign(d.y),0.):i0==lo.x?vec3(-sign(d.x),0.,0.):vec3(0.,0.,-1.); a=k==0?vec3(.17,.10,.055)*(.7+.6*vn(s.xz*vec2(3.,14.)+s.y*11.)):(n.y>.5?mix(vec3(.55,.50,.40),mix(vec3(.38,.09,.06),vec3(.12,.17,.24),r1),step(s.z,Z-.45)):vec3(.14,.085,.05)); } }
    // luce del giorno dalla finestra, che si spegne verso il fondo; di sera un lume in una stanza su tre
    vec3 lf=s-vec3(0.,.1,-.15); float d2=dot(lf,lf), gi=w*h*max(dot(n,-normalize(lf))*.75+.25,.0)*(.35+.65*max(normalize(lf).z,0.))/(1.6+d2); vec3 lu=mix(vec3(dot(uAmb,vec3(.33))),uAmb,.45)*vec3(1.08,1.,.86)*(gi*1.25+.035);
    float ac=step(.66,h21(sm+77.)); vec3 lc=s-vec3(sx+(r2-.5)*W*.4,y0+1.05,Z*.5); float fi=.86+.09*sin(uTempo*9.+r1*40.)+.05*sin(uTempo*23.+r2*30.); lu+=vec3(1.,.50,.17)*uSera*ac*fi*.55*(.35+.65*max(dot(n,-normalize(lc)),0.))/(.35+dot(lc,lc));
    float gr=mix(1.,.55,step(.5,r3)); vec3 st=a*lu*gr;
    // meta' ha un telaio a croce, le altre sono vani aperti
    vec2 bo=vec2(min(q.x,1.-q.x)*w,min(q.y,1.-q.y)*h); float te=mix(max(step(.5,r2),vet),conT*step(uInf,distance(vW,cameraPosition)),urbF)*max(1.-smoothstep(.050,.056,min(bo.x,bo.y)),1.-smoothstep(.020,.025,min(abs(q.x-.5)*w,abs(q.y-.58)*h)));
    st*=mix(vec3(1.),vec3(.70,.84,.68)*scu*(.86+.22*vn(qm*7.+sm)),vet); st*=1.-pio*vet; vec3 fon=mix(vec3(.004),vec3(.055,.058,.060),pio*vet); veG*=1.-te; diffuseColor.rgb=mix(fon,vec3(.10,.070,.045)*(.7+.6*fin),te); totalEmissiveRadiance+=st*(1.-te); }`}),{uAmb:uni.uAmb,uSera:uni.uSera,uTempo:uni.uTempo,uInf:uni.uInf,uStanze:{value:atlante('stanze_diff',true)}},'uniform float uInf; uniform vec3 uAmb; uniform float uSera,uTempo; uniform sampler2D uStanze;');
  // finestre di tela cerata: telaio con traverse, trama, grinze, unto, qualche strappo sul buio della stanza
  M.impannata=conUv(liscio(0xffffff,.72,{macro:.3,colature:.35,colore:`{ float id=floor(vTe.x/2.+.001); vec2 q=vec2(vTe.x-id*2.,vTe.y); float s1=h21(vec2(id,3.)), s2=h21(vec2(id,8.)); vec2 b=min(q,1.-q); float tel=1.-smoothstep(.062,.070,min(b.x,b.y*1.5)); float tv=1.-smoothstep(.028,.034,abs(q.x-.5)); float n=s1<.5?2.:3.; float tr=(1.-smoothstep(.018,.023,abs(fract(q.y*n+.5)-.5)/n))*step(.1,q.y)*step(q.y,.9); float leg=max(tel,max(tv,tr))*step(uInf,distance(vW,cameraPosition));
    vec3 lino=mix(vec3(.40,.32,.19),vec3(.50,.45,.34),s2)*(.72+.5*fbm(q*vec2(5.,7.)+id)); lino*=.93+.07*sin(q.x*430.)*sin(q.y*560.)*(1.-smoothstep(.001,.006,fwidth(q.x))); lino*=.86+.22*vn(vec2(q.x*9.+q.y*4.,q.y*2.-q.x)+id*3.); lino=mix(lino,lino*vec3(.52,.44,.32),smoothstep(.50,.72,fbm(q*3.1+id*1.7))*.75);
    float om=min(min(b.x-.066,b.y*1.5-.066),abs(q.x-.5)-.031); lino*=.62+.38*smoothstep(.0,.05,om); float st=step(.86,s2)*smoothstep(.80,.815,vn(q*4.3+id*5.)+.05*vn(q*40.)); lino=mix(lino,vec3(.012),st);
    vec3 le=vec3(.12,.085,.058)*(.7+.7*fbm((max(tv,step(b.x,.07))>.5?q.yx:q)*vec2(3.,40.)+id)); diffuseColor.rgb*=mix(lino,le,leg)/.93; }`}),{uInf:uni.uInf},'uniform float uInf;'); M.vela=conUv(liscio(0xffffff,.92,{colature:.5,colore:`{ vec2 q=vTe; float cu=abs(fract(q.x/.72)-.5); diffuseColor.rgb*=1.-.22*smoothstep(.465,.5,cu); diffuseColor.rgb*=.80+.32*h21(vec2(floor(q.x/.72),4.)); vec2 c=floor(q/vec2(1.44,1.7)); float to=step(.80,h21(c+11.)); vec2 l=fract(q/vec2(1.44,1.7)); float d=min(min(l.x,1.-l.x),min(l.y,1.-l.y)); to*=step(.14,d); diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*mix(vec3(.72,.62,.48),vec3(1.12,1.1,1.05),h21(c+31.)),to); diffuseColor.rgb*=1.-.35*to*smoothstep(.17,.14,d); float mc=fbm(q*.55+7.); diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(.66,.58,.44),smoothstep(.45,.72,mc)*.6); }`})); M.stoffa=liscio(0xffffff,.85); M.tenda=tenda(); M.pozza=pozza(); M.merce=merce(); M.concio=pbr('concio',.72,{liv:.98,tinta:.35,forza:.95,n:1.5,macro:.35,colature:.35,sporco:.45,   // pietra squadrata a mano (superficie di Codex) e sbozzatura larga
    ril:'.0075*vn(w*6.)+.0036*vn(w*17.)',riF:['.012','.07'],riK:1.25}); M.invetriata=pbr('invetriata',.40,{liv:.12,tinta:.8,forza:1,n:.7,macro:.2,colature:.1,sporco:.25,fis:0}); M.lavagna=pbr('lavagna',1.1,{liv:.085,tinta:.3,forza:1,n:.9,macro:.25,colature:.15,sporco:.35}); M.coccio=pbr('coccio',.46,{liv:.98,tinta:.25,forza:.95,n:1.1,macro:.25,colature:.15,sporco:.3}); M.bandiera=vento(liscio(0xffffff,.8,{macro:.15,colature:0}),0); M.capi=conCapi(vento(liscio(0xffffff,.9,{riUv:1,riK:2.4,fuori:1,macro:.1,colature:.05,sporco:0,ril:'dot(texture2D(uPanni,capo(u),1.5).rgb,vec3(.333))*.009+.0020*fbm(q*vec2(7.,1.6))+.00008*vn(w*230.)',riF:['.010','.05'],colore:'{ vec4 cp=texture2D(uPanni,capo(vTe)); if(cp.a<.5) discard; diffuseColor.rgb*=cp.rgb*.74; }'}),1)); M.telo=vento(liscio(0xffffff,.92,{riUv:1,riK:2.2,riF:['.022','.14'],ril:'.040*vn(vec2(u.x*5.5+.7*vn(u*1.9),u.y*.65+3.))+.010*vn(vec2(u.x*12.,u.y*1.4))+.008*vn(vec2(u.x*2.+u.y*3.1,u.y*2.-u.x*2.6)+7.)+.0004*vn(w*19.)+.00006*vn(w*230.)',fuori:1,macro:.15,colature:.1,colore:`{ // lenzuola: pieghe che pendono dalle mollette, segni della piegatura nel cassetto, trama e qualche alone
    float pi_=fbm(vec2(vTe.x*5.5+.7*vn(vTe*1.9),vTe.y*.65+3.)), al=smoothstep(.50,.72,fbm(vTe*2.3+21.)); vec2 cs=abs(fract(vTe/vec2(.46,.38)+vec2(.13,.5))-.5); float cr=1.-smoothstep(.0,.020,min(cs.x*.46,cs.y*.38));
    diffuseColor.rgb*=mix(.60,1.06,smoothstep(.26,.66,pi_))*(1.-.10*cr); diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(.90,.83,.70),al*.45); }`}),1);
  M.vetro=liscio(0x10161a,.16,{macro:0,colature:0,sporco:0}); M.vetrata=liscio(0x223040,.25,{macro:0,colature:0,sporco:0}); M.buio=liscio(0x060504,1,{macro:0,sporco:0}); M.ferro=liscio(0xffffff,.55,{cubi:1,met:.01,colore:`float ruF=0., feH=0.; { vec2 q=mp+vW.zx*.31; ruF=smoothstep(.46,.68,fbm(q*2.3+7.)*.7+vn(q*31.)*.3); float ma=vn(q*46.), px=1.-smoothstep(.004,.03,length(fwidth(q))); diffuseColor.rgb=mix(diffuseColor.rgb*1.5+.03,vec3(.125,.052,.022)*(.6+.9*vn(q*57.)),ruF*.72); feH=(.0011*ma+.0006*ruF*vn(q*140.))*px; }`,
   metal:'metalnessFactor=.85*(1.-ruF);',ruvido:'roughnessFactor=mix(.40,.92,ruF);',norma:`{ vec3 dpx=dFdx(-vViewPosition), dpy=dFdy(-vViewPosition); float hx=dFdx(feH), hy=dFdy(feH); vec3 r1=cross(dpy,normal), r2=cross(normal,dpx); float dt=dot(dpx,r1); normal=normalize(abs(dt)*normal-sign(dt)*(hx*r1+hy*r2)); }`}); M.oro=liscio(0xd9a441,.32,{cubi:1,met:1,macro:.4});
  for(const n of ['aff1','aff2','aff3','aff4','aff5','aff6','foto']) M[n]=dipinto(n,n!=='aff1'&&n!=='aff6');
  M.ril=dipinto('ril',false,true); M.vet=vetri(); { const v=new THREE.MeshStandardMaterial({color:0x34373c,map:atlante('vet_diff',true),roughness:.09,metalness:.0,emissive:0xffffff,emissiveMap:atlante('vet_diff',true),emissiveIntensity:1}); vF.m=v; M.vetf=traspare(base(v,{macro:0,colature:0,sporco:.3}),false); }

  // noce lucidato: legno pieno con anelli di crescita veri nello spazio, vena lungo il pezzo; patina, unto delle mani, polvere al piede
  for(const [k,ax] of [['v','qN.xzy'],['a','qN.yzx'],['b','qN.xyz']]) M['noce_'+k]=liscio(0xffffff,.5,{cubi:1,macro:.25,colature:0,sporco:.7,colore:`float noR=.5, noH=0.; { vec3 qN=inF(vW), w=${ax}; float pz=floor(vColor.r*400.)*.37+floor(vColor.b*400.)*.73; vec2 cN=w.xy+vec2(fract(pz*.713)-.5,fract(pz*.377)-.5)*.34+.09;
    float wb=.050*(vn(vec2(w.z*1.3,pz))-.5)+.014*(vn(vec2(w.z*4.6,pz+3.))-.5); float an=length(cN+vec2(wb,-wb*.6))*78.; an+=.9*vn(vec2(an*.16,pz)); float fw=fwidth(an), vz=1.-smoothstep(.18,.62,fw), f=fract(an), an2=smoothstep(.0,.72,f)*(1.-smoothstep(.86,1.,f));
    float fib=vn(vec2((cN.x*.83+cN.y*1.17)*330.,w.z*9.)), por=smoothstep(.70,.86,vn(vec2((cN.x-cN.y)*620.,w.z*22.)))*(1.-smoothstep(.0008,.004,fwidth(w.x)+fwidth(w.y))), tono=h21(vec2(floor(an),pz)), mac2=fbm(vec2(dot(w.xy,vec2(2.1,2.7)),w.z*.9)+pz);
    vec3 leg=cv*mix(vec3(1.02,.98,.92),vec3(.60,.52,.44),(an2*(.22+.40*vn(vec2(an*.31,pz+5.))))*vz+.24*(1.-vz)); leg*=(.86+.18*tono*vz+.06*(1.-vz))*(.86+.24*mac2)*(.92+.14*fib*vz); leg=mix(leg,leg*vec3(.42,.36,.32),por*.55); leg=mix(leg,leg*vec3(1.20,1.06,.84),smoothstep(.52,.72,mac2)*.55);
    vec2 mv=vec2(qN.x*.83+qN.z*.97,qN.y); float mani=smoothstep(.50,.70,fbm(mv*2.3+31.)), polv=smoothstep(.5,1.,vNW.y)*smoothstep(.40,.62,fbm(qN.xz*3.+7.)), pie=smoothstep(.40,.0,abs(qN.y-1.35)-.1)*.5; leg=mix(leg,leg*vec3(.62,.55,.48),mani*.45); leg=mix(leg,vec3(.23,.205,.17),polv*.22); leg*=1.-.45*pie;
    float gr=smoothstep(.992,.999,1.-abs(vn(vec2(w.z*3.,dot(w.xy,vec2(9.,11.)))+pz)*2.-1.)); leg=mix(leg,leg*1.5+.02,gr*.35); diffuseColor.rgb=leg*1.02; noR=.34+.16*an2+.22*polv+.12*fib-.10*mani; noH=(an2*.16+fib*.4-por)*vz; }`,ruvido:'roughnessFactor=clamp(noR,.2,.8);',norma:`{ vec3 dpx=dFdx(-vViewPosition), dpy=dFdy(-vViewPosition); float hx=dFdx(noH)*.0011, hy=dFdy(noH)*.0011; vec3 r1=cross(dpy,normal), r2=cross(normal,dpx); float dt=dot(dpx,r1); normal=normalize(abs(dt)*normal-sign(dt)*(hx*r1+hy*r2)); }`});
  M.calcina=scrostato(pbr('plaster',4.4,{colore:CADUTO,norma:N_CAD,vecchio:.16,macchie:1,liv:.60,tinta:.14,forza:.8,n:.7,macro:.8,colature:.95,sporco:.5}));   // intonaco bianco esterno di S. Domenico
  M.calce=pbr('plaster',3.6,{cubi:1,crepe:1,liv:.60,tinta:.1,forza:.5,n:.45,macro:.4,colature:.15,sporco:.35});
  M.doratura=pbr('wood',1.1,{cubi:1,liv:.9,tinta:0,forza:.10,n:.12,macro:.35,colature:.1,sporco:.55,colore:`float orH=0., orR=.3, us=0.; { // foglia d'oro su bolo rosso: fogli quadrati accavallati, brunitura, consumo sui rilievi
    vec2 g=mp/.085, ig=floor(g), fg=fract(g); float px=length(fwidth(g)), vz=1.-smoothstep(.10,.45,px), bo=min(min(fg.x,1.-fg.x),min(fg.y,1.-fg.y)), n1=fbm(mp*19.+vW.yx*5.), n2=vn(mp*61.+vW.zx*23.); us=smoothstep(.66,.88,n1)*.45; us=max(us,.16*vz*smoothstep(.022,.0,bo-.012*n2)*step(.72,h21(ig+3.)));
    diffuseColor.rgb=max(diffuseColor.rgb,vec3(.0))*mix(1.,.95+.10*h21(ig),vz); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(1.,.70,.30)*max(diffuseColor.r,.45),.6); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.46,.17,.075)*(.8+.4*n2),us); orR=.27+.14*n1+.08*n2*vz; orH=.0011*fbm(mp*7.+vW.zx*3.)+.00028*n2-.0003*us; }`,ruvido:'roughnessFactor=mix(orR,.68,us);',metal:'metalnessFactor=.97*(1.-us);',norma:`{ vec3 dpx=dFdx(-vViewPosition), dpy=dFdy(-vViewPosition); float hx=dFdx(orH), hy=dFdy(orH); vec3 r1=cross(dpy,normal), r2=cross(normal,dpx); float dt=dot(dpx,r1); normal=normalize(abs(dt)*normal-sign(dt)*(hx*r1+hy*r2)); }`}); M.cera=liscio(0xffffff,.42,{cubi:1,macro:0,colature:0,sporco:0}); M.stagno=liscio(0xffffff,.34,{cubi:1,met:.86,macro:.2,colature:0,sporco:.25}); M.avorio=liscio(0xffffff,.38,{cubi:1,macro:0,colature:0,sporco:.1}); M.stoffa_i=liscio(0xffffff,.9,{macro:.2,colature:0,sporco:.2});
  // legno di telai e scuri: mai verniciato, ingrigito dal sole e dalla pioggia, vena aperta
  const VECCHIO=`{ float vz=fbm(vMapUv*vec2(38.,3.2)+vColor.r*90.), gr=fbm(mp*2.1+13.), lu=smoothstep(.38,.70,fbm(mp*.8+4.)*.6+vz*.4); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(dot(diffuseColor.rgb,vec3(.33)))*vec3(1.22,1.08,.86)+.010,lu*.45); diffuseColor.rgb*=1.-.45*smoothstep(.60,.74,vz*.62+gr*.42); }`;
  M.infisso=pbr('wood',1.1,{fuori:1,tinta:0,forza:.7,liv:1.0,n:1,macro:.4,colature:.4,sporco:.45,colore:VECCHIO,ruvido:'roughnessFactor=clamp(roughnessFactor+.08,.62,.97); diffuseColor.rgb*=vec3(1.10,1.,.84);'});
  M.scuro=conInf(pbr('wood',1.1,{fuori:1,tinta:.25,liv:.42,n:.8,macro:.5,colature:.6,sporco:.4,colore:'if(distance(vW,cameraPosition)<uInf) discard;'+VECCHIO}));
  M.terra=terra(); M.terraf=terra(true); M.acquaf=acquaFiume(); M.roccia=roccia();
  for(const nome of ['mountainside','rock_face_02','boulder_01']){
    const m=M[nome]=new THREE.MeshStandardMaterial({
      map:T(nome,'diff'),normalMap:T(nome,'nor'),roughnessMap:T(nome,'arm'),
      vertexColors:true,side:THREE.DoubleSide,metalness:0,roughness:1
    });
    m.normalScale.setScalar(.91);
    // UV originali della scansione. Attenua la dominante dei licheni.
    m.onBeforeCompile=s=>{
      s.fragmentShader=s.fragmentShader.replace('#include <map_fragment>',`
        #include <map_fragment>
        float Lp=dot(diffuseColor.rgb,vec3(.2126,.7152,.0722));
        diffuseColor.rgb=mix(vec3(Lp)*vec3(1.05,1.,.92),diffuseColor.rgb,.45)*1.20;`);
    };
    m.customProgramCacheKey=()=>'pareteScansione';
    bagna(m,'roccia',uni.uTempo,!leggera&&conCaustiche);
  }
  for(const [k,profilo] of Object.entries({roccia:'roccia',pietra:'banchina',muratura:'banchina',legno:'legno',scafo:'legno'})) bagna(M[k],profilo,uni.uTempo,!leggera&&conCaustiche);
  M.carte=base(new THREE.MeshStandardMaterial({map:atlante('carte_diff',true),roughness:.62}),{macro:.1,colature:0,sporco:.1});      // carte da gioco (generatore/gioco.py)
  M.scacchi_e=M.scacchi;      // il sagrato: stesse lastre, ma fuori dagli interni (celle.js li spegne da lontano)
  // superfici sullo stesso piano: vince sempre la stessa, invece di contendersi i pixel (sfarfallio). Dal fondo verso chi guarda.
  const STRATI=[/^(terra|terraf|roccia|muratura|buio|calce)$/,/^(intonaco|mattone|ardesia|noce_b)/,/^(pietra|selciato|noce_a|aff|scacchi)/,/^(strisce|tetto|noce_v|marmov)/,/^(marmo|legno|noce)$/,/^(scuro|infisso|ferro|tenda|merce|coccio|concio|stoffa|stoffa_i|telo|cera|fonte)$/,/^(doratura|foto|scolp|dip|insegna|oro|ottone|scritti)/];
  for(const n in M){ const m=M[n], k=STRATI.findIndex(r=>r.test(n)); if(!m?.isMaterial||m.transparent||k<1) continue; m.polygonOffset=true; m.polygonOffsetFactor=-.2*k; m.polygonOffsetUnits=-3*k; }
  return M;
}
function acquaFiume(){      // corrente bassa del Letimbro: due strati d'increspature che scendono verso la foce
  const t=L.load('data/onde.png'); t.wrapS=t.wrapT=THREE.RepeatWrapping; t.anisotropy=8; const m=new THREE.MeshStandardMaterial({color:0x1d2a22,roughness:.07,metalness:0,transparent:true,opacity:.66,depthWrite:false,side:THREE.DoubleSide});
  m.onBeforeCompile=s=>{ s.uniforms.uTe=uni.uTempo; s.uniforms.tO={value:t}; s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec2 vU;').replace('#include <begin_vertex>','#include <begin_vertex>\nvU=uv;');
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec2 vU; uniform float uTe; uniform sampler2D tO;').replace('#include <normal_fragment_maps>','{ vec2 a=(texture2D(tO,vU/vec2(3.1,5.3)-vec2(0.,uTe*.16)).xy+texture2D(tO,vU.yx/vec2(7.,2.3)-vec2(uTe*.11,0.)).xy)-1.; normal=normalize((viewMatrix*vec4(normalize(vec3(a.x*.75,1.,a.y*.75)),0.)).xyz); }'); }; return m; }
function terra(fiume){
  const m=new THREE.MeshStandardMaterial({roughness:1,metalness:0}); const N=['grass','dirt','rock'];
  m.vertexColors=true; m.side=THREE.DoubleSide; m.normalMap=null; if(fiume) m.defines={...m.defines,FIUME:''};
  m.onBeforeCompile=s=>{
    s.uniforms.uSuoli=uni.uSuoli; s.uniforms.uSuoli2=uni.uSuoli2; s.uniforms.uVie=vieU.uVie; s.uniforms.uSel={value:stratiSelciato(L,manda)}; s.uniforms.uSpD={value:strati('spiaggia_diff',true)}; s.uniforms.uSpN={value:strati('spiaggia_nor')}; s.uniforms.uSL=uni.uSoleDir; s.uniforms.uGrezzo=uni.uGrezzo; for(const n of N){ s.uniforms['d_'+n]={value:T(n,'diff')}; if(n!=='dirt') s.uniforms['n_'+n]={value:T(n,'nor')}; }
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vW; varying vec3 vNW;').replace('#include <project_vertex>','#include <project_vertex>\nvW=(modelMatrix*vec4(transformed,1.)).xyz; vNW=normalize(mat3(modelMatrix)*objectNormal);');
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vW; varying vec3 vNW; \n#ifdef FIUME\n#define YS (vColor.g*4.)\n#define BG .12\n#define GR 0.\n#define AL 0.\n#else\n#define YS vW.y\n#define BG .85\n#define GR vColor.g\n#define AL .75\n#endif\nuniform sampler2D uSuoli, uSuoli2; uniform highp sampler2DArray uSpD, uSpN; uniform vec3 uSL; uniform float uGrezzo;'+N.map(n=>`uniform sampler2D d_${n};`+(n!=='dirt'?`uniform sampler2D n_${n};`:'')).join('')+RUMORE+GLSL_VIE+`
      // rilievo minuto del suolo cittadino, in metri: buche, solchi di carro, canaletta, zolle, porche degli orti
      float rilievo(vec2 p,vec3 sm,vec3 s2,float ang){ float a=s2.r*6., mu=s2.g*6., v=sm.r, o=sm.g*(1.-v), t=sm.b*(1.-v)*(1.-o); float h=0.;
        h+=.10*fbm(p*.33)+.035*vn(p*1.7)+.014*vn(p*5.3);
        h-=t*(.07*smoothstep(.55,.72,fbm(p*.42+9.))); h+=(1.-v)*.07*smoothstep(1.1,.0,mu);
        if(o>.1){ float w=dot(p,vec2(-sin(ang),cos(ang))); h+=o*.13*(.5+.5*cos(w*5.236)); } return h; }
      // spiaggia: strati 0 sabbia, 1 ghiaia, 2 ciottoli, 3 battigia; due prese ruotate per non vedere la ripetizione
      // una presa con parallasse: si scende lungo lo sguardo finche' non si tocca il rilievo, poi si risale verso il sole per l'ombra
      void presa(vec2 a,float l,float H,vec2 vd,vec2 sd,float vi,vec2 gx,vec2 gy,out vec3 c,out vec2 n){ float o=1.;
        if(vi>.01){ float z=1., st=1./14., h=textureGrad(uSpN,vec3(a,l),gx,gy).b, h0=h, z0=z; vec2 d=-vd*H*vi; for(int i=0;i<14&&z>h;i++){ z0=z; h0=h; z-=st; h=textureGrad(uSpN,vec3(a+d*(1.-z),l),gx,gy).b; } float t=(z0-h0)/max(z0-h0+h-z,1e-4); z=mix(z0,z,clamp(t,0.,1.)); a+=d*(1.-z);
          float om=0.; for(int i=1;i<=6;i++){ float f=float(i)/6.*.75; om=max(om,(textureGrad(uSpN,vec3(a+sd*H*f,l),gx,gy).b-z-f)*(1.-f)); } o=mix(1.,(1.-.62*smoothstep(.0,.22,om))*(.50+.62*smoothstep(.05,.65,z)),vi); }
        c=textureGrad(uSpD,vec3(a,l),gx,gy).rgb*o; n=textureGrad(uSpN,vec3(a,l),gx,gy).xy*2.-1.; }
      void strato(vec2 q,float l,float m,float H,vec2 vd,vec2 sd,float vi,vec2 gx,vec2 gy,out vec3 c,out vec2 n){ const mat2 R=mat2(.82,.57,-.57,.82); float k=smoothstep(.47,.53,vn(q*.55+l*7.)); vec3 c2; vec2 n2; c=vec3(0.); n=vec2(0.); H/=m;
        if(k<.999) presa(q/m,l,H,vd,sd,vi,gx/m,gy/m,c,n); if(k>.001){ presa(R*q/m+.37,l,H,R*vd,R*sd,vi,R*gx/m,R*gy/m,c2,n2); n2=n2*R; c=mix(c,c2,k); n=mix(n,n2,k); } }
      vec3 norm3; vec3 lu(vec3 t,vec3 md){ return t/max(md,vec3(.01)); }
      vec3 due(sampler2D t, vec2 p, float k){ return mix(texture2D(t,p).rgb, texture2D(t,p.yx*.37+.3).rgb, k); }
      vec3 triG(sampler2D t,vec3 p,vec3 w,vec3 dx,vec3 dy){ vec3 o=vec3(0.); if(w.x>.02) o+=textureGrad(t,p.zy,dx.zy,dy.zy).rgb*w.x; if(w.y>.02) o+=textureGrad(t,p.xz,dx.xz,dy.xz).rgb*w.y; if(w.z>.02) o+=textureGrad(t,p.xy,dx.xy,dy.xy).rgb*w.z; return o; }
      vec3 tri(sampler2D t, vec3 p, vec3 w){ return texture2D(t,p.zy).rgb*w.x+texture2D(t,p.xz).rgb*w.y+texture2D(t,p.xy).rgb*w.z; }`)
    .replace('#include <color_fragment>',`
      float bagn=0.; float aoV=vColor.a, dist=length(vW-cameraPosition), lon=smoothstep(60.,420.,dist);
      vec3 ng=normalize(vNW); float ripido=1.-ng.y; vec2 p=vW.xz; float mac=fbm(p*.021), med=fbm(p*.13+5.), fin=fbm(p*.9);
      vec2 su=(p-vec2(-260.,-780.))/921.6; vec3 sm=(su.x>0.&&su.x<1.&&su.y>0.&&su.y<1.)?texture2D(uSuoli,su).rgb:vec3(0.); vec3 s2=(sm.r+sm.g+sm.b>.0)?texture2D(uSuoli2,su).rgb:vec3(1.,1.,0.); float ang=(s2.b*255.-8.)/240.*3.14159, urb=clamp(max(sm.r,max(sm.g,sm.b)),0.,1.);
      vec3 tg=due(d_grass,p/3.1,.5), tt=due(d_dirt,p/4.,.5);
      float lg=dot(tg,vec3(.33)), k;
      vec3 prato=mix(vec3(.115,.125,.045),vec3(.235,.205,.105),smoothstep(.32,.68,mac*.5+med*.5))*(.35+lg*5.5);
      vec3 terrac=mix(vec3(dot(tt,vec3(.33))),tt,.52)*vec3(1.22,1.12,.98);
      float viD=1.-smoothstep(120.,420.,dist), g4=fbm(p*.47+61.), g5=fbm(p*1.9+23.);
      prato*=mix(1.,.50+.95*g5,.35+.45*viD); prato=mix(prato,vec3(.30,.255,.135)*(.45+lg*4.6),smoothstep(.50,.68,g4)*.60); prato=mix(prato,vec3(.060,.082,.028)*(.6+lg*4.2),smoothstep(.56,.70,fbm(p*.36+91.)+.14*(g5-.5))*.70);      // erba secca, ciuffi scuri
      terrac*=.70+.58*g5; { vec2 cs=p*3.7, ci=floor(cs); vec2 of=vec2(h21(ci+2.),h21(ci+8.))*.6+.2; float rs=.10+.20*h21(ci+5.), ds=length((fract(cs)-of)*vec2(1.,1.+.5*h21(ci))); float sa_=smoothstep(rs,rs*.7,ds)*step(.62,h21(ci+17.))*(1.-smoothstep(25.,90.,dist))*(1.-.92*sm.r)*(1.-.8*sm.b); terrac=mix(terrac,vec3(.30,.285,.25)*(.55+.7*h21(ci+3.)),sa_*.85); terrac*=1.-.35*smoothstep(rs*1.5,rs,ds)*(1.-sa_)*step(.62,h21(ci+17.))*(1.-smoothstep(25.,90.,dist))*(1.-.92*sm.r)*(1.-.8*sm.b); }      // sassi
      vec3 c=mix(prato,terrac,smoothstep(.52,.64,med*.75+g4*.25+.16*(g5-.5))*.88);
      // campi e fasce coltivate fuori dalle mura
      float fuori=smoothstep(200.,420.,length(p-vec2(80.,-350.)));
      vec2 gx=dFdx(p), gy=dFdy(p); vec3 gX=dFdx(vW), gY=dFdy(vW); float passo=max(length(gx),length(gy));
      if(fuori>.004&&vW.y<30.&&vW.y>.9&&ripido<.16){ vec2 cp=mat2(.95,.31,-.31,.95)*p, cg=cp/vec2(46.,31.), cel=floor(cg), ce=abs(fract(cg)-.5); float kc=mod(cel.x*37.+cel.y*91.,101.), hc=kc/101., tf=(mod(kc,2.)>.5?cp.x:cp.y)+.9*(fbm(p*.11+3.)-.5)+.28*(fbm(p*.7)-.5), fw=passo, h2=h21(cel+3.); vec3 campo;
      float ampF=.12+.75*smoothstep(.30,.62,fbm(p*.33+cel*5.)); 
      #define FILE(per) mix(.5,.5+.5*ampF*cos(tf*6.2832/per),1.-smoothstep(.22,.55,fw/per))
      vec3 zol=vec3(.205,.150,.095)*(.65+.7*med)*(.8+.4*fin);
      if(hc<.30) campo=mix(zol*1.05,vec3(.115,.135,.050),smoothstep(.55,.95,FILE(2.4))*.75);                                  // vigna
      else if(hc<.38){ float al=floor(tf/3.6); vec3 v=mix(vec3(.075,.125,.035),vec3(.175,.215,.075),h21(vec2(al,kc))); campo=mix(zol,v,smoothstep(.25,.6,FILE(1.2))*step(.12,h21(vec2(al,kc+9.)))); }   // orto a file
      else if(hc<.52) campo=mix(prato*1.1,zol,.25+.3*FILE(6.));                                                              // frutteto
      else if(hc<.72) campo=mix(vec3(.43,.345,.165),vec3(.335,.285,.12),h2)*(.72+.34*FILE(.8))*(.8+.4*med);                    // grano e stoppie
      else if(hc<.86) campo=zol*(.60+.75*FILE(.9))*mix(.85,1.15,h2);                                                          // arato
      else campo=prato*vec3(1.02,1.12,.9);
      campo*=mix(1.,.55+.9*fbm(p*.31+cel*7.),.75); campo=mix(campo,mix(prato,zol,.35)*(.7+.6*fin),smoothstep(.56,.70,fbm(p*.17+cel*3.+40.))*.65);
      float marg=max(smoothstep(.4780,.4865,ce.x),smoothstep(.4675,.4800,ce.y)); campo=mix(campo,mix(prato,terrac,.45),marg);
      c=mix(c,campo,fuori*(1.-smoothstep(20.,30.,vW.y))*smoothstep(.16,.08,ripido)*.93*smoothstep(1.6,2.6,vW.y+.6*(med-.5))); }
      float bosco=smoothstep(.33,.52,fbm(p*.0045+2.)+.25*smoothstep(60.,260.,vW.y)+.02)*smoothstep(18.,70.,vW.y)*smoothstep(500.,1100.,length(p));
      if(bosco>.004){ float ch=fbm(p*.07); vec3 verde=mix(vec3(.030,.044,.016),vec3(.075,.090,.032),ch); c=mix(c,verde*(.55+.75*smoothstep(.2,.75,fbm(p*.085))+.5*(fbm(p*.012+4.)-.4)),bosco); } c=mix(c,mix(c,vec3(.13,.125,.06),.45),smoothstep(700.,2500.,dist)*(1.-bosco));
      c=mix(c,mix(prato,terrac,.80)*vec3(.9,.95,.82),sm.g*.9); c=mix(c,terrac*1.05,sm.b); 
      float quai=vColor.b, cop=0., sel=0.; vec2 vieP=vec2(0.), vieM=vec2(0.); vec3 viR=vec3(1.,0.,0.);      // viR: ruvidita', acqua, canaletta
${GLSL_SELCIATO(piena)}
      // citta' vissuta
      if(urb>.004){ float vic=1.-smoothstep(90.,260.,dist), asse=s2.r*6., muro=s2.g*6., viaS=sel, orto=sm.g*(1.-viaS), batt=sm.b*(1.-viaS)*(1.-orto), g1=fbm(p*.55+13.), g2=fbm(p*2.7+31.);
      c=mix(c,vec3(.17,.125,.075),max(viaS*.45,batt)*smoothstep(.60,.70,g1*.55+g2*.45)*.55);                                // letame e paglia
      c=mix(c,vec3(.36,.29,.15),max(viaS*.4,batt)*smoothstep(.64,.72,fbm(p*vec2(5.,1.7)+g1*6.))*.26*vic);
      float can=viR.z;
      c=mix(c,c*vec3(.55,.54,.47),urb*smoothstep(1.5,.0,muro+.8*(g1-.5))*.8);                                              // umido al piede dei muri
      c=mix(c,prato*vec3(.8,1.,.7),(1.-viaS)*urb*(1.-orto)*(1.-.45*batt)*smoothstep(.50,.62,g1+.22*smoothstep(1.4,.2,muro))*.75);                    // erba dove non si passa
      c=mix(c,terrac*mix(vec3(1.18,1.12,1.02),vec3(.62,.56,.48),g1),batt*.55);
      float por=.5+.5*cos(dot(p,vec2(-sin(ang),cos(ang)))*5.236); vec3 zolla=mix(vec3(.105,.076,.048),vec3(.175,.128,.082),por)*(.6+.8*g2), verdu=mix(vec3(.07,.11,.03),vec3(.15,.17,.05),h21(vec2(floor(ang*40.),3.))); c=mix(c,mix(zolla,verdu*(.5+g2),mix(smoothstep(.45,.85,por)*smoothstep(.36,.60,g1+.10)*.35,smoothstep(.22,.55,g1+.08)*(.55+.35*por),smoothstep(55.,110.,dist))),orto*.80);
      float pozz=max(viaS*.7*(.35+.65*cop),batt)*smoothstep(.66,.80,fbm(p*.42+9.)+.16*(g2-.5)+.05*(fin-.5))*step(ng.y,2.)*smoothstep(.10,.03,ripido); c=mix(c,c*vec3(.50,.46,.41),pozz); bagn=max(smoothstep(.62,1.,pozz)*.8,viR.y)*vic; }
      // spiaggia: ghiaia sulla battigia e in chiazze, sabbia increspata, righe di alghe, erba sulle dune
      float sab=vColor.r*(1.-quai); vec2 ciN=vec2(0.); if(sab>.01){ float y=YS, n1=fbm(p*.19+40.), n2=fbm(p*1.9+3.); vec3 sa,c1; vec2 m1; vec3 V3=normalize(cameraPosition-vW); vec2 vd=V3.xz/max(V3.y,.28), sd=normalize(uSL).xz/max(normalize(uSL).y,.22); float vi=(1.-smoothstep(9.,24.,dist))*(1.-uGrezzo);
        #define STENDI(l,m,H,w) { float w0=w; if(w0>.004){ strato(p,l,m,H,vd,sd,vi,gx,gy,c1,m1); float u=smoothstep(.30,.70,w0+(dot(c1,vec3(.33))-.2)*.7*(1.-abs(2.*w0-1.))); sa=mix(sa,c1,u); ciN=mix(ciN,m1,u); } }
        strato(p,0.,2.3,.018,vd,sd,vi,gx,gy,sa,ciN); sa*=vec3(1.04,1.,.95)*(.84+.32*med);
        float gh=clamp(smoothstep(1.75,1.0,y+1.3*(med-.5)+.6*(n2-.5))+.75*smoothstep(.48,.78,n1+.30*(n2-.5)+.12*(fin-.5))*smoothstep(3.4,2.,y),0.,1.); STENDI(1.,1.7,.032,gh) sa=mix(sa,sa*vec3(1.42,1.24,.98),gh*smoothstep(1.3,2.1,y)*.85);
        STENDI(2.,2.6,.085,smoothstep(.50,.64,fbm(p*.13+21.)+.10*(n2-.5))*smoothstep(1.9,1.2,y+.5*(med-.5))*smoothstep(.45*BG/.85,.8*BG/.85,y))
        STENDI(3.,2.3,.016,smoothstep(.72,.42,y+.35*(n2-.5))*BG)
        float r1=abs(y-(1.02+.30*(fbm(p*.23)-.5))), r2=abs(y-(1.62+.4*(fbm(p*.17+5.)-.5))), alg=max(smoothstep(.085,.0,r1),.6*smoothstep(.06,.0,r2))*smoothstep(.45,.60,fbm(p*vec2(2.7,2.1)+11.)); sa=mix(sa,vec3(.062,.047,.028)*(.6+.9*n2),alg*AL);
        sa*=mix(vec3(1.),vec3(.58,.56,.53),smoothstep(.95,.35,y+.25*(n2-.5))); sa=mix(sa,prato*1.05,smoothstep(.50,.66,fbm(p*.45+17.)+.10*(n2-.5))*smoothstep(2.0,3.0,y)*.75);
        c=mix(c,sa,sab); }
      vec3 w3=pow(abs(ng),vec3(4.)); w3/=w3.x+w3.y+w3.z; float kr=clamp(smoothstep(.16,.34,ripido+.10*(med-.5))+GR*smoothstep(.08,.24,ripido+.12*(fin-.5)),0.,1.)*(1.-quai)*(1.-smoothstep(.0,.5,sel)); kr*=mix(1.,.35,smoothstep(900.,2200.,dist));
      if(kr>.004){ vec3 rp=vW/7.; vec3 rr=mix(triG(d_rock,rp,w3,gX/7.,gY/7.),triG(d_rock,rp*.31,w3,gX*.0443,gY*.0443),.4); float rl=dot(rr,vec3(.3,.59,.11));
      vec3 roc=mix(vec3(rl),rr,.35)*vec3(1.75,1.68,1.5)*(.6+.8*fbm(vec2(p.x+p.y,vW.y)*.22)); roc=mix(roc,roc*vec3(.42,.40,.36),smoothstep(2.2,.4,vW.y)*step(-900.,p.x));
      float cespi=smoothstep(.52,.64,fbm(p*.33+vW.y*.2))*smoothstep(5.,9.,vW.y)*smoothstep(.75,.45,ripido); roc=mix(roc,prato*vec3(.7,.85,.6),cespi*.85);
      c=mix(c,roc,kr); }
      if(vW.y<.0) c*=mix(1.,.6,clamp(-vW.y,0.,1.));
      diffuseColor.rgb=c*(.8+.4*mac);
      norm3=mix(texture2D(n_grass,p/3.1).rgb*2.-1.,vec3(0.,0.,1.),sel); norm3=mix(norm3,vec3(ciN*vec2(1.5,-1.5),1.),sab); vec2 pend=vec2(0.); if(urb>.02&&dist<220.&&uGrezzo<.5){ const float E=.09; float h0=rilievo(p,sm,s2,ang); vec2 e2=vec2(E/921.6,0.); pend=vec2(rilievo(p+vec2(E,0.),sm,texture2D(uSuoli2,su+e2.xy).rgb,ang)-h0,rilievo(p+vec2(0.,E),sm,texture2D(uSuoli2,su+e2.yx).rgb,ang)-h0)/E*urb*(1.-smoothstep(120.,220.,dist)); } if(urb<.98&&sab<.98&&dist<320.&&uGrezzo<.5){ const float E2=.16; 
        #define RIL(q) (.16*fbm((q)*.42+61.)+.05*fbm((q)*1.9+23.))
        float r0=RIL(p); pend+=vec2(RIL(p+vec2(E2,0.))-r0,RIL(p+vec2(0.,E2))-r0)/E2*(1.-urb)*(1.-sab)*(1.-quai)*(1.-smoothstep(150.,320.,dist)); } norm3=mix(norm3,vec3(0.,0.,1.),bagn); pend+=vieP; pend*=1.-bagn; pend+=vieM;`)
    .replace('#include <normal_fragment_maps>',`{ vec3 N3=ng; vec3 a=vec3(norm3.x,0.,-norm3.y)*(1.-lon)-vec3(pend.x,0.,pend.y)*1.5;
        vec3 b=vec3(0.); if(kr>.004){ vec3 q=vW/7., dx=gX/7., dy=gY/7., ry=textureGrad(n_rock,q.xz,dx.xz,dy.xz).rgb*2.-1., rx=textureGrad(n_rock,q.zy,dx.zy,dy.zy).rgb*2.-1., rz=textureGrad(n_rock,q.xy,dx.xy,dy.xy).rgb*2.-1.; b=vec3(0.,rx.y,rx.x)*w3.x+vec3(ry.x,0.,ry.y)*w3.y+vec3(rz.x,rz.y,0.)*w3.z; }
        N3=normalize(N3+mix(a*.8,b*1.3,kr)); normal=normalize((viewMatrix*vec4(N3,0.)).xyz); }`)
    .replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(.95,.55,vColor.r*smoothstep(1.,.2,YS)); { float cu=smoothstep(.34,.64,fbm(p*vec2(1.1,.9)+30.)); roughnessFactor=mix(roughnessFactor,viR.x+.10*cu,sel); } roughnessFactor=mix(roughnessFactor,.22,bagn);')
    .replace('#include <aomap_fragment>','reflectedLight.indirectDiffuse*=.10+.90*(aoV*aoV*.4+aoV*.6); reflectedLight.indirectSpecular*=mix(aoV*.6,aoV*.55,bagn);');
  };
  return m;
}
// Substrato tra i fronti rilevati e massi sul bagnasciuga.
function roccia(){
  const m=new THREE.MeshStandardMaterial({roughness:.92,vertexColors:true,side:THREE.DoubleSide});
  m.onBeforeCompile=s=>{
    s.uniforms.pietraBase={value:T('rock','diff')};
    s.uniforms.rilievoBase={value:T('rock','nor')};
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vW,vNW;')
      .replace('#include <project_vertex>','#include <project_vertex>\nvW=(modelMatrix*vec4(transformed,1.)).xyz; vNW=normalize(mat3(modelMatrix)*objectNormal);');
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
      varying vec3 vW,vNW;
      uniform sampler2D pietraBase,rilievoBase;`)
      .replace('#include <color_fragment>',`
        vec3 nP=normalize(vNW),wP=pow(abs(nP),vec3(4.));
        wP/=dot(wP,vec3(1.));
        vec3 U=vW/4.7;
        vec3 C=texture2D(pietraBase,U.zy).rgb*wP.x+texture2D(pietraBase,U.xz).rgb*wP.y+texture2D(pietraBase,U.xy).rgb*wP.z;
        diffuseColor.rgb=mix(vec3(dot(C,vec3(.22,.71,.07))),C,.22)*vec3(1.07,1.,.92)*(.39+.47*vColor.a);
        diffuseColor.a=1.;`)
      .replace('#include <normal_fragment_maps>',`
        vec2 X=texture2D(rilievoBase,U.zy).xy*2.-1.,Y=texture2D(rilievoBase,U.xz).xy*2.-1.,Z=texture2D(rilievoBase,U.xy).xy*2.-1.;
        vec3 dP=vec3(0.,X.yx)*wP.x+vec3(Y.x,0.,Y.y)*wP.y+vec3(Z,0.)*wP.z;
        normal=normalize(mat3(viewMatrix)*(faceDirection*nP+1.23*(dP-nP*dot(nP,dP))));`);
  };
  m.customProgramCacheKey=()=>'raccordoPriamar';
  return m;
}
export const FOND=`uniform sampler2D uFondale; uniform vec4 uFondBox;`;
export { RUMORE };
