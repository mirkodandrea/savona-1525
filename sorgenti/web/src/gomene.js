// Le cime d'ormeggio: dalla cubia della barca alla bitta (o giu' all'ancora). Il capo a bordo segue lo scafo che dondola, la pancia della corda si distende e si riprende. Posti da generatore/impacchetta.py (grado I).
import * as THREE from 'three';
const N=12, K=5;
export function creaGomene(S,D,navi,uni){ if(!D.length) return null;
  const L=D.map(([i,x,y,z,a,b,c,l])=>{ navi[i].cima=true; const t=navi[i][0]; return {n:navi[i],p:new THREE.Vector3(x,y,z),q:new THREE.Vector3(a,b,c),l,r:/gozzo/.test(t)?.014:/leudo/.test(t)?.020:/galea|carav/.test(t)?.030:.036}; });
  const P=new Float32Array(L.length*(N+1)*K*3), Q=new Float32Array(P.length), U=new Float32Array(L.length*(N+1)*K*2), I=[];
  L.forEach((o,j)=>{ const b=j*(N+1)*K; for(let i=0;i<=N;i++) for(let k=0;k<K;k++){ const v=b+i*K+k; U[v*2]=k/K; U[v*2+1]=i; if(i<N){ const w=b+i*K+(k+1)%K; I.push(v,v+K,w,w,v+K,w+K); } } });
  const g=new THREE.BufferGeometry(), ap=new THREE.BufferAttribute(P,3), an=new THREE.BufferAttribute(Q,3); ap.setUsage(THREE.DynamicDrawUsage); an.setUsage(THREE.DynamicDrawUsage); g.setAttribute('position',ap); g.setAttribute('normal',an); g.setAttribute('uv',new THREE.BufferAttribute(U,2)); g.setIndex(I);
  const m=new THREE.MeshStandardMaterial({color:new THREE.Color(.30,.225,.135),roughness:.95});
  const o=new THREE.Mesh(g,m); o.name='gomene'; o.frustumCulled=false; o.receiveShadow=true; S.add(o);
  const a=new THREE.Vector3(), d=new THREE.Vector3(), t=new THREE.Vector3(), u=new THREE.Vector3(), w=new THREE.Vector3(), c=new THREE.Vector3(), SU=new THREE.Vector3(0,1,0); let prima=true;
  return { o, L, aggiorna(cam){ let v=0; const px=Math.tan(cam.fov*Math.PI/360)*2/innerHeight; let vivo=false;
    L.forEach((r,j)=>{ if(r.via){ if(!r.tolta){ r.tolta=true; vivo=true; P.fill(0,j*(N+1)*K*3,(j+1)*(N+1)*K*3); } return; } r.tolta=false; const lon=r.q.distanceTo(cam.position); if(!r.n.mat||!prima&&lon>320) return; vivo=true; v=j*(N+1)*K*3; a.copy(r.p).applyMatrix4(r.n.mat); d.subVectors(r.q,a); const D=d.length(), len=r.len??=D*(1+r.l), f=Math.sqrt(Math.max(.0004,.375*(len/D-1)))*D, R=Math.max(r.r,px*lon*.55);      // mai piu' sottile di un pixel
      for(let i=0;i<=N;i++){ const s=i/N; c.copy(a).addScaledVector(d,s); c.y-=4*f*s*(1-s); t.copy(d); t.y-=4*f*(1-2*s); t.normalize(); u.crossVectors(t,SU).normalize(); w.crossVectors(u,t); for(let k=0;k<K;k++){ const e=k/K*Math.PI*2, C=Math.cos(e), Z=Math.sin(e); for(let h=0;h<3;h++){ const y=u.getComponent(h)*C+w.getComponent(h)*Z; Q[v]=y; P[v++]=c.getComponent(h)+y*R; } } } });
    prima=false; if(vivo) ap.needsUpdate=an.needsUpdate=true; } }; }
