// Chi affida una consegna e chi la riceve: una persona in bottega, con cui si parla. Nomi, clienti e battute sono inventati; quello che raccontano del mestiere segue le fonti.
import * as THREE from 'three'; import { lingua } from './lingua.js'; import MISSIONI from '../data/missioni.json';
export const t=c=>c[lingua()==='en'?1:0];
// dove sta in piedi chi lavora, in coordinate della stanza: dietro il banco, dove c'e'
export const POSTO={fornaio:[.35,-3.62],speziale:[.1,-3.75],taverna:[-.3,-3.3],barbiere:[.5,-2.9],calzolaio:[.5,-3.4],fondaco:[.2,-3.2],lanaiolo:[0,-2.1],berrettaio:[.5,-2.8],pignattaro:[0,-2.6]};
export const VOCI=Object.fromEntries(MISSIONI.map(q=>[q.id,{da:q.da,a:q.a}]));      // battute e persone: scene/consegne.scena
export function creaDialoghi({cam,eroe,tasti,joy,lancia}){
  const $=q=>document.querySelector(q), box=$('#gdialogo'), AV=['KeyE','Space','Enter','PadA','PadX'], NO=['KeyQ','PadB'], P=new THREE.Vector3(), Q=new THREE.Vector3(), H=new THREE.Vector3(); let d=null, prima=true, blocco=false, tocco=0, fov=0, cambio=0;
  const giu=l=>l.some(k=>tasti.has(k));
  function mostra(){ const r=d.righe[d.k], ult=d.k===d.righe.length-1; $('#gdnome').textContent=t(d.chi.n); $('#gdmest').textContent=t(d.chi.m); $('#gdtesto').textContent=t(r); const s=ult&&d.scelta; $('#gdsi').lastChild.textContent=' '+(s?t(['Ci penso io','Leave it to me']):ult?t(['A presto','See you']):t(['Continua','Go on'])); $('#gdno').hidden=!s; $('#gdno').lastChild.textContent=' '+t(['Non ora','Not now']); box.classList.remove('entra'); void box.offsetWidth; box.classList.add('entra'); d.g.dice='parla'; d.g.diceT=1.2+t(r).length*.045; }
  function chiudi(si){ const q=d; d=null; blocco=true; box.hidden=true; document.body.classList.remove('dialogo'); q.g.dice=null; q.g.ascolta=false; q.fine?.(si); }
  const avanti=()=>{ if(!d) return; if(d.k<d.righe.length-1){ d.k++; mostra(); } else chiudi(true); };
  // con il puntatore catturato il tasto sinistro vale "continua"; altrimenti si toccano i pulsanti
  addEventListener('pointerdown',e=>{ if(!d) return; const b=e.target.closest?.('#gdsi,#gdno'); if(b?.id==='gdno') tocco=-1; else if(b||document.pointerLockElement||e.target.closest?.('#gdialogo')&&!d.scelta) tocco=1; else return; e.preventDefault(); e.stopPropagation(); },true);
  return { get chi(){return d?.g||null}, get attivo(){return !!d}, get blocca(){return !!d||blocco},
    apri(q){ d={k:0,...q}; prima=true; tocco=0; $('#gscheda').hidden=true; box.hidden=false; document.body.classList.add('dialogo'); q.g.ascolta=true; mostra(); },
    chiudi(){ if(d) chiudi(false); blocco=false; },
    // i tasti arrivano qui e non al personaggio, che intanto sta fermo e si volta verso chi parla
    prima(dt){ if(fov){ cam.fov=fov; fov=0; cam.updateProjectionMatrix(); } const a=giu(AV), n=giu(NO); if(blocco&&!d&&!a&&!n) blocco=false; if(!d) return; if((a&&!prima)||tocco>0) avanti(); else if((n&&!prima||tocco<0)&&d.scelta&&d.k===d.righe.length-1) chiudi(false); prima=a||n; tocco=0; if(d){ const w=Math.atan2(d.g.x-eroe.pos.x,d.g.z-eroe.pos.z), e=Math.atan2(Math.sin(w-eroe.yaw),Math.cos(w-eroe.yaw)); eroe.yaw+=e*Math.min(1,dt*7); } },
    // un'inquadratura per chi parla, all'altezza degli occhi, appena di lato
    camera(){ if(!d) return; const g=d.g; H.set(eroe.pos.x-g.x,0,eroe.pos.z-g.z); const D=H.length()||1; H.divideScalar(D); const l=d.lato??=(()=>{ const f=s=>{ P.set(g.x,g.y+1.45,g.z); Q.set(H.x-H.z*.30*s,0,H.z+H.x*.30*s).normalize(); return lancia(P,Q,2.2)?.distance??2.2; }, a=f(1), b=f(-1); return a>=b?1:-1; })(); Q.set(H.x-H.z*.30*l,0,H.z+H.x*.30*l).normalize(); P.set(g.x,g.y+1.47*g.s,g.z); const r=lancia(P,Q,2), L=Math.max(.9,Math.min(1.75,(r?.distance??2)-.18)); fov=cam.fov; cam.position.copy(P).addScaledVector(Q,L); cam.position.y+=.05; H.set(g.x,g.y+1.36*g.s,g.z); cam.up.set(0,1,0); cam.lookAt(H); cam.fov=innerWidth<innerHeight?52:38; cam.updateProjectionMatrix(); } }; }
