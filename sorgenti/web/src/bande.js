// Le bande nere delle scene senza comandi. Una sola porta: bande.entra(chi) quando la scena comincia, bande.esce(chi) quando finisce; restano finche' qualcuno le tiene, cosi' due scene attaccate non le fanno rientrare.
// entra(chi,{subito:true}): ci sono gia' (apertura del gioco). copri(true/false): la mappa a tutto schermo le leva per il tempo che sta su. Solo qui si tocca la classe .scenat (misure e movimento in scena.html).
const chi=new Set(); let coperte=false;
const aggiorna=subito=>{ const c=document.body.classList; if(subito){ c.add('bandesubito'); requestAnimationFrame(()=>requestAnimationFrame(()=>c.remove('bandesubito'))); } c.toggle('scenat',chi.size>0); c.toggle('bandevia',coperte); };
export const bande={ entra(k,{subito=false}={}){ chi.add(k); aggiorna(subito); }, esce(k){ chi.delete(k); aggiorna(); }, copri(v){ if(v===coperte) return; coperte=v; aggiorna(); }, get su(){ return chi.size>0&&!coperte; } };
