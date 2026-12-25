import assert from 'node:assert/strict'
import {navigazione} from './fisica.mjs'
const rotta=t=>({x:450-2*t,z:200,yaw:Math.PI})
const zero=()=>0
const piana=navigazione(rotta,{mare:zero})(10)
assert.ok(Math.abs(piana.roll)+Math.abs(piana.pitch)+Math.abs(piana.y)<1e-10)
const piano=navigazione(()=>({x:0,z:0,yaw:0}),{mare:(x,z)=>.4+.02*x+.03*z})(25)
assert.ok(Math.abs(piano.y-.4)<.001&&Math.abs(piano.pitch-.02)<.001&&Math.abs(piano.roll+.03)<.001)
const a=navigazione(rotta),b=navigazione(rotta)
for(let i=0;i<=1200;i++)a(i/30)
assert.deepEqual(a(40),b(40))
assert.deepEqual(a(3),b(3))
const peak=(x,z)=>{
 const calc=navigazione(()=>({x,z,yaw:0}))
 let max=0
 for(let i=0;i<600;i++){
   const q=calc(i/10)
   max=Math.max(max,Math.abs(q.y))
   assert.ok(Math.abs(q.roll)<.2&&Math.abs(q.pitch)<.12)
 }
 return max
}
const largo=peak(450,200),porto=peak(230,-360)
assert.ok(porto<largo&&largo>.01)
console.log({largo,porto})
const vento=navigazione(rotta,{mare:zero,vento:()=>[0,-5]})(30)
assert.ok(vento.roll>.07&&vento.roll<.08) // il vento soffia verso +z della nave: la dritta si abbassa
const curva=navigazione(t=>({x:100*Math.sin(.03*t),z:100*Math.cos(.03*t),yaw:.03*t}),{mare:zero})(30)
assert.ok(curva.roll>.008&&curva.roll<.011) // accostata a sinistra: si sbanda verso l'esterno, a dritta
