// Il personaggio che si guida: cammina, corre, salta, si arrampica su qualunque muro, scavalca, nuota, si tuffa nel fieno. Mani e piedi cercano da soli appigli veri sulla parete.
import { FILO } from './inizio.js'; import { fasePasso, pesoNuoto, ritmoNuoto } from './andature.js'; import { creaTonfo } from './tonfo.js'; import { leggera as leggera_ } from './qualita.js';
import { PEN_P, PEN_Q } from './recita.js'; import * as THREE from 'three'; import { ExtendedTriangle } from 'three-mesh-bvh'; import { creaPrese } from './prese.js'; import { creaCorde, ORIZ } from './corde.js'; import { creaScale, creaScalata } from './scale.js'; import { creaVincoli } from './vincoli.js'; import { creaUmoreEroe } from './viso.js'; import { tinta, riceve } from './figure.js'; import { LUOGHI } from './luoghi_storia.js'; import { C } from './luoghi.js'; import { creaSporta } from './sporta.js'; import { creaCintura } from './cintura.js'; import { tr as dici, lingua } from './lingua.js'; import { creaVesti, VESTI } from './vesti.js';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z), SU=V(0,1,0), GIU=V(0,-1,0), lim=(v,a,b)=>Math.min(b,Math.max(a,v)), liscio=k=>k*k*(3-2*k), PI2=Math.PI*2, ang=a=>((a+Math.PI*3)%PI2+PI2)%PI2-Math.PI, G=17.5, RAG=.28;
// i belvederi: dove salire per vedere la citta' [nome, x, z, quota da raggiungere, scheda]
export const BELVEDERI=[['Torre del Brandale',72.5,-330,56.5,'brandale'],['Tetto della cattedrale',...(p=>[p[0],p[2]])(C(8,0,0)),42.5,'cattedrale'],['Castello Nuovo',22,-88,42.5,'castello'],['Castello di S. Giorgio',184,-234,40.8,'arsenale'],['Castello dello Sperone',61.5,-736,69,'sperone'],['Porta Bellaria',-164,-292,18.8,'bellaria'],['Porta della Foce',-169,-62.5,20.2,'letimbro'],['Porta S. Giovanni',-61,-651,27.8,null],['La Torretta',223,-567,36.9,'torretta']];
export function creaEroe({mats,chiuso=()=>false,S,cam,F,P,gente,solidi,barche,gomene,terreno,sguardo,ingresso,uni,suolo,citta=true,percorso}){
  const {IX,NB,MOV}=F, rip=F.sch.uomo.rip.map(r=>V(...r)), ORD=F.ORD, PAD=F.J.padri, Qg=Float32Array.from(F.quat[0]), Bg=Float32Array.from(F.bac[0]), fps=F.J.fps, tex=new THREE.DataTexture(new Float32Array(F.NX*12),F.NX*3,1,THREE.RGBAFormat,THREE.FloatType), H=F.monta(F.def.eroe,1,tex,S), SCA=1.0;
  const VR=1.6, VEL=[0,1,2,3].map(()=>new Float32Array(4)); VEL[1].set([0,0,0,SCA]); VEL[2].set([tinta(.085,.05,.034),tinta(.15,.022,.02),tinta(.045,.04,.035),tinta(.05,.03,.018)]); VEL[3].set([.98,.35,.6,.45]); VEL[5]=new Float32Array(4); VEL[6]=new Float32Array(4); const volto=creaUmoreEroe(VEL[5],VEL[6]); let posaViso=null; /* espressione fissata a mano, per le prove */
  // ---------------------------------------------------------------- la scena vicina
  const rc=new THREE.Raycaster(); rc.firstHitOnly=true; const scat=new WeakMap(), quanti=()=>solidi().versione??solidi().length; let vic=[], vc=V(1e9), vn=0; const _b=new THREE.Box3(), _c=V();
  function vicini(p){ if(vn===quanti()&&vc.distanceToSquared(p)<16) return vic; vn=quanti(); vc.copy(p); vic=[]; for(const m of solidi()){ let b=scat.get(m); if(!b){ if(!m.userData.urto||m.userData.mobile&&!m.userData.pronta) continue; const g=m.geometry; if(!g.boundingBox) g.computeBoundingBox(); m.updateWorldMatrix(true,false); b=g.boundingBox.clone().applyMatrix4(m.matrixWorld); m.userData.inv=m.matrixWorld.clone().invert(); if(m.userData.mobile) b.expandByScalar(m.userData.mobile); scat.set(m,b); } if(b.distanceToPoint(p)<14) vic.push(m); } return vic; }
  function raggio(o,d,far,tutti){ rc.set(o,d); rc.far=far; const h=rc.intersectObjects(tutti?solidi():vicini(o.distanceToSquared(vc)<9?vc:o),false)[0]; if(!h) return null; h.n=h.face.normal.clone().transformDirection(h.object.matrixWorld); if(h.n.dot(d)>0) h.n.negate(); return h; }
  const terra=(p,su=.95,giu=40)=>{ const h=raggio(_c.set(p.x,p.y+su,p.z).clone(),GIU,su+giu); if(h) return h; const t=terreno(p); return t&&t.point.y<=p.y+su&&t.point.y>p.y-giu?{point:t.point.clone(),n:SU.clone()}:null; };
  // appoggio largo quanto i piedi: sugli spigoli e fra due merli il raggio al centro non basta
  const appoggio=(p,su,giu)=>{ const g=terra(p,su,giu); if(g&&p.y-g.point.y<.55) return g; let b=g; for(const [x,z] of [[.2,0],[-.2,0],[0,.2],[0,-.2]]){ const h=raggio(V(p.x+x,p.y+su,p.z+z),GIU,su+giu); if(h&&h.n.y>.6&&(!b||h.point.y>b.point.y)) b={point:V(p.x,h.point.y,p.z),n:h.n,object:h.object}; } return b; };
  // capsula contro triangoli
  const seg=new THREE.Line3(), tri=new ExtendedTriangle(), q1=V(), q2=V(), bw=new THREE.Box3(), bl=new THREE.Box3(), spinta=V(); let toccato=null;
  function urta(p,y0,y1,piano,RA=RAG){ let c=false; toccato=null; for(let giro=0;giro<3;giro++){ let mosso=false; for(const m of vicini(p)){ seg.start.set(p.x,p.y+y0,p.z); seg.end.set(p.x,p.y+y1,p.z); bw.makeEmpty().expandByPoint(seg.start).expandByPoint(seg.end).expandByScalar(RA+.02); if(!scat.get(m).intersectsBox(bw)) continue; bl.copy(bw).applyMatrix4(m.userData.inv); m.userData.urto.boundsTree.shapecast({intersectsBounds:b=>b.intersectsBox(bl),intersectsTriangle:t=>{ tri.a.copy(t.a).applyMatrix4(m.matrixWorld); tri.b.copy(t.b).applyMatrix4(m.matrixWorld); tri.c.copy(t.c).applyMatrix4(m.matrixWorld); tri.needsUpdate=true; const d=tri.closestPointToSegment(seg,q1,q2); if(d>=RA) return false; spinta.copy(q2).sub(q1); if(d<1e-4) tri.getNormal(spinta); if(piano){ if(Math.abs(spinta.y)>.85*spinta.length()) return false; spinta.y=0; } spinta.normalize().multiplyScalar(RA-d+1e-4); p.add(spinta); seg.start.add(spinta); seg.end.add(spinta); c=mosso=true; (toccato??=V()).copy(spinta).normalize(); return false; }}); } if(!mosso) break; } return c; }
  // ---------------------------------------------------------------- pose
  const posa=()=>({D:new Float32Array(NB*4),p:V()}), A=posa(), B=posa(), U=posa(), Z=posa(), J=rip.map(()=>V()), qa=new THREE.Quaternion(), qb=new THREE.Quaternion(), qc=new THREE.Quaternion(), va=V(), vb=V(), vd=V(), Tmp=new Float32Array(NB*3);
  // i cicli di passo e corsa si ripuliscono dal tremolio della ripresa: si tengono le onde lente della falcata, si sfumano via le vibrazioni
  for(const [n,pieno,zero] of [['cammina',5,10],['corsetta',4,8],['corre',4,8],['scatta',2,6]]){ const m=MOV[n]; if(!m) continue; const N=m.f-1, K=[]; for(let d=0;d<N;d++){ let w=1; for(let h=1;h<=N/2;h++){ const a=h<=pieno?1:h>=zero?0:.5+.5*Math.cos(Math.PI*(h-pieno)/(zero-pieno)); w+=(h===N/2?1:2)*a*Math.cos(2*Math.PI*h*d/N); } K.push(w/N); }
    const filtra=(X,q,passo,off,quat)=>{ const Y=[]; for(let i=0;i<N;i++) Y.push(Array.from(X.subarray((m.i+i)*passo+off,(m.i+i)*passo+off+q))); if(quat){ for(let i=1;i<N;i++) if(Y[i].reduce((a,v,e)=>a+v*Y[i-1][e],0)<0) Y[i]=Y[i].map(v=>-v); if(Y[N-1].reduce((a,v,e)=>a+v*Y[0][e],0)<0) return; } for(let i=0;i<=N;i++){ const o=Array(q).fill(0); for(let j=0;j<N;j++){ const w=K[(i-j+2*N)%N]; for(let e=0;e<q;e++) o[e]+=w*Y[j][e]; } if(quat){ const L=1/Math.hypot(...o); for(let e=0;e<q;e++) o[e]*=L; } X.set(o,(m.i+i)*passo+off); } };
    for(let b=0;b<NB;b++) filtra(Qg,4,NB*4,b*4,true); filtra(Bg,3,3,0,false); }
  // le riprese sono a 24 al secondo: fra una chiave e l'altra si passa con una curva, non con un segmento
  const CR=[0,0,0,0]; function campiona(n,t,o){ const m=MOV[n]; t=m.c?((t%m.d)+m.d)%m.d:lim(t,0,m.d); const f=t*fps, N1=m.f-1, a=Math.min(N1,Math.floor(f)), k=f-a, b=Math.min(N1,a+1), z=m.c?(a-1+N1)%N1:Math.max(0,a-1), d=m.c?(a+2)%N1:Math.min(N1,a+2), k2=k*k, k3=k2*k, W0=-.5*k3+k2-.5*k, W1=1.5*k3-2.5*k2+1, W2=-1.5*k3+2*k2+.5*k, W3=.5*k3-.5*k2; const q0=(m.i+z)*NB*4,q1=(m.i+a)*NB*4,q2=(m.i+b)*NB*4,q3=(m.i+d)*NB*4;
    for(let j=0;j<NB*4;j+=4){ let s0=0,s2=0,s3=0; for(let e=0;e<4;e++){ const c=Qg[q1+j+e]; s0+=c*Qg[q0+j+e]; s2+=c*Qg[q2+j+e]; s3+=c*Qg[q3+j+e]; } const w0=s0<0?-W0:W0, w2=s2<0?-W2:W2, w3=s3<0?-W3:W3; let L=0; for(let e=0;e<4;e++){ const v=Qg[q0+j+e]*w0+Qg[q1+j+e]*W1+Qg[q2+j+e]*w2+Qg[q3+j+e]*w3; o.D[j+e]=v; L+=v*v; } L=1/Math.sqrt(L); for(let e=0;e<4;e++) o.D[j+e]*=L; }
    const c0=(m.i+z)*3,c1=(m.i+a)*3,c2=(m.i+b)*3,c3=(m.i+d)*3; for(let e=0;e<3;e++) CR[e]=Bg[c0+e]*W0+Bg[c1+e]*W1+Bg[c2+e]*W2+Bg[c3+e]*W3; o.p.set(CR[0],CR[1],CR[2]).multiplyScalar(F.SP); return o; }
  function mescola(a,b,k,o=a){ for(let j=0;j<NB*4;j+=4){ let s=0; for(let e=0;e<4;e++) s+=a.D[j+e]*b.D[j+e]; s=s<0?-1:1; let L=0; for(let e=0;e<4;e++){ const v=a.D[j+e]*(1-k)+b.D[j+e]*k*s; o.D[j+e]=v; L+=v*v; } L=1/Math.sqrt(L||1); for(let e=0;e<4;e++) o.D[j+e]*=L; } o.p.lerpVectors(a.p,b.p,k); return o; }
  const copia=(a,b)=>{ b.D.set(a.D); b.p.copy(a.p); };
  function giunti(o){ for(const i of ORD){ const p=PAD[i]; if(p<0) J[i].set(0,0,0); else if(i===IX.pelvis) J[i].copy(o.p); else J[i].subVectors(rip[i],rip[p]).applyQuaternion(qa.fromArray(o.D,p*4)).add(J[p]); } }
  const figli=IX_=>{ const L=[]; for(const i of ORD){ let p=i; while(p>=0&&p!==IX_) p=PAD[p]; if(p===IX_) L.push(i); } return L; }, FI=rip.map((_,i)=>figli(i));
  const ruota=(o,i,q)=>{ for(const k of FI[i]) qb.fromArray(o.D,k*4).premultiply(q).toArray(o.D,k*4); };
  // due ossa: porta l'estremita' sul bersaglio, il gomito o il ginocchio verso "polo"
  function arto(o,a,b,c,T,polo){ giunti(o); const l1=rip[a].distanceTo(rip[b]), l2=rip[b].distanceTo(rip[c]); va.subVectors(T,J[a]); let d=lim(va.length(),.05,(l1+l2)*.995); va.normalize(); const x=(l1*l1-l2*l2+d*d)/(2*d), h=Math.sqrt(Math.max(0,l1*l1-x*x)); vb.copy(polo).addScaledVector(va,-polo.dot(va)).normalize(); const go=J[a].clone().addScaledVector(va,x).addScaledVector(vb,h), fin=J[a].clone().addScaledVector(va,d);
    qc.setFromUnitVectors(vd.subVectors(J[b],J[a]).normalize(),va.subVectors(go,J[a]).normalize()); ruota(o,a,qc); giunti(o); qc.setFromUnitVectors(vd.subVectors(J[c],J[b]).normalize(),va.subVectors(fin,J[b]).normalize()); ruota(o,b,qc); }
  const Mx=new THREE.Matrix4(), base=(x,y)=>{ const X=x.clone().normalize(), Y=y.clone().addScaledVector(X,-y.dot(X)).normalize(); return new THREE.Quaternion().setFromRotationMatrix(Mx.makeBasis(X,Y,V().crossVectors(X,Y))); };
  const MANI={}; for(const [l,s] of [['l',1],['r',-1]]){ const h=rip[IX['hand_'+l]], m=rip[IX['middle_01_'+l]], as=rip[IX['index_01_'+l]].clone().sub(rip[IX['pinky_01_'+l]]), av=m.clone().sub(h); const pal=V().crossVectors(av,as).multiplyScalar(s).normalize(); MANI[l]={q:base(av,pal).invert(),pi:base(rip[IX['ball_'+l]].clone().sub(rip[IX['foot_'+l]]).setY(0),SU).invert()}; }
  function orienta(o,i,inv,av,al,k=1){ const q=base(av,al).multiply(inv); qb.fromArray(o.D,i*4); const g=qb.clone().slerp(q,k).multiply(qb.clone().invert()); ruota(o,i,g); }
  function dita(o,l,piega){ for(const d of ['index','middle','ring','pinky']) for(let k=1;k<4;k++){ const i=IX[`${d}_0${k}_${l}`], h=qa.fromArray(o.D,IX['hand_'+l]*4).clone(); const as=rip[IX['index_01_'+l]].clone().sub(rip[IX['pinky_01_'+l]]).normalize().multiplyScalar(l==='l'?-1:1); new THREE.Quaternion().copy(h).multiply(qc.setFromAxisAngle(as,piega*k*.8)).toArray(o.D,i*4); } }
  const VI=creaVincoli({rip,IX,J,giunti,ruota}); let senzaV=false;
  // ---------------------------------------------------------------- stato
  const pos=V(), vel=V(), prua=V(0,0,1); let yaw=0, st='terra', tS=0, fase=0, velo=0, dist=3.6, braccio=3.6, attivo=false, clip='fermo', tC=0, sf=0, wn=V(0,0,1), arr=null, tuf=null, sicuro=V(), acc={salta:false,giu:false}, quatto=false, tufC=false, capT=0, caduta0=0, vuoto=0, noPresa=0, bacino=0, lod=V(), spazioP=false, giuP=false, buio=0, sguT=null, visti=new Set(), bel=null, belT=0, msg=0, guardaY=0, nasc=false, velato=false, casa=false, piedi={l:0,r:0}; const tasti=ingresso.tasti, joy=ingresso.joy, k=(...c)=>c.some(x=>tasti.has(x))?1:0;
  const vai=(n,s=.16)=>{ secco=false; if(st!==n){ if(n==='aria')stacco=null; st=n; tS=0; } copia(U,Z); sf=s; sf0=s; }; let sf0=.16, giu_=0, giuV=0, atter=null, carica=null, imp=9;
  // quanto manca all'impatto, seguendo la caduta: serve a distendere le gambe in tempo
  // peso del balzo da terra: su con uno strappo, giu' piu' in fretta; oltre i nove metri al secondo torna quello di sempre
  let secco=false; const peso_=v=>!secco||mirato?G:v>0?21:v>-9?29:G;
  const quota_=(v,t)=>{ let y=0; const n=Math.max(1,Math.ceil(t/.02)), h=t/n; for(let i=0;i<n;i++){ const g=peso_(v); y+=v*h-.5*g*h*h; v-=g*h; } return y; };
  function impatto(){ let x=pos.x,y=pos.y,z=pos.z,v=vel.y,t=0; for(let i=0;i<20;i++){ const h=.05, g=peso_(v), nx=x+vel.x*h, nz=z+vel.z*h, ny=y+v*h-.5*g*h*h; if(v<2){ const d=V(nx-x,ny-y,nz-z), l=d.length(), q=raggio(V(x,y+.02,z),d.normalize(),l+.02); if(q&&q.n.y>.45) return t+h*Math.min(1,q.distance/l); if(ny<-1.1) return t+h; } x=nx; y=ny; z=nz; v-=g*h; t+=h; } return 9; }
  function muro(p,h,d,far=1){ const r=raggio(V(p.x,p.y+h,p.z).addScaledVector(d,-.12),d,far+.12); if(r&&Math.abs(r.n.y)<.62){ r.d=r.distance-.12; return r; } return null; }
  // cerca un bordo su cui issarsi, davanti a "p" nella direzione f
  function bordo(p,f,mx=2.5,mn=.42){ for(const d of [.38,.55,.75,1.0,.15,-.1,-.4,-.7]){ const o=V(p.x+f.x*d,p.y+mx+.35,p.z+f.z*d), h=raggio(o,GIU,mx+.35-mn); if(!h||h.n.y<.5) continue; const y=h.point.y-p.y; if(y<mn||y>mx) continue; const t=h.point.clone().addScaledVector(f,.12); const g=raggio(V(t.x,h.point.y+.6,t.z),GIU,1); if(g&&g.n.y>.5&&Math.abs(g.point.y-h.point.y)<.5) t.y=g.point.y; else t.copy(h.point); if(raggio(V(t.x,t.y+.12,t.z),SU,1.25)) continue; const lib=V(p.x,t.y+.45,p.z); if(raggio(lib,f,Math.max(.2,d)+.1)) continue; if(raggio(V(p.x,p.y+1.2,p.z),SU,Math.max(.1,t.y+.4-p.y-1.2))&&d>-.05) continue; return {t,y}; } return null; }
  // sotto una gronda: ci si sporge all'indietro e si gira intorno al bordo
  function gronda(f){ for(const d of [.35,.6,.85,1.1,1.4,1.7]){ const o=V(pos.x-f.x*d,pos.y+.9,pos.z-f.z*d); if(raggio(V(pos.x,pos.y+.9,pos.z),f.clone().negate(),d+.2)) return null; if(raggio(o,SU,2.9)) continue; const b=bordo(V(o.x,pos.y,o.z),f,3.2,.6); if(b){ b.fuori=d; return b; } } return null; }
  function issa(b,f){ if(legato&&b.t.y<42.3) return false; /* prima salita: sulle cornici non ci si ferma, si va al tetto */ const v0=st==='aria'?vel.clone():V(Math.sin(yaw)*velo,0,Math.cos(yaw)*velo), k=preparaIssa(b,f,v0); if(!stradaIssa(k)) return false; arr={...k,a_:b.t.clone(),y:b.y,q:k.q0,bac:V(pos.x,pos.y+.93,pos.z)}; prua.copy(f); vel.set(0,0,0); mossa=null; vai('issa',.12); return true; }
  const puntoIssa=(k,q,y=.12)=>k.lab.clone().addScaledVector(k.f,curva(k.Ks,q)).addScaledVector(k.de,k.lat*(1-tratto_(q,k.q0,.9))).setY(k.lab.y+curva(k.Kh,q)+y);
  function stradaIssa(k){ let p=puntoIssa(k,k.q0); for(let i=1;i<=9;i++){ const n=puntoIssa(k,k.q0+(1-k.q0)*i/9), d=n.clone().sub(p), l=d.length(); if(l>.005&&raggio(p,d.normalize(),l+.05)) return false; p=n; } return !raggio(p,SU,.55); }
  // ---- calarsi: si cerca il ciglio piu' vicino, ci si gira e ci si lascia giu' fino a restare appesi
  function calata(da,largo){ for(const a of [0,.4,-.4,.8,-.8,1.2,-1.2,1.6,-1.6,2.2,-2.2,Math.PI]){ const d=V(Math.sin(da+a),0,Math.cos(da+a)); let t=0; for(let x=.1;x<=(Math.abs(a)>1.7?.5:largo);x+=.1){ const g=terra(V(pos.x+d.x*x,pos.y,pos.z+d.z*x),.35,2.3); if(!g||g.point.y<pos.y-1.95){ t=x; break; } if(Math.abs(g.point.y-pos.y)>.7) break; } if(!t) continue; if(raggio(V(pos.x,pos.y+.7,pos.z),d,t+.7)) continue;
      const g0=terra(V(pos.x+d.x*(t-.1),pos.y,pos.z+d.z*(t-.1)),.4,.9); if(!g0) continue; const y=g0.point.y; let r=null; for(const h of [.05,.12,.22]){ r=raggio(V(pos.x+d.x*(t+.45),y-h,pos.z+d.z*(t+.45)),d.clone().negate(),.9); if(r&&Math.abs(r.n.y)<.75) break; r=null; } if(!r) continue; const n=V(r.n.x,0,r.n.z).normalize(); if(n.dot(d)<.55) continue; const h={p:V(r.point.x,y,r.point.z),n,vero:1}; if(!libera(h)) continue; const f=n.clone().negate(), dentro=terra(V(h.p.x+f.x*.32,y,h.p.z+f.z*.32),.5,.8); if(!dentro) continue;
      const p0=pos.clone(); pos.copy(corpo(h)); const k=preparaIssa({t:dentro.point.clone(),y:1.9},f,V()); pos.copy(p0); if(!stradaIssa(k)) continue; k.da.hand_l=k.mani.l.clone(); k.da.hand_r=k.mani.r.clone(); k.da.foot_l=piedeSu(h,-1).p; k.da.foot_r=piedeSu(h,1).p; const c1=puntoIssa(k,1,-.93); arr={...k,T:1.12,q:1,giu:true,h,resto:p0.sub(c1),bac:V(pos.x,pos.y+.93,pos.z)}; prua.copy(f); vel.set(0,0,0); velo=0; quatto=false; mossa=null; carica=null; vai('issa',.26); return true; } return false; }
  function appendi(h){ wn.copy(h.n); presa=h; mossa=null; turno=1; pos.copy(corpo(h)); const f=h.n.clone().negate(), de=V(-f.z,0,f.x); for(const l of ['l','r']){ const s=l==='l'?-1:1, q=piedeSu(h,s), m=h.p.clone().addScaledVector(de,s*.18); APP['m'+l]={a:m.clone(),b:m}; APP['p'+l]={a:q.p.clone(),b:q.p,su:q.su,da:q.su}; } attesa=0; vai('parete',.22); }
  // ---- da che parte rotolare: dove si va, altrimenti lontano dal muro, purche' ci sia spazio
  let rot=null; function versoCapriola(p,vuoi){ const v=Math.hypot(vel.x,vel.z), b=vuoi??(v>.9?Math.atan2(vel.x,vel.z):yaw); /* base: la direzione dei tasti; la velocita' puo' essere gia' deviata da un urto */ for(const a of [0,.2,-.2,.4,-.4]){ /* solo lievi scarti: girarsi di lato o all'indietro sembrava un cambio di direzione a caso. Senza spazio si atterra in piedi */ const d=V(Math.sin(b+a),0,Math.cos(b+a)); if(raggio(V(p.x,p.y+.55,p.z),d,2.7)) continue; let ok=true; for(const t of [.8,1.6,2.4]){ const g=terra(V(p.x+d.x*t,p.y,p.z+d.z*t),.6,1.2); if(!g||Math.abs(g.point.y-p.y)>.35+.25*t){ ok=false; break; } } if(ok) return b+a; } return null; }
  // ci si aggrappa alla presa migliore attorno alle mani
  function attacca(r){ PE.in_=vel.clone(); PE.ok=false; const n=V(r.n.x,0,r.n.z).normalize(), h0=V(r.point.x,pos.y+1.95,r.point.z), L=[...PR.attorno(h0,1.15),...PR.cornici(h0,n,.7,.9,.75)].filter(h=>h.n.dot(n)>.9&&h.p.y>pos.y+1.15); let b=null,bv=1e9; for(const h of L){ const v=h.p.distanceTo(h0)+(h.p.y<h0.y?.25:0)-(h.vero?.12:0); if(v<bv&&libera(h)){ bv=v; b=h; } } if(!b&&(percorso||pos.y<-.3)) b=grezza(V(r.point.x,pos.y+1.78,r.point.z),n)||{p:V(r.point.x,pos.y+1.75,r.point.z).addScaledVector(n,.02),n,libera:1};      /* muro liscio: non ci si attacca, la via va cercata. Solo dall'acqua ci si tiene comunque */
    if(!b){ noPresa=.45; if(citta&&pos.y>-.3&&++lisci>2) impara('via'); return false; } lisci=0;
    wn.copy(n); vel.set(0,0,0); quatto=false; presa=null; const f=n.clone().negate(), de=V(-f.z,0,f.x); for(const l of ['l','r']){ const s=l==='l'?-1:1; APP['m'+l]={a:V(pos.x,pos.y+1.45,pos.z).addScaledVector(de,s*.24).addScaledVector(f,.18),b:V()}; APP['p'+l]={a:V(pos.x,pos.y+.1,pos.z).addScaledVector(de,s*.13),b:V(),su:true}; } vai('parete',.16); muovi(b,true); return true; }
  // lo slancio: cresce correndo senza fermarsi, passa intatto per salti, bordi, scavalcamenti e capriole; urti, svolte secche e cadute dure lo tolgono
  let lisci=0, spal=null; const O_={urti:0,forza:0}; let sl=0, sc=null, pronto=true, scT=0, piega=0;      /* pronto: lo scatto e' carico; scT: quanto ne resta; piega: il corpo che si butta avanti o frena */
   const VC=()=>5.1+2.1*sl;
  // un ostacolo basso preso in corsa si passa con una mano sopra, senza perdere velocita'
  // una scala davanti: il suolo sale a scatti che una gamba fa da sola, senza muri e con spazio per la testa. Ripida com'e', all'altezza della coscia sembrerebbe un muretto da scavalcare
  let sale_=0; function gradinata(f){ const h0=pos.y; let y=h0, dal=0, su=0, n=0; for(let d=.08;d<=1.24;d+=.08){ const g=raggio(V(pos.x+f.x*d,y+.62,pos.z+f.z*d),GIU,1.3); const dy=g?g.point.y-y:-9; if(dy<-.30){ if(n) break; return null; } /* oltre l'ultimo gradino puo' esserci il vuoto */ if(g.n.y<.85||dy>.46) return null; if(dy>.05){ n++; su=g.point.y-h0; dal=d; if(raggio(V(pos.x+f.x*d,g.point.y+.7,pos.z+f.z*d),SU,.95)) return null; } y=g.point.y; } return n>=2&&su>.24?su/Math.max(dal,.35):0; }
  function scavalca(b,f){ if(velo<3.2||b.y>1.32||b.y<.5) return false; let d0=0; for(let d=.1;d<1.3;d+=.1){ const g=raggio(V(pos.x+f.x*d,pos.y+b.y+.5,pos.z+f.z*d),GIU,.75); if(g){ d0=d; break; } } if(!d0) return false;
    let fine=0, y1=0, giu=false; for(let d=d0+.2;d<d0+1.9;d+=.15){ const g=raggio(V(pos.x+f.x*d,pos.y+b.y+.5,pos.z+f.z*d),GIU,6); if(!g){ return false; } if(g.point.y>pos.y+b.y+.12) return false; if(g.point.y<pos.y+b.y-.45){ fine=d; const h=terra(V(pos.x+f.x*(d+.6),pos.y+b.y-.3,pos.z+f.z*(d+.6)),.2,6); if(!h||h.n.y<.6) return false; y1=h.point.y; giu=y1<pos.y-.5; break; } } if(!fine) return false;
    const D=fine+.6; for(const h of [b.y+.25,b.y+.85]) for(const l of [-.22,.22]) if(raggio(V(pos.x-f.z*l,pos.y+h,pos.z+f.x*l),f,D+.35)) return false; if(raggio(V(pos.x+f.x*D,y1+1.0,pos.z+f.z*D),f,.4)) return false;
    const v=Math.max(velo,4.2), lato=fase%1<.5?1:-1, m=V(pos.x+f.x*(d0+.12)+f.z*lato*.27,0,pos.z+f.z*(d0+.12)-f.x*lato*.27), g=raggio(V(m.x,pos.y+b.y+.5,m.z),GIU,.8); m.y=g?g.point.y:pos.y+b.y; sc={da:pos.clone(),f:f.clone(),D,T:Math.max(D/v,.49+.16*(b.y-.5)+.055*(D-1.6)+.016*(7-v)),d0,fine,v,y1:giu?pos.y:y1,su:b.y,giu,mano:m,lato,m:(d0+fine)/2/D}; yaw=Math.atan2(f.x,f.z); vai('scavalca',.12); return true; }
  // Il centro del muro determina l'apice. Rallenta durante il carico della
  // mano, raccordando la velocità di entrata e di uscita con una cubica.
  function avanzaScavalca(q){
    const e=lim(sc.v*sc.T/sc.D-1,0,.68);
    return q+e*q*(1-q)*(1-2*q);
  }
  function posaScavalca(o){
    const q=lim(tS/sc.T,0,1), s=sc.lato;
    const k=Math.sin(Math.PI*q)**2;
    campiona('salto_c',.20+.52*q,o);
    o.p.y=.95+(o.p.y-.95)*.35;
    // Il bacino passa a lato della mano, la spalla portante si abbassa.
    o.p.x-=s*.20*k;
    o.p.y-=.11*k;
    qc.setFromEuler(E.set(.38*k,0,-s*.64*k));
    for(let i=0;i<NB;i++) if(i!==IX.Root) qb.fromArray(o.D,i*4).premultiply(qc).toArray(o.D,i*4);
    ruota(o,IX.spine_01,qc.setFromEuler(E.set(.35*k,s*.18*k,-s*.30*k)));
    ruota(o,IX.neck_01,qc.setFromEuler(E.set(-.43*k,0,s*.45*k)));
  }
  // Ultimo passaggio dopo la sfumatura con la corsa: i bersagli sono
  // solidali con l'ostacolo, non con il fotogramma della ripresa.
  function contattiScavalca(o,dt){
    const s=sc.lato,l=s>0?'l':'r', u=avanzaScavalca(lim(tS/sc.T,0,1));
    const d=u*sc.D, curva=x=>liscio(lim(x,0,1));
    const peso=curva(d/(sc.d0+.02))*curva((sc.d0+.57-d)/.35);
    if(peso>.001){
      giunti(o);
      const mano=loc(sc.mano); mano.y+=.065;
      mano.lerp(J[IX['hand_'+l]],1-peso);
      arto(o,IX['upperarm_'+l],IX['lowerarm_'+l],IX['hand_'+l],mano,V(s*.8,.1,-1));
      orienta(o,IX['hand_'+l],MANI[l].q,V(-s*.15,.05,1),V(0,-1,0),peso*.9);
    }
    for(const g of ['l','r']){
      giunti(o);
      const piede=IX['foot_'+g], t=J[piede].clone(), lato=g==='l'?1:-1;
      const z=d+t.z, w=curva((z-sc.d0+.61)/.46)*curva((sc.fine+.46-z)/.41)*curva(d/.34);
      if(w>.001){
        t.y+=w*Math.max(0,sc.mano.y-pos.y+.17-t.y);
        t.x-=s*w*(lato===s?.24:.35);
      }
      // La gamba dietro arriva al muro in tre fotogrammi: senza un tetto alla
      // velocita' il piede saltava sopra il bordo in uno solo.
      const prima=(sc.piedi??={})[g], passo_=prima?t.distanceTo(prima):0, frena=passo_>12*dt;
      if(frena)t.lerp(prima,1-12*dt/passo_);
      // e finche' non e' all'altezza del bordo resta al di qua del muro.
      if(pos.y+t.y>=sc.mano.y+.13)(sc.sopra??={})[g]=true;
      const tiene=!sc.sopra?.[g]&&d+t.z>sc.d0-.28;
      if(tiene)t.z=sc.d0-.28-d;
      if(prima)prima.copy(t); else sc.piedi[g]=t.clone();
      if(w<.001&&!frena&&!tiene)continue;
      const rot=qa.fromArray(o.D,piede*4).clone();
      // Il ginocchio parte da dove lo tiene la ripresa e si apre con il peso.
      const gin=J[IX['calf_'+g]].clone().addScaledVector(J[IX['thigh_'+g]],-.5).addScaledVector(J[piede],-.5);
      const polo=V(-s*.75+lato*.28,.42,1);
      if(gin.lengthSq()>.0009)polo.lerp(gin.normalize(),1-w);
      arto(o,IX['thigh_'+g],IX['calf_'+g],piede,t,polo);
      // Conserva l'orientamento della caviglia dopo la flessione del ginocchio.
      ruota(o,piede,rot.multiply(qb.fromArray(o.D,piede*4).invert()));
    }
  }
  // il balzo: con lo slancio il salto si allunga e il corpo si protende. Le gambe sono quelle dello scatto nel momento di massima apertura
  let spacca=null, avanti=1; const forzaBalzo=v=>liscio(lim((v-4.7)/2.1,0,1));
  function posaBalzo(A,oz){ const b=forzaBalzo(oz)*(1-lim((-vel.y-9)/4,0,1)); if(b<=0) return; const x_=a=>qc.setFromAxisAngle(V(1,0,0),a);
    if(!spacca){ spacca={}; const T=MOV.scatta.d; let hi=-9,lo=9; for(let i=0;i<48;i++){ const t=i/48*T; campiona('scatta',t,B); giunti(B); const d=J[IX.foot_l].z-J[IX.foot_r].z; if(d>hi){ hi=d; spacca[1]=t; } if(d<lo){ lo=d; spacca[-1]=t; } } }
    // u: quanto del volo e' passato. Spinta, ginocchio che si raccoglie, gamba dietro che passa avanti, appoggio: nessuna posa resta ferma
    if(tS<.04) uB=0; uB=Math.max(uB,lim(tS/Math.max(.25,tS+imp),0,1)); const u=uB, su=liscio(lim(tS/.11,0,1)), a=avanti>0?'l':'r', z=avanti>0?'r':'l';
    campiona('scatta',spacca[avanti]+u*.06,B); B.p.y=.95+(B.p.y-.95)*(.3+.7*u*u); const pr=.13*Math.sin(Math.PI*lim(u*.9+.12,0,1))-.04*u;
    qc.setFromAxisAngle(V(1,0,0),pr); for(let i=0;i<NB;i++) if(i!==IX.Root) qb.fromArray(B.D,i*4).premultiply(qc).toArray(B.D,i*4); ruota(B,IX.neck_01,x_(-pr*1.2));
    const [t1,k1,t2,k2,b1,g1,b2,g2]=chiave(u); arti(B,'thigh_','calf_','foot_',a,t1,-k1); arti(B,'thigh_','calf_','foot_',z,t2,-k2); arti(B,'upperarm_','lowerarm_','hand_',z,b1,g1); arti(B,'upperarm_','lowerarm_','hand_',a,b2,g2); mescola(A,B,b*su); }
  // nei voli davvero lunghi si pedala nell'aria e le braccia mulinano per tenere l'equilibrio; poi ci si ricompone prima di toccare terra
  const MU={k:0,f:0,on:false}; function mulina(A,oz,dt){ if(tS<.05){ MU.k=0; MU.f=0; MU.on=false; } if(!MU.on&&tS>.14&&oz>3.6&&imp>.5&&tS+imp>1.02&&!tufC) MU.on=true; const w=MU.on&&imp>.32&&MI.k<.05&&!tufC?1:0; MU.k=lim(MU.k+lim(w-MU.k,-dt*4.6,dt*4.2),0,1); if(MU.k<=0) return; MU.f+=dt*(9.6-1.6*lim(tS-.6,0,1));
    const k=liscio(MU.k), f=MU.f, gr=Math.PI/180; copia(A,B); ruota(B,IX.spine_01,qc.setFromEuler(E.set(-.10,.13*Math.sin(f)*avanti,.05*Math.cos(f)))); ruota(B,IX.spine_03,qc.setFromEuler(E.set(-.06,.10*Math.sin(f)*avanti,0))); giunti(B);
    for(const l of ['l','r']){ const s=l==='l'?1:-1, davanti=(l==='l')===(avanti>0), g=f+(davanti?0:Math.PI); arti(B,'thigh_','calf_','foot_',l,(24+44*Math.cos(g))*gr,-(58-42*Math.sin(g))*gr);
      const a=(davanti?-35:145)*gr-f, z=Math.sin(a), y=-Math.cos(a), die=lim(-z,0,1), S0=J[IX['upperarm_'+l]]; arto(B,IX['upperarm_'+l],IX['lowerarm_'+l],IX['hand_'+l],V(S0.x+s*(.17+.15*die),S0.y+y*.46,S0.z+z*(z>0?.45:.30)),V(s,-.25,-.45)); giunti(B); }
    mescola(A,B,k); }
  // un muro davanti, e ci si arriva prima di toccare terra: il corpo si allunga e le mani vanno a cercare l'appiglio
  const MI={k:0,p:V(),n:V(),ok:false}; function mira(oz){ if(mirato&&!mirato.piedi&&mirato.t<.6) return {t:Math.max(0,mirato.t),p:CO.punto(mirato.q,mirato.s),n:V(-vel.x/oz,0,-vel.z/oz),corda:true}; if(oz<1.6||noPresa) return null; const d=V(vel.x/oz,0,vel.z/oz); let r=null; for(const h of [1.35,.75]){ r=raggio(V(pos.x,pos.y+h,pos.z),d,Math.min(5,oz*.62+.5)); if(r) break; } if(!r||Math.abs(r.n.y)>.62) return null; const n=V(r.n.x,0,r.n.z).normalize(); if(-n.dot(d)<.35) return null; const t=Math.max(0,r.distance-.45)/oz; if(t>.62||t>imp+.05) return null;
    const y=pos.y+quota_(vel.y,t)+1.98, h0=V(r.point.x,y,r.point.z), w=raggio(V(h0.x,y,h0.z).addScaledVector(d,-.7),d,1.2); if(w) h0.copy(w.point); else { const c=raggio(V(h0.x,y+.5,h0.z).addScaledVector(d,.18),GIU,1.9); if(!c) return null; h0.y=c.point.y; } let b=null,bv=.95; for(const h of PR.attorno(h0,.95)){ if(h.n.dot(n)<.4) continue; const v=h.p.distanceTo(h0)-(h.vero?.12:0); if(v<bv){ bv=v; b=h; } } return {t,p:b?b.p:h0,n}; }
  function tendi(A,oz,dt){ const m=mira(oz); if(m){ if(MI.k<.02) MI.p.copy(m.p); else MI.p.lerp(m.p,Math.min(1,dt*12)); MI.n.copy(m.n); MI.t=m.t; MI.co=!!m.corda; } const w=m?liscio(lim((.60-m.t)/.34,0,1)):0; MI.k+=(w-MI.k)*Math.min(1,dt*(w>MI.k?13:7)); const k=MI.k; if(k<.01) return; const x_=a=>qc.setFromAxisAngle(V(1,0,0),a), de=V(-MI.n.z,0,MI.n.x), vic=liscio(lim((.24-MI.t)/.22,0,1))*k;
    ruota(A,IX.spine_01,x_(-.16*k)); ruota(A,IX.spine_03,x_(-.12*k)); ruota(A,IX.neck_01,x_(-.22*k)); giunti(A);
    for(const l of ['l','r']){ const s=l==='l'?1:-1, T=loc(MI.p.clone().addScaledVector(MI.n,.03)); T.x+=s*.17; T.y-=.05; T.z-=.05; giunti(A); const M=J[IX['hand_'+l]].clone(), S0=J[IX['upperarm_'+l]], to=T.sub(S0), L_=to.length(); if(L_>.62) to.multiplyScalar(.62/L_); /* piu' lontano del braccio: ci si tende in quella direzione */ to.add(S0); arto(A,IX['upperarm_'+l],IX['lowerarm_'+l],IX['hand_'+l],M.lerp(to,k),V(s*.7,-1,-.35)); if(k>.35) dita(A,l,.62-.55*k); }
    if(vic>.01&&!MI.co){ giunti(A); for(const l of ['l','r']){ const s=l==='l'?1:-1, F_=J[IX['foot_'+l]].clone(), c=A.p; /* i piedi vanno avanti a frenare contro il muro */ arto(A,IX['thigh_'+l],IX['calf_'+l],IX['foot_'+l],F_.lerp(V(c.x+s*.13,c.y-(l==='l'?.52:.66),c.z+.34),vic*.85),V(s*.4,.35,1)); } } }
  // tuffo in capriola: il busto si butta avanti, le mani cercano terra, le gambe restano dietro
  function tuffetto(A){ const w=liscio(lim(tS/.20,0,1)), x_=a=>qc.setFromAxisAngle(V(1,0,0),a); { const o=V(A.p.x,A.p.y,A.p.z); x_(.95*w); for(let i=0;i<NB;i++) if(i!==IX.Root) qb.fromArray(A.D,i*4).premultiply(qc).toArray(A.D,i*4); void o; } ruota(A,IX.neck_01,x_(-.35*w)); giunti(A); const c=J[IX.spine_03];
    for(const l of ['l','r']){ const s=l==='l'?1:-1, M=J[IX['hand_'+l]].clone(), T=V(c.x+s*.19,c.y-.42,c.z+.42); arto(A,IX['upperarm_'+l],IX['lowerarm_'+l],IX['hand_'+l],M.lerp(T,w),V(s*1,-.1,-.3)); giunti(A); const P0=J[IX['foot_'+l]].clone(), p=A.p; arto(A,IX['thigh_'+l],IX['calf_'+l],IX['foot_'+l],P0.lerp(V(p.x+s*.11,p.y-(l==='l'?.30:.44),p.z-(l==='l'?.62:.50)),w*.85),V(s*.3,-.6,1)); giunti(A); } }
  // tempi del balzo: [u, coscia avanti, ginocchio, coscia dietro, ginocchio, braccio opposto, gomito, braccio dietro, gomito] in gradi
  let uB=0; const BALZO=[[0,48,78,-34,16,40,82,-48,56],[.22,80,84,-38,56,58,72,-62,42],[.48,76,54,-22,92,48,62,-50,40],[.74,52,24,2,98,24,64,-16,54],[1,27,14,26,86,-6,70,26,68]].map(r=>r.map((v,i)=>i?v*Math.PI/180:v));
  function chiave(u){ let k=0; while(k<BALZO.length-2&&u>BALZO[k+1][0]) k++; const P=BALZO, q=lim((u-P[k][0])/(P[k+1][0]-P[k][0]),0,1), h=P[k+1][0]-P[k][0], m=(n,i)=>n<=0||n>=P.length-1?0:(P[n+1][i]-P[n-1][i])/(P[n+1][0]-P[n-1][0]); return P[0].slice(1).map((_,j)=>{ const i=j+1,q2=q*q,q3=q2*q; return (2*q3-3*q2+1)*P[k][i]+(q3-2*q2+q)*h*m(k,i)+(3*q2-2*q3)*P[k+1][i]+(q3-q2)*h*m(k+1,i); }); }
  // porta un arto a un angolo dato nel piano di corsa (0 in giu', positivo in avanti); la piega si somma al primo segmento
  function arti(B,p,q,r,l,t,k){ const porta=(o,f,an)=>{ giunti(B); const v=J[f].clone().sub(J[o]); ruota(B,o,qc.setFromAxisAngle(V(1,0,0),-ang(an-Math.atan2(v.z,-v.y)))); }; porta(IX[p+l],IX[q+l],t); porta(IX[q+l],IX[r+l],t+k); }
  // Ricerca solo allo stacco. Le rotazioni sono globali: per specchiare
  // sul piano sagittale si scambiano i lati e si negano le componenti y,z.
  const opposto=F.J.ossa.map((n,i)=>IX[n.replace(/_([lr])$/,(_,l)=>l==='l'?'_r':'_l')]??i);
  const riflessa=posa(), partenze=[];
  let stacco=null, ultimoVolo='', penultimoVolo='';
  function campionaSalto(nome,t,o,ribalta){
    if(!ribalta)return campiona(nome,t,o);
    campiona(nome,t,riflessa);
    o.p.copy(riflessa.p);o.p.x=-o.p.x;
    for(let i=0;i<NB;i++){
      const a=i*4,b=opposto[i]*4;
      o.D[a]=riflessa.D[b];o.D[a+1]=-riflessa.D[b+1];
      o.D[a+2]=-riflessa.D[b+2];o.D[a+3]=riflessa.D[b+3];
    }
    return o;
  }
  function scegliStacco(v){
    const arti=[IX.calf_l,IX.calf_r,IX.foot_l,IX.foot_r,IX.hand_l,IX.hand_r];
    const misura=o=>{
      giunti(o);
      return arti.map(i=>J[i].clone().sub(J[IX.pelvis]));
    };
    if(!partenze.length){
      for(const nome of ['salto_c','salta'])for(const ribalta of [false,true]){
        for(const t of nome==='salta'?[.08,.12,.16]:[.13,.17,.21,.25]){
          const punti=misura(campionaSalto(nome,t,B,ribalta));
          partenze.push({nome,ribalta,t,punti,lato:punti[0].z>punti[1].z?1:-1});
        }
      }
    }
    const ora=misura(U), nome=v<1.6?'salta':'salto_c';
    let costo=Infinity;
    for(const c of partenze){
      if(c.nome!==nome)continue;
      let d=0;
      for(let i=0;i<arti.length;i++){
        const a=ora[i],b=c.punti[i];
        d+=(i<2?1.6:i<4?1:.32)*((a.z-b.z)**2+.55*(a.y-b.y)**2+.2*(a.x-b.x)**2);
      }
      if(d<costo){costo=d;stacco=c;}
    }
    const apertura=Math.abs(ora[0].z-ora[1].z);
    const appoggio=Math.abs(ora[2].y-ora[3].y);
    const preferenze=[
      ['falcata',apertura*1.6+.06*v],
      ['raccolto',.72-apertura*.6+appoggio],
      ['slancio',.48+.65*appoggio+.18*Math.abs(ora[4].z-ora[5].z)]
    ];
    // Se due soluzioni sono compatibili, privilegia una silhouette nuova.
    let migliore=-Infinity,volo;
    for(const [tipo,punti] of preferenze){
      const valore=punti-(ultimoVolo===tipo?1.35:penultimoVolo===tipo?.74:0);
      if(valore>migliore){migliore=valore;volo=tipo;}
    }
    penultimoVolo=ultimoVolo;ultimoVolo=volo;
    stacco={...stacco,volo,apertura,daFermo:v<1.6};
    avanti=stacco.lato;
    uB=0;
  }
  // Mantieni la scelta anche all'apice. Gli angoli sono nel piano di
  // avanzamento, in gradi: coscia, ginocchio, braccio e gomito per lato.
  const VOLI={
    falcata:[[64,54,-38,55,-55,40,52,68],[75,36,-32,78,-44,27,42,62],[44,23,-12,64,-17,24,20,45]],
    raccolto:[[50,90,20,86,37,43,58,51],[97,109,77,115,53,32,70,26],[63,66,34,81,22,22,30,35]],
    slancio:[[83,107,-12,78,-18,71,84,48],[99,96,10,110,-32,48,100,21],[56,38,12,95,-30,42,68,31]]
  };
  // Fra il braccio alto della ripresa e quello indietro della posa ci sono
  // circa 180 gradi: scegliendo a ogni fotogramma la via piu' corta il braccio
  // cambiava lato di colpo. La via si sceglie allo stacco e poi si tiene.
  function sfumaVolo(o,b,k){
    const nuovo=!stacco.via, W=stacco.via??={o:new Float64Array(NB*4),b:new Float64Array(NB*4)};
    const dot=(p,q,j)=>p[j]*q[j]+p[j+1]*q[j+1]+p[j+2]*q[j+2]+p[j+3]*q[j+3];
    for(let j=0;j<NB*4;j+=4){
      const so=!nuovo&&dot(o.D,W.o,j)<0?-1:1, sb=(nuovo?dot(b.D,o.D,j):dot(b.D,W.b,j))<0?-1:1;
      let L=0;
      for(let e=j;e<j+4;e++){ W.o[e]=o.D[e]*so; W.b[e]=b.D[e]*sb; const v=W.o[e]*(1-k)+W.b[e]*k; o.D[e]=v; L+=v*v; }
      L=1/Math.sqrt(L||1);
      for(let e=j;e<j+4;e++) o.D[e]*=L;
    }
    o.p.lerp(b.p,k);
  }
  function disegnaVolo(o){
    if(!stacco||tufC||tS<=0||imp<.045||vel.y< -8)return;
    const curva=x=>liscio(lim(x,0,1));
    const u=lim(tS/.68,0,1), peso=curva(tS/.20)*curva((imp-.045)/.22)*(1-curva((tS-.60)/.26));
    if(peso<.001)return;
    const {volo,lato,daFermo}=stacco, pose=VOLI[volo];
    const i=u<.48?0:1, k=curva(i===0?(u-.14)/.34:(u-.48)/.36);
    const a=pose[i].map((x,j)=>(x+(pose[i+1][j]-x)*k)*Math.PI/180);
    const prima=lato>0?'l':'r', altra=lato>0?'r':'l';
    copia(o,B);
    const raccoglie=volo==='raccolto';
    ruota(B,IX.spine_01,qc.setFromEuler(E.set(raccoglie?.15:-.08,lato*(raccoglie?.03:.16),-lato*.055)));
    ruota(B,IX.neck_01,qc.setFromAxisAngle(V(1,0,0),raccoglie?-.11:.04));
    arti(B,'thigh_','calf_','foot_',prima,a[0],-a[1]);
    arti(B,'thigh_','calf_','foot_',altra,a[2],-a[3]);
    arti(B,'upperarm_','lowerarm_','hand_',prima,a[4],a[5]);
    arti(B,'upperarm_','lowerarm_','hand_',altra,a[6],a[7]);
    // Lascia scendere la punta del piede posteriore, senza torcere
    // la caviglia con tutta la rotazione della gamba.
    for(const l of [prima,altra]){
      const punta=l===prima?-.09:raccoglie?-.36:-.74;
      orienta(B,IX['foot_'+l],MANI[l].pi,V(l==='l'?.07:-.07,punta,1),SU,.74);
    }
    sfumaVolo(o,B,peso*(daFermo?.7:.93));
  }
  // ---- il balzo di corsa, disegnato per intero: u va da 0 (stacco) a 1 (appoggio). Gradi nel piano di corsa, 0 = in giu', + = avanti.
  // coscia e ginocchio della gamba che sale, coscia e ginocchio di quella che ha spinto, braccio e gomito dal lato della gamba che sale, braccio e gomito opposti, busto, punta del piede davanti e dietro
  const CORSA=[
    [0,   46,80, -34, 8, -34,80,  34,92, 13, -.10,-.95],
    [.16, 74,92, -30,38, -48,70,  58,82, 10, -.10,-.90],
    [.38, 66,66, -12,82, -38,62,  54,72,  8,  .10,-.60],
    [.62, 42,26,  16,100,-10,66,  24,72, 11,  .28,-.35],
    [.84, 20, 8,  38,94,  20,78,  -8,76, 14,  .22,-.25],
    [1,   13,27,  46,84,  34,86, -26,74, 16,  .02,-.25]];
  // da fermi: ci si allunga spingendo, le ginocchia salgono un poco, poi le gambe scendono a cercare terra
  const FERMO=[
    [0,    4, 6,  -8, 4,  72,48,  66,52, -3, -.95,-.95],
    [.24, 14,30,   0,22, 104,40,  98,44,  4, -.80,-.90],
    [.50, 44,72,  28,60,  92,46,  84,50, 17, -.30,-.45],
    [.76, 38,44,  22,38,  52,52,  42,54, 18,  .05,-.10],
    [1,   26,40,  14,36,  18,46,   8,48, 14,  .06, .02]];
  function curvaChiavi(P,u){ let k=0; while(k<P.length-2&&u>P[k+1][0]) k++; const h=P[k+1][0]-P[k][0], q=lim((u-P[k][0])/h,0,1), q2=q*q, q3=q2*q, m=(n,i)=>n<=0||n>=P.length-1?0:(P[n+1][i]-P[n-1][i])/(P[n+1][0]-P[n-1][0]); return P[0].map((_,i)=>(2*q3-3*q2+1)*P[k][i]+(q3-2*q2+q)*h*m(k,i)+(3*q2-2*q3)*P[k+1][i]+(q3-q2)*h*m(k+1,i)); }
  // inclina un tratto di schiena (dall'osso o fino a f) a un angolo dato: 0 = in piedi, + = in avanti
  function schiena(B,o,f,gradi){ giunti(B); const v=J[f].clone().sub(J[o]); ruota(B,o,qc.setFromAxisAngle(V(1,0,0),ang(gradi*Math.PI/180-Math.atan2(v.z,v.y)))); }
  function balzoCorsa(o,oz){
    const cade=liscio(lim((-vel.y-9.5)/4,0,1)), peso=liscio(lim(tS/.09,0,1))*(1-cade); uB=Math.max(uB,lim(tS/Math.max(.2,tS+imp),0,1)); if(peso<.001) return;
    const {lato,volo,daFermo}=stacco, q=curvaChiavi(daFermo?FERMO:CORSA,uB), am=daFermo?1:.72+.28*lim((oz-2)/4,0,1), G_=Math.PI/180, mezzo=Math.sin(Math.PI*uB), va=daFermo?0:volo==='raccolto'?1:volo==='slancio'?-1:0; const prima=lato>0?'l':'r', altra=lato>0?'r':'l';
    copia(o,B); const alto=q[9]+2*(1-am);
    schiena(B,IX.pelvis,IX.spine_02,alto-2); schiena(B,IX.spine_02,IX.neck_01,alto+3); schiena(B,IX.neck_01,IX.head,alto+6);
    // le spalle girano contro il bacino, il viso resta avanti
    const tor=daFermo?0:lato*(.20*Math.cos(Math.PI*uB)+.06)*am; ruota(B,IX.spine_02,qc.setFromAxisAngle(V(0,1,0),-tor)); ruota(B,IX.neck_01,qc.setFromAxisAngle(V(0,1,0),tor*.85));
    // le braccia si puntano per intero: con le gambe lo stesso: ruotandole solo nel piano di corsa resterebbe l'apertura laterale della ripresa
    const punta=(o,f,an,la)=>{ giunti(B); ruota(B,o,qc.setFromUnitVectors(J[f].clone().sub(J[o]).normalize(),V(Math.sin(la),-Math.cos(an)*Math.cos(la),Math.sin(an)*Math.cos(la)))); };
    for(const [l,t,k] of [[prima,q[1]*am,q[2]+va*14*mezzo],[altra,q[3]*am,q[4]+va*12*mezzo]]){ const s=l==='l'?1:-1; punta(IX['thigh_'+l],IX['calf_'+l],t*G_,s*.07); punta(IX['calf_'+l],IX['foot_'+l],(t-k)*G_,s*.01); }
    for(const [l,t,k] of [[prima,(q[5]-va*8*mezzo)*am,q[6]],[altra,(q[7]+va*8*mezzo)*am,q[8]]]){ const s=l==='l'?1:-1, ap=(.16+.20*mezzo)*am; punta(IX['upperarm_'+l],IX['lowerarm_'+l],t*G_,s*ap); punta(IX['lowerarm_'+l],IX['hand_'+l],(t+k)*G_,s*(ap*.3-.16)); }      // gomiti un poco aperti, mani verso il centro
    orienta(B,IX['foot_'+prima],MANI[prima].pi,V(prima==='l'?.07:-.07,q[10],1),SU,.85); orienta(B,IX['foot_'+altra],MANI[altra].pi,V(altra==='l'?.07:-.07,q[11],.75),SU,.85);
    sfumaVolo(o,B,peso);
  }
  // quale piede sta portando il peso, o sta per portarlo: da li' si spinge
  const appoggiaSx=()=>{ giunti(U); const l=J[IX.foot_l], r=J[IX.foot_r]; return (r.y-l.y)+(l.z-r.z)*.45>0; };
  // Il salto in corsa e' la cattura di una persona vera, intera: appoggio e spinta (0-.15 s), volo (.15-.70), arrivo (.70-1.17). Qui le parti a terra
  function ripresa(o,dt){
    if(carica){ const q=lim(carica.t/carica.T,0,1);
      if(carica.corsa){ campionaSalto('salto_c',.02+.13*q,D_,carica.ribalta); mescola(o,D_,liscio(lim(carica.t/.055,0,1))); }
      else { // da fermi: giu' con le braccia indietro, poi le braccia partono prima delle gambe
        const giu=liscio(lim(q/.60,0,1))*(1-liscio(lim((q-.66)/.34,0,1))), su=liscio(lim((q-.60)/.40,0,1)); campiona('atterra',.16,D_); mescola(o,D_,giu*.72); if(su>0){ campiona('salta',.08,D_); mescola(o,D_,su*.5); } braccini(o,-58*liscio(lim(q/.55,0,1))+(58+72)*liscio(lim((q-.48)/.46,0,1)),18+30*liscio(lim((q-.5)/.4,0,1)),1); }
    } else if(atter?.T){ atter.t+=dt; const q=atter.t/atter.T; if(q>=1||quatto){ atter=null; return; }
      if(atter.fermo){ campiona('atterra',.03+.62*q,D_); mescola(o,D_,atter.fermo*(1-liscio(lim((q-.35)/.65,0,1)))); }
      else { campionaSalto('salto_c',.70+.47*q,D_,atter.ribalta); mescola(o,D_,1-liscio(lim((q-.42)/.58,0,1))); } } }
  // chinarsi su un cane: ginocchia piegate, busto avanti, la destra va dalla testa alle spalle e torna
  function carezza(o){ const {a,k,g}=coccola, L=.8*a.s, h=a.y+a.s*.66, u=.5-.5*Math.cos((g||0)*3.6), av=L*(.62-.62*u), T=V(a.x+Math.sin(a.d)*av,h+a.s*(.20-.13*u)+.035,a.z+Math.cos(a.d)*av); campiona('quatto',tC,D_); mescola(o,D_,k*.92); ruota(o,IX.spine_01,qc.setFromAxisAngle(V(1,0,0),.20*k)); ruota(o,IX.neck_01,qc.setFromAxisAngle(V(1,0,0),.10*k)); giunti(o); const p=T.sub(pos).applyAxisAngle(SU,-yaw), da=J[IX.hand_r].clone(); p.lerpVectors(da,p,k); copia(o,B); arto(B,IX.upperarm_r,IX.lowerarm_r,IX.hand_r,p,V(-1,-.5,-.35)); const v=V(Math.sin(a.d-yaw),0,Math.cos(a.d-yaw)).negate(); if(v.z<0) v.multiplyScalar(-1); manoVerso(B,'r',v.setY(-.12),V(0,-1,0)); dita(B,'r',.16); mescola(o,B,k); }
  // passo e corsa: il bacino si porta sopra la gamba che regge e scende un poco quando prende il carico; l'altra anca cede, le spalle compensano. I piedi restano dove li mette la ripresa
  function caricaPasso(o,v,k,dt){ giunti(o); const l=J[IX.foot_l].clone(), d=J[IX.foot_r].clone(); carS+=(Math.tanh((l.y-d.y)/.13)-carS)*(1-Math.exp(-dt*22)); const corre=liscio(lim((v-1.8)/3.2,0,1)), w=k*liscio(lim((v-.5)/.9,0,1))*(1-.5*liscio(lim((v-3.4)/3.2,0,1))), c=carS*w;      /* lanciati si oscilla la meta': il passo e' corto e il peso va avanti */ if(w<=0) return; const z_=a=>qc.setFromAxisAngle(V(0,0,1),a);
const Z=n=>{ const a=J[IX[n+'_l']], b=J[IX[n+'_r']]; return Math.atan2(a.y-b.y,Math.hypot(a.x-b.x,a.z-b.z)); }, an=Z('thigh'), sp=Z('upperarm'), cal=k*liscio(lim((v-.8)/1.2,0,1)); /* la ripresa sculetta gia' di suo: anche e spalle si calmano, e del carico resta un accenno */ const dA=-an*.45*cal-c*.014, dS=-sp*.55*cal+c*.016;
    o.p.x-=c*.010; o.p.y-=c*carS*(.006+.018*corre); ruota(o,IX.pelvis,z_(dA)); ruota(o,IX.spine_01,z_(-dA+dS*.6)); ruota(o,IX.spine_03,z_(dS*.4)); ruota(o,IX.neck_01,z_(-dS)); giunti(o);
    for(const [a,T] of [['l',l],['r',d]]){ const q=new THREE.Quaternion().fromArray(o.D,IX['foot_'+a]*4), g=J[IX['calf_'+a]].clone().sub(J[IX['thigh_'+a]].clone().add(J[IX['foot_'+a]]).multiplyScalar(.5)); if(g.lengthSq()<1e-4) g.set(0,.1,1); arto(o,IX['thigh_'+a],IX['calf_'+a],IX['foot_'+a],T,g); const f=IX['foot_'+a]; ruota(o,f,q.multiply(new THREE.Quaternion().fromArray(o.D,f*4).invert())); } }
  // per ultimo: il piede che tocca terra sta piatto sul suolo, con la punta verso la marcia. Solo quello rimasto dietro, che spinge, alza il tallone; quello in aria non si tocca
  const sN=V(0,1,0), sL=V(0,1,0); function suola(o,l){ const q=new THREE.Quaternion().fromArray(o.D,IX['foot_'+l]*4), a=V().subVectors(rip[IX['ball_'+l]],rip[IX['foot_'+l]]).setY(0).normalize().applyQuaternion(q); return {a,su:V(0,1,0).applyQuaternion(q)}; }
  const fermoGiu=l=>velo<2||sale_>.12?piedi[l]:null, quotaS=(l,p)=>fermoGiu(l)??lim(-(sL.x*p.x+sL.z*p.z)/sL.y,-.3,.3);
  // ogni piede che tocca terra resta li' dov'e' caduto, fermo e con la sua direzione, e il corpo gli passa sopra e gli gira attorno. Da qui nascono le svolte: si cambia direzione solo mentre un piede spinge
  const AP={l:{on:false,via:false,P:V(),d:0,t:9},r:{on:false,via:false,P:V(),d:0,t:9},giu:true,duty:1,appena:null,prep:0};
  function appoggi(dt,h){ let giu=false; AP.appena=null; for(const l of ['l','r']){ const a=AP[l], tocca=h[l]<(a.tocca?.060:.030); if(tocca&&!a.tocca){ a.t=0; a.via=false; AP.appena=l; } else a.t+=dt; if(!tocca){ a.on=false; a.via=false; } a.tocca=tocca; giu||=tocca; } AP.giu=giu; AP.duty+=((giu?1:0)-AP.duty)*(1-Math.exp(-dt*3)); }
  function piatti(o,dt){ const hh={l:1,r:1}, blocca=velo>.4&&sale_<.12&&!quatto; sL.lerp(_vN.copy(sN).applyAxisAngle(SU,-yaw),1-Math.exp(-dt*14)).normalize(); giunti(o); const bz=J[IX.pelvis].z; for(const l of ['l','r']){ const F=IX['foot_'+l], B_=IX['ball_'+l], s=l==='l'?1:-1, f=J[F].clone(), g=quotaS(l,f), h=Math.min(f.y-rip[F].y,J[B_].y-rip[B_].y)-g, w=1-liscio(lim((h-.02)/.10,0,1)); const q_=AP[l], fisso=sv?.l===l&&q_.on&&!q_.via; hh[l]=fisso?0:h+(q_.via?.09:0); if(h>.10&&!fisso) q_.on=false; /* il piede esterno, ancora in aria, va a cadere piu' largo */ const largo=AP.prep*(1-w*(q_.on?1:0)); q_.su=lim((q_.su||0)+(q_.via?dt/.07:-dt/.10),0,1); if(w<=0&&largo<.02&&!q_.ult&&!q_.res&&q_.su<.01&&!(sv?.l===l&&q_.on&&!q_.via)) continue; const fx=f.clone(); if(largo>.02&&eMu*s<0){ fx.x+=s*.12*largo; fx.z+=.16*largo; }
      const {a}=suola(o,l), N=fermoGiu(l)===null?sL:SU, dietro=liscio(lim((bz-f.z-.10)/.22,0,1)), giu=Math.min(0,Math.asin(lim(a.y,-1,1)))*dietro, di0=s*.10+lim(Math.atan2(a.x,a.z)-s*.10,-.22,.22), tiene=(()=>{ if(!blocca||q_.via||w<.5&&!q_.on&&sv?.l!==l) return 0; const W=mon(fx); if(!q_.on){ q_.on=true; /* tocca dov'e' davvero, scarto compreso */ q_.P.copy(q_.res?mon(fx.clone().add(q_.res)):W); q_.d=yaw+di0; q_.res=null; return 1; } const D=loc(q_.P).sub(fx).setY(0), m=D.length(), gira=sv?.l===l; if(gira){ /* il piede della svolta regge finche' la gamba ci arriva, poi spinge via */ const g=J[IX['thigh_'+l]], L_=(rip[IX['thigh_'+l]].distanceTo(rip[IX['calf_'+l]])+rip[IX['calf_'+l]].distanceTo(rip[F])), z=loc(q_.P), d=Math.hypot(z.x-g.x,rip[F].y-g.y,z.z-g.z)/L_; if(d>1.03){ q_.via=true; sv.via=true; return 0; } return 1; } if(m>.22){ q_.via=true; return 0; } return w*(1-liscio(lim((m-.12)/.10,0,1))); })(), di=q_.on&&!q_.via?di0+lim(ang(q_.d-yaw)-di0,-1.0,1.0)*Math.max(tiene,w*.6):di0, av=V(Math.sin(di),0,Math.cos(di)); av.addScaledVector(N,-av.dot(N)).normalize().multiplyScalar(Math.cos(giu)).addScaledVector(N,Math.sin(giu));
      const alto=g+rip[F].y+Math.sin(-giu)*Math.hypot(rip[B_].x-rip[F].x,rip[B_].z-rip[F].z), Wt=Math.max(w,tiene), y=f.y<alto?alto:f.y+(alto-f.y)*Wt*(1-(fisso?0:dietro)); const T=fx.clone(); if(tiene>0){ const D=loc(q_.P); T.x+=(D.x-fx.x)*tiene; T.z+=(D.z-fx.z)*tiene; q_.ult=T.clone().sub(fx).setY(0); q_.ur=di; } else { if(q_.ult){ q_.res=q_.ult; q_.ult=null; } if(q_.res){ q_.res.multiplyScalar(Math.exp(-dt*13)); T.add(q_.res); if(q_.res.lengthSq()<1e-5) q_.res=null; } } T.y+=(y-f.y)*Wt+.075*liscio(q_.su); if(T.distanceToSquared(f)>1.2e-5){ const k=J[IX['calf_'+l]].clone().sub(J[IX['thigh_'+l]].clone().add(f).multiplyScalar(.5)); if(k.lengthSq()<4e-4) k.set(s*.1,0,1); const q=new THREE.Quaternion().fromArray(o.D,F*4); arto(o,IX['thigh_'+l],IX['calf_'+l],F,T,k); ruota(o,F,q.multiply(new THREE.Quaternion().fromArray(o.D,F*4).invert())); }
      orienta(o,F,MANI[l].pi,av,N,Wt); giunti(o); } appoggi(dt,hh); }
  // il fiato: lo sforzo sale correndo a tutta o arrampicando e passa in pochi secondi. Cambia solo il respiro (petto, spalle, capo), mai la velocita'
  const FI_={a:0,f:0,v:0,y:null}; function fiato(dt){ if(dt<=0) return; const su=FI_.y===null?0:Math.abs(pos.y-FI_.y)/dt; FI_.y=pos.y; const sale=st==='terra'&&velo>5?1/13:st==='terra'&&velo>3?1/45:(st==='parete'||st==='corda'||st==='scala'||st==='asta')&&su>.25?1/(su>1.2?12:22):st==='issa'||st==='scavalca'?1/9:0; if(sale) FI_.a+=(1.08-FI_.a)*sale*1.9*dt; else if(st!=='aria') FI_.a-=FI_.a*dt/(velo<.5?6:11); FI_.a=lim(FI_.a,0,1); FI_.f=(FI_.f+dt*(.24+.56*FI_.a))%1;
    /* si prende aria in fretta e si butta fuori piu' piano */ const q=FI_.f, i=q<.42?liscio(q/.42):1-liscio((q-.42)/.58); FI_.v=i; VESTI.uRes.value=(.0025+.0125*FI_.a)*(i-.25); }
  function respiraA(o){ if(regia) return; const k=FI_.a, v=(FI_.v-.4)*(.25+k*(velo>3?.75:1.2)), x_=a=>qc.setFromAxisAngle(V(1,0,0),a), z_=a=>qc.setFromAxisAngle(V(0,0,1),a), curvo=.13*liscio(lim((k-.35)/.5,0,1))*(1-lim(velo/1.2,0,1)); ruota(o,IX.spine_01,x_(curvo)); ruota(o,IX.spine_03,x_(-.050*v)); ruota(o,IX.clavicle_l,z_(.075*v)); ruota(o,IX.clavicle_r,z_(-.075*v)); ruota(o,IX.neck_01,x_(.028*v-curvo*.75)); }
  // fermi appesi o su una scala il corpo resta vivo: respira, passa il peso da un lato all'altro, ogni tanto una mano riassesta la presa. Mani e piedi non lasciano l'appiglio
  const VV={t:0,k:0,f:0,p:V(),R:0,l:'l',pr:5}; function vive(o,dt){ const mossa=VV.p.distanceTo(pos)/Math.max(dt,1e-3); VV.p.copy(pos); VV.f=mossa>.12?0:VV.f+dt; VV.k+=((VV.f>.2?1:0)-VV.k)*(1-Math.exp(-dt*(VV.f>.2?2.2:9))); VV.t+=dt; if(VV.k<.01){ VV.R=0; VV.pr=2.5+Math.random()*3; return; }
    const t=VV.t, k=VV.k, on=(a,b,c)=>(Math.sin(t*a+b)+.55*Math.sin(t*a*1.63+b*2.1+1)+.3*Math.sin(t*a*2.41+c))/1.5, lato=Math.tanh(on(.62,.4,2)*1.7), re=(FI_.v*2-1)*(1+1.6*FI_.a), libere=st==='asta'||st==='corda'&&!!gr?.presaBarra; giunti(o);
    const P={}; for(const n of libere?['hand_l','hand_r']:['hand_l','hand_r','foot_l','foot_r']){ const a=n[0]==='h'?['upperarm','lowerarm']:['thigh','calf'], l=n.at(-1), A_=IX[a[0]+'_'+l], B_=IX[a[1]+'_'+l], C_=IX[n], po=J[B_].clone().sub(J[A_].clone().add(J[C_]).multiplyScalar(.5)); if(po.lengthSq()<4e-4) po.set((l==='l'?1:-1)*.3,n[0]==='h'?-.4:.2,n[0]==='h'?-.4:1); P[n]={A_,B_,C_,l,po,T:J[C_].clone(),q:new THREE.Quaternion().fromArray(o.D,C_*4),R:(rip[A_].distanceTo(rip[B_])+rip[B_].distanceTo(rip[C_]))*.993}; }
    const z_=a=>qc.setFromAxisAngle(V(0,0,1),a), y_=a=>qc.setFromAxisAngle(SU,a), x_=a=>qc.setFromAxisAngle(V(1,0,0),a);
    o.p.x+=k*lato*(libere?.014:.026); o.p.y+=k*(.004*re-.007*Math.abs(lato)); o.p.z+=k*(.007*on(.43,2.2,.7)); ruota(o,IX.pelvis,z_(k*lato*.035)); ruota(o,IX.spine_01,z_(-k*lato*.045)); ruota(o,IX.spine_01,y_(k*.035*on(.37,1.1,4))); ruota(o,IX.spine_03,x_(-k*.014*re)); ruota(o,IX.neck_01,y_(k*.13*Math.tanh(on(.29,3.3,1.2)*1.5))); ruota(o,IX.neck_01,x_(k*(.012*re+.05*on(.33,.6,2.8))));
    // una mano per volta si apre appena, si sposta di un dito e richiude
    if((VV.pr-=dt)<0&&VV.R<=0&&k>.9){ VV.R=1; VV.l=VV.l==='l'?'r':'l'; VV.pr=5+Math.random()*6; } const e=VV.R>0?Math.sin(Math.PI*VV.R)**2:0; if(VV.R>0) VV.R=Math.max(0,VV.R-dt/.62);
    giunti(o); for(const n in P) if(n[0]==='h'){ const q=P[n], v=q.T.clone().sub(J[q.A_]), d=v.length(); if(d>q.R){ o.p.addScaledVector(v,(d-q.R)/d); giunti(o); } }
    for(const n in P){ const q=P[n], mano=n[0]==='h'; if(mano&&q.l===VV.l&&e>0){ q.T.y-=.016*e*k; q.T.z-=.012*e*k; } arto(o,q.A_,q.B_,q.C_,q.T,q.po); ruota(o,q.C_,q.q.multiply(new THREE.Quaternion().fromArray(o.D,q.C_*4).invert())); if(mano&&q.l===VV.l&&e>0){ copia(o,Sp); dita(Sp,q.l,.45); for(const i of DITA[q.l]) qa.fromArray(o.D,i*4).slerp(qb.fromArray(Sp.D,i*4),.6*e*k).toArray(o.D,i*4); } giunti(o); } }
  // le due braccia insieme, puntate nel piano del corpo: gradi, 0 = in giu', + = avanti
  function braccini(o,t,k,w){ copia(o,B); for(const l of ['l','r']){ const s=l==='l'?1:-1, a=t*Math.PI/180, b=(t+k)*Math.PI/180; for(const [x,y,an,la] of [['upperarm_','lowerarm_',a,.16],['lowerarm_','hand_',b,-.05]]){ giunti(B); ruota(B,IX[x+l],qc.setFromUnitVectors(J[IX[y+l]].clone().sub(J[IX[x+l]]).normalize(),V(s*Math.sin(la),-Math.cos(an)*Math.cos(la),Math.sin(an)*Math.cos(la)))); } } mescola(o,B,w); }
  // cambio di direzione in corsa: il piede esterno si pianta, il peso scende e passa sull'altra gamba, poi si spinge nella direzione nuova. sv: t tempo, s verso (1 a sinistra), k forza, fr inversione con frenata
  // una direzione nuova parte dall'alto: subito lo sguardo, poi il busto, per ultime le gambe (antT: da quanto la si chiede; eMu: quanto manca)
  let antT=0, eMu=0; const PRE=[0,0,0,0]; function precede(o,dt){ const v=eMu+lim(girV*.05,-.14,.14), t=tira_(PRE,0,Math.tanh(v/1.1)*.82,24,dt), b=tira_(PRE,2,Math.tanh(v/1.1)*.50,14,dt); if(Math.abs(t)+Math.abs(b)<.004) return; const y_=a=>qc.setFromAxisAngle(SU,a); ruota(o,IX.spine_01,y_(b*.4)); ruota(o,IX.spine_03,y_(b*.6)); ruota(o,IX.neck_01,y_((t-b)*.6)); ruota(o,IX.head,y_((t-b)*.4)); }
  let sv=null, svN=0, aspetta=false; const TSV=.42, FRE=.17; function svolta(e,peso,dt){ svN-=dt; if(sv?.via&&(!sv.fr||sv.fine!==undefined)){ sv=null; svN=.03; } else if(sv?.via&&AP.appena){ sv.l=AP.appena; sv.via=false; } if(sv){ sv.t+=dt; sv.e=e; if(sv.fr&&sv.fine===undefined&&Math.abs(e)<1.5) sv.fine=sv.t+.16; if(sv.t>(sv.fr?sv.fine??.9:TSV)){ sv=null; svN=.16; } return; }
    const pronta=!(peso<.35||svN>0||Math.abs(e)<.7||quatto||carica||sale_>.1||atter?.T&&atter.t<atter.T); aspetta=pronta&&Math.abs(e)>1.15&&antT<.30&&!(AP.appena&&antT>=.045); AP.prep=lim(AP.prep+(aspetta?dt/.09:-dt/.12),0,1); if(aspetta) return;
    if(peso<.35||svN>0||antT<.045||!AP.appena&&antT<.30||!AP.giu||Math.abs(e)<.7||quatto||carica||sale_>.1||atter?.T&&atter.t<atter.T) return; const k=peso*lim((Math.abs(e)-.35)/1.1,.3,1), fr=Math.abs(e)>1.9, q=e>0?1:-1; sv={t:0,s:q,k,e,fr,l:AP.appena||(AP.l.tocca?'l':'r')}; giuV=Math.max(giuV,(fr?2.5:1.9)*k); }
  const svPeso=()=>!sv?0:liscio(lim(sv.t/.09,0,1))*(1-liscio(lim((sv.t-(sv.fr?(sv.fine??9)-.12:TSV-.13))/.12,0,1)));
  let girV=0; function salto(v,f,da){ atter=null; girV=0; const b=forzaBalzo(v); vel.copy(f).multiplyScalar(v*(1+.15*b)).setY(6.4+.3*b); caduta0=pos.y; secco=true; guida(f); vai('aria',da?.05:.1); secco=true; scegliStacco(v); if(da){ stacco.corsa=!!da.corsa; stacco.daFermo=!da.corsa; if(da.corsa){ stacco.ribalta=da.ribalta; stacco.lato=avanti=da.ribalta?1:-1; } } }
  // ---- fieno ai piedi dei belvederi
  const fieno=[]; const mFieno=riceve(new THREE.MeshStandardMaterial({color:new THREE.Color(.42,.30,.115),roughness:.95,vertexColors:true,side:THREE.DoubleSide,forceSinglePass:true})), mFili=mFieno.clone(); mFili.userData={}; mFili.transparent=true; mFili.depthWrite=false; riceve(mFili);
  { for(const M of [mFieno,mFili]){ const v=M.onBeforeCompile; M.onBeforeCompile=(q,r)=>{ v?.call(M,q,r); q.fragmentShader=q.fragmentShader.replace('#include <normal_fragment_begin>','#include <normal_fragment_begin>\nnormal=normalize(vNormal);'); }; } }
  function mucchio(x,y,z){ const Pz=[],Co=[],I=[]; let s=Math.floor(Math.abs(x*131+z*71))+7; const R=()=>(s=s*48271%2147483647)/2147483647, ra=(a)=>1.75*(1+.10*Math.sin(a*3+x)+.06*Math.sin(a*7+z)), al=(r,a)=>1.25*Math.pow(Math.max(0,1-r*r),.62)*(1+.10*Math.sin(a*4+r*5)); const n=30,m=9; for(let j=0;j<=m;j++) for(let i=0;i<n;i++){ const a=i/n*PI2, r=j/m, q=ra(a)*r; Pz.push(Math.sin(a)*q,al(r,a)-.03,Math.cos(a)*q); const c=.6+.3*R(); Co.push(c,c,c); } for(let j=0;j<m;j++) for(let i=0;i<n;i++){ const a=j*n+i,b=j*n+(i+1)%n; I.push(a,a+n,b+n,a,b+n,b); }
    for(let i=0;i<7500;i++){ const a=R()*PI2, r=Math.sqrt(R())*1.04, q=ra(a)*r, b=Pz.length/3, d=R()*PI2, L=.10+.22*R(), w=.005+.005*R(), e=(R()-.25)*.55; const px=Math.sin(a)*q,py=Math.max(.01,al(Math.min(1,r),a)+.01*R()),pz=Math.cos(a)*q; const dx=Math.cos(d)*L,dz=Math.sin(d)*L, dy=e*L; Pz.push(px-dz/L*w,py,pz+dx/L*w,px+dz/L*w,py,pz-dx/L*w,px+dx,Math.max(.01,py+dy-L*r*.35),pz+dz); const c=.8+.8*R(); for(let k=0;k<3;k++) Co.push(c,c*(.93+.1*R()),c*.95); I.push(b,b+1,b+2); }
    const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(Pz,3)); g.setAttribute('color',new THREE.Float32BufferAttribute(Co,3)); g.setIndex(I); g.computeVertexNormals(); { const N=g.attributes.normal, p0=(m+1)*n; for(let i=p0;i<N.count;i++){ const x=Pz[i*3]/1.75,z=Pz[i*3+2]/1.75,l=Math.hypot(x,.8,z); N.setXYZ(i,x/l,.8/l,z/l); } } const n0=m*n*6; g.addGroup(0,n0,0); g.addGroup(n0,I.length-n0,1); const o=new THREE.Mesh(g,[mFieno,mFili]); o.position.set(x,y,z); o.receiveShadow=true; o.castShadow=true; o.name='gente'; S.add(o); fieno.push({p:V(x,y,z),o}); }
  function pagliai(){ if(fieno.length) return; if(P.j.fieno){ for(const q of P.j.fieno) mucchio(...q); return; } for(const [,x,z,y] of BELVEDERI){ let b=null,bd=1e9; for(let r=4;r<24;r+=1) for(let i=0;i<28;i++){ const a=i/28*PI2, u=x+Math.sin(a)*r,w=z+Math.cos(a)*r; if(P.largo(u,w)<1.75) continue; const q=P.quota(u,w); if(q===null||q>y-6||r>=bd) continue; const h=raggio(V(u,y+4,w),GIU,120,true); if(!h||h.point.y>q+.7) continue; bd=r; b=[u,q,w]; } if(b) mucchio(...b); } }
  const fieno_y=()=>{ let y=pos.y; for(const q of fieno) if(Math.hypot(q.p.x-pos.x,q.p.z-pos.z)<1.9) y=Math.max(y,q.p.y+.35); return y; };
  const acquaA=(x,z)=>{ const h=raggio(V(x,30,z),GIU,60,true); return !h||h.point.y<-.9; };
  // dove porterebbe un tuffo da qui: covone o acqua davanti, abbastanza sotto, con la via libera
  function volo(p,b){ const vy=4.6, h=p.y-b.y, T=(vy+Math.sqrt(vy*vy+2*G*.8*h))/(G*.8), q=t=>V(p.x+(b.x-p.x)*t/T,p.y+.9+vy*t-.5*G*.8*t*t,p.z+(b.z-p.z)*t/T); for(let i=0;i<9;i++){ const u=q(T*i/10), w=q(T*(i+1)/10), d=w.clone().sub(u), l=d.length(); if(raggio(u,d.normalize(),l,true)) return null; } return {T,vy}; }
  function meta(){ const f=V(Math.sin(yaw),0,Math.cos(yaw)); if([1.5,2.3,3.0].every(l=>{ const g=terra(V().copy(pos).addScaledVector(f,l),.6,60); return g&&g.point.y>pos.y-5; })) return null;      /* il ciglio puo' essere a tre passi */ let b=null,bd=12; for(const q of fieno){ const d=Math.hypot(q.p.x-pos.x,q.p.z-pos.z); if(q.p.y<pos.y-5&&d<bd&&d<4+(pos.y-q.p.y)*.55){ const v=V(q.p.x-pos.x,0,q.p.z-pos.z).normalize(); if(v.dot(f)>.15){ bd=d; b=V(q.p.x,q.p.y+.75,q.p.z); } } } let ac=false; if(!b){ const x=pos.x+f.x*4.5,z=pos.z+f.z*4.5; if(pos.y>3&&acquaA(x,z)&&acquaA(pos.x+f.x*3,pos.z+f.z*3)){ b=V(x,-.4,z); ac=true; } } if(!b) return null;
    const v=volo(pos,b); return v&&{da:pos.clone(),a:b,T:v.T,vy:v.vy,ac}; }
  // il bordo piu' vicino da cui ci si tuffa in un covone, camminando in piano: {da, a, yaw}
  function trampolino(){ if(st!=='terra') return null; pagliai(); const p0=pos.clone(), y0=yaw; let m=null; for(let r=.5;r<=15&&!m;r+=.75) for(let i=0;i<24;i++){ const a=i/24*PI2, x=p0.x+Math.sin(a)*r, z=p0.z+Math.cos(a)*r, g=raggio(V(x,p0.y+2.2,z),GIU,6); if(!g||g.n.y<.55||g.point.y>p0.y+1.7) continue; pos.copy(g.point); for(const q of fieno){ const d=Math.hypot(q.p.x-x,q.p.z-z); if(d>14||q.p.y>pos.y-5) continue; yaw=Math.atan2(q.p.x-x,q.p.z-z); const v=meta(); if(v&&!v.ac){ const l=r+d*.25; if(!m||l<m.l) m={l,da:pos.clone(),a:v.a.clone(),yaw}; } } } pos.copy(p0); yaw=y0; return m; }
  // la fune di discesa a portata di salto; v dice quanto si guarda dalla parte in cui scende
  function fune(){ if(!CO||casa) return null; let b=null; for(const q of CO.vicine(pos,3)){ if(q.t!=='discesa') continue; const [,s0]=CO.vicino(q,V(pos.x,pos.y+2.6,pos.z)), s=Math.max(s0,.5); if(s>q.len*.6) continue; const g=CO.punto(q,s), h=g.y-pos.y; if(h<1.2||h>3.7||Math.hypot(g.x-pos.x,g.z-pos.z)>1.2) continue; const t=CO.tang(q,s), k=(t.y>0?-1:1)/(Math.hypot(t.x,t.z)||1), v=(t.x*Math.sin(yaw)+t.z*Math.cos(yaw))*k; if(!b||v>b.v) b={q,s,v}; } return b; }
  // Spazio in cima a una torre: decide lo sguardo, e l'invito a schermo dice quale delle due
  let coccola=null, carico_=1, aBordo=null, invM=null; function scelta(){ const c=fune(); if(c&&c.v>.55) return {c}; const m=meta(); return m?{m}:c&&c.v>-.2?{c}:null; }
  function tuffo(){ const w=scelta(); if(w?.c) return appeso(w.c.q,w.c.s); let m=w?.m; if(citta&&!m&&invM&&!$('#gtuffo').hidden&&invM.da.distanceTo(pos)<.8){ const v=volo(pos,invM.a); if(v) m={da:pos.clone(),a:invM.a,T:v.T,vy:v.vy,ac:invM.ac}; } if(!m) return false; tuf=m; prua.set(m.a.x-pos.x,0,m.a.z-pos.z).normalize(); vai('tuffo',.2); return true; }
  // ---------------------------------------------------------------- un passo
  const VOLTOp=V();
  // dopo una caduta rovinosa si riparte da un passo e mezzo o due prima del ciglio, non dal ciglio: con il tasto ancora premuto si ricadrebbe subito
  const ultimo=V(); function segna(){ const d=pos.distanceToSquared(ultimo); if(d<2.6) return; sicuro.copy(d>36?pos:ultimo); ultimo.copy(pos); }
  function passo(dt){ dt=Math.min(dt,.05);
    if(!(dt>0)) return;      // il mondo e' fermo (si aspetta un pezzo di citta', pausa, foto): le velocita' sono differenze divise per dt, e zero diviso zero avvelenava posizione e suoni finche' il gioco non si piantava
    if(aBordo){ if(st==='terra'||st==='atterra'||st==='rotola') barche.porta(aBordo,pos); else aBordo=null; }
    if(!Number.isFinite(pos.x+pos.y+pos.z+vel.x+vel.y+vel.z+velo+yaw)){ console.warn('stato non valido, si torna all\'ultimo posto sicuro:',st); pos.copy(sicuro); vel.set(0,0,0); velo=0; if(!Number.isFinite(yaw)) yaw=0; if(gr){ gr.q.v.fill(0); gr=null; } caduta0=pos.y; vai('terra',.1); }
    if(regia){ TO.aggiorna(dt); CO?.aggiorna(dt,pos,null); recita(dt); belvedere(dt); return; }      // in cima a una torre: vedetta.js
    TO.aggiorna(dt); tS+=dt; tC+=dt; noPresa=Math.max(0,noPresa-dt); noCorda=Math.max(0,noCorda-dt); if(st!=='corda'&&st!=='filo'&&st!=='asta') gr=null; if(st!=='scala') SA.via(); SA.tempo(dt); SC?.aggiorna(dt,pos); if(st!=='aria') voltaA=null; else if(voltaA!==null){ const e=ang(voltaA-yaw); yaw+=e*(1-Math.exp(-dt*11)); if(Math.abs(e)<.03||mirato===null&&tS>.5) voltaA=null; } if(CO){ CO.aggiorna(dt,pos,gr?.car); } const vy=sguardo.yaw+devia; let iy=k('KeyW','ArrowUp')-k('KeyS','ArrowDown')-joy.y, ix=k('KeyD','ArrowRight')-k('KeyA','ArrowLeft')+joy.x; const cor=k('ShiftLeft','ShiftRight','PadCorri')||acc.corri?1:0; let m0=Math.min(1,Math.hypot(ix,iy)); const mu=V(-Math.sin(vy)*iy+Math.cos(vy)*ix,0,-Math.cos(vy)*iy-Math.sin(vy)*ix); if(m0>.01) mu.normalize();
    /* prima salita, dal passaggio dei comandi al primo piolo: l'ultimo passo e' guidato, qualunque tasto si prema. Era il solo punto da cui si finiva sul muro fuori dalla via */
    if(guidato&&(st==='scala'||st==='parete')) guidato=null; if(guidato){ const q=guidato, la=(pos.x-q.b.x)*q.f.z-(pos.z-q.b.z)*q.f.x; mu.set(q.f.x-q.f.z*lim(la*1.6,-.8,.8),0,q.f.z+q.f.x*lim(la*1.6,-.8,.8)).normalize(); m0=1; ix=0; iy=1; acc.salta=acc.giu=false; }
    if(coccola){ const c=coccola, a=c.a, x=a.x-pos.x, z=a.z-pos.z; c.t=(c.t||0)+dt; if(st!=='terra'||a.stato!=='viene'&&a.stato!=='coccole'||c.t>9||c.su===undefined&&c.t>.6&&m0>.3){ if(c.su===undefined) c.su=0; } if(c.su===undefined&&a.stato==='coccole'){ c.g=(c.g||0)+dt; if(c.g>3.1) c.su=0; } if(c.su!==undefined) c.su+=dt; c.k=liscio(lim((c.g||0)/.55,0,1))*(1-liscio(lim((c.su||0)/.45,0,1))); if(c.su>.45||c.su!==undefined&&!(c.k>.01)){ coccola=null; c.fine(); } else { m0=0; muto=Math.max(muto,.12); yaw+=ang(Math.atan2(x,z)-yaw)*Math.min(1,dt*6); } }
    if(muto>0){ muto-=dt; spazioP=giuP=true; } const sp=k('Space','PadA')||acc.salta, salta=sp&&!spazioP&&!guidato; spazioP=sp; acc.salta=false; const gi=k('KeyC','KeyX','ControlLeft','PadB')||acc.giu, giu=gi&&!giuP&&!guidato; giuP=gi; acc.giu=false; const f=V(Math.sin(yaw),0,Math.cos(yaw));
    { const d=dt*.5; for(let i=0;i<2;i++){ giuV+=(-giu_*230-giuV*24)*d; giu_+=giuV*d; } if(giu_<-.03){ giu_=-.03; giuV=0; } if(giu_>.42){ giu_=.42; giuV=0; } }
    if(st!=='parete'&&st!=='issa') casa=chiuso(pos);      /* al chiuso i mobili fermano anche se bassi e non ci si arrampica */
    if(st==='terra'){ if(giu&&!casa){ if(SA.daTerra(mu,m0,cor,false,true)) return; if(calata(m0>.05?Math.atan2(mu.x,mu.z):yaw,.95)) return; }
      if(giu&&!carica){ if(m0>.05){ const e=ang(Math.atan2(mu.x,mu.z)-yaw); yaw+=velo>3?lim(e,-.6,.6):e; } if(velo>3.2&&!casa){ /* in corsa ci si tuffa in avanti e si rotola via */ const d=V(Math.sin(yaw),0,Math.cos(yaw)); vel.copy(d).multiplyScalar(Math.max(velo*1.05,5)).setY(2.35); tufC=true; caduta0=pos.y; pos.y+=.02; vai('aria',.10); } else { velo=Math.max(velo,2.6); capT=0; vai('rotola',.12); } return; }
      if(salta&&!casa&&!corsa_blocca()&&tuffo()) return;      /* dove compare l'invito, Spazio tuffa: prima di arrampicarsi su un merlo o prendere una corda */
      if(SC&&!casa&&m0>.05&&SA.daTerra(mu,m0,cor,salta)) return;
      if(CO&&!casa&&m0>.05&&daTerra(mu,m0,cor,salta)) return;
      const scalini=!casa&&velo>.3&&!quatto?gradinata(V(Math.sin(yaw),0,Math.cos(yaw)))||0:0; sale_+=(scalini-sale_)*Math.min(1,dt*(scalini>sale_?14:6)); if(sale_<.01) sale_=0;
      const g0=terra(pos,.95,3), ripido=g0&&g0.n.y<.62; const vm=quatto?1.35:cor?VC():m0>.6?3.4:1.4; const spinta=intensita(cor);
      const passo=m0<=.55?1.4*m0/.55:1.4+2*(m0-.55)/.45;
      let want=m0<=.05?0:!joyAttivo()?vm:quatto?1.35*m0:passo+(VC()*m0-passo)*spinta;
      // di corsa ci si porta dietro il peso: si curva ad arco, tanto piu' largo quanto piu' si va forte; per tornare indietro prima si frena, poi ci si gira. Al passo si resta pronti
      const e_=m0>.05?ang(Math.atan2(mu.x,mu.z)-yaw):0, peso=liscio(lim((velo-2.6)/1.8,0,1)), frena=peso>0&&Math.abs(e_)>1.9; eMu=e_; antT=Math.abs(e_)>.3?antT+dt:0; const segue=antT>0?.12+.88*liscio(lim((antT-.03)/.10,0,1)):1; svolta(e_,peso,dt); const leva=aspetta?.06:sv&&!sv.via?1:AP.giu?1/Math.max(AP.duty,.42):.10; /* in volo non si gira: la curva si fa tutta sull'appoggio */ if(frena) want=Math.min(want,1.4);
      if(!cor||velo<.6) pronto=true; if(pronto&&cor&&m0>.5&&!quatto&&!casa){ pronto=false; scT=.65; } if(scT>0){ scT=cor&&m0>.5?scT-dt:0; sl+=dt*1.35; }
      { const p=velo<.3&&want<.3?0:lim((want-velo)/5,-.55,1)*(cor||velo>3.6?1:.25); piega+=(p-piega)*Math.min(1,dt*(Math.abs(p)>Math.abs(piega)?16:7)); }
      if(sale_>.25) want/=1+.95*(sale_-.25);      /* su per una scala ripida non si tiene il passo del piano */
      if(frena) velo=Math.max(1.4,velo-14*dt); else velo+=(want*(1-.35*peso*lim((Math.abs(e_)-.5)/1.4,0,1))-velo)*Math.min(1,dt*(want>velo?(scT>0?7.5:6):9)); if(m0>.05){ const e=e_, wm=frena?1:25/Math.max(velo,2.6)*(sv&&!sv.fr?.45+1.55*liscio(lim((sv.t-.02)/.07,0,1)):1)*segue; if(sv&&!sv.fr){ /* due tempi: sul piede piantato si frena, poi si spinge e si riprende */ if(sv.t<FRE) velo-=velo*sv.k*4.6*Math.sin(Math.PI*sv.t/FRE)*dt; else { if(!sv.sp){ sv.sp=true; giuV=Math.min(giuV,-1.5*sv.k); } velo+=(want-velo)*Math.min(1,dt*5.5*sv.k); } } girV+=(lim(e*(sv?11:8),-wm,wm)-girV)*Math.min(1,dt*(sv?26:13)); if(salta&&peso>0) yaw+=lim(e,-.6,.6); /* il salto parte dove si punta */ else { const pr=e*Math.min(1,dt*(cor?8:11))*segue, cu=lim(girV*dt,-Math.abs(e),Math.abs(e)); yaw+=lim((pr+(cu-pr)*peso)*(1+(leva-1)*peso),-Math.abs(e),Math.abs(e)); } if(Math.abs(e)>2&&!frena) velo*=1-dt*6; sl-=Math.max(0,Math.abs(e)-.45)*dt*1.7; }
      if(cor&&m0>.5&&!quatto&&!casa){ if(velo>4.4) sl+=dt*.34; } else sl-=dt*(m0>.5&&!quatto?.7:1.8); sl=lim(sl,0,1);
      const dir=V(Math.sin(yaw),0,Math.cos(yaw)); const passi=Math.max(1,Math.ceil(velo*dt/.12)); let ferma=false; for(let i=0;i<passi;i++){ pos.addScaledVector(dir,velo*dt/passi); if(urta(pos,(casa?.17:.44)+RAG,quatto?1.0:1.62-RAG,true)&&toccato&&toccato.dot(dir)<-.55) ferma=true; }
      for(const q of gente.G){ if(!q.vis||q.dist>12||q.rea?.giu||q.rea?.nome==='barcolla'&&q.rea.t>.12) continue; const x=pos.x-q.x,z=pos.z-q.z,d=Math.hypot(x,z); if(d<.46&&d>.01&&Math.abs(q.y-pos.y)<1.2){ pos.x+=x/d*(.46-d)*.7; pos.z+=z/d*(.46-d)*.7; q.x-=x/d*(.46-d)*.3; q.z-=z/d*(.46-d)*.3; if(velo>2.1){ const fr=-(x*dir.x+z*dir.z)/d; if(fr>.15&&gente.urta(q,dir.x,dir.z,velo*(.45+.55*fr),pos.x,pos.z)){ const s=x*dir.z-z*dir.x>0?-1:1, k=lim(velo*fr/6,.15,1); spal={t:0,s,k,f:fr}; velo*=1-.42*fr*k; sl=Math.max(0,sl-.12-.5*fr*fr*k); giuV=Math.max(giuV,2.2*k); O_.urti++; O_.forza=k; } } else velo*=1-dt*2; } }
      // in corsa si va su da soli
      // Anticipo solo per una barriera scavalcabile, lasciando invariata
      // la distanza di aggancio di pareti e cornicioni.
      if(!casa&&!scalini&&cor&&velo>3.2&&m0>.05&&mu.dot(dir)>.6){
        const ost=muro(pos,.62,dir,.94);
        if(ost&&ost.d>.62&&-ost.n.dot(dir)>.88){
          const ft=V(-ost.n.x,0,-ost.n.z).normalize(), b=bordo(pos,ft,1.32);
          if(b&&scavalca(b,ft)) return;
        }
      }
      const fr=!casa&&!(scalini&&!salta)&&(muro(pos,1.05,dir,.62)||muro(pos,.62,dir,.62)); if(fr&&(salta||(cor&&m0>.05&&mu.dot(dir)>.6))&&-fr.n.dot(dir)>.7){      /* il muro dev'essere davanti (entro 45 gradi): piu' di sbieco ci si girava di scatto */ const ft=V(-fr.n.x,0,-fr.n.z).normalize(), b=bordo(pos,ft,2.55); if(b){ if(cor&&m0>.05&&scavalca(b,ft)) return; if(issa(b,ft)) return; } const alta=muro(pos,1.5,ft,.9); if(alta&&(salta||tS>.15)&&!noPresa&&attacca(alta)) return; }
      if(carica){ carica.t+=dt; if(!carica.corsa) velo*=1-dt*4; if(carica.t>=carica.T){ salto(carica.v,dir,carica); carica=null; return; } } else if(salta){ if(tuffo()) return; quatto=false; const v=Math.max(velo,m0>.05?2.6:0)*1.06; carica=velo>2?{t:0,T:.115,v,corsa:true,ribalta:!appoggiaSx()}:{t:0,T:.21,v}; }      /* da fermi prima si caricano le gambe */
      const g=appoggio(pos,casa?.5:.95,3); if((!g||pos.y-g.point.y>.55)&&(quatto||gi)&&!casa){ pos.addScaledVector(dir,-.22); if(calata(yaw,.8)) return; pos.addScaledVector(dir,.22); } if(!g||pos.y-g.point.y>.55){ if(carica){ salto(carica.v,dir,carica); carica=null; return; } vel.copy(dir).multiplyScalar(velo).setY(0); caduta0=pos.y; vai('aria',.22); return; } if(g.point.y<-1.05){ vai('acqua',.3); return; } aBordo=g.object?.userData.mobile?g.object:null; if(g.n.y>.8) sN.copy(g.n); else sN.copy(SU); const dy=g.point.y-pos.y; pos.y+=dy*Math.min(1,dt*(dy>0?16:20)); if(g.n.y<.55){ pos.x+=g.n.x*dt*3.5; pos.z+=g.n.z*dt*3.5; } if(g.n.y>.8&&!ferma) segna(); if(ferma){ velo=Math.min(velo,cor?2.2:1.2); sl=Math.max(0,sl-dt*5); } }
    else if(st==='aria'){ vel.y-=peso_(vel.y)*dt; if(tufC&&caduta0-pos.y>1.6) tufC=false; if(mirato&&(mirato.t-=dt)<-.12) mirato=null; if(m0>.05&&!mirato){ const s=Math.hypot(vel.x,vel.z), a=mu.clone().multiplyScalar(Math.max(s,2.4)); vel.x+=(a.x-vel.x)*Math.min(1,dt*2.2); vel.z+=(a.z-vel.z)*Math.min(1,dt*2.2); yaw+=ang(Math.atan2(mu.x,mu.z)-yaw)*Math.min(1,dt*4); } const n=Math.max(1,Math.ceil(vel.length()*dt/.15)); for(let i=0;i<n;i++){ pos.addScaledVector(vel,dt/n); if(urta(pos,RAG,1.62-RAG,false)&&toccato){ const d=vel.dot(toccato); if(d<0) vel.addScaledVector(toccato,-d*(toccato.y>.7?0:1)); } }
      if(SC&&!casa&&!mirato&&SA.dallAria(mu,m0)) return;
      if(CO&&!noCorda&&!casa&&dallAria(mu,m0)) return;
      if(m0>.05&&!noPresa&&!casa&&vel.y<4.6&&!mirato){ const dir=mu, w=muro(pos,1.25,dir,.75)||muro(pos,1.75,dir,.75); if(w&&-w.n.dot(dir)>.7){ const ft=V(-w.n.x,0,-w.n.z).normalize(), b=vel.y<2.5&&bordo(pos,ft,2.2,.3); if(b){ if(issa(b,ft)) return; } const r=muro(pos,1.3,ft,.9); if(r&&vel.y>-15&&attacca(r)) return; } }
      if(pos.distanceToSquared(blp)>.0025*dt*30){ blp.copy(pos); blt=0; } else if((blt+=dt)>.3){ blt=0; if(blq.distanceTo(pos)>.6){ blq.copy(pos); bln=0; } bln++; const u=bln<3&&appoggio(pos,1.3,1.2); /* due volte nello stesso punto: quell'appoggio non regge, si va via */ if(u&&u.point.y>pos.y-.6) pos.y=u.point.y+.02; else { pos.x+=(sicuro.x-pos.x)*.25; pos.z+=(sicuro.z-pos.z)*.25; pos.y+=.6; } vel.set(0,0,0); caduta0=pos.y; }
      if(vel.y<-4&&imp<.42){ if(rot===null){ const t=imp, p=V(pos.x+vel.x*t,pos.y+quota_(vel.y,t),pos.z+vel.z*t); if(caduta0-p.y>2.5) rot=versoCapriola(p,m0>.05?Math.atan2(mu.x,mu.z):null); } if(rot!==null) yaw+=ang(rot-yaw)*Math.min(1,dt*9); } else rot=null;
      const g=appoggio(pos,.8,1.5); if(pos.y<-.75&&(!g||g.point.y<-1.1)){ tonfa(-vel.y,vel.x,vel.z); vel.multiplyScalar(.2); vai('acqua',.25); return; } if(vel.y<=0&&g&&g.point.y>=pos.y-.03){ pos.y=g.point.y; const h=caduta0-pos.y; velo=Math.hypot(vel.x,vel.z); if(fieno.some(q=>Math.hypot(q.p.x-pos.x,q.p.z-pos.z)<1.8)&&h>3){ vai('fieno',.1); return; } if(h>17){ buio=1; vai('caduto',.1); return; } const vi=Math.max(0,-vel.y); if(tufC&&h<2.5){ tufC=false; capT=.08; giuV=5; vai('rotola',.10); return; } tufC=false; if(h>2.5&&rot===null) rot=versoCapriola(pos,m0>.05?Math.atan2(mu.x,mu.z):null); if(h>2.5&&rot!==null){ yaw=rot; velo=lim(Math.max(velo,1.9+h*.12),2.3,VC()); giuV=9; capT=0; if(cor&&m0>.05) sl=Math.min(1,sl+.08); else sl*=.5; vai('rotola',.13); } else if(h>1.5&&!(velo>2&&m0>.05)){ sl=0; atter={t:0,k:lim((h-.6)/2.4,.35,1)}; vai('atterra',.09); } else { giuV=Math.max(giuV,velo>1.5?Math.max(0,vi-4.4)*.6:vi*.5); if(velo>1.5){ atter={t:0,ribalta:stacco?.ribalta,T:lim(.62-velo*.04,.32,.5)}; if(stacco?.corsa) fase=atter.ribalta?0:.5; velo*=Math.max(lim(1.02-vi*.026,.72,.92),cor?.82+.09*sl:0); } else if(h>.25) atter={t:0,fermo:lim(.35+h*.3,.4,.85),T:.62}; vai('terra',.05); } } if(pos.y<-40){ pos.copy(sicuro); vel.set(0,0,0); } caduta0=Math.max(caduta0,pos.y); }
    else if(st==='rotola'){ if(m0>.05) yaw+=ang(Math.atan2(mu.x,mu.z)-yaw)*Math.min(1,dt*3); const d=V(Math.sin(yaw),0,Math.cos(yaw)); velo+=(((m0>.05?(cor?4.6+2.3*sl:2.6):1.2))-velo)*Math.min(1,dt*1.6); avanza(d,velo,dt); if(st==='rotola'&&tS+capT>MOV.rotola.d/VR*(m0>.05?.80:.93)){ velo=m0>.05?velo:0; vai('terra',.24); } }
    else if(st==='atterra'){ if(velo>.05){ const v=V(vel.x,0,vel.z); velo*=Math.exp(-dt*7); if(v.lengthSq()>.01) avanza(v.normalize(),velo,dt); if(st!=='atterra') return; } if(tS>.34+.42*(atter?.k??1)||(m0>.05&&tS>.20+.22*(atter?.k??1))){ velo=0; atter=null; vai('terra',.32); } }
    else if(st==='scavalca'){
      const q=Math.min(1,tS/sc.T), u=avanzaScavalca(q), a=sc.da;
      const m=lim(sc.m,.25,.75), picco=Math.max(sc.su-.34,sc.y1-a.y);
      const h=u<m?picco*liscio(u/m):picco+(sc.y1-a.y-picco)*liscio((u-m)/(1-m));
      pos.set(a.x+sc.f.x*sc.D*u,a.y+h,a.z+sc.f.z*sc.D*u); velo=sc.v; if(q>=1){ sl=Math.min(1,sl+.06); if(sc.giu){ vel.copy(sc.f).multiplyScalar(sc.v).setY(-1); caduta0=pos.y; vai('aria',.18); } else { giuV=Math.max(giuV,1.6); vai('terra',.16); } } }
    else if(st==='caduto'){ sl=0; if(tS>.55){ pos.copy(sicuro); ultimo.copy(sicuro); velo=0; vai('terra',.01); } }
    else if(st==='issa'){ const a=arr; if(cor&&!a.svelto&&!a.giu){ a.svelto=1; a.T*=.84-.17*sl; } sl=Math.max(0,sl-dt*.12); const u=Math.min(1,tS/a.T), q=a.q=lim(a.giu?1-(1-a.q0)*u:a.q0+(1-a.q0)*u,0,1), s_=curva(a.Ks,q), h=curva(a.Kh,q); a.bac.copy(a.lab).addScaledVector(a.f,s_).addScaledVector(a.de,a.lat*(1-tratto_(q,a.q0,.9))).setY(a.lab.y+h); pos.set(a.bac.x,a.bac.y-.93,a.bac.z); { const x=pos.x,z=pos.z; urta(pos,1.08,1.36,true,.17); a.bac.x+=pos.x-x; a.bac.z+=pos.z-z; } if(a.giu){ const w=1-tratto_(u,0,.34); pos.addScaledVector(a.resto,w); a.bac.addScaledVector(a.resto,w); } yaw+=ang(Math.atan2(prua.x,prua.z)-yaw)*Math.min(1,dt*14); velo=0; if(a.giu){ if(u>=1) appendi(a.h); } else if(q>=1||(q>.93&&m0>.05)){ const g=appoggio(pos,.6,1.2); if(g) pos.y=g.point.y; velo=cor&&m0?3.4+2.8*sl:m0?1.5:0; giu_=q<1?.05:.0; giuV=0; vai('terra',.24); } }
    else if(st==='parete'){ sl=Math.max(0,sl-dt*.3); parete(dt,ix,iy,cor,salta,giu,mu,m0); }
    else if(st==='corda') passoCorda(dt,ix,iy,cor,salta,giu,mu,m0);
    else if(st==='filo') passoFilo(dt,cor,salta,giu,mu,m0);
    else if(st==='scala') SA.passo(dt,ix,iy,cor,salta,giu,mu,m0);
    else if(st==='asta') passoAsta(dt,ix,iy,cor,salta,giu,mu,m0);
    else if(st==='acqua'){ sl=0; if(velo>.7&&(braT-=dt)<0){ braT=.95; TO.cade(pos.x+Math.sin(yaw)*.5,pos.z+Math.cos(yaw)*.5,.045+.02*velo); } const v=(1.55+1.15*intensita(cor))*m0; velo+=((m0>.05?v:0)-velo)*Math.min(1,dt*2.5); if(m0>.05) yaw+=ang(Math.atan2(mu.x,mu.z)-yaw)*Math.min(1,dt*4); const d=V(Math.sin(yaw),0,Math.cos(yaw)); pos.addScaledVector(d,velo*dt); urta(pos,.75,1.5,true); /* disteso il corpo galleggia piu' alto: dorso e nuca fuori */ pos.y+=((-1.32+.235*pesoNuoto(velo)+.04*Math.sin(tC*1.3))-pos.y)*Math.min(1,dt*4); const g=terra(pos,1.6,3); if(g&&g.point.y>-1.0&&g.n.y>.4){ if(g.point.y<.3){ vai('terra',.3); } } const w=muro(pos,1.45,d,.7); if(w&&(salta||m0>.05&&mu.dot(d)>.5)){ const ft=V(-w.n.x,0,-w.n.z).normalize(), b=bordo(pos,ft,2.9,.7); if(b) issa(b,ft); else if(!noPresa&&(salta||(spinge+=dt)>.35&&pos.distanceTo(liscioA)>1.2)){ spinge=0; attacca(w); } } else spinge=0; }      /* banchina troppo alta per issarsi: insistendo ci si aggrappa, come a terra correndo contro un muro */
    else if(st==='tuffo'){ const t=Math.min(tS,tuf.T), q=t/tuf.T; pos.lerpVectors(tuf.da,tuf.a,q); pos.y=tuf.da.y+tuf.vy*t-.5*G*.8*t*t; yaw+=ang(Math.atan2(prua.x,prua.z)-yaw)*Math.min(1,dt*10); if(q>=1){ velo=0; caduta0=pos.y; if(tuf.ac){ tonfa(Math.abs(tuf.vy-G*.8*tuf.T),(tuf.a.x-tuf.da.x)/tuf.T,(tuf.a.z-tuf.da.z)/tuf.T); pos.y=-2.2; vai('acqua',.2); } else vai('fieno',.1); } }
    else if(st==='fieno'){ if(tS>1.0&&(m0>.05||salta)){ const d=m0>.05?mu:f; const o=V(pos.x+d.x*2.3,pos.y+1.2,pos.z+d.z*2.3), g=terra(o,.2,5); if(g){ prua.copy(d); velo=1.2; yaw=Math.atan2(d.x,d.z); pos.y=Math.max(pos.y,fieno_y()); vel.copy(d).multiplyScalar(3.1).setY(3.6); caduta0=pos.y; vai('aria',.25); } } else if(tS<.4) pos.y-=dt*.6; }
    if(sf>0) sf=Math.max(0,sf-dt); anima(dt,m0); camera(dt); if(citta) belvedere(dt); }
  const intensita=cor=>k('ShiftLeft','ShiftRight')||acc.corri?1:joy.spinta??(cor?1:0);
  const joyAttivo=()=>Math.abs(joy.x)+Math.abs(joy.y)>.02; function avanza(d,v,dt){ const n=Math.ceil(v*dt/.12); for(let i=0;i<n;i++){ pos.addScaledVector(d,v*dt/n); urta(pos,.44+RAG,1.2,true); } const g=terra(pos,.95,2); if(g&&pos.y-g.point.y<.8) pos.y+=(g.point.y-pos.y)*Math.min(1,dt*18); else { vel.copy(d).multiplyScalar(v).setY(0); caduta0=pos.y; vai('aria',.2); } }
  // ---- arrampicata: si resta a un palmo dal muro, seguendone spigoli e rientranze
  // una mossa alla volta: si sceglie la presa nella direzione voluta, parte una mano, segue il corpo, poi l'altra mano e i piedi
  const blp=V(), blq=V(); let blt=0; const PR=percorso?.prese??(!citta?{mostra(){},aggiorna(){},attorno:()=>[],cornici:()=>[]}:creaPrese({S,solidi,raggio,mats,uni,chiesa:(x,y,z)=>gente.chiesa(x,y,z)})), APP={}; let presa=null, mossa=null, turno=0, attesa=0; const ALTO=1.66, STACCO=.40;
  const corpo=h=>{ const k=h.st??STACCO; return V(h.p.x+h.n.x*k,h.p.y-ALTO,h.p.z+h.n.z*k); };
  // attorno al busto non deve esserci pietra: se sotto l'appiglio sporge una cornice ci si tiene un poco piu' in fuori
  function libera(h){ if(h.ok!==undefined&&!h.vero&&!h.libera) return h.ok; const f=h.n.clone().negate(); let ok=false; for(const k of [STACCO,.47,.55,.62]){ h.st=k; const c=corpo(h); let l=true; for(const y of [.80,1.12,1.45]) if(raggio(V(c.x+h.n.x*.3,c.y+y,c.z+h.n.z*.3),f,.3+.18)){ l=false; break; } if(l){ ok=true; break; } } if(ok){ const c=corpo(h), o=V(c.x,c.y+1.25,c.z), q=V(c.x,c.y+.85,c.z); if(raggio(o,GIU,.75)) ok=false; else for(const d of [V(h.n.z,0,-h.n.x),V(-h.n.z,0,h.n.x)]) if(raggio(o,d,.24)||raggio(q,d,.20)){ ok=false; break; } } h.ok=ok; return ok; }
  // la strada del corpo fra due appigli: diritta, o in fuori quanto basta per scavalcare cornici e spigoli
  function via(h){ const a=pos.clone(), b=corpo(h), m=wn.clone().add(h.n); if(m.lengthSq()<.05) return null; m.setY(0).normalize(); for(const ar of [.035,.30,.60]){ let ok=true; for(const y of [.85,1.40]){ let p=V(a.x,a.y+y,a.z); for(let i=1;i<=4&&ok;i++){ const q=a.clone().lerp(b,i/4).addScaledVector(m,ar*Math.sin(Math.PI*i/4)); q.y+=y; const d=q.clone().sub(p), l=d.length(); if(l>.01&&raggio(p,d.normalize(),l+.14)) ok=false; p=q; } if(!ok) break; } if(ok) return ar; } return null; }
  function grezza(p,n){ const r=raggio(V(p.x+n.x*.6,p.y,p.z+n.z*.6),n.clone().negate(),1.15); if(!r||Math.abs(r.n.y)>.5) return null; const m=V(r.n.x,0,r.n.z).normalize(); return m.dot(n)<.2?null:{p:r.point.clone().addScaledVector(m,.02),n:m,libera:1}; }      // muro nudo: le dita nelle commessure, solo se non c'e' altro
  // ---- la prima salita (legato): la facciata ha zone senza uscita, il rosone e il sotto del protiro. Chi sale resta in una fascia larga poco piu' di un metro per parte attorno alla via che arriva al colmo; dentro va dove vuole. lato_ = metri a sinistra dell'asse della facciata
  const VIA_=3.5, FASCIA=1.1, lato_=p=>(p.x+14.5)*.742-(p.z+14.5)*.671, fuoriVia=p=>Math.abs(lato_(p)-VIA_), inFascia=(p,da)=>fuoriVia(p)<=FASCIA||fuoriVia(p)<fuoriVia(da)-.08; let uscita=null, cercata=-9;
  // rete di sicurezza: se da qui non si sale, si cercano a ventaglio gli appigli raggiungibili finche' uno sta piu' in alto e nella fascia; poi ci si va con mosse normali, una presa per volta
  function cercaUscita(){ const p0=pos.clone(), w0=wn.clone(), y0=presa.p.y, Q=[{h:presa,da:null}], fatti=[presa.p]; let meglio=null, giri=0; const vicino=p=>fatti.some(q=>q.distanceToSquared(p)<.01);
    while(Q.length&&giri++<46){ const n=Q.shift(); pos.copy(n.h===presa?p0:corpo(n.h)); wn.copy(n.h===presa?w0:n.h.n); const o=n.h.p.clone().addScaledVector(n.h.n,.3), L=[...PR.attorno(n.h.p,2.1),...PR.cornici(n.h.p,wn,1.8,1.6)].filter(h=>{ const D=h.p.distanceTo(n.h.p); return D>.3&&D<2.1&&h.n.dot(wn)>-.25&&inFascia(h.p,n.h.p)&&!vicino(h.p); }).sort((a,b)=>(fuoriVia(a.p)-a.p.y)-(fuoriVia(b.p)-b.p.y)).slice(0,14);
      for(const h of L){ if(vicino(h.p)) continue; const d=h.p.clone().addScaledVector(h.n,.3).sub(o), l=d.length(); if(raggio(o,d.normalize(),l)||!libera(h)||via(h)===null) continue; fatti.push(h.p); const m={h,da:n}; if(fuoriVia(h.p)<=FASCIA&&h.p.y>y0+1.0){ meglio=m; break; } Q.push(m); } if(meglio) break; }
    pos.copy(p0); wn.copy(w0); if(!meglio) return null; const V_=[]; for(let m=meglio;m.da;m=m.da) V_.unshift(m.h); return V_; }
  function scegli(ix,iy,portata,ideale,cono=.55){ const f=wn.clone().negate(), de=V(-f.z,0,f.x), L=[...PR.attorno(presa.p,portata),...PR.cornici(presa.p,wn,Math.min(portata,2.2),1.5)], m=Math.hypot(ix,iy), C=[]; for(const h of L){ const v=h.p.clone().sub(presa.p), du=v.dot(de), dn=v.dot(wn), lat=Math.abs(dn)>.3?Math.sign(du||ix)*Math.hypot(du,dn):du, d=Math.hypot(lat,v.y), D=v.length(); if(D<.3||D>portata||h.n.dot(wn)<-.25||legato&&!inFascia(h.p,presa.p)) continue; const c=(lat*ix+v.y*iy)/(d*m); if(c<cono) continue; C.push([c*1.5-Math.abs(D-ideale)*.75+(h.vero?.22:0)-(Math.abs(iy)>.7?Math.abs(lat)*.35:0),h]); }
    C.sort((a,b)=>b[0]-a[0]); const o=presa.p.clone().addScaledVector(presa.n,.3); let k=0; for(const [,h] of C){ if(++k>10) break; const t=h.p.clone().addScaledVector(h.n,.3), d=t.clone().sub(o), l=d.length(); if(raggio(o,d.normalize(),l)) continue; if(libera(h)&&via(h)!==null) return h; } return null; }
  function piedeSu(h,s){ const c=corpo(h), de=V(h.n.z,0,-h.n.x); const o=V(c.x,c.y,c.z).addScaledVector(de,s*.16), y=.36+(s*(turno?1:-1)>0?.13:-.05), f=h.n.clone().negate(); let b=null,bv=-9; for(const e of [0,.1,-.1,.2,-.2]){ const r=raggio(V(o.x,o.y+y+e,o.z),f,.95); if(!r) continue; const q=raggio(V(o.x,o.y+y+e+.07,o.z),f,1.1), sp=q?q.distance-r.distance:.2, v=(sp>.03?.5:0)-Math.abs(e)*2-r.distance*.6; if(v>bv){ bv=v; b=r.point.clone(); } } return b?{p:b.addScaledVector(h.n,.02),su:true}:{p:o.clone().addScaledVector(h.n,-.12).setY(o.y+.08),su:false}; }
  function muovi(h,presto){ const f=h.n.clone().negate(), de=V(-f.z,0,f.x), da=pos.clone(), v=presa?h.p.clone().sub(presa.p):V(0,.6,0), lat=v.dot(V(wn.z,0,-wn.x)), D=v.length(), lungo=!presto&&D>1.18; turno=1-turno; const capo=Math.abs(lat)>.22?(lat>0?'r':'l'):turno?'r':'l', lg=h.libera?.17:h.vero?.16:h.stretta; for(const l of ['l','r']){ const s=l==='l'?-1:1, m=APP['m'+l]; if(presa) m.a=m.b.clone(); m.b=h.p.clone().addScaledVector(de,s*lg); const p=APP['p'+l], q=piedeSu(h,s); if(presa) p.a=p.b.clone(); p.da=p.su; p.b=q.p; p.su=q.su; }
    mossa={da,a:corpo(h),na:wn.clone(),nb:h.n,t:0,T:(presto?.36:lungo?.70+.20*D:lim(.27+.27*D,.36,.6)*(1-.28*sl)),capo,lungo,presto,D,lat,v,ar:presto?.035:via(h)??.035}; presa=h; }
  let spinge=0, vano=0, vanoD=9;      /* dove non c'e' appiglio si riprova ogni decimo di secondo, non a ogni fotogramma */
  // aggrappati a uno scafo a pelo d'acqua, dove sopra non c'e' presa: S, salto o qualche istante di spinta a vuoto rimettono a nuotare. Prima non se ne usciva piu' (il suolo sotto non c'e' e C non viene in mente a nessuno)
  let bln=0, vuotoA=0; const liscioA=V(0,1e9,0); const inAcqua=()=>{ liscioA.copy(pos); noPresa=.8; vel.set(0,0,0); velo=0; mossa=null; vuotoA=0; caduta0=pos.y; pos.addScaledVector(wn,.12); vai('acqua',.25); };
  function parete(dt,ix,iy,cor,salta,giu,mu,m0){ const basso=pos.y<-.55; if(basso&&!mossa){ if(iy<-.3&&!salta||giu){ inAcqua(); return; } if(m0<.1) vuotoA=0; else if((vuotoA+=dt)>.7){ inAcqua(); return; } } else vuotoA=0;
    const f=wn.clone().negate(), de=V(-f.z,0,f.x), cr=V(Math.cos(sguardo.yaw+devia),0,-Math.sin(sguardo.yaw+devia)); if(cr.dot(de)<-.2) ix=-ix;
    if(iy<-.3&&!mossa&&SA.daMuro()) return; if(legato&&iy>.3&&Math.abs(ix)<.3){ /* tenendo solo «su» ci si riporta sulla via, nello stesso fotogramma: la presa si sceglie appena si preme, e con tocchi brevi un aiuto in ritardo non conta mai */ const e=lato_(pos)-VIA_; ix=Math.abs(e)>.12?Math.sign(e):0; m0=1; } if(!legato||iy<.3) uscita=null;
    /* e dal muro non ci si stacca: cosi' le posizioni possibili sono un insieme chiuso, che prove/appigli.mjs percorre tutto */ if(legato){ giu=0; if(iy<-.2||mu.dot(wn)>.55&&iy<.2) salta=false; if(mossa&&iy<-.2) mossa.salta=false; }
    if(giu){ noPresa=.35; vel.copy(wn).multiplyScalar(.8); caduta0=pos.y; mossa=null; vai('aria',.2); return; }
    if(mossa){ const m=mossa; m.t+=dt*(m.lungo?(cor?1.15:1):cor?1.42:1.08)/m.T; const q=Math.min(1,m.t), b=m.lungo?(x=>.45*x*(2-x)+.55*liscio(x))(lim((q-.31)/.33,0,1)):m.presto?liscio(q):liscio(lim((q-.12)/.76,0,1)); pos.lerpVectors(m.da,m.a,b).addScaledVector(wn,Math.max(m.lungo?.27:0,m.ar)*Math.sin(Math.PI*b)); urta(pos,.88,1.38,true,.19); if(m.lungo){ /* carica sulle gambe, volo, poi il peso arriva sulle braccia: si scende un poco sotto la presa e ci si tira su */ const c=liscio(lim(q/.24,0,1))*(1-liscio(lim((q-.27)/.09,0,1))), x=lim((q-.62)/.38,0,1); pos.y-=.24*c+.10*Math.sin(Math.PI*Math.pow(x,.62)); pos.addScaledVector(wn,.07*c); } wn.lerpVectors(m.na,m.nb,liscio(q)).setY(0).normalize(); yaw+=ang(Math.atan2(-wn.x,-wn.z)-yaw)*(1-Math.exp(-dt*(m.presto?11:14))); velo=m.D/m.T; /* alla presa il corpo si volge al muro mentre le mani ci arrivano, mai di scatto */ if(salta) m.salta=true; if(q<1) return; mossa=null; attesa=0; salta||=m.salta&&!(legato&&iy<.2&&mu.dot(wn)>.55); wn.copy(presa.n); } else velo=0;
    attesa+=dt; if(salta){ if(iy<-.2||(m0>.05&&mu.dot(wn)>.55&&iy<.2)){ yaw=Math.atan2(wn.x,wn.z); noPresa=.28; vel.copy(wn).multiplyScalar(5.4).setY(5.0); caduta0=pos.y; guida(wn.clone()); vai('aria',.1); return; } const x=m0>.05?ix:0, y=m0>.05?iy:1, h=scegli(x,y,2.65,2.1); if(h){ muovi(h); return; } if(basso){ inAcqua(); return; } }
    if(m0<.1){ vano=0; return; } if(uscita?.length){ const h=uscita.shift(); if(h.p.distanceTo(presa.p)<2.3&&via(h)!==null){ muovi(h); return; } uscita=null; } const vd=Math.round(Math.atan2(iy,ix)*4); if(vano>0&&vd===vanoD){ vano-=dt; return; } vano=0;
    if(iy>.25){ const b=bordo(pos,f,2.35,.5); if(b){ const g=raggio(V(b.t.x+f.x*.22,b.t.y+.5,b.t.z+f.z*.22),GIU,1.1); if(g&&g.n.y>.4){ if(issa(b,f)) return; } } if(raggio(V(pos.x,pos.y+1.3,pos.z),SU,.95)){ const e=gronda(f); if(e){ if(issa(e,f)) return; } } }
    let h=scegli(ix,iy,1.18,iy>.3?.86:.72)||scegli(ix,iy,1.55,1.1)||(iy>.3?scegli(ix,iy,1.45,.95,.22):null);      /* piu' in la' si va solo col balzo */ if(h){ muovi(h); return; }
    if(iy>.25){ const b=bordo(pos,f,2.7,.2); if(b){ if(issa(b,f)) return; } const e=gronda(f); if(e){ if(issa(e,f)) return; } }
    if(iy<-.3&&!legato){ const g=terra(pos,.6,2.4); if(g){ noPresa=.35; vel.set(0,0,0); caduta0=pos.y; vai('aria',.2); return; } }
    if(legato&&iy>.3&&tC-cercata>.6){ cercata=tC; uscita=cercaUscita(); if(uscita) return; }
    if(citta&&!legato&&!basso&&!IMP.has('balzo')&&scegli(ix,iy,2.65,2.1)) impara('balzo');
    h=(percorso||basso)&&grezza(presa.p.clone().addScaledVector(de,ix*.62).add(V(0,iy*.62,0)),wn); if(h){ const o=pos.clone().setY(pos.y+1.35), d=corpo(h).setY(corpo(h).y+1.35).sub(o), l=d.length(); if(l>.25&&!raggio(o,d.normalize(),l+.15)&&libera(h)&&via(h)!==null){ muovi(h); return; } } vano=.12; vanoD=vd; }

  // ---------------------------------------------------------------- corde, stanghe e pali: il corpo e' un peso della stessa simulazione della corda (corde.js)
  let CO=null, gr=null, voltaA=null, noCorda=0, mirato=null; const MANO=1.92, APPESO=1.0, SPINTA=6.4, oriz=v=>Math.hypot(v.x,v.z); if(citta||percorso) creaCorde({S,mats,dati:percorso?.corde,altre:citta?[FILO,...(barche?barche.corde(gomene):[])]:[]}).then(q=>{ CO=q; if(attivo) q.mostra(true); return creaScale({S,corda:q.maglie[0].material,dati:percorso?.scale}); }).then(q=>{ SC=q; if(attivo) q.mostra(true); }).catch(console.error);
  // scale a pioli (scale.js): lo stato 'scala' si guida la'; qui solo quello che le serve del personaggio
  let SC=null, legato=false, guidato=null; const SA=creaScalata({CS:()=>SC||{vicine:()=>[]},pos,vel,J,IX,NB,MANI,B,giunti,arto:(...a)=>arto(...a),orienta:(...a)=>orienta(...a),dita:(...a)=>dita(...a),ruota,campiona,terra,raggio,loc:p=>loc(p),cinto:(...a)=>cinto(...a),impara:k=>{ if(!legato) impara(k); },guida:d=>guida(d),vai,get yaw(){return yaw},get tC(){return tC},get velo(){return velo},set velo(v){velo=v},gira(a,k){ yaw+=ang(a-yaw)*Math.min(1,k); },volgi(a,dt){ yaw+=lim(ang(a-yaw)*Math.min(1,dt*9),-7*dt,7*dt); }, /* mezzo giro in cima alla scala: con un tetto alla velocita', altrimenti le mani scattavano */
    get legato(){return legato},sicuro(){ sicuro.copy(pos); ultimo.copy(pos); caduta0=pos.y; },pulisci(){ mirato=null; tufC=false; quatto=false; carica=null; vel.set(0,0,0); velo=0; },alMuro(f){ const b=bordo(pos,f,2.5,.5); /* una cornice col muro subito dietro non e' un posto dove mettersi in piedi: ci si passa agli appigli e si continua */ const stretto=b&&[.55,1.0,1.5].some(h=>raggio(V(b.t.x-f.x*.12,b.t.y+h,b.t.z-f.z*.12),f,.80)); if(b&&!stretto&&issa(b,f)) return true; for(const h of [1.5,1.9,1.1]){ const r=muro(pos,h,f,1.6); if(r){ giunti(U); const K=['hand_l','hand_r','foot_l','foot_r'].map(n=>mon(J[IX[n]])); if(!attacca(r)) continue; /* mani e piedi partono da dov'erano sulla scala */ ['ml','mr','pl','pr'].forEach((n,i)=>APP[n].a.copy(K[i])); if(mossa) mossa.T=.62; sf=sf0=.30; return st==='parete'; } } return false; },stacca(v){ noPresa=Math.max(noPresa,.35); noCorda=.1; caduta0=pos.y; velo=0; voltaA=oriz(v)>1.2?Math.atan2(v.x,v.z):null; vai('aria',.16); }});
  // un salto verso una corda: si corregge appena la spinta perche' le mani (o i piedi, se la si prende per il lungo) ci arrivino. Se di la' c'e' gia' un tetto si lascia stare
  // la prima volta che si prova una cosa nuova, due parole sui comandi
  const IMP=new Set(), IMPARA={corda:['Appesi','Avanti e indietro per dondolarti, di lato per spostarti a mani. Salta quando sei in avanti: arrivi più lontano. Da fermo, il salto ti porta in piedi sopra.','Hanging','Forward and back to swing, sideways to move hand over hand. Jump on the forward swing to go farther. When still, jumping puts you on top.'],filo:['In equilibrio','Cammina lungo la corda e salta quando vuoi. Con la capriola ti appendi sotto.','Balancing','Walk along the rope and jump whenever you like. Roll to hang below it.'],asta:['Corde e pali','Su e giù per arrampicarti, di lato per girare o dondolare. Salta per staccarti.','Ropes and poles','Up and down to climb, sideways to turn or swing. Jump to leap off.'],scala:['Scala a pioli','Su e giù per salire e scendere. Giù di corsa scivoli lungo i montanti. Salta per staccarti; dal tetto, cammina verso la cima per scendere.','Ladder','Up and down to climb. Run downwards to slide along the rails. Jump to leap off; from the roof, walk to the top of it to go down.'],muro:['Si sale da qui','Vai incontro alla scala, oppure corri verso il muro e salta per aggrapparti. Poi avanti per salire, di lato per spostarti.','This way up','Walk into the ladder, or run at the wall and jump to grab hold. Then forward to climb, sideways to move across.'],via:['Il muro è liscio','Non ci si arrampica dappertutto. Cerca le pietre che sporgono, i fori dei ponteggi, i davanzali: formano una via che sale.','The wall is smooth','You can’t climb everywhere. Look for jutting stones, scaffold holes and window sills: they form a way up.'],balzo:['Troppo lontano','La prossima presa non si raggiunge col braccio: tieni la direzione e salta per arrivarci. Oppure spostati di lato e cerca un’altra via.','Too far to reach','The next hold is out of arm’s reach: hold the direction and jump to it. Or move sideways and look for another way.'],paglia:['Un salto nel fieno','Vai sul bordo sopra il covone, guarda da quella parte e salta: ci cadi dentro senza farti male. È il modo più svelto di scendere.','A leap into the hay','Go to the edge above the haystack, face it and jump: you land in it unharmed. It is the fastest way down.'],discesa:['Discesa','La corda ti porta giù da sola. Salta per staccarti prima.','Rope slide','The rope carries you down by itself. Jump to leave it early.']};
  let imU=null; function impara(k){ if(!citta||IMP.has(k)||msg>0||!attivo) return; IMP.add(k); imU=k; try{ const L=JSON.parse(localStorage.getItem('savona_visto')||'[]'); if(L.includes(k)) return; localStorage.setItem('savona_visto',JSON.stringify([...L,k])); }catch{} const t=IMPARA[k], i=lingua()==='en'?2:0; msg=7; $('#gscheda').classList.add('mossa'); $('#gnome').textContent=t[i]; $('#gtesto').textContent=t[i+1]; $('#gscheda').hidden=false; }
  // a una corda tesa ci si appende di traverso, a un canapo in discesa rivolti a valle: vale solo se cosi' il corpo resta rivolto dove si va
  function diFronte(q,s,d){ if(!ORIZ(q)) return !q.mu||-(q.mu[0].x*d.x+q.mu[0].z*d.z)>.7;   /* le pertiche a muro volgono il corpo al muro */
    const t=CO.tang(q,s), h=(t.x*d.x+t.z*d.z)/(Math.hypot(t.x,t.z)||1); return q.t==='discesa'?(t.y>0?-h:h)>.7:Math.abs(h)<.72; }
  function guida(d,ex){ mirato=null; if(!CO||casa) return; d=d.clone().setY(0).normalize(); const vh=oriz(vel), vy=vel.y; let b=null, bc=ex?4.4:3.4; for(const q of CO.vicine(pos,9)){ if(q===ex) continue; const N=Math.max(3,Math.ceil(q.len/.7)); for(let i=0;i<=N;i++){ const s=lim(q.len*i/N,.4,q.len-.4), P_=CO.punto(q,s), T=P_.clone(); let piedi=false; if(ORIZ(q)){ if(q.t!=='discesa'&&Math.abs(CO.tang(q,s).dot(d))>.86) piedi=true; else T.y-=MANO; } else { T.y-=1.5; T.addScaledVector(d,-.22); if(s<.4||s>q.len-1.2) continue; }
      const dx=T.x-pos.x, dz=T.z-pos.z, dy=T.y-pos.y, L=Math.hypot(dx,dz); if(L<1.1||L>8.5) continue; const c=(dx*d.x+dz*d.z)/L; if(c<.94||!piedi&&!diFronte(q,s,d)) continue; for(let t=.25;t<=1.15;t+=.05){ const v=L/t, y=dy/t+.5*G*t; if(v>Math.max(vh*(ex?1.4:1.15),ex?6.4:5.3)||y<.5||y>(ex?8.4:7.3)) continue; const k=Math.abs(v-vh)*.5+Math.abs(y-vy)*.5+(1-c)*9+(piedi?.3:0); if(k<bc){ bc=k; b={q,s,t,piedi,T,v:V(dx/t,y,dz/t)}; } } } }
    if(!b) return; const tn=impatto(), yn=pos.y+quota_(vy,tn); if(tn<9&&yn>b.T.y-.3&&tn<b.t+.4) return; let p=V(pos.x,pos.y+1.1,pos.z); for(let i=1;i<=5;i++){ const t=b.t*i/5, n=V(pos.x+b.v.x*t,pos.y+1.1+b.v.y*t-.5*G*t*t,pos.z+b.v.z*t), e=n.clone().sub(p), l=e.length(); if(raggio(p,e.normalize(),l+.1)) return; p=n; } vel.copy(b.v); mirato=b; }
  function appeso(q,s){ impara(q.t==='discesa'?'discesa':'corda'); if(gr?.q!==q) CO.prendi(q); const t=CO.tang(q,s), g=CO.punto(q,s), disc=q.t==='discesa'; let f=V(t.x,0,t.z).normalize(); if(disc){ if(t.y>0) f.negate(); } else { f=V(-f.z,0,f.x); const v=vel.dot(f); if(Math.abs(v)>.8?v<0:f.x*Math.sin(yaw)+f.z*Math.cos(yaw)<0) f.negate(); } const C=V(pos.x,pos.y+MANO-APPESO,pos.z).sub(g); C.y=Math.min(C.y,-.25); { const h=oriz(C), m=-C.y*.36; if(h>m){ C.x*=m/h; C.z*=m/h; } } /* ci si aggancia entro una ventina di gradi: il resto lo fa il raccordo */ C.normalize().multiplyScalar(APPESO).add(g);
    // della corsa entra nel pendolo una parte, con un tetto: le braccia assorbono il resto
    const vC=V(); if(st==='aria'){ const la=V(-f.z,0,f.x); vC.addScaledVector(f,disc?vel.dot(f):lim(vel.dot(f)*.40,-1.7,1.7)).addScaledVector(la,lim(vel.dot(la)*.15,-.4,.4)); } s=lim(s,.4,q.len-.4);
    gr={q,s,f,disc,C,vC,urto:lim((Math.abs(vel.y)+.4*oriz(vel))/5,.25,1),vs:disc?lim(vel.dot(f),1.5,7):0,h:{},da:pos.clone(),w:0,salto:0,gb:0,fl:0,gira:0}; for(const l of ['l','r']) gr.h[l]={s:0,t:1,da:0}; gr.car={q,s,C,vC,a:V(),v:V(),sm:2,L:APPESO,m:72}; gr.mf=0; gr.vl=0; mirato=null; tufC=false; quatto=false; carica=null; vel.set(0,0,0); velo=0; vai('corda',.18); return true; }
  function sulFilo(q,s,dir){ impara('filo'); if(gr?.q!==q) CO.prendi(q); const t=CO.tang(q,s), v=st==='aria'?Math.abs(vel.dot(t))*.8:velo; gr={q,s:lim(s,.15,q.len-.15),d:t.dot(dir)<0?-1:1,v:Math.min(v,3),da:pos.clone(),w:0,eq:0,ev:st==='aria'?.8:.2,h:{l:m_(-.65),r:m_(-.65)},spinta:0,ultimoS:s,ritmo:0,recupero:0,comando:0}; gr.car={q,pesi:[[gr.s,70]],f:V()}; mirato=null; tufC=false; quatto=false; carica=null; vel.set(0,0,0); vai('filo',.20); return true; }
  function allAsta(q,s){ impara('asta'); CO.prendi(q); const g=CO.punto(q,s), f=V(g.x-pos.x,0,g.z-pos.z); if(q.mu) f.copy(q.mu[0]).negate(); else if(st==='aria'||f.lengthSq()<.004) f.set(Math.sin(yaw),0,Math.cos(yaw)); f.normalize(); gr={q,s:lim(s,.3,q.len-1.7),f,da:pos.clone(),w:0,h:{},passo:0,fl:0}; for(const l of ['l','r']) gr.h[l]={s:gr.s+(l==='l'?0:.40),t:1,da:gr.s}; gr.car=q.rig?null:{q,pesi:[[gr.s,44],[gr.s+1.5,28]],f:V()}; if(!q.rig&&st==='aria'){ const de=V(-f.z,0,f.x), t=.19*Math.sqrt(G*Math.max(1,gr.s)); de.multiplyScalar(lim(vel.dot(de)*.45,-t,t)).addScaledVector(f,lim(vel.dot(f)*.1,-.3,.3)); CO.scuoti(q,gr.s,de.x,0,de.z); } mirato=null; tufC=false; quatto=false; carica=null; vel.set(0,0,0); velo=0; vai('asta',.18); return true; }
  // da terra: camminando verso il capo di una corda tesa ci si sale; saltando sotto una corda bassa o accanto a un canapo ci si aggrappa
  function daTerra(mu,m0,cor,salta){ for(const q of CO.vicine(pos,2.5)){ if(q.t==='corda'||q.t==='stanga'){ for(const s of [0,q.len]){ const e=s?q.b:q.a, t=CO.tang(q,s?q.len-.3:.3).multiplyScalar(s?-1:1); if(Math.hypot(e.x-pos.x,e.z-pos.z)<.55&&Math.abs(e.y-pos.y)<.7&&mu.x*t.x+mu.z*t.z>.82) return sulFilo(q,s?s-.2:.2,t); } }
      else if(!ORIZ(q)){ const [d,s]=CO.vicino(q,V(pos.x,pos.y+1.55,pos.z)), g=CO.punto(q,s), x=g.x-pos.x, z=g.z-pos.z, D=Math.hypot(x,z); if(Math.abs(g.y-pos.y-1.55)<.5&&D<(salta?1.15:cor?.55:0)&&(D<.3||(x*mu.x+z*mu.z)/D>.7)) return allAsta(q,s); if(q.rig&&D<.36&&D>.01){ pos.x-=x/D*(.36-D); pos.z-=z/D*(.36-D); } }
      if(salta&&q.t==='discesa'){ const [d,s]=CO.vicino(q,V(pos.x,pos.y+2.1,pos.z)); if(d<1.3&&s>.2&&s<q.len*.6&&diFronte(q,s,mu)) return appeso(q,Math.max(s,.5)); } } return false; }
  function dallAria(mu,m0){ const H_=V(pos.x,pos.y+MANO,pos.z); for(const q of CO.vicine(pos,3)){ const mio=mirato?.q===q; if(!mio&&m0<.05) continue; if(ORIZ(q)){ const [d,s]=CO.vicino(q,pos), t=CO.tang(q,s); if(q.t!=='discesa'&&vel.y<1&&d<(mio&&mirato.piedi?.5:.34)&&Math.abs(mu.dot(t))>.75&&s>.15&&s<q.len-.15) return sulFilo(q,s,mu); if(mio&&mirato.piedi) continue; const [e,z]=CO.vicino(q,H_); if(e<(mio?.50:.40)&&z>.2&&z<q.len-.2&&(vel.y<4||mio&&mirato.t<.08)&&(mio&&q.t!=='discesa'||diFronte(q,z,mu))) return appeso(q,z); }
      else { const [,s]=CO.vicino(q,V(pos.x,pos.y+1.6,pos.z)), g=CO.punto(q,s); if(Math.abs(g.y-pos.y-1.6)<.4&&Math.hypot(g.x-pos.x,g.z-pos.z)<(mio?.55:.42)&&(mio||diFronte(q,s,mu)&&(Math.hypot(g.x-pos.x,g.z-pos.z)<.2||(g.x-pos.x)*mu.x+(g.z-pos.z)*mu.z>.7*Math.hypot(g.x-pos.x,g.z-pos.z)))) return allAsta(q,s); } } return false; }
  function lascia_(v,no=.4){ const q=gr.q; CO.scuoti(q,gr.s,-v.x*.10,2.6,-v.z*.10); vel.copy(v); noCorda=no; noPresa=Math.max(noPresa,.12); caduta0=pos.y; voltaA=oriz(v)>1.2?Math.atan2(v.x,v.z):null; }
  const raccordo=(p,dt,T=.20)=>{ gr.w=Math.min(1,gr.w+dt/T); const k=liscio(gr.w); pos.lerpVectors(gr.da,p,k); };
  // in fondo a una cima d'ormeggio: un balzo oltre il bordo, sul primo pezzo di ponte dove si sta in piedi
  function imbarca(dir){ for(const la of [0,.5,-.5,1,-1]) for(let d=.5;d<3.4;d+=.3){ const x=pos.x+dir.x*d-dir.z*la, z=pos.z+dir.z*d+dir.x*la, h=raggio(V(x,pos.y+2.9,z),GIU,4.6); if(!h||!h.object.userData.mobile||h.n.y<.75||h.point.y<pos.y-1.5||raggio(V(x,h.point.y+.15,z),SU,1.4)) continue; const dy=h.point.y-pos.y, su=Math.max(0,dy)+.55, vy=Math.sqrt(2*G*su), T=(vy+Math.sqrt(Math.max(0,vy*vy-2*G*dy)))/G; if(raggio(V(pos.x,pos.y+su+.5,pos.z),V(x-pos.x,0,z-pos.z).normalize(),Math.hypot(x-pos.x,z-pos.z))) continue; noCorda=.9; noPresa=.5; caduta0=pos.y; vel.set((x-pos.x)/T,vy,(z-pos.z)/T); vai('aria',.12); scegliStacco(2.5); return true; } return false; }
  function capo(dir){ const w=muro(pos,1.3,dir,1.15)||muro(pos,1.75,dir,1.15)||muro(pos,.7,dir,1.15); const ft=w?V(-w.n.x,0,-w.n.z).normalize():dir, b=bordo(pos,ft,3.0,.2); if(b&&issa(b,ft)) return true; if(w&&w.d<1.0){ attacca(w); return true; } return false; }
  function passoCorda(dt,ix,iy,cor,salta,giu,mu,m0){ const q=gr.q, car=gr.car; gr.s=car.s; /* il posto gia' simulato: quello nuovo vale dal prossimo passo */ const t=CO.tang(q,gr.s), th=V(t.x,0,t.z).normalize(), C=gr.C, vC=gr.vC, g=CO.punto(q,gr.s), sw=vC.dot(gr.f), an=(C.x-g.x)*gr.f.x+(C.z-g.z)*gr.f.z, mf=mu.dot(gr.f)*m0, ml=mu.dot(th)*m0; gr.sw=sw; gr.an=an; tS<.1&&(gr.salto=salta?.8:gr.salto);
    if(giu){ lascia_(gr.disc?vC.clone().multiplyScalar(.8):gr.f.clone().multiplyScalar(lim(sw*.5,-1.1,1.1)).setY(Math.min(0,vC.y)),.55); vai('aria',.16); return; } car.a.set(0,0,0); sl=Math.max(0,sl-dt*.12);
    if(gr.disc){ const giu_v=1; /* il capo a e' sempre quello alto */ const v0=gr.vs; gr.vs=lim(gr.vs+(-G*t.y*.80-.5-.030*gr.vs*gr.vs)*dt,.5,13); if(gr.vs<.7&&gr.s>q.len*.5&&(gr.gira+=dt)>.35) gr.fine=true; car.s=gr.s+giu_v*gr.vs*dt; car.v.copy(t).multiplyScalar(giu_v*gr.vs); car.a.copy(t).multiplyScalar(lim((gr.vs-v0)/dt,-8,8)*.5).setY(0); car.sm=3; velo=gr.vs; if(q.len-gr.s<1.0) gr.fine=true; }
    else { // la spinta cresce in un attimo, accompagna il dondolio e si spegne avvicinandosi all'ampiezza massima (30 gradi); senza comandi il pendolo si ferma in un paio di secondi
      gr.mf+=((Math.abs(mf)>.15?mf:0)-gr.mf)*(1-Math.exp(-dt*9)); /* da fermi la spinta nasce dalle gambe: prima si portano indietro, poi il calcio, e solo allora parte il dondolio */ if(Math.abs(mf)>.15){ if(!gr.vuole&&Math.abs(sw)<.45&&Math.abs(an)<.10) gr.pm=.52; gr.vuole=true; } else gr.vuole=false; gr.pm=Math.max(0,(gr.pm||0)-dt); const E=.5*sw*sw+G*(1-Math.sqrt(Math.max(0,1-an*an))), EM=G*(1-Math.cos(.524)), con=lim((sw*Math.sign(gr.mf)+.5)/.5,0,1); car.a.addScaledVector(gr.f,gr.mf*(gr.pm>.26?.12:1)*(1.2+(SPINTA-1.2)*con)*lim((EM-E)/(EM*.3),0,1)); car.sm=2-1.15*Math.abs(gr.mf); if(Math.abs(an)>.5&&an*sw>0) vC.addScaledVector(gr.f,-sw*(1-Math.exp(-dt*12)));
      const vl=Math.abs(ml)>.55?ml*(cor?1.6:1.15):0; gr.vl+=(vl-gr.vl)*(1-Math.exp(-dt*3.6)); if(!vl&&Math.abs(gr.vl)<.02) gr.vl=0; car.v.copy(th).multiplyScalar(gr.vl); car.a.addScaledVector(th,(gr.vl-vC.dot(th))*4); car.s=lim(gr.s+gr.vl*dt,.4,q.len-.4); if(vl){ const s0=gr.s; velo=Math.abs(car.s-s0)/dt; if(car.s===s0&&(gr.gira+=dt)>.12&&capo(mu.clone())) return; } else { velo=0; gr.gira=0; } }
    const G_=CO.punto(q,gr.s), d=C.clone().sub(G_).normalize(), h=raggio(G_.clone().addScaledVector(d,.35),d,1.62); if(h&&Math.abs(h.n.y)<.7){ const k=vC.dot(h.n); if(k<0) vC.addScaledVector(h.n,-k*1.05); C.addScaledVector(h.n,Math.min(.05,dt*1.2)); } if(!gr.disc&&Math.abs(sw)>.05){ const o=V(gr.f.x,0,gr.f.z).multiplyScalar(Math.sign(sw)), w=raggio(C.clone().addScaledVector(o,-.1),o,.44); if(w&&Math.abs(w.n.y)<.7){ const k=vC.dot(w.n); if(k<0) vC.addScaledVector(w.n,-k*1.05); } } raccordo(G_.addScaledVector(d,MANO),dt); yaw+=lim(ang(Math.atan2(gr.f.x,gr.f.z)-yaw)*(1-Math.exp(-dt*9)),-dt*6,dt*6);
    { const y=terra(pos,1.3,.12), via=gr.disc&&gr.s<6; /* appena partiti si passa sopra il parapetto della torre: si tirano su le ginocchia */ if(gr.disc) gr.racc=(gr.racc||0)+((via&&y&&y.point.y>pos.y-.1?1:0)-(gr.racc||0))*(1-Math.exp(-dt*9)); if(y&&y.point.y>pos.y+(via?1.15:gr.disc?.62:-.03)&&gr.w>.6){ const v=gr.disc?gr.vs:0; lascia_(vC.clone().setY(0),.5); pos.y=y.point.y; velo=v*.8; vai('terra',.2); return; } }
    if(gr.fine){ const v=gr.f.clone().multiplyScalar(lim(gr.vs*.75,3,7)).setY(2.2); lascia_(v,.6); velo=oriz(v); guida(gr.f,q); vai('aria',.14); return; }
    if(salta) gr.salto=.85; if(gr.salto>0){ gr.salto-=dt; if(m0<.05&&!gr.disc&&Math.abs(an)<.14&&Math.abs(sw)<.6){ const n=gr; sulFilo(q,gr.s,th); gr.da=pos.clone(); gr.sale=.55; void n; return; } const D=m0>.05?mu.clone():gr.f.clone(), sd=vC.dot(D), av=(C.x-g.x)*D.x+(C.z-g.z)*D.z, lungo=Math.abs(D.dot(th))>.75; if(gr.disc||lungo||av>.16&&sd>.3||gr.salto<=0||Math.abs(an)<.22&&Math.abs(sw)<1){ const v=D.multiplyScalar(gr.disc?Math.max(4.6,gr.vs*.8):lungo?3.6:m0>.05?lim(sd*1.15,4.5+2*sl,6.5):3.4); const D1=v.clone(); v.y=4.9+lim(vC.y,0,2.2)*.6; sl=Math.min(1,sl+.14); lascia_(v,.34); guida(D1,q); vai('aria',.13); return; } } }
  function passoFilo(dt,cor,salta,giu,mu,m0){ const q=gr.q, pe=gr.car.pesi[0]; gr.s=pe[0]; const t=CO.tang(q,gr.s), th=V(t.x,0,t.z).normalize(), m=mu.dot(th)*m0; if(gr.sale>0) gr.sale-=dt; let want=0; if(Math.abs(m)>(joyAttivo()?.07:.3)&&!(gr.sale>0)){ const n=Math.sign(m); if(n!==gr.d){ if(gr.v<.35) gr.d=n; } else want=Math.abs(m)*(q.t==='stanga'?2+1.8*intensita(cor):1.45+1.65*intensita(cor)); } gr.v+=(want-gr.v)*Math.min(1,dt*5); pe[0]=lim(gr.s+gr.d*gr.v*dt,.02,q.len-.02); velo=gr.v; const la=V(-th.z,0,th.x);
    // Equilibrio nel riferimento della fune. Il piede carico cambia a
    // ogni mezzo ciclo. La velocità trasversale dei nodi precede la risposta.
    const nodo=Math.min(q.n-2,Math.floor(gr.s/q.seg)), u=gr.s/q.seg-nodo;
    const deriva=i=>q.v[i*3]*la.x+q.v[i*3+2]*la.z;
    const vento=lim(deriva(nodo)*(1-u)+deriva(nodo+1)*u,-.75,.75);
    const carico=Math.sin(PI2*(fase-.05))*lim(gr.v/.85,0,1);
    const comando=mu.dot(la)*m0;
    gr.comando+=(-gr.d*comando-gr.comando)*(1-Math.exp(-dt*9));
    const bersaglio=.17*comando-.065*gr.d*carico-.19*vento;
    gr.ev+=((bersaglio-gr.eq)*33-gr.ev*4.8)*dt;
    gr.eq=lim(gr.eq+gr.ev*dt,-.29,.29);
    gr.car.f.copy(la).multiplyScalar(gr.eq*9);
    gr.spinta+=(lim(-gr.d*(gr.eq+.18*gr.ev),-.32,.32)-gr.spinta)*(1-Math.exp(-dt*12));
    const P_=CO.punto(q,gr.s); P_.y+=q.r; raccordo(P_,dt,gr.sale!==undefined?.55:.2); if(gr.sale!==undefined&&gr.w<1) pos.addScaledVector(la,-.30*Math.sin(Math.PI*gr.w)); const f=th.clone().multiplyScalar(gr.d); yaw+=ang(Math.atan2(f.x,f.z)-yaw)*Math.min(1,dt*9);
    if(gr.s<.14||gr.s>q.len-.14){ const o=pos.clone().addScaledVector(f,.5), y=terra(o,.9,1.3); if(y){ const v=gr.v; pos.copy(o).setY(y.point.y); velo=v; noCorda=.35; caduta0=pos.y; sicuro.copy(pos); ultimo.copy(pos); vai('terra',.22); return; } if(capo(f)||q.capo&&gr.s<1&&imbarca(f)) return; pe[0]=gr.s=lim(gr.s,.15,q.len-.15); gr.v=0; }
    if(giu){ const v=f.clone().multiplyScalar(gr.v); pos.y-=.02; appeso(q,gr.s); gr.vC.copy(v.clampLength(0,1)); gr.w=0; return; } if(salta&&!(gr.sale>0)){ const D=m0>.05?mu.clone():f, v=Math.max(gr.v*1.25,3.6+1.6*sl); CO.scuoti(q,gr.s,0,-2.4,0); noCorda=.32; const Q=q; vel.copy(D).multiplyScalar(v).setY(6.0); caduta0=pos.y; yaw=Math.atan2(D.x,D.z); guida(D,Q); vai('aria',.1); } }
  function passoAsta(dt,ix,iy,cor,salta,giu,mu,m0){ const q=gr.q; if(!q.rig) gr.s=gr.car.pesi[0][0]; const s0=gr.s, su=lim(iy,-1,1); sl=Math.max(0,sl-dt*.3); if(giu){ lascia_(V(-gr.f.x*.8,0,-gr.f.z*.8),.5); vai('aria',.18); return; }
    gr.vs=(gr.vs||0)+((Math.abs(su)>.2?-su*(su>0?cor?2.2:1.55:cor?4.2:2.4):0)-(gr.vs||0))*(1-Math.exp(-dt*12)); if(Math.abs(gr.vs)<.02) gr.vs=0; const s1=lim(s0+gr.vs*dt,Math.min(s0,.30),Math.max(s0,q.len-1.62)); velo=gr.v_=Math.abs(s1-s0)/dt; gr.passo+=s0-s1; if(q.rig) gr.s=s1; if(q.rig&&Math.abs(ix)>.25) gr.f.applyAxisAngle(SU,-ix*2.0*dt).normalize(); const de=V(-gr.f.z,0,gr.f.x); if(!q.rig){ gr.car.pesi[0][0]=s1; gr.car.pesi[1][0]=Math.min(q.len-.05,s1+1.5); const v=CO.punto(q,s0); gr.vp??=v.clone(); gr.vC=v.clone().sub(gr.vp).divideScalar(Math.max(dt,1e-3)); gr.vp=v.clone(); // la spinta di lato cresce piano e finisce attorno ai 25 gradi; contro un muro di fianco ci si appoggia
      gr.ix=(gr.ix||0)+((Math.abs(su)<.4?ix*8:ix*1.5)-(gr.ix||0))*(1-Math.exp(-dt*6)); const o=v.sub(q.a).dot(de)/Math.max(1.5,s0); let F=gr.ix*(o*gr.ix>0?lim((.44-Math.abs(o))/.16,0,1):1); const lv=gr.vC.dot(de), lato=Math.abs(lv)>.05?Math.sign(lv):Math.sign(F); if(lato&&(Math.abs(lv)>.05||F)){ const w=raggio(V(pos.x,pos.y+1.1,pos.z),de.clone().multiplyScalar(lato),.42); if(w&&Math.abs(w.n.y)<.7){ CO.frena(q,s0-1.5,s0+2.2,w.n); if(F*lato>0) F=0; } } gr.car.f.copy(de).multiplyScalar(F); }
    const A=CO.punto(q,gr.s), B=CO.punto(q,Math.min(q.len,gr.s+1.6)), up=A.clone().sub(B); if(up.lengthSq()<.2) up.copy(SU); up.normalize(); if(up.y<.4) up.copy(SU); if(gr.up) up.lerp(gr.up,Math.exp(-dt*14)).normalize(); gr.up=up.clone(); raccordo(A.addScaledVector(up,-1.80).addScaledVector(gr.f,-(q.r+.29)),dt); yaw+=ang(Math.atan2(gr.f.x,gr.f.z)-yaw)*Math.min(1,dt*12);
    if(su<-.2){ const y=terra(pos,.5,.22); if(y&&y.point.y>pos.y-.12){ pos.y=y.point.y; velo=0; noCorda=.4; vai('terra',.25); return; } } if(su>.2&&gr.s<=.32){ const w=q.mu?q.mu[0].clone().negate():gr.f.clone(); /* si provano anche un palmo piu' su, piu' giu' e piu' accosto: il corpo sale fermo e da un punto solo il bordo puo' sfuggire */ const p0=pos.clone(); for(const [y,z] of [[0,0],[.15,0],[-.2,0],[0,.18],[.15,.18]]){ pos.copy(p0).addScaledVector(w,z).y+=y; if(capo(w)) return; } pos.copy(p0); const e=gronda(w); if(e&&issa(e,w)) return; }
    if(salta){ let D=m0>.05?mu.clone():gr.f.clone().negate(); if(q.mu&&D.dot(q.mu[0])<-.2) D=D.addScaledVector(q.mu[0],-D.dot(q.mu[0])); if(D.lengthSq()<.1) D=gr.f.clone().negate(); D.normalize(); const v=D.clone().multiplyScalar(m0>.05?4.9+1.2*sl:3.4); if(gr.vC&&m0>.05) v.addScaledVector(D,lim(gr.vC.dot(D)*.6,0,1.2)); v.y=5.3; lascia_(v,.34); guida(D,q); vai('aria',.12); } }
  // le mani: ognuna resta ferma dove stringe finche' il corpo non e' andato avanti, poi si stacca e riprende piu' in la'
  // il cinto delle spalle, comune a scale, corde e parete: il torace si inclina e si gira verso la mano piu' alta, quella spalla sale e va avanti con il braccio che si allunga;
  // dall'altra parte, dove il braccio tira, la scapola torna indietro e in basso. mani: [{l,s,L,su}] nello spazio del corpo; si chiama prima di arto()
  // ogni valore passa da una molla: parte piano, accelera a meta' gesto e rallenta all'arrivo; il torace e' piu' lento del braccio, quindi lo segue
  const mol={t:-9,k:[0,0],l:[0,0,0,0],r:[0,0,0,0]}, tira_=(S,i,x,om,dt)=>{ const n=Math.max(1,Math.ceil(dt*120)), h=dt/n; for(let e=0;e<n;e++){ S[i+1]+=((x-S[i])*om*om-S[i+1]*1.7*om)*h; S[i]+=S[i+1]*h; } return S[i]; };
  function cinto(o,mani,kt=1){ const dt_=tC-mol.t, nuovo=dt_<0||dt_>.2; mol.t=tC; const M_=(S,i,x,om)=>{ if(nuovo){ S[i]=x; S[i+1]=0; return x; } return tira_(S,i,x,om,dt_); }; giunti(o); const R=rip[IX.upperarm_l].distanceTo(rip[IX.lowerarm_l])+rip[IX.lowerarm_l].distanceTo(rip[IX.hand_l]), A=mani.find(m=>m.s>0), C=mani.find(m=>m.s<0), z_=a=>qc.setFromAxisAngle(V(0,0,1),a), y_=a=>qc.setFromAxisAngle(V(0,1,0),a);
    const k=M_(mol.k,0,1.42*Math.tanh((A.L.y-C.L.y)/.36+.30*((A.su||0)-(C.su||0)))*kt,14); ruota(o,IX.spine_01,z_(.075*k)); ruota(o,IX.spine_01,y_(-.10*k)); ruota(o,IX.spine_03,z_(.115*k)); ruota(o,IX.spine_03,y_(-.17*k)); ruota(o,IX.neck_01,z_(-.15*k)); ruota(o,IX.neck_01,y_(.22*k)); giunti(o);
    for(const {l,s,L,w=1} of mani){ const D=L.clone().sub(J[IX['upperarm_'+l]]), n=Math.max(.05,D.length()), su=liscio(lim((Math.acos(lim(-D.y/n,-1,1))-.8)/2.0,0,1)), lungo=liscio(lim((n/R-.70)/.32,0,1)), corto=liscio(lim((.66-n/R)/.30,0,1));
      const alza=M_(mol[l],0,(.03+.32*su+.32*su*lungo-.13*corto)*w,19), avanti=M_(mol[l],2,(.05+.28*lungo*lim(.35+D.z/n,0,1)-.24*corto)*w,19), cl=IX['clavicle_'+l]; ruota(o,cl,z_(s*alza)); ruota(o,cl,y_(-s*avanti)); } giunti(o); }
  function maniSu(o,dt,off,passo_,al){ for(const l of ['l','r']){ const s=l==='l'?1:-1, m=gr.h[l], tg=gr.s+off(s); if(passo_<0){ al(l,s,tg,0); continue; } if(!m.ok){ m.s=tg; m.t=1; m.ok=true; } if(m.t>=1&&Math.abs(tg-m.s)>passo_&&gr.h[l==='l'?'r':'l'].t>=1){ m.da=m.s; m.t=0; } if(Math.abs(tg-m.s)>.62){ m.s=tg; m.t=1; } let x=m.s, su=0; if(m.t<1){ m.t=Math.min(1,m.t+dt/.20); const a=tg+(tg-m.da)*.55; x=m.da+(a-m.da)*liscio(m.t); su=Math.sin(Math.PI*m.t); if(m.t>=1) m.s=x; } al(l,s,x,su); } }
  // sul canapo: la mano piu' bassa si stacca, passa sopra l'altra e riprende in alto (il contrario scendendo)
  function maniScala(dt,al){ const ALTA=-.16, BASSA=.28, v=Math.max(1.5,gr.v_||0); for(const l of ['l','r']){ const s=l==='l'?1:-1, m=gr.h[l], altra=gr.h[l==='l'?'r':'l']; if(!m.ok){ m.s=gr.s+(s>0?-.11:.13); m.t=1; m.ok=true; } const re=m.s-gr.s; if(m.t>=1&&altra.t>=1){ if(re>BASSA){ m.a=ALTA; m.da=m.s; m.t=0; } else if(re<ALTA-.04){ m.a=BASSA-.03; m.da=m.s; m.t=0; } } let x=m.s, su=0; if(m.t<1){ m.t=Math.min(1,m.t+dt*v/.27); x=m.da+(gr.s+m.a-m.da)*liscio(m.t); su=Math.sin(Math.PI*m.t); if(m.t>=1) m.s=x; } if(Math.abs(m.s-gr.s)>.7){ m.s=gr.s+(s>0?-.11:.13); m.t=1; } al(l,s,x,su); } }
  const inclina=(o,u,c)=>{ qc.setFromUnitVectors(SU,u); o.p.sub(c).applyQuaternion(qc).add(c); for(let i=0;i<NB;i++) if(i!==IX.Root) qb.fromArray(o.D,i*4).premultiply(qc).toArray(o.D,i*4); }, ZERO=V();
  function posaCorda(o,dt){ if(!gr?.C) return; campiona('pronto',0,o); const g=CO.punto(gr.q,gr.s), u=g.clone().sub(gr.C).normalize().applyAxisAngle(SU,-yaw), sw=gr.sw||0; gr.gb+=(lim(sw*.17,-.75,.85)-gr.gb)*Math.min(1,dt*5.5);
    // le gambe anticipano il pendolo di un ottavo di giro: calciano in avanti gia' dal punto piu' arretrato, tornano indietro dal piu' avanzato; bacino e busto (gb) seguono, lo stinco frusta dopo la coscia
    { const G_=gr.gG??=[gr.gb,0,gr.gb,0], sp=gr.mf||0, pm=gr.pm||0, T=lim((sw*.77-(gr.an||0)*2.0)*.30+(pm>.26?-.62:pm>0?.60:.10)*sp,-.80,1.05); tira_(G_,0,T,11,dt); tira_(G_,2,G_[0],8.5,dt); } const bl=gr.disc?null:gr.gG[0], fru=gr.disc?0:gr.gG[0]-gr.gG[2], b=gr.disc?.34+.05*Math.sin(tC*3.1)+1.0*(gr.racc||0):gr.gb, x_=a=>qc.setFromAxisAngle(V(1,0,0),a); o.p.set(0,.93+.01*Math.sin(tC*1.7),0); ruota(o,IX.spine_01,x_(.10+b*.22)); ruota(o,IX.spine_03,x_(-.10-b*.10)); ruota(o,IX.neck_01,x_(-.16-b*.12));
    const barra=gr.q.t==='stanga';
    const assorbi=barra?gr.urto*Math.sin(Math.min(1,tS/.46)*Math.PI)**2:0;
    if(barra){
      // Scarica il peso sotto la barra, senza la torsione della posa pronto.
      ruota(o,IX.spine_01,x_(-.26*(1-assorbi)));
      ruota(o,IX.spine_02,x_(.13*assorbi-.055*gr.gb));
      ruota(o,IX.neck_01,x_(-.09*assorbi));
    }
    for(const [l,k] of [['l',1],['r',-1]]) arti(o,'thigh_','calf_','foot_',l,.10+.23*assorbi+(bl??b)*(k>0?1:.86)+k*.07+.03*Math.sin(tC*1.3+k),bl===null?-(.24+.38*assorbi+Math.max(0,b)*.75+Math.max(0,-b)*1.0+(k<0?.12:0)):-Math.max(.10,.24+.38*assorbi+Math.max(0,bl)*.22+Math.max(0,-bl)*1.05+fru*1.25+(k<0?.10:0))); inclina(o,u,ZERO); const th=CO.tang(gr.q,gr.s), sx=V(gr.f.z,0,-gr.f.x), v=th.dot(sx)<0?-1:1; giunti(o);
    // il peso tende le braccia: spalle su, e il corpo scende finche' l'arto e' quasi dritto (un po' meno quando si tira avanti)
    const M={}; maniSu(o,dt,gr.disc?s=>s*.055:s=>s*.21*v,gr.disc?-1:.17,(l,s,x,su)=>{ const L=loc(CO.punto(gr.q,lim(x,.02,gr.q.len-.02))); L.addScaledVector(u,-.085+.05*su); if(gr.disc) L.x+=s*(gr.q.r+.018); else L.z-=gr.q.r*.7+.012+.09*su; M[l]={L,su,s}; }); if(barra){
      // La clavicola segue il torace e la direzione di carico. Il braccio
      // libero si abbassa quando si cambia presa lateralmente.
      const petto=new THREE.Quaternion().setFromUnitVectors(SU,u);
      for(const l of ['l','r']){
        const {s,su}=M[l], cl=IX['clavicle_'+l], sp=IX['upperarm_'+l];
        const altezza=.49+.10*assorbi+.065*lim(Math.abs(sw)/2,0,1)-.14*su;
        const direzione=V(s*Math.cos(altezza),Math.sin(altezza),.14-.13*b).normalize().applyQuaternion(petto);
        const prima=J[sp].clone().sub(J[cl]).normalize();
        ruota(o,cl,qc.setFromUnitVectors(prima,direzione));
      }
    }else cinto(o,['l','r'].map(l=>({l,...M[l]})),gr.disc?.6:1);
    giunti(o);
    { const LB=rip[IX.upperarm_l].distanceTo(rip[IX.lowerarm_l])+rip[IX.lowerarm_l].distanceTo(rip[IX.hand_l]), tira=barra?.993-.14*assorbi-.012*lim(Math.abs(sw)/2,0,1):.992-.04*lim(Math.abs(gr.gb),0,1);
      let sc=barra?-9:9; for(const l of ['l','r']){ if(M[l].su>.05) continue; const D=M[l].L.clone().sub(J[IX['upperarm_'+l]]), y=D.dot(u), h2=D.lengthSq()-y*y, w=Math.sqrt(Math.max(.02,(LB*tira)**2-h2)); sc=barra?Math.max(sc,y-w):Math.min(sc,y-w); } if(Math.abs(sc)<9) gr.giu=gr.giu===undefined?sc:gr.giu+(sc-gr.giu)*Math.min(1,dt*14); o.p.addScaledVector(u,gr.giu||0); giunti(o); }
    if(barra)gr.presaBarra={M,u};
    bracciaAppese(o,M,u,barra);
  }
  // Correzione sagittale in spazio personaggio. Conserva rollio e torsione
  // della ripresa e lascia al controller la traiettoria dei piedi.
  function postura(o,v,k){
    const peso=k*liscio(lim((v-.7)/1.1,0,1));
    if(peso<=0)return;
    const gr=Math.PI/180, mira=(6+6*liscio(lim((v-2)/3,0,1))+5*piega)*gr;
    const asse=V(1,0,0);
    let correzione=0;
    function allinea(a,b,ang){
      giunti(o);
      const d=J[b].clone().sub(J[a]);
      const delta=peso*(ang-Math.atan2(d.z,d.y));
      correzione+=delta;
      ruota(o,a,qc.setFromAxisAngle(asse,delta));
    }
    giunti(o);
    const base=J[IX.spine_01].clone().sub(J[IX.pelvis]);
    const scarto=lim(mira-Math.atan2(base.z,base.y),-.18,.18);
    allinea(IX.spine_01,IX.spine_02,mira+scarto);
    allinea(IX.spine_02,IX.spine_03,mira);
    allinea(IX.spine_03,IX.neck_01,mira+.045);
    // Mantieni l'oscillazione delle braccia rispetto alla verticale.
    for(const i of [IX.upperarm_l,IX.upperarm_r])
      ruota(o,i,qc.setFromAxisAngle(asse,-correzione));
    allinea(IX.neck_01,IX.head,.07);
    const g=V(0,0,1).applyQuaternion(qa.fromArray(o.D,IX.head*4));
    ruota(o,IX.head,qc.setFromAxisAngle(asse,peso*Math.atan2(g.y,g.z)));
  }
  function bracciaAppese(o,M,u,barra){
    for(const l of ['l','r']){ const {L,su,s}=M[l]; arto(o,IX['upperarm_'+l],IX['lowerarm_'+l],IX['hand_'+l],L,V(s*.85,-.85,-.16)); giunti(o); const av=J[IX['hand_'+l]].clone().sub(J[IX['lowerarm_'+l]]).normalize(); orienta(o,IX['hand_'+l],MANI[l].q,av.addScaledVector(u,.5).add(V(0,0,gr.disc?0:.16)),gr.disc?V(-s,0,0):V(0,-.15,1),gr.disc?.8:1); dita(o,l,(barra?.47+.58*liscio(lim(tS/.115,0,1)):1.05)-.6*su); } }
  function posaFilo(o,dt){
    if(!gr)return;
    const v=gr.v||0, corsa=liscio(lim((v-1.6)/1.55,0,1));
    const marcia=liscio(lim(v/.68,0,1)), falcata=1.15+.38*corsa;
    // Un passo avanza solo della distanza effettivamente percorsa sul cavo.
    // Una volta in appoggio la scarpa segue quel punto della corda.
    const ds=lim((gr.s-gr.ultimoS)*gr.d,0,.2);
    gr.ultimoS=gr.s;
    gr.ritmo+=ds/falcata;
    fase=gr.ritmo%1;
    const e=-gr.d*gr.eq, reazione=gr.spinta;
    const carico=Math.sin(PI2*(fase-.035))*marcia;
    const passo=Math.cos(PI2*(fase-.035))*marcia;
    const sforzo=lim(Math.abs(reazione)*3.2+Math.abs(gr.ev)*.29,0,1);
    // Una perdita di equilibrio apre le braccia di scatto. Tornano
    // all'altezza del petto solo dopo aver recuperato l'appoggio.
    const allarme=liscio(lim((sforzo-.24)/.58,0,1));
    gr.recupero+=(allarme-gr.recupero)*(1-Math.exp(-dt*(allarme>gr.recupero?12:2.8)));
    const t=CO.tang(gr.q,gr.s), pe=lim(t.y/Math.max(.2,Math.hypot(t.x,t.z))*gr.d,-.55,.55);
    const cede=gr.recupero;
    campiona('fermo_e',tC,o);
    o.p.set(.047*carico+.44*e,.866+.033*carico*carico-.055*cede-.025*corsa,-.035);
    ruota(o,IX.spine_01,qc.setFromEuler(E.set(.13+.12*cede,.15*passo,-1.15*e-.08*carico)));
    ruota(o,IX.spine_03,qc.setFromEuler(E.set(-.04,-.045*passo,.55*reazione)));
    ruota(o,IX.neck_01,qc.setFromEuler(E.set(.21-.23*pe-.14*cede,-.08*passo,.44*e)));
    giunti(o);
    for(const l of ['l','r']){
      const s=l==='l'?1:-1, piede=IX['foot_'+l], f=(fase+(s<0?.5:0))%1;
      const appoggio=.53-.13*corsa, aria=lim((f-appoggio)/(1-appoggio),0,1);
      const alza=Math.sin(Math.PI*aria)**2;
      const offset=falcata*(appoggio*.5-f+liscio(aria));
      const z=offset*marcia+s*.15*(1-marcia);
      const punto=loc(CO.punto(gr.q,gr.s+gr.d*z));
      // Il piede libero passa accanto alla caviglia portante, poi si
      // riallinea prima di ridiscendere. Non allargare le due ginocchia.
      punto.x=lim(punto.x,-.075,.075)+s*(.012+.085*alza*marcia);
      punto.y=lim(punto.y+gr.q.r,-.17,.17)+.078+(.105+.08*corsa)*alza*marcia;
      arto(o,IX['thigh_'+l],IX['calf_'+l],piede,punto,V(s*.17,0,1));
      const tangente=CO.tang(gr.q,gr.s+gr.d*z).multiplyScalar(gr.d).applyAxisAngle(SU,-yaw);
      orienta(o,piede,MANI[l].pi,V(s*.06,lim(tangente.y-.25*alza*marcia,-.52,.46),1),SU,.94);
      giunti(o);
    }
    // Alternanza di gomito raccolto e braccio disteso. Il polso descrive
    // un arco in profondità, con una risposta più rapida sul lato caricato.
    const scambio=marcia*Math.sin(PI2*gr.ritmo*.31+.8)+(1-marcia)*.15*Math.sin(tC*1.65);
    for(const l of ['l','r']){
      const s=l==='l'?1:-1, carica=s*lim(reazione+.115*gr.comando,-.34,.34);
      const chiude=lim(.5+.32*s*passo+.25*s*scambio-.9*carica,0,1);
      const quota=-.62+.23*marcia+.40*cede+carica*2.35+s*(.25*scambio+.21*carico);
      const a=tira(gr.h[l],quota,carica>0?13:9,dt);
      const azimut=.10+.85*chiude-.15*cede;
      const r=.51-.125*chiude+.029*cede;
      const dir=V(s*Math.cos(a)*Math.cos(azimut),Math.sin(a),Math.cos(a)*Math.sin(azimut));
      ruota(o,IX['clavicle_'+l],qc.setFromEuler(E.set(0,-s*.16*chiude,s*.20*a)));
      giunti(o);
      const spalla=IX['upperarm_'+l], mano=J[spalla].clone().addScaledVector(dir,r);
      arto(o,spalla,IX['lowerarm_'+l],IX['hand_'+l],mano,V(s*.32,-1,-.60));
      manoVerso(o,l,V(dir.x,a*.5+.02,dir.z+.29),V(-s*.18,-1,.12));
      dita(o,l,.22-.14*cede+.08*chiude);
      giunti(o);
    }
    if(gr.sale!==undefined&&gr.w<1){ const k=gr.w, w=Math.sin(Math.PI*Math.min(1,k*1.05)); for(const l of ['l','r']){ const s=l==='l'?1:-1; arti(o,'thigh_','calf_','foot_',l,1.1*w+(s>0?.2*w:0),-1.7*w); const L=loc(CO.punto(gr.q,gr.s+s*.2)), M=J[IX['hand_'+l]].clone(); arto(o,IX['upperarm_'+l],IX['lowerarm_'+l],IX['hand_'+l],L.lerp(M,liscio(lim((k-.62)/.38,0,1))),V(s,.2,-.6)); giunti(o); } } }
  // Proietta il bacino visivo nell'intersezione delle due sfere di
  // raggiungibilità prima di risolvere braccia e gambe.
  function caricaMani(o,mani){
    giunti(o);
    const r=.989*(rip[IX.upperarm_l].distanceTo(rip[IX.lowerarm_l])+rip[IX.lowerarm_l].distanceTo(rip[IX.hand_l]));
    const delta=V(),d=V();
    for(let i=0;i<3;i++)for(const {l,L} of mani){
      d.subVectors(L,J[IX['upperarm_'+l]]).sub(delta);
      const n=d.length();
      if(n>r)delta.addScaledVector(d,1-r/n);
    }
    // Una mano in trasferimento può essere fuori portata. Limita la
    // compensazione senza trascinare tutto il corpo dietro al polso.
    const n=delta.length();
    if(n>.15)delta.multiplyScalar((.15+.09*Math.tanh((n-.15)/.09))/n);
    o.p.add(delta);
  }
  function posaAsta(o,dt){ if(!gr?.up) return; campiona('pronto',0,o); const ph=gr.passo/.52*Math.PI, x_=a=>qc.setFromAxisAngle(V(1,0,0),a), c=Math.sin(ph); o.p.set(.012*c,.80,-.10); ruota(o,IX.spine_01,x_(-.04)); ruota(o,IX.neck_01,x_(-.30)); inclina(o,gr.up.clone().applyAxisAngle(SU,-yaw),ZERO); giunti(o);
    const mani=[];
    maniScala(dt,(l,s,x,su)=>{ const L=loc(CO.punto(gr.q,lim(x,.02,gr.q.len-.02))); L.x+=s*(gr.q.r+.022+.05*su); L.z-=.062+.05*su; L.y-=.045; mani.push({l,L,s,su}); });
    cinto(o,mani); caricaMani(o,mani);
    for(const {l,L,s,su} of mani){ arto(o,IX['upperarm_'+l],IX['lowerarm_'+l],IX['hand_'+l],L,V(s*.72,-1,-.12)); giunti(o); const av=J[IX['hand_'+l]].clone().sub(J[IX['lowerarm_'+l]]).normalize(); orienta(o,IX['hand_'+l],MANI[l].q,av.multiplyScalar(.75).add(V(-s*.10,.05,.80)),V(-s,0,.12)); dita(o,l,1.10-.65*su); }
    for(const l of ['l','r']){ const s=l==='l'?1:-1, k=.5+.5*c, w=CO.punto(gr.q,Math.min(gr.q.len,gr.s+1.56+.20*(1-k)+(s>0?.05:-.05))), L=loc(w); L.x+=s*(.045+gr.q.r); L.z-=.04; L.y+=.05; arto(o,IX['thigh_'+l],IX['calf_'+l],IX['foot_'+l],L,V(s*.85,.15,1)); orienta(o,IX['foot_'+l],MANI[l].pi,V(-s*.10,-.55,1),SU,.8); giunti(o); } }
  // ---------------------------------------------------------------- animazione
  // ---- braccia di chi corre. Le riprese di corsa tenevano le mani avanti al petto in modo diverso fra destra e sinistra e non portavano mai un braccio davanti: qui si guidano
  // direttamente gli angoli di spalla e gomito, legati alla fase della falcata (braccio opposto alla gamba) e alla velocita'. La camminata resta quella della ripresa
  const FB=.42, BC={t:0,w:0,p:posa(),q:new THREE.Quaternion(),h:new THREE.Quaternion()};      /* FB: punto della falcata in cui il braccio sinistro e' tutto avanti (il ginocchio destro e' al massimo) */
  function braccia(o,v,dt,peso){ BC.w+=lim(liscio(lim((v-1.7)/1.3,0,1))-BC.w,-dt*2.6,dt*3.4); const w=liscio(BC.w)*peso; if(w<=0&&v<=1.6) return; BC.t+=dt;      /* il peso sale e scende con calma, anche quando la velocita' cambia di colpo */ const R=Math.PI/180, k1=liscio(lim((v-3.4)/1.6,0,1)), k2=liscio(lim((v-5)/1.9,0,1)), tra=(a,b,c)=>a+(b-a)*k1+(c-b)*k2, x_=V(1,0,0), y_=V(0,1,0);
    const T=new THREE.Quaternion().fromArray(o.D,IX.spine_03*4), su=V(0,1,0).applyQuaternion(T), chino=lim(Math.atan2(su.z,su.y),-.2,.7);      /* quanto il torace pende in avanti: gli angoli della spalla seguono in buona parte la verticale */
    /* sotto resta il braccio della camminata, non quello delle corse riprese: il gomito si piega una volta sola, col suo tempo */
    campiona('cammina',fase*MOV.cammina.d,BC.p); const cam_=liscio(lim((v-1.6)/.4,0,1))*(atter?.T?liscio(lim(atter.t/atter.T,0,1)):1), Tc=new THREE.Quaternion().fromArray(BC.p.D,IX.spine_03*4).invert().premultiply(T), base_c=new Map(); for(const A of VI.ARTI) if(A.t==='b') for(const i of [A.cl,A.a,A.b,A.c]){ const q=new THREE.Quaternion().fromArray(o.D,i*4), c=new THREE.Quaternion().fromArray(BC.p.D,i*4).premultiply(Tc); if(q.dot(c)<0) c.set(-c.x,-c.y,-c.z,-c.w); base_c.set(i,q.slerp(c,cam_)); }
    const metti=(i,q,k)=>{ const b=base_c.get(i); if(b.dot(q)<0) q.set(-q.x,-q.y,-q.z,-q.w); const n=b.clone().slerp(q,k); qa.fromArray(o.D,i*4); ruota(o,i,n.multiply(qa.invert())); };
    for(const A of VI.ARTI){ if(A.t!=='b') continue; const s=A.s, l=A.l, t=BC.t, var_=1+.05*Math.sin(t*1.9+s*2)+.035*Math.sin(t*3.1+s), ph=PI2*(fase-FB)+(s>0?0:Math.PI)+.05*Math.sin(t*1.3+s);      /* mai due passi identici, e il destro un filo diverso dal sinistro */
      const x=ph+.16*Math.sin(ph), q=.5+.5*Math.cos(x), xf=x-.45, qf=.5+.5*Math.cos(xf);      /* indietro si spinge con decisione; avambraccio e mano seguono con un po' di ritardo */
      const av=tra(17,27,46)+3*passeggio.agio, ind=tra(-40,-50,-60)-6*passeggio.agio, c=(av+ind)/2, mz=(av-ind)/2*var_*(s>0?1:.95)*(1+.12*Math.max(0,piega));
      const fl=(c+mz*(2*q-1))*R+chino*.72, ab=(tra(10,9,8)+3*(1-q)+Math.max(0,s*pend.z)*50)*R, rot=(2+tra(20,22,24)*q*q)*R;      /* davanti le mani vengono un poco verso il petto, dietro il gomito si scosta appena */
      // Al passo normale il gomito si apre dietro e torna a piegarsi
      // davanti. Abbassare il tono del braccio non ne spegne l'oscillazione.
      const gom=(tra(86,90,92)-passeggio.agio*39+(tra(14,16,20)+10*passeggio.agio)*qf-tra(8,14,24)*Math.pow(Math.max(0,Math.sin(xf)),2)+2*Math.sin(t*.9+s*1.6))*R;      /* si chiude salendo davanti, si apre passando in basso verso dietro */
      const u=V(s*Math.sin(ab),-Math.cos(ab)*Math.cos(fl),Math.cos(ab)*Math.sin(fl)), p=V(0,Math.sin(fl),Math.cos(fl)).addScaledVector(u,-V(0,Math.sin(fl),Math.cos(fl)).dot(u)).normalize(), m=V().crossVectors(u,p); if(m.x*s>0) m.negate();
      p.multiplyScalar(Math.cos(rot)).addScaledVector(m,Math.sin(rot)); const f=u.clone().multiplyScalar(Math.cos(gom)).addScaledVector(p,Math.sin(gom)), n=V().crossVectors(u,f).normalize();
      const Du=base(u,n).multiply(A.Bu).premultiply(T), Df=base(f,n).multiply(A.Bf).premultiply(T), Dh=Df.clone().multiply(qc.setFromAxisAngle(A.f0,A.neu)).multiply(qb.setFromAxisAngle(A.lat,-s*(3+6*Math.sin(x-.9))*R));
      const Dc=T.clone().multiply(qc.setFromAxisAngle(y_,-s*tra(3,4,6)*(2*q-1)*R)), M=MNI[l], D0=DITA[l].map(i=>new THREE.Quaternion().fromArray(o.D,i*4));      /* la spalla accompagna il braccio, bassa e sciolta */
      metti(A.cl,Dc,w*.8); metti(A.a,Du,w); metti(A.b,Df,w); metti(A.c,Dh,w);
      // mani morbide, semichiuse
      const H=BC.h.fromArray(o.D,A.c*4), piu=.04*Math.sin(x-1.2)+.08*k2; DN.forEach((d,i)=>{ let tot=0; for(let j=1;j<4;j++){ const id=IX[d+'_0'+j+'_'+l]; if(d==='thumb') BC.q.copy(M.pol[j>1?1:0]).slerp(M.pol[j>1?3:2],.55+piu); else { tot+=[0,.72,1.2,.7][j]*(.72+i*.04+piu); BC.q.setFromAxisAngle(M.ac,tot*M.ch).multiply(M.ven[i]); } const n_=H.clone().multiply(BC.q), e=DITA[l].indexOf(id); qa.copy(D0[e]); if(qa.dot(n_)<0) n_.set(-n_.x,-n_.y,-n_.z,-n_.w); qa.slerp(n_,w).toArray(o.D,id*4); } }); } }
  const VE=creaVesti(), vA_=V(), vB_=V(), vC_=V(), BRV=[V(),V()], _vN=V(); let pendV=0, carS=0; const ANC={}, Sp=posa(), D_=posa(), pp=V(), pv=V(), pend=V(), E=new THREE.Euler(); let bracciata=0, py=0, qk=0, qv=0, vPo=0, sprW=0; const Cq=posa(); function anima(dt,m0){ const fps1=1; let o=A; bacino+=(0-bacino)*Math.min(1,dt*8);
    { const vu=quatto&&(st==='terra')?1:0; if(st!=='terra'){ qk=0; qv=0; } else { qv+=((vu-qk)*110-qv*20)*dt; qk=lim(qk+qv*dt,0,1); if(vu===0&&qk<.004) qk=0; } }      /* ci si abbassa e ci si rialza in circa un terzo di secondo, con un filo d'inerzia */
    if(st==='terra') vPo+=(velo-vPo)*Math.min(1,dt*13); else { vPo=velo; sprW=velo>5.4?1:0; }      /* la posa segue la velocita' con un filo di ritardo: niente scatti quando si preme o si lascia Corri */
    if(st==='terra'){ if(qk>0){ campiona('quatto',tC,Cq); if(velo>.05){ if(quatto) fase=(fase+velo*dt/(MOV.quatto_va.v*MOV.quatto_va.d*1.6))%1; campiona('quatto_va',fase*MOV.quatto_va.d,B); mescola(Cq,B,liscio(lim((velo-.05)/.5,0,1))); } }
      if(qk>=.996) copia(Cq,A); else { // passo, corsetta e corsa sono tre riprese di persone vere con lo stesso piede avanti: si sfumano fra loro e la falcata segue la velocita'
        const v=vPo, c1=MOV.cammina,c2=MOV.corsetta,c3=MOV.corre, L1=c1.v*c1.d,L2=c2.v*c2.d,L3=c3.v*c3.d; let L; if(v<1.6) L=L1*lim(Math.pow(v/1.3,.45),.6,1.12); else if(v<3.4){ const w=(v-1.6)/1.8; L=L1*1.12*(1-w)+L2*w; } else L=L2+(Math.max(L3,L2)*Math.pow(v/4,.62)-L2)*lim((v-3.4)/.6,0,1)+.55*lim((v-5.25)/1.9,0,1); if(!quatto&&!carica?.corsa&&!(atter?.T&&!atter.fermo&&atter.t<atter.T*.6)) { if(sv){ /* le gambe si accordano all'appoggio: il piede esterno tocca davanti e finisce dietro, a spingere */ const u=sv.fr&&sv.fine===undefined?.12:lim(sv.fr?1-(sv.fine-sv.t)/.16:sv.t/TSV,0,1), v_=(sv.l==='r'?.48:.98)+.30*u; let d=(v_-fase)%1; if(d>.5) d-=1; if(d<-.5) d+=1; fase=(fase+d*Math.min(1,dt*20)+1)%1; } else fase=(fase+velo*dt/L*(aspetta?1.45:1))%1; } const corsa=liscio(lim((v-1.6)/1.5,0,1));
        campiona('cammina',fasePasso(fase,corsa,'cammina')*c1.d,A);
        if(corsa>0){ campiona('corsetta',fasePasso(fase,corsa-1,'cammina')*c2.d,B); mescola(A,B,corsa); }
        if(v>3.6){ campiona('corre',fase*c3.d,B); mescola(A,B,liscio(lim((v-3.6)/1.6,0,1))); } const vuole=sale_<.3&&(velo>5.4||scT>0&&velo>1.4)?1:0; sprW=lim(sprW+lim(vuole-sprW,-dt*3.2,dt*4.2),0,1); const sprint=liscio(sprW); if(sprint>0){ const c4=MOV.scatta; campiona('scatta',(fase+.917)%1*c4.d,B); // lo scatto: busto piu' aperto, sguardo avanti, gomiti chiusi e braccia che spingono in grande
          const x_=a=>qc.setFromAxisAngle(V(1,0,0),a); ruota(B,IX.spine_01,x_(-.13)); ruota(B,IX.spine_03,x_(-.09)); ruota(B,IX.neck_01,x_(-.20)); giunti(B); { // le spalle restano in piano: via quasi tutto il rollio, e la torsione si dimezza
            const rol=()=>{ const a=J[IX.upperarm_l], b=J[IX.upperarm_r]; return Math.atan2(a.y-b.y,Math.hypot(a.x-b.x,a.z-b.z)); }, y_=a=>qc.setFromAxisAngle(V(0,1,0),a), z_=a=>qc.setFromAxisAngle(V(0,0,1),a); for(let q=0;q<2;q++){ const r=rol(); ruota(B,IX.spine_01,z_(-r*.42)); ruota(B,IX.spine_03,z_(-r*.42)); giunti(B); const s1=J[IX.spine_01], nk=J[IX.neck_01], psi=Math.atan2(nk.x-s1.x,Math.max(.12,nk.z-s1.z)); /* il busto e' inclinato: torcendosi porterebbe la testa da un lato all'altro */ ruota(B,IX.spine_01,y_(-psi*.8)); giunti(B); } { const g=V(0,0,1).applyQuaternion(qa.fromArray(B.D,IX.head*4)); ruota(B,IX.neck_01,y_(-Math.atan2(g.x,g.z)*.9)); giunti(B); /* gli occhi restano sulla strada */ } const h=J[IX.head], n=J[IX.neck_01]; ruota(B,IX.neck_01,qc.setFromAxisAngle(V(0,0,1),Math.atan2(h.x-n.x,h.y-n.y)*.8)); giunti(B); }
          for(const l of ['l','r']){ const z=J[IX['calf_'+l]].z-J[IX['thigh_'+l]].z; if(z>.04){ const q=z-.04; ruota(B,IX['thigh_'+l],x_(-q*q/(q+.12)*.46)); } } mescola(A,B,sprint); }
        const fe=lim(1-v/.7,0,1); if(AT.ge&&(fe<.97||quatto)){ copia(U,Re); AT.re=RE; AT.ge=null; } if(fe>0){ campiona('fermo_e',tC,B); if(!quatto) viveFermo(B,dt,fe); mescola(A,B,liscio(fe)); } else AT.nuovo=true; if(qk>0) mescola(A,Cq,qk); }    if(qk<.996) braccia(A,vPo,dt,(1-qk)*(1-.13*passeggio.agio)*(atter?.T?.5+.5*liscio(lim(atter.t/atter.T,0,1)):1));   /* in velocita' si appoggia un piede e si prosegue */ if(Math.abs(piega)>.01&&!quatto){ qc.setFromAxisAngle(V(1,0,0),piega*(piega>0?.40:.32)); for(let i=0;i<NB;i++) if(i!==IX.Root) qb.fromArray(A.D,i*4).premultiply(qc).toArray(A.D,i*4); ruota(A,IX.neck_01,qc.setFromAxisAngle(V(1,0,0),-piega*.25)); A.p.y-=Math.abs(piega)*.05; }
        if(!regia)postura(A,vPo,(1-qk)*(atter?.T?liscio(lim(atter.t/atter.T,0,1)):1));
        if(!regia&&!coccola) caricaPasso(A,vPo,(1-qk)*(1-lim(sale_*2,0,1))*(1-svPeso())*(carica?0:1)*(atter?.T?liscio(lim(atter.t/atter.T,0,1)):1),dt);
        if(velo>4.5){ giunti(A); avanti=J[IX.foot_l].z>J[IX.foot_r].z?1:-1; } if(velo<2||sale_>.12) aiutaPiedi(A,dt); ripresa(A,dt); if(coccola?.k>0) carezza(A); if(Math.abs(giu_)>.004) molleggia(A,giu_); }
    else if(st==='aria'&&stacco?.corsa&&!tufC){ // la cattura, stesa sulla durata vera del volo
      imp=impatto(); const oz=Math.hypot(vel.x,vel.z); uB=Math.max(uB,lim(tS/Math.max(.2,tS+imp),0,1)); campionaSalto('salto_c',.15+.55*Math.pow(uB,1.12),A,stacco.ribalta); A.p.y=1-.06*uB; const ca=lim((-vel.y-9.5)/7,0,1)*(1-lim(1-imp/.30,0,1)); if(ca>0){ campiona('aria',tC*1.7,B); mescola(A,B,ca*.6); } BC.w=forzaBalzo(oz); mulina(A,oz,dt); tendi(A,oz,dt); }
    else if(st==='aria'){ // la ripresa del salto e' una sola, dallo stacco all'appoggio: il fotogramma si sceglie sapendo quando si tocchera' terra
      imp=impatto(); const oz=Math.hypot(vel.x,vel.z), sl=lim((oz-1)/1.6,0,1), su_=Math.min(.47,(stacco?.nome==='salto_c'?stacco.t:.17)+tS*.95), gi_=.755-imp*.92, t=Math.max(su_,Math.min(.755,gi_)); campionaSalto('salto_c',t,A,stacco?.ribalta); const vic=liscio(lim(1-imp/.20,0,1)); A.p.y=.95+(A.p.y-.95)*vic; if(sl<1){ const inizio=stacco?.nome==='salta'?stacco.t:.1;
        campionaSalto('salta',tS<.30&&vel.y>-2?inizio+(.45-inizio)*tS/.30:.45+.05*Math.sin(tC*4),B,stacco?.ribalta); const L=imp<.34?liscio(1-imp/.34):0; if(L>0){ campiona('atterra',0,D_); mescola(B,D_,L); } mescola(A,B,1-sl); } const ca=lim((-vel.y-8)/8,0,1)*(1-lim(1-imp/.30,0,1)); if(ca>0){ campiona('aria',tC*1.7,B); mescola(A,B,ca*.6); } if(stacco&&!tufC) balzoCorsa(A,oz); else { posaBalzo(A,oz); disegnaVolo(A); } BC.w=forzaBalzo(oz); mulina(A,oz,dt); tendi(A,oz,dt); if(tufC) tuffetto(A); }
    else if(st==='rotola') { campiona('rotola',.06+(tS+capT)*VR,A); const k=1-liscio(lim((tS-.12)/.16,0,1)); if(k>0) molleggia(A,Math.max(0,giu_)*1.5*k); } else if(st==='atterra'){ campiona('atterra',.02+tS*1.32,A); const kk=atter?.k??1; if(kk<1){ campiona('fermo_e',tC,B); mescola(A,B,(1-kk)*liscio(lim(tS/.12,0,1))); } } else if(st==='caduto') campiona('atterra',.05,A);
    else if(st==='issa') posaIssa(A); else if(st==='scavalca') posaScavalca(A);
    else if(st==='acqua'){
      // Integra il ritmo: cambiando velocita' non si salta a un'altra bracciata.
      bracciata=(bracciata+dt*ritmoNuoto(velo))%MOV.nuota.d;
      const peso=pesoNuoto(velo);
      if(peso===1) campiona('nuota',bracciata,A);
      else {
        campiona('galleggia',tC,A);
        if(peso>0){ campiona('nuota',bracciata,B); mescola(A,B,peso); }
      }
    }
    else if(st==='tuffo'){ campiona('aria',tC,A); const q=lim(tS/tuf.T,0,1); giroCorpo(A,lim(q*1.25,0,1)*Math.PI*(tuf.ac?.88:1)-(tuf.ac?0:-lim((q-.72)/.28,0,1)*Math.PI*.45)); for(const l of ['l','r']){ const s=l==='l'?1:-1; giunti(A); const c=J[IX['upperarm_'+l]]; const up=V(0,1,0).applyQuaternion(qa.fromArray(A.D,IX.spine_03*4)); const la=V(s,0,0); arto(A,IX['upperarm_'+l],IX['lowerarm_'+l],IX['hand_'+l],c.clone().addScaledVector(la,.62-(tuf.ac?.45*q:0)).addScaledVector(up,.18+(tuf.ac?.5*q:0)),V(0,-1,0)); } }
    else if(st==='fieno'){ campiona('dorme',0,A); }
    else if(st==='parete') posaParete(A,dt); else if(st==='corda') posaCorda(A,dt); else if(st==='filo') posaFilo(A,dt); else if(st==='asta') posaAsta(A,dt); else if(st==='scala') SA.posa(A);
    if((st==='parete'||st==='corda'||st==='asta'||st==='scala')&&!(st==='scala'&&SA.stato?.esce)) vive(A,dt); else { VV.f=0; VV.k=0; }
    { // il peso: ci si piega in curva e in accelerazione, con ritardo
      const vx=(pos.x-pp.x)/Math.max(dt,1e-3), vz=(pos.z-pp.z)/Math.max(dt,1e-3); pp.copy(pos); const c=Math.cos(yaw), s=Math.sin(yaw), av=(vx-pv.x)/Math.max(dt,1e-3)*s+(vz-pv.z)/Math.max(dt,1e-3)*c; pv.set(vx,0,vz); const wy=ang(yaw-py)/Math.max(dt,1e-3); py=yaw; const su_=st==='terra'?1:0; const fre=liscio(lim((velo-1.2)/2,0,1)), w=svPeso(); pend.x+=((av<0?lim(av*.017*(sv?1:.5),sv?.fr?-.25:-.17,0):lim(av*.006,0,.07)+(sv&&!sv.fr&&sv.sp?.11*sv.k*w:0))*su_-pend.x)*Math.min(1,dt*(sv?14:6));
      // il peso cade verso l'interno prima ancora di girare, e tornando dritti passa appena dall'altra parte
      const zT=lim(-wy*velo*.0072*fre-(sv&&!sv.fr?sv.s*.12*sv.k*w:0)-(sv?.fr&&sv.fine!==undefined?sv.s*.08*sv.k:0),-.19,.19)*su_; for(let i=0;i<2;i++){ const d=dt*.5; pendV+=((zT-pend.z)*190-pendV*19)*d; pend.z+=pendV*d; }
      if(Math.abs(pend.x)+Math.abs(pend.z)>.004){ qc.setFromEuler(E.set(pend.x,0,pend.z)); A.p.applyQuaternion(qc); for(let i=0;i<NB;i++) qb.fromArray(A.D,i*4).premultiply(qc).toArray(A.D,i*4); qc.setFromEuler(E.set(-pend.x*.6,0,-pend.z*.7)); ruota(A,IX.neck_01,qc); }
      if(!su_||m0<=.05) eMu=0; if(su_&&!regia) precede(A,dt); }
    // la spallata: il busto gira e si piega dalla parte dell'urto, un braccio si alza a farsi largo, poi tutto torna
    if(spal){ spal.t+=dt; const T=.62, q=spal.t/T; if(q>=1||st!=='terra') spal=null; else { const w=liscio(lim(q/.24,0,1))*(1-liscio(lim((q-.36)/.64,0,1)))*spal.k, s=spal.s; for(const [o,a] of [['spine_01',.30],['spine_02',.22]]){ qc.setFromEuler(E.set(-.16*w*spal.f,-s*a*w,s*.13*w)); ruota(A,IX[o],qc); } qc.setFromEuler(E.set(0,s*.35*w,0)); ruota(A,IX.neck_01,qc); giunti(A); const l=s>0?'l':'r', c=J[IX['upperarm_'+l]], h=J[IX['hand_'+l]].clone().lerp(V(c.x+s*.10,c.y-.16,c.z+.36),Math.min(1,w*1.1)); copia(A,Sp); arto(A,IX['upperarm_'+l],IX['lowerarm_'+l],IX['hand_'+l],h,V(s,-.5,-.2)); mescola(A,Sp,1-Math.min(1,w*1.6)); } }
    /* dopo un salto, una capriola o una scalata la sporta e' fuori posto: appena si ferma la sistema */ AT.tr=(AT.tr??3)-dt; if(st==='terra'||st==='acqua'){ AT.vo=0; if(st==='acqua') AT.vuoi=false; } else if((AT.vo=(AT.vo||0)+dt)>.45&&AT.tr<0) AT.vuoi=true;
    if(st!=='terra'){ AT.nuovo=true; AT.ge=null; AT.re=0; } else if(AT.re>0){ AT.re-=dt; const k=liscio(lim(AT.re/RE,0,1)); versoG(A,BR.l,k,Re); versoG(A,BR.r,k,Re); }      /* si parte nel mezzo di un gesto: le gambe vanno subito, le braccia si sciolgono con calma */
    regia?.posa?.(A,dt,ARTI);
    if(sf>0){
      mescola(A,Z,liscio(sf/sf0));
      if(st==='corda'&&gr?.presaBarra){
        // Chiudi la presa prima che si esaurisca la sfumatura del salto.
        const {M,u}=gr.presaBarra;
        copia(A,Ge);bracciaAppese(Ge,M,u,true);
        const w=liscio(lim(tS/.085,0,1));
        versoG(A,BR.l,w);versoG(A,BR.r,w);
      }
    }
    if(st==='scavalca') contattiScavalca(A,dt);
    if((st==='terra'||st==='atterra')&&!regia) piatti(A,dt);
    fiato(dt); if(st==='terra') respiraA(A);
    // In una scena recitata mani e sguardo sono della regia.
    if(st==='terra'&&!regia) ambiente(A,dt,m0);
    else interrompiPasseggio();
    if(!senzaV&&!regia?.recitata) /* le scene recitate stanno gia' nei limiti (generatore/scene/controllo_mani.py) e le mani devono restare dove tengono penna e diario */ VI.applica(A,dt,false,st==='corda'||st==='asta'||st==='parete'||st==='issa'); copia(A,U);
    // il carico pende a sinistra: il busto si inclina appena dall'altra parte
    { const pesa=Math.min(1,Math.max(0,sporta?.pieno??0)); if(pesa>.01&&!regia&&(st==='terra'||st==='aria')){ ruota(A,IX.spine_01,qc.setFromAxisAngle(V(0,0,1),.042*pesa)); ruota(A,IX.neck_01,qc.setFromAxisAngle(V(0,0,1),-.026*pesa)); } }
    if(sporta?.gr.visible&&!regia?.posa) scansa(dt);      /* nelle scene recitate le mani stanno dove le mette la recita */
    F.matrici(tex.image.data,0,A.D,0,A.p.x,A.p.y,A.p.z,F.sch.uomo.rip,Tmp,F.sch.uomo.nodi); tex.needsUpdate=true; giunti(A); ['thigh_l','calf_l','thigh_r','calf_r'].forEach((n,i)=>VESTI.uVeL.value[i].copy(J[IX[n]])); VE.aggiorna(dt,mon(J[IX.pelvis],vA_),mon(J[IX.head],vB_),yaw,(J[IX.calf_l].z-J[IX.calf_r].z)/.42,st==='terra'?velo:st==='aria'?4:0,['l','r'].map((l,i)=>mon(vC_.copy(J[IX['lowerarm_'+l]]).lerp(J[IX['hand_'+l]],.45),BRV[i]))); VEL[0].set([pos.x,pos.y,pos.z,yaw]); if(penna){ const g=penna.g, f=penna.fissa; g.visible=true; if(f){ mon(f.p,g.position); g.quaternion.copy(f.q); } else { qa.fromArray(A.D,IX.pelvis*4); mon(vC_.copy(PEN_P).applyQuaternion(qa).add(J[IX.pelvis]),g.position); g.quaternion.copy(qa).multiply(PEN_Q); } g.quaternion.premultiply(qc.setFromAxisAngle(SU,yaw)); } if(sporta&&AT.ge?.n!=='tracolla') sporta.alza=0; sporta?.aggiorna(dt,tex.image.data,pos,yaw,corsa?carico_:0); cintura?.aggiorna(tex.image.data,pos,yaw);
    { const con=gente.FISSI?.find(q=>q.ascolta); volto(dt,{st,y:pos.y,velo,velY:vel.y,spallata:spal?1:0,cima:belT>0,ascolta:!!con,parla:!!con&&con.diceT<=0,mosso:pos.distanceToSquared(VOLTOp)>1e-6}); const pv=posaViso??regia?.viso; if(pv){ VEL[5].set(pv.slice(0,4)); VEL[6].set(pv.slice(4,8)); } VOLTOp.copy(pos); } }
  // ---- fermo ma vivo: il peso passa da una gamba all'altra, il bacino lo segue e il busto compensa, il piede scarico si riposiziona con un passetto,
  // le braccia pendono e arrivano in ritardo; ogni tanto uno sguardo in giro o un gesto. Molle smorzate: nessuno scatto e mai due volte lo stesso giro
  const m_=(x=0)=>({x,v:0}), tira=(q,a,w,dt)=>{ q.v+=((a-q.x)*w*w-2*w*q.v)*dt; q.x+=q.v*dt; return q.x; }, fra_=(a,b)=>a+Math.random()*(b-a);
  const AT={nuovo:true,t:0,lato:1,peso:m_(),gira:m_(),capo:m_(),mento:m_(),bl:m_(),br:m_(),al:m_(),ar:m_(),spa:m_(),pie:{l:{x:0,z:0,a:0,b:0,q:1},r:{x:0,z:0,a:0,b:0,q:1}},aP:0,aG:0,tP:1.1,tS:2.4,tG:fra_(7,11),aC:0,aM:0,ge:null,ult:''}, Ge=posa(), Re=posa(), RE=.46;
  const GESTI={orizzonte:[4.4,5.4],manica:[3.2,4.2],collo:[2.8,3.8],cinta:[3.4,4.4],guarda:[4.2,5.6],braccia:[6,10],tracolla:[2.5,3.1],spalle:[1.5,1.8],polso:[3.8,5]}, BRA=l=>['clavicle_','upperarm_','lowerarm_','hand_'].map(q=>IX[q+l]).concat(DITA[l]);
  const DITA={l:[],r:[]}; for(const n in IX) if(/^(index|middle|ring|pinky|thumb)/.test(n)) DITA[n.slice(-1)].push(IX[n]); const BR={l:BRA('l'),r:BRA('r')};
  const versoG=(o,L,k,G=Ge)=>{ const c=qe.fromArray(G.D,IX.spine_03*4).invert().premultiply(qa.fromArray(o.D,IX.spine_03*4)); /* il gesto si porta nel busto di adesso: spalle e braccia restano attaccate al torace che gira */ for(const i of L){ qa.fromArray(o.D,i*4); qb.fromArray(G.D,i*4).premultiply(c); if(qa.dot(qb)<0) qb.set(-qb.x,-qb.y,-qb.z,-qb.w); qa.slerp(qb,i===IX.clavicle_l||i===IX.clavicle_r?k*.45:k).toArray(o.D,i*4); } }, qe=new THREE.Quaternion();
  // le mani: ogni dito ha la sua molla e la sua chiusura (0 tesa, 1 pugno); le due mani scelgono per conto loro
  const POSE=[[.34,.44,.52,.58,.30],[.42,.52,.60,.66,.36],[.26,.36,.45,.52,.24],[.56,.66,.73,.78,.42],[1.12,1.16,1.18,1.20,1]], PUGNO=4, SCELTA=[0,0,0,1,1,1,2,2,3,3,4], DN=['index','middle','ring','pinky','thumb'], MNI={};
  for(const l of ['l','r']){ const r=n=>rip[IX[n+'_'+l]], dif=(a,b)=>V().subVectors(r(a),r(b)).normalize(), ch=l==='l'?-1:1, ac=dif('index_01','pinky_01'), dm=dif('middle_02','middle_01'), pn=V().crossVectors(ac,dm).normalize(), pia=v=>v.addScaledVector(pn,-v.dot(pn)).normalize(), me_=pia(dm.clone());
    const ven=['index','middle','ring','pinky'].map(d=>{ const v=pia(dif(d+'_02',d+'_01')); return new THREE.Quaternion().setFromAxisAngle(pn,Math.atan2(V().crossVectors(v,me_).dot(pn),v.dot(me_))*.8); });
    const giu=V().crossVectors(ac.clone().multiplyScalar(ch),dm), t1=dif('thumb_02','thumb_01'), t2=dif('thumb_03','thumb_02'), verso=(t,a,b,c,k)=>{ const m=V().addScaledVector(dm,a).addScaledVector(ac,b).addScaledVector(giu,c).normalize(); return new THREE.Quaternion().setFromUnitVectors(t,t.clone().multiplyScalar(1-k).addScaledVector(m,k).normalize()); };
    MNI[l]={ac,ch,ven,sg:l==='l'?1:-1,pol:[verso(t1,.92,.26,.34,.74),verso(t2,.97,.08,.24,.62),verso(t1,.80,.10,.72,.62),verso(t2,.75,-.25,.75,.72)],x:DN.map((_,i)=>m_(POSE[l==='l'?0:1][i])),a:POSE[l==='l'?0:1].slice(),t:fra_(.4,2),px:m_(),py:m_(),pz:m_(),ap:[0,0,0],ult:l==='l'?0:1}; }
  // orienta la mano: dita lungo d, palmo verso p
  const base_=(d,n)=>{ const y=V().crossVectors(n,d).normalize(), z=V().crossVectors(d,y).normalize(); return new THREE.Matrix4().makeBasis(d,y,z); };
  for(const l of ['l','r']){ const r=n=>rip[IX[n+'_'+l]], a=V().subVectors(r('middle_01'),r('hand')).normalize(), b=V().subVectors(r('index_01'),r('pinky_01')); MNI[l].b0=base_(a,V().crossVectors(b,a).multiplyScalar(l==='r'?1:-1).normalize()).transpose(); }
  // il braccio sinistro e la sporta: l'avambraccio la spinge finche' c'e' spazio, poi e' il braccio che si apre e le gira attorno
  const SB={a:0,v:0,q:new THREE.Quaternion(),m:new THREE.Quaternion(),fuori:V(.8,0,-.6),lato:V(.6,0,.8)};
  function scansa(dt){ const sa=sporta.sacca, pi=Math.min(1,Math.max(0,sporta.pieno)); giunti(A); SB.q.copy(sa.quaternion); const n=SB.fuori.set(.8,0,-.6).applyQuaternion(SB.q), t=SB.lato.set(.6,0,.8).applyQuaternion(SB.q), su=V(0,1,0).applyQuaternion(SB.q), c=V(.004,-.150,0).applyQuaternion(SB.q).add(sa.position);
    const sp=J[IX.upperarm_l], go=J[IX.lowerarm_l], ma=J[IX.hand_l], pu=[], an=.040+.040*pi; let vuole=0; for(const [k,r] of [[.25,.056],[.5,.054],[.75,.050],[1,.046],[1.28,.044]]){ const q=go.clone().lerp(ma,k), d=q.clone().sub(c), x=d.dot(t)/.175, y=d.dot(su)/.215, e=x*x+y*y, h=d.dot(n); if(e<1&&h>-.10){ const pen=(an*Math.sqrt(1-e)+r-h)*Math.min(1,(1-e)*2.5); if(pen>0) vuole=Math.max(vuole,pen/Math.max(.30,q.distanceTo(sp))); } }
    const mani=st==='terra'||st==='aria'||st==='acqua'; if(!mani) vuole=0; vuole=Math.min(vuole,.55); /* si apre in fretta, torna con calma */ SB.a+=(vuole-SB.a)*(1-Math.exp(-dt*(vuole>SB.a?26:7))); if(SB.a>.002){ const br=ma.clone().sub(sp).normalize(), as=br.cross(n).normalize(); if(as.lengthSq()>.5) ruota(A,IX.upperarm_l,SB.m.setFromAxisAngle(as,SB.a)); }
    // quello che spinge la sacca: tre punti lungo la coscia, in coordinate del mondo
    const cy=Math.cos(yaw), sy=Math.sin(yaw), w=(q)=>V(pos.x+q.x*cy+q.z*sy,pos.y+q.y,pos.z-q.x*sy+q.z*cy), U=sporta.urti; [.18,.42,.68].forEach((k,i)=>{ (U[i]??={}).c=w(J[IX.thigh_l].clone().lerp(J[IX.calf_l],k)); U[i].r=.118-.018*i+.02*pi; U[i].t=.72; }); (U[3]??={}).c=w(go.clone().lerp(ma,.55)); U[3].r=mani?.085+.03*pi:0; U[3].t=.75; }
  function manoVerso(o,l,d,p){ const h=IX['hand_'+l]*4, q1=new THREE.Quaternion().setFromRotationMatrix(base_(d.clone().normalize(),p.clone().normalize()).multiply(MNI[l].b0)), k=q1.clone().multiply(qe.fromArray(o.D,h).invert()); q1.toArray(o.D,h); for(const i of DITA[l]) qb.fromArray(o.D,i*4).premultiply(k).toArray(o.D,i*4); }
  function mani(o,dt,spinta){ for(const l of ['l','r']){ const m=MNI[l]; m.t-=dt; if(m.t<0){ const al_=MNI[l==='l'?'r':'l']; let n; do n=SCELTA[Math.random()*SCELTA.length|0]; while(n===m.ult||n!==PUGNO&&n===al_.ult); /* per lo piu' mani cadenti e morbide; ogni tanto un pugno, a volte tutti e due */ if(n===PUGNO&&al_.ult!==PUGNO&&Math.random()<.45) al_.t=Math.min(al_.t,.12),al_.poi=PUGNO; if(m.poi){ n=m.poi; m.poi=0; } m.ult=n; const pu=n===PUGNO, mo=pu?.35:1; m.a=POSE[n].map(v=>v+(pu?0:fra_(-.03,.03))); m.ap=[fra_(-.07,.09)*mo,fra_(-.10,.10)*mo,fra_(-.05,.05)*mo]; m.t=pu?fra_(1.6,3):fra_(4,9); }
      const h=IX['hand_'+l]; { giunti(o); const f=V().subVectors(J[h],J[IX['lowerarm_'+l]]).normalize(); f.lerp(V(0,-1,.12),.35).normalize(); manoVerso(o,l,f,V(-m.sg,-.05,-.38)); } qa.fromArray(o.D,h*4); const e=E.set(tira(m.px,m.ap[0]-spinta*.04,1.7,dt),tira(m.py,m.ap[1]*m.sg,1.5,dt),tira(m.pz,m.ap[2]*m.sg,1.6,dt)); qa.fromArray(o.D,h*4).multiply(qb.setFromEuler(e)).toArray(o.D,h*4);
      DN.forEach((d,i)=>{ const x=tira(m.x[i],m.a[i],(m.ult===PUGNO?3.2:2)-i*.12,dt)+.012*Math.sin(AT.t*(.55+i*.07)+i*.5+m.sg); if(d==='thumb'){ const y=lim(x,0,1); for(let k=1;k<4;k++){ qb.copy(m.pol[k>1?1:0]).slerp(m.pol[k>1?3:2],y); qc.copy(qa).multiply(qb).toArray(o.D,IX['thumb_0'+k+'_'+l]*4); } return; } let tot=0; for(let k=1;k<4;k++){ tot+=[0,.72,1.2,.7][k]*x; qb.setFromAxisAngle(m.ac,tot*m.ch).multiply(m.ven[i]); qc.copy(qa).multiply(qb).toArray(o.D,IX[d+'_0'+k+'_'+l]*4); } }); } }
  // Un gesto ha tempi distinti per sguardo, busto e mano. La mano segue
  // l'osso di riferimento anche mentre cambia il piede di appoggio.
  function diversivo(o,n,u,l){
    const s=l==='l'?1:-1, curva=x=>liscio(lim(x,0,1));
    const k=curva(u/.26)*curva((1-u)/.24), anticipa=curva(u/.18)*curva((1-u)/.30);
    const gira=(i,x,y,z)=>ruota(o,i,qc.setFromEuler(E.set(x,y,z)));
    if(n==='collo'){
      const lato=s*Math.sin(PI2*u);
      gira(IX.spine_03,-.065*k,0,-.045*lato*k);
      gira(IX.neck_01,.15*k,lato*.23*k,lato*.29*k);
      gira(IX.head,-.12*k,.08*k*lato,.1*lato*k);
      for(const a of [1,-1])gira(a>0?IX.clavicle_l:IX.clavicle_r,0,0,a*k*(.11-.08*lato*a));
      return;
    }
    const scruta=n==='orizzonte', volta=s*(.38-.78*curva((u-.34)/.32))*anticipa;
    gira(IX.spine_02,scruta?-.055*k:.07*k,scruta?volta*.29:-s*.12*k,0);
    gira(IX.neck_01,scruta?-.095*anticipa:.28*anticipa,scruta?volta*.58:-s*.19*k,0);
    gira(IX.head,scruta?-.04*k:.09*k,scruta?volta*.26:-s*.13*k,0);
    giunti(o);
    const altra=l==='l'?'r':'l';
    let meta;
    if(scruta){
      meta=V(s*.115,.105,.214).applyQuaternion(qa.fromArray(o.D,IX.head*4)).add(J[IX.head]);
    }else{
      const passata=.5-.5*Math.cos(PI2*lim((u-.24)/.54,0,1)*2);
      meta=J[IX['upperarm_'+altra]].clone().lerp(J[IX['lowerarm_'+altra]],.14+.52*passata);
      meta.z+=.15;meta.x+=s*.075;
    }
    copia(o,Ge);
    arto(Ge,IX['upperarm_'+l],IX['lowerarm_'+l],IX['hand_'+l],meta,scruta?V(s*.65,-.88,.18):V(s*.24,-.45,1));
    manoVerso(Ge,l,scruta?V(-s,.06,.12):V(-s,-.5,.04),scruta?V(0,-1,.1):V(0,0,-1));
    dita(Ge,l,.12);
    versoG(o,BR[l],k);
  }
  const passeggio={agio:0,capo:m_(),torace:m_(),attesa:1.35,angolo:0,mento:m_(),quota:0};
  let suK=0;      // si arrampica: chi sta sotto se ne accorge a poco a poco
  const sfioro={w:0,attivo:false,lato:0,prossimo:0,punto:V(),normale:V(),sosta:0};
  function interrompiPasseggio(){
    if(!sfioro.lato&&!passeggio.agio&&!passeggio.capo.x)return;
    Object.assign(sfioro,{w:0,attivo:false,lato:0,sosta:0,nl:null});
    Object.assign(passeggio,{agio:0,angolo:0,quota:0,attesa:1.35});
    for(const a of [passeggio.capo,passeggio.torace,passeggio.mento])a.x=a.v=0;
  }
  function ambiente(o,dt,m0){
    const a=passeggio, h=sfioro, corri=k('ShiftLeft','ShiftRight','PadCorri')||acc.corri;
    const libero=!corri&&!quatto&&!spal&&!atter&&!carica&&!casa&&!corsa&&velo<3.65&&
      !gente.FISSI?.some(p=>p.ascolta);
    const cammina=libero&&m0>.05&&velo>.45;
    a.agio+=((cammina?1:0)-a.agio)*(1-Math.exp(-dt*(cammina?4:11)));
    if(!cammina){
      a.attesa=1.35;a.angolo=a.quota=0;
    }else if((a.attesa-=dt)<=0){
      if(a.angolo){a.angolo=a.quota=0;a.attesa=fra_(1.9,4.2);}
      else{
        let vicino=5.5;
        a.angolo=fra_(.32,.62)*(Math.random()<.5?-1:1);
        a.quota=fra_(-.13,.065);
        for(const p of gente.G){
          if(!p.vis||p.spento||Math.abs(p.y-pos.y)>1.5)continue;
          const dx=p.x-pos.x,dz=p.z-pos.z,d=Math.hypot(dx,dz);
          if(d>vicino||d<1.6)continue;
          const alfa=ang(Math.atan2(dx,dz)-yaw);
          if(Math.abs(alfa)>.94||Math.abs(alfa)<.17)continue;
          vicino=d;a.angolo=alfa;a.quota=p.bim?.13:0;
        }
        a.attesa=fra_(.95,1.9);
      }
    }
    const liberoCapo=a.agio*(1-h.w*.65), occhi=tira(a.capo,a.angolo*liberoCapo,7,dt);
    const torace=tira(a.torace,occhi*.20,4,dt), su=tira(a.mento,a.quota*liberoCapo,5,dt);
    if(Math.abs(occhi)+Math.abs(torace)+Math.abs(su)>.001){
      ruota(o,IX.spine_03,qc.setFromAxisAngle(SU,torace));
      ruota(o,IX.neck_01,qc.setFromEuler(E.set(su*.6,occhi*.47,0)));
      ruota(o,IX.head,qc.setFromEuler(E.set(su*.4,occhi*.35,-occhi*.06)));
    }
    // Una sola estrazione per tratto di muro. Una pausa o un fotogramma
    // lento non devono far ripartire il sorteggio.
    if(!libero||AT.ge)h.attivo=false;
    if(tC>=(h.sonda||0)&&(libero||h.lato)){
      h.sonda=tC+.10;
      let trovato=false;
      const avanti=V(Math.sin(yaw),0,Math.cos(yaw));
      for(const lato of h.lato?[h.lato]:[1,-1]){
        const dir=V(avanti.z*lato,0,-avanti.x*lato);
        const p=V(pos.x,pos.y+1.16,pos.z);
        const urto=raggio(p,dir,.665);
        if(!urto||urto.distance<.315||urto.n.dot(dir)>-.94||Math.abs(urto.n.y)>.13)continue;
        const conferma=raggio(p.addScaledVector(avanti,.36).setY(pos.y+1.43),dir,.75);
        if(!conferma||conferma.n.dot(urto.n)<.96||Math.abs(conferma.distance-urto.distance)>.12)continue;
        trovato=true;h.ultimo=tC;
        if(!h.lato){
          h.lato=lato;h.inizio=tC;
          h.attivo=libero&&!AT.ge&&(percorso?.dimostra?.()||tC>=h.prossimo&&Math.random()<.32);
          if(h.attivo){h.fine=tC+(percorso?.dimostra?.()?6:fra_(3.6,6.1));h.prossimo=h.fine+12;}
        }
        h.normale.copy(urto.n);h.punto.copy(urto.point);
        break;
      }
      if(!trovato&&h.lato){
        h.attivo=false;
        if(tC-h.ultimo>.65&&h.w===0)h.lato=0;
      }
    }
    if(tC>=h.fine)h.attivo=false;
    const fermo=velo<.18&&m0<.05;
    h.sosta=lim(h.sosta+(fermo&&h.attivo?dt:-dt*2.7),0,1);
    const contatto=h.attivo&&tC-h.inizio>(fermo?.65:.12);
    h.w=lim(h.w+(contatto?dt/.52:-dt/(libero?.32:.17)),0,1);
    if(!h.w){h.nl=null;return;}
    const w=liscio(h.w),s=h.lato,l=s>0?'l':'r',riposa=liscio(h.sosta);
    // Se ci si gira o ci si scosta la mano lascia il muro sfumando dall'ultimo
    // contatto buono; fra una sonda e l'altra parete e distanza non scattano.
    const vera=h.normale.clone().applyAxisAngle(SU,-yaw), lontano=-loc(h.punto).dot(vera);
    if(vera.x*s>-.72||lontano>.78||lontano<.24){h.attivo=false;if(!h.nl)return;}
    else if(!h.nl){h.nl=vera;h.di=lontano;}
    else{const q=1-Math.exp(-dt*16);h.nl.lerp(vera,q).normalize();h.di+=(lontano-h.di)*q;}
    const n=h.nl.clone(), dist=h.di;
    const piega=w*riposa*lim((dist-.27)*.62,0,.18);
    ruota(o,IX.spine_01,qc.setFromEuler(E.set(.025*w,-s*.1*w,-s*piega)));
    ruota(o,IX.neck_01,qc.setFromEuler(E.set(.075*w,s*.15*w,s*piega*.6)));
    const meta=V(0,1.12+.26*riposa+.023*Math.sin(tC*2.7),-.09+.28*riposa);
    meta.addScaledVector(n,.052-dist-meta.dot(n));
    copia(o,Ge);
    arto(Ge,IX['upperarm_'+l],IX['lowerarm_'+l],IX['hand_'+l],meta,V(-s*.2,-1,-.8));
    manoVerso(Ge,l,V(0,.27+.61*riposa,1-.42*riposa),n.negate());
    dita(Ge,l,.09);
    versoG(o,BR[l],w);
  }
  function viveFermo(o,dt,fe){ const q=AT; if(q.nuovo){ q.nuovo=false; q.ge=null; q.tP=fra_(.7,1.4); q.tG=q.vuoi?fra_(.45,.95):fra_(3.5,7); q.tS=fra_(1.8,3.5); q.aP=0; q.aC=q.aM=q.aG=0; for(const l of ['l','r']) Object.assign(q.pie[l],{x:0,z:0,a:0,b:0,q:1}); } else { q.t+=dt; q.tP-=dt; q.tS-=dt; if(!q.ge) q.tG-=dt; }
    if(q.tP<0){ q.lato=q.aP===0?(Math.random()<.5?1:-1):Math.random()<.84?-q.lato:q.lato; q.aP=q.lato*fra_(.6,1); q.aG=-q.lato*fra_(.02,.13); q.tP=fra_(3.2,7); const f=q.pie[q.lato>0?'r':'l'], sg=q.lato>0?-1:1; Object.assign(f,{a:f.x,b:f.z,na:sg*fra_(.005,.045),nb:fra_(.0,.10),q:-.55}); }      /* -.55: il piede si stacca solo quando il peso e' gia' passato di la' */
    if(q.tS<0){ const via=Math.random(); q.aC=via<.36?0:fra_(.2,.62)*(Math.random()<.5?1:-1); q.aM=via<.36?0:fra_(-.13,.10); q.tS=fra_(1.6,4.2); }
    if(q.tG<0&&!q.ge&&!regia&&sfioro.w<.01&&!sfioro.attivo&&!gente.FISSI?.some(p=>p.ascolta)){ const haS=sporta?.gr.visible, L=Object.keys(GESTI).filter(n=>n!==q.ult&&(n!=='tracolla'||haS)); if(haS&&q.ult!=='tracolla') L.push('tracolla'); const n=q.vuoi&&haS?'tracolla':L[Math.random()*L.length|0]; q.vuoi=false; if(n==='tracolla') q.tr=fra_(12,20); q.ge={n,t:0,T:fra_(...GESTI[n])}; q.ult=n; q.tG=fra_(5,12); }
    const T={l:null,r:null}; giunti(o); for(const l of ['l','r']) T[l]=J[IX['foot_'+l]].clone();
    const w=tira(q.peso,q.aP,2.7,dt), gi=tira(q.gira,q.aG,1.9,dt), ca=tira(q.capo,q.aC,3.4,dt), me=tira(q.mento,q.aM,3,dt), t=q.t, on=(a,b,c)=>Math.sin(t*a+c)*.6+Math.sin(t*b+c*2.3)*.4, re=Math.sin(t*1.55), aw=Math.abs(w);
    o.p.x+=w*.058+on(.71,1.13,1)*.004; o.p.z+=on(.53,.97,4)*.006; o.p.y-=.006+aw*.010;
    const E3=(x,y,z)=>qc.setFromEuler(E.set(x,y,z)); qb.fromArray(o.D,IX.pelvis*4).premultiply(E3(0,gi,w*.085)).toArray(o.D,IX.pelvis*4);
    ruota(o,IX.spine_01,E3(.012*on(.61,1.07,2),gi*.4,-w*.055)); ruota(o,IX.spine_02,E3(-.010*re,ca*.10,-w*.035)); ruota(o,IX.spine_03,E3(-.012*re,ca*.12,-w*.02)); ruota(o,IX.neck_01,E3(me*.4+.010*re,ca*.30,w*.045)); ruota(o,IX.head,E3(me*.6,ca*.42,w*.02+ca*.05));
    mani(o,dt,q.peso.v);
    const spo=q.peso.v; for(const [l,s] of [['l',1],['r',-1]]){ const a=tira(q['a'+l],-.10*spo*s-q.gira.v*s*.35-w*s*.035,3.6,dt), b=tira(q['b'+l],-.11*spo+w*.05,3,dt); ruota(o,IX['upperarm_'+l],E3(a+.030*on(.83,1.37,s*2),0,b+s*(.006*re+.012*on(.47,.9,s)))); ruota(o,IX['lowerarm_'+l],E3(-.03+w*s*.03+a*.5+.035*on(.67,1.21,s*3),0,0)); }
    if(q.ge){ const g=q.ge; g.t+=dt; const k=liscio(lim(g.t/1.3,0,1))*liscio(lim((g.T-g.t)/1.3,0,1)); if(g.t>=g.T) q.ge=null; else if(['orizzonte','manica','collo'].includes(g.n)){
        g.l??=Math.random()<.5?'l':'r';
        diversivo(o,g.n,g.t/g.T,g.l);
      }
      else if(g.n==='tracolla'&&sporta){ /* la destra prende la cinghia sul petto, la tira su con un colpo di spalla e la lascia ricadere; uno sguardo alla sacca */
        const u=g.t/g.T, z=(a,b)=>liscio(lim((u-a)/(b-a),0,1)), ka=z(0,.24)*(1-z(.76,1)), t1=z(.32,.44)*(1-z(.50,.58)), t2=z(.58,.67)*(1-z(.70,.78)), su=t1+t2*.6, gu=z(.02,.2)*(1-z(.60,.86));
        ruota(o,IX.spine_02,E3(.035*gu-.05*su,.07*gu,-.05*su)); ruota(o,IX.spine_03,E3(-.03*su,.05*gu,-.045*su)); ruota(o,IX.clavicle_r,E3(0,0,-.16*su)); ruota(o,IX.clavicle_l,E3(0,0,.07*su)); ruota(o,IX.neck_01,E3(.16*gu,.20*gu,0)); ruota(o,IX.head,E3(.14*gu,.17*gu,0)); giunti(o);
        const f=V(.80,.52,-.16).normalize(), m=sporta.presa(V()); m.addScaledVector(f,-.088); m.z+=.012; m.y+=.012*su; copia(o,Ge); arto(Ge,IX.upperarm_r,IX.lowerarm_r,IX.hand_r,m,V(-.75,-.8,.10)); manoVerso(Ge,'r',f,V(.10,-.25,-1)); dita(Ge,'r',.12+.62*z(.20,.30)*(1-z(.74,.84))); versoG(o,BR.r,ka); sporta.alza=.040*su; }
      else if(g.n==='braccia'){ campiona(g.n,g.t,Ge); versoG(o,BR.l,k); versoG(o,BR.r,k); }
      else if(g.n==='spalle'){ const u=Math.sin(Math.PI*lim(g.t/g.T,0,1)), c=Math.sin(2*Math.PI*g.t/g.T); for(const [l,s] of [['l',1],['r',-1]]){ ruota(o,IX['clavicle_'+l],E3(0,s*.05*c*u,s*.075*u*u)); ruota(o,IX['upperarm_'+l],E3(-.05*u,0,-s*.05*u*u)); } ruota(o,IX.spine_03,E3(-.06*u,0,0)); ruota(o,IX.neck_01,E3(.04*u,0,.10*c*u)); }
      else if(g.n==='cinta'||g.n==='guarda'){ g.l??=Math.random()<.5?'l':'r'; giunti(o); const l=g.l, s=l==='l'?1:-1, c=J[IX.pelvis], u=J[IX['upperarm_'+l]], m=g.n==='cinta'?V(c.x+s*(.125+.012*Math.sin(g.t*3)),c.y+.10+.008*Math.sin(g.t*3.4),c.z+.225):V(u.x-s*.06,u.y-.24,u.z+.31); copia(o,Ge); arto(Ge,IX['upperarm_'+l],IX['lowerarm_'+l],IX['hand_'+l],m,V(s*.9,-.7,-.6)); if(g.n==='cinta') manoVerso(Ge,l,V(-s,-.25,.10),V(0,0,-1)); else manoVerso(Ge,l,V(-s*.55,.62,.55),V(0,.45,-1)); versoG(o,BR[l],k); if(g.n==='guarda'){ ruota(o,IX.neck_01,E3(.20*k,s*.16*k,0)); ruota(o,IX.head,E3(.16*k,s*.12*k,0)); } }
      else { giunti(o); const c=J[IX.spine_02].clone(), su=Math.sin(g.t*3.6)*.010; copia(o,Ge); for(const [l,s] of [['l',1],['r',-1]]){ arto(Ge,IX['upperarm_'+l],IX['lowerarm_'+l],IX['hand_'+l],s>0?V(c.x+.055,c.y+.045,c.z+.300):V(c.x-.035+su,c.y+.070,c.z+.345),V(s*.8,-.8,-.5)); manoVerso(Ge,l,V(-s,.05,.12),V(0,-.15,-1)); } versoG(o,BR.l,k); versoG(o,BR.r,k); } }
    for(const [l,s] of [['l',1],['r',-1]]){ const f=q.pie[l]; let y=0; if(f.q<1){ f.q=Math.min(1,f.q+dt/.62); const u=liscio(lim(f.q,0,1)); f.x=f.a+(f.na-f.a)*u; f.z=f.b+(f.nb-f.b)*u; y=.028*Math.sin(Math.PI*lim(f.q,0,1)); } const b=T[l]; b.x+=f.x; b.z+=f.z; b.y+=y; arto(o,IX['thigh_'+l],IX['calf_'+l],IX['foot_'+l],b,V(s*(.18+(w*s<0?.12*aw:0)),0,1)); giunti(o); } }
  function giroCorpo(o,a){ const q=new THREE.Quaternion().setFromAxisAngle(V(1,0,0),a), c=V(0,.95,0); o.p.sub(c).applyQuaternion(q).add(c); for(let i=0;i<NB;i++) qb.fromArray(o.D,i*4).premultiply(q).toArray(o.D,i*4); }
  // la penna d'oca infilata nella cintola (gazza.js la crea, l'apertura la mette in mano)
  let penna=null;
  const loc=(p,o=V())=>o.copy(p).sub(pos).applyAxisAngle(SU,-yaw), mon=(p,o=V())=>o.copy(p).applyAxisAngle(SU,yaw).add(pos);
  // sui gradini e sulle falde ogni piede trova il suo appoggio
  // una scena recitata (intro.js): posto, verso e passo li decide la regia; posa(A,dt,ARTI) aggiunge gesti, suolo(x,z) dice la quota sotto i piedi, veste disegna cio' che di solito manca
  let regia=null; const ARTI={J,IX,rip,V,giunti,ruota,arto,manoVerso,dita,mescola,copia,Ge,SCA,versoG,BR}; function recita(dt){ tS+=dt; tC+=dt; st='terra'; pos.copy(regia.pos); yaw=regia.yaw; velo=regia.velo; giu_=giuV=0; sf=Math.max(0,sf-dt); anima(dt,0); camera(dt); }
  function aiutaPiedi(o,dt){ giunti(o); const k=Math.max(lim(1.4-velo*.6,0,1),lim(sale_*3.2-.38,0,1)); const t={}; let mi=0; for(const l of ['l','r']){ const w=mon(J[IX['foot_'+l]]), g=regia?.suolo?{point:{y:regia.suolo(w.x,w.z)}}:terra(V(w.x,pos.y,w.z),.6,.75); const y=g?lim(g.point.y-pos.y,-.42,.42):0; piedi[l]+=(y*k-piedi[l])*Math.min(1,dt*(sale_>.12?22:12)); mi=Math.min(mi,piedi[l]); t[l]=J[IX['foot_'+l]].clone(); } if(Math.abs(piedi.l)+Math.abs(piedi.r)<.012) return; o.p.y+=mi; for(const l of ['l','r']){ const b=t[l]; b.y+=piedi[l]; arto(o,IX['thigh_'+l],IX['calf_'+l],IX['foot_'+l],b,V(l==='l'?.15:-.15,0,1)); } }
  // le gambe assorbono: scende il bacino, i piedi restano dove sono, il busto si piega in avanti e le braccia si aprono
  function molleggia(o,c){ giunti(o); const t={}; for(const l of ['l','r']) t[l]=J[IX['foot_'+l]].clone(); o.p.y-=c; o.p.z-=c*.22; qc.setFromAxisAngle(V(1,0,0),c*1.15); ruota(o,IX.spine_01,qc); qc.setFromAxisAngle(V(1,0,0),-c*.8); ruota(o,IX.neck_01,qc); for(const l of ['l','r']){ qc.setFromAxisAngle(V(0,0,1),(l==='l'?1:-1)*c*.8); ruota(o,IX['upperarm_'+l],qc); arto(o,IX['thigh_'+l],IX['calf_'+l],IX['foot_'+l],t[l],V(l==='l'?.22:-.22,.1,1)); } }
  // ---- dal muro al tetto: mani sul bordo, spinta, un piede e poi l'altro. Il bacino segue una curva sola, senza fermate
  const TORSO=[[0,.10],[.30,.30],[.52,.92],[.70,.88],[.86,.42],[1,.06]], curva=(K,q)=>{ let i=0; while(i<K.length-2&&q>K[i+1][0]) i++; const [a,b]=[K[i],K[i+1]], h=b[0]-a[0], u=lim((q-a[0])/h,0,1), tg=j=>{ if(j<=0) return K[0].v??(K[1][1]-K[0][1])/(K[1][0]-K[0][0]); if(j>=K.length-1) return 0; const s0=(K[j][1]-K[j-1][1])/(K[j][0]-K[j-1][0]), s1=(K[j+1][1]-K[j][1])/(K[j+1][0]-K[j][0]); return s0*s1<=0?0:2*s0*s1/(s0+s1); }; const u2=u*u,u3=u2*u; return a[1]*(2*u3-3*u2+1)+h*tg(i)*(u3-2*u2+u)+b[1]*(3*u2-2*u3)+h*tg(i+1)*(u3-u2); };
  const tratto_=(q,a,b)=>liscio(lim((q-a)/(b-a),0,1));
  function preparaIssa(b,f,v0){ const de=V(-f.z,0,f.x), fu=b.fuori||0, o=V(pos.x-f.x*(fu||.25),b.t.y-.05,pos.z-f.z*(fu||.25)), r=raggio(o,f,2.2), lab=r?r.point.clone():b.t.clone().addScaledVector(f,-.14); lab.y=b.t.y; { const g=raggio(V(lab.x+f.x*.05,lab.y+.4,lab.z+f.z*.05),GIU,.9); if(g&&g.n.y>.3) lab.y=g.point.y; }
    const S_=p=>(p.x-lab.x)*f.x+(p.z-lab.z)*f.z, fine_=S_(b.t), h0=pos.y+.93-lab.y, s0=S_(pos), q0=.50*(1-lim((b.y-.85)/.95,0,1)), hf=b.t.y-lab.y+.93, T=(1-q0)*1.16+.06, vel_=v=>v*T/(1-q0); const Kh=[[q0,h0]], Ks=[[q0,s0]]; const sotto=fu&&s0>-.30; for(const [q,s,h] of [...(sotto?[[.13,-.46,-1.02],[.26,-.50,-.52]]:[[.24,-.40,-.52]]),[.52,-.27,.24],[.70,-.02,.56],[.86,fine_*.75,hf-.17],[1,fine_,hf]]) if(q>q0+.10){ if(h>h0+.03||q>.6) Kh.push([q,Math.max(h,h0)]); Ks.push([q,q<.6?Math.min(s,fu?s:Math.max(s,s0)):s]); } Kh[0].v=vel_(lim(v0.y,0,4)); Ks[0].v=vel_(lim(v0.x*f.x+v0.z*f.z,0,3)*.4);
    const P0=(s,h,l)=>lab.clone().addScaledVector(f,s).addScaledVector(de,l).setY(lab.y+h), giu=p=>{ const g=raggio(V(p.x,lab.y+.7,p.z),GIU,1.5); if(g&&g.n.y>.35) p.y=g.point.y; return p; }; const muro_=(h,l)=>{ const o=P0(-.55,h,l), g=raggio(o,f,1.7); return g?g.point.clone().addScaledVector(f,-.02):P0(-.12,h,l); };
    giunti(U); const da={}; for(const n of ['hand_l','hand_r','foot_l','foot_r']) da[n]=mon(J[IX[n]]);
    return {q0,T,f:f.clone(),de,lab,Kh,Ks,da,mani:{l:P0(.05,.0,-.21),r:P0(.05,.0,.21)},m1:muro_(-.80,.12),m2:muro_(-.98,-.13),p1:giu(P0(Math.min(.16,fine_),0,.13)),p2:giu(P0(fine_+.02,0,-.12)),pf:giu(P0(fine_+.05,0,.12)),lat:(pos.x-lab.x)*de.x+(pos.z-lab.z)*de.z}; }
  function posaIssa(o){ const a=arr, q=a.q; campiona('fermo_e',tC,o); campiona('pronto',0,B); mescola(o,B,1-tratto_(q,.84,1)); const t0=tratto_(q-a.q0,0,.10); const tr=curva(TORSO,q)*lim((q-a.q0)/.12,0,1);
    const bac=loc(V(a.bac.x,a.bac.y,a.bac.z)); o.p.set(bac.x,bac.y,bac.z); qc.setFromAxisAngle(V(1,0,0),tr*.52); for(let i=0;i<NB;i++) if(i!==IX.Root) qb.fromArray(o.D,i*4).premultiply(qc).toArray(o.D,i*4); qc.setFromAxisAngle(V(1,0,0),tr*.42); ruota(o,IX.spine_01,qc); const tw=Math.sin(Math.PI*lim((q-.46)/.4,0,1)); qc.setFromAxisAngle(V(0,1,0),-.16*tw); ruota(o,IX.spine_01,qc); qc.setFromAxisAngle(V(1,0,0),-tr*.62-.30*(1-tratto_(q,.25,.55))); ruota(o,IX.neck_01,qc); giunti(o); const nat={}; for(const n of ['hand_l','hand_r','foot_l','foot_r']) nat[n]=J[IX[n]].clone();
    for(const l of ['l','r']){ const s=l==='l'?1:-1, pr=tratto_(q,a.q0,a.q0+(l==='r'?.12:.16)+.35*lim(a.da['hand_'+l].distanceTo(a.mani[l])-.12,0,.4)), la=l==='r'?tratto_(q,.70,.90):tratto_(q,.64,.84); const w=a.da['hand_'+l].clone().lerp(a.mani[l],pr); w.y+=.07*Math.sin(Math.PI*pr)*(pr<1?1:0); const L=loc(w); L.y+=.035; L.z-=.05*(1-tratto_(q,.4,.55)); const su=tratto_(q,.36,.54); L.lerp(nat['hand_'+l],la); arto(o,IX['upperarm_'+l],IX['lowerarm_'+l],IX['hand_'+l],L,V(s*(.8+.3*su),-1+1.1*su,-.45-.55*su)); if(la<.95) orienta(o,IX['hand_'+l],MANI[l].q,V(-s*.25*su,.75*(1-su)+.02,.55+.45*su),V(0,-.5-.5*su,1-su),1-la); dita(o,l,(.55-.35*su)*(1-la)+.25*la); }
    const po=(P,Q,k,su,fu)=>{ const w=P.clone().lerp(Q,k), e=Math.sin(Math.PI*k); w.y+=su*e; return w.addScaledVector(a.f,-fu*e); }; // piede destro guida, il sinistro spinge sul muro e poi segue
    const k1=tratto_(q,a.q0,Math.max(.22,a.q0+.13)), k2=tratto_(q,Math.max(.44,a.q0),.68), k3=tratto_(q,.80,.97); let R=k2>0?po(a.q0<.3?a.m1:a.da.foot_r,a.p1,k2,.20,.13):a.q0<.3?po(a.da.foot_r,a.m1,k1,.0,.10):a.da.foot_r.clone(); if(k3>0) R=po(a.p1,a.pf,k3,.07,0); const j1=tratto_(q,Math.max(.10,a.q0),Math.max(.34,a.q0+.14)), j2=tratto_(q,Math.max(.60,a.q0+.06),.88); const Lf=j2>0?po(a.q0<.3?a.m2:a.da.foot_l,a.p2,j2,.24,.10):a.q0<.3?po(a.da.foot_l,a.m2,j1,.0,.10):a.da.foot_l.clone();
    for(const [l,w,sul] of [['r',R,k2>.9?0:1-k2],['l',Lf,j2>.9?0:1-j2]]){ const s=l==='l'?1:-1, G_=loc(w); G_.y+=.085; G_.z-=.15*sul*(a.q0<.3?1:0); { /* il piede non arriva sotto l'anca: con la gamba tutta chiusa il ginocchio girava di colpo */ giunti(o); const n=.46-G_.distanceTo(J[IX['thigh_'+l]]); if(n>0){ G_.y-=n*.95; G_.z-=n*.45; } } arto(o,IX['thigh_'+l],IX['calf_'+l],IX['foot_'+l],G_,V(s*(.35+.25*tr),.35,1)); orienta(o,IX['foot_'+l],MANI[l].pi,V(s*.16,.30*sul,1),SU,.85); } }
  // ---- sulla parete: le mani stanno sulla presa, i piedi spingono sul muro; braccia e gambe seguono con la cinematica inversa
  // il corpo appeso e' un pendolo: le gambe restano indietro quando si parte e sorpassano quando le mani si fermano. l: di lato, p: avanti e indietro, y: braccia che cedono
  const PE={l:0,lv:0,p:0,pv:0,y:0,yv:0,t:9,c:9,peso:0,pf:[0,0],in_:null,da:V(),v:V(),ok:false};
  function pendolo(dt){ if(dt<=0) return; if(mossa?.lungo) PE.t=0; else PE.t+=dt; if(mossa?.lungo&&mossa.t<.60) PE.c=0; else PE.c+=dt; const v=pos.clone().sub(PE.da).divideScalar(dt); PE.da.copy(pos); if(!PE.ok||tS<.06||v.length()>14){ if(!PE.ok||tS<.06){ PE.l=PE.p=PE.y=PE.pv=PE.yv=PE.peso=0; PE.lv=0; PE.ok=true; PE.t=PE.c=9; if(PE.in_){ /* preso al volo: lo slancio passa alle gambe */ const i=PE.in_, x=V(wn.z,0,-wn.x); PE.lv=lim(-i.dot(x)*.42,-3,3); PE.yv=lim(i.y*.16,-1.4,.4); PE.pv=.9; PE.t=PE.c=0; PE.peso=1; PE.in_=null; } } PE.v.copy(v.length()>14?PE.v.set(0,0,0):v); return; }
    const de=V(wn.z,0,-wn.x), d=v.clone().sub(PE.v), k=PE.t<.05?1:.22; PE.v.copy(v); PE.lv+=d.dot(de)*.62*k; PE.pv-=d.y*.26*k; PE.yv+=d.y*.34*k; const n=Math.max(1,Math.ceil(dt/.008)), h=dt/n, W=5.3, Zs=.15+.30*(2-PE.pf[0]-PE.pf[1]); for(let i=0;i<n;i++){ PE.lv+=(-W*W*Math.sin(PE.l)-2*Zs*W*PE.lv)*h; PE.l+=PE.lv*h; PE.pv+=(-W*W*PE.p*1.3-2*(Zs+.05)*W*PE.pv)*h; PE.p+=PE.pv*h; PE.yv+=(-100*PE.y-6.5*PE.yv)*h; PE.y+=PE.yv*h; }
    if(Math.abs(PE.l)>.85){ PE.l=.85*Math.sign(PE.l); PE.lv*=.4; } PE.p=lim(PE.p,-.12,.40); PE.y=lim(PE.y,-.20,.06); const amp=Math.hypot(PE.l,PE.lv/W)+Math.hypot(PE.p,PE.pv/W)*.6, w=PE.t<1.9?liscio(lim((amp-.09)/.16,0,1)):0; PE.peso+=(w-PE.peso)*Math.min(1,dt*(w>PE.peso?14:6));
    // appena presa la pietra i piedi cercano un appoggio, uno per volta: si resta a penzolare solo se sotto non ce n'e'
    const primo=PE.l+PE.lv*.12>0?0:1; ['l','r'].forEach((l,i)=>{ const t0=i===primo?.08:.30; const v=mossa?.lungo&&mossa.t<.60?liscio(lim((mossa.t-.31)/.07,0,1)):PE.c<=0?1:APP['p'+l].su?1-liscio(lim((PE.c-t0)/.26,0,1)):PE.peso; PE.pf[i]+=lim(v-PE.pf[i],-dt/.22,dt/.10); /* mai di colpo: il piede saltava di mezzo metro */ }); }
  function posaParete(o,dt){ pendolo(dt); campiona('pronto',0,o); const m=mossa, q=m?Math.min(1,m.t):1, lg=m?.lungo, re=Math.sin(tC*1.7), pi=Math.PI; const h1=m?(lg?liscio(lim((q-.33)/.28,0,1)):liscio(lim(q/.44,0,1))):1, h2=m?(lg?liscio(lim((q-.37)/(Math.abs(m.lat)>.6?.42:.30),0,1)):liscio(lim((q-.42)/.46,0,1))):1, p1=m?(lg?liscio(lim((q-.58)/.22,0,1)):liscio(lim((q-.22)/.40,0,1))):1, p2=m?(lg?liscio(lim((q-.68)/.28,0,1)):liscio(lim((q-.56)/.44,0,1))):1; const latoC=m?(m.capo==='l'?1:-1):0, sf_=m?Math.sin(pi*q):0;
    // bacino e schiena: carico sulla gamba che spinge, torsione verso la mano che va
    o.p.set(.045*latoC*sf_*-1+.012*re,.90+(m&&!lg?.03*sf_:.004*re),-.04-(m?.03*sf_:0)); const ca_=lg?liscio(lim(q/.24,0,1))*(1-liscio(lim((q-.27)/.09,0,1))):0, vo_=lg?liscio(lim((q-.30)/.10,0,1))*(1-liscio(lim((q-.58)/.10,0,1))):0, la_=lg?lim(m.lat/1.4,-1,1):0; qc.setFromAxisAngle(V(1,0,0),.13-(m?.05*sf_:0)+.16*ca_-.16*vo_); for(let i=0;i<NB;i++) if(i!==IX.Root) qb.fromArray(o.D,i*4).premultiply(qc).toArray(o.D,i*4); if(lg){ qc.setFromAxisAngle(V(0,0,1),la_*(-.12*ca_+.12*vo_)); for(let i=0;i<NB;i++) if(i!==IX.Root) qb.fromArray(o.D,i*4).premultiply(qc).toArray(o.D,i*4); } { // si gira intorno alle mani
      const w0=APP.ml.a.clone().lerp(APP.ml.b,m?(m.capo==='l'?h1:h2):1).add(APP.mr.a.clone().lerp(APP.mr.b,m?(m.capo==='r'?h1:h2):1)).multiplyScalar(.5), H=loc(w0); o.p.y+=PE.y; qc.setFromAxisAngle(V(0,0,1),PE.l).multiply(qb.setFromAxisAngle(V(1,0,0),PE.p)); o.p.sub(H).applyQuaternion(qc).add(H); for(let i=0;i<NB;i++) if(i!==IX.Root) qb.fromArray(o.D,i*4).premultiply(qc).toArray(o.D,i*4); }
    if(m){ qc.setFromAxisAngle(V(0,1,0),-.10*latoC*sf_); ruota(o,IX.spine_01,qc); }
    // Arretra il petto per dare spazio al gomito sotto la presa.
    ruota(o,IX.spine_01,qc.setFromAxisAngle(V(1,0,0),-.20));
    o.p.y-=.145;
    o.p.z-=.045;
    // lo sguardo va alla presa
    { const v=m?.v, su=m?lim(v.y,-1,1):.25, la=m?lim(m.lat,-1,1):.25*Math.sin(tC*.45); qc.setFromAxisAngle(V(1,0,0),-.22-.42*su); ruota(o,IX.neck_01,qc); qc.setFromAxisAngle(V(0,1,0),-.55*la); ruota(o,IX.head,qc); }
    const mani=[];
    for(const l of ['l','r']){ const s=l==='l'?1:-1, M=APP['m'+l], k=m&&l===m.capo?h1:h2, w=M.a.clone().lerp(M.b,k), ar=Math.sin(pi*k); w.addScaledVector(wn,(lg?.05:.085)*ar); w.y+=.05*ar; const L=loc(w); L.y-=.085; L.z-=.045; mani.push({l,L,s,ar,su:ar}); }
    cinto(o,mani); caricaMani(o,mani);
    for(const {l,L,s,ar} of mani){ arto(o,IX['upperarm_'+l],IX['lowerarm_'+l],IX['hand_'+l],L,V(s*.70,-1,-.14)); orienta(o,IX['hand_'+l],MANI[l].q,V(-s*.10,1,.42-.25*ar),V(0,-.45,1)); dita(o,l,.62-.42*ar);
      const Q=APP['p'+l], kp=m&&l!==m.capo?p1:p2, z=Q.a.clone().lerp(Q.b,kp), ap=Math.sin(pi*kp); z.addScaledVector(wn,.12*ap); const G=loc(z); { /* appesi: una gamba distesa dalla spinta, l'altra raccolta; seguono il pendolo con un poco di ritardo e tornano sul muro quando si smorza */ const pe=PE.pf[l==='l'?0:1]; if(pe>.002){ const su=l===(m?.capo||'l'), a=PE.l*1.25+PE.lv*.05*(su?1:1.6), b=PE.p+PE.pv*.05, g_=su?.78:.52, c=o.p, h=V(c.x+s*.12+Math.sin(a)*g_,c.y-Math.cos(a)*Math.cos(b)*g_,c.z-Math.sin(b)*g_-(su?.04:-.06)); G.lerp(h,pe*.95); G.z-=.16*Math.sin(pi*pe)*(PE.c>0?1:0); } } const su_=(Q.da??Q.su?1:0)*(1-kp)+(Q.su?1:0)*kp; G.z-=.17*su_; G.y+=.05; stendi(o,'thigh_'+l,G); arto(o,IX['thigh_'+l],IX['calf_'+l],IX['foot_'+l],G,V(s*.62,.35,1)); orienta(o,IX['foot_'+l],MANI[l].pi,V(s*.30,-.5+.88*su_,1),SU); } }
  // una gamba quasi tesa che si piega fa scattare il ginocchio: vicino alla massima lunghezza il piede cede un poco prima
  function stendi(o,a,G){ giunti(o); const l=a.slice(-1), L=rip[IX[a]].distanceTo(rip[IX['calf_'+l]])+rip[IX['calf_'+l]].distanceTo(rip[IX['foot_'+l]]), h=J[IX[a]], v=G.clone().sub(h), d=v.length(), m=.90*L, s=.085*L; if(d>m) G.copy(h).addScaledVector(v,(m+s*(1-Math.exp(-(d-m)/s)))/d); }
  // ---------------------------------------------------------------- ripresa
  const QUIETE=matchMedia('(prefers-reduced-motion: reduce)').matches; let yawV=0, rol=0, colpo=0, colS=1, urtiV=0, fovB=0, fovU=-1, fovS=0; const cp=V(), foc=V(); let primo=true, alzaA=0, alzaT=0, devia=0, chino=0, fianco=.38, sosta=0, rientro=0, dv=[0,0], dt_=0; function camera(dt){ const sg=sguardo, h=st==='parete'?1.25:quatto&&st==='terra'?1.0:st==='acqua'?1.25+alzaA*1.35:st==='fieno'?.6:1.5; const f0=V(pos.x,pos.y+h-(st==='terra'?Math.max(0,giu_)*.55:0),pos.z); if(st==='corda'&&gr){ f0.copy(CO.punto(gr.q,gr.s)).y-=.62; f0.lerp(V(pos.x,pos.y+h,pos.z),1-gr.w*.75); } if(primo){ foc.copy(f0); } { const kf=1-Math.exp(-dt*(18-9*fovS)); foc.x+=(f0.x-foc.x)*kf; foc.z+=(f0.z-foc.z)*kf; } foc.y+=(f0.y-foc.y)*(1-Math.exp(-dt*(st==='aria'&&secco&&!mirato?(vel.y>0?4.5:10):st==='tuffo'||st==='aria'?14:9-4*fovS))); /* di corsa gradini e gobbe non arrivano allo sguardo */ if(joyAttivo()&&!ingresso.trascina()&&(st==='terra'||st==='acqua'||st==='rotola'||st==='filo')){ /* in volo e mentre ci si issa la camera sta ferma: girando curverebbe anche il salto */ sg.yaw+=ang(yaw+Math.PI-sg.yaw)*Math.min(1,dt*.9); }
    if(st==='tuffo'){ // il tuffo si guarda di fianco, dalla parte libera
      if(tuf.lato===undefined){ const o=V(pos.x,pos.y,pos.z).addScaledVector(prua,1), l=[1,-1].map(s=>{ const d=prua.clone().applyAxisAngle(SU,s*.85), h=raggio(o,d,9), g=raggio(o.clone().addScaledVector(GIU,8),d,9); return Math.min(h?h.distance:9,g?g.distance:9); }); tuf.lato=(l[0]>=l[1]?1:-1)*.85; } const y=Math.atan2(prua.x,prua.z)+tuf.lato; sg.yaw+=ang(y-sg.yaw)*Math.min(1,dt*7); sg.pit+=((tS/tuf.T<.7?-.42:-.2)-sg.pit)*Math.min(1,dt*3); } else if(st==='fieno'&&sg.pit<-.32) sg.pit+=(-.28-sg.pit)*Math.min(1,dt*2);
    let yw=sg.yaw+devia,pt=lim(sg.pit-chino,-1.2,1.2); if(belT>0){ const q=1-belT/belD; pt=pt*(1-Math.sin(Math.PI*q))+(-.16)*Math.sin(Math.PI*q); } const c=Math.cos(pt), av=V(-Math.sin(yw)*c,Math.sin(pt),-Math.cos(yw)*c), de=V(Math.cos(yw),0,-Math.sin(yw)); const vuole=(dist+-.35*fovS+(st==='parete'?.7:0)+(st==='corda'?1.5:st==='asta'||st==='filo'||st==='scala'?.8:0)+(st==='tuffo'?2:0)+(belT>0?4*Math.sin(Math.PI*(1-belT/belD)):0)); const sp=st==='parete'?.15:.38; const og=foc.clone(); const lat=raggio(og,de,sp+.2); { const q=lat?(st==='parete'?Math.max(0,lat.distance-.2):lat.distance>.36?lat.distance-.36:raggio(og,de.clone().negate(),.8)?0:Math.max(-.3,lat.distance-.62)):sp; /* margine per i conci che sporgono; col muro addosso si passa un poco dall'altro lato */ fianco=primo?q:q<fianco?Math.max(q,fianco-dt*2.2):fianco+(q-fianco)*(1-Math.exp(-dt*1.6)); if(lat) fianco=Math.min(fianco,Math.max(0,lat.distance-(st==='parete'?.08:.26))); og.addScaledVector(de,fianco); } /* la spalla si sposta piano, non a ogni stipite */
    if(st==='parete'||st==='scala'||st==='issa'&&arr.giu){ const e=ang(yaw+Math.PI-sg.yaw), m=st==='issa'?.5:st==='scala'?.95:1.25; if(Math.abs(e)>m&&!ingresso.trascina()) sg.yaw+=(e-Math.sign(e)*m)*Math.min(1,dt*(st==='issa'?5:4)); }      /* appesi, si guarda da fuori e mai dall'altra parte del muro */
    alzaA+=((st==='acqua'?alzaT:0)-alzaA)*Math.min(1,dt*3.2); if((dt_-=dt)<0){ dt_=.12; if(st==='acqua'){ /* a nuoto sotto una banchina: la camera non si schiaccia addosso, sale e guarda dall'alto */ const c=Math.cos(sg.pit); let m=4.6; for(const a of [-.35,0,.35]){ const h=raggio(V(pos.x,.18,pos.z),V(Math.sin(sg.yaw+a)*c,Math.max(.05,-Math.sin(sg.pit)),Math.cos(sg.yaw+a)*c),4.6); if(h) m=Math.min(m,h.distance); } alzaT=lim((4.4-m)/1.8,0,1); } const lib=(dy,dp)=>{ const y=sg.yaw+dy, p=lim(sg.pit-dp,-1.2,1.2), c=Math.cos(p), d=V(Math.sin(y)*c,-Math.sin(p),Math.cos(y)*c), h=raggio(foc,d,vuole+.2); return h?h.distance:vuole+.2; }; const l0=lib(0,0); if(l0>=(dv[0]||dv[1]?1.9:1.35)||belT>0||st!=='parete'&&!(st==='issa'&&arr.giu)) dv=[0,0]; else { let bv=l0, b=[0,0]; for(const dy of [0,.5,-.5,1,-1,1.45,-1.45]) for(const dp of [0,.45]){ const v=Math.min(3,lib(dy,dp))-Math.abs(dy)*.35-dp*.3+(dv[0]===dy&&dv[1]===dp?.35:0); if(v>bv){ bv=v; b=[dy,dp]; } } dv=b; } }      /* stretti fra due muri: la camera gira dal lato libero */
    if(st!=='parete'&&st!=='issa'){ sg.yaw+=devia; devia=0; dv=[0,alzaA*1.0]; }      /* lasciato il muro lo sguardo resta dov'e': se tornasse indietro da solo, a tasto fermo si cambierebbe direzione */
    devia+=(dv[0]-devia)*Math.min(1,dt*4.5); chino+=(dv[1]-chino)*Math.min(1,dt*4.5); let L=vuole; const in_=av.clone().negate(), su=V().crossVectors(de,av); for(const [a,b] of [[0,0],[.18,0],[-.18,0],[0,.16],[0,-.16]]){ const r=raggio(og.clone().addScaledVector(de,a).addScaledVector(su,b),in_,vuole+.2); if(r) L=Math.min(L,Math.max(.25,r.distance-.18)); } let Lm=L; if(!gr&&st!=='parete') for(const [a,b] of [[.42,0],[-.42,0],[0,.38]]){ const r=raggio(og.clone().addScaledVector(de,a).addScaledVector(su,b),in_,vuole+.2); if(r) Lm=Math.min(Lm,Math.max(.6,r.distance-.1)); } /* raggi piu' larghi: il muro si sente prima, e la camera rientra piano invece che di colpo */
    const br0=braccio; if(Lm<braccio-.02) sosta=.45; else sosta=Math.max(0,sosta-dt); braccio+=(Lm-braccio)*(Lm<braccio?1-Math.exp(-dt*(gr?20:7)):sosta>0?0:1-Math.exp(-dt*1.8)); if(!gr) braccio=Math.max(Math.min(braccio,L),br0-dt*(rientro=L<br0-.01?Math.min(11+45*(1-fovS),rientro+dt*(70+900*(1-fovS))):0)); /* un palo o una tenda che passano in mezzo non danno uno strappo */ /* appesi si passa davanti a spigoli e camini: la camera si avvicina in fretta, ma senza un taglio */ if(primo) braccio=L; primo=false; cam.position.copy(og).addScaledVector(in_,braccio); if(cam.position.y<.35) cam.position.y=.35; cam.rotation.set(pt,yw,0,'YXZ'); nasc=!regia&&braccio<.85;
    // la velocita' si vede: il campo si allarga, la camera resta un po' indietro e si piega appena in curva
    if(Math.abs(cam.fov-fovU)>.01) fovB=cam.fov; const ve=st==='aria'||st==='tuffo'?Math.hypot(velo,Math.max(0,-vel.y)*.55):velo, vuS=lim((ve-3.6)/3.6,0,1)*(st==='terra'||st==='aria'||st==='scavalca'||st==='rotola'||st==='tuffo'?1:0); fovS+=(vuS-fovS)*Math.min(1,dt*(vuS>fovS?2.6:3.6)); colpo=Math.max(0,colpo-dt*3.4); if(O_.urti!==urtiV){ urtiV=O_.urti; colpo=O_.forza; colS=spal?.s||1; } const quiete=QUIETE?0:1; fovU=cam.fov=fovB+(quiete?15:5)*fovS*fovS*(3-2*fovS)-1.5*colpo*quiete;
    const gy=ang(yaw-yawV)/Math.max(dt,1e-3); yawV=yaw; rol+=((quiete&&st==='terra'?lim(-gy*velo*.0011,-.012,.012):0)-rol)*Math.min(1,dt*2); if(quiete){ cam.rotation.z=rol+colS*colpo*colpo*.012; cam.rotation.x-=colpo*colpo*.010; } } /* di corsa lo sguardo sta fermo: niente oscillazione al passo */
  // ---------------------------------------------------------------- belvederi
  const corsa_blocca=()=>document.body.classList.contains('dialogo')||!!document.querySelector('#gdialogo:not([hidden])')||citta&&!$('#gprendi').hidden;      // un invito per volta
  let muto=0, belD=7; let corsa=false, suTorre=null; const $=s=>document.querySelector(s), el=()=>$('#gioco'); function belvedere(dt){ if(belT>0) belT=Math.max(0,belT-dt); let v=null,vd=1e9; BELVEDERI.forEach((b,i)=>{ const d=Math.hypot(b[1]-pos.x,b[2]-pos.z); if(!visti.has(i)&&d<vd){ vd=d; v=i; } if(!visti.has(i)&&d<(i===1?16:11)&&pos.y>b[3]-1.2&&st==='terra'&&velo<(corsa?9:4)){ visti.add(i); const du=suTorre?.(i,corsa); if(corsa) return; /* durante una consegna si segna e basta */ belT=belD=du||7; msg=20; const l=LUOGHI.find(q=>q.id===b[4]); $('#gscheda').classList.remove('mossa'); $('#gnome').textContent=dici(b[0]); $('#gtesto').textContent=l?l[lingua()][1]:''; $('#gscheda').hidden=false; pagliai(); } }); if(msg>0){ msg-=dt; if(msg<=0) $('#gscheda').hidden=true; }
    if((belvedere.t=(belvedere.t||0)-dt)<0){ belvedere.t=.15; { const t=$('#gtuffo'), w=st==='terra'&&velo<7&&!corsa_blocca()?scelta():null, m=w&&(w.m||w.c); invM=w?.m||null; if(m&&!w.c&&!m.ac) impara('paglia'); if(t.hidden!==!m) t.hidden=!m; if(m) $('#gdovet').textContent=dici(w.c?'Scendi con la fune':m.ac?'Tuffati in acqua':'Tuffati nel fieno'); } $('#gconta').textContent=`${visti.size} / ${BELVEDERI.length}`; const g=$('#gmeta'); $('#gdove').classList.toggle('lontana',v!==null&&vd>45); /* da lontano la torre si cerca con gli occhi, dove girano le rondini */ $('#gfreccia').style.visibility=v===null?'hidden':''; if(v===null) g.textContent=dici('Hai visto tutta la città'); else { const b=BELVEDERI[v]; $('#gfreccia').style.transform=`rotate(${-ang(Math.atan2(b[1]-pos.x,b[2]-pos.z)-(sguardo.yaw+Math.PI))}rad)`; const su=b[3]-1.2-pos.y; g.textContent=`${dici(b[0])}, ${vd<(v===1?16:11)&&su>2?`${Math.round(su)} ${lingua()==='en'?'m higher up':'m più in alto'}`:`${Math.round(vd)} m`}`; /* ai piedi della torre, o nel suo cortile, conta quanto manca in altezza */ } const q=st==='terra'?'t':st==='parete'?'p':st==='acqua'?'a':'x'; if(q!=='x'&&el().dataset.s!==q) el().dataset.s=q; $('#gbuio').style.opacity=buio; } if(buio>0&&st!=='caduto') buio=Math.max(0,buio-dt*2.2); }
  // la luce sul personaggio: raggi verso il cielo, due per fotogramma, cosi' vale anche sui tetti e sotto gli archi
  const RAGGI=Array.from({length:32},(_,i)=>{ const u=(i+.5)/32,a=i*2.39996,r=Math.sqrt(u); return V(r*Math.cos(a),Math.sqrt(1-u),r*Math.sin(a)); }), vede=new Float32Array(32).fill(-1), lum=[1,0,0,0], LU=new Float32Array([1,0,0,0]); VEL[4]=LU; const LUv=new THREE.Vector4(1,0,0,0); let ir=0;
  function illumina(){ const o=V(pos.x,pos.y+1.35,pos.z).addScaledVector(wn,st==='parete'?.4:0), tutti=vede[0]<0, n=tutti?32:2; for(let k=0;k<n;k++){ ir=(ir+13)%32; vede[ir]=raggio(o,RAGGI[ir],45)?0:1; } let s=0,dx=0,dz=0; for(let i=0;i<32;i++){ s+=vede[i]; dx+=vede[i]*RAGGI[i].x; dz+=vede[i]*RAGGI[i].z; } const q=gente.lume(pos.x,pos.y+1.1,pos.z,lum), k=tutti?1:.12; if(q===1){ const m=Math.max(s,3); lum[0]=.17+.83*s/32; lum[2]=lim(dx/m*1.1,-.75,.75); lum[3]=lim(dz/m*1.1,-.75,.75); } for(let i=0;i<4;i++) LU[i]+=(lum[i]-LU[i])*k; }
  const osta={x:0,z:0,eroe:true,vis:true};
  
  // in acqua: forza dalla velocita' d'impatto; TF.n lo leggono suoni e gamepad. Nuotando ogni bracciata increspa appena
  const TF={n:0,forza:0}, TO=creaTonfo(S,leggera_); let braT=0; function tonfa(v,vx=0,vz=0,x=pos.x,z=pos.z){ const f=lim((v-1.2)/16,0,1)**.95; if(f<.03) return; TF.n++; TF.forza=f; TO.cade(x,z,f,vx,vz); }
  const cintura=citta?creaCintura({S,F,H,luce:LUv}):null;
  let sporta=null; if(citta) creaSporta({S,F,H,luce:LUv}).then(q=>{ sporta=q; }).catch(e=>console.error('sporta',e));
  // per prove/appigli.mjs: da un appiglio, che cosa fa una mossa. Mette lui li', decide, e dice dove andrebbe
  function provaMossa(h,ix,iy,salta,giu,coda){ if(h){ presa=h; st='parete'; libera(h); pos.copy(corpo(h)); wn.copy(h.n); yaw=Math.atan2(-wn.x,-wn.z); } mossa=null; vano=0; cercata=-9; if(!coda) uscita=null; const f=wn.clone().negate(), de=V(-f.z,0,f.x), mu=de.multiplyScalar(ix).addScaledVector(f,iy); if(mu.lengthSq()>.01) mu.normalize(); const cr=V(Math.cos(sguardo.yaw+devia),0,-Math.sin(sguardo.yaw+devia)); if(cr.dot(V(-f.z,0,f.x))<-.2) ix=-ix; parete(1/60,ix,iy,0,salta,giu,mu,Math.min(1,Math.hypot(ix,iy))); const r={st,h:mossa?presa:null,y:st==='issa'?arr.b?.t.y??arr.a_.y:null}; if(mossa){ pos.copy(mossa.a); wn.copy(presa.n); mossa=null; } return r; }
  return {recita,provaMossa,volta(y){ yaw=y; },get legato(){return legato},set legato(v){legato=v; if(!v) guidato=null;},set guidato(q){guidato=q},/* gia' sui pioli, fermo: X = a che piolo stanno i piedi */ sullaScala(q,X=1.5){ regia=null; quatto=false; carica=null; SA.metti(q,X); yaw=Math.atan2(q.f.x,q.f.z); caduta0=pos.y; sicuro.copy(q.b); ultimo.copy(q.b); },posto(p,y){ pos.copy(p); yaw=y; velo=0; vel.set(0,0,0); caduta0=pos.y; sicuro.copy(pos); ultimo.copy(pos); quatto=false; carica=null; mirato=null; vai('terra',.25); },trampolino,prese:PR,insegna:k=>impara(k),tace(k){ if(msg>0&&(!k||imU===k)){ msg=0; imU=null; $('#gscheda').hidden=true; } },get gesto(){return AT.ge},set viso(v){ posaViso=v; },set gesto(n){ if(GESTI[n]) AT.ge={n,t:0,T:GESTI[n][1]}; },get coccola(){return coccola},set coccola(c){coccola=c},get sporta(){ return sporta; },get tonfo(){ return TF; },tonfa,get regia(){return regia},set regia(r){regia=r},H,riprendi(){ muto=.3; },get urti(){return O_},get scia(){return QUIETE||!attivo?0:fovS},get slancio(){return sl},get svolta(){return sv},vesti:VE,fiato:FI_,giri:()=>{ const Y=i=>{ const v=V(0,0,1).applyQuaternion(qa.fromArray(U.D,i*4)); return Math.atan2(v.x,v.z)+yaw; }; return [Y(IX.head),Y(IX.spine_03),yaw]; },appoggi:AP,suola:l=>{ giunti(U); const q=suola(U,l), F=IX['foot_'+l], B_=IX['ball_'+l]; return [Math.asin(lim(q.su.x*q.a.z-q.su.z*q.a.x,-1,1))*57.3,Math.asin(lim(q.a.y,-1,1))*57.3,Math.min(J[F].y-rip[F].y,J[B_].y-rip[B_].y),J[F].z-J[IX.pelvis].z]; },get caduta(){return st==='aria'?vel.y:0},get oriz(){return Math.hypot(vel.x,vel.z)},get tuffoAlto(){return tuf?tuf.da.y-tuf.a.y:0},get tuffoQ(){return st==='tuffo'?tS/tuf.T:0},get pend(){return pend},get stacco(){return st==='aria'?stacco:null},get scav(){return sc},set slancio(v){sl=v},set suTorre(f){suTorre=f},get gira(){return belT>0},finisci(){ if(belT>0) belT=1e-4; },set corsa(v){corsa=v},set carico(v){carico_=v},scheda(n,t,s){ msg=s; $('#gscheda').classList.remove('mossa'); $('#gnome').textContent=n; $('#gtesto').textContent=t; $('#gscheda').hidden=false; },PR,APP,sonda:(n,t)=>{ const o=n?campiona(n,t,posa()):U; giunti(o); return n2=>J[IX[n2]].clone(); },get corde(){return CO},scheletro:{A:U,diversivo,giunti,J,IX,rip,PAD,MOV,campiona,posa,VI,set libero(v){senzaV=v;}},get appiglio(){return gr},get scala(){return SA.stato},get scale(){return SC},scalata:SA,get mirato(){return mirato},attrezzi:{volo,raggio,terra,bordo,appeso,sulFilo,allAsta,rapido:()=>{ sf=0; }},get vel(){return vel},get presa(){return presa},get mossa(){return mossa},get attivo(){return attivo},set velato(v){velato=v},get mulino(){return MU.k},get punti(){ giunti(U); return ['head','spine_03','pelvis','calf_l','calf_r'].map(n=>Object.assign(mon(J[IX[n]]),{testa:true})); },pos,fieno,visti,BELVEDERI,get stato(){return st},set stato(v){st=v},get velo(){return velo}, get braccio(){return braccio},get yaw(){return yaw},set yaw(v){yaw=v},acc,wn,U,passo,prova:()=>{ const r=tuffo(); st='terra'; return r; },
    entra(p,y){ interrompiPasseggio(); AT.nuovo=true; AT.ge=null; AT.re=0; sfioro.sonda=0; attivo=true; pos.copy(p); const g=terra(pos,1.5,60); if(g) pos.y=g.point.y; sicuro.copy(pos); ultimo.copy(pos); yaw=y; velo=0; vel.set(0,0,0); st='terra'; quatto=false; primo=true; campiona('fermo',0,U); copia(U,Z); sf=0; pagliai(); PR.mostra(true); gr=mirato=null; CO?.mostra(true); SA.via(); SC?.mostra(true); vede.fill(-1); for(const q of fieno) q.o.visible=true; if(!gente.ostacoli.includes(osta)) gente.ostacoli.push(osta); if(citta) el().hidden=false; sguardo.yaw=y+Math.PI; sguardo.pit=-.14; },
    esci(){ attivo=false; if(fovU>0) cam.fov=fovB; fovU=-1; fovS=0; sl=0; cam.updateProjectionMatrix(); PR.mostra(false); CO?.mostra(false); SC?.mostra(false); SA.via(); gr=null; const i=gente.ostacoli.indexOf(osta); if(i>=0) gente.ostacoli.splice(i,1); for(const m of [...H.liv,H.omb]) m.visible=false; sporta?.mostra(false,false,0); sporta?.azzera(); cintura?.mostra(false,false); el().hidden=true; $('#gtuffo').hidden=true; $('#gscheda').hidden=true; belT=0; for(const q of fieno) q.o.visible=false; },
    zoom(d){ dist=lim(dist*Math.exp(d*.0012),1.8,9); },
    set penna(p){ penna=p; }, get penna(){ return penna; },
    disegna(forza){ osta.x=pos.x; osta.z=pos.z; osta.y=pos.y; osta.v=st==='terra'?velo:0; osta.dx=Math.sin(yaw); osta.dz=Math.cos(yaw); osta.su=attivo&&(st==='parete'||st==='scala'||st==='aria'&&!!presa); suK+=((osta.su?1:0)-suK)*.035; F.GUARDA.value.set(pos.x,pos.y+1.1,pos.z,attivo?1+suK:0); { const o=regia?.occhi; if(o) F.OCCHI.value.set(o[0],o[1],o[2],o[3]); else F.OCCHI.value.w=0; } if(!attivo) return; illumina(); if(regia?.luce) LU[0]=Math.max(LU[0],regia.luce); LUv.fromArray(LU); PR.aggiorna(pos,st==='parete'||st==='aria'&&!!presa); const d=cam.position.distanceTo(pos), l=d<9||regia?0:1; regia?.veste?.disegna(velato||nasc?0:1,VEL); H.liv.forEach((m,i)=>F.scrivi(m,i===l&&!nasc&&!velato&&st!=='fieno'?1:0,VEL)); F.scrivi(H.omb,velato?0:1,VEL); sporta?.mostra(!nasc&&!velato&&st!=='fieno',!velato,d); cintura?.mostra(!nasc&&!velato&&st!=='fieno',!velato); }};
}
