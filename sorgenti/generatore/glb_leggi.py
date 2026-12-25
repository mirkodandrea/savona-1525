"""Triangoli di un glb non compresso, come lo scrive impacchetta.py: [(nome, P[n, 3, 3])]"""
import json, struct, numpy as np
def leggi(f, inizi):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); B = memoryview(b)[28+n:]; ct = {5126: (np.float32, 4), 5125: (np.uint32, 4), 5123: (np.uint16, 2)}
    def acc(i, k): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t, s = ct[a['componentType']]; o = v.get('byteOffset', 0)+a.get('byteOffset', 0); return np.frombuffer(B[o:o+a['count']*k*s], t).reshape(-1, k)
    for nd in j['nodes']:
        if 'mesh' in nd and nd['name'].startswith(tuple(inizi)): m = j['meshes'][nd['mesh']]['primitives'][0]; yield nd['name'], acc(m['attributes']['POSITION'], 3)[acc(m['indices'], 1).ravel()].reshape(-1, 3, 3).astype(float)
