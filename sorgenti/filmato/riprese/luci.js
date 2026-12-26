(async()=>{
await (async()=>{ const s=savona; const L=[]; s.S.traverse(o=>{ if(o.isLight) L.push(o); }); 
 const r=RIPRESE.fin6,S={}; const e=s.eroe; window.PASSO0=e.passo; r.prima(); s.imposta(18,true); await r.prepara(S); s.cinema.taglio=true; s.cinema.esp=r.esp; r.metti(.9); r.nebbia(); await BANCO.aspetta(20);
 for(let i=0;i<20;i++){ r.metti(.9); r.nebbia(); s.cinema.taglio=true; await BANCO.quadro(1/60); } await FOTO('ab_0'); console.log(L.map(o=>o.type+' '+o.intensity+' '+o.name).join(' | '), Object.keys(s).join(','));
 const d=L.filter(o=>o.isDirectionalLight); const v0=d.map(o=>o.intensity); s.S.onBeforeRender=()=>d.forEach(o=>o.intensity=0); for(let i=0;i<6;i++){ s.cinema.taglio=true; await BANCO.quadro(1/60); d.forEach(o=>o.intensity=0); s.comp.render(1/60);} await FOTO('ab_1'); console.log('dopo',d.map(o=>o.intensity)); })();
})()
