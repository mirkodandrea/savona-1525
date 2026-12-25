import {creaVettori} from './vettori.js';
import {creaGamepad} from './gamepad.js';
import * as T from 'three';
import {MeshBVH} from 'three-mesh-bvh';
import {creaEroe} from './eroe.js';

export async function pista({r,mondo,camera,figura,F}){
  const $=s=>document.querySelector(s), V=T.Vector3;
  $('header').innerHTML=`<strong><small>SAVONA 1525</small>Livello di test</strong>
    <a href="animazioni.html">Libreria</a>
    <select aria-label="Partenza"><option>1 · Rettilineo</option><option>2 · Ostacoli</option>
    <option>3 · Gradini</option><option>4 · Vasca</option><option>5 · Parete</option><option>6 · Pioli</option>
    <option>7 · Fune tesa</option><option>8 · Canapo</option><option>9 · Stanga</option><option>0 · Muro (dimostrazione)</option><option>Scale ripide · 35° (T)</option><option>Scale ripide · 45° (T)</option><option>Scale ripide · 52° (T)</option></select><button>Riparti · R</button><button id="vettori" aria-pressed="false">Vettori · F</button>`;
  $('footer').innerHTML=`<output></output><button id="lato">Vista laterale · V</button><button id="lento">Rallenta · L</button><span id="pad"></span><p>WASD per muoverti · Maiusc per correre · Spazio per saltare · C per abbassarti · Trascina per guardarti attorno · 1–9 per cambiare prova</p>`;
  const solidi=[],tasti=new Set(),sguardo={yaw:0,pit:0};
  mondo.children.find(o=>o.isGridHelper||o.type==='GridHelper')?.removeFromParent();
  mondo.background=new T.Color(0x263e49);
  mondo.fog=new T.Fog(0x263e49,23,56);
  camera.fov=55;
  function blocco(x,y,z,w,h,d,colore,solido=true){
    const g=new T.BoxGeometry(w,h,d);
    const m=new T.Mesh(g,new T.MeshStandardMaterial({color:colore}));
    m.position.set(x,y-h/2,z);m.updateMatrixWorld();mondo.add(m);
    if(solido){
      g.boundsTree=new MeshBVH(g);
      m.userData.urto=g;m.userData.inv=m.matrixWorld.clone().invert();solidi.push(m);
      m.add(new T.LineSegments(new T.EdgesGeometry(g),new T.LineBasicMaterial({color:0xb6cbd0})));
    }
    return m;
  }
  const fondo=0x465e68, gesso=0xc4d6ce, ocra=0xe39c4d;
  blocco(0,0,9.5,22,.55,33,fondo);
  for(let z=-6;z<25;z++){
    for(const x of [-9,-3,3,9])blocco(x,.006,z,z%5===0?1.1:.4,.01,.055,gesso,false);
  }
  for(const x of [-9,-3,3,9])blocco(x,.004,9,.045,.008,31,gesso,false);
  for(const [z,h] of [[4,.45],[10,.85],[17,1.15]])blocco(0,h,z,3,h,.55,ocra);
  for(let i=0;i<8;i++){
    const h=(i+1)*.15;
    blocco(6,h,3+i*.55,3,h,.55,i%2?0x619c99:0x78b6ac);
    blocco(6,h,15-i*.55,3,h,.55,i%2?0x619c99:0x78b6ac);
  }
  blocco(6,1.2,9,3,1.2,3.75,0x619c99);
  blocco(0,-3,33,22,.5,14,fondo);
  // tre scalette corte e ripide, alzata .20: ?scaletta=0|1|2 (35, 45 e 52 gradi). In cima un pianerottolo, poi si riscende
  blocco(-20,0,6,14,.55,30,fondo);
  [.285,.20,.155].forEach((d,k)=>{ const x=-16-k*4,z1=5+9*d; for(let i=0;i<9;i++){ const h=(i+1)*.20; blocco(x,h,5+(i+.5)*d,2,h,d,i%2?0x619c99:0x78b6ac); blocco(x,h,z1+3+(9-i-.5)*d,2,h,d,i%2?0x619c99:0x78b6ac); } blocco(x,1.8,z1+1.5,2,1.8,3,0x619c99); });
  const acqua=blocco(0,-.08,33,22,.04,14,0x259eb1,false);
  Object.assign(acqua.material,{transparent:true,opacity:.48,depthWrite:false,side:T.DoubleSide});
  for(const z of [1,6,11,16,21,25])blocco(-6,.006,z,5.8,.01,.09,z===1?ocra:gesso,false);
  for(const [nome,x,clip] of [['popolana',-3.8,'parla'],['mercante',-3.1,'annuisce']]){
    const a=figura(nome);a.corpo.position.set(x,0,8);a.corpo.rotation.y=x<-3.5?1.57:-1.57;
    a.clip=clip;mondo.add(a.corpo);
  }
  const a=figura('eroe');mondo.add(a.corpo);
  const ombra=new T.Mesh(new T.CircleGeometry(.33,32),new T.MeshBasicMaterial({color:0x102326,transparent:true,opacity:.53}));
  ombra.rotation.x=-Math.PI/2;mondo.add(ombra);
  // Parete con prese, scala, fune tesa, canapo verticale e stanga.
  blocco(26,0,8,30,.55,30,fondo);
  blocco(14,4.6,6,4,4.6,4,fondo);
  const prese=[];
  for(let y=.45;y<4.6;y+=.48){
    blocco(14,y,3.94,3.4,.09,.12,ocra,false);
    for(let i=-3;i<=3;i++)prese.push({p:new V(14+i*.45,y,3.88),n:new V(0,0,-1),vero:true});
  }
  blocco(20,4,7.35,4,4,4,fondo);
  for(const z of [1,13])blocco(26,1.5,z,4,1.5,4,fondo);
  blocco(32,5.6,5.6,4,5.6,3,fondo);
  for(const x of [36,40])blocco(x,3,4,.16,3,.16,ocra);
  blocco(-10,2.4,8,.35,2.4,15,fondo);
  const percorso={
    dimostra:()=>menu.selectedIndex===9,
    prese:{mostra(){},aggiorna(){},cornici:()=>[],attorno:(p,r)=>prese.filter(h=>h.p.distanceTo(p)<r)},
    scale:{L:[{b:[20,0,4],u:[0,.954,.3],n:[0,-1],l:4.5,e:4.2,g:[0,0],h:4,s:5,k:'prova'}]},
    corde:{L:[
      {t:'corda',a:[26,1.86,2.8],b:[26,1.86,11.2],pa:1.5,pb:1.5},
      {t:'piombo',a:[32,5.65,3.45],b:[32,.45,3.45],muro:[0,-1,-4.1]},
      {t:'stanga',a:[36,2.9,4],b:[40,2.9,4]}
    ]}
  };
  const joy={x:0,y:0,spinta:0};
  const e=creaEroe({citta:false,percorso,mats:{legno:new T.MeshStandardMaterial({color:ocra})},S:mondo,cam:camera,F,sguardo,solidi:()=>solidi,terreno:()=>null,
    ingresso:{tasti,joy,trascina:()=>drag||pad.guarda},
    P:{j:{fieno:[]},quota:()=>0,largo:()=>10},
    gente:{G:[],ostacoli:[],chiesa:()=>false}});
  window.pista_=e;
  const debug=creaVettori(mondo,e);
  $('#vettori').onclick=()=>debug.tasto('KeyF');
  const profilo=new T.PerspectiveCamera(42,1,.05,60);
  let drag=false,laterale=false,lento=false;
  $('#lato').onclick=()=>{
    laterale=!laterale;
    $('#lato').textContent=laterale?'Insegui · V':'Vista laterale · V';
  };
  $('#lento').onclick=()=>{
    lento=!lento;
    $('#lento').textContent=lento?'Velocità 1× · L':'Rallenta · L';
  };
  const partenze=[[-6,0],[0,0],[6,0],[-6,22],[14,2],[20,2],[26,1,1.5],[32,2.3],[38,2],[-9.29,1.3],[-16,1.5],[-20,1.5],[-24,1.5]], menu=$('select');
  const consigli=['Rettilineo di 25 m','Tieni W + Maiusc per scavalcare','Avanza sui gradini','Entra in acqua','W + Maiusc per aggrapparti, poi W','Sali con W, scendi con S','Avanza con W e bilanciati con A/D','W e Spazio per afferrare, poi W','Salta verso la stanga, poi W per oscillare','Avanza con W e fermati vicino al muro',...Array(3).fill('Sali e scendi con W, prova anche di corsa e di traverso')];
  function riparti(){
    debug.azzera();
    tasti.clear();
    const [x,z,y=0]=partenze[menu.selectedIndex];
    e.entra(new V(x,y+.05,z),0);
    $('p').textContent=consigli[menu.selectedIndex]+' · WASD · Maiusc corsa · Spazio salto · C giù · R riparti · 0–9 prova · T scale ripide';
  }
  const pad=creaGamepad({
    tasti,joy,gioco:()=>true,eroe:()=>e,esci:riparti,zoom:d=>e.zoom(d),
    vista:(dx,dy)=>{
      if(dx===null){sguardo.yaw=e.yaw+Math.PI;sguardo.pit=-.14;return;}
      sguardo.yaw+=dx;
      sguardo.pit=T.MathUtils.clamp(sguardo.pit+dy,-1,.6);
    },
    comandi:su=>{
      if(su(4)||su(5)){
        menu.selectedIndex=(menu.selectedIndex+(su(4)?-1:1)+partenze.length)%partenze.length;
        menu.blur();riparti();
      }
      if(su(2))$('#lento').click();
      if(su(6))debug.tasto('KeyF');
      if(su(14))debug.tasto('KeyP');
      if(su(15))debug.tasto('Period');
      if(su(8))$('#lato').click();
    }
  });
  const aiutoPad=$('#pad');
  window.addEventListener('gamepaddisconnected',()=>{aiutoPad.textContent='';});
  menu.onchange=riparti;$('button').onclick=riparti;
  window.addEventListener('keydown',ev=>{
    if(ev.target===menu&&ev.code!=='Escape'&&!ev.code.startsWith('Digit'))return;
    if(ev.code==='KeyT'&&!ev.repeat){ const m=menu.selectedIndex; menu.selectedIndex=m>=10&&m<12?m+1:10; riparti(); return; }
    if(/^Digit[0-9]$/.test(ev.code)){menu.selectedIndex=(+ev.code.at(-1)+9)%10;riparti();return;}
    if(!ev.repeat)debug.tasto(ev.code);
    if(!ev.repeat&&ev.code==='KeyV')$('#lato').click();
    if(!ev.repeat&&ev.code==='KeyL')$('#lento').click();
    if(ev.code==='KeyR')riparti();
    if(ev.code==='Space')ev.preventDefault();
    tasti.add(ev.code);
  });
  menu.addEventListener('change',()=>menu.blur());
  window.addEventListener('keyup',ev=>tasti.delete(ev.code));
  window.addEventListener('blur',()=>{pad.libera();tasti.clear();});
  const canvas=r.domElement;
  canvas.onpointerdown=ev=>{drag=true;canvas.setPointerCapture(ev.pointerId);};
  canvas.onlostpointercapture=()=>drag=false;
  canvas.onpointermove=ev=>{
    if(!drag)return;
    sguardo.yaw-=ev.movementX*.005;
    sguardo.pit=T.MathUtils.clamp(sguardo.pit-ev.movementY*.004,-1,.6);
  };
  const query=new URLSearchParams(location.search);
  if(/^[0-9]$/.test(query.get('partenza')))menu.selectedIndex=(+query.get('partenza')+9)%10;
  if(query.has('scaletta')){ menu.selectedIndex=10+Math.min(2,Math.max(0,+query.get('scaletta')||0)); }
  if(query.has('vettori'))debug.attiva(true);
  if(query.has('lato'))$('#lato').click();
  if(query.has('lento'))$('#lento').click();
  riparti();
  // Riproduzione deterministica, senza dipendenze dal refresh dello schermo.
  const prova=query.get('misura');
  if(prova){
    const dati=[];
    for(let i=0;!e.scale&&i<100;i++)await new Promise(r=>setTimeout(r,10));
    if(!e.scale)throw Error('Percorso non pronto');
    const salto=/^salto(\d+)$/.exec(prova), serie=prova==='serie';
    if(prova==='muro'){menu.selectedIndex=9;riparti();}
    if(prova==='bilancia'){menu.selectedIndex=6;riparti();}
    if(prova==='discesa'){menu.selectedIndex=5;riparti();}
    if(+prova>=5){menu.selectedIndex=+prova-1;riparti();}
    tasti.add('KeyW');
    if(prova==='ostacoli'){menu.selectedIndex=1;riparti();tasti.add('KeyW');}
    if(['scatto','ostacoli','5'].includes(prova))tasti.add('ShiftLeft');
    const passi=serie?360:prova==='muro'?280:prova==='bilancia'?370:prova==='discesa'?400:+prova>=5?520:prova==='ostacoli'?240:180;
    for(let i=0;i<passi;i++){
      if(prova==='muro'){
        if(i===90)tasti.clear();
        if(i===185){tasti.add('KeyW');tasti.add('ShiftLeft');}
      }
      if(prova==='bilancia'){
        if(i===90)tasti.clear();
        if(i===120)tasti.add('KeyA');
        if(i===180){tasti.clear();tasti.add('KeyD');}
        if(i===240)tasti.clear();
      }
      if(prova==='discesa'&&i===175){tasti.clear();tasti.add('KeyS');}
      if(+prova>=8&&i===15)tasti.add('Space');
      if(i===22)tasti.delete('Space');
      if(prova==='9'&&i===210)tasti.add('Space');
      if(i===225)tasti.delete('Space');
      if((salto&&i===+salto[1])||(serie&&[51,162,279].includes(i)))e.acc.salta=true;
      e.passo(1/60);
      if(!e.U.D.every(Number.isFinite)||!Number.isFinite(e.pos.lengthSq()))throw Error('Posa non valida '+i);
      const punto=e.sonda();
      const piedi=['l','r'].map(l=>{
        const w=punto('ball_'+l).applyAxisAngle(new V(0,1,0),e.yaw).add(e.pos);
        return w.toArray();
      });
      const sc=e.scav;
      const mano=e.stato==='scavalca'?punto(sc.lato>0?'hand_l':'hand_r').applyAxisAngle(new V(0,1,0),e.yaw).add(e.pos).distanceTo(sc.mano):null;
      const eq=e.stato==='filo'?{peso:e.appiglio.eq,mani:punto('hand_l').y-punto('hand_r').y,profondita:punto('hand_l').z-punto('hand_r').z}:null;
      const muro=prova==='muro'?{polso:punto('hand_r').toArray(),testa:punto('head').x}:null;
      const barra=prova==='9'&&e.stato==='corda'?['l','r'].map(l=>{
        const polso=punto('hand_'+l).applyAxisAngle(new V(0,1,0),e.yaw).add(e.pos);
        const spalla=punto('upperarm_'+l),clav=punto('clavicle_'+l);
        return [Math.hypot(polso.y-2.9,polso.z-4),spalla.y-clav.y,spalla.distanceTo(punto('hand_'+l))];
      }):null;
      const braccia=prova==='passo'?['l','r'].map(l=>[punto('lowerarm_'+l).z,punto('hand_'+l).z,punto('hand_'+l).y,punto('foot_'+l).z]):null;
      const stacco=salto||serie?{volo:e.stacco?.volo,polso:Math.max(punto('hand_r').y,punto('hand_l').y),lato:e.stacco?.lato,t:e.stacco?.t,apertura:punto('calf_l').z-punto('calf_r').z}:null;
      dati.push({braccia,barra,stacco,muro,eq,st:e.stato,z:e.pos.z,y:e.pos.y,v:e.velo,piedi,mano});
    }
    $('output').dataset.misura=JSON.stringify(dati);
    return;
  }
  let ultimo=performance.now(), tempo=0;
  r.setAnimationLoop(now=>{
    const w=canvas.clientWidth,h=canvas.clientHeight;
    if(canvas.width!==Math.floor(w*r.getPixelRatio())||camera.aspect!==w/h){
      r.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();
    }
    const reale=Math.min(.1,Math.max(0,(now-ultimo)/1000));
    pad.aggiorna(reale);
    const dt=debug.tempo(reale*(lento?.25:1)),n=Math.ceil(dt*60);
    const attivo=document.body.classList.contains('pad');
    aiutoPad.textContent=attivo?'Leva '+Math.round(Math.hypot(joy.x,joy.y)*100)+'% · '+pad.nome(7)+' '+Math.round(joy.spinta*100)+'%':'Premi un tasto del gamepad per attivarlo';
    const guida=attivo?
      [pad.nome(0)+' salto',pad.nome(1)+' giù',pad.nome(4)+' / '+pad.nome(5)+' prova',pad.nome(9)+' riparti',pad.nome(2)+' rallenta',pad.nome(8)+' profilo',pad.nome(3)+' centra',pad.nome(6)+' vettori'].join(' · '):
      consigli[menu.selectedIndex]+' · WASD · Maiusc corsa · Spazio salto · C giù · R riparti · 0–9 prova · T scale ripide';
    if($('p').textContent!==guida)$('p').textContent=guida;
    tempo+=dt;ultimo=now;
    for(let i=0;i<n;i++){
      e.passo(dt/n);
      debug.misura(dt/n);
    }
    if(e.pos.x< -28||e.pos.x>41||e.pos.z< -7||e.pos.z>40||e.pos.y< -4)riparti();
    a.applica(e.U);a.corpo.position.copy(e.pos);a.corpo.rotation.y=e.yaw;
    for(const nome of ['mercante','popolana']){
      const npc=figura(nome);npc.campiona(npc.clip,tempo);
    }
    const suolo=e.attrezzi.terra(e.pos,.2,6);
    ombra.visible=!!suolo&&e.stato!=='acqua';
    if(suolo)ombra.position.set(e.pos.x,suolo.point.y+.012,e.pos.z);
    const stato=$('output');
    stato.dataset.stato=e.stato;
    stato.dataset.z=e.pos.z;
    stato.dataset.y=e.pos.y;
    stato.textContent=e.stato+'  ·  '+e.velo.toFixed(2)+' m/s  ·  quota '+e.pos.y.toFixed(2)+' m  ·  z '+e.pos.z.toFixed(1)+' m';
    if(laterale){
      profilo.aspect=w/h;profilo.updateProjectionMatrix();
      const y=menu.selectedIndex===1?1.18:e.pos.y+1;
      profilo.position.set(e.pos.x-3.85,y+.24,e.pos.z);
      profilo.lookAt(e.pos.x,y,e.pos.z);
    }
    r.render(mondo,laterale?profilo:camera);
  });
}
