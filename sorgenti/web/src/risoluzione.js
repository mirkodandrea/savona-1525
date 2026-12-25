// Risoluzione che si adatta da sola, in media e leggera: se il fotogramma sfora a lungo si scende, quando c'e' margine da un pezzo si risale di un gradino.
// Si guarda la media di finestre di un secondo e mezzo senza il decimo peggiore: uno scatto isolato non conta. Lo schermo va a passi (16, 33 ms): un gradino solo puo' non bastare a guadagnare un passo,
// quindi si scende fino a tre volte prima di giudicare. Se non e' servito (e' il processore in ritardo, o lo schermo va a 30) si torna dov'era; se risalire riporta sotto, si riscende.
// Ogni tentativo fallito allunga l'attesa del prossimo: non si dondola fra due valori.
const GRADINO=.88, FINESTRA=1.5, LENTO=.0235, COMODO=.0178;
export function creaRisoluzione({base,min,applica}){
  let k=base, F=[], s=0, lente=0, comode=0, t=0, salta=false, giu=null, su=null, fermoGiu=0, fermoSu=0, aGiu=60, aSu=60;
  const va=v=>{ k=v; lente=comode=0; salta=true; applica(k); }, fondo=()=>k<=min+1e-3;
  return { get k(){ return k; }, get finita(){ return !giu&&(fondo()||t<fermoGiu); },
    passo(dt){ t+=dt; s+=dt; F.push(dt); if(s<FINESTRA) return; F.sort((a,b)=>a-b); const n=Math.max(1,Math.floor(F.length*.9)); let m=0; for(let i=0;i<n;i++) m+=F[i]; m/=n; F=[]; s=0;
      if(salta){ salta=false; return; }      // la finestra del cambio non conta
      if(su&&m>LENTO){ fermoSu=t+aSu; aSu=Math.min(960,aSu*2.5); const d=su.da; su=null; va(d); return; } if(su&&t-su.t>20) su=null;
      if(giu){ if(m<=LENTO){ giu=null; return; } if(giu.n<3&&!fondo()){ giu.n++; va(Math.max(min,k*GRADINO)); return; } const g=giu; giu=null; if(m>g.m*.92){ fermoGiu=t+aGiu; aGiu=Math.min(960,aGiu*3); va(g.da); } return; }
      if(m>LENTO){ comode=0; if(++lente>=2&&!fondo()&&t>=fermoGiu){ giu={da:k,m,n:1}; va(Math.max(min,k*GRADINO)); } }
      else { lente=0; if(m<COMODO&&k<base-1e-3&&t>=fermoSu){ if(++comode>=8){ su={da:k,t}; va(Math.min(base,k/GRADINO)); } } else comode=0; } } }; }
