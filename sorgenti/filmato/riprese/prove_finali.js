// otto composizioni della posa finale in fermo immagine: node guarda.mjs prove_finali.js, poi ./finali.sh
(async()=>{ UCC(false); const L=[[{az:14,d:430,h:14,su:4.75,lato:.7,f:8.4,mo:-7,muovi:[13,0],da:[-.052,.022],a:[.020,-.040],giro:2.1},.62],
 [{az:3,d:430,h:14,su:4.7,f:8.6},.4],[{az:24,d:400,h:12,su:5.2,f:9},.4],[{az:240,d:420,h:40,su:2.2,f:8.6,sx:.40},.4],[{az:226,d:400,h:44,su:1.8,f:8.6,lato:0},.4],[{az:296,d:420,h:34,su:2.6,f:9.5,lato:1.5},.4],[{az:318,d:420,h:34,su:3.4,f:9.5,lato:1.5},.4],[{az:135,d:420,h:40,su:2.4,f:9.5,sx:.58,verso:-1,lato:-1},.4]];
 let i=0; for(const [o,k] of L) await FERMO('fin_'+(i++),{sx:.42,sy:.36,fig:.385,...o},k,12); })();
