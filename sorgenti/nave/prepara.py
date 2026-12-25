"""Blender 5.2: Blender -b --factory-startup -P nave/prepara.py [-- prova]. Monta le forme di forme.npz coi materiali, cuoce l'ombra di contatto nei colori dei vertici, scrive caracca.glb e caracca.blend e due anteprime."""
import bpy as b, numpy as np, sys
from pathlib import Path
from mathutils import Vector
D = Path(__file__).resolve().parent; data = np.load(D/'forme.npz'); prova = 'prova' in sys.argv
b.ops.wm.read_factory_settings(use_empty=True); sc = b.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
MAT = {'fasciame': (.85, 0, .9), 'Carena': (.8, 0, .9), 'trave': (.85, 0, .8), 'coperta': (.85, 0, .8), 'vela': (.95, 0, .3), 'ferro': (.62, .35, 0), 'canapa': (.92, 0, 0), 'corno': (.35, 0, 0), 'bandiera': (.9, 0, 0)}
def materiale(k):
    m = b.data.materials.new(k); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links.new; s = N['Principled BSDF']; rug, met, nor = MAT[k]; s.inputs['Roughness'].default_value = rug; s.inputs['Metallic'].default_value = met; m.use_backface_culling = k not in ('vela', 'bandiera')
    vc = N.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; f = {'Carena': 'pece'}.get(k, k)
    if nor:
        def tex(n):
            t = N.new('ShaderNodeTexImage'); t.image = b.data.images.load(str(D/'tex'/f'{f}_{n}.jpg'), check_existing=True)
            if n != 'diff': t.image.colorspace_settings.name = 'Non-Color'
            return t.outputs[0]
        x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; L(tex('diff'), x.inputs[6]); L(vc.outputs[0], x.inputs[7]); L(x.outputs[2], s.inputs['Base Color'])
        n = N.new('ShaderNodeNormalMap'); n.inputs[0].default_value = nor; L(tex('nor'), n.inputs['Color']); L(n.outputs[0], s.inputs['Normal']); q = N.new('ShaderNodeSeparateColor'); L(tex('arm'), q.inputs[0]); L(q.outputs[1], s.inputs['Roughness'])
    else: L(vc.outputs[0], s.inputs['Base Color'])
    return m
mat = {k: materiale(k) for k in MAT}; rad = {}
xyz = lambda a: a.reshape(-1, 3)[:, [0, 2, 1]]*[1, -1, 1]
for key in data.files:
    if not key.endswith('|P'): continue
    n, k, _ = key.split('|')
    if n not in rad: rad[n] = b.data.objects.new(n, None); sc.collection.objects.link(rad[n])
    P, NN, U, C = (data[f'{n}|{k}|{q}'] for q in 'PNUC'); nt = len(P); E = data[f'{n}|{k}|E'].ravel() if f'{n}|{k}|E' in data else np.zeros(nt*3); me = b.data.meshes.new(f'{n}_{k}'); q = xyz(P); _, i, inv = np.unique(np.round(np.c_[q, NN.reshape(-1, 3), U.reshape(-1, 2), C.reshape(-1, 3), E], 4), axis=0, return_index=True, return_inverse=True)
    T = inv.reshape(-1, 3); T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; nt = len(T)      # via i triangoli nulli: mandano in crisi le normali
    me.from_pydata(q[i].tolist(), [], T.tolist()); me.update(); me.polygons.foreach_set('use_smooth', np.ones(nt, bool)); lo = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', lo)
    assert len(me.polygons) == nt, (key, len(me.polygons), nt)
    me.normals_split_custom_set_from_vertices(xyz(NN)[i].tolist()); me.uv_layers.new(name='UV').data.foreach_set('uv', (U.reshape(-1, 2)[i][lo]).astype('f').ravel())
    if k == 'vela': me.uv_layers.new(name='Sventola').data.foreach_set('uv', np.repeat(E[i][lo], 2).astype('f')); me.uv_layers.active_index = 0
    c = me.color_attributes.new(name='Col', type='FLOAT_COLOR', domain='POINT'); c.data.foreach_set('color', np.c_[C.reshape(-1, 3)[i], np.ones(len(i))].astype('f').ravel()); me.materials.append(mat[k])
    o = b.data.objects.new(f'{n}_{k}', me); sc.collection.objects.link(o); o.parent = rad[n]
# ombra di contatto (occlusione entro 3 metri), non sulle corde ne' sulle bandiere
sc.world = b.data.worlds.new('Cielo'); sc.world.use_nodes = True; sc.world.light_settings.distance = 3.0
rad['barca'].location = (0, 400, 0); b.context.view_layer.update(); sc.cycles.samples = 16 if prova else 64; sc.render.bake.target = 'VERTEX_COLORS'
for o in list(sc.objects):
    if o.type != 'MESH' or o.name.split('_')[1] in ('canapa', 'bandiera', 'corno'): continue
    me = o.data; a = me.color_attributes.new(name='AO', type='FLOAT_COLOR', domain='POINT'); me.color_attributes.active_color = a; b.ops.object.select_all(action='DESELECT'); o.select_set(True); b.context.view_layer.objects.active = o; b.ops.object.bake(type='AO', target='VERTEX_COLORS')
    n = len(me.vertices); A = np.empty(n*4, 'f'); a.data.foreach_get('color', A); c = me.color_attributes['Col']; C = np.empty(n*4, 'f'); c.data.foreach_get('color', C); C = C.reshape(-1, 4); f = A.reshape(-1, 4)[:, :1]; f = np.clip(f*1.12, 0, 1)
    f = (.55+.45*f) if o.name.endswith('vela') else .16+.84*f**1.15
    C[:, :3] *= f; c.data.foreach_set('color', C.ravel()); print(o.name, 'ombra media', round(float(f.mean()), 3)); me.color_attributes.remove(me.color_attributes['AO']); me.color_attributes.active_color = me.color_attributes['Col']; me.color_attributes.render_color_index = 0
rad['barca'].location = (0, 0, 0); b.ops.object.select_all(action='DESELECT')
for o in sc.objects: o.select_set(True)
b.ops.export_scene.gltf(filepath=str(D/'caracca.glb'), use_selection=True, export_vertex_color='ACTIVE', export_image_format='AUTO', export_yup=True)
rad['barca'].location = (-23, -.6, 0)
W = sc.world.node_tree.nodes['Background']; W.inputs[0].default_value = (.42, .56, .75, 1); W.inputs[1].default_value = .8
def mira(o, a): o.rotation_euler = (Vector(a)-o.location).to_track_quat('-Z', 'Y').to_euler()
b.ops.object.light_add(type='SUN', location=(-24, -14, 13)); s = b.context.object; s.data.energy = 4.5; s.data.angle = .02; s.data.color = (1, .80, .58); mira(s, (0, 0, 0))
b.ops.mesh.primitive_plane_add(size=1500); m = b.data.materials.new('Mare | solo anteprima'); m.use_nodes = True; q = m.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = (.01, .05, .075, 1); q.inputs['Roughness'].default_value = .18; b.context.object.data.materials.append(m)
b.ops.object.camera_add(); cam = sc.camera = b.context.object; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.resolution_x, sc.render.resolution_y = 1400, 900; sc.render.image_settings.file_format = 'JPEG' if prova else 'PNG'
VISTE = {'anteprima': ((-34, -40, 13), (1, 0, 9.5), 40), 'poppa': ((-30, -14, 3.), (0, 0, 6.5), 40), 'prua': ((38, -26, 7), (3, 0, 9), 42), 'coperta': ((-14, -15, 17), (3, 0, 3), 38)}
b.context.preferences.filepaths.save_version = 0
if not prova: b.ops.file.pack_all(); b.ops.wm.save_as_mainfile(filepath=str(D/'caracca.blend'))
for n, (p, a, l) in VISTE.items():
    if not prova and n in ('prua', 'coperta'): continue
    cam.location = p; mira(cam, a); cam.data.lens = l; sc.cycles.samples = 24; sc.render.filepath = str((D.parent.parent/'nave_prove' if prova else D)/((n if not prova else 'bl_'+n))); b.ops.render.render(write_still=True)
