// Ombre del sole a rate. La mappa copre tutta la citta': rifarla in un fotogramma solo, ogni pochi secondi, dava uno scatto. Mentre si gioca la si ridisegna in disparte,
// un gruppo di oggetti per fotogramma, e la si scambia con quella vecchia quando e' finita: a schermo c'e' sempre una mappa intera, con il sole a cui si riferisce.
import * as THREE from 'three'; import { livello } from './qualita.js';
const RATE=10, BIT=16;
export function creaOmbre({R,S,cam,sole,lod,acqua}){
  const M=R.shadowMap, disegna=M.render.bind(M), vero=(L,s,c)=>{ extra(true); try{ return disegna(L,s,c); }finally{ extra(false); } }, togli=R.clear, niente=()=>{}, lato=sole.shadow.mapSize.x, altra=new THREE.DirectionalLight(); let colore=null, k=-1, passo=false, ancora=null;
  const extra=v=>{ for(const o of io.soloOmbra) o.visible=v; };      // maglie che esistono solo per fare ombra (vita.js)
  // il colore non serve a nessuno: un byte invece di quattro, e lo stesso per le due mappe
  const mappa=()=>{ const t=new THREE.WebGLRenderTarget(lato,lato,{format:THREE.RedFormat,generateMipmaps:false}); if(colore) t.texture=colore; else colore=t.texture; const d=t.depthTexture=new THREE.DepthTexture(lato,lato,THREE.UnsignedIntType); d.compareFunction=R.state.buffers.depth.getReversed()?THREE.GreaterEqualCompare:THREE.LessEqualCompare; d.minFilter=d.magFilter=THREE.LinearFilter; return t; };
  { const a=altra.shadow, b=sole.shadow; altra.castShadow=true; a.mapSize.copy(b.mapSize); a.bias=b.bias; a.normalBias=b.normalBias; a.radius=b.radius; }
  function spartisci(){ const L=[]; let tot=0; extra(true); S.traverseVisible(o=>{ if(!o.isMesh||!o.castShadow) return; const g=o.geometry, w=3000+(g.index?.count||g.attributes.position?.count||0)*(o.isInstancedMesh?o.instanceMatrix.count:g.attributes.iA?.count||1); L.push([o,w]); tot+=w; }); extra(false); let s=0; for(const [o,w] of L){ o.layers.mask=o.layers.mask&0xffff|1<<BIT+Math.min(RATE-1,Math.floor((s+w/2)/tot*RATE)); s+=w; } }
  function fetta(){ const c=altra.shadow.camera; altra.shadow.map??=mappa(); c.layers.mask=1<<BIT+k; if(k) R.clear=niente; M.needsUpdate=true; try{ lod.perOmbre(()=>vero([altra],S,cam),1<<BIT+k); }finally{ R.clear=togli; M.needsUpdate=false; } c.layers.mask=1; k++; }
  M.render=(L,s,c)=>{ if(s!==S) return vero(L,s,c); if(acqua.riprende&&sole.shadow.map) return; if(M.needsUpdate) return sole.shadow.map??=mappa(), lod.perOmbre(()=>vero(L,s,c)); if(c===cam&&passo&&k>=0&&k<RATE){ passo=false; fetta(); } };
  // disponi(luce) mette la luce e la sua camera al posto giusto; adesso=true: tutta subito, come sempre
  const io={ soloOmbra:[], rifai(disponi,adesso){ if(adesso){ k=-1; ancora=null; disponi(sole); M.needsUpdate=true; } else if(M.needsUpdate) disponi(sole); else if(k>=0) ancora=disponi; else { disponi(altra); spartisci(); k=0; } },
    // una volta per fotogramma, prima di disegnare
    passo(){ passo=true; if(k<RATE) return; [sole.shadow,altra.shadow]=[altra.shadow,sole.shadow]; sole.position.copy(altra.position); sole.target.position.copy(altra.target.position); sole.target.updateMatrixWorld(); sole.updateMatrixWorld(); k=-1; if(ancora){ const d=ancora; ancora=null; io.rifai(d,false); } }, get inCorso(){ return k>=0; } };
  return io; }
// quanto puo' essere grossolana la forma che fa ombra (m): sotto la grana della mappa non si vede
export const GRANA={piena:.05,media:.10,leggera:.20}[livello];
