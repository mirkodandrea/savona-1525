// Test senza browser. Il controller reale riceve valori della Gamepad API
// simulati. Bundlare con esbuild (vedi README) per risolvere three.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import * as T from 'three';
import {creaGamepad} from '../web/src/gamepad.js';

let focus=true;
const eventi={},classi=new Set();
globalThis.document={
  body:{classList:{add:x=>classi.add(x),remove:x=>classi.delete(x),contains:x=>classi.has(x)}},
  querySelector:()=>null,querySelectorAll:()=>[],hasFocus:()=>focus
};
globalThis.window=globalThis;
globalThis.addEventListener=(nome,fn)=>eventi[nome]=fn;
globalThis.location={href:'http://localhost/',search:'?q=leggera'};
globalThis.matchMedia=()=>({matches:false});
const pad={connected:true,id:'Xbox',axes:[0,0,0,0],buttons:Array.from({length:17},()=>({value:0,pressed:false}))};
Object.defineProperty(globalThis,'navigator',{value:{getGamepads:()=>[pad]}});
const {creaEroe}=await import('../web/src/eroe.js');
const J=JSON.parse(fs.readFileSync('web/data/gente.json')),bin=fs.readFileSync('web/data/gente_mov.bin');
const NB=J.ossa.length,IX=Object.fromEntries(J.ossa.map((n,i)=>[n,i])),ORD=[];
while(ORD.length<NB)for(let i=0;i<NB;i++)if(!ORD.includes(i)&&(J.padri[i]<0||ORD.includes(J.padri[i])))ORD.push(i);
const F={J,IX,NB,ORD,NX:NB,sch:{uomo:{rip:J.riposo.uomo}},SP:1/8000,
  MOV:Object.fromEntries(J.mov.map(m=>[m.n,{...m,d:(m.f-1)/J.fps}])),
  quat:[new Int16Array(bin.buffer,bin.byteOffset,NB*J.nf*4)],
  bac:[new Int16Array(bin.buffer,bin.byteOffset+NB*J.nf*8,J.nf*3)],
  def:{},monta:()=>({}),matrici(){}};
const joy={x:0,y:0},tasti=new Set(),sguardo={},solidi=[];
const e=creaEroe({citta:false,cam:new T.PerspectiveCamera(),S:new T.Scene(),F,sguardo,
  ingresso:{tasti,joy,trascina:()=>false},solidi:()=>solidi,
  terreno:p=>({point:new T.Vector3(p.x,0,p.z)}),P:{j:{fieno:[]}},gente:{ostacoli:[],G:[]}});
let camera=0,prova=0;
const input=creaGamepad({tasti,joy,gioco:()=>true,eroe:()=>e,vista:x=>camera+=x,
  comandi:su=>{if(su(5))prova++;}});
const dt=1/60;
function avanza(n){for(let i=0;i<n;i++){input.aggiorna(dt);e.passo(dt);assert.ok(e.U.D.every(Number.isFinite));}}
e.entra(new T.Vector3(),0);
pad.axes[1]=-.1;avanza(30);assert.equal(e.velo,0);
const velocita=[];
for(const leva of [.24,.46,.66,.82,1]){
  pad.axes[1]=-leva;avanza(100);velocita.push(e.velo);
}
const braccia=[[],[]];
for(let i=0;i<120;i++){
  avanza(1);
  const p=e.sonda();
  for(const [j,l] of ['l','r'].entries())braccia[j].push([p('hand_'+l).z,p('foot_'+l).z]);
}
for(const dati of braccia){
  const z=dati.map(r=>r[0]),escursione=Math.max(...z)-Math.min(...z);
  const media=z.reduce((a,b)=>a+b)/z.length;
  const cov=dati.reduce((v,[mano,piede])=>v+(mano-media)*piede,0);
  console.log('Escursione mano (cm)',Math.round(100*escursione));
  assert.ok(cov<0&&escursione>.36&&escursione<.85);
}
for(const valore of [.25,.5,.75,1]){
  pad.buttons[7].value=valore;avanza(90);velocita.push(e.velo);
}
console.log('Velocità (m/s)',velocita.map(v=>v.toFixed(2)).join(' '));
assert.ok(velocita.every((v,i)=>!i||v>velocita[i-1]));
pad.axes=[1,1,.5,0];pad.buttons[5].pressed=true;avanza(5);
assert.ok(Math.abs(Math.hypot(joy.x,joy.y)-1)<1e-6&&camera<0&&prova===1);
// il salto carica le gambe per pochi fotogrammi prima di staccare
pad.buttons[0].pressed=true;for(let n=0;n<12&&e.stato!=='aria';n++)avanza(1);assert.equal(e.stato,'aria');
focus=false;avanza(1);assert.equal(joy.x+joy.y+joy.spinta,0);assert.equal(tasti.size,0);
focus=true;avanza(1);eventi.gamepaddisconnected();
assert.equal(joy.x+joy.y+joy.spinta,0);assert.equal(tasti.size,0);
console.log('Input analogici, telecamera, cambio prova, salto, perdita di focus e disconnessione verificati');
