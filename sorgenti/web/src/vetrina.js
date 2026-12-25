// Giro d'apertura: la camera passa da sola, senza voce, fra i luoghi piu' belli; si ferma al primo tocco.
import * as THREE from 'three'; import { C } from './luoghi.js'; import { anticipa, pronta } from './celle.js';
// v = scheda mostrata; da, a = percorsi di camera e soggetto; s = durata; r = regia (voci in cinema.js)
const GIRO=[
 {v:0,da:[[420,26,330],[300,30,255],[215,34,190]],a:[[10,24,-60],[8,26,-45]],ora:6.4,s:15,r:{z:[1.6,1],caldo:[.4,.15],ev:[-.7,0]}},
 {v:1,da:[C(-46,46,22),C(-36,26,13),C(-26,9,4)],a:[C(6,0,12),C(2,0,8)],ora:16.4,s:13,r:{z:[1.35,1],caldo:.15}},
 {v:2,da:[C(3.5,.5,1.8),C(12,.3,2),C(20,0,2.7)],a:[C(40,0,4.5),C(48,0,4.5)],ora:15.6,s:14,r:{z:[1,1.45],ap:.9,f:[13,0,.15,.5],ev:[-.5,.05],caldo:.12}},
 {v:7,da:[[215,62,-420],[165,52,-370],[128,44,-338]],a:[[73,30,-329],[73,34,-329]],ora:10,s:13,r:{z:[1,1.45],ap:1.2,rollio:[-1.2,.4]}},
 {v:6,da:[[318,34,-338],[272,22,-352],[214,8,-356]],a:[[170,8,-405],[150,9,-415]],ora:8.7,s:13,r:{z:[1.5,1],caldo:.1,ap:1.3}},
 {v:3,da:[C(84,-16,2),C(82,2,4),C(76,20,9),C(66,25,18),C(59,6,29),C(44,-13,33)],a:[C(58,0,3.5),C(58,0,3.5),C(59,-4,5),C(74,-24,9),C(104,-10,23),C(91,28,27)],ora:17.6,s:21,r:{z:[1.15,1],ap:.2,caldo:[.1,.3],ev:[-.2,-.1],rollio:[-2,2],mano:.5}},
 {v:9,da:[[330,70,-520],[290,62,-470],[262,56,-430]],a:[[130,8,-400],[100,10,-360]],ora:17.3,s:14,r:{z:[1,1.35],caldo:[.1,.25]}}];
const V=p=>new THREE.Vector3(...p);
export function creaVetrina({cam,orb,cinema,fov,imposta,mostra,leggera,dopo}){
  let i=0, t=0, attiva=false, sc=null, primo=false; const nero=document.querySelector('#vnero');
  function scena(n){ i=n%GIRO.length; const g=GIRO[i]; t=0; primo=true; sc={...g,p:new THREE.CatmullRomCurve3(g.da.map(V),false,'centripetal'),q:new THREE.CatmullRomCurve3(g.a.map(V),false,'centripetal')}; mostra(g.v); imposta(g.ora,true); anticipa([...g.da,GIRO[(i+1)%GIRO.length].da[0]]); }
  function passo(dt){ if(t>0||pronta(V(sc.da[0]))) t+=Math.min(dt,.05); if(t>=sc.s) scena(i+1); const u=t/sc.s, e=.7*u+.3*u*u*(3-2*u); sc.p.getPoint(e,cam.position); sc.q.getPoint(e,orb.target); cam.lookAt(orb.target); cinema.passo(dt,cam.position.distanceTo(orb.target),sc.r,u,fov(),primo,leggera()); primo=false; nero.style.opacity=Math.max(0,1-Math.min(t,sc.s-t)/.7); }
  function avvia(){ attiva=true; orb.enabled=false; cinema.accendi(); document.body.classList.add('vetrina'); scena(0); for(const n of ['pointerdown','wheel','keydown']) addEventListener(n,ferma,{capture:true,passive:true}); }
  function ferma(){ if(!attiva) return; attiva=false; for(const n of ['pointerdown','wheel','keydown']) removeEventListener(n,ferma,{capture:true}); nero.style.opacity=0; document.body.classList.remove('vetrina'); cinema.spegni(); orb.enabled=true; const d=new THREE.Vector3(0,0,-1).applyQuaternion(cam.quaternion), l=Math.max(3,cam.position.distanceTo(orb.target)); orb.target.copy(cam.position).addScaledVector(d,l); dopo(); }
  return { avvia, ferma, passo, salta(n,s=0){ scena(n); t=s; }, get attiva(){ return attiva; }, get stato(){ return {i,t}; } }; }
