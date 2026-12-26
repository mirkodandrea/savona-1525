(async()=>{
// Registra un salto lungo VERO del gioco (rincorsa, Space, mulina() del gioco) un quadro ogni 1/80 s, e lo salva in volo.js; ogni 4 quadri una foto di profilo per il confronto.
await (async()=>{ const s=savona,e=s.eroe,B=BANCO,K=e.scheletro,S={nota:[]}; const k=(a,b,h)=>[-14.5+.671*a+.742*b,h,-14.5+.742*a-.671*b], A=Math.atan2(-.671,-.742), v=[Math.cos(A),-Math.sin(A)];
 const r=RINC(k(11.5,.9,45.5),A,{ora:16}); r.prima(); window.CIELORO.value=0; s.imposta(16,true); UCC(false); r.prepara(S); s.cinema.taglio=true;
 B.cam=()=>{ const q=e.pos; return {p:[q.x-v[0]*7,q.y+.7,q.z-v[1]*7],q:[q.x,q.y+1,q.z],f:22,near:1}; }; await B.carica(30); r.prepara(S);
 const L=[]; let j=0,n=0,t=0; for(;j<900;j++){ s.tasti.clear(); r.ogni(j,S); s.cinema.taglio=true; if(S.vol){ s.tasti.add('KeyW'); if(!S.su){ S.su=1; e.pos.y+=30; } } /* piu' vuoto sotto: il volo dura abbastanza per tutta la ripresa */ const dt=S.vol?1/80:1/60; await B.quadro(dt); if(e.stato==='aria'){ t+=dt; const o=e.oriz; L.push({t:+t.toFixed(4),oz:+o.toFixed(2),vy:+e.caduta.toFixed(2),y:+e.pos.y.toFixed(2),p:K.A.p.toArray().map(x=>+x.toFixed(4)),D:Array.from(K.A.D,x=>+x.toFixed(5))}); if(!(n++%6)) await FOTO('vero_'+String(n/6|0).padStart(2,'0')); } else if(L.length) break; if(L.length>190) break; }
 console.log(j,'quadri',L.length,e.stato,S.nota,JSON.stringify(L.filter((_,i)=>!(i%12)).map(q=>[q.t,q.oz,q.vy,q.y]))); await SALVA('volo.js','// salto lungo vero, registrato da salto_vero.js: un quadro ogni 1/80 s\nwindow.VOLO='+JSON.stringify(L)+';\n'); })().catch(x=>console.log('ERR',x.stack));
})()
