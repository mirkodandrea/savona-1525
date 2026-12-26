window.NOSCIA=1;
(()=>{ const s=savona,e=s.eroe,B=BANCO,V=B.V;
 // fermo immagine: camera, ora, sole; lui resta dov'e' (p, yaw) se dato
 window.VEDI=async(n,{p,q,f=40,ora=10,sole=null,eroe,yaw=0,carica=14,esp=1}={})=>{ B.sole(...(sole||[null])); s.imposta(ora,true); e.velato=!eroe; B.metti(eroe||[p[0],Math.max(3,B.giu(p[0],p[2])),p[2]],yaw); B.cam=()=>({p,q,f}); s.cinema.taglio=true; s.cinema.esp=esp; await B.carica(carica); await FOTO(n); };
})();
