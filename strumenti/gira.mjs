// Gira il filmato della pagina iniziale, fotogramma per fotogramma, da solo. Uso: node strumenti/gira.mjs --sito . --esce fotogrammi [--parte 0/4] [--q piena] [--prova 20] [--foto]
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { chromium } from 'playwright-core';
const A=Object.fromEntries(process.argv.slice(2).join(' ').split('--').filter(Boolean).map(s=>{ const [k,...v]=s.trim().split(' '); return [k,v.join(' ')||true]; }));
const sito=path.resolve(A.sito||'.'), esce=path.resolve(A.esce||'fotogrammi'), q=A.q||'piena', [parte,parti]=(A.parte||'0/1').split('/').map(Number), prova=+A.prova||0, scalda=+A.scalda||50, blocco=+A.blocco||10; fs.mkdirSync(esce,{recursive:true});
// [capitolo, dal secondo, al secondo]
const RIPRESE=[[0,.5,7.5],[0,42,47],[1,2,7],[2,30,35],[2,45,49.5],[3,12.5,18],[3,28,33.5],[4,24,29],[5,18,23],[6,10,15],[7,19,27]];
const TIPI={html:'text/html',js:'text/javascript',css:'text/css',json:'application/json',png:'image/png',jpg:'image/jpeg',mp3:'audio/mpeg',mp4:'video/mp4',vtt:'text/vtt',svg:'image/svg+xml',webp:'image/webp',wasm:'application/wasm'};
const srv=http.createServer((r,o)=>{ const u=new URL(r.url,'http://x'); if(r.method==='POST'){ const n=path.basename(u.pathname), f=fs.createWriteStream(path.join(esce,n)); r.pipe(f); f.on('finish',()=>o.end('ok')); return; }
  const p=path.join(sito,decodeURIComponent(u.pathname)); if(!p.startsWith(sito)||!fs.existsSync(p)||fs.statSync(p).isDirectory()){ o.statusCode=404; return o.end(); } o.setHeader('content-type',TIPI[p.split('.').pop()]||'application/octet-stream'); o.setHeader('content-length',fs.statSync(p).size); fs.createReadStream(p).pipe(o); }).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r)); const base='http://127.0.0.1:'+srv.address().port, mac=process.platform==='darwin';
const b=await chromium.launch({channel:'chrome',headless:true,args:['--ignore-gpu-blocklist','--enable-gpu-rasterization','--mute-audio','--disable-background-timer-throttling',...(mac?['--use-angle=metal']:['--use-angle=swiftshader','--enable-unsafe-swiftshader'])]});
const pg=await b.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:1}); pg.setDefaultTimeout(0); pg.on('pageerror',e=>console.log('ERRORE',e.message)); pg.on('crash',()=>{ console.log('PAGINA CADUTA'); process.exit(3); });
const t0=Date.now(), sec=()=>((Date.now()-t0)/1000).toFixed(0)+'s'; await pg.goto(`${base}/scena.html?v=0&foto=1&lang=it&q=${q}`);
console.log(sec(),await pg.evaluate(()=>{ const g=document.createElement('canvas').getContext('webgl2'), e=g?.getExtension('WEBGL_debug_renderer_info'); return g?[e&&g.getParameter(e.UNMASKED_RENDERER_WEBGL),g.getParameter(g.MAX_TEXTURE_SIZE)].join(' '):'niente webgl2'; }));
const fine=Date.now()+(+A.attesa||600)*1e3; while(!await pg.evaluate(()=>!!window.savona?.ok)){ if(Date.now()>fine){ console.log(sec(),'non si carica'); process.exit(4); } await new Promise(r=>setTimeout(r,1000)); } console.log(sec(),'scena pronta');
await pg.evaluate(async()=>{ HTMLMediaElement.prototype.play=()=>Promise.resolve(); savona.fermo=true; const c=new OffscreenCanvas(1920,1080), x=c.getContext('2d',{alpha:false}); x.imageSmoothingQuality='high';
  window.scatta=async n=>{ x.drawImage(savona.R.domElement,0,0,1920,1080); const j=await c.convertToBlob({type:'image/jpeg',quality:.94}); await fetch('/'+n,{method:'POST',body:j}); }; window.Fd=(a,b,h)=>[-14.5+a*.671+b*.742,27.3+h,-14.5+a*.742-b*.671]; });
if(A.foto) await pg.evaluate(async()=>{ const f=async(n,ora,a,b)=>{ savona.imposta(ora,true); savona.guarda(a,b); for(let i=0;i<70;i++) savona.quadro(.1); await scatta(n); }; await f('foto_copertina.jpg',16.4,[-150,75,150],[20,18,-120]); await f('foto_cammina.jpg',17,Fd(8,1.2,1.75),Fd(30,0,3.4)); });
await pg.evaluate(()=>savona.tour.avvia());
for(let s=0;s<RIPRESE.length;s++){ if(s%parti!==parte) continue; const [ch,a,z]=RIPRESE[s], n=prova||Math.round((z-a)*30), t=Date.now();
  await pg.evaluate(async([ch,a,N])=>{ savona.tour.salta(ch,a); for(let i=0;i<N;i++){ savona.quadro(5/N); if(i%5===0) await new Promise(r=>setTimeout(r)); } },[ch,a,scalda]); const scaldo=Date.now()-t; if(prova) console.log(sec(),'avviata la ripresa',s);
  for(let i=0;i<n;i+=blocco) await pg.evaluate(async([s,a,i,m])=>{ for(;i<m;i++){ savona.tour.posa(a+i/30); savona.quadro(1/30); await scatta(`f${String(s).padStart(2,'0')}_${String(i).padStart(4,'0')}.jpg`); } },[s,a,i,Math.min(n,i+blocco)]);
  console.log(sec(),`ripresa ${s}: ${n} fotogrammi, ${((Date.now()-t-scaldo)/n).toFixed(0)} ms l'uno, avvio ${(scaldo/1000).toFixed(1)}s`); }
await b.close(); srv.close(); console.log(sec(),'finito');
