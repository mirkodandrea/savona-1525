import { caustiche } from './caustiche.mjs'; import { uTonfi, ondeTonfo } from './tonfo.js';
import { leggera, conCaustiche } from './qualita.js';
import {collegaOnda,ondaVert,ondaFrag} from './onda.mjs';
import * as THREE from 'three';
import { Water } from 'three/examples/jsm/objects/Water.js';
import { uni, FOND, RUMORE } from './materiali.js';
export function mare(sc, ris){
  const g=new THREE.PlaneGeometry(2,2,32,32); /* maglia fitta al centro: con due soli triangoli di 130 km la profondita' interpolata sbagliava di un metro o due e, col piano vicino a pochi centimetri, l'acqua bassa spariva a scatti sotto il fondale */ { const p=g.attributes.position; for(let i=0;i<p.count;i++) for(const c of [0,1]){ const u=p.getComponent(i,c); p.setComponent(i,c,Math.sign(u)*(Math.abs(u)*1500+63500*Math.abs(u)**6)); } g.computeBoundingSphere(); } const nt=new THREE.TextureLoader().load('data/onde.png'); nt.wrapS=nt.wrapT=THREE.RepeatWrapping; nt.anisotropy=8;
  const w=new Water(g,{textureWidth:ris[0],textureHeight:ris[1],waterNormals:nt,sunColor:0xffffff,waterColor:0x0,distortionScale:1,fog:true,clipBias:.0});
  const m=w.material; Object.assign(m.uniforms,{uTonfi,uFondale:uni.uFondale,uFondBox:uni.uFondBox,uSoleCol:uni.uSoleCol,uAmb:uni.uAmb});
  m.vertexShader=m.vertexShader.replace('#include <fog_vertex>','#ifdef USE_FOG\n vFogW=worldPosition.xyz;\n#endif');
  { const x=m.uniforms.mirrorSampler.value, rt=x.renderTarget; if(rt) rt.samples=4; x.generateMipmaps=true; x.minFilter=THREE.LinearMipmapLinearFilter; }      // bordi lisci e versioni ridotte: senza, case e alberi riflessi sfarfallano a ogni passo della camera
  w.caracca=collegaOnda(w,sc);
  m.vertexShader=ondaVert+m.vertexShader.replace('void main() {','void main() { vec3 svPos=svAcqua(position);').replaceAll('vec4( position, 1.0 )','vec4( svPos, 1.0 )');
  m.fragmentShader=`uniform sampler2D mirrorSampler, normalSampler; uniform float time; uniform vec3 sunDirection, eye, uSoleCol, uAmb; varying vec4 mirrorCoord, worldPosition;
   #include <common>
   #include <packing>
   #include <bsdfs>
   #include <fog_pars_fragment>
   #include <lights_pars_begin>
   #include <shadowmap_pars_fragment>
   #include <shadowmask_pars_fragment>
   ${FOND} ${RUMORE} ${ondaFrag} ${caustiche} ${ondeTonfo}
   vec2 on(vec2 p){ return texture2D(normalSampler,p).xy*2.-1.; }
   float fondale(vec2 p){ vec2 u=(p-uFondBox.xy)/uFondBox.zw; if(u.x<=0.||u.x>=1.||u.y<=0.||u.y>=1.) return -38.; float t=texture2D(uFondale,u).r*2.-1.; return mix(-38.,40.*sign(t)*t*t,smoothstep(0.,.03,min(min(u.x,1.-u.x),min(u.y,1.-u.y)))); }
   // moto ondoso lungo: pendenza di quattro treni d'onda da scirocco
   vec2 lunga(vec2 p,float t){ vec2 g=vec2(0.); vec4 L=vec4(46.,29.,17.,10.5), A=vec4(1.2,2.05,2.9,.55); for(int i=0;i<4;i++){ vec2 k=vec2(cos(A[i]*.35+3.55),sin(A[i]*.35+3.55)); float w=6.2832/L[i]; g+=k*cos(dot(k,p)*w+t*sqrt(9.81*w)+vn(p*.013+float(i)*3.7)*7.)*.062*vn(p*vec2(.0065,.009)+float(i)*5.3+t*.01); } return g; }
   void main(){
    vec2 p=worldPosition.xz; vec3 V=eye-worldPosition.xyz; float d=length(V); V/=d;
    float q=fondale(p), prof=max(0.,-q);
    if(q>.0&&length(vec2(fondale(p+vec2(1.5,0.))-fondale(p-vec2(1.5,0.)),fondale(p+vec2(0.,1.5))-fondale(p-vec2(0.,1.5))))<.9) discard;   // sulle rive basse il bordo viene dal fondale, non dalla profondita'
    float calma=smoothstep(330.,250.,length((p-vec2(230.,-360.))*vec2(1.,.75))); { float me=mix(-236.,-266.,smoothstep(405.,495.,p.x)), la=mix(9.,72.,smoothstep(480.,570.,p.x)); calma*=smoothstep(la,-la,p.y-me+la*1.1*(fbm(p*.013+7.)-.5)); }      // il molo fa da confine; oltre la punta l'acqua ridossata sfuma nel mare aperto
     // acqua ridossata della darsena
    float amp=mix(1.,.34,calma)*mix(.45,1.,smoothstep(0.,3.,prof));
    float raffica=smoothstep(.30,.72,fbm(p*.0042+time*vec2(.006,.004))); float scia=smoothstep(.55,.8,fbm(vec2(dot(p,vec2(.9,.43))*.0016,dot(p,vec2(-.43,.9))*.013)+time*.002));   // chiazze di vento e strisce lisce
    amp*=mix(.62,1.18,raffica)*(1.-.45*scia*(1.-calma));
    vec2 n=lunga(p,time)*(1.-calma*.85)*smoothstep(3500.,300.,d)*1.5+on(p/31.+time*vec2(.010,.007))*.42+on(p.yx/13.-time*vec2(.021,.013))*.44+on(p/5.1+time*vec2(.05,-.031))*.40*smoothstep(600.,60.,d)+on(p.yx/1.9+time*vec2(-.09,.07))*.26*smoothstep(110.,12.,d)+on(p/170.+time*vec2(.003,.002))*.40;
    float att=mix(1.,.26,smoothstep(80.,2600.,d));
    // frangenti: creste che corrono verso riva, seguendo la distanza dalla battigia ricavata dal fondale
    float ds0=prof/.082; float rot=ds0/15.+time*.075+fbm(p*.018)*1.6; float fase=fract(rot), aperto_=(1.-calma)*smoothstep(46.,8.,ds0)*smoothstep(0.,.5,prof+.35);
    vec2 gr=vec2(fondale(p+vec2(3.,0.))-fondale(p-vec2(3.,0.)),fondale(p+vec2(0.,3.))-fondale(p-vec2(0.,3.))); gr/=max(length(gr),.02);
    float cresta=smoothstep(.0,.10,fase)*smoothstep(.42,.10,fase); n+=gr*(smoothstep(.0,.06,fase)*smoothstep(.16,.06,fase)-.35*smoothstep(.1,.3,fase)*smoothstep(.5,.3,fase))*.55*aperto_;
    n*=amp*att*1.2; float spumaNave=svSpuma(p,n); spumaNave=max(spumaNave,tonfo(p,n,d<140.?fbm(mat2(.80,.60,-.60,.80)*p*4.3+time*.12)*.5+fbm(mat2(.36,.93,-.93,.36)*p*12.-time*.2+fbm(p*2.7)*2.)*.5:.5)); vec3 N=normalize(vec3(n.x,1.,n.y));
    float ct=max(dot(N,V),0.); float rug=mix(.05,.20,smoothstep(60.,2500.,d))*amp; float F=.02+.98*pow(1.-max(ct,.04),5.)/(1.+22.*rug*rug); F*=mix(1.,.78,smoothstep(400.,5000.,d));
    vec3 vr=(viewMatrix*vec4(N.x,0.,N.z,0.)).xyz; vec2 ds=vec2(vr.x,-vr.y-.35*length(n))*vec2(.13,.20)*clamp(26./d+.32,0.,1.);
    vec2 mu=mirrorCoord.xy/mirrorCoord.w+ds; vec3 R=vec3(0.); float pr=.012+.016*rug*5.; for(int i=0;i<6;i++) R+=min(texture2D(mirrorSampler,clamp(mu+vec2(0.,(float(i)-2.5)*pr*att*amp),.002,.998)).rgb,vec3(9.)); R/=6.;
    float sh=getShadowMask();
    // acqua: sabbia chiara a riva, verde nei primi metri, poi blu profondo del mar Ligure
    vec3 kd=mix(vec3(.62,.155,.115),vec3(.85,.46,.56),calma); float cam=prof*(1.+1./max(.35,V.y)*.55); vec3 ass=exp(-kd*cam*1.55);
    float posid=smoothstep(.50,.62,fbm(p*.021+4.))*smoothstep(3.,6.5,prof)*(1.-calma); float sab=.85+.3*fbm(p*.6); float sco=smoothstep(244.,258.,p.x)*(1.-smoothstep(505.,530.,p.x))*smoothstep(-582.,-594.,p.y); /* scogliera di levante: fondo di roccia, non di sabbia */ vec3 fondo=mix(mix(vec3(.40,.33,.225),vec3(.115,.105,.088),sco)*sab,vec3(.05,.065,.035),posid)*ass;
    vec3 blu=mix(vec3(.0035,.0235,.047),vec3(.010,.031,.028),calma)*(.85+.35*raffica); vec3 corpo=blu*(1.-exp(-prof*.42))+vec3(.0,.020,.018)*exp(-prof*.55)*(1.-exp(-prof*1.4));
    // Modulazione del fondo al sole, prima del Fresnel e della spuma.
    ${leggera||!conCaustiche?'':`if(d<48. && prof<4. && sunDirection.y>.0){
      float k=(1.-smoothstep(20.,48.,d))*(1.-smoothstep(1.,4.,prof))*smoothstep(.0,.35,prof);
      vec2 punto=p-V.xz*prof/(.65+V.y*.35)+sunDirection.xz*prof*.55;
      fondo+=fondo*(svCaustica(punto,time)-.15)*k*.57*sh*smoothstep(.0,.38,sunDirection.y);
    }`}
    vec3 luce=uSoleCol*max(sunDirection.y,.12)*mix(.25,1.,sh)+uAmb; float sss=pow(max(dot(V,-sunDirection),0.),3.)*max(0.,length(n)-.04)*1.6; vec3 sub=(fondo+corpo*(1.+sss*3.))*luce/PI*1.15;
    // luccichio del sole
    vec3 H=normalize(V+sunDirection); vec3 Ng=normalize(N+vec3(on(p/.83+time*.11).x,0.,on(p.yx/1.07-time*.09).x)*.10*smoothstep(400.,20.,d)); float nh=max(dot(Ng,H),0.); float a2=mix(.0010,.016,smoothstep(20.,1800.,d))*mix(.7,1.4,raffica); float D=a2/(PI*pow(nh*nh*(a2-1.)+1.,2.)); vec3 spec=uSoleCol*D*(.02+.98*pow(1.-max(dot(H,V),0.),5.))*.25*sh; spec=min(spec,vec3(26.));
    vec3 c=mix(sub,R,F)+spec;
    // schiuma: fronte del frangente, merletto che si dissolve, velo di risacca, qualche cresta al largo
    float g1=fbm(p*1.15+gr*time*.35), g2=fbm(p*3.7-gr*time*.2), lin=smoothstep(.36,.62,fbm(p*.055+floor(rot)*7.3));
    float fronte=smoothstep(.0,.035,fase)*smoothstep(.15,.045,fase)*smoothstep(26.,9.,ds0)*lin*smoothstep(.40,.66,g1*.7+g2*.42)*smoothstep(.38,.60,fbm(p*.31-gr*time*.08+17.))*(1.-.75*calma);      // creste rotte a tratti: una riga continua sembra disegnata
    float merl=smoothstep(.0,.05,fase)*smoothstep(.95,.1,fase)*smoothstep(20.,2.,ds0)*smoothstep(.50,.66,g1*.55+g2*.5)*.62;
    float ris=1.2+1.1*sin(time*.47+fbm(p*.05)*7.); float velo=smoothstep(ris+.9,ris,ds0)*(.30+.65*smoothstep(.38,.62,g1*.6+g2*.45));
    float pec=smoothstep(.70,.80,fbm(p*.085+time*vec2(.05,.03))*.72+raffica*.26)*smoothstep(.45,.62,g1)*smoothstep(4.,9.,prof)*smoothstep(1500.,300.,d)*.5;
    float sch=clamp(max(max(fronte,merl),max(velo*mix(1.,.25,calma),pec))*mix(1.,.3,calma),0.,.9);
    sch=max(sch,spumaNave); c=mix(c,(uSoleCol*sunDirection.y*mix(.25,1.,sh)+uAmb)*.235,sch);
    gl_FragColor=vec4(c,1.);
    #include <fog_fragment>
   }`;
  w.rotation.x=-Math.PI/2; w.position.set(0,.0,0); w.receiveShadow=true; w.userData.mare=true; const onb=w.onBeforeRender; w.riflessi=true;
  w.renderOrder=4;      // dopo case e terreno: il piano d'acqua passa sotto tutta la citta' e il suo materiale e' caro, si calcola solo dove si vede
  // il riflesso e' una seconda ripresa della citta': si rifa' solo se qualche punto d'acqua e' davvero in vista. Lo dice la scheda video, un paio di fotogrammi dopo; se la camera salta (tagli, viste) si rifa' senza aspettare
  let gl=null, dom=null, inVolo=false, aperta=false, vede=true, freschi=4, sempre=/[?&]foto=/.test(location.search); const po=new THREE.Vector3(1e9,0,0), di=new THREE.Vector3(), d2=new THREE.Vector3(); w.vista=()=>vede;
  w.onAfterRender=()=>{ if(aperta){ gl.endQuery(gl.ANY_SAMPLES_PASSED_CONSERVATIVE); aperta=false; inVolo=true; } };
  function guarda(r,c){ gl??=r.getContext(); if(inVolo&&gl.getQueryParameter(dom,gl.QUERY_RESULT_AVAILABLE)){ vede=!!gl.getQueryParameter(dom,gl.QUERY_RESULT); inVolo=false; } c.getWorldDirection(d2); if(po.distanceToSquared(c.position)>9||di.dot(d2)<.97) freschi=4; else if(freschi) freschi--; po.copy(c.position); di.copy(d2); }
  // si riprende prima di disegnare la scena (primo): cambiare immagine a meta' disegno costa caro alle schede dei telefoni
  w.primo=(r,s,c)=>{ guarda(r,c); if(w.riflessi&&(vede||freschi||sempre||w.tieni)) specchia(r,s,c); };   // tieni: nelle scene da vicino il mare entra in quadro con una panoramica, e la risposta della scheda arriverebbe tardi
  w.onBeforeRender=(r,s,c)=>{ if(c.isOrthographicCamera||w.riprende) return; const io=c===w.occhio; if(!io&&w.riflessi) specchia(r,s,c); if(io&&!inVolo&&!aperta){ gl.beginQuery(gl.ANY_SAMPLES_PASSED_CONSERVATIVE,dom??=gl.createQuery()); aperta=true; } };
  const specchia=(r,s,c)=>{ const h=w.nascondi||[]; const eran=h.filter(o=>o.visible); eran.forEach(o=>o.visible=false); uni.uGrezzo.value=1; w.riprende=true; (w.grezzo||(f=>f()))(()=>onb.call(w,r,s,c)); w.riprende=false; uni.uGrezzo.value=0; eran.forEach(o=>o.visible=true); };
  m.polygonOffset=true; m.polygonOffsetFactor=0; m.polygonOffsetUnits=-10; m.uniforms.sunDirection=uni.uSoleDir; sc.add(w); return w;
}
