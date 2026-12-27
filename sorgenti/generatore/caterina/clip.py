# i gesti di Caterina, da seduta. Ogni gesto e' una tabella di chiavi: (secondo, valori). CLIP: nome -> (durata, gira in tondo, funzione del tempo -> Posa)
# valori: busto (avanti, verso la sua sinistra, torsione), testa (giu', torsione, inclinata), per mano: polso (x,y,z), dita verso, palmo verso, piega delle dita
def ker(K,t):      # curva morbida senza rimbalzi (pchip) fra le chiavi
    x=np.array([k[0] for k in K],float); Y=np.array([np.ravel(k[1]) for k in K],float)
    if t<=x[0]: return Y[0]
    if t>=x[-1]: return Y[-1]
    h=np.diff(x); d=np.diff(Y,axis=0)/h[:,None]; m=np.zeros_like(Y)
    for i in range(1,len(x)-1):
        w1,w2=2*h[i]+h[i-1],h[i]+2*h[i-1]; ok=d[i-1]*d[i]>0; a=np.where(ok,d[i-1],1); b=np.where(ok,d[i],1); m[i]=np.where(ok,(w1+w2)/(w1/a+w2/b),0)
    i=int(np.searchsorted(x,t,side='right')-1); u=(t-x[i])/h[i]; return Y[i]*(1+2*u)*(1-u)**2+m[i]*h[i]*u*(1-u)**2+Y[i+1]*u*u*(3-2*u)+m[i+1]*h[i]*u*u*(u-1)
def riga(l,V):      # una chiave della mano: polso, dita verso, palmo verso, piega -> polso, rotazione, piega. Fra due chiavi si va per rotazioni, mai mescolando i versi del palmo
    q=verso(l,Vector(V[3:6]),Vector(V[6:9])); return (*V[:3],q.w,q.x,q.y,q.z,V[9],V[10] if len(V)>10 else 0)      # l'undicesimo valore: quanto il gomito rientra sotto la mano (palmo in su: nessuno lo fa col gomito largo)
def kerm(l,K,t):
    R=[]; p=None
    for s,V in K:
        r=np.array(riga(l,V)); r[3:7]*=-1 if p is not None and r[3:7]@p<0 else 1; p=r[3:7]; R.append((s,r))
    return ker(R,t)
L0=(.165,.612,.200, -.30,-.10,.95, .05,-1,-.10, .20); R0_=(-.165,.618,.220, .12,-.16,.97, -.05,-1,-.14, .20)
GOM_=[.10,-1.,-.25]
def atto(b,t_,L,R,dito=0.):
    P=Posa([Quaternion() for _ in range(NB)],rip[IX['pelvis']]); P.p=Vector((0+b[1]*.02,.575,-.06)); P.ruota('spine_01',e3(.10+b[0]*.45,b[2]*.25,-b[1]*.4)); P.ruota('spine_02',e3(.08+b[0]*.3,b[2]*.35,-b[1]*.35)); P.ruota('spine_03',e3(.06+b[0]*.25,b[2]*.4,-b[1]*.25)); P.ruota('neck_01',e3(-.06-b[0]*.45+t_[0]*.4,-b[2]*.4+t_[1]*.4,b[1]*.4-t_[2]*.4)); P.ruota('head',e3(-.10-b[0]*.4+t_[0]*.6,-b[2]*.5+t_[1]*.6,b[1]*.5-t_[2]*.6))
    for l,g,T in (('l',1,(.150,.075,.300)),('r',-1,(-.175,.075,.460))):
        for i in FI[IX['thigh_'+l]]: P.D[i]=Quaternion()
        P.arto('thigh_'+l,'calf_'+l,'foot_'+l,Vector(T),Vector((g*.22,.5,1))); P.ruota('foot_'+l,(Quaternion((0,1,0),g*.22)@Quaternion((1,0,0),(-.10 if l=='r' else 0)))@P.D[IX['foot_'+l]].inverted())
    for l,g,V in (('l',1,L),('r',-1,R)):
        P.arto('upperarm_'+l,'lowerarm_'+l,'hand_'+l,Vector(V[:3]),Vector((g*1.0,-.55,-.75)).lerp(Vector(GOM_[:1]+GOM_[1:]) if 0 else Vector((g*GOM_[0],GOM_[1],GOM_[2])),V[8])); mano(P,l,Quaternion(V[3:7]).normalized()); k=V[7]; on=dito if l=='r' else 0; dita(P,l,(k*.8+on,k*.95+on*1.1,k*1.12+on*1.15,k*1.35+on*1.1),k*.9*(1-min(1,on*3))+.10*min(1,on*3),-1.1)
    return P
fiato=lambda t,T=4.:(1-math.cos(2*math.pi*t/T))/2
def attesa(t):      # otto secondi: si massaggia il ginocchio che le duole, un sospiro, da' un'occhiata ai ceri
    f=fiato(t); m=ker([(0,0),(1.2,0),(1.6,1),(4.3,1),(4.9,0),(8,0)],t)[0]; s=math.sin(2*math.pi*(t-1.6)/.9)*m
    b=ker([(0,(0,0,0)),(1.5,(.16,-.05,-.03)),(4.2,(.19,-.06,-.04)),(5.1,(-.05,0,.03)),(6.2,(-.02,.02,.08)),(8,(0,0,0))],t); h=ker([(0,(0,0,0)),(1.3,(.24,-.16,.04)),(4.1,(.28,-.18,.05)),(4.9,(-.08,.02,0)),(6.0,(.10,.50,.05)),(6.9,(.10,.46,.04)),(8,(0,0,0))],t)
    r=kerm('r',[(0,R0_),(1.4,(-.172,.606,.262,.10,-.34,.93,-.06,-1,-.30,.34)),(4.3,(-.172,.604,.262,.10,-.34,.93,-.06,-1,-.30,.34)),(5.2,R0_),(8,R0_)],t); r[2]+=.022*s; r[1]-=.007*s; r[7]+=.05*math.sin(2*math.pi*(t-1.6)/.9+.8)*m
    b=b+np.array([-.022*f,0,0]); return atto(b,h,riga('l',L0),r)
def chiama(t):      # si raccoglie e preme la sinistra sulla coscia, si sporge, il braccio destro sale largo e fa cenno due volte, poi scende col peso
    b=ker([(0,(0,0,0)),(.38,(.12,-.03,.06)),(.95,(.20,.05,-.16)),(1.7,(.17,.06,-.20)),(2.5,(.19,.05,-.16)),(3.3,(.02,0,0)),(3.8,(0,0,0))],t); h=ker([(0,(0,0,0)),(.32,(.14,0,0)),(.80,(-.12,.02,-.03)),(1.25,(-.05,.02,.07)),(1.9,(-.09,.02,.02)),(2.5,(-.02,.02,.06)),(3.2,(.05,0,0)),(3.8,(0,0,0))],t)
    l=kerm('l',[(0,L0),(.40,(.176,.600,.206,-.42,-.12,.90,.05,-1,-.05,.32)),(2.6,(.176,.600,.206,-.42,-.12,.90,.05,-1,-.05,.32)),(3.4,L0)],t)
    su_=(-.395,1.165,.300, -.18,.93,.30, .88,-.05,-.50, .16,1); tira=(-.335,1.150,.205, .10,.95,.02, .88,.05,-.50, .17,1)
    r=kerm('r',[(0,R0_),(.38,(-.205,.590,.175,.05,-.35,.93,-.05,-1,-.25,.38)),(.72,(-.41,.84,.31,-.10,.40,.90,.85,-.35,-.10,.32,.6)),(1.05,su_),(1.36,tira),(1.66,su_),(1.98,tira),(2.28,su_),(2.66,(-.42,.90,.30,-.08,.50,.86,.85,-.35,.05,.28,.6)),(3.15,(-.180,.640,.228,.12,-.10,.97,-.05,-1,-.10,.24)),(3.45,R0_)],t)
    d=ker([(1.10,0),(1.42,.36),(1.68,.04),(2.02,.36),(2.32,.05),(2.7,.0)],t-.05)[0]; return atto(b,h,l,r,d)
def ceri(t):      # il gesto sui ceri: la sinistra si apre verso il banco, conta con due colpetti, torna in grembo
    b=ker([(0,(0,0,0)),(.35,(.03,-.05,-.05)),(1.0,(.10,.10,.12)),(2.6,(.11,.10,.13)),(3.5,(0,0,0)),(4.4,(0,0,0))],t); h=ker([(0,(0,0,0)),(.45,(.04,.18,0)),(1.0,(.12,.26,.06)),(1.5,(.10,.22,.05)),(1.9,(.02,.0,.05)),(3.3,(0,0,0)),(4.4,(0,0,0))],t)
    a=(.420,.880,.255, .66,.16,.72, -.52,.82,.20, .14,1); l=kerm('l',[(0,L0),(.34,(.160,.640,.180,-.20,.05,.97,.05,-1,0,.34)),(.70,(.30,.80,.235,.30,.10,.94,-.70,.10,-.35,.30,.6)),(1.08,a),(1.34,(.428,.862,.262,.66,.08,.72,-.52,.84,.25,.10,1)),(1.62,a),(1.88,(.436,.860,.258,.68,.08,.70,-.52,.84,.25,.10,1)),(2.5,a),(2.95,(.27,.74,.23,.10,.0,.97,-.60,-.55,-.20,.28,.4)),(3.5,L0),(4.4,L0)],t); return atto(b,h,l,riga('r',R0_))
def mk_(l,a,c,x):
    a,c=np.array(riga(l,a)),np.array(riga(l,c)); c[3:7]*=1 if a[3:7]@c[3:7]>=0 else -1; return a*(1-x)+c*x
def parla(t):      # mentre parla: le mani si staccano di poco dal grembo, una dopo l'altra, la testa accompagna
    w=2*math.pi/6; b=np.array([.06+.03*math.sin(w*2*t),.03*math.sin(w*t),.05*math.sin(w*t+1)]); h=np.array([.03+.05*math.sin(w*3*t+.4)+.025*math.sin(w*7*t),.05*math.sin(w*t+.8),.05*math.sin(w*2*t+2)])
    k=ker([(0,0),(.35,-.1),(.9,1),(1.5,.72),(2.0,1),(2.8,0),(6,0)],t)[0]; j=ker([(0,0),(3.1,0),(3.35,-.08),(3.9,.8),(4.5,.55),(4.9,.75),(5.6,0),(6,0)],t)[0]; m=lambda l,a,c,x:kerm(l,[(0,a),(1,c)],0) if x==0 else mk_(l,a,c,x)
    return atto(b,h,m('l',L0,(.215,.735,.255,.15,.15,.98,-.80,.50,.05,.30,.7),j),m('r',R0_,(-.225,.765,.270,-.05,.22,.97,.80,.52,-.05,.28,.7),k))
def ascolta(t):      # sta a sentire, il capo appena piegato, annuisce una volta
    f=fiato(t); n=ker([(0,0),(2.4,0),(2.62,.12),(2.86,-.02),(3.08,.08),(3.4,0),(6,0)],t)[0]; w=2*math.pi/6; return atto(np.array([.05-.02*f,.02*math.sin(w*t),0]),np.array([.02+n,.02*math.sin(w*t+1),.09+.02*math.sin(w*t)]),riga('l',L0),riga('r',R0_))
CLIP={'attesa':(8,1,attesa),'chiama':(3.8,0,chiama),'ceri':(4.4,0,ceri),'parla':(6,1,parla),'ascolta':(6,1,ascolta)}
