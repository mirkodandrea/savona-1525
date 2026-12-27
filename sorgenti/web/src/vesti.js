// Gonna e cappuccio del protagonista restano un poco indietro quando il corpo accelera, frena, gira o cade, e poi si assestano.
// Una molla smorzata per ciascuno, appesa al bacino e al capo; lo spostamento va allo shader (figure.js, VESTE) gia' nel riferimento del corpo.
import * as THREE from 'three';
const lim=(v,a,b)=>Math.min(b,Math.max(a,v));
export const VESTI={uVeG:{value:new THREE.Vector4()},uVeO:{value:new THREE.Vector4()},uVeC:{value:new THREE.Vector4()},uVeP:{value:new THREE.Vector4()},uVeB:{value:[new THREE.Vector4(),new THREE.Vector4()]},uVeT:{value:new THREE.Vector2()},uVeL:{value:[0,1,2,3].map(()=>new THREE.Vector3(0,-9,0))},uRes:{value:0},uVeN:{value:1},uVeH:{value:0},uVeF:{value:new THREE.Vector3()},uVeS:{value:new THREE.Vector4()},uVeK:{value:[0,1,2].map(()=>new THREE.Vector4())}};      // uVeS: il piano della tracolla; sotto la cinghia la stoffa e' tenuta ferma
// Lo stesso disegno serve al gioco (figure.js) e al manichino della palestra (lab.js): DIR porta una direzione dal riposo alla posa.
export const STOFFA=` uniform vec4 uVeG,uVeC,uVeO,uVeP; uniform vec4 uVeB[2]; uniform vec3 uVeL[4]; uniform vec2 uVeT; uniform float uRes,uVeN,uVeH; uniform vec3 uVeF; uniform vec4 uVeS; uniform vec4 uVeK[3];
 // pieghe che corrono: onde lungo il giro della stoffa, piu' ampie verso l'orlo
 vec3 pieghe(vec3 r,float k,float a){ float t=atan(r.x,r.z), l=length(r.xz); vec2 n=r.xz/max(l,.001); float o=sin(t*4.+uVeF.x)+.6*sin(t*7.-uVeF.x*1.37+1.); return vec3(n.x*o,.45*sin(t*3.-uVeF.x*.9),n.y*o)*a*k; }
 // la stoffa va dove la porta l'inerzia; dalla parte in cui finirebbe contro il corpo si ferma quasi subito
 vec3 scosta(vec3 q,vec3 r,vec4 d,float k,float g,float fr){ float l=length(r.xz); vec2 n=r.xz/max(l,.001); float v=dot(d.xz,n); vec3 m=vec3(d.x,d.y,d.z); m.xz-=n*min(v,0.)*fr; m.xz+=n*max(d.y,0.)*.22; m.xz+=vec2(n.y,-n.x)*l*g; return q+m*k; }
`;
export const DRAPPO=` if(rP.y>1.06&&rP.y<1.50&&abs(rP.x)<.21){ vec3 d=vec3(rP.x*.55,.10,rP.z-.0); d/=max(length(d),.02); d.z*=d.z>0.?1.:.35; qP+=DIR(d)*uRes*smoothstep(1.06,1.27,rP.y)*(1.-smoothstep(1.34,1.50,rP.y))*(1.-smoothstep(.13,.21,abs(rP.x))); }      // il petto che si gonfia
 { int t=tS, kv=kS; if(t==5&&kv!=10&&rP.y>1.05){ float ax=abs(rP.x), f=smoothstep(1.065,1.13,rP.y)*(1.-smoothstep(1.17,1.38,rP.y))*(1.-smoothstep(.17,.22,ax)), m=smoothstep(.22,.33,ax); vec3 n=nS; if(dot(uVeS.xyz,uVeS.xyz)>.5) f*=mix(.22,1.,smoothstep(.022,.085,abs(dot(uVeS.xyz,rP)-uVeS.w))); qP+=DIR(n*(f*mix(.007,.020,smoothstep(1.12,1.27,rP.y))+m*.014)+pieghe(rP,f*.95+m*.55,uVeF.y)); qP=scosta(qP,DIR(rP-vec3(0.,rP.y,.02)),uVeG,f*.62,uVeT.x*.9,.75); }
   // la pelle del braccio sotto la manica rientra: a gomito piegato forava il lino
   if(t==0&&rP.y>1.&&abs(rP.x)>.24&&abs(rP.x)<.44) qP-=DIR(nS)*.022*smoothstep(.24,.28,abs(rP.x))*(1.-smoothstep(.40,.44,abs(rP.x)));
   // maniche: la stoffa larga resta indietro rispetto al braccio e pende sotto; polso e spalla la tengono
   if((t==8||t==5&&kv!=10)&&abs(rP.x)>.19){ float s=rP.x>0.?1.:-1., a=clamp(dot(vec2(abs(rP.x)-.19,1.42-rP.y),vec2(.62,.785))/.52,0.,1.), w=t==8?sin(3.1416*pow(a,.8)):smoothstep(.02,.24,a)*.9; vec3 N=DIR(nS); N/=max(length(N),.001); vec4 B=rP.x>0.?uVeB[0]:uVeB[1]; float l=length(B.xyz); vec3 m=B.xyz+vec3(0.,-.010,0.)+N*(.30*l*sin(a*17.+uVeF.x*1.3+s)+uVeF.y*.35*sin(a*13.-uVeF.x+atan(nS.z,nS.x)*2.)); m-=N*min(dot(m,N),0.)*.78; qP+=m*w; }
   if((t==4||t==5)&&rP.y<1.03){ float k=clamp((1.03-rP.y)/.32,0.,1.); qP=scosta(qP,DIR(rP-vec3(0.,rP.y,.02)),mix(uVeG,uVeO,smoothstep(.35,1.,k)),k*sqrt(k),uVeT.x,.80)+DIR(pieghe(rP,k*k,uVeF.y));
     // la coscia che sale porta su la stoffa invece di bucarla
     vec3 E=DIR(vec3(rP.x,0.,rP.z-.02)); for(int i=0;i<2;i++){ vec3 a=uVeL[i*2], b=uVeL[i*2+1]-a; float L=length(b); b/=max(L,.001); vec3 d=qP-a; float h=dot(d,b)/max(L,.001); vec3 e=E+vec3(0.,1.6*max(dot(E,b),0.),0.); e-=b*dot(e,b); e/=max(length(e),.001); d-=b*dot(d,b); float p=dot(d,e), la=length(d-e*p), R=mix(.150,.112,clamp(h,0.,1.));
      float s_=max(0.,R*(1.-.42*la*la/(R*R))-p)*(1.-smoothstep(R*1.2,R*2.1,la))*smoothstep(-.40,-.05,h)*(1.-smoothstep(1.05,1.3,h)); qP+=e*min(s_,.34)*smoothstep(.0,.16,k)*smoothstep(.04,.30,1.+b.y); }
     if(uVeK[0].w>.5){ vec3 d=qP-uVeK[0].xyz, n=uVeK[1].xyz, t=uVeK[2].xyz; float h=dot(d,n), w=1.-pow(dot(d,t)/.23,4.)-pow(dot(d,cross(t,n))/.26,4.); if(w>0.&&h>-.10) qP-=n*max(0.,h+.030)*smoothstep(0.,.35,w); } }
   if((t==4||t==8&&abs(rP.x)<.19)&&rP.y>1.105&&rP.y<1.30) qP-=DIR(nS)*.030*smoothstep(1.118,1.150,rP.y);      // il corpetto non spunta dalla sovramaglia
   else if(t==5&&kv==10){ float k=smoothstep(1.48,1.70,rP.y)*(.50+.50*smoothstep(.06,-.10,rP.z)+.25*smoothstep(.12,.22,rP.z)); qP=scosta(qP,DIR(rP-vec3(0.,rP.y,.03)),uVeC,k,uVeT.y,.86)+DIR(pieghe(rP-vec3(0.,0.,.03),k*smoothstep(.05,-.08,rP.z),uVeF.z));
     /* uVeH: l'orlo davanti si scosta dalla fronte, girando attorno alle orecchie */ if(uVeH>0.){ float h=uVeH*.34*smoothstep(-.03,.10,rP.z)*smoothstep(1.50,1.66,rP.y), ch=cos(h), sh=sin(h); vec2 p=rP.yz-vec2(1.60,-.01); qP+=DIR(vec3(0.,p.x*ch+p.y*sh-p.x,p.y*ch-p.x*sh-p.y)); }
     /* la punta dietro e' vuota: si piega attorno alla nuca e pende verso terra comunque sia girato il capo, e arriva per ultima. Solo vertici del cappuccio (t 5, strato 10) */
     float u=smoothstep(-.015,-.125,rP.z)*smoothstep(1.50,1.66,rP.y); if(u>0.){ float g=2.55-atan(DIR(vec3(0.,0.,1.)).y,DIR(vec3(0.,1.,0.)).y), a=clamp((g-1.05)*.85,0.,1.35)*(1.-smoothstep(3.5,4.2,g))*u*uVeN, ca=cos(a), sa=sin(a), c=1.-.38*u*uVeN; vec2 p=rP.yz-vec2(1.650,-.040); qP+=DIR(vec3(-.25*rP.x*u*uVeN,(p.x*ca+p.y*sa)*c-p.x,(p.y*ca-p.x*sa)*c-p.y))+uVeP.xyz*u; nS.yz=vec2(nS.y*ca+nS.z*sa,nS.z*ca-nS.y*sa); } } }
`;
// La gonna e' di lana grossa: pesa, quindi segue in ritardo, si assesta in un'oscillazione sola e si alza poco. Con uno smorzamento basso (3,6) svolazzava come seta.
// w: pulsazione, c: smorzamento, m: quanto puo' spostarsi (m), aria: trascinamento della corsa, su: quanto si alza cadendo
const molla=(w,c,m,aria,su,g)=>({w,c,m,aria,su,g,x:0,y:0,z:0,vx:0,vy:0,vz:0,px:0,py:0,pz:0,ux:0,uy:0,uz:0,nuovo:true});
export function creaVesti(){
  const G=molla(9.5,9.5,.070,.0050,.0045,.30), C=molla(12.5,4.0,.050,.0036,.0080,.55), O={m:.085,x:0,y:0,z:0,vx:0,vy:0,vz:0}, MA=[0,1].map(()=>molla(14,4.6,.046,.0040,.0040,.42)), PU={m:.085,x:0,y:0,z:0,vx:0,vy:0,vz:0}; let fz=0, amp=0, giro=0, vg=0, y0=null;
  function passo(o,p,dt,lx=0,lz=0){ let ux=(p.x-o.px)/dt, uy=(p.y-o.py)/dt, uz=(p.z-o.pz)/dt; o.px=p.x; o.py=p.y; o.pz=p.z; if(o.nuovo||Math.hypot(ux,uy,uz)>60){ o.nuovo=false; o.ux=o.uy=o.uz=o.x=o.y=o.z=o.vx=o.vy=o.vz=0; return; }
    const k=1-Math.exp(-dt*30); ux=o.ux+(ux-o.ux)*k; uy=o.uy+(uy-o.uy)*k; uz=o.uz+(uz-o.uz)*k; const T=v=>lim(v,-2.2,2.2);
    // l'appiglio cambia velocita', la stoffa no
    o.vx-=T(ux-o.ux)*o.g; o.vz-=T(uz-o.uz)*o.g; o.vy-=T(uy-o.uy)*o.g*(o===C?.75:.45); o.ux=ux; o.uy=uy; o.uz=uz;
    const n=Math.max(1,Math.ceil(dt/.009)), h=dt/n, W=o.w*o.w, ax=-ux*o.aria+lx, az=-uz*o.aria+lz, ay=lim(-uy*o.su,-.012,.09); for(let i=0;i<n;i++){ o.vx+=((ax-o.x)*W-o.vx*o.c)*h; o.vz+=((az-o.z)*W-o.vz*o.c)*h; o.vy+=((ay-o.y)*W-o.vy*o.c)*h; o.x+=o.vx*h; o.y+=o.vy*h; o.z+=o.vz*h; } }
  // oltre la meta' della corsa la stoffa si tende: mai un arresto secco
  const scrivi=(o,u,s,c)=>{ const l=Math.hypot(o.x,o.z), q=l>1e-6?o.m*Math.tanh(l/o.m)/l:0, x=o.x*q, z=o.z*q; u.value.set(x*c-z*s,lim(o.y,o===C?-.006:o===PU?-.035:-.02,o.m*1.1),x*s+z*c,1); };
  return { G, C, uni:()=>[VESTI.uVeO.value,VESTI.uVeC.value], azzera(){ G.nuovo=C.nuovo=MA[0].nuovo=MA[1].nuovo=true; giro=vg=0; y0=null; },
    aggiorna(dt,bacino,capo,yaw,gambe=0,velo=0,bracci=null){ if(dt<=0) return; dt=Math.min(dt,.05);
      // chi gioca lo vede di spalle: a ogni falcata le cosce buttano la gonna da un lato e dall'altro, l'orlo rimbalza e le pieghe corrono lungo il giro
      const q=lim((velo-.6)/5.5,0,1), lat=lim(gambe,-1,1)*(.012*Math.min(1,velo/1.2)+.016*q), cx=Math.cos(yaw), cz=-Math.sin(yaw); fz=(fz+dt*(1.6+velo*1.0))%(Math.PI*200); amp+=(.015*q+Math.min(.012,Math.abs(giro)*.05+Math.hypot(G.vx,G.vz)*.008)-amp)*(1-Math.exp(-dt*(amp>.015*q?3.5:7))); VESTI.uVeF.value.set(fz,amp,amp*.55);
      passo(G,bacino,dt,cx*lat,cz*lat); /* l'orlo segue la stoffa di sopra: arriva dopo e va piu' in la' */ { const n=Math.max(1,Math.ceil(dt/.009)), h=dt/n; for(let i=0;i<n;i++) for(const e of ['x','y','z']){ O['v'+e]+=((G[e]*1.22-O[e])*120-O['v'+e]*14)*h; O[e]+=O['v'+e]*h; } } if(bracci) MA.forEach((o,i)=>passo(o,bracci[i],dt)); passo(C,capo,dt,-cx*lat*.75,-cz*lat*.75); let d=y0===null?0:yaw-y0; y0=yaw; d=Math.atan2(Math.sin(d),Math.cos(d)); giro-=lim(d,-.5,.5)*.42; const n=Math.max(1,Math.ceil(dt/.009)), h=dt/n; for(let i=0;i<n;i++){ vg+=(-giro*110-vg*13)*h; giro+=vg*h; }
      { const n=Math.max(1,Math.ceil(dt/.009)), h=dt/n; for(let i=0;i<n;i++) for(const e of ['x','y','z']){ PU['v'+e]+=((C[e]*1.5-PU[e])*62-PU['v'+e]*3.4)*h; PU[e]+=PU['v'+e]*h; } }
      const s=Math.sin(yaw), c=Math.cos(yaw), g=.30*Math.tanh(giro/.30); scrivi(G,VESTI.uVeG,s,c); scrivi(O,VESTI.uVeO,s,c); scrivi(C,VESTI.uVeC,s,c); scrivi(PU,VESTI.uVeP,s,c); MA.forEach((o,i)=>scrivi(o,{value:VESTI.uVeB.value[i]},s,c)); VESTI.uVeT.value.set(g,g*.95); } };
}
