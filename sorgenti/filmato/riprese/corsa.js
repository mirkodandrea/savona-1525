// La rincorsa: scatto vero del gioco (tasti, fisica, passi del gioco, nessun rallentamento) sul colmo del duomo verso il vuoto della facciata, da destra a sinistra, macchina a filo d'ardesia che lo accompagna. Sole e tinta della posa finale.
(()=>{ const s=savona,e=s.eroe,B=BANCO,{mix,lisc}=B,T=s.tasti,PI=Math.PI,G=PI/180;
 const K=(a,b)=>[-14.5+.671*a+.742*b,-14.5+.742*a-.671*b], AZ=Math.atan2(-.671,-.742), F=[.742,-.671], D=[-.671,-.742];
 // solo per questa ripresa: spariscono croce, basamento, legni e corde, che stanno proprio sul colmo
 window.SGOMBRA=v=>s.S.traverse(o=>{ if(o.isMesh&&(o.name==='gente'&&!o.geometry.attributes.aP||/^cattedrale\|/.test(o.name)&&!/tetto|strisce|muratura|lavagna/.test(o.name))){ if(v){ o.userData.vis0??=o.visible; o.visible=false; } else if(o.userData.vis0!=null){ o.visible=o.userData.vis0; delete o.userData.vis0; } } });
 window.CORSA8=o=>{ const c={a0:17,b:0,dist:2.1,h:.10,qh:.42,av:.5,f:42,el:7,fuori:0,raggio:7,n:96,cont:0,esp:.95,sy:.25,salta:.5,...o}, w=c.fuori*G, sx=F[0]*Math.cos(w)-F[1]*Math.sin(w), sz=F[1]*Math.cos(w)+F[0]*Math.sin(w);
  const p0=K(c.a0,c.b), lungo=q=>(q.x+14.5)*.671+(q.z+14.5)*.742, lato=q=>(q.x+14.5)*.742-(q.z+14.5)*.671;
  return {ora:18,sole:[sx,sz,c.el],n:c.n,fissa:1,libera:1,esp:c.esp,p:[p0[0],46,p0[1]],a:AZ,carica:60, prima(){ for(let i=0;i<9;i++) e.visti.add(i); CIELORO.value=.7; SOLEGRANDE.value=1; DISCOF.value=1.6; RAGGIOF.value=(c.raggio/2.563)**2; UCC(false); NETTA(true); TETTOMAX.value=.26; },
   prepara(){ this.p[1]=B.giu(p0[0],p0[1],50)+.03; B.metti(this.p,AZ); },
   ogni(j,S){ SGOMBRA(true); s.S.fog.density=1.4e-4; s.S.fog.color.setRGB(.80,.40,.20); if(e.stato==='terra'&&S.vol) return; T.add('KeyW'); T.add('ShiftLeft'); const k=lato(e.pos)-c.b; s.dir=[AZ+PI+Math.max(-.2,Math.min(.2,k*.35)),-.12]; if(!S.vol&&lungo(e.pos)<c.salta+(e.velo||0)/60) T.add('Space'); if(e.stato==='aria'&&!S.vol){ S.vol=1; S.jv=j; S.nota.push('cosce '+['thigh_l','thigh_r'].map(n=>{ const i=e.scheletro.IX[n]*4; return Array.from(e.scheletro.A.D.slice(i,i+4),x=>x.toFixed(2)).join()+' vero '+VOLO[1].D.slice(i,i+4).map(x=>x.toFixed(2)).join(); }).join(' | ')); S.nota.push('stacco@'+j+' a='+lungo(e.pos).toFixed(2)); } },
   cam(j,S){ const q=e.pos,a=lungo(q); S.y??=q.y; S.y+=(q.y-S.y)*(S.vol?.0:c.sy); const P=K(a,c.b-c.dist), y=S.y+c.h; return {p:[P[0]+D[0]*c.av*.6,y,P[1]+D[1]*c.av*.6],q:[q.x+D[0]*c.av,S.y+c.qh,q.z+D[1]*c.av],f:c.f,near:.2}; }, dt:()=>1/30 }; };
 // la stessa corsa, ma dalle pose di corsa_pose.js (corsa vera + ultimo appoggio e spinta senza soste, piedi fermi a terra: le scrive corsa_fai.mjs). Macchina su una retta, sempre alla stessa distanza da lui.
 window.CORSA9=o=>{ const c={dist:2.1,h:.10,qh:.42,av:.5,...o}, r=CORSA8(c), F=CORSAF, a=j=>{ const q=F.L[j].pos; return (q[0]+14.5)*.671+(q[2]+14.5)*.742; }, st={j:0};
  const metti=j=>{ const q=F.L[j]; st.j=j; e.regia.pos.set(...q.pos); e.regia.yaw=q.yaw; e.regia.velo=j<F.stacco?Math.min(7.2,j?(a(j-1)-a(j))*30:0):7.2; };
  return {...r,n:F.L.length, async prepara(S){ this.p[1]=B.giu(p0_[0],p0_[1],50)+.03; e.passo=dt=>e.recita(dt); e.regia={pos:new B.V(...F.L[0].pos),yaw:F.L[0].yaw,velo:0,suolo:null,posa:A=>{ const q=F.L[st.j]; A.D.set(q.D); A.p.set(...q.p); }}; metti(0); },
   ogni(j,S){ SGOMBRA(true); window.LARGA=c.larga??.10; s.S.fog.density=1.4e-4; s.S.fog.color.setRGB(.80,.40,.20); metti(j); },
   cam(j){ const q=F.L[j].pos,x=a(j),y=F.retta[0]+F.retta[1]*x,P=K(x,-c.dist); return {p:[P[0]+D[0]*c.av*.6,y+c.h,P[1]+D[1]*c.av*.6],q:[q[0]+D[0]*c.av,y+c.qh,q[2]+D[1]*c.av],f:42,near:.2}; } }; };
 const p0_=K(17,0); RIPRESE.corsa8v=CORSA8(); RIPRESE.corsa8=CORSA9();
})();
