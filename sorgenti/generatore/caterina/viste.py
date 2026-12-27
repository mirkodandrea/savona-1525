# le viste in creta da mandare a chi dipinge: fronte e tre quarti, ortografiche, luce piatta. Le stesse camere servono poi a riportare la pittura sulla testa (dipingi.py)
import sys,os; exec(open(os.path.dirname(os.path.abspath(__file__))+'/testa.py').read())
VISTE={'fronte':((0,1.462,2),(0,1.462,0),.200),'trequarti':((1.55,1.462,1.30),(0,1.462,.055),.200),'mano_dorso':None}
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; o=fai_testa(); P,F,D=pezzo([1]); e=maglia('occhi',P,F,D,1)
    for q,c in ((o,(.60,.43,.34)),(e,(.8,.8,.78))): m=bpy.data.materials.new('m'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs[0].default_value=(*c,1); b.inputs['Roughness'].default_value=.8; q.data.materials.append(m)
    luce_prova(S); S.world.node_tree.nodes['Background'].inputs[0].default_value=(.75,.75,.75,1); [setattr(l,'energy',1.0) for l in bpy.data.lights]
    for n in ('fronte','trequarti'): c,l,s=VISTE[n]; foto(S,f'{LAV}/vista_{n}.png',c,l,s,w=1024,h=1024)
