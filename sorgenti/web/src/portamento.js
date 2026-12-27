// Il portamento dei passanti: quel poco che i clip non possono sapere. Lo sguardo che precede il giro, il peso che passa da una gamba all'altra,
// il respiro, i passi di chi si volta. Si calcola solo per chi e' vicino; la scheda video applica il resto (iVit in figure.js).
const PI2=Math.PI*2, ang=a=>((a+Math.PI*3)%PI2+PI2)%PI2-Math.PI, lim=(v,a)=>Math.max(-a,Math.min(a,v)), sorte=(a,b)=>{ const h=Math.sin(a*91.7+b*47.3)*43758.5453; return h-Math.floor(h); };
const DRITTI=/^(fermo|fermo2|fermo_v|fianchi|braccia|parla|parla2|annuisce|nega|prende|chiama|guardia|testa_ferma|pronto)$/, SI_VOLTA=/^(fermo|fermo2|fermo_v|fianchi|braccia|parla|parla2|annuisce|nega)$/;
export const LONTANO=45;
// le espressioni regolari si consultano una volta per gesto, non a ogni fotogramma
const TIPO=new Map(), tipo=n=>{ let t=TIPO.get(n); if(t===undefined) TIPO.set(n,t=(DRITTI.test(n)?1:0)|(SI_VOLTA.test(n)?2:0)); return t; };
// ognuno ha il suo tempo: due che fanno lo stesso gesto non vanno insieme
export const passoProprio=i=>.86+.28*((i*.6180339887)%1);
// voltarsi da fermi: la rotazione parte e si ferma con gradualita', mai piu' svelta di quanto i piedi possano seguire
export function voltati(g,e,dt,k=1){ const v=lim(e*4,2.4*k); g.om=(g.om||0)+lim(v-(g.om||0),10*k*dt); const s=g.om*dt; g.d+=Math.abs(s)>Math.abs(e)?e:s; }
// g: la persona; e' chiamata a ogni fotogramma disegnato. Scrive g.vi = [testa, busto, fianchi (m), respiro (m)] e rende il peso del passo di volta (0..1)
export function portamento(g,dt,T,M,eroe){
  const v=g.vi||(g.vi=new Float32Array(4)); let m=g.mt;
  if(!m||m.rid!==g.rid||T-m.T>.5){ m=g.mt={rid:g.rid,T,d:g.d,w:0,fg:0,verso:1,testa:0,vt:0,busto:0,lato:0,vl:0,n:0,tg:0,tl:0,su:0,gu:sorte(g.i,1)<.5?-1:1}; }
  if(g.dist>LONTANO){ v.fill(0); m.T=T; m.d=g.d; return 0; }
  const dd=ang(g.d-m.d), om=dt>0?dd/dt:0; m.d=g.d; m.T=T;
  const cammina=(g.vel||0)>.12, k=tipo(g.mov), dritto=k&1, mani=!!(g.o||g.ob), urto=!!g.rea;
  // i passi di chi si volta: entrano solo a gesto precedente finito, cosi' non si scavalcano due sfumature
  const gira=!cammina&&!mani&&!urto&&!g.bim&&k&2&&g.bl<.02&&Math.abs(om)>.55;
  if(gira) m.verso=om>0?1:-1;
  m.w+=lim((gira?1:0)-m.w,dt*(gira?7:4.5));
  if(m.w>0){ const c=M[m.verso>0?'gira_s':'gira_d'], teta=M.teta||1.4; if(gira) m.fg=(m.fg+Math.abs(dd)/teta)%1; else { /* si finisce il passo a meta', col piede a terra */ const q=(m.fg*2)%1; if(q>.06&&q<.94) m.fg=(m.fg+dt*1.1)%1; } m.f=c.i+m.fg*(c.f-1); }
  // ---- lo sguardo
  let meta=0; const e=ang((g.dv??g.d)-g.d);
  const assorto=urto||g.ascolta||g.forza||g.suW>0||(!dritto&&!cammina);
  if(!assorto){
    if(Math.abs(e)>.22) meta=lim(e*.85,.8);      // si guarda dove si sta per andare
    else {
      if(T>m.tg){ const q=sorte(g.i,++m.n); m.tg=T+2.2+q*4.5; m.su=sorte(g.i+7,m.n)<(cammina?.38:.6)?(sorte(g.i+3,m.n)-.5)*(cammina?.9:1.35):0; }
      const c=g.posto?.c, chi=c?.chi;
      if(chi&&chi!==g&&!cammina) meta=lim(ang(Math.atan2(chi.x-g.x,chi.z-g.z)-g.d),.62)+m.su*.18;      // chi ascolta guarda chi parla
      else if(!g.banco&&!(eroe&&Math.hypot(eroe.x-g.x,eroe.z-g.z)<6)) meta=m.su*(chi===g?.35:1);
    }
  }
  // molla smorzata: parte piano, arriva piano
  m.vt+=((meta-m.testa)*30-m.vt*10.5)*Math.min(dt,.05); m.testa+=m.vt*Math.min(dt,.05);
  m.busto+=(m.testa*.2-m.busto)*Math.min(1,dt*2.5);
  // ---- il peso: da fermi ci si appoggia ora su una gamba ora sull'altra
  let lato=0; if(dritto&&!cammina&&!urto&&!mani&&m.w<.05){ if(T>m.tl){ m.tl=T+3.5+sorte(g.i+11,++m.n)*6; m.gu=-m.gu; } lato=m.gu*(.024+.020*sorte(g.i,9))*(g.mov==='guardia'?.5:1); }
  m.vl+=((lato-m.lato)*9-m.vl*6)*Math.min(dt,.05); m.lato+=m.vl*Math.min(dt,.05);
  const fase=T*(1.45+.4*sorte(g.i,5))+g.i*2.4;
  v[0]=m.testa; v[1]=cammina||mani?0:m.busto;      /* chi ha qualcosa in mano non torce il busto: l'attrezzo e' posato a parte */  v[2]=m.lato; v[3]=g.mov==='dorme'?.003*Math.sin(fase*.7):.0045*Math.sin(fase)*(cammina?.4:1);
  return m.w; }
