// Quello che si muove nell'aria: polvere nei raggi della cattedrale, foschia bassa sul mare all'alba e al tramonto, spruzzi sugli scogli, gabbiani.
// Tutto e' calcolato dalla scheda video a partire dal tempo: nessun file da scaricare, quasi nessuna memoria.
import * as THREE from 'three'; import { Effect, EffectPass, EffectAttribute } from 'postprocessing';
import { uni } from './materiali.js'; import { uD, raggiDi } from './duomo.js'; import { leggera, piena } from './qualita.js';
const NR=20, caso=(()=>{ let a=1525; return ()=>{ a=(a*16807)%2147483647; return a/2147483647; }; })();
const uPx={value:900};      // pixel per metro alla distanza di un metro

// ---------------------------------------------------------------- polvere: ogni granello nasce dentro un raggio di sole e ci resta, fuori dai raggi non esiste
function polvere(S){
  const n=piena?14000:leggera?4000:9000, p=new Float32Array(n*3), s=new Float32Array(n*3); for(let i=0;i<n*3;i++) p[i]=caso(); for(let i=0;i<n;i++){ s[i*3]=caso(); s[i*3+1]=caso(); s[i*3+2]=i%NR; }
  const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.BufferAttribute(p,3)); g.setAttribute('seme',new THREE.BufferAttribute(s,3));
  const u={uT:uni.uTempo,uPx,uQ:{value:0},uN:{value:1},uM:{value:Array.from({length:NR},()=>new THREE.Matrix4())},uC:{value:Array.from({length:NR},()=>new THREE.Color(0,0,0))}};
  const o=new THREE.Points(g,new THREE.ShaderMaterial({uniforms:u,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,vertexShader:`
   attribute vec3 seme; uniform float uT,uPx,uQ; uniform float uN; uniform mat4 uM[${NR}]; uniform vec3 uC[${NR}]; varying vec3 vC;
   void main(){ int i=int(mod(seme.z,uN)+.5); mat4 M=uM[i]; vec3 dim=vec3(length(M[0].xyz),length(M[1].xyz),length(M[2].xyz));   // da coordinate del raggio a metri
    vec3 q=fract(position+vec3(uT*.012*(seme.x-.4),.03*sin(uT*.13+seme.y*40.),uT*(.010+.020*seme.y))/dim*vec3(1.,1.,1.)+vec3(.06*sin(uT*.10+seme.x*40.),.05*sin(uT*.08+seme.y*31.),0.));
    vec2 e=smoothstep(vec2(0.),vec2(.16),.5-abs(q.xy-.5)); float bordi=e.x*e.y*smoothstep(0.,.04,q.z)*smoothstep(1.,.90,q.z);
    vec4 v=viewMatrix*(M*vec4(q.xy-.5,q.z,1.)); float dist=-v.z, mm=mix(.0034,.0115,seme.y*seme.y*seme.y), px=mm*uPx/max(dist,.1), P=clamp(px,2.4,7.), luccica=.5+.5*sin(uT*(.6+seme.x*1.5)+seme.y*60.);
    vC=uC[i]*uQ*bordi*smoothstep(.5,1.5,dist)*smoothstep(38.,16.,dist)*(.15+.85*luccica*luccica)*min(1.,px*px/(P*P)*2.5);
    gl_PointSize=P; gl_Position=dist>.3&&dot(vC,vec3(1.))>.0008?projectionMatrix*v:vec4(2.,2.,2.,1.); }`,
   fragmentShader:`varying vec3 vC; void main(){ float r=length(gl_PointCoord*2.-1.); gl_FragColor=vec4(vC*smoothstep(1.,.2,r),1.); }`}));
  o.frustumCulled=false; o.visible=false; o.renderOrder=6; S.add(o); let visti=null;
  return { aggiorna(dentro,q){ const r=raggiDi(), L=r?r.children:[]; o.visible=dentro>.02&&L.length>0&&q>0; if(!o.visible) return; u.uQ.value=q*dentro; const n=Math.min(NR,L.length); u.uN.value=n;
      for(let i=0;i<n;i++){ const m=L[i].material.uniforms; if(visti!==r) u.uM.value[i].copy(m.M.value).invert(); u.uC.value[i].copy(m.uC.value).multiplyScalar(26); } visti=r; }, o }; }

// ---------------------------------------------------------------- foschia: banchi bassi sull'acqua, attraversati lungo lo sguardo fino alla prima superficie
class Foschia extends Effect{ constructor(){ super('Foschia',`uniform mat4 uLuce;
   uniform highp sampler2DShadow uMappaSole;
   uniform mat4 uIVP; uniform vec3 uOcchio,uTinta,uSoleC,uSoleD; uniform float uQ,uT; uniform sampler2D uFondale; uniform vec4 uFondBox;
   float c2(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
   float n2(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(c2(i),c2(i+vec2(1,0)),f.x),mix(c2(i+vec2(0,1)),c2(i+vec2(1,1)),f.x),f.y); }
   float mareQ(vec2 p){ vec2 u=(p-uFondBox.xy)/uFondBox.zw; if(u.x<=0.||u.x>=1.||u.y<=0.||u.y>=1.) return p.y>0.||p.x>500.?1.:0.; float t=textureLod(uFondale,u,0.).r*2.-1.; return smoothstep(7.,-1.5,40.*sign(t)*t*t); }
   void mainImage(const in vec4 i,const in vec2 uv,const in float depth,out vec4 o){ o=i; vec4 h=uIVP*vec4(uv*2.-1.,depth*2.-1.,1.); vec3 r=h.xyz/h.w-uOcchio; float l=length(r); r/=l; l=min(l,2600.);
    // Integra soltanto i tratti illuminati del primo piano, fino alla superficie visibile.
    float fase=max(dot(r,uSoleD),0.);
    if(uSoleD.y>.01 && uOcchio.y<65.){
      float tratto=min(90.,l), luce=0.;
      float jitter=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
      vec3 inizio=(uLuce*vec4(uOcchio,1.)).xyz;
      vec3 passo=(uLuce*vec4(r*tratto/12.,0.)).xyz;
      for(int j=0;j<12;j++){
        vec3 q=inizio+passo*(float(j)+jitter);
        if(all(greaterThan(q,vec3(0.))) && all(lessThan(q,vec3(1.))))
          luce+=texture(uMappaSole,q);
      }
      o.rgb+=uSoleC*uQ*(.00016+.00135*pow(fase,6.))*luce*(tratto/12.)*(1.-smoothstep(32.,65.,uOcchio.y));
    }
    const float H=17.; float a=0.,b=l; if(abs(r.y)>1e-5){ float t0=(0.-uOcchio.y)/r.y, t1=(H-uOcchio.y)/r.y; a=max(a,min(t0,t1)); b=min(b,max(t0,t1)); } else if(uOcchio.y>H) return; if(b<=a) return;
    // in altezza ogni tratto e' integrato esatto: niente campioni a caso, che lasciavano un retino fermo sullo schermo sopra i riflessi
    float tau=0., ry=abs(r.y)<1e-4?1e-4:r.y; const int K=PASSI;
    for(int k=0;k<K;k++){ float s0=float(k)/float(K), s1=float(k+1)/float(K), t0=mix(a,b,s0*s0), t1=mix(a,b,s1*s1), dt=t1-t0; vec3 p=uOcchio+r*(t0+t1)*.5; vec2 q=p.xz+vec2(uT*1.1,uT*.5);
      // i banchi piu' fini del tratto valgono la loro media
      float banco=n2(q*.0052)*.62+mix(.5,n2(q*.017+vec2(3.1,uT*.012)),smoothstep(75.,25.,dt))*.26+mix(.5,n2(q*.061-vec2(uT*.03,0.)),smoothstep(18.,6.,dt))*.12, alto=mix(2.2,7.5,n2(q*.0038+7.)), y0=uOcchio.y+ry*t0, y1=uOcchio.y+ry*t1;
      tau+=(.20+.80*smoothstep(.30,.66,banco))*mareQ(p.xz)*max(0.,alto/ry*(exp(-max(y0,0.)/alto)-exp(-max(y1,0.)/alto))); }
    float op=1.-exp(-tau*uQ*.026); op*=.80; float vs=max(dot(r,uSoleD),0.); vec3 c=uTinta+uSoleC*(.035+.10*pow(vs,5.)+.16*pow(vs,40.)); o=vec4(mix(o.rgb,c,op),i.a); }`.replace('PASSI',piena?12:8),
   {attributes:EffectAttribute.DEPTH,uniforms:new Map([['uLuce',new THREE.Uniform(new THREE.Matrix4())],['uMappaSole',new THREE.Uniform(null)],['uIVP',new THREE.Uniform(new THREE.Matrix4())],['uOcchio',new THREE.Uniform(new THREE.Vector3())],['uTinta',new THREE.Uniform(new THREE.Color())],['uSoleC',new THREE.Uniform(new THREE.Color())],['uSoleD',new THREE.Uniform(new THREE.Vector3())],['uQ',new THREE.Uniform(0)],['uT',new THREE.Uniform(0)],['uFondale',new THREE.Uniform(null)],['uFondBox',new THREE.Uniform(new THREE.Vector4())]])}); } }
const SS=THREE.MathUtils.smoothstep;
// piena all'alba, sciolta a meta' mattina, un velo verso sera
export const quantaFoschia=ora=>Math.max(1-SS(ora,7.1,9.6),.55*SS(ora,17.9,19.2));

// ---------------------------------------------------------------- spruzzi: dove il mare aperto batte su una riva ripida
function battute(){ const t=uni.uQuota.value, b=uni.uQuotaBox.value; if(!t) return []; const W=b.z, D=t.image.data, q=(x,z)=>x<0||z<0||x>=W||z>=b.w?0:THREE.DataUtils.fromHalfFloat(D[z*W+x]), L=[];
  for(let z=12;z<b.w-12;z+=2) for(let x=12;x<W-12;x+=2){ if(q(x,z)>.25) continue; let gx=0,gz=0,alto=0,terra=false; for(let k=0;k<16;k++){ const a=k*Math.PI/8, c=Math.cos(a), s=Math.sin(a); if(q(Math.round(x+c*3),Math.round(z+s*3))>.6) terra=true; const h=Math.min(14,Math.max(0,q(Math.round(x+c*9),Math.round(z+s*9)))); alto=Math.max(alto,h); gx+=c*h; gz+=s*h; }
    if(!terra||alto<7) continue; const m=Math.hypot(gx,gz); if(m<4) continue; const X=x+b.x, Z=z+b.y; if(Math.hypot(X-230,(Z+360)*.75)<330&&Z<-215) continue; if(L.some(p=>Math.hypot(p[0]-X,p[1]-Z)<9)) continue; L.push([X,Z,-gx/m,-gz/m]); }
  return L; }
function spruzzi(S){ const B=battute(); if(!B.length) return null; const K=piena?260:140, n=B.length*K, base=new Float32Array(n*4), s=new Float32Array(n*4); B.forEach((b,i)=>{ const f=caso(), T=5+4*caso(); for(let k=0;k<K;k++){ const j=(i*K+k)*4; base.set(b,j); s.set([f*T,T,caso(),caso()],j); } });
  const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(n*3).map(()=>caso()),3)); g.setAttribute('base',new THREE.BufferAttribute(base,4)); g.setAttribute('seme',new THREE.BufferAttribute(s,4));
  const o=new THREE.Points(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{uT:uni.uTempo,uPx,uS:uni.uSoleCol,uA:uni.uAmb,uD:uni.uSoleDir},vertexShader:`
   attribute vec4 base,seme; uniform float uT,uPx; varying float vA;
   float c1(float x){ return fract(sin(x*91.17)*43758.5); }
   void main(){ float giro=floor((uT+seme.x)/seme.y), t=(uT+seme.x)-giro*seme.y-position.z*.35, forza=.35+.65*c1(giro+base.x*.37+base.y*.11), vita=1.1+.8*seme.z; vec2 n=base.zw, k=vec2(-n.y,n.x);
    float velo=step(.72,seme.w); float su=(3.2+6.0*seme.z*seme.z)*forza*mix(1.,.62,velo), fuori=(position.x-.25)*1.9*forza; vec2 q=base.xy+k*(position.y-.5)*(5.+4.*forza)+n*(fuori*max(t,0.)+.9)+k*(position.y-.5)*1.5*max(t,0.)+vec2(.5,.25)*t*t*velo;
    float y=.1+su*t-4.4*t*t*mix(1.,.42,velo); vec4 v=viewMatrix*vec4(q.x,y,q.y,1.); float d=max(.1,-v.z), m=mix(.045+.13*seme.w,.55+1.1*clamp(t,0.,2.),velo), px=m*uPx/d;
    vA=t<0.||t>vita||y<-.2||forza<.45?0.:mix(.95,.16,velo)*smoothstep(0.,.10,t)*pow(1.-t/vita,1.2)*smoothstep(650.,260.,d)*min(1.,px/1.4); gl_PointSize=clamp(px,1.4,190.); gl_Position=vA>.004?projectionMatrix*v:vec4(2.,2.,2.,1.); }`,
   fragmentShader:`uniform vec3 uS,uA,uD; varying float vA; void main(){ float r=length(gl_PointCoord*2.-1.); float a=vA*smoothstep(1.,.35,r); if(a<.003) discard; gl_FragColor=vec4((uS*max(uD.y,.25)+uA)*.30,a); }`}));
  o.frustumCulled=false; o.renderOrder=5; S.add(o); return {o,n:B.length}; }

// ---------------------------------------------------------------- gabbiani: volteggiano larghi, planano e battono le ali a tratti
function gabbiani(S){ const V=[], I=[], tri=(...q)=>{ for(const v of q){ I.push(V.length/3); V.push(...v); } };      // x = apertura (-1..1), y = quota del corpo, z = lunghezza (avanti negativo)
  for(const e of [-1,1]){ const a=[0,0,-.16],b=[0,0,.13],c=[.45*e,0,-.23],d=[.45*e,0,.02],f=[1*e,0,.02]; tri(a,b,c); tri(b,d,c); tri(c,d,f); tri([0,.055,-.05],[.05*e,0,-.12],[0,.02,-.36]); tri([0,.055,-.05],[.05*e,0,.05],[.05*e,0,-.12]); tri([0,.055,-.05],[0,.02,.30],[.05*e,0,.05]); tri([0,-.05,-.03],[.05*e,0,-.12],[0,.02,-.36]); tri([0,-.05,-.03],[0,.0,.30],[.05*e,0,-.12]); tri([0,.01,.18],[.09*e,.01,.36],[0,.01,.34]); }
  const g=new THREE.InstancedBufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(V,3)); g.setIndex(I); const POSTI=[[170,-395,9],[60,70,7],[150,-60,5],[-60,60,4],[235,-300,4],[50,-376,15,140,24],[66,-392,10,104,34]], C=[], D=[]; /* gli ultimi due stormi girano alti sulla citta': si vedono da sopra, nel volo sulle piazze */ for(const [x,z,n,y=17,dy=26] of POSTI) for(let k=0;k<n;k++){ const largo=y>17?46:70; C.push(x+(caso()-.5)*largo,y+caso()*dy,z+(caso()-.5)*largo,(y>17?11:16)+caso()*(y>17?20:34)); D.push(caso(),caso()<.75?1:-1,.62+.16*caso(),caso()); }
  g.setAttribute('giro',new THREE.InstancedBufferAttribute(new Float32Array(C),4)); g.setAttribute('seme',new THREE.InstancedBufferAttribute(new Float32Array(D),4)); g.instanceCount=C.length/4;
  const o=new THREE.Mesh(g,new THREE.ShaderMaterial({side:THREE.DoubleSide,uniforms:{uT:uni.uTempo,uS:uni.uSoleCol,uA:uni.uAmb,uD:uni.uSoleDir},vertexShader:`
   attribute vec4 giro,seme; uniform float uT; varying vec3 vW; varying float vX,vZ;
   vec3 via(float t){ float r=giro.w*(1.+.28*sin(t*.31+seme.x*9.)), a=seme.y*t+seme.x*6.283; return vec3(giro.x+r*cos(a)+9.*sin(t*.23+seme.w*7.),giro.y+3.5*sin(t*.6+seme.w*20.),giro.z+r*.8*sin(a)+8.*cos(t*.19+seme.x*5.)); }
   void main(){ float t=uT*7.5/giro.w+seme.w*50.; vec3 c=via(t), f=normalize(via(t+.03)-c), u=vec3(0.,1.,0.), s=normalize(cross(f,u)); float inc=-seme.y*(.35+.2*sin(t*.7+seme.x*8.)); u=normalize(cross(s,f)); vec3 s2=s*cos(inc)+u*sin(inc), u2=u*cos(inc)-s*sin(inc);
    float batte=smoothstep(.15,.6,sin(uT*.45+seme.x*30.)), al=mix(.16,.62*sin(uT*(8.5+2.*seme.w)+seme.x*20.)+.12,batte), x=abs(position.x), e=sign(position.x); vec3 p=position; float x1=min(x,.45), x2=max(0.,x-.45); p.x=e*(x1*cos(al)+x2*cos(al*.35-.22)); p.y+=x1*sin(al)+x2*sin(al*.35-.22); p*=seme.z*smoothstep(12.,20.,distance(c,cameraPosition));      // mai addosso all'obiettivo
    vec3 w=c+s2*p.x+u2*p.y-f*p.z; vW=w; vX=x; vZ=position.z; gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }`,
   fragmentShader:`uniform vec3 uS,uA,uD; varying vec3 vW; varying float vX,vZ; void main(){ vec3 n=normalize(cross(dFdx(vW),dFdy(vW))); if(dot(n,cameraPosition-vW)<0.) n=-n; vec3 c=mix(vec3(.78),n.y>0.?vec3(.40,.43,.47):vec3(.70),smoothstep(.07,.12,vX)); c=mix(c,vec3(.05),smoothstep(.80,.86,vX)); if(vX<.03&&vZ<-.31) c=vec3(.75,.42,.05);
    float d=dot(n,uD); gl_FragColor=vec4(c*(uS*(max(d,0.)+.30*max(-d,0.))+uA*(.75+.25*n.y))/3.1416,1.); }`})); o.frustumCulled=false; S.add(o); return o; }

export function creaAria({S,cam,sole}){
  const effetto=new Foschia(), passaggio=new EffectPass(cam,effetto), polv=polvere(S), M=new THREE.Matrix4(); passaggio.enabled=false; let spr=null, gab=null; if(!leggera){ spr=spruzzi(S); gab=gabbiani(S); }
  return { passaggio, get spruzzi(){ return spr; }, polvere:polv,
    // dentro = quanto si e' in chiesa (0-1); neb, pol = dosaggio della regia
    aggiorna({T,ora,dentro,altezza,liv,neb=1,pol=1}){ uPx.value=altezza/(2*Math.tan(cam.fov*Math.PI/360)); polv.aggiorna(dentro,pol);
      const q=quantaFoschia(ora)*neb*(1-SS(dentro,.1,.6)); passaggio.enabled=!!sole.shadow.map?.depthTexture&&!leggera&&liv<2&&q>.015; if(spr) spr.o.visible=dentro<.5&&liv<2; if(gab) gab.visible=dentro<.5;
      if(passaggio.enabled){ const u=effetto.uniforms, s=(k,v)=>u.get(k).value.copy(v); cam.updateMatrixWorld(); M.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse).invert(); s('uLuce',sole.shadow.matrix); u.get('uMappaSole').value=sole.shadow.map.depthTexture; s('uIVP',M); s('uOcchio',cam.position); s('uTinta',S.fog.color); s('uSoleC',uni.uSoleCol.value); s('uSoleD',uni.uSoleDir.value); u.get('uQ').value=q; u.get('uT').value=T; u.get('uFondale').value=uni.uFondale.value; s('uFondBox',uni.uFondBox.value); } } }; }
