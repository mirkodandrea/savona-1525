// I nomi delle vie e delle piazze attorno al 1525 (generatore/toponimi.py, fonti in ricerca/confronto.md). Giocando, il nome compare quando si entra in una via; sulla mappa le vie disegnate portano il loro.
import { vv } from './versione.js'; import { lingua } from './lingua.js';
let D=null, carica=null; export const leggi=()=>carica??=fetch(vv('data/vie.json')).then(r=>r.json()).then(d=>D=d).catch(e=>{ carica=null; console.warn('vie',e.message); });
export const dati=()=>D;
const seg=(x,z,a,b,c,d)=>{ const u=c-a,v=d-b,k=Math.min(1,Math.max(0,((x-a)*u+(z-b)*v)/(u*u+v*v||1))); return Math.hypot(x-a-u*k,z-b-v*k); };
const dentro=(x,z,p)=>{ let r=false; for(let i=0,j=p.length-2;i<p.length;j=i,i+=2) if((p[i+1]>z)!==(p[j+1]>z)&&x<(p[j]-p[i])*(z-p[i+1])/(p[j+1]-p[i+1])+p[i]) r=!r; return r; };
// dove si trova un punto: prima le piazze, poi la via piu' vicina entro mezza carreggiata e un passo
export function dove(x,z){ if(!D) return null; for(const q of D.piazze) if(dentro(x,z,q.p)) return q; let b=null,bd=1e9; for(const v of D.vie) for(const p of v.p) for(let i=0;i+3<p.length;i+=2){ const d=seg(x,z,p[i],p[i+1],p[i+2],p[i+3])-v.l/2; if(d<bd){ bd=d; b=v; } } return bd<1?b:null; }
// direzione della via in quel punto (versore), per arrivarci guardando lungo la strada
export function asse(x,z){ if(!D) return null; let b=null,bd=1e9; for(const v of D.vie) for(const p of v.p) for(let i=0;i+3<p.length;i+=2){ const d=seg(x,z,p[i],p[i+1],p[i+2],p[i+3])-v.l/2; if(d<bd){ bd=d; const u=p[i+2]-p[i], w=p[i+3]-p[i+1], l=Math.hypot(u,w)||1; b=[u/l,w/l]; } } return bd<1.5?b:null; }
export function creaVie({eroe,uni}){ leggi(); const el=document.querySelector('#gvia'), n=el.querySelector('b'), s=el.querySelector('span'); let qui=null, cand=null, tc=0, mostra=0, ag=0; const viste=new Map(); let ora=0;
  const mz=i=>{ const e=(i>>10)&31,f=i&1023; return (i>>15?-1:1)*(e?2**(e-15)*(1+f/1024):2**-14*f/1024); };
  const suolo=(x,z)=>{ const q=uni.uQuotaBox.value,t=uni.uQuota.value?.image?.data; if(!t) return 0; const i=Math.round(z-q.y)*q.z+Math.round(x-q.x), v=t[i]; return t instanceof Uint16Array?mz(v):v; };
  // sui tetti non si annuncia niente; una via appena lasciata non si ripete se ci si torna subito
  return { get qui(){return qui}, aggiorna(dt,zitto){ ora+=dt; if(mostra>0&&((mostra-=dt)<=0||zitto)){ mostra=0; el.classList.remove('su'); } if((ag-=dt)>0) return; ag=.2; const p=eroe.pos; if(p.y-suolo(p.x,p.z)>2.2) return; const v=dove(p.x,p.z); if(v!==cand){ cand=v; tc=0; } tc+=.2; if(!v||v===qui||tc<.7||zitto) return; qui=v; const u=viste.get(v)??-1e9; viste.set(v,ora); if(ora-u<25) return; n.textContent=v.n; s.textContent=lingua()==='en'?v.en:v.it; el.classList.add('su'); mostra=4.5; } }; }
