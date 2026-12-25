// Il riflesso del mare e' una seconda ripresa della citta', mossa dalle onde: forma e luce devono essere giuste, crepe e sporco non si leggono. Per quella ripresa ogni materiale pieno ha una controfigura:
// il suo colore medio (misurato sul materiale vero, vedi strumenti/tara_riflesso.mjs), i colori dei vertici, sole, ombre e foschia, nessuna texture. I materiali veri costavano 10-18 ms a fotogramma.
import * as THREE from 'three';
import { uni } from './materiali.js';
import TINTE from './riflesso_tinte.json';
const NOMI=new Map();      // materiale vero -> nome
function terra(m){      // il suolo e' uno solo per tutto: sabbia, prato, vie e roccia si distinguono con una lettura
  m.onBeforeCompile=s=>{ s.uniforms.uSuoli=uni.uSuoli; s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vWr; varying float vRi;').replace('#include <project_vertex>','#include <project_vertex>\nvWr=(modelMatrix*vec4(transformed,1.)).xyz; vRi=1.-normalize(mat3(modelMatrix)*objectNormal).y;');
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vWr; varying float vRi; uniform sampler2D uSuoli;').replace('#include <color_fragment>',`vec2 su=(vWr.xz-vec2(-260.,-780.))/921.6; vec3 sm=(su.x>0.&&su.x<1.&&su.y>0.&&su.y<1.)?texture2D(uSuoli,su).rgb:vec3(0.);
      vec3 c=vec3(.145,.135,.062); c=mix(c,vec3(.040,.052,.020),smoothstep(30.,80.,vWr.y)*.8); c=mix(c,vec3(.215,.185,.145),max(sm.r,sm.b)); c=mix(c,vec3(.120,.110,.055),sm.g); c=mix(c,vec3(.26,.24,.21),vColor.b); c=mix(c,vec3(.34,.30,.24),vColor.r*(1.-vColor.b)); c=mix(c,vec3(.20,.185,.155),smoothstep(.20,.36,vRi)*(1.-vColor.b)); diffuseColor.rgb*=c;`).replace('#include <aomap_fragment>',OCCL); }; m.customProgramCacheKey=()=>'riflessoTerra'; return m; }
const OCCL="\nreflectedLight.indirectDiffuse*=.10+.90*vColor.a;";      // l'ombra degli angoli e' nel quarto canale dei vertici, come nei materiali veri
function piena(m,soloOmbra){ if(m.vertexColors) m.onBeforeCompile=s=>{ s.fragmentShader=s.fragmentShader.replace('#include <color_fragment>',soloOmbra?'':'diffuseColor.rgb*=vColor.rgb;').replace('#include <aomap_fragment>',OCCL); }; m.customProgramCacheKey=()=>'riflessoPieno'+!!soloOmbra; return m; }
export function creaControfigure(mats){
  for(const n in mats) if(mats[n]?.isMaterial&&!NOMI.has(mats[n])) NOMI.set(mats[n],n);
  const fatte=[new Map(),new Map()];
  function controfigura(o){ const m=o.material, k=o.isInstancedMesh?1:0; let r=fatte[k].get(m); if(r!==undefined) return r; const n=NOMI.get(m), t=TINTE[n]; r=null;
    if(t&&!m.transparent&&!m.alphaTest){ r=new THREE.MeshStandardMaterial({color:new THREE.Color().setRGB(...t),roughness:.95,metalness:0,vertexColors:m.vertexColors,side:m.side,envMapIntensity:m.envMapIntensity??1}); /^terraf?$/.test(n)?terra(r):piena(r,n==='roccia'); r.name='riflesso_'+n; }
    fatte[k].set(m,r); return r; }
  let lista=[], giri=0;
  // f disegna il riflesso: intorno si scambiano i materiali e poi si rimettono
  return { controfigura, nomi:NOMI, spento:false, con(S,f){ if(this.spento) return f(); if(giri--<=0){ giri=60; lista=[]; S.traverse(o=>{ if(o.isMesh&&!o.isSkinnedMesh&&!Array.isArray(o.material)&&NOMI.has(o.material)) lista.push(o); }); }
    const era=[]; for(const o of lista) if(o.visible){ const r=controfigura(o); if(r){ era.push(o,o.material); o.material=r; } } try{ f(); } finally { for(let i=0;i<era.length;i+=2) era[i].material=era[i+1]; } } }; }
