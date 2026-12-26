// Le inquadrature. Ognuna: ora, n quadri, p/a partenza, prepara (una volta), ogni (tasti a ogni quadro), cam (macchina da presa), dt (rallentatore)
(()=>{ const s=savona, e=s.eroe, B=BANCO, V=B.V, {lisc,mix}=B, PI=Math.PI, T=s.tasti;
  const corri=(a,passo)=>{ T.add('KeyW'); if(!passo) T.add('ShiftLeft'); s.dir=[a+PI,-.12]; };
  // segue i punti di un percorso
  const via=(S,P,passo,r=.55)=>{ S.k??=0; while(S.k<P.length-1&&Math.hypot(P[S.k][0]-e.pos.x,P[S.k][1]-e.pos.z)<r) S.k++; const [x,z]=P[S.k]; corri(Math.atan2(x-e.pos.x,z-e.pos.z),passo); };
  // camera che accompagna: az attorno (assoluto), d distanza, h altezza, mira hl, k prontezza, av quanto guarda avanti
  const con=(S,{az,d,h,hl=1.1,f=40,k=.18,ky=.12,av=[0,0]})=>{ const q=e.pos; S.C??=[q.x,q.y,q.z]; S.C[0]+=(q.x-S.C[0])*k; S.C[1]+=(q.y-S.C[1])*ky; S.C[2]+=(q.z-S.C[2])*k; const [x,y,z]=S.C; return {p:[x+Math.sin(az)*d,y+h,z+Math.cos(az)*d],q:[x+av[0],y+hl,z+av[1]],f}; };
  const R=window.RIPRESE={};
  // ---- mercato
  const LANE=[[130.5,-346.5],[130.4,-349],[129.2,-350.2],[128,-351.7],[127.6,-353],[127.6,-354.6],[127.1,-356],[127.6,-357.4],[124,-359.5],[104,-360]];
  R.mercato_lato={ora:9.5,n:110,p:[130.5,3.75,-339.5],a:PI,ogni(j,S){ via(S,LANE); },cam(j,S){ const z=e.pos.z; S.z??=z; S.z+=(z-S.z)*.12; return {p:[119,4.9,S.z-1],q:[128,4.6,S.z-.6],f:40}; }};
  R.mercato_gru={ora:11.3,n:110,p:[130.5,3.75,-339.5],a:PI,ogni(j,S){ via(S,LANE); },cam(j,S){ const k=lisc(j/110); return {p:[mix(118,119.5,k),mix(13,5.6,k),mix(-338,-347,k)],q:[mix(131,128,k),4,mix(-350,-354,k)],f:48}; }};
  R.mercato_spalle={carica:95, /*folla*/ ora:11.3,n:110,p:[130.5,3.75,-339.5],a:PI,ogni(j,S){ via(S,LANE); s.dir=[Math.atan2(LANE[S.k][0]-e.pos.x,LANE[S.k][1]-e.pos.z),-.3]; T.delete('KeyW'); T.add('KeyS'); /* la camera del gioco sta davanti: da dietro il banco le taglia la strada e il gioco nasconde il protagonista */ },cam(j,S){ S.az??=.8; const w=e.yaw+PI-.25; S.az+=Math.atan2(Math.sin(w-S.az),Math.cos(w-S.az))*.08; return con(S,{az:S.az,d:3,h:1.5,hl:1.25,f:50,k:.35}); }};
  // ---- bottega del fornaio
  const tutte=()=>{ for(let i=0;i<9;i++) e.visti.add(i); };
  const FO=[-126.1,3.9,-314.7];
  R.forno={ora:10,n:150,p:[-126.0,4,-316.5],a:0,carica:200,carica2:90,adatta:1,prima:tutte,prepara(){ s.gente.libera((x,z)=>Math.hypot(x+126,z+317)<5); },ogni(j){ if([3,4,45,46,85,86,110,111].includes(j)) T.add('KeyE'); if(j>120) corri(PI); },cam(j){ const k=lisc(j/150); return {p:[FO[0]+mix(1.5,1.2,k),5.5,FO[2]-mix(3.35,2.9,k)],q:[FO[0]+.1,5.05,FO[2]-.7],f:43}; }};
  R.sporta={ora:10,n:80,p:[-126.0,4,-316.5],a:0,carica:200,carica2:90,adatta:1,prima:tutte,prepara(){ s.gente.libera((x,z)=>Math.hypot(x+126,z+317)<5); },ogni(j,S){ if(!S.pr&&[3,4,12,13,20,21,28,29,36,37,44,45].includes(j)) T.add('KeyE'); if(j>52) corri(PI); if(s.consegne.attiva&&!S.pr) S.nota.push('presa@'+(S.pr=j)); },cam(j,S){ return con(S,{az:PI-1.0,d:1.7,h:1.15,hl:.95,f:38,k:.3}); }};
  // ---- tetti
  const TE={a:[[-24.72,21.02,-348.2],.281],b:[[-45.82,18.53,-349.29],6.244],c:[[-56.75,19.56,-331.43],4.98],d:[[107.82,23.73,-451.06],1.038],e:[[3.88,20.72,-366.49],4.952],f:[[53.81,21.96,-408.23],1.57]};
  for(const k in TE) R['tetti_'+k]={ora:{a:9,b:17.5,c:17.5,d:9,e:9.5,f:17}[k],n:165,p:TE[k][0],a:TE[k][1],ogni(j,S){ corri(TE[k][1]); B.salta(S); },cam(j,S){ return con(S,{az:TE[k][1]+PI-.75,d:6.5,h:2.6,hl:.9,f:46,k:.2}); }};
  for(const [k,g,d,h] of [['b',.8,6,3.2],['c',.85,6,3.6],['e',.7,6,3.4],['f',.6,5.5,3.8],['d',.45,5,1.7],['a',2.5,7,2]]) R['tetti2_'+k]={...R['tetti_'+k],cam(j,S){ return con(S,{az:TE[k][1]+PI+g,d,h,hl:.9,f:48,k:.2}); }};
  // ---- bestie
  const cane=(x,z)=>s.animali.lista.filter(a=>a.sp==='cane').sort((a,b)=>Math.hypot(a.x-x,a.z-z)-Math.hypot(b.x-x,b.z-z))[0];
  R.cane={ora:14.8,n:200,p:[-15.3,26.1,-31],a:0,libera:1,prepara(S){ const a=S.a=cane(-15,-29); a.v=0; B.metti([a.x+1.5,a.y+.05,a.z+.8],Math.atan2(-1.5,-.8)); },ogni(j,S){ if(j===8||j===9) T.add('KeyE'); if(j>150) corri(PI*.9,1); },cam(j,S){ const a=S.a; if(!a) return null; S.m??=[(a.x+e.pos.x)/2,a.y,(a.z+e.pos.z)/2]; return {p:[S.m[0]-.2,S.m[1]+.62,S.m[2]-2.1],q:[a.x+.3,a.y+.55,a.z+.1],f:34}; }};
  const PO=[81.9,5.9,-331];
  const gall=p=>({ora:10.5,n:80,p,a:-1.8,ogni(j,S){ const g=S.g||[164.9,-278.7]; if(!S.via){ corri(Math.atan2(g[0]-e.pos.x,g[1]-e.pos.z)); if(Math.hypot(g[0]-e.pos.x,g[1]-e.pos.z)<1) S.via=e.yaw; } else corri(S.via); },cam(j,S){ if(!S.cc){ let m=-1; const az=Math.atan2(8,2.7); for(let k=0;k<24;k++){ const a=k*PI/12, c=[164.9+Math.sin(a)*3.9,4.2,-278.7+Math.cos(a)*3.9], fi=Math.abs(Math.sin(a-az)), l=B.libero([164.9,4.4,-278.7],c)*(.4+fi)+(Math.cos(a-az)<0?0:.4); if(l>m){ m=l; S.cc=c; } } S.nota.push('cam '+S.cc.map(v=>v.toFixed(1))); } return {p:S.cc,q:[164.9,4.35,-278.7],f:50}; }});
  R.galline_a=gall([172,3.6,-279.8]); R.galline_b=gall([157.5,3.7,-280.2]); R.galline_c=gall([172.5,3.7,-275.3]);
  R.cane_segue={ora:14.8,n:90,p:[-15.3,26.1,-31],a:0,libera:1,async prepara(S){ const a=S.a=cane(-15,-29); a.v=0; B.metti([a.x+1.5,a.y+.05,a.z+.8],Math.atan2(-1.5,-.8)); for(let i=0;i<205;i++){ T.clear(); if(i===8||i===9) T.add('KeyE'); await B.quadro(1/30); } S.C=null; S.nota.push('cane '+a.stato); },ogni(j,S){ corri(-2.2,j<200); },cam(j,S){ if(!S.a) return null; const a=S.a,q=e.pos; S.D??=[a.x,a.y,a.z]; for(const [i,v] of [a.x,a.y,a.z].entries()) S.D[i]+=(v-S.D[i])*.2; const u=-2.2+PI-.42; return {p:[S.D[0]+Math.sin(u)*2.3,S.D[1]+.75,S.D[2]+Math.cos(u)*2.3],q:[mix(S.D[0],q.x,.45),S.D[1]+.72,mix(S.D[2],q.z,.45)],f:48}; }};
  // ---- scala, stanghe, corda, fune
  for(const i of [6,19,1,0]) R['scala_'+i]={ora:11,n:120,prepara(S){ const q=S.q=e.scale.L[i]; S.a=Math.atan2(-q.n.x,-q.n.z); const x=q.b.x+q.n.x*3.2,z=q.b.z+q.n.z*3.2; S.p=[x,B.giu(x,z,q.b.y+2)+.03,z]; B.metti(S.p,S.a); },ogni(j,S){ if(!j) B.metti(S.p,S.a); corri(S.a); },cam(j,S){ const q=S.q||(S.q=e.scale.L[i]); S.a??=Math.atan2(-q.n.x,-q.n.z); return con(S,{az:S.a+PI-1.0,d:5,h:1.6,hl:1.2,f:46}); }};
  const stanga=(i,ora)=>({ora,n:150,prepara(S){ const q=S.q=e.corde.L[i], g=e.corde.punto(q,q.len/2); e.pos.set(g.x,g.y-2,g.z); const d=e.corde.L[i+1].c.clone().sub(q.c); S.a=Math.atan2(d.x,d.z); e.yaw=S.a; s.dir=[S.a+PI,-.1]; e.attrezzi.appeso(q,q.len/2); },ogni(j,S){ if(!j) this.prepara(S); T.add('KeyW'); s.dir=[S.a+PI,-.1]; const g=e.appiglio; if(e.stato==='corda'&&g&&j-(S.u||0)>28){ T.add('Space'); S.u=j; } },cam(j,S){ if(S.a===undefined) return null; return con(S,{az:S.a+PI-.12,d:4.2,h:-.3,hl:1.2,f:52,k:.3}); }});
  R.stanghe_35={...stanga(35,11)}; R.stanghe_15={...stanga(15,11)}; R.stanghe_30={...stanga(30,16)};
  const filo=(i,ora,v)=>({ora,n:100,prepara(S){ const q=S.q=e.corde.L[i]; const g=e.corde.punto(q,1); e.pos.copy(g); const d=q.b.clone().sub(q.a); S.a=Math.atan2(d.x,d.z); e.yaw=S.a; s.dir=[S.a+PI,-.1]; e.attrezzi.sulFilo(q,1.2,d.normalize()); },ogni(j,S){ if(!j) this.prepara(S); T.add('KeyW'); s.dir=[S.a+PI,-.1]; },cam(j,S){ if(S.a===undefined) return null; return con(S,{az:S.a+(v||PI*.6),d:7,h:-.6,hl:1,f:40}); }});
  R.filo_104=filo(104,17.8); R.filo_115=filo(115,17.8); R.filo_alba=filo(115,7.2);
  R.filo_piedi={...filo(115,7.2),n:70,cam(j,S){ if(S.a===undefined) return null; const q=e.pos,u=S.a+1.15,k=j/70; return {p:[q.x+Math.sin(u)*1.15,q.y+mix(.10,.22,k),q.z+Math.cos(u)*1.15],q:[q.x+Math.sin(S.a)*.12,q.y+mix(.16,.42,k),q.z+Math.cos(S.a)*.12],f:44,near:.06}; }};
  R.filo_alba.cam=(j,S)=>{ if(S.a===undefined) return null; const k=lisc(j/100); return con(S,{az:S.a+mix(PI*.64,PI*.47,k),d:mix(4.6,10,k),h:mix(-.3,-.9,k),hl:mix(.9,1.3,k),f:44}); };
  const fune=(i,ora)=>({ora,n:130,prepara(S){ const q=S.q=e.corde.L[i]; const alto=q.a.y>q.b.y, u=alto?.8:q.len-.8, g=e.corde.punto(q,u), d=(alto?q.b.clone().sub(q.a):q.a.clone().sub(q.b)); S.a=Math.atan2(d.x,d.z); e.pos.set(g.x,g.y-2.1,g.z); e.yaw=S.a; s.dir=[S.a+PI,-.2]; e.attrezzi.appeso(q,u); },ogni(j,S){ if(!j) this.prepara(S); T.add('KeyW'); s.dir=[S.a+PI,-.2]; },cam(j,S){ if(S.a===undefined) return null; return con(S,{az:S.a+PI-.6,d:5,h:2.4,hl:.8,f:55,k:.3,ky:.3}); }});
  R.fune_134=fune(134,17.5); R.fune_139=fune(139,17.5); R.fune_141=fune(141,17.5); R.fune_144=fune(144,17.5);
  // ---- la Torretta
  const TO=[223,-567];
  R.torre={ora:17.6,n:470,torre:1,prepara:async S=>{ e.visti.clear(); [0].forEach(i=>e.visti.add(i)); B.metti([211.6,2.8,-563.5],1.7); for(let i=0;i<620&&e.pos.y<27;i++){ T.clear(); corri(Math.atan2(TO[0]-e.pos.x,TO[1]-e.pos.z)); await B.quadro(1/30); } S.C=null; S.nota.push('parto da '+e.pos.toArray().map(v=>v.toFixed(1))+' '+e.stato); },ogni(j,S){ corri(Math.atan2(TO[0]-e.pos.x,TO[1]-e.pos.z)); if(e.gira&&!S.g){ S.g=j; S.nota.push('cima@'+j); } if(s.mappa.aperta&&!S.m){ S.m=j; S.nota.push('mappa@'+j); } },cam(j,S){ if(e.gira||s.torre?.attiva||s.mappa?.aperta) return null; return con(S,{az:-1.0,d:7,h:-1.5,hl:1.2,f:50}); }};
  R.torre.dt=(j,S)=>{ if(!S.g) return 1/30; if(S.m) return 1.4/30; const k=(S.u=(S.u||0)+1); return (1+1.9*lisc((k-45)/30)+2.1*lisc((k-88)/14))/30; };
  R.scalata={ora:17.6,n:75,prima:()=>{ e.visti.clear(); e.visti.add(0); },prepara:async S=>{ B.metti([211.6,2.8,-563.5],1.7); for(let i=0;i<620&&e.pos.y<17;i++){ T.clear(); corri(Math.atan2(TO[0]-e.pos.x,TO[1]-e.pos.z)); await B.quadro(1/30); } S.C=null; },ogni(j,S){ corri(Math.atan2(TO[0]-e.pos.x,TO[1]-e.pos.z)); },cam(j,S){ return con(S,{az:-1.75,d:2.9,h:-1.7,hl:1.6,f:58,k:.3,ky:.2}); }};
  // il tuffo: dal merlo della Torretta, 39 metri. Tre macchine sullo stesso salto
  const tuf=(n,cam,dt)=>({ora:17.6,n,p:[223.5,38.65,-564.5],a:1.18,prima(){ for(let i=0;i<9;i++) e.visti.add(i); },ogni(j,S){ s.dir=[1.18+PI,-.2]; if(j>=20&&j<23) T.add('Space'); },cam,dt});
  R.tuffo_a=tuf(130,(j,S)=>con(S,{az:4.0,d:4.6,h:1.6,hl:.9,f:55,k:.5,ky:.35}));
  R.tuffo_b=tuf(130,(j,S)=>({p:[238,3.2,-549],q:[226,Math.max(1.5,e.pos.y*.9),-563.5],f:50}));
  // appena sotto il pelo dell'acqua il protagonista si vela (come nella modalita' foto): si vede solo lo spruzzo, mai il nuoto
  R.spruzzo=tuf(170,(j,S)=>({p:[229.1,.95,-567.6],q:[227.75,mix(2.3,1.45,lisc((j-92)/22)),-562.7],f:44}),(j,S,E)=>{ if(E.stato==='acqua'){ E.velato=true; const k=(S.u=(S.u||0)+1); return mix(1/60,1/95,lisc(k/12)); } return mix(1/30,1/75,lisc((j-94)/8)); });
  R.tuffo_c=tuf(130,(j,S)=>con(S,{az:2.75,d:7,h:.6,hl:.7,f:50,k:.8,ky:.8}));
  // ==== secondo montaggio
  const K=(a,b,h)=>[-14.5+.671*a+.742*b,h,-14.5+.742*a-.671*b], tratto=(j,a,b)=>Math.min(1,Math.max(0,(j-a)/(b-a)));
  const verso=(x,z,passo)=>corri(Math.atan2(x-e.pos.x,z-e.pos.z),passo);
  // camera su due punti, con un solo movimento lento e continuo
  const carr=(n,p0,p1,q0,q1,f0,f1=f0)=>j=>{ const k=j/n; return {p:p0.map((v,i)=>mix(v,p1[i],k)),q:q0.map((v,i)=>mix(v,q1[i],k)),f:mix(f0,f1,k)}; };
  const NT=[222.2,-579], CT=[222.15,-555];
  const sale=(ora,quota,n,cam,dt)=>({ora,n,fissa:1,prima:()=>{ e.visti.clear(); e.visti.add(0); },async prepara(S){ B.metti([NT[0],B.giu(...NT,30)+.05,NT[1]],0); for(let i=0;i<900&&e.pos.y<quota;i++){ T.clear(); verso(...CT); await B.quadro(1/30); } S.C=null; S.nota.push('parte '+e.pos.toArray().map(v=>v.toFixed(1))+' '+e.stato); },ogni(){ verso(...CT); },cam,dt});
  R.tor_lontano=sale(8.3,9,180,carr(180,[264,27,-634],[256,25,-626],[219,21,-560],[221,22,-562],31,28));
  R.tor_vicino=sale(7.4,20,120,(j,S)=>con(S,{az:PI-.95+j*.0012,d:6.5,h:2.2,hl:.9,f:48,k:.12,ky:.1}));
  // Brandale
  R.bra_corsa={ora:12.3,n:150,fissa:1,p:[77.6,20.4,-321.9],a:PI,prima:tutte,prepara(){ this.p[1]=B.giu(this.p[0],this.p[2],40)+.03; },ogni(j,S){ if(j<4) return; if(e.stato==='parete'||e.stato==='corda') return verso(e.pos.x,-345); verso(75.2,-332); },cam:carr(150,[91,33,-309],[89,33,-310.5],[74,23.5,-327],[75.5,26.5,-328],50)};
  R.bra_sale={ora:12.3,n:150,fissa:1,libera:1,p:[74,22.3,-326.5],a:PI,prima:tutte,async prepara(S){ for(let i=0;i<900&&e.pos.y<33;i++){ T.clear(); verso(e.pos.x,-340); await B.quadro(1/30); } S.C=null; S.nota.push('parte '+e.pos.toArray().map(v=>v.toFixed(1))+' '+e.stato); },ogni(){ verso(e.pos.x,-340); },cam:(j,S)=>con(S,{az:-.55,d:7.5,h:6.5,hl:-2.5,f:62,k:.1,ky:.1,av:[4,0]})};
  R.tor_cima=sale(8.0,27.5,520,(j,S)=>{ if(e.gira||s.torre?.attiva||s.mappa?.aperta) return null; return con(S,{az:PI-.75,d:10,h:1.5,hl:1.2,f:50,k:.12,ky:.1}); },R.torre.dt);
  { const o=R.tor_cima.ogni; R.tor_cima.ogni=(j,S)=>{ o(); if(e.gira&&!S.g){ S.g=j; S.nota.push('cima@'+j); } if(s.mappa.aperta&&!S.m){ S.m=j; S.nota.push('mappa@'+j); } }; }
  // duomo
  const avA=Math.atan2(.671,.742);
  R.duo_sale={ora:18.2,n:170,fissa:1,p:K(-13,-7.6,26.6),a:avA,prima:tutte,ogni(){ const q=e.stato==='parete'?K(20,-5,0):K(-.2,-5.05,0); verso(q[0],q[2]); },cam:carr(170,K(-19,-15,30.5),K(-16,-14.5,34),K(-3,-3.8,30.5),K(-1.5,-4.2,33.5),46)};
  R.duo_colmo={ora:18.3,n:210,fissa:1,p:K(9.6,0,45.2),a:avA,prima:tutte,ogni(j){ const q=K(30,0,0); if(j<70) verso(q[0],q[2],1); },cam:carr(210,K(4.5,-6.5,47.8),K(8,-9.5,49.6),K(17,0,45.7),K(18,0,45.7),50)};
  R.finale={ora:18.3,n:180,fissa:1,esp:.62,p:K(17.5,-4.4,43.5),a:Math.atan2(.742,-.671),prima:tutte,ogni(j,S){ const q=K(18.3,14,0); s.dir=[Math.atan2(q[0]-e.pos.x,q[2]-e.pos.z),-1.5]; if(e.stato==='terra'&&S.vol) return; T.add('KeyS'); T.add('ShiftLeft'); /* camera del gioco a picco sopra di lui: sotto quota 44 il gioco la crede dentro il duomo e alza la luce */ { const b=.742*(e.pos.x+14.5)-.671*(e.pos.z+14.5); if(b>-.1&&e.stato==='terra') T.add('Space'); } if(e.stato==='aria'&&j>20) S.vol=1; },cam:carr(180,K(26.7,11.9,41.6),K(26.5,11.9,41.6),K(18,3.2,45.6),K(18.1,7.3,42.8),41),dt(j,S,E){ return S.vol?1/120:1/30; }};
  // strada: via i soli passanti che finirebbero sul percorso
  const lungo=(P,r)=>(x,z)=>{ for(let i=1;i<P.length;i++){ const [ax,az]=P[i-1],[bx,bz]=P[i],dx=bx-ax,dz=bz-az,u=Math.min(1,Math.max(0,((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz||1))); if(Math.hypot(x-ax-dx*u,z-az-dz*u)<r) return true; } return false; };
  R.mercato_spalle.sgombra=lungo([[130.5,-338],...LANE],2.6); R.mercato_spalle.fissa=1; R.mercato_gru.fissa=1;
  // ---- volo sui vicoli: camera sola. Curva di Catmull-Rom percorsa a lunghezza costante, partenza e arrivo dolci
  const cat=(P,u)=>{ const n=P.length-1,i=Math.min(n-1,Math.floor(u*n)),f=u*n-i,g=k=>P[Math.min(n,Math.max(0,k))]; return [0,1,2].map(a=>{ const p0=i?g(i-1)[a]:2*g(0)[a]-g(1)[a],p1=g(i)[a],p2=g(i+1)[a],p3=i+2>n?2*g(n)[a]-g(n-1)[a]:g(i+2)[a]; return .5*(2*p1+(p2-p0)*f+(2*p0-5*p1+4*p2-p3)*f*f+(3*p1-p0-3*p2+p3)*f*f*f); }); };
  const passo=(P,N=400)=>{ const L=[0]; let a=cat(P,0); for(let i=1;i<=N;i++){ const b=cat(P,i/N); L.push(L[i-1]+Math.hypot(b[0]-a[0],b[1]-a[1],b[2]-a[2])); a=b; } return k=>{ const l=k*L[N]; let i=1; while(i<N&&L[i]<l) i++; return (i-1+(l-L[i-1])/(L[i]-L[i-1]||1))/N; }; };
  const dolce=(k,r=.18)=>{ const v=1/(1-r); return k<r?v*k*k/(2*r):k>1-r?1-v*(1-k)*(1-k)/(2*r):v*(k-r/2); };
  const DIR=[]; for(const x of [-1,0,1]) for(const y of [-1,0,1]) for(const z of [-1,0,1]) if(x||y||z) DIR.push(new V(x,y,z).normalize());
  const volo=(ora,n,P,Q,f,centro)=>{ const u=passo(P); return {ora,n,fissa:1,libera:1,carica:160,carica2:60,p:centro,a:0,prepara(){ e.velato=true; },ogni(){ e.velato=true; },cam(j,S){ const k=dolce(Math.max(0,j)/(n-1)), p=cat(P,u(k)); if(S.jl!==j){ S.jl=j; let m=9; const o=new V(...p); for(const d of DIR){ const h=s.lancia(o,d,3); if(h) m=Math.min(m,h.distance); } (S.lib??=[]).push(+m.toFixed(2)); if(j===n-1) S.nota.push('libero min '+Math.min(...S.lib)+' al '+S.lib.indexOf(Math.min(...S.lib))); } return {p,q:cat(Q,k),f}; }}; };
  R.volo_a=volo(10.5,150,[[84,27,-392],[87,19,-380],[90,12,-368],[94,10.3,-355],[96,10.5,-344],[95,12,-335]],[[88,12,-372],[92,8.5,-359],[95.5,8.5,-346],[94,10,-333],[82,15,-328],[74,24,-331]],62,[93,5.2,-358]);
  R.volo_b=volo(10.5,156,[[61.8,27,-430],[61.2,18.5,-441],[60.2,12.8,-452],[58,11.4,-463],[53.5,11.6,-474],[47,12.2,-485]],[[61,13,-450],[59.5,10,-461],[57,9.5,-472],[51,10,-484],[43,11,-497],[34,13,-511]],60,[54,7,-474]);
  R.duo_sale.sgombra=(()=>{ const P=[[-20,-8.6],[-13,-7.6],[-1.6,-5.4]].map(([a,b])=>{ const q=K(a,b,0); return [q[0],q[2]]; }); return lungo(P,2.2); })();
  // la Torretta dal lato del mare, in pieno sole: si parte dall'acqua (mai inquadrata) e si gira solo da mezza parete in su
  const mare=(quota,n,cam,dt)=>({...sale(8.0,quota,n,cam,dt),async prepara(S){ B.metti([230.5,-1.2,-566.3],-PI/2); e.stato='acqua'; for(let i=0;i<1300&&e.pos.y<quota;i++){ T.clear(); verso(200,-566.3); await B.quadro(1/30); } S.C=null; S.nota.push('parte '+e.pos.toArray().map(v=>v.toFixed(1))+' '+e.stato); },ogni(j,S){ verso(200,-566.3); if(e.gira&&!S.g){ S.g=j; S.nota.push('cima@'+j); } }});
  R.tor_lontano=mare(12,150,carr(150,[284,24,-616],[277,23,-612],[218,22.5,-560],[219.8,24,-562],24.5,21.5));
})();
(()=>{ const R=RIPRESE,B=BANCO; R.pianta={ora:12,n:1,p:[93,5.2,-474],a:0,carica:20,fissa:1,cam:()=>({p:[120,330,-478],q:[120,0,-480],f:60})}; })();
(()=>{ const R=RIPRESE; R.pianta2={ora:12,n:1,p:[93,5.2,-300],a:0,carica:20,fissa:1,cam:()=>({p:[110,330,-230],q:[110,0,-232],f:60})};
 const W=[-.912,-.37]; const fe=(ora,x,y,z,dir=W,pit=3.3,f=20)=>({ora,n:1,p:[93,5.2,-300],a:0,carica:12,fissa:1,esp:.75,cam:()=>({p:[x,y,z],q:[x+dir[0]*100,y+Math.tan(pit*Math.PI/180)*100,z+dir[1]*100],f})});
 const T=(a,b,d,y)=>[a+.912*d,y,b+.37*d];
 R.sf_1=fe(18.05,...T(72,-330,90,34)); R.sf_2=fe(18.05,...T(72,-330,150,32)); R.sf_3=fe(18.05,...T(72,-330,220,32)); R.sf_4=fe(18.05,...T(0,5,110,46)); R.sf_5=fe(18.05,...T(0,5,180,42)); R.sf_6=fe(18.05,...T(40,-420,160,30)); R.sf_7=fe(6,150,30,-450,[.99,.02]); R.sf_8=fe(6,110,32,-330,[.99,.02]); R.sf_9=fe(18.05,...T(60,-250,120,34)); })();
RIPRESE.pianta3={ora:12,n:1,p:[-90,5.2,-100],a:0,carica:20,fissa:1,cam:()=>({p:[-60,330,-40],q:[-60,0,-42],f:60})};
(()=>{ const R=RIPRESE; // prove di sfondo: da dove, verso dove, obiettivo, alzo del sole
 const s1=(p,q,f,el=9,pit=3)=>{ const dx=q[0]-p[0],dz=q[1]-p[2],r=Math.hypot(dx,dz); return {ora:18,sole:[dx,dz,el],n:1,p:[60,6,-200],a:0,carica:14,fissa:1,esp:.75,cam:()=>({p,q:[p[0]+dx/r*100,p[1]+Math.tan(pit*Math.PI/180)*100,p[2]+dz/r*100],f})}; };
 R.sg_a=s1([60,30,-230],[-20,10],24); R.sg_b=s1([72,40,-315],[-10,10],20); R.sg_c=s1([150,32,-300],[0,10],20); R.sg_d=s1([-100,34,-200],[0,20],26); R.sg_e=s1([40,34,-175],[-20,10],38,12,4); R.sg_f=s1([-20,36,-260],[0,10],22); R.sg_g=s1([120,34,-180],[-10,-10],30); R.sg_h=s1([-160,30,-130],[0,5],26); R.sg_i=s1([-110,32,-40],[0,-20],36); R.sg_l=s1([200,34,-330],[10,-20],18); R.sg_m=s1([60,30,-140],[-15,10],45,14,5); R.sg_n=s1([100,26,-60],[-20,-20],40,12,4); })();
// ---- alternative del salto finale: corsa vera, stacco vero; camera e sole calcolati sul punto del volo a braccia aperte
(()=>{ const R=RIPRESE,s=savona,e=s.eroe,B=BANCO,PI=Math.PI,G=PI/180; const tutte=()=>{ for(let i=0;i<9;i++) e.visti.add(i); };
 const alt=(x,z,off,l,f,E,o={})=>{ const [tx,tz]=o.t||[8,8], a0=Math.atan2(tz-z,tx-x)+off*G, ux=Math.cos(a0),uz=Math.sin(a0), jx=-uz*l,jz=ux*l, ya=Math.atan2(jx,jz);
  const guida=S=>{ s.tasti.clear(); if(!S.vol){ s.tasti.add('KeyW'); s.tasti.add('ShiftLeft'); } s.dir=[ya+PI,-.3]; const u=(e.pos.x-x)*jx+(e.pos.z-z)*jz; if(!S.vol&&u>S.ciglio-.45) { s.tasti.add('Space'); s.tasti.add('KeyW'); s.tasti.add('ShiftLeft'); } if(e.stato==='aria'&&u>S.ciglio-1.2) S.vol=true; };
  return {ora:18,sole:[ux,uz,E],n:60,fissa:1,esp:o.esp||.7,p:[x,6,z],a:ya,libera:1,prima:tutte,
   async prepara(S){ const q=k=>B.giu(x+jx*k,z+jz*k,90); let c=0; while(c<4&&q(c+.1)>q(0)-1.6) c+=.1; S.ciglio=c; S.p0=[x-jx*(o.cor||6),q(-(o.cor||6))+.05,z-jz*(o.cor||6)]; B.metti(S.p0,ya); for(let i=0;i<8;i++) await B.quadro(1/30); let t=0,mu=0; S.vol=false; for(let i=0;i<150;i++){ guida(S); await B.quadro(1/60); if(S.vol){ t+=1/60; if(e.stato!=='aria') break; mu=Math.max(mu,e.mulino||0); if(Math.abs(t-.5)<.009) S.H=e.pos.toArray(); } } S.volo=t; S.nota.push('ciglio '+c.toFixed(1)+' volo '+t.toFixed(2)+' mul '+mu.toFixed(2)+' H '+(S.H||[]).map(v=>v.toFixed(1))+' fine '+e.stato); if(!S.H) S.H=[x+jx*3,q(0)+1.2,z+jz*3]; B.metti(S.p0,ya); S.vol=false; for(let i=0;i<8;i++) await B.quadro(1/30); S.pr=1; },
   ogni(j,S){ guida(S); },
   cam(j,S){ const H=S.H||[x+jx*3,B.giu(x,z,90)+1.2,z+jz*3], D=1.8/(2*(o.fig||.28)*Math.tan(f*G/2)), c=Math.cos(E*G), C=[H[0]-ux*c*D,H[1]+1.0-Math.sin(E*G)*D,H[2]-uz*c*D], a=a0-off*(o.lato??.6)*G, pi=(E-(o.su??.2)*f)*G; return {p:C,q:[C[0]+Math.cos(a)*50,C[1]+Math.tan(pi)*50,C[2]+Math.sin(a)*50],f}; },
   dt(j,S){ return S.vol?1/40:1/30; }}; };
 window.ALT=alt;
 R.a1=alt(-51,-199,-6,-1,24,9); R.a2=alt(-60,-292,-6,1,20,8); R.a3=alt(-18,-238,6,1,22,9); R.a4=alt(212,-249,-3,1,20,8); R.a5=alt(131,-243,-6,1,22,9); R.a6=alt(60,-316,-3,1,17,8,{cor:5}); R.a7=alt(-104,-242,6,-1,26,9); R.a8=alt(-72,-27,8,-1,40,15); R.a9=alt(178,-260,-9,1,20,9,{t:[72,-330],cor:3}); R.a10=alt(-59,-197,3,1,30,10); })();

{ const R=RIPRESE,a=ALT; R.b1=a(72,-264,6,-1,22,9,{cor:4.5}); R.b2=a(90,-273,-4,1,20,9,{cor:5}); R.b3=a(111,-213,4,1,26,10); R.b4=a(-90,18,-6,1,38,15,{cor:5}); R.b5=a(-111,-42,6,1,34,14,{cor:5}); R.b6=a(-56,-146,7,-1,30,11); R.b7=a(-158,-257,-5,1,18,8); R.b8=a(-57,-229,6,1,17,8); R.b9=a(149,-309,-5,-1,18,8); R.b10=a(60,-318,-4,1,18,8,{cor:3}); }
