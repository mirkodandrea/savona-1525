import { caustiche } from './caustiche.mjs'
// PBR condiviso da carena, roccia e muratura. Quote in metri sopra il mare.
const tipi={carena:[.26,.115,.26],roccia:[.54,.21,.23],banchina:[.33,.24,.21],legno:[.29,.17,.22]}
const attivi=new WeakMap()
export function bagna(material,tipo,clock,luce=true){
  if(attivi.has(material))return attivi.get(material)
  const cfg=tipi[tipo]
  if(!cfg)throw new Error('Profilo di bagnatura sconosciuto')
  const original=material.onBeforeCompile, key=material.customProgramCacheKey()
  const passato={value:new Float32Array(16)}, barca=tipo==='carena'
  const storia=[]
  const update=(t,mat)=>{
    if(!barca)return
    if(storia.length && (t<storia[0].t||t-storia[0].t>.5))storia.length=0
    if(!storia.length||t-storia[0].t>=.12){
      storia.unshift({t,row:[mat[1],mat[5],mat[9],mat[13]]})
      storia.length=Math.min(17,storia.length)
    }
    for(let i=0;i<4;i++)passato.value.set(storia[Math.min(storia.length-1,[1,4,8,16][i])].row,i*4)
  }
  material.customProgramCacheKey=()=>key+'|acqua3-'+tipo+luce
  material.onBeforeCompile=function(s,r){
    original.call(this,s,r)
    s.uniforms.svOra=clock
    if(barca)s.uniforms.svAssetti=passato
    s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>
      varying vec3 svP; varying vec3 svLocale; varying float svMin;
      ${barca?'uniform vec4 svAssetti[4];':''}`)
      .replace('#include <project_vertex>',`#include <project_vertex>
      vec4 svPos=vec4(transformed,1.);
      #ifdef USE_INSTANCING
        svPos=instanceMatrix*svPos;
      #endif
      svP=(modelMatrix*svPos).xyz;
      svLocale=${barca?'transformed*length(modelMatrix[0].xyz)':'svP'};
      svMin=svP.y;
      ${barca?'for(int i=0;i<4;i++) svMin=min(svMin,dot(svAssetti[i],svPos)+.055*float(i));':''}`)
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
      varying vec3 svP; varying vec3 svLocale; varying float svMin;
      uniform float svOra; ${luce?caustiche:''}`)
      .replace('#include <metalnessmap_fragment>',`#include <metalnessmap_fragment>
      if(svMin<1.6){
        float att=1.-smoothstep(70.,190.,length(cameraPosition-svP));
        float a=dot(svP.xz,vec2(.4,.79));
        float ris=.095*sin(a+svOra*2.35)+.052*sin(2.42*a-svOra*3.13);
        float l=dot(svLocale.xz,vec2(1.,.817));
        float righe=sin(l*29.+1.8*sin(l*7.)+svLocale.y*2.);
        float cola=pow(max(0.,righe),5.)*(.5+.5*sin(svLocale.y*12.+svOra*3.3+l*4.));
        float y=min(svMin+.04,svP.y-ris)-.12*cola-.035*sin(l*5.7);
        float umido=(1.-smoothstep(.0,${cfg[0]},y))*att;
        float film=(1.-smoothstep(.01,.19,y))*att;
        diffuseColor.rgb*=1.-umido*${cfg[2]};
        roughnessFactor=mix(roughnessFactor,${cfg[1]},film*.88+umido*.12);
      }`)
    // Rimbalzo azzurro sulle superfici verticali. Riusa la luce diretta già in ombra.
    if(luce)s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
      if(svP.y>0. && svP.y<1.8 && length(cameraPosition-svP)<40.){
        float quota=svP.y;
        float k=smoothstep(.0,.12,quota)*(1.-smoothstep(.25,1.8,quota));
        k*=1.-smoothstep(16.,40.,length(cameraPosition-svP));
        k*=1.-smoothstep(.45,.95,abs((vec4(normal,0.)*viewMatrix).y));
        vec2 punto=svP.xz+vec2(.43,.91)*quota;
        outgoingLight+=reflectedLight.directDiffuse*vec3(.19,.42,.49)*k*svCaustica(punto,svOra);
      }
      #include <opaque_fragment>`)
  }
  material.needsUpdate=true
  attivi.set(material,update)
  return update
}
