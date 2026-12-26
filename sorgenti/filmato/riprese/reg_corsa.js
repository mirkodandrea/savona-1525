(async()=>{ // registra la corsa vera quadro per quadro (posa, bacino, posto) in corsa_vera.js
const s=savona,e=s.eroe,B=BANCO,K=e.scheletro,R=RIPRESE.corsa8,S={sp:0,st:'',nota:[]},L=[];
 window.PASSO0=e.passo; B.azzera(1525); s.imposta(18,true); BANCO.sole(...R.sole); s.imposta(18,true); R.prima(S,s,e); B.metti(R.p,R.a); B.cam=()=>R.cam(0,S,e); await B.carica(60); B.metti(R.p,R.a); R.prepara(S,s,e); await B.carica(12); s.tasti.clear(); s.cinema.taglio=true; B.azzera(1532);
 for(let j=0;j<96;j++){ s.tasti.clear(); R.ogni(j,S,s,e); B.cam=()=>R.cam(j,S,e); s.cinema.taglio=true; await B.quadro(1/30); const c=OCCHIO.p; L.push({j,st:e.stato,yaw:e.yaw,v:e.velo,pos:e.pos.toArray(),cam:c.slice?.()||[c.x,c.y,c.z],p:K.A.p.toArray(),D:Array.from(K.A.D,x=>+x.toFixed(5))}); }
 const sc={PAD:Array.from(K.PAD),IX:K.IX,ORD:K.ORD&&Array.from(K.ORD),rip:(K.rip||[]).map(r=>r.toArray?r.toArray():r)}; console.log(Object.keys(K).join(),sc.rip.length,S.nota.join(' '));
 await SALVA('corsa_vera.js','window.CORSAV='+JSON.stringify({sc,L})+';\n'); })().catch(x=>console.log('ERR',x.stack))
