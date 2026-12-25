// Accarezzare i cani: accanto a un cane tranquillo compare l'invito; lui si avvicina, chi gioca si china e gli passa la mano fra testa e spalle, poi per un poco lo segue.
import { lingua } from './lingua.js';
export function creaCarezze({eroe,animali,tasti,consegne}){
  const b=document.querySelector('#gcarezza'), testo=b.querySelector('span'); let qui=null, prima=false, tocco=false, ultimo=null, pausa=0;
  b.addEventListener('pointerdown',e=>{ e.preventDefault(); tocco=true; });
  const buono=a=>a.sp==='cane'&&a!==ultimo&&!['scansa','fuga','viene','coccole'].includes(a.stato);
  return { get vicino(){ return qui; }, get inCorso(){ return !!eroe.coccola; },
    aggiorna(dt,blocca){ const k=tasti.has('KeyE')||tasti.has('PadX')||tocco, su=k&&!prima; prima=k; tocco=false; if((pausa-=dt)<=0) ultimo=null; const A=animali(); qui=null;
      if(A&&!blocca&&!eroe.coccola&&eroe.stato==='terra'&&eroe.velo<3&&!consegne()?.offerta){ let m=2.3; for(const a of A.lista){ if(!buono(a)||Math.abs(a.y-eroe.pos.y)>.6) continue; const d=Math.hypot(a.x-eroe.pos.x,a.z-eroe.pos.z); if(d<m){ m=d; qui=a; } } }
      b.hidden=!qui; if(!qui) return; testo.textContent=lingua()==='en'?'Pet the dog':'Accarezza il cane';
      if(su){ const a=qui; ultimo=a; pausa=8; A.chiama(a); eroe.coccola={a,fine:()=>A.saluta(a)}; b.hidden=true; } } }; }
