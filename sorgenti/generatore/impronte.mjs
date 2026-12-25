// L'impronta del contenuto di ogni file che il visore puo' chiedere, scritta nella pagina: l'indirizzo cambia solo se cambia il file, cosi' il browser riscarica solo cio' che e' nuovo e non mescola versioni.
// GitHub Pages non comprime i binari: per quelli che ci guadagnano almeno l'8% si prepara una copia compressa senza perdita in data/z, col nome della sua impronta. uso: node impronte.mjs web cartella_cache scena.html
import fs from 'fs'; import path from 'path'; import zlib from 'zlib'; import { createHash } from 'crypto';
const [,,W,TMP,PAGINA]=process.argv, MEM=path.join(TMP,'impronte.json'), Z=path.join(W,'data/z'), sha=b=>createHash('sha1').update(b).digest('hex').slice(0,12); fs.mkdirSync(TMP,{recursive:true}); fs.mkdirSync(Z,{recursive:true});
let mem={}; try{ mem=JSON.parse(fs.readFileSync(MEM)); }catch{} const nuova={}, E={}, vivi=new Set(); let cr=0, co=0;
const giro=d=>fs.readdirSync(path.join(W,d),{withFileTypes:true}).flatMap(e=>e.name.startsWith('.')?[]:e.isDirectory()?(['data/z','data/celle'].includes(d+'/'+e.name)?[]:giro(d+'/'+e.name)):[d+'/'+e.name]);
const file=['app.js','operaio.js',...['data','tex','tour','suoni'].filter(d=>fs.existsSync(path.join(W,d))).flatMap(giro)].sort();
for(const f of file){ if(/^tex\/.*_(diff|arm)\.jpg$/.test(f)&&f!=='tex/vet_diff.jpg'&&fs.existsSync(path.join(W,f.replace(/jpg$/,'webp')))) continue;      // l'originale da cui nasce il WebP non viene mai chiesto
  const p=path.join(W,f), s=fs.statSync(p), k=s.size+'-'+s.mtimeMs; let r=mem[f]; if(r?.k!==k||r.i[0]==='+'&&!fs.existsSync(path.join(Z,r.i.slice(1)+'.bin'))){ const b=fs.readFileSync(p); r={k,i:sha(b)}; if(s.size>50000&&/^(data\/.*\.(bin|glb)|tex\/.*\.hdr)$/.test(f)){ const z=zlib.deflateRawSync(b,{level:9}); if(z.length<b.length*.92){ r.i='+'+sha(z); r.z=z.length; r.b=b.length; fs.writeFileSync(path.join(Z,sha(z)+'.bin'),z); } } }
  nuova[f]=r; E[f]=r.i; if(r.z){ vivi.add(r.i.slice(1)+'.bin'); cr+=r.b; co+=r.z; } }
for(const f of fs.readdirSync(Z)) if(!vivi.has(f)) fs.unlinkSync(path.join(Z,f));
fs.writeFileSync(MEM,JSON.stringify(nuova)); let h=fs.readFileSync(PAGINA,'utf8'); const metti=(re,v)=>{ if(!re.test(h)) throw new Error('manca nella pagina '+re); h=h.replace(re,()=>v); };
metti(/<script type="application\/json" id="impronte">[^<]*<\/script>/,`<script type="application/json" id="impronte">${JSON.stringify(E)}</script>`); metti(/src="app\.js(\?v=[a-z0-9]*)?"/,`src="app.js?v=${E['app.js']}"`); fs.writeFileSync(PAGINA,h);
console.log('impronte',Object.keys(E).length,`copie compresse ${vivi.size}: ${(cr/1e6).toFixed(1)} -> ${(co/1e6).toFixed(1)} MB`);
