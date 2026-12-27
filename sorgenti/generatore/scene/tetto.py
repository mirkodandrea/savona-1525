# Sul tetto del Duomo, recitato in Blender. A: scende col destro sulla falda, si appoggia al dado della croce, raccoglie il diario, guarda i graffi e ci passa le dita, alza gli occhi e scopre la citta'. B (da TB): ha la mappa davanti, chiude il diario, lo passa nella destra e lo infila nella sporta.
# blender -b -P tetto.py -- LAV web/data/tetto.bin [prove.png t1,t2,… vista]
# Coordinate del personaggio: x a sinistra, y su, z avanti; l'origine e' il colmo sotto i piedi. Il tetto e' misurato nel gioco: colmo largo .3, poi due falde che scendono di .41 al metro; davanti, a .35, il dado della croce alto .26.
import os,sys; T0=-.5; T1=17.2; exec(open(os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1]))+'/attore.py').read())
TB=12.0; H=rip[IX['pelvis']].y; h0=rip[IX['foot_l']].y; giu=-.30      # quanto si sta piu' bassi, col destro sulla falda
CHIUSO=Tiene('l',(.128,.010,-.055),(-.60,-.55,.65),(-1.4,1,-.02),-.0175,(.060,-.0175,.030)); pollice_sopra(CHIUSO,'l',(.022,.0190,.035),(-.80,-.06,.55))
DESTRA=Tiene('r',(-.128,.010,-.055),(.60,-.55,.65),(1.4,1,-.02),-.0175,(-.060,-.0175,.030)); pollice_sopra(DESTRA,'r',(-.022,.0190,.035),(.80,-.06,.55))
SOTTO=Tiene('l',(.108,-.052,-.078),(-.66,.10,.75),(.05,1,-.05),-.0175,(.060,-.0175,.030))
import copy
SUL=[]      # il pollice della sinistra passa sui graffi: due posti sulla copertina, fra i quali scorre
for qui_ in ((.010,.050),(.024,.008)):
    c_=copy.copy(CHIUSO); c_.q=dict(CHIUSO.q); pollice_sopra(c_,'l',(qui_[0],.0188,qui_[1]),(-.80,-.06,.55),qui=qui_); SUL.append(c_.q['thumb'])
RACC=1.02; ALZA=1.30; PASSA=2.02      # la mano lo tocca; lo stacca dal tetto; lo prende la sinistra
TETTO=(-.260,-.245,.440,.39,.35)      # il diario sul tetto: posto, quanto pende con la falda, quanto e' girato
# diario: posto, beccheggio, imbardata, rollio, apertura
Q_=(.05,1.125+giu,.345)
PETTO=(.018,1.300+giu,.122)      # stretto al petto, il piatto con la borchia contro di se'
canale('diario',[(T0,(*TETTO[:3],0,TETTO[4],TETTO[3],0)),(ALZA,(*TETTO[:3],0,TETTO[4],TETTO[3],0)),(1.52,(-.225,.05,.44,-.02,.62,.10,0)),(1.76,(-.12,.37,.39,-.05,.95,.06,0)),(PASSA,(.02,1.08+giu,.37,-.15,.85,.04,0)),(2.22,(.045,1.115+giu,.355,-.36,.45,.08,0)),(2.45,(*Q_,-.62,.06,.10,0)),(3.1,(.048,1.135+giu,.342,-.66,.05,.02,0)),(3.95,(*Q_,-.60,.07,.08,0)),(4.45,(.055,1.215+giu,.27,-1.0,.09,.02,0)),(4.95,(*PETTO,-1.44,.10,-.06,0)),(6.5,(*PETTO,-1.44,.10,-.06,0)),(7.9,(.15,.99+giu,.27,-.25,.20,-.05,0)),(9.0,(.15,.985+giu,.27,-.25,.20,-.05,0)),
 (TB-1,(.045,1.137+giu,00.363,-.69,.05,0,1)),(TB+.35,(.045,1.140+giu,00.362,-.70,.05,0,1)),(TB+.86,(.044,1.132+giu,00.366,-.65,.06,.03,1)),(TB+1.02,(.043,1.130+giu,00.369,-.62,.07,.04,.80)),(TB+1.18,(.042,1.127+giu,00.382,-.58,.08,.06,.42)),(TB+1.32,(.041,1.122+giu,00.385,-.55,.09,.07,.12)),(TB+1.42,(.04,1.114+giu,00.385,-.52,.09,.06,0)),(TB+1.66,(.04,1.120+giu,00.385,-.51,.09,.05,0)),(TB+2.05,(.035,1.125+giu,.335,-.52,.08,.04,0)),(TB+2.30,(.13,1.02+giu,.26,-.32,.30,.35,0)),(TB+2.60,(.265,1.000+giu,.13,-.12,.58,.80,0)),(TB+2.90,(.250,1.105+giu,.06,-.04,.66,.95,0)),(TB+3.18,(.192,1.105+giu,-.025,0,.70,1.15,0)),(TB+3.58,(.157,.945+giu,-.043,0,.70,1.30,0)),(TB+3.75,(.152,.915+giu,-.043,0,.70,1.32,0)),(T1,(.152,.915+giu,-.043,0,.70,1.32,0))])
canale('bacino',[(T0,(.0,H-.02,-.06)),(0,(.0,H-.03,-.05)),(.50,(-.05,H-.20,-.05)),(.98,(-.115,H-.72,-.12)),(ALZA,(-.115,H-.725,-.12)),(1.66,(-.095,H-.56,-.10)),(2.15,(-.070,H+giu,-.055)),(3.0,(-.072,H+giu-.006,-.055)),(4.4,(-.066,H+giu+.012,-.040)),(6.5,(-.058,H+giu+.014,-.036)),(TB,(-.070,H+giu,-.05)),(TB+2.9,(-.078,H+giu-.004,-.05)),(TB+3.8,(-.088,H+giu-.012,-.055)),(TB+4.6,(-.066,H+giu+.008,-.045)),(T1,(-.066,H+giu+.008,-.045))])
canale('giro',[(T0,(0,0,0)),(.50,(-.10,.10,-.02)),(.98,(-.18,.62,-.06)),(ALZA,(-.18,.62,-.06)),(1.66,(-.10,.36,-.03)),(2.2,(-.02,.03,0)),(4.4,(.02,-.02,0)),(5.4,(.07,-.02,0)),(6.8,(-.06,-.02,0)),(TB,(0,.02,0)),(TB+2.5,(.02,.02,0)),(TB+3.5,(.24,.08,.02)),(TB+4.6,(.0,0,0)),(T1,(0,0,0))])
# busto: piega, giro, inclina
canale('busto',[(T0,(.04,0,0)),(.45,(.28,-.10,-.04)),(.98,(.66,-.16,-.10)),(ALZA,(.68,-.16,-.10)),(1.66,(.52,-.08,-.06)),(2.25,(.16,.04,0)),(3.1,(.18,.02,.01)),(3.95,(.13,.02,0)),(4.60,(.05,.03,0)),(5.22,(-.095,.03,0)),(5.80,(.025,.02,0)),(6.4,(.02,.0,0)),(7.8,(-.06,-.08,-.01)),(TB,(.10,.03,0)),(TB+2.2,(.09,.03,0)),(TB+2.95,(.12,.16,.03)),(TB+3.6,(.15,.34,.07)),(TB+4.1,(.15,.26,.06)),(TB+4.7,(.01,.03,0)),(T1,(.01,.03,0))])
# testa, assoluta: piega (giu' +), giro (a sinistra +), inclina
canale('testa',[(T0,(.30,-.30,0)),(0,(.62,-.55,.0)),(.50,(.55,-.48,-.04)),(.98,(.50,-.30,-.06)),(ALZA,(.48,-.28,-.05)),(1.62,(.70,-.18,.0)),(2.2,(.52,.05,.05)),(2.8,(.50,.06,-.04)),(3.5,(.52,.04,-.08)),(3.98,(.49,.05,-.05)),(4.28,(.34,.02,-.01)),(4.75,(.46,.03,.02)),(5.35,(.44,.04,.02)),(5.62,(.30,.02,0)),(6.05,(-.10,-.30,.01)),(6.35,(-.02,-.42,-.02)),(6.6,(-.05,-.34,-.01)),(7.9,(-.05,.30,.03)),(9.0,(-.05,.18,.02)),(TB-1,(.46,.04,.02)),(TB+2.0,(.44,.05,.04)),(TB+2.5,(.45,.06,.02)),(TB+2.95,(.55,.40,.03)),(TB+3.75,(.62,.55,.05)),(TB+4.15,(.40,.40,.02)),(TB+4.55,(.02,.22,0)),(T1,(.0,.20,0))])
canale('spalle',[(T0,(0,0,0)),(4.55,(0,0,0)),(5.22,(.16,0,0)),(5.80,(-.09,0,0)),(7.0,(-.04,0,0)),(9.0,(0,0,0)),(T1,(0,0,0))])      # si alzano col respiro, poi cadono: e' il sollievo
canale('piede_l',[(T0,(.085,h0,-.03)),(T1,(.085,h0,-.03))]); canale('piede_lg',[(T0,(.12,0,0)),(T1,(.12,0,0))])
canale('piede_r',[(T0,(-.115,h0-.06,-.02)),(.02,(-.115,h0-.06,-.02)),(.26,(-.215,h0-.06,.02)),(.46,(-.275,h0-.285,-.13)),(T1,(-.275,h0-.285,-.13))]); canale('piede_rg',[(T0,(-.10,0,0)),(.02,(-.10,0,0)),(.26,(-.20,.25,0)),(.46,(-.30,.05,.22)),(.95,(-.30,.62,.10)),(ALZA,(-.30,.62,.10)),(2.1,(-.30,.0,.22)),(T1,(-.30,0,.22))])
# sinistra: 0 regge aperto da sotto, 1 regge chiuso, 2 libera
canale('sinistra',[(T0,(0,0,1)),(1.60,(0,0,1)),(PASSA+.02,(0,1,0)),(9.55,(0,1,0)),(10.7,(1,0,0)),(TB+1.36,(1,0,0)),(TB+1.80,(0,1,0)),(TB+3.62,(0,1,0)),(TB+3.90,(0,0,1)),(T1,(0,0,1))])
canale('sinistra_v',[(T0,(.33,.95,.02)),(.10,(.32,.95,.10)),(.46,(.31,.82,.36)),(.72,(.37,.62,.42)),(1.0,(.38,.36,.30)),(1.24,(.38,.36,.30)),(1.60,(.27,.62,.46)),(1.82,(.31,.66,.46)),(PASSA,(.18,1.05+giu,.30)),(TB+3.60,(.20,.76,-.03)),(TB+3.90,(.28,.80,.03)),(TB+4.20,(.285,.68,.02)),(TB+4.36,(.285,.68,.02)),(TB+4.75,(.335,.90+giu,-.02)),(T1,(.335,.90+giu,-.02))])
canale('sinistra_d',[(T0,(-.05,-.95,.2)),(.10,(-.1,-.7,.6)),(.82,(-.35,-.20,.90)),(1.22,(-.35,-.20,.90)),(1.50,(-.45,-.10,.85)),(PASSA,(-.6,-.3,.7)),(TB+3.60,(.0,-.6,.7)),(TB+3.90,(.15,-.75,.60)),(TB+4.20,(.05,-.92,.35)),(TB+4.36,(.05,-.92,.35)),(TB+4.75,(-.05,-.95,.18)),(T1,(-.05,-.95,.18))])
canale('sinistra_p',[(T0,(-.95,.05,-.1)),(.10,(-.6,-.6,-.2)),(.82,(.0,-1,-.15)),(1.22,(.0,-1,-.15)),(1.50,(-.85,-.35,-.40)),(1.76,(-.80,.45,-.30)),(PASSA,(-.6,.7,0)),(TB+3.60,(-.8,-.2,.5)),(TB+3.90,(-.8,-.2,.35)),(TB+4.20,(-.88,.0,.40)),(TB+4.36,(-.88,.0,.40)),(TB+4.75,(-.95,.05,-.1)),(T1,(-.95,.05,-.1))])
# destra: 0 pinza il diario sul tetto, da sopra; 1 e' sulla copertina (la chiude, sfiora i graffi); 2 lo regge chiuso; 3 libera
canale('destra',[(T0,(0,0,0,1)),(.45,(0,0,0,1)),(.92,(1,0,0,0)),(PASSA+.06,(1,0,0,0)),(2.42,(.25,.75,0,0)),(2.56,(0,1,0,0)),(2.95,(0,0,0,1)),(3.75,(0,0,0,1)),(TB+.30,(0,0,0,1)),(TB+.82,(0,1,0,0)),(TB+1.74,(0,1,0,0)),(TB+2.12,(0,0,0,1)),(T1,(0,0,0,1))])
canale('destra_v',[(T0,(-.33,.93,.0)),(.45,(-.36,.52,.20)),(.92,(-.30,.15,.36)),(2.75,(-.29,1.0+giu,.18)),(3.3,(-.34,.97+giu,.12)),(4.2,(-.37,1.0+giu,.12)),(5.2,(-.395,.97+giu,.02)),(TB+.0,(-.34,1.0+giu,.10)),(TB+.40,(-.26,1.13+giu,.24)),(TB+.9,(-.20,1.22+giu,.28)),(TB+1.80,(-.17,1.24+giu,.30)),(TB+2.12,(-.17,1.26+giu,.29)),(TB+2.55,(-.33,1.02+giu,.16)),(TB+3.05,(-.395,.97+giu,.03)),(TB+4.85,(-.39,.97+giu,.02)),(T1,(-.39,.97+giu,.02))])
canale('destra_d',[(T0,(.05,-.95,.2)),(.45,(.15,-.75,.6)),(3.22,(.2,-.7,.6)),(4.2,(.10,-.80,.5)),(5.2,(.05,-.95,.18)),(TB-.2,(.2,-.5,.8)),(TB+.40,(.62,-.12,.75)),(TB+1.80,(.62,-.12,.75)),(TB+2.55,(.20,-.80,.55)),(TB+3.05,(.05,-.95,.18)),(TB+4.85,(.05,-.95,.18)),(T1,(.05,-.95,.18))])
canale('destra_p',[(T0,(.95,.05,-.1)),(.45,(.5,-.8,-.2)),(3.22,(.8,-.4,-.1)),(4.2,(.9,-.2,-.2)),(5.2,(.95,.05,-.1)),(TB-.2,(.7,-.6,-.2)),(TB+.40,(-.02,-1,-.12)),(TB+1.80,(-.02,-1,-.12)),(TB+2.55,(.85,-.4,-.2)),(TB+3.05,(.95,.05,-.1)),(TB+4.85,(.95,.05,-.1)),(T1,(.95,.05,-.1))])
# quanto sono chiuse le dita libere; pizzico: quanto la destra stringe il diario sul tetto
canale('pugni',[(T0,(.18,.18,0)),(.10,(.10,.10,0)),(.46,(.05,.06,0)),(.96,(.05,.02,0)),(1.22,(.05,.05,1)),(PASSA+.1,(.10,.10,1)),(2.5,(.1,.1,0)),(5.2,(.1,.22,0)),(TB+2.2,(.1,.2,0)),(TB+2.55,(.1,.30,0)),(TB+4.35,(.12,.28,0)),(TB+4.7,(.2,.22,0)),(T1,(.2,.22,0))])
canale('presa_cop',[(T0,(0,0,0)),(TB+1.38,(0,0,0)),(TB+1.62,(1,0,0)),(T1,(1,0,0))])      # come in apertura.py
canale('graffi',[(T0,(0,0,0)),(2.50,(0,0,0)),(2.66,(.0,0,0)),(3.24,(1,0,0)),(T1,(1,0,0))])
B0=Posa([Quaternion() for _ in range(NB)],rip[IX['pelvis']]); e3=lambda x,y,z:Euler((x,y,z),'XYZ').to_quaternion()
def dolce(a,b,v): v=min(1,max(0,(v-a)/(b-a))); return v*v*v*(v*(v*6-15)+10)
PEN_P=Vector((-.160,.955,.005)); PEN_D=Vector((-.30,.93,-.16)).normalized()
def fotogramma(t):
    x,y,z,rx,ry,rz,ap=leggi('diario',t,7); re=.0035*math.sin(t*1.6); y+=re if t>PASSA else 0; Lq=(Euler((0,ry,0)).to_quaternion()@Euler((rx,0,0)).to_quaternion()@Euler((0,0,rz)).to_quaternion()); 
    if t<PASSA: k=1-dolce(ALZA,1.55,t); Lq=Lq.slerp(Euler((0,0,TETTO[3])).to_quaternion()@Euler((0,TETTO[4],0)).to_quaternion(),k)
    Lp=Vector((x,y,z)); lib=lambda v:Lp+Lq@Vector(v)
    P=Posa(B0.D,B0.p); P.p=Vector(leggi('bacino',t,3)); gy,gx,gz=leggi('giro',t,3); Yq=Quaternion((0,1,0),gy); yi=Yq.inverted(); P.ruota('pelvis',Yq@Quaternion((1,0,0),gx)@Quaternion((0,0,1),gz)); Y3=lambda x,y,z:Yq@e3(x,y,z)@yi
    b=leggi('busto',t,3); te=leggi('testa',t,3)
    for n,w in (('spine_01',.26),('spine_02',.38),('spine_03',.36)): P.ruota(n,Y3(b[0]*w+re*1.5,b[1]*w,b[2]*w))
    sp_=leggi('spalle',t,1)[0]
    for l,g in (('l',1),('r',-1)): P.ruota('clavicle_'+l,Yq@Quaternion((0,0,1),g*sp_)@yi)
    f=P.D[IX['head']]@Vector((0,0,1)); dy=te[1]-math.atan2(f.x,f.z); dy=(dy+math.pi)%(2*math.pi)-math.pi; dy=max(-1.25,min(1.25,dy)); P.ruota('neck_01',Quaternion((0,1,0),dy*.42)); P.ruota('head',Quaternion((0,1,0),dy*.58))
    f=P.D[IX['head']]@Vector((0,0,1)); gi=te[0]+math.asin(max(-1,min(1,f.y)))+.015*math.sin(t*.9); Hq=Quaternion((0,1,0),math.atan2(f.x,f.z)); T_=lambda k:Hq@e3(gi*k,0,te[2]*.5)@Hq.inverted(); P.ruota('neck_01',T_(.42)); P.ruota('head',T_(.58))
    for l,g in (('l',1),('r',-1)):
        c0=Vector(leggi('piede_'+l,t,3)); a1,a2,a3=leggi(f'piede_{l}g',t,3); P.arto('thigh_'+l,'calf_'+l,'foot_'+l,c0,Vector((.32 if l=='l' else -.32+.40*dolce(.3,.9,t)*(1-dolce(1.4,2.1,t)),.12,1))); qf=Quaternion((0,1,0),a1)@Quaternion((1,0,0),a2)@Quaternion((0,0,1),a3); P.ruota('foot_'+l,qf@P.D[IX['foot_'+l]].inverted())
    pg=leggi('pugni',t,3)
    # sinistra
    c=[max(0,v) for v in leggi('sinistra',t,3)]; s_=sum(c); c=[v/s_ for v in c]; m=lambda *v:sum((a*k for a,k in zip(v,c)),Vector()); vi=[Vector(leggi('sinistra_'+k,t,3)) for k in 'vdp']
    # piegato in basso, la mano dell'equilibrio continua l'avambraccio: il polso non si spezza
    ap_=dolce(.55,.95,t)*(1-dolce(1.45,1.8,t))
    if ap_>0: av_=(vi[0]-P.giunti()[IX['upperarm_l']]).normalized(); vi[1]=vi[1].lerp((av_+Vector((0,.2,.4))).normalized(),ap_).normalized(); vi[2]=vi[2].lerp(Vector((-.45,-.85,-.2)).normalized(),ap_).normalized()
    P.arto('upperarm_l','lowerarm_l','hand_l',m(lib(SOTTO.po),lib(CHIUSO.po),vi[0]),Vector((.72,-1,-.35)).lerp(Vector((.60,-.25,-1)),dolce(TB+2.4,TB+3.0,t)*(1-dolce(TB+4.2,TB+4.7,t)))); mano(P,'l',misto([(c[0],verso('l',Lq@SOTTO.di,Lq@SOTTO.pa)),(c[1],verso('l',Lq@CHIUSO.di,Lq@CHIUSO.pa)),(c[2],verso('l',vi[1],vi[2]))])); q=pg[0]; dita(P,'l',(q,q*1.05+.02,q*1.1+.04,q*1.15+.07),.05+.35*q,1-1.8*c[2]*(t>TB))
    k=c[0]+c[1]
    if k>1e-4: applica(P,'l',{d:[a.slerp(b,c[1]/k) for a,b in zip(SOTTO.q[d],CHIUSO.q[d])] for d in SOTTO.q},k)
    gk=dolce(2.45,2.75,t)*(1-dolce(4.2,4.45,t))
    if gk>0:      # guarda i graffi e ci passa sopra il pollice: avanti, indietro, e si ferma
        su_=dolce(2.8,3.3,t)*(1-dolce(3.45,3.95,t)); h_=P.D[IX['hand_l']]
        for j in (1,2,3): i=IX[f'thumb_0{j}_l']; P.D[i]=P.D[i].slerp(h_@SUL[0][j-1].slerp(SUL[1][j-1],su_),gk)
    # destra
    c=[max(0,v) for v in leggi('destra',t,4)]; s_=sum(c); c=[v/s_ for v in c]; m=lambda *v:sum((a*k for a,k in zip(v,c)),Vector()); vi=[Vector(leggi('destra_'+k,t,3)) for k in 'vdp']
    # pinza sul tetto: la mano scende da sopra, le dita sul taglio di destra, il pollice su quello di sinistra
    su=1-dolce(.80,RACC+.04,t); Z=pg[2]; cz=.52+.10*Z; R0_=verso('r',Lq@Vector((-.58,-.34,.74)),Lq@Vector((.10,-.94,-.34))); po0=lib((-.0575-.012*(1-Z),-.001+.09*su,.020))-R0_@punta('r',cz)
    # i graffi: ci passa il polpastrello dell'indice, le altre dita raccolte
    gr=leggi('graffi',t,1)[0]; fine=t>TB-1
    if fine: R1_,po1_,cu1=chiude(Lp,Lq,ap,leggi('presa_cop',t,1)[0],1-dolce(TB+.42,TB+.82,t),dolce(TB+1.74,TB+2.2,t)); kc=1-leggi('presa_cop',t,1)[0]; C1=(cu1*.94,cu1,cu1*(1.02+.32*kc),cu1*(1.06+.55*kc)); th1=.06
    else: R1_=verso('r',Lq@Vector((.66,-.34,.66)),Lq@Vector((-.16,-.92,-.36))); C1=(.20,.52,.62,.70); po1_=lib((.002+.008*gr,.0150+.035*(1-dolce(2.40,2.66,t))+.05*dolce(3.14,3.4,t),.052-.026*gr))-R1_@punta('r',.20,'index'); th1=.35
    P.arto('upperarm_r','lowerarm_r','hand_r',m(po0,po1_,lib(DESTRA.po),vi[0])+Vector((-.05,.02,.05))*4*(c[1]*c[3]*(0 if fine else 1)+c[1]*c[2]),Vector((-1.0,-.50,-.35)).lerp(Vector((-1,.35,-.25)),c[0])); mano(P,'r',misto([(c[0],R0_),(c[1],R1_),(c[2],verso('r',Lq@DESTRA.di,Lq@DESTRA.pa)),(c[3],verso('r',vi[1],vi[2]))]))
    q=pg[1]; w3=c[2]+c[3]; dita(P,'r',[a*w3+b*c[0]+e*c[1] for a,b,e in zip((q*.8,q*.95,q*1.1,q*1.25),(cz*.92,cz,cz*1.03,cz*1.08),C1)],(.05+.35*q)*w3+c[0]*(-.12+.40*Z)+th1*c[1],-.1*w3+.2*c[0]+(-2.3 if fine else -1.0)*c[1])
    if c[2]>1e-4: applica(P,'r',DESTRA.q,c[2])
    J=P.giunti(); bq=P.D[IX['pelvis']]
    return P,(Lp,Lq,ap),(J[IX['pelvis']]+bq@(PEN_P-rip[IX['pelvis']]),(bq@PEN_D).normalized()),0
esci(fotogramma,T0,T1,'tetto',VISTE={'presa':((-1.15,.22,1.15),(-.24,-.10,.28),26),'presa2':((-.24,.75,.55),(-.27,-.24,.33),24),'pagina':((-.16,1.30,.10),(.04,.83,.34),30),'graffi_':((-.25,1.15,.20),(.04,.83,.34),24),'fronte':((-1.35,.25,2.1),(-.10,.48,.05),50),'fronte2':((1.3,.9,1.6),(.0,.72,.1),40),'dietro':((-.9,1.3,-1.6),(-.05,.6,.05),44),'petto':((-.10,1.25,.75),(.02,.83,.28),34),'rasente':((-.95,.10,1.05),(-.22,.0,.25),40),'fianco_l':((1.7,.95,.5),(.05,.70,.08),40)},muro_=False)
