import bpy,sys,numpy as np,math
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; z=np.load(a[0]); tipi=[int(q) for q in a[2].split(',')]; bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
P,T,t,U=z['P'],z['T'],z['t'],z['U']; C=lambda v:(v[0],-v[2],v[1])
for q in tipi:
    f=T[t[T[:,0]]==q]; us,inv=np.unique(f,return_inverse=True); me=bpy.data.meshes.new(str(q)); me.from_pydata([C(P[i]) for i in us],[],inv.reshape(-1,3).tolist()); o=bpy.data.objects.new(str(q),me); S.collection.objects.link(o); [setattr(p,'use_smooth',True) for p in me.polygons]
    m=bpy.data.materials.new(str(q)); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.6,.45,.36,1) if q==0 else (.3,.35,.5,1); me.materials.append(m)
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.6,1); su=bpy.data.lights.new('s','SUN'); su.energy=3; so=bpy.data.objects.new('s',su); S.collection.objects.link(so); so.rotation_euler=(.8,.3,.5)
S.render.engine='CYCLES'; S.cycles.samples=16; S.render.resolution_x=S.render.resolution_y=600; cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; cam.type='ORTHO'
for n,c0,l0,s in (('fronte',(0,1.49,2),(0,1.49,0),.30),('lato',(2,1.49,.03),(0,1.49,.03),.30),('tre',(1.4,1.6,1.4),(0,1.48,.03),.30),('mano',(1.0,1.4,1.2),(.48,1.0,.2),.30),('corpo',(1,1.2,3),(0,.85,0),1.8)):
    co.location=C(c0); co.rotation_euler=(Vector(C(l0))-Vector(C(c0))).to_track_quat('-Z','Y').to_euler(); cam.ortho_scale=s; S.render.filepath=a[1]+'_'+n+'.png'; bpy.ops.render.render(write_still=True)
