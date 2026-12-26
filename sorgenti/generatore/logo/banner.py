import logo as L, linea as Q
NERO,BIANCO,ROSSO='#000000','#ffffff','#d0202b'
def segno(k,ox,oy,e=2.3,sw=3.3,h=52):       # h: altezza lettere in punti della sagoma
    H=h*k; a,wa=L.scritta('SAVONA',0,oy-10*k,H,20,'s'); b,wb=L.scritta('1525',0,oy-10*k,H,20,'s'); sp=.52*H; x=ox+(582-226)*k-(wa+sp+wb)/2
    return f'<path transform="translate({ox} {oy}) scale({k}) translate(-226 -357)" d="{Q.linea(e)}" fill="none" stroke="{BIANCO}" stroke-width="{sw}" stroke-linejoin="miter" stroke-miterlimit="4" stroke-linecap="butt"/><g transform="translate({x:.1f} 0)" fill="{BIANCO}">{a}</g><g transform="translate({x+wa+sp:.1f} 0)" fill="{ROSSO}">{b}</g>'
k=1.34; l=711*k
L.svg('../../web/logo/banner.svg',1500,500,f'<rect width="1500" height="500" fill="{NERO}"/>'+segno(k,(1500-l)/2,435))
L.svg('../../web/logo/segno.svg',round(l)+20,410,segno(k,10,397))
