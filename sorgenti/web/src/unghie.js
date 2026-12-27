// Le unghie di chi gioca: cinque lamine bombate posate sulle dita, col bordo libero che sporge e si vede di taglio. Centro, assi e curvatura vengono dal polpastrello del modello (.lavoro/mani/lamine.py); il colore dall'unghia dipinta in tex/gente/mani_eroe.webp
const L=[ // dito, centro, verso della punta, traverso, fuori, curvatura [quota,pendenza,traverso2,lungo2,storta], larghezza, lunghezza
  ['thumb',[0.46108,1.04814,0.33203],[-0.01295,-0.44573,0.89507],[0.92521,0.33415,0.17978],[-0.37923,0.83046,0.40807],[0.0006,0.0,-0.001,-0.00022,0.0],0.0122,0.0125],
  ['index',[0.53321,0.99964,0.36953],[-0.02263,-0.74605,0.66551],[0.65838,-0.51207,-0.55165],[0.75234,0.42568,0.50277],[0.00041,0.0,-0.00134,-0.0002,0.0],0.0112,0.0112],
  ['middle',[0.56179,0.96803,0.34967],[0.10935,-0.76177,0.63856],[0.49615,-0.51483,-0.69913],[0.86132,0.39327,0.32166],[0.00042,0.0,-0.001,-0.0002,0.0],0.0114,0.0112],
  ['ring',[0.57632,0.95868,0.31624],[0.1826,-0.80409,0.56577],[0.44328,-0.44631,-0.77737],[0.87759,0.39275,0.27494],[0.00046,0.0,-0.001,-0.0002,0.0],0.0108,0.011],
  ['pinky',[0.57023,0.964,0.27557],[0.10901,-0.87376,0.47399],[0.27967,-0.43061,-0.85811],[0.95389,0.2261,0.19743],[0.00041,0.0,-0.001,-0.0002,0.0],0.0085,0.0088]];
export const NU=11, NV=11;
// uno per vertice: posizione a riposo, normale, u e v sulla lamina (0-1), osso
export function lamine(){ const P=[], I=[]; for(const e of [1,-1]) for(const [dito,C,T,S,N,k,w,l] of L){ const b=P.length, q=[]; for(let j=0;j<NV;j++) for(let i=0;i<NU;i++){ const u=i/(NU-1)*2-1, orlo=j===NV-1, v=orlo?1.0:j/(NV-2)*2-1;
      // pianta: radice tonda, fianchi quasi dritti, punta ad arco
      const lar=v<-.35?Math.sqrt(1-Math.pow((-v-.35)/.65,2)*.62):1-.05*Math.max(0,v), arco=v>0?1-.16*u*u*v:1; const x=u*lar, y=v*arco; let h=k[0]+k[1]*y+k[2]*x*x+k[3]*y*y+k[4]*x;
      // i fianchi e la radice entrano nella pelle, la punta si stacca di mezzo millimetro
      h-=.00055*Math.pow(Math.abs(u),6)*(v>.75?.4:1)+.0006*Math.max(0,(-v-.72)/.28)**2; h+=.00030*Math.max(0,(v-.5)/.5)**2; if(orlo) h-=.00050;
      q.push([0,1,2].map(a=>C[a]+S[a]*x*w/2+T[a]*y*l/2+N[a]*h)); }
    const n=q.map(()=>[0,0,0]), F=[]; for(let j=0;j<NV-1;j++) for(let i=0;i<NU-1;i++){ const a=j*NU+i; F.push([a,a+1,a+NU+1],[a,a+NU+1,a+NU]); }
    for(const f of F){ const [a,c,d]=f.map(i=>q[i]), g=c.map((x,i)=>x-a[i]), h=d.map((x,i)=>x-a[i]), m=[g[1]*h[2]-g[2]*h[1],g[2]*h[0]-g[0]*h[2],g[0]*h[1]-g[1]*h[0]], s=m[0]*N[0]+m[1]*N[1]+m[2]*N[2]<0?-1:1; if(s<0) f.reverse(); for(const i of f) for(let z=0;z<3;z++) n[i][z]+=m[z]*s; }
    q.forEach((p,i)=>{ const m=Math.hypot(...n[i])||1, j=Math.floor(i/NU); P.push({p:[p[0]*e,p[1],p[2]],n:[n[i][0]/m*e,n[i][1]/m,n[i][2]/m],u:(i%NU)/(NU-1),v:Math.min(1,j/(NV-2)),osso:dito+'_03_'+(e>0?'l':'r')}); });
    for(const f of F){ const g=e>0?f:[...f].reverse(); I.push(...g.map(i=>i+b)); } }
  return {P,I}; }
// Le dita da vicino: ogni triangolo della mano diventa quattro, e i punti nuovi si spostano verso la curva che le normali descrivono (tassellazione di Phong). Il bordo col braccio non si muove, cosi' non si aprono fessure
export function arrotonda(g,mano){ const A=g.attributes, P=A.aP.array, N=A.aN.array, J=A.aJ.array, W=A.aW.array, n=A.aP.count, ix=g.index.array, peso=i=>{ let s=0; for(let e=0;e<4;e++) if(mano.has(J[i*4+e])) s+=W[i*4+e]; return s; }, su=[], resto=[];
  for(let t=0;t<ix.length;t+=3){ const f=[ix[t],ix[t+1],ix[t+2]]; (f.every(i=>N[i*4+3]===0&&peso(i)>127)?su:resto).push(...f); }
  const chi=i=>P[i*4]+','+P[i*4+1]+','+P[i*4+2], lato=(a,b)=>{ const x=chi(a), y=chi(b); return x<y?x+'|'+y:y+'|'+x; }, conta=new Map(); for(let t=0;t<su.length;t+=3) for(let e=0;e<3;e++){ const k=lato(su[t+e],su[t+(e+1)%3]); conta.set(k,(conta.get(k)||0)+1); }
  // sotto la lamina il polpastrello resta com'e': e' su quel piano che l'unghia e' misurata
  const sede=(p,q)=>L.some(([,C,T,S,N,,w,l])=>{ const d=[Math.abs(p[0])/16000-C[0],p[1]/16000-C[1],p[2]/16000-C[2]], u=v=>d[0]*v[0]+d[1]*v[1]+d[2]*v[2], sg=p[0]<0?-1:1; return Math.abs(u(S))<w*.55&&Math.abs(u(T))<l*.62&&Math.abs(u(N))<.004&&q[0]*sg*N[0]+q[1]*N[1]+q[2]*N[2]>.2; });
  const nuovi=new Map(), M=[]; const mezzo=(a,b)=>{ const k=a<b?a*65536+b:b*65536+a; let m=nuovi.get(k); if(m!==undefined) return m; m=n+M.length; nuovi.set(k,m); const p=[0,1,2].map(e=>(P[a*4+e]+P[b*4+e])/2), na=[0,1,2].map(e=>N[a*4+e]/127), nb=[0,1,2].map(e=>N[b*4+e]/127);
      if(conta.get(lato(a,b))>1&&na[0]*nb[0]+na[1]*nb[1]+na[2]*nb[2]>.1&&!sede(p,na.map((v,e)=>v+nb[e]))){ let da=0,db=0; for(let e=0;e<3;e++){ da+=(p[e]-P[a*4+e])*na[e]; db+=(p[e]-P[b*4+e])*nb[e]; } for(let e=0;e<3;e++) p[e]-=.70*(da*na[e]+db*nb[e])/2; }
      const q=na.map((v,e)=>v+nb[e]), l=127/(Math.hypot(...q)||1), w=new Map(); for(const i of [a,b]) for(let e=0;e<4;e++) if(W[i*4+e]) w.set(J[i*4+e],(w.get(J[i*4+e])||0)+W[i*4+e]); const o=[...w].sort((x,y)=>y[1]-x[1]).slice(0,4), t=o.reduce((x,y)=>x+y[1],0); while(o.length<4) o.push([0,0]); const ww=o.map(x=>Math.round(x[1]/t*255)); ww[0]+=255-ww.reduce((x,y)=>x+y,0);
      M.push({aP:[...p.map(Math.round),Math.round((P[a*4+3]+P[b*4+3])/2)],aN:[...q.map(v=>Math.round(v*l)),0],aU:[0,1].map(e=>Math.round((A.aU.array[a*2+e]+A.aU.array[b*2+e])/2)),aJ:o.map(x=>x[0]),aW:ww}); return m; };
  const I=[...resto]; for(let t=0;t<su.length;t+=3){ const [a,b,c]=[su[t],su[t+1],su[t+2]], x=mezzo(a,b), y=mezzo(b,c), z=mezzo(c,a); I.push(a,x,z,x,b,y,z,y,c,x,y,z); } return {M,I}; }
