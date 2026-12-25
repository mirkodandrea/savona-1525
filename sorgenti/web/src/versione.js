// L'impronta del contenuto negli indirizzi dei dati: un file cambiato ha un altro indirizzo, uno uguale resta nella memoria del browser. L'elenco sta nella pagina (generatore/impronte.mjs), cosi' pagina, programma e dati vanno sempre insieme.
// Un'impronta con + davanti dice che c'e' anche la copia compressa in data/z: GitHub Pages non comprime i binari, qui lo si fa da soli e chi chiama fetch non se ne accorge.
import * as THREE from 'three'; import { prendi, gonfia } from './rete.js';
let E={}; try{ E=JSON.parse(document.querySelector('#impronte').textContent); }catch{}
const q=new URL(import.meta.url).search; export const vv=u=>{ if(!/^(data|tex|tour|suoni)\//.test(u)||u.includes('?')) return u; const h=E[u]; return h?u+'?v='+h.replace('+',''):u.startsWith('data/celle/')?u:u+q; };
export const impronta=n=>E[n]||'';
export const copia=u=>E[u]?.[0]==='+'?'data/z/'+E[u].slice(1)+'.bin':null;
THREE.DefaultLoadingManager.setURLModifier(vv);
// ogni file nostro preso con fetch passa da rete.js: riprova e riprende se la rete cade a meta'
const TIPI={json:'application/json',png:'image/png',webp:'image/webp',jpg:'image/jpeg',mp3:'audio/mpeg'};
{ const f0=window.fetch.bind(window), qui=new URL('.',location.href).href; window.fetch=async(u,o)=>{ const a=new URL(typeof u==='string'?u:u.url||u,location.href).href, n=a.startsWith(qui)?a.slice(qui.length).split('?')[0]:''; if(!/^(data|tex|tour|suoni)\//.test(n)||o?.headers||/^data\/(z|celle)\//.test(n)) return f0(u,o); const z=copia(n), risposta=B=>new Response(B,{status:200,headers:{'content-type':TIPI[n.split('.').pop()]||'application/octet-stream'}});
  if(z) try{ return risposta(await gonfia(await grezzo(new URL(z,qui).href))); }catch(e){ console.warn('copia compressa non arrivata',n,e.message); } try{ return risposta(await grezzo(new URL(z?n+'?crudo='+E[n].slice(1):vv(n),qui).href)); }catch(e){ if(e.mai) return new Response('',{status:404}); throw e; } }; const grezzo=u=>prendi(u,{con:f0}); }
