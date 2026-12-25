// Il linguaggio delle scene: da scene/tour.scena a web/data/regia.json (riprese, regia, voli, luce, targhe) e web/data/tour-prova.json (testi e tempi di progetto).
// Quello che accade sta scritto accanto alla frase in cui accade. La guida e' in scene/LEGGIMI.md. Uso: node generatore/scena.mjs [--controlla]
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const PRE=1.1, CODA=1.5, BATT=15, tondo=(x,n=2)=>+x.toFixed(n);      // stessi margini di tour.js; BATT = battute al secondo di chi legge
export const duomo=(a,b,h)=>[-14.5+.671*a+.742*b,27.3+h,-14.5+.742*a-.671*b];
class Errore extends Error {}
const COPPIE={zoom:'z',fuoco:'ap',caldo:'caldo',luce_sala:'luce',esposizione:'ev',colore:'sat',nebbia:'neb',polvere:'pol',mano:'mano',rollio:'rollio',contrasto:'contr',vignetta:'vig',grana:'grana'};
export function leggi(testo,file='scena'){
  const righe=testo.split('\n'), cap=[], voli={}, luce={sole:[],abbaglio:[],campane:[],slancio:[],gabbiani:[]}, targhe=[], stili={}; let c=null, P=null, F=null, R=null, n=0, zero={}, fineT=null;
  const no=m=>{ throw new Errore(`${file}:${n}: ${m}`); };
  const num=s=>{ const v=Number(s); if(s===''||s==null||!Number.isFinite(v)) no(`qui serve un numero, non «${s??''}»`); return v; };
  const punto=s=>{ s=s.trim(); const d=s.match(/^duomo\((.*)\)$/), v=(d?d[1]:s).trim().split(/\s+/).map(num); if(v.length!==3) no(`un punto ha tre numeri: «${s}»`); return d?duomo(...v):v; }, punti=s=>s.split('>').map(punto);
  const coppia=s=>{ const v=s.split('>').map(q=>num(q.trim())); return v.length>1?v:v[0]; };
  const ripresa=()=>R||no('questa riga vuole una «ripresa» prima'), capitolo=()=>c||no('prima serve un «capitolo»');
  // un istante: +1.2 dopo l'inizio della frase appena scritta (o del capitolo, se non ce n'e' ancora una)
  const quando=o=>({k:cap.length-1,r:F?P.i:-1,f:F?F.i:0,o});
  for(let riga of righe){ n++; const l=riga.replace(/(^|\s)#.*$/,'').trim(); if(!l) continue; let m;
    if(m=l.match(/^capitolo (\w+)$/)){ c={id:m[1],nota:'',vicina:0,par:[],riprese:[],durata:0,attacco:2,pausa:3.2,riga:n}; if(cap.some(q=>q.id===c.id)) no(`il capitolo «${c.id}» c'è già`); cap.push(c); P=F=R=null; }
    else if(m=l.match(/^stile (\w+) (.+)$/)){ const o={}; for(const q of m[2].split(/\s*;\s*/)){ const [,k,v]=q.match(/^(\w+) (.+)$/)||no(`non capisco «${q}»`); o[COPPIE[k]||no(`regolazione sconosciuta «${k}»`)]=coppia(v); } stili[m[1]]=o; }
    else if(m=l.match(/^titolo (.+?) \| (.+)$/)){ capitolo().titolo=[m[1],m[2]]; }
    else if(m=l.match(/^nota (.+)$/)) capitolo().nota=m[1];
    else if(m=l.match(/^(durata|attacco|pausa|vicina) (\S+)$/)) capitolo()[m[1]]=num(m[2]);
    else if(m=l.match(/^(documentato|studiosi|ipotesi|libero)$/)){ P={c:{documentato:'D',studiosi:'P',ipotesi:'I',libero:'-'}[m[1]],i:capitolo().par.length,frasi:[],en:[]}; c.par.push(P); F=null; }
    else if(m=l.match(/^«(.*)»(?:\s*\|\s*“(.*)”)?$/)){ if(!P) no('una frase sta sotto «documentato», «studiosi», «ipotesi» o «libero»'); F={i:P.frasi.length,t:m[1]}; P.frasi.push(m[1]); if(m[2]) P.en.push(m[2]); }
    else if(m=l.match(/^\|\s*“(.*)”$/)){ if(!P) no('una frase inglese sta sotto un capoverso'); P.en.push(m[1]); }
    else if(m=l.match(/^ripresa(?: (.*))?$/)){ // comincia con la frase che segue: la posizione nel copione e' il momento dello stacco
      R={dove:P&&F?{dopo:[P.i,F.i]}:{inizio:1},r:0,g:{z:1},da:null,a:null,riga:n}; capitolo().riprese.push(R); for(const q of (m[1]||'').split(/\s*,\s*/).filter(Boolean)){ let w; if(q==='dalla nave') R.rel=1; else if(q==='senza stacco') R.segue=1; else if(w=q.match(/^volo (\w+)$/)) R.volo=w[1]; else if(w=q.match(/^dopo ([\d.]+)$/)) R.d=num(w[1]); else if(w=q.match(/^stile (\w+)$/)) Object.assign(R.g,stili[w[1]]||no(`stile sconosciuto «${w[1]}»`)); else no(`non capisco «${q}» dopo «ripresa»`); } }
    else if(m=l.match(/^camera ((?:(?!\bguarda\b).)+)$/)) ripresa().da=punti(m[1]);
    else if(m=l.match(/^guarda (.+)$/)) ripresa().a=punti(m[1]);
    else if(m=l.match(/^ora (.+)$/)){ const v=coppia(m[1]); ripresa().ora=Array.isArray(v)?v:[v,v]; }
    else if(m=l.match(/^verso (.+) fra (\S+) e (\S+)$/)){ ripresa().verso=punto(m[1]); R.vu=[num(m[2]),num(m[3])]; }
    else if((m=l.match(/^(\w+) (\S+(?: > \S+)*)$/))&&COPPIE[m[1]]){ if(m[1]==='luce_sala') ripresa().luce=coppia(m[2]); else ripresa().g[COPPIE[m[1]]]=coppia(m[2]); }
    else if(m=l.match(/^zero (\w+)$/)) zero[m[1]]=cap.length-1;
    else if(m=l.match(/^([+-][\d.]+) (\w+): camera (.+?) guarda (.+)$/)){ (voli[m[2]]??=[]).push({q:quando(num(m[1])),da:punto(m[3]),a:punto(m[4]),riga:n}); }
    else if(m=l.match(/^([+-][\d.]+) (sole|abbaglio|campane|slancio|gabbiani) (\S+)$/)) luce[m[2]].push({q:quando(num(m[1])),v:num(m[3]),riga:n});
    else if(m=l.match(/^([+-][\d.]+) targa (.+?) quota (\S+) contorno (.+)$/)){ if(!F) no('una targa sta sotto la frase che la nomina'); targhe.push({q:quando(num(m[1])),nome:m[2],h:num(m[3]),P:m[4].split(',').map(s=>s.trim().split(/\s+/).map(num)),riga:n}); }
    else if(m=l.match(/^([+-][\d.]+) via le targhe$/)) fineT=quando(num(m[1]));
    else no(`non capisco «${l}»`); }
  if(!cap.length) no('non c\'è nessun capitolo'); return {cap,voli,luce,targhe,zero,fineT,file}; }
export function componi(S){
  const {cap,voli,luce,targhe,zero,fineT,file}=S, no=(r,m)=>{ throw new Errore(`${file}:${r}: ${m}`); }, prova=[], en={}, RIPRESE={}, REGIA={}, NOTE={}, VICINA={}, inizio=[]; let T0=0;
  for(const c of cap){ if(!c.titolo) no(c.riga,'manca il «titolo italiano | inglese»'); if(!c.par.length||c.par.some(p=>!p.frasi.length)) no(c.riga,`${c.id}: c'è un capoverso senza frasi`); if(!c.riprese.length) no(c.riga,`${c.id}: nessuna ripresa`);
    const D=c.par.map(p=>p.frasi.map(q=>q.length/BATT+.35)), parla=D.flat().reduce((a,b)=>a+b,0), dur=Math.max(c.durata,c.attacco+parla+.5*D.length+1.5), pausa=Math.min(c.pausa,(dur-c.attacco-parla-1.5)/Math.max(1,D.length-1)); let t=c.attacco-PRE;
    const righe=c.par.map((p,i)=>{ const F=p.frasi.map((q,j)=>{ const o=[tondo(t),q,p.c]; t+=D[i][j]; return o; }), r={c:p.c,frasi:F,fine:tondo(t-.2)}; t+=pausa; return r; }); const P={id:c.id,titolo:c.titolo[0],durata:tondo(dur-PRE-CODA),righe}; prova.push(P); en[c.id]=[c.titolo[1],c.par.map(p=>p.en)];
    c.par.forEach((p,i)=>{ if(!p.en.length) no(c.riga,`${c.id}: manca l'inglese del capoverso ${i+1}`); }); inizio.push(T0); T0+=P.durata+PRE+CODA; if(c.nota) NOTE[c.id]=c.nota; VICINA[c.id]=c.vicina; }
  const T=q=>inizio[q.k]+q.o+(q.r<0?0:prova[q.k].righe[q.r].frasi[q.f][0]+PRE), V={}, rel=(q,k)=>tondo(T(q)-inizio[k]);
  for(const [n,L] of Object.entries(voli)){ if(zero[n]==null) no(L[0].riga,`il volo «${n}» non ha «zero ${n}» in nessun capitolo`); V[n]=L.map(q=>[rel(q.q,zero[n]),q.da,q.a]); V[n].forEach((q,i)=>{ if(i&&q[0]<=V[n][i-1][0]) no(L[i].riga,`volo «${n}»: questo punto (${q[0]} s) non viene dopo il precedente (${V[n][i-1][0]} s)`); }); }
  const zl=zero.salita??0, ord=(L,nome)=>L.map((q,i)=>{ const o=[rel(q.q,zl),q.v]; if(i&&o[0]<=rel(L[i-1].q,zl)) no(q.riga,`${nome}: gli istanti devono crescere`); return o; });
  cap.forEach((c,k)=>{ REGIA[c.id]=[]; RIPRESE[c.id]=c.riprese.map((R,i)=>{ const o={}; let r=0,f=0; if(R.volo&&zero[R.volo]!=null){ const d=k-zero[R.volo]; if(d===-1) R.prima=1; else if(d===1) R.dopo=1; else if(d) no(R.riga,`il volo «${R.volo}» può durare dal capitolo prima al capitolo dopo «zero ${R.volo}»`); } if(R.dove.dopo){ [r,f]=R.dove.dopo; if(f+1<c.par[r].frasi.length) f++; else { r++; f=0; } if(r>=c.par.length){ r=c.par.length-1; f=0; if(!R.d) no(R.riga,'dopo l\'ultima frase serve «ripresa dopo SECONDI»'); } } 
      if(R.d!=null) o.d=R.d; else { o.r=r; if(f) o.f=f; } for(const q of ['rel','segue','prima','dopo','volo','verso','vu','luce','ora']) if(R[q]!=null) o[q]=R[q]; if(!o.ora) no(R.riga,'manca «ora»');
      if(R.volo&&!R.da){ const L=V[R.volo]; if(!L) no(R.riga,`il volo «${R.volo}» non esiste`); const qui=voli[R.volo].map((q,j)=>q.q.k===k&&(R.prima||R.dopo)||!(R.prima||R.dopo)?L[j]:null).filter(Boolean); if(qui.length<2) no(R.riga,`il volo «${R.volo}» ha meno di due punti in ${c.id}`); o.da=qui.map(q=>q[1]); o.a=qui.map(q=>q[2]); } else { if(!R.da||!R.a) no(R.riga,'mancano «camera» e «guarda»'); o.da=R.da; o.a=R.a; } REGIA[c.id].push(R.g); return o; }); });
  return { prova, en, regia:{RIPRESE,REGIA,NOTE,VICINA,VOLI:V,SOLE:ord(luce.sole,'sole'),ABBAGLIO:ord(luce.abbaglio,'abbaglio'),CAMPANE:ord(luce.campane,'campane'),SLANCIO:ord(luce.slancio,'slancio'),GABBIANI:ord(luce.gabbiani,'gabbiani'),PIAZZE:targhe.map(q=>[rel(q.q,zl),q.nome,q.P,q.h]),FINE_PIAZZE:fineT?rel(fineT,zl):0,ELENCHI:targhe.reduce((o,q)=>{ const id=cap[q.q.k].id, e=o.find(x=>x.id===id&&x.r===q.q.r&&x.f===q.q.f)||(o.push({id,r:q.q.r,f:q.q.f,t:[]}),o.at(-1)); e.t.push(tondo(T(q.q)-inizio[q.q.k])); return o; },[]) } }; }
if(process.argv[1]===fileURLToPath(import.meta.url)){ const Q=path.join(path.dirname(fileURLToPath(import.meta.url)),'..'), f=path.join(Q,'scene/tour.scena');
  try{ const o=componi(leggi(fs.readFileSync(f,'utf8'),'scene/tour.scena')); if(!process.argv.includes('--controlla')){ const W=(n,d)=>{ const s=JSON.stringify(d), p=path.join(Q,n); if(!fs.existsSync(p)||fs.readFileSync(p,'utf8')!==s) fs.writeFileSync(p,s); }; W('web/data/regia.json',o.regia); W('web/data/tour-prova.json',o.prova); W('generatore/copione_nuovo_en.json',o.en); }
    // il copione scritto resta il testo di riferimento per chi lo rilegge: se le parole non coincidono piu' lo si dice, senza fermarsi
    const M=path.join(Q,'SAVONA_1525_COPIONE.md'); if(fs.existsSync(M)){ const L=s=>s.replace(/\s+/g,' ').trim(), md=fs.readFileSync(M,'utf8').split(/^## /m).slice(1).map(c=>c.split('\n').slice(1).join('\n').split('\n\n').map(L).filter(q=>q&&q[0]!=='*')); o.prova.forEach((c,k)=>c.righe.forEach((r,i)=>{ const t=L(r.frasi.map(q=>q[1]).join(' ')); if(md[k]?.[i]!==t) console.warn(`ATTENZIONE ${c.id}, capoverso ${i+1}: SAVONA_1525_COPIONE.md dice «${(md[k]?.[i]||'niente').slice(0,70)}», la scena «${t.slice(0,70)}»`); })); }
    console.log(`scene: ${o.prova.length} capitoli, ${Object.values(o.regia.RIPRESE).flat().length} riprese`); }catch(e){ if(!(e instanceof Errore)) throw e; console.error('ERRORE '+e.message); process.exit(1); } }
