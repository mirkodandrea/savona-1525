# Quel che serve a far recitare un personaggio con chiavi scritte: ossa, cinematica inversa, mani che reggono il diario o la penna, chiavi su oggetti vuoti, prove a colori, file per recita.js.
# Si usa da un'altra ricetta: exec(open(cartella+'/attore.py').read()) e poi canale(...), una funzione fotogramma(t) -> Posa, diario, penna, u, e in fondo esci(...). Esempi: apertura.py, tetto.py.
import bpy, sys, json, base64, math, os, struct, numpy as np
from mathutils import Vector, Matrix, Quaternion, Euler
from mathutils.bvhtree import BVHTree
ar=sys.argv[sys.argv.index('--')+1:]; LAV=ar[0]; PJ=json.load(open(LAV+'/posa.json')); IX=PJ['IX']; NB=53; FPS=30; DZ=.02; DY=.045
OSSA=[None]*NB
for n,i in IX.items(): OSSA[i]=n
rip=[Vector(v) for v in PJ['rip']]
PAD={'Root':None,'pelvis':'Root','spine_01':'pelvis','spine_02':'spine_01','spine_03':'spine_02','neck_01':'spine_03','head':'neck_01'}
for l in 'lr':
    PAD.update({'clavicle_'+l:'spine_03','upperarm_'+l:'clavicle_'+l,'lowerarm_'+l:'upperarm_'+l,'hand_'+l:'lowerarm_'+l,'thigh_'+l:'pelvis','calf_'+l:'thigh_'+l,'foot_'+l:'calf_'+l,'ball_'+l:'foot_'+l})
    for d in ('index','middle','ring','pinky','thumb'):
        for k in (1,2,3): PAD[f'{d}_0{k}_{l}']=f'hand_{l}' if k==1 else f'{d}_0{k-1}_{l}'
pad=[IX[PAD[n]] if PAD[n] else -1 for n in OSSA]; ORD=[]
while len(ORD)<NB: ORD+=[i for i in range(NB) if i not in ORD and (pad[i]<0 or pad[i] in ORD)]
def sotto(i):
    o=[]
    for k in range(NB):
        j=k
        while j>=0 and j!=i: j=pad[j]
        if j==i: o.append(k)
    return o
FI=[sotto(i) for i in range(NB)]
class Posa:
    def __init__(s,D,p): s.D=[q.copy() for q in D]; s.p=p.copy()
    def giunti(s):
        J=[None]*NB
        for i in ORD: p=pad[i]; J[i]=Vector((0,0,0)) if p<0 else s.p.copy() if i==IX['pelvis'] else J[p]+s.D[p]@(rip[i]-rip[p])
        return J
    def ruota(s,n,q):
        for k in FI[IX[n]]: s.D[k]=q@s.D[k]
    def arto(s,a,b,c,T,polo):
        # se il braccio non arriva, va avanti la spalla, come fa chi si sporge un poco
        for _ in range(0 if a.startswith('thigh') else 3):
            J=s.giunti(); A=IX[a]; cl=pad[A]; l=((rip[A]-rip[IX[b]]).length+(rip[IX[b]]-rip[IX[c]]).length)*.97; v=T-J[A]
            if v.length<=l: break
            q=(J[A]-J[cl]).rotation_difference(J[A]-J[cl]+v.normalized()*(v.length-l)*1.6); ang=min(q.angle,.16); s.ruota(OSSA[cl],Quaternion(q.axis,ang))
        a,b,c=IX[a],IX[b],IX[c]; J=s.giunti(); l1=(rip[a]-rip[b]).length; l2=(rip[b]-rip[c]).length; v=T-J[a]; d=min(max(v.length,.05),(l1+l2)*.985); v.normalize(); x=(l1*l1-l2*l2+d*d)/(2*d); h=math.sqrt(max(0,l1*l1-x*x)); o=(polo-v*polo.dot(v)).normalized(); go=J[a]+v*x+o*h; fi=J[a]+v*d
        q=(J[b]-J[a]).rotation_difference(go-J[a]); s.ruota(OSSA[a],q); J=s.giunti(); q=(J[c]-J[b]).rotation_difference(fi-J[b]); s.ruota(OSSA[b],q); s.corto=max(getattr(s,'corto',0),(T-s.giunti()[c]).length)
def base3(x,y): X=x.normalized(); Y=(y-X*y.dot(X)).normalized(); return Matrix((X,Y,X.cross(Y))).transposed()
def riposo(l):      # verso delle dita e del palmo a riposo
    h=rip[IX['hand_'+l]]; f=rip[IX['middle_01_'+l]]-h; e=(rip[IX['index_01_'+l]]-rip[IX['pinky_01_'+l]]); n=f.cross(e)*(1 if l=='l' else -1); return f,n
def torce_ax(q,ax): a=2*math.atan2(Vector((q.x,q.y,q.z)).dot(ax),q.w); return (a+math.pi)%(2*math.pi)-math.pi
AVAMB={}
for l in 'lr':      # avambraccio a riposo: il suo asse, il cardine del gomito, il neutro della mano (pollice verso la spalla), gli stessi di vincoli.js
    a,b,c=[rip[IX[n+l]] for n in ('upperarm_','lowerarm_','hand_')]; f0=(c-b).normalized(); u0=(b-a).normalized(); pf=lambda v:(v-f0*v.dot(f0)).normalized(); x,y=pf(rip[IX['index_01_'+l]]-rip[IX['pinky_01_'+l]]),pf(-u0); AVAMB[l]=(f0,u0.cross(f0).normalized(),math.atan2(x.cross(y).dot(f0),x.dot(y)))
FUORI={}      # quante volte e di quanto una posa ha chiesto alla mano piu' di quanto un avambraccio giri
def verso(l,di,pa): f_,n_=riposo(l); return (base3(di,pa)@base3(f_,n_).inverted()).to_quaternion()      # rotazione della mano con le dita verso di e il palmo verso pa
def misto(L):      # piu' prese insieme: [(peso, rotazione)]. Si passa dall'una all'altra per la via piu' corta, senza i ribaltamenti che vengono mescolando i versi del palmo
    L=[(w,q) for w,q in L if w>1e-6]; r=max(L,key=lambda x:x[0])[1]; s=[0,0,0,0]
    for w,q in L: k=w if q.dot(r)>=0 else -w; s=[a+k*b for a,b in zip(s,q)]
    return Quaternion(s).normalized()
def punta(l,cu,d='middle'):      # dove sta il polpastrello rispetto al polso (mano a riposo) quando le dita sono piegate di cu, come in dita()
    f,n=riposo(l); n=n.normalized(); s=1 if l=='l' else -1; asse=(rip[IX['index_01_'+l]]-rip[IX['pinky_01_'+l]]).normalized()*(-s); B=lambda k:rip[IX[f'{d}_0{k}_{l}']]; p=B(1)-rip[IX['hand_'+l]]; a=0
    for k,w in ((1,.95),(2,1.35),(3,.85)): a+=cu*w; q=Quaternion(asse,a); p=p+q@((B(k+1)-B(k)) if k<3 else (B(3)-B(2))*.85)
    return p+q@(n*.0085)
def mano(P,l,di,pa=None,torce=None,limite=1.48):      # di, pa: versi di dita e palmo; oppure di gia' una rotazione
    # l'osso dell'avambraccio sta dove lo porta il cardine del gomito e non gira mai su se stesso: la rotazione della mano la spargono i nodi di torsione fra gomito e polso (nel gioco e in pelle()). Oltre gli 85 gradi la mano si ferma li'
    f0,h0,neu=AVAMB[l]; J=P.giunti(); a,b,c=[J[IX[n+l]] for n in ('upperarm_','lowerarm_','hand_')]; f=(c-b).normalized(); u=(b-a).normalized(); R=di if pa is None else verso(l,di,pa)
    if u.angle(f)>.12: Df=(base3(f,u.cross(f))@base3(f0,h0).inverted()).to_quaternion(); P.ruota('lowerarm_'+l,Df@P.D[IX['lowerarm_'+l]].inverted())
    Df=P.D[IX['lowerarm_'+l]]; W=Df.inverted()@R; sw=f0.rotation_difference(W@f0); tw=torce_ax(sw.inverted()@W,f0); x=(tw-neu+math.pi)%(2*math.pi)-math.pi
    if abs(x)>limite: FUORI[l]=max(FUORI.get(l,0),abs(x)-limite); R=Df@sw@Quaternion(f0,neu+math.copysign(limite,x))
    P.ruota('hand_'+l,R@P.D[IX['hand_'+l]].inverted())
def dita(P,l,cu,poll=0.,apre=0.):      # cu: piega per indice, medio, anulare, mignolo (0 tesa, 1 pugno)
    h=P.D[IX['hand_'+l]].copy(); s=1 if l=='l' else -1; asse=(rip[IX['index_01_'+l]]-rip[IX['pinky_01_'+l]]).normalized()*(-s); f,n=riposo(l); n=n.normalized()
    for j,d in enumerate(('index','middle','ring','pinky')):
        a=0
        for k,w in ((1,.95),(2,1.35),(3,.85)): a+=cu[j]*w; P.D[IX[f'{d}_0{k}_{l}']]=h@Quaternion(n,s*apre*(1.5-j)*.10)@Quaternion(asse,a)
    tz=(rip[IX['thumb_03_'+l]]-rip[IX['thumb_01_'+l]]).normalized(); ta=tz.cross(n).normalized()
    a=0
    for k,w in ((1,.45),(2,.55),(3,.55)): a+=poll*w; P.D[IX[f'thumb_0{k}_{l}']]=h@Quaternion(ta,a)
# la presa della penna, cercata una volta sola sulla mano a riposo: polpastrelli di indice, pollice e medio attorno all'asta, che poi si appoggia alla radice dell'indice
class Presa:
    def __init__(s):
        rng=np.random.RandomState(4); l='r'; h=rip[IX['hand_r']]; f,n=riposo(l); s.n=n=n.normalized(); s.e=e=(rip[IX['index_01_r']]-rip[IX['pinky_01_r']]).normalized(); s.t=(rip[IX['thumb_03_r']]-rip[IX['thumb_01_r']]).normalized()
        R=lambda a,k:rip[IX[f'{a}_0{k}_r']]; 
        def catena(d,ang,sw=0,tw=0):      # giunture e polpastrello, piu' le rotazioni
            q=Quaternion(n,sw) if d!='thumb' else Quaternion(n,sw)@Quaternion(s.t,tw); ax=e if d!='thumb' else s.t.cross(n).normalized(); p=R(d,1); Q=[]
            for k in (1,2,3):
                q=q@Quaternion(ax,ang[k-1]); Q.append(q.copy()); L=(R(d,k+1)-R(d,k)) if k<3 else (R(d,3)-R(d,2))*.80; p0=p; p=p+q@L
            return p+q@(n*.0085),q@n,Q
        def costo(x):
            i,ni,_=catena('index',x[0:3],x[9]); m,nm,_=catena('middle',x[3:6],x[10]); t,nt,_=catena('thumb',x[6:9],x[11],x[12]); d=Vector(x[13:16]).normalized(); g=Vector(x[16:19])*.01+h      # g: un punto dell'asta a 28 mm dalla punta
            def dist(p,k,r): v=p-(g+d*k); a=v.dot(d); return ((v-d*a).length-r)**2+a*a
            w=R('index',1)-n*.004+e*.017-g; w=(w-d*w.dot(d)).length; c=dist(i,-.002,.0020)+dist(t,.006,.0020)+dist(m,-.009,.0035)+.6*((m-i).length-.017)**2+.4*max(0,(t-i).length-.021)**2+4*max(0,(m-i).dot(e)+.007)**2+2*max(0,(t-i).dot(n)*0+(i-t).dot(e)-.004)**2; c+=.25*w*w+2e-5*((ni.dot(nt)+.6)**2)+1e-5*(nm.dot(nt)+.4)**2
            z=[.55,.75,.35,.75,.85,.45,.2,.25,.35,0,0,0,0]; return c+2.5e-6*sum((a-b)**2 for a,b in zip(x[:13],z))+1e-3*sum(max(0,-a)**2 for a in x[:9])+1e-3*sum(max(0,a-1.45)**2 for a in x[:9])
        best=None
        for giro in range(7):
            x=np.array([.55,.75,.35,.75,.85,.45,.2,.25,.35,0,0,0,0,*((R('index',1)-R('index',3))*8+e*.3-n*.3),*((R('index',3)+n*.03-h)*100)])+rng.randn(19)*.15*giro; c=costo(x); sg=np.r_[np.full(13,.25),np.full(3,.25),np.full(3,1.2)]
            for k in range(6000):
                y=x+rng.randn(19)*sg*(rng.rand(19)<.35); cy=costo(y)
                if cy<c: x,c=y,cy
                elif k%250==249: sg*=.72
            if best is None or c<best[0]: best=(c,x)
        x=best[1]; s.d=Vector(x[13:16]).normalized(); s.g=Vector(x[16:19])*.01; s.q={a:catena(a,x[b:b+3],x[c],x[12] if a=='thumb' else 0)[2] for a,b,c in (('index',0,9),('middle',3,10),('thumb',6,11))}; m=x[3:6]; s.q['ring']=catena('ring',m*1.12,x[10])[2]; s.q['pinky']=catena('pinky',m*1.18,x[10])[2]; print('presa',round(math.sqrt(best[0])*1000,2),'mm',x.round(2))
PRESA=Presa()
def in_presa(nib,pd,pa,oltre=.028):      # la mano intera, messa in modo che la punta sia in nib e l'asta lungo pd, col palmo verso pa
    R=(base3(pd,pa)@base3(PRESA.d,PRESA.n).inverted()).to_quaternion(); return R,nib+pd*oltre-R@PRESA.g
# una mano ferma rispetto al diario: ogni dito si chiude finche' il polpastrello tocca il piatto di sotto (y=giu), il pollice va sul punto chiesto. Si cerca una volta, in coordinate del diario
class Tiene:
    def __init__(s,l,polso,di,pa,giu,poll):
        f,n=riposo(l); n=n.normalized(); s.di=Vector(di).normalized(); s.pa=Vector(pa).normalized(); s.po=Vector(polso); R=(base3(s.di,s.pa)@base3(f,n).inverted()).to_quaternion(); s.R=R; h=rip[IX['hand_'+l]]; W=lambda v:s.po+R@(v-h); sg=1 if l=='l' else -1; e=(rip[IX['index_01_'+l]]-rip[IX['pinky_01_'+l]]).normalized()*(-sg); B=lambda a,k:rip[IX[f'{a}_0{k}_{l}']]; s.q={}
        def catena(d,q0,ax,ang):
            q=q0; p=B(d,1); Q=[]; O=[]
            for k in (1,2,3): q=q@Quaternion(ax,ang[k-1]); Q.append(q.copy()); L=(B(d,k+1)-B(d,k)) if k<3 else (B(d,3)-B(d,2))*.85; p=p+q@L; O.append(W(p)+R@(q@n)*.0085)
            return Q,O
        for j,d in enumerate(('index','middle','ring','pinky')):
            best=None
            for a in np.arange(-.45,1.1,.02):
                for b in (-.25,-.1,.05,.2):
                    Q,O=catena(d,Quaternion(n,sg*(1.5-j)*.05),e,(a,b+.25*max(a,0),b*.6)); c=sum(max(0,o.y-giu)**2*60 for o in O)+(O[2].y-giu)**2+.35*(O[1].y-giu)**2+3e-6*(a*a+b*b)
                    if best is None or c<best[0]: best=(c,Q,O[2].y-giu)
            s.q[d]=best[1]; print(l,d,round(best[2]*1000,1),'mm',end=' ')
        t=(B('thumb',3)-B('thumb',1)).normalized(); ax=t.cross(n).normalized(); best=None
        for sw in np.arange(-.9,.95,.15):
            for al in np.arange(-.9,.95,.15):
                for a in (-.2,0,.2,.4,.6):
                    for b in (-.1,.15,.4,.7):
                        Q,O=catena('thumb',Quaternion(n,sw)@Quaternion(ax,al),ax,(0,a,b)); v=O[2]-Vector(poll); v=Vector((0 if poll[0]-.02<O[2].x<poll[0]+.02 else min(abs(O[2].x-poll[0]+.02),abs(O[2].x-poll[0]-.02)),v.y,0 if abs(O[2].z-poll[2])<.045 else abs(O[2].z-poll[2])-.045)); c=v.length_squared+2e-5*(sw*sw+al*al+a*a+b*b)
                        for o in O[:2]:
                            if poll[1]>0 and abs(o.x)<.050 and o.y<poll[1]: c+=(poll[1]-o.y)**2
                        if best is None or c<best[0]: best=(c,Q,v.length)
        s.q['thumb']=best[1]; print('pollice',round(best[2]*1000,1),'mm')
SOTTO=Tiene('l',(.108,-.052,-.078),(-.66,.10,.75),(.05,1,-.05),-.0175,(.060,-.0175,.030))      # la sinistra regge il diario aperto da sotto
def pollice_sopra(T,l,punta,verso,qui=None):      # il pollice gira attorno al dorso e si posa sulla copertina, col polpastrello in giu': si cerca la piega che ci arriva senza passare dentro il diario
    f,n=riposo(l); n=n.normalized(); h=rip[IX['hand_'+l]]; B=lambda k:rip[IX[f'thumb_0{k}_{l}']]; t=(B(3)-B(1)).normalized(); ax=t.cross(n).normalized(); pn=n-t*n.dot(t); pn.normalize(); rng=np.random.RandomState(2); R=.0092
    def catena(x):
        q=Quaternion(n,x[0])@Quaternion(ax,x[1])@Quaternion(t,x[2]); p=B(1); Q=[]; O=[T.po+T.R@(p-h)]
        for k,a in ((1,0),(2,x[3]),(3,x[4])): q=q@Quaternion(ax,a); Q.append(q.copy()); L=(B(k+1)-B(k)) if k<3 else (B(3)-B(2))*.85; p=p+q@L; O.append(T.po+T.R@(p-h))
        return Q,O,(T.R@(q@ax.cross(t))).normalized()
    def costo(x):
        Q,O,pa=catena(x); o3=O[3]; sx=1 if l=='l' else -1; c=max(0,sx*o3.x-.038)**2+max(0,.012-sx*o3.x)**2+(o3.y-punta[1])**2+max(0,o3.z-.052)**2+max(0,-.02-o3.z)**2+3e-3*sum(max(0,-v)**2 for v in x[3:])      # sulla copertina dove gli viene comodo, mai piegato all'indietro
        
        for a,b in zip(O,O[1:]):
            for u in (0,.25,.5,.75,1):
                p=a.lerp(b,u); dx=max(abs(p.x)-.052,0); dy=max(p.y-.0115,-.0175-p.y,0); dz=max(abs(p.z)-.070,0); d=math.sqrt(dx*dx+dy*dy+dz*dz) if dx+dy+dz>0 else -min(.052-abs(p.x),.0115-p.y,p.y+.0175); c+=4*max(0,R-d)**2
        d3=(O[3]-O[2]).normalized(); c+=0 if qui is None else (o3.x-qui[0])**2+(o3.z-qui[1])**2; return c+3e-4*(1-d3.dot(Vector(verso).normalized()))+2e-5*(x[0]**2+x[1]**2+1.5*x[2]**2)+9e-5*sum((v-.30)**2 for v in x[3:])+1e-3*sum(max(0,-v-.15)**2+max(0,v-.8)**2 for v in x[3:])+1e-3*max(0,abs(x[2])-.9)**2+1e-3*sum(max(0,abs(v)-1.1)**2 for v in x[:2])
    best=None
    for g in range(6):
        x=rng.randn(5)*.5; c=costo(x); sg=.4
        for k in range(1800):
            y=x+rng.randn(5)*sg*(rng.rand(5)<.6); cy=costo(y)
            if cy<c: x,c=y,cy
            elif k%200==199: sg*=.65
        if best is None or c<best[0]: best=(c,x)
    Q,O,pa=catena(best[1]); T.q['thumb']=Q; print('pollice sopra: manca',round((O[3]-Vector(punta)).length*1000,1),'mm costo',round(best[0]*1e6,1),best[1].round(2),[tuple(round(v*1000) for v in o) for o in O])
CHIUSO=Tiene('l',(.128,.010,-.055),(-.60,-.55,.65),(-1.4,1,-.02),-.0175,(.060,-.0175,.030))      # chiuso, in una mano sola: il dorso sta nell'incavo fra pollice e indice, le dita unite sotto, il pollice disteso sulla copertina (polso e verso trovati con cerca_presa.py)
pollice_sopra(CHIUSO,'l',(.022,.0190,.035),(-.80,-.06,.55))
def chiude(Lp,Lq,ap,kp,lontana=0.,via=0.):      # la destra che chiude il diario: rotazione, polso, piega delle dita. kp: 0 aggancia il bordo libero, 1 distesa sopra la copertina
    cq=Lq@Quaternion((0,0,1),-2.75*ap); co=Lp+Lq@Vector((.0495,.008,0)); no=cq@Vector((0,1,0)); k=min(1,max(0,ap/.9)); R=misto([(k,verso('r',Lq@Vector((.93,-.22,.30)),Lq@Vector((-.22,-.97,.05)))),(1-k,verso('r',Lq@Vector((.80,-.10,.60)),Lq@Vector((-.06,-1,-.06))))]); cu=(.50*k+.30*(1-k))*(1-kp)+.10*kp
    bordo=co+cq@Vector((-.092,0,-.012))+no*.0105; sopra=co+cq@Vector((-.040,0,.036))+no*.0115; T=bordo.lerp(sopra,kp)+Lq@Vector((-.035,.050,-.02))*lontana+Lq@Vector((-.05,.045,-.03))*via
    return R,T-R@punta('r',cu),cu
def applica(P,l,q,k):
    h=P.D[IX['hand_'+l]].copy()
    for d,Q in q.items():
        for j in (1,2,3): i=IX[f'{d}_0{j}_{l}']; P.D[i]=P.D[i].slerp(h@Q[j-1],min(1,max(0,k)))
# ---------------------------------------------------------------- chiavi
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.fps=FPS; fr=lambda t:(t-T0)*FPS
def canale(n,K):      # K: [(t, valori…)] su un oggetto vuoto; curve morbide senza rimbalzi
    K=[K[0]]+[k for k in K[1:] if k[0]>T0]; o=bpy.data.objects.new(n,None); S.collection.objects.link(o); m=len(K[0][1])
    for c in range(0,m,3):
        w=bpy.data.objects.new(f'{n}.{c//3}',None) if c else o
        if c: S.collection.objects.link(w)
        for t,v in K: w.location=(list(v[c:c+3])+[0,0,0])[:3]; w.keyframe_insert('location',frame=fr(t))
    return n
def curve(o):
    a=o.animation_data.action
    try: return list(a.fcurves)
    except AttributeError: return [f for l in a.layers for st in l.strips for b in st.channelbags for f in b.fcurves]
CH={}
def leggi(n,t,m):
    r=[]; c=0
    while len(r)<m:
        k=n if c==0 else f'{n}.{c}'
        if k not in CH: CH[k]=sorted(curve(bpy.data.objects[k]),key=lambda f:f.array_index)
        r+=[f.evaluate(fr(t)) for f in CH[k]]; c+=1
    return r[:m]
# ---------------------------------------------------------------- pelle, prove, controllo delle braccia nel corpo
b64=lambda k,t:np.frombuffer(base64.b64decode(CO[k]),t); CO=json.load(open(LAV+'/corpo.json')); VV=b64('aP','<i2').reshape(-1,4)[:,:3]/16000.; JJ=b64('aJ','u1').reshape(-1,4).astype(int); WW=b64('aW','u1').reshape(-1,4)/255.; TR=b64('ix','<u2' if CO['ixt']=='Uint16Array' else '<u4').reshape(-1,3).astype(int); STOFFA={53:'upperarm_l',54:'upperarm_l',55:'lowerarm_l',56:'lowerarm_l',57:'thigh_l',58:'thigh_l',59:'upperarm_r',60:'upperarm_r',61:'lowerarm_r',62:'lowerarm_r',63:'thigh_r',64:'thigh_r'}; [JJ.__setitem__(JJ==k,IX[v]) for k,v in STOFFA.items()]      # i nodi della stoffa: maniche e gonnella seguono l'osso che le regge
NODI_=[]      # i nodi di torsione del gioco (web/src/vincoli.js): due per arto, 53-64. Sull'avambraccio la torsione della mano arriva a poco a poco: meta' a mezza via, tutta al polso
for l in 'lr': NODI_+=[(IX['upperarm_'+l],IX['lowerarm_'+l],IX['clavicle_'+l],0),(IX['lowerarm_'+l],IX['hand_'+l],IX['hand_'+l],1),(IX['thigh_'+l],IX['calf_'+l],IX['pelvis'],0)]
JN=b64('aJ','u1').reshape(-1,4).astype(int)
def nodi(D,J):      # rotazione e origine di ossa e nodi: 65 coppie
    R=[(D[i],i,J[i]) for i in range(NB)]
    for i,j,r,dopo in NODI_:
        ax=(rip[j]-rip[i]).normalized(); q=(D[i].inverted()@D[r]) if dopo else (D[r].inverted()@D[i]); sw=ax.rotation_difference(q@ax); a=torce_ax(sw.inverted()@q,ax)
        for m in (0,1): R.append(((D[i]@Quaternion(ax,a*(1 if m else .5))) if dopo else (D[r]@sw@Quaternion(ax,a*(.5 if m else 0))),i,J[i]))
    return R
def pelle(P):
    o=np.zeros_like(VV)
    for k,(q,i,j) in enumerate(nodi(P.D,P.giunti())):
        R=np.array(q.to_matrix()); w=((JN==k)*WW).sum(1); s=w>0
        if s.any(): o[s]+=((VV[s]-np.array(rip[i]))@R.T+np.array(j))*w[s,None]
    return o
DV={}      # la pelle di ogni dito, un campione, per sentire quando entra nel diario
_d0=JN[np.arange(len(JN)),WW.argmax(1)]; _ti=b64('aN','i1').reshape(-1,4)[:,3]
for l in 'lr':
    for d in ('index','middle','ring','pinky','thumb'): DV[d+l]=[(IX[f'{d}_0{k}_{l}'],[Vector(v) for v in VV[(_d0==IX[f'{d}_0{k}_{l}'])&(_ti==0)][::3]]) for k in (1,2,3)]
def dentro(p,ap): return min(.050-p.x,p.x+.050,(.0115 if ap<.05 else .006)-p.y,p.y+.0165,.069-p.z,p.z+.069)      # quanto un punto (in coordinate del diario) sta dentro i fogli e i piatti
def svuota(P,l,Lp,Lq,ap,salta=(),tieni=None,lim_=.0015):      # le dita che entrano nel diario si alzano attorno alla nocca, dalla parte dove gia' stanno, finche' la pelle appoggia. tieni: angoli gia' decisi
    J=P.giunti(); Li=Lq.inverted(); o={}
    if (J[IX['middle_01_'+l]]-Lp).length>.30 and tieni is None: return o
    for d in ('index','middle','ring','pinky','thumb'):
        if d in salta: o[d]=0.; continue
        i1=IX[f'{d}_01_{l}']; c=J[i1]; su=Lq@Vector((0,1 if (Li@(c-Lp)).y>-.004 or d=='thumb' else -1,0)); punta=J[IX[f'{d}_03_{l}']]-c; ax=punta.cross(su)
        if ax.length<1e-5: o[d]=0.; continue
        ax.normalize()
        if tieni is not None: a=tieni.get(d,0.)
        else:
            PT=[J[i]+P.D[i]@(v-rip[i])-c for i,V_ in DV[d+l] for v in V_]; f_=lambda a:max(dentro(Li@(c+Quaternion(ax,a)@v-Lp),ap) for v in PT); a=0.
            if f_(0)>lim_:
                a=next((x for x in np.arange(.04,1.0,.04) if f_(x)<=lim_),None)
                if a is None: a=0.
        o[d]=a
        if a: P.ruota(OSSA[i1],Quaternion(ax,a))
    return o
dom=JJ[np.arange(len(JJ)),WW.argmax(1)]; nd_=np.array(OSSA)[dom]
br={l:np.array([n.startswith(('hand_'+l,'lowerarm_'+l)) or (n.endswith('_'+l) and n.split('_')[0] in('index','middle','ring','pinky','thumb')) for n in nd_]) for l in 'lr'}; tr_=np.array([n in('pelvis','spine_01','spine_02','spine_03','thigh_l','thigh_r') for n in nd_])
def urti(v):
    r=[]; Vl=[Vector(a) for a in v]; Tt=BVHTree.FromPolygons(Vl,[tuple(map(int,f)) for f in TR[tr_[TR].all(1)]])
    for l in 'lr': r.append(len(BVHTree.FromPolygons(Vl,[tuple(map(int,f)) for f in TR[br[l][TR].all(1)]]).overlap(Tt)))
    return r
SALTA=lambda l,t:()      # quali dita non toccare (quelle che tengono la penna)
def esci(fotogramma,T0,T1,nome,VISTE={},da_ink=-9e9,muro_=True):      # prove (terzo argomento in poi) oppure il file per il gioco
    if len(ar)>2:
        C=lambda v:Vector((v[0],-v[2],v[1])); me=bpy.data.meshes.new('ragazzo'); me.from_pydata([C(v) for v in VV],[],[tuple(map(int,f)) for f in TR]); o=bpy.data.objects.new('ragazzo',me); S.collection.objects.link(o)
        def mat(n,c): m=bpy.data.materials.new(n); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(*c,1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8; return m
        ms={'hand':(.75,.45,.32),'arm':(.8,.8,.78),'torso':(.45,.05,.05),'gamba':(.10,.09,.10),'testa':(.5,.08,.07)}; L=list(ms); [me.materials.append(mat(k,ms[k])) for k in L]
        for p in me.polygons:
            n=nd_[p.vertices[0]]; p.use_smooth=True; p.material_index=L.index('hand' if n.startswith(('hand','index','middle','ring','pinky','thumb')) else 'arm' if 'arm' in n else 'gamba' if n[:4] in('thig','calf','foot','ball') else 'testa' if n in('head','neck_01') else 'torso')
        def scatola(n,a,b,c): m=bpy.data.meshes.new(n); m.from_pydata([C((x,y,z)) for x in(a[0],b[0]) for y in(a[1],b[1]) for z in(a[2],b[2])],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); q=bpy.data.objects.new(n,m); S.collection.objects.link(q); m.materials.append(mat(n,c)); return q
        corpo_=scatola('fogli',(-.0495,-.013,-.068),(.047,.008,.068),(.85,.8,.65)); cop=scatola('copertina',(-.101,-.001,-.070),(.0,.003,.070),(.45,.18,.07)); dietro=scatola('dietro',(-.052,-.017,-.070),(.050,-.013,.070),(.45,.18,.07)); pe=scatola('penna',(-.0018,0,-.0018),(.0018,.23,.0018),(.95,.95,.9)); muro=scatola('muro',(-2,0,-.42),(2,2.4,-.345),(.5,.42,.4)); muro.hide_render=not muro_
        def metti(o,p,q): M=Matrix(((1,0,0),(0,0,-1),(0,1,0))); R=M@q.to_matrix()@M.inverted(); o.matrix_world=Matrix.Translation(C(p))@R.to_4x4()
        w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.66,.75,1); su=bpy.data.lights.new('s','SUN'); su.energy=3; so=bpy.data.objects.new('s',su); S.collection.objects.link(so); so.rotation_euler=C((.6,.8,.7)).to_track_quat('Z','Y').to_euler()
        S.render.engine='CYCLES'; S.cycles.samples=6; S.cycles.use_denoising=False; S.render.resolution_x=360; S.render.resolution_y=400; cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co
        VI={'largo':((2.0,1.45,2.2),(.0,1.08,.02),36),'dorso':((-.20,1.70,.085),(.04,1.165,.29),19),'sotto':((.55,.95,.75),(.05,1.14,.27),26),'gazza':((2.35,1.98,1.75),(.1,1.05,.0),46),'fianco':((-1.2,1.35,.1),(-.10,1.05,.0),30),'gioco':((-.20,1.70,.085),(.02,1.165,.275),13),'mano':((-.12,1.36,.62),(-.0,1.15,.27),26),'sopra':((-.02,1.62,.10),(.0,1.15,.27),24),'davanti':((1.15,1.55,1.45),(.02,1.22,.12),38),'spalla':((-.20,1.70,.02),(.03,1.13,.27),40),'destra':((-1.3,1.45,.95),(.02,1.22,.12),38),'sinistra':((1.6,1.4,.25),(.02,1.22,.15),36)}; VI.update(VISTE)
        for i,t in enumerate(map(float,ar[3].split(','))):
            P,(Lp,Lq,ap),(np_,nd),u=fotogramma(t); print('svuota',[{k:round(v,2) for k,v in svuota(P,l,Lp,Lq,ap,SALTA(l,t)).items() if v} for l in 'lr']); v=pelle(P)
            for k,q in enumerate(me.vertices): q.co=C(v[k])
            me.update(); print('T',t,'urti',urti(v),'non arriva di',round(P.corto*1000),'mm'); metti(corpo_,Lp,Lq); metti(dietro,Lp,Lq); metti(cop,Lp+Lq@Vector((.0495,.008,0)),Lq@Quaternion((0,0,1),-2.75*ap)); metti(pe,np_,Vector((0,1,0)).rotation_difference(nd))
            for vi in ar[4].split(','): c0,l0,f0=VI[vi]; cam.angle=math.radians(f0); co.location=C(c0); co.rotation_euler=(C(c0)-C(l0)).to_track_quat('Z','Y').to_euler(); S.render.filepath=ar[2].replace('.png',f'_{i:02d}_{vi}.png'); bpy.ops.render.render(write_still=True)
    else:
        n=int(round((T1-T0)*FPS))+1; Q=[]; Pz=[]; X=[]; W=[]; prev=None
        FQ=[fotogramma(T0+i/FPS) for i in range(n)]; SV={}
        for l in 'lr':      # prima si misura ogni fotogramma, poi si tiene il piu' alto fra i vicini e si smussa: niente dita che saltano
            A=np.zeros((n,5))
            for i,(P,(Lp,Lq,ap),_,_) in enumerate(FQ): o=svuota(Posa(P.D,P.p),l,Lp,Lq,ap,SALTA(l,T0+i/FPS)); A[i]=[o.get(d,0) for d in ('index','middle','ring','pinky','thumb')]
            A=np.stack([A[max(0,i-3):i+4].max(0) for i in range(n)]); k_=np.exp(-(np.arange(-6,7)/2.2)**2); k_/=k_.sum(); A=np.stack([np.convolve(np.pad(A[:,c],6,mode='edge'),k_,'valid') for c in range(5)],1); SV[l]=A
        for i in range(n):
            t=T0+i/FPS; P,(Lp,Lq,ap),(np_,nd),u=FQ[i]; q=[]; [svuota(P,l,Lp,Lq,ap,tieni=dict(zip(('index','middle','ring','pinky','thumb'),SV[l][i]))) for l in 'lr' if SV[l][i].max()>1e-3]
            for k in range(NB):
                a=P.D[k].normalized(); 
                if prev and a.dot(prev[k])<0: a.negate()
                q.append(a)
            prev=q; Q.append([[a.x,a.y,a.z,a.w] for a in q]); Pz.append(list(P.p)); X.append([*Lp,Lq.x,Lq.y,Lq.z,Lq.w,ap,*np_,*nd,u if t>da_ink else 0])
            if i%6==0: W.append((round(t,2),*urti(pelle(P))))
            pass
        h=json.dumps({'n':n,'nb':NB,'fps':FPS,'t0':T0,'px':15}).encode(); h+=b' '*(-len(h)%4)
        open(ar[1],'wb').write(struct.pack('<I',len(h))+h+np.round(np.array(Pz)*8000).astype('<f4').tobytes()+np.array(X,'<f4').tobytes()+np.round(np.array(Q)*32767).astype('<i2').tobytes())
        bpy.ops.wm.save_as_mainfile(filepath=LAV+'/'+nome+'.blend'); print('fotogrammi',n,os.path.getsize(ar[1])); print('URTI',[w for w in W if w[1]+w[2]>0]); print('TORSIONE chiesta oltre il limite, gradi',{k:round(v*57.3) for k,v in FUORI.items()})
