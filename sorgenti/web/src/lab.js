import {creaGamepad} from './gamepad.js';
// Banco pose isolato. Campioni delle clip e mesh reali, senza fisica e IA.
import * as T from 'three';
import {MeshBVH} from 'three-mesh-bvh';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
import {pausaPassante} from './riposo.js';
import {creaEroe} from './eroe.js';
import {VESTI,STOFFA,DRAPPO} from './vesti.js';
import {cingiManichino} from './cintura.js';
import {ossatura} from './vincoli.js';
import {fasePasso,pesoNuoto,ritmoNuoto} from './andature.js';

const $=s=>document.querySelector(s), menu=$('#scena'), barra=$('#tempo');
const leggi=async n=>{
  const r=await fetch('data/gente'+n);
  if(!r.ok) throw Error('Manca data/gente'+n);
  return n==='.json'?r.json():r.arrayBuffer();
};
const [j,mesh,mov]=await Promise.all(['.json','.bin','_mov.bin'].map(leggi)).catch(e=>{
  $('output').textContent=e.message; throw e;
});
const {fps,ossa,padri:PAD,nf}=j, N=ossa.length;
const IX=Object.fromEntries(ossa.map((n,i)=>[n,i])), ORD=[];
while(ORD.length<N) for(let i=0;i<N;i++)
  if(!ORD.includes(i)&&(PAD[i]<0||ORD.includes(PAD[i]))) ORD.push(i);
const M=Object.fromEntries(j.mov.map(m=>[m.n,{...m,d:(m.f-1)/fps}]));
const mondo=new T.Scene(), camera=new T.PerspectiveCamera(32,1,.05,60);
const r=new T.WebGLRenderer({canvas:$('canvas'),antialias:true});
r.setPixelRatio(Math.min(2,devicePixelRatio));
r.setClearColor(0x20343e);
const controlli=new OrbitControls(camera,r.domElement);
controlli.target.set(0,.9,0);
const luce=new T.DirectionalLight(0xffeed9,2.4);
luce.position.set(3,5,4);
mondo.add(luce,new T.HemisphereLight(0xe9f7ff,0xa59183,1.65),new T.GridHelper(16,64,0xd19c63,0x405963));
const gruppo=new T.Group();
mondo.add(gruppo);
const cache=new Map();
function figura(nome){
  if(cache.has(nome)) return cache.get(nome);
  const c=j.corpi.find(x=>x.n===nome), [o,n,i,ni]=c.liv[0];
  const pos=[],ind=[],pesi=[],tipo=[],tinta=[],b=new Uint8Array(mesh,o,n*24),v=new Int16Array(mesh,o,n*12);
  for(let k=0;k<n;k++){
    const ti=new Int8Array(mesh,o+k*24+11,1)[0], vo=(v[k*12+3]>>8)+128, cap=ti===5&&vo===10;
    tipo.push(ti,vo); { const c=nome!=='eroe'?1:cap?.62:ti===5?.80:ti===4?.70:1; tinta.push(c,c,c); }
    for(let h=0;h<3;h++)pos.push(v[k*12+h]/16000);
    for(let h=0;h<4;h++){ind.push(b[k*24+16+h]);pesi.push(b[k*24+20+h]/255);}
  }
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));
  geo.setAttribute('skinIndex',new T.Uint16BufferAttribute(ind,4));
  geo.setAttribute('skinWeight',new T.Float32BufferAttribute(pesi,4));
  geo.setIndex(new T.BufferAttribute(new Uint16Array(mesh,i,ni),1));
  geo.setAttribute('aTi',new T.Float32BufferAttribute(tipo,2));
  geo.setAttribute('color',new T.Float32BufferAttribute(tinta,3));
  geo.computeVertexNormals();
  const corpo=new T.SkinnedMesh(geo,new T.MeshStandardMaterial({
    color:nome==='eroe'?0xe9b477:0x9ccac8,side:T.DoubleSide,roughness:.82,vertexColors:true
  }));
  // la stoffa del gioco anche sul manichino
  if(nome==='eroe') corpo.material.onBeforeCompile=s=>{
    Object.assign(s.uniforms,VESTI);
    s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>\nattribute vec2 aTi;\n#define DIR(x) (mS*(x))\n${STOFFA}`)
      .replace('#include <skinning_vertex>',`#include <skinning_vertex>\n{ mat3 mS=mat3(bindMatrixInverse*(skinWeight.x*boneMatX+skinWeight.y*boneMatY+skinWeight.z*boneMatZ+skinWeight.w*boneMatW)*bindMatrix); vec3 rP=position, nS=normal, qP=transformed; int tS=int(aTi.x+.5), kS=int(aTi.y+.5);\n${DRAPPO}\ntransformed=qP; }`);
  };
  corpo.frustumCulled=false;
  const rip=j.riposo[c.s].map(p=>new T.Vector3(...p)), bones=rip.map(p=>{
    const osso=new T.Bone(); osso.position.copy(p); corpo.add(osso); return osso;
  });
  // I quaternioni nel file sono globali. Le posizioni vengono dalla stessa
  // cinematica diretta del gioco, quindi le ossa qui sono sorelle.
  corpo.bind(new T.Skeleton(bones));
  if(nome==='eroe') cingiManichino(corpo);
  const {J,giunti}=ossatura({rip,PAD,ORD,IX}), base=c.s==='donna'?nf*(N*8+6):0;
  const q=new Int16Array(mov,base,nf*N*4),bac=new Int16Array(mov,base+nf*N*8,nf*3);
  const D=new Float32Array(N*4),p=new T.Vector3(),tmp=new T.Quaternion(),u=new T.Vector3();
  const dest=new T.Vector3(),fine=new T.Quaternion();
  function campiona(nome,t,w=1){
    const m=M[nome], f=Math.min(m.f-1,(m.c?t%m.d:t)*fps);
    const a=m.i+Math.floor(f),z=Math.min(a+1,m.i+m.f-1),k=f%1;
    const origine=u.fromArray(bac,a*3).lerp(dest.fromArray(bac,z*3),k).divideScalar(8000);
    p.lerp(origine,w);
    for(let h=0;h<N;h++){
      const rot=bones[h].quaternion;
      tmp.fromArray(q,4*(a*N+h)).normalize().slerp(fine.fromArray(q,4*(z*N+h)).normalize(),k);
      rot.slerp(tmp,w).toArray(D,h*4);
    }
    giunti({D,p});
    bones.forEach((b,h)=>b.position.copy(J[h]));
  }
  function applica(o){
    giunti(o);
    bones.forEach((b,h)=>{ b.position.copy(J[h]); b.quaternion.fromArray(o.D,4*h); });
  }
  const attore={corpo,campiona,applica,q,bac};
  cache.set(nome,attore);return attore;
}
const clip=n=>(posa,t)=>posa(n,t);
const passo=n=>(posa,t)=>{
  const w=Math.sin(Math.PI*t/4)**2, f=t/M[n].d;
  posa(n,fasePasso(f,w,n)*M[n].d);
  posa('corsetta',fasePasso(f,w-1,n)*M.corsetta.d,w);
};
const velocita=t=>2.7*Math.sin(Math.PI*t/4), orologio=[0];
for(let i=1;i<=4*fps;i++)orologio.push(orologio[i-1]+ritmoNuoto(velocita(i/fps))/fps);
// Stesso scheletro per i gesti del laboratorio e per la pista.
const protagonista=figura('eroe');
const F={IX,NB:N,NX:N,MOV:M,ORD,J:j,sch:{uomo:{rip:j.riposo.uomo}},
  SP:1/8000,quat:[protagonista.q],bac:[protagonista.bac],def:{},monta:()=>({}),matrici(){}};
let rig;
function riposo(_,t){
  rig??=creaEroe({citta:false,S:mondo,cam:camera,F,ingresso:{tasti:new Set(),joy:{x:0,y:0}},
    P:{j:{fieno:[]}},gente:{G:[],ostacoli:[]},solidi:()=>[],terreno:()=>null,sguardo:{}}).scheletro;
  const o=rig.A;
  rig.campiona('fermo_e',t,o);
  const fase=t%15;
  if(fase<5)rig.diversivo(o,'orizzonte',fase/5,'r');
  else if(fase<9)rig.diversivo(o,'manica',(fase-5)/4,'l');
  else if(fase<12.5)rig.diversivo(o,'collo',(fase-9)/3.5,'r');
  rig.VI.applica(o,1/fps,true);
  protagonista.applica(o);
}
const passante=(i,donna)=>(posa,t)=>{
  posa('fermo',t);
  const g=pausaPassante(i,t,15-t,'fermo',donna);
  if(g)posa(g.nome,g.t,g.peso);
};
// Memorizza le pose della simulazione una volta sola. Così il cursore
// mostra lo stesso gesto anche tornando indietro fotogramma per fotogramma.
let salti;
function registraSalti(){
  const piano=new T.Mesh(new T.BoxGeometry(8,1,80));
  piano.position.y=-.5;piano.updateMatrixWorld();
  piano.geometry.boundsTree=new MeshBVH(piano.geometry);
  piano.userData.urto=piano.geometry;piano.userData.inv=piano.matrixWorld.clone().invert();
  const solidi=[piano],tasti=new Set(['KeyW']), fotogrammi=[];
  const e=creaEroe({citta:false,S:new T.Scene(),cam:camera.clone(),F,
    ingresso:{tasti,joy:{x:0,y:0},trascina:()=>false},
    P:{j:{fieno:[]},quota:()=>0,largo:()=>10},gente:{G:[],ostacoli:[],chiesa:()=>false},
    solidi:()=>solidi,terreno:()=>null,sguardo:{}});
  e.entra(new T.Vector3(),0);
  for(let i=0;i<=360;i++){
    if(i===51||i===162||i===279)e.acc.salta=true;
    e.passo(1/60);
    const p=e.U.p.clone();p.y+=e.pos.y;
    fotogrammi.push({p,D:e.U.D.slice(),nome:e.stacco?.volo});
  }
  piano.geometry.dispose();piano.material.dispose();
  return fotogrammi;
}
function salta(_,t){
  salti??=registraSalti();
  const o=salti[Math.round(t*60)];
  protagonista.applica(o);
  $('#nota').textContent=(o.nome?'Salto · '+o.nome:'Corsa')+' · tre stacchi dalla pista, con la stessa velocità';
}
const scene=[
  ['Passo e corsetta',4,'Protagonista, popolano e popolana · stessa fase del passo',[
    ['eroe',passo('cammina')],['popolano',passo('cammina2')],['popolana',passo('passeggia')]]],
  ['Corsa e scatto',4,'Corsa a sinistra e scatto a destra · controlla il contatto col suolo',[
    ['eroe',clip('corre')],['soldato',clip('scatta')]]],
  ['Salto',6,'Tre salti dalla corsa',[['eroe',salta]]],
  ['Nuoto',4,'Protagonista · dal galleggiamento alla bracciata veloce e ritorno',[['eroe',(posa,t)=>{
    posa('galleggia',t);posa('nuota',orologio[Math.round(t*fps)],pesoNuoto(velocita(t)));
  }]]],
  ['Conversazione',6,'Popolana e mercante · gesti e ascolto',[['popolana',clip('parla')],['mercante',clip('annuisce')]]],
  ['Lavoro',5,'Artigiano e popolana · pose senza attrezzi',[['artigiano',clip('martella')],['popolana',clip('spazza')]]],
  ['Attesa',15,'Sguardo all’orizzonte, manica e collo · due passanti con ritmi indipendenti',[
    ['mercante',passante(1,false)],['eroe',riposo],['popolana',passante(3,true)]]]
];
scene.forEach(([nome],i)=>menu.add(new Option(nome,i)));
let frame=0, attori=[], max=0, pausa=false, fronte=false;
function vista(){
  camera.aspect=r.domElement.clientWidth/r.domElement.clientHeight;camera.updateProjectionMatrix();
  const inVolo=scene[menu.selectedIndex][0]==='Salto';
  const d=Math.max(inVolo?5.9:attori.length===3?6.6:4.6,(attori.length*2.7)/Math.max(.25,camera.aspect));
  camera.position.set(fronte?0:d,1.48,fronte?d:d*.22);
  controlli.target.set(0,inVolo?1.38:.9,0);controlli.update();
  $('#vista').textContent=fronte?'Vista laterale':'Vista frontale';
}
function scegli(){
  const [,durata,nota,lista]=scene[menu.selectedIndex];
  gruppo.clear();frame=0;max=Math.round(durata*fps);barra.max=max;
  attori=lista.map(([nome,muovi],i)=>{
    const {corpo,campiona}=figura(nome);
    corpo.rotation.y=menu.selectedIndex===4?(i?1.57:-1.57):0;
    gruppo.add(corpo);
    return {corpo,muovi,campiona,x:(i-(lista.length-1)/2)*1.48};
  });
  $('#nota').textContent=nota+' · trascina per ruotare';
  vista();
}
function ferma(v){pausa=v;$('#pausa').textContent=v?'Riproduci':'Pausa';}
menu.onchange=scegli;
$('#vista').onclick=()=>{fronte=!fronte;vista();};
$('#pausa').onclick=()=>ferma(!pausa);
barra.oninput=()=>{ferma(true);frame=+barra.value;};
for(const [id,k] of [['avanti',1],['indietro',-1]])$('#'+id).onclick=()=>{
  ferma(true);frame=T.MathUtils.clamp(Math.floor(frame)+k,0,max);
};
if(location.search.includes('pista')){
  const {pista}=await import('./pista.js');
  controlli.dispose();
  pista({r,mondo,camera,figura,F});
}else libreria();
function libreria(){
if(location.search.includes('salti'))menu.selectedIndex=scene.findIndex(s=>s[0]==='Salto');
if(location.search.includes('attesa')){menu.selectedIndex=scene.findIndex(s=>s[0]==='Attesa');fronte=true;}
scegli();
const pad=creaGamepad({
  tasti:new Set(),joy:{x:0,y:0},gioco:()=>true,eroe:()=>null,esci:()=>{frame=0;},
  zoom:d=>controlli.dollyOut(Math.exp(d*.0015)),
  vista:(dx,dy)=>{controlli.rotateLeft(-dx);controlli.rotateUp(dy);},
  comandi:su=>{
    if(su(4)||su(5)){menu.selectedIndex=(menu.selectedIndex+(su(4)?-1:1)+scene.length)%scene.length;scegli();}
    if(su(0))$('#pausa').click();
    if(su(2))$('#vista').click();
    if(su(14))$('#indietro').click();
    if(su(15))$('#avanti').click();
  }
});
let ultimo=performance.now();
r.setAnimationLoop(now=>{
  const {clientWidth:w,clientHeight:h}=r.domElement;
  if(camera.aspect!==w/h||r.domElement.width!==Math.floor(w*r.getPixelRatio())){
    r.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();
  }
  pad.aggiorna(Math.max(0,Math.min(.1,(now-ultimo)/1000)));
  if(!pausa)frame=(frame+Math.max(0,Math.min(.1,(now-ultimo)/1000))*fps*+$('#ritmo').value)%max;
  ultimo=now;
  const f=Math.floor(frame);
  barra.value=f;$('output').textContent=f+' / '+max+' · '+(f/fps).toFixed(2)+' s';
  const asse=new T.Vector3(1,0,0).applyQuaternion(camera.quaternion);
  for(const a of attori){
    a.corpo.position.copy(asse).multiplyScalar(a.x);
    a.muovi(a.campiona,f/fps);
  }
  r.render(mondo,camera);
});
}
