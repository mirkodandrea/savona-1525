// node guarda.mjs prova.js [w h] : apre il gioco, carica riprese.js ed esegue lo script in pagina; FOTO(nome) salva ../prove12/nome.jpg
import fs from 'node:fs'; import { apri } from './apri.mjs';
const {b,p}=await apri({w:+process.argv[3]||640,h:+process.argv[4]||360});
p.on('console',m=>console.log(m.text()));
await p.exposeFunction('FOTO',async n=>{ await p.screenshot({path:new URL(`../prove12/${n}.jpg`,import.meta.url).pathname,type:'jpeg',quality:90}); });
for(const f of ['volo.js','tracciato.js','riprese.js','comune.js','cappuccio.js','finale.js','mani.js','nuove.js','brandale.js','tetto.js','vicolo.js','tuffo.js','corda.js','corsa_pose.js','corsa.js']) if(fs.existsSync(new URL(f,import.meta.url))) await p.evaluate(fs.readFileSync(new URL(f,import.meta.url),'utf8'));
await p.exposeFunction('SALVA',(n,t)=>fs.writeFileSync(new URL(n,import.meta.url),t));
await p.waitForFunction(()=>window.CAPPA); await p.evaluate(fs.readFileSync(process.argv[2],'utf8')); await b.close(); process.exit(0);
