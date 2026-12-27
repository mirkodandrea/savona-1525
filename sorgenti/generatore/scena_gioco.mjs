// Le consegne del gioco: da scene/consegne.scena a web/data/missioni.json. Guida in scene/LEGGIMI.md. Uso: node generatore/scena_gioco.mjs [--controlla]
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
export function leggiConsegne(testo,file,ruoli){ const Q=[]; let q=null, chi=null, n=0; const no=m=>{ throw new Error(`${file}:${n}: ${m}`); }, bat=s=>{ const m=s.match(/^«(.*)»\s*\|\s*“(.*)”$/); return m?[m[1],m[2]]:no(`una battuta si scrive «italiano» | “inglese”: ${s}`); };
  const chiudi=()=>{ if(!q) return; for(const k of ['cosa','bottega','da','a']) if(!q[k]) no(`alla consegna «${q.id}» manca «${k}»`); if(!q.da.l.length) no(`«${q.id}»: chi affida non dice niente`); for(const k of ['ok','tardi']) if(!q.a[k]) no(`«${q.id}»: a chi riceve manca «${k==='ok'?'in tempo':k}»`); };
  for(const r of testo.split('\n')){ n++; const l=r.replace(/(^|\s)#.*$/,'').trim(); let m; if(!l) continue;
    if(m=l.match(/^consegna (\w+)$/)){ chiudi(); if(Q.some(x=>x.id===m[1])) no(`la consegna «${m[1]}» c'è già`); Q.push(q={id:m[1]}); chi=null; } else if(!q) no('prima serve una «consegna»');
    else if(m=l.match(/^(cosa|bottega) (.+?) \| (.+)$/)) q[m[1]]=[m[2],m[3]];
    else if(m=l.match(/^sporta (vuota|piena|\d+%)$/)) q.sporta=m[1]==='vuota'?0:m[1]==='piena'?1:Math.min(1,parseInt(m[1])/100);
    else if(m=l.match(/^(da|a) (\w+): (.+?), (.+?) \| (.+?), (.+)$/)){ if(ruoli&&!ruoli.has(m[2])) no(`«${m[2]}» non è un tipo di persona del gioco`); chi=q[m[1]]={n:[m[3],m[5]],m:[m[4],m[6]],c:m[2],l:[]}; }
    else if(m=l.match(/^(in tempo|tardi) (.+)$/)){ if(!chi||chi!==q.a) no(`«${m[1]}» lo dice chi riceve, sotto «a …»`); chi[m[1]==='tardi'?'tardi':'ok']=bat(m[2]); }
    else if(m=l.match(/^chiama (.+)$/)){ if(!chi||chi!==q.da) no('«chiama» lo dice chi affida, sotto «da …»'); (chi.chiama??=[]).push(bat(m[1])); }
    else if(l[0]==='«'){ if(!chi) no('una battuta sta sotto «da …» o «a …»'); chi.l.push(bat(l)); } else no(`non capisco «${l}»`); }
  chiudi(); return Q; }
if(process.argv[1]===fileURLToPath(import.meta.url)){ const P=path.join(path.dirname(fileURLToPath(import.meta.url)),'..'), ruoli=new Set([...fs.readFileSync(path.join(P,'web/src/gente.js'),'utf8').match(/const TIPI=\[(.*?)\];/s)[1].matchAll(/\['(\w+)'/g)].map(m=>m[1]));
  try{ const Q=leggiConsegne(fs.readFileSync(path.join(P,'scene/consegne.scena'),'utf8'),'scene/consegne.scena',ruoli), dove=JSON.parse(fs.readFileSync(path.join(P,'web/data/consegne.json'))); for(const q of Q) if(Object.keys(dove).length&&!dove[q.id]) throw new Error(`scene/consegne.scena: «${q.id}» non ha un posto in città: va aggiunta in generatore/consegne.py`);
    if(!process.argv.includes('--controlla')) fs.writeFileSync(path.join(P,'web/data/missioni.json'),JSON.stringify(Q)); console.log(`consegne: ${Q.length}`); }catch(e){ console.error('ERRORE '+e.message); process.exit(1); } }
