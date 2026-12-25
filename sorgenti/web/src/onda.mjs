import * as THREE from 'three'
import { vv } from './versione.js'

// Zona fitta mobile nel piano Water. Il bordo esterno resta a 65 km.
function griglia(){
  const n=160,g=new THREE.PlaneGeometry(1,1,n,n),p=g.attributes.position
  for(let i=0;i<p.count;i++){
    const coord=v=>Math.abs(v)>.499?Math.sign(v)*65000:v*78
    p.setXY(i,coord(p.getX(i)),coord(p.getY(i)))
  }
  g.boundingSphere=new THREE.Sphere(new THREE.Vector3(),100000)
  return g
}
const base=`
uniform vec4 svBarca; // centro xz, coseno e seno della prua
uniform vec2 svMoto; // intensità e tempo di navigazione
vec2 svLocaleAcqua(vec2 p){
  return mat2(svBarca.z,svBarca.w,-svBarca.w,svBarca.z)*(p-svBarca.xy);
}
// mezza larghezza della nave al galleggiamento (nave/forme.py)
float svLargo(float x){
  float s=(x+1.8)/13.1;
  if(s>0.)return 4.33*pow(max(0.,1.-pow(min(s,1.),2.2)),.79);
  return 4.33*pow(max(0.,1.-pow(min(-s*1.224,1.),2.06)),.92);
}
// baffo di prua che si apre lungo il fianco, treni divergenti a 19 gradi, onde trasversali (lunghe quanto vuole la velocita') e gobba sotto la volta di poppa
float svOnda(vec2 q){
  float d=11.4-q.x, y=abs(q.y), f=y-svLargo(q.x), dietro=-12.-q.x;
  float baffo=.36*exp(-pow((f-.18-.05*max(d,0.))/.50,2.))*smoothstep(-.9,.5,d)*exp(-max(d,0.)/4.8);
  float r=y-.35*d-.9, piume=.5+.5*sin(d*1.15-y*.9);
  float div=.15*cos(2.3*r+.2*sin(svMoto.y*2.+q.x))*exp(-abs(r)*.62)*smoothstep(1.,5.,d)*(1.-smoothstep(6.,34.,d))*(.45+.55*piume);
  float tra=(.07*cos(.87*dietro)*smoothstep(1.,5.,dietro)*exp(-max(dietro,0.)/20.)+.13*exp(-pow((dietro-2.2)/1.9,2.)))*exp(-y*y/22.);
  return svMoto.x*(baffo+div+tra);
}
`
export const ondaVert=base+`
vec3 svAcqua(vec3 pos){
  if(svMoto.x<=0.)return pos;
  vec2 p=pos.xy;
  if(abs(p.x)<100.)p.x+=svBarca.x;
  if(abs(p.y)<100.)p.y-=svBarca.y;
  vec2 q=svLocaleAcqua(vec2(p.x,-p.y));
  return vec3(p,svOnda(q));
}`
export const ondaFrag=base+`
uniform vec2 svTraccia[9];
uniform sampler2D svSchiuma; // schiuma vista dall'alto, 5 m di lato (Codex)
float svSpuma(vec2 p,inout vec2 n){
  if(svMoto.x<=0.||distance(p,svBarca.xy)>106.)return 0.;
  vec2 q=svLocaleAcqua(p);
  float h=svOnda(q), d=11.4-q.x, f=abs(q.y)-svLargo(q.x);
  vec2 grad=vec2(svOnda(q+vec2(.055,0.)),svOnda(q+vec2(0.,.055)))-h;
  // quanta schiuma: al tagliamare, in un nastro lungo il fianco, nella scia battuta dal timone, sulle creste che rompono
  float lungo=smoothstep(-.9,.2,d)*smoothstep(-13.6,-11.5,q.x), quanta=lungo*(1.05*exp(-max(f,0.)/(.28+.07*max(d,0.)))*exp(-max(d,0.)/5.5)+.50*exp(-max(f,0.)/.26));
  float nocciolo=0.;
  for(int i=0;i<8;i++){
    vec2 a=svTraccia[i], v=svTraccia[i+1]-a;
    float l=dot(v,v);
    if(l<.001)continue;
    float t=clamp(dot(p-a,v)/l,0.,1.), age=(float(i)+t)*.125, w=distance(p,a+v*t), via=smoothstep(0.,.03,age)*(1.-age);
    nocciolo=max(nocciolo,exp(-pow(w/(1.7+age*3.4),2.))*via);
    quanta=max(quanta,.86*exp(-pow(w/(1.25+age*2.2),2.))*via*exp(-age*2.4)+.42*exp(-abs(w-2.1-age*5.)*1.5)*via*exp(-age*1.6));
  }
  quanta=max(quanta,.62*smoothstep(.17,.34,h))*svMoto.x*(.72+.56*fbm(p*.31));
  float a1=texture2D(svSchiuma,p/4.7).r, a2=texture2D(svSchiuma,p.yx/1.9+.37).r, trama=a1*.62+a2*.38;
  float spuma=smoothstep(1.03-quanta,1.36-quanta,trama);
  n*=1.-.5*nocciolo*svMoto.x; // l'acqua rimescolata e' piu' liscia di quella intorno
  grad+=(quanta*vec2(a1-.5,a2-.5)+.6*nocciolo*vec2(vn(p*1.7+svMoto.y*.5)-.5,vn(p.yx*1.9-svMoto.y*.4)-.5))*svMoto.x*.022;
  n-=mat2(svBarca.z,-svBarca.w,svBarca.w,svBarca.z)*grad/.055;
  return clamp(spuma,0.,.95);
}`

function gocce(){
  const geo=new THREE.BufferGeometry()
  const pos=new Float32Array(360*3)
  for(let i=0;i<pos.length;i++)pos[i]=((i+1)*.61803398875+i*i*.1031)%1
  geo.setAttribute('position',new THREE.BufferAttribute(pos,3))
  const mat=new THREE.ShaderMaterial({
    transparent:true,depthWrite:false,
    uniforms:{stato:{value:new THREE.Vector3()}},
    vertexShader:`
    uniform vec3 stato;
    varying float opacita;
    void main(){
      float t=stato.x, forza=stato.y;
      float v=(.72+position.x*2.35)*forza;
      float eta=fract(position.z+t*4.905/max(v,.21));
      float dt=eta*v/4.905;
      float s=position.y<.5?-1.:1.;
      float d=position.z*2.7;
      vec3 p=vec3(11.5-d-dt*stato.z,.10+dt*(v-4.905*dt),
        s*(.22+1.06*pow(d,.79)+dt*(1.1+2.3*position.y*position.x)));
      vec4 mv=modelViewMatrix*vec4(p,1.);
      gl_Position=projectionMatrix*mv;
      gl_PointSize=clamp((30.+position.x*58.)/max(1.,-mv.z),1.,12.);
      opacita=forza*(1.-eta*eta)*(.28+.52*position.z)*(1.-smoothstep(55.,120.,-mv.z));
    }`,
    fragmentShader:`
    varying float opacita;
    void main(){
      vec2 p=gl_PointCoord-.5;
      gl_FragColor=vec4(.76,.88,.92,opacita*(1.-smoothstep(.04,.25,dot(p,p))));
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`
  })
  const o=new THREE.Points(geo,mat)
  o.frustumCulled=false;o.renderOrder=5;o.name='Spruzzi di prua'
  return o
}
export function collegaOnda(w,sc){
  const u=w.material.uniforms, sch=new THREE.TextureLoader().load(vv('tex/schiuma.webp'))
  sch.wrapS=sch.wrapT=THREE.RepeatWrapping;sch.anisotropy=8;u.svSchiuma={value:sch}
  u.svBarca={value:new THREE.Vector4(0,0,1,0)}
  u.svMoto={value:new THREE.Vector2()}
  u.svTraccia={value:Array.from({length:9},()=>new THREE.Vector2())}
  const piano=w.geometry
  let rete,spray,last
  function ferma(){
    w.geometry=piano
    u.svMoto.value.set(0,0)
    if(spray)spray.visible=false
    last=null
  }
  function aggiorna(t,q,rotta){
    const speed=Math.max(0,q.speed), dt=last?t-last.t:0
    const prua=q.y+12*Math.sin(q.pitch)
    const impatto=dt>0&&dt<.25?Math.max(0,(last.prua-prua)/dt):0
    last={t,prua}
    const forza=THREE.MathUtils.smoothstep(speed,.14,3.8)
    if(forza===0){ferma();return}
    if(!rete){rete=griglia();spray=gocce();sc.add(spray)}
    w.geometry=rete
    u.svBarca.value.set(q.x,q.z,Math.cos(q.yaw),Math.sin(q.yaw))
    u.svMoto.value.set(forza,t)
    u.svTraccia.value.forEach((v,i)=>{
      const r=rotta(Math.max(0,t-i*2.2))
      v.set(r.x-12.2*Math.cos(r.yaw),r.z+12.2*Math.sin(r.yaw))
    })
    spray.visible=true;spray.position.set(q.x,0,q.z);spray.rotation.y=q.yaw
    spray.material.uniforms.stato.value.set(t,Math.min(1.38,Math.sqrt(forza)*(.85+.5*impatto)),speed)
  }
  return {aggiorna,ferma,dispose(){
    ferma()
    if(spray){sc.remove(spray);spray.geometry.dispose();spray.material.dispose();rete.dispose();spray=rete=null}
  }}
}
