// Barche che si toccano: una forma da urto per ogni tipo di scafo, una copia per barca, che dondola con lei. Solo nel gioco.
// Le cime d'ormeggio che arrivano in banchina diventano corde del gioco (corde.js): ci si cammina e ci si appende, e il capo di bordo segue lo scafo.
import * as THREE from 'three'; import { MeshBVH } from 'three-mesh-bvh';
const DURE=/\|(scafo|trave|coperta|legno|buio)$/;      // vele, ferri, stoffe e bandiere non fermano nessuno
export function creaBarche(solidi){
  const L=[], mat=new THREE.MeshBasicMaterial({side:THREE.DoubleSide}), v=new THREE.Vector3(), M=new THREE.Matrix4();
  return { L,
    // va chiamata prima che la forma salga sulla scheda video: dopo, i vertici non sono piu' in memoria
    aggiungi(forme,navi){ const P=[], I=[]; for(const m of forme){ if(!DURE.test(m.userData.nome)) continue; const a=m.geometry.attributes.position, ix=m.geometry.index, n=P.length/3; for(let i=0;i<a.count;i++){ v.fromBufferAttribute(a,i).applyMatrix4(m.matrixWorld); P.push(v.x,v.y,v.z); } const r=m.geometry.drawRange, f=Math.min(ix.count,r.start+r.count); for(let i=r.start;i<f;i++) I.push(ix.getX(i)+n); }
      if(!I.length) return; const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(P,3)); g.setIndex(I); g.computeBoundingBox(); g.computeBoundingSphere(); g.boundsTree=new MeshBVH(g);
      for(const n of navi){ const m=new THREE.Mesh(g,mat); m.name='barca'; m.matrixAutoUpdate=false; m.userData={urto:g,mobile:.7,nave:n,delta:new THREE.Matrix4(),inv:new THREE.Matrix4()}; n.cima=true; L.push(m); solidi.push(m); } },
    // si muovono solo quelle attorno a p; le altre si rimettono a posto quando ci si avvicina
    aggiorna(p){ if(L.length&&!L[0].userData.pronta) solidi.versione++; for(const m of L){ const u=m.userData, n=u.nave; if(!n.mat) continue; if(u.pronta&&Math.hypot(n[1]-p.x,n[2]-p.z)>60){ u.lontana=true; continue; } if(u.pronta&&!u.lontana) u.delta.multiplyMatrices(n.mat,u.inv); else u.delta.identity(); u.lontana=false; u.pronta=true; m.matrix.copy(n.mat); m.matrixWorld.copy(n.mat); u.inv.copy(n.mat).invert(); } },
    // chi sta a bordo si sposta con la barca, una volta per fotogramma
    porta(m,p){ p.applyMatrix4(m.userData.delta); m.userData.delta.identity(); },
    corde(gomene){ if(!gomene) return []; return gomene.L.filter(o=>o.q.y>1&&o.n.mat).map(o=>{ const a=o.p.clone().applyMatrix4(o.n.mat); return {t:'corda',a:a.toArray(),b:o.q.toArray(),lasco:Math.max(.02,Math.min(.035,o.l)),r:Math.max(.02,o.r),capo:q=>q.copy(o.p).applyMatrix4(o.n.mat),via:s=>{ o.via=s; }}; }); } };
}
