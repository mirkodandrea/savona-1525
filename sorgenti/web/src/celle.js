// La citta' a celle di mappa, fatte da generatore/celle.mjs. Ogni cella ha una maglia sola, sempre in scena, con la fascia di base (il livello piu' grossolano): skyline e torri non mancano mai.
// Le fasce lontana, media e fine arrivano per vicinanza e direzione di marcia, si aprono in un lavoratore (operaio.js), vanno alla scheda video a piccole dosi e si lasciano quando ci si allontana.
// Il livello da disegnare e' scelto dall'errore che si vedrebbe a schermo; se la fascia giusta non c'e' ancora si usa la migliore presente.
import * as THREE from 'three'; import { MeshBVH } from 'three-mesh-bvh'; import { vv } from './versione.js'; import { livello } from './qualita.js'; import { GRANA } from './ombre.js'; import { annuncia, chiedi } from './squadra.js';
const INTERNI=/^cattedrale.*\|(foto|scolpito|noce_[abv]|fonte|doratura|cera|stoffa_i|scacchi|aff1|aff2)$/, DUO=new THREE.Vector3(2,33,3), Q=new URLSearchParams(location.search);      // INTERNI: uguale in generatore/celle.mjs
const TETTO={piena:300e6,media:220e6,leggera:140e6}[livello], VOLI=6, DOSE=1.6e6, VICINO=45, ERR=1.3, PAZIENZA=8000, FINE=3;
export const urta=(nome,mt)=>!/^n_|terra[2-7]|^paese/.test(nome)&&!['vela','ferro','stoffa','porta','acquaf'].includes(mt);
// chi salta lontano (visita guidata, giro d'apertura, mappa, partita ripresa) lo dice prima: anticipa(punti); poi pronta(punto) dice se si puo' gia' andare
const punto=q=>Array.isArray(q)?new THREE.Vector3(...q):new THREE.Vector3(q.x,q.y,q.z);
let cuore=null; export const anticipa=P=>cuore?.anticipa(P), pronta=p=>!cuore||cuore.pronta(p)&&attese(p); let attese=()=>true; export const aspetta=f=>attese=f;      // aspetta: che altro serve per mostrare un posto (luce, dipinti)
export async function creaCelle({S,mats,cam,altezza,avanti}){
  const I=await (await fetch(vv('data/celle.json'))).json(), tutto=Q.has('foto')&&!Q.has('flusso'), C=I.celle, F=I.file, solidi=[]; solidi.versione=0;
  I.urta=I.forme.map(f=>urta(f.n,f.m)); annuncia({indice:{forme:I.forme,celle:C,urta:I.urta}});
  const st={volo:0,memoria:0,scaricati:0,lasciati:0,falliti:0,pronti:0};
  const porta=(k,urgente)=>chiedi({url:new URL('data/celle/'+F[k].n,location.href).href,fascia:F[k].f,urgente});
  const forma=(f,q)=>{ const g=new THREE.BufferGeometry(); for(const a of q.at) g.setAttribute(a.sem,new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(a.a,a.p),a.z,0,a.norm)); g.setIndex(new THREE.BufferAttribute(q.idx,1)); return g; };
  // gli urti: posizioni e indici restano in memoria, il resto si lascia dopo l'invio alla scheda video
  function solido(c,q,mat){ const m=new THREE.Mesh(new THREE.BufferGeometry(),mat), g=m.geometry, a=q.at.find(a=>a.sem==='position'), f=I.forme[c.f]; g.setAttribute('position',new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(a.a,a.p),a.z,0,a.norm)); g.setIndex(new THREE.BufferAttribute(q.idx.subarray(0,q.lv[0][1]),1)); g.boundingBox=new THREE.Box3(new THREE.Vector3(...q.box[0]),new THREE.Vector3(...q.box[1])); g.boundingSphere=g.boundingBox.getBoundingSphere(new THREE.Sphere()); g.boundsTree=MeshBVH.deserialize(q.urto,g,{setIndex:false});
    m.name=f.n; m.matrixAutoUpdate=false; m.matrix.fromArray(f.w); m.matrixWorld.copy(m.matrix); m.userData={nome:f.n,urto:g,muro:q.muro,sfera:new THREE.Sphere(new THREE.Vector3(...c.c),c.r+.05)}; return m; }
  const vuota=function(){ this.array=null; }, leggera=g=>{ if(!g.boundingSphere) g.computeBoundingSphere(); for(const k in g.attributes) g.attributes[k].data.onUpload(vuota); g.index.onUpload(vuota); }, peso=q=>q.at.reduce((s,a)=>s+a.a.byteLength,q.idx.byteLength);
  // ---- la base
  { const L=F.map((f,k)=>k).filter(k=>F[k].f===0), tot=L.reduce((s,k)=>s+F[k].b,0); let fatto=0; await Promise.all(L.map(async k=>{ for(let v=0;;v++) try{ for(const q of await porta(k,true)) C[q.i].b=q; break; }catch(e){ if(v>1) throw e; } fatto+=F[k].b; avanti?.(fatto,tot); })); }
  const forme=I.forme.map(f=>{ const m=new THREE.Mesh(new THREE.BufferGeometry(),new THREE.Material()); m.name=f.n; m.material.name=f.m; m.matrixAutoUpdate=false; m.matrix.fromArray(f.w); m.matrixWorld.copy(m.matrix); return m; }), celle=[], maglie=[], interni=[]; C.forEach((c,i)=>{ c.F=[null,null,null,null]; c.n=0; (forme[c.f].userData.celle??=[]).push(i); if(c.i) forme[c.f].geometry=forma(c,c.b); });
  const box=new Map(); F.forEach((f,k)=>{ f.k=k; f.stato=f.f?0:2; f.e=1/0; f.interno=INTERNI.test(I.forme[C[f.c[0]].f].n); for(const i of f.c) (C[i].file??=[])[f.f]=k; });
  const K=()=>altezza()/(2*Math.tan(cam.fov*Math.PI/360));
  // mette in scena una forma: intera se e' piccola, altrimenti una maglia per cella
  function prepara(o,nome,S){ const inn=INTERNI.test(nome); for(const i of o.userData.celle){ const c=C[i], q=c.b; let m=o; if(!c.i){ const g=forma(c,q); m=new THREE.Mesh(g,o.material); m.name=o.name; m.userData={nome}; m.renderOrder=nome.startsWith('terra')?3:nome.startsWith('citta')?0:1; m.castShadow=o.castShadow; m.receiveShadow=o.receiveShadow; m.matrixAutoUpdate=false; m.matrix.copy(o.matrixWorld); m.matrixWorld.copy(o.matrixWorld); S.add(m); c.v=new THREE.Vector3(...c.c); c.m=m; c.d=0; celle.push(c); }
      else S.add(o);
      const g=m.geometry; g.boundingSphere=new THREE.Sphere(new THREE.Vector3(...c.c).applyMatrix4(m.matrixWorld.clone().invert()),c.r/m.matrixWorld.getMaxScaleOnAxis()); c.sf=g.boundingSphere; if(!c.i){ c.F[0]=g; metti(c,c.e.length-1); } if(inn) interni.push(m); maglie.push(m); if(q.urto){ c.prov=solido(c,q,o.material); solidi.push(c.prov); c.solido=c.t[0]===0; } else c.solido=true; leggera(g); c.b=null; } }
  // una fascia pronta diventa disegnabile: un file per volta mentre si carica, a dosi per fotogramma mentre ci si muove (un file intero sono anche 20 MB)
  const arrivi=[]; let ombra=false;
  function monta(f,L,dose=1/0){ let n=0; while(L.length&&n<dose){ const q=L.shift(), c=C[q.i]; if(!c.m) continue; const g=forma(c,q); g.boundingSphere=c.sf; g.setDrawRange(...q.lv[0]); c.F[f.f]=g; n+=peso(q); if(q.urto){ const m=solido(c,q,c.prov.material), j=solidi.indexOf(c.prov); c.fine=m; if(j>=0) solidi[j]=m; else solidi.push(m); c.solido=true; } leggera(g); metti(c,c.n,true); } f.peso=(f.monto||0)+n; f.monto=f.peso; st.memoria+=n; vecchia.x=1e9; if(L.length) return n; f.monto=0; f.stato=2; st.pronti++; solidi.versione++; ombra=true; return n; }
  function lascia(f){ for(const i of f.c){ const c=C[i], g=c.F[f.f]; if(!g) continue; c.F[f.f]=null; if(c.t[0]===f.f&&c.fine){ const j=solidi.indexOf(c.fine); if(j>=0) solidi[j]=c.prov; c.fine=null; c.solido=false; } metti(c,c.n,true); g.dispose(); } f.stato=0; st.memoria-=f.peso; st.pronti--; st.lasciati++; solidi.versione++; }
  function scarica(f){ f.stato=1; st.volo++; f.quando=performance.now(); porta(f.k,f.punti<60).then(L=>{ st.scaricati++; f.stato=3; arrivi.push([f,L]); }).catch(e=>{ st.falliti++; f.stato=4; f.riprova=performance.now()+20000; if(!f.detto){ f.detto=true; console.warn('cella non arrivata, resta il livello leggero:',F[f.k].n,e.message); } }).finally(()=>st.volo--); }
  // ---- che cosa serve: distanza a cui l'errore della fascia piu' grossolana si vedrebbe
  for(const f of F) if(f.f){ f.e=0; for(const i of f.c){ const c=C[i], j=c.t.indexOf(f.f), succ=c.e[c.t.findIndex((t,l)=>l>j&&t<f.f)]??9; f.e=Math.max(f.e,succ); (f.s??=[]).push([c.c[0],c.c[1],c.c[2],c.r,succ,c]); } }
  const dove=(f,p,s)=>{ let m=1e9; for(const c of f.s){ const d=Math.max(0,Math.hypot(p.x-c[0],p.y-c[1],p.z-c[2])-c[3])-Math.min(400,c[4]/s); if(d<m) m=d; } return m; };      // metri che mancano al punto in cui servirebbe; negativo = serve gia'
  const interno=(f,p)=>!f.interno||p.distanceTo(DUO)<125, piano=(f,p)=>{ let d=1e9; if(f.f===FINE||f.s.some(c=>c[5].t[0]===f.f)) for(const c of f.s) d=Math.min(d,Math.hypot(p.x-c[0],p.y-c[1],p.z-c[2])-c[3]); return d-VICINO; };
  let fuochi=[]; const fissi=()=>io.casa?[...fuochi,io.casa]:fuochi; let vel=new THREE.Vector3(), prima=null, tp=0, futuro=new THREE.Vector3(), quandoP=0, stringi=0;
  function decidi(t){ const p=cam.position, s=ERR*(st.kk||1)/K(); if(prima&&t>tp){ const dt=(t-tp)/1000; if(prima.distanceTo(p)>60*dt+15) vel.set(0,0,0); else vel.lerp(futuro.copy(p).sub(prima).divideScalar(dt),.5); } prima=(prima||new THREE.Vector3()).copy(p); tp=t; futuro.copy(p).addScaledVector(vel,2.5);
    const vuole=[]; for(const f of F){ if(!f.f) continue; let m=1e9; if(interno(f,p)) m=Math.min(dove(f,p,s),piano(f,p),dove(f,futuro,s)+4,piano(f,futuro)+4); for(const q of fissi()) if(interno(f,q)) m=Math.min(m,dove(f,q,s)+6,piano(f,q)+6); f.m=tutto?-1:m;
      // prima il suolo sotto i piedi e i muri accanto, poi il resto per vicinanza
      if(m<18||tutto){ let d=1e9; for(const c of f.s){ const e=Math.hypot(p.x-c[0],p.y-c[1],p.z-c[2])-c[3]; if(e<d) d=e; for(const q of fissi()) d=Math.min(d,Math.hypot(q.x-c[0],q.y-c[1],q.z-c[2])-c[3]+8); } f.punti=Math.max(0,d)*(f.f===FINE?1:.4)+(f.interno?25:0); if(f.stato===0||f.stato===4&&t>f.riprova) vuole.push(f); } else if(f.stato===2&&m>60+(st.memoria>TETTO*.8?0:90)) lascia(f); }
    // qualcuno sta aspettando: si scarica solo cio' che lo tiene fermo
    if(io.strette&&!tutto){ const si=vuole.filter(f=>io.strette.some(q=>blocca(f,q,ERR/K()))); vuole.length=0; vuole.push(...si); }
    vuole.sort((a,b)=>a.punti-b.punti); if(st.memoria>TETTO&&!tutto){ const L=F.filter(f=>f.f&&f.stato===2).sort((a,b)=>b.m-a.m); for(const f of L){ if(st.memoria<=TETTO||f.m<18) break; lascia(f); } }
    for(const f of vuole){ if(st.volo>=VOLI) break; if(!tutto&&st.memoria+f.b*3.8>TETTO*1.1&&f.punti-(f.interno?25:0)>30) break; scarica(f); } st.mancano=vuole.length; }
  // ---- livelli
  const metti=(c,n,forza)=>{ if(c.n===n&&!forza) return; c.n=n; let j=n; if(!c.F[c.t[j]]){ while(j>0&&!c.F[c.t[j]]) j--; if(!c.F[c.t[j]]){ j=n; while(!c.F[c.t[j]]) j++; } } const g=c.F[c.t[j]]; if(c.t[j]===0) g.setDrawRange(...c.lb[j-c.t.indexOf(0)]); if(c.m.geometry!==g) c.m.geometry=g; };
  C.forEach(c=>{ c.lb=c.b.lv; });
  function scegli(soglia,Kk){ for(const c of celle){ const lim=Math.min(9,c.d*soglia/Kk); let n=0; while(n+1<c.e.length&&c.e[n+1]<=lim*(n+1>c.n?.88:1)) n++; metti(c,n); } }
  let vecchia=new THREE.Vector3(1e9,0,0), vs=-1, dentroV=null, ultimo=0, primoT=new Map(), era=new Int8Array(0), tOmbra=0;
  // solo le forme che si urtano: gli stampi delle navi stanno nell'origine, cioe' addosso alla cattedrale, e non diventano mai solidi
  const vicine=(p,r,soloMuri)=>{ for(const c of C) if(!c.solido&&I.urta[c.f]&&!(soloMuri&&F[c.file[c.t[0]]].interno)&&F[c.file[c.t[0]]].stato!==4&&(c.v||(c.v=new THREE.Vector3(...c.c))).distanceTo(p)-c.r<r&&(!INTERNI.test(I.forme[c.f].n)||p.distanceTo(DUO)<120)) return false; return true; };
  // i file senza i quali non si puo' stare in p
  const bordo=(f,p)=>{ let d=1e9; for(const c of f.s) d=Math.min(d,Math.hypot(p.x-c[0],p.y-c[1],p.z-c[2])-c[3]); return d; };
  const blocca=(f,p,s)=>f.f&&f.stato!==2&&f.stato!==4&&(!f.interno||p.distanceTo(DUO)<(io.svelto?30:40))&&(piano(f,p)<(io.svelto&&f.f===FINE?-37:-25)||dove(f,p,s)<-(f.f===FINE?25:170)&&bordo(f,p)<(f.f===FINE?35:80));
  const io=cuore={ casa:null, rozzo:7, strette:null, svelto:false, nomi:Object.fromEntries(I.forme.map(f=>[f.n,f.m])), tutteCelle:C, forme, leggera, prepara, celle, maglie, stato:st, file:F, solidi, tutto, get K(){return K()},
    anticipa(P){ fuochi=P.map(punto); ultimo=0; },
    // si puo' stare qui? forma intera a portata di mano e fascia media nei dintorni; dopo venti secondi si va comunque, col livello leggero
    pronta(p){ p=punto(p); const s=ERR/K(); let ok=true; for(const f of F) if(blocca(f,p,s)){ ok=false; break; } const k=`${Math.round(p.x/4)},${Math.round(p.y/4)},${Math.round(p.z/4)}`; if(ok){ primoT.clear(); return true; } const t=performance.now(); if(!primoT.has(k)) primoT.set(k,t); return t-primoT.get(k)>PAZIENZA*2.5; },
    async attendi(...P){ if(!P.every(p=>io.pronta(p))) io.anticipa(P); const era=io.strette; io.strette=[...(era||[]),...P]; try{ for(const p of P) while(!io.pronta(p)){ io.passo(); await new Promise(r=>setTimeout(r,30)); } }finally{ io.strette=era; } },
    async tutte(){ while(F.some(f=>f.f&&f.stato!==2)){ io.passo(true); if(F.some(f=>f.stato===4&&f.detto)) throw new Error('celle mancanti'); await new Promise(r=>setTimeout(r,8)); } },
    // il suolo e i muri a tre metri sono quelli veri? altrimenti chi cammina aspetta. Affreschi, sculture e arredi della cattedrale no: finche' non arrivano ci si urta con la forma leggera, e fermare il gioco per loro si sentiva come un blocco
    solido(p){ if(vicine(p,3,true)){ quandoP=0; return true; } const t=performance.now(); quandoP||=t; return t-quandoP>PAZIENZA; },
    passo(subito,poco){ let dose=0; while(arrivi.length&&(dose<DOSE||subito)){ const [f,L]=arrivi[0]; dose+=monta(f,L,poco&&!subito?DOSE-dose:1/0); if(f.stato===2) arrivi.shift(); } const t=performance.now(); if(t-ultimo>150||subito){ ultimo=t; decidi(t); } },
    // ogni cella nella forma piu' fine che c'e' (veduta.js, dopo tutte())
    intere(){ for(const c of C) metti(c,0); vecchia.x=1e9; },
    // chiede di rifare le ombre quando intorno e' arrivato tutto, non a ogni file
    ombreNuove(){ if(!ombra) return false; const t=performance.now(); if(st.volo&&t-tOmbra<2500) return false; ombra=false; tOmbra=t; return true; },
    aggiorna(cam,H,dentro,k=1){ st.kk=k; io.passo(false,true); const Kk=H/(2*Math.tan(cam.fov*Math.PI/360)), p=cam.position, s=Kk*k; if(dentroV!==dentro){ dentroV=dentro; for(const o of interni) o.visible=dentro; }
      if(vs===s&&vecchia.distanceToSquared(p)<.25) return; vs=s; vecchia.copy(p); for(const c of celle) c.d=Math.max(.01,c.v.distanceTo(p)-c.r); scegli(1.3*k,Kk); st.K=Kk; },
    // le ombre si disegnano con le forme fini anche lontano da chi guarda; bit: solo quel gruppo (ombre.js)
    perOmbre(f,bit=0){ const era=[], s=1.3*(st.kk||1)/(st.K||1000); for(const c of celle){ if(!c.m.castShadow||bit&&!(c.m.layers.mask&bit)) continue; const lim=Math.min(GRANA,c.d*s); let n=0; while(n+1<c.e.length&&c.e[n+1]<=lim*(n+1>c.n?.88:1)) n++; if(n!==c.n){ era.push(c,c.n); metti(c,n); } } try{ f(); } finally { for(let i=0;i<era.length;i+=2) metti(era[i],era[i+1]); } },
    // il riflesso nel mare e' piccolo e mosso: basta la versione grossolana
    grezzo(f){ if(era.length!==celle.length) era=new Int8Array(celle.length); celle.forEach((c,i)=>{ era[i]=c.n; const lim=c.d*io.rozzo/(st.K||1000), gr=c.gr??0; let n=c.n; while(n+1<c.e.length&&c.e[n+1]<=lim*(n+1>gr?.8:1.15)) n++; c.gr=n; metti(c,n); }); try{ f(); } finally { celle.forEach((c,i)=>metti(c,era[i])); } } };
  // gli appigli si cercano solo dove i muri sono gia' quelli veri
  solidi.intero=(x,y,z,r)=>vicine(_p.set(x,y,z),r); return io; }
const _p=new THREE.Vector3();
