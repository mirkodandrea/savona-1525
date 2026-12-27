// Il gabbiano reale che sul tetto del Duomo piomba sulla gazza e le fa perdere il diario (scena «furto», richiamo.js). Si vede a qualche metro e in movimento: corpo fuso, ali lunghe e strette
// piegate a ogni fotogramma. Le ali hanno il piumaggio dipinto (tex/gabbiano_ali.webp: sopra il dorso, sotto il ventre, in pianta); corpo e becco colori per zone. Poche piume si staccano all'urto. Apertura 1,35 m, la gazza 0,55.
import * as THREE from 'three'; import { riceve } from './figure.js'; import { vv } from './versione.js';
const lim=(v,a,b)=>Math.min(b,Math.max(a,v)), mix=(a,b,k)=>a+(b-a)*k, liscio=(a,b,v)=>{ v=lim((v-a)/(b-a),0,1); return v*v*(3-2*v); };
const col=h=>new THREE.Color(h), BIANCO=col(0xe4e2dc), GRIGIO=col(0x6f7b87), NERO=col(0x121214), GIALLO=col(0xd9a21c), ROSSO=col(0xb8381c), ROSA=col(0xc99a86), OCCHIO=col(0x1a1510);
export function creaGabbiano(){
  const G=new THREE.Group(); G.name='gabbiano'; G.visible=false; const mat=riceve(new THREE.MeshStandardMaterial({vertexColors:true,roughness:.78,metalness:0,side:THREE.DoubleSide,envMapIntensity:.55,emissive:0x3a3d42})) /* visto da sotto, controluce, pareva un uccello nero */;
  const piume_=new THREE.TextureLoader().load(vv('tex/gabbiano_ali.webp')); piume_.colorSpace=THREE.SRGBColorSpace; piume_.anisotropy=8; const matAli=riceve(new THREE.MeshStandardMaterial({map:piume_,roughness:.8,side:THREE.DoubleSide,envMapIntensity:.55,emissive:0x555555,emissiveMap:piume_}));
  const maglia=(P,C,I)=>{ const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.BufferAttribute(P,3)); g.setAttribute('color',new THREE.BufferAttribute(C,3)); g.setIndex(I); const m=new THREE.Mesh(g,mat); m.frustumCulled=false; G.add(m); return m; };
  const griglia=(ni,nj,I,da)=>{ for(let i=0;i<ni;i++) for(let j=0;j<nj;j++){ const k=da+i*(nj+1)+j; I.push(k,k+1,k+nj+1,k+1,k+nj+2,k+nj+1); } };
  // corpo, testa e becco: anelli lungo z (avanti +), con quota del centro, mezza larghezza e mezza altezza
  { const A=[[-.245,.012,.006,.004],[-.215,.012,.026,.014],[-.16,.006,.047,.040],[-.08,-.002,.064,.066],[.01,-.004,.068,.073],[.09,.004,.060,.064],[.15,.022,.042,.046],[.19,.036,.036,.040],[.225,.042,.037,.038],[.255,.040,.028,.029],[.278,.035,.015,.017],[.305,.030,.010,.012],[.340,.025,.007,.009],[.352,.020,.003,.004]], S=18, P=new Float32Array(A.length*(S+1)*3), C=new Float32Array(A.length*(S+1)*3), I=[];
    A.forEach(([z,y,w,h],r)=>{ for(let k=0;k<=S;k++){ const a=k/S*Math.PI*2, c=Math.cos(a), s=Math.sin(a), i=r*(S+1)+k; P.set([c*w,y+s*h,z],i*3); let q=BIANCO; if(z>.270) q=z>.31&&z<.338&&s<-.3?ROSSO:GIALLO; else if(s>.45&&z<.13&&z>-.17) q=GRIGIO; C.set([q.r,q.g,q.b],i*3); } }); griglia(A.length-1,S,I,0); maglia(P,C,I); }
  for(const e of [-1,1]){ const s=new THREE.SphereGeometry(.0062,10,8), n=s.attributes.position.count, C=new Float32Array(n*3); for(let i=0;i<n;i++) C.set([OCCHIO.r,OCCHIO.g,OCCHIO.b],i*3); s.setAttribute('color',new THREE.BufferAttribute(C,3)); s.translate(e*.0335,.050,.238); const m=new THREE.Mesh(s,mat); G.add(m); }
  // coda corta a ventaglio
  { const P=new Float32Array(18*3), C=new Float32Array(18*3), I=[]; for(let i=0;i<=1;i++) for(let j=0;j<=8;j++){ const c=j/8*2-1, k=i*9+j; P.set(i?[c*.085,.010,-.325+.022*c*c]:[c*.036,.016,-.19],k*3); C.set([BIANCO.r,BIANCO.g,BIANCO.b],k*3); } griglia(1,8,I,0); maglia(P,C,I); }
  // zampe raccolte sotto la coda
  for(const e of [-1,1]){ const g=new THREE.CylinderGeometry(.0055,.004,.11,6), n=g.attributes.position.count, C=new Float32Array(n*3); for(let i=0;i<n;i++) C.set([ROSA.r,ROSA.g,ROSA.b],i*3); g.setAttribute('color',new THREE.BufferAttribute(C,3)); g.rotateX(1.42); g.translate(e*.024,-.050,-.135); G.add(new THREE.Mesh(g,mat)); }
  // ali: due facce (dorso grigio, sotto bianco), lungo l'apertura spalla-gomito-polso-punta; il polso sta avanti e la punta torna indietro
  const NI=26, NJ=7, APERTURA=.675, FORMA=[[0,.075,-.085],[.14,.088,-.090],[.30,.108,-.072],[.46,.122,-.036],[.62,.096,-.040],[.76,.050,-.056],[.88,-.012,-.078],[.96,-.072,-.106],[1,-.122,-.130]];      // s, bordo davanti, bordo dietro
  const orlo=(s,q)=>{ let k=1; while(k<FORMA.length-1&&FORMA[k][0]<s) k++; const a=FORMA[k-1], b=FORMA[k], u=(s-a[0])/(b[0]-a[0]); return mix(a[q],b[q],u); };
  const ali=[-1,1].map(e=>[1,-1].map(su=>{ const n=(NI+1)*(NJ+1), P=new Float32Array(n*3), I=[]; griglia(NI,NJ,I,0); return {e,su,m:ala(P,I,su)}; })).flat();
  function ala(P,I,su){ const g=new THREE.BufferGeometry(), U=new Float32Array((NI+1)*(NJ+1)*2); for(let i=0;i<=NI;i++) for(let j=0;j<=NJ;j++){ const s=i/NI, z=mix(orlo(s,1),orlo(s,2),j/NJ); U.set([s*.998+.001,1-((su>0?0:.5)+(.14-z)/.28*.5)],(i*(NJ+1)+j)*2); } g.setAttribute('position',new THREE.BufferAttribute(P,3)); g.setAttribute('uv',new THREE.BufferAttribute(U,2)); g.setIndex(I); const m=new THREE.Mesh(g,matAli); m.frustumCulled=false; m.castShadow=true; G.add(m); return m; }
  let ultima='';
  // fase: il battito; amp: quanto e' ampio (0 plana ad ali tese e un poco a gabbiano); chiuse: 0..1 le ali raccolte per la picchiata
  function ali_(fase,amp,chiuse){ const chiave=fase.toFixed(2)+amp.toFixed(2)+chiuse.toFixed(2); if(chiave===ultima) return; ultima=chiave;
    for(const {e,su,m} of ali){ const P=m.geometry.attributes.position; let x=0, y=0, prima=0; for(let i=0;i<=NI;i++){ const s=i/NI, interno=liscio(0,.25,s), mano=liscio(.40,.60,s);
          const an=.16*(1-mano)-.07*mano+amp*(.62*Math.sin(fase)*(.45+.55*interno)+.34*Math.sin(fase-1.0)*mano)+.30*chiuse*(1-mano); if(i){ const d=(s-prima)*APERTURA; x+=Math.cos(an)*d; y+=Math.sin(an)*d; } prima=s;
          const indietro=chiuse*.34*liscio(.3,1,s)*liscio(.3,1,s), stretta=1-.55*chiuse*mano;
          for(let j=0;j<=NJ;j++){ const c=j/NJ, z=mix(orlo(s,1),orlo(s,2),c), curva=.014*Math.sin(Math.PI*Math.min(1,c*1.2))*(1-.8*s); P.setXYZ(i*(NJ+1)+j,e*(.042+x*(1-.45*chiuse*mano)),.022+y+curva+su*.0012,z*stretta+.012-indietro-.04*amp*Math.cos(fase)*mano); } } P.needsUpdate=true; m.geometry.computeVertexNormals(); } }
  ali_(0,0,0);
  /* le piume strappate: sette, bianche e nere, che restano dov'e' stato l'urto e scendono girando (la sagoma e' quella della penna d'oca) */
  const P_=new THREE.Group(); { const t=new THREE.TextureLoader().load(vv('tex/diario_oca.webp')); t.colorSpace=THREE.SRGBColorSpace; const g=new THREE.PlaneGeometry(.11,.44); for(let i=0;i<7;i++){ const m=new THREE.Mesh(g,new THREE.MeshBasicMaterial({map:t,alphaTest:.4,side:THREE.DoubleSide,color:i%3===1?0x26282c:0xe8e6e0})); m.frustumCulled=false; P_.add(m); } P_.visible=false; }
  const piume=(u,qui)=>{ P_.visible=u>0&&u<1.6; if(!P_.visible) return; P_.position.copy(qui); P_.children.forEach((m,i)=>{ const a=i*2.4, v=.9+.35*(i%3), k=(1-Math.exp(-u*3.2))/3.2; m.position.set(Math.cos(a)*v*k*2.4,Math.sin(a*1.7)*v*k*1.9-.55*u*u,Math.sin(a)*v*k*1.6); m.rotation.set(a+u*(3+i%2*2),a*.7+u*2.2,a*1.3+Math.sin(u*7+i)*.8); }); };
  return { G, ali:ali_, piume, penne:P_,
    // nodi: [t, x, y, z, ampiezza del battito, ali raccolte]; fra un nodo e l'altro si va lisci (spline), il corpo guarda dove va e piega in virata
    percorso(nodi){ const c=new THREE.CatmullRomCurve3(nodi.map(n=>new THREE.Vector3(n[1],n[2],n[3])),false,'centripetal'), a=new THREE.Vector3(), b=new THREE.Vector3(), n=nodi.length;
      const dove=t=>{ let i=0; while(i<n-2&&t>=nodi[i+1][0]) i++; return (i+lim((t-nodi[i][0])/(nodi[i+1][0]-nodi[i][0]),0,1))/(n-1); };
      return (t,out=G)=>{ if(t<nodi[0][0]||t>nodi[n-1][0]){ out.visible=false; return false; } out.visible=true; const u=dove(t); c.getPoint(u,out.position); c.getPoint(dove(t+.05),a); c.getPoint(dove(t-.05),b); a.sub(b); if(a.lengthSq()<1e-8) a.set(0,0,1); const w=Math.atan2(a.x,a.z), su=Math.atan2(a.y,Math.hypot(a.x,a.z));
        c.getPoint(dove(t+.25),b); b.sub(out.position); const virata=Math.atan2(Math.sin(Math.atan2(b.x,b.z)-w),Math.cos(Math.atan2(b.x,b.z)-w)); out.rotation.set(-su*.75,w,lim(-virata*.9,-.9,.9),'YXZ');
        let i=0; while(i<n-2&&t>=nodi[i+1][0]) i++; const k=lim((t-nodi[i][0])/(nodi[i+1][0]-nodi[i][0]),0,1); ali_(t*11.5,mix(nodi[i][4],nodi[i+1][4],k),mix(nodi[i][5],nodi[i+1][5],k)); return true; }; } }; }
