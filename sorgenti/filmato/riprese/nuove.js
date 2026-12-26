// Riprese del taglio nuovo
(()=>{ const s=savona,e=s.eroe,B=BANCO,V=B.V,{lisc,mix}=B,T=s.tasti, R=RIPRESE;
 // traiettoria per istanti: K=[quadro,px,py,pz,qx,qy,qz,f]; Hermite con tangenti alle differenze centrali (mai ferma, senza scatti)
 window.TRAI=K=>j=>{ let i=0; while(i<K.length-2&&j>K[i+1][0]) i++; const a=K[i],b=K[i+1],h=b[0]-a[0],u=Math.min(1,Math.max(0,(j-a[0])/h)),u2=u*u,u3=u2*u;
   const m=(n,c)=>{ const p=K[Math.max(0,n-1)],q=K[Math.min(K.length-1,n+1)]; return (q[c]-p[c])/(q[0]-p[0]||1); };
   const v=c=>(2*u3-3*u2+1)*a[c]+(u3-2*u2+u)*h*m(i,c)+(3*u2-2*u3)*b[c]+(u3-u2)*h*m(i+1,c); return {p:[v(1),v(2),v(3)],q:[v(4),v(5),v(6)],f:v(7)}; };
 // ---- 1-3 la Torretta: volo, cappuccio, salto (233 quadri)
 const P=[223.5,38.65,-564.5], YAW=-.36;
 const cam=TRAI([[-30,262,50,-655,222,35,-566,40],[0,253,46.5,-637,222,35.5,-566,38],[55,238,44.4,-599,221,37.5,-558,39],[100,228,41.7,-575,221,39.3,-545,39],[133,224.75,40.75,-566.75,223.0,40.12,-563,37],[168,224.55,40.6,-566.2,223.15,40.15,-563,35],[198,224.45,40.62,-565.95,222.8,40.05,-562.5,36],[233,223.9,40.7,-564.55,217,37.6,-540,43],[262,223.4,40.75,-563.3,215,36.5,-535,45]]);
 R.torre4={ora:6.55,sole:[1,.15,6],n:233,p:P,a:YAW,libera:1,fissa:1,prima:()=>{ e.visti.clear(); e.suTorre=()=>{}; },
  async prepara(){ CAPPA.t=7; CAPPA.metti(P,YAW); },
  ogni(j){ if(j<194){ CAPPA.dti=1/30; CAPPA.t=j<125?7:j<133?mix(7.75,8.3,(j-125)/8):mix(8.3,10.2,(j-133)/61); }
    if(j===194){ for(let i=0;i<9;i++) e.visti.add(i); CAPPA.togli(); B.metti(P,YAW); } if(j>=194&&j<199){ s.dir=[YAW+Math.PI,-.2]; if(j>=196) T.add('Space'); } },
  cam:j=>cam(j) };
})();
// ---- 4 il Brandale: bra_sale che parte stretta sulla mano e si apre
(()=>{ const R=RIPRESE,B=BANCO,e=savona.eroe,{lisc,mix}=B;
 R.bra4={...R.bra_sale,ora:12.3,n:130,cam(j,S){ const q=e.pos; S.C??=[q.x,q.y,q.z]; S.C[0]+=(q.x-S.C[0])*.1; S.C[1]+=(q.y-S.C[1])*.1; S.C[2]+=(q.z-S.C[2])*.1; const [x,y,z]=S.C, u=Math.min(1,Math.max(0,(j-24)/96)), k=lisc(u)*.82+u*.18;
   const az=mix(-.95,-.55,k), d=mix(3.3,8.2,k), h=mix(1.5,6.8,k); return {p:[x+Math.sin(az)*d,y+h,z+Math.cos(az)*d],q:[x+mix(0,4,k),y+mix(1.25,-2.7,k),z],f:mix(44,62,k)}; }};
})();
// ---- sfondi per l'immagine finale: stessa macchina di ALT, obiettivo e figura a scelta
(()=>{ const R=RIPRESE,a=ALT, su=o=>({su:.24,fig:.25,...o}), g=q=>{ const o=q.prepara; q.prepara=async function(S){ window.SOLEGRANDE.value=1; return o.call(this,S); }; return q; };
 R.s1=g(a(-90,18,-6,1,32,7,su({cor:5}))); R.s2=g(a(-111,-42,6,1,28,7,su({cor:5}))); R.s3=g(a(-56,-146,7,-1,26,8,su({}))); R.s4=g(a(-72,-27,8,-1,34,9,su({}))); R.s5=g(a(-59,-197,3,1,22,6.5,su({}))); R.s6=g(a(-104,-242,6,-1,20,6,su({}))); R.s7=g(a(-90,18,4,-1,30,8,su({cor:5,t:[-10,-20]}))); R.s8=g(a(-111,-42,-8,1,30,8,su({cor:5,t:[-10,-10]}))); })();
(()=>{ const R=RIPRESE,a=ALT, su=o=>({su:.24,fig:.25,...o}), g=q=>{ const o=q.prepara; q.prepara=async function(S){ window.SOLEGRANDE.value=1; return o.call(this,S); }; return q; };
 R.t1=g(a(-111,-42,6,1,28,7,su({cor:5,su:.32}))); R.t2=g(a(-111,-42,6,1,28,7,su({cor:5,lato:0,su:.3}))); R.t3=g(a(-111,-42,6,1,28,7,su({cor:5,lato:1.3,su:.3}))); R.t4=g(a(-90,18,-6,1,32,7,su({cor:5,su:.3}))); R.t5=g(a(-111,-42,12,1,26,6,su({cor:5,su:.3}))); R.t6=g(a(-111,-42,0,1,26,6,su({cor:5,su:.3}))); })();
// ---- 5-8 una sola macchina: corda 105, tuffo nel vicolo, volo sui tetti, rincorsa sulla torretta del Priamar, salto (467 quadri = 11,11-26,67 s)
(()=>{ const s=savona,e=s.eroe,B=BANCO,{lisc,mix}=B,T=s.tasti,V=B.V,R=RIPRESE, PI=Math.PI, G=PI/180;
 const x=-90,z=18,off=-6,l=1,f=32,El=7,cor=5,su=.3,fig=.31;
 const a0=Math.atan2(8-z,8-x)+off*G, ux=Math.cos(a0),uz=Math.sin(a0), jx=-uz*l,jz=ux*l, ya=Math.atan2(jx,jz), a=a0-off*.6*G, pit=(El-su*f)*G;
 const guida=S=>{ T.clear(); if(!S.vol){ T.add('KeyW'); T.add('ShiftLeft'); } s.dir=[ya+PI,-.3]; const u=(e.pos.x-x)*jx+(e.pos.z-z)*jz; if(!S.vol&&u>S.ciglio-.45){ T.add('Space'); T.add('KeyW'); T.add('ShiftLeft'); } if(e.stato==='aria'&&u>S.ciglio-1.2) S.vol=true; };
 const via=TRAI([[20,-73,22.5,-238,-56,17,-235,50],[60,-72,22.2,-237.2,-58,16.5,-235,52],[95,-70.6,21.9,-236.8,-56,16,-234.5,54],[118,-66,17.8,-235.5,-48,10,-233,58],[142,-57,11.8,-234.4,-34,8,-231,62],[170,-40,10.8,-232.0,-15,8.2,-228.5,64],[196,-22,11.6,-229.3,3,9,-226,64],[213,-9,18,-227.6,8,15,-224,62],[230,-1,38,-225,-6,27,-190,60],[252,-28,56,-172,-70,35,-90,56],[276,-82,56,-84,-97,32,0,52],[298,-101,41,-9,-91,33.5,15,46],[320,-94.5,36.6,9,-90.5,34,16,40],[345,-93,35,12,-89,34,19,38]]);
 const vicino=(j,P)=>{ const [hx,hy,hz]=P; return {p:[hx-1.0,hy+.14,hz-.56],q:[hx+.05,hy+mix(.22,.34,j/30),hz-.05],f:44,near:.06}; };
 const fonde=(A,C,k)=>({p:A.p.map((v,i)=>mix(v,C.p[i],k)),q:A.q.map((v,i)=>mix(v,C.q[i],k)),f:mix(A.f,C.f,k),near:k<.5?(A.near||.12):.12});
 const corda=()=>e.corde.L[105];
 const sulFilo=S=>{ const q=corda(), g=e.corde.punto(q,1.2); e.pos.copy(g); const d=q.b.clone().sub(q.a); S.a=Math.atan2(d.x,d.z); e.yaw=S.a; s.dir=[S.a+PI,-.1]; e.attrezzi.sulFilo(q,1.2,d.normalize()); };
 const SOLE=(az,el)=>{ const E=el*G; window.SOLE={el,az:Math.atan2(Math.cos(az),-Math.sin(az)),dir:new V(Math.cos(az)*Math.cos(E),Math.sin(E),Math.sin(az)*Math.cos(E))}; };
 R.lungo={ora:16.3,n:467,fissa:1,libera:1,p:[-62.5,20,-235],a:2.6,carica:200,carica2:90,prima:()=>{ e.visti.clear(); for(let i=0;i<9;i++) e.visti.add(i); e.suTorre=()=>{}; },
  async prepara(S){ window.SOLEGRANDE.value=0;
   // il sole del pomeriggio, preso dal gioco, per poterlo portare al tramonto senza salti
   s.imposta(16.3,true); await B.quadro(1/30); const d0=s.uni.uSoleDir.value; S.s0=[Math.atan2(d0.z,d0.x),Math.asin(d0.y)/G];
   // prova a vuoto del salto: quanti quadri dura la rincorsa e dove passa
   B.sole(ux,uz,El); s.imposta(18,true); const q=k=>B.giu(x+jx*k,z+jz*k,90); let c=0; while(c<4&&q(c+.1)>q(0)-1.6) c+=.1; S.ciglio=c; S.p0=[x-jx*cor,q(-cor)+.05,z-jz*cor]; B.metti(S.p0,ya); await B.carica(60); B.metti(S.p0,ya); for(let i=0;i<8;i++) await B.quadro(1/30);
   let t=0,n=0; S.vol=false; for(let i=0;i<300;i++){ guida(S); await B.quadro(S.vol?1/60:1/30); if(S.vol){ t+=1/60; if(t>.49&&!S.H) S.H=e.pos.toArray(); if(e.stato!=='aria') break; } else n++; } S.nrun=n; S.nota.push('ciglio '+c.toFixed(1)+' rincorsa '+n+' quadri, volo '+t.toFixed(2)+' s, H '+S.H.map(v=>v.toFixed(1))); S.vol=false; T.clear();
   const D=1.8/(2*fig*Math.tan(f*G/2)), H=S.H, cE=Math.cos(El*G); S.C=[H[0]-ux*cE*D,H[1]+1-Math.sin(El*G)*D,H[2]-uz*cE*D]; S.Q=[S.C[0]+Math.cos(a)*50,S.C[1]+Math.tan(pit)*50,S.C[2]+Math.sin(a)*50];
   // precarica lungo il percorso
   window.SOLE=null; s.imposta(16.3,true); e.velato=true; for(const j of [334,300,250,215,180,150,120,60]){ B.cam=()=>j===334?{p:S.C,q:S.Q,f}:via(j); B.metti(j>260?S.p0:[-62.5,20,-235],ya); await B.carica(30); } e.velato=false; sulFilo(S); B.cam=()=>vicino(0,e.pos.toArray()); await B.carica(30); sulFilo(S); },
  ogni(j,S){ if(!j) sulFilo(S);
   if(j<225){ T.clear(); if(j<150){ T.add('KeyW'); } s.dir=[S.a+PI,-.1]; }
   if(j===236){ B.metti(S.p0,ya); T.clear(); }
   if(j>236){ const js=334-Math.round(S.nrun*48/30); if(j<js){ T.clear(); s.dir=[ya+PI,-.3]; } else guida(S); }
   e.velato=j>=132&&j<262;
   { const k=lisc((j-135)/110), g=lisc((j-185)/110); const az=S.s0[0]+Math.atan2(Math.sin(a0-S.s0[0]),Math.cos(a0-S.s0[0]))*g, el=mix(S.s0[1],El,g); if(j>185) SOLE(az-5*G*g,el+1.6*g); R.lungo.esp=1-.24*g; s.imposta(mix(16.3,18,g),true); window.SOLEGRANDE.value=lisc((j-262)/40); } },
  cam(j,S){ const h=e.pos.toArray();
   if(j<=18) return vicino(j,h);
   let r=fonde(vicino(Math.min(j,30),h),via(Math.max(j,20)),lisc((j-18)/78));
   if(j>286){ const lato={p:[h[0]-2.3,Math.max(36.5,h[1]+1.5),h[2]-.9],q:[h[0],h[1]+.4,h[2]+.25],f:38,near:.08}; r=fonde(via(Math.min(j,345)),lato,lisc((j-288)/24));
    if(j<=334) S.U={rel:r.p.map((v,i)=>v-h[i]),q:r.q.map((v,i)=>v-h[i]),f:r.f};
    else { const k=lisc((j-335)/72), kq=lisc((j-334)/40), P0=S.U.rel.map((v,i)=>h[i]+v), P1=S.C.map((v,i)=>v+(i===1?Math.max(-.9,h[i]-S.H[i]):h[i]-S.H[i])), P=P0.map((v,i)=>mix(v,P1[i],k)); P[0]-=Math.sin(PI*k)*1.2; P[1]+=Math.sin(PI*k)*.5;
      const F=mix(S.U.f,f,k), sy=mix(.5,.29,lisc((j-350)/45))+.05*lisc((j-420)/47), sx=mix(.5,.56,k), t2=Math.tan(F*G/2), dx=h[0]-P[0], dy=h[1]+.95-P[1], dz=h[2]-P[2], az=Math.atan2(dz,dx)-Math.atan((sx-.5)*2*t2*16/9)*kq, el=Math.max(Math.atan2(dy,Math.hypot(dx,dz))-Math.atan((.5-sy)*2*t2)*kq,j>372?-3.4*G:-9);
      const q1=[P[0]+Math.cos(az)*50,P[1]+Math.tan(el)*50,P[2]+Math.sin(az)*50], q0=S.U.q.map((v,i)=>h[i]+v), k0=lisc((j-334)/26); r={p:P,q:q0.map((v,i)=>mix(v,q1[i],k0)),f:F,near:.12}; } }
   { let m=9; const o=new V(...r.p); for(const d of [[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1],[1,0,1],[-1,0,-1],[1,0,-1],[-1,0,1]]){ const h_=s.lancia(o,new V(...d).normalize(),3); if(h_) m=Math.min(m,h_.distance); } if(m<.7) (S.vicini??=[]).push(j+':'+m.toFixed(2)); if(j===466) S.nota.push('vicino a muri: '+(S.vicini||[]).join(' ')); }
   return r; },
  dt(j,S){ return j<334-Math.round(S.nrun*48/30)?1/30:j<334?1/48:j<380?mix(1/48,1/130,lisc((j-334)/8)):mix(1/130,1/200,lisc((j-380)/45)); } };
})();
