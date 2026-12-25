// Quanto chiedere al computer. piena: tutto; media: superfici a meta' lato (un quarto della memoria) e ombre da 4096; leggera: anche ombre da 2048, niente occlusione, meno pixel.
const LIV=['leggera','media','piena'], Q=new URLSearchParams(location.search), mem={ leggi(k){ try{ return localStorage.getItem(k); }catch{ return null; } }, scrivi(k,v){ try{ v==null?localStorage.removeItem(k):localStorage.setItem(k,v); }catch{} } };
function stima(){ const m=navigator.deviceMemory, tocco=matchMedia('(pointer:coarse)').matches; let gpu=''; try{ const c=document.createElement('canvas'), g=c.getContext('webgl2'), e=g?.getExtension('WEBGL_debug_renderer_info'); gpu=e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):''; g?.getExtension('WEBGL_lose_context')?.loseContext(); }catch{}
  if(tocco||(m&&m<=4)||navigator.hardwareConcurrency<=4||/Intel(?!.*Arc)|SwiftShader|llvmpipe|Basic Render|Mali|Adreno|PowerVR|Radeon\(TM\) (Graphics|Vega)|Radeon (Graphics|Vega \d+ Graphics)/i.test(gpu)) return 'leggera';      // schede integrate comprese
  return m>=16?'piena':'media'; }      // Safari e Firefox non dicono la memoria: si resta su media
export const scelta=()=>mem.leggi('savona-qualita')||'auto';
export const livello=(()=>{ const chiesto=Q.get('q'); if(LIV.includes(chiesto)) return chiesto; const fermo=mem.leggi('savona-avvio'); if(fermo&&LIV.includes(fermo)){ const giu=LIV[Math.max(0,LIV.indexOf(fermo)-1)]; mem.scrivi('savona-qualita',giu); mem.scrivi('savona-avvio',null); return giu; }      // l'ultima volta la pagina e' caduta mentre caricava: un gradino in meno
  const s=mem.leggi('savona-qualita'); return LIV.includes(s)?s:stima(); })();
export const piena=livello==='piena', leggera=livello==='leggera', OMBRE={piena:8192,media:4096,leggera:2048}[livello], PIXEL={piena:1.5,media:1.25,leggera:1}[livello];
export function scegli(v){ mem.scrivi('savona-qualita',v==='auto'?null:v); mem.scrivi('savona-avvio',null); const u=new URL(location.href); u.searchParams.delete('q'); location.replace(u); }
export const avvio=()=>{ mem.scrivi('savona-avvio',livello); addEventListener('pagehide',()=>mem.scrivi('savona-avvio',null)); }, arrivato=()=>mem.scrivi('savona-avvio',null);
export const via=n=>!piena&&!/^(spiaggia|stanze|panni|i)_/.test(n)&&(/_(diff|nor)$/.test(n)||/^(aff|foto)/.test(n))?'tex/m/':'tex/';
// le immagini vanno alla scheda video una per volta e poi si buttano: mai tutte decodificate insieme
export const coda={R:null,file:[],attiva:false}; const respiro=()=>new Promise(r=>setTimeout(r,8));
export async function manda(t){ coda.file.push(t); if(coda.attiva) return; coda.attiva=true; while(coda.file.length){ const q=coda.file[0]; try{ coda.R.initTexture(q); const i=q.image; if(i&&i.nodeName==='IMG'){ q.image={width:i.naturalWidth,height:i.naturalHeight}; i.src=''; } else if(q.isDataArrayTexture) q.image={data:null,width:i.width,height:i.height,depth:i.depth}; }catch(e){ console.error(e); } await respiro(); coda.file.shift(); } coda.attiva=false; }
// dopo l'invio alla scheda video le copie dei vertici non servono piu', tranne posizioni e indici di cio' che si puo' urtare
const libera=function(){ if(!this.tieni) this.array=null; };       // due modelli possono condividere lo stesso indice: chi serve agli urti lo tiene per tutti
export function alleggerisci(g,urta){ if(!g.boundingSphere) g.computeBoundingSphere(); if(urta){ const p=g.attributes.position; (p.data||p).tieni=true; if(g.index) g.index.tieni=true; } for(const k in g.attributes){ if(urta&&k==='position') continue; const a=g.attributes[k]; (a.data||a).onUpload(libera); } if(!urta&&g.index) g.index.onUpload(libera); }
export const conCaustiche=false;      // spente finche' non arriva il ciclo precalcolato: quelle a formula si riconoscono
