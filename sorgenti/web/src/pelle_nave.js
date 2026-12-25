// La pelle della caracca del tour: ombra propria del sole (alberi, vele e castelli sullo scafo), luce che passa nella tela, vele che respirano, corde che non si spezzano da lontano, macchie grandi sul legno.
// L'ombra della citta' e' ferma e non arriva al largo: la nave ha una sua piccola mappa, ridisegnata a ogni fotogramma (otto forme, un solo materiale).
import * as THREE from 'three'; import { uni, RUMORE } from './materiali.js'; import { coda, leggera, conCaustiche } from './qualita.js'; import { bagna } from './bagnato.mjs';
const LATO=1536, RAGGIO=23, CENTRO=new THREE.Vector3(1,11.5,0);
export function vestiNave(nave){
  const u={nvOmbra:{value:null},nvMat:{value:new THREE.Matrix4()},nvOra:{value:0},nvVento:{value:1},nvPx:{value:.001}}, bagnati=[], forme=[], scenaO=new THREE.Scene(), nero=new THREE.MeshBasicMaterial({colorWrite:false,side:THREE.DoubleSide});
  const occhio=new THREE.OrthographicCamera(-RAGGIO,RAGGIO,RAGGIO,-RAGGIO,5,2*RAGGIO+30); let mappa=null;
  const visti=new Map(); nave.traverse(o=>{ if(!o.isMesh) return; o.receiveShadow=true; o.castShadow=false; o.frustumCulled=false; if(!visti.has(o.material)) visti.set(o.material,cuci(o.material)); const m=o.material; if(m.name==='Carena') bagnati.push([o,bagna(m,'carena',u.nvOra,!leggera&&conCaustiche)]); if(m.name!=='bandiera'){ const c=new THREE.Mesh(o.geometry,nero); c.matrixAutoUpdate=c.matrixWorldAutoUpdate=false; c.frustumCulled=false; forme.push([o,c]); scenaO.add(c); } });
  function cuci(m){ const n=m.name, vela=n==='vela', drappo=n==='bandiera', corda=n==='canapa', legno=/^(fasciame|trave|coperta)$/.test(n); m.envMapIntensity=1; if(m.map){ m.map.anisotropy=m.normalMap.anisotropy=8; }
    if(vela) m.normalScale.setScalar(.35); m.customProgramCacheKey=()=>'nave|'+n;
    m.onBeforeCompile=s=>{ Object.assign(s.uniforms,u);
      s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>
 varying vec4 nvP; varying vec3 nvL; uniform mat4 nvMat; uniform float nvOra,nvVento,nvPx; ${vela?'attribute vec2 uv1;':''}`).replace('#include <project_vertex>',`{ float k=length(modelMatrix[0].xyz); vec3 q=(modelMatrix*vec4(transformed,1.)).xyz;
 ${vela?'float e=uv1.x*nvVento; transformed+=objectNormal*e*(.085*sin(nvOra*1.9+q.y*.52+q.x*.21)+.030*sin(nvOra*4.3+q.y*1.3+q.z*.9))/k;':''}
 ${drappo?'transformed+=objectNormal*(.10*sin(nvOra*6.1-dot(q.xz,vec2(1.7,1.3)))+.05*sin(nvOra*9.7+q.x*3.1))/k;':''}
 ${corda?'transformed+=objectNormal*max(0.,nvPx*length(cameraPosition-q)-uv.x)/k; /* mai piu\' sottile di un pixel: niente tratteggio */':''}
 nvL=(modelMatrix*vec4(transformed,1.)).xyz; vec3 nn=normalize(mat3(modelMatrix)*objectNormal); nvP=nvMat*vec4(nvL+${vela||drappo?'vec3(0.)':'nn*.045'},1.); }
#include <project_vertex>`);
      const p=THREE.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );',`getDirectionalLightInfo( directionalLight, directLight ); directLight.color*=nvSole*1.28; ${vela||drappo?'reflectedLight.directDiffuse+=directLight.color*max(0.,dot(-geometryNormal,directLight.direction))*diffuseColor.rgb*vec3(.44,.36,.25)*(1.+.42*(1.-smoothstep(25.,65.,length(cameraPosition-nvL)))*pow(max(0.,dot(-geometryViewDir,directLight.direction)),4.))*RECIPROCAL_PI;':''}`);
      s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
 varying vec4 nvP; varying vec3 nvL; uniform highp sampler2DShadow nvOmbra; ${legno?RUMORE:''}
 float nvLuce(){ vec3 q=nvP.xyz/nvP.w*.5+.5; if(any(lessThan(q,vec3(0.)))||any(greaterThan(q,vec3(1.)))) return 1.; q.z-=${vela||drappo?'.0050':'.0009'}; float a=6.2832*fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))), s=0.; for(int i=0;i<8;i++){ float t=a+float(i)*2.39996, r=sqrt((float(i)+.5)/8.)*2.1/${LATO}.; s+=texture(nvOmbra,q+vec3(cos(t)*r,sin(t)*r,0.)); } return s/8.; }`)
       .replace('#include <color_fragment>',`#include <color_fragment>
 ${legno?`{ vec3 q=vec3(vMapUv*vec2(${n==='trave'?'1.6,1.':'4.2,2.1'}),0.); float m1=fbm(q.xy*vec2(.23,.6)+3.), m2=fbm(q.xy*vec2(1.1,3.7)+17.); diffuseColor.rgb*=.62+.74*m1; diffuseColor.rgb=mix(diffuseColor.rgb,vec3(dot(diffuseColor.rgb,vec3(.36)))*vec3(1.10,1.08,1.04),smoothstep(.42,.66,m2)*.55); }`:''}`)
       .replace('#include <lights_fragment_begin>','float nvSole=nvLuce();\n'+p).replace('#include <lights_fragment_end>','#include <lights_fragment_end>\nreflectedLight.indirectDiffuse*=.80;'); }; m.needsUpdate=true; return m; }
  const dir=new THREE.Vector3(), c=new THREE.Vector3();
  return { aggiorna(t,vento){ u.nvOra.value=t; u.nvVento.value=vento; const R=coda.R; if(!R) return; u.nvPx.value=.62*2*Math.tan(23*Math.PI/180)/(coda.px?innerHeight*coda.px():R.getDrawingBufferSize(new THREE.Vector2()).y); nave.updateMatrixWorld(true); for(const [o,f] of bagnati) f(t,o.matrixWorld.elements); for(const [o,q] of forme) q.matrixWorld.copy(o.matrixWorld);
    if(!mappa){ mappa=new THREE.WebGLRenderTarget(LATO,LATO,{generateMipmaps:false}); const d=mappa.depthTexture=new THREE.DepthTexture(LATO,LATO,THREE.UnsignedIntType); d.compareFunction=THREE.LessEqualCompare; d.minFilter=d.magFilter=THREE.LinearFilter; u.nvOmbra.value=d; }
    dir.copy(uni.uSoleDir.value); c.copy(CENTRO).applyMatrix4(nave.matrixWorld); occhio.position.copy(c).addScaledVector(dir,RAGGIO+15); occhio.lookAt(c); occhio.updateMatrixWorld(true); u.nvMat.value.multiplyMatrices(occhio.projectionMatrix,occhio.matrixWorldInverse);
    const ora=R.getRenderTarget(), nu=R.shadowMap.needsUpdate; R.shadowMap.needsUpdate=false; R.setRenderTarget(mappa); R.clear(); R.render(scenaO,occhio); R.setRenderTarget(ora); R.shadowMap.needsUpdate=nu; },
    butta(){ mappa?.dispose(); mappa=null; } }; }
