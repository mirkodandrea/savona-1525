// Diagnostica della pista. Tutte le differenze sono nel tempo della
// simulazione, indipendenti dalla velocità di riproduzione.
import * as T from 'three';
import {GRAVITA} from './corde.js';
const V=T.Vector3, su=new V(0,1,0);
const colori={vel:'#63edff',arti:'#a8f48c',peso:'#ffc75c',forza:'#ff7497',vincolo:'#b7a0ff'};
const nomi=['hand_l','hand_r','foot_l','foot_r'];

export function creaVettori(mondo,e){
  const gruppo=new T.Group();
  mondo.add(gruppo);
  gruppo.visible=false;
  const pannello=document.createElement('aside');
  pannello.id='diagnosi';
  pannello.hidden=true;
  pannello.innerHTML=`<strong>Vettori</strong><small id="massa"></small>
    <div id="misure"></div><small id="notaFisica"></small>
    <div class="controlli"><button id="ferma">Pausa · P</button><button id="passo" title="Avanza di 1/60 s">+1 · .</button></div>`;
  document.querySelector('main').append(pannello);
  const righe={}, frecce=[], livelli={};
  for(const [nome,colore] of Object.entries(colori)){
    const r=document.createElement('button');
    r.style.color=colore;r.setAttribute('aria-pressed','true');
    r.onclick=()=>{
      livelli[nome]=!livelli[nome];
      r.setAttribute('aria-pressed',String(livelli[nome]));
      for(const f of frecce)if(f.nome===nome)f.o.visible=livelli[nome]&&f.visibile;
    };
    livelli[nome]=true;
    pannello.querySelector('#misure').append(r);righe[nome]=r;
  }
  function freccia(nome){
    const o=new T.ArrowHelper(su,new V(),1,colori[nome]);
    for(const pezzo of [o.line,o.cone]){
      pezzo.material.depthTest=false;pezzo.material.depthWrite=false;
      pezzo.material.fog=false;pezzo.renderOrder=100;
    }
    const punto=new T.Mesh(new T.SphereGeometry(.021,10,8),new T.MeshBasicMaterial({
      color:colori[nome],depthTest:false,depthWrite:false,fog:false
    }));
    punto.renderOrder=101;o.add(punto);
    const asta=new T.Mesh(new T.CylinderGeometry(.009,.009,1,8),punto.material);
    asta.renderOrder=100;o.add(asta);o.line.visible=false;
    gruppo.add(o);
    const f={nome,o,visibile:false};frecce.push(f);
    const dir=new V();
    return (p,v,scala)=>{
      const modulo=v.length(),lunghezza=Math.min(1.05,modulo*scala);
      f.visibile=lunghezza>.012;
      o.visible=f.visibile&&livelli[nome];
      if(!f.visibile)return;
      asta.scale.y=lunghezza-Math.min(.10,lunghezza*.36);
      asta.position.y=asta.scale.y/2;
      o.position.copy(p);
      o.setDirection(dir.copy(v).divideScalar(modulo));
      o.setLength(lunghezza,Math.min(.10,lunghezza*.36),Math.min(.065,lunghezza*.25));
    };
  }
  const movimento=freccia('vel'),peso=freccia('peso'),risultante=freccia('forza'),carico=freccia('vincolo');
  const arti=nomi.map(n=>({n,mostra:freccia('arti'),prec:new V(),vel:new V()}));
  const prec=new V(),v=new V(),a=new V(),oldV=new V(),F=new V(),ancora=new V(),forza=new V(),reazione=new V();
  let campioni=0,fermo=false,scatto=false,vincolo=null,primaDt=0;
  const pausa=pannello.querySelector('#ferma');
  function ferma(si){fermo=si;scatto=false;pausa.textContent=si?'Riprendi · P':'Pausa · P';}
  pausa.onclick=()=>ferma(!fermo);
  pannello.querySelector('#passo').onclick=()=>{ferma(true);scatto=true;};
  function scollega(){
    if(vincolo?.reazione===reazione)delete vincolo.reazione;
    vincolo=null;reazione.set(0,0,0);
  }
  function azzera(){
    scollega();campioni=0;primaDt=0;ferma(false);
    for(const f of frecce)f.visibile=f.o.visible=false;
  }
  function attiva(si){
    gruppo.visible=si;pannello.hidden=!si;
    document.querySelector('#vettori').setAttribute('aria-pressed',String(si));
    azzera();
  }
  function misura(dt){
    if(!gruppo.visible||dt<=0)return;
    const gr=e.appiglio,car=gr?.car;
    if(vincolo!==car){
      scollega();
      if(car?.C){vincolo=car;car.reazione=reazione;}
    }
    // La posizione del controller comprende anche correzioni di collisione.
    // La differenza fra due velocità medie è centrata fra i due intervalli.
    if(campioni){
      v.subVectors(e.pos,prec).divideScalar(dt);
      if(campioni>1)a.subVectors(v,oldV).multiplyScalar(2/(dt+primaDt));
      oldV.copy(v);
    }else{v.set(0,0,0);a.set(0,0,0);}
    prec.copy(e.pos);primaDt=dt;
    const punto=e.sonda(), bacino=punto('pelvis').applyAxisAngle(su,e.yaw).add(e.pos);
    movimento(bacino,v,.17);
    let max=0;
    for(const g of arti){
      const p=punto(g.n).applyAxisAngle(su,e.yaw);
      // Velocità relativa alla traslazione del personaggio, con la rotazione.
      if(campioni)g.vel.subVectors(p,g.prec).divideScalar(dt);else g.vel.set(0,0,0);
      g.prec.copy(p);max=Math.max(max,g.vel.length());
      g.mostra(p.add(e.pos),g.vel,.10);
    }
    const massa=car?.m??car?.pesi?.reduce((tot,p)=>tot+p[1],0)??72;
    const gravita=massa*GRAVITA;
    peso(bacino,forza.set(0,-gravita,0),.00046);
    F.copy(a).multiplyScalar(massa);
    risultante(punto('spine_03').applyAxisAngle(su,e.yaw).add(e.pos),F,.00046);
    let titolo;
    if(car?.C){
      titolo='Vincolo';forza.copy(reazione);ancora.copy(car.C);
    }else if(car?.f&&!gr.q.rig){
      titolo='Spinta sul cavo ≈';forza.copy(car.f).multiplyScalar(massa);
      ancora.copy(e.corde.punto(gr.q,gr.s));
    }else if(e.stato==='terra'){
      titolo='Sostegno vert. ≈';forza.set(0,Math.max(0,F.y+gravita),0);ancora.copy(e.pos);
    }else{titolo='Vincolo';forza.set(0,0,0);ancora.copy(e.pos);}
    carico(ancora,forza,.00046);
    const scrivi=(el,t)=>{if(el.textContent!==t)el.textContent=t;};
    scrivi(righe.vel,'Velocità  '+v.length().toFixed(2)+' m/s');
    scrivi(righe.arti,'Arti · max  '+max.toFixed(2)+' m/s');
    scrivi(righe.peso,'Peso  '+Math.round(gravita)+' N');
    scrivi(righe.forza,'Risultante ≈ '+Math.round(F.length())+' N');
    scrivi(righe.vincolo,titolo+'  '+Math.round(forza.length())+' N');
    scrivi(pannello.querySelector('#massa'),massa+' kg'+(car?'':' assunti')+' · a ≈ '+a.length().toFixed(1)+' m/s²');
    scrivi(pannello.querySelector('#notaFisica'),'≈ stima · arti relativi al corpo · frecce fino a 1,05 m');
    campioni++;
  }
  return {attiva,azzera,misura,get attivo(){return gruppo.visible;},
    tempo(dt){if(!fermo)return dt;if(!scatto)return 0;scatto=false;return 1/60;},
    tasto(c){
      if(c==='KeyF')attiva(!gruppo.visible);
      if(!gruppo.visible)return;
      if(c==='KeyP')ferma(!fermo);
      if(c==='Period'){ferma(true);scatto=true;}
    }
  };
}
