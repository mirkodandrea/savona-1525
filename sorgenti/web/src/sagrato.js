// Lo specchio del sagrato: il marmo lucidato riflette la cattedrale, il cielo e le case intorno. Una ripresa da sotto il pavimento, a meta' risoluzione, solo quando si e' li' vicino.
// Il materiale 'scacchi' la legge in materiali.js: sfocata secondo la ruvidita' di ogni lastra, piu' forte di striscio (Fresnel) e sul nero, che non ha un colore proprio che la copra.
import * as THREE from 'three'; import { uni } from './materiali.js';
export const QUOTA=26.04, CENTRO=new THREE.Vector3(-23,26,-23.9); const SI=/^(cattedrale|citta|fortificazioni|chiese|tetti|savona|cielo|volta|nubi)/, NO=/\|scacchi(_e)?$/;
export function creaSagrato({S,R,px}){
  const rt=new THREE.WebGLRenderTarget(8,8,{samples:4,type:THREE.HalfFloatType,generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter,magFilter:THREE.LinearFilter}), oc=new THREE.PerspectiveCamera(), M=uni.uSpM.value, dim=new THREE.Vector2(), n=new THREE.Vector3(0,1,0), pl=new THREE.Plane(), c4=new THREE.Vector4(), q=new THREE.Vector4(), dir=new THREE.Vector3(), su=new THREE.Vector3(); uni.uSpR.value=rt.texture;
  let ultima=-1, via=[], quando=0; const pp=new THREE.Vector3(1e9,0,0), pd=new THREE.Vector3(), fr=new THREE.Frustum(), mt=new THREE.Matrix4(), piazza=new THREE.Box3(new THREE.Vector3(-41,QUOTA-.1,-42),new THREE.Vector3(-7,QUOTA+.1,-6));
  const nome=o=>{ for(let p=o;p&&p!==S;p=p.parent){ const k=p.userData.nome||p.name; if(k) return k; } return ''; };
  const lista=()=>{ via=[]; S.traverse(o=>{ if(!(o.isMesh||o.isPoints||o.isSprite||o.isLine)) return; const k=nome(o); if(o.userData.cielo||o.material?.isShaderMaterial&&o.renderOrder<0) return; if(!SI.test(k)||NO.test(k)) via.push(o); }); };
  return { get stato(){ return {k:uni.uSpK.value,w:rt.width,via:via.length}; },
    riprendi(cam,{fuori,liv,ora,grezzo}){ const d=cam.position.distanceTo(CENTRO), vuole=fuori&&liv<2&&d<62&&cam.position.y>QUOTA+.25; uni.uSpK.value=vuole?1-THREE.MathUtils.smoothstep(d,44,60):0; if(!vuole||uni.uSpK.value<=0) return;
      if(!fr.setFromProjectionMatrix(mt.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse)).intersectsBox(piazza)) return;
      // a ogni fotogramma in cui la camera si muove: a fotogrammi alterni il riflesso andava a scatti rispetto al pavimento. A camera ferma basta ogni tanto
      cam.getWorldDirection(dir); if(ora-ultima<.25&&ora>=ultima&&pp.distanceToSquared(cam.position)<1e-8&&pd.dot(dir)>1-1e-9) return; ultima=ora; pp.copy(cam.position); pd.copy(dir);
      if(ora-quando>1.2||ora<quando||!via.length){ lista(); quando=ora; }
      R.getSize(dim).multiplyScalar(px()).floor(); const f=liv?.33:.5, w=Math.max(64,Math.round(dim.x*f)), h=Math.max(64,Math.round(dim.y*f)); if(rt.width!==w||rt.height!==h) rt.setSize(w,h);
      cam.getWorldDirection(dir); oc.position.copy(cam.position).setY(2*QUOTA-cam.position.y); su.set(0,1,0).applyQuaternion(cam.quaternion); su.y*=-1; su.negate(); dir.y*=-1; oc.up.copy(su); oc.lookAt(dir.add(oc.position)); oc.near=cam.near; oc.far=cam.far; oc.updateMatrixWorld(); oc.projectionMatrix.copy(cam.projectionMatrix);
      M.set(.5,0,0,.5, 0,.5,0,.5, 0,0,.5,.5, 0,0,0,1).multiply(oc.projectionMatrix).multiply(oc.matrixWorldInverse);
      // il piano vicino diventa il pavimento: niente di cio' che sta sotto entra nel riflesso
      pl.setFromNormalAndCoplanarPoint(n,su.set(0,QUOTA+.01,0)).applyMatrix4(oc.matrixWorldInverse); c4.set(pl.normal.x,pl.normal.y,pl.normal.z,pl.constant); const P=oc.projectionMatrix.elements; q.set((Math.sign(c4.x)+P[8])/P[0],(Math.sign(c4.y)+P[9])/P[5],-1,(1+P[10])/P[14]); c4.multiplyScalar(2/c4.dot(q)); P[2]=c4.x; P[6]=c4.y; P[10]=c4.z+1; P[14]=c4.w; oc.projectionMatrixInverse.copy(oc.projectionMatrix).invert();
      const spenti=via.filter(o=>o.visible), om=R.shadowMap.needsUpdate, au=R.shadowMap.autoUpdate, t=R.getRenderTarget(), k=uni.uSpK.value; spenti.forEach(o=>o.visible=false); R.shadowMap.autoUpdate=false; R.shadowMap.needsUpdate=false; uni.uSpK.value=0; uni.uSpR.value=null;
      try{ grezzo(()=>{ R.setRenderTarget(rt); R.clear(); R.render(S,oc); }); } finally { R.setRenderTarget(t); R.shadowMap.autoUpdate=au; R.shadowMap.needsUpdate=om; uni.uSpK.value=k; uni.uSpR.value=rt.texture; spenti.forEach(o=>o.visible=true); } } }; }
