// Interfaccia della visita (non del gioco): benvenuto, modi, elenco dei luoghi, opzioni, guida ai comandi, comandi del tour, indicazione del posto. Lo stile e' in interfaccia.css.
// Non tocca la scena: guarda le classi di <body> scritte da main.js e chiama le funzioni che riceve.
import { lingua, tr, suCambio } from './lingua.js'; import { dove } from './vie.js'; import { ETICHETTE } from './luoghi.js';
const $=s=>document.querySelector(s), B=document.body, tocco=matchMedia('(pointer:coarse)'), stretto=matchMedia('(max-width:900px)');
const mem={ leggi(k){ try{ return localStorage.getItem('savona-ui-'+k); }catch{ return null; } }, scrivi(k,v){ try{ localStorage.setItem('savona-ui-'+k,v); }catch{} } };
// Esc chiude prima di tutto il foglio aperto: per questo si ascolta prima degli altri
let chiudiFoglio=()=>false; addEventListener('keydown',e=>{ if(e.code==='Escape'&&chiudiFoglio()){ e.stopImmediatePropagation(); e.preventDefault(); } },true);

export function creaInterfaccia({Q,tour,segnali,dallAlto,vai,apriLuogo,apriMappa,fonti,fermaVetrina,modo,dove:posto}){
  const el=(n,c,t)=>{ const e=document.createElement(n); if(c) e.className=c; if(t!=null) e.textContent=t; return e; };
  // ---- fogli: elenco dei luoghi, opzioni, tappe. Uno alla volta; il fuoco entra e poi torna dov'era
  const FOGLI={luoghi:['#luoghi','#luoghiapri'],opzioni:['#opzioni','#opzioniapri'],tappe:['#tlista','#ttappe']}; let foglio=null, da=null;
  function apri(n){ if(foglio) chiudi(false); const [f,b]=FOGLI[n]; da=document.activeElement===B?$(b):document.activeElement; foglio=n; $(f).hidden=false; $(b).setAttribute('aria-expanded',true); ($(f).querySelector('[aria-current=true]')||$(f).querySelector('h2')).focus({preventScroll:true}); $(f).querySelector('[aria-current=true]')?.scrollIntoView({block:'center'}); }
  function chiudi(torna=true){ if(!foglio) return false; const [f,b]=FOGLI[foglio]; foglio=null; $(f).hidden=true; $(b).setAttribute('aria-expanded',false); if(torna) (da?.isConnected&&da.checkVisibility?.()!==false?da:$(b)).focus({preventScroll:true}); return true; }
  for(const n in FOGLI){ const [f,b]=FOGLI[n]; $(b).onclick=()=>foglio===n?chiudi():apri(n); $(f+' .chiudi').onclick=()=>chiudi(); }
  addEventListener('pointerdown',e=>{ if(foglio&&!e.target.closest(FOGLI[foglio].join(','))) chiudi(false); },true);
  chiudiFoglio=()=>{ if(B.classList.contains('inmappa')) return false; if(chiudi()) return true; if(!$('#benvenuto').hidden){ viaBenvenuto(); return true; } if(B.classList.contains('fonti')){ fonti(false); return true; } return false; };
  // ---- luoghi
  function elenco(){ for(const [id,dentro] of [['#lucitta',false],['#lucattedrale',true]]) $(id).replaceChildren(...segnali.elenco.filter(l=>l.int===dentro).map(l=>{ const li=el('li'), b=el('button','certo',l.nome); b.type='button'; b.dataset.g=l.c; b.append(el('span','nascosto',', '+tr(GRADI[l.c]).toLowerCase())); b.onclick=()=>{ chiudi(false); viaBenvenuto(); apriLuogo(l.i); }; li.append(b); return li; })); }
  const GRADI={D:'Documentato',P:'Documentato in parte',I:'Ricostruzione ipotetica'};
  $('#mappaapri').onclick=$('#tmappa').onclick=()=>{ viaBenvenuto(); apriMappa(); }; $('#alto').onclick=()=>dallAlto();
  $('#ltutte').onclick=()=>fonti(true);
  // ---- testo del punto di vista: sui telefoni parte ridotto
  let intero=mem.leggi('testo'); intero=intero===null?!matchMedia('(max-width:900px),(max-height:560px)').matches:intero==='si';
  const testo=()=>{ B.classList.toggle('ridotto',!intero); $('#leggi').setAttribute('aria-expanded',intero); $('#leggi span').textContent=tr(intero?'Riduci':'Leggi'); };
  $('#leggi').onclick=()=>{ intero=!intero; mem.scrivi('testo',intero?'si':'no'); testo(); misura(); };
  // ---- guida: solo i comandi del modo in cui si e'
  const K=(it,en,...t)=>({it,en,t}), M=['Maiusc','Shift'], R=['Rotellina','Wheel'], T=['Trascina','Drag'];
  const GUIDA={ mouse:{
      alto:[K('gira attorno alla città','move around the city',T),K('avvicinati','move closer',R),K('gira e avvicinati da tastiera','the same from the keyboard','← ↑ → ↓','+ −'),K('mappa','map','M'),K('elenco dei luoghi','list of places','L')],
      volo:[K('muoviti','move','W A S D'),K('sali, scendi','up, down','E','Q'),K('più veloce','faster',M),K('cambia velocità','change speed',R),K('apri la scheda di un nome','open the card of a name',['Clic','Click']),K('mappa','map','M'),K('foto','photo','P'),K('libera il mouse, poi torna dall’alto','release the mouse, then back above','Esc')],
      cammina:[K('muoviti','move','W A S D'),K('corri','run',M),K('mappa','map','M'),K('foto','photo','P'),K('libera il mouse, poi torna dall’alto','release the mouse, then back above','Esc')] },
    dito:{ alto:[K('gira attorno alla città','move around the city',['Un dito','One finger']),K('avvicinati e spostati','move closer and across',['Due dita','Two fingers'])],
      volo:[K('muoviti dove guardi','move where you look',['Leva','Stick']),K('guardati intorno','look around',T),K('apri la sua scheda','open its card',['Tocca un nome','Tap a name'])],
      cammina:[K('cammina','walk',['Leva','Stick']),K('guardati intorno','look around',T)] },
    pad:{ alto:[K('mappa','map',8)], volo:[K('muoviti','move',['Leva sinistra','Left stick']),K('guarda','look',['Leva destra','Right stick']),K('sali, scendi','up, down',0,1),K('mappa','map',8),K('foto','photo',5)],
      cammina:[K('muoviti','move',['Leva sinistra','Left stick']),K('guarda','look',['Leva destra','Right stick']),K('corri','run',7),K('mappa','map',8),K('foto','photo',5)] } };
  let guidaSu=false, tg=0, vista=''; const vistiG=new Set();
  function guida(si){ guidaSu=si; clearTimeout(tg); $('#guida').hidden=!si; $('#guidaapri').setAttribute('aria-expanded',si); if(si) scriviGuida(); setTimeout(misura,0); }
  const PAD={0:'A',1:'B',5:'RB',7:'RT',8:'Back'};
  function scriviGuida(){ const en=lingua()==='en', L=GUIDA[B.classList.contains('pad')?'pad':tocco.matches?'dito':'mouse'][modo()]; $('#guida dl').replaceChildren(...L.flatMap(q=>{ const dt=el('dt'); for(const t of q.t){ const k=el('kbd','',typeof t==='number'?PAD[t]:Array.isArray(t)?t[en?1:0]:t); if(typeof t==='number') k.dataset.pad=t; dt.append(k); } const dd=el('dd','',en?q.en:q.it); if(q.t[0]===R&&modo()==='volo'){ dd.append(' (',Object.assign(el('span'),{id:'vel2',textContent:$('#vel').textContent}),' m/s)'); } return [dt,dd]; })); }
  $('#guidaapri').onclick=()=>guida(!guidaSu);
  // la prima volta in ogni modo la guida si apre da sola e poi si ritira
  function proponi(m){ if(vistiG.has(m)){ guida(false); return; } vistiG.add(m); guida(true); tg=setTimeout(()=>guida(false),11000); }
  new MutationObserver(()=>{ const v=$('#vel2'); if(v) v.textContent=$('#vel').textContent; }).observe($('#vel'),{childList:true,characterData:true,subtree:true});
  // ---- dove si e': la via o la piazza camminando, il luogo piu' vicino volando
  let td=0, ultimo='', cand='', volte=0;
  function qui(){ const m=modo(); if(m==='alto') return; const {p,duomo}=posto(); let n='', s=''; if(duomo) n=tr('Cattedrale di S. Maria'); else if(m==='cammina'){ const v=dove(p.x,p.z); if(v){ n=v.n; s=lingua()==='en'?v.en:v.it; } }
    if(!n){ let b=null, bd=m==='volo'?180:70; for(const [t,q] of ETICHETTE){ const d=Math.hypot(q[0]-p.x,q[2]-p.z); if(d<bd){ bd=d; b=t; } } n=b?tr(b):''; s=b?tr('Vicino a'):''; }
    const c=n+'|'+s; if(c!==cand){ cand=c; volte=0; } if(c===ultimo||ultimo&&++volte<2) return; ultimo=c; $('#dove').hidden=!n; $('#dove b').textContent=n; $('#dove span').textContent=s; $('#dove').classList.toggle('sopra',s===tr('Vicino a')); misura(); }
  // ---- posto libero per i nomi sulla scena: lontano dai comandi
  let ing=[]; function misura(){ ing=['#sopra h1','#modi','#comandi','#sotto','#quadro','#gmini','#leva','#guida'].map($).filter(e=>e&&(e.checkVisibility?.({visibilityProperty:true})??e.offsetWidth)).map(e=>e.getBoundingClientRect()).filter(r=>r.width).map(r=>[r.left-4,r.top-4,r.right+4,r.bottom+4]); }
  const libero=(x0,y0,x1,y1)=>{ for(const r of ing) if(x0<r[2]&&x1>r[0]&&y0<r[3]&&y1>r[1]) return false; return true; };
  // ---- modo corrente: si legge dalle classi di <body>
  function aggiorna(){ const c=B.classList, sch=c.contains('scheda'), m=sch&&B.dataset.da||modo(); $('#alto').setAttribute('aria-pressed',m==='alto'); $('#vola').setAttribute('aria-pressed',m==='volo'); $('#cammina').setAttribute('aria-pressed',m==='cammina');
    for(const s of ['#sopra','#sotto','#segnali','#gioco','#luogo','#quadro']) $(s).inert=c.contains('fonti'); const v=c.contains('pronta')&&!sch&&!c.contains('intour')&&$('#benvenuto').hidden?m:''; if(v!==vista){ vista=v; if(v&&!c.contains('vetrina')) proponi(v); else guida(false); ultimo=''; clearInterval(td); if(v&&v!=='alto'){ qui(); td=setInterval(qui,400); } }
    if(c.contains('pronta')&&!pronto){ pronto=true; if(!['v','foto','ora','giro'].some(q=>Q.has(q))&&!c.contains('intour')&&modo()==='alto'){ $('#benvenuto').hidden=false; c.add('accolto'); } } requestAnimationFrame(misura); }
  let pronto=false; new MutationObserver(aggiorna).observe(B,{attributes:true,attributeFilter:['class','data-da']}); addEventListener('resize',()=>{ sposta(); misura(); }); for(const s of ['#sopra','#sotto']) $(s).addEventListener('transitionend',misura);
  // ---- benvenuto: le tre cose che si possono fare
  function viaBenvenuto(){ if($('#benvenuto').hidden) return; $('#benvenuto').hidden=true; B.classList.remove('accolto'); aggiorna(); }
  $('#btour').onclick=()=>{ viaBenvenuto(); parti(); }; $('#besplora').onclick=()=>{ viaBenvenuto(); fermaVetrina(); vai(0); $('#alto').focus({preventScroll:true}); }; $('#bschede').onclick=()=>{ viaBenvenuto(); fermaVetrina(); apri('luoghi'); };
  $('#c').addEventListener('pointerdown',viaBenvenuto); $('#c').addEventListener('wheel',viaBenvenuto,{passive:true}); new MutationObserver(()=>{ if(!B.classList.contains('accolto')) viaBenvenuto(); }).observe(B,{attributes:true,attributeFilter:['class']});
  for(const b of ['#vola','#cammina','#alto']) $(b).addEventListener('click',viaBenvenuto,true);
  // ---- tour narrato: tappe, sottotitoli, volume, comandi che si ritirano
  const T_=$('#tour'); let ripresa=-1, tr_=0, fermo=false, vol=+(mem.leggi('volume')??1), muto=false, sot=mem.leggi('sottotitoli')!=='no'; if(!(vol>=0&&vol<=1)) vol=1;
  const nome=()=>{ $('#avviatour span').textContent=tr(ripresa>=0?'Riprendi il tour':'Tour narrato'); }, parti=()=>{ viaBenvenuto(); $('#tfine').hidden=true; tour.avvia(Math.max(0,ripresa)); };
  $('#avviatour').onclick=parti;
  const audio=()=>{ tour.suono(vol,muto); $('#tvolume').value=muto?0:vol; $('#tmuto').setAttribute('aria-pressed',!muto&&vol>0); T_.classList.toggle('muto',muto||!vol); };
  const scritte=()=>{ T_.classList.toggle('senza',!sot); $('#tsot').setAttribute('aria-pressed',sot); };
  $('#tvolume').oninput=e=>{ vol=+e.target.value; muto=false; mem.scrivi('volume',vol); audio(); }; $('#tmuto').onclick=()=>{ if(!vol){ vol=1; muto=false; } else muto=!muto; audio(); }; $('#tsot').onclick=()=>{ sot=!sot; mem.scrivi('sottotitoli',sot?'si':'no'); scritte(); }; audio(); scritte();
  function mostra(){ T_.classList.remove('quieto'); clearTimeout(tr_); if(!fermo) tr_=setTimeout(()=>{ if(!fermo&&!foglio&&!T_.querySelector('#tcom :focus-visible')&&!T_.querySelector('#tcom:hover')) T_.classList.add('quieto'); },4000); }
  for(const n of ['pointermove','pointerdown','keydown']) addEventListener(n,()=>{ if(tour.attivo) mostra(); },{passive:true}); T_.addEventListener('focusin',mostra);
  document.addEventListener('tour:tappa',e=>{ const {k,n,titolo}=e.detail; ripresa=k; $('#tdove span').textContent=`${tr('Tappa')} ${k+1} ${tr('di')} ${n}`; $('#tdove b').textContent=titolo; $('#tbar').setAttribute('aria-valuenow',k+1); $('#tbar').setAttribute('aria-valuemax',n); $('#tbar').style.setProperty('--tappe',n); $('#tbar').setAttribute('aria-valuetext',`${k+1} ${tr('di')} ${n}: ${titolo}`);
    $('#tlista ol').replaceChildren(...tour.capitoli.map((c,i)=>{ const li=el('li'), b=el('button'); b.type='button'; b.append(el('span','',i+1),el('b','',c.titolo),el('small','',`${Math.floor(c.durata/60)}:${String(Math.round(c.durata%60)).padStart(2,'0')}`)); if(i===k) b.setAttribute('aria-current',true); b.onclick=()=>{ chiudi(false); tour.va(i); $('#tpausa').focus({preventScroll:true}); }; li.append(b); return li; })); mostra(); });
  document.addEventListener('tour:pausa',e=>{ fermo=e.detail; T_.classList.toggle('fermo',fermo); mostra(); });
  const F_=$('#tfine'), sipario=r=>{ F_.classList.remove('via','pronto'); F_.hidden=r>9; F_.style.setProperty('--titolo',Math.min(1,Math.max(0,(9-r)/2.2)).toFixed(3)); F_.style.setProperty('--buio',Math.min(1,Math.max(0,(4.6-r)/4)).toFixed(3)); };
  document.addEventListener('tour:chiusura',e=>sipario(e.detail.resta)); document.addEventListener('tour:tappa',()=>{ F_.hidden=true; });
  document.addEventListener('tour:fine',e=>{ F_.hidden=true; chiudi(false); fermo=false; T_.classList.remove('fermo','quieto'); ripresa=e.detail.finito||e.detail.k===0?-1:e.detail.k; nome(); if(e.detail.finito){ sipario(0); F_.classList.add('pronto'); $('#fesplora').focus({preventScroll:true}); } else $('#avviatour').focus({preventScroll:true}); });
  $('#tbar').addEventListener('click',e=>{ const r=$('#tbar').getBoundingClientRect(); tour.va(Math.min(tour.capitoli.length-1,Math.floor((e.clientX-r.left)/r.width*tour.capitoli.length))); }); $('#tbar').addEventListener('pointermove',e=>{ const r=$('#tbar').getBoundingClientRect(), i=Math.min(tour.capitoli.length-1,Math.max(0,Math.floor((e.clientX-r.left)/r.width*tour.capitoli.length))); $('#tbar').title=`${i+1}. ${tour.capitoli[i].titolo}`; });
  const chiudiFine=()=>{ if(F_.hidden||F_.classList.contains('via')) return; F_.classList.add('via'); setTimeout(()=>{ if(F_.classList.contains('via')) F_.hidden=true; },1400); }; F_.addEventListener('keydown',e=>{ if(e.code==='Escape'){ e.stopPropagation(); $('#fesplora').click(); } }); $('#fluoghi').onclick=()=>{ chiudiFine(); apri('luoghi'); }; $('#frivedi').onclick=parti; $('#fesplora').onclick=()=>{ viaBenvenuto(); chiudiFine(); $('#alto').focus({preventScroll:true}); }; for(const n of ['pointerdown','wheel']) $('#c').addEventListener(n,chiudiFine,{passive:true}); for(const b of ['#comandi','#modi']) $(b).addEventListener('click',chiudiFine,true);
  // ---- tasti
  addEventListener('keydown',e=>{ if(e.metaKey||e.ctrlKey||e.altKey||e.repeat||B.classList.contains('infoto')||!B.classList.contains('pronta')||e.target.closest?.('input,select')) return; const c=B.classList, tu=c.contains('intour'), sch=c.contains('scheda');
    if(c.contains('inmappa')||c.contains('fonti')) return; if(e.code==='KeyM'&&(tu||sch||modo()==='alto')){ chiudi(false); viaBenvenuto(); apriMappa(); } else if(tu){ if(e.code==='KeyS') $('#tsot').click(); else if(e.code==='KeyT') $('#ttappe').click(); } else if(e.code==='KeyL'&&!c.contains('catturato')&&!sch) $('#luoghiapri').click(); else if((e.key==='?'||e.code==='KeyH')&&!sch) guida(!guidaSu); });
  $('#ore').addEventListener('keydown',e=>{ const d={ArrowRight:.25,ArrowUp:.25,ArrowLeft:-.25,ArrowDown:-.25,PageUp:1,PageDown:-1}[e.code]; if(!d) return; e.preventDefault(); const o=$('#ore'); o.value=+o.value+d; o.dispatchEvent(new Event('input')); clearTimeout(o.t); o.t=setTimeout(()=>o.dispatchEvent(new Event('change')),250); });
  // ---- la mappa: a chiusura il fuoco torna dov'era
  let daMappa=null; { let era=false; new MutationObserver(()=>{ const m=B.classList.contains('inmappa'); if(m===era) return; era=m; if(m){ daMappa=document.activeElement; guida(false); } else { const t=B.classList.contains('intour')?$('#tpausa'):modo()==='alto'?$('#mappaapri'):null; if(t) t.focus({preventScroll:true}); else document.activeElement?.blur?.(); } }).observe(B,{attributes:true,attributeFilter:['class']}); }
  // ---- fonti: ogni capitolo si apre da solo; le voci che riguardano solo l'altra pagina qui non servono
  for(const d of document.querySelectorAll('#pannello>div')){ let D=null, primo=true; for(const n of [...d.children]) if(n.tagName==='H3'){ D=el('details'); if(primo) D.open=true; primo=false; if(/^(Musica|Suoni) del gioco$|^(Music|Sounds) of the game$/.test(n.textContent.trim())) D.hidden=true; const s=el('summary'); n.before(D); s.append(n); D.append(s); } else if(D) D.append(n); }
  // la lingua sta in alto quando c'e' posto, altrimenti fra le opzioni
  function sposta(){ const L=$('#lingua'), p=stretto.matches?$('#olingua'):$('#comandi'); if(L.parentNode!==p) p.append(L); $('#olingua').parentNode.hidden=!stretto.matches; }
  sposta(); suCambio(()=>{ elenco(); testo(); nome(); $('#tpausa span').textContent=tr(fermo?'Riprendi':'Pausa'); if(guidaSu) scriviGuida(); ultimo=''; requestAnimationFrame(misura); });
  return { libero, misura, guida, apri, chiudi }; }
