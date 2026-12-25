// Gamepad: una mappa sola per tutti i modelli standard. Leva sinistra muove (quanto la spingi decide il passo), destra guarda; i tasti finti Pad* si aggiungono a quelli della tastiera.
const morto=(x,y,z)=>{ const r=Math.hypot(x,y); if(r<z) return [0,0]; const k=Math.min(1,(r-z)/(.96-z))/r; return [x*k,y*k]; };
import { opz } from './partite.js';
// i pad PS5 e PS4 che il browser presenta coi tasti nell'ordine di fabbrica (Firefox e Safari meno recenti): si riportano all'ordine standard, croce compresa
const ORDINE=[1,2,0,3,4,5,6,7,8,9,10,11], CROCE=[[12],[12,15],[15],[15,13],[13],[13,14],[14],[14,12]], NO_={pressed:false,value:0}, SI_={pressed:true,value:1};
function standard(p){ if(!p||p.mapping==='standard'||!/sony|054c|dualshock|dualsense|wireless controller/i.test(p.id)||p.axes.length<6) return p; const b=ORDINE.map(i=>p.buttons[i]||NO_), h=p.axes[9], k=h===undefined?-1:Math.round((h+1)*3.5); for(let i=12;i<16;i++) b[i]=p.buttons[i+2]&&h===undefined?p.buttons[i+2]:NO_; if(k>=0&&k<8&&Math.abs((h+1)*3.5-k)<.2) for(const i of CROCE[k]) b[i]=SI_; b[16]=p.buttons[12]||NO_; b[17]=p.buttons[13]||NO_; return {id:p.id,connected:true,timestamp:p.timestamp,vibrationActuator:p.vibrationActuator,axes:[p.axes[0],p.axes[1],p.axes[2],p.axes[5]],buttons:b}; }
export function creaGamepad({tasti,joy,vista,gioco,eroe,avvia,esci,zoom,dici,avviso,occupato=()=>false,foto=null,menu=()=>null,comandi=null,carta=()=>false}){
  let attesa=false, premuto=false, ultimo=0, mosso=false, corre=false, prima=[], stato='', guarda=0, detto=false; const B=document.body, V={}; const tieni=(c,v)=>{ if(v) tasti.add(c); else if(V[c]) tasti.delete(c); V[c]=v; };
  const nomi=p=>{ const s=!/xbox|045e/i.test(p.id)&&/sony|054c|dualshock|dualsense|wireless controller/i.test(p.id), n=/nintendo|057e|pro controller/i.test(p.id), N=s?{0:'✕',1:'○',2:'□',3:'△',4:'L1',5:'R1',6:'L2',7:'R2',11:'R3',8:'Create',9:'Options'}:n?{0:'B',1:'A',2:'Y',3:'X',4:'L',5:'R',6:'ZL',7:'ZR',11:'R3',8:'−',9:'+'}:{0:'A',1:'B',2:'X',3:'Y',4:'LB',5:'RB',6:'LT',7:'RT',11:'R3',8:'Back',9:'Start'}; for(const e of document.querySelectorAll('[data-pad]')) e.textContent=N[e.dataset.pad]; nomiOra=N; }; let nomiOra={0:'A',1:'B',2:'X',3:'Y',4:'LB',5:'RB',6:'LT',7:'RT',8:'Back',9:'Start'};
  let urti=0; const trema=(p,forte,ms)=>opz.trema&&p.vibrationActuator?.playEffect?.('dual-rumble',{duration:ms,strongMagnitude:forte,weakMagnitude:Math.min(1,forte*1.3)})?.catch?.(()=>{});
  addEventListener('gamepadconnected',e=>{ nomi(e.gamepad); if(!detto&&!gioco()){ detto=true; avviso(dici('Gamepad collegato: premi Start per giocare')); } }); addEventListener('gamepaddisconnected',()=>{ libera(); B.classList.remove('pad'); });
  for(const t of ['keydown','pointerdown']) addEventListener(t,()=>B.classList.remove('pad'),true);
  function libera(){ joy.spinta=joy.zoom=0; guarda=0; if(mosso){ joy.x=joy.y=0; mosso=false; } for(const c in V) tieni(c,false); corre=false; }
  return { get guarda(){return guarda>0}, libera, nome:i=>nomiOra[i],
    aggiorna(dt){ guarda=Math.max(0,guarda-dt); let p=null; for(const q of navigator.getGamepads?.()||[]) if(q?.connected&&q.axes.length>=2&&(!p||q.timestamp>p.timestamp)) p=q; p=standard(p); if(!p||!document.hasFocus()){ if(mosso||joy.spinta||guarda||Object.values(V).some(Boolean)) libera(); prima=[]; return; }
      const b=i=>p.buttons[i]?.value>.35||!!p.buttons[i]?.pressed, su=i=>b(i)&&prima.length&&!prima[i]; const [lx,ly]=morto(p.axes[0]||0,p.axes[1]||0,.16), [rx,ry]=morto(p.axes[2]||0,p.axes[3]||0,.14); const usa=lx||ly||rx||ry||p.buttons.some(q=>q.pressed); if(usa&&!B.classList.contains('pad')){ nomi(p); B.classList.add('pad'); }
      const me=menu(); if(me?.aperto){ libera(); attesa=true; me.bottoni(su,b,lx,ly,dt); prima=p.buttons.map((_,i)=>b(i)); return; } if(me&&!gioco()&&!occupato()) me.titolo(su,b,lx,ly,dt);
      // la mappa aperta: le due leve spostano il puntatore, i grilletti ingrandiscono, A mette o toglie il segnaposto. Uscendo, il tasto premuto non deve far saltare o rotolare
      if(carta()){ corre=false; for(const c of ['PadCorri','PadGiu','PadScendi','PadSu']) tieni(c,false); joy.spinta=0; joy.x=Math.max(-1,Math.min(1,lx+rx)); joy.y=Math.max(-1,Math.min(1,ly+ry)); joy.zoom=(p.buttons[7]?.value||0)-(p.buttons[6]?.value||0); if(Math.abs(joy.zoom)<.06) joy.zoom=0; mosso=attesa=true; tieni('PadA',b(0)); tieni('PadB',b(1)); tieni('PadMappa',b(8)||b(17)); prima=p.buttons.map((_,i)=>b(i)); return; }
      if(lx||ly){ joy.x=lx; joy.y=ly; mosso=true; } else if(mosso){ joy.x=joy.y=0; mosso=false; corre=false; }
      if(rx||ry){ vista(-Math.sign(rx)*Math.pow(Math.abs(rx),1.7)*3.1*dt,-Math.sign(ry)*Math.pow(Math.abs(ry),1.7)*2.0*dt); guarda=1.6; }
      if(foto?.attiva){ attesa=true; corre=false; if(premuto){ premuto=p.buttons.some(q=>q.pressed); prima=p.buttons.map((_,i)=>b(i)); return; } tieni('PadScendi',b(4)); tieni('PadSu',b(5)); foto.bottoni(su,b,dt,i=>p.buttons[i]?.value||0); prima=p.buttons.map((_,i)=>b(i)); return; }
      if(attesa){ if(p.buttons.some(q=>q.pressed)){ libera(); prima=p.buttons.map((_,i)=>b(i)); return; } attesa=false; }      // uscendo dalla foto il tasto premuto non deve far saltare o rotolare
      if(su(5)&&foto?.apri()){ libera(); premuto=true; prima=p.buttons.map((_,i)=>b(i)); return; }
      if(su(10)) corre=!corre;
      // Il grilletto regola l'andatura senza perdere la posizione della leva.
      joy.spinta=corre?1:Math.max(0,Math.min(1,((p.buttons[7]?.value||0)-.04)/.96));
      comandi?.(su,b);
      tieni('PadCorri',joy.spinta>.35); tieni('PadA',b(0)); tieni('PadB',b(1)); tieni('PadGiu',b(6)); tieni('PadX',b(2)); tieni('PadMappa',b(8)||b(17));
      if(b(12)) zoom(-420*dt); if(b(13)) zoom(420*dt); if(su(9)&&!occupato()){ if(gioco()) esci(); else avvia(); }
      const e=gioco()&&eroe(); if(e){ if(su(11)||su(3)) vista(null); const u=e.urti; if(u&&u.urti!==urti){ if(u.urti>urti&&u.forza>.45) trema(p,.25+.35*u.forza,90); urti=u.urti; } const s=e.stato; if(s!==stato){ /* il pad si sente solo negli urti veri: caduta rovinosa, capriola da un salto alto, tuffo */ if(s==='caduto') trema(p,1,420); else if(s==='rotola') trema(p,.5,160); else if((s==='acqua'||s==='fieno')&&stato==='tuffo') trema(p,.7,260); stato=s; } }
      prima=p.buttons.map((_,i)=>b(i)); } }; }
