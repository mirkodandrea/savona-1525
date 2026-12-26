import assert from 'node:assert/strict';
import {chromium} from 'playwright-core';
const pagina=process.argv[2]||'http://127.0.0.1:18526/animazioni.html';
const browser=await chromium.launch({channel:'chrome',args:['--ignore-gpu-blocklist']});
try{
  const p=await browser.newPage({viewport:{width:1024,height:690}});
  p.setDefaultTimeout(10000);
  const errori=[];
  p.on('pageerror',e=>errori.push(e.message));
  await p.goto(pagina);
  await p.waitForSelector('#scena option',{state:'attached'});
  await p.click('#pausa');
  const numero=await p.locator('#scena option').count();
  assert.ok(numero>=7);
  for(let i=0;i<numero;i++){
    await p.selectOption('#scena',String(i));
    await p.click('#avanti');
    await p.waitForFunction(()=>document.querySelector('output').textContent.startsWith('1 /'));
    await p.click('#indietro');
    await p.waitForFunction(()=>document.querySelector('output').textContent.startsWith('0 /'));
  }
  await p.click('a[href="?pista"]');
  const tastiera=p.keyboard;
  const stato=s=>p.waitForFunction(s=>document.querySelector('output')?.dataset.stato===s,s);
  const supera=(asse,min)=>p.waitForFunction(([a,m])=>Number(document.querySelector('output').dataset[a])>m,[asse,min]);
  await stato('terra');
  await tastiera.down('w');
  await supera('z',.6);
  await tastiera.press('Space',{delay:120});
  await stato('aria');
  await stato('terra');
  await tastiera.up('w');
  for(const [tasto,asse,min] of [['2','z',5],['3','y',.5],['4','z',27]]){
    await tastiera.press(tasto);
    await p.waitForFunction(t=>document.querySelector('select').selectedIndex===t-1,tasto);
    await tastiera.down('w');
    await supera(asse,min);
    if(tasto==='4')await stato('acqua');
    await tastiera.up('w');
  }
  await tastiera.press('r');
  await stato('terra');
  await tastiera.press('v');
  await tastiera.press('l');
  assert.match(await p.textContent('#lento'),/1×/);
  const misura=async nome=>{
    await p.goto(pagina+'?pista&misura='+nome);
    await p.waitForSelector('output[data-misura]',{state:'attached'});
    return JSON.parse(await p.getAttribute('output','data-misura'));
  };
  const varianti=new Set();
  for(const frame of [37,50,62,73]){
    const salto=await misura('salto'+frame);
    // fra il tasto e lo stacco c'e' il caricamento delle gambe: al massimo 12 fotogrammi
    const via=salto.findIndex((x,i)=>i>=frame&&x.st==='aria');
    assert.ok(via>=frame&&via<=frame+12,'Stacco in ritardo');
    const v=salto[via+2].stacco;
    varianti.add(v.lato+'-'+v.t);
    assert.ok(v.lato*salto[via-1].stacco.apertura>0);
    assert.equal(salto[via+60].st,'terra');
  }
  assert.ok(varianti.size>=3);
  // Uno stacco diverso non basta se i salti convergono alla stessa posa.
  const serie=await misura('serie');
  const apici=serie.filter((x,i)=>x.st==='aria'&&x.y>serie[i-1].y&&x.y>=serie[i+1].y);
  assert.equal(apici.length,3);
  assert.equal(new Set(apici.map(x=>x.stacco.volo)).size,3);
  for(const [i,x] of apici.entries())for(const y of apici.slice(i+1)){
    assert.ok(Math.abs(x.y-y.y)<.001,'Altezza fisica alterata');
    const a=x.stacco,b=y.stacco;
    const scarto=Math.hypot(Math.abs(a.apertura)-Math.abs(b.apertura),a.polso-b.polso);
    assert.ok(scarto>.15,'Pose in volo troppo simili');
  }
  const muro=await misura('muro');
  for(const i of [60,180])assert.ok(Math.abs(muro[i].muro.polso[0]+.535)<.09);
  assert.ok(muro[180].muro.polso[1]>muro[60].muro.polso[1]+.15);
  assert.ok(muro[220].v>4&&muro[220].muro.polso[0]>-.4);
  const equilibrio=await misura('bilancia');
  const sinistra=equilibrio[175].eq, destra=equilibrio[235].eq;
  assert.ok(sinistra.peso*destra.peso<0&&sinistra.mani*destra.mani<0);
  assert.ok(Math.abs(sinistra.mani-destra.mani)>.3);
  assert.ok(Math.abs(equilibrio.at(-1).eq.peso)<.04);
  const corsa=await misura('ostacoli');
  for(const [z,h] of [[10,.85],[17,1.15]]){
    const volteggio=corsa.filter(x=>x.st==='scavalca'&&Math.abs(z-x.z)<2);
    const durata=volteggio.length/60;
    assert.ok(durata>.45&&durata<.85,'Durata fuori intervallo '+durata);
    const contatti=volteggio.filter(x=>x.mano<.10);
    assert.ok(contatti.length>=5,'Mano lontana dal bordo');
    for(let l=0;l<2;l++){
      const punti=volteggio.map(x=>x.piedi[l]).filter(p=>Math.abs(p[2]-z)<.275);
      assert.ok(punti.length&&punti.every(p=>p[1]>=h),'Piede dentro la barriera');
    }
    console.log('Barriera',h,'m',durata.toFixed(2),'s, mano entro 10 cm per',contatti.length,'frame');
  }
  for(const [nome,sequenza,quota] of [
    ['5',['parete','issa','terra'],4.6],['6',['scala','terra'],4],
    ['discesa',['scala','terra'],0],['7',['filo','terra'],1.5],
    ['8',['asta','issa','terra'],5.6],['9',['aria','corda','aria','terra'],0]
  ]){
    const dati=await misura(nome);
    if(nome==='7'){
      // Escludi ingresso e uscita, poi verifica che le mani si alternino
      // anche in profondità durante la marcia senza comandi laterali.
      const z=dati.filter(x=>x.eq&&x.z>4&&x.z<10).map(x=>x.eq.profondita);
      assert.ok(Math.min(...z)<-.14&&Math.max(...z)>.14);
    }
    if(nome==='9'){
      const presa=dati.filter(x=>x.barra);
      assert.ok(presa.length>90&&presa.every(x=>x.barra.every(([d])=>d<.13)));
      const estensione=presa.map(x=>x.barra[0][2]);
      assert.ok(Math.max(...estensione)-Math.min(...estensione)>.06);
    }
    let indice=-1;
    for(const stato of sequenza){
      indice=dati.findIndex((x,i)=>i>indice&&x.st===stato);
      assert.ok(indice>=0,nome+' manca '+stato);
    }
    assert.ok(Math.abs(dati[indice].y-quota)<.2,nome+' quota di arrivo');
    if(nome==='discesa')assert.ok(Math.max(...dati.map(x=>x.y))>1.5);
    console.log(nome,sequenza.join(' → '));
  }
  await p.goto(pagina+'?pista&partenza=7&vettori');
  await stato('terra');
  await tastiera.down('w');
  await stato('filo');
  await supera('z',3);
  await tastiera.press('p');
  const posizione=async()=>Number(await p.locator('output').getAttribute('data-z'));
  const fermo=await posizione();
  await p.waitForTimeout(120);
  assert.equal(await posizione(),fermo);
  await tastiera.press('Period');
  await supera('z',fermo);
  const dopo=await posizione();
  await p.waitForTimeout(120);
  assert.equal(await posizione(),dopo);
  await tastiera.up('w');
  assert.match(await p.locator('#misure').textContent(),/Spinta sul cavo/);
  const livello=p.locator('#misure button').first();
  await livello.click();
  assert.equal(await livello.getAttribute('aria-pressed'),'false');
  await tastiera.press('f');
  assert.ok(await p.locator('#diagnosi').isHidden());
  // Verifica anche il cablaggio pagina → controller, senza hardware.
  await p.addInitScript(()=>{
    window.padProva={id:'Xbox',connected:true,axes:[0,0,0,0],buttons:Array.from({length:17},()=>({pressed:false,value:0}))};
    Object.defineProperty(navigator,'getGamepads',{value:()=>[window.padProva]});
  });
  await p.goto(pagina+'?pista');
  await p.waitForSelector('output[data-stato]');
  await p.evaluate(()=>{padProva.axes[1]=-.56;padProva.buttons[7].value=.52;});
  await supera('z',.35);
  await p.waitForFunction(()=>document.querySelector('#pad').textContent.includes('50% · RT 50%'));
  await p.evaluate(()=>{padProva.axes[1]=0;padProva.buttons[7].value=0;padProva.buttons[5].pressed=true;});
  await p.waitForFunction(()=>document.querySelector('select').selectedIndex===1);
  await p.evaluate(()=>{padProva.buttons[6].pressed=true;});
  await p.waitForSelector('#diagnosi');
  await p.goto(pagina);
  await p.waitForSelector('#scena option',{state:'attached'});
  await p.waitForFunction(()=>document.querySelector('#tempo').valueAsNumber>0);
  await p.evaluate(()=>{padProva.axes[2]=.5;padProva.buttons[0].pressed=true;});
  await p.waitForFunction(()=>document.querySelector('#pausa').textContent==='Riproduci');
  assert.deepEqual(errori,[]);
  console.log(numero+' scene e dieci partenze verificate');
}finally{await browser.close();}
