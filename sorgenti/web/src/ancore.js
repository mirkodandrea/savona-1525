// Il tempo della voce e quello della regia. I voli e la luce sono scritti in secondi "di progetto"; ogni lettura (italiana, inglese) ha i suoi. Le ancore [vero, progetto] li legano frase per frase.
// Fra un'ancora e l'altra una cubica monotona (Fritsch-Carlson): la camera rallenta o accelera appena, senza gradini di velocita' e senza mai tornare indietro.
export function curva(A){ const n=A.length; if(!n) return t=>t; const x=A.map(q=>q[0]), y=A.map(q=>q[1]), d=[], m=[]; for(let i=0;i<n-1;i++) d.push((y[i+1]-y[i])/Math.max(1e-6,x[i+1]-x[i]));
  for(let i=0;i<n;i++) m.push(i===0?d[0]:i===n-1?d[n-2]:d[i-1]*d[i]<=0?0:2*d[i-1]*d[i]/(d[i-1]+d[i]));
  return t=>{ if(t<=x[0]) return y[0]+(t-x[0]); if(t>=x[n-1]) return y[n-1]+(t-x[n-1]); let i=0; while(t>x[i+1]) i++; const h=x[i+1]-x[i], u=(t-x[i])/h, u2=u*u, u3=u2*u; return y[i]*(2*u3-3*u2+1)+h*m[i]*(u3-2*u2+u)+y[i+1]*(3*u2-2*u3)+h*m[i+1]*(u3-u2); }; }
