# reads the packs of ara3d-data (MakeHuman, CC0)
import gzip, json, struct, numpy as np, os
A = __import__('os').environ.get('BASE', 'base/') # the CC0 data of MakeHuman, from npm: ara3d-data, folder assets
def pack(f):
    b = gzip.open(A + f).read(); n = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8 + n].decode().rstrip('\0 ')); o = 8 + n; o0 = o
    T = dict(Uint32Array='u4', Float32Array='f4', Uint8Array='u1', Int16Array='i2', Uint16Array='u2', Int32Array='i4', Int8Array='i1'); r = {}
    for a in h['arrays']: r[a['name']] = np.frombuffer(b, T[a['type']], a['length'], o0 + a['offset']).copy()
    return h['meta'], r
BM, BA = pack('base.pack'); TM, TA = pack('targets.pack'); P0 = BA['positions'].reshape(-1, 3).astype(np.float64)
D = np.stack([(TA[c + 'lo'].astype(np.uint16) | (TA[c + 'hi'].astype(np.uint16) << 8)).astype(np.int16) for c in 'xyz'], 1)
def target(P, k, w):
    o, n, s = TM['targets'][k]; ix = np.cumsum(TA['idx'][o:o + n].astype(np.int64)); d = np.cumsum(D[o:o + n].astype(np.int64), 0).astype(np.int16) if n else D[:0]; np.add.at(P, ix, d * s * w)
def body(sex='male', age='young', race='caucasian', muscle='averagemuscle', weight='averageweight', more={}, height=None):
    """age: child, young, old, or (a, b, t) between two"""
    P = P0.copy(); ages = [(age, 1)] if isinstance(age, str) else [(age[0], 1 - age[2]), (age[1], age[2])]
    for a, w in ages:
        target(P, f'macrodetails/{race}-{sex}-{a}', w); k = f'macrodetails/universal-{sex}-{a}-{muscle}-{weight}'
        if k in TM['targets']: target(P, k, w)
        else: print('no', k)
        k = f'macrodetails/proportions/{sex}-{a}-{muscle}-{weight}-idealproportions'
        if k in TM['targets']: target(P, k, .5 * w)
    for k, w in more.items(): target(P, k, w)
    return P
FS = BA; F = BA['faceVerts'].reshape(-1, 4); FU = BA['faceUVs'].reshape(-1, 4); UV = BA['uvs'].reshape(-1, 2)
def proxy(n, P):
    """a thing made to fit the base body, on this body. Gives corners, faces, uv for each corner"""
    m, a = pack('proxies/' + n + '.pack'); r = a['refs'].reshape(-1, 3).astype(int); w = a['weights'].reshape(-1, 3); o = a['offsets'].reshape(-1, 3); sc = json.loads(m['scale'].replace("'", '"')) if isinstance(m['scale'], str) else m['scale']; s = np.array([abs(P[i][k] - P[j][k]) / d for k, (i, j, d) in enumerate(sc)]) if not isinstance(sc, dict) else np.ones(3); return (P[r] * w[..., None]).sum(1) + o * s, a['faceVerts'].reshape(-1, 4), a['uvs'].reshape(-1, 2)[a['faceUVs'].reshape(-1, 4)], r, w
