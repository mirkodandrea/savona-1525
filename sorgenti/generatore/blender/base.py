"""Attrezzi per modellare in Blender gli interni e le insegne: forme smussate, UV in metri, tinta per vertice, ingombri per gli urti.
Metri; x lungo la facciata, y verso l'interno, z in alto."""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix
# colore medio e ruvidita' dei materiali: servono solo alla cottura della luce, nel visore ci sono le superfici vere
MAT = dict(muro=(.72, .66, .56), pietra=(.42, .40, .36), mattone=(.42, .22, .14), cotto=(.42, .20, .12), ardesia=(.165, .16, .15), terra=(.25, .19, .13), legno=(.30, .20, .12), noce=(.165, .10, .062), lana=(.62, .60, .56), tela=(.66, .62, .53), cuoio=(.30, .16, .08), vimini=(.42, .29, .16), ferro=(.10, .095, .09), rame=(.55, .27, .15), ottone=(.60, .42, .16), ceramica=(.70, .64, .52), albarelli=(.70, .68, .62), graffita=(.50, .38, .20), laggioni=(.36, .38, .36), pane=(.48, .30, .15), carta=(.68, .60, .46), scritti=(.68, .60, .46), insegna=(.35, .22, .12), cera=(.78, .70, .52), vetro=(.55, .62, .55), brace=(.9, .25, .05), foglia=(.13, .16, .06), marmo=(.70, .68, .64), corno=(.40, .33, .22))
O = []            # (oggetto, materiale)
URTI = []; FUOCHI = []
R = random.Random(1525)
def seme(k): R.seed(k); np.random.seed(k & 0xffff)
def pulisci():
    bpy.ops.wm.read_factory_settings(use_empty=True); O.clear(); URTI.clear(); FUOCHI.clear()
    for n, c in MAT.items():
        m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; a = t.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'tinta'; x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[6].default_value = (*c, 1)
        t.links.new(a.outputs['Color'], x.inputs[7]); t.links.new(x.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .8
def tr(p=(0, 0, 0), rz=0, rx=0, ry=0, s=1): return Matrix.Translation(p) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Diagonal((*((s,)*3 if isinstance(s, (int, float)) else s), 1))
_pila = [Matrix.Identity(4)]
class qui:
    """with qui(p, rz): ... sposta tutto cio' che si costruisce dentro"""
    def __init__(s, p=(0, 0, 0), rz=0, rx=0, ry=0, s_=1): s.m = tr(p, rz, rx, ry, s_)
    def __enter__(s): _pila.append(_pila[-1] @ s.m)
    def __exit__(s, *a): _pila.pop()
def emetti(bm, mat, col=(1, 1, 1), M=None, liscio=38, uv='metri', var=.10, taglia=None):
    """chiude una forma: UV cubiche in metri (o gia' date), tinta con un po' di variazione, spigoli vivi oltre l'angolo dato"""
    if M is not None: bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    if taglia:            # vertici abbastanza fitti da portare la luce
        for _ in range(7):
            e = [q for q in bm.edges if q.calc_length() > taglia*1.35]
            if not e: break
            bmesh.ops.subdivide_edges(bm, edges=e, cuts=1, use_grid_fill=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces) if uv != 'fermo' else None
    if uv in ('metri', 'fermo') and not bm.loops.layers.uv.get('u'):
        U = bm.loops.layers.uv.new('u'); a, b = R.uniform(0, 9), R.uniform(0, 9); d = [max(v.co[i] for v in bm.verts)-min(v.co[i] for v in bm.verts) for i in range(3)]; lungo = d.index(max(d))
        for f in bm.faces:
            n = f.normal; k = max(range(3), key=lambda i: abs(n[i])); i, j = [q for q in range(3) if q != k]
            if mat in ('legno', 'noce') and lungo == i: i, j = j, i          # la vena corre nel lungo del pezzo (v della superficie)
            if mat not in ('legno', 'noce') and k != 2: i, j = [q for q in range(3) if q != k and q != 2]+[2]
            for l in f.loops: l[U].uv = (l.vert.co[i]+a, l.vert.co[j]+b)
    bmesh.ops.transform(bm, matrix=_pila[-1], verts=bm.verts)
    if _pila[-1].determinant() < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    me = bpy.data.meshes.new(mat); k = 1+R.uniform(-var, var); c = tuple(max(0, q*k*(1+R.uniform(-.025, .025))) for q in col)
    bm.to_mesh(me); bm.free(); A = me.color_attributes.new('tinta', 'FLOAT_COLOR', 'CORNER'); A.data.foreach_set('color', np.tile([*c, 1], len(me.loops)).astype(np.float32))
    me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(liscio)); me.materials.append(bpy.data.materials[mat]); o = bpy.data.objects.new(mat, me); bpy.context.scene.collection.objects.link(o); O.append((o, mat)); return o
def urto(x0, x1, y0, y1, z1, z0=0):
    M = _pila[-1]; P = [M @ Vector((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; URTI.append([min(p[i] for p in P) for i in range(3)]+[max(p[i] for p in P) for i in range(3)])
def fuoco(p, r, tipo='candela', luce=None): q = _pila[-1] @ Vector(p); FUOCHI.append(dict(p=[round(v, 3) for v in q], r=r, t=tipo, w=luce if luce is not None else dict(candela=5, lume=8, camino=150, forgia=190, forno=120)[tipo]))
# ---- forme
def cassa(mat, c, d, col=(1, 1, 1), sm=.006, rz=0, rx=0, ry=0, seg=2, taglia=.24, vecchio=.0, **k):
    """parallelepipedo smussato: c = centro della base, d = dimensioni"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=d, verts=bm.verts)
    if sm > 0: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(sm, min(d)*.35), segments=seg if min(d) > .03 else 1, profile=.6, affect='EDGES')
    if vecchio:
        for v in bm.verts: v.co += Vector([R.gauss(0, vecchio) for _ in range(3)])
    return emetti(bm, mat, col, tr((c[0], c[1], c[2]+d[2]/2), rz, rx, ry), taglia=taglia if max(d) > .5 else None, **k)
def asse(mat, a, b, w, t, col=(1, 1, 1), sm=.005, su=(0, 0, 1), **k):
    """listello da a a b, largo w e spesso t"""
    a, b = Vector(a), Vector(b); z = (b-a); L = z.length; z.normalize(); s = Vector(su); x = z.cross(s); x = x if x.length > 1e-4 else z.cross(Vector((1, 0, 0))); x.normalize(); y = z.cross(x); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = (a+b)/2
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(w, t, L), verts=bm.verts)
    if sm > 0: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(sm, min(w, t)*.35), segments=1 if min(w, t) < .04 else 2, profile=.6, affect='EDGES')
    return emetti(bm, mat, col, M, taglia=.3 if L > .6 else None, **k)
def tornio(mat, c, pr, col=(1, 1, 1), n=24, liscio=42, M=None, uvb=None, ond=0, **k):
    """solido di rotazione; pr = [(raggio, z)]; uvb = (v0, v1, giri) porta la decorazione attorno al corpo"""
    bm = bmesh.new(); U = bm.loops.layers.uv.new('u'); L = [0]
    for (r0, z0), (r1, z1) in zip(pr, pr[1:]): L.append(L[-1]+math.hypot(r1-r0, z1-z0))
    f_ = [R.uniform(0, 6.28) for _ in range(3)]; g = lambda t: 1+ond*(math.sin(2*t+f_[0])+.6*math.sin(3*t+f_[1])); V = [[bm.verts.new((r*g(2*math.pi*i/n)*math.cos(2*math.pi*i/n), r*g(2*math.pi*i/n)*math.sin(2*math.pi*i/n), z)) for i in range(n)] if r > 1e-5 else [bm.verts.new((0, 0, z))]*n for r, z in pr]; rm = max(r for r, _ in pr); a, b = R.uniform(0, 5), R.uniform(0, 5)
    piano = [mat in ('legno', 'noce') and abs(r1-r0) > 3*abs(z1-z0) and abs(r1-r0) > .05 for (r0, z0), (r1, z1) in zip(pr, pr[1:])]      # fondi di botte e sedili: tavole parallele, non a raggiera attorno al centro
    for j in range(len(pr)-1):
        for i in range(n):
            q = [V[j][i], V[j][(i+1) % n], V[j+1][(i+1) % n], V[j+1][i]]; t = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]; z = [(v, p) for h, (v, p) in enumerate(zip(q, t)) if v not in q[:h]]
            if len(z) < 3: continue
            f = bm.faces.new([v for v, _ in z])
            for l, (_, p) in zip(f.loops, z): l[U].uv = ((uvb[3]+uvb[2]*abs(2*p[0]/n-1) if uvb[2] < .31 else p[0]/n*uvb[2]+(uvb[3] if len(uvb) > 3 else 0)), uvb[0]+(uvb[1]-uvb[0])*(L[p[1]]/L[-1])) if uvb else ((l.vert.co.x+a, l.vert.co.y+b) if piano[j] else (p[0]/n*2*math.pi*rm+a, L[p[1]]+b))
    if pr[-1][0]**2 < 1e-9 or True: pass
    return emetti(bm, mat, col, (Matrix.Translation(c) @ M) if M is not None else Matrix.Translation(c), liscio=liscio, uv='dato', **k)
def tubo(mat, pts, r, col=(1, 1, 1), n=8, chiuso=False, **k):
    """tubo lungo una spezzata; r numero o lista"""
    P = [Vector(p) for p in pts]; m = len(P); rr = r if isinstance(r, (list, tuple)) else [r]*m; bm = bmesh.new(); U = bm.loops.layers.uv.new('u'); X = None; giri = []; L = 0
    for i, p in enumerate(P):
        t = (P[(i+1) % m]-P[i-1]) if chiuso else (P[min(i+1, m-1)]-P[max(i-1, 0)]); t.normalize(); X = (X-t*X.dot(t)) if X is not None else t.orthogonal(); X.normalize(); Y = t.cross(X); giri.append([bm.verts.new(p+(X*math.cos(2*math.pi*j/n)+Y*math.sin(2*math.pi*j/n))*rr[i]) for j in range(n)])
    for i in range(m if chiuso else m-1):
        i2 = (i+1) % m; dl = (P[i2]-P[i]).length
        for j in range(n):
            f = bm.faces.new((giri[i][j], giri[i][(j+1) % n], giri[i2][(j+1) % n], giri[i2][j])); c = 2*math.pi*max(rr)
            for l, q in zip(f.loops, ((j/n*c, L), ((j+1)/n*c, L), ((j+1)/n*c, L+dl), (j/n*c, L+dl))): l[U].uv = q
        L += dl
    if not chiuso: bm.faces.new(giri[0][::-1]); bm.faces.new(giri[-1])
    return emetti(bm, mat, col, liscio=50, uv='dato', **k)
def foglio(mat, f, nu, nv, col=(1, 1, 1), sp=0, uv=None, liscio=60, **k):
    """superficie f(u, v), u e v in 0..1; sp = spessore"""
    bm = bmesh.new(); U = bm.loops.layers.uv.new('u'); V = [[bm.verts.new(f(i/nu, j/nv)) for i in range(nu+1)] for j in range(nv+1)]; du = sum((V[nv//2][i+1].co-V[nv//2][i].co).length for i in range(nu)); dv = sum((V[j+1][nu//2].co-V[j][nu//2].co).length for j in range(nv)); g = uv or (lambda a, b: (a*du, b*dv))
    for j in range(nv):
        for i in range(nu):
            f_ = bm.faces.new((V[j][i], V[j][i+1], V[j+1][i+1], V[j+1][i]))
            for l, (a, b) in zip(f_.loops, ((i, j), (i+1, j), (i+1, j+1), (i, j+1))): l[U].uv = g(a/nu, b/nv)
    if sp: bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=sp)
    return emetti(bm, mat, col, liscio=liscio, uv='dato', **k)
def pasta(mat, c, r, col=(1, 1, 1), sch=.6, rum=.06, n=2, croce=False, uvb=None, rz=0, **k):
    """corpo tondeggiante irregolare (pani, sacchi, formaggi): r = (rx, ry, rz)"""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=n, radius=1); f_ = [R.uniform(0, 6.28) for _ in range(6)]
    for v in bm.verts:
        p = v.co.copy(); q = 1+rum*(math.sin(p.x*3+f_[0])*math.cos(p.y*2.6+f_[1])+.5*math.sin(p.z*5+f_[2]+p.x*4)); z = p.z if p.z > 0 else p.z*sch
        if croce and p.z > .35: q -= .10*max(0, 1-min(abs(p.x), abs(p.y))/.11)
        v.co = Vector((p.x*r[0]*q, p.y*r[1]*q, z*r[2]*q))
    if uvb:
        U = bm.loops.layers.uv.new('u')
        for f in bm.faces:
            for l in f.loops: l[U].uv = (uvb[0]+(uvb[2]-uvb[0])*(.5+.46*l.vert.co.x/r[0]), uvb[1]+(uvb[3]-uvb[1])*(.5+.46*l.vert.co.y/r[1]))
    return emetti(bm, mat, col, tr(c, rz), liscio=70, uv='dato' if uvb else 'metri', **k)
