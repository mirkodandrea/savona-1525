// Cani e galline per la citta', solo nel gioco. Poche chiamate di disegno: una forma istanziata per gruppo (cani, polli) e livello di dettaglio, le pose delle ossa lette da una tessitura
// (generatore/animali.mjs), mantelli in una pila di immagini. Comportamento sulla griglia dei passanti (passi.js): quota vera, muri e arredi, persone e chi gioca.
import * as THREE from 'three'; import { vv } from './versione.js'; import { leggera, piena } from './qualita.js'; import { riceve } from './figure.js';
const PI=Math.PI, PI2=PI*2, ang=a=>((a+PI*3)%PI2+PI2)%PI2-PI, lim=(v,a,b)=>v<a?a:v>b?b:v, SP=['cane','gallina','gallo'], MAXI={cani:16,polli:120,ombre:140};
// ---------------------------------------------------------------- forme e ombreggiatori
const VPAR=`attribute float aK; attribute vec4 aJ,aW,aC; attribute vec3 aM1,aM2,aN1,aN2; attribute vec4 iPos,iAn,iVa,iPo; uniform highp sampler2D uPose;
mat3x4 osso(int j,float f){ int y=int(f); float k=f-float(y); ivec2 p=ivec2(j*3,y), q=ivec2(j*3,y+(k>.001?1:0)); return mat3x4(mix(texelFetch(uPose,p,0),texelFetch(uPose,q,0),k),mix(texelFetch(uPose,p+ivec2(1,0),0),texelFetch(uPose,q+ivec2(1,0),0),k),mix(texelFetch(uPose,p+ivec2(2,0),0),texelFetch(uPose,q+ivec2(2,0),0),k)); }
mat3x4 pelle(){ mat3x4 m=mat3x4(0.); for(int i=0;i<4;i++){ float w=aW[i]; if(w<.004) continue; int j=int(aJ[i]+.5); mat3x4 o=osso(j,iAn.x); if(iAn.z>.004) o=o*(1.-iAn.z)+osso(j,iAn.y)*iAn.z; m+=o*w; } return m; }
vec3 normaleForma(){ return normal+(aN1*iVa.z+aN2*iVa.w)*2.; }
vec3 posa(vec3 v){ float c=cos(iPo.x), s=sin(iPo.x); v=vec3(v.x,v.y*c-v.z*s,v.y*s+v.z*c); c=cos(iPo.y); s=sin(iPo.y); v=vec3(v.x*c-v.y*s,v.x*s+v.y*c,v.z); c=cos(iPos.w+3.14159265); s=sin(iPos.w+3.14159265); return vec3(v.x*c+v.z*s,v.y,-v.x*s+v.z*c); }`;
// le altre specie dello stesso disegno si riducono a un punto: triangoli senza area
const PONI=`vec3 rP=position+aM1*iVa.z+aM2*iVa.w;
 vec3 transformed=abs(aK-iAn.w)>.5?iPos.xyz:posa(vec4(rP,1.)*mP*iVa.x)+iPos.xyz;`;
function forma(B,parti,max){ let nv=0, ni=0; for(const p of parti){ nv+=p.g.nv; ni+=p.g.ni; }
  const pos=new Float32Array(nv*3), nor=new Int8Array(nv*3), uv=new Float32Array(nv*2), aJ=new Uint8Array(nv*4), aW=new Uint8Array(nv*4), aC=new Uint8Array(nv*4), m1=new Float32Array(nv*3), m2=new Float32Array(nv*3), n1=new Int8Array(nv*3), n2=new Int8Array(nv*3), aK=new Uint8Array(nv), I=new Uint16Array(ni); let v=0, i=0;
  for(const {g,k} of parti){ pos.set(new Float32Array(B,g.p,g.nv*3),v*3); nor.set(new Int8Array(B,g.n,g.nv*3),v*3); uv.set(new Float32Array(B,g.u,g.nv*2),v*2); aJ.set(new Uint8Array(B,g.j,g.nv*4),v*4); aW.set(new Uint8Array(B,g.w,g.nv*4),v*4); aC.set(new Uint8Array(B,g.c,g.nv*4),v*4); m1.set(new Float32Array(B,g.m1,g.nv*3),v*3); m2.set(new Float32Array(B,g.m2,g.nv*3),v*3); n1.set(new Int8Array(B,g.n1,g.nv*3),v*3); n2.set(new Int8Array(B,g.n2,g.nv*3),v*3); aK.fill(k,v,v+g.nv); const q=new Uint16Array(B,g.i,g.ni); for(let e=0;e<g.ni;e++) I[i+e]=q[e]+v; v+=g.nv; i+=g.ni; }
  const G=new THREE.InstancedBufferGeometry(), A=(n,a,s,norm)=>G.setAttribute(n,new THREE.BufferAttribute(a,s,norm)); A('position',pos,3); A('normal',nor,3,true); A('uv',uv,2); A('aJ',aJ,4); A('aW',aW,4,true); A('aC',aC,4,true); A('aM1',m1,3); A('aM2',m2,3); A('aN1',n1,3,true); A('aN2',n2,3,true); A('aK',aK,1); G.setIndex(new THREE.BufferAttribute(I,1));
  for(const n of ['iPos','iAn','iVa','iPo']){ const a=new THREE.InstancedBufferAttribute(new Float32Array(max*4),4); a.setUsage(THREE.DynamicDrawUsage); G.setAttribute(n,a); } G.instanceCount=0; G.boundingSphere=new THREE.Sphere(new THREE.Vector3(),1e6); return G; }
function materiaAnimale(U,colori,gruppo,strato,luce,rilievo){ const m=new THREE.MeshStandardMaterial({color:0xffffff,roughness:1,metalness:0,side:THREE.DoubleSide});
  m.onBeforeCompile=s=>{ Object.assign(s.uniforms,U,{uCol:{value:colori},uGr:{value:gruppo},uStrato:{value:strato},uLuce:{value:luce},uRil:{value:rilievo}});
    s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>\n${VPAR}\nuniform float uStrato; varying vec2 vUvA; varying vec4 vTinta; varying vec2 vDat;`).replace('#include <beginnormal_vertex>','mat3x4 mP=pelle(); vec3 objectNormal=posa(vec4(normaleForma(),0.)*mP); vUvA=uv; vTinta=aC; vDat=vec2(uStrato+iVa.y,iPo.w);').replace('#include <begin_vertex>',PONI);
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform highp sampler2DArray uCol,uNor,uArm; uniform float uGr,uLuce,uRil; varying vec2 vUvA; varying vec4 vTinta; varying vec2 vDat;')
      .replace('#include <map_fragment>','{ vec3 cT=vTinta.a>.5?texture(uCol,vec3(vUvA,floor(vDat.x+.5))).rgb:vTinta.rgb*vTinta.rgb; diffuseColor.rgb*=mix(vec3(dot(cT,vec3(.2126,.7152,.0722))),cT,.82)*uLuce; } vec3 aArm=texture(uArm,vec3(vUvA,uGr)).rgb;')
      .replace('#include <roughnessmap_fragment>','float roughnessFactor=vTinta.a>.5?clamp(aArm.g,.55,1.):.6;')
      .replace('#include <normal_fragment_maps>',`if(vTinta.a>.5){ vec3 mn=texture(uNor,vec3(vUvA,uGr)).xyz*2.-1.; mn.xy*=vec2(uRil,-uRil); vec3 q0=dFdx(-vViewPosition), q1=dFdy(-vViewPosition); vec2 s0=dFdx(vUvA), s1=dFdy(vUvA); vec3 a=cross(q1,normal), b=cross(normal,q0), Tg=a*s0.x+b*s1.x, Bt=a*s0.y+b*s1.y; float d=max(dot(Tg,Tg),dot(Bt,Bt)); if(d>0.){ float k=inversesqrt(d)*faceDirection; normal=normalize(Tg*(mn.x*k)+Bt*(mn.y*k)+normal*mn.z); } }`)
      .replace('#include <aomap_fragment>','{ vec3 wN=inverseTransformDirection(normal,viewMatrix); float su=wN.y*.5+.5, fo=mix(.10+1.45*su*su,.42+.72*su,vDat.y), oc=mix(1.,aArm.r,vTinta.a*.6); reflectedLight.indirectDiffuse*=vDat.y*fo*oc; reflectedLight.indirectSpecular*=vDat.y*oc*min(1.,fo+.2)*.6; }'); };
  m.customProgramCacheKey=()=>'animali'; return riceve(m); }
// Le pose dei cani: rotazioni delle ossa nel file, composte sullo scheletro di ciascuna delle tre forme (ossa piu' lunghe o corte, orecchie e coda girate).
// Ogni fotogramma viene appoggiato a terra sul vertice piu' basso della maglia ridotta (al trotto e al galoppo una volta sola per tutto il ciclo: c'e' il tempo di volo).
// Si lavora a fette brevi, per non fermare il gioco.
async function poseCani(C,B,larga,respiro){ const NB=C.ossa, blocchi=[], righe={}; let riga=0, dal=performance.now();
  const g=C.lod[2], V=g.nv, P=new Float32Array(B,g.p,V*3), M1=new Float32Array(B,g.m1,V*3), M2=new Float32Array(B,g.m2,V*3), Jo=new Uint8Array(B,g.j,V*4), We=new Uint8Array(B,g.w,V*4);
  const q=new THREE.Quaternion(), e=new THREE.Quaternion(), giro=new THREE.Quaternion(), m=new THREE.Matrix4(), uno=new THREE.Vector3(1,1,1), t=new THREE.Vector3(), Y=new THREE.Vector3(0,1,0);
  for(let v=0;v<3;v++){ const F=C.forme[v], W=[...Array(NB)].map(()=>new THREE.Matrix4()), inv=F.rip.map(x=>new THREE.Matrix4().compose(new THREE.Vector3(x[4],x[5],x[6]),new THREE.Quaternion(x[0],x[1],x[2],x[3]),uno).invert()), Qm=[...Array(NB)].map(()=>new THREE.Quaternion());
    const vp=new Float32Array(V*3); for(let i=0;i<V*3;i++) vp[i]=P[i]+(v===1?M1[i]:v===2?M2[i]:0);
    for(const [nome,c] of Object.entries(C.clips)){ const Q=new Int16Array(B,c.q,(c.n+1)*NB*4), D=new Int16Array(B,c.d,(c.n+1)*NB*3), out=new Float32Array((c.n+1)*larga*4), giu=new Float32Array(c.n+1);
      for(let f=0;f<=c.n;f++){ if(performance.now()-dal>5){ await respiro(); dal=performance.now(); }
        for(let i=0;i<NB;i++){ const o=f*NB+i, p=C.padri[i]; q.set(Q[o*4],Q[o*4+1],Q[o*4+2],Q[o*4+3]).normalize(); q.premultiply(e.fromArray(F.E[i]));
          if(nome==='scodinzola'&&C.coda.includes(i)){ giro.setFromAxisAngle(Y,Math.sin(f/c.n*3*PI2-C.coda.indexOf(i)*.5)*.17); e.copy(Qm[p]); q.premultiply(e.clone().invert().multiply(giro).multiply(e)); }
          t.fromArray(F.t[i]); t.x+=D[o*3]/8000*F.k; t.y+=D[o*3+1]/8000*F.k; t.z+=D[o*3+2]/8000*F.k; m.compose(t,q,uno); if(p<0){ W[i].copy(m); Qm[i].copy(q); } else { W[i].multiplyMatrices(W[p],m); Qm[i].multiplyQuaternions(Qm[p],q); } }
        // nel gioco il muso guarda verso -Z: la maglia e' girata di mezzo giro, e cosi' le matrici
        for(let i=0;i<NB;i++){ const a=m.multiplyMatrices(W[i],inv[i]).elements; out.set([a[0],-a[4],a[8],-a[12], -a[1],a[5],-a[9],a[13], a[2],-a[6],a[10],-a[14]],f*larga*4+i*12); }
        let basso=9; for(let k=0;k<V;k++){ let y=0, tot=0; for(let h=0;h<4;h++){ const w=We[k*4+h]; if(!w) continue; const b=f*larga*4+Jo[k*4+h]*12+4; y+=w*(out[b]*vp[k*3]+out[b+1]*vp[k*3+1]+out[b+2]*vp[k*3+2]+out[b+3]); tot+=w; } if(tot&&y/tot<basso) basso=y/tot; } giu[f]=basso; }
      const fisso=nome==='trotto'||nome==='galoppo'?Math.min(...giu):null; for(let f=0;f<=c.n;f++) for(let i=0;i<NB;i++) out[f*larga*4+i*12+7]-=fisso??giu[f];
      (righe[nome]??=[])[v]=riga; riga+=c.n+1; blocchi.push(out); } }
  const dati=new Float32Array(riga*larga*4); let o=0; for(const b of blocchi){ dati.set(b,o); o+=b.length; } return {dati,righe}; }
export async function creaAnimali({S,R,uni,cam,gente,eroe,lancia,compila}){
  const respiro=()=>new Promise(r=>setTimeout(r,12));
  const [J,B]=await Promise.all([fetch(vv('data/animali.json')).then(r=>r.json()),fetch(vv('data/animali.bin')).then(r=>r.arrayBuffer())]), P=gente.P, cane=J.specie.cane;
  const tela=document.createElement('canvas'), cx=tela.getContext('2d',{willReadFrequently:true});
  async function pila(nomi,lato,srgb){ const d=new Uint8Array(lato*lato*4*nomi.length); tela.width=tela.height=lato; for(let i=0;i<nomi.length;i++){ const r=await fetch(vv(`tex/animali/${nomi[i]}.webp`)), b=await createImageBitmap(await r.blob(),{premultiplyAlpha:'none',resizeWidth:lato,resizeHeight:lato,resizeQuality:'high'}); cx.drawImage(b,0,0); d.set(cx.getImageData(0,0,lato,lato).data,lato*lato*4*i); b.close(); await respiro(); }
    const t=new THREE.DataArrayTexture(d,lato,lato,nomi.length); t.colorSpace=srgb?THREE.SRGBColorSpace:THREE.NoColorSpace; t.generateMipmaps=true; t.minFilter=THREE.LinearMipmapLinearFilter; t.magFilter=THREE.LinearFilter; t.anisotropy=4; t.needsUpdate=true; R.initTexture(t); t.image={data:null,width:lato,height:lato,depth:nomi.length}; await respiro(); return t; }
  const colori=(da,n)=>J.colori.slice(da,da+n).map(c=>c+'-colore');
  const tPolli=await pila(colori(J.strato.polli,3),leggera?256:512,true), tCani=cane?await pila(colori(J.strato.cane,cane.mantelli.length),piena?1024:512,true):null;
  const tNor=await pila(J.gruppi.map(n=>n+'-normale'),leggera?256:512,false), tArm=await pila(J.gruppi.map(n=>n+'-arm'),leggera?256:512,false);
  const hen=new Float32Array(B,J.pose,J.larga*J.righe*4), pc=cane?await poseCani(cane,B,J.larga,respiro):null, tp=new Float32Array(hen.length+(pc?pc.dati.length:0)); tp.set(hen); if(pc){ tp.set(pc.dati,hen.length); for(const [n,c] of Object.entries(cane.clips)) c.righe=pc.righe[n].map(v=>v+J.righe); }
  const pose=new THREE.DataTexture(tp,J.larga,tp.length/(J.larga*4),THREE.RGBAFormat,THREE.FloatType); pose.needsUpdate=true; R.initTexture(pose); await respiro();
  const uY0={value:0}, U={uPose:{value:pose},uNor:{value:tNor},uArm:{value:tArm}};
  // ---- disegni: fino a tre livelli per i cani e tre per i polli, piu' una sola forma per le ombre (mappa delle persone)
  const radice=new THREE.Group(); radice.name='animali'; radice.visible=false; S.add(radice);
  const nuova=(geo,mat,scena,occhi)=>{ const me=new THREE.Mesh(geo,mat); me.name='animali'; me.frustumCulled=false; me.matrixAutoUpdate=false; me.visible=false; me.userData.n=0; me.onBeforeRender=(r,s,c)=>{ geo.instanceCount=occhi(c)?me.userData.n:0; }; scena.add(me); return me; };
  const K={cane:0,gallina:1,gallo:2}, vede=c=>c===cam, reti={};
  if(cane){ const m=materiaAnimale(U,tCani,J.gruppi.indexOf('cane'),0,.66,.9); reti.cani=[0,1,2].map(l=>{ const me=nuova(forma(B,[{g:cane.lod[l],k:0}],MAXI.cani),m,radice,vede); me.receiveShadow=true; return me; }); }
  { const m=materiaAnimale(U,tPolli,J.gruppi.indexOf('polli'),0,.66,.45); reti.polli=[0,1,2].map(l=>{ const me=nuova(forma(B,['gallina','gallo'].map(n=>({g:J.specie[n].lod[l],k:K[n]})),MAXI.polli),m,radice,vede); me.receiveShadow=true; return me; }); }
  // nella mappa delle persone: vista dal sole (lontano 220) e dall'alto per l'ombra di contatto (60); non nella terza, quella da vicino a chi gioca
  const omMat=new THREE.ShaderMaterial({uniforms:{uPose:U.uPose,uY0},side:THREE.DoubleSide,vertexShader:VPAR+`\nvarying float vY; uniform float uY0; void main(){ mat3x4 mP=pelle(); ${PONI} vY=transformed.y-uY0; gl_Position=projectionMatrix*viewMatrix*vec4(transformed,1.); }`,fragmentShader:'varying float vY; void main(){ gl_FragColor=vec4(vY,1.,0.,1.); }'});
  const ombra=nuova(forma(B,SP.filter(n=>J.specie[n]).map(n=>({g:J.specie[n].lod[2],k:K[n]})),MAXI.ombre),omMat,gente.F.sO,c=>c.far>50&&c.far!==80);
  // ---------------------------------------------------------------- terreno e ostacoli
  let sem=1525; const Rn=()=>(sem=sem*48271%2147483647)/2147483647, tra=(a,b)=>a+(b-a)*Rn(), uno=L=>L[Math.floor(Rn()*L.length)];
  const vietato=(x,z,y)=>!!gente.sgombra?.(x,z)||gente.chiesa(x,y+.5,z);
  // il punto e' buono se centro, muso e coda stanno al largo dai muri e il suolo non fa salti
  function libero(a,x,z,d){ const c=P.largo(x,z); if(c<a.rm) return false; const sx=Math.sin(d)*a.lun, sz=Math.cos(d)*a.lun; if(P.largo(x+sx,z+sz)<.1||P.largo(x-sx,z-sz)<.1) return false; const q=P.quota(x,z); return q!==null&&Math.abs(q-a.y)<.3&&!vietato(x,z,q); }
  const aperto=(x,z,r,m=.3)=>{ const y=P.quota(x,z); if(y===null) return false; for(let i=0;i<8;i++){ const a=i*PI/4, u=x+Math.sin(a)*r, v=z+Math.cos(a)*r, q=P.quota(u,v); if(q===null||Math.abs(q-y)>.45||P.largo(u,v)<m) return false; } return true; };
  // una via diritta senza muri, per mete vicine
  const diritta=(a,x,z)=>{ const L=Math.hypot(x-a.x,z-a.z), n=Math.ceil(L/.25); let y=a.y; for(let i=1;i<=n;i++){ const u=a.x+(x-a.x)*i/n, v=a.z+(z-a.z)*i/n, q=P.quota(u,v); if(q===null||Math.abs(q-y)>.3||P.largo(u,v)<a.rm) return false; y=q; } return true; };
  // ---------------------------------------------------------------- chi c'e' intorno: persone, chi gioca, altri animali
  const G=new Map(), ch=(x,z)=>Math.floor(x/2)*4096+Math.floor(z/2), corpi=[], prima=new Map();
  function metti(c){ const k=ch(c.x,c.z); (G.get(k)||G.set(k,[]).get(k)).push(c); }
  function attorno(a,f){ const i=Math.floor(a.x/2), j=Math.floor(a.z/2); for(let u=i-1;u<=i+1;u++) for(let v=j-1;v<=j+1;v++){ const L=G.get(u*4096+v); if(L) for(const c of L) if(c.a!==a&&Math.abs(c.y-a.y)<1.3) f(c); } }
  let nC=0; function corpo(){ return corpi[nC++]??(corpi[nC-1]={x:0,y:0,z:0,vx:0,vz:0,r:0,a:null}); }
  function raduna(c,dt){ G.clear(); nC=0; const agg=(o,r)=>{ if(Math.abs(o.x-c.x)>75||Math.abs(o.z-c.z)>75) return; const q=corpo(); let p=prima.get(o); if(!p) prima.set(o,p={x:o.x,z:o.z,vx:0,vz:0}); if(dt>0){ const vx=(o.x-p.x)/dt, vz=(o.z-p.z)/dt; if(Math.hypot(vx,vz)<9){ p.vx=vx; p.vz=vz; } p.x=o.x; p.z=o.z; } q.x=o.x; q.y=o.y; q.z=o.z; q.vx=p.vx; q.vz=p.vz; q.r=r; q.a=null; metti(q); };
    for(const g of gente.G) if(!g.spento&&g.vis) agg(g,.27); for(const g of gente.FISSI) if(g.vis) agg(g,.3); agg(eroe.pos,.3); }
  // la distanza libera piu' piccola da una persona, se l'animale stesse in (x,z)
  let vicinoP=null; function spazio(a,x,z,soloPersone){ let m=9; vicinoP=null; attorno(a,c=>{ if(soloPersone&&c.a) return; const d=Math.hypot(x-c.x,z-c.z)-c.r-a.r; if(d<m){ m=d; vicinoP=c; } }); return m; }
  // ---------------------------------------------------------------- gli animali
  const lista=[], nasce=(sp,x,z,o)=>{ const I=J.specie[sp], c=sp==='cane', a={sp,k:K[sp],x,z,y:P.quota(x,z)??0,d:Rn()*PI2,v:0,vt:0,tx:x,tz:z,via:null,i:0,stato:'fermo',t:Rn()*3,clip:c?'fermo':'ferma',f:Rn()*2,pc:null,pf:0,bl:0,pitch:0,roll:0,cielo:.6,blocco:0,dist:999,home:{x,z},fase:lista.length,
      forma:c?lista.filter(q=>q.sp==='cane').length%3:0,s:tra(.9,1.08),strato:Math.floor(Rn()*I.mantelli.length),orecchie:0,coda:0,seq:null,...o};
    // i cani: fra 40 e 56 cm al garrese; la forma decide orecchie, coda e corporatura, e con la lunghezza delle zampe il passo
    if(c){ const F=I.forme[a.forma]; a.s=tra(.40,.56)/F.garrese; a.vk=F.k*a.s; a.orecchie=a.forma===1?1:0; a.coda=a.forma===2?1:0; }
    a.r=c?.55*a.s:.15; a.rm=c?.25:.17; a.lun=c?.8*a.s:.17; a.a=a; lista.push(a); return a; };
  // cani: mezzi dalle piazze, gli altri dagli usci sparsi per la citta'
  if(cane){ const n=piena?12:leggera?8:10, piazze=[[80,-333],[62.5,-457],[171,-284],[-20,-27],[98,-343]]; for(let i=0,t=0;i<n&&t<600;t++){ const p=i<piazze.length?{x:piazze[i][0]+tra(-7,7),z:piazze[i][1]+tra(-7,7)}:uno(gente.porte), q=P.vicina(p.x,p.z,8,24); if(!q||lista.some(a=>Math.hypot(a.x-q[0],a.z-q[1])<(i<5?6:40))||(P.quota(q[0],q[1])??0)<.8||vietato(q[0],q[1],P.quota(q[0],q[1])??0)) continue; const a=nasce('cane',q[0],q[1]); a.strato=i%cane.mantelli.length; i++; } }
  // gruppi di galline: cortili, orti, vicoli larghi e bordi delle piazze, vicino a una casa
  const gruppi=[]; for(let t=0;t<60000&&gruppi.length<46;t++){ const x=tra(-200,440), z=tra(-690,20), w=P.largo(x,z), q=P.quota(x,z); if(w<.9||w>3.4||q===null||q<1.2||vietato(x,z,q)||!aperto(x,z,1,.4)) continue; if(gruppi.some(g=>Math.hypot(g.x-x,g.z-z)<30)||!gente.porte.some(p=>Math.abs(p.x-x)+Math.abs(p.z-z)<17)) continue;
    const g={x,z,y:q}; gruppi.push(g); const pochi=3+Math.floor(Rn()*4), manto=Math.floor(Rn()*3); let fatte=0; for(let k=0;k<40&&fatte<pochi;k++){ const u=x+tra(-1.7,1.7), v=z+tra(-1.7,1.7), y=P.quota(u,v); if(y===null||Math.abs(y-q)>.4||P.largo(u,v)<.3||lista.some(a=>Math.hypot(a.x-u,a.z-v)<.45)) continue; const a=nasce('gallina',u,v,{home:g}); if(Rn()<.5) a.strato=manto; fatte++; }
    if(Rn()<.3&&P.largo(x,z)>.5) nasce('gallo',x+.2,z,{home:g}); }
  // ---------------------------------------------------------------- comportamento
  // un cane non salta da in piedi a sdraiato: siede, si corica, e al contrario quando si rialza
  const LIVELLO={seduto:1,siede:1,sdraiato:2,corica:2};
  const posa_=(a,c,fase)=>{ if(a.clip===c) return; a.vf=1; const I=J.specie[a.sp].clips, vecchio=a.clip; a.pc=vecchio; a.pf=a.f; a.bl=1; a.clip=c; a.f=fase??(I[c].velocita&&I[vecchio].velocita?a.f/I[vecchio].durata*I[c].durata:0); };
  function cambia(a,c,fase){ if(a.sp==='cane'){ const meta_=a.seq?a.seq.fine:a.clip; if(meta_===c) return; const da=LIVELLO[meta_]||0, v=LIVELLO[c]||0; if(da!==v){ const p=[]; if(v>da){ if(da<1) p.push(['siede',1]); if(v>1) p.push(['corica',1]); } else { if(da>1) p.push(['corica',-1]); if(v<1) p.push(['siede',-1]); } a.seq={p,fine:c}; passa(a); return; } a.seq=null; } posa_(a,c,fase); }
  function passa(a){ const [c,verso_]=a.seq.p.shift(); posa_(a,c,verso_>0?0:J.specie[a.sp].clips[c].durata-.001); a.vf=verso_; }
  const fermati=(a,stato,clip,t)=>{ a.stato=stato; a.vt=0; a.via=null; a.t=t; cambia(a,clip); };
  const inPiedi=a=>!a.seq&&!LIVELLO[a.clip];
  const verso=(a,x,z,v,stato)=>{ a.tx=x; a.tz=z; a.vt=v; a.stato=stato; a.via=null; a.blocco=0; };
  // scappa (o si scosta): fra le direzioni che si allontanano dal pericolo la piu' libera
  function scosta(a,px,pz,v,L){ const via=Math.atan2(a.x-px,a.z-pz); for(const k of [1,.55,.3]) for(const s of [0,.5,-.5,1,-1,1.6,-1.6,2.3,-2.3]){ const d=via+s+(Rn()-.5)*.25, l=L*k, x=a.x+Math.sin(d)*l, z=a.z+Math.cos(d)*l; if(diritta(a,x,z)){ verso(a,x,z,v,'scansa'); a.t=l/v+.3; return true; } } a.t=.3; return false; }
  const sole=new THREE.Vector3(), da=new THREE.Vector3(), alSole=(x,y,z)=>uni.uSoleDir.value.y>.05&&!lancia(da.set(x,y+.35,z),sole.copy(uni.uSoleDir.value),45);
  function meta(a){ // una nuova meta: un uscio o un angolo non lontano, per le vie dei passanti
    for(let i=0;i<12;i++){ const p=uno(gente.porte), D=Math.hypot(p.x-a.x,p.z-a.z); if(D<12||D>75||Math.hypot(p.x-a.home.x,p.z-a.home.z)>130) continue; const q=P.vicina(p.x+tra(-3,3),p.z+tra(-3,3),6,22); if(!q||Math.abs((P.quota(q[0],q[1])??99)-a.y)>12) continue;
      a.stato='chiede'; a.t=8; const id=a.id=(a.id||0)+1; P.chiedi(a.x,a.z,q[0],q[1],v=>{ if(a.id!==id||a.stato!=='chiede') return; if(!v||v.length<4){ fermati(a,'sosta','fermo',tra(1,3)); return; } a.via=v; a.i=1; a.tx=v[2]; a.tz=v[3]; a.vt=Rn()<.3?tra(1.25,1.7):tra(.45,.7); a.stato='vai'; a.t=90; a.blocco=0; }); return; }
    const d=Rn()*PI2, x=a.x+Math.sin(d)*tra(2,6), z=a.z+Math.cos(d)*tra(2,6); if(diritta(a,x,z)){ verso(a,x,z,.55,'vai'); a.t=15; } else fermati(a,'sosta','fermo',tra(1,3)); }
  function sosta(a){ const r=Rn(); if(r<.30){ // annusa camminando piano, naso a terra
      for(let i=0;i<8;i++){ const d=a.d+tra(-1.4,1.4), L=tra(.8,2.4), x=a.x+Math.sin(d)*L, z=a.z+Math.cos(d)*L; if(diritta(a,x,z)){ const v=1.01*a.vk*tra(.7,1); verso(a,x,z,v,'fiuta'); a.t=L/v+1; return; } } fermati(a,'sosta','fermo',tra(2,5)); }
    else if(r<.46) fermati(a,'sosta','seduto',tra(8,22));
    else if(r<.62&&aperto(a.x,a.z,.7,.25)){ if(alSole(a.x,a.y,a.z)){ for(let i=0;i<10;i++){ const x=a.x+tra(-6,6), z=a.z+tra(-6,6), y=P.quota(x,z); if(y!==null&&aperto(x,z,.7,.25)&&diritta(a,x,z)&&!alSole(x,y,z)){ verso(a,x,z,.6,'ombra'); a.t=18; return; } } fermati(a,'sosta','seduto',tra(6,14)); } else fermati(a,'sosta','sdraiato',tra(20,55)); }
    else if(r<.70) fermati(a,'sosta','scrolla',J.specie.cane.clips.scrolla.durata); else if(r<.80) fermati(a,'sosta','fermo',tra(2,6)); else meta(a); }
  function pensaCane(a,dt){ a.t-=dt; a.cd=(a.cd||0)-dt; const ex=eroe.pos.x-a.x, ez=eroe.pos.z-a.z, De=Math.hypot(ex,ez), qui=Math.abs(eroe.pos.y-a.y)<1.3, ve=eroe.velo||0;
    // gli si corre addosso: si scansa trottando
    if(qui&&ve>3.3&&De<4&&a.stato!=='scansa'&&!a.amico){ if(scosta(a,eroe.pos.x,eroe.pos.z,1.9,tra(3,5))) a.cd=25; return; }
    if(a.stato==='viene'||a.stato==='coccole'){ if(a.t<0||!qui||De>5){ fermati(a,'sosta','fermo',1); return; } const d=.74+.25*a.s; if(a.stato==='viene'&&De>d+.12&&inPiedi(a)){ a.tx=a.x+ex*(1-d/De); a.tz=a.z+ez*(1-d/De); a.vt=.8; return; } if(a.stato==='viene'&&inPiedi(a)) a.stato='coccole'; a.vt=0; if(inPiedi(a)&&a.v<.05) cambia(a,'scodinzola'); else if(LIVELLO[a.clip]) cambia(a,'fermo'); const giro=Math.atan2(ex,ez)+a.gira; a.d+=lim(ang(giro-a.d),-dt*2.2,dt*2.2); return; }
    if(a.stato==='segui'){ a.fino-=dt; if(a.fino<0||De>22||!qui&&De<9){ a.amico=false; a.cd=tra(60,120); meta(a); return; } const yaw=eroe.yaw, bx=eroe.pos.x+Math.sin(yaw)*1.7+Math.cos(yaw)*.7*(a.fase&1?1:-1), bz=eroe.pos.z+Math.cos(yaw)*1.7-Math.sin(yaw)*.7*(a.fase&1?1:-1);
      if(De<2.1){ a.vt=0; if(ve<.3){ a.fermoT=(a.fermoT||0)+dt; cambia(a,a.fermoT>7?'seduto':a.fermoT>1.5?'scodinzola':'fermo'); a.d+=lim(ang(Math.atan2(ex,ez)-a.d),-dt*1.5,dt*1.5); } } else { a.fermoT=0; a.tx=De<9&&diritta(a,eroe.pos.x,eroe.pos.z)?bx:eroe.pos.x; a.tz=a.tx===bx?bz:eroe.pos.z; a.vt=a.amico?lim(ve+(De-3)*.5,.6,5):De>5?1.9:lim(ve,.45,1.3); } return; }
    if(qui&&De<6&&De>2&&ve>.5&&ve<3&&a.cd<0&&(a.stato==='vai'||a.stato==='sosta')&&inPiedi(a)&&Rn()<dt*.06){ a.stato='segui'; a.via=null; a.fino=tra(12,30); a.fermoT=0; return; }
    if(a.stato==='vai'){ if(a.t<0) meta(a); }
    else if(a.stato==='fiuta'){ if(a.t<0) fermati(a,'sosta','fermo',tra(.5,3)); }
    else if(a.stato==='ombra'){ if(a.t<0) fermati(a,'sosta','sdraiato',tra(20,55)); }
    else if(a.stato==='scansa'){ if(a.t<0&&a.amico){ a.stato='segui'; a.t=0; } else if(a.t<0) fermati(a,'sosta','fermo',tra(1,3)); }
    else if(a.stato==='chiede'){ if(a.t<0) fermati(a,'sosta','fermo',1); }
    else if(a.stato==='fermo'||a.stato==='sosta'){ if(a.clip==='fermo'&&qui&&De<3&&ve<.3) cambia(a,'scodinzola'); if(a.t<0){ if(LIVELLO[a.clip]||a.seq){ fermati(a,'alza','fermo',a.clip==='sdraiato'?7:4); } else sosta(a); } }
    else if(a.stato==='alza'&&(a.t<0||inPiedi(a))) meta(a); }
  function pensaPollo(a,dt){ a.t-=dt; const ex=eroe.pos.x-a.x, ez=eroe.pos.z-a.z, De=Math.hypot(ex,ez), qui=Math.abs(eroe.pos.y-a.y)<1.3, ve=eroe.velo||0;
    if(qui&&ve>2.6&&De<(a.pavida??=tra(3.6,6))&&a.stato!=='fuga'){ if(scosta(a,eroe.pos.x,eroe.pos.z,tra(2.3,3),tra(3.2,5.5))){ a.stato='fuga'; a.ali=tra(.35,.8); a.t+=a.ali; cambia(a,'ali'); } return; }
    if(a.stato==='salto'){ const u=.6-a.t; if(u>2/30&&u<16/30){ const l=a.lato*dt*.8, x=a.x+Math.cos(a.d)*l, z=a.z-Math.sin(a.d)*l; if(libero(a,x,z,a.d)&&spazio(a,x,z)>0){ a.x=x; a.z=z; } } if(a.t<0) fermati(a,'sosta','ferma',tra(.5,2)); return; }
    if(qui&&De<1.15&&ve>.4&&a.stato!=='fuga'&&a.stato!=='scansa'){ if(Rn()<.25){ fermati(a,'salto','salto_laterale',.6); a.f=0; a.lato=ex*Math.cos(a.d)-ez*Math.sin(a.d)>0?-1:1; } else scosta(a,eroe.pos.x,eroe.pos.z,.9,.9); return; }
    if(a.stato==='fuga'){ a.ali-=dt; if(a.t<0) fermati(a,'sosta','ferma',tra(1,2.5)); return; }
    if(a.t>0) return; if(a.stato==='passo'||a.stato==='scansa'){ fermati(a,'sosta',Rn()<.6?'becca':'ferma',tra(1.2,4)); return; }
    const h=a.home, lontano=Math.hypot(a.x-h.x,a.z-h.z)>2.4, r=Rn();
    if(!lontano&&r<.34) fermati(a,'sosta','becca',tra(1.2,4.8)); else if(!lontano&&r<.46) fermati(a,'sosta','raspa',tra(2,4)); else if(!lontano&&r<.60) fermati(a,'sosta','ferma',tra(1,4)); else if(a.sp==='gallo'&&r<.68) fermati(a,'sosta','canta',2.5);
    else { for(let i=0;i<8;i++){ const x=lontano?h.x+tra(-1,1):a.x+tra(-1.3,1.3), z=lontano?h.z+tra(-1,1):a.z+tra(-1.3,1.3); if((lontano||Math.hypot(x-h.x,z-h.z)<2.4)&&diritta(a,x,z)){ const L=Math.hypot(x-a.x,z-a.z); verso(a,x,z,.35,'passo'); a.t=L/.35+.5; return; } }
      if(lontano){ const id=a.id=(a.id||0)+1; a.stato='chiede'; a.t=4; P.chiedi(a.x,a.z,h.x,h.z,v=>{ if(a.id!==id||a.stato!=='chiede'||!v||v.length<4) return; a.via=v; a.i=1; a.tx=v[2]; a.tz=v[3]; a.vt=.55; a.stato='passo'; a.t=30; }); } else fermati(a,'sosta','ferma',1.5); } }
  const GIRI=[0,.45,-.45,.9,-.9,1.5,-1.5,2.2,-2.2];
  function muovi(a,dt){ const c=a.sp==='cane';
    // le persone non guardano dove mettono i piedi: si tolgono gli animali
    let s=spazio(a,a.x,a.z,true), urgente=null; if(vicinoP&&a.stato!=='coccole'&&a.stato!=='viene'){ const q=vicinoP, t=c?.55:.35, sp=spazio(a,a.x-q.vx*t,a.z-q.vz*t,true); if(Math.min(s,sp)<(c?.45:.22)&&(Math.hypot(q.vx,q.vz)>.15||s<.05)){ s=spazio(a,a.x,a.z,true); urgente=q; } }
    if(urgente){ // via dalla sua strada: di lato e indietro, subito
      const q=urgente, vp=Math.hypot(q.vx,q.vz); let px=a.x-q.x, pz=a.z-q.z; if(vp>.2){ const lato=px*q.vz-pz*q.vx>=0?1:-1; px=px*.6+q.vz/vp*lato*.8; pz=pz*.6-q.vx/vp*lato*.8; }
      const base=Math.atan2(px,pz); if(a.stato!=='fuga'){ a.stato='scansa'; a.via=null; a.t=.7; } let dir=null; for(const g of GIRI){ const d=base+g; if(libero(a,a.x+Math.sin(d)*.3,a.z+Math.cos(d)*.3,d)){ dir=d; break; } }
      if(dir!==null){ a.vt=c?(s<.1?1.9:.9):(s<.08?2:.8); a.tx=a.x+Math.sin(dir)*1.2; a.tz=a.z+Math.cos(dir)*1.2; } else a.vt=0; }
    // prima di muoversi un cane seduto o coricato finisce di rialzarsi
    let vt=a.vt; if(a.stato==='fuga'&&a.ali>0) vt=0; if(c&&!inPiedi(a)&&a.vt>0){ cambia(a,'fermo'); if(!urgente) vt=0; else { a.seq=null; posa_(a,'fermo'); } }
    let dx=a.tx-a.x, dz=a.tz-a.z, L=Math.hypot(dx,dz);
    if(vt>0){ if(a.via){ const n=a.via.length/2; if(L<.6&&a.i<n-1){ a.i++; a.tx=a.via[a.i*2]; a.tz=a.via[a.i*2+1]; dx=a.tx-a.x; dz=a.tz-a.z; L=Math.hypot(dx,dz); } else if(L<.15){ a.vt=vt=0; a.via=null; a.t=0; } }
      else if(L<(a.stato==='segui'?.5:.1)){ vt=0; if(a.stato!=='segui'){ a.vt=0; a.t=Math.min(a.t,0); } } }
    let e=0, v=0; if(vt>0){ const voglio=Math.atan2(dx,dz); e=ang(voglio-a.d);
      const w=(c?(vt>1.8?4.2:2.6):7)*dt; a.d+=lim(e,-w,w); v=vt*Math.max(.12,1-Math.abs(e)*(c?.6:.4)); if(!c&&Math.abs(e)>1.2) v=0; else if(Math.abs(e)>2.2) v=.25; }
    // accelera e frena con un poco di inerzia
    a.v+=lim(v-a.v,-dt*(c?7:12),dt*(c?4:9)); if(a.v<.02&&v===0) a.v=0;
    if(a.v>0){ const st=Math.min(a.v*dt,Math.max(L,.02)); let fatto=false; for(const g of GIRI){ if(Math.abs(g)>1.6&&!urgente) break; const d=a.d+g, x=a.x+Math.sin(d)*st, z=a.z+Math.cos(d)*st; if(!libero(a,x,z,d)&&!(P.largo(a.x,a.z)<a.rm&&P.largo(x,z)>P.largo(a.x,a.z))) continue;
          const ora=spazio(a,a.x,a.z), dopo=spazio(a,x,z); if(dopo<0&&dopo<ora-1e-4) continue;
          // non si attraversa nessuno, chi gioca compreso
          if(g){ a.d+=lim(g,-dt*8,dt*8); const d2=a.d, x2=a.x+Math.sin(d2)*st, z2=a.z+Math.cos(d2)*st; if(libero(a,x2,z2,d2)&&!(spazio(a,x2,z2)<0&&spazio(a,x2,z2)<ora)){ a.x=x2; a.z=z2; } else { a.d=d; a.x=x; a.z=z; } } else { a.x=x; a.z=z; } fatto=true; break; }
      if(!fatto){ a.v=0; a.blocco+=dt; } else a.blocco=Math.max(0,a.blocco-dt*.3); } else if(vt>0) a.blocco+=dt*.3;
    if(a.blocco>1){ a.blocco=0; if(c) meta(a); else fermati(a,'sosta','ferma',1); }
    // l'andatura segue la velocita' vera
    if(a.stato==='fuga'&&a.ali>0||a.stato==='salto') return; const vv_=a.v;
    if(vv_>.04){ if(c){ const sc=vv_/a.vk; cambia(a,a.stato==='fiuta'?'annusa':sc<1.8?'passo':sc<4.4?'trotto':'galoppo'); } else cambia(a,vv_>.8?'corsa':'passo'); }
    else if((J.specie[a.sp].clips[a.clip].velocita||a.clip==='ali')&&inPiedi(a)) cambia(a,c?'fermo':'ferma'); }
  function anima(a,dt){ const I=J.specie[a.sp].clips, m=I[a.clip];
    if(a.seq){ a.f+=dt*a.vf*1.15; if(a.f<0||a.f>=m.durata){ a.f=lim(a.f,0,m.durata-.001); if(a.seq.p.length) passa(a); else { const fine=a.seq.fine; a.seq=null; posa_(a,fine); } } }
    else { a.f+=m.velocita?a.v*dt/(m.velocita*(a.vk??a.s)):dt; a.f=m.cicla===0?Math.min(a.f,m.durata-.001):a.f%m.durata; }
    if(a.bl>0){ a.bl=Math.max(0,a.bl-dt*(LIVELLO[a.clip]||LIVELLO[a.pc]?3:6)); const q=I[a.pc]; if(!q.velocita&&q.cicla!==0) a.pf=(a.pf+dt)%q.durata; } }
  function terreno(a,dt){ const y=P.quota(a.x,a.z); if(y===null) return; const c=a.sp==='cane', L=c?.65*a.s:.12, sx=Math.sin(a.d)*L, sz=Math.cos(a.d)*L, q=(u,v)=>{ const h=P.quota(u,v); return h===null||Math.abs(h-y)>.45?y:h; }, av=q(a.x+sx,a.z+sz), di=q(a.x-sx,a.z-sz), dx_=q(a.x-sz*.5,a.z+sx*.5), sn=q(a.x+sz*.5,a.z-sx*.5);
    const k=Math.min(1,dt*10); a.y+=((av+di+2*y)/4-a.y)*(Math.abs(y-a.y)>.8?1:k); a.pitch+=(lim(Math.atan2(av-di,2*L),-.5,.5)-a.pitch)*k; a.roll+=(c?lim(Math.atan2(dx_-sn,L),-.12,.12)-a.roll:-a.roll)*k; }
  // ---------------------------------------------------------------- ogni fotogramma
  const fr=new THREE.Frustum(), mm=new THREE.Matrix4(), sf=new THREE.Sphere(), luce=[0,0,0,0]; let conto=0;
  function scrivi(me,a){ const k=me.userData.n; if(k>=me.geometry.attributes.iPos.count) return; const g=me.geometry.attributes, i=k*4, I=J.specie[a.sp].clips, m=I[a.clip], c=a.sp==='cane', riga=q=>c?q.righe[a.forma]:q.riga; let p=g.iPos.array; p[i]=a.x; p[i+1]=a.y; p[i+2]=a.z; p[i+3]=a.d;
    p=g.iAn.array; p[i]=riga(m)+Math.min(m.n-.001,a.f*(m.fps??J.fps)); if(a.bl>0){ const q=I[a.pc]; p[i+1]=riga(q)+Math.min(q.n-.001,a.pf*(q.fps??J.fps)); p[i+2]=a.bl*a.bl*(3-2*a.bl); } else { p[i+1]=p[i]; p[i+2]=0; } p[i+3]=a.k;
    p=g.iVa.array; p[i]=a.s; p[i+1]=a.strato; p[i+2]=a.orecchie; p[i+3]=a.coda; p=g.iPo.array; p[i]=a.pitch; p[i+1]=a.roll; p[i+2]=0; p[i+3]=a.cielo; me.userData.n++; }
  const chiudi=me=>{ const n=me.userData.n; me.visible=n>0; if(!n) return; for(const k of ['iPos','iAn','iVa','iPo']){ const a=me.geometry.attributes[k]; a.clearUpdateRanges(); a.addUpdateRange(0,n*4); a.needsUpdate=true; } };
  const tutte=[...(reti.cani||[]),...reti.polli,ombra], LODS={cane:[9,22],gallina:[5,13],gallo:[5,13]};
  const A={lista,gruppi,
    // chi gioca lo accarezza: si avvicina, si mette un poco di fianco e sta li'; poi gli va dietro per un poco
    chiama(a){ a.stato='viene'; a.via=null; a.id=(a.id||0)+1; a.t=9; a.gira=(a.fase&1?1:-1)*.55; },
    saluta(a){ if(a.stato!=='viene'&&a.stato!=='coccole') return; a.stato='segui'; a.amico=true; a.via=null; a.t=0; a.fino=tra(14,24); a.fermoT=0; },
   reti:tutte,info:J,attivi:0,disegnati:0,
    aggiorna(dt){ radice.visible=true; conto++; cam.updateMatrixWorld(); fr.setFromProjectionMatrix(mm.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse)); const c=eroe.pos, cp=cam.position; uY0.value=c.y; dt=Math.min(dt,.05);
      raduna(c,dt); const vivi=[]; for(const a of lista){ const d=Math.hypot(a.x-c.x,a.z-c.z); a.dist=Math.hypot(a.x-cp.x,a.y+.3-cp.y,a.z-cp.z); if(d<70||a.dist<65){ vivi.push(a); a.a=a; a.vx=Math.sin(a.d)*a.v; a.vz=Math.cos(a.d)*a.v; metti(a); } }
      if(dt>0) for(const a of vivi){ (a.sp==='cane'?pensaCane:pensaPollo)(a,dt); muovi(a,dt); anima(a,dt); terreno(a,dt); }
      for(const me of tutte) me.userData.n=0; const rag=(gente.F.raggio||24)+2, cen=gente.F.centro||c, sc=gente.scena; let n=0;
      for(const a of vivi){ if(a.dist>60) continue; if(sc){ const ux=sc.x-cp.x, uz=sc.z-cp.z, l=ux*ux+uz*uz||1, k=lim(((a.x-cp.x)*ux+(a.z-cp.z)*uz)/l,0,1); if(Math.hypot(a.x-cp.x-ux*k,a.z-cp.z-uz*k)<.6) continue; }
        if(Math.hypot(a.x-cen.x,a.z-cen.z)<rag) scrivi(ombra,a); sf.center.set(a.x,a.y+.3,a.z); sf.radius=.9; if(!fr.intersectsSphere(sf)) continue;
        if(((conto+a.fase)&15)===0||!a.lu){ gente.lume(a.x,a.y+.4,a.z,luce); a.lu=1; a.cieloT=luce[0]; } a.cielo+=((a.cieloT??.6)-a.cielo)*.1; const l=LODS[a.sp], liv=a.dist<l[0]&&!leggera?0:a.dist<l[1]?1:2; scrivi((a.sp==='cane'?reti.cani:reti.polli)[liv],a); n++; }
      for(const me of tutte) chiudi(me); A.attivi=vivi.length; A.disegnati=n; },
    // un giro con tutto dentro a grandezza zero: i programmi si preparano senza fermare il gioco
    async prepara(){ for(const me of tutte){ me.visible=true; me.geometry.instanceCount=1; } radice.visible=true; const p=[compila(radice),compila(ombra)]; radice.visible=false; for(const me of tutte) me.visible=false; await Promise.all(p); },
    mostra(v){ radice.visible=v; if(!v) for(const me of tutte){ me.visible=false; me.userData.n=0; } prima.clear(); } };
  return A; }
