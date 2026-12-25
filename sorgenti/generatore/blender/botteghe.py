"""Dodici interni a piano terra. Mestieri documentati negli statuti savonesi; arredi per analogia con immagini e inventari italiani 1480-1530.
Stanza tipo: 3,7 x 4,9 m, alta 3,15; la porta sta in y = 0, il passaggio al centro resta libero."""
from mobili import *
W, D, H = 3.7, 4.9, 3.15
SX, DX = -W/2, W/2
pi = math.pi
class ombra: pass
def dietro(x, z=0, d=0): return qui((x, D-.012-d, z))
def sin(y, z=0, d=0): return qui((SX+.012+d, y, z), pi/2)
def des(y, z=0, d=0): return qui((DX-.012-d, y, z), -pi/2)
def guscio(piano='cotto', muro=(1, .97, .92), soffitto='travi', zoccolo=None, tinta_piano=(1, 1, 1), porta=None, vano=None):
    p = [R.uniform(0, 6.28) for _ in range(6)]; onda = lambda a, b: .009*math.sin(a*1.7+p[0])*math.cos(b*1.9+p[1])+.004*math.sin(a*4.6+b*3.1+p[2])
    N = 24; foglio(piano, lambda u, v: Vector((SX-.03+(W+.06)*u, (D+.03)*v, .004*math.sin(u*9+p[3])*math.sin(v*11+p[4]) if 0 < u < 1 and 0 < v < 1 else 0)), N, 30, tinta_piano, var=.03)
    hm = H if soffitto == 'travi' else 1.9
    foglio('muro', lambda u, v: Vector((SX+onda(u*D, v*H), (D+.03)*u, hm*v)), 30, 20, muro, var=.02); foglio('muro', lambda u, v: Vector((DX+onda(u*D+3, v*H), (D+.03)*(1-u), hm*v)), 30, 20, muro, var=.02)
    for a, b in ([(SX-.03, DX+.03)] if vano is None else [(SX-.03, vano[0]), (vano[1], DX+.03)]): foglio('muro', lambda u, v: Vector((a+(b-a)*u, D+onda(a-SX+(b-a)*u+7, v*H), H*v)), max(6, round(24*(b-a)/W)), 20, muro, var=.02)
    foglio('fronte', lambda u, v: Vector((DX-W*u, 0, H*v)), 24, 20, muro, var=.02)
    if soffitto == 'travi':
        n = 7; c = R.choice([(.62, .52, .44), (.5, .42, .36), (.75, .66, .56)])
        for i in range(n): y = D*(i+.5)/n; cassa('legno', (R.uniform(-.01, .01), y, H-.20), (W+.02, .13, .17), c, sm=.014, vecchio=.003)
        m = 13
        for i in range(m): cassa('legno', (SX+W*(i+.5)/m, D/2, H-.032), (W/m-.004, D, .03), tuple(q*.9 for q in c), sm=.003)
    else:         # volta a botte ribassata: "voltae" delle botteghe savonesi, con il mediano sopra
        z0 = 1.9; f = H-z0-.05; foglio('muro', lambda u, v: Vector((SX+W/2*(1-math.cos(pi*u)), D*v, z0+f*math.sin(pi*u)+onda(u*4, v*D)*1.2*math.sin(pi*u))), 30, 30, muro, var=.02); [cassa('pietra', (s*(W/2-.03), D/2, z0-.05), (.08, D, .07), (.9, .87, .82), sm=.012) for s in (-1, 1)]
    if zoccolo: [foglio(zoccolo, lambda u, v: Vector((s*(W/2-.022), D*(u if s < 0 else 1-u), .92*v)), 24, 6, uv=lambda a, b: (a*D/.52, b*.92/.52), var=.02) for s in (-1, 1)]; foglio(zoccolo, lambda u, v: Vector((SX+W*u, D-.022, .92*v)), 20, 6, uv=lambda a, b: (a*W/.52, b*.92/.52), var=.02)
    if porta is not None:
        with dietro(porta): portina()
def portina(w=.85, h=1.95):
    n = 4; c = R.choice(ROVERE); [cassa('legno', (-w/2+w*(i+.5)/n, -.03, .02), (w/n-.005, .035, h), tuple(q*.8 for q in c), vecchio=.001) for i in range(n)]; [cassa('legno', (0, -.055, z), (w-.06, .025, .10), c) for z in (.3, 1.05, 1.65)]; [cassa('pietra', (s*(w/2+.08), -.03, 0), (.15, .09, h), (.95, .92, .88), sm=.01) for s in (-1, 1)]; cassa('pietra', (0, -.03, h), (w+.34, .10, .17), (.95, .92, .88), sm=.01); [asse('ferro', (-w/2, -.075, z), (w*.25, -.075, z), .035, .006) for z in (.42, 1.76)]; tubo('ferro', [(w*.34+.03*math.cos(t), -.085, 1.0+.03*math.sin(t)) for t in np.linspace(0, 6.28, 12)[:-1]], .005, chiuso=True)
def ante(lato=-1, h=2.05):
    """ante della bottega, tolte e appoggiate al muro di fianco all'ingresso"""
    c = R.choice(ROVERE)
    for k in range(2):
        with qui((lato*(W/2-.05-.05*k), .62+.05*k, 0), pi/2): [cassa('legno', (-.36+.18*i, 0, .01), (.176, .03, h-.06*k), c, vecchio=.001) for i in range(5)]; [cassa('legno', (0, lato*.025, z), (.84, .02, .09), c) for z in (.3, 1.6)]
def riempi(w, z, passo, fn, y=-.16, prob=1, giri=0):
    n = int(w/passo)
    for i in range(n):
        if R.random() > prob: continue
        with qui((-w/2+w*(i+.5)/n+R.uniform(-.012, .012), y+R.uniform(-.015, .015), z), R.uniform(-giri, giri)): fn(i)
def attrezzi(w, z, L):
    cassa('legno', (0, -.02, z), (w, .035, .07))
    for i, f in enumerate(L):
        x = -w/2+w*(i+.5)/len(L); tubo('ferro', [(x, 0, z+.045), (x, -.06, z+.04), (x, -.065, z+.06)], .004)
        with qui((x, -.065, z+.03)): f()
def forbici(L=.34, col=(1.2, 1.2, 1.25)):
    for s in (-1, 1): asse('ferro', (s*.012, 0, -L*.45), (s*.002, 0, -L), .030, .005, col); tubo('ferro', [(s*.012, 0, -L*.45), (s*.030, 0, -L*.22), (s*.020, 0, -.02), (0, 0, 0)], .006, col, 6)
def coltello(L=.26): asse('ferro', (0, 0, 0), (0, 0, -L*.6), .028, .003, (1.4, 1.4, 1.45)); asse('corno', (0, 0, 0), (0, 0, L*.36), .022, .016, sm=.006)
def sega(L=.6): asse('ferro', (0, 0, 0), (0, 0, -L), .06, .002, (1.2, 1.15, 1.1)); [asse('legno', (-.06, 0, z), (.26, 0, z), .035, .022) for z in (0, -L)]; asse('legno', (.12, 0, 0), (.12, 0, -L), .03, .022); tubo('vimini', [(.24, 0, 0), (.24, 0, -L)], .004)
def pan_zucchero(h=.26): tornio('carta', (0, 0, 0), [(0, 0), (h*.26, 0), (h*.27, .01), (h*.13, h*.7), (h*.05, h*.95), (0, h)], (1.05, 1.0, .92), 18, ond=.02)
def mazzo(p, L=.34, col=(.9, 1, .7), n=46):
    with qui(p):
        tubo('vimini', [(0, 0, 0), (0, 0, -.10)], .003)
        for k in range(n): t = 2.4*k; q = .075*math.sqrt(k/n); x, y = q*math.cos(t), q*math.sin(t); tubo('foglia', [(0, 0, -.08), (x*.5, y*.5, -.08-L*.5), (x*1.6, y*1.6, -.08-L*R.uniform(.8, 1))], [.0018, .0050, .0022], tuple(c*R.uniform(.45, .85)*q for c, q in zip(col, (1.25, .85, .8))), 4)
def bottiglia(h=.2, col=(.8, 1, .85)): r = h*.28; tornio('vetro', (0, 0, 0), [(0, .01), (r*.7, 0), (r, h*.12), (r, h*.36), (r*.6, h*.52), (r*.24, h*.64), (r*.22, h*.92), (r*.34, h)], col, 18)
def boccale(h=.13, col=None): brocca(h, col or R.choice([(1, .78, .36), (.62, .74, .32), (.60, .30, .16), (1.1, 1.05, .9)]))
def trucioli(n, x0, x1, y0, y1):
    for _ in range(n):
        x, y, a, r = R.uniform(x0, x1), R.uniform(y0, y1), R.uniform(0, 6.28), R.uniform(.012, .026); g = R.uniform(4, 9); foglio('legno', lambda u, v: Vector((x+math.cos(a)*(u*.05)+r*math.cos(g*u)*math.sin(a), y+math.sin(a)*(u*.05)-r*math.cos(g*u)*math.cos(a), .006+r+r*math.sin(g*u)+.0*v))+Vector((math.cos(a), math.sin(a), 0))*v*.022, 9, 1, (1.9, 1.7, 1.4))
def berrettaio():
    guscio('cotto', (1, .96, .88), porta=1.05); ante(-1)
    def cap(i, L=(GRANA, GRANA, NERO, NERO, BIANCO, GUADO)): berretto(R.choice(L), R.uniform(.112, .13))
    with dietro(-.70): scaffale(2.2, 2.15, .36, (.55, .95, 1.35, 1.75)); [riempi(2.1, z, .285, cap, -.19) for z in (.55, .95, 1.35)]; riempi(2.1, 1.75, .285, cap, -.19, .6)
    with des(2.35, d=.45): banco(1.7, .62, .88)
    with qui((DX-.46, 2.35, .88)):
        for y, c in ((-.62, NERO), (-.34, GRANA)):
            for k in range(3):
                with qui((R.uniform(-.01, .01), y, .058*k)): berretto(c)
        with qui((.05, .15, .012), .5): forbici_piano()
        with qui((-.1, .5, 0)): tornio('legno', (0, 0, 0), [(0, 0), (.07, 0), (.07, .02), (.045, .03), (.045, .07), (.10, .085), (.115, .13), (.10, .17), (0, .19)], (1, .9, .8), 22); [None for _ in ()]
        with qui((-.1, .5, .115)): berretto(GRANA)
        with qui((.16, .60, 0)): candela(.12)
    with sin(2.6): attrezzi(1.7, 1.62, [lambda c=c: cappio(c) for c in (GRANA, NERO, GRANA, BIANCO, NERO, GUADO)])
    with sin(2.6, d=.36): panca(1.5)
    with qui((SX+.36, 2.15, .455), .3): lavoro_ferri(GRANA)
    with qui((SX+.36, 2.95, .455), -.5): lavoro_ferri(BIANCO)
    with qui((SX+.62, 3.55, 0)): cesta(.30, .30); vello((0, 0, .28), .22); urto(-.3, .3, -.3, .3, .4)
    with qui((-.15, 3.35, 0)): sgabello()
    with qui((.05, 3.30, .46)): cardi((0, 0, 0)); cardi((.02, .02, .03))
    with qui((1.45, 3.75, 0)): secchio(.55, .30, True, False, 20); urto(-.3, .3, -.3, .3, .55)
    lume((.55, 2.6, 2.05), H-.2)
def cappio(c):
    with qui((0, -.05, -.05), 0, pi/2*.86): berretto(c)
def forbici_piano():
    with qui((0, 0, 0), 0, -pi/2): forbici()
def lavoro_ferri(c):
    foglio('lana', lambda u, v: Vector(((.07+.03*v)*math.cos(6.283*u), (.07+.03*v)*math.sin(6.283*u), .10*(1-v)+.004*math.sin(40*u))), 26, 6, c); [tubo('ferro', [(.10*math.cos(t), .10*math.sin(t), .105), (.12*math.cos(t+1.9), .12*math.sin(t+1.9), .115)], .0022, (1.5, 1.5, 1.5), 5) for t in (0, 1.57, 3.14, 4.71)]; pasta('lana', (.22, .05, .045), (.05, .05, .045), c, sch=1, n=3, rum=.08)
def lanaiolo():
    guscio('cotto', (1, .97, .92)); ante(1)
    with qui((-.10, 3.88, 0)): telaio(1.85, 1.45)
    with sin(1.95, d=.0): scaffale(1.75, 2.1, .40, (.12, .55, .95, 1.35, 1.72)); [riempi(1.7, z, .57, lambda i: pezza(.50, .32, R.uniform(.20, .30)), -.21) for z in (.12, .55, .95, 1.35)]; riempi(1.7, 1.72, .57, lambda i: pezza(.5, .32, .14), -.21, .7)
    with des(2.0, d=.46): banco(1.6, .66, .86)
    with qui((DX-.47, 2.0, .86), pi/2):
        with qui((-.48, 0, 0)): pezza(.5, .36, .10, GRANA)
        with qui((-.48, 0, .105), .1): pezza(.48, .34, .08, GUADO)
        foglio('lana', lambda u, v: Vector((-.05+.62*u, -.36+.62*v-(.0 if v > .1 else 0), .010+.006*math.sin(u*8)*math.sin(v*6))), 14, 14, VERDE, sp=.004)
        foglio('lana', lambda u, v: Vector((-.05+.62*u+.02*math.sin(v*4), -.363-.03*math.sin(u*14)*v, .010-.42*v)), 24, 10, VERDE, sp=.004)
        with qui((.34, .10, .024), 1.0): forbici_piano()
        asse('noce', (-.2, .28, .012), (.75, .28, .012), .03, .015)
        with qui((.72, .16, 0)): candela(.12)
    with des(3.05): cassa('legno', (0, -.02, 2.15), (1.9, .05, .05)); [(_drappo(x, c)) for x, c in ((-.62, OCRA), (0, GRANA), (.62, BIGIO))]
    with qui((1.38, 3.35, 0), -1.2): filatoio()
    with qui((1.45, 4.45, 0)): cesta(.28, .28); vello((0, 0, .26), .2); urto(-.3, .3, -.3, .3, .4)
    lume((.55, 2.8, 2.1), H-.2)
def _drappo(x, c):
    with qui((x, -.02, 2.17)): drappo(.55, 1.25, c, 4)
def calzolaio():
    guscio('terra', (.95, .88, .78), porta=-1.1); ante(-1)
    with dietro(.64): scaffale(2.2, 2.1, .34, (.5, .9, 1.3, 1.7))
    with dietro(.64):
        def paio(i): c = R.choice([(.35, .28, .24), (.12, .10, .10), (.7, .5, .35), (.85, .62, .42), (.45, .12, .09)]); [_in((s*.052, .10, 0), R.uniform(-.06, .06), lambda: scarpa(c)) for s in (-1, 1)]
        [riempi(2.1, z, .255, paio, -.17, .9) for z in (.5, .9, 1.3)]; riempi(2.1, 1.7, .26, lambda i: _in((0, .08, 0), 0, lambda: forma_piede()), -.17)
    with des(3.0): tubo('legno', [(-.95, -.18, 1.95), (.95, -.18, 1.95)], .02, (.8, .7, .6)); [asse('legno', (x, 0, 1.95), (x, -.20, 1.95), .04, .04) for x in (-.8, .8)]
    with des(3.0):
        for k in range(5):
            c = R.choice([(.8, .6, .42), (.5, .36, .26), (.16, .13, .12)])
            for s in (-1, 1): _in((-.72+.36*k+s*.06, -.18, 1.93-.44), R.uniform(-.2, .2), lambda: scarpa(c, .42))
    with sin(2.75, d=.40): tavolo(1.35, .60, .62)
    with qui((SX+.42, 2.75, .62)):
        foglio('cuoio', lambda u, v: Vector((-.24+.5*u+.02*math.sin(v*7), -.55+.75*v, .004+.01*math.sin(u*5+v*4)**2)), 12, 14, (1.3, 1.05, .8), sp=.004); _in((.1, .1, .02), 1, mezzaluna); _in((-.12, .42, 0), 1.2, lambda: scarpa((.6, .42, .3))); _in((.1, .46, 0), .2, lambda: tornio('ceramica', (0, 0, 0), [(0, 0), (.04, 0), (.06, .05), (.055, .05), (.035, .01), (0, .008)], (.6, .34, .2), 18)); [_in((-.05+.05*k, -.40-.03*k, .012), 1.4+.1*k, lambda: _in((0, 0, 0), 0, lambda: asse('corno', (0, 0, .008), (.09, 0, .008), .022, .018, sm=.007)) or tubo('ferro', [(.09, 0, .008), (.15, 0, .008)], .0022)) for k in range(3)]; _in((.18, -.25, 0), 0, lambda: candela(.11))
    with qui((-.72, 2.55, 0)): sgabello(.40)
    with qui((-.78, 3.45, 0)): sgabello(.36)
    with qui((SX+.45, 3.95, 0)): cassa('legno', (0, 0, 0), (.42, .42, .55), (.6, .5, .42), sm=.02); _in((0, 0, .55), .4, lambda: martello_piano()); urto(-.21, .21, -.21, .21, .55)
    with dietro(-1.1, 2.55): tubo('legno', [(-.55, -.05, .02), (.55, -.05, .02)], .018)
    with qui((.10, 1.0, 0)): pass
    with des(1.15): [_in((x, -.02, 1.95), 0, lambda c=c: pelle(c)) for x, c in ((-.35, (1.1, .85, .6)), (.38, (.55, .38, .27)))]
    lume((-.95, 2.8, 1.75), H-.2)
def _in(p, rz, f):
    with qui(p, rz): f()
    return None
def mezzaluna(): foglio('ferro', lambda u, v: Vector((.07*math.cos(pi*u)*(1-.75*v), -.07*math.sin(pi*u)*(1-.95*v), 0)), 16, 2, (1.5, 1.5, 1.55), sp=.003); asse('corno', (0, 0, .001), (0, .10, .001), .024, .02, sm=.007)
def martello_piano():
    with qui((0, 0, .02), 0, pi/2): martello(.26, .035)
def forma_piede():
    with qui((0, 0, 0)):
        S = [(0, .026, .07), (.03, .032, .09), (.08, .030, .085), (.13, .036, .062), (.18, .044, .046), (.225, .046, .038), (.255, .036, .028), (.265, .016, .016)]
        def f(u, v): q = v*(len(S)-1); i = min(int(q), len(S)-2); t = q-i; y, w, h = (S[i][k]*(1-t)+S[i+1][k]*t for k in range(3)); a = 6.283*u; return Vector((w*math.cos(a), -y, h/2+h/2*math.sin(a)))
        foglio('legno', f, 16, 18, (1.3, 1.15, .95))
def pelle(c): foglio('cuoio', lambda u, v: Vector(((u-.5)*(.62+.20*math.sin(v*6.5+.6)+.05*math.sin(v*17)), -.03-.02*math.sin(u*6+v*3), -1.15*v-.10*abs(u-.5)*math.cos(v*7))), 18, 18, c, sp=.003)
def bottaio():
    guscio('terra', (.95, .90, .82), porta=1.1); ante(-1)
    for x, z in ((-1.38, 0), (-.62, 0), (-1.0, .57)):
        with qui((x, 4.32, z)): botte(1.0, .36, True, cerchi=R.choice(['legno', 'ferro']))
    [_in((x, y, 0), 0, lambda h=h, r=r: botte(h, r)) for x, y, h, r in ((1.42, 2.1, .85, .30), (1.44, 2.78, .95, .33))]; _in((1.43, 2.1, .85), 0, lambda: botte(.42, .17, cerchi='legno'))
    with qui((-.98, 2.6, 0)):      # botte in lavorazione: doghe aperte in alto, un solo cerchio
        r, h, n = .34, .92, 18; c = (1.35, 1.25, 1.1)
        for i in range(n):
            a = 6.283*i/n; asse('legno', (r*.80*math.cos(a), r*.80*math.sin(a), 0), (r*1.35*math.cos(a), r*1.35*math.sin(a), h), .10, .018, c, su=(-math.sin(a), math.cos(a), 0)) if 0 else foglio('legno', lambda u, v: Vector(((r*(.80+.55*v+.10*math.sin(pi*v)))*math.cos(a+(u-.5)*.31), (r*(.80+.55*v+.10*math.sin(pi*v)))*math.sin(a+(u-.5)*.31), h*v+.02*math.sin(i*7)*v)), 1, 8, c, sp=.018)
        tornio('ferro', (0, 0, .20), [(r*.965, -.02), (r*.975, -.02), (r*1.0, .02), (r*.99, .02)], n=30); braci((0, 0, .02), .14, 22); fuoco((0, 0, .10), .10, 'camino', 28); urto(-.4, .4, -.4, .4, .9)
    with sin(3.45): attrezzi(1.5, 1.72, [ascia, lambda: sega(.62), lambda: martello(.36, .06), ascia, tenaglia, coltellone])
    with des(3.62): [asse('legno', (-.42+.10*k, -.32+.012*k, 0), (-.44+.10*k, -.03, R.uniform(1.25, 1.55)), .085, .02, R.choice(ROVERE)) for k in range(9)]
    with des(3.62, 1.95): [tubo('vimini', [((-.45+.3*k)+.27*math.cos(t), -.05-.02*k, .27*math.sin(t)) for t in np.linspace(0, 6.283, 30)[:-1]], .010, (.75, .6, .45), 6, chiuso=True) for k in range(4)]
    with qui((.35, 3.35, 0), .35):       # capra per lavorare di coltello
        cassa('legno', (0, 0, .42), (1.25, .20, .06), (1, .92, .8), sm=.012); [asse('legno', (x, s*.06, .43), (x*1.12, s*.20, 0), .05, .05) for x in (-.5, .5) for s in (-1, 1)]; asse('legno', (.28, 0, .15), (.18, 0, .82), .08, .05); cassa('legno', (.16, 0, .80), (.12, .24, .09), sm=.012); asse('legno', (-.05, 0, .50), (.42, 0, .66), .20, .03); urto(-.65, .65, -.12, .12, .5)
    trucioli(75, -.5, 1.2, 2.2, 4.0); trucioli(35, -1.6, -.4, 1.9, 3.4)
    with qui((SX+.35, 1.75, 0)): botte(.52, .20, cerchi='legno')
    lume((.2, 2.7, 2.1), H-.2)
def ascia(): asse('legno', (0, 0, 0), (0, 0, -.30), .024, .034, (1.1, 1, .9)); foglio('ferro', lambda u, v: Vector((-.02-.16*u, (v-.5)*(.03+.09*u), -.30+.05*u*u)), 6, 3, (1.3, 1.3, 1.35), sp=.008)
def coltellone(): asse('ferro', (0, 0, -.06), (0, 0, -.40), .045, .004, (1.4, 1.4, 1.45)); [asse('legno', (0, 0, z), (.10, 0, z), .028, .028, sm=.009) for z in (-.04, -.42)]
def speziale():
    guscio('cotto', (1.04, 1.02, .97), 'volta', 'laggioni'); ante(1)
    with dietro(0): scaffale(3.0, 2.12, .32, (.98, 1.30, 1.60, 1.88), NOCE[1], 'noce')
    with dietro(0):
        for z, h, p in ((.98, .23, .152), (1.30, .20, .142), (1.60, .19, .135)): k = R.randrange(4); riempi(2.92, z, p, lambda i: albarello(h*R.uniform(.92, 1.05), (k+i//6) % 4), -.17, .96, 3)
        riempi(2.9, 1.88, .19, lambda i: R.choice([lambda: albarello(.15, 1), lambda: bottiglia(.17), lambda: scatola()])(), -.17, .9, .2)
        n = 10       # cassettini sotto gli scaffali
        for j in range(3):
            for i in range(n): x = -1.46+2.92*(i+.5)/n; cassa('noce', (x, -.30, .08+.29*j), (.275, .04, .265), NOCE[i % 3], sm=.008); tornio('ottone', (0, 0, 0), [(0, .022), (.010, .018), (.012, .010), (.006, 0)], n=10, M=tr((x, -.32, .21+.29*j), 0, pi/2))
    with qui((.12, 2.95, 0)): banco(2.0, .62, .95, NOCE[0])
    with qui((.12, 2.95, .95)):
        _in((-.72, .02, 0), 0, lambda: mortaio(.17)); _in((-.36, -.05, 0), .3, lambda: libro(.24, .32, .06)); _in((.02, .1, 0), 0, lambda: albarello(.21, 0)); _in((.20, .14, 0), 0, lambda: albarello(.17, 2)); _in((.78, .08, 0), 0, lambda: candela(.15)); _in((.50, -.12, 0), 0, lambda: [cassa('ottone', (.0+.045*k, 0, 0), (.034-.005*k, .034-.005*k, .03-.005*k), sm=.004) for k in range(4)])
        tubo('ferro', [(.44, .16, 0), (.44, .16, .62), (.44, .02, .66)], .008); _in((.44, .02, .66), .2, bilancia)
    with sin(3.45): scaffale(1.5, 2.0, .30, (1.05, 1.40, 1.72), NOCE[2], 'noce', sotto=False); [riempi(1.4, z, .19, lambda i: f(), -.15, .95, .1) for z, f in ((1.05, pan_zucchero), (1.40, scatola), (1.72, lambda: brocca(.20, (1.05, 1.03, .98))))]
    with sin(3.45, d=.30): cassapanca(1.3, .45, .50)
    with des(3.55): tubo('legno', [(-.7, -.22, 1.78), (.7, -.22, 1.78)], .013); [_in((-.62+.095*k, -.22, 1.775), 0, lambda: candela_appesa(.30)) for k in range(14)]; [asse('ferro', (x, 0, 1.78), (x, -.23, 1.78), .012, .012) for x in (-.68, .68)]
    with des(3.55, d=.26): cassapanca(1.2, .42, .50, NOCE[1])
    [mazzo((x, 2.45+.12*math.sin(9*x), 2.62-.45*abs(x)**2*.5), .36, c) for x, c in ((-1.0, (.9, 1, .7)), (-.66, (1.3, 1.1, 1.0)), (-.3, (.8, .95, .7)), (.35, (1.2, 1.2, .8)), (.7, (.9, 1, .7)), (1.0, (1.4, 1, 1.4)))]; tubo('legno', [(-1.35, 2.45, 2.60), (1.35, 2.45, 2.60)], .016)
    with des(1.75, d=.22): sgabello()
    with sin(1.6, d=.26): panca(1.1)
def scatola(): c = R.choice([(1, .9, .75), (.75, .28, .20), (.40, .50, .36), (.9, .75, .4)]); tornio('legno', (0, 0, 0), [(0, 0), (.068, 0), (.068, .075), (.073, .077), (.073, .10), (0, .102)], c, 24, ond=.01)
def candela_appesa(L): tubo('vimini', [(0, 0, 0), (0, 0, -.05)], .0015, n=4); tornio('cera', (0, 0, -.05-L), [(0, 0), (.013, .001), (.012, L*.5), (.009, L-.01), (0, L)], n=10, ond=.02)
def sedia_x(col=NOCE[1]):
    """sedia pieghevole a X ("dantesca") con seduta e schienale di cuoio"""
    for y in (-.21, .21):
        for s in (-1, 1): tubo('noce', [(s*.28, y, 0), (s*.20, y, .10), (0, y, .27), (-s*.22, y, .46), (-s*.28, y, .70), (-s*.27, y, .74)], [.022, .020, .026, .021, .021, .024], col, 10)
        tubo('noce', [(-.02, y, .27), (.02, y, .27)], .035, col, 12)
    for s in (-1, 1): asse('noce', (s*.28, -.27, .755), (s*.28, .27, .755), .06, .032, col, sm=.012); asse('noce', (s*.28, -.25, .02), (s*.28, .25, .02), .045, .04, col); tubo('noce', [(s*.27, .22, .74), (s*.27, .27, 1.05)], .018, col, 10)
    foglio('cuoio', lambda u, v: Vector((-.23+.46*u, -.22+.44*v, .47-.05*math.sin(pi*u))), 12, 8, (.75, .38, .28), sp=.008); foglio('cuoio', lambda u, v: Vector((-.27+.54*u, .245+.035*math.sin(pi*u)+.03*v, .82+.22*v)), 12, 6, (.75, .38, .28), sp=.008); urto(-.3, .3, -.27, .27, .75)
def bacile(r=.17): tornio('ottone', (0, 0, 0), [(0, .004), (r*.45, 0), (r*.62, .03), (r*.70, .055), (r*.98, .066), (r, .070), (r*.70, .062), (r*.58, .032), (0, .010)], n=36)
def liuto():
    foglio('noce', lambda u, v: (lambda r: Vector((r*math.cos(pi*u), -.15*math.sin(pi*u)*(r/.16), -.46*v)))(.16*math.sin(pi*min(1, v*.80+.16))**.8+.004), 16, 16, (1.4, 1.2, 1)); foglio('legno', lambda u, v: Vector(((2*u-1)*(.16*math.sin(pi*min(1, v*.80+.16))**.8+.004), .002, -.46*v)), 10, 16, (2.0, 1.8, 1.45)); asse('noce', (0, .006, 0), (0, .006, .32), .05, .02, (.6, .5, .45)); asse('noce', (0, .006, .32), (0, -.13, .36), .045, .02, (.6, .5, .45)); [asse('tela', (-.018+.006*k, .017, .32), (-.03+.010*k, .010, -.40), .0014, .0014, sm=0) for k in range(7)]; tornio('noce', (0, 0, 0), [(0, .0045), (.034, .0045)], (.2, .16, .14), 20, M=tr((0, 0, -.17), 0, -pi/2))
def barbiere():
    guscio('cotto', (1.02, .99, .94), porta=1.15); ante(-1)
    with qui((-.45, 2.75, 0), -.35): sedia_x()
    with sin(2.8, d=.32): tavolo(1.5, .5, .78, 'noce', NOCE[1])
    with qui((SX+.34, 2.8, .78), pi/2): _in((-.45, 0, 0), 0, bacile); _in((-.05, .05, 0), .5, forbici_piano); [_in((.10+.07*k, -.08, .008), 1.5+.1*k, rasoio) for k in range(3)]; _in((.42, .05, 0), 0, lambda: brocca(.25, (1.05, 1.0, .9))); _in((.62, .08, 0), 0, lambda: candela(.14)); _in((.05, .16, 0), 0, lambda: bottiglia(.18)); _in((.24, .17, 0), 0, lambda: bottiglia(.14, (.9, 1, .7)))
    with sin(2.8, 1.45): foglio('vetro', lambda u, v: Vector((.13*v*math.cos(6.283*u), -.045-.025*(1-v*v), .13*v*math.sin(6.283*u))), 30, 5, (1.6, 1.7, 1.7)); tornio('noce', (0, 0, 0), [(.12, .02), (.14, .055), (.17, .055), (.185, .03), (.185, 0)], NOCE[1], 32, M=tr(rx=pi/2))
    with dietro(-.45): scaffale(1.8, 1.95, .28, (.95, 1.30, 1.62), NOCE[0], 'noce', sotto=False); riempi(1.7, .95, .23, lambda i: _in((0, 0, 0), 0, lambda: scodella((1.05, 1, .92), .085)) if i % 2 else albarello(.18, 3), -.14); riempi(1.7, 1.30, .19, lambda i: R.choice([lambda: bottiglia(.17), lambda: bottiglia(.15, (1, .9, .6)), lambda: albarello(.17, 1)])(), -.14); riempi(1.7, 1.62, .24, lambda i: scatola() if i % 3 else brocca(.2, (1.05, 1, .9)), -.14)
    with dietro(-.35, d=.28): cassapanca(1.5, .46, .5, NOCE[2])
    with des(2.9): tubo('legno', [(-.8, -.16, 1.72), (.8, -.16, 1.72)], .016); [asse('ferro', (x, 0, 1.72), (x, -.17, 1.72), .014, .014) for x in (-.75, .75)]; [_in((x, -.11, 1.745), 0, lambda: drappo(.34, .72, (1.05, 1.02, .95), 3, 'tela', .02)) for x in (-.5, -.08, .34)]
    with des(2.9, d=.24): panca(1.5)
    with des(4.0, 1.85): _in((0, -.03, 0), 0, lambda: _in((0, 0, 0), pi, liuto))
    with qui((.55, 4.0, 0)): tornio('ferro', (0, 0, .28), [(0, 0), (.13, 0), (.19, .06), (.21, .10), (.19, .10), (.12, .02), (0, .02)], n=26); [asse('ferro', (.10*math.cos(t), .10*math.sin(t), .29), (.2*math.cos(t), .2*math.sin(t), 0), .018, .018) for t in (0, 2.09, 4.19)]; braci((0, 0, .33), .12, 26); fuoco((0, 0, .40), .09, 'camino', 22); urto(-.2, .2, -.2, .2, .5)
    with sin(1.45): [_in((x, -.035, 1.75), 0, lambda: _in((0, 0, 0), 0, lambda: _app(bacile))) for x in (-.24, .24)]
def _app(f):
    with qui((0, 0, 0), 0, pi/2): f()
def rasoio(): asse('corno', (0, 0, 0), (0, .13, 0), .018, .010, (.9, .8, .6), sm=.004); asse('ferro', (.002, .13, .002), (.075, .22, .002), .022, .003, (1.6, 1.6, 1.65))
def ferraro():
    guscio('terra', (.72, .66, .60), porta=None, tinta_piano=(.7, .68, .66)); ante(1)
    with qui((-.72, 4.22, 0)):          # fucina in muratura con cappa
        cassa('mattone', (0, 0, 0), (1.45, 1.15, .74), (.8, .75, .72), sm=.01); cassa('pietra', (0, 0, .74), (1.55, 1.24, .09), (.7, .68, .66), sm=.015); urto(-.78, .78, -.62, .62, .85); tornio('ferro', (.05, -.05, .83), [(.30, 0), (.28, .05), (.20, .05), (.12, .015), (0, .01)], (.5, .48, .46), 24, ond=.05); braci((.05, -.05, .84), .24, 60); fuoco((.05, -.05, .93), .22, 'forgia')
        foglio('muro', lambda u, v: Vector(((u*2-1)*(.74*(1-v)+.34*v), -.60*(1-v)-.0*v+.10*v, 1.75+(H-1.75)*v)), 12, 10, (.55, .48, .42)); [foglio('muro', lambda u, v: Vector((s*(.74*(1-v)+.34*v), (-.60+1.25*u)*(1-v)+(.10+.55*u)*v, 1.75+(H-1.75)*v)), 10, 10, (.55, .48, .42)) for s in (-1, 1)]; cassa('legno', (0, -.60, 1.66), (1.58, .11, .11), (.45, .4, .36)); [cassa('legno', (s*.74, 0, 1.66), (.10, 1.2, .11), (.45, .4, .36)) for s in (-1, 1)]
        foglio('mattone', lambda u, v: Vector((-.72+1.44*u, .60, .83+.85*v)), 10, 8, (.3, .27, .26))
    with qui((.88, 4.28, .62), pi): mantice(1.15)
    with qui((.88, 4.28, 0)): [cassa('legno', (x, 0, 0), (.09, .62, .62)) for x in (-.3, .42)]; urto(-.6, .65, -.35, .35, 1.1)
    with qui((.38, 2.75, 0), .5): incudine()
    with qui((.58, 2.66, .73), .5): _in((0, 0, .02), 0, lambda: _in((0, 0, 0), .4, martello_piano))
    with qui((-1.35, 2.85, 0)): secchio(.50, .29, True, False, 20); urto(-.3, .3, -.3, .3, .5)
    with sin(2.15): attrezzi(2.0, 1.75, [tenaglia, martello, tenaglia, lambda: martello(.40, .07), tenaglia, forbici, tenaglia, martello]); [_in((-.9+.2*k, -.02, 1.35), 0, ferro_cavallo) for k in range(10)]; tubo('ferro', [(-1, -.03, 1.355), (1, -.03, 1.355)], .006)
    with des(2.35, d=.34): tavolo(1.5, .56, .82)
    with qui((DX-.35, 2.35, .82), pi/2): _in((-.35, .02, 0), 0, lambda: [cassa('ferro', (0, 0, 0), (.10, .13, .12), sm=.01), cassa('ferro', (.0, 0, .12), (.05, .13, .06), (1.3, 1.3, 1.3))]); [_in((.05+.09*k, .10*math.sin(k*3), .004), k*1.3, lambda: _pi(ferro_cavallo)) for k in range(5)]; _in((.55, .05, 0), 0, lambda: [cassa('legno', (0, 0, 0), (.22, .16, .05)), *[tubo('ferro', [(R.uniform(-.09, .09), R.uniform(-.06, .06), .055), (R.uniform(-.09, .09), R.uniform(-.06, .06), .065)], .003, n=4) for _ in range(26)]][:0])
    with des(3.35): [asse('ferro', (-.3+.07*k, -.26, 0), (-.32+.075*k, -.03, 1.5+.1*math.sin(k*4)), .022, .012, (1.1, 1, .95)) for k in range(8)]
    with qui((SX+.32, 1.55, 0)): sacco(.60, .23, (.32, .30, .29), ('ferro', (.35, .34, .34)))
    with des(1.35, 1.9): ruota_appesa()
def _pi(f):
    with qui((0, 0, 0), 0, pi/2): f()
def ruota_appesa(r=.42):
    foglio('legno', lambda u, v: Vector((r*math.cos(6.283*u), -.04-.05*v, r*math.sin(6.283*u))), 40, 1, sp=.05); tubo('ferro', [((r+.005)*math.cos(t), -.065, (r+.005)*math.sin(t)) for t in np.linspace(0, 6.283, 41)[:-1]], .010, n=6, chiuso=True); [asse('legno', (0, -.065, 0), (r*math.cos(t), -.065, r*math.sin(t)), .035, .03) for t in np.linspace(0, 6.283, 11)[:-1]]; tornio('legno', (0, 0, 0), [(0, .16), (.05, .16), (.065, .08), (.05, 0)], n=18, M=tr(rx=pi/2))
def fornaio():
    guscio('cotto', (1, .95, .86), porta=1.35, vano=(-1.53, .43)); ante(-1)
    with qui((-.55, D, 0)):          # bocca del forno: la camera sta oltre il muro, come nelle case dei fornai
        w, h = 2.0, 2.05; r, z0 = .34, 1.0; F = -.64       # F: filo della fronte; la camera sta fra la fronte e il muro di fondo
        cassa('pietra', (0, -.42, 0), (w, .84, .90), (.9, .86, .80), sm=.014); cassa('pietra', (0, -.49, .90), (w+.08, .98, .10), (1, .96, .9), sm=.016); urto(-w/2, w/2, -.96, 0, 1.0)
        n = 14; arco = lambda x: max(z0+.16+math.sqrt(max(0, r*r-min(r, abs(x))**2)), z0)*(abs(x) < r)+z0*(abs(x) >= r)
        for y, c in ((F, (.95, .9, .85)), (F+.014, (.3, .26, .24)), (F+.05, (.3, .26, .24))):       # fronte e due schermi dietro: il fuoco non deve rischiarare il dorso
            foglio('mattone', lambda u, v: Vector((-w/2+(w/2-r)*u, y, z0+(h-z0)*v)), 8, 8, c); foglio('mattone', lambda u, v: Vector((r+(w/2-r)*u, y, z0+(h-z0)*v)), 8, 8, c)
            foglio('mattone', lambda u, v: Vector((-r*math.cos(pi*u), y, (z0+.16+r*math.sin(pi*u))*(1-v)+h*v)), 24, 8, c)
        for i in range(n):
            a0, a1 = pi*i/n, pi*(i+1)/n; foglio('mattone', lambda u, v: Vector(((r+.24*v)*math.cos(a0+(a1-a0)*(.04+.92*u)), F-.012, z0+.16+(r+.24*v)*math.sin(a0+(a1-a0)*(.04+.92*u)))), 2, 2, (R.uniform(.75, 1.2),)*3, sp=.01)
        foglio('mattone', lambda u, v: Vector((r*math.cos(pi*u)*(1+.5*min(1, 4*v)), F+.64*v, z0+(.16 if 0 < u < 1 else 0)+r*math.sin(pi*u)*(1+.1*v))), 18, 8, (.55, .48, .44)); foglio('mattone', lambda u, v: Vector((-.55+1.1*u, F-.01+.66*v, z0+.004)), 8, 8, (.6, .52, .48)); foglio('mattone', lambda u, v: Vector((-.6+1.2*u, 0, z0+.65*v)), 8, 6, (.5, .44, .40))
        braci((.10, -.20, z0+.01), .17, 40); fuoco((.10, -.20, z0+.10), .15, 'forno', 16)
        foglio('muro', lambda u, v: Vector((-w/2+w*u, F-.005+.10*v, h+(H-h)*v)), 20, 8, (.85, .78, .68)); cassa('legno', (0, F-.05, h-.03), (w+.06, .16, .10), (.55, .48, .42)); [foglio('muro', lambda u, v: Vector((s*w/2, .03+(F+.02)*(u if s < 0 else 1-u)*(1 if v < .5 else 1), z0+(H-z0)*v)), 5, 14, (.85, .78, .68)) for s in (-1, 1)]
    with sin(2.55, d=.36): madia()
    with qui((.35, 2.95, 0)): tavolo(1.35, .72, .80, cav=False)
    with qui((.35, 2.95, .80)): [_in((-.5+.25*(k % 5), -.18+.24*(k//5)+R.uniform(-.02, .02), .002), 0, lambda: pane(R.uniform(.105, .125))) for k in range(10)]; [_in((-.38+.26*k, -.02, .13), 0, lambda: pane(.115)) for k in range(3)]; foglio('tela', lambda u, v: Vector((-.66+1.3*u, -.345+.69*v, .004+.003*math.sin(u*20)*math.sin(v*9))), 16, 10, (1.1, 1.08, 1.02))
    with des(2.2): scaffale(1.7, 1.95, .34, (.45, .85, 1.25, 1.6)); [riempi(1.65, z, .27, lambda i: pane(R.uniform(.11, .13)), -.18, .85) for z in (.45, .85, 1.25)]; riempi(1.65, 1.6, .4, lambda i: cesta(.14, .12), -.17)
    with qui((SX+.12, 3.85, 0)): [_in((.10*k, .06*k, 0), 0, lambda L=L: pala(L)) for k, L in enumerate((2.3, 2.15))]
    [_in(p, 0, lambda: sacco(.72, .24)) for p in ((SX+.33, 1.45, 0),)]; _in((1.5, 3.55, 0), 0, lambda: sacco(.62, .24, None, ('tela', (1.35, 1.32, 1.28))))
    [_in((1.3, 4.45, .27*k), .05*k, lambda: fascina(.8, .135)) for k in range(0)]
    [_in((-1.42+.0*k, 1.75+.02*k, .0), 0, lambda: None) for k in range(0)]
    with qui((.60, 4.50, 0)): _in((.12, .10, 0), 0, lambda: fascina(.62, .12)); _in((.12, .10, .24), .1, lambda: fascina(.62, .12)); urto(-.2, .45, -.05, .3, .5)
    lume((.35, 2.4, 2.15), H-.2)
def madia(w=1.45, d=.56, h=.84):
    c = R.choice(ROVERE)
    for s in (-1, 1): foglio('legno', lambda u, v: Vector(((u-.5)*w, s*(d*.32+d*.18*v), .44+.40*v)), 8, 4, c, sp=.03); foglio('legno', lambda u, v: Vector((s*(w*.46+w*.04*v), (u-.5)*2*(d*.32+d*.18*v), .44+.40*v)), 4, 4, c, sp=.03)
    cassa('legno', (0, 0, .43), (w*.93, d*.64, .03), c); [asse('legno', (x, s*.10, .425), (x*1.05, s*.25, 0), .06, .06, c) for x in (-w*.4, w*.4) for s in (-1, 1)]; pasta('tela', (-.12, 0, .62), (.42, .20, .15), (1.25, 1.2, 1.08), n=3); foglio('tela', lambda u, v: Vector(((u-.5)*w*.94, (v-.5)*d*.78, .60+.02*math.sin(u*11)*math.sin(v*7))), 14, 8, (1.35, 1.32, 1.28)); urto(-w/2, w/2, -d/2, d/2, h)
def pala(L): tubo('legno', [(0, 0, 0), (-.03, 0, L-.45)], .016, (1.1, 1, .85)); foglio('legno', lambda u, v: Vector((-.03+(u-.5)*.30*min(1, .35+v*4)*(1 if v < .85 else 1-.35*(v-.85)/.15), .004, L-.45+.45*v)), 8, 10, (1.1, 1, .85), sp=.014)
def taverna():
    guscio('ardesia', (.92, .84, .72), 'travi'); ante(-1)
    with sin(3.35, d=.52):
        cassa('legno', (0, -.32, 0), (2.4, .12, .20), (.6, .5, .42)); cassa('legno', (0, .26, 0), (2.4, .12, .20), (.6, .5, .42))
        for k in range(3): _in((-.80+.80*k, 0, .20), 0, lambda: botte(.96, .37, True, cerchi='legno', spina=True))
        [_in((-.4+.8*k, 0, .82), 0, lambda: botte(.80, .29, True, cerchi='ferro')) for k in range(2)]
    with qui((.90, 1.95, 0), pi/2): tavolo(1.45, .66, .74, cav=True)
    with qui((.90, 1.95, .74)): _in((-.1, -.4, 0), 0, lambda: brocca(.25, (.62, .74, .32))); _in((.12, -.22, 0), 0, boccale); _in((-.14, .05, 0), 0, boccale); _in((.08, .22, 0), 0, lambda: piatto(.13, 0)); _in((.08, .22, .012), 0, lambda: pane(.085)); _in((-.12, .48, 0), 0, lambda: candela(.12)); _in((.14, .50, 0), 0, lambda: scodella()); _in((.02, -.02, 0), .4, lambda: _in((0, 0, .01), 0, lambda: _pi(coltello)))
    with qui((.38, 1.95, 0), pi/2): panca(1.3)
    with qui((1.45, 1.95, 0), pi/2): panca(1.3)
    with dietro(.85): camino(1.35, 1.45, H)
    with qui((.85, D-.42, .62)): paiolo(.17, .22, 1.7)
    with des(3.35): scaffale(1.0, 1.95, .26, (1.0, 1.32, 1.62), sotto=False); [riempi(.95, z, .17, f, -.13, .95, .5) for z, f in ((1.0, lambda i: boccale()), (1.32, lambda i: scodella(R.choice([(1, .8, .4), (.6, .74, .32)]))), (1.62, lambda i: brocca(.21, R.choice([(1, .78, .36), (.6, .3, .16)]))))]
    with des(3.35, d=.28): tavolo(.95, .46, .80)
    with qui((DX-.29, 3.35, .80), 0): _in((0, -.25, 0), 0, lambda: forma(.15, .10)); _in((0, -.25, .10), 0, lambda: forma(.14, .09)); _in((0, .18, 0), .4, lambda: [asse('legno', (-.12, 0, .012), (.14, 0, .012), .18, .022), None][1]); _in((.0, .18, .03), 0, lambda: pane(.10))
    tubo('legno', [(-.35, 2.9, H-.32), (DX-.1, 2.9, H-.32)], .022); [prosciutto((x, 2.9, H-.32)) for x in (.05, .42, 1.25)]; salami((.84, 2.9, H-.32), 5); treccia((-.2, 2.9, H-.32)); treccia((1.55, 2.9, H-.32), 'carta', (.75, .30, .14), 8, .036)
    with qui((-.30, 4.45, 0)): sgabello()
    lume((.9, 1.35, 2.0), H-.2)
def pignattaro():
    guscio('terra', (1.03, 1, .95), porta=1.2); ante(-1)
    def st(i): k = R.random(); (_in((0, 0, 0), 0, lambda: [_in((0, 0, .016*j), 0, lambda: piatto(R.uniform(.105, .12), i % 4)) for j in range(R.randint(2, 6))]) if k < .5 else brocca(R.uniform(.19, .26), R.choice([(1, .80, .38), (.58, .72, .30), (.62, .32, .16), (1, .74, .3)])) if k < .85 else pentola(.10, .14))
    with sin(2.75): scaffale(2.5, 2.2, .34, (.40, .80, 1.18, 1.55, 1.88)); [riempi(2.4, z, .27, st, -.18, .95, 2) for z in (.40, .80, 1.18)]; [riempi(2.4, z, .27, lambda i: _ritto(i), -.10, .95) for z in (1.55, 1.88)]
    with dietro(-.60): scaffale(2.1, 2.2, .34, (.40, .80, 1.18, 1.55, 1.88)); [riempi(2.0, z, .25, st, -.18, .95, 2) for z in (.40, .80, 1.18)]; riempi(2.1, 1.55, .17, lambda i: albarello(.20, i//4 % 4), -.17); riempi(2.1, 1.88, .30, lambda i: brocca(.24, (1, .8, .4)), -.17)
    with des(2.55, d=.36): tavolo(1.5, .60, .76)
    with qui((DX-.37, 2.55, .76), pi/2): _in((-.25, 0, 0), 0, lambda: [tornio('legno', (0, 0, 0), [(0, 0), (.06, 0), (.05, .02), (.02, .03), (.02, .07), (.13, .08), (.13, .095), (0, .095)], n=26), _in((0, 0, .095), 0, lambda: piatto(.125, 0))]); [_in((.12+.11*k, .15, 0), 0, lambda c=c: _colore(c)) for k, c in enumerate(((.10, .15, .42), (.16, .34, .14), (.62, .38, .10), (.20, .10, .12)))]; _in((.55, -.10, 0), 0, lambda: [brocca(.13, (.8, .5, .35), manico=False), *[tubo('legno', [(.0, 0, .05), (.03*math.cos(t), .03*math.sin(t), .24)], .003, n=5) for t in (0, 2, 4)]]); _in((.15, -.14, 0), 0, lambda: [_in((0, 0, .02*j), .06*j, lambda: laggione()) for j in range(5)]); _in((.32, -.14, 0), 0, lambda: [_in((0, 0, .02*j), -.05*j, lambda: laggione()) for j in range(3)]); _in((-.55, .1, 0), 0, lambda: brocca(.28, (1.05, 1, .92)))
    with qui((.72, 2.55, 0)): sgabello(.44)
    for x, y in ((1.42, 3.65), (1.40, 1.45)):
        with qui((x, y, 0)): cesta(.31, .30); [_in((.13*math.cos(t), .13*math.sin(t), .22), t, lambda: brocca(.22, R.choice([(1, .8, .4), (.6, .72, .3)]))) for t in (0, 2.1, 4.2)]; urto(-.32, .32, -.32, .32, .42)
    [_in((.35+.0*k, 4.42, 0), 0, lambda: pentola(.17, .24)) for k in range(1)]; lume((.55, 2.5, 2.05), H-.2)
def _ritto(i):
    with qui((0, .02, .125), 0, pi/2*.86): piatto(.12, (i*7) % 4)
def _colore(c): tornio('ceramica', (0, 0, 0), [(0, 0), (.028, 0), (.042, .03), (.038, .03), (.026, .012)], (1.05, 1, .95), 18); tornio('ceramica', (0, 0, .019), [(.034, 0), (0, .001)], c, 16)
def laggione(): cassa('ceramica', (0, 0, 0), (.13, .13, .017), (.75, .45, .30), sm=.002); foglio('laggioni', lambda u, v: Vector(((u-.5)*.126, (v-.5)*.126, .0176)), 1, 1, uv=lambda a, b: (.25*a, .25*b))
def casa():
    guscio('cotto', (1, .94, .85), porta=None); ante(-1)
    with sin(3.75): camino(1.35, 1.45, H)
    with qui((SX+.42, 3.75, .60)): paiolo(.17, .22, 1.75)
    with qui((SX+.62, 3.42, .13)): pentola(.12, .15)
    with qui((.28, 3.35, 0), .05): tavolo(1.35, .74, .75)
    with qui((.28, 3.35, .75), .05): _in((-.32, .08, 0), 0, lambda: piatto(.12, 1)); _in((.05, -.16, 0), 0, scodella); _in((.10, .16, 0), 0, lambda: brocca(.24, (1, .8, .38))); _in((.42, 0, 0), 0, lambda: pane(.125)); _in((-.05, .02, 0), 0, lambda: candela(.11)); _in((.32, -.2, .006), .3, lambda: _pi(coltello)); _in((-.45, -.18, 0), 0, lambda: treccia_piano())
    with qui((.28, 2.76, 0), .05): panca(1.2)
    with qui((.95, 4.05, 0)): sgabello()
    with des(1.75, d=.29): cassapanca(1.35, .48, .52)
    with des(1.75, d=.02): _in((0, -.02, 1.75), 0, crocetta)
    with dietro(.35): scaffale(1.5, 1.85, .28, (.95, 1.28, 1.58), sotto=False); riempi(1.45, .95, .26, lambda i: _ritto(i) if i % 2 else brocca(.2, (.6, .72, .3)), -.12); riempi(1.45, 1.28, .17, lambda i: scodella(R.choice([(1, .8, .4), (.7, .35, .2)])), -.14); riempi(1.45, 1.58, .28, lambda i: pentola(.10, .13), -.14, .8)
    with dietro(.35, d=.27): madia(1.3, .46)
    with qui((1.48, 3.35, 0)): scala_mediano(.56, 1.45, H-.03)
    with qui((SX+.36, 2.55, 0)): botte(.52, .20)
    with qui((SX+.34, 2.0, 0)): secchio(.28, .16, True)
    with qui((SX+.36, 1.42, 0)): _in((0, 0, 0), 1.4, lambda: fascina(.62, .13)); _in((0, 0, .25), 1.5, lambda: fascina(.6, .11)); urto(-.2, .2, -.32, .32, .5)
    [treccia((SX+.14, 2.35+.18*k, 2.1), 'carta', c, 9, r) for k, (c, r) in enumerate((((1.1, 1.05, 1), .024), ((.75, .30, .14), .036)))]; mazzo((SX+.16, 2.85, 2.15), .3)
def treccia_piano(): [pasta('carta', (.04*k, .02*math.sin(k*2), .025), (.028, .028, .026), (.75, .30, .14), n=2, rum=.03) for k in range(4)]
def crocetta(): asse('noce', (0, 0, -.18), (0, 0, .16), .03, .016, (.7, .6, .5)); asse('noce', (-.10, 0, .06), (.10, 0, .06), .03, .016, (.7, .6, .5), su=(0, 1, 0))
def balla(w=.95, d=.58, h=.52):
    f_ = R.uniform(0, 6); foglio('tela', lambda u, v: (lambda a, b: Vector((w/2*math.copysign(abs(math.cos(a))**.32, math.cos(a))*math.sin(b)**.28*(1+.02*math.sin(7*a+f_)), d/2*math.copysign(abs(math.sin(a))**.32, math.sin(a))*math.sin(b)**.28*(1+.02*math.sin(9*b+f_)), h/2-h/2*math.copysign(abs(math.cos(b))**.32, math.cos(b)))))(6.283*u, pi*(.001+.998*v)), 40, 24, (.95, .86, .70))
    for x in (-w*.25, w*.25): tubo('vimini', [(x, (d/2+.012)*math.copysign(abs(math.cos(t))**.36, math.cos(t)), h/2+(h/2+.010)*math.copysign(abs(math.sin(t))**.36, math.sin(t))) for t in np.linspace(0, 6.283, 33)[:-1]], .011, (.75, .62, .45), 6, chiuso=True)
    tubo('vimini', [((w/2+.010)*math.copysign(abs(math.cos(t))**.36, math.cos(t)), 0, h/2+(h/2+.012)*math.copysign(abs(math.sin(t))**.36, math.sin(t))) for t in np.linspace(0, 6.283, 37)[:-1]], .011, (.75, .62, .45), 6, chiuso=True); urto(-w/2, w/2, -d/2, d/2, h)
def fondaco():
    guscio('ardesia', (.98, .93, .85), 'volta'); ante(1)
    for p, r in (((-1.30, 4.45, 0), 0), ((-1.32, 4.45, .53), .04), ((-.28, 4.5, 0), -.03), ((-.80, 4.48, 1.06), .02), ((-1.42, 3.62, 0), pi/2+.05)):
        with qui(p, r): balla()
    with qui((-.28, 4.5, .53), .05): balla(.9, .55, .46)
    [_in((x, y, 0), 0, lambda: botte(.88, .32, cerchi='legno')) for x, y in ((1.42, 4.42), (.72, 4.46), (1.45, 3.70))]; _in((1.08, 4.42, .88), 0, lambda: botte(.44, .18, cerchi='legno'))
    [_in(p, 0, f) for p, f in (((-1.45, 2.62, 0), lambda: sacco(.66, .25, None, ('carta', (.20, .13, .09)))), ((-1.42, 2.05, 0), lambda: sacco(.62, .25, None, ('carta', (1, .72, .30)))), ((-.98, 2.98, 0), lambda: sacco(.72, .24)))]
    with des(2.25, d=.38): banco(1.45, .62, .92, NOCE[1])
    with qui((DX-.40, 2.25, .92), pi/2): _registro(); _in((.48, .12, 0), 0, lambda: candela(.14)); _in((.38, -.12, 0), 0, lambda: tornio('ceramica', (0, 0, 0), [(0, 0), (.04, 0), (.042, .04), (.028, .045), (.026, .03)], (.3, .4, .7), 18)); tubo('carta', [(.38, -.12, .03), (.45, -.10, .20)], [.002, .006], (1.4, 1.4, 1.4), 5); _in((-.50, .05, 0), 0, lambda: cassa('noce', (0, 0, 0), (.30, .22, .17), (.7, .6, .55), sm=.01)); [asse('ferro', (-.50+s*.09, -.062, .0), (-.50+s*.09, -.062, .17), .028, .004) for s in (-1, 1)]
    with qui((DX-.95, 2.25, 0)): sgabello(.52)
    with qui((-.25, 2.95, H-.12)):     # stadera appesa alla volta
        tubo('ferro', [(0, 0, 0), (0, 0, -1.0)], .008); tubo('ferro', [(-.16, 0, -1.05), (0, 0, -1.0), (.75, 0, -.96)], [.014, .012, .007], n=8); catena((-.16, 0, -1.05), (-.16, 0, -1.45)); tubo('ferro', [(-.16, 0, -1.45), (-.20, 0, -1.50), (-.16, 0, -1.55), (-.12, 0, -1.50)], .007); tubo('ferro', [(.42, 0, -.98), (.42, 0, -1.08)], .003); pasta('ferro', (.42, 0, -1.13), (.045, .045, .05), sch=1)
    corda((-1.45, 1.35, 0), .18, 6); corda((-1.43, 1.38, .12), .16, 4); [_in((1.62, 1.05, 1.55), 0, lambda: tubo('vimini', [(0, .16*math.cos(t), .22*math.sin(t)) for t in np.linspace(0, 6.283*4, 60)], .010, (.85, .72, .5), 6))]
    with sin(2.3): scaffale(1.4, 1.9, .30, (1.15, 1.55), sotto=False); riempi(1.3, 1.15, .24, lambda i: _in((0, 0, 0), 0, lambda: [_in((0, 0, .05*j), R.uniform(-.1, .1), lambda: libro(.19, .26, .045, R.choice([(.9, .75, .55), (.5, .3, .2), (1.3, 1.2, 1)]))) for j in range(R.randint(1, 4))]), -.15); riempi(1.3, 1.55, .15, lambda i: tubo('carta', [(0, -.12, .03), (0, .12, .03)], .026, n=10), -.15)
def _registro():
    for s in (-1, 1): foglio('scritti', lambda u, v: Vector((s*.205*u, -.16+.32*v, .010+.030*math.sin(pi*min(1, u*1.05))**.7)), 10, 4, (1.15, 1.12, 1.05), uv=lambda a, b: (.703+s*.283*a, .055+.885*b))
    cassa('cuoio', (0, 0, 0), (.43, .335, .010), (.6, .4, .3))
STANZE = [berrettaio, lanaiolo, calzolaio, bottaio, speziale, barbiere, ferraro, fornaio, taverna, pignattaro, casa, fondaco]
