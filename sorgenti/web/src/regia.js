// Regia del tour: una voce per ogni ripresa, nell'ordine di RIPRESE in tour.js. Le voci sono spiegate in cinema.js.
const freddo={contr:1.1,vig:.5,grana:.07};
export const REGIA={
 // alba: dal nero, teleobiettivo sulla cattedrale che si apre sul mare
 '01_alba':[{z:[1.7,1],ev:[-1.1,0],caldo:[.45,.15],sat:[.75,1],neb:[1.6,1.1]},{z:[1,1.28],caldo:.2,neb:1.2},{z:[1.35,1],caldo:.15},{z:[1,1.45],caldo:.25,ap:1.2},{z:[1.4,1.05],caldo:.1},{z:[1.05,1.5],ap:1.4}],
 // porto: si cerca il fuoco dalle cime in primo piano alle torri
 '02_porto':[{z:[1.6,1],caldo:.1},{z:[1.05,1.4],ap:1.1,f:[14,0,.05,.3],mano:1.8}],
 '03_torri':[{z:[1,1.45],ap:1.2,rollio:[-1.2,.4]},{z:[1.5,1.1]},{z:[1.1,1.18],ap:1.2},{z:[1.1,1.18],ap:1.2},{z:[1.12,1.2],ap:1.2},{z:[1,1.3],ap:1.6,f:[4.5,0,.12,.45],mano:2},{z:[1.05,1.2],ap:1.4,f:[5,0,.05,.4],mano:2},{z:[1.15,1],ap:1.3,mano:2}],
 // piazze: dall'alto ai banchi, e di nuovo su verso la cattedrale
 '03_piazze':[{z:[1.35,1],caldo:.1},{z:[1,1.3],ap:1.4,f:[5,0,.1,.4],caldo:.12},{z:[1.05,1.3],ap:1.5,caldo:.12},{z:[1.05,1.35],ap:1.5,caldo:.05},{z:[1,1.25],ap:1.2,caldo:.1},{z:[1.05,1.45],caldo:[.1,.2]}],
 '04_facciata':[{z:[1.35,1],caldo:.15},{z:[1.05,1.55],ap:1.5,f:[4,0,.08,.4]},{z:[1,1.3],ap:1.2,caldo:.1},{z:[1.3,1],caldo:[.1,.25],rollio:[1.2,0]}],
 // interno: dalla penombra alla luce
 '05_coro':[{z:[1,1.45],ev:[-.6,.05],ap:.9,caldo:.12,pol:1.5},{z:[1.2,1.4],ap:1.9,caldo:.18},{z:[1.25,1],ap:.8,ev:[-.2,.1]}],
 // altare: carrello in avanti e focale che si apre, il ciborio resta fermo e la navata gli scorre dietro
 '06_altare':[{z:[1.6,1],ap:1.7,caldo:[.05,.3],ev:[-.3,.05],pol:1.2},{z:[1.05,1.5],ap:1.2,caldo:.28,pol:.7}],
 '07_battistero':[{z:[1,1.45],ap:1.8,ev:[-.25,0]},{z:[1.1,1.5],ap:1.5},{z:[1.3,1],ap:1.1,ev:[-.1,.1]}],
 '08_loggia':[{z:[1.15,1],ap:.2,caldo:[.1,.32],ev:[-.25,-.12],rollio:[-2,2],mano:.5}],
 // resa e assedio: il colore se ne va
 '09_1528':[{z:[1,1.4],...freddo,caldo:[.05,-.3],sat:[.95,.65],ev:[0,-.25]},{z:[1.1,1.6],...freddo,caldo:-.35,sat:[.65,.5],ev:[-.1,-.3],rollio:[0,1.5],mano:1.8}],
 '10_fortezza':[{z:[1.4,1],...freddo,caldo:-.2,sat:.65},{z:[1,1.3],...freddo,caldo:-.2,sat:.62},{z:[1.08,1.15],...freddo,ap:1.2,caldo:-.2,sat:.6},{z:[1.08,1.15],...freddo,ap:1.2,caldo:-.2,sat:.57},{z:[1.08,1.15],...freddo,ap:1.2,caldo:-.2,sat:.54},{z:[1.08,1.15],...freddo,ap:1.2,caldo:-.2,sat:.5},{z:[1.55,1],...freddo,caldo:[-.05,-.25],sat:[.8,.5],ev:[.1,-.45],ap:1.4}],
 '11_vuoto':[{z:[1.3,1.05],...freddo,sat:[.85,.7],caldo:-.05},{z:[1,1.35],...freddo,sat:[.75,.45],ev:[0,-.2],mano:.6},{z:[1.35,1],...freddo,sat:[.45,.35],caldo:-.12,ev:[-.2,-.3],mano:.4}],
 // finale: scavi e ritorno del colore
 '12_dopo':[{z:[1,1.25],...freddo,sat:.4,caldo:-.3},{z:[1.45,1.1],sat:[.45,.85],caldo:[-.1,.1],ap:1.4},{z:[1.4,1],sat:[.7,1.08],caldo:[.05,.35],ev:[-.35,0],vig:.3}]};
