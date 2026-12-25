# Corpi e vesti del 1525. Si lancia dentro Blender, con l'estensione MPFB (MakeHuman): corpi CC0, vesti costruite qui sopra la forma del corpo.
# blender -b -P corpi.py -- LAV [nomi...]
import bpy, bmesh, sys, os, json, math, glob, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
arg=sys.argv[sys.argv.index('--')+1:]; LAV=arg[0]; QUI=os.path.dirname(os.path.abspath(__file__)); MH=LAV+'/../mh/'
exec(open(QUI+'/tipi.py').read())
OSSA=[o['n'] for o in json.load(open(LAV+'/scheletri.json'))['uomo']['ossa']]; IX={n:i for i,n in enumerate(OSSA)}
PELLE,OCCHI,CAPELLI,PELI,A,B,C_,CUOIO,LINO,METALLO,PAGLIA,CORDA,VELO,GREMB=range(14)      # che cosa e': decide colore e materia
rng=np.random.default_rng(3); TESTA={'eroe':5600}
def nrm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
_T=rng.random((32,32,32))
def rumore(p):
    p=np.asarray(p); i=np.floor(p).astype(int); f=p-i; f=f*f*(3-2*f); o=0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1): o=o+_T[(i[:,0]+a)&31,(i[:,1]+b)&31,(i[:,2]+c)&31]*np.where(a,f[:,0],1-f[:,0])*np.where(b,f[:,1],1-f[:,1])*np.where(c,f[:,2],1-f[:,2])
    return o*2-1
class Pezzo:      # posizioni, facce (liste), uv per angolo, pesi, tipo, strato di immagine
    def __init__(s,V,F,W,tipo,uv=None,strato=0,nome=''): s.V=np.asarray(V,float); s.F=[list(map(int,f)) for f in F]; s.W=W; s.tipo=tipo; s.uv=uv; s.strato=strato; s.nome=nome
    def normali(s):
        N=np.zeros_like(s.V)
        for f in s.F: 
            a=s.V[f]; n=np.zeros(3)
            for k in range(1,len(f)-1): n+=np.cross(a[k]-a[0],a[k+1]-a[0])
            N[f]+=n
        return nrm(N)
    def vicini(s):
        e=set()
        for f in s.F:
            for a,b in zip(f,f[1:]+f[:1]): e.add((min(a,b),max(a,b)))
        return np.array(sorted(e))
    def liscia(s,n,k=.5,fissi=None):
        E=s.vicini(); c=np.zeros(len(s.V)); np.add.at(c,E[:,0],1); np.add.at(c,E[:,1],1); c=np.maximum(c,1)[:,None]
        for _ in range(n):
            q=np.zeros_like(s.V); np.add.at(q,E[:,0],s.V[E[:,1]]); np.add.at(q,E[:,1],s.V[E[:,0]]); m=s.V+(q/c-s.V)*k
            s.V=m if fissi is None else np.where(fissi[:,None],s.V,m)
        return s
    def tieni(s,ok):      # solo le facce con tutti i vertici buoni
        s.F=[(f) for f in s.F if all(ok[i] for i in f)] if s.uv is None else s._ftieni(ok); us=np.unique([i for f in s.F for i in f]).astype(int); m=-np.ones(len(s.V),int); m[us]=range(len(us)); s.F=[[int(m[i]) for i in f] for f in s.F]; s.V=s.V[us]; s.W=s.W[us]; s.us=us; return s
    def ritaglia(s,t):      # l'orlo di un ritaglio scorre fin sulla linea del taglio (t=0): tagliando a facce intere restava a denti
        X=np.zeros_like(s.V); Wn=np.zeros_like(s.W); c=np.zeros(len(s.V)); E=s.vicini(); E=np.vstack([E,E[:,::-1]]); E=E[(t[E[:,0]]>0)&(t[E[:,1]]<=0)]
        k=(t[E[:,1]]/(t[E[:,1]]-t[E[:,0]]))[:,None]; np.add.at(X,E[:,0],s.V[E[:,1]]*(1-k)+s.V[E[:,0]]*k); np.add.at(Wn,E[:,0],s.W[E[:,1]]*(1-k)+s.W[E[:,0]]*k); np.add.at(c,E[:,0],1); m=c>0
        s.V[m]=X[m]/c[m,None]; s.W[m]=Wn[m]/c[m,None]; t[m]=0
    def _ftieni(s,ok): k=[j for j,f in enumerate(s.F) if all(ok[i] for i in f)]; s.uv=[s.uv[j] for j in k]; return [s.F[j] for j in k]
    def dividi(s):
        me=bpy.data.meshes.new('d'); me.from_pydata([tuple(v) for v in s.V],[],s.F); bm=bmesh.new(); bm.from_mesh(me); L=bm.verts.layers.deform.verify()
        for v,w in zip(bm.verts,s.W):
            for k in np.nonzero(w>.004)[0]: v[L][int(k)]=float(w[k])
        bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=1,use_grid_fill=True,smooth=.7); bm.verts.ensure_lookup_table()
        s.V=np.array([v.co[:] for v in bm.verts]); W=np.zeros((len(s.V),len(OSSA)))
        for i,v in enumerate(bm.verts):
            for k,w in v[L].items(): W[i,k]=w
        s.W=W/np.maximum(W.sum(1,keepdims=True),1e-6); bm.verts.index_update(); s.F=[[v.index for v in f.verts] for f in bm.faces]; bm.free(); bpy.data.meshes.remove(me); return s
class Persona:
    def __init__(s,nome,q):
        s.nome,s.q=nome,q; bpy.ops.wm.read_homefile(use_empty=True); d=TargetService.get_default_macro_info_dict(); d.update(q['corpo']); d['race']={'asian':q.get('as',0.),'caucasian':1-q.get('as',0.),'african':0.}
        b=HumanService.create_human(macro_detail_dict=d,scale=.1,feet_on_ground=True)
        from bl_ext.user_default.mpfb.services.locationservice import LocationService
        for t,w in [(l+k[3:],v) if k.startswith('lr-') else (k,v) for k,v in q.get('viso',{}).items() for l in (('l-','r-') if k.startswith('lr-') else ('',))]:
            L=glob.glob(LocationService.get_mpfb_data('targets')+f'/**/{t}.target.gz',recursive=True)
            if L: TargetService.load_target(b,L[0],weight=w)
            else: print('viso mancante',t)
        TargetService.bake_targets(b); s.rig=HumanService.add_builtin_rig(b,'game_engine'); s.b=b; bpy.context.view_layer.update(); s.P=[]
        s.V=np.array([v.co[:] for v in b.data.vertices])[:,[0,2,1]]*[1,1,-1]; s.V[:,1]-=s.V[:13380,1].min(); s.W=s.pesi(b); s.H=s.V[:13380,1].max()
        uv=b.data.uv_layers[0].data; s.F=[]; s.U=[]
        for p in b.data.polygons: s.F.append(list(p.vertices)); s.U.append([tuple(uv[i].uv) for i in p.loop_indices])
        s.j={o.name:np.array([o.head_local[0],o.head_local[2],-o.head_local[1]]) for o in s.rig.data.bones}
        if d.get('gender',0)>.5 and d.get('age',1)>.3:      # petto d'uomo: la stoffa cade dritta dal torace alla cintura, i pettorali non devono gonfiarla
            V=s.V; c=s.asse[1]; y1=s.j['spine_01'][1]; m=(np.abs(V[:,1]-y1-.05)<.03)&(np.abs(V[:,0])<.09); vita=(V[m][:,2]-c).max(); lim=vita*.90; dz=V[:,2]-c; k=ss(y1+.03,y1+.13,V[:,1])*(1-ss(s.j['clavicle_l'][1]-.06,s.j['clavicle_l'][1]+.03,V[:,1]))*(np.abs(V[:,0])<.24)*(s.w(s.W,'upperarm','lowerarm','hand')<.6); ecc=np.maximum(0,dz-lim*(1-(V[:,0]/.30)**2)); V[:,2]-=ecc*.72*k; print(' petto',round(dz[(np.abs(V[:,0])<.14)&(k>.8)].max(),3),'vita',round(vita,3))
    def pesi(s,o):
        g={v.index:v.name for v in o.vertex_groups}; W=np.zeros((len(o.data.vertices),len(OSSA)))
        for i,v in enumerate(o.data.vertices):
            for e in v.groups:
                k=IX.get(g[e.group]); 
                if k is not None: W[i,k]=e.weight
        t=W.sum(1,keepdims=True); return np.where(t>1e-5,W/np.maximum(t,1e-6),np.eye(len(OSSA))[IX['spine_03']])
    def base(s,a,b,tipo,uv=False,strato=0):
        k=[j for j,f in enumerate(s.F) if all(a<=i<=b for i in f)]; p=Pezzo(s.V[a:b+1].copy(),[[i-a for i in s.F[j]] for j in k],s.W[a:b+1].copy(),tipo,[s.U[j] for j in k] if uv else None,strato); return p
    def mh(s,file,tipo,strato=0,kind='Clothes'):
        o=HumanService.add_mhclo_asset(file,s.b,asset_type=kind,subdiv_levels=0,material_type='MAKESKIN'); me=o.data; V=np.array([v.co[:] for v in me.vertices])[:,[0,2,1]]*[1,1,-1]; uv=me.uv_layers[0].data
        p=Pezzo(V,[list(f.vertices) for f in me.polygons],s.pesi(o),tipo,[[tuple(uv[i].uv) for i in f.loop_indices] for f in me.polygons],strato,os.path.basename(file)); s.P.append(p); return p
    def w(s,W,*n): return W[:,[i for i,o in enumerate(OSSA) if any(o.startswith(x) for x in n)]].sum(1)
    def braccio(s,V):      # quanto si e' lungo il braccio: 0 spalla, 1 polso
        t=np.zeros(len(V))
        for l,sg in (('l',1),('r',-1)):
            a,g,p=s.j['upperarm_'+l],s.j['lowerarm_'+l],s.j['hand_'+l]; L1=np.linalg.norm(g-a); L2=np.linalg.norm(p-g); t1=((V-a)@(g-a))/L1; t2=((V-g)@(p-g))/L2; q=np.where(t2>0,L1+t2,np.minimum(t1,L1)); t=np.where(V[:,0]*sg>0,q/(L1+L2),t)
        return t
    # ---- veste aderente alla forma: busto e maniche dalla calzamaglia di MakeHuman, allargata, lisciata e segnata dalle pieghe
    def busto(s,tipo,off=.014,manica=1.,man_off=None,collo=.0,fondo=None,polso=None,rughe=.006,scollo=0,strato=0,liscio=10,tetto=None,sotto=None,gonfio=(.07,.24)):
        p=s.base(15328,18001,tipo); p.dividi(); a=s.w(p.W,'upperarm','lowerarm','hand'); br=s.braccio(p.V); fondo=s.j['pelvis'][1]-.02 if fondo is None else fondo; y,z,x=p.V[:,1],p.V[:,2],p.V[:,0]
        ny=s.j['neck_01'][1]; ok=np.where(a>.5,br<manica,y>fondo); taglia=y-ny-collo if collo>=0 else np.minimum(y-ny-collo,.084-collo*.35-np.hypot(x,(z-s.j['neck_01'][2])*.9)); taglia=np.where(a>.5,-1.,taglia)      # scollato: si apre attorno al collo e la spalla resta coperta
        if scollo: taglia=np.maximum(taglia,np.min([(.5-a)*.2,y-(ny-scollo+np.abs(x)*.5+6.*np.maximum(0,np.abs(x)-.070)**2/.105),z+.02,.092-np.abs(x)],0))
        if sotto is not None: ok&=~((y>sotto)&((a<.5)|(br<.045)))
        if tetto is not None: ok&=(y<tetto)&(a<.5)
        if manica<.09: taglia=np.maximum(taglia,np.minimum((a-.10)*.12,np.abs(x)-abs(s.j['upperarm_l'][0])+.016))      # senza maniche: il giro taglia dentro la spalla, altrimenti il bordo segue il braccio e si apre ad ala
        N=p.normali(); V0=p.V.copy(); mo=off if man_off is None else man_off; k=ss(.12,.4,a)*ss(*gonfio,br); o=off*(1-k)+mo*k
        if polso is not None: o=np.where((a>.5)&(br>.6),o*(1-ss(manica-.10,manica-.01,br))+polso*ss(manica-.10,manica-.01,br),o)
        p.V=p.V+N*o[:,None]; p.liscia(liscio,.5); d=((p.V-V0)*N).sum(1); p.V+=N*np.maximum(o*.75-d,0)[:,None]
        q=np.where(a>.5,1.,0.); fr=rumore(np.stack([br*46*q+y*22*(1-q),x*9,z*9],1))*.62+rumore(np.stack([br*88*q+y*40*(1-q)+x*11,x*19,z*19+5],1))*.45; am=1.5*rughe*(np.where(q>0,.38,.38 if tipo!=LINO else .1)+.9*q*(np.exp(-((br-.53)/.13)**2)+.6*ss(.75,1,br))+(.5 if tipo!=LINO else .1)*(1-q)*np.exp(-((y-s.j['spine_01'][1])/.07)**2)+.4*np.exp(-((br-.05)/.1)**2)*q)
        p.V+=N*(fr*am)[:,None]; p.strato=strato; p.ritaglia(taglia); p.tieni(ok&(taglia<=0))
        if manica<.09:      # i ritagli staccati fra scollo e giro della manica si buttano
            g=list(range(len(p.V)))
            def capo(i):
                while g[i]!=i: g[i]=g[g[i]]; i=g[i]
                return i
            for f in p.F:
                for i in f[1:]: g[capo(i)]=capo(f[0])
            c=np.array([capo(i) for i in range(len(p.V))]); k,n=np.unique(c,return_counts=True); p.tieni(np.isin(c,k[n>=n.max()*.2]))
        s.orlo(p); p.busto=1; p.manica=manica; s.P.append(p); return p
    def orlo(s,p,sp=.007,leviga=True):      # spessore del bordo: la stoffa gira all'interno
        E={}
        for f in p.F:
            for a,b in zip(f,f[1:]+f[:1]): E[(a,b)]=1
        bo=[(a,b) for a,b in E if (b,a) not in E]; 
        if not bo: return
        nb={}
        for a,b in bo: nb.setdefault(a,[]).append(b); nb.setdefault(b,[]).append(a)
        for _ in range(12 if leviga else 0):
            q={i:.5*p.V[i]+.5*np.mean([p.V[j] for j in l],0) for i,l in nb.items()}
            for i,x in q.items(): p.V[i]=x
        N=p.normali(); v=sorted({i for e in bo for i in e}); m={i:len(p.V)+k for k,i in enumerate(v)}; vic={}
        for a,b in bo: vic.setdefault(a,[]).append(b); vic.setdefault(b,[]).append(a)
        P2=p.V[v]-N[v]*sp; p.V=np.vstack([p.V,P2]); p.W=np.vstack([p.W,p.W[v]]); p.F+=[[b,a,m[a],m[b]] for a,b in bo]
        if p.uv is not None: p.uv+=[[(0,0)]*4 for _ in bo]
    def calze(s,tipo,alto=None,basso=0.,off=.0035,rughe=.0015,liscio=2,piede=True):
        p=s.base(15328,18001,tipo); p.dividi(); a=s.w(p.W,'upperarm','lowerarm','hand','clavicle'); y=p.V[:,1]; alto=s.j['pelvis'][1]+.10 if alto is None else alto; ok=(a<.2)&(y<alto)&(y>basso); N=p.normali(); kn=s.j['calf_l'][1]; V0=p.V.copy(); p.V=p.V+N*off; p.liscia(liscio); d=((p.V-V0)*N).sum(1); p.V+=N*np.maximum(off*.8-d,0)[:,None]
        r=rumore(np.stack([y*60,p.V[:,0]*14,p.V[:,2]*14],1)); p.V+=N*(r*rughe*(1+2.2*np.exp(-((y-kn)/.05)**2)+2.5*np.exp(-((y-.10)/.05)**2)))[:,None]; p.tieni(ok); 
        if off>.006: s.orlo(p)
        p.calza=1; s.P.append(p); return p
    def profilo(s,y,n,ampio=.02,gambe=True):      # quanto sporge il corpo attorno all'asse, alla quota y
        V=s.V[15328:18002]; W=s.W[15328:18002]; m=(np.abs(V[:,1]-y)<ampio)&(s.w(W,'upperarm','lowerarm','hand')<.2); c=s.asse; d=V[m][:,[0,2]]-c; th=np.arange(n)*2*math.pi/n; u=np.stack([np.sin(th),np.cos(th)],1); return (d@u.T).max(0) if m.any() else np.full(n,.12)
    @property
    def asse(s): return np.array([0.,s.j['pelvis'][2]*.5+s.j['spine_01'][2]*.5])
    # ---- gonne e falde: anelli attorno alla vita, con pieghe a cannone che si aprono verso l'orlo
    def gonna(s,tipo,alto,basso,orlo_r,off=.012,pieghe=20,amp=.03,n=132,m=22,settore=None,gambe=.75,seme=1,spacco=0,strato=0):
        if not settore and basso<.5: s.lungo=min(getattr(s,'lungo',9),basso)
        la=.21 if basso<.5 else .12; gambe=min(gambe,.62) if basso<.5 else gambe      # la gonna lunga e' un telo solo: non si divide fra le gambe
        r=np.random.default_rng(seme); th=np.arange(n)*2*math.pi/n; R0=s.profilo(alto,n)+off; ph=th+sum(.10/k*np.sin(k*th+r.random()*6.28) for k in (2,3,5)); fold=np.cos(ph*pieghe+r.random()*6.28); mod=.65+.35*np.sin(th*3+r.random()*6)*np.sin(th*5+r.random()*6); V=[]; W=[]; c=s.asse; pr=None; ky=s.j['calf_l'][1]; hy=s.j['thigh_l'][1]
        for i in range(m+1):
            t=i/m; y=alto+(basso-alto)*t; body=s.profilo(max(y,ky*.6),n)+off; body=np.maximum.reduce([body,np.roll(body,2),np.roll(body,-2)]) if t>.1 else body; dr=orlo_r*(t**.85); R=np.maximum(R0*(1-.0*t)+dr,body); R=R if pr is None else np.maximum(R,pr*.985); pr=R; a=amp*ss(0,.5,t)*(.55+.45*t)+.0035; f=fold*mod+.25*np.sin(ph*pieghe*2.1+3*t+seme); R=R+a*f; yy=y+(.007*np.sin(th*3+seme)+.002*fold)*t
            P=np.stack([c[0]+R*np.sin(th),np.broadcast_to(yy,n),c[1]+R*np.cos(th)],1); V.append(P); w=np.zeros((n,len(OSSA))); k=gambe*ss(alto-.02,hy-.30,np.full(n,y)); sd=ss(-la,la,P[:,0]); g=ss(ky+.12,ky-.22,np.full(n,y))*.6
            sp=ss(hy+.05,alto,np.full(n,y)); w[:,IX['spine_01']]=(1-k)*sp; w[:,IX['pelvis']]=(1-k)*(1-sp)
            for l,q in (('l',sd),('r',1-sd)): w[:,IX['thigh_'+l]]=k*q*(1-g); w[:,IX['calf_'+l]]=k*q*g
            W.append(w)
        s.ult=(np.array(V),np.array(W),n,m); V=np.vstack(V); W=np.vstack(W); F=[[i*n+k,(i+1)*n+k,(i+1)*n+(k+1)%n,i*n+(k+1)%n] for i in range(m) for k in range(n)]
        if settore: 
            q=lambda k:abs((th[k%n]+math.pi)%(2*math.pi)-math.pi)<settore; F=[f for f in F if all(q(v%n) for v in f)]
        if spacco: F=[f for f in F if not (min(f)//n>=m*spacco and all(abs((th[v%n]+math.pi)%(2*math.pi)-math.pi)<.10 for v in f))]
        p=Pezzo(V,F,W,tipo,None,strato); us=np.zeros(len(V),bool); us[[i for f in F for i in f]]=1; p.tieni(us); s.orlo(p,.01,False); s.P.append(p); return p
    def grembiule(s,tipo,settore,basso,off=.020):      # segue la gonna che ha sotto
        V,W,n,m=s.ult; c=s.asse; th=(np.arange(n)*2*math.pi/n+math.pi)%(2*math.pi)-math.pi; k=np.argsort(th); k=k[np.abs(th[k])<settore]; r=[i for i in range(m+1) if V[i][:,1].mean()>basso-.02]; G=V[r][:,k].copy(); R=np.hypot(G[...,0]-c[0],G[...,2]-c[1]); 
        R=np.maximum.reduce([np.roll(R,i,1) if i else R for i in (-3,-2,-1,0,1,2,3)]); R=np.apply_along_axis(lambda a:np.convolve(np.pad(a,3,'edge'),np.ones(7)/7,'valid'),1,R)
        a=th[k][None]; R=R+off; G[...,0]=c[0]+R*np.sin(a); G[...,2]=c[1]+R*np.cos(a); nr,nk=G.shape[:2]; p=Pezzo(G.reshape(-1,3),[[i*nk+j,(i+1)*nk+j,(i+1)*nk+j+1,i*nk+j+1] for i in range(nr-1) for j in range(nk-1)],W[r][:,k].reshape(-1,W.shape[2]),tipo); s.orlo(p,.006,False); s.P.append(p); return p
    def cintura(s,tipo,y,h=.035,off=.02,n=64):
        R=s.profilo(y,n,.03)+off; th=np.arange(n)*2*math.pi/n; c=s.asse; V=[]; 
        for dy,dr in ((h/2,-.006),(h/2,.004),(0,.006),(-h/2,.004),(-h/2,-.006)): V.append(np.stack([c[0]+(R+dr)*np.sin(th),np.full(n,y+dy),c[1]+(R+dr)*np.cos(th)],1))
        W=np.zeros((5*n,len(OSSA))); W[:,IX['spine_01']]=.6; W[:,IX['pelvis']]=.4; s.P.append(Pezzo(np.vstack(V),[[i*n+k,(i+1)*n+k,(i+1)*n+(k+1)%n,i*n+(k+1)%n] for i in range(4) for k in range(n)],W,tipo)); return s.P[-1]
    def scarpe(s,tipo,alto=.085,sp=.007,punta=.012):
        for l,sg in (('l',1),('r',-1)):
            m=(s.w(s.W[:13380],'foot_'+l,'ball_'+l)>.5)&(s.V[:13380,1]<alto+.02); Q=s.V[:13380][m]; hl=s.j['foot_'+l]; bl=s.j['ball_'+l]; ax=nrm((bl-hl)*[1,0,1]); la=np.array([ax[2],0,-ax[0]]); t=(Q-hl)@ax; u=(Q-hl)@la; t0,t1=t.min()-sp,t.max()+punta; ns,na=18,20; V=[]; tt=t0+(t1-t0)*(.5-.5*np.cos(np.linspace(0,math.pi,ns))); W=np.zeros((ns*na,len(OSSA)))
            hw=[];tp=[];cu=[]
            for q in tt:
                k=np.abs(t-q)<.016; k=k if k.sum()>3 else np.abs(t-q)<.03; hw.append((u[k].max()-u[k].min())/2+sp); cu.append((u[k].max()+u[k].min())/2); tp.append(min(Q[k,1].max()+sp,alto))
            hw,tp,cu=[np.convolve(np.pad(np.array(z),2,'edge'),[.1,.2,.4,.2,.1],'valid') for z in (hw,tp,cu)]; e=np.sqrt(np.clip(1-np.maximum(0,(tt-(t1-.05))/.05)**2.6,0.02,1))*np.sqrt(np.clip(1-np.maximum(0,((t0+.03)-tt)/.03)**2.6,.05,1))
            for i,q in enumerate(tt):
                an=np.linspace(0,2*math.pi,na,endpoint=False); cx=np.sign(np.cos(an))*np.abs(np.cos(an))**.75*hw[i]*e[i]; hy=np.where(np.sin(an)>0,np.abs(np.sin(an))**.8*(tp[i]*(.55+.45*e[i])-.012)+.012,.012-np.abs(np.sin(an))**.35*.012); V.append(hl*[1,0,1]+ax*q+la*(cu[i]+cx)[:,None]+np.array([0,1,0])*hy[:,None]); k=ss(-.02,.03,q-(bl-hl)@ax); W[i*na:(i+1)*na,IX['ball_'+l]]=k; W[i*na:(i+1)*na,IX['foot_'+l]]=1-k
            F=[[i*na+k,i*na+(k+1)%na,(i+1)*na+(k+1)%na,(i+1)*na+k] for i in range(ns-1) for k in range(na)]+[list(range(na))[::-1],[(ns-1)*na+k for k in range(na)]]; s.P.append(Pezzo(np.vstack(V),F,W,tipo))
    def gira(s,prof,tipo,centro,inc=0.,n=48,schiaccia=(1,1),onda=0,osso='head',seme=2):      # copricapi: un profilo (raggio, quota) che gira
        r=np.random.default_rng(seme); th=np.arange(n)*2*math.pi/n; V=[]
        for k,(R,y) in enumerate(prof): q=R*(1+onda*np.sin(th*5+k*.7+seme)*min(1,k/3)+onda*.7*np.sin(th*11+k+seme)); V.append(np.stack([q*np.sin(th)*schiaccia[0],np.full(n,y)+onda*.05*np.sin(th*3+seme),q*np.cos(th)*schiaccia[1]],1))
        V=np.vstack(V); c,sn=math.cos(inc),math.sin(inc); V=np.stack([V[:,0],V[:,1]*c-V[:,2]*sn,V[:,1]*sn+V[:,2]*c],1)+centro; m=len(prof); W=np.zeros((len(V),len(OSSA))); W[:,IX[osso]]=1
        F=[[i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k] for i in range(m-1) for k in range(n)]; s.P.append(Pezzo(V,F,W,tipo)); return s.P[-1]
    def cranio(s):
        V=s.V[:13380]; hw=s.w(s.W[:13380],'head'); top=V[hw>.8]; Y=top[:,1].max(); br=Y-.095; m=top[np.abs(top[:,1]-br)<.012]; c=np.array([0,br,(m[:,2].max()+m[:,2].min())/2]); return c,(m[:,0].max()-m[:,0].min())/2,(m[:,2].max()-m[:,2].min())/2,Y
    def velo(s,tipo,basso,off=.012,pieghe=.010,viso=.95,n=96,m=30):      # telo sul capo, aperto sul volto, che scende sul collo e sulle spalle
        B=np.vstack([s.V[:13380]]+[q.V for q in s.P if q.tipo not in(CORDA,CUOIO)]); W0=np.vstack([s.W[:13380]]+[q.W for q in s.P if q.tipo not in(CORDA,CUOIO)]); B0=s.V[:13380]; Bv=np.vstack([s.V[:13380]]+[q.V for q in s.P if q.tipo not in(CORDA,CUOIO,CAPELLI)]); W0=np.vstack([s.W[:13380]]+[q.W for q in s.P if q.tipo not in(CORDA,CUOIO,CAPELLI)]); B=Bv[s.w(W0,'upperarm','lowerarm','hand','clavicle')<.35]; c0,rx,rz,Y=s.cranio(); Y=Y+.012; c=np.array([0,c0[2]-.012]); th=(np.arange(n+1)/n*2-1)*math.pi; u=np.stack([np.sin(th),np.cos(th)],1); V=[];W=[];br=c0[1]+.012; pr=None; hy=s.j['head'][1]
        for i in range(m+1):
            t=i/m; y=br+(Y+off-br)*math.cos(t/.35*math.pi/2) if t<.35 else br+(basso-br)*(t-.35)/.65; k=np.abs(B[:,1]-y)<.016; d=B[k][:,[0,2]]-c; R=(d@u.T).max(0)+off if k.any() else np.full(n+1,.004); 
            if t<.35: q=np.abs(B0[:,1]-br)<.02; R=((B0[q][:,[0,2]]-c)@u.T).max(0)+off+.004; R=np.maximum(R*math.sin(t/.35*math.pi/2)**.9,.004)
            R=np.convolve(np.pad(R,4,'wrap'),np.ones(9)/9,'valid'); R=R if pr is None else np.maximum(R,pr*(.975 if y>hy else .985)); pr=R; k=ss(br-.02,basso,y); R=R+k*pieghe*(np.sin(th*11+1.3*np.sin(th*3))+.5*np.sin(th*19))
            a=th.copy(); ap=viso*ss(br+.056,br-.030,y)**.8*(1-.55*ss(hy-.02,basso,y)); g=math.pi-ap; a=np.where(th>=0,math.pi-(math.pi-th)*g/math.pi,-math.pi+(th+math.pi)*g/math.pi); R=np.interp(a,th,R); V.append(np.stack([c[0]+R*np.sin(a),np.full(n+1,y),c[1]+R*np.cos(a)],1)); h=ss(hy-.13,hy-.02,y); w=np.zeros((n+1,len(OSSA))); w[:,IX['head']]=h; w[:,IX['spine_03']]=1-h; W.append(w)
        H=n//2; F=[]      # la fessura e' davanti, a meta' del giro: sotto la fronte non si chiude
        for i in range(m):
            for k in range(n):
                if k in (H-1,H) and V[i+1][0,1]<br+.046: continue
                j=0 if k==n-1 else k+1; F.append([i*(n+1)+k,(i+1)*(n+1)+k,(i+1)*(n+1)+j,i*(n+1)+j])      # dietro si richiude: senza, il telo aveva uno spacco
        p=Pezzo(np.vstack(V),F,np.vstack(W),tipo); us=np.zeros(len(p.V),bool); us[[i for f in F for i in f]]=1; p.tieni(us); s.orlo(p,.005); s.P.append(p); return p
    def scuffia(s,tipo,off=.006,sacca=.016,orlo=80.,bordo=None,n=60,m=16):      # cuffia di tela aderente: segue il capo di ciascuna, lascia fuori l'attaccatura dei capelli e si gonfia un poco sulla nuca, dove raccoglie la treccia
        c0,rx,rz,Y=s.cranio(); c=c0+[0,.004,-.006]; p=nrm(np.array([0,.70,-.72])); g=nrm(np.array([0,.72,.70])); l=np.array([1.,0,0]); hw=s.w(s.W[:13380],'head'); T=s.V[:13380][hw>.6]-c
        for q in s.P:
            if q.tipo==CAPELLI: h=q.V-c; k=(h@p)/np.linalg.norm(h,axis=1)>math.cos(math.radians(orlo)); T=np.vstack([T,h[k&(np.linalg.norm(h,axis=1)<max(rx,rz)*1.16)]])
        L=np.linalg.norm(T,axis=1); D=T/L[:,None]; ph=np.arange(n)*2*math.pi/n; th=np.radians(orlo)*(np.arange(m+1)/m)**.92; R=np.zeros((m+1,n)); U=np.zeros((m+1,n,3))
        for i in range(m+1):      # davanti (ph=0) l'orlo scende un poco verso la fronte, ai lati sta dietro le orecchie
            t=th[i]*(1+.10*np.cos(ph)*(i/m)-.05*np.cos(2*ph)*(i/m)); U[i]=np.cos(t)[:,None]*p+np.sin(t)[:,None]*(np.cos(ph)[:,None]*g+np.sin(ph)[:,None]*l)
            for k in range(n): v=D@U[i,k]>math.cos(.13); R[i,k]=np.quantile(L[v],.93) if v.sum()>3 else rz
        for _ in range(5): q=np.pad(R,((1,1),(0,0)),'edge'); R=.5*R+.125*(q[2:]+q[:-2]+np.roll(R,1,1)+np.roll(R,-1,1))
        t=np.arange(m+1)[:,None]/m; giu=np.clip(-np.cos(ph),0,1)[None]; R=R+off+sacca*np.sin(math.pi*np.clip(t*1.02,0,1))**1.3*giu**.8*(t>.1)+.0032*np.sin(ph*17+1.7*np.sin(ph*3))[None]*ss(.35,.80,t)*(1-ss(.86,.97,t)); R+=.0028*ss(.86,.93,t)      # crespe raccolte dal bordo
        V=(c+U*R[...,None]).reshape(-1,3); F=[[i*n+k,(i+1)*n+k,(i+1)*n+(k+1)%n,i*n+(k+1)%n] for i in range(1,m) for k in range(n)]; V=np.vstack([V,c+p*(R[0].mean())]); o=len(V)-1; F+=[[o,n+k,n+(k+1)%n] for k in range(n)]
        W=np.zeros((len(V),len(OSSA))); W[:,IX['head']]=1; z=Pezzo(V,F,W,tipo); N=z.normali(); 
        if ((z.V-c)*N).sum()<0: z.F=[f[::-1] for f in z.F]
        us=np.zeros(len(z.V),bool); us[[i for f in z.F for i in f]]=1; z.tieni(us); s.orlo(z,.006,False)
        for q in s.P:      # i capelli sotto la tela non servono e la bucherebbero
            if q.tipo==CAPELLI: h=q.V-c; q.tieni((h@p)/np.linalg.norm(h,axis=1)<math.cos(math.radians(orlo-9)))
        s.P.append(z)
        if bordo is not None:      # un nastro lungo l'orlo
            i0=int(m*.86); B=(c+U[i0:]*(R[i0:]+.0022)[...,None]).reshape(-1,3); r=m+1-i0; G=[[i*n+k,(i+1)*n+k,(i+1)*n+(k+1)%n,i*n+(k+1)%n] for i in range(r-1) for k in range(n)]; Wb=np.zeros((len(B),len(OSSA))); Wb[:,IX['head']]=1; b=Pezzo(B,G,Wb,bordo); b.F=[f[::-1] for f in b.F] if ((b.V-c)*b.normali()).sum()<0 else b.F; s.orlo(b,.004,False); s.P.append(b)
        return z
    def raccogli(s,k=.955):      # sotto il velo i capelli stanno stretti e si vedono solo davanti
        c0,*_=s.cranio()
        for p in s.P:
            if p.tipo==CAPELLI: p.V=(p.V-c0)*[k-.01,k,k]+c0; p.tieni((p.V[:,2]>c0[2]-.005)&(p.V[:,1]>c0[1]-.075))
    def spunta(s,banda=None,frangia=True):      # capelli: via quelli che bucano il copricapo e la frangia moderna
        c0,rx,rz,Y=s.cranio()
        for p in s.P:
            if p.tipo!=CAPELLI: continue
            ok=np.ones(len(p.V),bool)
            if banda is not None: ok&=p.V[:,1]<c0[1]+banda-(p.V[:,2]-c0[2])*-.12
            if frangia: ok&=~((p.V[:,1]<c0[1]+.030)&(p.V[:,2]>c0[2]+rz*.42)&(np.abs(p.V[:,0])<rx*.93))
            p.tieni(ok)
    def nuca(s,davanti=-.045,sopra=9.):      # tiene i capelli dietro (e, se si vuole, sopra una quota sul davanti no)
        c0,*_=s.cranio()
        for p in s.P:
            if p.tipo==CAPELLI: p.tieni(~((p.V[:,2]>c0[2]+davanti)&(p.V[:,1]<c0[1]+sopra)))
    def spalle(s,P,giri=46):      # la stoffa attorno alla spalla si modella a braccia abbassate, com'e' quasi sempre, e poi si riporta alla posa di partenza: senza, resta una spallina che sporge
        for l,g in (('l',1),('r',-1)):
            o=s.j['upperarm_'+l]; m=s.j['lowerarm_'+l]; a=nrm(m-o); b=nrm(np.array([g*.16,-1.,.02])); c=np.cross(a,b); d=a@b; K=np.array([[0,-c[2],c[1]],[c[2],0,-c[0]],[-c[1],c[0],0]]); R=np.eye(3)+K+K@K/(1+d)
            for p in P:
                if p.tipo in(CAPELLI,PELI,OCCHI,PELLE): continue
                w=sum(p.W[:,IX[n]] for n in IX if n in('upperarm_'+l,'lowerarm_'+l,'hand_'+l)); r=np.linalg.norm(p.V-o,axis=1); zona=(ss(.20,.12,r))*((p.V[:,0]*g)>.05)
                if (zona>.05).sum()<12 or (w>.02).sum()<5: continue
                M=np.eye(3)[None]*(1-w)[:,None,None]+R[None]*w[:,None,None]; t=w[:,None]*(o-R@o); P0=np.einsum('nij,nj->ni',M,p.V)+t; V=p.V; N0=p.normali(); p.V=P0.copy(); E=p.vicini(); c_=np.zeros(len(P0)); np.add.at(c_,E[:,0],1); np.add.at(c_,E[:,1],1); c_=np.maximum(c_,1)[:,None]; X=P0.copy()
                for _ in range(giri): q=np.zeros_like(X); np.add.at(q,E[:,0],X[E[:,1]]); np.add.at(q,E[:,1],X[E[:,0]]); X=X+(q/c_-X)*.5*zona[:,None]
                # la spalla scende dal collo al braccio: cio' che sporge oltre il braccio rientra
                fuori=np.maximum(0,(X[:,0]-o[0])*g-.062-.02*(o[1]-X[:,1]).clip(-.05,.1)/.1); X[:,0]-=g*fuori*.6*zona
                if getattr(p,'busto',0) and [q for q in s.P if getattr(q,'busto',0)][0] is not p: p.V=X; X=X+p.normali()*(.007*zona)[:,None]      # la veste di sopra resta sopra
                p.V=np.linalg.solve(M,(X-t)[...,None])[...,0]; mal=np.linalg.norm(p.V-V,axis=1)>.06; p.V[mal]=V[mal]
                if .15<getattr(p,'manica',1)<.6:      # la manica corta cade larga sopra quella di sotto
                    t_=(p.V-o)@a/np.linalg.norm(m-o); rad=p.V-o-np.outer((p.V-o)@a,a); L=np.linalg.norm(rad,axis=1)+1e-6; fl=ss(.22,.46,t_)*(w>.5)*(r<.30); p.V+=rad/L[:,None]*(.013*fl)[:,None]+a*(.012*fl)[:,None]
    def sovrapponi(s):      # la veste di sotto non buca quella di sopra
        L=[p for p in s.P if getattr(p,'busto',0)]
        for i in range(len(L)-2,-1,-1):
            for q in L[i+1:][::-1]:
                t=BVHTree.FromPolygons([tuple(v) for v in q.V],q.F); p=L[i]; N=p.normali()
                for k in range(len(p.V)):
                    v=Vector(p.V[k]); n=Vector(N[k]); g=t.ray_cast(v+n*.004,-n,.035); 
                    if g[0] is not None and g[1].dot(n)>.3: p.V[k]-=N[k]*(g[3]+.001)
    def corpo(s,strato):
        p=s.base(0,13379,PELLE,True,strato); N=p.normali(); T=[]; I=[]; o=0
        for q in s.P:
            if q.tipo in(CAPELLI,PELI,OCCHI): continue
            T.append(q.V); I+=[[i+o for i in f] for f in q.F]; o+=len(q.V)
        cop=np.zeros(len(p.V),bool)
        if T:
            t=BVHTree.FromPolygons([tuple(v) for v in np.vstack(T)],I)
            for i,(v,n) in enumerate(zip(p.V,N)):
                h=0; b=Vector(n)
                for d in (n,nrm(n+[.35,0,0]),nrm(n+[-.35,0,0]),nrm(n+[0,.35,0]),nrm(n+[0,-.35,0]),nrm(n+[0,0,.35]),nrm(n+[0,0,-.35])): h+= t.ray_cast(Vector(v-n*.004),Vector(d),.12)[0] is not None
                cop[i]=h>=5
        E=p.vicini(); nu=~cop; k=nu.copy(); k[E[:,0]]|=nu[E[:,1]]; k[E[:,1]]|=nu[E[:,0]]; cop&=~k      # la pelle continua un poco sotto l'orlo: al filo della stoffa non si devono vedere buchi
        lu=getattr(s,'lungo',None)      # sotto le vesti lunghe le gambe non servono: inginocchiandosi bucherebbero la stoffa
        if lu is not None:
            sotto=lambda W,V: (s.w(W,'thigh','calf')>.5)&(V[:,1]>lu+.13)&(V[:,1]<s.j['thigh_l'][1]+.02)
            cop|=sotto(p.W,p.V)
            for q in s.P:
                if getattr(q,'calza',0): q.tieni(~sotto(q.W,q.V))
        s.scoperto=1-cop.mean(); hd=s.w(p.W,'head')>.6
        # la testa tiene tutto (sotto i copricapi larghi si vede la nuca)
        cop&=~hd; p.F=[f for f in p.F]; k=[j for j,f in enumerate(p.F) if not all(cop[i] for i in f)]; p.F=[p.F[j] for j in k]; p.uv=[p.uv[j] for j in k]; us=np.zeros(len(p.V),bool); us[[i for f in p.F for i in f]]=1; p.tieni(us); s.P.append(p); return p
    def punti(s):      # punti del volto, per barba, sopracciglia e attaccatura dipinte dal visore (indici fissi della maglia di MakeHuman)
        e=[q for q in s.P if q.tipo==OCCHI][0].V; e=e[e[:,0]>0]; naso,bocca,mento=[s.V[i] for i in (294,466,5211)]; c0,rx,rz,Y=s.cranio(); oc=(e.min(0)+e.max(0))/2
        return np.array([oc[0],oc[1],oc[2],bocca[1],bocca[2],mento[1],naso[1],naso[2],Y,c0[2],rx],np.float32)
    def esporta(s,livelli):
        V=[];F=[];U=[];W=[];K=[];H=[];o=0
        collo=s.j['head'][1]-.085
        for q in s.P:
            h=np.zeros(len(q.V))
            if q.tipo==PELLE: h=((q.W[:,IX['head']]+q.W[:,IX['neck_01']]>.5)&(q.V[:,1]>collo)).astype(float)
            H.append(h)
        H=np.concatenate(H)
        for q in s.P: V.append(q.V); W.append(q.W); F+=[[i+o for i in f] for f in q.F]; U+=(q.uv if q.uv is not None else [[(0,0)]*len(f) for f in q.F]); K+=[(q.tipo,q.strato)]*len(q.F); o+=len(q.V)
        o=0
        V,W_=V,W
        V=[];F=[];U=[];W=[];K=[];o=0
        for q in s.P: V.append(q.V); W.append(q.W); F+=[[i+o for i in f] for f in q.F]; U+=(q.uv if q.uv is not None else [[(0,0)]*len(f) for f in q.F]); K+=[(q.tipo,q.strato)]*len(q.F); o+=len(q.V)
        V=np.vstack(V); W=np.vstack(W); me=bpy.data.meshes.new('t'); me.from_pydata([tuple(v) for v in V],[],F); ul=me.uv_layers.new(name='uv'); at=me.attributes.new('tipo','INT','FACE'); ab=me.attributes.new('strato','INT','FACE'); li=0
        for f,u,k in zip(me.polygons,U,K):
            for i,c in zip(f.loop_indices,u): ul.data[i].uv=c
        at.data.foreach_set('value',[k[0] for k in K]); ab.data.foreach_set('value',[k[1] for k in K]); ob=bpy.data.objects.new('t',me); bpy.context.scene.collection.objects.link(ob); gr=[ob.vertex_groups.new(name=n) for n in OSSA]
        for b in range(len(OSSA)):
            for i in np.nonzero(W[:,b]>.01)[0]: gr[b].add([int(i)],float(W[i,b]),'REPLACE')
        occhi=np.zeros(len(V),bool)
        for f,k in zip(F,K):
            if k[0]==OCCHI: occhi[f]=True
        tg=ob.vertex_groups.new(name='testa')
        for i in np.nonzero((H>.5)|occhi)[0]: tg.add([int(i)],1.,'REPLACE')
        def decima(o_,n_,protegge):      # protegge: la testa resta, si toglie dal resto; altrimenti si toglie prima dalla testa
            o2=o_.copy(); o2.data=o_.data.copy(); bpy.context.scene.collection.objects.link(o2); md=o2.modifiers.new('d','DECIMATE'); tt=sum(len(f.vertices)-2 for f in o2.data.polygons); md.ratio=min(1,n_/tt); md.use_collapse_triangulate=True; md.vertex_group='testa'; md.invert_vertex_group=protegge
            r=bpy.data.meshes.new_from_object(o2.evaluated_get(bpy.context.evaluated_depsgraph_get()),preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get()); o2.modifiers.clear(); o2.data=r; return o2
        def nella_testa(m_):
            ig=[g.name for g in ob.vertex_groups].index('testa'); hv=np.array([any(e.group==ig and e.weight>.5 for e in v.groups) for v in m_.vertices]); tp_=m_.attributes['tipo'].data
            return sum(len(f.vertices)-2 for f in m_.polygons if tp_[f.index].value in(PELLE,OCCHI) and all(hv[i] for i in f.vertices))
        # ombra propria: quanto cielo vede ogni punto
        t=BVHTree.FromPolygons([tuple(v) for v in V],F); g=(1+5**.5)/2; k=np.arange(40); D=np.stack([np.cos(2*np.pi*k/g)*np.sqrt(1-((k+.5)/40*2-1)**2),(k+.5)/40*2-1,np.sin(2*np.pi*k/g)*np.sqrt(1-((k+.5)/40*2-1)**2)],1); ris={}
        tot=sum(len(f)-2 for f in F)
        for n,bud in enumerate(livelli):
            ob2=ob.copy(); ob2.data=me.copy(); bpy.context.scene.collection.objects.link(ob2); md=ob2.modifiers.new('d','DECIMATE'); md.ratio=min(1,bud/tot); md.use_collapse_triangulate=True
            if n==0:
                vecchia=nella_testa(ob2.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()); ob2.modifiers.clear(); piena_=nella_testa(me); vuole=min(piena_,TESTA.get(s.nome,4800)); resto=bud-vecchia
                ob2=decima(ob,resto+piena_,True); ob2=decima(ob2,resto+vuole,False); print(s.nome,'testa: prima',vecchia,'intera',piena_,'ora',nella_testa(ob2.data),flush=True)
            dg=bpy.context.evaluated_depsgraph_get(); ev=ob2.evaluated_get(dg); m=ev.to_mesh(); m.calc_loop_triangles(); P=np.array([v.co[:] for v in m.vertices]); N=np.array([v.normal[:] for v in m.vertices]); wv=np.zeros((len(P),len(OSSA)))
            for i,v in enumerate(m.vertices):
                for e in v.groups:
                    if e.group<len(OSSA): wv[i,e.group]=e.weight
            ao=np.zeros(len(P))
            for i in range(len(P)):
                q=D[(D@N[i])>.12]; c=0; pp=Vector(P[i]+N[i]*.006)
                for d in q: 
                    h=t.ray_cast(pp,Vector(d),.35); c+=1. if h[0] is None else min(1,h[3]/.35)**.7
                ao[i]=c/max(1,len(q))
            uvv=m.uv_layers[0].data; tp=m.attributes['tipo'].data; st=m.attributes['strato'].data; mp={}; out=[]; tri=[]
            for lt in m.loop_triangles:
                a=[]
                for vi,l in zip(lt.vertices,lt.loops):
                    u=uvv[l].uv; ky=(vi,round(u[0],4),round(u[1],4),tp[lt.polygon_index].value,st[lt.polygon_index].value)
                    if ky not in mp: mp[ky]=len(out); out.append(ky)
                    a.append(mp[ky])
                tri.append(a)
            O=np.array(out); vi=O[:,0].astype(int); w4=np.argsort(-wv,1)[:,:4]; ww=np.take_along_axis(wv,w4,1); ww/=np.maximum(ww.sum(1,keepdims=True),1e-6); ris[f'p{n}']=P[vi].astype(np.float32); ris[f'n{n}']=N[vi].astype(np.float32); ris[f'u{n}']=O[:,1:3].astype(np.float32); ris[f'k{n}']=O[:,3:5].astype(np.uint8); ris[f'a{n}']=ao[vi].astype(np.float32); ris[f'j{n}']=w4[vi].astype(np.uint8); ris[f'w{n}']=ww[vi].astype(np.float32); ris[f'i{n}']=np.array(tri,np.uint32); ev.to_mesh_clear(); print(s.nome,'livello',n,len(tri),'triangoli',len(out),'vertici',flush=True)
        ris['viso']=s.punti(); ris['alt']=s.H; ris['giunti']=np.array([s.j[n] for n in OSSA]); np.savez(LAV+f'/corpo_{s.nome}.npz',**ris)
for nome in (arg[1:] or PERSONE):
    q=PERSONE[nome]; s=Persona(nome,q); print(nome,'altezza',round(s.H,3)); q['vesti'](s); s.mh(MH+'eyes/low-poly/low-poly.mhclo',OCCHI,0,'Eyes'); s.sovrapponi(); s.corpo(q['pelle']); s.spalle(s.P); s.sovrapponi(); print(' pelle scoperta',round(s.scoperto,2),{(p.tipo,p.nome):len(p.F) for p in s.P}); s.esporta(q.get('livelli',(16000,4200,1100,300)))
