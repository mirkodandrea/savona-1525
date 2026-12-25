"""Insegne di bottega: tavole dipinte (pitture generate, atlante insegne) appese a staffe di ferro battuto, e insegne-oggetto. Blender -b -P insegne.py -- uscita
x lungo il muro, y verso la strada, z in alto; z = 0 e' il centro della tavola."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mobili import *; import base, botteghe as B
OUT = sys.argv[sys.argv.index('--')+1]; os.makedirs(OUT, exist_ok=True)
# nome: (forma, riquadro nell'atlante 2048 x 2560: x, y dall'alto, larghezza, altezza)
A = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'atlante_insegne.json'))); YB = .60        # distanza del centro della tavola dal muro
def staffa(z, L=.98):
    ferro = (1, .95, .9); cassa('ferro', (0, .012, z-.26), (.05, .022, .36), ferro, sm=.004); asse('ferro', (0, 0, z), (0, L, z), .020, .020, ferro); tubo('ferro', [(0, L+.05*math.sin(t)*(1-t/9)-.01, z+.045-.05*math.cos(t)*(1-t/9)) for t in np.linspace(0, 6.6, 18)], [.010-.0003*i for i in range(18)], ferro, 7)
    tubo('ferro', [(0, .02+.50*t, z-.24+.24*(1-math.cos(t*pi_/2))**.8 if t > 0 else z-.24) for t in np.linspace(0, 1, 11)], .008, ferro, 7); tubo('ferro', [(0, .14+(.075-.0085*t)*math.cos(t*1.02+2.4), z-.09+(.075-.0085*t)*math.sin(t*1.02+2.4)) for t in np.linspace(0, 7.6, 30)], .0065, ferro, 6)
    for zz in (z-.22, z-.06): tornio('ferro', (0, 0, 0), [(.012, 0), (.012, .004), (.006, .010), (0, .011)], ferro, 8, M=tr((0, .022, zz), rx=-pi_/2))
pi_ = math.pi
def anelli(z0, z1, ys):
    for y in ys: tubo('ferro', [(0, y+.013*math.cos(t), z1+.012+.022*math.sin(t)) for t in np.linspace(0, 6.283, 11)[:-1]], .0042, n=6, chiuso=True); tubo('ferro', [(0, y, z0-.02), (0, y, z1-.004)], .005, n=6); tubo('ferro', [(.012*math.cos(t), y, z0-.03+.014*math.sin(t)) for t in np.linspace(0, 6.283, 9)[:-1]], .004, n=5, chiuso=True)
def contorno(forma, w, h, n=28):
    if forma == 'tondo': return [(w/2*math.cos(t), h/2*math.sin(t)) for t in np.linspace(0, 6.2832, 41)[:-1]]
    if forma == 'arco': r = w/2; return [(-r, -h/2), (r, -h/2)]+[(r*math.cos(t), h/2-r+r*math.sin(t)) for t in np.linspace(0, pi_, 21)]
    return [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]
def tavola(nome):
    forma, (x, y, a, b) = A[nome]; w = .64 if a == b else .56; h = w*b/a; pts = contorno(forma, w, h); m = .012
    for lato in (-1, 1):          # le due facce dipinte, entrambe leggibili
        bm = bmesh.new(); U = bm.loops.layers.uv.new('u'); V = [bm.verts.new((lato*.0165, YB+lato*p, q)) for p, q in pts]; c = bm.verts.new((lato*.0165, YB, 0)); uv = lambda p, q: ((x+a*(m+(1-2*m)*(p/w+.5)))/2048, 1-(y+b*(m+(1-2*m)*(.5-q/h)))/2560)
        for i in range(len(V)):
            j = (i+1) % len(V); f = bm.faces.new((c, V[i], V[j]))
            for l, t in zip(f.loops, ((0, 0), pts[i], pts[j])): l[U].uv = uv(*t)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if sum(f.normal.x for f in bm.faces)*lato < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
        emetti2(bm)
    # anima di legno e cornice modanata, con reggetta di ferro nel mezzo
    foglio('legno', lambda u, v: (lambda p: Vector(((v-.5)*.036, YB+p[0], p[1])))(pts[int(round(u*len(pts))) % len(pts)]), len(pts), 1, (.55, .42, .32), liscio=30)
    pc = [(p*(1+.018/w*2), q*(1+.018/h*2)) for p, q in pts]; k = len(pc); col = (.62, .40, .24)
    for s in (-1, 1): tubo('legno', [(s*.017, YB+p, q) for p, q in pc], .015, col, 8, chiuso=True) if forma == 'tondo' else [asse('legno', (s*.014, YB+pc[i][0], pc[i][1]), (s*.014, YB+pc[(i+1) % k][0], pc[(i+1) % k][1]), .030, .030, col, su=(1, 0, 0), sm=.008) for i in range(k)]
    z1 = h/2+.13; ys = (YB,) if forma != 'retto' else (YB-w*.36, YB+w*.36); zt = h/2+.03; staffa(z1); anelli(zt, z1, ys)
def emetti2(bm):
    me = bpy.data.meshes.new('insegna'); bm.to_mesh(me); bm.free(); at = me.color_attributes.new('tinta', 'FLOAT_COLOR', 'CORNER'); at.data.foreach_set('color', np.ones(len(me.loops)*4, np.float32)); me.materials.append(bpy.data.materials['insegna']); o = bpy.data.objects.new('insegna', me); bpy.context.scene.collection.objects.link(o); O.append((o, 'insegna'))
def appeso(f, z0=.24, z1=.38):
    staffa(z1); anelli(z0, z1, (YB,)); f()
def frasca():
    """ramo di alloro legato: la "frasca" che segnalava il vino a minuto"""
    asse('legno', (0, 0, .30), (0, .85, .52), .035, .035, (.6, .5, .4))
    for k in range(90):
        t = R.random(); a = R.uniform(0, 6.28); L = R.uniform(.16, .34); y0, z0 = .52+.32*t, .435+.08*t; d = Vector((math.cos(a)*.7, math.sin(a)*.5+.15, -.55+R.uniform(-.35, .45))).normalized(); p0 = Vector((0, y0, z0)); tubo('legno', [p0, p0+d*L*.5, p0+d*L+Vector((0, 0, -.03))], [.004, .003, .0015], (.4, .42, .25), 4)
        for j in range(8):
            q = p0+d*L*(.25+.1*j)+Vector((0, 0, -.03*(.1*j)**2)); s = d.cross(Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1)))).normalized(); e = (d*.6+s*(1 if j % 2 else -1)*.8).normalized(); w = e.cross(d).cross(e).normalized()*.013; ll = R.uniform(.055, .08); foglio('foglia', lambda u, v: q+e*ll*v+w*(2*u-1)*math.sin(pi_*min(1, v*.94+.05))-Vector((0, 0, .012*v*v)), 2, 3, tuple(c*R.uniform(.7, 1.3) for c in (1, 1, .9)))
def bacini():
    for k, dy in enumerate((-.0, )):
        with qui((0, YB, .235-.17), 0, 0, pi_/2): B.bacile(.17)
def stivale():
    with qui((0, YB+.08, -.20), 0, 0, 0, 1.25): scarpa((.62, .16, .10), .42)
def cappello():
    with qui((0, YB, .02), 0, 0, 0, 1.55): berretto(GRANA)
def ferro():
    with qui((0, YB, .22), pi_/2, 0, 0, 2.6): ferro_cavallo()
def botticella():
    with qui((0, YB, -.08), 0): botte(.36, .15, True, cerchi='ferro')
def grida():
    """bando manoscritto inchiodato: x lungo il muro"""
    foglio('scritti', lambda u, v: Vector(((u-.5)*.30, .012+.010*math.sin(u*5+1)*math.sin(v*6)+.02*max(0, .18-v)*u, (v-.5)*.46)), 10, 14, uv=lambda a, b: (.008+.374*a, .042+.915*b)); [tornio('ferro', (0, 0, 0), [(.006, .0), (.004, .006), (0, .007)], n=7, M=tr((x, .014, z), rx=-pi_/2)) for x in (-.135, .135) for z in (-.215, .215)]
PEZZI = [('insegna', n, lambda n=n: tavola(n)) for n in A]+[('insegna', n, f) for n, f in (('o_frasca', frasca), ('o_bacile', lambda: appeso(bacini)), ('o_stivale', lambda: appeso(stivale, .40, .50)), ('o_berretto', lambda: appeso(cappello, .22)), ('o_ferro', lambda: appeso(ferro, .24)), ('o_botte', lambda: appeso(botticella, .27)))]+[('grida', 'grida', grida)]
elenco = []
for k, (tipo, nome, f) in enumerate(PEZZI):
    pulisci(); base._pila[:] = [Matrix.Identity(4)]; seme(900+k); f(); out = {}; dg = bpy.context.evaluated_depsgraph_get()
    for mt in sorted({m for _, m in O}):
        X = {q: [] for q in 'PNCU'}
        for o, m in O:
            if m != mt: continue
            me = o.data; bm = bmesh.new(); bm.from_mesh(me); me2 = me; bm.free(); mod = o.modifiers.new('t', 'TRIANGULATE'); mod.keep_custom_normals = True; bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); n = len(e.loops); vi = np.empty(n, np.int32); e.loops.foreach_get('vertex_index', vi); co = np.empty(len(e.vertices)*3, np.float32); e.vertices.foreach_get('co', co); N = np.empty(n*3, np.float32); e.corner_normals.foreach_get('vector', N); C = np.empty(n*4, np.float32); e.color_attributes['tinta'].data.foreach_get('color', C); U = np.empty(n*2, np.float32); e.uv_layers[0].data.foreach_get('uv', U) if len(e.uv_layers) else U.fill(0); ax = lambda V: np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1); X['P'].append(ax(co.reshape(-1, 3)[vi])); X['N'].append(ax(N.reshape(-1, 3))); X['C'].append(C.reshape(-1, 4)[:, :3]); X['U'].append(U.reshape(-1, 2))
        for q in 'PNCU': out[f'{mt}|{q}'] = np.concatenate(X[q])
    np.savez(os.path.join(OUT, f'ins_{nome}.npz'), **out); elenco.append([tipo, nome]); print('INSEGNA', nome, sum(len(v)//3 for q, v in out.items() if q.endswith('P')), flush=True)
json.dump(elenco, open(os.path.join(OUT, 'insegne.json'), 'w'))
