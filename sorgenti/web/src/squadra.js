// I lavoratori (operaio.js): tutto cio' che si apre fuori dalla pagina passa di qui.
import { impronta } from './versione.js';
const N=(navigator.hardwareConcurrency||2)>=6?3:(navigator.hardwareConcurrency||2)>=4?2:1, attese=new Map(); let L=null, id=0, detto=null;
function leva(){ if(L) return L; const u=new URL('operaio.js?v='+impronta('operaio.js'),import.meta.url); return L=Array.from({length:N},()=>{ const w=new Worker(u,{type:'module'}); w.onmessage=({data})=>{ const q=attese.get(data.id); attese.delete(data.id); data.errore?q.no(new Error(data.errore)):q.ok(data.esito); }; w.onerror=e=>{ console.error('lavoratore',e.message); for(const q of attese.values()) q.no(new Error('lavoratore')); attese.clear(); }; if(detto) w.postMessage(detto); return w; }); }
export const annuncia=m=>{ detto=m; if(L) for(const w of L) w.postMessage(m); else leva(); };
export const visti=new Set(), chiedi=m=>new Promise((ok,no)=>{ visti.add(m.url); const k=++id; leva(); attese.set(k,{ok,no}); L[k%N].postMessage({...m,id:k}); });
