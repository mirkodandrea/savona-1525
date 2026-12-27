# L'apertura del gioco, recitata in Blender: appoggiato al muro scrive, infila la penna nella cintola, chiude il diario con una mano sola e se lo rigira soppesandolo, finche' la borchia prende il sole; la gazza ci si posa sopra e glielo strappa: sussulta, si guarda la mano vuota, alza la testa, la vede volare via e si stacca dal muro spingendo col piede, che diventa il primo passo della corsa.
# blender -b -P apertura.py -- LAV/scena web/data/apertura.bin [prove.png t1,t2,… vista]     (posa.json e corpo.json li estrae .lavoro/bug28/r_esporta.mjs e r_corpo.mjs dal gioco)
# Le chiavi stanno su oggetti vuoti (diario, mani, busto, testa…): si salvano anche in LAV/scena/apertura.blend, per ritoccarle a mano. Coordinate del personaggio: x a sinistra, y su, z avanti.
import os,sys; T0=-.9; T1=14.0; exec(open(os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1]))+'/attore.py').read())
# ---------------------------------------------------------------- le chiavi
TO=11.05; GR=11.30; COR=GR+1.95      # la gazza tocca il diario; lo strappa; comincia la corsa
# il diario: posizione, beccheggio, imbardata, rollio, apertura. Lo regge sempre la sinistra, da sotto: il pollice alza la copertina e il polso la fa cadere chiusa; poi lo soppesa, inclinandolo di qua e di la'. SOLE: l'inclinazione a cui la borchia manda il sole negli occhi; ci passa girandolo e poi ci resta (richiamo.js accende il lampo misurando quest'angolo)
SOLE=(-.52,.08,.14)
canale('diario',[(T0,(.045,1.135,.265,-.70,.05,0,1)),(3.4,(.045,1.140,.262,-.70,.05,0,1)),(4.10,(.045,1.137,.265,-.68,.05,.02,1)),(4.68,(.044,1.130,.268,-.64,.06,.04,1)),(4.82,(.043,1.129,.272,-.61,.07,.05,.80)),(4.96,(.042,1.126,.276,-.57,.08,.07,.42)),(5.09,(.041,1.121,.28,-.54,.09,.08,.12)),(5.19,(.04,1.113,.28,-.52,.10,.07,0)),(5.38,(.04,1.118,.28,-.49,.10,.06,0)),(5.80,(.036,1.082,.284,-.36,.09,.02,0)),(6.22,(.043,1.126,.277,-.52,.11,.13,0)),(6.46,(.042,1.120,.279,-.49,.11,.12,0)),(6.80,(.042,1.121,.279,-.49,.11,.13,0)),(7.22,(.038,1.118,.281,-.56,.03,-.10,0)),(7.58,(.04,1.12,.28,*SOLE,0)),(TO,(.04,1.12,.28,*SOLE,0)),(TO+.07,(.045,1.092,.28,-.44,.08,.10,0)),(TO+.17,(.075,1.125,.28,-.40,.06,.02,0)),(GR,(.135,1.195,.275,-.25,.0,-.16,0)),(T1,(.135,1.195,.275,-.25,.0,-.16,0))])
# busto (piega, giro), collo+testa (piega, giro, inclina): gli occhi sul diario
G=lambda L:[(GR+a,b) for a,b in L]
canale('busto',[(T0,(.06,.03,0)),(3.4,(.07,.02,0)),(4.5,(.03,.05,.02)),(5.4,(.05,.02,0)),(5.8,(.065,.02,.01)),(6.4,(.045,.03,0)),(TO+.02,(.05,.02,0))]+G([(-0.1,(0.03,-0.02,-0.01)),(0.03,(0.06,-0.16,0.03)),(0.16,(-0.11,0.02,-0.05)),(0.34,(-0.13,0.09,-0.04)),(0.56,(0.04,0.2,0.01)),(0.8,(-0.04,0.32,0.02)),(1,(0.1,0.3,0)),(1.14,(0.22,0.2,-0.02)),(1.3,(0.24,-0.08,0)),(1.66,(0.18,0.14,0)),(1.9,(0.18,-0.12,0)),(2.12,(0.17,0.12,0)),(2.36,(0.17,-0.11,0)),(2.7,(0.16,0.08,0))]))
# lo sguardo e' assoluto: piega (giu' +), giro (a sinistra +), inclina
canale('testa',[(T0,(.44,.05,.03)),(3.3,(.45,-.03,.02)),(3.9,(.42,-.14,-.02)),(4.6,(.40,.02,-.02)),(5.2,(.42,.00,.02)),(5.9,(.44,.04,.03)),(6.5,(.40,.05,.07)),(7.3,(.42,.02,.02)),(TO+.04,(.40,.02,.02))]+G([(-.10,(.24,.10,-.07)),(.05,(-.02,.30,-.10)),(.17,(-.12,.42,-.10)),(.30,(.20,.40,-.02)),(.44,(.24,.40,.02)),(.60,(-.10,.82,.0)),(.78,(-.27,1.26,.02)),(1.05,(-.24,1.42,.02)),(1.35,(-.18,1.48,-.02)),(1.95,(-.10,1.48,0)),(2.6,(-.04,1.48,0))]))
# bacino: posto; giro, piega. Prima si stacca dal muro in avanti, poi gira a sinistra e parte
canale('bacino',[(T0,(.010,.884,-.133)),(TO,(.010,.884,-.133))]+G([(-0.1,(0.01,0.884,-0.133)),(0.1,(0.01,0.902,-0.14)),(0.34,(-0.004,0.874,-0.118)),(0.55,(-0.032,0.862,-0.07)),(0.8,(-0.06,0.826,-0.052)),(1,(-0.01,0.826,-0.035)),(1.15,(0.113,0.84,-0.072)),(1.3,(0.334,0.822,0)),(1.48,(0.699,0.868,0.07)),(1.66,(1.233,0.826,0.1)),(1.78,(1.682,0.872,0.1)),(1.9,(2.206,0.832,0.069)),(2,(2.7,0.878,-0.005)),(2.12,(3.361,0.836,-0.13)),(2.24,(4.087,0.88,-0.291)),(2.36,(4.819,0.84,-0.467)),(2.5,(5.673,0.88,-0.698)),(2.7,(6.893,0.846,-1.031))]))
canale('giro',[(T0,(0,0,0)),(GR+.85,(0,0,0))]+G([(0.45,(0,0,0)),(0.75,(0.2,0.08,0)),(0.95,(0.55,0.2,0)),(1.12,(1.02,0.27,0)),(1.3,(1.36,0.28,0)),(1.55,(1.49,0.27,0)),(2,(1.55,0.2,0)),(2.7,(1.72,0.17,0))]))
# piedi: caviglia; giro, piega della pianta (tallone su +). Il sinistro regge e fa perno sull'avampiede, il destro si stacca dal muro e fa il primo passo
canale('piede_l',[(T0,(.125,.045,.019)),(GR+1.35,(.125,.045,.019))]+G([(1.2,(0.125,0.045,0.019)),(1.34,(0.18,0.11,0.03)),(1.49,(0.76,0.27,0.13)),(1.63,(1.48,0.045,0.18)),(1.74,(1.48,0.045,0.18)),(1.83,(1.68,0.2,0.18)),(1.95,(2.55,0.3,0.108)),(2.08,(3.42,0.045,-0.052)),(2.16,(3.42,0.045,-0.052)),(2.26,(3.85,0.22,-0.147)),(2.38,(5,0.32,-0.42)),(2.52,(6.15,0.045,-0.741)),(2.72,(6.15,0.045,-0.741))]))
canale('piede_lg',[(T0,(.20,0,0)),(GR+1.30,(.20,0,0))]+G([(0.7,(0.2,0,0)),(1.05,(0.85,0.3,0)),(1.2,(1.15,0.55,0)),(1.34,(1.35,1.15,0)),(1.49,(1.48,0.75,0)),(1.66,(1.5,-0.05,0)),(1.8,(1.5,0.35,0)),(1.9,(1.5,1.1,0)),(2,(1.52,0.7,0)),(2.12,(1.55,0,0)),(2.24,(1.55,0.45,0)),(2.34,(1.58,1.1,0)),(2.6,(1.65,0,0))]))
canale('piede_r',[(T0,(-.115,.400,-.185)),(GR+1.12,(-.115,.400,-.185))]+G([(0.16,(-0.115,0.4,-0.185)),(0.34,(-0.14,0.235,-0.11)),(0.52,(-0.165,0.045,-0.015)),(1,(-0.165,0.045,-0.015)),(1.12,(0.14,0.18,-0.02)),(1.27,(0.64,0.045,-0.036)),(1.52,(0.64,0.045,-0.036)),(1.62,(0.8,0.2,-0.02)),(1.73,(1.55,0.32,0)),(1.86,(2.38,0.045,-0.047)),(1.96,(2.38,0.045,-0.047)),(2.06,(2.7,0.22,-0.095)),(2.18,(3.75,0.32,-0.305)),(2.3,(4.72,0.045,-0.533)),(2.38,(4.72,0.045,-0.533)),(2.5,(5.25,0.26,-0.67)),(2.7,(6.9,0.27,-1.123))]))
canale('piede_rg',[(T0,(0,0,0)),(GR+1.12,(0,0,0))]+G([(0.16,(0,0,0)),(0.34,(0.02,0.45,0.6)),(0.52,(-0.05,0,1)),(0.8,(0.3,0,1)),(1,(0.75,0.45,1)),(1.12,(1.2,0.4,1)),(1.28,(1.45,-0.1,1)),(1.45,(1.48,0.25,1)),(1.55,(1.49,0.9,1)),(1.76,(1.5,0.55,1)),(1.9,(1.52,-0.08,1)),(2.03,(1.53,0.45,1)),(2.12,(1.54,1.1,1)),(2.36,(1.6,-0.05,1)),(2.5,(1.62,0.6,1))]))
# mano destra: 0 scrive, 1 alla cintola, 2 sul piatto della copertina, che accompagna finche' e' chiusa; poi lungo il fianco, libera
canale('destra',[(T0,(1,0,0)),(3.34,(1,0,0)),(3.84,(0,1,0)),(4.00,(0,1,0)),(4.16,(0,0,0)),(4.60,(0,0,1)),(5.36,(0,0,1)),(5.92,(0,0,0)),(T1,(0,0,0))])
canale('presa_cop',[(T0,(0,0,0)),(5.15,(0,0,0)),(5.36,(1,0,0)),(T1,(1,0,0))])      # 0 le dita agganciano il bordo della copertina, 1 la mano e' distesa sopra e preme
canale('destra_v',[(T0,(-.30,1.08,.10)),(3.9,(-.30,1.08,.10)),(4.30,(-.27,1.17,.17)),(5.1,(-.27,1.15,.17)),(6.1,(-.33,.95,-.06)),(TO,(-.33,.95,-.06))]+G([(-0.06,(-0.32,0.98,-0.02)),(0.14,(-0.31,1.07,0.09)),(0.36,(-0.3,1.05,0.12)),(0.56,(-0.32,1,0.05)),(0.8,(-0.34,1.02,-0.06)),(1.02,(-0.36,1.07,-0.22)),(1.3,(-0.28,1.02,-0.25)),(1.66,(-0.23,1.13,0.18)),(1.9,(-0.29,1,-0.15)),(2.12,(-0.23,1.13,0.18)),(2.36,(-0.29,1,-0.15)),(2.7,(-0.24,1.12,0.17))]))
canale('destra_d',[(T0,(.35,-.55,.75)),(4.30,(.45,-.45,.78)),(5.1,(.45,-.45,.78)),(6.1,(.05,-.95,.20)),(TO,(.05,-.95,.20))]+G([(0.14,(0.2,-0.35,0.9)),(0.56,(0.05,-0.8,0.55)),(1.02,(-0.05,-0.85,0.45)),(1.3,(-0.02,-0.9,0.35)),(1.66,(0.22,0.1,0.95)),(1.9,(-0.02,-0.9,0.35)),(2.12,(0.22,0.1,0.95)),(2.36,(-0.02,-0.9,0.35)),(2.7,(0.22,0.1,0.95))]))
canale('destra_p',[(T0,(.45,-.80,-.4)),(4.30,(.35,-.85,-.35)),(5.1,(.35,-.85,-.35)),(6.1,(.95,.10,-.1)),(TO,(.95,.10,-.1))]+G([(0.14,(0.85,-0.5,-0.2)),(0.56,(0.75,-0.05,-0.6)),(1.02,(0.65,-0.1,-0.75)),(1.3,(0.85,-0.1,-0.4)),(1.66,(0.9,-0.2,-0.35)),(2.7,(0.9,-0.2,-0.35))]))
# mano sinistra: 0 regge da sotto, 1 libera
canale('sinistra',[(T0,(1,0,0)),(GR-.02,(1,0,0)),(GR+.18,(0,1,0)),(T1,(0,1,0))])
canale('sinistra_v',[(T0,(.30,1.24,.30)),(GR-.01,(.29,1.27,.33))]+G([(0.09,(0.3,1.355,0.36)),(0.18,(0.29,1.345,0.35)),(0.34,(0.25,1.28,0.31)),(0.54,(0.24,1.19,0.25)),(0.76,(0.26,1.1,0.08)),(1.04,(0.17,1.46,0.39)),(1.14,(0.13,1.57,0.46)),(1.3,(0.21,1.27,0.36)),(1.48,(0.28,0.98,0.02)),(1.66,(0.28,0.99,-0.2)),(1.9,(0.22,1.23,0.31)),(2.12,(0.28,0.99,-0.2)),(2.36,(0.22,1.23,0.31)),(2.7,(0.28,1,-0.18))]))
canale('sinistra_d',[(T0,(-.20,.45,.85)),(GR,(-.20,.50,.85))]+G([(0.09,(0.05,0.62,0.78)),(0.18,(0,0.6,0.8)),(0.34,(-0.28,0.45,0.85)),(0.54,(-0.34,0.42,0.84)),(0.76,(-0.1,-0.55,0.83)),(1.07,(-0.02,0.62,0.78)),(1.14,(-0.02,0.55,0.83)),(1.3,(-0.1,0.35,0.93)),(1.66,(0,-0.65,0.76)),(1.9,(-0.2,0.45,0.87)),(2.12,(0,-0.65,0.76)),(2.36,(-0.2,0.45,0.87)),(2.7,(0,-0.65,0.76))]))
canale('sinistra_p',[(T0,(-.75,.60,-.25)),(GR+.04,(-.75,.55,-.3))]+G([(0.17,(-0.85,0.35,-0.4)),(0.34,(-0.9,0.3,-0.3)),(0.54,(-0.88,0.25,-0.35)),(0.76,(-0.97,0,-0.1)),(1.07,(-0.8,-0.55,-0.1)),(1.14,(-0.8,-0.55,-0.1)),(1.48,(-0.98,0,-0.05)),(2.7,(-0.98,0,-0.05))]))
# dita chiuse (0 tese, 1 pugno): sinistra, destra
canale('pugni',[(T0,(.10,.22,0)),(TO,(.30,.22,0)),(GR-.02,(.40,.25,0))]+G([(0.06,(0.2,0.1,0)),(0.15,(0.1,0.04,0)),(0.3,(0.5,0.34,0)),(0.56,(0.38,0.3,0)),(0.8,(0.62,0.4,0)),(1,(0.02,0.45,0)),(1.14,(0.05,0.48,0)),(1.3,(0.85,0.52,0)),(2,(0.66,0.5,0)),(2.7,(0.7,0.55,0))]))
# ---------------------------------------------------------------- il fotogramma
Dq=lambda L:[Quaternion((L[i*4+3],L[i*4],L[i*4+1],L[i*4+2])) for i in range(NB)]
B0,B1=(Posa(Dq(PJ[k]['D']),Vector(PJ[k]['p'])) for k in ('post','pre')); e3=lambda x,y,z:Euler((x,y,z),'XYZ').to_quaternion()
mix_=lambda a,b,k:a+(b-a)*k
def dolce(a,b,v): v=min(1,max(0,(v-a)/(b-a))); return v*v*v*(v*(v*6-15)+10)
FB_=2.0
PAROLE=[(-1.55,.35,.150,.335),(.62,.95,.357,.392),(1.25,3.05,.415,.613)]      # vicolo · e · torre!   (tempo, tempo, da, a) in larghezze di pagina
if ar[1].endswith('_en.bin'): PAROLE=[(-1.55,.10,.145,.300),(.35,1.30,.315,.445),(1.55,3.05,.475,.680)]      # alley · and · tower!
def penna_u(t):      # dove sta la punta: larghezza u, alzata dal foglio
    for i,(a,b,u0,u1) in enumerate(PAROLE):
        if t<a:
            if i==0: return u0,.004
            k=dolce(PAROLE[i-1][1],a,t); return PAROLE[i-1][3]+(u0-PAROLE[i-1][3])*k,.006*math.sin(math.pi*k)
        if t<=b: return u0+(u1-u0)*(t-a)/(b-a),0.
    return PAROLE[-1][3],.010*dolce(3.05,3.4,t)
TIENE=0.      # dal furto alla corsa le chiavi sono gia' in tempo vero: il bacino segue la stessa strada del gioco (2,6·(t-GR-1)^2)
def orologio(t):
    u=min(1,max(0,(t-GR-.50)/.80)); return t-TIENE*(u-math.sin(2*math.pi*u)/(2*math.pi))
def fotogramma(t):
    t=orologio(t)
    x,y,z,rx,ry,rz,ap=leggi('diario',t,7); z+=DZ; y+=DY; su_=lambda a,b:math.sin(math.pi*min(1,max(0,(t-a)/(b-a))))**2; y+=.028*su_(6.05,6.55)+.018*su_(6.70,7.20); rx-=2.2*(.028*su_(6.13,6.68)+.018*su_(6.78,7.33)); re=.004*math.sin(t*1.7); y+=re; Lq=(Euler((0,ry,0)).to_quaternion()@Euler((rx,0,0)).to_quaternion()@Euler((0,0,rz)).to_quaternion()); Lp=Vector((x,y,z)); lib=lambda v:Lp+Lq@Vector(v)
    P=Posa(B0.D,B0.p); P.p=Vector(leggi('bacino',t,3)); SP=P.p-B0.p; gy,gx,_=leggi('giro',t,3); Yq=Quaternion((0,1,0),gy); yi=Yq.inverted(); P.ruota('pelvis',Yq@Quaternion((1,0,0),gx)); Y3=lambda x,y,z:Yq@e3(x,y,z)@yi
    b=leggi('busto',t,3); te=leggi('testa',t,3); P.ruota('spine_02',Y3(b[0]*.5+re,b[1]*.45,b[2]*.5)); P.ruota('spine_03',Y3(b[0]*.5+re,b[1]*.55,b[2]*.5))
    # la testa: prima il giro, che collo e capo si dividono, poi la piega attorno al suo traverso
    f=P.D[IX['head']]@Vector((0,0,1)); dy=te[1]-math.atan2(f.x,f.z); dy=(dy+math.pi)%(2*math.pi)-math.pi; dy=max(-1.25,min(1.25,dy)); P.ruota('neck_01',Quaternion((0,1,0),dy*.45)); P.ruota('head',Quaternion((0,1,0),dy*.55))
    f=P.D[IX['head']]@Vector((0,0,1)); gi=te[0]+math.asin(max(-1,min(1,f.y)))+.02*math.sin(t*.9); Hq=Quaternion((0,1,0),math.atan2(f.x,f.z)); T_=lambda k:Hq@e3(gi*k,0,te[2]*.5)@Hq.inverted(); P.ruota('neck_01',T_(.45)); P.ruota('head',T_(.55))
    # gambe: i piedi stanno dove dicono le chiavi, il bacino ci passa sopra
    if t>TO:
        J0=B0.giunti()
        for l in 'lr':
            c0=Vector(leggi('piede_'+l,t,3)); a1,a2,kk=leggi(f'piede_{l}g',t,3); H0=J0[IX['thigh_'+l]]; F0=J0[IX['foot_'+l]]; K0=J0[IX['calf_'+l]]; asse=(F0-H0).normalized(); polo0=(K0-H0)-asse*(K0-H0).dot(asse); polo1=Yq@Vector((.12 if l=='l' else -.12,.15,1)); w=dolce(GR+.9,GR+1.5,t); P.arto('thigh_'+l,'calf_'+l,'foot_'+l,c0,polo0.normalized().lerp(polo1.normalized(),w)); qf=Quaternion((0,1,0),a1)@Quaternion((1,0,0),a2)
            if l=='r': qf=B0.D[IX['foot_r']].slerp(qf,kk)
            else: qf=B0.D[IX['foot_l']].slerp(qf,dolce(GR+1.3,GR+1.5,t))
            P.ruota('foot_'+l,qf@P.D[IX['foot_'+l]].inverted()); 
            if a2>.2 and (l=='l' or kk>.9): P.ruota('ball_'+l,(qf@Quaternion((1,0,0),-min(.6,a2*.8))@qf.inverted()))      # l'avampiede resta a terra mentre il tallone si alza
    # sinistra: regge il diario da sotto, poi e' libera
    c=leggi('sinistra',t,3)[:2]; ch=dolce(4.96,5.36,t); di1=Lq@SOTTO.di.lerp(CHIUSO.di,ch).normalized(); pa1=Lq@SOTTO.pa.lerp(CHIUSO.pa,ch).normalized(); po1=lib(SOTTO.po.lerp(CHIUSO.po,ch))
    gira=lambda v:P.p+Yq@(Vector(v)-B0.p); po3=gira(leggi('sinistra_v',t,3)); di3=Yq@Vector(leggi('sinistra_d',t,3)).normalized(); pa3=Yq@Vector(leggi('sinistra_p',t,3)).normalized(); m=lambda a,b:a*c[0]+b*c[1]; pg=leggi('pugni',t,3)
    P.arto('upperarm_l','lowerarm_l','hand_l',m(po1,po3),Vector((.62,-1,-.35)).lerp(Yq@Vector((.30,-1,-.55)),c[1])); mano(P,'l',misto([(c[0],verso('l',di1,pa1)),(c[1],verso('l',di3,pa3))])); q=.10*c[0]+pg[0]*c[1]; pu=dolce(.55,.95,q)*c[1]; sc_=dolce(GR,GR+.12,t)*(1-dolce(GR+1.1,GR+1.4,t)); dita(P,'l',(q*mix_(1+.18*pu,.62,sc_),q*mix_(1.05+.12*pu,1.02,sc_)+.02,q*mix_(1.1,1.22,sc_)+.04,q*mix_(1.15,1.05,sc_)+.07),(.05+.35*q+.55*pu)*(1-sc_)+.02*sc_,1); applica(P,'l',{d:[a.slerp(b,ch) for a,b in zip(SOTTO.q[d],CHIUSO.q[d])] for d in SOTTO.q},c[0])
    # destra
    c=leggi('destra',t,3); c.append(max(0,1-sum(c))); u,al=penna_u(t); fa=t*14.5; scr=1 if al<.0005 else 0; nib=lib((.04525-u*.0905-.0015+.0006*math.sin(fa*.5),.0096+al,.0087+scr*.0016*math.sin(fa)))
    pd=(Lq@Vector((-.60,.70,-.38))).normalized(); R1,po1=in_presa(nib,pd,(Quaternion(pd,.2)@(Lq@Vector((.72,-.66,.20)))).normalized(),.050); fr_,nr_=riposo('r'); di1=R1@fr_.normalized(); pa1=R1@nr_.normalized()
    J=P.giunti(); bq=P.D[IX['pelvis']]; inf=J[IX['pelvis']]+bq@(PEN_P-rip[IX['pelvis']]); ind=(bq@PEN_D).normalized(); fu=.10*(1-dolce(3.74,3.98,t)); R2,po2=in_presa(inf+ind*(.075+fu),ind,(Quaternion(ind,FB_)@(bq@Vector((.80,.10,.60)))).normalized()); po2=po2+(bq@Vector((-.05,.02,0)))*dolce(4.02,4.26,t); di2=R2@fr_.normalized(); pa2=R2@nr_.normalized()
    # la copertina la gira lei: i polpastrelli prendono il bordo libero da dietro, lo portano su e di qua, poi la mano si distende sopra e preme
    kp=leggi('presa_cop',t,1)[0]; R3,po3,cu3=chiude(Lp,Lq,ap,kp,1-dolce(4.28,4.66,t),dolce(5.36,5.80,t))
    po4=gira(leggi('destra_v',t,3)); di4=Yq@Vector(leggi('destra_d',t,3)).normalized(); pa4=Yq@Vector(leggi('destra_p',t,3)).normalized()
    m=lambda a,b,c_,d:a*c[0]+b*c[1]+c_*c[2]+d*c[3]
    P.arto('upperarm_r','lowerarm_r','hand_r',m(po1,po2,po3,po4)+Vector((-.13,.0,.06))*4*c[0]*c[1]+Vector((-.05,.05,.03))*4*c[1]*c[2]+Vector((-.06,.0,.05))*4*c[2]*c[3]*(1 if t<TO else 0),Vector((-1,-.62,.10)).lerp(Vector((-.75,.0,-.9)).lerp(Yq@Vector((-.34,-.5,-.9)),dolce(GR,GR+.3,t)),max(c[1],c[3]))); mano(P,'r',misto([(c[0],R1),(c[1],R2),(c[2],R3),(c[3],verso('r',di4,pa4))]))
    dita(P,'r',[pg[1]*d*(1-c[2])+cu3*(e+(1-kp)*f)*c[2] for d,e,f in ((.8,.94,0),(.95,1.,0),(1.1,1.02,.32),(1.25,1.06,.55))],(.05+.35*pg[1])*(1-c[2])+.06*c[2],-.3*(1-c[2])-2.3*c[2]); tiene=1-dolce(4.00,4.20,t); hm=P.D[IX['hand_r']]
    if tiene>0:
        for d,Qd in PRESA.q.items():
            for j in (1,2,3): i=IX[f'{d}_0{j}_r']; P.D[i]=P.D[i].slerp(hm@Qd[j-1],tiene)
    # la penna: fra le dita finche' non sta infilata nella cintola (da li' la porta il bacino)
    mr=P.giunti()[IX['hand_r']]; hd=P.D[IX['hand_r']]
    if t<=3.34: npos,nd=nib,pd
    else: r0=REL; npos=mr+hd@r0[0]; nd=(hd@r0[1]).normalized(); w=dolce(3.80,4.0,t); npos=npos.lerp(inf,w); nd=nd.lerp(ind,w).normalized()
    fotogramma.rel=(hd.inverted()@(nib-mr),hd.inverted()@pd)
    return P,(Lp,Lq,ap),(npos,nd),u
PEN_P=Vector((-.165,.981,.170)); PEN_D=Vector((-.36,.93,.10)).normalized()      # come in web/src/recita.js: la punta sotto la cintola, sul fianco destro, rispetto al bacino a riposo
SALTA=lambda l,t:('index','middle','thumb') if l=='r' and t<4.05 else ()
REL=None; fotogramma(3.34); REL=fotogramma.rel
esci(fotogramma,T0,T1,'apertura',da_ink=PAROLE[0][0])
