// Il tonfo in acqua: corona di spruzzi, getto che risale dal centro, goccioline e nebbiolina; nel mare onde concentriche e schiuma (mare.js legge uTonfi).
// Tutto cresce con la velocita' d'impatto: scendere una scala bagnata muove appena l'acqua, un tuffo dalla torre alza una colonna.
import * as THREE from 'three'; import { uni } from './materiali.js';
const N=3; export const uTonfi={value:Array.from({length:N},()=>new THREE.Vector4(0,0,99,0))};      // x, z, eta' in secondi, forza 0..1
export const ondeTonfo=`uniform vec4 uTonfi[${N}];
  // pacchetto d'onde che si allarga e si spegne; restituisce la schiuma: chiazza al centro che si sfilaccia, orlo sulla prima cresta
  float tonfo(vec2 p,inout vec2 n,float rumore){ float s=0.; for(int i=0;i<${N};i++){ vec4 q=uTonfi[i]; if(q.z>9.||q.w<.02) continue; vec2 v=p-q.xy; float r=length(v), R=.35+(1.5+.9*q.w)*q.z; if(r>R+3.) continue; vec2 u=v/max(r,.05);
    float lar=.55+.38*q.z, x=(r-R)/lar, env=exp(-x*x*.55)*smoothstep(9.,5.,q.z)/(1.+.55*q.z+.10*r), dietro=smoothstep(R+.4,R*.35,r)*exp(-q.z*.75);
    n+=u*(cos(x*4.2)*env*1.25+sin(r*5.-q.z*9.)*dietro*.55)*(.10+.90*q.w)*smoothstep(0.,.25,r);
    float Rd=.45+(.5+1.5*q.w)*(1.-exp(-1.5*q.z)), disco=smoothstep(Rd,Rd*.35,r+(rumore-.5)*1.1)*exp(-q.z*mix(1.7,.85,q.w)), orlo=exp(-x*x*3.)*exp(-q.z*2.2)*.7; s=max(s,(disco*smoothstep(.34+.07*q.z,.56+.05*q.z,rumore+.22*exp(-q.z*2.5))+orlo*smoothstep(.40,.62,rumore))*smoothstep(.05,.5,q.w)); } return clamp(s,0.,.95); }`;
export function creaTonfo(S,leggera){
  const K=leggera?380:1100, g=new THREE.InstancedBufferGeometry(), a=new Float32Array(K*4), b=new Float32Array(K); let s=7; const c=()=>(s=(s*16807)%2147483647)/2147483647; for(let i=0;i<K*4;i++) a[i]=c(); for(let i=0;i<K;i++) b[i]=i/K;
  g.setAttribute('position',new THREE.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3)); g.setIndex([0,1,2,0,2,3]); g.setAttribute('seme',new THREE.InstancedBufferAttribute(a,4)); g.setAttribute('tipo',new THREE.InstancedBufferAttribute(b,1)); g.instanceCount=K;
  const u={uQ:{value:new THREE.Vector4(0,0,99,0)},uV:{value:new THREE.Vector2()},uS:uni.uSoleCol||{value:new THREE.Color(2.2,2.1,1.9)},uA:uni.uAmb||{value:new THREE.Color(.5,.58,.66)},uD:uni.uSoleDir||{value:new THREE.Vector3(.3,.8,.5)}};      /* nella palestra dei movimenti non c'e' il cielo della citta' */
  // ogni goccia e' un quadratino allungato lungo la sua velocita': tonda da ferma, filo d'acqua quando corre
  const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:u,vertexShader:`attribute vec4 seme; attribute float tipo; uniform vec4 uQ; uniform vec2 uV; varying vec2 vP; varying float vA,vM;
   void main(){ float t=uQ.z, F=uQ.w, an=seme.x*6.2832, corona=step(tipo,.72), getto=step(.72,tipo)*step(tipo,.965), nebbia=step(.965,tipo); vec2 d=vec2(cos(an),sin(an)); vec3 p0, v0; float parte=0., r;
    // corona: lamina che si apre; dita piu' lunghe a intervalli irregolari, come nelle foto dei tuffi
    float dita=.72+.28*sin(an*7.+sin(an*3.)*2.); p0=vec3(d.x,0.,d.y)*(.22+.25*F); v0=vec3(d.x,0.,d.y)*(.9+1.7*seme.y)*(.55+.75*F)+vec3(0.,(1.5+3.9*sqrt(seme.z))*dita*(.35+.90*F),0.); r=.0045+.013*seme.w*seme.w*seme.w;
    if(getto>.5){ parte=.16+.14*F+.12*seme.y; p0=vec3(d.x,0.,d.y)*.10*seme.w; v0=vec3(d.x*.35*seme.y,(2.2+5.2*seme.z)*(.30+.95*F),d.y*.35*seme.y); r=.006+.020*seme.w*seme.w*seme.w; }
    if(nebbia>.5){ v0=vec3(d.x,0.,d.y)*(.5+1.1*seme.y)*(.5+.6*F)+vec3(0.,(.8+1.6*seme.z)*(.4+.8*F),0.); r=.20+.34*seme.w; }
    v0.xz+=uV*.22*(1.-nebbia*.5); float e=t-parte, fr=nebbia>.5?1.5:.28; vec3 w=p0+v0*(1.-exp(-fr*max(e,0.)))/fr; w.y-=(nebbia>.5?1.1:4.9)*e*e; vec3 ve=v0*exp(-fr*max(e,0.)); ve.y-=(nebbia>.5?2.2:9.8)*e;
    float viva=step(0.,e)*step(-.04,w.y)*step(.03,F); vP=position.xy; vM=nebbia; vA=viva*(nebbia>.5?.085*smoothstep(0.,.12,e)*smoothstep(1.5,.3,e)*F:mix(.55,.95,seme.w)*smoothstep(2.6,1.6,e)); if(nebbia<.5&&seme.y>.25+1.3*F) vA=0.;
    vec4 c=viewMatrix*vec4(w+vec3(uQ.x,.02,uQ.y),1.); vec3 vv=(viewMatrix*vec4(ve,0.)).xyz; float sp=length(vv.xy); vec2 l=sp>.05?vv.xy/sp:vec2(0.,1.), o=vec2(l.y,-l.x); float all=nebbia>.5?1.+e*1.4:1.+min(sp*.42,2.6), largo=nebbia>.5?1.+e*1.4:1.; r=max(r,-c.z*.0007); c.xy+=(l*position.y*all+o*position.x*largo)*r; gl_Position=vA>.004?projectionMatrix*c:vec4(2.,2.,2.,1.); }`,
   fragmentShader:`uniform vec3 uS,uA,uD; varying vec2 vP; varying float vA,vM; void main(){ float r=dot(vP,vP); float a=vA*(vM>.5?pow(max(0.,1.-r),2.):smoothstep(1.,.45,r)); if(a<.004) discard; vec3 n=normalize(vec3(vP*.8,.7)); float luce=.62+.38*n.y; gl_FragColor=vec4((uS*max(uD.y,.18)*luce+uA)*mix(.24,.20,vM)+uS*pow(max(0.,1.-length(vP-vec2(-.3,.35))*1.6),3.)*(1.-vM)*.10,a); }`});
  const o=new THREE.Mesh(g,m); o.frustumCulled=false; o.renderOrder=6; o.visible=false; S.add(o); let prossimo=0;
  return {o,cade(x,z,forza,vx=0,vz=0){ const f=Math.min(1,Math.max(0,forza)); if(f<.02) return; uTonfi.value[prossimo].set(x,z,0,f); prossimo=(prossimo+1)%N; const Q=u.uQ.value; if(f>.07&&(Q.z>.9||f>=Q.w*.8)){ Q.set(x,z,0,f); u.uV.value.set(vx,vz); o.visible=true; } },
    aggiorna(dt){ for(const q of uTonfi.value) if(q.z<20) q.z+=dt; const Q=u.uQ.value; if(o.visible&&(Q.z+=dt)>3) o.visible=false; }};
}
