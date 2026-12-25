// Un solo intervallo di gesto dentro ogni ciclo. Indice e durata sono
// indipendenti dal generatore casuale che decide il percorso della folla.
export function pausaPassante(i,tempo,resta,base,donna){
  const ciclo=11+(i*7%13)*.47, t=tempo%ciclo;
  const inizio=1.5+(i*11%9)*.35, durata=4+(i*13%7)*.49;
  const x=Math.min(1,(t-inizio)/1.15,(inizio+durata-t)/1.28,resta/1.2);
  if(!(x>0))return null;
  const turno=(i+Math.floor(tempo/ciclo))%3;
  const nome=turno===0&&base!=='braccia'?'braccia':
    turno===1&&!donna&&base!=='fianchi'?'fianchi':base==='fermo2'?'fermo':'fermo2';
  return {nome,peso:x*x*(3-2*x),t:t-inizio};
}
