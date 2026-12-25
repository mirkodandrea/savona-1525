// Telai, impannate e scuri a doghe: geometria vera, costruita qui solo attorno a chi guarda (dal progetto di via Madre di Dio).
// Lontano restano le versioni disegnate dai materiali stanza, impannata e scuro, che lasciano il posto entro uInf metri.
import * as THREE from 'three'; import { uni } from './materiali.js'; import { vv } from './versione.js';
const LATO=20, LEGNO=[[.27,.205,.145],[.20,.155,.115],[.33,.265,.195],[.165,.125,.095],[.36,.30,.235]], FERRO=[.05,.05,.052];
const caso=s=>{ s=(s*7919+13)%2147483647; return ()=>{ s=(s*16807)%2147483647; return s/2147483647; }; };
class Pezzi{ constructor(){ this.p=[]; this.n=[]; this.u=[]; this.c=[]; this.i=[]; }
  base(o,A,B){ this.o=o; this.A=A; this.B=B; }      // o origine, A verso orizzontale, B verso l'esterno (vettori xz)
  punto(a,y,b){ const {o,A,B}=this; return [o[0]+A[0]*a+B[0]*b,o[1]+y,o[2]+A[1]*a+B[1]*b]; }
  // parallelepipedo a0..a1, centro (yc,bc), mezza altezza hy, mezzo spessore hb, inclinato di t attorno all'asse orizzontale
  asse(a0,a1,yc,bc,hy,hb,col,ao,t=0,teste=true){ const c=Math.cos(t), s=Math.sin(t), P=(a,v,w)=>this.punto(a,yc+v*c-w*s,bc+v*s+w*c), lungo=a1-a0>hy*2, k=this.k++*.37;
    const F=(q,n,l1,l2)=>{ const j=this.p.length/3, {A,B}=this, nx=A[0]*n[0]+B[0]*n[2], nz=A[1]*n[0]+B[1]*n[2]; for(const v of q) this.p.push(...v); for(let e=0;e<4;e++){ this.n.push(nx,n[1],nz); this.c.push(col[0]*204,col[1]*204,col[2]*204,ao*255); } const U=[[0,0],[l1,0],[l1,l2],[0,l2]]; for(const [x,y] of U) this.u.push(...(lungo?[y+k,x+k*3]:[x+k,y+k*3])); this.i.push(j,j+1,j+2,j,j+2,j+3); };
    const L=a1-a0; F([P(a0,-hy,hb),P(a1,-hy,hb),P(a1,hy,hb),P(a0,hy,hb)],[0,-s,c],L,2*hy); F([P(a1,-hy,-hb),P(a0,-hy,-hb),P(a0,hy,-hb),P(a1,hy,-hb)],[0,s,-c],L,2*hy);
    F([P(a0,hy,hb),P(a1,hy,hb),P(a1,hy,-hb),P(a0,hy,-hb)],[0,c,s],L,2*hb); F([P(a0,-hy,-hb),P(a1,-hy,-hb),P(a1,-hy,hb),P(a0,-hy,hb)],[0,-c,-s],L,2*hb);
    if(teste){ F([P(a1,-hy,hb),P(a1,-hy,-hb),P(a1,hy,-hb),P(a1,hy,hb)],[1,0,0],2*hb,2*hy); F([P(a0,-hy,-hb),P(a0,-hy,hb),P(a0,hy,hb),P(a0,hy,-hb)],[-1,0,0],2*hb,2*hy); } }
  box(a0,a1,y0,y1,b0,b1,col,ao){ this.asse(a0,a1,(y0+y1)/2,(b0+b1)/2,(y1-y0)/2,(b1-b0)/2,col,ao); }
  mesh(m){ const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(this.p,3)); g.setAttribute('normal',new THREE.Float32BufferAttribute(this.n,3)); g.setAttribute('uv',new THREE.Float32BufferAttribute(this.u,2)); g.setAttribute('color',new THREE.BufferAttribute(new Uint8Array(this.c.map(v=>Math.max(0,Math.min(255,Math.round(v))))),4,true)); g.setIndex(this.i); g.computeBoundingSphere(); const o=new THREE.Mesh(g,m); o.receiveShadow=true; o.castShadow=false; o.matrixAutoUpdate=false; return o; } }
const piano=(K,x)=>{ const n=[Math.cos(x.ang),Math.sin(x.ang)], r=caso(x.seme), c=LEGNO[x.col%LEGNO.length], s=.85+.3*r(); K.k=x.seme%97; K.base([x.x,x.y,x.z],[-n[1],n[0]],n); return [r,c.map(v=>v*s)]; };
const telaio=(K,W,h,C,f=.05,z=.07)=>{ K.box(-W,-W+f,0,h,0,z,C,.62); K.box(W-f,W,0,h,0,z,C,.62); K.box(-W+f,W-f,h-f,h,0,z,C,.45); K.box(-W+f,W-f,0,f,0,z+.008,C,.72); };
// vetrata a piombo su due ante, con una traversa
function finestra(K,x){ const [,C]=piano(K,x), W=x.w/2, h=x.h, f=.05; telaio(K,W,h,C);
  for(const s of [-1,1]){ const a=s<0?-W+f+.003:.004, b=s<0?-.004:W-f-.003, y0=f+.004, y1=h-f-.004, q=.036; K.box(a,a+q,y0,y1,.010,.052,C,.7); K.box(b-q,b,y0,y1,.010,.052,C,.7); K.box(a+q,b-q,y1-q,y1,.010,.052,C,.6); K.box(a+q,b-q,y0,y0+q+.012,.010,.052,C,.75); K.box(a+q,b-q,h*.58-.014,h*.58+.014,.014,.046,C,.7);
    for(const t of [.16,.82]) K.box(s<0?a-.05:b-.10,s<0?a+.10:b+.05,h*t-.011,h*t+.011,.071,.075,FERRO,.75); }
  K.box(-.022,.022,f,h-f,.050,.062,C,.8); }
// impannata: telaio, montante e traverse a mezzo legno davanti alla tela, chiodi di ferro lungo i bordi
function tela(K,x){ const [r,C]=piano(K,x), W=x.w/2, h=x.h, f=.048; telaio(K,W,h,C,f,.045); K.box(-.019,.019,f,h-f,.004,.034,C,.75); const n=r()<.5?2:3; for(let i=1;i<n;i++) K.box(-W+f,W-f,h*i/n-.016,h*i/n+.016,.006,.028,C,.72);
  for(const s of [-1,1]) for(let y=.10;y<h-.06;y+=.17) K.box(s*(W-.020)-.005,s*(W-.020)+.005,y-.005,y+.005,.045,.049,FERRO,.8); }
// doghe accostate, ognuna col suo tono, due traverse chiodate e bandelle: a0..a1 larghezza, z0 piano, verso = lato delle traverse
function doghe(K,r,a0,a1,y0,y1,z,s,C){ const L=a1-a0, N=Math.max(2,Math.round(L/.15)), t=[]; for(let i=0;i<=N;i++) t.push(a0+L*i/N+(i&&i<N?(r()-.5)*.035:0)); for(let i=0;i<N;i++){ const k=.80+.4*r(), d=(r()-.5)*.004, g=.0022; K.box(t[i]+g,t[i+1]-g,y0+r()*.006,y1-r()*.010,z-.012+d,z+.012+d,C.map(v=>v*k),.92); }
  const T=C.map(v=>v*.82), B=(y,h,b0,b1,c)=>K.box(a0+.02,a1-.02,y-h,y+h,Math.min(b0,b1),Math.max(b0,b1),c,.85); for(const q of [.15,.84]){ const y=y0+(y1-y0)*q; B(y,.042,z+s*.011,z+s*.034,T); for(let i=0;i<N;i++) for(const e of [-.018,.018]){ const a=(t[i]+t[i+1])/2; K.box(a-.005,a+.005,y+e-.005,y+e+.005,Math.min(z+s*.034,z+s*.038),Math.max(z+s*.034,z+s*.038),FERRO,.8); } } }
// scuro esterno: aperto mostra le traverse, chiuso mostra le bandelle; cardini murati
function scuro(K,x){ const {h}=x, W=Math.abs(x.w), s=Math.sign(x.w), r=caso(x.seme), sc=.86+.28*r(), C=LEGNO[x.col%LEGNO.length].map(v=>v*sc), n=[Math.cos(x.ang),Math.sin(x.ang)], R=[-n[1]*s,n[0]*s], c=Math.cos(x.apre), q=Math.sin(x.apre), A=[R[0]*c+n[0]*q,R[1]*c+n[1]*q], B=[n[0]*c-R[0]*q,n[1]*c-R[1]*q]; K.k=x.seme%89; K.base([x.x,x.y-.010*r(),x.z],A,B); doghe(K,r,.012,W,.008,h-.006,0,-1,C);
  for(const t of [.15,.84]){ const y=h*t; K.box(-.018,W*.72,y-.016,y+.016,.013,.018,FERRO,.8); K.box(-.022,.004,y-.035,y+.035,-.012,.016,FERRO,.8); } }
// due ante cieche chiuse nel vano
function chiusa(K,x){ const [r,C]=piano(K,x), W=x.w/2, h=x.h; telaio(K,W,h,C,.042,.040); const q=r()<.7; if(q&&W>.28){ doghe(K,r,-W+.045,-.003,.045,h-.045,.030,1,C); doghe(K,r,.003,W-.045,.045,h-.045,.030,1,C); } else doghe(K,r,-W+.045,W-.045,.045,h-.045,.030,1,C); K.box(-.05,.05,h*.5-.012,h*.5+.012,.044,.056,FERRO,.8); }
const TIPI={0:finestra,2:scuro,3:tela,4:chiusa};
export async function creaInfissi(S,mat){ const r=await fetch(vv('data/infissi.bin')); if(!r.ok) throw new Error('infissi '+r.status); const d=new Int32Array(await r.arrayBuffer()), celle=new Map();
  for(let i=0;i<d.length;i+=9){ const x={x:d[i]/100,y:d[i+1]/100,z:d[i+2]/100,ang:d[i+3]/1e4,w:d[i+4]/1e3,h:d[i+5]/1e3,tipo:d[i+6]&15,col:d[i+6]>>4,apre:d[i+7]/1e4,seme:d[i+8]+1}, k=Math.floor(x.x/LATO)+','+Math.floor(x.y/LATO)+','+Math.floor(x.z/LATO); let c=celle.get(k); if(!c) celle.set(k,c={e:[],c:new THREE.Vector3(),m:null}); c.e.push(x); }
  for(const c of celle.values()){ for(const x of c.e) c.c.add(new THREE.Vector3(x.x,x.y+.8,x.z)); c.c.divideScalar(c.e.length); c.r=Math.max(...c.e.map(x=>c.c.distanceTo(new THREE.Vector3(x.x,x.y+.8,x.z))))+1.2; }
  const tutte=[...celle.values()], segno=new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position',new THREE.Float32BufferAttribute(new Float32Array(9),3)).setAttribute('normal',new THREE.Float32BufferAttribute([0,1,0,0,1,0,0,1,0],3)).setAttribute('uv',new THREE.Float32BufferAttribute(new Float32Array(6),2)).setAttribute('color',new THREE.BufferAttribute(new Uint8Array(12),4,true)),mat); segno.receiveShadow=true; segno.frustumCulled=false; S.add(segno);      // tiene pronto il materiale
  return { celle:tutte, get vive(){ return tutte.filter(c=>c.m).length; }, aggiorna(cam,raggio,tempo){ const p=cam.position, fa=[]; let vicino=raggio; for(const c of tutte){ c.d=Math.max(0,p.distanceTo(c.c)-c.r); if(c.m){ c.m.visible=c.d<raggio; if(c.d>raggio*1.8){ S.remove(c.m); c.m.geometry.dispose(); c.m=null; } } else if(c.d<raggio+8) fa.push(c); }
    fa.sort((a,b)=>a.d-b.d); const t0=performance.now(); while(fa.length&&performance.now()-t0<tempo){ /* una cella si puo' lasciare a meta' e riprendere al fotogramma dopo */ const c=fa[0]; c.K??=new Pezzi(); c.k??=0; while(c.k<c.e.length&&performance.now()-t0<tempo){ const x=c.e[c.k++]; TIPI[x.tipo](c.K,x); } if(c.k<c.e.length) break; fa.shift(); c.m=c.K.mesh(mat); c.K=c.k=null; c.m.visible=c.d<raggio; S.add(c.m); }
    if(fa.length) vicino=Math.min(raggio,fa[0].d); uni.uInf.value=Math.max(0,vicino-1); } }; }
