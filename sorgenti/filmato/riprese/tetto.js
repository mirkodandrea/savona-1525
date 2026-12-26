// La rincorsa: piedi da vicino sull'ardesia, sole basso dietro, da sinistra a destra come nella posa finale
(()=>{ const s=savona,e=s.eroe,B=BANCO,{lisc,mix}=B,T=s.tasti,R=RIPRESE,PI=Math.PI,G=PI/180,V=B.V;
 window.RINC=(p,a,o={})=>{ const c={n:150,el:9,fuori:18,dist:1.5,h:.32,qh:.30,av:.25,f:40,lento:1/45,salto:1/60,ora:17.6,grande:0,oro:0,esp:.85,...o}, d=[Math.sin(a),Math.cos(a)], la=o.lato||1, v=[d[1]*la,-d[0]*la];
  const az=c.fuori*G, sx=v[0]*Math.cos(az)-v[1]*Math.sin(az), sz=v[1]*Math.cos(az)+v[0]*Math.sin(az);
  return {ora:c.ora,sole:[sx,sz,c.el],n:c.n,fissa:1,libera:c.libera,esp:c.esp,p,a,carica:60,prima:()=>{ for(let i=0;i<9;i++) e.visti.add(i); window.CIELORO.value=c.oro; window.SOLEGRANDE.value=c.grande; if(c.disco) window.DISCOF.value=c.disco; window.RAGGIOF.value=((c.raggio||2.563)/2.563)**2; if(c.senza) UCC(false); },
   prepara(){ this.p[1]=B.giu(p[0],p[2],p[1]+4)+.03; B.metti(this.p,a); },
   ogni(j,S){ if(j<2) return; if(e.stato==='terra'&&S.vol) return; T.add('KeyW'); T.add('ShiftLeft'); const t=Math.max(-.25,Math.min(.25,((e.pos.x-p[0])*v[0]+(e.pos.z-p[2])*v[1])*.5)); s.dir=[a+PI+t*0,-.12]; B.salta(S,c.ant||.75,c.giu||1.2); if(e.stato==='aria'&&!S.vol){ S.vol=1; S.jv=j; S.nota.push('stacco@'+j+' '+e.pos.toArray().map(x=>x.toFixed(1))); } },
   cam(j,S){ const q=e.pos; S.y??=q.y; if(!S.vol) S.y+=(q.y-S.y)*.25; else S.y+=(q.y-S.y)*(c.sy??.10); const l=S.vol?Math.min(1,(j-S.jv)/14):0; const x=q.x,z=q.z; return {p:[x-v[0]*c.dist+d[0]*(c.lat||0),S.y+c.h,z-v[1]*c.dist+d[1]*(c.lat||0)],q:[x+d[0]*c.av,S.y+c.qh+l*(c.alza||.25),z+d[1]*c.av],f:c.f,near:.35}; },
   dt:(j,S)=>S.vol?c.salto:c.lento }; };
 const TE={a:[[-24.72,21.02,-348.2],.281],b:[[-45.82,18.53,-349.29],6.244],c:[[-56.75,19.56,-331.43],4.98],d:[[107.82,23.73,-451.06],1.038],e:[[3.88,20.72,-366.49],4.952],f:[[53.81,21.96,-408.23],1.57]};
 for(const k in TE) R['r_'+k]=RINC(...TE[k]);
})();
{ const K=(a,b,h)=>[-14.5+.671*a+.742*b,h,-14.5+.742*a-.671*b], A=Math.atan2(-.671,-.742);
 // sul colmo del duomo verso la facciata: ardesia, mare e sole a ponente. A .9 m dal colmo, per lasciare la croce alle spalle
 RIPRESE.tetto5=RINC(K(9.5,.9,45.5),A,{el:7,fuori:-13,dist:2.1,h:.12,qh:.42,ora:18,oro:.6,n:100}); }
// la rincorsa sulla terrazza della torre di San Giorgio, da destra a sinistra, stesso sole della posa finale
RIPRESE.torre7=RINC([180.0,40,-235.0],Math.atan2(.695,.719),{lato:-1,el:6,fuori:4,esp:1,dist:1.9,h:.12,qh:.45,ora:18,oro:.7,grande:1,disco:1.6,raggio:4,senza:1,n:80});
