// Partite salvate (tre posti) e impostazioni del gioco, nella memoria del browser. Si salva da solo: torri, consegne (anche quella in corso, col suo tempo), posto, ora del giorno, tempo giocato.
const K='savona_partite', KO='savona_opzioni', leggi=k=>{ try{ return JSON.parse(localStorage.getItem(k)); }catch{ return null; } }, scrivi=(k,v)=>{ try{ localStorage.setItem(k,JSON.stringify(v)); }catch{} };
const vuota=()=>({torri:[],consegne:{},corsa:null,pos:null,yaw:0,ora:null,sec:0,data:Date.now()}), POSTI=3;
let D=leggi(K); if(!D||!Array.isArray(D.p)){ D={att:0,p:Array(POSTI).fill(null)}; const t=leggi('savona_torri'), c=leggi('savona_consegne'); if(t?.length||c&&Object.keys(c).length) D.p[0]={...vuota(),torri:t||[],consegne:c||{}}; /* chi giocava gia' non perde niente */ }
while(D.p.length<POSTI) D.p.push(null); D.att=Math.min(POSTI-1,Math.max(0,D.att|0)); D.p=D.p.map(q=>q&&{...vuota(),...q});
export const partite={ get attiva(){return D.att}, get lista(){return D.p}, get corrente(){return D.p[D.att]||vuota()}, get iniziata(){return !!D.p[D.att]}, get libera(){return D.p.indexOf(null)}, /* primo posto vuoto, -1 se sono tutti pieni */
  scegli(i){ D.att=i; scrivi(K,D); }, metti(o){ D.p[D.att]={...(D.p[D.att]||vuota()),...o,data:Date.now()}; scrivi(K,D); }, cancella(i){ D.p[i]=null; try{ localStorage.removeItem('savona_torri'); localStorage.removeItem('savona_consegne'); }catch{} scrivi(K,D); } };
export const opz=Object.assign({mus:80,fx:80,sens:100,inv:false,trema:true,lento:true},leggi(KO)||(()=>{ const o={}; try{ if(localStorage.getItem('suoni')==='no') o.mus=o.fx=0; else if(localStorage.getItem('musica')==='no') o.mus=0; }catch{} return o; })());
export const salvaOpz=()=>scrivi(KO,opz);
