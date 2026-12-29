# Hair, the same way for everybody. 1: strands. Hundreds of single hairs in strips, each with its way, thickness, colour and depth; what they look like from in front is baked into one picture (strips).
# 2: the groom (Groom): strips with their root in the skin, combed over the head, gathered in locks. 3: how light runs along hair is js/view/hair.js, in the game itself.
import numpy as np, scipy.ndimage as ND, os, hashlib
from scipy.spatial import cKDTree
from mathutils import Vector
from figure import *
from wear import smooth, line
# the strips side by side in the picture: how many dots wide, single hairs, how many bundles they lie in, how wide it is on the head (metres)
KIND = [(512, 460, 8, .019), (512, 330, 7, .017), (256, 150, 4, .0095), (256, 105, 4, .009), (256, 60, 3, .009), (128, 24, 2, .0045), (128, 9, 1, .0045)]
X0 = np.concatenate([[0], np.cumsum([k[0] for k in KIND])]); WIDE = np.array([k[3] for k in KIND])
def strips(h=2048, seed=11):
    """grows the strands and bakes them: tint (grey, the colour itself comes from the head), what is there, height, and for the shader: shade between the hairs, which hair (0 to 1), which way it runs"""
    f = os.path.join(KEEP, f'strips_{hashlib.sha1((repr(KIND) + str((h, seed, 5))).encode()).hexdigest()[:12]}.npz')
    if os.path.exists(f): return [np.load(f)[k].astype(float) for k in 'cazoif']
    out = []; y = np.linspace(0, 1, h)
    for k, (w, n, nb, wide) in enumerate(KIND):
        r = np.random.default_rng(seed + k); C, A, Z, I, F = (np.zeros((h, w)) for _ in range(5)); wob = lambda m, a, s: ND.gaussian_filter1d(np.cumsum(r.normal(0, 1, (m, h)), 1), s, axis=1) * a / np.sqrt(h)
        bx = (np.arange(nb) + .5) / nb * .80 + .10 + r.normal(0, .04, nb); by = bx[:, None] + wob(nb, .07, 60) * smooth(0, .3, y); bz = r.random(nb); bl = r.normal(1, .07, nb); b = r.integers(0, nb, n); z = .35 * bz[b] + .65 * r.random(n); dx = r.normal(0, 1, n); gather = r.uniform(.35, 1, n)[:, None]
        x0 = np.clip(bx[b] + dx * .62 / nb, .03, .97); sp = (.40 / nb) * (1 - .45 * smooth(.25, .95, y)); x = x0[:, None] * (1 - gather * smooth(.03, .5, y)) + (by[b] + dx[:, None] * sp) * gather * smooth(.03, .5, y); x += wob(n, .030, 25) * smooth(0, .4, y) + r.normal(0, .012, n)[:, None] * np.sin(y * r.uniform(8, 26, n)[:, None] + r.uniform(0, 6.3, n)[:, None]) * smooth(.05, .5, y)
        st = r.random(n) < .10; x += (st * r.normal(0, .16, n))[:, None] * smooth(.2, 1, y) ** 1.6; x = .5 + .475 * np.tanh((x - .5) / .475 * 1.15) / np.tanh(1.15); px = x * w   # some leave their bundle
        s0 = r.uniform(0, .075, n) * (1 if k < 5 else .3); s1 = np.where(r.random(n) < .55, r.uniform(.84, 1, n), r.uniform(.42, .9, n)); thick = r.uniform(1.9, 3.1, n)[:, None] * smooth(-.02, .05, y - s0[:, None]) * (1 - .72 * smooth(s1[:, None] - .45, s1[:, None], y)); on = (y > s0[:, None]) & (y < s1[:, None]); lum = bl[b] * np.exp(r.normal(0, .14, n)) * np.where(r.random(n) < .06, 1.18, 1); ident = r.random(n); slope = np.gradient(px, axis=1) * (wide / w) / (.24 / h); Zt = z[:, None] + .10 * (1 - ((x - by[b]) / sp / 2.2) ** 2)
        for i in np.argsort(z):
            j = np.nonzero(on[i])[0]; c0 = np.floor(px[i, j]).astype(int)
            for q in range(-2, 3):
                c = c0 + q; ok = (c >= 1) & (c < w - 1); t = thick[i, j]; a = np.clip(t / 2 + .5 - np.abs(c + .5 - px[i, j]), 0, 1) * np.minimum(t, 1); a = a[ok]; J = j[ok]; c = c[ok]; e = (c + .5 - px[i, J]) / np.maximum(thick[i, J] / 2, .5); round_ = 1 - .18 * e * e
                for M, v in ((C, lum[i] * round_), (Z, Zt[i, J]), (I, ident[i]), (F, slope[i, J])): M[J, c] = M[J, c] * (1 - a) + v * a
                A[J, c] = A[J, c] * (1 - a) + a
        g = lambda M, s: ND.gaussian_filter(M * A, s) / (ND.gaussian_filter(A, s) + 1e-3); solid = A > .4; O = np.clip(1 - 1.5 * np.clip(g(Z, (24, 5)) - Z, 0, 1) - .5 * np.clip(g(Z, (40, 14)) - Z, 0, 1), .25, 1)
        i = ND.distance_transform_edt(~solid, return_distances=False, return_indices=True); fill = lambda M: M[i[0], i[1]]; out.append([fill(C / np.maximum(A, .2) * np.minimum(A, 1)) if 0 else fill(C), A, fill(Z), fill(O), fill(I), fill(F)])   # no dark seam round a hair where the picture gets smaller
    R = [np.hstack([o[q] for o in out]) for q in range(6)]; os.makedirs(KEEP, exist_ok=True); np.savez_compressed(f, **{k: v.astype('f4') for k, v in zip('cazoif', R)}); return R
KEEP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets_src', 'work', 'hair')
def material(name='hair'):
    """the picture as Blender and the way out into the game want it. The colour of the head is in the points (Color): one picture does for everybody"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    C, A, Z, O, I, F = strips(); h = C.shape[0]; y = np.linspace(0, 1, h)[:, None]; tint = np.clip(C * (.62 + .38 * smooth(0, .22, y) + .16 * smooth(.55, 1, y)) * (.55 + .45 * O) * .86, 0, 1); z = ND.gaussian_filter(Z, (3, 1.2)); gx = np.gradient(z, axis=1) * 5; n = np.stack([-gx, 0 * gx, 1 + 0 * gx], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    m = painted(name, np.repeat(tint[..., None], 3, 2), rough=.36 + .36 * I, metal=.5 + .5 * np.clip(F / .6, -1, 1), alpha=np.clip(A * 1.15, 0, 1), normal=n * .5 + .5, bump=.6); t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value = .25; m.use_backface_culling = False
    l = b.inputs['Metallic'].links[0]; s = l.from_socket; t.links.remove(l); q = t.nodes.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; q.inputs[1].default_value = 0.; t.links.new(s, q.inputs[0]); t.links.new(q.outputs[0], b.inputs['Metallic'])   # blue says which way the hair runs: for the shader, not metal
    l = b.inputs['Base Color'].links[0]; s = l.from_socket; t.links.remove(l); c = t.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Color'; x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1.; t.links.new(s, x.inputs[6]); t.links.new(c.outputs[0], x.inputs[7]); t.links.new(x.outputs[2], b.inputs['Base Color']); return m
class Groom:
    """hair combed over one head. f: the figure, line(P): 1 where hair grows, tie: where it is bound, part: how far to her left it is parted, colour as one sees it"""
    N = 22
    def __init__(g, f, line_, tie, part=.014, sweep=1.75, colour=(.25, .17, .125), seed=4):
        g.f, g.line, g.tie, g.part, g.sweep, g.colour = f, line_, np.asarray(tie), part, sweep, np.array(colour) ** 2.2; g.r = np.random.default_rng(seed); X = f.X[:H.N]; g.m = f.eyes.mean(0); g.c = g.m + [0, .085, .02]; g.ear = f.ears(); g.hl = np.where(g.ear, 0, line_(X)); hd = f.bones('head')[:H.N]; g.hd = hd; g.EX = X[g.ear]; g.Et = cKDTree(g.EX); Z = X[g.hl > .3]; D = Z - g.c; g.L = np.linalg.norm(D, axis=1); g.egg = cKDTree(D / g.L[:, None])
        T = f.q[(g.hl[f.q].max(1) > .22) & (hd[f.q].min(1) > .3)]; A = f.X[T]; ar = np.linalg.norm(np.cross(A[:, 2] - A[:, 0], A[:, 3] - A[:, 1]), axis=1); g.T, g.ar = T, ar / ar.sum(); g.S = []; g.u = np.linspace(0, 1, g.N); n = 170; g.gR = g.roots(n); g.gQ, g.gN = g.ways(g.gR); g.gt = cKDTree(g.gR); w = np.cumsum(g.r.normal(0, 1, (n, g.N, 2)), 1); g.gw = ND.gaussian_filter1d(w - w[:, :1], 3, axis=1) * .0012; g.gl = g.r.uniform(.6, 1.25, n)
    def far(g, V): return np.linalg.norm(V - g.tie, axis=-1)
    def near(g, x): a, n, _, _ = g.f.bvh.find_nearest(Vector(x)); return np.array(a), np.array(n)
    def on(g, x):
        """the skull without ears and hollows: only for finding the way"""
        d = x - g.c; d = d / np.linalg.norm(d, axis=-1, keepdims=True); q, i = g.egg.query(d, 10); w = 1 / (q + .02) ** 2; return g.c + d * ((g.L[i] * w).sum(-1) / w.sum(-1))[..., None], d
    def ways(g, R, push=1.6):
        """all of them at once: from the roots over the head to the tie, to both sides of the parting first, round the ears"""
        m, tie, n = g.m, g.tie, g.N; x, no = g.on(R); Q, nn = [x], [no]; st = ((g.far(x) * 1.18 + .01) / (n - 1))[:, None]; v = 0
        for j in range(n - 1):
            up = smooth(.0, .13, tie[1] - .03 - x[:, 1]) * (1 - .75 * smooth(.02, .075, np.abs(x[:, 0]))); a = tie + np.stack([0 * up, 0 * up, .30 * up], 1) - x; a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-9; a[:, 0] += g.sweep * np.tanh((x[:, 0] - g.part) / .026) * smooth(.105, .025, x[:, 1] - m[1]) * smooth(.085, .045, np.abs(x[:, 0])) * smooth(m[2] + .030, m[2] + .055, x[:, 2]); de, ie = g.Et.query(x); w = x - g.EX[ie]; w /= np.linalg.norm(w, axis=1, keepdims=True) + 1e-9; a = a + (w + [0, 0, .8]) * (push * smooth(.026, .008, de) * (x[:, 2] > m[2] - .030))[:, None]
            a -= no * (a * no).sum(1, keepdims=True); a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-9; v = a if j == 0 else v * .6 + a * .4; close = g.far(x) < .022; y, n2 = g.on(x + v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-9) * st); x = np.where(close[:, None], x + (tie - x) * .3, y); no = np.where(close[:, None], no, n2); Q.append(x); nn.append(no)
        return ND.gaussian_filter1d(np.stack(Q, 1), 1.1, axis=1, mode='nearest'), ND.gaussian_filter1d(np.stack(nn, 1), 1.5, axis=1, mode='nearest')
    def roots(g, n, a=.45, b=9., ear=9., mid=9.):
        R = np.zeros((0, 3)); r = g.r; X = g.f.X
        while len(R) < n: i = r.choice(len(g.T), n * 2, p=g.ar); f, h = r.random((2, n * 2)); Q = X[g.T[i]]; p = Q[:, 0] * ((1 - f) * (1 - h))[:, None] + Q[:, 1] * (f * (1 - h))[:, None] + Q[:, 2] * (f * h)[:, None] + Q[:, 3] * ((1 - f) * h)[:, None]; l = g.line(p) + r.normal(0, .16, len(p)) * (g.line(p) > .02); e = g.Et.query(p)[0]; R = np.concatenate([R, p[(l > a) & (l < b) & (e > .003) & (e < ear) & (np.hypot(p[:, 0] - g.part, (p[:, 1] - g.m[1] - .03) * .6) < mid)]])
        return R[:n]
    def grow(g, n, kinds, clump, lift, stray=0., part=None, push=1.6, free=.0010, steps=12, cols=2, roll=12., scale=1., **where):
        """n strips from the skin to the tie. kinds: which of the picture; clump: how much they gather in locks; lift: how high they stand; stray: how much they wave; part: how much of the way they go; roll: degrees they lean"""
        r, u, m = g.r, g.u, g.m; R = g.roots(n, **where); kinds = r.choice(kinds, n); wid = WIDE[kinds] * r.uniform(.8, 1.15, n) * scale; Q, no = g.ways(R, push); i = g.gt.query(R, 3)[1][np.arange(n), r.integers(0, 2, n)]; ds = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(Q, axis=1), axis=2), 1)], 1); k = clump * smooth(.05, .55, u) * r.uniform(.6, 1.1, n)[:, None]; k = np.minimum(k, .96)[..., None]; Q = Q * (1 - k) + (g.gQ[i] + r.normal(0, .0026, (n, 1, 3))) * k; no = no * (1 - k) + g.gN[i] * k; no /= np.linalg.norm(no, axis=2, keepdims=True); t = np.gradient(Q, axis=1); t /= np.linalg.norm(t, axis=2, keepdims=True) + 1e-9; sd = np.cross(t, no)
        hi = (.0012 + .0105 * (1 - np.exp(-ds / .045)) * g.gl[i][:, None] * lift) * r.uniform(.45, 1.12, n)[:, None]; hi = (hi * (1 - .5 * smooth(.75, 1, u)) - .0016 * smooth(.05, 0, u)) * (.45 + .55 * smooth(-.02, .05, Q[..., 2] - m[2])); ph = r.uniform(0, 6.28, (2, n, 1)); a = stray * np.sin(np.pi * np.minimum(u * 1.1, 1)) * (.12 + .88 * smooth(m[2] + .010, m[2] + .060, Q[..., 2])); up = hi + g.gw[i][..., 0] + a * np.abs(np.sin(u * 4 + ph[0])); Q = Q + no * up[..., None] + sd * (g.gw[i][..., 1] * 1.6 + a * .8 * np.sin(u * 5 + ph[1]))[..., None]
        s_ = [g.near(x) for x in R]; p0 = np.array([x[0] for x in s_]); n0 = np.array([x[1] for x in s_]); Q[:, 0] = p0 - n0 * .0012; Q[:, 1] = np.where((np.linalg.norm(Q[:, 1] - p0, axis=1) < .03)[:, None], Q[:, 1], (Q[:, 2] + p0) / 2)
        de, ie = g.Et.query(Q); Q = Q + ((Q - g.EX[ie]) / (de[..., None] + 1e-6) * .5 + np.array([0, 0, .5]) + no * .5) * (np.clip(.0045 - de, 0, 1) * (de < .0045))[..., None]; Q[:, 1:] = ND.gaussian_filter1d(Q, .8, axis=1, mode='nearest')[:, 1:]; ok = (g.Et.query(Q[:, 2:18].reshape(-1, 3))[0].reshape(n, -1) > free).all(1)
        e = (np.ones(n) if part is None else r.uniform(*part, n))[:, None] * np.linspace(0, 1, steps); J = e * (g.N - 1); j0 = np.minimum(J.astype(int), g.N - 2); f = (J - j0)[..., None]; I = np.arange(n)[:, None]; mix = lambda q: q[I, j0] * (1 - f) + q[I, j0 + 1] * f; Q, no = mix(Q), mix(no); g.put(Q[ok], no[ok], wid[ok], kinds[ok], cols, roll)
    def put(g, P, no, wid, kinds, cols=2, roll=12., name='hair', loose=0., taper=((0, .8), (.2, 1), (1, .9))):
        P = np.asarray(P, float); no = np.asarray(no, float); n, m = P.shape[:2]; r = g.r; t = np.gradient(P, axis=1); t /= np.linalg.norm(t, axis=2, keepdims=True) + 1e-9; no = no - t * (no * t).sum(2, keepdims=True); no /= np.linalg.norm(no, axis=2, keepdims=True) + 1e-9; sd = np.cross(t, no); a = np.radians(r.normal(0, roll, n))[:, None, None] * smooth(0, .3, np.linspace(0, 1, m))[None, :, None]; sd, up = sd * np.cos(a) + no * np.sin(a), no * np.cos(a) - sd * np.sin(a); wd = np.asarray(wid)[:, None] * np.interp(np.linspace(0, 1, m), *np.array(taper).T); x = np.linspace(-1, 1, cols)
        V = P[:, :, None] + sd[:, :, None] * (x * wd[..., None] / 2)[..., None] - up[:, :, None] * (x ** 2 * wd[..., None] * .10)[..., None]; o = V - g.c; o /= np.linalg.norm(o, axis=-1, keepdims=True); N = (up[:, :, None] + sd[:, :, None] * (x * .6)[..., None]) * .6 + o * .5; N /= np.linalg.norm(N, axis=-1, keepdims=True); kinds = np.asarray(kinds); flip = r.random(n) < .5; x_ = np.where(flip[:, None], -x[None], x[None]) if 0 else np.broadcast_to(x, (n, cols)); a0, a1 = (X0[kinds] + 3) / X0[-1], (X0[kinds + 1] - 3) / X0[-1]; U = np.stack([np.broadcast_to((a0[:, None] + (a1 - a0)[:, None] * (x_ + 1) / 2)[:, None], (n, m, cols)), np.broadcast_to(1 - np.linspace(0, 1, m)[None, :, None], (n, m, cols))], -1)
        b = (np.arange(n)[:, None, None] * m * cols + np.arange(m - 1)[None, :, None] * cols + np.arange(cols - 1)[None, None]).ravel(); g.S.append(dict(V=V.reshape(-1, 3), F=np.stack([b, b + 1, b + cols + 1, b + cols], 1), U=U.reshape(-1, 2), N=N.reshape(-1, 3), T=np.broadcast_to(t[:, :, None], V.shape).reshape(-1, 3), u=np.broadcast_to(np.linspace(0, 1, m)[None, :, None], (n, m, cols)).reshape(-1), name=name, tone=np.repeat(np.exp(r.normal(0, .10, n)), m * cols), loose=loose))
    def strand(g, pts, n, spread, kinds=(3, 4, 5), lift=(.002, .006), steps=16, scale=.8):
        """what has come loose: n strips along these points (seen from between the eyes), the first in the skin"""
        r = g.r; pts = g.m + np.array(pts); pts[0] = g.near(pts[0])[0]; P, N = [], []
        for i in range(n):
            e = r.normal(0, 1, (len(pts), 3)) * np.linspace(.25, 1, len(pts))[:, None] ** 1.5 * spread; e[:, 1] *= .6; q = line(pts + e, steps); cut = r.uniform(.72, 1.) if i else 1.; q = np.stack([np.interp(np.linspace(0, cut, steps), np.linspace(0, 1, steps), q[:, a]) for a in range(3)], 1); q[0] = g.near(q[0])[0]; d = r.uniform(*lift) + .004 * abs(e[0, 0]) / spread; q = np.array([g.shell(p, d * min(1, j / 4)) for j, p in enumerate(q)]); q[1:] = ND.gaussian_filter1d(q, .9, axis=0, mode='nearest')[1:]; s_ = [g.near(p) for p in q]; no = np.array([x[1] for x in s_]); q[0] = s_[0][0] - s_[0][1] * .001; P.append(q); N.append(ND.gaussian_filter1d(no, 2.5, axis=0, mode='nearest'))
        k = r.choice(kinds, n); g.put(P, N, WIDE[k] * r.uniform(.7, 1.1, n) * scale, k, 2, 25., 'strands', 1., ((0, .25), (.35, 1), (1, 1.1)))
    def shell(g, p, d):
        """pushed straight out from the middle of the head: the nearest skin would pull points together, and the strand gets kinks"""
        c = np.array([0, g.m[1] + .085, min(p[2], g.m[2] + .070)]); v = p - c; l = np.linalg.norm(v); v = v / l; h = g.f.bvh.ray_cast(Vector(c + v * .3), Vector(-v), .3)[0]; return p if h is None else c + v * max(l, np.linalg.norm(np.array(h) - c) + d)
    def cap(g):
        """the dark ground under it, as good as on the skin"""
        s = g.f; k = (g.hl[s.q].min(1) > .5) & (g.hd[s.q].min(1) > .4); ids, inv = np.unique(s.q[k], return_inverse=True); inv = inv.reshape(-1, 4); V = s.X[ids].copy(); out = (V - g.c) / np.linalg.norm(V - g.c, axis=1, keepdims=True); e = np.sort(np.concatenate([inv[:, [0, 1]], inv[:, [1, 2]], inv[:, [2, 3]], inv[:, [3, 0]]]), 1); ue, n = np.unique(e, axis=0, return_counts=True); rim = V[np.unique(ue[(n == 1) & (ue[:, 0] != ue[:, 1])])]; ds = cKDTree(rim).query(V)[0]; V += out * (-.0012 + .0032 * smooth(.004, .040, ds))[:, None]
        o = s.add('hair_cap', V, [[int(a) for a in dict.fromkeys(f)] for f in inv.tolist()], np.zeros((len(V), 2)) + .5, painted('hair_cap', np.ones((8, 8, 3)) * (g.colour * .30) ** (1 / 2.2), rough=np.full((8, 8), .95)), bone='head'); sd = o.modifiers.new('fine', 'SUBSURF'); sd.levels = 1; o.modifiers.move(len(o.modifiers) - 1, 0); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='fine')
    def done(g, weights=None):
        """shade: what lies under other hair is dark. Then into the figure, with the way of each strand for the game"""
        for name in dict.fromkeys(p['name'] for p in g.S):
            L = [p for p in g.S if p['name'] == name]; V, F, o = [], [], 0
            for p in L: V.append(p['V']); F.append(p['F'] + o); o += len(p['V'])
            V, F = np.concatenate(V), np.concatenate(F); j = lambda k: np.concatenate([p[k] for p in L]); d = V - g.c if name != 'tail' else V - g.tail_[1][np.argmin(((V[:, None] - g.tail_[1][None]) ** 2).sum(-1), 1)]; h = np.linalg.norm(d, axis=1); w = d / (h[:, None] + 1e-9)
            if name == 'strands': O = .70 + .30 * smooth(0, .2, j('u'))
            else: q, i = cKDTree(np.concatenate([w * .09, 0 * w[:, :1]], 1) if name == 'hair' else V).query(np.concatenate([w * .09, 0 * w[:, :1]], 1) if name == 'hair' else V, 48); top = np.percentile(h[i], 90, axis=1); O = np.clip(1 - (top - h) / (.0095 if name == 'hair' else .013), 0, 1); O = (.16 + .84 * O ** 1.15) * (.72 + .28 * smooth(0, .10, j('u'))) if name == 'hair' else .38 + .62 * O
            c = g.colour * (j('tone') * (.80 + .35 * j('u')))[:, None]; mat = material(); W = None if weights is None else weights(name, V); ob = g.f.add(name, V, F, j('U'), mat, W, bone=None if W is not None else 'head', nrm=j('N')); T = j('T') * np.maximum(O, .05)[:, None]
            a = ob.data.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([c * (.45 + .55 * O)[:, None], np.ones((len(V), 1))], 1).astype('f4').ravel()); a = ob.data.attributes.new('_HAIR', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', T[:, [0, 2, 1]].astype('f4').ravel() * np.tile(np.array([1, 1, -1], 'f4'), len(T)))   # the way out turns the figure upright, but not this
