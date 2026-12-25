// Le copie nel browser (sw.js): file con l'impronta serviti dalla memoria, pagina sempre dalla rete. Se manca il service worker tutto funziona come prima. In sviluppo su localhost resta spento: per provarlo si apre la pagina con ?sw=1.
import { visti } from './squadra.js'; import { impronta } from './versione.js';
const Q=new URLSearchParams(location.search), casa=/^(localhost|127\.|\[::1\]|0\.0\.0\.0|.*\.local$)/.test(location.hostname), acceso='serviceWorker' in navigator&&window.isSecureContext&&Q.get('sw')!=='0'&&(!casa||Q.get('sw')==='1');
const qui=new URL('.',location.href).href; try{ performance.setResourceTimingBufferSize(2000); }catch{}
if(acceso) navigator.serviceWorker.register('sw.js',{scope:'./',updateViaCache:'none'}).catch(e=>console.warn('copie locali spente:',e.message));
else if(casa&&'serviceWorker' in navigator) navigator.serviceWorker.getRegistrations().then(L=>L.filter(r=>r.scope===qui).forEach(r=>r.unregister())).catch(()=>{});
// il sito e' cambiato mentre lo si apriva (un file della versione di prima non c'e' piu'): si riparte una volta sola dalla versione nuova
export function riparti(){ if(window.savona?.ok) return false; try{ if(Date.now()-(+sessionStorage.getItem('savona-riparti')||0)<60000) return false; sessionStorage.setItem('savona-riparti',Date.now()); }catch{ return false; } location.reload(); return true; }
if(acceso) navigator.serviceWorker.addEventListener('message',({data})=>{ if(data?.vecchia) riparti(); });
// a scena aperta: si mettono da parte i file gia' scaricati in questa visita e si buttano quelli delle versioni vecchie
export async function salvaCopie(){ if(!acceso) return; const r=await navigator.serviceWorker.ready.catch(()=>null); if(!r?.active) return; const usati=performance.getEntriesByType('resource').map(e=>e.name).filter(u=>u.startsWith(qui)); let E={}; try{ E=JSON.parse(document.querySelector('#impronte').textContent); }catch{} r.active.postMessage({usati:[...new Set([location.href,...usati,...visti,qui+'operaio.js?v='+impronta('operaio.js')])],vive:E,celle:window.savona?.lod?.file.map(f=>f.n)}); }
