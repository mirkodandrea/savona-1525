import bpy,sys,numpy as np,math
from mathutils import Vector
D=np.load('corpo.npz'); P,T=D['P'],D['T']; PIENA=sys.argv[-1]
n=np.array([.8,0,-.6]); t=np.array([.6,0,.8]); up=np.array([0,1.,0])       # n: verso fuori dal fianco, dietro a sinistra; t: larghezza, verso davanti
Q=P[T&(abs(P[:,1]-.95)<.13)&(abs(P@t-.0)<.12)]; sup=(Q@n).max(); C0=n*(sup+.006)+t*(-.005)+up*.985; LA,AL,SP=.30,.25,.035; NU,NF,NB,NT,NL=30,20,4,4,16
print('fianco',sup)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
gb=lambda p:Vector((p[0],-p[2],p[1]))                                     # gioco (y su, z avanti) -> Blender
loc=lambda a,b,c:C0+t*a+up*b+n*c
# ---- striscia: davanti (in giu'), fondo, dietro (in su), bocca, ribalta che scende davanti
righe=[]                                                                    # (alto, fuori, tipo)
for i in range(NF+1): righe.append((-.012-(AL-.012)*i/NF,SP,'d'))
for i in range(1,NB): a=math.pi*i/NB; righe.append((-AL-.5*SP*math.sin(a),SP*(.5+.5*math.cos(a)),'f'))
for i in range(NF+1): righe.append((-AL+AL*i/NF,0,'r'))
for i in range(1,NT): a=math.pi*i/NT; righe.append((.010*math.sin(a),(SP+.008)*(.5-.5*math.cos(a)),'b'))
for i in range(NL+1): righe.append((-.17*i/NL,SP+.008,'l'))
R=len(righe); V=[]; G=np.zeros((R,NU+1),int)
for r,(y,o,k) in enumerate(righe):
    for c in range(NU+1):
        a=(c/NU-.5); w=LA*(1.03 if k in 'lb' else 1); x=a*w; yy=y
        if k=='l': e=max(0,abs(a)*2-.72)/.28; yy=y*(1-.10*e*e)               # angoli della ribalta stondati
        if k in 'df' or (k=='r'): e=max(0,abs(a)*2-.8)/.2; low=min(1,-y/AL); x*=1-.05*low*e
        G[r,c]=len(V); V.append(loc(x,yy,o))
F=[]; U=[]
qr=np.concatenate([[0],np.cumsum([math.dist(righe[i][:2],righe[i+1][:2]) for i in range(R-1)])]); qr=qr/qr[-1]
def uv(c,r): return (.02+.96*c/NU*.62+.17,.27+.71*(1-qr[r]))
def cuoio(a,b): return (.02+.58*a,.02+.20*b)
rl=R-1-NL
for r in range(R-1):
    for c in range(NU):
        F.append((G[r,c],G[r,c+1],G[r+1,c+1],G[r+1,c])); bordo=r>=R-2 or (r>=rl and c in(0,NU-1))
        if bordo: U.append([cuoio(c/NU,0),cuoio((c+1)/NU,0),cuoio((c+1)/NU,.6),cuoio(c/NU,.6)] if r>=R-2 else [cuoio((r-rl)/NL,0),cuoio((r-rl)/NL,.6),cuoio((r+1-rl)/NL,.6),cuoio((r+1-rl)/NL,0)])
        else: U.append([uv(c,r),uv(c+1,r),uv(c+1,r+1),uv(c,r+1)])
# soffietti ai lati: uniscono davanti e dietro
back0=NF+NB; GS={}
for s,c in ((-1,0),(1,NU)):
    m=[]
    for i in range(NF+1): p=(np.array(V[G[i,c]])+np.array(V[G[back0+NF-i,c]]))/2+t*s*.010; m.append(len(V)); V.append(p)
    GS[s]=m
    for i in range(NF):
        for A,B in ((lambda i:G[i,c],lambda i:m[i]),(lambda i:m[i],lambda i:G[back0+NF-i,c])):
            q=(A(i),A(i+1),B(i+1),B(i)); q=q if s<0 else q[::-1]; F.append(tuple(int(x) for x in q)); f=lambda k:(.03+.12*(k%2),.3+.6*i/NF); e=[(.03,.3+.03*i),(.03,.33+.03*i),(.09,.33+.03*i),(.09,.3+.03*i)]; U.append(e if s<0 else e[::-1])
    b=[G[NF+k,c] for k in range(NB+1)]                                      # fondo del soffietto
    for k in range(NB):
        q=(b[k],b[k+1],m[NF]); q=q if s<0 else q[::-1]; F.append(tuple(int(x) for x in q)); U.append([(.05,.3),(.07,.3),(.06,.32)])
me=bpy.data.meshes.new('sacca'); me.from_pydata([gb(p) for p in V],[],[tuple(map(int,f)) for f in F]); ob=bpy.data.objects.new('sacca',me); sc.collection.objects.link(ob); uvl=me.uv_layers.new(name='UVMap')
for p,u in zip(me.polygons,U):
    for l,q in zip(p.loop_indices,u): uvl.data[l].uv=q
# ---- simulazione
pin=ob.vertex_groups.new(name='pin'); pan=ob.vertex_groups.new(name='sacco'); top=back0+NF
for r in range(top-1,top+1): pin.add([int(G[r,c]) for c in (0,1,2,NU-2,NU-1,NU)],1,'REPLACE')
pin.add([int(G[top,c]) for c in range(3,NU-2)],.12,'REPLACE'); pan.add([int(x) for x in G[:top+1].ravel()]+GS[-1]+GS[1],1,'REPLACE')
bpy.ops.mesh.primitive_plane_add(size=2); pl=bpy.context.object; a=Vector((n[0],-n[2],n[1])); pl.rotation_mode='QUATERNION'; pl.rotation_quaternion=a.to_track_quat('Z','Y'); pl.location=gb(C0-n*.007); pl.modifiers.new('c','COLLISION'); pl.collision.thickness_outer=.003; pl.collision.cloth_friction=8
if PIENA=='piena':                                                          # il carico: un pane tondo e due involti che crescono dentro la sacca
    for x,y,o,s in ((-.06,-.175,.055,(.075,.060,.058)),(.075,-.17,.052,(.066,.066,.055)),(.01,-.115,.050,(.085,.045,.044))):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=14,radius=1); b=bpy.context.object; b.rotation_mode='QUATERNION'; b.rotation_quaternion=a.to_track_quat('Z','Y'); 
        b.modifiers.new('c','COLLISION'); b.collision.thickness_outer=.003; b.collision.cloth_friction=3
        z=a.to_track_quat('Z','Y'); ax=z@Vector((1,0,0)); orizz=abs(ax.z)<.5; ss=(s[0],s[1],s[2]) if orizz else (s[1],s[0],s[2])
        for f,k in ((1,.16),(55,1)): b.scale=Vector(ss)*k; b.location=gb(loc(x,y,.017+(o-.017)*k)); b.keyframe_insert('scale',frame=f); b.keyframe_insert('location',frame=f)
m=ob.modifiers.new('stoffa','CLOTH'); s=m.settings; s.quality=10; s.mass=.25; s.tension_stiffness=s.compression_stiffness=22; s.shear_stiffness=9; s.bending_stiffness=.35 if PIENA!='piena' else .8; s.bending_damping=1; s.tension_damping=s.compression_damping=8; s.air_damping=2; s.vertex_group_mass='pin'; s.pin_stiffness=1
c=m.collision_settings; c.use_collision=True; c.collision_quality=5; c.distance_min=.003; c.use_self_collision=True; c.self_distance_min=.003; c.self_friction=4
if PIENA!='piena': s.shrink_min=-.03
m.point_cache.frame_end=130; sc.frame_end=130
for f in range(1,131): sc.frame_set(f)
ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); W=np.array([v.co[:] for v in ev.vertices]); W=np.stack([W[:,0],W[:,2],-W[:,1]],1)
np.savez(PIENA+'.npz',V=W,G=G,GS=np.array([GS[-1],GS[1]]),F=np.array([list(f)+[-1]*(4-len(f)) for f in F]),U=np.array([[list(x) for x in u]+[[0,0]]*(4-len(u)) for u in U]),C0=C0,n=n,t=t,LA=LA,NU=NU,NF=NF,NB=NB,NT=NT,NL=NL); d=(W-C0); print(PIENA,'larg',(d@t).min(),(d@t).max(),'alt',d[:,1].min(),d[:,1].max(),'fuori',(d@n).min(),(d@n).max())
