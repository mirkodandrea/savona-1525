// Vincoli articolari: passano per ultimi su qualunque posa (riprese, sfumature, mani sugli appigli) e la riportano dentro quello che un corpo puo' fare.
// Gomiti e ginocchia sono cardini; l'omero e il femore ruotano su se stessi solo entro un arco attorno alla posizione naturale per quella direzione;
// la mano la gira l'avambraccio, non il polso; polso e caviglia piegano soltanto. La mano e il piede restano dov'erano, salvo quando il limite non lo consente.
import * as THREE from 'three';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z), Q=()=>new THREE.Quaternion(), lim=(v,a,b)=>Math.min(b,Math.max(a,v)), RAD=Math.PI/180;
export function creaVincoli({rip,IX,J,giunti,ruota}){
  const Mx=new THREE.Matrix4(), base=(x,y)=>{ const X=x.clone().normalize(), Y=y.clone().addScaledVector(X,-y.dot(X)).normalize(); return Q().setFromRotationMatrix(Mx.makeBasis(X,Y,V().crossVectors(X,Y))); }, dir=(a,b)=>rip[b].clone().sub(rip[a]).normalize();
  const torce=(q,ax)=>{ let a=2*Math.atan2(q.x*ax.x+q.y*ax.y+q.z*ax.z,q.w); while(a>Math.PI) a-=2*Math.PI; while(a<-Math.PI) a+=2*Math.PI; return a; }, angolo=(a,b,asse)=>Math.atan2(V().crossVectors(a,b).dot(asse),a.dot(b));
  const morbido=(x,a,b)=>{ const s=Math.sign(x), m=Math.abs(x); return m<=a?x:s*(a+(b-a)*(1-Math.exp(-(m-a)/(b-a)))); };
  // dove punta il gomito (o il ginocchio) quando l'arto va in una certa direzione: lato sinistro, sistema del torace o del bacino
  const NAT={b:[[0,-1,0, .30,0,-1],[0,0,1, .34,-1,0],[1,0,0, 0,-.75,-.65],[0,1,0, .50,-.1,.85],[-1,0,0, .1,-.9,.45],[0,0,-1, .55,.80,0]],g:[[0,-1,0, .12,0,1],[0,0,1, .18,1,0],[1,0,0, 0,.45,.9],[0,1,0, .2,0,-1],[-1,0,0, .3,.3,.9],[0,0,-1, .12,-1,0]]};
  const naturale=(t,s,a)=>{ const e=V(); for(const r of NAT[t]){ const w=Math.max(0,a.x*s*r[0]+a.y*r[1]+a.z*r[2]); if(w>0) e.add(V(r[3]*s,r[4],r[5]).normalize().multiplyScalar(w*w)); } return e.addScaledVector(a,-e.dot(a)).normalize(); };
  const ARTI=[]; for(const [l,s] of [['l',1],['r',-1]]) for(const t of ['b','g']){ const n=t==='b'?['upperarm_','lowerarm_','hand_','middle_01_']:['thigh_','calf_','foot_','ball_'], [a,b,c,d]=n.map(q=>IX[q+l]), u0=dir(a,b), f0=dir(b,c), h0=(t==='b'?V().crossVectors(u0,f0):V(1,0,0)).normalize(), m0=dir(c,d); const A={t,s,l,a,b,c,rad:t==='b'?IX.spine_03:IX.pelvis,cl:IX['clavicle_'+l],u0,f0,m0,Bu:base(u0,h0).invert(),Bf:base(f0,h0).invert(),l1:rip[a].distanceTo(rip[b]),l2:rip[b].distanceTo(rip[c]),pe:null,pt:null};
    if(t==='b'){ const as=dir(IX['pinky_01_'+l],IX['index_01_'+l]); A.lat=as.clone().addScaledVector(m0,-as.dot(m0)).normalize(); A.pal=V().crossVectors(m0,A.lat).multiplyScalar(s).normalize(); /* pronazione neutra: pollice verso la spalla */ const pf=v=>v.clone().addScaledVector(f0,-v.dot(f0)).normalize(); A.neu=angolo(pf(as),pf(u0.clone().negate()),f0); A.TOR=85*RAD; A.PI=[70*RAD,68*RAD,24*RAD,34*RAD]; A.FL=148*RAD; A.ARC=[48*RAD,82*RAD]; A.VE=13; }
    else { A.lat=V(1,0,0).addScaledVector(m0,-m0.x).normalize(); A.pal=V().crossVectors(m0,A.lat).normalize(); if(A.pal.y>0) A.pal.negate(); A.neu=0; A.TOR=32*RAD; A.PI=[52*RAD,38*RAD,22*RAD,22*RAD]; A.FL=150*RAD; A.ARC=[28*RAD,52*RAD]; A.VE=14; } ARTI.push(A); }
  const D=(o,i)=>Q().fromArray(o.D,i*4), metti=(o,i,q)=>ruota(o,i,q.clone().multiply(D(o,i).invert()));
  // misura di quanto una posa esce dai limiti, in gradi: [gomito di lato, torsione della mano, piega del polso]
  function misura(o){ giunti(o); return ARTI.map(A=>{ const f=A.f0.clone().applyQuaternion(D(o,A.a).invert().multiply(D(o,A.b))), h=V(0,1,0).applyQuaternion(A.Bu.clone().invert()), W=D(o,A.b).invert().multiply(D(o,A.c)), m=A.m0.clone().applyQuaternion(W), sw=Q().setFromUnitVectors(A.f0,A.f0.clone().applyQuaternion(W)); return {n:A.t+A.l,lato:Math.asin(lim(f.dot(h),-1,1))/RAD,flesso:A.u0.angleTo(f)/RAD,tors:torce(sw.invert().multiply(W),A.f0)/RAD,polso:A.m0.angleTo(m)/RAD}; }); }
  function applica(o,dt,nuova,appeso=false){ for(const A of ARTI){ const T=D(o,A.rad), Ti=T.clone().invert(), Dh=D(o,A.c); giunti(o); const W=J[A.c].clone();
      if(A.t==='b'){ // la scapola accompagna il braccio che sale
        const su=V().subVectors(W,J[A.a]).normalize().applyQuaternion(Ti).y, c=V().subVectors(J[A.a],J[A.cl]).applyQuaternion(Ti), al=Math.atan2(c.y,Math.abs(c.x)), min=-.16+.60*lim((su+.1)/1.0,0,1)**1.4; if(al<min){ ruota(o,A.cl,Q().setFromAxisAngle(V(0,0,1).applyQuaternion(T),A.s*(min-al))); giunti(o); } }
      const S=J[A.a].clone(), a=W.clone().sub(S); let d=a.length(); const e0=J[A.b].clone().sub(S); a.normalize(); const mn=Math.sqrt(A.l1*A.l1+A.l2*A.l2+2*A.l1*A.l2*Math.cos(A.FL)); d=lim(d,mn,(A.l1+A.l2)*.998);
      // verso del gomito: dalla posa se e' piegato, dal cardine dell'omero se e' quasi dritto
      e0.addScaledVector(a,-e0.dot(a)); const pi=e0.length(), n0=V(0,1,0).applyQuaternion(D(o,A.a).multiply(A.Bu.clone().invert())), eN=V().crossVectors(a,n0), aT=a.clone().applyQuaternion(Ti), nat=naturale(A.t,A.s,aT).applyQuaternion(T); let e=pi>.012?e0.normalize():nat.clone(); if(pi<.06&&pi>.012) e.lerp(nat,1-(pi-.012)/.048).addScaledVector(a,-e.dot(a)).normalize(); void eN;
      // Con la mano vincolata il peso orienta il gomito verso il fianco.
      // Il riferimento laterale resta definito anche a braccio verticale.
      const presa=appeso&&A.t==='b';
      if(presa){
        nat.set(A.s*(.65+.65*Math.max(0,a.y)),-1,-.04);
        nat.addScaledVector(a,-nat.dot(a)).normalize();
      }
      let fi=presa?0:morbido(angolo(nat,e,a),A.ARC[0],A.ARC[1]); const costr=(fi,scrivi)=>{ const ee=nat.clone().applyAxisAngle(a,fi), x=(A.l1*A.l1-A.l2*A.l2+d*d)/(2*d), h=Math.sqrt(Math.max(0,A.l1*A.l1-x*x)), E=S.clone().addScaledVector(a,x).addScaledVector(ee,h), F=S.clone().addScaledVector(a,d), n=V().crossVectors(ee,a).normalize(), u=E.clone().sub(S).normalize(), f=F.clone().sub(E).normalize(), Du=base(u,n).multiply(A.Bu), Df=base(f,n).multiply(A.Bf), R=Df.clone().invert().multiply(Dh), fr=A.f0.clone().applyQuaternion(R), sw=Q().setFromUnitVectors(A.f0,fr), tw=torce(sw.clone().invert().multiply(R),A.f0); return {Du,Df,R,tw}; };
      let c=costr(fi); const fuori=t=>{ let x=t-A.neu; while(x>Math.PI) x-=2*Math.PI; while(x<-Math.PI) x+=2*Math.PI; return x-lim(x,-A.TOR,A.TOR); }; // se la mano chiede piu' di quanto l'avambraccio giri, ci mette del suo la spalla
      for(let k=0;!presa&&k<2;k++){ const x=fuori(c.tw); if(Math.abs(x)<.02) break; const p=costr(fi+.1), g=(fuori(p.tw)-x)/.1, passo=Math.abs(g)>.15?lim(-x/g,-.6,.6):0; const f2=lim(fi+passo,-A.ARC[1],A.ARC[1]); if(Math.abs(f2-fi)<.01) break; const z=costr(f2); if(Math.abs(fuori(z.tw))>=Math.abs(x)) break; fi=f2; c=z; }
      if(!nuova&&A.pe!==null&&dt>0){ const m=A.VE*dt; let x=fi-A.pe; if(Math.abs(x)>m){ fi=A.pe+Math.sign(x)*m; c=costr(fi); } }
      // Trasporta il polo precedente sul nuovo piano di flessione anche
      // quando cambia il riferimento fra volo, presa e rilascio.
      if((presa||A.inPresa)&&A.polo&&!nuova&&dt>0){
        const prev=A.polo.clone().addScaledVector(a,-A.polo.dot(a));
        if(prev.lengthSq()>.01){
          const da=angolo(nat,prev.normalize(),a);
          const delta=Math.atan2(Math.sin(fi-da),Math.cos(fi-da));
          fi=da+lim(delta,-A.VE*dt,A.VE*dt);
          c=costr(fi);
        }
      }
      A.inPresa=presa;
      if(A.t==='b')A.polo=nat.clone().applyAxisAngle(a,fi);
      A.pe=fi;
      let tw=c.tw-fuori(c.tw); if(!nuova&&A.pt!==null&&dt>0){ const m=16*dt; let x=tw-A.pt; while(x>Math.PI) x-=2*Math.PI; while(x<-Math.PI) x+=2*Math.PI; if(Math.abs(x)>m) tw=A.pt+Math.sign(x)*m; } A.pt=tw;
      // polso: solo piega, dentro un'ellisse
      const Tw=k=>Q().setFromAxisAngle(A.f0,k), sw=c.R.clone().multiply(Tw(-c.tw)); /* R = piega * torsione */ if(sw.w<0) sw.set(-sw.x,-sw.y,-sw.z,-sw.w); const ang=2*Math.acos(Math.min(1,sw.w)), ax=V(sw.x,sw.y,sw.z); if(ang>1e-3){ ax.normalize(); const mt=A.m0.clone().applyQuaternion(Tw(tw)), pa=A.pal.clone().applyQuaternion(Tw(tw)), la=A.lat.clone().applyQuaternion(Tw(tw)), mo=V().crossVectors(ax,mt), x=mo.dot(pa)*ang, y=mo.dot(la)*ang, k=Math.hypot(x/(x>0?A.PI[0]:A.PI[1]),y/(y>0?A.PI[2]:A.PI[3])); if(k>.8) sw.setFromAxisAngle(ax,ang*morbido(k,.8,1)/k); }
      metti(o,A.a,c.Du); metti(o,A.b,c.Df); /* la torsione la portano i nodi lungo l'avambraccio */ metti(o,A.c,c.Df.clone().multiply(sw).multiply(Tw(tw))); }
    giunti(o); return o; }
  return {applica,misura,ARTI};
}

// Nodi di torsione: due in piu' per braccio, avambraccio e coscia. Lo scheletro delle riprese non li ha: si ricavano dalle ossa vicine, e la pelle e la stoffa si girano poco a poco lungo l'arto.
export const NODI=12;
export function ossatura({rip,PAD,ORD,IX}){ const J=rip.map(()=>V()), qa=Q(), qb=Q(), FI=rip.map((_,i)=>ORD.filter(k=>{ let p=k; while(p>=0&&p!==i) p=PAD[p]; return p===i; }));
  return {J,giunti(o){ for(const i of ORD){ const p=PAD[i]; if(p<0) J[i].set(0,0,0); else if(i===IX.pelvis) J[i].copy(o.p); else J[i].subVectors(rip[i],rip[p]).applyQuaternion(qa.fromArray(o.D,p*4)).add(J[p]); } }, ruota(o,i,q){ for(const k of FI[i]) qb.fromArray(o.D,k*4).premultiply(q).toArray(o.D,k*4); }}; }
export function nodi(rip,IX,NB){ const L=[], P=i=>V(...(Array.isArray(rip[i])?rip[i]:rip[i].toArray())); for(const l of ['l','r']) for(const [a,b,rif,dopo] of [['upperarm_','lowerarm_','clavicle_',0],['lowerarm_','hand_','hand_',1],['thigh_','calf_',null,0]]){ const i=IX[a+l], j=IX[b+l], s=P(i), ax=P(j).sub(s), len=ax.length(); L.push({i,rif:rif?IX[rif+l]:IX.pelvis,dopo,s,ax:ax.divideScalar(len),len,k:NB+L.length*2}); }
  const qi=Q(), qr=Q(), R=Q(), sw=Q(), q=Q(), v=V();
  // dopo le matrici delle ossa: D rotazioni, T posizioni, out righe 3x4
  const scrivi=(out,o,D,d,T)=>{ for(const n of L){ qi.fromArray(D,d+n.i*4).normalize(); qr.fromArray(D,d+n.rif*4).normalize(); R.copy(n.dopo?qi:qr).invert().multiply(n.dopo?qr:qi); sw.setFromUnitVectors(n.ax,v.copy(n.ax).applyQuaternion(R)); q.copy(sw).invert().multiply(R); let a=2*Math.atan2(q.x*n.ax.x+q.y*n.ax.y+q.z*n.ax.z,q.w); if(a>Math.PI) a-=2*Math.PI; if(a<-Math.PI) a+=2*Math.PI;
      for(let m=0;m<2;m++){ if(n.dopo) q.copy(qi).multiply(R.setFromAxisAngle(n.ax,a*(m?1:.5))); else q.copy(qr).multiply(sw).multiply(R.setFromAxisAngle(n.ax,a*(m?.5:0))); const {x,y,z,w}=q, e=o+(n.k+m)*12, r=n.s, t=n.i*3; const M=[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y),2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x),2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]; for(let c=0;c<3;c++){ out[e+c*4]=M[c*3]; out[e+c*4+1]=M[c*3+1]; out[e+c*4+2]=M[c*3+2]; out[e+c*4+3]=T[t+c]-(M[c*3]*r.x+M[c*3+1]*r.y+M[c*3+2]*r.z); } } } };
  // i vertici legati a un osso si dividono fra l'osso e i suoi nodi, secondo quanto sono avanti lungo l'arto; un=true: un nodo solo (figure lontane)
  const pesi=(x,y,z,J4,W4,o,un)=>{ const Z=[]; for(let e=0;e<4;e++){ const w=W4[o+e]; if(!w) continue; const n=L.find(n=>n.i===J4[o+e]); if(!n){ Z.push([J4[o+e],w]); continue; } let t=((x-n.s.x)*n.ax.x+(y-n.s.y)*n.ax.y+(z-n.s.z)*n.ax.z)/n.len; t=(n.dopo?lim((t-.08)/.84,0,1):lim((t-.28)/.68,0,1))*2; /* maniche corte e gonnella seguono la spalla e l'anca, la rotazione comincia sotto */ const N=n.dopo?[n.i,n.k,n.k+1]:[n.k,n.k+1,n.i], a=Math.min(1,Math.floor(t)), f=t-a; if(un) Z.push([N[Math.round(t)],w]); else { if(f<.98) Z.push([N[a],w*(1-f)]); if(f>.02) Z.push([N[a+1],w*f]); } }
    const U=[]; for(const [j,w] of Z){ const u=U.find(u=>u[0]===j); u?u[1]+=w:U.push([j,w]); } U.sort((a,b)=>b[1]-a[1]); U.length=Math.min(4,U.length); let s=0, r=0; for(const u of U) s+=u[1]; const tot=W4[o]+W4[o+1]+W4[o+2]+W4[o+3]; for(let e=0;e<4;e++){ const u=U[e]; J4[o+e]=u?u[0]:0; W4[o+e]=u?Math.round(u[1]/s*tot):0; if(u) r+=W4[o+e]; } if(U.length) W4[o]+=tot-r; };
  return {scrivi,pesi}; }
