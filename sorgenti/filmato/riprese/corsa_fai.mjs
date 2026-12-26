// corsa_fai.mjs : dalla corsa vera registrata fitta (corsa_fitta.js, 120 al secondo) alla rincorsa della ripresa (corsa_pose.js, 30 al secondo).
// Il ciclo di corsa prosegue senza soste fino all'ultimo appoggio, ogni piede che tocca resta fermo sul colmo, e dall'ultima spinta si entra nella posa di stacco registrata (VOLO).
import fs from 'node:fs'; import {leggi,scheletro,misura,V,Q,Y,avanti} from './ossa.mjs';
const {sc,L,suolo}=leggi('./corsa_fitta.js','CORSAD'),VOLO=leggi('./volo.js','VOLO'),S=scheletro(sc),{IX}=S,F=4,N=96,INDIETRO=.40, PUNTA=.2, SPINTA=.07, SCIA=1.6;
const lis=x=>{ x=Math.max(0,Math.min(1,x)); return x*x*x*(x*(6*x-15)+10); };
const mischia=(a,b,k)=>{ const D=[]; for(let i=0;i<S.N;i++) D.push(...Q.sl(S.g(a.D,i),S.g(b.D,i),k)); return {D,p:V.m(a.p,b.p,k)}; };
const vera=t=>{ const x=Math.max(0,Math.min(L.length-1.001,t*F)),i=Math.floor(x); return mischia(L[i],L[i+1],x-i); };
// periodo della falcata doppia: quello che fa combaciare meglio le pose
const gambe=['thigh_l','calf_l','foot_l','thigh_r','calf_r','foot_r','upperarm_l','upperarm_r','lowerarm_l','lowerarm_r','spine_02']; let P=0,best=1e9; for(let p=17;p<20;p+=.05){ let e=0; for(let t=62;t<71;t+=.5){ const a=vera(t),b=vera(t-p); for(const g of gambe) e+=Q.an(S.g(a.D,IX[g]),S.g(b.D,IX[g]))**2; } if(e<best){ best=e; P=p; } }
const ciclo=t=>t<=63?vera(t):t>=70?ciclo(t-P):mischia(vera(t),ciclo(t-P),lis((t-63)/7));
// posto: quota dolce (retta di pendenza del colmo), avanzata vera
const passo=t=>{ const x=Math.max(0,Math.min(L.length-1.001,t*F)),i=Math.floor(x),T=72; if(t>T-1) return V.p(passo(T-1.001),V.k(avanti,.24*(t-T+1.001))); return V.m(L[i].pos,L[i+1].pos,x-i); };
const a_=p=>(p[0]+14.5)*.671+(p[2]+14.5)*.742; const colmo=a=>{ const c=suolo.reduce((m,q)=>Math.abs(q[0]-a)<Math.abs(m[0]-a)?q:m); return c[1]; };
let sx=0,sy=0,sxx=0,sxy=0,n=0; for(const q of suolo) if(q[0]>.35&&q[0]<17){ sx+=q[0]; sy+=q[1]; sxx+=q[0]**2; sxy+=q[0]*q[1]; n++; } const m=(n*sxy-sx*sy)/(n*sxx-sx*sx),q0=(sy-m*sx)/n, retta=a=>q0+m*a;
const posto=t=>{ const p=V.p(passo(t),V.k(avanti,-INDIETRO)); p[1]=retta(a_(p)); return p; }, yaw=L.at(-1).yaw;
const mondo=(t,o)=>{ const J=S.giunti(o),p=posto(t); return i=>V.p(p,Y(J[i],yaw)); };
// appoggi: avampiede basso e quasi fermo
const passi=[]; for(const l of 'lr'){ let c=null,prec=null; for(let t=8;t<84;t+=.125){ const w=mondo(t,ciclo(t)),b=w(IX['ball_'+l]),h=b[1]-posto(t)[1],v=prec?V.d(V.s(b,prec),avanti)*8:9; prec=b; if(h<.055&&v<.13){ c??={l,da:t,pt:[]}; c.a=t; c.pt.push(b); } else if(c){ if(c.a-c.da>1) passi.push(c); c=null; } } }
passi.sort((a,b)=>a.da-b.da); const U=passi.filter(p=>p.da<77).at(-1); for(const c of passi){ const k=Math.floor(c.pt.length*(c===U?.2:.08)); c.fermo=[...c.pt[k]]; c.fermo[1]=colmo(a_(c.fermo))+.02; }
const STACCO=U.a+.05; console.log('periodo',P.toFixed(2),'errore medio',(Math.sqrt(best/18/gambe.length)*57.3).toFixed(1)+'°','colmo',q0.toFixed(3),m.toFixed(4)); console.log(passi.map(c=>c.l+' '+c.da.toFixed(1)+'-'+c.a.toFixed(1)+' a='+a_(c.fermo).toFixed(2)).join(' | '),'ultimo',U.l,U.da);
const R=[]; for(let j=0;j<N;j++){ const o=ciclo(j),p=posto(j);
  // verso lo stacco: tronco, braccia e gamba che sale entrano nella posa registrata mentre il piede spinge; la gamba di spinta la segue solo dopo essersi staccata
  const q=Math.max(0,(j-STACCO)*80/30),i=Math.min(VOLO.length-2,Math.floor(q)),vo=mischia(VOLO[i],VOLO[i+1],q-i), k=lis((j-U.da+3)/(STACCO-U.da+5.2)), kg=lis((j-STACCO+2)/3); const spinta=new Set(S.FI[IX['thigh_'+U.l]]);
  if(k>0){ for(let b=0;b<S.N;b++) S.set(o.D,b,Q.sl(S.g(o.D,b),S.g(vo.D,b),spinta.has(b)?kg:k)); o.p=[o.p[0]*(1-k)+vo.p[0]*k,o.p[1],o.p[2]*(1-k)+vo.p[2]*k]; const u=j-STACCO; /* il bacino sale con la spinta e poi col volo */ const su=x=>SPINTA*lis((x+2.6)/2.6)+(x>0?.10*x-.0055*x*x:0); o.p[1]=o.p[1]*(1-k)+.94*k; p[1]+=su(u); }
  /* si stacca di punta: la caviglia si distende */ { const c=Math.max(0,Math.min(1,(j-U.da-1.4)/(STACCO-U.da-1.4))), x=j>STACCO?1-lis((j-STACCO)/5):c*c*(3-2*c); if(x>0) S.ruota(o,IX['foot_'+U.l],Q.a([1,0,0],PUNTA*x)); }
  const nota={}; for(const c of passi){ const e=c===U?STACCO:c.a, w=j<c.da?lis(1-(c.da-j)/3.5):j>e?lis(1-(j-e)/(c===U?SCIA:3.5)):1; if(w<=0) continue; const l=c.l,J=S.giunti(o),inv=v=>Y(V.s(v,p),-yaw); const B=J[IX['ball_'+l]],A=J[IX['foot_'+l]],T=inv(c.fermo); /* lo scarto fra appoggio voluto e naturale si prende al bordo dell'appoggio e svanisce fuori */ let d; if(w===1) d=V.s(T,B); else { const te=j<c.da?c.da:e; const o2=ciclo(te),w2=mondo(te,o2)(IX['ball_'+l]); d=V.k(Y(V.s(c.fermo,w2),-yaw),w); } const piede=S.FI[IX['foot_'+l]].map(i=>[i,S.g(o.D,i)]); const manca=S.arto(o,IX['thigh_'+l],IX['calf_'+l],IX['foot_'+l],V.p(A,d)); for(const [i,q] of piede) S.set(o.D,i,q); nota[l]=[w,manca]; if(w===1&&manca>.004) console.log('q',j,l,'manca',manca.toFixed(3)); }
  R.push({j,st:'terra',yaw,v:7.2,pos:p,p:o.p,D:o.D.map(x=>+x.toFixed(5)),nota}); }
fs.writeFileSync(new URL('corsa_pose.js',import.meta.url),'window.CORSAF='+JSON.stringify({stacco:STACCO,retta:[q0,m],passi:passi.map(c=>({l:c.l,da:c.da,a:c===U?STACCO:c.a,fermo:c.fermo})),L:R})+';\n');
