// La corda 105: gli stivali sulla fune, poi si allarga; si stacca mentre la macchina comincia a scendere nella via
(()=>{ const s=savona,e=s.eroe,B=BANCO,{lisc,mix}=B,T=s.tasti,PI=Math.PI; const via=TRAI([[20,-73,22.5,-238,-56,17,-235,50],[60,-72,22.2,-237.2,-58,16.5,-235,52],[95,-70.6,21.9,-236.8,-56,16,-234.5,54],[118,-66,17.8,-235.5,-48,10,-233,58]]);
 const vicino=(j,[x,y,z])=>({p:[x-1.0,y+.14,z-.56],q:[x+.05,y+mix(.22,.34,j/30),z-.05],f:44,near:.06}), fonde=(A,C,k)=>({p:A.p.map((v,i)=>mix(v,C.p[i],k)),q:A.q.map((v,i)=>mix(v,C.q[i],k)),f:mix(A.f,C.f,k),near:k<.5?(A.near||.12):.12});
 const filo=S=>{ const q=e.corde.L[105], g=e.corde.punto(q,1.2); e.pos.copy(g); const d=q.b.clone().sub(q.a); S.a=Math.atan2(d.x,d.z); e.yaw=S.a; s.dir=[S.a+PI,-.1]; e.attrezzi.sulFilo(q,1.2,d.normalize()); };
 RIPRESE.corda5={ora:16.3,n:112,fissa:1,libera:1,p:[-62.5,20,-235],a:2.6,carica:160,carica2:30,prima:()=>{ for(let i=0;i<9;i++) e.visti.add(i); },
  async prepara(S){ filo(S); B.cam=()=>vicino(0,e.pos.toArray()); await B.carica(30); filo(S); },
  ogni(j,S){ if(!j) filo(S); T.add('KeyW'); s.dir=[S.a+PI,-.1]; },
  cam(j,S){ const h=e.pos.toArray(); return j<=18?vicino(j,h):fonde(vicino(Math.min(j,30),h),via(Math.max(j,20)),lisc((j-18)/78)); } }; })();
// per l'ordine della giornata: la corda viene prima del volo nel vicolo
RIPRESE.corda7={...RIPRESE.corda5,ora:14};
