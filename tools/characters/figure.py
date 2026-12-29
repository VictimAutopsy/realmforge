# A person built up from the CC0 human piece by piece, in metres, feet on z = 0, looking along -Y (her left is +x). human.py gives the body; here are what a finished character needs besides:
# only the skin that shows, finely painted; clothes and hair from MakeHuman's packs (mhclo); strands of hair; pictures painted on what one knows the place of
import bpy, bmesh, os, zipfile, io, json, numpy as np, human as H
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy import ndimage as ND
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix, diags
from PIL import Image
PK = H.R + '/assets_src/packs/'
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def noise(shape, scale, seed=0, oct=4, wrap=False):
    """clouds between about -1 and 1, scale in pixels"""
    r = np.random.default_rng(seed); o = np.zeros(shape); a = 1.; t = 0
    for i in range(oct):
        s = max(scale / 2 ** i, 1.); n = ND.zoom(r.standard_normal((int(shape[0] / s) + 4, int(shape[1] / s) + 4)), s, order=3)[:shape[0], :shape[1]]; o += a * n; t += a * a; a *= .5
    return o / t ** .5
def noise3(P, scale, seed=0, oct=3):
    """the same at places in the world, scale in metres"""
    r = np.random.default_rng(seed); g = r.standard_normal((40, 40, 40)); o = np.zeros(len(P)); a = 1.; t = 0
    for i in range(oct): o += a * ND.map_coordinates(g, (P / scale * 2 ** i + 7.3 * i).T, order=1, mode='grid-wrap'); t += a * a; a *= .5
    return o / t ** .5
def srgb(c): return tuple(np.clip(np.asarray(c, float), 0, 1) ** 2.2)
def normals(h, per):
    """a picture of heights (metres) as a normal map; per: pixels in a metre, (down, across) or one for both"""
    py, px = per if isinstance(per, tuple) else (per, per); gx = np.gradient(h, axis=1) * px; gy = np.gradient(h, axis=0) * py; l = np.sqrt(gx ** 2 + gy ** 2 + 1); return np.dstack([.5 - .5 * gx / l, .5 + .5 * gy / l, .5 + .5 / l])
def raster(uv, tri, at, size):
    """what is given for each corner (at), as a picture over uv (v from below): (picture, where there is something)"""
    h, w = size; o = np.zeros((h, w, at.shape[1])); m = np.zeros((h, w), bool); U = np.stack([uv[:, 0] * w - .5, (1 - uv[:, 1]) * h - .5], 1)
    for t in tri:
        a, b, c = U[t]; x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)).astype(int); x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int); x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, w - 1), min(y1, h - 1)
        d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if x1 < x0 or y1 < y0 or abs(d) < 1e-12: continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); l1 = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / d; l2 = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / d; l0 = 1 - l1 - l2; k = (l0 > -.02) & (l1 > -.02) & (l2 > -.02)
        o[y0:y1 + 1, x0:x1 + 1][k] = (l0[..., None] * at[t[0]] + l1[..., None] * at[t[1]] + l2[..., None] * at[t[2]])[k]; m[y0:y1 + 1, x0:x1 + 1] |= k
    return o, m
def spread(a, m):
    """fills what is empty with what is nearest, so that nothing shows at a seam"""
    i = ND.distance_transform_edt(~m, return_distances=False, return_indices=True); return a[tuple(i)]
def picture(name, a, data=False): return H.image(name, np.clip(a, 0, 1), data)
def painted(name, col, height=None, per=1000., rough=None, bump=1., alpha=None, metal=None, glow=None, sub=0., normal=None):
    """a material out of pictures: colour as one sees it, heights in metres, roughness"""
    a = np.dstack([col, alpha]) if alpha is not None else col; n = normal if normal is not None else normals(height, per) if height is not None else None
    m = H.material(name, picture(name + '_color', a), normal=picture(name + '_normal', n, True) if n is not None else None, rmap=picture(name + '_rough', np.dstack([np.zeros_like(rough), rough, metal if metal is not None else np.zeros_like(rough)]), True) if rough is not None else None, alpha=alpha is not None, bump=bump, sub=sub); t = m.node_tree; b = t.nodes['Principled BSDF']
    if metal is not None and rough is not None: s = next(x for x in t.nodes if x.type == 'SEPARATE_COLOR'); t.links.new(s.outputs[2], b.inputs['Metallic'])
    if glow is not None: n = t.nodes.new('ShaderNodeTexImage'); n.image = picture(name + '_glow', glow); t.links.new(n.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.
    return m
def pack_file(name):
    """a piece of MakeHuman's packs: {file name: what is in it}, looked for in all of them"""
    for z in sorted(os.listdir(PK)):
        if z.endswith('.zip'):
            f = zipfile.ZipFile(PK + z); L = [n for n in f.namelist() if f'/{name}/' in n and not n.endswith('/')]
            if L: return {os.path.basename(n): f.read(n) for n in L}
    raise SystemExit(f'{name} is in none of the packs: bash tools/characters/packs.sh')
def obj(b):
    V, T, F, FT = [], [], [], []
    for l in b.decode(errors='ignore').split('\n'):
        q = l.split()
        if not q: continue
        if q[0] == 'v': V.append([float(x) for x in q[1:4]])
        elif q[0] == 'vt': T.append([float(x) for x in q[1:3]])
        elif q[0] == 'f': c = [x.split('/') for x in q[1:]]; F.append([int(x[0]) - 1 for x in c]); FT.append([int(x[1]) - 1 for x in c])
    return np.array(V), np.array(T), F, FT
class Figure:
    def __init__(s, name, sex, age, race, muscle, weight, more, height, hands=1.):
        s.name = name; bpy.context.scene['tall'] = height; P = H.shape(sex, age, race, muscle, weight, more); s.P = P; N = H.N; y0 = P[:N, 1].min(); s.k = height / (P[:N, 1].max() - y0); s.to = lambda V: np.stack([V[:, 0], -V[:, 2], V[:, 1] - y0], 1) * s.k
        s.X = s.to(P); s.w = H._weights(); s.B = [b['name'] for b in H.BM['bones']]; J = {n: P[i].mean(0) for n, i in H.BM['joints'].items()}; s.rig = H.skeleton(J, s.to); s.rig.name = name; s.J = {b['name']: s.to(np.stack([J[b['head']], J[b['tail']]])) for b in H.BM['bones']}
        s.q = H.F[(H.F < N).all(1)]; s.qu = H.FU[(H.F < N).all(1)]; s.tree = cKDTree(s.X[:N]); s.parts = []
        s.bvh = BVHTree.FromPolygons(s.X[:N].tolist(), [[i for i in dict.fromkeys(f)] for f in s.q.tolist()])
    def bones(s, *n): return s.w[:, H.under(*n)].sum(1)
    def soft_(s, turns=22):
        """the weights cloth takes: in the armpits and between the legs, where a point on the arm lies right beside one on the ribs, they pass over into each other across the skin, or the cloth tears there as soon as an arm goes up"""
        if getattr(s, 'wc', None) is None:
            n = len(s.w); q = np.concatenate([s.q[:, [0, 1]], s.q[:, [1, 2]], s.q[:, [2, 3]], s.q[:, [3, 0]]]); q = q[q[:, 0] != q[:, 1]]; M = coo_matrix((np.ones(2 * len(q)), (np.r_[q[:, 0], q[:, 1]], np.r_[q[:, 1], q[:, 0]])), (n, n)).tocsr(); M = diags(1 / np.maximum(np.asarray(M.sum(1)).ravel(), 1)) @ M
            w = s.w.copy(); up = {b['name']: b['parent'] for b in H.BM['bones']}
            for L in 'LR': b = f'breast.{L}'; w[:, s.B.index(up[b])] += w[:, s.B.index(b)]; w[:, s.B.index(b)] = 0
            at = lambda b: s.J[b][0]; pit = [at(f'upperarm01.{L}') * .8 + at('spine02') * .2 for L in 'LR']; hip = [(at('upperleg01.L') + at('upperleg01.R')) / 2]; d = np.min([np.linalg.norm(s.X[:n] - c, axis=1) for c in pit + hip], 0); k = np.clip((.21 - d) / .07, 0, 1)[:, None]; k = k * k * (3 - 2 * k) * .6
            for _ in range(turns): w = w * (1 - k) + (M @ w) * k
            s.wc = w / w.sum(1, keepdims=True)
        return s.wc
    def weigh(s, V, near=6, only=None, soft=False):
        """what moves with which bone, from the skin next to it. only: these bones; what goes by another one is given to the next of these above it (toes to the foot). Left out, only a hair of nothing remains and it hangs on all of them alike: so the toe caps of her boots once hung on her shins"""
        d, i = s.tree.query(V, near); k = 1 / (d + 1e-3) ** 2; k /= k.sum(1, keepdims=True); w = ((s.soft_() if soft else s.w)[i] * k[..., None]).sum(1)
        if only is not None:
            up = {b['name']: b['parent'] for b in H.BM['bones']}; r = np.zeros_like(w)
            for j, b in enumerate(s.B):
                while b and b not in only: b = up[b]
                if b: r[:, s.B.index(b)] += w[:, j]
            t = r.sum(1); lost = t < .05
            if lost.any(): c = np.stack([s.J[b].mean(0) for b in only]); k = np.argmin(np.linalg.norm(V[lost][:, None] - c[None], axis=2), 1); r[lost] = 0; r[np.nonzero(lost)[0], [s.B.index(only[a]) for a in k]] = 1
            w = r / r.sum(1, keepdims=True)
        return w
    def add(s, name, V, F, uv, mat, w=None, bone=None, smooth_=True, which=None, nrm=None):
        """uv: one for each corner of each face, or one for each point"""
        V = np.asarray(V, float); m = bpy.data.meshes.new(name); m.from_pydata(V.tolist(), [], [list(map(int, f)) for f in F])
        ix = np.concatenate([np.asarray(f, int) for f in F]); U = np.asarray(uv, float); U = U[ix] if len(U) == len(V) and len(U) != len(ix) else U
        m.uv_layers.new(name='UVMap').data.foreach_set('uv', U.astype('f4').ravel()); [m.materials.append(x) for x in (mat if isinstance(mat, (list, tuple)) else [mat])]; m.polygons.foreach_set('use_smooth', [smooth_] * len(m.polygons))
        if which is not None: m.polygons.foreach_set('material_index', np.asarray(which, 'i4'))
        m.update(); o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o)
        if nrm is not None: m.normals_split_custom_set_from_vertices((nrm / (np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-9)).tolist())
        if bone: w = np.zeros((len(V), len(s.B))); w[:, s.B.index(bone)] = 1
        elif w is None: w = s.weigh(V)
        H.bind(o, w, s.rig); s.parts.append(o); return o
    def skin(s, name, keep, mat_, size, fine=1):
        """a piece of the skin with a picture of its own. keep: which faces; mat_(F, place, normal, there, colour) paints it"""
        q, qu = s.q[keep], s.qu[keep]; u = H.UV[qu]; lo, hi = u.min((0, 1)) - .002, u.max((0, 1)) + .002; ids, inv = np.unique(q, return_inverse=True); inv = inv.reshape(q.shape); uid, uinv = np.unique(qu, return_inverse=True); uinv = uinv.reshape(q.shape)
        V = s.X[ids]; UVn = (H.UV[uid] - lo) / (hi - lo); at = np.zeros((len(uid), 3)); at[uinv.ravel()] = V[inv.ravel()]; no = s.normal(V); an = np.zeros((len(uid), 3)); an[uinv.ravel()] = no[inv.ravel()]
        T = np.concatenate([uinv[:, [0, 1, 2]], uinv[:, [0, 2, 3]]]); r, m = raster(UVn, T, np.hstack([at, an]), size); r = spread(r, m); box = (lo, hi); mat = mat_(r[..., :3], r[..., 3:], m, box); W = s.w[ids]
        F_ = [[int(a) for a in dict.fromkeys(f)] for f in inv.tolist()]; uu = np.concatenate([UVn[[g for j, g in enumerate(t) if f[j] not in f[:j]]] for f, t in zip(inv.tolist(), uinv.tolist())]); o = s.add(name, V, F_, uu, mat, W)
        if fine: d = o.modifiers.new('fine', 'SUBSURF'); d.levels = d.render_levels = fine; d.boundary_smooth = 'PRESERVE_CORNERS'; o.modifiers.move(1, 0); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='fine')
        return o
    def normal(s, V, bvh=None):
        b = bvh or s.bvh; return np.array([b.find_nearest(Vector(v))[1] for v in V])
    def fit(s, name):
        """something from a pack, fitted to this body: (places, uv, faces, faces' uv, files)"""
        f = pack_file(name); t = next(v for k, v in f.items() if k.endswith('.mhclo')).decode(errors='ignore').split('\n'); sc = np.ones(3); R = []; on = False
        for l in t:
            q = l.split()
            if not q or q[0].startswith('#'): continue
            if q[0] in ('x_scale', 'y_scale', 'z_scale'): i = 'xyz'.index(q[0][0]); sc[i] = abs(s.P[int(q[1])][i] - s.P[int(q[2])][i]) / float(q[3])
            elif q[0] == 'verts': on = True
            elif on and (q[0].lstrip('-').isdigit()): R.append([float(x) for x in q] if len(q) >= 9 else [float(q[0])] * 3 + [1, 0, 0, 0, 0, 0])
            elif on: on = False
        R = np.array([r[:9] for r in R]); i = R[:, :3].astype(int); V0, T, F, FT = obj(next(v for k, v in f.items() if k.endswith('.obj'))); R, i = R[:len(V0)], i[:len(V0)]
        return s.to((s.P[i] * R[:, 3:6, None]).sum(1) + R[:, 6:9] * sc), T, F, FT, f
def picture_of(b): return np.asarray(Image.open(io.BytesIO(b)).convert('RGBA'), float) / 255
def locks(paths, nrm, width, pick, kinds, curl=.25, cols=4, taper=((0, .55), (.18, 1), (.65, .85), (1, .25))):
    """locks of hair: bands along lines, bent across like a roof tile. pick: which of the kinds in the picture each has. Gives places, faces, uv, and the way each point looks"""
    P = np.asarray(paths); n, m = P.shape[:2]; t = np.gradient(P, axis=1); t /= np.linalg.norm(t, axis=2, keepdims=True) + 1e-9; sd = np.cross(t, nrm); sd /= np.linalg.norm(sd, axis=2, keepdims=True) + 1e-9; up = np.cross(sd, t); u = np.linspace(0, 1, m); wd = np.asarray(width)[:, None] * np.interp(u, *np.array(taper).T); x = np.linspace(-1, 1, cols)
    V = P[:, :, None] + sd[:, :, None] * (x * wd[..., None] / 2)[..., None] - up[:, :, None] * (x ** 2 * wd[..., None] * curl)[..., None]; N = up[:, :, None] + sd[:, :, None] * (x * .75)[..., None]
    k = cols; b = (np.arange(n)[:, None, None] * m * k + np.arange(m - 1)[None, :, None] * k + np.arange(k - 1)[None, None]).ravel(); F = np.stack([b, b + 1, b + k + 1, b + k], 1); uu = (np.asarray(pick)[:, None, None] + .03 + .94 * (x + 1) / 2) / kinds; U = np.stack([np.broadcast_to(uu, (n, m, k)), np.broadcast_to(1 - u[None, :, None], (n, m, k))], -1).reshape(-1, 2); return V.reshape(-1, 3), F, U, N.reshape(-1, 3)
