(async()=>{
await (async()=>{ const s=savona,e=s.eroe,B=BANCO,V=B.V; s.imposta(9.5,true); for(let i=0;i<9;i++) e.visti.add(i);
 const R=(o,d,l=60)=>{ const h=s.lancia(new V(...o),new V(...d).normalize(),l); return h?+h.distance.toFixed(2):null; };
 B.metti([82.2,6,-329.9],0); B.cam=()=>({p:[100,45,-331],q:[74,48,-331],f:60,near:1}); await B.carica(40);
 for(const y of [8,15,25,35,40,45,48,50,52,54,56,58,60]) console.log(y,'est',R([100,y,-331.6],[-1,0,0]),'ovest',R([50,y,-331.6],[1,0,0]),'nord',R([76,y,-355],[0,0,1]),'sud',R([76,y,-308],[0,0,-1]));
 console.log('top',B.giu(76,-331.6,90),B.giu(78,-331.6,90),B.giu(74,-331.6,90),'suolo ovest',[68,62,56,50].map(x=>B.giu(x,-331.6,20)));
 const C=[76,46,-331.6]; let i=0; for(const [a,d,h,f] of [[0,14,2,62],[90,14,2,62],[180,14,2,62],[270,14,2,62],[180,12,14,62],[90,12,14,62],[225,12,14,60],[135,12,14,60]]){ const A=a*Math.PI/180; B.cam=()=>({p:[C[0]+Math.cos(A)*d,C[1]+h,C[2]+Math.sin(A)*d],q:h>5?[C[0]-Math.cos(A)*2,C[1]-14,C[2]-Math.sin(A)*2]:[C[0],C[1]+4,C[2]],f,near:.5}); await B.carica(20); await FOTO('br_'+(i++)); } })().catch(x=>console.log(x.stack));
})()
