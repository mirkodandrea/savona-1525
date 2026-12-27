// Le caviglie si incrociano prima nella corsetta. Compensiamo solo durante
// la sfumatura, così la corsa piena conserva la fase di braccia e suoni.
export function fasePasso(fase, peso, nome){
  const ritardo=nome==='cammina'||nome==='cammina_n'?2: nome==='cammina2'||nome==='passeggia'?2.5:0;
  return (1+fase+ritardo*peso/32)%1;
}
const curva=x=>{ const k=Math.max(0,Math.min(1,x)); return k*k*(3-2*k); };
export const pesoNuoto=v=>curva((v-.08)/1.12);
export const ritmoNuoto=v=>1+.35*curva((v-1.55)/1.15);
