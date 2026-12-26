// Il tuffo dalla Torretta, posa scritta apposta (retta dalla regia del gioco): carica sulle gambe, spinta, braccia che si aprono, corpo teso che si rovescia e scompare sotto il merlo
(()=>{ const s=savona,e=s.eroe,B=BANCO,{lisc,mix}=B,V=B.V,K=e.scheletro,Qt=s.cam.quaternion.constructor,G=Math.PI/180,X=new V(1,0,0),q=new Qt(),rx=a=>q.setFromAxisAngle(X,a);
 const li=(a,b,v)=>lisc((v-a)/(b-a)), H=(T,Y)=>t=>{ let i=0; while(i<T.length-2&&t>T[i+1]) i++; const h=T[i+1]-T[i],u=Math.min(1,Math.max(0,(t-T[i])/h)),m=n=>n<=0||n>=T.length-1?0:(Y[n+1]-Y[n-1])/(T[n+1]-T[n-1]),u2=u*u,u3=u2*u; return (2*u3-3*u2+1)*Y[i]+(u3-2*u2+u)*h*m(i)+(3*u2-2*u3)*Y[i+1]+(u3-u2)*h*m(i+1); };
 // tempi in secondi dall'inizio del gesto; stacco dei piedi a TS
 const TS=window.TUFTS=.50, giu=H([0,.24,.42,TS],[0,.30,.12,0]), busto=H([0,.24,.44,.62,.85,1.15,1.5],[0,.42,.34,.58,1.02,1.36,1.55]);
 window.TUFFO5=(P,yaw,o={})=>{ const c={vo:3.5,vy:2.5,g:11,...o}, d=[Math.sin(yaw),Math.cos(yaw)]; return t=>{ const v=Math.max(0,t-TS), avanti=.10*li(.05,.24,t)*0+.30*li(.28,TS,t); return {pos:[P[0]+d[0]*(avanti+c.vo*v),P[1]+c.vy*v-.5*c.g*v*v,P[2]+d[1]*(avanti+c.vo*v)]}; }; };
 // la posa: t secondi
 window.POSATUFFO=st=>(A,dt,a)=>{ const {IX,J}=K,t=st.t; const k0=giu(t), b=busto(t), v=t-TS, su=li(.24,TS,t), ap=li(TS-.10,TS+.24,t), teso=li(TS,TS+.22,t);

  a.copia(A,a.Ge); const F=a.Ge;
  const inc=mix(b,b,1); CORPO(A,rx(inc*(v<0?1:1)));
  if(v<0){ // piedi fermi sul merlo: il bacino scende e arretra, poi si spinge
   const p=A.p; p.y-=k0+.0; p.z+=mix(-.10*li(0,.24,t),.02,su); a.giunti(F); a.giunti(A);
   for(const l of ['l','r']){ const f=J[IX['foot_'+l]].clone(); a.giunti(F); const g=J[IX['foot_'+l]].clone(); a.giunti(A); g.z-=.30*li(.28,TS,t); g.y+=.16*li(.38,TS,t); a.arto(A,IX['thigh_'+l],IX['calf_'+l],IX['foot_'+l],g,new V(l==='l'?.25:-.25,.1,1)); } }
  else { // in volo: gambe unite e tese in linea col busto
   for(const l of ['l','r']){ const un=mix(-.42,-.06,teso); ARTI_(A,a,'thigh_','calf_','foot_',l,-(b)+un*1+(l==='l'?.05:-.03),-mix(.35,.05,teso),.03); } }
  a.ruota(A,IX.neck_01,rx(-.35*Math.min(1,b))); a.ruota(A,IX.head,rx(-.22*Math.min(1,b)));
  // braccia: indietro in carica, poi avanti e in fuori ad ali, infine aperte
  for(const l of ['l','r']){ const sg=l==='l'?1:-1; a.giunti(A); const S0=J[IX['upperarm_'+l]].clone(), up=new V(0,1,0).applyQuaternion(new Qt().fromArray(A.D,IX.spine_03*4)), fr=new V(0,0,1).applyQuaternion(new Qt().fromArray(A.D,IX.spine_03*4));
   const ind=li(.0,.24,t), ali=ap; const m0=J[IX['hand_'+l]].clone(); const dietro=S0.clone().addScaledVector(up,-.40).addScaledVector(fr,-.13); dietro.x+=sg*.30; const avanti=S0.clone().addScaledVector(up,.10).addScaledVector(fr,.46); avanti.x+=sg*.16; const aperte=S0.clone().addScaledVector(up,.17).addScaledVector(fr,-.04); aperte.x+=sg*.53;
   const T=m0.lerp(dietro,ind).lerp(avanti,li(.26,TS,t)).lerp(aperte,ali); a.arto(A,IX['upperarm_'+l],IX['lowerarm_'+l],IX['hand_'+l],T,new V(sg*.4,-.6,-.6).addScaledVector(fr,-.3)); a.dita?.(A,l,.12); }
  // le gambe passano dalla spinta al volo in quattro quadri, senza scatto
  if(v<0) st.ult={p:A.p.clone(),D:A.D.slice()}; else if(v<.15&&st.ult) a.mescola(A,st.ult,1-lisc((v+.034)/.18)); };
 // la torretta: tutto uguale fino al cappuccio, poi il tuffo; i fianchi della macchina continuano verso la citta'
 const P=[223.5,38.65,-564.5], YAW=-.36, J0=window.TUFJ0=182;
 const cam=TRAI([[-30,262,50,-655,222,35,-566,40],[0,253,46.5,-637,222,35.5,-566,38],[55,238,44.4,-599,221,37.5,-558,39],[100,228,41.7,-575,221,39.3,-545,39],[133,224.75,40.75,-566.75,223.0,40.12,-563,37],[162,224.8,40.6,-566.45,223.15,40.05,-563,36],[186,225.6,40.85,-566.75,222.9,39.85,-562,39],[208,225.8,41.1,-566.3,221.2,38.6,-555,43],[238,224.9,41.2,-564.4,217,37.2,-541,46],[262,223.8,41.1,-562.4,214,36.4,-533,47]]);
 RIPRESE.torre5={...RIPRESE.torre4,n:236,ora:6.55,p:P,a:YAW,
  async prepara(S){ CAPPA.t=7; CAPPA.metti(P,YAW); S.posa=e.regia.posa; S.gesto={t:0}; S.tuf=POSATUFFO(S.gesto); S.via=TUFFO5(P,YAW); },
  ogni(j,S){ CAPPA.dti=1/30; /* la camicia rientra sotto la maglia all'ascella: metri, fin dove (|x|) */ PIATTO.value.y=.03*lisc((j-184)/12); PIATTO.value.z=.26; window.GONFIA=.022*lisc((j-180)/6); window.STRETTA=j<176?null:mix(.06,.008,lisc((j-176)/6)); CAPPA.t=j<125?7:j<133?mix(7.75,8.3,(j-125)/8):mix(8.3,10.0,Math.min(1,(j-133)/52)); const R=e.regia; if(j>=J0){ const t=(j-J0)/30; S.gesto.t=t; R.pos.set(...S.via(t).pos); R.posa=(A,dt,a)=>{ S.posa(A,dt,a); S.tuf(A,dt,a); }; } },
  cam:j=>({...cam(j),near:.8}),dt:()=>1/30 };
})();
