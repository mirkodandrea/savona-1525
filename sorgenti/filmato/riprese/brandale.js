// Il Brandale da vicino: si comincia sopra le sue mani, con la piazza sotto; poi la macchina scende lungo il muro, si scosta e guarda in su: bifora e merli
(()=>{ const s=savona,e=s.eroe,B=BANCO,{lisc,mix}=B,T=s.tasti,R=RIPRESE,PI=Math.PI;
 // faccia: punto del muro a meta' larghezza, normale verso fuori, la: spostamento di lato (m, verso destra di chi guarda il muro)
 window.BRA=(o)=>{ const {c,n,la=0,y0=41,ora=9.6,K,nq=98}=o, d=[n[1],-n[0]] /* destra di chi guarda il muro da fuori */, P=(f,l,y)=>[c[0]+n[0]*f+d[0]*l,y,c[1]+n[1]*f+d[1]*l], lat=()=>(e.pos.x-c[0])*d[0]+(e.pos.z-c[1])*d[1];
  const sale=()=>{ const k=Math.max(-2.5,Math.min(2.5,(la-lat())*2)); const a=Math.atan2(-n[0]*8+d[0]*k,-n[1]*8+d[1]*k); T.add('KeyW'); T.add('ShiftLeft'); s.dir=[a+PI,-.12]; }, tr=TRAI(K);
  return {ora,n:nq,fissa:1,libera:1,carica:90,p:[82.2,6,-329.9],a:0,prima:()=>{ for(let i=0;i<9;i++) e.visti.add(i); },
   async prepara(S){ const p=P(1.2,la,y0-2.2); B.metti(p,Math.atan2(-n[0],-n[1])); e.stato='aria'; let k=0; for(;k<200&&(e.stato!=='parete'||e.pos.y<y0);k++){ T.clear(); sale(); await B.quadro(1/30); } S.nota.push('parte '+k+' '+e.stato+' '+e.pos.toArray().map(v=>v.toFixed(1))); S.Y=e.pos.y; },
   ogni(j){ PIATTO.value.x=1; /* il capo sparisce sotto il cappuccio, che salendo lo schiaccia: di faccia non si vede mai */ if(j) sale(); },
   cam(j,S){ if(S.j!==j){ S.j=j; S.Y??=e.pos.y; S.Y+=(e.pos.y-S.Y)*.14; } const r=tr(j), Y=S.Y; const g=([f,l,h])=>P(f,la+l,Y+h); return {p:g(r.p),q:g(r.q),f:r.f,near:.15}; } }; };
 // K: quadro, macchina [fuori, lato, alto], mira [fuori, lato, alto], fov
 const K=[[-20,1.95,-.85,3.5,.25,.02,1.55,52],[0,2.1,-.95,3.4,.25,.02,1.55,52],[28,2.8,-1.5,2.7,.2,.05,1.5,53],[60,4.4,-2.3,.9,0,.25,2.35,58],[97,5.3,-2.7,-.2,0,.4,3.15,64],[120,5.6,-2.8,-.5,0,.4,3.3,64]];
 // faccia di mezzogiorno: prende il sole del mattino e ha dietro il porto. Provate anche ponente (verso la piazza: tutta in ombra, e la piazza non entra comunque) e levante
 R.bra6=BRA({c:[76,-328.9],n:[0,1],la:-.9,K,ora:9.6});
})();
