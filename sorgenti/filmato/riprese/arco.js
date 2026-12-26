// dove sta l'arco del quadro 110 del vicolo: raggi dai pixel (1920x1080) alla scena
(async()=>{ try{ const s=savona,B=BANCO,R=VIC(),S={nota:[]}; s.imposta(R.ora,true); R.prima(S); B.metti(R.p,0); await B.carica(60); await R.prepara(S);
 for(let j=0;j<=110;j++){ R.ogni(j,S); s.cinema.taglio=true; B.cam=()=>R.cam(j,S); await B.quadro(1/30); }
 const w=R.cam(110,S), V3=s.cam.position.constructor; const o=new V3(...w.p), f=new V3(...w.q).sub(o).normalize(), rx=new V3().crossVectors(f,new V3(0,1,0)).normalize(); console.log('cam',w.p,'f',w.f,'rollio',w.rollio);
 for(const sg of [1,-1]){ const X=rx.clone().applyAxisAngle(f,sg*(w.rollio||0)), Y=new V3().crossVectors(X,f), T=Math.tan(w.f*Math.PI/360); console.log('segno',sg);
 for(const [n,x,y] of [['chiave',435,790],['lacuna',510,830],['imposta sin',240,1050],['concio des',560,930],['facciata sopra',430,560]]){ const d=f.clone().addScaledVector(X,(x/960-1)*T*16/9).addScaledVector(Y,(1-y/540)*T).normalize(); const h=s.lancia(o,d,60); console.log(n,h?h.point.toArray().map(v=>v.toFixed(2)).join(',')+' a '+h.distance.toFixed(2)+' '+(h.object?.name||'')+' n '+(h.face?h.face.normal.toArray().map(v=>v.toFixed(2)):''):'-'); } }
 }catch(x){ console.log(x.stack); } })()
