# People into the game: four finenesses of each, light worked into the corners, everything small. pack.py lod <name> | join
import sys, json; import os; HERE = os.environ.get('PPL') or os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, bmesh, numpy as np, drape; from mathutils.bvhtree import BVHTree; from mathutils import Vector; from scipy.spatial import cKDTree
# how many triangles a piece may have in the finest: for each square metre of cloth, at least, at most
WANT = dict(skin=(0, 8600, 8600), hair=(0, 2500, 2500), wisp=(0, 6, 8), beard=(0, 1100, 1100), stache=(0, 40, 48), eye=(0, 224, 224), teeth=(0, 400, 400), tongue=(0, 30, 40), shirt=(2600, 200, 1800), tunic=(4600, 400, 3800), gown=(4600, 400, 3600), vest=(4200, 300, 2300), skirt=(1700, 300, 3000), cape=(1300, 500, 2600), shawl=(2100, 400, 1800), hoodcape=(2100, 300, 1300), hood=(4500, 300, 1400), kerchief=(5200, 60, 1300), apron=(1900, 200, 900), bib=(3000, 100, 300), hose=(2600, 100, 1300), sleeve=(4200, 200, 1200), forearm=(4200, 100, 500), hat=(9000, 60, 900), hatband=(0, 100, 140), helm=(9000, 100, 1000), shoe=(9000, 100, 1100), shaft=(3600, 100, 900), sole=(0, 110, 150), hanging=(2000, 200, 800), tabard=(1500, 200, 600), cuff=(4000, 60, 340), cuffs=(9000, 100, 300), collar=(0, 1300, 1300), belt=(0, 180, 240), tail=(0, 60, 60), buckle=(0, 40, 80), pouch=(0, 60, 220), bag=(0, 60, 260), pack=(2600, 24, 340), basket=(0, 40, 380), cup=(0, 40, 200), tool=(0, 24, 420), badge=(0, 200, 260), shoulder=(12000, 60, 260), bracer=(12000, 60, 260), lace=(0, 12, 24), bead=(0, 20, 30), button=(0, 24, 40), feather=(0, 30, 40), seam=(0, 700, 700))
FINE = [1., .30, .085, .020, .0042]; S1 = {'stache', 'lace_', 'seam', 'teeth', 'tongue', 'button', 'tail'}; S2 = S1 | {'lace', 'buckle', 'girdle', 'clasp', 'wisp', 'bead', 'badge', 'hatband', 'eye'}; S3 = S2 | {'feather', 'pouch', 'collar', 'cuffs', 'cuff', 'circlet', 'strap', 'bow', 'sole', 'apronband', 'belt', 'cup', 'bracer', 'shoulder', 'shirt'}; SMALL = [{'wisp', 'tongue'}, S1 | {'wisp'}, S2, S3, S3 | {'shoe', 'cuff', 'cuffs', 'button', 'kerchief_', 'bag_', 'tail', 'hanging'}]
U0, U1, V0, V1 = .633, 1., .14, .83
def skinuv(uv):
    o = np.zeros_like(uv); m = uv.mean(1); hd = (m[:, 0] > .637) & (m[:, 1] > .14) & (m[:, 1] < .83); ha = (m[:, 0] > .357) & (m[:, 0] < .768) & (m[:, 1] < .20); o[...] = [3 / 512, 797 / 1024]; o[hd] = np.stack([(uv[hd][..., 0] - U0) / (U1 - U0), (1 - (uv[hd][..., 1] - V0) / (V1 - V0)) * 800 / 1024], 2); o[ha] = np.stack([(uv[ha][..., 0] - .357) / .411, 1 - uv[ha][..., 1] / .20 * 224 / 1024], 2); return np.clip(o, .001, .999)
def area(V, T): return np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1).sum() / 2
def lod(name):
    z = np.load(f'{HERE}/work/{name}.npz', allow_pickle=True); P = []
    for i in range(int(z['n'])):
        n, opt, keep = z[f'm{i}']; V, Q, r, uv, w = (z[f'{k}{i}'] for k in 'VQruw'); V = V.astype(float); T = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]); C = np.concatenate([uv[:, [0, 1, 2]], uv[:, [0, 2, 3]]]); R = np.r_[r, r]; ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2]); T, C, R = T[ok], C[ok], R[ok]
        if not len(T): continue
        if n == 'skin': C = skinuv(C)
        fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros_like(V); [np.add.at(N, T[:, k], fn) for k in range(3)]; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12; b_ = None; ur = np.unique(R)
        if len(ur) == 2 and 5 in ur:   # the trim is no role of its own: each corner knows how far it is from where the trim begins, and the edge stays clean however few corners are left
            has = np.zeros((len(V), 2), bool); has[T[R == 5].ravel(), 1] = True; has[T[R != 5].ravel(), 0] = True; e_ = V[has.all(1)]
            if len(e_): b_ = np.clip(cKDTree(e_).query(V)[0], 0, .25) * np.where(has[:, 1], 1, -1); b_[has.all(1)] = 0; R = np.full(len(R), ur[ur != 5][0])
        P.append(dict(n=n, opt=int(opt), V=V, T=T, C=C, R=R, w=w, N=N, b=b_))
    # what nobody can see is only there in the finest
    occ0 = [p for p in P if p['opt'] in (0, 12)]; off = np.cumsum([0] + [len(p['V']) for p in occ0]); BV = BVHTree.FromPolygons(np.concatenate([p['V'] for p in occ0]).tolist(), np.concatenate([p['T'] + q for p, q in zip(occ0, off)]).tolist()); g_ = (1 + 5 ** .5) / 2; DD = np.array([[np.cos(6.2832 * i / g_) * np.sqrt(1 - ((i + .5) / 11) ** 2), np.sin(6.2832 * i / g_) * np.sqrt(1 - ((i + .5) / 11) ** 2), (i + .5) / 11] for i in range(11)]); Q_ = []
    for p in P:
        if p['n'] in ('skin', 'shirt', 'hose', 'tunic', 'gown', 'vest', 'shoe', 'shaft', 'skirt') and p['opt'] == 0:
            V, T = p['V'], p['T']; c = V[T].mean(1); n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; a = np.where(np.abs(n[:, 1:2]) < .9, [[0, 1., 0]], [[1., 0, 0]]); t = np.cross(n, a); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-12; b = np.cross(n, t); keep_ = np.zeros(len(T), bool)
            for i in range(len(T)):
                o = Vector(c[i] + n[i] * .002)
                for d in DD:
                    h = BV.ray_cast(o, Vector(d[0] * t[i] + d[1] * b[i] + d[2] * n[i]), .16)[3]
                    if h is None: keep_[i] = True; break
            for _ in range(4): e_ = np.zeros(len(V), bool); e_[T[keep_].ravel()] = True; keep_ = e_[T].any(1)   # and what is just inside an edge, or the edge frays
            q = dict(p); m = np.zeros(len(V), bool); m[T[keep_].ravel()] = True; ix = np.cumsum(m) - 1
            if keep_.sum() < 8: continue
            q.update(b=None if p['b'] is None else p['b'][m], V=V[m], N=p['N'][m], w=p['w'][m], T=ix[T[keep_]], C=p['C'][keep_], R=p['R'][keep_]); Q_.append(q)
        else: Q_.append(p)
    out = {}
    for L in range(5):
        A = []
        for p in ([] if L == 4 else Q_):
            if p['n'] in SMALL[L] or (L == 1 and p['n'] == 'wisp' and len(A) % 2): continue
            a, lo, hi = WANT.get(p['n'], (3000, 24, 300)); t = np.clip(a * area(p['V'], p['T']), lo, hi) * FINE[L]
            if p['n'] == 'skin': t *= [1, 1.05, 1.1, 1.0, 1.][L]
            t = max(t, [12, 10, 8, 6, 4][L]); A.append(simple(p, t))
        # a coarser shape cuts corners: what lies under something is drawn in a little, so that it never shows through
        for r, inner in enumerate((('skin',), ('shirt', 'hose'), ('tunic', 'gown', 'vest', 'skirt'))):
            o_ = [p for p in A if p['opt'] in ((0, 12) if r < 2 else (0, 5, 3, 6)) and p['n'] not in (*(('skin', 'eye', 'teeth', 'tongue', 'hair', 'beard', 'stache')), *(('shirt', 'hose', 'seam', 'lace') if r else ()), *(('tunic', 'gown', 'vest', 'skirt', 'apron', 'cuffs', 'button') if r > 1 else ()))]
            if not o_: continue
            of = np.cumsum([0] + [len(p['V']) for p in o_]); B_ = BVHTree.FromPolygons(np.concatenate([p['V'] for p in o_]).tolist(), np.concatenate([p['T'] + q for p, q in zip(o_, of)]).tolist()); need = [.005, .009, .015, 0, 0][L] * (1.5 if r else 1)
            for p in A:
                if p['n'] not in inner or p['opt'] or not need: continue
                V, N = p['V'], p['N']
                for i in range(len(V)):
                    if p['n'] == 'skin' and p['w'][i, 4] > .4: continue
                    n = N[i] / (np.linalg.norm(N[i]) + 1e-9); h = B_.ray_cast(Vector(V[i] - n * need), Vector(n), 3 * need)[3]
                    if h is not None and h < 2 * need: V[i] -= n * (2 * need - h)
        out[L] = A
    # from very far: corners that lie close together become one
    out[4] = []
    for p in out[3]:
        if p['n'] in SMALL[4]: continue
        c = np.floor(p['V'] / [.062, .085, .062] + .5).astype(int); u, i, inv = np.unique(np.c_[c, p['r']], axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); n = np.bincount(inv); V = np.stack([np.bincount(inv, p['V'][:, k]) / n for k in range(3)], 1); T = inv[p['T']]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
        if not len(T): continue
        _, k = np.unique(np.sort(T, 1), axis=0, return_index=True); N = np.stack([np.bincount(inv, p['N'][:, k_]) for k_ in range(3)], 1); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; q = dict(p); q.update(V=V, N=N, T=T[k], uv=p['uv'][i], r=p['r'][i], w=p['w'][i], b=None if p['b'] is None else p['b'][i]); out[4].append(q)
    # how much sky a corner sees between the folds, under the arms, beneath a hat
    occ = lambda o: [p for p in P if p['opt'] in (0, 12, o) and p['n'] not in ('eye',)]
    def tree(o): V = []; T = []; k = 0; [(V.append(p['V']), T.append(p['T'])) for p in occ(o)]; off = np.cumsum([0] + [len(v) for v in V]); return BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate([t + q for t, q in zip(T, off)]).tolist())
    TR = {o: tree(o) for o in {p['opt'] for p in P}}; g = (1 + 5 ** .5) / 2; D = np.array([[np.cos(6.2832 * i / g) * np.sqrt(1 - (1 - (i + .5) / 26) ** 2), np.sin(6.2832 * i / g) * np.sqrt(1 - (1 - (i + .5) / 26) ** 2), 1 - (i + .5) / 26] for i in range(26)])
    ref = {}
    for i, q in enumerate(out[0]):
        B = TR[q['opt']]; ao = np.ones(len(q['V']))
        for v in range(len(q['V'])):
            n = q['N'][v]; t = np.cross(n, [0, 1, 0] if abs(n[1]) < .9 else [1, 0, 0]); t /= np.linalg.norm(t); b = np.cross(n, t); o = Vector(q['V'][v] + n * .004); s = 0
            for d in D:
                dd = d[0] * t + d[1] * b + d[2] * n; h = B.ray_cast(o, Vector(dd), .30)[3]
                if h is not None: s += (1 - h / .30) ** .7
            ao[v] = 1 - s / len(D)
        if q['n'] == 'skin' and 'face' in z:   # inside the mouth it is dark
            fy = float(z['face'][2])
            for v in np.nonzero((np.abs(q['V'][:, 0]) < .034) & (np.abs(q['V'][:, 1] - fy) < .026) & (q['V'][:, 2] > 0))[0]:
                if B.ray_cast(Vector(q['V'][v] + [0, 0, .0025]), Vector((0, 0, 1)), .07)[3] is not None: ao[v] = 0
        q['ao'] = np.clip(ao, 0, 1); ref[(q['n'], q['opt'])] = np.vstack([ref[(q['n'], q['opt'])], np.c_[q['V'], q['ao']]]) if (q['n'], q['opt']) in ref else np.c_[q['V'], q['ao']]
    for L in (1, 2, 3, 4):
        for q in out[L]: a = ref[(q['n'], q['opt'])]; d, i = cKDTree(a[:, :3]).query(q['V'], min(3, len(a))); q['ao'] = a[i, 3].reshape(len(q['V']), -1).mean(1)
    J = {k: [round(float(x), 4) for x in v] for k, v in z['j'].item().items()}; J['face'] = z['face'].round(4).tolist() if 'face' in z else None; J['eye'] = [round(float(x), 4) for x in z['eye'][0]]; np.savez(f'{HERE}/work/{name}.lod.npz', j=json.dumps(J), top=float(max(p['V'][:, 1].max() for p in P if p['n'] == 'skin')), d=np.array([out], object)); print(name, [sum(len(q['T']) for q in out[L]) for L in range(5)], 'without extras', [sum(len(q['T']) for q in out[L] if not q['opt']) for L in range(5)])
def near_(V, b, X):
    d, i = cKDTree(V).query(X, 6); w = 1 / (d + .004) ** 2; return (b[i] * w).sum(1) / w.sum(1)
def simple(p, t):
    V, T, C, w, N = p['V'], p['T'], p['C'], p['w'], p['N']; me = bpy.data.meshes.new('p'); me.from_pydata(V.tolist(), [], T.tolist()); u = me.uv_layers.new(name='u'); 
    if len(me.polygons) != len(T): raise SystemExit('faces lost ' + p['n'])
    u.data.foreach_set('uv', C.reshape(-1, 2).astype('f4').ravel()); 
    for q in np.unique(p['R']): me.materials.append(None)
    ur = np.unique(p['R']); me.polygons.foreach_set('material_index', np.searchsorted(ur, p['R']).astype('i4')); o = bpy.data.objects.new('p', me); bpy.context.scene.collection.objects.link(o)
    W2 = None
    if t < len(T) * .97:
        g = None
        # which bones a corner follows goes through the simplifying with it: guessed afterwards, a piece of the upper lip takes itself for the lower one
        bg = [(b, o.vertex_groups.new(name=str(b))) for b in range(w.shape[1]) if w[:, b].max() > .004]
        for b, vg in bg:
            on = np.nonzero(w[:, b] > .004)[0]; lv = np.round(w[on, b] * 100).astype(int)
            for l_ in np.unique(lv):
                if l_: vg.add(on[lv == l_].tolist(), float(l_) / 100, 'REPLACE')
        if p['n'] == 'skin':   # the face keeps more than the neck and the back of the head
            g = o.vertex_groups.new(name='k'); f = np.clip((V[:, 2] - np.median(V[w[:, 4] > .5][:, 2])) / .03, 0, 1) * (V[:, 1] > V[w[:, 4] > .5][:, 1].min() + .02); f = np.where(w[:, 8] + w[:, 12] + w[:, 26:28].sum(1) > .4, .25, f); [g.add([int(i)], float(1 - .72 * a), 'REPLACE') for i, a in enumerate(f)]
        m = o.modifiers.new('d', 'DECIMATE'); m.ratio = float(t / len(T)); m.use_collapse_triangulate = True
        if g: m.vertex_group = 'k'
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m2 = e.to_mesh(); ob = {vg.index: b for b, vg in bg}; W2 = np.zeros((len(m2.vertices), w.shape[1]))
        for i, v in enumerate(m2.vertices):
            for q in v.groups:
                if q.group in ob: W2[i, ob[q.group]] = q.weight
        if W2.sum() < .5 * len(W2): raise SystemExit('weights lost ' + p['n'])
    else: m2 = me
    nV = len(m2.vertices); X = np.zeros(nV * 3); m2.vertices.foreach_get('co', X); X = X.reshape(-1, 3); m2.calc_loop_triangles(); F = np.array([list(l.vertices) for l in m2.loop_triangles]); FL = np.array([list(l.loops) for l in m2.loop_triangles]); mi = np.array([ur[min(l.material_index, len(ur) - 1)] for l in m2.loop_triangles]); uv = np.zeros(len(m2.loops) * 2); m2.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
    fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); VN = np.zeros_like(X); [np.add.at(VN, F[:, k], fn) for k in range(3)]; VN /= np.linalg.norm(VN, axis=1)[:, None] + 1e-12
    d, i = cKDTree(V).query(X, min(8, len(V))); i = i.reshape(nV, -1); same = (N[i] * VN[:, None]).sum(2) > .1; pick = np.where(same.any(1), same.argmax(1), 0); k = i[np.arange(nV), pick]; NN = np.where((same.any(1))[:, None], N[k], VN); W_ = w[k]
    if W2 is not None: s_ = W2.sum(1, keepdims=True); W_ = np.where(s_ > .3, W2 / np.maximum(s_, 1e-6), W_)
    key = np.c_[F.ravel(), np.round(uv[FL.ravel()] * 4096).astype(int), np.repeat(mi, 3)]; uq, a, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); vi = F.ravel()[a]; r = dict(n=p['n'], opt=p['opt'], b=None if p['b'] is None else near_(V, p['b'], X)[vi], V=X[vi], N=NN[vi], uv=uv[FL.ravel()[a]], r=np.repeat(mi, 3)[a], w=W_[vi], T=inv.reshape(-1, 3)); o_ = o; bpy.data.objects.remove(o_); bpy.data.meshes.remove(me); return r
def join(names):
    H = dict(figs=[]); VB = []; IB = []; nv = ni = 0
    for n in names:
        z = np.load(f'{HERE}/work/{n}.lod.npz', allow_pickle=True); out = z['d'][0]; f = dict(name=n, j=json.loads(str(z['j'])), top=round(float(z['top']), 4), lod=[])
        for L in range(5):
            A = out[L]; off = 0; b = []; t = []
            for q in A:
                m = len(q['V']); a = np.zeros(m, dtype=[('p', '<i2', 3), ('k', '<i2'), ('n', 'i1', 3), ('a', 'i1'), ('u', '<i2', 2), ('b', 'u1', 4), ('w', 'u1', 4)]); a['p'] = np.round(q['V'] * 12000); a['k'] = q['r'] + 16 * q['opt']; a['n'] = np.round(np.clip(q['N'], -1, 1) * 127); a['a'] = np.round(q['ao'] * 127); u = q['uv'].copy()
                if q['n'] not in ('skin', 'eye', 'teeth'): u -= np.floor(u.min(0))
                a['u'] = np.round(np.clip(u, -3.99, 3.99) * 8192); ix = np.argsort(-q['w'], 1)[:, :3]; ww = np.take_along_axis(q['w'], ix, 1); ww /= ww.sum(1, keepdims=True); wi = np.round(ww * 255); wi[:, 0] += 255 - wi.sum(1); a['b'][:, :3] = ix; a['w'][:, :3] = wi; a['w'][:, 3] = 0 if q['b'] is None else np.clip(np.round(128 + q['b'] / .25 * 127), 1, 255); b.append(a); t.append(q['T'] + off); off += m
            b = np.concatenate(b); t = np.concatenate(t); assert len(b) < 65536; f['lod'].append([nv, len(b), ni, len(t) * 3]); VB.append(b.tobytes()); IB.append(t.astype('<u2').tobytes()); nv += len(b); ni += len(t) * 3
        H['figs'].append(f)
    H['nv'] = nv; H['ni'] = ni; h = json.dumps(H, separators=(',', ':')).encode(); h += b' ' * (-(len(h) + 4) % 4); open(f'{HERE}/work/people.bin', 'wb').write(np.uint32(len(h)).tobytes() + h + b''.join(VB) + b''.join(IB)); print(nv, ni // 3, round((nv * 24 + ni * 2) / 1e6, 2), 'MB')
if __name__ == '__main__':
    drape.clear(); lod(sys.argv[2]) if sys.argv[1] == 'lod' else join(sys.argv[2:])
