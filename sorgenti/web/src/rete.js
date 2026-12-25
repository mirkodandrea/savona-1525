// Rete incerta: un file interrotto riprende da dove era arrivato, fino a cinque tentativi; se per venti secondi non arriva niente si richiede. Usato dalla pagina e dal lavoratore.
const dorme=ms=>new Promise(r=>setTimeout(r,ms));
export async function prendi(u,{avanti,tentativi=5,urgente=true,con=fetch}={}){ let pezzi=[], n=0;
  for(let k=0;;k++){ const n0=n, ferma=new AbortController(); let guardia=setTimeout(()=>ferma.abort(),20000);
    try{ const r=await con(u,{signal:ferma.signal,priority:urgente?'high':'low',...(n?{headers:{Range:`bytes=${n}-`}}:{})}); if(r.status===404||r.status===410) throw Object.assign(new Error(r.status+' '+u),{mai:true}); if(!r.ok) throw new Error(r.status+' '+u); if(r.status!==206){ pezzi=[]; n=0; }
      const L=r.body.getReader(); for(;;){ const {done,value}=await L.read(); if(done) break; clearTimeout(guardia); guardia=setTimeout(()=>ferma.abort(),20000); pezzi.push(value); n+=value.length; avanti?.(n); } clearTimeout(guardia); const B=new Uint8Array(n); let o=0; for(const p of pezzi){ B.set(p,o); o+=p.length; } return B; }
    catch(e){ clearTimeout(guardia); if(e.mai) throw e; if(n>n0) k=-1; if(k>=tentativi-1) throw e; await dorme(400*2**Math.max(k,0)); } } }
let nativo; export async function gonfia(B){ if(nativo===undefined) try{ new DecompressionStream('deflate-raw'); nativo=true; }catch{ nativo=false; }
  if(nativo) return new Uint8Array(await new Response(new Blob([B]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer()); return (await import('three/examples/jsm/libs/fflate.module.js')).inflateSync(B); }
