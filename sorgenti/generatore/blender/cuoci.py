"""Costruisce le stanze, cuoce la luce del giorno (dalla porta) e quella dei fuochi, salva triangoli e ingombri.
Blender -b -P cuoci.py -- cartella_uscita [stanza ...] [--foto]"""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils.kdtree import KDTree
from base import *; import base, botteghe as B
MAT['fronte'] = MAT['muro']
a = sys.argv[sys.argv.index('--')+1:]; OUT = a[0]; os.makedirs(OUT, exist_ok=True); foto = '--foto' in a; solo = [q for q in a[1:] if not q.startswith('--')]; SPP = 24 if '--bozza' in a else 400
def cicli():
    s = bpy.context.scene; s.render.engine = 'CYCLES'
    try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', d.type != 'CPU') for d in p.devices]; s.cycles.device = 'GPU'
    except Exception as e: print('senza GPU', e)
    s.cycles.samples = SPP; s.cycles.max_bounces = 8; s.cycles.diffuse_bounces = 8; s.cycles.sample_clamp_indirect = 4; s.cycles.use_denoising = False; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0; return s
def cuoci(ob, nome, luci, tutte):
    for l in tutte: l.hide_render = l not in luci
    A = ob.data.color_attributes; A.new(nome, 'FLOAT_COLOR', 'CORNER'); A.active_color = A[nome]; A.render_color_index = list(A.keys()).index(nome); bpy.context.scene.render.bake.target = 'VERTEX_COLORS'; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS'); v = np.empty(len(ob.data.loops)*4, np.float32); A[nome].data.foreach_get('color', v); return v.reshape(-1, 4)[:, :3].mean(1)
for k, f in enumerate(B.STANZE):
    if solo and f.__name__ not in solo: continue
    t0 = time.time(); pulisci(); base._pila[:] = [Matrix.Identity(4)]; seme(1525+31*k); f(); s = cicli()
    luci = []; ld = bpy.data.lights.new('porta', 'AREA'); ld.shape = 'RECTANGLE'; ld.size = 1.6; ld.size_y = 2.0; ld.energy = 1.6*2.0*math.pi; lo = bpy.data.objects.new('porta', ld); lo.location = (0, .012, 1.05); lo.rotation_euler = (math.pi/2, 0, 0); s.collection.objects.link(lo)
    if (lo.rotation_euler.to_matrix() @ Vector((0, 0, -1))).y < 0: lo.rotation_euler = (-math.pi/2, 0, 0)
    for q in FUOCHI: l = bpy.data.lights.new('f', 'POINT'); l.energy = q['w']; l.shadow_soft_size = max(.02, q['r']*.6); o = bpy.data.objects.new('f', l); o.location = Vector(q['p'])+Vector((0, 0, .05)); s.collection.objects.link(o); luci.append(o)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o, _ in O]; bpy.context.view_layer.objects.active = O[0][0]; n_ = len(O); bpy.ops.object.join(); ob = bpy.context.view_layer.objects.active; me = ob.data
    tri = ob.modifiers.new('t', 'TRIANGULATE'); tri.keep_custom_normals = True; bpy.ops.object.modifier_apply(modifier='t'); me = ob.data; [setattr(q, 'cast_shadow', True) for q in ()]
    def leggi(me):
        nl = len(me.loops); vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', co); N = np.empty(nl*3, np.float32); me.corner_normals.foreach_get('vector', N); return co.reshape(-1, 3)[vi], N.reshape(-1, 3)
    t1 = time.time(); fonti = [('giorno', [lo])]+([('fuoco', luci)] if luci else []); A1 = [cuoci(ob, n, l, [lo]+luci) for n, l in fonti]; P, N = leggi(me); nl = len(P)
    U = np.empty(nl*2, np.float32); me.uv_layers['u'].data.foreach_get('uv', U); U = U.reshape(-1, 2); C = np.empty(nl*4, np.float32); me.color_attributes['tinta'].data.foreach_get('color', C); C = C.reshape(-1, 4)[:, :3]; mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi); nomi = [m.name for m in me.materials]
    # muri, teli e fogli hanno una faccia sola e il verso e' casuale: si cuoce anche il rovescio e vale il lato in luce
    vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi); me.flip_normals(); A2 = [cuoci(ob, n+'_r', l, [lo]+luci) for n, l in fonti]; v2 = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', v2)
    t1_, t2_ = vi.reshape(-1, 3), v2.reshape(-1, 3); pos = np.argmax(t1_[:, :, None] == t2_[:, None, :], 2)+3*np.arange(len(t1_))[:, None]; pos = pos.ravel(); assert (v2[pos] == vi).all()
    key = np.c_[np.round(P*400), np.round(N*6)].astype(np.int32); _, ids = np.unique(key, axis=0, return_inverse=True); ids = ids.ravel(); m = ids.max()+1; cont = np.bincount(ids, minlength=m); T3 = ids.reshape(-1, 3); da = np.concatenate([T3[:, [0, 1, 2]].T.ravel(), T3[:, [1, 2, 0]].T.ravel()]); aa = np.concatenate([T3[:, [1, 2, 0]].T.ravel(), T3[:, [0, 1, 2]].T.ravel()])
    pezzo = np.arange(m)
    while True:
        q = pezzo.copy(); np.minimum.at(q, da, pezzo[aa]); q = q[q]
        if (q == pezzo).all(): break
        pezzo = q
    C3 = np.zeros((m, 3)); C3[ids] = P
    def isolati(x):
        """un pezzo con tutti i vertici dentro altri pezzi (una traversa fra due gambe) prende la luce dei punti piu' vicini"""
        mx = np.zeros(m); np.maximum.at(mx, pezzo, x); soglia = np.percentile(x, 50)*.12; buio = mx[pezzo] < soglia
        if not buio.any(): return x
        buoni = np.flatnonzero(x > soglia); kd = KDTree(len(buoni)); [kd.insert(C3[i], k) for k, i in enumerate(buoni)]; kd.balance(); x = x.copy()
        for i in np.flatnonzero(buio): x[i] = .6*np.mean([x[buoni[k]] for _, k, _ in kd.find_n(C3[i], 14)])
        return x
    def liscia(x):
        """media fra gli angoli uguali; i punti rimasti dentro un altro pezzo (neri) prendono la luce dei vicini; poi una sfumatura leggera"""
        x = np.bincount(ids, x, m)/cont
        for _ in range(25):
            nm = np.bincount(da, x[aa], m)/np.maximum(np.bincount(da, minlength=m), 1); w = x[aa] > .15*nm[da]; vm = np.bincount(da[w], x[aa][w], m)/np.maximum(np.bincount(da[w], minlength=m), 1); bad = x < .22*vm; x = np.where(bad, vm*.92, x)
        x = isolati(x)
        for _ in range(2): nm = np.bincount(da, x[aa], m)/np.maximum(np.bincount(da, minlength=m), 1); x = .6*x+.4*nm
        return x[ids]
    L_ = [liscia(np.maximum(p, q[pos])) for p, q in zip(A1, A2)]; G = L_[0]; Fu = L_[1] if luci else G*0
    # fuori: x, z in alto -> y in alto; verso l'interno = -z
    ax = lambda V: np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1); out = {}
    for i, m in enumerate(nomi):
        q = np.repeat(mi == i, 3)
        if q.any(): out[m+'|P'], out[m+'|N'], out[m+'|U'], out[m+'|C'], out[m+'|L'] = ax(P[q]), ax(N[q]), U[q], C[q], np.stack([G[q], Fu[q]], 1)
    np.savez(os.path.join(OUT, f'st_{k:02d}_{f.__name__}.npz'), **out); json.dump(dict(nome=f.__name__, urti=[[round(v, 3) for v in (u[0], u[2], -u[4], u[3], u[5], -u[1])] for u in URTI], fuochi=[dict(p=[q['p'][0], q['p'][2], -q['p'][1]], r=q['r'], t=q['t']) for q in FUOCHI]), open(os.path.join(OUT, f'st_{k:02d}_{f.__name__}.json'), 'w'))
    print('STANZA', f.__name__, 'pezzi', n_, 'triangoli', len(me.polygons), 'giorno', np.percentile(G, [50, 99]).round(3), 'fuoco', np.percentile(Fu, [50, 99]).round(3), 'costruita in', round(t1-t0, 1), 'cotta in', round(time.time()-t1, 1), flush=True)
    if foto:
        lo.hide_render = False; [setattr(l, 'hide_render', False) for l in luci]; lo.data.energy *= 22; cd = bpy.data.cameras.new('c'); cd.lens = 17; cd.clip_start = .02; c_ = bpy.data.objects.new('c', cd); s.collection.objects.link(c_); c_.location = (.15, .12, 1.65); c_.rotation_euler = (math.radians(82), 0, 0); s.camera = c_; s.render.resolution_x, s.render.resolution_y = 1100, 760; s.cycles.samples = 48; s.cycles.use_denoising = True; s.view_settings.view_transform = 'AgX'; s.view_settings.exposure = 1.2; s.render.filepath = os.path.join(OUT, f'{k:02d}_{f.__name__}.png'); bpy.ops.render.render(write_still=True)
