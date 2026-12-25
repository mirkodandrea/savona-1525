// controlla il modello pubblicato: node nave/prova-glb.mjs
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const b=readFileSync(new URL('../web/data/caracca.glb',import.meta.url)), g=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)))
const nomi=g.nodes.map(n=>n.name), mat=k=>g.materials.findIndex(m=>m.name===k)
for(const n of ['caracca','barca'])assert.ok(nomi.includes(n),n)
for(const m of ['fasciame','Carena','trave','coperta','vela','canapa','ferro','corno','bandiera'])assert.ok(mat(m)>=0,m)
const pr=g.meshes.flatMap(m=>m.primitives)
assert.ok(pr.filter(p=>p.material===mat('vela')).every(p=>'TEXCOORD_1' in p.attributes),'le vele hanno quanto sventolano in uv1')
assert.ok(g.materials[mat('vela')].doubleSided&&g.materials[mat('bandiera')].doubleSided,'tele a due facce: con una sola sparivano a pezzi')
assert.ok(pr.length<=14&&b.length<7.7e6)
console.log({disegni:pr.length,triangoli:pr.reduce((s,p)=>s+g.accessors[p.indices].count/3,0),MB:+(b.length/1e6).toFixed(2)})
