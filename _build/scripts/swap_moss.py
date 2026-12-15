# Swap the moss meshes (W_Moss, W_MossCap) in flowerrockE.glb for a fixed export from Blender.
# Usage: python3 swap_moss.py <site flowerrockE.glb> <moss export .glb from Blender> <out .glb>
# Keeps every other part of the model, its compression and its materials. The moss data is
# appended uncompressed but packed small (normals int8, colours uint8, uint16 indices).
# Colour adjustment on W_Moss repeats the one merge.py applied when the moss was first built.
import json, struct, sys
import numpy as np

def load(f):
    b = open(f, 'rb').read()
    jl = struct.unpack('<I', b[12:16])[0]
    J = json.loads(b[20:20 + jl])
    o = 20 + jl
    bl = struct.unpack('<I', b[o:o + 4])[0]
    return J, bytearray(b[o + 8:o + 8 + bl])

E, eb = load(sys.argv[1])
D, db = load(sys.argv[2])

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}

def read(J, buf, i):
    a = J['accessors'][i]
    bv = J['bufferViews'][a['bufferView']]
    dt = np.dtype(CT[a['componentType']])
    n = NC[a['type']]
    off = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    st = bv.get('byteStride', dt.itemsize * n)
    raw = np.frombuffer(bytes(buf), np.uint8, a['count'] * st, off).reshape(a['count'], st)
    arr = raw[:, :dt.itemsize * n].copy().view(dt).reshape(a['count'], n)
    if a.get('normalized'):
        arr = arr.astype(np.float32) / float(np.iinfo(dt).max)
    return arr

def pad():
    while len(eb) % 4:
        eb.append(0)

def add(arr, ctype, typ, target, normalized=False, minmax=False):
    pad()
    off = len(eb)
    data = arr.tobytes()
    eb.extend(data)
    E['bufferViews'].append({'buffer': 0, 'byteOffset': off, 'byteLength': len(data), 'target': target})
    acc = {'bufferView': len(E['bufferViews']) - 1, 'componentType': ctype, 'count': len(arr), 'type': typ}
    if normalized:
        acc['normalized'] = True
    if minmax:
        acc['min'] = arr.min(0).tolist()
        acc['max'] = arr.max(0).tolist()
    E['accessors'].append(acc)
    return len(E['accessors']) - 1

def vec4i8(n):
    n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-8)
    q = np.zeros((len(n), 4), np.int8)
    q[:, :3] = np.round(n * 127).astype(np.int8)
    return q

dn = {n['name'].split('.')[0]: n for n in D['nodes'] if 'mesh' in n}
done = []
for nd in E['nodes']:
    name = nd.get('name')
    if name not in ('W_Moss', 'W_MossCap'):
        continue
    src = dn[name]
    p = D['meshes'][src['mesh']]['primitives'][0]
    at = p['attributes']
    pos = read(D, db, at['POSITION']).astype(np.float32)
    nor = read(D, db, at['NORMAL']).astype(np.float32)
    attrs = {
        'POSITION': add(pos, 5126, 'VEC3', 34962, minmax=True),
        'NORMAL': add(vec4i8(nor)[:, :3].copy(), 5120, 'VEC3', 34962, normalized=True),
    }
    if name == 'W_MossCap':
        uv = read(D, db, at['TEXCOORD_0']).astype(np.float32)
        attrs['TEXCOORD_0'] = add(uv, 5126, 'VEC2', 34962)
    else:
        col = read(D, db, at['COLOR_0']).astype(np.float32)
        col = np.clip(col[:, :3] * np.array([3.2, 3.0, 4.5], np.float32) + np.array([0.01, 0.015, 0.004], np.float32), 0, 1)
        c4 = np.ones((len(col), 4), np.float32)
        c4[:, :3] = col
        attrs['COLOR_0'] = add(np.round(c4 * 255).astype(np.uint8), 5121, 'VEC4', 34962, normalized=True)
    idx = read(D, db, p['indices']).ravel()
    idx = idx.astype(np.uint16) if idx.max() < 65535 else idx.astype(np.uint32)
    ind = add(idx, 5123 if idx.dtype == np.uint16 else 5125, 'SCALAR', 34963)
    old = E['meshes'][nd['mesh']]['primitives'][0]
    E['meshes'].append({'name': name + '_fixD', 'primitives': [{'attributes': attrs, 'indices': ind, 'material': old['material'], 'mode': 4}]})
    nd['mesh'] = len(E['meshes']) - 1
    for k in ('translation', 'rotation', 'scale'):
        nd.pop(k, None)
        if k in src:
            nd[k] = src[k]
    done.append((name, len(pos), len(idx) // 3))

pad()
E['buffers'][0]['byteLength'] = len(eb)
js = json.dumps(E, separators=(',', ':')).encode()
js += b' ' * ((4 - len(js) % 4) % 4)
out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(eb)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(eb), 0x004E4942) + bytes(eb)
open(sys.argv[3], 'wb').write(out)
print('swapped', done, 'size', len(out))
