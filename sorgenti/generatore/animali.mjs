// Cani e galline del gioco: maglie, ossa e movimenti in web/data/animali.{json,bin}, immagini in web/tex/animali/.
// Uso, dalla radice: NM=... node generatore/animali.mjs <galline.json> <cartella immagini galline> [<maglie.json dei meticci> <GLB del modello base> <cartella dei mantelli>]
// I cani partono dal Labrador di FeralMotion (libero nell'uso, vietato ridistribuirne i file): gli originali restano fuori dal progetto; qui entrano solo le maglie ridotte e rimodellate
// (generatore/meticci/) e le rotazioni delle ossa, in un formato proprio. galline.json lo scrive generatore/galline.py.
import fs from 'node:fs'; import path from 'node:path'; import { execFileSync } from 'node:child_process'; import { pathToFileURL } from 'node:url';
const T=await import(pathToFileURL(path.join(process.env.NM,'three/build/three.module.js')).href), [,,fGalline,dirGalline,fMaglie,glbCane,dirManti]=process.argv, FPS=30;
const out=[]; let pos=0; const scrivi=a=>{ const b=Buffer.from(a.buffer,a.byteOffset,a.byteLength), da=pos; out.push(b); pos+=b.length; const resto=(4-pos%4)%4; if(resto){ out.push(Buffer.alloc(resto)); pos+=resto; } return da; };
function leggi(f){ const d=fs.readFileSync(f), n=d.readUInt32LE(12), J=JSON.parse(d.subarray(20,20+n)), bin=d.subarray(28+n);
  const acc=i=>{ const a=J.accessors[i], v=J.bufferViews[a.bufferView], K={5121:Uint8Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array,5120:Int8Array,5122:Int16Array}[a.componentType], nc={SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT4:16}[a.type], r=new K(a.count*nc), passo=v.byteStride||nc*K.BYTES_PER_ELEMENT, da=(v.byteOffset||0)+(a.byteOffset||0);
    for(let k=0;k<a.count;k++) r.set(new K(new Uint8Array(bin.subarray(da+k*passo,da+k*passo+nc*K.BYTES_PER_ELEMENT)).buffer),k*nc); return r; };
  return {J,acc}; }
const maglia=(g,piu={})=>{ const nv=g.p.length/3, zero=a=>a??new Array(nv*3).fill(0), meta=a=>new Int8Array(zero(a).map(x=>Math.round(Math.max(-2,Math.min(2,x))*63.5)));
  return {nv,ni:g.i.length,p:scrivi(new Float32Array(g.p)),n:scrivi(new Int8Array(g.n.map(x=>Math.round(x*127)))),u:scrivi(new Float32Array(g.u)),j:scrivi(new Uint8Array(g.j)),w:scrivi(new Uint8Array(g.w)),c:scrivi(new Uint8Array(g.c)),m1:scrivi(new Float32Array(zero(g.m1))),m2:scrivi(new Float32Array(zero(g.m2))),n1:scrivi(meta(g.n1)),n2:scrivi(meta(g.n2)),i:scrivi(new Uint16Array(g.i))}; };
const INFO={fps:FPS,specie:{}}, pose=[]; let righe=0, maxOssa=0;
// galline e galli: le pose sono gia' matrici
for(const [nome,s] of Object.entries(JSON.parse(fs.readFileSync(fGalline)))){
  const clips={}; for(const [n,c] of Object.entries(s.clips)){ clips[n]={riga:righe,n:c.n,durata:c.durata,velocita:c.velocita}; righe+=c.n+1; pose.push({dati:new Float32Array(c.pose),ossa:s.ossa}); }
  maxOssa=Math.max(maxOssa,s.ossa); INFO.specie[nome]={ossa:s.ossa,mantelli:s.mantelli,lod:s.lod.map(g=>maglia(g)),clips};
}
// cani: rotazioni delle ossa; le pose delle tre forme si compongono nel gioco
if(fMaglie){
  const M=JSON.parse(fs.readFileSync(fMaglie)), {J,acc}=leggi(glbCane), osso=M.ossa.map(n=>J.nodes.findIndex(q=>q.name===n)), NB=M.ossa.length;
  // [nome nel gioco, clip del modello, velocita' alla misura originale, si ripete, fotogrammi al secondo]
  const CLIP=[['fermo','Idle',0,1,15],['passo','Walk',.98,1,30],['trotto','Trot',3.43,1,30],['galoppo','Gallop',4.14,1,30],['annusa','Sniff',1.01,1,30],['siede','Sit',0,0,15],['seduto','Sit_Idle',0,1,15],['corica','Lie_Down',0,0,15],['sdraiato','Lie_Idle',0,1,10],['scrolla','Shake',0,0,30],['scodinzola',null,0,1,30]];
  const clips={}, rest=osso.map(i=>new T.Vector3().fromArray(J.nodes[i].translation||[0,0,0])), qa=new T.Quaternion(), qb=new T.Quaternion();
  for(const [nome,da,vel,cicla,fps] of CLIP){ const a=J.animations.find(q=>q.name===(da||'Idle'));
    // la bocca resta chiusa: mandibola, lingua e labbra non si muovono
    const can=a.channels.map(h=>{ const s=a.samplers[h.sampler]; return {k:osso.indexOf(h.target.node),p:h.target.path,t:acc(s.input),v:acc(s.output)}; }).filter(h=>h.k>=0&&h.p!=='scale'&&!(h.p==='rotation'&&/^(jaw|tongue|lip)/.test(M.ossa[h.k])));
    const durata=da?Math.max(...can.map(h=>h.t.at(-1))):1.5, n=Math.round(durata*fps), Q=new Int16Array((n+1)*NB*4), D=new Int16Array((n+1)*NB*3);
    for(let f=0;f<=n;f++){ const t=da?f/n*durata:0;
      for(let k=0;k<NB;k++){ const q=J.nodes[osso[k]].rotation||[0,0,0,1]; q.forEach((v,c)=>Q[(f*NB+k)*4+c]=Math.round(v*32767)); }
      for(const h of can){ let i=0; while(i<h.t.length-1&&h.t[i+1]<=t+1e-5) i++; const j=Math.min(i+1,h.t.length-1), u=j>i?Math.max(0,Math.min(1,(t-h.t[i])/(h.t[j]-h.t[i]))):0, o=f*NB+h.k;
        if(h.p==='rotation'){ qa.fromArray(h.v,i*4).slerp(qb.fromArray(h.v,j*4),u).toArray().forEach((v,c)=>Q[o*4+c]=Math.round(v*32767)); }
        else for(let c=0;c<3;c++) D[o*3+c]=Math.round(Math.max(-4,Math.min(4,h.v[i*3+c]*(1-u)+h.v[j*3+c]*u-rest[h.k].getComponent(c)))*8000); } }
    clips[nome]={n,fps,durata:da?n/fps:durata,velocita:vel,cicla,q:scrivi(Q),d:scrivi(D)}; }
  const code=M.ossa.map((n,i)=>/^tail0[1-5]/.test(n)?i:-1).filter(i=>i>=0);
  INFO.specie.cane={ossa:NB,padri:M.padri,coda:code,forme:M.forme,mantelli:['fulvo','focato','macchie','grigio'],lod:M.lod.map(g=>maglia(g)),clips}; maxOssa=Math.max(maxOssa,NB);
}
const tp=new Float32Array(maxOssa*12*righe); let r=0; for(const q of pose){ const n=q.dati.length/(q.ossa*12); for(let f=0;f<n;f++) tp.set(q.dati.subarray(f*q.ossa*12,(f+1)*q.ossa*12),(r+f)*maxOssa*12); r+=n; }
Object.assign(INFO,{larga:maxOssa*3,righe,pose:scrivi(tp)});
// immagini: i colori in una pila, normali e ruvidezza per gruppo
const tex='web/tex/animali'; fs.mkdirSync(tex,{recursive:true});
const webp=(f,a,q,lato)=>execFileSync('cwebp',['-quiet','-sharp_yuv','-q',String(q),'-resize',String(lato),String(lato),f,'-o',path.join(tex,a)]);
INFO.colori=[]; INFO.strato={polli:0}; INFO.gruppi=['polli'];
for(const n of INFO.specie.gallina.mantelli){ webp(path.join(dirGalline,n+'-colore.png'),n+'-colore.webp',86,512); INFO.colori.push(n); }
webp(path.join(dirGalline,'polli-normale.png'),'polli-normale.webp',90,512); webp(path.join(dirGalline,'polli-arm.png'),'polli-arm.webp',86,512);
if(fMaglie){ INFO.strato.cane=INFO.colori.length; for(const n of INFO.specie.cane.mantelli){ webp(path.join(dirManti,n+'-colore.png'),n+'-colore.webp',86,512); INFO.colori.push(n); }
  INFO.gruppi.push('cane'); webp(path.join(dirManti,'cane-normale.png'),'cane-normale.webp',90,1024); webp(path.join(dirManti,'cane-arm.png'),'cane-arm.webp',86,512); }
fs.writeFileSync('web/data/animali.bin',Buffer.concat(out)); fs.writeFileSync('web/data/animali.json',JSON.stringify(INFO));
console.log('righe',righe,'bin KB',pos>>10,'immagini KB',fs.readdirSync(tex).reduce((s,f)=>s+fs.statSync(path.join(tex,f)).size,0)>>10);
