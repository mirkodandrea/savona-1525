import sys,os; exec(open(os.path.dirname(os.path.abspath(__file__))+'/testa.py').read())
# la mano sinistra stesa, vista dal dorso e dal palmo, per chi la dipinge. MANO: terna della vista (origine, destra, su, verso chi guarda), usata anche da dipingi.py
def terna():
    h=RIP[IX['hand_l']]; m=RIP[IX['middle_01_l']]; i=RIP[IX['index_01_l']]; p=RIP[IX['pinky_01_l']]; su=(m-h)/np.linalg.norm(m-h); n=np.cross(i-p,su); n/=np.linalg.norm(n); return h+su*.090,np.cross(su,n),su,n
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; o=fai_mani(); m=bpy.data.materials.new('m'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs[0].default_value=(.60,.43,.34,1); b.inputs['Roughness'].default_value=.8; o.data.materials.append(m)
    luce_prova(S); S.world.node_tree.nodes['Background'].inputs[0].default_value=(.75,.75,.75,1); [setattr(l,'energy',1.0) for l in bpy.data.lights]
    O,X,Y,N=terna(); C=lambda v:Vector((v[0],-v[2],v[1]))
    for n,s in (('dorso',1),('palmo',-1)):
        cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; cam.type='ORTHO'; cam.ortho_scale=.23; cam.clip_start=.01; z=C(N*s); y=C(Y); x=y.cross(z); from mathutils import Matrix
        M=Matrix((x,y,z)).transposed().to_4x4(); M.translation=C(O)+z*1.0; co.matrix_world=M; S.render.resolution_x=S.render.resolution_y=1024; S.render.filepath=f'{LAV}/vista_mano_{n}.png'; bpy.ops.render.render(write_still=True)
