# The CC0 human of MakeHuman as a mesh in Blender: a body with the shapes one asks for, its skeleton, skin, eyes, brows, lashes and teeth. Reads assets_src/base (setup.sh). Metres, feet on z = 0, looking along -Y
import bpy, gzip, json, os, struct, numpy as np
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); A = R + '/assets_src/base/'; W = R + '/assets_src/work/'; os.makedirs(W, exist_ok=True)
def pack(f):
    b = gzip.open(A + f).read(); n = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8 + n].decode().rstrip('\0 ')); o = 8 + n; T = dict(Uint32Array='u4', Float32Array='f4', Uint8Array='u1', Int16Array='i2', Uint16Array='u2', Int32Array='i4', Int8Array='i1'); return h['meta'], {a['name']: np.frombuffer(b, T[a['type']], a['length'], o + a['offset']).copy() for a in h['arrays']}
BM, BA = pack('base.pack'); TM, TA = pack('targets.pack'); P0 = BA['positions'].reshape(-1, 3).astype(float); F = BA['faceVerts'].reshape(-1, 4); FU = BA['faceUVs'].reshape(-1, 4); UV = BA['uvs'].reshape(-1, 2); N = 13380   # corners of the body itself; after them come helpers for clothes
D = np.stack([(TA[c + 'lo'].astype('u2') | (TA[c + 'hi'].astype('u2') << 8)).astype('i2') for c in 'xyz'], 1)
def shapes(part=''): return sorted(k for k in TM['targets'] if part in k)
def _shape(P, k, w):
    if k.startswith('own/'): P += OWN[k]() * w; return
    o, n, s = TM['targets'][k]; ix = np.cumsum(TA['idx'][o:o + n].astype('i8')); np.add.at(P, ix, np.cumsum(D[o:o + n].astype('i8'), 0).astype('i2') * s * w)
def pull(P, w):
    """the last touch by likeness.py: single points brought exactly where they belong, what lies round them goes along. The balls of the eyes stay where they are. w: at (points), by (how far), wide (how far it reaches)"""
    c = P[w['at']].copy(); b = np.array(w['by']); go = np.ones(len(P), bool); ref = proxy('eyes_high-poly', P)[3]; go[np.unique(ref)] = False
    for n in ('eye.L', 'eye.R'):
        for e in ('head', 'tail'): go[BM['joints'][next(q for q in BM['bones'] if q['name'] == n)[e]]] = False
    i = np.nonzero(go)[0]; i = i[(np.linalg.norm(P[i] - c.mean(0), axis=1) < 3.)]; d = np.linalg.norm(P[i][:, None] - c[None], axis=2); P[i] += np.exp(-(d / w['wide']) ** 2) @ b
def _narrow(s):
    """the face alone narrower (1: by a tenth) or wider, from the temples to the mouth: the head behind the ears stays. MakeHuman only has both together"""
    B = P0.copy(); _shape(B, 'macrodetails/caucasian-male-young', 1.); e = B[BM['joints'][next(q for q in BM['bones'] if q['name'] == 'eye.L')['head']]].mean(0) * [0, 1, 1]; X = (B - e) * 1800 / np.ptp(B[:N, 1]); st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); o = np.zeros_like(B); o[:, 0] = s * .10 * B[:, 0] * st(-88, -48, X[:, 2]) * st(52, 14, X[:, 1]) * st(-92, -58, X[:, 1]) * st(16, 44, np.abs(X[:, 0])); return o
OWN = {'own/face-narrow-incr': lambda: _narrow(-1), 'own/face-narrow-decr': lambda: _narrow(1)}
def shape(sex, age, race, muscle, weight, more):
    """age: child, young, old, or (one, other, how far between). more: names from shapes(), each with its strength; what begins with l- goes for both sides"""
    P = P0.copy()
    for a, w in [(age, 1)] if isinstance(age, str) else [(age[0], 1 - age[2]), (age[1], age[2])]:
        _shape(P, f'macrodetails/{race}-{sex}-{a}', w); _shape(P, f'macrodetails/universal-{sex}-{a}-{muscle}-{weight}', w); k = f'macrodetails/proportions/{sex}-{a}-{muscle}-{weight}-idealproportions'
        if k in TM['targets']: _shape(P, k, .5 * w)
    for k, w in more.items():
        if k == 'pull': pull(P, w); continue
        if k == 'scan': import scans; P = scans.face(P, w['w'], w['tall']); continue
        _shape(P, k, w)
        if '/l-' in k: _shape(P, k.replace('/l-', '/r-'), w)
    return P
def _mesh(name, V, Q, uv, mats, which=None):
    m = bpy.data.meshes.new(name); u = []; f = []
    for q, t in zip(Q.tolist(), uv): k = [i for i in range(4) if q[i] not in q[:i]]; f.append([q[i] for i in k]); u += [t[i] for i in k]
    m.from_pydata(V.tolist(), [], f); m.uv_layers.new(name='UVMap').data.foreach_set('uv', np.asarray(u, 'f4').ravel()); [m.materials.append(x) for x in mats]; m.polygons.foreach_set('use_smooth', [True] * len(m.polygons))
    if which is not None: m.polygons.foreach_set('material_index', np.asarray(which, 'i4'))
    m.update(); o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); return o
def image(name, a, data=False):
    """numbers (from above, 0 to 1) as a picture kept with the character"""
    h, w = a.shape[:2]; clear = a.shape[2] == 4; a = a if clear else np.dstack([a, np.ones((h, w))]); i = bpy.data.images.new(name, w, h, alpha=clear, is_data=data); i.pixels.foreach_set(a[::-1].astype('f4').ravel()); i.pack(); return i
def read(f): i = bpy.data.images.load(f, check_existing=False); w, h = i.size; a = np.empty(w * h * 4, 'f4'); i.pixels.foreach_get(a); bpy.data.images.remove(i); return a.reshape(h, w, 4)[::-1].copy()
def blur(a, r):
    for ax in (0, 1):
        for _ in range(3): k = 2 * r + 1; n = a.shape[ax]; p = [(0, 0)] * a.ndim; p[ax] = (r + 1, r); c = np.cumsum(np.pad(a, p, 'edge'), ax, dtype='f8'); a = (np.take(c, range(k, k + n), ax) - np.take(c, range(0, n), ax)) / k
    return a
def material(name, col=None, rough=.6, normal=None, rmap=None, sub=0., alpha=False, bump=1.):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; I = b.inputs; I['Roughness'].default_value = rough
    def tex(i, data=False): n = t.nodes.new('ShaderNodeTexImage'); n.image = i; i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return n
    if isinstance(col, bpy.types.Image):
        n = tex(col); t.links.new(n.outputs[0], I['Base Color'])
        if alpha: t.links.new(n.outputs[1], I['Alpha'])
    elif col: I['Base Color'].default_value = (*col, 1)
    if rmap: s = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(tex(rmap, True).outputs[0], s.inputs[0]); t.links.new(s.outputs[1], I['Roughness'])
    if normal: n = t.nodes.new('ShaderNodeNormalMap'); n.inputs[0].default_value = bump; t.links.new(tex(normal, True).outputs[0], n.inputs[1]); t.links.new(n.outputs[0], I['Normal'])
    if sub: I['Subsurface Weight'].default_value = sub; I['Subsurface Radius'].default_value = (1., .32, .16); I['Subsurface Scale'].default_value = .010
    return m
def skin(which, tone=(1, 1, 1)):
    """the painted skin, and from it how it lies (pores, lines) and where it shines. which: one of assets_src/base/textures, or the whole path of a picture"""
    c = read(which if os.path.isabs(which) else f'{A}textures/skin_{which}.jpg')[..., :3]; g = c.mean(2); hi = g - blur(g, 3); mid = blur(g, 2) - blur(g, 24); h = hi + mid * .45; s = 5.; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * s; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * s; l = np.sqrt(gx ** 2 + gy ** 2 + 1); nm = np.dstack([.5 - .5 * gx / l, .5 + .5 * gy / l, .5 + .5 / l]); ro = blur(np.clip(.50 - 1.2 * mid - 1.5 * hi, .34, .68), 2)
    col = np.clip(np.clip(c, 0, 1) ** 2.2 * np.asarray(tone), 0, 1) ** (1 / 2.2); return material('skin', image('skin_color', col), normal=image('skin_normal', nm, True), rmap=image('skin_rough', np.dstack([ro] * 3), True), sub=.16, bump=.7)
def proxy(n, P):
    m, a = pack('proxies/' + n + '.pack'); r = a['refs'].reshape(-1, 3).astype(int); w = a['weights'].reshape(-1, 3); o = a['offsets'].reshape(-1, 3); sc = json.loads(m['scale'].replace("'", '"')) if isinstance(m['scale'], str) else m['scale']; s = np.array([abs(P[i][k] - P[j][k]) / d for k, (i, j, d) in enumerate(sc)]) if not isinstance(sc, dict) else np.ones(3); return (P[r] * w[..., None]).sum(1) + o * s, a['faceVerts'].reshape(-1, 4), a['uvs'].reshape(-1, 2)[a['faceUVs'].reshape(-1, 4)], r, w
def under(*names):
    """which bones hang from these, themselves too"""
    on = set(names)
    for _ in BM['bones']: on |= {b['name'] for b in BM['bones'] if b['parent'] in on}
    return [i for i, b in enumerate(BM['bones']) if b['name'] in on]
def suited(P, w, q):
    """which faces are bare (head, neck down to a collar, hands), and the body drawn smooth where the suit is, as cloth lies"""
    hd = w[:, under('head')].sum(1); ha = w[:, under('wrist.L', 'wrist.R')].sum(1); n = P[BM['joints']['neck01____head']].mean(0); C = P[q].mean(1); high = C[:, 1] > n[1] + .22 - .35 * (C[:, 2] - n[2]); bare = (high & (np.abs(C[:, 0]) < 1.2)) | (hd[q].mean(1) > .5) | (ha[q].mean(1) > .5)
    e = np.unique(np.sort(np.concatenate([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 3]], q[:, [3, 0]]]), 1), axis=0); e = e[e[:, 0] != e[:, 1]]; d = np.bincount(e.ravel(), minlength=N); body = w[:, [i for i, b in enumerate(BM['bones']) if b['name'].startswith(('spine', 'breast', 'pelvis', 'root', 'clavicle', 'upperleg01'))]].sum(1); k = np.clip(body / .8, 0, 1); k[np.unique(q[bare])] = 0; X = P[:N].copy()
    mean = lambda V: np.stack([np.bincount(e[:, 0], V[e[:, 1], c], N) + np.bincount(e[:, 1], V[e[:, 0], c], N) for c in range(3)], 1) / np.maximum(d, 1)[:, None]; k = k * (d > 0)
    for _ in range(4): k = np.minimum(k, .5 * k + .5 * mean(np.repeat(k[:, None], 3, 1))[:, 0])
    for i in range(90): X += (mean(X) - X) * ((.62 if i % 2 == 0 else -.64) * k)[:, None]   # in and out again: small things go, the figure stays
    P[:N] = X; return bare
def human(sex='female', age='young', race='caucasian', muscle='averagemuscle', weight='averageweight', more={}, height=None, tone=(1, 1, 1), eyes='darkbrown', brows='eyebrow001', lashes='eyelashes01', suit=(.050, .054, .062), smooth=0):
    """gives (body, skeleton, parts). suit: the plain colour of what the body always wears: it is never bare, clothes go over it. smooth: rounder, with four times the triangles; what is drawn is what goes into the game"""
    P = shape(sex, age, race, muscle, weight, more); y0 = P[:N, 1].min(); k = .1 if height is None else height / (P[:N, 1].max() - y0); to = lambda V: np.stack([V[:, 0], -V[:, 2], V[:, 1] - y0], 1) * k   # theirs is y up and z forward
    t = {'child': 0, 'young': 0, 'old': 1}[age] if isinstance(age, str) else age[2]; old = 'young' if t < .3 else 'old' if t > .75 else 'middleage'; w = _weights(); q = F[(F < N).all(1)]; bare = suited(P, w[:N], q)
    rig = skeleton({n: P[i].mean(0) for n, i in BM['joints'].items()}, to); body = _mesh('body', to(P[:N]), q, UV[FU[(F < N).all(1)]], [skin(f'{old}_{race}_{sex}', tone), material('undersuit', suit, .85)], np.where(bare, 0, 1)); bind(body, w[:N], rig); parts = [body]
    for n, x, r, al in (('eyes_high-poly', 'eyes_' + eyes, .08, True), ('eyebrows_' + brows, 'eyebrows_' + brows, .75, True), ('eyelashes_' + lashes, 'eyelashes_' + lashes, .7, True), ('teeth_teeth_base', 'teeth_teeth_base', .3, False)):
        V, Q, uv, rf, pw = proxy(n, P); i = bpy.data.images.load(f'{A}textures/{x}.png'); i.pack(); z = n.split('_')[0]; o = _mesh(z, to(V), Q, uv, [material(z, i, r, alpha=al)]); bind(o, (w[rf] * np.abs(pw)[..., None]).sum(1), rig); parts.append(o)
    if smooth: s = body.modifiers.new('smooth', 'SUBSURF'); s.levels = s.render_levels = smooth; body.modifiers.move(1, 0); bpy.context.view_layer.objects.active = body; bpy.ops.object.modifier_apply(modifier='smooth')
    return body, rig, parts
def _weights():
    o, b, v = BA['wOff'].astype(int), BA['wBone'].astype(int), BA['wVal'].astype(float); n = len(o) - 1; x = np.zeros((n, len(BM['bones']))); np.add.at(x, (np.repeat(np.arange(n), np.diff(o)), b), v); s = x.sum(1, keepdims=True); return x / np.where(s > 0, s, 1)
def skeleton(J, to):
    a = bpy.data.armatures.new('rig'); o = bpy.data.objects.new('rig', a); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT')
    for b in BM['bones']: e = a.edit_bones.new(b['name']); h, t = to(np.stack([J[b['head']], J[b['tail']]])); e.head = h; e.tail = t if np.linalg.norm(t - h) > 1e-4 else h + [0, 0, .01]
    for b in BM['bones']:
        if b['parent']: a.edit_bones[b['name']].parent = a.edit_bones[b['parent']]
    bpy.ops.object.mode_set(mode='OBJECT'); return o
def bind(o, w, rig, most=4):
    ix = np.argsort(-w, 1)[:, :most]; keep = np.zeros_like(w); np.put_along_axis(keep, ix, np.take_along_axis(w, ix, 1), 1); keep /= np.maximum(keep.sum(1, keepdims=True), 1e-9)
    for i, b in enumerate(BM['bones']):
        on = np.nonzero(keep[:, i] > .003)[0]
        if len(on): g = o.vertex_groups.new(name=b['name']); [g.add([int(j)], float(keep[j, i]), 'REPLACE') for j in on]
    m = o.modifiers.new('rig', 'ARMATURE'); m.object = rig; o.parent = rig
