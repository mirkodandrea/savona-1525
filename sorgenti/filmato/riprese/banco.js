// Sta nella pagina: macchina da presa libera, caricamento, un fotogramma alla volta. Non tocca il gioco: avvolge savona.cinema.ogni (dopo il passo del gioco, prima di figure, mare e dettagli) e savona.comp.render.
(()=>{ const s=savona, e=s.eroe, V=e.pos.constructor, G=new V(0,-1,0);
  const B=window.BANCO={ cam:null, V, lisc:k=>{ k=Math.min(1,Math.max(0,k)); return k*k*(3-2*k); }, mix:(a,b,k)=>a+(b-a)*k, vai:null };
  const vista=new V(); /* da dove guarda la macchina */ const salva={p:new V(),q:s.cam.quaternion.clone(),f:46}; let fuori=false;
  const og=s.cinema.ogni; s.cinema.ogni=function(d){ if(B.cam){ const c=s.cam, r=typeof B.cam==='function'?B.cam():B.cam; if(r){ salva.p.copy(c.position); salva.q.copy(c.quaternion); salva.f=c.fov; fuori=true; c.position.set(...r.p); c.up.set(0,1,0); c.lookAt(...r.q); if(r.rollio) c.rotateZ(r.rollio); c.fov=r.f||40; c.near=r.near||.12; c.updateProjectionMatrix(); c.updateMatrixWorld(); vista.copy(c.position); } } return og.call(this,d); };
  const re=s.comp.render; s.comp.render=function(d){ re.call(this,d); window.OCCHIO={m:s.cam.projectionMatrix.clone().multiply(s.cam.matrixWorldInverse),p:s.cam.position.toArray(),d:s.cam.getWorldDirection(new V()).toArray().map(x=>+x.toFixed(5))}; if(fuori){ fuori=false; const c=s.cam; c.position.copy(salva.p); c.quaternion.copy(salva.q); c.fov=salva.f; c.updateProjectionMatrix(); c.updateMatrixWorld(); } };
  B.giu=(x,z,y=70)=>{ const q=s.lancia(new V(x,y,z),G,120); return q?q.point.y:-99; };
  B.libero=(a,b)=>{ const d=new V(b[0]-a[0],b[1]-a[1],b[2]-a[2]), l=d.length(); const h=s.lancia(new V(...a),d.normalize(),l); return h?h.distance:l; };
  window.B_libero=B.libero;
  // il seme: stesse persone e stessi gesti a ogni giro
  B.semina=n=>{ let q=n|0||1; Math.random=()=>((q=q*48271%2147483647)/2147483647); };
  // sole messo a mano per una ripresa: guarda da p verso q (o azimut in gradi), alto el gradi; null = sole del gioco
  B.sole=(dx,dz,el)=>{ if(dx==null){ window.SOLE=null; return; } const r=Math.hypot(dx,dz),E=el*Math.PI/180; window.SOLE={el,az:Math.atan2(dx/r,-dz/r),dir:new V(dx/r*Math.cos(E),Math.sin(E),dz/r*Math.cos(E))}; };
  B.dorme=ms=>new Promise(r=>setTimeout(r,ms));
  B.metti=(p,a)=>{ e.stato='terra'; e.pos.set(...p); e.vel?.set(0,0,0); e.yaw=a; s.dir=[a+Math.PI,-.12]; };
  // quadri a vuoto finche' case, trame e modelli attorno non sono arrivati
  // mentre si aspetta, gente e bestie non tirano a sorte
  let sosta=false; for(const o of [s.gente,s.animali]){ const f=o.aggiorna; o.aggiorna=function(...a){ if(!sosta) return f.apply(this,a); }; }
  // orologio finto: avanza solo coi quadri, cosi' niente dipende dalla velocita' della macchina
  let ora=performance.now(), nq=0; performance.now=()=>ora; B.seme=1525;
  let quieto=0; const pronto=()=>{ quieto=s.lod.solido(e.pos)&&s.lod.stato.mancano===0&&s.trame.vicine(e.pos)&&s.trame.vicine(vista)?quieto+1:0; return quieto>8; };
  // tempo fermo finche' case, trame e modelli attorno non sono arrivati
  B.aspetta=async(min=0,max=160)=>{ for(let i=0;i<max&&(!pronto()||i<min);i++){ B.semina(B.seme); ora+=80; sosta=true; try{ s.quadro(0); }finally{ sosta=false; } await B.dorme(i<min?20:50); } };
  // un quadro del mondo: mai se il suolo non c'e' ancora, e sempre con lo stesso caso
  B.quadro=async dt=>{ for(let i=0;i<200&&!s.lod.solido(e.pos);i++){ B.semina(B.seme); ora+=50; sosta=true; try{ s.quadro(0); }finally{ sosta=false; } await B.dorme(30); } const k=Math.max(1,Math.ceil(dt/.04)); for(let i=0;i<k;i++){ B.semina(B.seme+(++nq)*7919); ora+=dt/k*1e3; s.quadro(dt/k); await PASSI(); } };
  B.azzera=q=>{ B.seme=q; nq=0; };
  B.carica=async(n=70,dt=1/30)=>{ await B.aspetta(25); for(let i=0;i<n;i++) await B.quadro(dt); await B.aspetta(12); };
  // salto automatico al ciglio
  B.salta=(S,av=1.05,giu=1.2)=>{ const Y=e.yaw,q=e.pos; if(e.stato==='terra'&&(S.sp||0)<=0&&B.giu(q.x+Math.sin(Y)*av,q.z+Math.cos(Y)*av,q.y+2.2)<q.y-giu){ s.tasti.add('Space'); S.sp=14; } S.sp=(S.sp||0)-1; };
})();
