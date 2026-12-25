// Riflessi dell'interno: tre riprese a 360 gradi (navata, presbiterio, battistero) rifatte quando cambia il sole, una faccia per fotogramma.
import * as THREE from 'three'; import { uD } from './duomo.js';
const POSTI=[[15,4,0],[43.5,4.6,0],[23.5,3.8,16.3]], F=(a,y,b)=>new THREE.Vector3(-14.5+.671*a+.742*b,27.3+y,-14.5+.742*a-.671*b);
export function creaSpecchi({S,R}){
  const mk=n=>{ const r=new THREE.WebGLCubeRenderTarget(n,{type:THREE.HalfFloatType,generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter,magFilter:THREE.LinearFilter}); R.initRenderTarget(r); return r; };
  const vuoto=mk(2), rt=POSTI.map(()=>mk(512)), usi=[uD.uCu0,uD.uCu1,uD.uCu2]; usi.forEach(u=>u.value=vuoto.texture);
  const cam=POSTI.map((p,i)=>{ const c=new THREE.CubeCamera(.08,130,rt[i]); c.coordinateSystem=R.coordinateSystem; c.updateCoordinateSystem(); c.position.copy(F(...p)); c.updateMatrixWorld(true); return c; });
  let passo=0, sole=uD.uSoleF.value.clone(), volta=0, nas=null, tint=new THREE.Color();
  function faccia(k){ const i=Math.floor(k/6), f=k%6, via=[]; S.traverse(o=>{ if((o.isMesh||o.isPoints||o.isSprite)&&o.visible&&!(o.userData.nome||'').startsWith('cattedrale')&&!o.userData.fiamme){ o.visible=false; via.push(o); } });
    const n=R.shadowMap.needsUpdate, p=R.getRenderTarget(), h=uD.uH.value, ka=uD.uCuK.value; R.shadowMap.needsUpdate=false; uD.uH.value=512; uD.uCuK.value=0; usi.forEach(u=>u.value=vuoto.texture);      // mai leggere la ripresa mentre la si scrive
    rt[i].texture.generateMipmaps=f===5; R.setRenderTarget(rt[i],f); R.clear(); R.render(S,cam[i].children[f]); R.setRenderTarget(p); rt[i].texture.generateMipmaps=true;
    R.shadowMap.needsUpdate=n; uD.uH.value=h; uD.uCuK.value=ka; usi.forEach((u,j)=>u.value=rt[j].texture); for(const o of via) o.visible=true; }
  // la prima ripresa manderebbe alla scheda video tutto l'interno in un colpo: i pezzi mai disegnati ci vanno prima, a gruppi, in un quadrato di due punti
  const visti=new WeakSet(); const mio=o=>(o.isMesh||o.isPoints)&&(o.userData.nome||'').startsWith('cattedrale');
  function scalda(){ const nuovi=[]; let n=0; S.traverseVisible(o=>{ if(mio(o)&&!visti.has(o.geometry)) nuovi.push(o); }); if(!nuovi.length) return false;
    const si=new Set(); for(const o of nuovi){ if(si.size>=14||n>1.2e5) break; si.add(o); visti.add(o.geometry); n+=o.geometry.index?.count||0; } const via=[], era=[...si].map(o=>o.frustumCulled);
    S.traverse(o=>{ if((o.isMesh||o.isPoints||o.isSprite)&&o.visible&&!si.has(o)){ via.push(o); o.visible=false; } }); for(const o of si) o.frustumCulled=false;
    const q=R.shadowMap.needsUpdate, p=R.getRenderTarget(), ka=uD.uCuK.value; R.shadowMap.needsUpdate=false; uD.uCuK.value=0; usi.forEach(u=>u.value=rt[0].texture); vuoto.texture.generateMipmaps=false;
    try{ R.setRenderTarget(vuoto,0); R.render(S,cam[0].children[0]); R.clear(); }finally{ R.setRenderTarget(p); R.shadowMap.needsUpdate=q; uD.uCuK.value=ka; usi.forEach((u,j)=>u.value=rt[j].texture); [...si].forEach((o,i)=>o.frustumCulled=era[i]); for(const o of via) o.visible=true; } return true; }
  return { rifai(){ if(passo>=18) passo=0; }, aggiorna(dt,serve){ if(volta) uD.uCuK.value+=(1-uD.uCuK.value)*Math.min(1,dt*3); if(!serve||!uD.uDuomo.value) return;
      if(passo>=18){ if(sole.distanceTo(uD.uSoleF.value)<.004&&Math.abs(tint.r-uD.uKs.value.r)+Math.abs(tint.b-uD.uKc.value.b)<.02*(1+tint.r)) return; passo=0; }
      if(passo===0&&scalda()) return; if(passo===0){ sole.copy(uD.uSoleF.value); tint.setRGB(uD.uKs.value.r,0,uD.uKc.value.b); } faccia(passo++); if(passo===18) volta++; },
    get stato(){ return {passo,volta,k:uD.uCuK.value}; } }; }
