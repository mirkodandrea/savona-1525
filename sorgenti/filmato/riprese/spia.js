(async()=>{
await (async()=>{ const s=savona,e=s.eroe,B=BANCO,S={},R=RIPRESE.fin6; window.PASSO0=e.passo; console.log('eroe',e.pos.toArray()); s.imposta(18,true); R.prima(); s.gente.risistema(); await B.carica(40); await R.prepara(S); await B.carica(30); s.cinema.taglio=true; B.azzera(1532); s.cinema.esp=.8;
 for(let j=140;j<150;j++){ R.ogni(j,S); s.cinema.taglio=true; await B.quadro(1/180); } for(const [n,v] of [[0,99],[1,.3],[2,.16],[3,.08]]){ TETTOMAX.value=v; s.cinema.taglio=true; await B.quadro(0); await FOTO('sp_'+n); }
})().catch(x=>console.log(x.stack));
})()
