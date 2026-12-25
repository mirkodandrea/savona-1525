// Il rallentatore dei salti che contano: tuffo dall'alto, salto lungo sopra il vuoto, presa all'ultimo. Rallenta tutto il mondo per mezzo secondo scarso, i comandi restano; mai due di fila.
const li=x=>{ x=Math.min(1,Math.max(0,x)); return x*x*(3-2*x); };
export const PIANO=.32, PAUSA=22;
export function creaRallenta({eroe,acceso}){ let t=-1, T=0, pausa=4, st='', vy=0, visto=false, n=0; const V=eroe.pos.constructor, GIU=new V(0,-1,0), o=new V();
  const parte=d=>{ t=0; T=d; pausa=PAUSA; n++; }, vuoto=()=>{ const h=eroe.attrezzi.raggio(o.copy(eroe.pos).setY(eroe.pos.y+.3),GIU,40); return h?Math.max(0,h.distance-.3):Math.max(0,eroe.pos.y); };
  return { get attivo(){ return t>=0; }, get quante(){ return n; }, ferma(){ t=-1; },
    // dt vero in ingresso, dt del mondo in uscita
    tempo(dt){ pausa-=dt; const s=eroe.stato, v=eroe.caduta; if(s!==st){ visto=false; if(st==='aria'&&['parete','corda','issa','asta','filo'].includes(s)&&vy<-8.5&&pausa<0&&acceso()) parte(.42); st=s; }
      if(t<0&&!visto&&pausa<0&&acceso()){
        if(s==='tuffo'&&eroe.tuffoAlto>8&&eroe.tuffoQ>.16){ visto=true; parte(.62); }
        else if(s==='aria'&&vy>0&&v<=0){ visto=true; if(eroe.stacco?.corsa&&eroe.oriz>5.6&&vuoto()>5) parte(.50); } }
      vy=v; if(t<0) return dt; t+=dt; if(t>=T+.30){ t=-1; return dt; } const k=li(t/.12)*(1-li((t-T)/.30)); return dt*(1-(1-PIANO)*k); } }; }
