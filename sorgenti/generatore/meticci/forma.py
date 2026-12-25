# Meticci dal modello base: forme rimodellate sullo stesso scheletro, livelli ridotti, UV nuove, normali e occlusione cotte.
# blender -b --factory-startup --disable-autoexec --python forma.py -- <cartella del pacchetto base> <cartella di lavoro>
import bpy, json, struct, math, os, sys, numpy as np
from mathutils import Matrix, Vector, Quaternion
BASE,QUI=[os.path.abspath(p) for p in sys.argv[sys.argv.index('--')+1:]]; GLB=BASE+'/GLB/Labrador_AllAnimations.glb'
d=open(GLB,'rb').read(); n=struct.unpack_from('<I',d,12)[0]; J=json.loads(d[20:20+n])
par={c:i for i,nd in enumerate(J['nodes']) for c in nd.get('children',[])}
def mondo(i):
    nd=J['nodes'][i]; q=nd.get('rotation',[0,0,0,1]); R=np.array(Quaternion((q[3],q[0],q[1],q[2])).to_matrix()); t=np.array(nd.get('translation',[0,0,0]),float)
    if i not in par: return R,t
    PR,pt=mondo(par[i]); return PR@R, pt+PR@t
ji=J['skins'][0]['joints']; nomi=[J['nodes'][i]['name'] for i in ji]; NB=len(ji)
padre=[ji.index(par[i]) if par[i] in ji else -1 for i in ji]
Rw=[mondo(i)[0] for i in ji]; Jp=np.array([mondo(i)[1] for i in ji]); ix={m:k for k,m in enumerate(nomi)}
# ---------------- le tre forme: per osso [lunghezza, spessore] e rotazione della parte (assi glTF: x destra-sinistra, y alto, z avanti)
def forma_di(v):
    L=np.ones(NB); S=np.ones(NB); rot={}
    def per(nm,l,s):
        for k,q in enumerate(nomi):
            if q==nm or q==nm+'.L' or q==nm+'.R': L[k]=l; S[k]=s
    gamba={'A':1.03,'B':.96,'C':1.07}[v]
    for nm,s in (('thigh',.86),('shin',.84),('foot',.82),('upperarm',.85),('forearm',.82),('hand',.83)): per(nm,gamba,s)
    per('hindpaw',.95,.88); per('frontpaw',.95,.88); per('scapula',1,.93); per('axila',1,.92)
    for nm in ('spine01','spine02'): per(nm,1.0,{'A':.86,'B':.95,'C':.82}[v])
    per('spine03',1.0,{'A':.88,'B':.95,'C':.84}[v]); per('pelvis',1,.82); per('sternum',1,.84); per('belly',1,.6)
    per('neck01',1.08,.76); per('neck02',1.08,.74); per('head',1.0,.90)
    for k in range(1,9): per('tail%02d'%k,{'A':1.12,'B':1.0,'C':1.08}[v],{'A':.42,'B':.55,'C':.38}[v])
    curl={'A':(20,10,7,6,6,5,5,5),'B':(58,26,20,20,20,18,16,14),'C':(34,16,13,13,12,12,10,10)}[v]   # coda a falce
    for k,a in enumerate(curl): rot['tail%02d'%(k+1)]=Quaternion((1,0,0),math.radians(a)).to_matrix()
    if v=='A':
        per('ear',1.22,.80); per('ear_tip',1.25,.75)
    elif v=='B':
        per('ear',.82,.80); per('ear_tip',.95,.70)
        for s,sg in (('.L',1),('.R',-1)):      # semierette: la base si alza, la punta ricade
            rot['ear'+s]=Quaternion((0,0,1),math.radians(sg*102)).to_matrix(); rot['ear_tip'+s]=Quaternion((0,0,1),math.radians(-sg*84)).to_matrix()
    else:
        per('ear',.90,.66); per('ear_tip',.90,.55)
        for s,sg in (('.L',1),('.R',-1)):
            rot['ear'+s]=Quaternion((0,0,1),math.radians(sg*162)).to_matrix(); rot['ear_tip'+s]=Quaternion((0,0,1),math.radians(-sg*12)).to_matrix()
    rot['jaw']=Quaternion((1,0,0),math.radians(-9)).to_matrix()      # a bocca chiusa: l'interno non serve
    G=[None]*NB; D=[None]*NB; J2=np.zeros((NB,3)); fatto=set(); ordine=[]
    while len(ordine)<NB:
        for k in range(NB):
            if k not in fatto and (padre[k]<0 or padre[k] in fatto): fatto.add(k); ordine.append(k)
    figli=[[c for c in range(NB) if padre[c]==k] for k in range(NB)]
    principale={'head':None,'pelvis':'tail01','cog':None,'spine03':'neck01','foot.L':'hindpaw.L','foot.R':'hindpaw.R','spine02':'spine03','forearm.L':'hand.L','forearm.R':'hand.R'}
    for k in ordine:
        nm=nomi[k]; c=ix.get(principale[nm]) if nm in principale and principale[nm] else (figli[k][0] if figli[k] and nm not in principale else None)
        a=Jp[c]-Jp[k] if c is not None else (Jp[k]-Jp[padre[k]] if padre[k]>=0 else np.array([0,1.,0]))
        a=a/(np.linalg.norm(a) or 1)
        if nm in('frontpaw.L','frontpaw.R','hindpaw.L','hindpaw.R') or nm=='head': a=np.array([0,0,1.])
        P=np.outer(a,a); Sm=L[k]*P+S[k]*(np.eye(3)-P)
        G[k]=(G[padre[k]] if padre[k]>=0 else np.eye(3))@(np.array(rot[nm]) if nm in rot else np.eye(3)); D[k]=G[k]@Sm
        J2[k]=Jp[k] if padre[k]<0 else J2[padre[k]]+D[padre[k]]@(Jp[k]-Jp[padre[k]])
    return dict(G=G,D=D,J2=J2,rot=rot,gamba=gamba)
F={v:forma_di(v) for v in 'ABC'}
def deforma(P,W,v):
    f=F[v]; P=P.copy()
    # muso piu' lungo e stretto, stop meno marcato, ventre rientrato; poi lo scheletro
    hw=sum(W[:,ix[b]] for b in ('head','jaw','lip.L','lip.R','tongue'))
    k=np.clip((P[:,2]-.66)/.10,0,1)*np.clip(hw,0,1); z0=.70; lun={'A':1.24,'B':1.12,'C':1.28}[v]
    P[:,2]+=np.where(P[:,2]>z0,(P[:,2]-z0)*(lun-1),0)*np.clip(hw,0,1)
    P[:,0]*=1-.24*k; yc=1.045; P[:,1]=np.where(k>0,yc+(P[:,1]-yc)*(1-.14*k),P[:,1])
    P[:,1]-=.020*np.exp(-((P[:,2]-.69)/.05)**2)*np.clip((P[:,1]-1.14)/.05,0,1)*np.clip(hw,0,1)
    tw=sum(W[:,ix[b]] for b in ('spine01','spine02','spine03','pelvis','belly','sternum'))
    tuck={'A':.115,'B':.07,'C':.14}[v]
    P[:,1]+=tuck*np.exp(-((P[:,2]+.23)/.24)**2)*np.clip((.86-P[:,1])/.30,0,1)*np.clip(tw*1.3,0,1)
    # le orecchie un dito piu' staccate dal cranio: ridotta, la testa le bucava
    P[:,0]+=.016*(W[:,ix['ear.L']]+W[:,ix['ear_tip.L']])-.016*(W[:,ix['ear.R']]+W[:,ix['ear_tip.R']])
    out=np.zeros_like(P); tot=W.sum(1)
    for i in range(NB):
        w=W[:,i]
        if w.any(): out+=w[:,None]*(f['J2'][i]+(P-Jp[i])@f['D'][i].T)
    return out/np.maximum(tot,1e-6)[:,None]
# ---------------- maglia
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
src=next(o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices)>1000)
for o in bpy.data.objects:
    if o.type=='ARMATURE': o.data.pose_position='REST'
bpy.context.view_layer.update()
Mw=src.matrix_world.copy()
for m in list(src.modifiers): src.modifiers.remove(m)
src.parent=None; src.matrix_world=Mw; src.data.transform(Mw); src.matrix_world=Matrix.Identity(4)
g2b=lambda P: np.stack([P[:,0],-P[:,2],P[:,1]],1); b2g=lambda P: np.stack([P[:,0],P[:,2],-P[:,1]],1)
def leggi(o):
    me=o.data; n=len(me.vertices); co=np.empty(n*3,np.float32); me.vertices.foreach_get('co',co); P=b2g(co.reshape(n,3).astype(float))
    gi={g.index:ix[g.name] for g in o.vertex_groups if g.name in ix}; W=np.zeros((n,NB))
    for v in me.vertices:
        for g in v.groups:
            if g.group in gi: W[v.index,gi[g.group]]=g.weight
    o4=np.argsort(-W,1)[:,4:]; np.put_along_axis(W,o4,0,1); W/=np.maximum(W.sum(1),1e-6)[:,None]
    return P,W
def scrivi(o,P): o.data.vertices.foreach_set('co',g2b(P).astype(np.float32).ravel()); o.data.update()
def copia(o,nome):
    c=o.copy(); c.data=o.data.copy(); c.name=nome; bpy.context.scene.collection.objects.link(c); return c
def attiva(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
attiva(src); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='MATERIAL'); bpy.ops.object.mode_set(mode='OBJECT')
parti=[o for o in bpy.context.scene.objects if o.type=='MESH' and len(o.data.vertices)>1000]
corpo=next(o for o in parti if 'Mouth' not in o.data.materials[0].name)
for o in list(bpy.context.scene.objects):
    if o.type!='MESH': o.hide_render=True
    elif o!=corpo: bpy.data.objects.remove(o)
attiva(corpo); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode='OBJECT')
def riduci(o,nome,tri):
    c=copia(o,nome); attiva(c); c.data.calc_loop_triangles(); m=c.modifiers.new('d','DECIMATE'); m.ratio=min(1,tri/len(c.data.loop_triangles)); m.use_collapse_triangulate=True; bpy.ops.object.modifier_apply(modifier='d'); return c
L0=riduci(corpo,'L0',6600)
while L0.data.uv_layers: L0.data.uv_layers.remove(L0.data.uv_layers[0])
L0.data.uv_layers.new(name='nuove'); attiva(L0); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(72),island_margin=.006); bpy.ops.object.mode_set(mode='OBJECT')
L1=riduci(L0,'L1',1700); L2=riduci(L0,'L2',380)
# ---------------- dati per il gioco
def normali(o,P):
    Q=g2b(P); me=o.data; N=np.zeros_like(Q)
    for p in me.polygons:
        v=list(p.vertices)
        for i in range(1,len(v)-1): N[[v[0],v[i],v[i+1]]]+=np.cross(Q[v[i]]-Q[v[0]],Q[v[i+1]]-Q[v[0]])
    N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]; return b2g(N)
P0,W0=leggi(corpo); suolo={v:-float(deforma(P0,W0,v)[:,1].min()) for v in 'ABC'}
def pacchetto(ob):
    P,W=leggi(ob); V={v:deforma(P,W,v) for v in 'ABC'}
    for v in 'ABC': V[v][:,1]+=suolo[v]
    N={v:normali(ob,V[v]) for v in 'ABC'}
    me=ob.data; me.calc_loop_triangles(); uv=me.uv_layers[0].data; visti={}; scelta=[]; I=[]
    for t in me.loop_triangles:
        for li in t.loops:
            v=me.loops[li].vertex_index; u=tuple(np.round(uv[li].uv,5)); k=(v,u)
            if k not in visti: visti[k]=len(scelta); scelta.append((v,u))
            I.append(visti[k])
    g=np.array([v for v,_ in scelta]); gira=np.array([-1,1,-1.])      # il gioco guarda verso -Z
    o4=np.argsort(-W[g],1)[:,:4]; w4=np.take_along_axis(W[g],o4,1)
    r=lambda a:[round(float(x),5) for x in a.ravel()]
    return dict(p=r(V['A'][g]*gira),n=r(N['A'][g]*gira),m1=r((V['B'][g]-V['A'][g])*gira),m2=r((V['C'][g]-V['A'][g])*gira),n1=r((N['B'][g]-N['A'][g])*gira),n2=r((N['C'][g]-N['A'][g])*gira),
        u=[x for _,u in scelta for x in (float(u[0]),1-float(u[1]))],j=[int(x) for x in o4.ravel()],w=[int(round(x*255)) for x in w4.ravel()],c=[255]*(4*len(scelta)),i=I)
lod=[pacchetto(L0),pacchetto(L1),pacchetto(L2)]
forme=[]
for v in 'ABC':
    f=F[v]; t=[]; E=[]; rip=[]
    for i in range(NB):
        p=padre[i]
        if p<0: t.append((f['J2'][i]+np.array([0,suolo[v],0])).tolist()); E.append([0,0,0,1])
        else:
            Sm=np.linalg.inv(f['G'][p])@f['D'][p]; t.append((Rw[p].T@Sm@(Jp[i]-Jp[p])).tolist())
            R=np.array(f['rot'][nomi[i]]) if nomi[i] in f['rot'] else np.eye(3); q=Matrix((Rw[p].T@R@Rw[p]).tolist()).to_quaternion(); E.append([q.x,q.y,q.z,q.w])
        q=Matrix((f['G'][i]@Rw[i]).tolist()).to_quaternion(); rip.append([q.x,q.y,q.z,q.w]+(f['J2'][i]+np.array([0,suolo[v],0])).tolist())
    w=deforma(P0,W0,v)+np.array([0,suolo[v],0]); garrese=float(w[(np.abs(w[:,2]-.22)<.08),1].max())
    forme.append(dict(t=t,E=E,rip=rip,k=f['gamba'],garrese=garrese))
json.dump(dict(ossa=nomi,padri=padre,forme=forme,lod=lod),open(QUI+'/maglie.json','w'))
print('vertici',[len(l['p'])//3 for l in lod],'triangoli',[len(l['i'])//3 for l in lod],[round(f['garrese'],3) for f in forme])
# ---------------- forme posate per cottura, viste da dipingere e geometria per la proiezione
for o in (L1,L2): o.hide_render=True
def posa(o,v):
    P,W=leggi(o); Q=deforma(P,W,v); Q[:,1]+=suolo[v]; return Q
alta=copia(corpo,'alta'); Qa=posa(corpo,'A'); Qb=posa(L0,'A'); scrivi(alta,Qa); basso=copia(L0,'basso'); scrivi(basso,Qb); corpo.hide_render=True; L0.hide_render=True
for o in (alta,basso):
    for p in o.data.polygons: p.use_smooth=True
def tri(o,uv=False):
    me=o.data; me.calc_loop_triangles(); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); P=b2g(co.reshape(-1,3))
    T=np.array([t.vertices for t in me.loop_triangles])
    if not uv: return P,T
    Lp=np.array([t.loops for t in me.loop_triangles]); N=np.array([v.normal for v in me.vertices]); U=np.array([d.uv for d in me.uv_layers[0].data]); return P,T,b2g(N),U[Lp]
P,T,N,U=tri(basso,True); Ph,Th=tri(alta)
gi={g.index for g in basso.vertex_groups if g.name.startswith('ear')}; E=np.array([min(1,sum(g.weight for g in v.groups if g.group in gi)) for v in basso.data.vertices])
np.savez(QUI+'/geo.npz',E=E,P=P,T=T,N=N,U=U,Ph=Ph,Th=Th)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=16
def cuoci(tipo,nome,lato):
    im=bpy.data.images.new(nome,lato,lato,alpha=True); im.colorspace_settings.name='Non-Color'
    m=bpy.data.materials.new('b'); m.use_nodes=True; t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=im; m.node_tree.nodes.active=t; basso.data.materials.clear(); basso.data.materials.append(m)
    alta.hide_render=False; bpy.ops.object.select_all(action='DESELECT'); alta.select_set(True); basso.select_set(True); bpy.context.view_layer.objects.active=basso
    bpy.ops.object.bake(type=tipo,use_selected_to_active=True,cage_extrusion=.025,max_ray_distance=.08,margin=8)
    im.filepath_raw=f'{QUI}/{nome}.png'; im.file_format='PNG'; im.save()
cuoci('NORMAL','normale',1024)
w=bpy.data.worlds.new('w'); sc.world=w; sc.cycles.samples=48; cuoci('AO','occlusione',512)
# viste piatte col colore originale: su queste si dipingono i mantelli
basso.hide_render=True
m=bpy.data.materials.new('p'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(BASE+'/Textures/Labrador_BaseColor_2K.png'); e=nt.nodes.new('ShaderNodeEmission'); out=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(t.outputs['Color'],e.inputs['Color']); nt.links.new(e.outputs[0],out.inputs['Surface']); alta.data.materials.clear(); alta.data.materials.append(m)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; sc.cycles.samples=16; sc.view_settings.view_transform='Standard'; sc.render.film_transparent=True
S=400; ya=(Qa[:,1].min()+Qa[:,1].max())/2; za=(Qa[:,2].min()+Qa[:,2].max())/2
V={'fianco':((1,0,0),(0,0,-1),(0,1,0),(0,0,1040,600)),'fronte':((0,0,1),(1,0,0),(0,1,0),(1040,0,248,600)),'dietro':((0,0,-1),(-1,0,0),(0,1,0),(1288,0,248,600)),'alto':((0,1,0),(0,0,-1),(-1,0,0),(0,640,1040,280))}
info={}; bl=lambda v: Vector((v[0],-v[2],v[1]))
for n,(dr,r,u,(x,y,w_,h)) in V.items():
    centro=np.array([0,ya,0 if n in('fronte','dietro') else za])
    cam.data.type='ORTHO'; cam.data.ortho_scale=max(w_,h)/S; cam.location=bl(centro+5*np.array(dr,float)); R=bl(r); Uu=bl(u); Dd=bl(dr)
    cam.rotation_euler=Matrix(((R.x,Uu.x,Dd.x),(R.y,Uu.y,Dd.y),(R.z,Uu.z,Dd.z))).to_euler(); sc.render.resolution_x,sc.render.resolution_y=w_,h; sc.render.filepath=f'{QUI}/p_{n}.png'; bpy.ops.render.render(write_still=True)
    info[n]=dict(d=dr,r=r,u=u,q=[x,y,w_,h],c=centro.tolist())
json.dump(dict(S=S,foglio=[1536,1024],v=info),open(QUI+'/viste.json','w'))
