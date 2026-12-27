// I suggerimenti di gioco: una riga davanti a chi gioca, tasti disegnati e poche parole, senza riquadri. Non fermano niente e spariscono appena si fa la cosa. Il cartiglio di pergamena resta alla storia dei luoghi.
export function creaSuggerimento({el,lingua,pad}){
  let s=null, t=0, ok=0, via=0; const tasto=(x,l)=>{ const b=document.createElement('kbd'); b.textContent=x; if(l) b.className=l; return b; };
  function scrivi(){ const en=lingua()==='en', conPad=document.body.classList.contains('pad'), dito=!conPad&&matchMedia('(pointer:coarse)').matches; const v=s[conPad?'pad':dito?'dito':'tasti'], k=conPad+'|'+dito+'|'+en; if(s.k===k) return; s.k=k; el.replaceChildren(); for(const p of v[en?1:0]) el.append(typeof p==='string'?Object.assign(document.createElement('span'),{textContent:p}):tasto(p.b!==undefined?pad(p.b):p.t,p.b===undefined&&p.leva?'leva':'')); }
  return { get attivo(){return !!s},
    // q: {tasti,pad,dito: [italiano,inglese] fatti di parole e {t:'W'} o {b:7}, fatto:()=>gia' lo fa, dopo: secondi prima di comparire, max}
    mostra(q){ s=q; el.classList.toggle('lato',!!q.lato); el.classList.toggle('diario',!!q.diario); t=-(q.dopo||0); ok=via=0; el.classList.remove('su','fatto'); }, togli(){ s=null; el.classList.remove('su','fatto'); },
    passo(dt,visibile){ if(!s) return; if(!visibile){ el.classList.remove('su'); return; } t+=dt; if(t<0){ if(s.fatto()) ok+=dt; if(ok>1.2) s=null; return; } if(via>0){ via-=dt; if(via<=0) this.togli(); return; } scrivi(); el.classList.add('su'); ok=s.fatto()?ok+dt:0; if(ok>.35||t>(s.max||8)){ if(ok>.35) el.classList.add('fatto'); via=.5; if(t>(s.max||8)) el.classList.remove('su'); } } }; }
const T=t=>({t}), B=b=>({b}), L={t:'L',leva:true};
// la prima scala: chi la riceve e' gia' sui pioli
export const SCALA={lato:true,tasti:[['Tieni',T('W'),'per salire'],['Hold',T('W'),'to climb']],pad:[['Tieni avanti',L,'per salire'],['Hold forward',L,'to climb']],dito:[['Trascina la leva in su per salire'],['Drag the stick up to climb']]};
export const PARETE={tasti:[[T('W'),T('A'),T('S'),T('D'),'sali e spostati',T('Spazio'),'balza lontano'],[T('W'),T('A'),T('S'),T('D'),'climb and move',T('Space'),'leap']],pad:[[L,'sali e spostati',B(0),'balza lontano'],[L,'climb and move',B(0),'leap']],dito:[['Trascina la leva per salire,',T('Salta'),'per balzare lontano'],['Drag the stick to climb,',T('Jump'),'to leap']]};
// il diario aperto: lo chiude chi gioca (se non lo fa, dopo qualche secondo si chiude da se')
export const CHIUDI={diario:true,tasti:[[T('E'),'chiudi il diario'],[T('E'),'close your diary']],pad:[[B(2),'chiudi il diario'],[B(2),'close your diary']],dito:[['Tocca per chiudere il diario'],['Tap to close your diary']]};
