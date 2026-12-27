// Il viso vivo. Tre cose: (1) al caricamento, quanto ogni vertice segue la mandibola, dov'e' l'interno della bocca e un fondale che chiude il cavo orale;
// (2) nello shader, micro-movimenti, parlato ed espressioni spostando i vertici nello spazio di riposo, e disegno di denti e pieghe; (3) sul processore, l'umore di ciascuno.
// Sul processore si decide solo l'umore: il ritmo delle sillabe e la vita minuta li calcola la scheda video dal tempo del gioco (in pausa si ferma tutto).
// iEsp = sorriso (-1 fastidio .. 1), sopracciglia (-1 aggrottate .. 1 alzate), occhi (-1 chiusi .. 1 spalancati), parlato (0..1)
// iEs2 = bocca aperta, denti stretti, affanno, attenzione di chi ascolta (tutti 0..1)

const sm=(a,b,x)=>{ const k=Math.min(1,Math.max(0,(x-a)/(b-a))); return k*k*(3-2*k); };

// ---------------------------------------------------------------- le palpebre del protagonista
// orlo di sopra e di sotto misurati sulla maglia (x, y); il centro del bulbo; ogni punto della pelle ruota attorno al bulbo, tanto piu' quanto e' vicino all'orlo
const PSU=[[.0195,1.6415],[.0222,1.6436],[.0264,1.6449],[.0321,1.6456],[.0379,1.6451],[.0418,1.6439],[.0445,1.6415]], PGI=[[.0195,1.6415],[.0206,1.6406],[.0222,1.6392],[.0272,1.6380],[.0306,1.6379],[.0352,1.6378],[.0385,1.6384],[.0433,1.6401],[.0445,1.6415]], BUL=[1.6441,.1316];
const lungo=(T,x)=>{ if(x<=T[0][0]) return T[0][1]; for(let i=1;i<T.length;i++) if(x<=T[i][0]){ const [a,b]=T[i-1],[c,d]=T[i]; return b+(d-b)*(x-a)/(c-a); } return T.at(-1)[1]; };
function palpebra(ax,y,z){ if(z<BUL[1]+.002||Math.abs(ax-.032)>.024) return [0,0]; const ang=q=>Math.atan2(q-BUL[0],.0133), f=Math.atan2(y-BUL[0],z-BUL[1]), u=ang(lungo(PSU,ax)), g=ang(lungo(PGI,ax)), chiude=u-g; if(chiude<=0) return [0,0];
  const m=(u+g)/2; return f>m?[chiude*.90*(1-sm(u+.045,u+.40,f)),0]:[0,chiude*.14*(1-sm(-g+.045,-g+.45,-f))]; }

// ---------------------------------------------------------------- la maglia
// P: int16 (x,y,z,w)*n; tipo(k): 0 pelle, 1 occhio, poi capelli e panni; I: indici; v: le misure del viso
export function maglia(P,n,tipo,I,v,fine,palpebre){
  const S=1/16000, b=v[3]-.005 /* dove le labbra si toccano davvero */, mento=v[5], zN=v[7], zO=v[2], F=new Uint8Array((n+1400)*4), x=k=>P[k*4]*S, y=k=>P[k*4+1]*S, z=k=>P[k*4+2]*S;
  // le due labbra quasi si toccano: a quale appartiene un vertice lo dice la strada lungo la pelle (da sopra a sotto si passa solo per gli angoli), non la quota
  const dentro=k=>tipo(k)===0&&Math.abs(x(k))<.045&&Math.abs(y(k)-b)<.024&&z(k)>zO-.05, id=new Int32Array(n).fill(-1), nodi=[], chiave=new Map();
  for(let k=0;k<n;k++){ if(!dentro(k)) continue; const c=P[k*4]+','+P[k*4+1]+','+P[k*4+2]; let i=chiave.get(c); if(i===undefined){ i=nodi.length; chiave.set(c,i); nodi.push({k,v:new Set(),d:[1e9,1e9]}); } id[k]=i; }
  const vicini=[]; for(let t=0;t<I.length;t+=3){ const a=I[t],c=I[t+1],d=I[t+2]; for(const [p,q] of [[a,c],[c,d],[d,a]]) if(id[p]>=0&&id[q]>=0&&id[p]!==id[q]){ nodi[id[p]].v.add(id[q]); nodi[id[q]].v.add(id[p]); } if(id[a]>=0||id[c]>=0||id[d]>=0) vicini.push([a,c,d]); }
  for(const s of [0,1]){ let coda=[]; nodi.forEach((q,i)=>{ const h=y(q.k)-b; if(s?h<-.008:h>.008){ q.d[s]=0; coda.push(i); } });
    for(let giro=0;coda.length&&giro<200;giro++){ const poi=[]; for(const i of coda){ const q=nodi[i]; for(const j of q.v){ const r=nodi[j], d=q.d[s]+Math.hypot(x(q.k)-x(r.k),y(q.k)-y(r.k),z(q.k)-z(r.k)); if(d<r.d[s]-1e-6){ r.d[s]=d; poi.push(j); } } } coda=poi; } }
  // dentro la bocca: cio' che visto di fronte e' coperto da altra pelle
  const coperto=k=>{ const px=x(k)+1.3e-5, py=y(k)+2.1e-5, pz=z(k); for(const [a,c,d] of vicini){ if(a===k||c===k||d===k) continue; const ax=x(a),ay=y(a),ux=x(c)-ax,uy=y(c)-ay,vx=x(d)-ax,vy=y(d)-ay, det=ux*vy-uy*vx; if(Math.abs(det)<1e-10) continue; const s=((px-ax)*vy-(py-ay)*vx)/det, t=(ux*(py-ay)-uy*(px-ax))/det; if(s<0||t<0||s+t>1) continue; if(z(a)+s*(z(c)-z(a))+t*(z(d)-z(a))>pz+.0022) return true; } return false; };
  for(let k=0;k<n;k++){ const t=tipo(k); if(t===1) continue; const px=x(k), py=y(k), pz=z(k), ax=Math.abs(px); if(py>b+.03||py<mento-.055||ax>.09||pz<zO-.11) continue;
    let w=1-sm(b-.022,b+.022,py), sopra=0, sotto=0; const q=id[k]>=0?nodi[id[k]]:null;
    if(q){ const giu=q.d[1]<q.d[0]?1:0, m=(1-(palpebre?sm(.007,.028,ax) /* da vicino: la bocca si apre a lente, non a rettangolo */:sm(.021,.031,ax)))*(1-sm(.017,.024,Math.abs(py-b))); w+=(giu-w)*m; const mm=(1-sm(.022,.033,ax))*(1-sm(.006,.016,Math.abs(py-b))); sopra=mm*(1-giu); sotto=mm*giu; }
    w*=sm(zO-.095,zO-.04,pz)*sm(mento-.042,mento-.004,py+Math.max(0,zN-.022-pz)*.30)*(1-sm(.056,.085,ax));
    F[k*4]=Math.round(w*255); F[k*4+2]=Math.round(sopra*255); F[k*4+3]=Math.round(sotto*255); if(q&&ax<.028&&Math.abs(py-b)<.019&&coperto(k)) F[k*4+1]=255; }
  if(palpebre) for(let k=0;k<n;k++){ if(tipo(k)!==0) continue; const [su,giu]=palpebra(Math.abs(x(k)),y(k),z(k)); if(su>0) F[k*4+2]=Math.round(su*255); if(giu>0) F[k*4+3]=Math.round(giu*255); }
  // il fondale: un piccolo schermo dietro tutto, per non vedere mai attraverso la testa. Poi i denti veri (due archi curvi) e la lingua: stanno qui,
  // costruiti al caricamento, cosi' non si toccano i dati dei corpi. Tipi: 22 denti di sopra (fermi col cranio), 23 di sotto e 24 lingua (con la mandibola); da 0 a 13 sono i materiali di corpi.py
  const nv=[], tri=[], sc=(v[1]-v[5])/.118 /* le teste dei bambini sono piu' piccole */, unisci=(a,c,d,e)=>tri.push(a,c,d,c,e,d);
  // denti, lingua e fondale si misurano dalla faccia davanti delle labbra (dal naso no: uno adunco li spingeva fuori dalla bocca)
  let zL=-9; for(let k=0;k<n;k++) if(tipo(k)===0&&Math.abs(x(k))<.012*sc&&Math.abs(y(k)-b)<.016*sc) zL=Math.max(zL,z(k));
  const griglia=(nc,nr,punto,verso)=>{ const a=n+nv.length; for(let r=0;r<nr;r++) for(let c=0;c<nc;c++){ const q=punto(c,r); nv.push({...q,p:[q.p[0]*sc,b+q.p[1]*sc,zL+(q.p[2]+.0124)*sc]}); } for(let r=0;r<nr-1;r++) for(let c=0;c<nc-1;c++){ const k=a+r*nc+c; if(verso>0) unisci(k,k+1,k+nc,k+nc+1); else unisci(k,k+nc,k+1,k+nc+1); } };
  griglia(3,4,(c,r)=>({p:[(c-1)*.028,[.018,.002,-.006,-.022][r],-(c===1?.056:.062)],n:[0,0,1],w:r>1?1:0,t:0,dentro:1,ao:.5}),-1);
  const colonne=fine?[0,.14,.5,.86,1]:[0,.5,1], righe=fine?[0,.14,.55,1]:[0,.25,1];
  for(const sotto of [0,1]) for(const lato of [-1,1]){ let u=0;
    (sotto?[.0050,.0052,.0060,.0058,.0054]:[.0078,.0060,.0064,.0058,.0054]).forEach((largo,dente)=>{ const u0=u; u+=largo;
      griglia(colonne.length,righe.length,(c,r)=>{ const f=colonne[c], h=righe[r], orlo=f===0||f===1, x=lato*(u0+f*largo), bombo=Math.sin(Math.PI*f);
        const taglio=(orlo&&r===0?.0009:0)-(dente===2&&f===.5&&r===0?.0006:0)+(r===0?.3:0)*0, curva=3.4*x*x, y=sotto?.0019+curva-taglio-h*.0080:-.0036+curva+taglio+h*.0078;
        const z=-(sotto?.0276:.0261)-19*x*x+bombo*.0010-(orlo?.0004:0)-(r===0?.0005:0), nx=26*x+lato*(f-.5)*1.1, ny=r===0?(sotto?.55:-.55):0;
        const om=(dente<2?.80:dente===2?.66:dente===3?.48:.32)*(orlo?.62:1); return {p:[x,y,z],n:[nx,ny,1],w:sotto,t:sotto?23:22,ao:om}; },(sotto?-1:1)*lato); }); }
  const nl=fine?7:4, nf=fine?5:3;      // la lingua: un dorso largo col solco in mezzo, dietro i denti di sotto
  griglia(nl,nf,(c,r)=>{ const a=c/(nl-1)*2-1, h=r/(nf-1), x=a*.0180*(.6+.4*Math.sin(Math.PI*(.25+h*.5))), y=-.0010+.0046*(1-a*a)*Math.sin(Math.PI*(.2+h*.6))-(Math.abs(a)<.1?.0007:0)+h*.001; return {p:[x,y,-.0292-h*.024],n:[a*.5,1,.45-h*.6],w:1,t:24,ao:.90-.55*h}; },1);
  // le ciglia del protagonista: fili veri, piantati sull'orlo delle palpebre misurato qui sopra; ciascuno porta il peso del punto di pelle su cui sta, e gira con la palpebra
  if(palpebre) for(const lato of [-1,1]) for(const [orlo,sopra,quante] of [[PSU,true,34],[PGI,false,20]]) for(let j=0;j<quante;j++){ const caso=a=>{ const v=Math.sin(j*91.7+a*37.3+lato*5.1+(sopra?0:11))*43758.5453; return v-Math.floor(v); }, ax=.0215+(.0445-.0215)*(j+caso(1)*.7)/quante, py=lungo(orlo,ax);
    let kk=-1, zz=-9; for(let k=0;k<n;k++) if(tipo(k)===0&&x(k)*lato>0&&Math.abs(Math.abs(x(k))-ax)<.0026&&Math.abs(y(k)-py)<.0011&&z(k)>zz&&z(k)<BUL[1]+.03){ zz=z(k); kk=k; } if(kk<0) continue;
    const esterno=(ax-.0215)/.023, lungo_=(sopra?.0042:.0022)*(.65+.55*caso(2))*(.55+.75*Math.sin(Math.PI*Math.min(1,.15+esterno*.8))), dx=lato*(ax-.032)*.55+(caso(3)-.5)*.0012, w=sopra?.00030:.00018, a=n+nv.length;
    const p=(t,s)=>[lato*ax+dx*t*lungo_/.0042+s*w*(1-t), py+(sopra?1:-1)*lungo_*(t*.25+t*t*.55)*(sopra?.9:.8), zz+.0002+lungo_*(t*.95-t*t*.20)];
    for(const [t,s] of [[0,-1],[0,1],[.55,-1],[.55,1],[1,0]]) nv.push({p:p(t,s),n:[0,sopra?.5:-.5,1],w:0,t:25,ao:sopra?.9:.6,da:kk});
    tri.push(a,a+1,a+2,a+2,a+1,a+3,a+2,a+3,a+4); }
  nv.forEach((q,i)=>{ const k=n+i; F[k*4]=Math.round(q.w*255); if(q.dentro) F[k*4+1]=255; if(q.da!==undefined){ F[k*4+2]=F[q.da*4+2]; F[k*4+3]=F[q.da*4+3]; F[k*4]=F[q.da*4]; } });
  // la sacca della bocca di MakeHuman e' poco profonda e coprirebbe denti e lingua: i suoi vertici di fondo (quelli che toccano solo altro interno) si spingono piu' indietro
  const posto=k=>P[k*4]+','+P[k*4+1]+','+P[k*4+2], dentroBocca=new Set(); for(let k=0;k<n;k++) if(F[k*4+1]) dentroBocca.add(posto(k));
  const fuori=new Set(); for(let q=0;q<I.length;q+=3){ const T=[I[q],I[q+1],I[q+2]].map(posto); if(T.some(x=>!dentroBocca.has(x))) for(const x of T) fuori.add(x); }
  const fondo=[]; if(fine) for(let k=0;k<n;k++) if(F[k*4+1]&&!fuori.has(posto(k))) fondo.push(k);
  return {F:F.subarray(0,(n+nv.length)*4),nv,tri,fondo,arretra:.020*sc}; }

// ---------------------------------------------------------------- shader: vertici
// Richiede VOLTO (uOc, uBo, sorte). VISO 2: tutto, con le normali corrette; VISO 1: mandibola, bocca, sopracciglia.
export const VISO_V=`
uniform vec4 uOcchi;   // nelle scene recitate: il punto del mondo che il protagonista guarda (w: quanto); li' non batte le palpebre
#ifdef VISO
attribute vec4 aF,iEsU; vec4 iEsp,iEs2;
// i due quartetti dell'umore viaggiano in un attributo solo (due valori per numero, vedi scrivi in figure.js): il posto liberato serve al portamento
void scompatta(){ vec4 b=floor((iEsU+2048.)/4096.); iEs2=b/1024.; iEsp=(iEsU-b*4096.)/1024.; } flat varying vec4 vEx; varying vec4 vBoc;
float dado(float n){ n=fract(n*.1031); n*=n+33.33; n*=n+n; return fract(n); }
float onda(float t,float s){ float i=floor(t),f=fract(t); f=f*f*(3.-2.*f); float k=mod(i,4096.)+floor(s*997.)*7.; return mix(dado(k),dado(k+1.),f)*2.-1.; }
float tratto(float v){ return sign(v)*smoothstep(.18,.85,abs(v)); }   // lunghe quieti, poi un movimento
float eSor,eBro,eOcc,eTon,eLar,ePre,eDen,eSqu,eResp,eIng,eGiu,eBat; vec2 eAsi,eMic,eMio;
float g2(float a,float b){ return exp(-(a*a+b*b)); }
void visoStato(){
 vec4 h=sorte(iCol.w,iVar.y,iVar.z,11.); float t=uTe;
 eAsi=vec2(1.)+(h.zw-.5)*.45;
 // vita minuta: canali lenti e scorrelati, diversi da persona a persona
 float mS=tratto(onda(t*(.19+.09*h.x),h.y)), mB=tratto(onda(t*(.27+.14*h.y),h.z)), mL=tratto(onda(t*(.13+.08*h.z),h.w)), mQ=tratto(onda(t*(.33+.12*h.w),h.x+.37));
 eMio=vec2(tratto(onda(t*.41,h.x+.61)),tratto(onda(t*.37,h.y+.83)));
 // parlato: sillabe di durata e forza irregolari, chiusure, pause fra le frasi
 float par=iEsp.w, ap=0., to=0., la=0., ch=0., acc=0.;
 if(par>.01){ float u=t*(3.7+1.1*h.x)+h.y*37.+onda(t*1.7,h.z)*.42, n=floor(u), f=fract(u), k=mod(n,4096.)+floor(h.w*997.)*13.;
  float frase=smoothstep(-.66,-.42,onda(t*.55,h.z+.21)), a0=dado(k), a=a0<.14?0.:.25+.75*dado(k+31.);
  ap=a*pow(max(0.,sin(3.14159*f)),.8)*frase*par; ch=a0<.14?sin(3.14159*f)*frase*par:0.;
  float s=smoothstep(.55,1.,f); to=mix(step(.66,dado(k+57.)),step(.66,dado(k+58.)),s)*frase*par; la=mix(step(.68,dado(k+91.)),step(.68,dado(k+92.)),s)*frase*par*(1.-to);
  acc=smoothstep(.15,.75,onda(t*1.25,h.x+.9))*frase*par; }
 // respiro, con la fase che scivola: il ciclo non si riconosce
 float fr=t*(.24+.07*h.w+.55*iEs2.z)+h.x*7.+onda(t*.11,h.y+.5)*.35; eResp=sin(6.2832*fr);
 // deglutizione: di rado
 { float T_=13.+17.*h.z, c=t/T_+h.w, i=floor(c), x=(fract(c)*T_-dado(mod(i,4096.)+h.x*711.)*(T_-1.))/.62; eIng=x>0.&&x<1.?sin(3.14159*x):0.; eIng*=1.-min(1.,par+iEs2.z+iEs2.y); }
 eBat=battito(uPe.y<.5&&uCh.y<.5?vec4(.31,.62,.17,.5):sorte(iCol.w,iVar.y,iVar.z,7.))*(1.-uOcchi.w);
 eSor=clamp(iEsp.x+mS*.14,-1.,1.); eBro=clamp(iEsp.y+mB*.20+acc*.34,-1.,1.); eOcc=iEsp.z;
 float asc=iEs2.w*smoothstep(.35,.9,onda(t*.7,h.y+.71)); eSor=min(1.,eSor+asc*.34); eBro=min(1.,eBro+iEs2.w*smoothstep(.55,.95,onda(t*.9,h.z+.43))*.45);
 eTon=to;
#ifdef PALP
 eTon=max(eTon,clamp(-iEsp.x*2.-1.,0.,1.));   // solo lui: sotto -.5 il «sorriso» arrotonda le labbra (la «o» della sorpresa)
#endif
 eLar=la; ePre=clamp(max(-mL,0.)*.5*(1.-min(1.,par+iEs2.x+iEs2.z))+ch,0.,1.); eDen=iEs2.y; eSqu=clamp(max(eSor,0.)*.75+eDen*.6+mQ*.20,-.2,1.);
 eMic=vec2(mS,mB);
 // apertura della mandibola, in radianti
 eGiu=ap*.090+iEs2.x*.135+iEs2.z*(.040+.030*max(0.,eResp))+max(mL,0.)*.010*(1.-par)+max(eSor-.3,0.)*.040;
#ifdef PALP
 { float se=clamp(-iEsp.y*2.-1.,0.,1.)*(1.-min(1.,iEs2.x*8.+par+iEs2.z*3.)); eGiu*=1.-se; ePre=max(ePre,se*.8); }   // sopracciglia giu' e bocca a riposo: labbra premute
#endif
 eGiu*=1.-.34*uCh.x;   // visi piu' piccoli: con la stessa apertura sembrano smorfie
#if VISO<2
 eGiu*=.62;   // sui telefoni la maglia e' rada: la bocca si apre meno
#endif
 vEx=vec4(eSor,eBro,eSqu,eOcc);
}
// spostamento della pelle, senza la mandibola
vec3 moto(vec3 p){ float sx=p.x<0.?-1.:1., ax=abs(p.x), lato=p.x<0.?eAsi.x:eAsi.y, mio=p.x<0.?eMio.x:eMio.y; vec3 d=vec3(0.);
 float av=smoothstep(uBo.w-.075,uBo.w-.045,p.z), S=clamp(eSor*lato+mio*.07,-1.,1.), P=max(S,0.), B=clamp(eBro*lato+mio*.10,-1.,1.);
#ifdef PALP
 P*=1.45;
#endif

 float c=g2((ax-.027)/.013,(p.y-uBo.x+.004)/.012)*av;                              // angoli della bocca
 d.y+=c*S*(S>0.?.0062:.0030); d.x+=sx*c*(P*.0040+eLar*.0016+eDen*.0022); d.z-=c*(P*.0030+eLar*.0006);
 float gu=g2((ax-.034)/.018,(p.y-uOc.y+.034)/.016)*av;                         // guance
 d.y+=gu*P*.0042; d.z+=gu*P*.0022;
 float lb=g2(ax/.027,(p.y-uBo.x+.004)/.013)*av;                                     // labbra: tonde, strette
 d.x-=p.x*lb*(eTon*.20+ePre*.03); d.z+=lb*(eTon*.0028-ePre*.0012);
 float bs=(1.-smoothstep(.050,.066,ax))*smoothstep(uOc.y+.006,uOc.y+.015,p.y)*smoothstep(uOc.z-.035,uOc.z-.012,p.z)*exp(-pow((p.y-uOc.y-.021)/.015,2.));   // sopracciglia
 float in_=exp(-pow((ax-.012)/.015,2.)), es=exp(-pow((ax-.037)/.016,2.)), su=max(B,0.), ag=max(-B,0.);
#ifdef PALP
 su*=1.6; ag*=1.25;   // da vicino le sopracciglia devono dire la sorpresa e la decisione
#endif

 d.y+=bs*(su*(.0058*in_+.0050*es)-ag*(.0042*in_+.0011*es)-eBat*.0009+eDen*.0010*es); d.x-=sx*bs*in_*ag*.0022; d.z+=bs*in_*ag*.0009;
#if VISO>1
 float pl=g2((ax-uOc.x)/.014,(p.y-uOc.y+.0100)/.0055)*av*smoothstep(uOc.z-.02,uOc.z,p.z);      // palpebra di sotto
 d.y+=pl*max(eSqu,0.)*.0013;
 float na=g2((ax-.015)/.007,(p.y-uBo.z)/.008)*smoothstep(uBo.w-.04,uBo.w-.015,p.z);            // narici
 d.x+=sx*na*(eResp*(.00045+.0009*iEs2.z)+eDen*.0006);
#endif
 return d; }
vec3 espressione(vec3 p,vec3 q,inout vec3 n,int t){
 vBoc=vec4(q,aF.y);
 if(p.y<uBo.y-.09||abs(p.x)>.2) return q;
 visoStato();
#if VISO<2
 vBoc.w*=smoothstep(.004,.024,eGiu);      // maglia rada: a bocca chiusa l'interno non deve tingere le labbra
#endif
 if(t==1) return q;
 // a bocca chiusa denti e lingua si raccolgono in un punto dentro la testa: non costano e non possono spuntare
 if(t>21&&t<25&&eGiu+eDen*.03+eLar*.006+max(eSor-.3,0.)*.03<.008) return vec3(0.,uOc.y,uOc.z-.07);
 #ifdef PALP
 if(t==23||t==24) q.y-=.0036; else if(t==22) q.y+=.0008;   // a bocca aperta si vedono i denti di sopra; quelli di sotto stanno dietro il labbro
#endif
 if((t==0||t==25)&&p.z>uOc.z-.08){ vec3 d=moto(p);   // dietro (nuca, orecchie) non si muove nulla: non si calcola
#if VISO>1
  // la normale segue la pelle che si e' mossa
  vec3 a=normalize(cross(n,abs(n.y)<.9?vec3(0.,1.,0.):vec3(1.,0.,0.))), b=cross(n,a); const float E=.0035;
  vec3 m=cross(a*E+moto(p+a*E)-d,b*E+moto(p+b*E)-d); if(dot(m,m)>1e-14) n=normalize(m);
#endif
#ifdef PALP
  // le palpebre: pelle vera che gira attorno al bulbo
  float pal=0.; if(p.y>uOc.y-.022){ float K=clamp(.13+max(eBat,max(-eOcc,0.))*.90-max(eOcc,0.)*.46+max(eSqu,0.)*.10,-.48,1.); pal=aF.w*(K*.8+.4*max(eSqu,0.))-aF.z*K; if(pal!=0.){ float s=sin(pal), c=cos(pal); vec2 o=vec2(1.6441,.1316), r=q.yz-o; q.yz=o+vec2(c*r.x+s*r.y,-s*r.x+c*r.y); n.yz=vec2(c*n.y+s*n.z,-s*n.y+c*n.z); } }
#endif
  // labbra: a denti stretti si scostano, strette si premono
  float ride=max(eSor-.3,0.); if(p.y<uOc.y-.022) d.y+=aF.z*(eDen*.0022+eLar*.0007+ride*.0022)-aF.w*(eDen*.0018-ride*.0014)+(aF.w-aF.z)*ePre*.0007;
  float go=g2(p.x/.020,(p.y-uBo.y+.048)/.020)*smoothstep(uOc.z-.075,uOc.z-.04,p.z); d.y+=go*eIng*.0045; d.z+=go*eIng*.0008;
  q+=d; }
 if(aF.x>0.){ float an=eGiu*aF.x, s=sin(an), c=cos(an); vec2 o=vec2(uOc.y-.030,uOc.z-.095), r=q.yz-o; q.yz=o+vec2(c*r.x-s*r.y,s*r.x+c*r.y); n.yz=vec2(c*n.y-s*n.z,s*n.y+c*n.z); }
 vBoc.xyz=q; return q; }
#endif
`;
// il battito delle palpebre: lo stesso per l'occhio e per il sopracciglio che lo accompagna
export const BATTITO=`float battito(vec4 h){ float P=2.6+2.8*h.w, fb=fract(uTe/P+h.z*9.)*P; return smoothstep(0.,.07,fb)*(1.-smoothstep(.10,.24,fb)); }`;

// ---------------------------------------------------------------- shader: frammenti
export const VISO_F=`
#ifdef VISO
flat varying vec4 vEx; varying vec4 vBoc; float gBocca=0.;
// l'interno della bocca e' in ombra: rosso scuro vicino alle labbra, quasi nero in fondo
#ifdef PALP
// il protagonista si vede da vicino: dove finisce il labbro lo dice la profondita', non il segno sui vertici (che lasciava un orlo a denti di sega, come un buco nella maglia); fra labbro e interno una striscia umida e scura
float orloBocca(){ float d=uBo.w-.0182-20.*vRip.x*vRip.x-vRip.z; float u=1.-vRip.x*vRip.x/(.0268*.0268), e=.0098*sqrt(max(u,0.)); /* si assottiglia verso gli angoli: tagliata dritta li faceva neri e quadrati */ return smoothstep(0.,.0030,d)*smoothstep(0.,.22,u)*max(1.-smoothstep(e*.72,e,abs(vRip.y-uBo.x+.005)),step(.95,vBoc.w)); }
#endif
vec3 bocca(){ float buio=clamp((uBo.w-.024-vBoc.z)/.022,0.,1.); 
#ifdef PALP
 return mix(vec3(.20,.058,.050),vec3(.075,.021,.018),buio);
#endif
 return mix(vec3(.085,.022,.018),vec3(.012,.0036,.0030),buio); }
// denti (22 sopra, 23 sotto) e lingua (24): avorio smorzato con la gengiva alla radice; l'ombra verso il fondo sta nei vertici
vec4 denti(int t,float n){ if(t==24) return vec4(vec3(.21,.058,.055)*(.82+.36*n),.40);
 float b=uBo.x-.005, sc=(uOc.y-uBo.y)/.107, y=(vRip.y-b)/sc, g=t==22?smoothstep(.0014,.0030,y):smoothstep(-.0040,-.0056,y);
 vec3 avorio=vec3(.52,.385,.245)*mix(vec3(1.),vec3(.90,.80,.62),uCh.z)*(.90+.20*n)*(1.-.10*smoothstep(-.001,.002,t==22?y:-y));

#ifdef PALP
 avorio*=1.35;
#endif
 return vec4(mix(avorio,vec3(.17,.055,.050),g),mix(.30,.45,g)); }
// le pieghe che il movimento scava nella pelle
void pieghe_viso(inout vec3 c,inout float ril,vec3 p){ float ax=abs(p.x), y=p.y-uOc.y, z=p.z-uOc.z; if(z<-.04||ax>.07) return; float eta=.55+.9*uCh.z, bim=1.-.8*uCh.y, det=1.-smoothstep(.0012,.0045,length(fwidth(p)));
 if(det<=0.) return;
 float S=max(vEx.x,0.), B=vEx.y;
 { vec2 a=vec2(.0185,uBo.z+.001), e=vec2(.0345,uBo.x-.003)-a, w=vec2(ax,p.y)-a; float k=clamp(dot(w,e)/dot(e,e),0.,1.); float d=length(w-e*k-vec2(.0028,.0012)*sin(3.14159*k));   // solco naso-bocca
   float g=exp(-pow(d/.0021,2.))*sin(3.14159*(k*.9+.05))*det*bim; c*=1.-g*(.05+.17*S)*eta; ril-=g*(.00010+.00045*S)*eta; }
 if(B<-.05){ float g=exp(-pow((ax-.0055-(y-.02)*.10)/.0011,2.))*smoothstep(.008,.015,y)*(1.-smoothstep(.024,.036,y))*det*bim; c*=1.+B*g*.22*eta; ril+=B*g*.00040; }
 if(B>.08&&uCh.z>.2){ float l=pow(.5+.5*sin((y+p.x*p.x*1.6)*850.),7.)*smoothstep(.027,.034,y)*(1.-smoothstep(.052,.064,y))*(1.-smoothstep(.030,.052,ax))*det; c*=1.-l*B*(uCh.z-.2)*.30; }
 if(S>.15){ float a=atan(y+.001,ax-uOc.x-.013); float l=pow(.5+.5*sin(a*9.),5.)*smoothstep(.015,.020,ax-uOc.x)*(1.-smoothstep(.023,.032,ax-uOc.x))*(1.-smoothstep(.006,.014,abs(y+.002)))*det*bim; c*=1.-l*(S-.2)*.22*eta; }
}
#endif
`;

// ---------------------------------------------------------------- l'umore di chi sta per strada
const LAVORO={martella:[0,-.45,0,0,.05],tira:[-.25,-.55,-.15,.05,.55],porta:[-.2,-.35,-.1,.08,.35],testa:[0,.1,-.1,0,.12],raccoglie:[-.1,-.3,-.1,.04,.3],spazza:[-.05,-.25,-.15,0,0],lava:[-.05,-.3,-.2,0,.12],semina:[0,-.2,-.1,0,0],taglia:[-.1,-.55,0,0,.22],annaffia:[0,-.15,-.1,0,0],ripara:[0,-.45,-.15,0,0],rete:[0,-.35,-.2,0,0],fila:[.05,-.2,-.3,0,0],prende:[0,-.1,0,0,0],secchio:[-.2,-.4,-.1,.06,.3]};
const PARLA=/^(parla|siede_parla|chiama)/;
// g: la persona; eroe: l'ostacolo di chi gioca (o niente); T: tempo di gioco
export function umore(g,dt,T,eroe){
  const n=!g.es||g.es0!==g.rid, es=g.es||(g.es=new Float32Array(4)), e2=g.e2||(g.e2=new Float32Array(4)); if(n){ g.es0=g.rid; const h=Math.sin((g.i+1)*91.7+(g.rid||0)*13.3)*43758.5453; g.indole=h-Math.floor(h); g.sorp=0; g.fast=0; }
  const k=g.indole||.5, m=g.mov, sold=g.c==='soldato', vec=g.c==='vecchio'||g.c==='anziana';
  let S=(k-.45)*.36+(g.bim?.14:0)-(sold?.12:0), B=sold?-.22:0, O=vec?-.14:0, P=0, A=0, D=0, F=0, L=0, svelto=2.2;
  const l=LAVORO[m]; if(l){ S+=l[0]; B+=l[1]; O+=l[2]; A+=l[3]; D=l[4]; }
  if(m==='prega'){ S=.02; B=.22; O=-.55-.35*sm(.2,.8,Math.sin(T*.11+k*40)); P=.16; svelto=1; }
  else if(m==='dorme'){ S=0; B=0; O=-1; A=.05; }
  else if(m==='beve'){ O=-.45; }
  else if(m==='balla'){ S+=.75; B+=.2; }
  else if(m==='guardia'){ B-=.1; O-=.05; }
  else if(/^fermo/.test(m)&&!g.ascolta){ O-=.28*sm(.3,.95,Math.sin(T*.047+k*53)); /* ogni tanto la noia */ }
  if(g.ascolta){ const dice=g.diceT>0&&g.dice; S=Math.max(S,0)+(dice?.30:.46); B=dice?.08:.14; O=.05; P=dice?1:0; L=dice?0:1; D=0; A=0; }
  else if(PARLA.test(m)){ P=m==='chiama'?.9:.85; if(m==='chiama'){ A=.28; B+=.3; } else S+=.06; }
  else if(g.posto?.c){ L=1; S+=m==='annuisce'?.46:.14; if(m==='nega'){ B-=.35; S-=.2; } }
  // chi gioca: di corsa da' fastidio, l'urto sorprende e poi indispettisce, il soldato scruta
  if(eroe){ const d=Math.hypot(eroe.x-g.x,eroe.z-g.z); if(d<2.4&&eroe.v>3.1) g.fast=Math.max(g.fast||0,g.bim?.3:.8); if(sold&&d<5){ B-=.28; S-=.18; O-=.18; } else if(!sold&&d<2&&eroe.v<1.5&&!g.rea&&m!=='prega') S+=.10; }
  if(g.rea){ if(g.rea.t<.55){ g.sorp=1; } else if(!g.bim) g.fast=Math.max(g.fast||0,1); else g.fast=.3; if(g.rea.giu){ D=.5; } }
  if(g.sorp>0){ const s=Math.min(1,g.sorp); B+=(.95-B)*s; O+=(.9-O)*s; A+=.34*s; S-=.1*s; P*=1-s; D*=1-s; if(s>.6) svelto=11; g.sorp-=dt*1.5; }
  else if(g.fast>0){ const f=Math.min(1,g.fast); S+=(-.6-S)*f; B+=(-.75-B)*f; O-=.12*f; svelto=4; g.fast-=dt*.33; }
  const q=n?1:Math.min(1,dt*svelto), qp=n?1:Math.min(1,dt*6);
  es[0]+=(S-es[0])*q; es[1]+=(B-es[1])*q; es[2]+=(O-es[2])*q; es[3]+=(P-es[3])*qp; e2[0]+=(A-e2[0])*q; e2[1]+=(D-e2[1])*q; e2[2]+=(F-e2[2])*q; e2[3]+=(L-e2[3])*q; }

// ---------------------------------------------------------------- il volto di chi gioca
export function creaUmoreEroe(es,e2){
  let fiato=0, smorfia=0, gioia=0, spavento=0, prima='terra', vy=0, hMax=0, belPrima=false, urti=0;
  const V=[0,0,0,0,0,0,0,0];
  return function(dt,{st,y,velo,velY,spallata,cima,parla,ascolta,mosso}){
    const appeso=st==='corda'||st==='filo'||st==='asta', muro=st==='parete';
    if(st==='aria'){ if(prima!=='aria') hMax=y; hMax=Math.max(hMax,y); vy=velY; }
    else if(prima==='aria'){ const h=hMax-y; if(h>2||vy<-9) smorfia=Math.min(1.4,.35+h*.14); }
    if(st==='caduto') smorfia=1.3;
    if(spallata&&!urti) smorfia=Math.max(smorfia,.55); urti=spallata;
    if(cima&&!belPrima) gioia=6; belPrima=cima; prima=st;
    // il fiato sale correndo e arrampicando e cala piano
    fiato=Math.min(1.3,Math.max(0,fiato+dt*(st==='terra'&&velo>4.2?.20:muro&&mosso?.055:appeso&&mosso?.07:-.085)));
    spavento+=((st==='aria'&&velY<-9&&hMax-y>3?1:0)-spavento)*Math.min(1,dt*(st==='aria'?6:9));
    V.fill(0);
    if(muro){ V[1]=-.55; V[2]=-.08; V[5]=mosso?.22:.05; }
    else if(appeso){ V[1]=-.55; V[5]=mosso?.55:.35; V[0]=-.12; }
    else if(st==='issa'||st==='scavalca'){ V[1]=-.65; V[5]=.85; V[0]=-.2; }
    else if(st==='aria'){ V[1]=-.25; V[5]=velo>4.7?.75:.1; V[2]=.1; }
    else if(st==='rotola'){ V[1]=-.5; V[5]=.7; V[2]=-.3; }
    else if(st==='acqua'){ V[1]=-.15; V[4]=.12; fiato=Math.max(fiato,.45); }
    else if(st==='fieno'){ V[2]=-.6; V[0]=.3; }
    else if(st==='terra'&&velo>4.2){ V[1]=-.3; }
    const f=Math.min(1,Math.max(0,fiato-.2)*1.3)*(V[5]>.4?0:1); V[6]=f;
    if(gioia>0){ gioia-=dt; const g=sm(0,1.5,gioia)*sm(6,5.2,gioia); V[0]+=(.88-V[0])*g; V[1]+=(.25-V[1])*g; V[5]*=1-g; }
    if(ascolta){ V[0]=.36; V[1]=.12; V[7]=parla?0:1; V[5]=0; }
    if(spavento>.01){ const s=spavento; V[1]+=(.9-V[1])*s; V[2]+=(1-V[2])*s; V[4]+=(.55-V[4])*s; V[5]*=1-s; V[6]*=1-s; V[0]-=.2*s; }
    if(smorfia>0){ smorfia-=dt*1.35; const s=Math.min(1,Math.max(0,smorfia)); V[5]+=(1-V[5])*s; V[1]+=(-.8-V[1])*s; V[2]+=(-.75-V[2])*s; V[0]+=(-.35-V[0])*s; V[4]*=1-s; V[6]*=1-s*.7; }
    const q=Math.min(1,dt*(smorfia>.3||spavento>.3?11:3));
    for(let i=0;i<4;i++){ es[i]+=(V[i]-es[i])*q; e2[i]+=(V[4+i]-e2[i])*q; } }; }
