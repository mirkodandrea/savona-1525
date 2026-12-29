import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { vv } from './versione.js';

// Vani del tessuto procedurale, in metri scena. Le quote servono all'anteprima.
const vani = [
  ['richermo','Quarda Superiore 26',159.443,5.668,-531.327,.896,1.52,[.87,.85,.82]],
  ['undici','Quarda Superiore 11',111.353,5.946,-471.702,-2.279,1.54,[1.34,1.35,1.31]],
  ['arco','Via Orefici 2',88.827,6.209,-437.483,-1.727,1.57,[.97,1,1.03]],
  ['sacco','Sacco-Multedo · XVII secolo',80.922,6.731,-445.039,-.573,1.48,[1,.94,.83]],
  ['tredici','Via Pia 13',62.233,7.173,-447.797,1.67,1.37,[1.24,1.25,1.22]]
];
const prova=new URLSearchParams(location.search).get('portale');
export const anteprima=vani.some(([id])=>id===prova);
export const dettaglio=anteprima&&new URLSearchParams(location.search).has('dettaglio');
export function vistaPortale(){
  const [,n,x,y,z,t,h]=vani.find(([id])=>id===prova);
  document.title=n+' · Savona';
  for(const id of ['sopra','quadro','sotto']) document.getElementById(id).style.display='none';
  if(dettaglio){
    const y0=y+({richermo:2.5,arco:2.87,undici:2.52,sacco:2.42,tredici:2.44})[prova];
    return {n,l:0,c:'I',t:'Fregio',da:[x-1.42*Math.sin(t)+1.2*Math.cos(t),y0-.31,z-1.42*Math.cos(t)-1.2*Math.sin(t)],a:[x,y0,z]};
  }
  const scorcio=new URLSearchParams(location.search).has('scorcio');
  const d=scorcio?2.45:prova==='sacco'?2.35:3.15;
  const lato=scorcio?1.32:0;
  return {n,l:0,c:'I',t:'Studio del portale · collocazione approssimativa',
    da:[x-d*Math.sin(t)+lato*Math.cos(t),y+h,z-d*Math.cos(t)-lato*Math.sin(t)],a:[x,y+h,z]};
}

export async function portali(S,P,mats){
  const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(vv('data/portali.glb'));
  for(const [id,,x,,z,,,rgb] of vani){
    if(id==='sacco'&&prova!==id) continue;
    const mesh=scene.getObjectByName(id);
    for(const q of P){
      if(q?.tipo!=='porta') continue;
      const i=q.p.findIndex(p=>Math.hypot(p.x-x,p.z-z)<.05);
      if(i<0) continue;
      const chiaro=id==='sacco', pietra=chiaro?mats.marmov:mats.lavagna;
      // Come i battenti in vita.js, gli intagli spariscono a 130 metri.
      const o=new THREE.LOD();
      o.addLevel(mesh,0);
      o.addLevel(new THREE.Group(),130);
      mesh.material=new THREE.MeshStandardMaterial({
        map:pietra.map,normalMap:pietra.normalMap,roughnessMap:pietra.roughnessMap,
        aoMap:pietra.roughnessMap,aoMapIntensity:.65,metalness:0,
        roughness:chiaro?.84:.96,normalScale:new THREE.Vector2(.56,.56),
        color:new THREE.Color().setRGB(...rgb)
      });
      if(id!=='sacco') o.position.z=.09;
      if(id==='arco'){
        // Sopraluce fisso sulla battuta interna dell'arco.
        const legno=new THREE.MeshStandardMaterial({map:mats.legno.map,
          normalMap:mats.legno.normalMap,roughnessMap:mats.legno.roughnessMap,color:0x684d39});
        const sagoma=new THREE.Shape();
        sagoma.absarc(0,0,.61,0,Math.PI,false);
        sagoma.closePath();
        const lunetta=new THREE.Mesh(new THREE.ExtrudeGeometry(sagoma,{
          depth:.045,curveSegments:32,bevelEnabled:false
        }),legno);
        lunetta.position.set(0,2.1,-.234);
        lunetta.receiveShadow=true;
        o.add(lunetta);
      }
      o.rotation.y=Math.PI;
      o.updateMatrix();
      o.applyMatrix4(q.M[i]);
      mesh.receiveShadow=true;
      mesh.castShadow=true;
      if(dettaglio&&id===prova){
        const luce=new THREE.PointLight(0xffefd8,5,4);
        luce.position.set(1.05,3.2,.95);
        o.add(luce);
      }
      S.add(o);
      break;
    }
    if(mesh.parent?.parent!==S) console.warn('Portale da riallineare',id);
  }
}
