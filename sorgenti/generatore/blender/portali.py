"""Blender -b -t 4 --python-exit-code 1 -P generatore/blender/portali.py"""
import sys
from pathlib import Path
from math import pi, sin, cos
here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from base import bpy, np, pasta, cassa, tubo, foglio, pulisci, seme, O

pulisci()
seme(1525)
def mappa(nome):
    im=bpy.data.images.load(str(here.parent/'immagini'/nome))
    im.colorspace_settings.name='Non-Color'
    w,h=im.size
    a=np.empty(w*h*4,np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(h,w,4)[::-1,:,1].copy()

botanica=mappa('girali.png')
fregi=mappa('fregi.png')
mat='ardesia'

def pietra(x,z,w,h,d):
    cassa(mat,(x,.015-d/2,z),(w,d,h),sm=.008,taglia=None)

def scolpisci(x,z,w,h,d,mappa,rett,altezza,fondo=.16):
    # Piano di posa 0.5 mm sopra la lastra. Profondità in metri.
    l,t,r,b=rett
    a=mappa[t:b,l:r][::-1]
    # Filtra i gradini di un pixel conservando i contorni prima della riduzione.
    def sfuma(m,n):
        for i in range(n):
            for k in (0,1):
                m=(np.roll(m,1,k)+2*m+np.roll(m,-1,k))*.25
        return m
    a=np.clip((a-fondo)/(.95-fondo),0,1)
    # Il volume segue le masse larghe. Le creste fini incidono solo pochi mm.
    fine=sfuma(a,3)
    medio=sfuma(fine,15)
    a=.13*fine+.27*medio+.35*sfuma(medio,54)
    ny,nx=a.shape
    u,v=np.meshgrid(np.linspace(0,1,nx),np.linspace(0,1,ny))
    a*=np.minimum(1,np.minimum.reduce([u*w,(1-u)*w,v*h,(1-v)*h])/.009)
    pos=np.stack([x+w*(u-.5),.0145-d-altezza*a,z+h*v],axis=-1).astype('f')
    idx=np.arange(nx*ny,dtype='i').reshape(ny,nx)[:-1,:-1].ravel()
    facce=np.stack([idx,idx+1,idx+nx+1,idx+nx],axis=1)
    m=bpy.data.meshes.new('Intaglio')
    m.vertices.add(nx*ny)
    m.vertices.foreach_set('co',pos.ravel())
    m.loops.add(facce.size)
    m.loops.foreach_set('vertex_index',facce.ravel())
    m.polygons.add(idx.size)
    m.polygons.foreach_set('loop_start',np.arange(0,facce.size,4,dtype='i'))
    m.polygons.foreach_set('use_smooth',np.ones(idx.size,dtype=bool))
    m.update()
    uv=m.uv_layers.new(name='u')
    uv.data.foreach_set('uv',pos.reshape(-1,3)[facce.ravel()][:,[0,2]].copy().ravel())
    m.materials.append(bpy.data.materials[mat])
    o=bpy.data.objects.new('Intaglio',m)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o
    mod=o.modifiers.new('Riduzione dei tratti piani','DECIMATE')
    mod.ratio=min(.3,47000/a.size)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    O.append((o,mat))

def girali(x):
    h,w=botanica.shape
    scolpisci(x,.258,.285,1.598,.16,botanica,(int(.324*w),int(.022*h),int(.676*w),int(.963*h)),.037,.29)

def chicco(x,z,d,w,h):
    pasta(mat,(x,-d,z),(w,.8*w,h),sch=1,rum=.015)

def foglia(x,z,d,dx,dz,w):
    # Sezione a cresta, margini ondulati e punta ricurva.
    L=(dx*dx+dz*dz)**.5
    def profilo(u,v):
        t=2*u-1
        a=w*(.04+sin(pi*v)**.78)*(1+.12*sin(6*pi*v))
        p=t*a+.12*L*sin(v*pi)
        q=a*(1-.64*abs(t)**.6)+.012*sin(pi*v)
        return x+dx*v+p*dz/L,-d-q,z+dz*v-p*dx/L
    foglio(mat,profilo,6,10,sp=.006,liscio=70)

def voluta(x,z,d,r,s):
    pts=[]
    for i in range(46):
        t=pi*i/18
        a=r*(1-.89*i/45)
        pts.append((x+s*a*cos(t),-d-.012*sin(t/2),z+a*sin(t)))
    tubo(mat,pts,[r*(.16-.07*i/45) for i in range(46)])
    chicco(pts[-1][0],pts[-1][2],d,.16*r,.16*r)

def capitello(x,z):
    for k in (-1,1):
        voluta(x+k*.124,z+.105,.219,.059,k)
        foglia(x,z,.195,k*.107,.12,.034)
    foglia(x,z,.201,0,.135,.043)
    for k in range(-6,7): pietra(x+k*.026,z-.014,.015,.029,.234)

def anello(x,z,d,r,s):
    tubo(mat,[(x+r*cos(i*pi/20),-d,z+r*sin(i*pi/20)) for i in range(40)],s,chiuso=True)

def cimasa(z,w):
    for h,e,d in [(.04,0,.20),(.065,.065,.245),(.032,.14,.29)]:
        pietra(0,z,w+e,h,d)
        z+=h

def stipite(x,w,base,top):
    pietra(x,-.36,w+.055,base+.36,.21)
    pietra(x,base,w+.035,.046,.23)
    pietra(x,base+.046,w,top-base-.046,.16)
    for s in (-1,1): pietra(x+s*(w/2-.022),base+.045,.03,top-base-.045,.19)
    pietra(x,top,w+.055,.052,.22)

def richermo():
    for s in (-1,1):
        x=s*.775
        stipite(x,.35,.21,1.86)
        girali(x)
        pietra(x,1.91,.37,.19,.205)
        capitello(x,1.938)
    pietra(0,2.1,1.96,.14,.23)
    pietra(0,2.24,1.92,.38,.18)
    scolpisci(0,2.24,1.9,.38,.18,fregi,(12,10,1351,246),.054)
    for j in range(-16,17): pietra(j*.058,2.62,.038,.06,.22)
    cimasa(2.68,2.03)

def undici():
    for s in (-1,1):
        stipite(s*.72,.24,.35,2.05)
        anello(s*.72,1.06,.166,.064,.017)
    pietra(0,2.1,1.69,.175,.18)
    anello(0,2.185,.18,.054,.014)
    pietra(0,2.275,1.74,.043,.22)
    pietra(0,2.318,1.65,.365,.155)
    scolpisci(0,2.318,1.64,.365,.155,fregi,(12,257,1351,509),.047)
    cimasa(2.683,1.77)

def arco():
    for s in (-1,1):
        x=s*.81
        stipite(x,.32,.49,2.015)
        pietra(s*.625,-.08,.054,2.18,.135)
        scolpisci(x,.54,.27,1.47,.16,fregi,(1388,20,1509,1002),.042)
        pietra(x,2.067,.36,.15,.21)
        capitello(x,2.079)
    # Intradosso, pennacchi e archivolto a tutto sesto
    def spalla(u,v):
        x=1.2*u-.6
        h=2.1+(.36-x*x)**.5
        return x,-.108,h+v*(2.73-h)
    foglio(mat,spalla,56,1,sp=.07,uv=lambda u,v: spalla(u,v)[::2])
    for r,s in [(.604,.023),(.653,.035),(.703,.014)]:
        tubo(mat,[(r*cos(i*pi/48),-.148,2.1+r*sin(i*pi/48)) for i in range(49)],s)
    for s in (-1,1): pietra(s*.77,2.216,.34,.514,.146)
    pietra(0,2.73,1.94,.07,.224)
    pietra(0,2.8,1.92,.264,.17)
    scolpisci(0,2.8,1.91,.264,.17,fregi,(12,773,1351,1006),.046)
    cimasa(3.064,1.99)

def sacco():
    for s in (-1,1):
        x=s*.79
        stipite(x,.38,.16,2.04)
        for j in range(-3,4):
            tubo(mat,[(x+j*.046,-.145,.22),(x+j*.046,-.145,2.04)],.023)
    pietra(0,2.09,2,.29,.2)
    for k in range(-4,5): voluta(.207*k,2.23,.207,.092,1 if k%2 else -1)
    cimasa(2.38,2.09)
    anello(0,2.69,.14,.18,.045)
    for s in (-1,1): anello(s*.256,2.61,.14,.088,.028)

def tredici():
    for s in (-1,1):
        x=.734*s
        stipite(x,.268,.24,2.048)
        anello(x,1.04,.16,.085,.014)
        for j in range(8):
            t=j*pi/4
            tubo(mat,[(x,-.163,1.04),(x+.065*cos(t),-.17,1.04+.065*sin(t))],.012)
    pietra(0,2.1,1.74,.17,.186)
    pietra(0,2.27,1.8,.036,.219)
    pietra(0,2.306,1.73,.306,.16)
    scolpisci(0,2.306,1.72,.306,.16,fregi,(12,520,1351,761),.041)
    cimasa(2.612,1.87)

def imbotti(r,h,tondo):
    # Il piano del muro passa a -9 cm. Il retro arriva a 34 cm nel vano.
    for s in (-1,1):
        cassa(mat,(s*(r+.6)/2,.118,-.12),(r-.6,.266,2.225),sm=.004,taglia=None)
    if tondo:
        # Rivestimento curvo continuo fra archivolto e legno.
        def volta(u,v):
            return -.6*cos(pi*u),-.103+.353*v,2.1+.6*sin(pi*u)
        foglio(mat,volta,64,1,sp=.018)
        for s in (-1,1):
            cassa(mat,(s*(r+.6)/2,.118,2.1),(r-.6,.266,.61),taglia=None)
    quota=2.7 if tondo else 2.1
    cassa(mat,(0,.118,quota),(2*r,.266,h-quota),sm=.004,taglia=None)
    # Battuta continua sui due lati della soglia esistente.
    for s in (-1,1):
        cassa(mat,(s*.574,.095,-.08),(.054,.29,2.18),sm=.006,taglia=None)

for j,fn in enumerate([richermo,undici,arco,sacco,tredici]):
    mat='marmo' if fn==sacco else 'ardesia'
    O.clear()
    fn()
    if fn==richermo: imbotti(.948,2.78,False)
    if fn==undici: imbotti(.824,2.78,False)
    if fn==arco: imbotti(.96,3.16,True)
    if fn==tredici: imbotti(.864,2.72,False)
    bpy.ops.object.select_all(action='DESELECT')
    for o,_ in O: o.select_set(True)
    bpy.context.view_layer.objects.active=O[0][0]
    bpy.ops.object.join()
    obj=bpy.context.object
    obj.name=fn.__name__
    obj.location.x=j*2.6
    print(obj.name,len(obj.data.vertices))
out=here.parent/'cache'
out.mkdir(exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'portali.blend'),compress=True)
for o in bpy.context.scene.objects: o.location.x=0
bpy.ops.export_scene.gltf(filepath=str(out/'portali.glb'),export_materials='NONE',export_yup=True)
