// La mappa a penna del gioco anche nella visita: qui e' gia' tutta disegnata e senza missioni. Un clic porta a piedi in quel punto, o davanti a uno dei luoghi delle schede. I nomi delle vie compaiono anche passeggiando.
import * as THREE from 'three'; import { creaMappa } from './mappa.js'; import { creaVie, dove, asse } from './vie.js'; import { BELVEDERI } from './eroe.js'; import { leggiGriglia } from './griglia.js';
export function creaCarta({cam,tasti,joy,cursore,uni,lancia,terreno,arriva,luoghi,apriLuogo}){
  const el=document.querySelector('#gioco'), v=new THREE.Vector3(), d=new THREE.Vector3(); let G=null; const griglia=()=>leggiGriglia().then(g=>G=g).catch(e=>console.warn('passi',e.message));
  const io={BELVEDERI,visti:new Set(BELVEDERI.map((_,i)=>i)),get pos(){return cam.position},get yaw(){ cam.getWorldDirection(d); return Math.atan2(d.x,d.z); },riprendi(){}};
  const suolo=(x,z)=>terreno(v.set(x,0,z))?.point.y??0;
  // la griglia e' del gioco: sotto il punto ci deve essere davvero il suolo, e non l'acqua accanto a un molo (si sa quando le superfici sono pronte)
  const sotto=(x,y,z)=>{ const r=lancia(v.set(x,y+1.06,z),d.set(0,-1,0),40); return r===null||!!r&&Math.abs(r.point.y-y)<1.2&&r.point.y>.3; };
  // il punto percorribile piu' vicino entro 25 metri, col nome della via o della piazza; svelta = senza controllare il suolo, per seguire il puntatore
  const cerca=(x,z,svelta)=>{ const p=G?.vicina(x,z,25,24,svelta?undefined:sotto); if(!p) return null; p.nome=dove(p.x,p.z)?.n||''; return p; };
  // appena arrivati si guarda lungo la via, dalla parte piu' aperta: mai contro un muro
  function verso(p){ const via=asse(p.x,p.z); let b=0,bd=-1; v.set(p.x,p.y+1.66,p.z); const L=Array.from({length:32},(_,i)=>{ const a=i*Math.PI/16; d.set(-Math.sin(a),0,-Math.cos(a)); let l=60; for(const h of [1.66,.8]){ v.y=p.y+h; l=Math.min(l,lancia(v,d,60)?.distance??60); } return l; });
    for(let i=0;i<32;i++){ const a=i*Math.PI/16, l=Math.min(L[i],L[(i+1)%32]*1.6,L[(i+31)%32]*1.6), k=via?.55+.45*Math.abs(-Math.sin(a)*via[0]-Math.cos(a)*via[1])**4:1; if(l*k>bd){ bd=l*k; b=a; } } return b; }
  function vai(x,z){ if(!G){ griglia().then(()=>G&&vai(x,z)); return true; } const p=cerca(x,z); if(!p) return false; arriva(p); return true; }
  const mappa=creaMappa({eroe:io,consegne:()=>null,tasti,joy,cursore,visita:{cerca,arriva,suolo,luoghi,apriLuogo,griglia:()=>G,prepara:griglia}}), vie=creaVie({eroe:io,uni}); let su=false;
  // il cartellino della mappa vive nello strato del gioco: nella visita se ne mostra solo quella parte
  return { mappa, vie, vai, cerca, verso, griglia, mostra(si){ if(si===su) return; su=si; el.hidden=!si; el.classList.toggle('visita',si); if(!si) mappa.chiudi(); }, passo(dt){ mappa.passo(dt); if(!mappa.aperta) vie.aggiorna(dt,false); return mappa.aperta; } }; }
