import * as T from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'
import {mare} from './mare.js'
import {uni} from './materiali.js'
import {MeshoptDecoder} from 'three/examples/jsm/libs/meshopt_decoder.module.js'
import {vestiNave} from './pelle_nave.js'
import {coda} from './qualita.js'
import {preparaCaracca} from '../../nave/fisica.mjs'
const sc=new T.Scene(),cam=new T.PerspectiveCamera(42,1,.08,6000)
const r=new T.WebGLRenderer({antialias:true})
document.body.appendChild(r.domElement)
function size(){
 r.setPixelRatio(Math.min(1.5,devicePixelRatio));r.setSize(innerWidth,innerHeight)
 cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix()
}
size();window.onresize=size
const controls=new OrbitControls(cam,r.domElement)
controls.minDistance=2;controls.maxDistance=130;controls.enableDamping=true
const fog=new T.Color(0xffdfb8)
sc.fog=new T.FogExp2(fog,.0018)
const sky=new T.Mesh(new T.SphereGeometry(2900,48,32),new T.ShaderMaterial({
 side:T.BackSide,depthWrite:false,
 vertexShader:'varying vec3 v;void main(){v=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:`varying vec3 v;void main(){
 vec3 d=normalize(v);
 float g=pow(max(0.,dot(d,normalize(vec3(.82,.13,-.45)))),12.);
 vec3 sky=mix(vec3(.98,.78,.62),vec3(.11,.29,.49),smoothstep(.0,.54,d.y));
 gl_FragColor=vec4(sky+g*vec3(.37,.2,.08),1.);
 #include <colorspace_fragment>
 }`}))
sc.add(sky)
const sun=new T.DirectionalLight(0xffdec0,2.95)
sun.position.set(-4,4,7)
sc.add(sun,new T.HemisphereLight(0xfff9ed,0x939fa5,1.16))
uni.uSoleDir.value.copy(sun.position).normalize()
uni.uSoleCol.value.setRGB(3,2.4,1.9);uni.uAmb={value:new T.Color(.63,.74,.87)}
uni.uFondBox.value.set(-5000,-5000,1,1)
const water=mare(sc,[1024,640]);water.occhio=cam
const status=document.querySelector('#status')
const {scene:ship}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync('data/caracca.glb',e=>{if(e.total)status.textContent='Caricamento · '+Math.round(e.loaded/e.total*100)+'%'})
sc.add(ship)
const route=t=>({x:t*3.35,z:110,yaw:0})
coda.R=r
const posaBarca=(b,m)=>{if(b.parent!==sc)sc.add(b);b.position.set(m.x,m.y,m.z);b.rotation.set(m.roll,m.yaw,m.pitch,'YZX')}
const pose=preparaCaracca(ship,route,{vento:()=>[8,-3.5],acqua:water.caracca,pelle:vestiNave(ship),posaBarca}) // vento dal giardinetto di dritta, come le vele
const views=[[-47,6,32,0,10,0],[24,2.2,15,7,3,0],[-13,1.05,10,-6,1.4,3],[-38,15,9,-12,1,0]]
let time=16,paused=false,prev=performance.now(),x=route(time).x
const buttons=[...document.querySelectorAll('button')]
function view(i){
 if(i===4){paused=!paused;buttons[4].textContent=paused?'Riprendi':'Pausa';return}
 buttons.forEach((b,j)=>b.classList.toggle('active',i===j))
 const [a,b,c,u,v,w]=views[i]
 cam.position.set(x+a,b,110+c);controls.target.set(x+u,v,110+w);controls.update()
}
buttons.forEach((b,i)=>b.onclick=()=>view(i));view(0)
status.remove()
function render(now){
 if(!paused)time+=Math.min(.08,(now-prev)/1000)
 prev=now
 const q=pose(time)
 cam.position.x+=q.x-x;controls.target.x+=q.x-x;x=q.x
 sky.position.x=x;controls.update();cam.position.y=Math.max(.31,cam.position.y)
 uni.uTempo.value=water.material.uniforms.time.value=time
 water.primo(r,sc,cam);r.render(sc,cam)
 requestAnimationFrame(render)
}
requestAnimationFrame(render)
