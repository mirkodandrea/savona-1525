// Prima la forma, poi il colore. I materiali della citta' sono cari e in strada una casa ne copre altre tre: la scheda video li calcolava tutti, anche dove poi non si vedevano (meta' del fotogramma).
// Le celle qui attorno si disegnano prima senza colore, solo in profondita', un soffio piu' indietro: quello che sta dietro si scarta subito e l'immagine non cambia di un punto.
import * as THREE from 'three';
const RAGGIO=15, STRATO=30;      // STRATO: lo vede solo la camera di chi guarda, non le ombre ne' i riflessi
// solo materiali pieni: niente fori, vento, trasparenze. Gli strati di materiali.js vengono verso chi guarda, la sagoma va indietro: resta dietro a tutti
const PIENI=['terra','terraf','concio','pietra','mattone','intonaco','intonaco2','muratura','marmo','marmov','tetto','lavagna','strisce','calce','calcina','buio','legno','selciato','roccia','mountainside','rock_face_02','boulder_01'];
export function creaDavanti({S,cam,lod,mats}){      // i conti della posizione sono quelli di three, passo per passo: rifatti in altro ordine davano qualche pixel sbagliato
  const M=new THREE.ShaderMaterial({colorWrite:false,polygonOffset:true,polygonOffsetFactor:1,polygonOffsetUnits:2,vertexShader:'void main(){\n#include <begin_vertex>\n#include <project_vertex>\n}',fragmentShader:'void main(){ gl_FragColor=vec4(0.); }'});
  const buoni=new Set(PIENI.map(n=>mats[n]).filter(m=>m&&!m.transparent&&m.depthWrite)), sagome=new Map(); cam.layers.enable(STRATO);
  const sagoma=c=>{ const m=new THREE.Mesh(c.m.geometry,M); m.name='sagoma'; m.layers.set(STRATO); m.renderOrder=-5; m.matrixAutoUpdate=false; m.matrix.copy(c.m.matrixWorld); m.matrixWorld.copy(c.m.matrixWorld); m.raycast=()=>{}; S.add(m); sagome.set(c,m); return m; };
  // subito prima di disegnare: la forma e' quella scelta adesso per la cella; il materiale si guarda ogni volta perche' la visita guidata ne mette di tagliati
  return { M, sagome, aggiorna(){ for(const c of lod.celle){ const si=c.d<RAGGIO&&c.m.visible&&buoni.has(c.m.material); let m=sagome.get(c); if(si){ m??=sagoma(c); m.geometry=c.m.geometry; m.visible=true; } else if(m) m.visible=false; } } }; }
