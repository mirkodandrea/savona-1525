// La musica del gioco si compone da sola: spezzoni di otto battute, tutti compatibili fra loro (generatore/musica/spezzoni.py), scelti uno dopo l'altro secondo quello che succede.
// Ogni file ha un battito di levare e la coda del riverbero: qui si sovrappongono sulla griglia. Si cambia fase alla quarta o all'ottava battuta; un jingle entra sul primo battito utile.
const OTT=60/108/3, BATT=OTT*6, BATTITO=OTT*3, LEV=BATTITO, ANT=.2;
const FASI={esplora:8,quieto:4,cima:2,missione:8}, JINGLE={torre:4,consegna:3,tardi:3,via:2,finale:8};
// quanto si sente: sottofondo mentre si gira, cresce con la corsa e nelle consegne, piena sulle torri e nei jingle, quasi via quando si parla. Sale in fretta, scende piano
const PIANO={esplora:.27,quieto:.22,cima:.44,missione:.36,jingle:.56}, SCENA=.60, CORSA=.10, PARLA=.13;
export function creaMusica({C,vv,uscita,caso=Math.random}){
  const cor={}, B={}, pronto={}, ultimi={}, log=[]; const liv={p:0,f:'esplora',t:-1,onda:1}; let ora=null, tp=0, evento=null, fila=0, fermo=0, corre=0, cimaT=0, voce=1, tutta=false, passaggi=null; const filtro=C.createBiquadFilter(), G=C.createGain(), gR=C.createGain(); filtro.type='lowpass'; filtro.frequency.value=18000; G.gain.value=0; gR.gain.value=0; gR.connect(filtro); filtro.connect(G); G.connect(uscita);
  const scarica=n=>cor[n]??=fetch(vv(`suoni/musica/${n}.mp3`)).then(r=>{ if(!r.ok) throw Error(n); return r.arrayBuffer(); }), apri=async n=>B[n]??await C.decodeAudioData((await scarica(n)).slice(0));
  // per ogni fase c'e' sempre uno spezzone gia' decodificato: gli altri restano compressi, cosi' la memoria e' poca
  // fra i passaggi migliori (passaggi.json, misurati su tutte le coppie) si prende uno non sentito da poco
  const buoni=f=>passaggi?.[ora?.suono]?.[f];
  function scegli(f){ const u=ultimi[f]??=[], P=buoni(f)||Array.from({length:FASI[f]},(_,i)=>i+1); let L=P.filter(i=>!u.slice(-3).includes(i)); if(!L.length) L=[P.reduce((a,b)=>u.lastIndexOf(a)<=u.lastIndexOf(b)?a:b)]; const i=!ora&&f==='esplora'?1:L[caso()*L.length|0]; const nome=f+i; pronto[f]={nome,b:null}; const q=pronto[f]; apri(nome).then(b=>q.b=b,()=>{ if(pronto[f]===q) setTimeout(()=>{ delete pronto[f]; },3000); }); }
  const carica=(async()=>{ passaggi=await fetch(vv('suoni/musica/passaggi.json')).then(r=>r.json()).catch(()=>null); scegli('esplora'); scegli('quieto'); scegli('missione'); for(const n of ['via','torre','consegna','tardi','ritmo1','ritmo2','finale']) try{ B[n]=await apri(n); }catch(e){ console.warn('musica',n); } scegli('cima'); for(const f in FASI) for(let i=1;i<=FASI[f];i++) await scarica(f+i).catch(()=>{ delete cor[f+i]; }); tutta=true; })();
  function parti(b,t,dove){ const s=C.createBufferSource(), g=C.createGain(), da=Math.max(t-ANT,C.currentTime+.005); s.buffer=b; s.connect(g); g.connect(dove); s.start(da,LEV-ANT+(da-(t-ANT))); s.onended=()=>g.disconnect(); return {s,g:g.gain}; }
  function taglia(t,k){ if(!ora) return; for(const v of ora.v){ v.g.setTargetAtTime(0,Math.max(t-.02,C.currentTime),k); try{ v.s.stop(t+k*7); }catch{} } }
  function metti(nome,fase,b,t,batt){ ora={nome,suono:nome==='silenzio'?ora?.suono:nome,fase,t,fine:t+batt*BATT,meta:batt===8&&fase!=='jingle'?t+4*BATT:0,v:b?[parti(b,t,filtro)]:[]}; if(fase==='esplora'){ const r=B['ritmo'+(1+(caso()*2|0))]; if(r) ora.v.push(parti(r,t,gR)); } tp=ora.fine; log.push([nome,+t.toFixed(3)]); if(log.length>300) log.shift(); }
  function voluta({v,corsa,notte}){ if(corsa) return 'missione'; if(cimaT>0) return 'cima'; return fermo>14||notte&&corre<=0?'quieto':'esplora'; }
  return { log, carica, get ora(){return ora}, get tutta(){return tutta}, get pronto(){return pronto},
    evento(n){ evento=n; },
    volume(v){ voce=v; },
    aggiorna(dt,s){ const t=C.currentTime, va=(p,v,k)=>p.setTargetAtTime(v,t,k); { const f=ora&&t<ora.t-.25?liv.f:ora?.fase||'esplora'; liv.f=f; if(f==='esplora'&&liv.t!==ora?.t){ liv.t=ora?.t; liv.onda=.85+caso()*.4; }      /* esplorando il sottofondo respira: ogni giro un po' piu' vicino o piu' lontano */
        const p=s.parla?PARLA:s.gira?SCENA:(PIANO[f]||.22)*(f==='esplora'?liv.onda:1)+(f==='esplora'?CORSA*Math.min(1,corre/6):0); va(G.gain,voce*p*(1-.6*s.dent),voce<=0?.2:s.parla?.35:p>liv.p?.55:f==='esplora'?1.6:1.1); liv.p+=(p-liv.p)*Math.min(1,dt*2); } va(filtro.frequency,18000-16200*s.dent,.4);
      fermo=s.v<1&&!s.appeso?fermo+dt:s.v>2.2||s.appeso?0:fermo; corre=s.v>4.4?Math.min(6,corre+dt*2):Math.max(0,corre-dt); if(s.gira) cimaT=22; else cimaT=Math.max(0,cimaT-dt*(s.v>4.4?2.5:1)); va(gR.gain,corre>1.2&&s.v>3?1:0,corre>1.2?.35:.9);
      if(voce<=0){ taglia(t,.1); ora=null; evento=null; return; }
      if(evento){ if(!B[evento]){ if(tutta) evento=null; } else { let b=t+.06; if(ora&&t<ora.fine) b=ora.t+Math.ceil((t+.06-ora.t)/BATTITO)*BATTITO; if(b-t<ANT+.03||!ora){ taglia(b,.09); metti(evento,'jingle',B[evento],b,JINGLE[evento]); evento=null; prepara(); } return; } }
      const f=voluta(s); if(!ora||t>ora.fine+.1){ const q=pronto[f]; if(q?.b) nuovo(f,t+.25); else if(!q) scegli(f); return; }
      if(ora.meta&&t>ora.meta-ANT-.06){ const m=ora.meta; ora.meta=0; if(f!==ora.fase&&pronto[f]?.b&&t<m){ taglia(m,.13); nuovo(f,m); return; } }
      if(t>ora.fine-ANT-.06){ if(pronto[f]?.b) nuovo(f,ora.fine); else if(!pronto[f]) scegli(f); } } };
  // ogni tanto la musica respira: da fermi tace un giro su quattro, esplorando a lungo si calma per un giro
  function nuovo(f,t){ fila=ora?.fase===f?fila+1:0; if(f==='quieto'&&fila%4===3){ metti('silenzio',f,null,t,8); return; } let q=f; if(f==='esplora'&&fila%12===11&&pronto.quieto?.b) q='quieto'; const p=pronto[q]; (ultimi[q]??=[]).push(+p.nome.slice(q.length)); if(ultimi[q].length>8) ultimi[q].shift(); metti(p.nome,f,p.b,t,8); prepara(); }
  function prepara(){ for(const f in FASI){ const p=pronto[f], b=buoni(f); if(!p||p.nome===ora.nome||b&&!b.includes(+p.nome.slice(f.length))) scegli(f); } }
}
