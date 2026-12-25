// Three.js, unità SI. GLB con prua +X, verticale +Y. Parametri di assetto scenici.
const {sin,cos,sqrt,hypot,atan2,exp}=Math
const clip=(x,l,h)=>Math.max(l,Math.min(x,h))
const fract=x=>x-Math.floor(x)
const cubic=x=>x*x*(3-2*x)
function hash(i,j){
  let x=fract(i*123.34),z=fract(j*456.21)
  const q=x*(x+45.32)+z*(z+45.32)
  return fract((x+q)*(z+q))
}
function noise(x,z){
  const i=Math.floor(x),j=Math.floor(z),u=cubic(x-i),v=cubic(z-j)
  return (1-v)*((1-u)*hash(i,j)+u*hash(i+1,j))+v*((1-u)*hash(i,j+1)+u*hash(i+1,j+1))
}
const waves=[46,29,17,10.5].map((l,i)=>{
  const a=[1.2,2.05,2.9,.55][i]*.35+3.55,k=6.2832/l
  return {x:cos(a)*k,z:sin(a)*k,w:sqrt(9.81*k),scale:.062/k}
})
// Integrale approssimato della pendenza lunga in web/src/mare.js.
// Transizione continua anche attraverso il limite sud del bacino.
export function superficie(x,z,t){
  const riparo=cubic(clip((330-hypot(x-230,(z+360)*.75))/80,0,1))*cubic(clip((-205-z)/20,0,1))
  let h=0
  for(let i=0;i<4;i++){
    const q=waves[i], a=i*3.7, b=i*5.3+t*.01
    h+=q.scale*noise(x*.0065+b,z*.009+b)*sin(x*q.x+z*q.z+t*q.w+7*noise(x*.013+a,z*.013+a))
  }
  return h*(1-.85*riparo)
}
const step=1/60
function spring(freq,damping){
  let v=0,y=0
  return {reset(){y=v=0},move(target){
    v+=step*(freq*freq*(target-y)-2*damping*freq*v)
    return y+=v*step
  }}
}
// rotta(t) specifica posizione e direzione desiderata. Usare una curva continua in metri.
export function navigazione(rotta,{mare=superficie,vento=()=>[0,0],tempoMare=t=>t}={}){
  const heave=spring(2.4,.74), roll=spring(.91,.34), pitch=spring(1.65,.58)
  let frame=-1, prev, state
  function advance(i){
    const t=i*step, p=rotta(Math.max(0,t)), c=cos(p.yaw),s=sin(p.yaw)
    const vx=(p.x-prev.x)/step,vz=(p.z-prev.z)/step
    const speed=vx*c-vz*s
    const rate=atan2(sin(p.yaw-prev.yaw),cos(p.yaw-prev.yaw))/step
    const [wx,wz]=vento(t)
    const cross=(wx-vx)*s+(wz-vz)*c
    // sbandamento verso sottovento e, in accostata, verso l'esterno: rollio positivo = dritta in basso
    const heel=clip(.0030*cross*Math.abs(cross)+speed*rate/9.81,-.15,.15)
    let sum=0,weight=0,mx=0,mz=0,ix=0,iz=0
    // Cinque sezioni, due campioni a dritta e sinistra, sezione ridotta alle estremità.
    for(let j=-2;j<=2;j++){
      const x=j*5.65, width=3.45-.53*j*j
      for(const z of [-width,width]){
        const h=mare(p.x+c*x+s*z,p.z-s*x+c*z,tempoMare(t))
        sum+=width*h; weight+=width
        mx+=width*h*x;mz+=width*h*z;ix+=width*x*x;iz+=width*z*z
      }
    }
    prev={...p}
    state={...p,y:heave.move(sum/weight),roll:roll.move(heel-atan2(mz,iz)),
      pitch:pitch.move(atan2(mx,ix)),speed,ventoTrasversale:cross,ventoApparente:hypot(wx-vx,wz-vz)}
  }
  return function sample(t){
    if(!Number.isFinite(t)||t<0)throw new RangeError('Tempo in secondi >= 0')
    const target=Math.round(t/step)
    if(frame<0||target<frame){
      heave.reset();roll.reset();pitch.reset()
      prev={...rotta(0)}
      for(frame=-480;frame<=0;frame++)advance(frame)
      frame=0
    }
    while(frame<target)advance(++frame)
    return state
  }
}
// Applicare alla radice gltf.scene. pelle.aggiorna(ora, vento) muove tela e bagnato nel disegno (web/src/pelle_nave.js); il nodo «barca» segue al traino.
export function preparaCaracca(root,rotta,options){
  const sample=navigazione(rotta,options), barca=root.getObjectByName?.('barca'), CIMA=9.4
  return t=>{
    const q=sample(t), ora=options?.tempoMare?.(t)??t
    root.position.set(q.x,q.y,q.z)
    root.rotation.set(q.roll,q.yaw,q.pitch,'YZX')
    if(barca){
      // la barca ripercorre la scia: sta dov'era la poppa qualche secondo prima, coi suoi beccheggi
      const mare=options?.mare||superficie, d=11.9+CIMA, c=cos(q.yaw), s=sin(q.yaw), r=q.yaw+.05*sin(ora*.37)
      const x=q.x-c*d, z=q.z+s*d, h=(a)=>mare(x+cos(r)*a,z-sin(r)*a,ora)
      barca.userData.mondo={x,z,y:mare(x,z,ora)*1.0+.02+.025*sin(ora*1.7),roll:.045*sin(ora*1.31)+.02*sin(ora*2.3),pitch:.035+atan2(h(2)-h(-2),4)+.02*sin(ora*1.9),yaw:r}
      options?.posaBarca?.(barca,barca.userData.mondo)
    }
    options?.pelle?.aggiorna(ora,clip(q.ventoApparente/6,0,1))
    options?.acqua?.aggiorna(t,q,rotta)
    return q
  }
}
