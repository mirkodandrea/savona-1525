# Movimenti aggiunti per la folla (mendicanti, portatori, pellegrini, balie, venditrici, bimbi che giocano). Stanno in coda a quelli di anima.py, che non cambiano di un byte.
# A = gli attrezzi di anima.py. Ogni bastone e' impugnato: l'asse indice-mignolo della mano destra segue il legno, cosi' il visore lo aggancia alla mano e la punta tocca terra da sola.
import numpy as np, catture
from math import pi
def nuovi(A,C,ns):
    IX,OSSA,Mov,asse,mano,braccio,qm,qv,qi,tra,norm,stk,onda,calmo,CHIUDI,CMU,CICLI,ATTESE=[A[n] for n in 'IX OSSA Mov asse mano braccio qm qv qi tra norm stk onda calmo CHIUDI CMU CICLI ATTESE'.split()]
    r=C.r; al=np.linalg.norm(r[IX['upperarm_l']]-r[IX['lowerarm_l']])+np.linalg.norm(r[IX['lowerarm_l']]-r[IX['hand_l']]); k=al/.52; g=(np.linalg.norm(r[IX['thigh_l']]-r[IX['calf_l']])+np.linalg.norm(r[IX['calf_l']]-r[IX['foot_l']]))/.866; M=[]; y1=np.array([0,0,0,1.])
    def ciclo(n,dr,la=.17): q=CICLI[n]; D,P,l,per,e=catture.ciclo(A,C,CMU+q[ns]+'.bvh',33,q[2]); D=D if dr is None else catture.raddrizza(A,D,dr,1.,la*ns); m=Mov(C,D,P); m.viva(.48); m.passo=l; return m
    def attesa(n,dr=None): q=ATTESE[n]; D,P,_,per,e=catture.attesa(A,C,CMU+q[ns*2]+'.bvh',q[ns*2+1]); m=Mov(C,catture.raddrizza(A,D,dr,1.,.17*ns),P); m.viva(.46,.45); return m
    def lente(m,l,x,apre=0.,ind=.70):      # dita che si chiudono a scalare, mai tutte uguali; il pollice segue
        hd=m.D[:,IX['hand_'+l]]; R=lambda n:r[IX[f'{n}_{l}']]; ac=norm(R('index_01')-R('pinky_01')); dm=norm(R('middle_02')-R('middle_01'))
        for d,f in (('index',ind),('middle',.95),('ring',1.1),('pinky',1.05)):
            tot=0
            for j,q in ((1,.62),(2,1.05),(3,.6)): tot+=q*x*f; m.D[:,IX[f'{d}_0{j}_{l}']]=qm(hd,asse(ac,tot*CHIUDI[l]))
        t=norm(R('thumb_02')-R('thumb_01')); giu=np.cross(ac*CHIUDI[l],dm); q1=tra(t,norm(t*(.45+apre)+norm(dm*.80+ac*.34+giu*(.42+.5*x))*.55)); t2=norm(R('thumb_03')-R('thumb_02')); q2=tra(t2,norm(t2*(.35+apre)+norm(dm*(.9-.5*x)+giu*(.35+.6*x)+ac*.1)*.65)); m.D[:,IX['thumb_01_'+l]]=qm(hd,q1); m.D[:,IX['thumb_02_'+l]]=m.D[:,IX['thumb_03_'+l]]=qm(hd,q2)
    def impugna(m,v,l='r'):      # l'asse del pugno sul legno
        h=IX['hand_'+l]; a=qv(m.D[:,h],norm(r[IX['index_01_'+l]]-r[IX['pinky_01_'+l]])); q=tra(a,np.broadcast_to(norm(v),a.shape)); m.gira('hand_'+l,q)
    def fisso(n,b): m=Mov(C,np.tile(np.array([0,0,0,1.]),(n,len(OSSA),1)),np.repeat(np.array([[0,b,0.]]),n,0)); return m
    def pende(m,o,a): m.gira(o,asse([1,0,0],np.broadcast_to(a,len(m.D))))
    def torso(m,off): i=IX['spine_03']; return m.pos()[:,i]+qv(m.D[:,i],np.broadcast_to(np.asarray(off,float)*k,(len(m.D),3)))
    gamba=lambda l:(f'thigh_{l}',f'calf_{l}',f'foot_{l}'); fy=r[IX['foot_l']][1]
    def spalle(m,k_=.27): A['avanti'](m,k_); m.pronte=True
    # ---- seduti per terra, schiena al muro. a: un ginocchio alzato e la mano tesa; b: gambe incrociate e ciotola fra le mani. Ogni posa ha il tempo dell'attesa e quello di chi alza lo sguardo e chiede
    def terra(tipo,chiede):
        n=97; m=fisso(n,.135*g); o=onda(n,2); q=onda(n,1,.7); s=chiede
        pende(m,'pelvis',-.30+.03*s); pende(m,'spine_01',.20+.10*s+.006*o); pende(m,'spine_02',.16+.02*s+.008*o); pende(m,'spine_03',.06); m.gira('spine_02',asse([0,1,0],(.05 if tipo=='a' else -.03)+.02*q)); pende(m,'neck_01',(.22,.02)[s]); pende(m,'head',(.20,-.10)[s]+.03*q); m.gira('head',asse([0,1,0],(.16 if tipo=='a' else -.12)*(1-s)+.05*q)); m.gira('head',asse([0,0,1],np.full(n,(-.06 if tipo=='a' else .05)))); spalle(m,.20)
        if tipo=='a':
            m.arto(gamba('l'),np.array([.17,fy,.44])*[g,1,g],[.18,1,.25],qm(asse([0,1,0],np.array([.20]))[0],y1)); m.arto(gamba('r'),np.array([.02,.075,.33])*g,[-1,.42,.35],qm(asse([0,1,0],np.array([.55]))[0],asse([0,0,1],np.array([-1.15]))[0]))
            T=m.pos(); kn=T[:,IX['calf_l']]; m.arto(braccio('l'),kn+stk(-.03,.045,.13+.003*o)*g,[.9,-.35,-.25],mano(C,'l',[-.35,-.62,.70],[-.35,-.70,-.55])); lente(m,'l',.42)
            sp=m.pos()[:,IX['upperarm_r']]; d=(np.array([.05,-.27,.32]),np.array([-.02,-.15,.45]))[s]; m.arto(braccio('r'),sp+(d+stk(.004*q,.006*o,.008*q))*k,[-.75,-1,-.1],mano(C,'r',([.20,-.05,.95],[.06,.10,.97])[s],([.25,.95,.1],[.18,.97,-.12])[s])); lente(m,'r',(.42,.26)[s],.25)
        else:
            dz=np.array([0,0,-.10*ns]); m.arto(gamba('l'),(np.array([-.13,.075-.01*ns,.27])+dz*.7)*g,[1,.28,.50],qm(asse([0,1,0],np.array([-.95]))[0],asse([0,0,1],np.array([1.20]))[0])); m.arto(gamba('r'),(np.array([.15,.070-.012*ns,.40])+dz)*g,[-1,.28,.40],qm(asse([0,1,0],np.array([.90]))[0],asse([0,0,1],np.array([-1.20]))[0]))
            c=m.pos()[:,IX['spine_03']]; h=(np.array([0,-.27,.27]),np.array([0,-.10,.42]))[s]
            for l,sg in (('l',1),('r',-1)): m.arto(braccio(l),c+(h+stk(sg*.075,.004*o+sg*.006,.004*q))*k,[sg*.9,-.8,-.1],mano(C,l,[-sg*.42,.10,.90],[-sg*.62,.78,.05])); lente(m,l,.50 if l=='l' else .58,.1)
        return m
    M+=[('elemosina',terra('a',0),1),('chiede',terra('a',1),1),('elemosina2',terra('b',0),1),('chiede2',terra('b',1),1)]
    # ---- col bastone: la punta tocca terra quando si posa il piede sinistro, resta ferma mentre il corpo passa, poi si stacca
    def bastone(m,L,x,av,curvo):
        n=len(m.D); f=np.linspace(0,1,n)%1; ps=.62; cor=m.passo*ps; f2=np.clip((f-ps)/(1-ps),0,1); s2=f2*f2*(3-2*f2); z=np.where(f<ps,av-cor*f/ps,av-cor+cor*s2); su=np.where(f<ps,0,.055*np.sin(pi*f2)); pu=stk(x,su,z)
        if curvo: pende(m,'spine_02',.07); pende(m,'spine_03',.07); pende(m,'neck_01',-.02); pende(m,'head',-.03)
        hz=.20*k+.30*(z-(av-cor/2)); hx=x+.03; hy=su+np.sqrt(np.maximum(.01,L*L-(hz-z)**2-.03**2)); H=stk(hx,hy,hz); v=H-pu; m.arto(braccio('r'),H,[-.55,-1,-.45],mano(C,'r',[.35,.05,.93],[.93,0,-.35])); impugna(m,v); lente(m,'r',1.5,0,.92); return m
    M.append(('bastone',bastone(ciclo('lento',.13),.86*g,-.30*g,.40*g,1),1)); M.append(('bordone',bastone(ciclo('cammina',.045),1.06*g,-.31*g,.52*g,0),1))
    m=attesa('fermo_v',.07); m=m.ripeti(97) if len(m.D)!=97 else m; T=m.pos(); pu=np.array([-.27*g,0,.33*g]); H=T[:,IX['pelvis']]*0+np.array([-.245*g,.93*g,.24*g]); m.arto(braccio('r'),H,[-.6,-1,-.4],mano(C,'r',[.40,.05,.90],[.90,0,-.40])); impugna(m,H-pu); lente(m,'r',1.42,0,.95); sl=m.pos()[:,IX['upperarm_l']]; qo=onda(97,1,.4); m.arto(braccio('l'),sl+stk(.085+.006*qo,-.475,.065+.012*qo)*k,[.75,-.35,-1],mano(C,'l',[-.12,-.96,.22],[-.94,.10,-.25])); lente(m,'l',.40); M.append(('bastone_fermo',m,1))
    # ---- il peso sulla spalla destra: busto inclinato dall'altra parte, capo scostato, una mano che tiene
    m=ciclo('cammina',.10,.10); m.gira('spine_01',asse([0,0,1],np.full(33,-.07))); m.gira('spine_02',asse([0,0,1],np.full(33,-.05))); m.gira('neck_01',asse([0,0,1],np.full(33,-.10))); m.gira('head',asse([0,0,1],np.full(33,-.06))); m.gira('neck_01',asse([1,0,0],np.full(33,.10))); H=torso(m,[-.215,.335,.27]); m.arto(braccio('r'),H,[-.75,-.75,.55],mano(C,'r',[.35,.80,-.35],[.25,.25,-.95])); lente(m,'r',.55); M.append(('spalla',m,1))
    # ---- un neonato in fasce nel braccio sinistro; da ferme lo si dondola
    def culla(m,q):
        m.gira('head',asse([0,1,0],.20+.05*q)); pende(m,'neck_01',.14); pende(m,'head',.16+.03*q); m.arto(braccio('l'),torso(m,[-.075,-.085,.255]),[.85,-1,-.10],mano(C,'l',[-.93,.05,.30],[-.05,.75,-.62])); lente(m,'l',.50); m.arto(braccio('r'),torso(m,[-.045,-.155,.275]),[-.9,-.9,.05],mano(C,'r',[.90,.10,.35],[.10,.90,-.42])); lente(m,'r',.34); return m
    m=attesa('fermo2').ripeti(97); q=onda(97,1); m.gira('spine_01',asse([0,1,0],.10*q)); m.gira('spine_02',asse([0,0,1],.025*q)); M.append(('culla',culla(m,q),1)); m=ciclo('passeggia',.035); M.append(('culla_va',culla(m,onda(33)*.3),1))
    # ---- la cesta sul fianco sinistro: il braccio la cinge, la destra porge o sta sciolta
    def fianco(m): m.gira('spine_01',asse([0,0,1],np.full(len(m.D),-.05))); m.gira('spine_02',asse([0,0,1],np.full(len(m.D),-.03))); i=IX['pelvis']; H=m.pos()[:,i]+qv(m.D[:,i],np.broadcast_to(np.array([.25,.105,.315])*k,(len(m.D),3))); m.arto(braccio('l'),H,[1,-.25,-.75],mano(C,'l',[-.35,-.55,.75],[-.55,-.45,-.68])); lente(m,'l',.62); return m
    m=fianco(attesa('fianchi').ripeti(97)); t=np.linspace(0,1,97); o=(.5-.5*np.cos(2*pi*t))**1.3; pende(m,'head',.05-.05*o); sp=m.pos()[:,IX['upperarm_r']]; basso=np.array([-.07,-.46,.10]); alto=np.array([.02,-.20,.42]); m.arto(braccio('r'),sp+(basso+(alto-basso)*o[:,None])*k,[-.8,-1,-.25],mano(C,'r',stk(.10+.05*o,-.90+.98*o,.35+.55*o),stk(.90-.55*o,.10+.80*o,-.35+.2*o))); lente(m,'r',.40,.1); M.append(('fianco',m,1)); M.append(('fianco_va',fianco(ciclo('cammina',.035)),1))
    # ---- accoccolati a giocare agli aliossi: si lancia, si raccoglie
    n=73; m=fisso(n,.315*g); t=np.linspace(0,1,n); o=onda(n,1); lan=np.exp(-((t-.38)/.07)**2); ra=np.exp(-((t-.72)/.10)**2); pende(m,'pelvis',.18); pende(m,'spine_01',.30+.10*ra); pende(m,'spine_02',.22+.05*ra); pende(m,'neck_01',-.05-.12*lan); pende(m,'head',-.02-.20*lan+.12*ra); spalle(m,.24); m.P[:,2]=-.10*g
    for l,sg in (('l',1),('r',-1)): m.arto(gamba(l),np.array([sg*.17,fy+.035,.02])*[g,1,g],[sg*.62,.45,1],qm(asse([0,1,0],np.array([sg*.35]))[0],asse([1,0,0],np.array([.22]))[0]))
    T=m.pos(); kn=T[:,IX['calf_l']]; m.arto(braccio('l'),kn+np.array([.0,.05,.10])*g,[1,.1,-.3],mano(C,'l',[-.30,-.75,.58],[-.2,-.65,-.72])); lente(m,'l',.45); m.arto(braccio('r'),stk(-.06+.05*ra,.33+.16*lan-.22*ra,.40+.07*ra)*[g,g,g],[-1,.0,-.2],mano(C,'r',stk(.35,-.05-.65*ra+.2*lan,.90),stk(.1,.95-1.75*ra,.1-.3*ra))); lente(m,'r',.55); M.append(('aliossi',m,1))
    # ---- un altro modo di camminare, per non andare tutti allo stesso passo
    D,P,l,per,e=catture.ciclo(A,C,CMU+('07_01','16_15')[ns]+'.bvh',33,1.12); m=Mov(C,catture.raddrizza(A,D,.06,1.,.17*ns),P); m.viva(.5); m.passo=l; print('   cammina2',ns,round(l,2),round(per,2),round(e,3)); M.append(('cammina2',m,1))
    return M
