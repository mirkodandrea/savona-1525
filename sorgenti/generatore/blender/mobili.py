"""Mobili, attrezzi e merci di una citta' ligure verso il 1525."""
from base import *
import base
NOCE = [(1, .95, .9), (.85, .8, .75), (1.15, 1.05, .95)]; ROVERE = [(1.1, 1.05, 1), (.9, .85, .8), (.75, .72, .70), (1.25, 1.2, 1.1)]
GRANA = (.62, .060, .05); NERO = (.055, .052, .06); BIANCO = (1.15, 1.1, 1.0); GUADO = (.10, .17, .34); VERDE = (.13, .24, .12); BIGIO = (.50, .47, .43); OCRA = (.70, .45, .14); TANE = (.36, .20, .11)
PANNI = [GRANA, NERO, GUADO, BIANCO, VERDE, BIGIO, TANE, OCRA]
def tavolo(w, d, h, mat='legno', col=None, cav=False):
    col = col or R.choice(ROVERE); n = max(2, round(d/.24))
    for i in range(n): cassa(mat, (R.uniform(-.008, .008), -d/2+d*(i+.5)/n, h-.045), (w, d/n-.004, .045), col, vecchio=.0012)
    if cav:       # su cavalletti
        for x in (-w*.36, w*.36):
            cassa(mat, (x, 0, h-.12), (.07, d*.86, .075), col)
            for a in (-1, 1):
                for b in (-1, 1): asse(mat, (x+b*.02, a*d*.30, h-.11), (x+b*.17, a*d*.42, 0), .05, .05, col)
            asse(mat, (x+.09, -d*.36, h*.45), (x+.09, d*.36, h*.45), .05, .025, col)
    else:
        for x in (-w/2+.08, w/2-.08):
            for y in (-d/2+.08, d/2-.08): cassa(mat, (x, y, 0), (.075, .075, h-.045), col)
            cassa(mat, (x, 0, .10), (.045, d-.22, .06), col); cassa(mat, (x, 0, h-.16), (.035, d-.2, .11), col)
        cassa(mat, (0, 0, .11), (w-.2, .06, .05), col)
        for y in (-d/2+.08, d/2-.08): cassa(mat, (0, y, h-.16), (w-.22, .03, .11), col)
    urto(-w/2, w/2, -d/2, d/2, h)
def banco(w, d, h, col=None, mat='noce', piano=None):
    """banco di bottega a specchiature"""
    col = col or R.choice(NOCE); cassa(mat, (0, 0, 0), (w-.06, d-.06, .09), tuple(c*.7 for c in col)); cassa(mat, (0, 0, .09), (w-.10, d-.10, h-.15), tuple(c*.8 for c in col)); n = max(2, round(w/.55))
    for s in (-1, 1):
        y = s*(d/2-.05); cassa(mat, (0, y, .09), (w-.05, .035, .09), col); cassa(mat, (0, y, h-.15), (w-.05, .035, .09), col)
        for i in range(n+1): cassa(mat, (-w/2+.065+(w-.13)*i/n, y, .18), (.08, .035, h-.33), col)
    for s in (-1, 1): cassa(mat, (s*(w/2-.045), 0, .09), (.03, d-.08, h-.15), col)
    m = max(1, round(d/.32))
    for i in range(m): cassa(piano or mat, (0, -d/2-.03+(d+.06)*(i+.5)/m, h-.06), (w+.07, (d+.06)/m-.003, .06), tuple(c*1.1 for c in col), sm=.010, vecchio=.001)
    urto(-w/2, w/2, -d/2, d/2, h)
def scaffale(w, h, d, zz, col=None, mat='legno', fondo=True, sotto=True):
    """scaffale a parete: schiena in y=0, si sporge verso y negativo"""
    col = col or R.choice(ROVERE)
    if fondo:
        n = max(3, round(w/.26)); [cassa(mat, (-w/2+w*(i+.5)/n, -.012, zz[0]-.05 if not sotto else .02), (w/n-.003, .018, h-(zz[0]-.05 if not sotto else .02)), tuple(c*.72 for c in col), sm=.002) for i in range(n)]
    for x in (-w/2, w/2)+((0,) if w > 1.7 else ()): cassa(mat, (x, -d/2, 0 if sotto else zz[0]-.12), (.035, d, h-(0 if sotto else zz[0]-.12)), col)
    for z in zz: cassa(mat, (0, -d/2, z-.028), (w-.03, d-.01, .028), col, vecchio=.0008); cassa(mat, (0, -d-.004, z-.034), (w, .016, .045), tuple(c*.9 for c in col))
    cassa(mat, (0, -d/2-.015, h), (w+.09, d+.06, .035), col); cassa(mat, (0, -d/2-.03, h+.035), (w+.14, d+.10, .025), col)
    if sotto: urto(-w/2, w/2, -d, 0, h)
def panca(w, d=.28, h=.45, col=None):
    col = col or R.choice(ROVERE); cassa('legno', (0, 0, h-.045), (w, d, .045), col, sm=.01, vecchio=.0015)
    for x in (-w/2+.15, w/2-.15):
        for s in (-1, 1): asse('legno', (x, s*d*.25, h-.03), (x+(.05 if x > 0 else -.05), s*d*.48, 0), .045, .045, col)
    urto(-w/2, w/2, -d/2, d/2, h)
def sgabello(h=.46, r=.17, col=None):
    col = col or R.choice(ROVERE); tornio('legno', (0, 0, h-.045), [(0, 0), (r*.96, 0), (r, .01), (r, .035), (r*.95, .045), (0, .042)], col, 18)
    for k in range(3): t = 2.09*k+.4; asse('legno', (r*.55*math.cos(t), r*.55*math.sin(t), h-.03), (r*1.1*math.cos(t), r*1.1*math.sin(t), 0), .036, .036, col)
    urto(-r, r, -r, r, h)
def cassapanca(w=1.3, d=.5, h=.52, col=None):
    col = col or R.choice(NOCE); cassa('noce', (0, 0, 0), (w, d, .08), col, sm=.012); cassa('noce', (0, 0, .08), (w-.06, d-.06, h-.14), tuple(c*.82 for c in col)); n = 3
    for z in (.08, h-.14): cassa('noce', (0, -d/2+.02, z), (w-.05, .03, .08), col)
    for i in range(n+1): cassa('noce', (-w/2+.07+(w-.14)*i/n, -d/2+.02, .16), (.085, .03, h-.30), col)
    for i in range(n): cassa('noce', (-w/2+.07+(w-.14)*(i+.5)/n, -d/2+.028, .19), ((w-.14)/n-.16, .02, h-.36), tuple(c*1.05 for c in col), sm=.012)
    cassa('noce', (0, -.01, h-.06), (w+.05, d+.04, .05), col, sm=.012); cassa('ferro', (0, -d/2-.002, h-.17), (.09, .012, .12), sm=.003); urto(-w/2, w/2, -d/2, d/2, h)
def botte(h=.95, r=.34, sdraiata=False, col=None, doghe=18, cerchi='legno', spina=False):
    """doghe una per una, cerchi di salice o di ferro, fondi rientrati"""
    col = col or R.choice(ROVERE); M = (tr((0, 0, r), 0, math.pi/2) @ tr((0, 0, -h/2))) if sdraiata else tr(); f = lambda z: r*(1-.24*(2*z/h-1)**2)
    base._pila.append(base._pila[-1] @ M)
    for i in range(doghe):
        a0, a1 = 2*math.pi*(i+.03)/doghe, 2*math.pi*(i+.97)/doghe; k = R.uniform(.82, 1.14); c = tuple(q*k for q in col)
        foglio('legno', lambda u, v: Vector((f(h*v)*math.cos(a0+(a1-a0)*u), f(h*v)*math.sin(a0+(a1-a0)*u), h*v)), 1, 10, c, sp=.018, var=.03, uv=lambda a, b, o=R.uniform(0, 5): (a*.12+o, b*h+o))
    for z in (.045, h-.045):
        n = 5
        bm_ = [tornio('legno', (0, 0, z-.01), [(0, 0), (f(z)-.02, 0), (f(z)-.02, .02), (0, .02)], tuple(q*.9 for q in col), 18)]
    for q in (.07, .13, .28, .72, .87, .93):
        w = f(h*q)+.004
        if cerchi == 'legno': tornio('vimini', (0, 0, h*q), [(w-.004, -.017), (w+.008, -.013), (w+.011, 0), (w+.008, .013), (w-.004, .017)], (.62, .52, .42), 26, ond=.004)
        else: tornio('ferro', (0, 0, h*q), [(w-.003, -.018), (w+.003, -.018), (w+.003, .018), (w-.003, .018)], n=26)
    base._pila.pop()
    if sdraiata:
        if spina: tubo('legno', [(0, -h/2+.03, r*.45), (0, -h/2-.13, r*.42)], [.02, .012], (.8, .7, .6)); tubo('legno', [(0, -h/2-.09, r*.36), (0, -h/2-.09, r*.66)], .009)
        urto(-r, r, -h/2, h/2, 2*r)
    else: urto(-r, r, -r, r, h)
def secchio(h=.26, r=.15, acqua=False, manico=True, n=14):
    col = R.choice(ROVERE)
    for i in range(n):
        a0, a1 = 2*math.pi*(i+.03)/n, 2*math.pi*(i+.97)/n; foglio('legno', lambda u, v: Vector(((r*(.82+.18*v))*math.cos(a0+(a1-a0)*u), (r*(.82+.18*v))*math.sin(a0+(a1-a0)*u), h*v)), 1, 2, col, sp=.012, uv=lambda a, b, o=R.uniform(0, 5): (a*.08+o, b*h+o))
    tornio('legno', (0, 0, .02), [(0, 0), (r*.80, 0)], col, 14)
    for q in (.2, .78): w = r*(.82+.18*q)+.005; tornio('ferro', (0, 0, h*q), [(w-.003, -.011), (w+.003, -.011), (w+.003, .011), (w-.003, .011)], n=20)
    if acqua: tornio('vetro', (0, 0, h*.8), [(0, 0), (r*.93, 0)], (.35, .4, .4), 18)
    if manico: tubo('ferro', [(r*math.cos(t), 0, h+.02+r*.9*math.sin(t)) for t in np.linspace(0, math.pi, 11)], .005)
def cesta(r=.24, h=.22, cosa=None, col=(1, 1, 1)):
    tornio('vimini', (0, 0, 0), [(0, .012), (r*.72, 0), (r*.88, h*.45), (r, h), (r*1.05, h+.012), (r*1.02, h+.028), (r*.95, h+.02), (r*.82, h*.45), (r*.66, .02), (0, .025)], col, 26, ond=.012); [tubo('vimini', [(s*r, 0, h), (s*(r+.02), .0, h+.06), (s*r, .10, h+.07), (s*r*.93, .15, h)], .010, col) for s in (-1, 1)]
    if cosa:
        for k in range(cosa[0]): t = 2.4*k; q = r*.68*math.sqrt((k+.3)/cosa[0]); cosa[1]((q*math.cos(t), q*math.sin(t), h*.72+.03*math.cos(k)))
def sacco(h=.62, r=.22, col=None, aperto=None):
    c = col or (R.uniform(.8, 1.05),)*3; f_ = [R.uniform(0, 6.28) for _ in range(3)]; o = 1.0
    def f(u, v):
        t = 2*math.pi*u; p = r*(.86+.30*math.sin(math.pi*min(1, v*1.25))**.8)*(1 if v < .78 or aperto else 1-.72*math.sin((v-.78)/.22*math.pi*.62)); p *= 1+.035*math.sin(5*t+f_[0]+3*v)+.03*math.sin(3*t+f_[1])+(.05*math.sin(13*t+f_[2]) if v > .66 else 0); return Vector((p*math.cos(t), p*math.sin(t)*.88, h*v*(1-.02*math.cos(2*t))))
    foglio('tela', f, 30, 16, c)
    if aperto: tornio(aperto[0], (0, 0, h*.90), [(0, .05), (r*.4, .035), (r*.80, 0)], aperto[1], 16, ond=.03)
    else: tubo('vimini', [(r*.36*math.cos(t), r*.32*math.sin(t), h*.90) for t in np.linspace(0, 6.28, 12)[:-1]], .008, (.8, .7, .6), chiuso=True)
    urto(-r, r, -r, r, h)
def pezza(w=.62, d=.30, h=.10, col=None):
    """panno piegato a libro: strati visibili sul taglio"""
    col = col or R.choice(PANNI); n = max(3, int(h/.018)); x0, y0 = R.uniform(-.01, .01), R.uniform(-.01, .01)
    def f(u, v):
        t = 2*math.pi*u; e = .22; cx = math.copysign(abs(math.cos(t))**e, math.cos(t)); cy = math.copysign(abs(math.sin(t))**e, math.sin(t)); r = 1-.030*abs(math.sin(math.pi*n*v))**.6 if .02 < v < .98 else .93; return Vector((x0+cx*w/2*r, y0+cy*d/2*r, h*v))
    foglio('lana', f, 28, n*4, col); foglio('lana', lambda a, b: Vector((x0+(a-.5)*w*.95, y0+(b-.5)*d*.93, h+.004*math.sin(a*9+x0*300)*math.sin(b*7))), 8, 5, col)
def rotolo(L=.9, r=.085, col=None):
    col = col or R.choice(PANNI); foglio('lana', lambda u, v: Vector(((v-.5)*L, r*(1+.012*math.sin(9*v+u*12))*math.cos(2*math.pi*u), r+r*math.sin(2*math.pi*u))), 22, 12, col)
    for s in (-1, 1): tubo('lana', [(s*(L/2-.002), (r*k/40)*math.cos(k*.55), r+(r*k/40)*math.sin(k*.55)) for k in range(2, 40)], .0045, tuple(c*.8 for c in col), 5)
def drappo(w, h, col=None, pieghe=6, mat='lana', am=.045):
    """telo appeso a z=0 che scende, davanti a y=0"""
    col = col or R.choice(PANNI); a = R.uniform(0, 6); foglio(mat, lambda u, v: Vector(((u-.5)*w*(1-.06*v), -.05-am*math.sin(u*math.pi*2*pieghe+a+.7*math.sin(v*3+a))*(.35+.65*v)-.01*math.sin(9*u+4*v), -h*v-.02*math.sin(u*7+a)*v)), pieghe*8, 12, col, sp=.004)
def berretto(col=GRANA, r=.125, falda=1):
    """berretta di lana follata: cupola bassa, tesa rivoltata"""
    f_ = R.uniform(0, 6); o = lambda t: 1+.03*math.sin(2*t+f_)+.02*math.sin(5*t); pr = [(0, .108), (.05, .111), (.092, .107), (.119, .088), (.127, .060), (.122, .032), (.112, .006)]
    if falda: pr += [(.124, .0), (.134, .008), (.138, .026), (.137, .044), (.132, .052), (.127, .046), (.124, .034)]
    pr = [(a*r/.125, b*r/.125) for a, b in pr]; foglio('lana', lambda u, v: (lambda i, t, z: Vector((z[0]*o(t)*math.cos(t), z[0]*o(t)*math.sin(t)*.96, z[1]+.006*math.sin(3*t+f_)*(z[0]/r))))(0, 2*math.pi*u, _su(pr, v)), 30, 28, col)
    tornio('lana', (0, 0, .105*r/.125), [(0, .010), (.006, .008), (.007, 0)], col, 8)
def _su(pr, v):
    q = v*(len(pr)-1); i = min(int(q), len(pr)-2); t = q-i; p = [pr[max(0, min(len(pr)-1, i+k))] for k in (-1, 0, 1, 2)]; return tuple(.5*(2*p[1][c]+(p[2][c]-p[0][c])*t+(2*p[0][c]-5*p[1][c]+4*p[2][c]-p[3][c])*t*t+(3*p[1][c]-p[0][c]-3*p[2][c]+p[3][c])*t**3) for c in (0, 1))
def scarpa(col=(.35, .28, .24), stivale=0):
    """scarpa larga in punta (moda del 1520) o stivale; tallone in y=0, punta verso -y"""
    S = [(0, .030, .055), (.03, .036, .075), (.08, .034, .080), (.13, .038, .062), (.18, .048, .048), (.225, .052, .042), (.255, .044, .034), (.268, .022, .022)]
    def f(u, v):
        q = v*(len(S)-1); i = min(int(q), len(S)-2); t = q-i; y, w, h = (S[i][k]*(1-t)+S[i+1][k]*t for k in range(3)); a = 2*math.pi*u; c, s = math.cos(a), math.sin(a); return Vector((w*math.copysign(abs(c)**.8, c), -y, .008+h/2+h/2*math.copysign(abs(s)**.75, s)))
    foglio('cuoio', f, 18, 21, col); foglio('cuoio', lambda u, v: Vector(((_su([(a[1]*1.10, a[0]) for a in S], v)[0])*(2*u-1), .004-_su([(a[1], a[0]) for a in S], v)[1]*1.02, 0)), 4, 14, (.5, .42, .35), sp=.010)
    if stivale: tornio('cuoio', (0, -.055, .06), [(.038, 0), (.036, .06), (.045, .16), (.058, .27), (.062, stivale-.02), (.068, stivale), (.062, stivale+.004), (.056, stivale-.03), (.048, .2)], col, 20, ond=.03, M=tr(s=(1, 1.15, 1)))
    else: tornio('cuoio', (0, -.052, .070), [(.032, 0), (.037, .022), (.034, .026), (.028, 0)], col, 18, M=tr(s=(1, 1.35, 1))); tubo('cuoio', [(-.036, -.10, .06), (-.02, -.105, .083), (.02, -.105, .083), (.036, -.10, .06)], .006, tuple(c*.7 for c in col), 6)
def albarello(h=.20, tipo=0):
    r = h*.29; v0 = .75-.25*tipo; pr = [(0, .0), (r*.80, 0), (r*.84, .012), (r, h*.12), (r*.90, h*.30), (r*.86, h*.50), (r*.90, h*.68), (r, h*.84), (r*.80, h*.91), (r*.72, h*.945), (r*.84, h)]; tornio('albarelli', (0, 0, 0), pr, n=20, uvb=(v0+.01, v0+.24, .29, R.choice((.005, .17, .333, .49, .68)) if tipo < 3 else .21), var=.05)
    tornio('carta', (0, 0, h*.955), [(r*.90, 0), (r*.92, .022*h/.2), (r*.85, .05*h), (0, .065*h)], n=16, ond=.02); tubo('vimini', [(r*.90*math.cos(t), r*.90*math.sin(t), h*.965) for t in np.linspace(0, 6.28, 14)[:-1]], .0025, (.8, .7, .5), 5, chiuso=True)
def brocca(h=.24, col=(1, .82, .42), mat='ceramica', manico=True):
    r = h*.36; tornio(mat, (0, 0, 0), [(0, 0), (r*.62, 0), (r*.66, .01), (r*.9, h*.18), (r, h*.38), (r*.92, h*.56), (r*.60, h*.76), (r*.50, h*.86), (r*.58, h), (r*.50, h), (r*.42, h*.86), (r*.3, h*.7)], col, 24, ond=.006)
    if manico: tubo(mat, [(r*.50, 0, h*.93), (r*.95, 0, h*.95), (r*1.35, 0, h*.80), (r*1.35, 0, h*.60), (r*.95, 0, h*.44)], [.010, .011, .011, .010, .012], col, 8)
def piatto(r=.13, tipo=0, h=.035):
    a, b = (tipo % 2)*.5, .5-.5*(tipo//2); bm = bmesh.new(); U = bm.loops.layers.uv.new('u'); n = 28; pr = [(0, .004), (r*.45, .004), (r*.62, h*.45), (r*.70, h*.62), (r*.97, h), (r, h*.97), (r*.66, h*.35), (r*.45, 0), (0, 0)]; V = [[bm.verts.new((q*math.cos(2*math.pi*i/n), q*math.sin(2*math.pi*i/n), z)) for i in range(n)] if q else [bm.verts.new((0, 0, z))]*n for q, z in pr]
    for j in range(len(pr)-1):
        for i in range(n):
            f = [V[j][i], V[j][(i+1) % n], V[j+1][(i+1) % n], V[j+1][i]]; f = [v for k, v in enumerate(f) if v not in f[:k]]; q = bm.faces.new(f)
            for l in q.loops: c = l.vert.co; k = .455/r; l[U].uv = (a+.25+c.x*k*.5, b+.25+c.y*k*.5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); emetti(bm, 'graffita', uv='dato', liscio=50)
def scodella(col=(1, .8, .4), r=.075, mat='ceramica'): tornio(mat, (0, 0, 0), [(0, 0), (r*.5, 0), (r*.52, .008), (r*.85, .028), (r, .058), (r*.95, .058), (r*.8, .032), (r*.4, .012), (0, .010)], col, 22)
def pentola(r=.15, h=.17, mat='ceramica', col=(.45, .22, .12)): tornio(mat, (0, 0, 0), [(0, 0), (r*.6, .004), (r*.95, h*.28), (r, h*.55), (r*.86, h*.85), (r*.90, h), (r*.82, h), (r*.78, h*.82), (r*.6, h*.6)], col, 24); [tubo(mat, [(s*r*.86, 0, h*.92), (s*r*1.15, 0, h*.86), (s*r*.99, 0, h*.55)], .011, col) for s in (-1, 1)]
def paiolo(r=.19, h=.24, z_c=.9):
    tornio('rame', (0, 0, 0), [(0, 0), (r*.55, .012), (r*.92, h*.30), (r, h*.62), (r*.97, h), (r*1.04, h+.006), (r*.95, h+.01), (r*.93, h*.6), (r*.5, .03), (0, .02)], (.55, .5, .5), 28); tubo('ferro', [(r*math.cos(t), 0, h+r*.95*math.sin(t)) for t in np.linspace(0, math.pi, 13)], .007); catena((0, 0, h+r*.95), (0, 0, z_c))
def catena(a, b, r=.016):
    a, b = Vector(a), Vector(b); L = (b-a).length; n = max(1, int(L/(r*2.6)))
    for i in range(n): c = a+(b-a)*(i+.5)/n; e = L/n*.62; tubo('ferro', [c+Vector(((r*.6*math.cos(t), 0) if i % 2 else (0, r*.6*math.cos(t)))+(e*math.sin(t),)) for t in np.linspace(0, 6.28, 9)[:-1]], r*.22, n=5, chiuso=True)
def candela(h=.14, base_='ferro', luce=None):
    if base_ == 'ferro': tornio('ferro', (0, 0, 0), [(0, 0), (.055, 0), (.055, .006), (.012, .012), (.009, .05), (.022, .055), (.018, .06), (0, .06)], n=16)
    z = .055 if base_ else 0; tornio('cera', (0, 0, z), [(0, 0), (.011, 0), (.0105, h*.9), (.008, h), (0, h-.002)], n=12, ond=.03); tubo('ferro', [(0, 0, z+h-.003), (.002, 0, z+h+.010)], .0012, NERO, 5); fuoco((0, 0, z+h+.022), .016, 'candela', luce)
def lume(p, z_su, luce=None):
    """lucerna di ferro a olio appesa a un gancio"""
    with qui(p): tornio('ferro', (0, 0, 0), [(0, 0), (.045, .004), (.056, .022), (.050, .024), (.04, .008), (0, .006)], n=16); asse('ferro', (0, -.03, .018), (0, -.085, .030), .035, .006); tubo('ferro', [(0, .05, .02), (0, .055, .10), (0, .02, .17), (0, 0, .20)], .004); tubo('ferro', [(0, 0, .19), (0, 0, z_su-p[2])], .003); fuoco((0, -.085, .055), .022, 'lume', luce)
def mortaio(h=.14, mat='ottone', p=True):
    r = h*.48; tornio(mat, (0, 0, 0), [(0, 0), (r*.80, 0), (r*.80, .012), (r*.62, .024), (r*.70, h*.45), (r*.78, h*.75), (r, h*.96), (r, h), (r*.86, h), (r*.6, h*.5), (0, h*.25)], n=28)
    if p: tubo(mat, [(0, 0, h*.3), (r*.62, .01, h*1.1), (r*1.05, .015, h*1.55)], [.017, .009, .013], n=10)
def bilancia(h=.42):
    """bilancina a piatti d'ottone appesa: gancio in alto a z=0"""
    tubo('ferro', [(0, 0, 0), (0, 0, -.10)], .004); tubo('ferro', [(-.20, 0, -.115), (0, 0, -.10), (.20, 0, -.115)], [.003, .006, .003])
    for s in (-1, 1):
        for k in range(3): t = 2.094*k; tubo('vimini', [(s*.20, 0, -.115), (s*.20+.07*math.cos(t), .07*math.sin(t), -h+.02)], .0012, n=4)
        tornio('ottone', (s*.20, 0, -h), [(0, 0), (.05, .006), (.076, .022), (.073, .023), (.048, .009), (0, .004)], n=20)
def libro(w=.17, d=.24, h=.045, col=(.8, .6, .4)): cassa('cuoio', (0, 0, 0), (w, d, h), col, sm=.006); cassa('carta', (.004, 0, .006), (w, d-.014, h-.012), sm=.001)
def pane(r=.13, col=(1, 1, 1)): pasta('pane', (0, 0, 0), (r, r*R.uniform(.92, 1.05), r*.55), col, sch=.2, croce=True, n=3, uvb=(.01, .51, .49, .99), rz=R.uniform(0, 3))
def forma(r=.16, h=.10): tornio('pane', (0, 0, 0), [(0, 0), (r*.96, 0), (r, .012), (r*1.02, h/2), (r, h-.012), (r*.96, h), (0, h+.003)], (1.1, 1, .85), 28, uvb=(.52, .98, .46, .52))
def prosciutto(p):
    with qui(p): foglio('pane', lambda u, v: (lambda r: Vector((r*math.cos(6.283*u), r*.62*math.sin(6.283*u), -.10-.52*v)))(.115*math.sin(math.pi*min(1, .10+v*.93))**.75*(.32+.68*min(1, v*1.5))+.012), 18, 14, (.95, .8, .7), uv=lambda a, b: (.53+.20*a, .37+.11*b)); tubo('vimini', [(0, 0, 0), (0, 0, -.12)], .004)
def salami(p, n=5):
    with qui(p):
        for k in range(n): x = (k-(n-1)/2)*.065; L = R.uniform(.26, .36); tubo('cuoio', [(x+.01*math.sin(j), 0, -.07-L*j/6) for j in range(7)], [.006, .019, .022, .022, .021, .019, .006], (.75, .42, .34), 10); tubo('vimini', [(x, 0, 0), (x, 0, -.08)], .0018, n=4)
def treccia(p, mat='carta', col=(1.1, 1.05, 1), n=9, r=.024):
    with qui(p):
        tubo('vimini', [(0, 0, 0), (0, 0, -.05*n*.8)], .008, (1.2, 1.1, .8))
        for k in range(n): t = k*2.4; pasta(mat, (.032*math.cos(t), .028*math.sin(t), -.08-k*.036), (r, r, r*.95), col, n=2, sch=1, rum=.03)
def fascina(L=.75, r=.13, col=(.7, .62, .5)):
    for k in range(20): t = 2.4*k; q = r*math.sqrt(k/20); e = R.uniform(-.03, .03); tubo('legno', [(-L/2+e, q*math.cos(t), r+q*math.sin(t)), (e, q*math.cos(t)*.86+R.uniform(-.01, .01), r+q*math.sin(t)*.86), (L/2+e, q*math.cos(t)*1.1, r+q*math.sin(t)*1.1)], R.uniform(.009, .017), col, 6)
    for x in (-.16, .16): tubo('vimini', [(x, r*1.02*math.cos(t), r+r*1.02*math.sin(t)) for t in np.linspace(0, 6.28, 14)[:-1]], .006, chiuso=True)
def ceppo(L=.42, r=.055, bruciato=False): c = (.12, .10, .09) if bruciato else (.72, .62, .5); tubo('legno', [(-L/2, 0, 0), (0, .01, .006), (L/2, 0, 0)], [r, r*1.04, r*.94], c, 9)
def corda(p, r=.12, giri=5):
    with qui(p): tubo('vimini', [(r*math.cos(t)*(1+.02*math.sin(t*3.3)), r*math.sin(t), .012+.019*t/6.283) for t in np.linspace(0, 6.283*giri, giri*16)], .010, (.9, .8, .6), 6)
def scala_mediano(w, L, H, col=None):
    """scaletta ripida che sale al mediano: parte in y=0 e sale verso +y"""
    col = col or R.choice(ROVERE)
    for s in (-1, 1): asse('legno', (s*w/2, 0, 0), (s*w/2, L, H), .16, .04, col, su=(1, 0, 0))
    n = int(H/.24)
    for i in range(1, n): cassa('legno', (0, L*i/n, H*i/n-.03), (w-.03, .19, .032), col, vecchio=.001)
    urto(-w/2-.03, w/2+.03, .1, L, H*.9)
# ---- fuoco
def camino(w=1.35, h_c=1.55, H=3.15, gola=.62, acceso=True):
    """focolare a terra addossato al muro (y=0, sporge verso -y) con cappa intonacata su architrave di legno"""
    cassa('pietra', (0, -.42, 0), (w+.15, .84, .13), (.85, .82, .78), sm=.012); [cassa('mattone', (s*(w/2-.07), -.30, .13), (.14, .58, h_c-.13), sm=.006) for s in (-1, 1)]; foglio('mattone', lambda u, v: Vector(((u-.5)*(w-.26), -.02, .13+v*(h_c-.13))), 8, 8, (.22, .19, .18))
    cassa('legno', (0, -.60, h_c), (w+.18, .16, .17), (.55, .5, .45), sm=.014); d0, d1 = .66, gola*.55
    for z0, z1 in ((h_c+.17, H),):
        P = lambda s, t: ((w/2+.05)*(1-t)+(w*.32)*t)*s; Y = lambda t: -(d0*(1-t)+d1*t)
        foglio('muro', lambda u, v: Vector((P(2*u-1, v), Y(v), z0+(z1-z0)*v)), 10, 8, (.92, .86, .78)); [foglio('muro', lambda u, v: Vector((P(s, v), Y(v)*u, z0+(z1-z0)*v)), 5, 8, (.92, .86, .78)) for s in (-1, 1)]
    cassa('muro', (0, -d0-.03, h_c+.17), (w+.22, .10, .05), sm=.01); foglio('legno', lambda u, v: Vector(((u-.5)*w, -.62*v, h_c+.02)), 3, 3, (.08, .07, .07)); urto(-w/2, w/2, -.84, 0, .5); urto(-w/2, w/2, -.70, 0, H, h_c)
    for s in (-1, 1): asse('ferro', (s*.26, -.62, .14), (s*.26, -.14, .20), .025, .025); asse('ferro', (s*.26, -.60, .13), (s*.26, -.62, .40), .028, .028); tornio('ferro', (s*.26, -.62, .40), [(0, 0), (.022, .012), (.024, .03), (0, .05)], n=10)
    if acceso:
        with qui((0, -.36, .24)): ceppo(.62, .06, 1)
        with qui((.03, -.50, .22), .15): ceppo(.55, .05, 1)
        with qui((-.05, -.42, .33), -.3): ceppo(.46, .045, 1)
        braci((0, -.40, .13), .30, 46); fuoco((0, -.42, .26), .30, 'camino')
def braci(c, r, n):
    for _ in range(n): t = R.uniform(0, 6.28); q = r*math.sqrt(R.random()); k = R.uniform(.018, .034); acc = R.random() < .6; pasta('brace' if acc else 'ferro', (c[0]+q*math.cos(t), c[1]+q*math.sin(t)*.62, c[2]+k*.4+.05*(1-q/r)), (k, k*.8, k*.7), (1, 1, 1) if acc else (.7, .65, .6), n=1, sch=1, rum=.2)
def incudine(ceppo_=.52):
    tornio('legno', (0, 0, 0), [(0, 0), (.235, 0), (.225, .2), (.215, ceppo_), (.2, ceppo_+.008), (0, ceppo_+.006)], (.62, .52, .42), 20, ond=.02); tornio('ferro', (0, 0, ceppo_*.8), [(.219, -.02), (.224, -.02), (.224, .02), (.219, .02)], n=22); z = ceppo_
    cassa('ferro', (0, 0, z), (.20, .15, .05), sm=.012); cassa('ferro', (0, 0, z+.05), (.12, .085, .07), sm=.015); cassa('ferro', (0, 0, z+.12), (.30, .11, .085), (1.5, 1.5, 1.55), sm=.008); tubo('ferro', [(.14, 0, z+.165), (.22, 0, z+.172), (.30, 0, z+.185)], [.048, .032, .006], (1.4, 1.4, 1.45), 14); urto(-.24, .3, -.24, .24, .75)
def martello(L=.34, t=.05): asse('legno', (0, 0, 0), (0, 0, -L), .022, .03, (1.1, 1, .9), sm=.008); cassa('ferro', (0, 0, -L-.005), (t*2.2, t*.8, t*.8), (1.2, 1.2, 1.2), sm=.006)
def tenaglia(L=.46):
    for s in (-1, 1): tubo('ferro', [(s*.030, 0, 0), (s*.028, 0, -L*.55), (0, s*.004, -L*.78), (-s*.035, 0, -L*.88), (-s*.006, 0, -L)], [.006, .007, .010, .009, .006], n=7)
def ferro_cavallo(r=.062): foglio('ferro', lambda u, v: (lambda t: Vector(((r+(.5-v)*.022)*math.cos(t)*.92, 0, -r+(r+(.5-v)*.022)*math.sin(t)*1.12)))(math.radians(-62+304*u)), 22, 2, (1.3, 1.25, 1.2), sp=.008)
def mantice(L=1.05):
    """mantice doppio di cuoio e assi, ugello verso +x"""
    W = lambda t: .30*math.sin(min(1, t*1.15+.12)*math.pi*.62)+.035
    for z in (0, .20, .42): foglio('legno', lambda u, v: Vector((-L/2+L*u, (v-.5)*2*W(1-u), z*(1-u*.72)+.16*u*.72)), 12, 4, (.85, .8, .72), sp=.022)
    for z0 in (0, .20): [foglio('cuoio', lambda u, v: Vector((-L/2+L*u, s*(W(1-u)-.022*abs(math.sin(v*math.pi*3))), (z0+.21*v)*(1-u*.72)+.16*u*.72)), 12, 14, (.55, .45, .38)) for s in (-1, 1)]; foglio('cuoio', lambda u, v: Vector((-L/2+.022*abs(math.sin(v*math.pi*3)), (u-.5)*2*W(1), z0+.21*v)), 6, 14, (.55, .45, .38))
    tubo('ferro', [(L/2-.05, 0, .14), (L/2+.32, 0, .12)], [.04, .02], n=10)
# ---- filatura e tessitura
def telaio(w=1.75, d=1.5, h=1.95, col=None, panno=GUADO):
    """telaio orizzontale a licci: catena tesa, quattro licci, cassa col pettine, subbi"""
    col = col or R.choice(ROVERE); L = 'legno'
    for x in (-w/2, w/2):
        for y in (-d/2, d/2): cassa(L, (x, y, 0), (.11, .11, h if y > 0 else 1.0), col)
        cassa(L, (x, 0, .86), (.09, d, .12), col); cassa(L, (x, 0, .18), (.08, d, .09), col); asse(L, (x, d/2, h-.06), (x, -d*.12, h-.06), .10, .08, col); asse(L, (x, d/2-.05, h-.45), (x, d/2-.40, h-.08), .06, .05, col)
    for y, z in ((d/2, h-.10), (-d*.10, h-.10), (d/2, .22)): cassa(L, (0, y, z), (w, .08, .09), col)
    for y, z, r in ((-d/2+.05, .72, .075), (d/2-.05, .78, .10)): tubo(L, [(-w/2-.10, y, z), (w/2+.10, y, z)], r*.8, col, 14); tubo('lana', [(-w*.41, y, z), (w*.41, y, z)], r*1.12, panno if y < 0 else BIANCO, 18)
    tubo(L, [(-w/2, -d/2+.02, .93), (w/2, -d/2+.02, .93)], .045, col, 12); ww = w*.80; foglio('lana', lambda u, v: Vector(((u-.5)*ww, -d/2+.03+.42*v, .977-.0*v)), 12, 4, panno)
    n = 110
    for i in range(n):         # fili di ordito, a due livelli dietro i licci
        x = -ww/2+ww*(i+.5)/n; k = (i % 2)*2-1; asse('lana', (x, -d/2+.45, .977), (x, .06, .977+.055*k), .0045, .0025, BIANCO, sm=0); asse('lana', (x, .06, .977+.055*k), (x, d/2-.05, .90), .0045, .0025, BIANCO, sm=0)
    for j in range(4):
        y = -.02+.055*j; dz = .05*((j % 2)*2-1)
        for z in (.80, 1.18): asse(L, (-ww/2-.05, y, z+dz), (ww/2+.05, y, z+dz), .028, .014, col)
        foglio('tela', lambda u, v: Vector(((u-.5)*ww, y, .81+dz+.37*v)), 2, 2, (.55, .52, .45)) if 0 else [asse('tela', (-ww/2+ww*(i+.5)/46, y, .81+dz), (-ww/2+ww*(i+.5)/46, y, 1.18+dz), .003, .002, sm=0) for i in range(46)]
        [tubo('vimini', [(x, y, 1.19+dz), (x*.8, y, h-.12)], .003, n=4) for x in (-ww*.35, ww*.35)]
    for z in (.88, 1.07): cassa(L, (0, -d/2+.52, z), (w*.94, .045, .055), col)
    [asse('vimini', (-ww/2+ww*(i+.5)/90, -d/2+.52, .93), (-ww/2+ww*(i+.5)/90, -d/2+.52, 1.08), .003, .008, sm=0) for i in range(90)]
    for x in (-w*.45, w*.45): asse(L, (x, -d/2+.52, 1.10), (x*.98, -d*.10, h-.08), .05, .025, col)
    for i in range(4): asse(L, (-.24+.16*i, -d*.36, .06), (-.2+.13*i, d*.30, .13), .07, .022, col)
    with qui((.25, -d/2+.22, .982), .2): foglio('noce', lambda u, v: Vector(((u-.5)*.28, (v-.5)*.045*math.sin(math.pi*(u*.94+.03))**.6, .024*math.sin(math.pi*(u*.94+.03)))), 12, 3, sp=.008)
    cassa(L, (0, -d/2-.36, .50), (w*.8, .24, .045), col); [cassa(L, (x, -d/2-.36, 0), (.05, .2, .50), col) for x in (-w*.34, w*.34)]; urto(-w/2-.05, w/2+.05, -d/2-.48, d/2+.05, h)
def filatoio(col=None):
    """filatoio grande a ruota, girato a mano, per la lana cardata"""
    col = col or R.choice(ROVERE); cassa('legno', (0, 0, .42), (1.15, .13, .055), col)
    for x, y in ((-.5, -.12), (-.5, .12), (.5, 0)): asse('legno', (x*.9, y*.3, .43), (x*1.05, y*1.6, 0), .04, .04, col)
    cassa('legno', (.28, 0, .47), (.05, .07, .52), col); r = .50; c = Vector((.28, -.07, .92)); foglio('legno', lambda u, v: c+Vector((r*math.cos(6.283*u), (v-.5)*.085, r*math.sin(6.283*u))), 48, 1, col, sp=.012)
    for k in range(10): t = 6.283*k/10; tubo('legno', [c, c+Vector((r*math.cos(t), 0, r*math.sin(t)))], [.012, .008], col, 7)
    tubo('legno', [c-Vector((0, .06, 0)), c+Vector((0, .10, 0))], .035, col, 12); cassa('legno', (-.46, 0, .47), (.04, .16, .26), col); tubo('ferro', [(-.46, -.20, .70), (-.46, .10, .70)], .004); tubo('lana', [(-.46, -.17, .70), (-.46, -.11, .70), (-.46, -.05, .70)], [.004, .022, .006], BIANCO, 10)
    for s in (-1, 1): tubo('vimini', [c+Vector((.05, 0, s*r)), (-.46, -.07, .70+s*.012)], .0018, n=4)
    urto(-.55, .8, -.2, .2, 1.3)
def cardi(p):
    with qui(p, R.uniform(-.4, .4)): cassa('legno', (0, 0, 0), (.22, .12, .014)); cassa('ferro', (0, 0, .014), (.20, .10, .006), (.8, .8, .8)); asse('legno', (0, .05, .008), (0, .20, .008), .025, .018)
def vello(p, r=.16):
    for k in range(5): pasta('lana', (p[0]+R.uniform(-.6, .6)*r, p[1]+R.uniform(-.6, .6)*r, p[2]+.03*k), (r*.62, r*.55, r*.38), BIANCO, n=3, rum=.22, sch=.8)
