// L'inizio di una partita nuova: dall'alto sopra i tetti la camera scende in strada accanto a una porta; la porta si apre, chi si guida esce dando le spalle, si tira su il cappuccio e alza il capo verso la cattedrale. Il viso non si vede mai.
// La camera finisce esattamente dov'e' quella del gioco: i comandi passano senza stacco. Si salta con qualunque tasto, e si arriva nello stesso posto.
import * as THREE from 'three'; import { creaCappuccio } from './cappuccio.js';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z), lim=(v,a,b)=>Math.min(b,Math.max(a,v)), li=(a,b,v)=>{ v=lim((v-a)/(b-a),0,1); return v*v*v*(v*(v*6-15)+10); }, mix=(a,b,k)=>a+(b-a)*k;
const PORTA=[-10.834,-63.077], ZV=.19, T_PORTA=3.65, T_VIA=4.75, PASSO=1.24, C0=7.55;      // C0: le mani partono verso il cappuccio
// dal fondo della stanza alla soglia, dritto in mezzo al vano, e solo dopo la curva verso la cattedrale
const STRADA=[[-9.41,-62.14],[-9.92,-62.64],[-10.40,-62.97],[-10.85,-63.08],[-11.37,-63.00],[-12.00,-62.75],[-12.62,-62.15],[-13.12,-61.20],[-13.65,-59.55],[-14.45,-57.5],[-15.25,-55.6]];
export const INIZIO={p:[-15.25,24.7,-55.6],yaw:.10,pit:.07};      // da qui comincia chi gioca, con o senza la scena
// quello che si deve avere gia' prima di partire
export const PUNTI=[V(-15.25,25.5,-55.6),V(-14.3,25.5,-67),V(-22,54,-126)], LUNGO=[V(-16,40,-95),V(-14.3,28,-73)];
// curva morbida (velocita' e accelerazione continue) per punti dati a istanti qualsiasi
function curva(T,Y){ const n=T.length, h=[], a=[], m=Array(n).fill(0), c=[], d=[]; for(let i=0;i<n-1;i++) h.push(T[i+1]-T[i]); for(let i=0;i<n;i++){ if(!i){ a.push(0); c.push(.5); d.push(3*(Y[1]-Y[0])/h[0]/h[0]); } else if(i===n-1){ const w=2-c[i-1]; m[i]=(-3*(Y[i]-Y[i-1])/h[i-1]/h[i-1]*1-d[i-1])/w; } else { const A=h[i-1]/(h[i-1]+h[i]), B=1-A, r=6*((Y[i+1]-Y[i])/h[i]-(Y[i]-Y[i-1])/h[i-1])/(h[i-1]+h[i]), w=2-A*c[i-1]; c.push(B/w); d.push((r-A*d[i-1])/w); } } for(let i=n-2;i>=0;i--) m[i]=d[i]-c[i]*m[i+1];
  return t=>{ t=lim(t,T[0],T[n-1]); let i=0; while(i<n-2&&t>T[i+1]) i++; const x=t-T[i], y=T[i+1]-t, H=h[i]; return (m[i]*y*y*y+m[i+1]*x*x*x)/(6*H)+(Y[i]/H-m[i]*H/6)*y+(Y[i+1]/H-m[i+1]*H/6)*x; }; }
export function creaIntro({cam,cinema,S,eroe,gente,usci,lancia,sguardo,suoni,fov,avviso,fine}){
  let s=null, stoffa=null, fovG=0; const carica=creaCappuccio().then(c=>stoffa=c).catch(e=>console.warn('cappuccio non arrivato',e.message)), Pg=V(), Qg=new THREE.Quaternion(), Pc=V(), Lc=V(), Qc=new THREE.Quaternion(), M=new THREE.Matrix4(), SU=V(0,1,0), GIU=V(0,-1,0), pr=V(), po=V(), di=V(), pa=V(), na=V(), nd=V(), me=V(), q=new THREE.Quaternion(), E=new THREE.Euler(), e3=(x,y,z)=>q.setFromEuler(E.set(x,y,z)), F=gente.F;
  const passeggio={x:0,z:0,y:24.5,vis:true,v:0,dx:0,dz:1};      // la gente gira al largo anche dalla camera
  function prepara(){ const d=usci().trova(...PORTA,.6), curvaS=new THREE.CatmullRomCurve3(STRADA.map(([x,z])=>V(x,0,z)),false,'centripetal'); curvaS.arcLengthDivisions=600; const D=curvaS.getLength(), M0=d.q.M[d.i], inv=M0.clone().invert(), soglia=d.p.y+.13;
    const l_=V(), suolo=(x,z)=>{ l_.set(x,d.p.y,z).applyMatrix4(inv); if(l_.z>-.40&&Math.abs(l_.x)<2) return soglia-.03*li(.2,.5,l_.z); const h=lancia(V(x,d.p.y+1.1,z),GIU,3); return h?h.point.y:d.p.y; };
    // andatura: parte, rallenta un poco mentre le mani sono occupate, si ferma
    const P=[]; { const dt=1/240; let x=0,v=0,t=T_VIA; while(x<D-.0015&&P.length<240*20){ const vuole=Math.min(PASSO-.16*li(C0,C0+.8,t)*(1-li(C0+2.2,C0+3,t)),Math.sqrt(2*.75*Math.max(0,D-x))+.02); v+=lim(vuole-v,-1.6*dt,2.4*dt); P.push([x,v]); x+=v*dt; t+=dt; } }
    const Yq=[]; for(let i=0;i<=120;i++){ const p=curvaS.getPointAt(i/120); Yq.push(suolo(p.x,p.z)); } const liscia=u=>{ let a=0,w=0; for(let i=-6;i<=6;i++){ const k=Math.exp(-i*i/9), x=lim(u*120+i,0,120), j=Math.min(119,x|0); a+=k*mix(Yq[j],Yq[j+1],x-j); w+=k; } return a/w; };
    const tF=T_VIA+P.length/240, st={d,inv,D,suolo,tF,T:tF+1.7}; const tan=V(); st.dove=(t,o)=>{ const i=(t-T_VIA)*240, k=lim(i,0,P.length-1), j=k|0, x=i<=0?0:i>=P.length-1?D:P[j][0]+(k-j)/240*P[j][1], u=lim(x/D,0,1); curvaS.getPointAt(u,o.pos); o.pos.y=liscia(u); curvaS.getTangentAt(u,tan); o.yaw=Math.atan2(tan.x,tan.z); o.yaw=mix(o.yaw,INIZIO.yaw,li(tF-1.4,tF+.3,t)); o.velo=i<=0||i>=P.length-1?0:P[j][1]; return o; };
    // la strada della camera: prima punti nel mondo, poi attorno a chi cammina (angolo dal davanti, distanza, quota, mira)
    const K=[[0,-22,54,-126,-7,37,-20,42],[1.2,-19.6,47,-110,-8.5,33,-32,42],[2.3,-15.8,38.4,-93,-10.6,29.0,-48,42],[3.3,-14.6,30.9,-78.8,-11.2,26.3,-59.5,41],[4.2,-14.1,27.75,-70.4,-11.0,25.4,-62.8,40],[5.0,-13.95,26.75,-67.5,-10.95,25.25,-62.9,40],[5.9,-13.65,26.35,-66.75,-11.05,25.25,-62.9,39],[6.85,-13.05,26.2,-66.6,-11.55,25.4,-62.5,37.5]]; const o={pos:V()};
    // da qui la camera gli tiene dietro: scostamento da chi cammina (est, su, sud), quota della mira e quanto si guarda oltre
    for(const [t,x,h,z,m,av,f] of [[7.80,.05,1.85,-4.05,1.35,.5,37],[8.95,.40,1.80,-2.85,1.42,.4,37],[10.25,.30,1.76,-2.5,1.45,.5,38],[11.65,-.05,1.66,-2.7,1.52,1.0,40],[tF,-.52,1.52,-3.2,1.8,2.5,44],[tF+1.7,-.74,1.45,-3.5,2.1,3,46]]){ st.dove(t,o); K.push([t,o.pos.x+x,o.pos.y+h,o.pos.z+z,o.pos.x+Math.sin(o.yaw)*av,o.pos.y+m,o.pos.z+Math.cos(o.yaw)*av,f]); }
    const T=K.map(k=>k[0]); st.K=[1,2,3,4,5,6,7].map(i=>curva(T,K.map(k=>k[i]))); return st; }
  // le mani vanno all'orlo dietro il collo, lo portano sopra il capo e fin sulla fronte, lo sistemano e lo lasciano
  const G1=C0+.95, G2=G1+2.15, G3=G2+.45, G4=G3+.95;
  const SALE=curva([0,.12,.55,1.42,1.92,2.05],[1.52,1.50,1.15,.50,.03,0]);      // tempo lungo proprio dove la stoffa passa il capo
  const orlo=t=>{ const T=stoffa.T; if(t<G1) return T; return Math.max(0,SALE(t-G1-.10))+(T-1.52)*(1-li(G1-.1,G1+.5,t))+.035*Math.sin(Math.PI*li(G2-.02,G3,t)); };
  // dove guarda, e quando: prima la testa, poi le spalle. Ogni voce: da quando, punto nel mondo (o, con 'c', davanti a chi cammina: lato, quota dalla fronte, distanza)
  const TETTO=eroe.BELVEDERI[1], SGUARDI=[[0,'c',-.15,-.45,.9],[4.95,'c',.12,-1.0,1.0],[5.15,'m',-13.0,24.3,-50],[7.55,'c',-.10,-.75,.70],[8.85,'c',.05,-.80,.95],[10.4,'c',.0,-.12,1.4],[11.15,'m',TETTO[1]-6,TETTO[3]-9,TETTO[2]+3],[12.15,'m',TETTO[1]+5,TETTO[3]+1,TETTO[2]],[13.15,'m',TETTO[1]-3,TETTO[3]+6,TETTO[2]]];
  const caso=n=>{ const x=Math.sin(n*127.1+11.7)*43758.5453; return x-Math.floor(x); }, onda=(t,a,b,c)=>Math.sin(t*a+c)*.6+Math.sin(t*b+c*2.3)*.4;
  // una molla smorzata: arriva in ritardo e senza rimbalzi
  const molla=(m,a,w,dt)=>{ const n=Math.max(1,Math.ceil(dt*120)), h=dt/n; for(let i=0;i<n;i++){ m.v+=((a-m.x)*w*w-m.v*2*w)*h; m.x+=m.v*h; } return m.x; };
  function guarda(o,dt,A){ const t=s.t, {J,IX}=A, G=s.G; A.giunti(o); const R=s.R, sy=Math.sin(R.yaw), cy=Math.cos(R.yaw), oc=nd.copy(J[IX.head]); oc.y+=.10; oc.z+=.07;
    let v=SGUARDI[0]; for(const q of SGUARDI) if(t>=q[0]) v=q; if(v[1]==='c') me.set(v[2],1.60+v[3],oc.z+v[4]); else { const x=v[2]-R.pos.x, z=v[4]-R.pos.z; me.set(x*cy-z*sy,v[3]-R.pos.y,x*sy+z*cy); }
    me.sub(oc); const d=me.length(); let y=Math.atan2(me.x,me.z), p=Math.atan2(me.y,Math.hypot(me.x,me.z)); { const n=Math.floor(t*1.9+.6*Math.sin(t*1.3)), w=d<1?.030:.045; y+=(caso(n)-.5)*w*2; p+=(caso(n+57)-.5)*w; }      // piccoli scatti: nessuno sta fermo su un punto
    const f=1-li(s.T-1.0,s.T-.05,t); if(G.y===null){ G.y=y; G.p=p; } const k=1-Math.exp(-dt/.022); G.y+=(y-G.y)*k; G.p+=(p-G.p)*k;
    // la testa segue dopo un attimo e non fino in fondo: il resto lo farebbero gli occhi
    G.att=G.att||[]; G.att.push([t,y,p]); while(G.att.length>1&&G.att[1][0]<=t-.10) G.att.shift(); const [,yr,pr_]=G.att[0], vy=lim(yr*.80,-.92,.92+.28*li(5.1,5.6,t)*(1-li(6.8,7.6,t))), vp=lim(pr_*.72,-.34,.42), ty=molla(G.ty,vy,6.2,dt)*f, tp=molla(G.tp,vp,5.6,dt)*f, by=molla(G.by,vy*.30,3.4,dt)*f;
    // sotto la stoffa ci si china in avanti; il respiro e il passo si sentono appena
    const ch=li(G1-.25,G1+.75,t)*(1-li(G2-.45,G3+.25,t)), re=Math.sin(t*1.75), rol=onda(t,.83,1.37,2)*.020-ty*.07;
    A.ruota(o,IX.spine_02,e3(.05*ch,by*.40,0)); A.ruota(o,IX.spine_03,e3(.17*ch-.013*re,by*.60,-by*.05)); A.ruota(o,IX.neck_01,e3(.14*ch-tp*.42+.008*re+onda(t,1.1,1.9,1)*.010*f,(ty-by)*.45+onda(t,.71,1.23,4)*.014*f,rol*.5*f)); A.ruota(o,IX.head,e3(.11*ch-tp*.58+onda(t,.93,1.71,5)*.010*f,(ty-by)*.55,rol*.5*f));
    G.oc=[t,y,p,ty,tp,by]; }
  // il battente: parte piano, prende corsa e si ferma prima del muro. Lo tira la mano destra, dal bordo
  const anta=t=>{ const u=lim((t-T_PORTA)/1.4,0,1); return 1.60*u*u*(3-2*u); };
  function tira(o,A){ const t=s.t, w=1-li(4.75,5.35,t), {J,IX}=A; if(w<=0) return; A.giunti(o); const G=anta(t), R=s.R, sy=Math.sin(R.yaw), cy=Math.cos(R.yaw), mondo=(x,y,z,k)=>{ Pc.set(x,y,z).applyMatrix4(s.d.q.M[s.d.i]); const a=Pc.x-R.pos.x, b=Pc.z-R.pos.z; return k.set(a*cy-b*sy,Pc.y-R.pos.y,a*sy+b*cy); };
    mondo(.54-1.0*Math.cos(G)-.07*Math.sin(G),1.12,.25+1.0*Math.sin(G)+.07*Math.cos(G)*-1+.14*Math.cos(G),po); const sp=J[IX.upperarm_r]; me.subVectors(po,sp); const d=me.length(); if(d>.50) po.copy(sp).addScaledVector(me,.50/d); na.copy(J[IX.hand_r]); nd.subVectors(J[IX.middle_01_r],na).normalize(); po.lerp(na,1-w); di.set(.25,.15,.95).normalize().lerp(nd,1-w).normalize(); pa.set(-.9,-.1,.35).normalize();
    A.copia(o,A.Ge); A.arto(A.Ge,IX.upperarm_r,IX.lowerarm_r,IX.hand_r,po,V(-.35,-.9,-.35)); A.manoVerso(A.Ge,'r',di,pa); A.dita(A.Ge,'r',.75*w); A.versoG(o,A.BR.r,w); }
  function posa(o,dt,A){ const t=s.t, {J,IX}=A; guarda(o,dt,A); tira(o,A);
    if(!s.veste) return; s.veste.metti(orlo(t)); A.giunti(o);
    for(const [i,l,g] of [[0,'r',-1],[1,'l',1]]){ const rit=i*.15, va=li(C0+rit,G1-.05+rit*.4,t), giu=li(G3+rit*1.3,G4+rit,t); if(va<=0||giu>=1) continue; const k=1-lim(orlo(t)/1.52,0,1), arr=li(0,.60,k), av=li(.45,1,k); A.giunti(o); s.veste.presa(l==='l'?0:1,o,J,pr); pr.x=g*Math.max(.078,Math.abs(pr.x)); pr.z=Math.max(pr.z,J[IX.neck_01].z-.02); na.copy(J[IX['hand_'+l]]); nd.subVectors(J[IX['middle_01_'+l]],na).normalize();
      // prima la mano scavalca la spalla, palmo in giu' e dita indietro; mentre la stoffa sale si gira, dita in su. I gomiti restano davanti
      const gi=li(.06,.42,k); di.set(-g*mix(.10,.34,av),mix(-.22,mix(mix(.52,.62,arr),.72,av),gi),mix(mix(-.84,-.76,arr),-.60,av)).normalize(); pa.set(-g*mix(.5,1,gi),mix(-.85,.05,gi),mix(0,mix(.05,-.45,av),gi)).normalize(); po.copy(pr).addScaledVector(di,-.115).addScaledVector(pa,-.028); po.x+=g*(mix(.042,.048,av)-.034*li(.14,.30,k)*(1-li(.50,.72,k))); { const sp=J[IX['upperarm_'+l]], d=po.distanceTo(sp); if(d<.21) po.addScaledVector(V(g*.15,.70,.70),(.21-d)*.9); }      /* piu' vicino di cosi' un polso alla sua spalla non arriva */
      const m=giu>0?1-giu:va; if(m<1){ me.set(g*(giu>0?.44:.42),J[IX.spine_03].y+(giu>0?.0:.10),J[IX.spine_03].z+(giu>0?.46:.62));      /* al largo dalla spalla */ po.multiplyScalar(m*m).addScaledVector(me,2*m*(1-m)).addScaledVector(na,(1-m)*(1-m)); di.lerp(nd,1-li(.25,1,m)).normalize(); }
      // il gomito parte da dov'e' nella camminata e ci torna: lontano dalla linea spalla-mano, o scatterebbe da una parte all'altra
      const sp=J[IX['upperarm_'+l]], br=V().subVectors(na,sp).normalize(), pv=V().subVectors(J[IX['lowerarm_'+l]],sp).addScaledVector(V(g*.2,-.1,-.4),.12), w=li(0,.75,m), fi=V().subVectors(po,sp).normalize(); pv.addScaledVector(br,-pv.dot(br)).normalize().multiplyScalar(1-w).addScaledVector(V(g*mix(.80,mix(.46,.50,arr),m),mix(-.62,-.90,m),mix(-.10,mix(.42,.36,arr),m)),w); pv.addScaledVector(fi,-pv.dot(fi)).normalize();
      const go=s.gomito[l]; if(!go) s.gomito[l]=pv.clone(); else { go.lerp(pv,1-Math.exp(-dt/.11)); go.addScaledVector(fi,-go.dot(fi)).normalize(); }
      A.copia(o,A.Ge); A.arto(A.Ge,IX['upperarm_'+l],IX['lowerarm_'+l],IX['hand_'+l],po,s.gomito[l].clone()); A.manoVerso(A.Ge,l,di,pa); A.dita(A.Ge,l,mix(.16,.46,li(G1-.25,G1+.05,t)*(1-li(G3-.05,G3+.25,t)))); A.versoG(o,A.BR[l],li(0,.45,m)); } }
  // la strada resta libera: chi abita in citta' gira al largo dal tratto dove passano la camera e chi esce
  const strada=(x,z,r=3.3)=>{ const k=lim(((x+10.9)*-4.6+(z+76)*22)/505.2,0,1); return Math.hypot(x+10.9+4.6*k,z+76-22*k)<r; }, larga=(x,z)=>strada(x,z,8);
  function luogo(){ const R=s.R; s.dove(s.t,R); }
  function salta(){ if(s&&s.t<s.T) chiudi(true); }
  function chiudi(saltata){ const x=s; s=null; gente.libera(null); for(const n of ['keydown','pointerdown']) removeEventListener(n,tocca,true); x.veste?.togli(); F.PORTA.uPv.value.set(0,0,1); F.PORTA.fuori=1; cinema.esp=1; eroe.regia=null; const i=gente.ostacoli.indexOf(passeggio); if(i>=0) gente.ostacoli.splice(i,1); if(fovG){ cam.fov=fovG; fovG=0; cam.updateProjectionMatrix(); } document.body.classList.remove('scenat','intro'); if(saltata) eroe.entra(V(...INIZIO.p),INIZIO.yaw); sguardo.yaw=INIZIO.yaw+Math.PI; sguardo.pit=INIZIO.pit; if(!x.detto) avviso(); eroe.riprendi(); fine(saltata); }
  const tocca=e=>{ if(!s||s.t<.4||e.repeat||e.metaKey||e.ctrlKey||e.altKey||/^(Meta|Control|Alt|Shift|Tab|F\d)/.test(e.key||'')) return; if(e.type==='keydown'){ e.preventDefault(); e.stopImmediatePropagation(); } salta(); };
  const premuti=()=>{ let n=0; try{ for(const p of navigator.getGamepads?.()||[]) p?.buttons.forEach((b,i)=>{ if(b.pressed) n+=2**i; }); }catch{} return n; };
  return { get attiva(){return !!s}, get stato(){return s}, carica, salta, get T(){return s?.T},
    avvia(){ const x=prepara(); x.t=0; x.R={pos:V(),yaw:0,velo:0,posa,suolo:x.suolo}; x.G={y:null,p:0,ty:{x:0,v:0},tp:{x:0,v:0},by:{x:0,v:0}}; x.gomito={}; x.pad=premuti(); if(stoffa) try{ x.veste=stoffa.veste({H:eroe.H,F,scena:S,rip:eroe.scheletro.rip}); x.veste.metti(stoffa.T); x.R.veste=x.veste; }catch(e){ console.error(e); } s=x; F.PORTA.uPm.value.copy(x.inv); eroe.regia=x.R; luogo(); passeggio.x=1e4; gente.ostacoli.push(passeggio); gente.libera(null); document.body.classList.add('scenat','intro'); for(const n of ['keydown','pointerdown']) addEventListener(n,tocca,true); },
    passo(dt){ if(!s) return; if(fovG){ cam.fov=fovG; fovG=0; } const g=premuti(); if(g&~s.pad&&s.t>.4) return salta(); s.pad=g; const t0=s.t; s.t+=dt; const t=s.t, dopo=q=>t0<q&&t>=q;
      if(t>=s.T){ chiudi(false); eroe.passo(dt); return; }
       if(dopo(T_PORTA)) suoni.suona('legno',.5,{rate:.7}); if(dopo(G1+.1)) suoni.suona('stoffa',.45,{rate:.9}); if(dopo(G2-.35)) suoni.suona('stoffa',.3);
      if(t<2.6) gente.libera(larga); else if(dopo(2.6)) gente.libera((x,z)=>strada(x,z)); luogo(); { const p=s.inv, l=Pc.copy(s.R.pos).applyMatrix4(p).z, k=lim((l+.75)/.35,0,1); if(t<8.6) usci().apri(s.d,.4,{a:anta(t)/1.72,specchio:true,fuoco:.36,piede:Pc}); F.PORTA.uPg.value=anta(t); F.PORTA.fuori=1-li(.15,.95,l); F.PORTA.uPv.value.set(t<T_VIA+4&&l>-.8?1:0,.10*k,.15); } sguardo.yaw=INIZIO.yaw+Math.PI; sguardo.pit=INIZIO.pit;
      { const k=li(3.2,4.6,t)*(1-li(8.45,10.45,t)); cinema.esp=1+.42*k; s.R.luce=.80*k; }      // la via e' in ombra: l'occhio ci si abitua, poi si torna alla luce di sempre
      eroe.recita(dt); Pg.copy(cam.position); Qg.copy(cam.quaternion); fovG=cam.fov;
      const K=s.K; Pc.set(K[0](t),K[1](t),K[2](t)); Lc.set(K[3](t),K[4](t),K[5](t)); Qc.setFromRotationMatrix(M.lookAt(Pc,Lc,SU)); const w=li(s.tF-1.5,s.T-.05,t); cam.position.lerpVectors(Pc,Pg,w); cam.quaternion.slerpQuaternions(Qc,Qg,w); cam.fov=mix(K[6](t)*fov()/46,fovG,w); cam.updateProjectionMatrix();
      if(cam.position.y<30){ passeggio.x=cam.position.x; passeggio.z=cam.position.z; } if(dopo(s.tF-.3)){ s.detto=true; avviso(); } } }; }
