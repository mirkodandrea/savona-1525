// Una torre appena raggiunta: lo stormo si alza, la camera si stacca e gira larga attorno alla torre (la protagonista e' lei: chi e' salito resta piccolo in cima), poi sale finche' la citta' riempie il quadro come sulla mappa,
// stesso punto, stessa scala, stessa inclinazione. A quel punto la mappa entra in dissolvenza e si disegna. Per tutto il tempo i comandi sono fermi.
import * as THREE from 'three'; import { inquadratura, ALZATA } from './mappa.js';
const lim=(v,a,b)=>Math.min(b,Math.max(a,v)), li=(a,b,v)=>{ v=lim((v-a)/(b-a),0,1); return v*v*v*(v*(v*6-15)+10); }, mix=(a,b,k)=>a+(b-a)*k, FOV=24;
export function creaScenaTorre({cam,eroe,sguardo,lancia}){
  const calmo=matchMedia('(prefers-reduced-motion:reduce)').matches, DUR=calmo?2.2:9.5, A=new THREE.Vector3(), B=new THREE.Vector3(), F=new THREE.Vector3(), D=new THREE.Vector3(), Pa=new THREE.Vector3(), Qa=new THREE.Quaternion(); const ST=new THREE.Vector3(); let s=null, fov=0;
  // la quota piu' bassa da cui, per quasi tutto il giro, nessuna casa o torre vicina copre la cima
  const LARGO=t=>mix(23,33,li(.6,4.2,t)), giroA=t=>mix(li(.2,6.2,t)*.62,1,li(2.8,DUR-.6,t)), dist=(h,f)=>h/2/Math.tan(f*Math.PI/360);
  function quota(){ let meglio=.6, mp=1e9; for(const e of [.10,.18,.27,.38,.5]){ let p=e*7; for(let t=1;t<=4.6;t+=.4){ const a=s.a+s.g*giroA(t), d=dist(LARGO(t),50); D.set(Math.sin(a)*Math.cos(e),Math.sin(e),Math.cos(a)*Math.cos(e)); B_.copy(A).addScaledVector(D,d); B_.y+=2; const h=lancia(B_,D.clone().negate(),d); if(h&&h.distance<d-11) p+=h.distance<5?3:1.4; } if(p<mp){ mp=p; meglio=e; } } return meglio; }
  return { get attiva(){return !!s}, DUR, stormo:ST,
    avvia(i){ const c=inquadratura(eroe.BELVEDERI[i]); const b=eroe.BELVEDERI[i]; A.set(b[1],b[3]-4.5,b[2]); B.set(c.x,c.y,c.z); Pa.copy(cam.position); Qa.copy(cam.quaternion); D.subVectors(cam.position,A); let a=Math.atan2(D.x,D.z), g=-a; g=Math.atan2(Math.sin(g),Math.cos(g)); if(Math.abs(g)<Math.PI*.8) g-=Math.sign(g||1)*Math.PI*2;      /* almeno mezzo giro d'orizzonte, e si finisce guardando a tramontana come la mappa */
      s={t:0,a,g,h:c.alto,yaw:eroe.yaw+Math.PI}; s.e=quota(); document.body.classList.add('scenat'); return DUR; },
    chiudi(){ s=null; document.body.classList.remove('scenat'); },
    prima(){ if(fov){ cam.fov=fov; fov=0; cam.updateProjectionMatrix(); } },
    camera(dt){ if(!s) return; s.t+=dt; sguardo.yaw=s.yaw; sguardo.pit=-.14; if(calmo) return;
      const t=s.t, su=li(3.8,DUR-.35,t), az=s.a+s.g*giroA(t), el=mix(s.e,ALZATA,li(3.4,DUR-.7,t)), base=cam.fov, f=mix(mix(base,50,li(0,1.6,t)),FOV,li(4.4,DUR-.4,t));
      const alto=Math.exp(mix(Math.log(LARGO(t)),Math.log(s.h),su)), l=dist(alto,f); F.lerpVectors(A,B,li(4.6,DUR-.5,t)); D.set(Math.sin(az)*Math.cos(el),Math.sin(el),Math.cos(az)*Math.cos(el));
      ST.set(A.x-Math.sin(az+.5)*7,A.y+8.5+1.1*t,A.z-Math.cos(az+.5)*7); const k=li(0,1.9,t); fov=base; B_.copy(F).addScaledVector(D,l); M_.lookAt(B_,F,SU); Q_.setFromRotationMatrix(M_); cam.position.lerpVectors(Pa,B_,k); cam.quaternion.slerpQuaternions(Qa,Q_,k); cam.fov=mix(base,f,k); cam.updateProjectionMatrix(); } }; }
const B_=new THREE.Vector3(), M_=new THREE.Matrix4(), Q_=new THREE.Quaternion(), SU=new THREE.Vector3(0,1,0);
