# What every finished person has, whoever they are: skin that is painted finely where it shows, eyes, ears, hands, and a kit that starts with the same ground: a chart of the body to lay things on, straps, buckles, trousers, boots, belts, pouches.
# Taken out of rhea.py once she was right (29 December). A new person is a class of each of the two (people/idris.py shows how) and says only what is their own
import os, json, numpy as np, bpy, human as H, figure as Fg
from figure import *
from wear import *
from hair import Groom, M, stubble, stubbled
from drape import drape, flat, pipe, grid
import wear as We
LINEN = (.50, .43, .335); r_ = np.random.default_rng
HERS = (.07844, .53548, .95512, 1.05039, 1.21908, 1.55938); MARKS = ('foot.L', 'lowerleg01.L', 'upperleg01.L', 'spine04', 'spine02', 'neck01')
def skins(box, size, which):
    """the painted skins, mixed, just the part that is needed. which: (picture, how much of it), …"""
    lo, hi = box; o = 0
    for f, w in which:
        a = H.read(f'{H.A}textures/skin_{f}.jpg')[..., :3]; h, W = a.shape[:2]; Y, X = np.meshgrid(np.linspace((1 - hi[1]) * h, (1 - lo[1]) * h, size[0]) - .5, np.linspace(lo[0] * W, hi[0] * W, size[1]) - .5, indexing='ij'); o = o + w * np.dstack([ND.map_coordinates(a[..., c], [Y, X], order=1, mode='nearest') for c in range(3)])
    return np.clip(o, 0, 1)
def finer(P, there):
    """how many dots of the picture there are in a metre of skin, down and across"""
    f = lambda a: float(1 / np.median(np.linalg.norm(np.diff(P, axis=a), axis=2)[(there[1:] & there[:-1]) if a == 0 else (there[:, 1:] & there[:, :-1])])); return f(0), f(1)
def pores(P, N, there, per):
    """(pores, the fine grain between them) at their real size: a little pit every millimetre, on nose, cheeks and forehead wider than elsewhere. Never lumps: anything broader than two millimetres reads as orange peel (the owner saw it at once)"""
    r = np.random.default_rng(3); q = P[there]; dot = 1 / (per[0] * per[1]); n = int(len(q) * dot / .00095 ** 2 * 1.3); c = q[r.integers(0, len(q), n)]; t = cKDTree(c); near, _ = t.query(c, 2, workers=4); c = c[(near[:, 1] > .00042) | (r.random(n) < .35)]; deep = r.uniform(.35, 1., len(c)); e, i = cKDTree(c).query(q, workers=4); w = max(.00016, .75 * dot ** .5); pit = np.zeros(there.shape); pit[there] = np.exp(-(e / w) ** 2) * deep[i]
    g = r.standard_normal(there.shape); fine = ND.gaussian_filter(g, .8) - ND.gaussian_filter(g, 2.2); return pit, fine / fine.std()
def spots(P, there, per, thick):
    """freckles, round and soft, each its own size and strength; thick: how many there are, 0 to 1"""
    r = np.random.default_rng(21); q = P[there]; t = thick[there]; n = int(len(q) / (per[0] * per[1]) / .0030 ** 2); i = r.integers(0, len(q), n); i = i[r.random(n) < .75 * np.clip(t[i], 0, 1)]; w = r.gamma(6., .00008, len(i)) + .00015; a = r.uniform(.25, 1., len(i)); e, j = cKDTree(q[i]).query(q, 4, workers=4); o = np.zeros(there.shape); o[there] = (np.exp(-(e / w[j]) ** 2) * a[j]).max(1); return o
def skin_mat(name, size, s, face=False):
    def f(P, N, there, box):
        c = skins(box, size, s.SKIN); g = c.mean(2); q = P.reshape(-1, 3); n1 = noise3(q, .055, 3).reshape(size); n2 = ND.gaussian_filter(noise3(q, .016, 5).reshape(size), 3); per = finer(P, there); pit, fine = pores(P, N, there, per)
        low = ND.gaussian_filter(c, (14, 14, 0)); c = low + (c - low) * .8; c = c ** 1.06 * (s.TONE / s.TONE.mean() * s.PALE); c = c * (1 + .012 * n2[..., None] - .055 * pit[..., None]); ro = .53 + .03 * n1 + .05 * pit; h = fine * .000004 - pit * .000048
        dirt = smooth(.25, 1.6, n1 + .55 * n2)
        if face:
            eL, eR = s.eyes; m = (eL + eR) / 2; X, Y, Z = P[..., 0], P[..., 1], P[..., 2]; u = X - m[0]; v = Z - m[2]; front = smooth(.2, .7, -N[..., 1]); d = lambda x, z, a, b: np.exp(-(((u - x) / a) ** 2 + ((v - z) / b) ** 2)) * front
            c, h, ro, dirt = s.features(c, h, ro, dirt, u, v, d, front, P, N, there, per, n1, size)
            neck = smooth(-.115, -.16, v); dirt = np.clip(dirt + neck * .35, 0, 1)
            s.scalp = None
            hz = s.hairline(P) * smooth(.0045, .0085, cKDTree(s.X[:H.N][s.ears()]).query(P)[0]); hz = hz * (.88 - .22 * smooth(.6, .95, -N[..., 1])); c = c * (1 - hz[..., None]) + np.array(s.SCALP) * hz[..., None]; ro += .1 * hz
        else: dirt = np.clip(dirt * 1.25 + .12, 0, 1)
        dirt = np.clip(dirt, 0, 1) * s.DUST; c = c * (1 - dirt[..., None]) + np.array([.42, .315, .235]) * dirt[..., None]; ro = np.clip(ro + dirt * .35, .3, .95)
        return painted(name, c, h, per, ro, bump=1., sub=.14)
    return f
class Person(Figure):
    """somebody with a face. What is their own: SKIN (which painted skins, mixed how), TONE (the colour one sees), PALE (how light), DUST, SCALP, BROW (picture, colour), features() for what only this face has, hairline(), hair()"""
    PALE = .84; DUST = .42; SCALP = (.085, .060, .046); BROWS = 'eyebrow001'; BROW = (.045, .032, .024); LASHES = 'eyelashes01'; TEETH = 'teeth_base'
    # for the skin and the eyes (skins.py, eyeballs.py): which bones the bare arms begin at; the colour a cheek has in the end (None: what TONE makes of the photographs); how deep the lines of the forehead and the eyes are (0 a child, 1 somebody of thirty-two, 2 old);
    # moles (to her left, up from between the eyes, how wide, in metres); the eye: colour inside, outside, its dark ring (linear light), and whose lids (caucasian, asian, african)
    SHOWS = ('wrist.R', 'upperarm02.L'); CHEEK = None; LINES = 1.; MOLES = (); EYE = dict(inner=(.230, .108, .036), outer=(.092, .038, .014), rim=(.030, .016, .010), race='caucasian')
    def __init__(s, *a, **k): super().__init__(*a, **k); s.eyes = np.array([s.J['eye.L'][0], s.J['eye.R'][0]])
    def ears(s):
        """which points of the body are ear"""
        if not hasattr(s, '_ear'):
            e = np.zeros(H.N, bool)
            for k in H.shapes('ear-wing-incr'): Q = np.zeros_like(H.P0); H._shape(Q, k, 1.); d = np.linalg.norm(Q[:H.N], axis=1); e |= d > .30 * d.max()
            s._ear = e
        return s._ear
    PLACES = (-54, -63.6, -74.4, -82.4, -115.5), 28.3     # under the nose, upper lip, between the lips, lower lip, chin (mm below the eyes), and how far out a corner of the mouth is, on the face skins.py was written for
    def places(s, u, v):
        """(u, v) in metres from between the eyes, stretched so that nose, mouth and chin lie where PLACES has them, whatever face it is. Needs s.L, the 68 places of a scanned head; without it nothing is changed"""
        if not hasattr(s, 'L'): return u, v
        m = s.eyes.mean(0); z = lambda *i: (np.mean([s.L[j][2] for j in i]) - m[2]) * 1000; w = [z(33), z(51), z(62, 66), z(57), z(8)]; mx = abs(s.L[48][0] - s.L[54][0]) * 500; W, cx = s.PLACES; v1 = v * 1000; k = smooth(-50, -60, v1); v2 = np.interp(v1, [w[4] - 100, *w[::-1], 0, 200], [W[4] - 100, *W[::-1], 0, 200]); x = np.abs(u) * 1000
        return np.sign(u) * (x * (1 - k) + np.interp(x, [0, mx, mx + 18, 300], [0, cx, cx + 18, 300]) * k) / 1000, v2 / 1000
    def features(s, c, h, ro, dirt, u, v, d, front, P, N, there, per, n1, size): return c, h, ro, dirt
    def eye(s, a): return a
    def teeth(s, V): return V
    def lash(s, a): return a
    def head(s):
        hd = s.bones('head'); C = s.X[s.q].mean(1); n = s.J['neck01'][0]; keep = (hd[s.q].mean(1) > .5) | ((C[:, 2] > n[2] - .035) & (np.abs(C[:, 0]) < .11) & (s.bones('upperarm01.L', 'upperarm01.R')[s.q].mean(1) < .05)); o = s.skin('head', keep, skin_mat('skin_head', (2048, 2048), s, True), (2048, 2048))
        for n, x, r, al in (q for q in (('eyes_high-poly', 'eyes_brown', .17, True), ('eyebrows_' + (s.BROWS or ''), 'eyebrows_' + (s.BROWS or ''), .75, True), ('eyelashes_' + s.LASHES, 'eyelashes_' + s.LASHES, .7, True), ('teeth_teeth_base', 'teeth_teeth_base', .3, False)) if q[0] != 'eyebrows_'):
            V, Q, uv, rf, pw = H.proxy(n, s.P); V = s.teeth(V) if n.startswith('teeth') else V; a = H.read(f'{H.A}textures/{x}.png'); z = n.split('_')[0]
            if z == 'eyes': a[..., :3] = s.eye(a[..., :3])
            if z == 'eyelashes': a = s.lash(a)
            if z == 'eyebrows': a[..., :3] = a[..., :3] * .30 + np.array(s.BROW); a[..., 3] = np.clip(a[..., 3] * 1.7, 0, 1)
            m = H.material(z, picture(z, a), r, alpha=al); p = H._mesh(z, s.to(V), Q, uv, [m]); H.bind(p, (s.w[rf] * np.abs(pw)[..., None]).sum(1), s.rig); s.parts.append(p)
    def hands(s):
        """the skin that shows, from these bones down"""
        for L in 'LR': a = s.bones(next(b for b in s.SHOWS if b.endswith(L)))[s.q].mean(1) > .5; o = s.skin('hand_' + L, a, skin_mat('skin_hand_' + L, (1024, 1024), s), (1024, 1024))
    def cordring(s, o):
        G = []; q = np.linspace(0, 2 * np.pi, 21); T = np.array([-.35, .55, -.75]); T /= np.linalg.norm(T); X = np.cross(T, [0, 0, 1.]); X /= np.linalg.norm(X); Y = np.cross(T, X)
        for t in np.linspace(-.008, .008, 20): rr = .0135 + .0014 * np.abs(np.cos(t / .016 * np.pi * 4)); G.append(o + T * t + np.cos(q)[:, None] * X * rr + np.sin(q)[:, None] * Y * rr)
        I = np.arange(20 * 21).reshape(20, 21); F = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); s.add('cord', np.array(G).reshape(-1, 3), F, np.zeros((420, 2)) + .5, s.cordmat(), bone='head')
    def cordmat(s):
        if not hasattr(s, '_cm'): s._cm = H.material('cord', srgb((.36, .25, .16)), .85)
        return s._cm
class Dress:
    """what somebody wears: one kit, the same few materials and edges everywhere, left like right (the owner: "a uniform", nothing out of the lost and found). A class of its own says WORN, in the order from the skin outwards, and has a function for each piece that is not here"""
    WORN = ''; LEA = (.190, .118, .078); WOOL = (.205, .178, .148); METAL = (.42, .31, .165); LINE = (.46, .39, .28); KNEE = True; name = 'bronze'
    def __init__(d, s):
        d.s = s; d.A = Atlas(s); d.M = []; arm = s.bones('upperarm01.L', 'upperarm01.R')[:H.N]; hd = s.bones('neck02')[:H.N]; q = s.q[(arm[s.q].max(1) < .45) & (hd[s.q].max(1) < .5)]; d.faces = lambda q: [[*dict.fromkeys(f)] for f in q.tolist()]; bv = BVHTree.FromPolygons(s.X[:H.N].tolist(), d.faces(q))
        z = np.linspace(d.z(1.545), d.z(.84), 72); ax = np.stack([0 * z, np.interp(z, [d.z(a) for a in (.84, .95, 1.1, 1.3, 1.5)], d.AXIS or d.middle()), z], 1); d.body = tube(bv, ax, np.array([0, -1., 0]), soft=(3.2, 2.0), arc=20); d.z0 = d.z(1.545); d.tun = d.body.out(.0085, 1.2); d.U = d.tun.u[-1]
        d.solid = [(s.X[:H.N], d.faces(s.q))]
        for f in os.environ.get('WORN', d.WORN).split(): getattr(d, f)()
        d.metal()
    AXIS = TOP = None   # the middle of the body from front to back at five heights, and where a trouser leg begins. Measured on this body if nothing is said
    HERSELF = False
    def z(d, h):
        """every height in this file is Rhea's: here it becomes that of whoever is dressed, by the joints"""
        return h if d.HERSELF else float(np.interp(h, [0, *HERS, 3], [0, *(d.s.J[n][0][2] for n in MARKS), 3 + d.s.J['neck01'][0][2] - HERS[-1]]))
    def middle(d):
        X = d.s.X[:H.N][(d.s.bones('upperarm01.L', 'upperarm01.R')[:H.N] < .1)]; o = []
        for h in (.84, .95, 1.1, 1.3, 1.5): y = X[(np.abs(X[:, 2] - d.z(h)) < .02) & (np.abs(X[:, 0]) < .05 + .1 * (h < .9)), 1]; o.append((y.min() + y.max()) / 2)
        return o
    def v(d, z): return d.z0 - z
    def wt(d, P): return d.s.weigh(P, 12, soft=True)
    def only(d, P, *b): w = np.zeros((len(P), len(d.s.B))); k = smooth(d.z(1.28), d.z(1.44), P[..., 2]); w[:, d.s.B.index(b[0])] = 1 - k; w[:, d.s.B.index(b[1])] = k; return w
    def mix(d, P, L, k): w = np.zeros((len(P), len(d.s.B))); w[:, d.s.B.index(f'shoulder01.{L}')] = 1 - k; w[:, d.s.B.index(f'upperarm01.{L}')] = k; return w
    def legs(d, P, wide=.07):
        """hangs from the hips; lower down it goes a little with the leg that is nearer"""
        s = d.s; k = .62 * smooth(d.z(1.02), d.z(.70), P[:, 2]); l = smooth(-wide, wide, P[:, 0]); w = np.zeros((len(P), len(s.B))); w[:, s.B.index('spine05')] = 1 - k; w[:, s.B.index('upperleg01.L')] = k * l; w[:, s.B.index('upperleg01.R')] = k * (1 - l); return w
    # the same everywhere
    def buckle(d, ch, at, w, h, wt, off=.004, r=.0021):
        """a real one: a bronze frame, and the pin across"""
        a = np.linspace(0, 2 * np.pi, 28, endpoint=False); q = lambda t: np.sign(t) * np.abs(t) ** .45; u = at[0] + q(np.cos(a)) * w; v = at[1] + q(np.sin(a)) * h; P, N = ch.at(u, v); P = P + N * off; n = N.mean(0); V, F = rod(P, r, 8, True, up=n); d.M.append((V, F, wt(V))); u = np.linspace(at[0] - w * 1.02, at[0] + w * 1.08, 7); P, N = ch.at(u, np.full(7, at[1])); V, F = rod(P + N * (off + .0016), r * .72, 6, up=n); d.M.append((V, F, wt(V)))
    def metal(d):
        if not d.M: return
        m = H.material('bronze', srgb(d.METAL), .42); m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = .92; V, F, W, o = [], [], [], 0
        for a, f, w in d.M: V.append(a); F.append(f + o); W.append(w); o += len(a)
        d.s.add('bronze', np.concatenate(V), np.concatenate(F), np.zeros((o, 2)) + .5, m, np.concatenate(W))
    def strap(d, name, ch, box, wt, off, col=None, buckle=None, per=1700, back=0., seed=5):
        """a leather strap: straight, stitched, always the same leather"""
        p = Sheet(box, per, seed); p.h += .0034; leather(p, col or d.LEA, .003, .0045); p.age(.35, .45); d.A.put(name, p, ch, .006, off=off, wt=wt, keep=.7, back=back)
        if buckle is not None: d.buckle(ch, (buckle, (box[2] + box[3]) / 2), .0125, (box[3] - box[2]) / 2 + .0015, wt, off + .0052)
    # cloth, from the skin outwards
    def trousers(d):
        """close-fitting, dark wool, a quilted pad on the knee; they go into the boots. One leg falls by itself, the other is its mirror image"""
        s, A = d.s, d.A; J = lambda n, k=0: s.J[f'{n}.L'][k]; q = s.q[s.bones('upperleg01.L')[:H.N][s.q].min(1) > .35]; F = d.faces(q); X = s.X[:H.N]; P = line([d.TOP or J('upperleg01') + [-.009, 0, .010], J('upperleg02'), J('lowerleg01'), J('lowerleg02'), J('foot') + [0, 0, .03]], 110); c = tube(BVHTree.FromPolygons(X.tolist(), F), P, np.array([.22, -1., 0]), n=88, soft=(2, 1.5), arc=50, reach=.16)
        k = c.G[:, 0, 2] > d.z(.30); v = c.v[k]; G = c.G[k][:, :-1]; N = c.N[k][:, :-1]; C = np.linalg.norm(np.diff(c.G[k], axis=1), axis=2).sum(1); vk = float(v[np.argmin(np.linalg.norm(P[k] - J('lowerleg01'), axis=1))]); ez = np.interp(v, [0, vk - .10, vk, vk + .08, v[-1]], [.006, .008, .009, .012, .006]); vr = np.cumsum(np.diff(v, prepend=v[0]) * np.interp(v, [0, vk - .14, vk - .04, vk + .06, v[-1]], [1., 1.02, 1.12, 1.12, 1.14])); pin = np.zeros(G.shape[:2]); pin[:4] = 1; pin[-3:] = 1
        D = drape(G + N * ez[:, None, None], pipe(C + 2 * np.pi * ez * np.interp(v, [0, vk, v[-1]], [1., 1.15, 1.1]), vr, G.shape[1]), pin, [(X, F)], frames=45, closed=True, bend=.35, thick=.0025); D = np.concatenate([D, D[:, :1]], 1); u = c.u; U = u[-1]; left = Chart(D, u, vr); vk = float(np.interp(vk, v, vr)); d.leg = {'L': left, 'R': mirror(left)}
        for L in 'LR': g = d.leg[L].G[:, :-1]; d.solid.append((g.reshape(-1, 3), grid(*g.shape[:2], True)))
        for sd, L in ((1, 'L'), (-1, 'R')):
            p = Sheet((-U, U, 0, vr[-1]), 1250, 71 + sd); weave(p, d.WOOL, .0013); sm = np.abs(p.u - sd * U * .5); groove(p, sm, .0018, .0010); p.dark(.4, smooth(.002, 0, sm))
            for x in (.004,): st = (np.abs(sm - x) < .0005) & (np.sin(p.v * 2 * np.pi / .006) > -.3); p.tint((.40, .34, .25), st * .7)
            if d.KNEE:
                m = p.inside([(-.052, vk - .085), (.052, vk - .085), (.060, vk - .070), (.058, vk + .050), (.046, vk + .064), (-.046, vk + .064), (-.058, vk + .050), (-.060, vk - .070)]); e = sdf(m, p.per); k = smooth(-.0004, .0006, e); p.tint(np.array(d.LEA) * .95 * (1 + .06 * p.noise(.02, 5))[..., None], k); y = (p.v - vk) / .0215; f = np.abs(y - np.floor(y) - .5) * 2; p.h += k * (.0014 + .0026 * np.sqrt(np.clip(1 - f ** 3, 0, 1)) * smooth(.004, .010, e)); p.dark(.4, k * smooth(.86, 1, f) * smooth(.004, .010, e)); st = (np.abs(e - .0035) < .0006) & (np.sin((p.u + p.v) * 2 * np.pi / .006) > -.3); p.tint((.46, .39, .28), st * .8); p.r = np.where(m, .68, p.r); p.tint((.36, .30, .23), .20 * smooth(.45, .66, p.v) + .22 * k * smooth(.045, 0, np.hypot(p.u, p.v - vk)))
            A.put('trousers', p, d.leg[L], .0085, wt=lambda P, u, v: s.weigh(P, 12, soft=True), keep=.55, soft=.003, fold=.6)
    def ex_(d):
        if not hasattr(d, 'ex'): sk = getattr(d, 'sk', None) or hang(d.tun, d.v(d.z(1.10)), .60, .20, .003, .018); k = d.tun.v < d.v(d.z(1.105)); d.ex = Chart(np.concatenate([d.tun.G[k], sk.G[1:]]), d.tun.u, np.concatenate([d.tun.v[k], d.v(d.z(1.10)) + sk.v[1:]]))
        return d.ex
    def pouch(d, u, z, w, seed):
        """a leather box with a lid"""
        P, N = d.ex_().at(np.array([u]), np.array([d.v(z)])); P, N = P[0] + N[0] * .012, N[0] * [1, 1, .1]; N /= np.linalg.norm(N); X = np.cross([0, 0, 1.], N); X /= np.linalg.norm(X); Y = np.cross(N, X); Y = -Y if Y[2] > 0 else Y; h = w * 1.10; dp = .036; n = 33
        a, b = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n)); hgt = dp * np.sqrt(np.clip(1 - np.abs(a) ** 7, 0, 1)) * np.sqrt(np.clip(1 - np.abs(b) ** 7, 0, 1)); G = P + (a * w / 2)[..., None] * X + (b * h / 2)[..., None] * Y + hgt[..., None] * N
        if np.cross(G[17, 16] - G[16, 16], G[16, 17] - G[16, 16]) @ N < 0: G = G[:, ::-1]
        ch = Chart(G, np.linspace(-w * .72, w * .72, n), np.linspace(0, h * 1.35, n)); H_ = h * 1.35; p = Sheet((-w * .72, w * .72, 0, H_), 1700, seed); p.h += .001; leather(p, d.LEA, .002, 0); lid = p.v < H_ * .60 - .5 * np.maximum(np.abs(p.u) - w * .3, 0); dl = sdf(lid, p.per); p.h += .0032 * smooth(0, .002, dl); p.dark(.5, smooth(.004, 0, -dl) * (dl < 0)); st = (np.abs(dl - .0045) < .0006) & (np.sin((p.u + p.v) * 2 * np.pi / .006) > -.3); p.tint((.46, .39, .28), st * .8); tb = (np.abs(p.u) < .009) & (p.v < H_ * .74); dt = sdf(tb, p.per); p.h += .0028 * smooth(0, .0015, dt); p.dark(.25, smooth(.002, 0, np.abs(dt))); rivet(p, (0, H_ * .66), .0052); p.age(.35, .5); d.A.put('pouch', p, ch, .0055, keep=.6, wt=lambda P, u, v: d.legs(P) * .35 + d.s.weigh(P, 10, ('spine05',)) * .65)
    def armc(d, L):
        if not hasattr(d, 'arm'): d.arm = {}
        if L in d.arm: return d.arm[L]
        s = d.s; sd = 1 if L == 'L' else -1; am = s.bones(f'upperarm01.{L}')[:H.N] - s.bones(f'finger1-1.{L}', *[f'finger{k}-2.{L}' for k in (2, 3, 4, 5)])[:H.N]; q = s.q[am[s.q].min(1) > .5]; bv = BVHTree.FromPolygons(s.X[:H.N].tolist(), d.faces(q)); J = lambda n, k=0: s.J[f'{n}.{L}'][k]; P = line([J('upperarm01') + [sd * -.01, 0, .02], J('upperarm02'), J('lowerarm01') * .97 + J('lowerarm02') * .03, J('lowerarm02'), J('wrist'), J('finger3-1') * .85 + J('wrist') * .15], 100); ch = tube(bv, P, np.array([sd * .6, 0, .8]), n=64, soft=(1.6, 1.4), arc=62, reach=.12); d.el = float(ch.v[np.argmin(np.linalg.norm(P - J('lowerarm01'), axis=1))]); d.wr = float(ch.v[np.argmin(np.linalg.norm(P - J('wrist'), axis=1))]); d.arm[L] = ch; return ch
    def boots(d):
        """made for them: a stout foot with a sole and a toe cap, a shaft that fits the calf. What goes round the shaft: shin()"""
        s, A = d.s, d.A; X = s.X[:H.N]
        lz = np.linspace(d.z(.40), d.z(.16), 13); xk = X[:, 0] > .05; sh = []
        for z in lz: a = X[np.nonzero(xk & (np.abs(X[:, 2] - z) < .06))[0]]; k = np.abs(a[:, 2] - z); a = a[k < max(.012, np.sort(k)[11])]; g = d.leg['L'].G.reshape(-1, 3) if hasattr(d, 'leg') else a; g = g[np.abs(g[:, 2] - z) < .012]; a = np.concatenate([a, g]) if len(g) else a; m = .0065; sh.append([(a[:, 0].min() + a[:, 0].max()) / 2, a[:, 1].min() - m, z, a[:, 1].max() + m, z, (a[:, 0].max() - a[:, 0].min()) / 2 + m])
        sh = np.array(sh); sh = np.stack([ND.gaussian_filter1d(sh[:, k], 1.4, mode='nearest') for k in range(6)], 1); ax = s.J['foot.L'][0]; cx, cy = ax[0], ax[1] + .008; e = sh[-1]
        F = [(-.056, .146, .046, .108, .0415), (-.058, .126, .056, .070, .0405), (-.062, .112, .058, .038, .0400), (-.070, .100, .045, .016, .0395), (-.082, .089, .010, .012, .0400), (-.100, .078, -.045, .012, .0430), (-.122, .069, -.095, .012, .0475), (-.146, .064, -.132, .012, .0495), (-.168, .060, -.160, .012, .0480), (-.186, .053, -.181, .013, .0420), (-.199, .043, -.196, .016, .0310), (-.206, .032, -.205, .022, .0140), (-.207, .028, -.207, .026, .002)]
        ft = X[xk & (X[:, 2] < .06)]; toe = (ax[1] - ft[:, 1].min()) / .1922; heel = ft[:, 1].max() - ax[1] - .0461; wide = np.ptp(ft[ft[:, 1] < ax[1] - .12, 0]) / .0950; far = lambda q: q * toe if q < 0 else q + heel * smooth(0, .04, q); F = F if d.HERSELF else [(far(a), b, far(c), f, w * wide) for a, b, c, f, w in F]; back = 0 if d.HERSELF else heel   # drawn round Rhea's foot
        st = np.concatenate([sh, [[cx + .004 * min(i, 6) / 6, cy + a, b, cy + c, f, w] for i, (a, b, c, f, w) in enumerate(F)]]); T = line(st, 120); n = 72; an = np.linspace(-np.pi, np.pi, n + 1); G = np.zeros((120, n + 1, 3)); foot = smooth(.13, .08, (T[:, 2] + T[:, 4]) / 2)
        for i, (x, ty, tz, by, bz, w) in enumerate(T):
            t = np.array([ty, tz]); b = np.array([by, bz]); c = np.cos(an); p = np.where(c < 0, 1 - .52 * foot[i], 1.); cc = np.sign(c) * np.abs(c) ** p; sn = np.sign(np.sin(an)) * np.abs(np.sin(an)) ** (1 - .22 * foot[i]); m = (t + b) / 2 + (t - b) / 2 * cc[:, None]; G[i] = np.stack([x + sn * w * (1 - .10 * foot[i] * np.maximum(cc, 0)), m[:, 0], m[:, 1]], 1)
        v = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(G[:, n // 2], axis=0), axis=1))]); U = np.linalg.norm(np.diff(G[20], axis=0), axis=1).sum() / 2; left = Chart(G, an / np.pi * U, v); va = float(v[np.argmin(np.abs(G[:, n // 2, 2] - .128))]); vt = float(v[np.argmin(np.abs(G[:, n // 2, 1] - (cy - .150)))]); out = np.array([[x - w * 1.0, y] for x, y, w in [(q[0], (q[3] if q[4] < .03 else q[3]), q[5]) for q in T if q[4] < .030]]); 
        o1 = np.array([(q[0], q[3], q[5]) for q in T if q[4] < .035 or q[2] < .05]); o1 = np.concatenate([[[o1[0, 0], cy + .056 + back, .016], [o1[0, 0], cy + .052 + back, .029]], o1]); o1 = o1[np.argsort(-o1[:, 1])]; ol = np.concatenate([o1[:, :2] + np.stack([o1[:, 2], 0 * o1[:, 2]], 1), (o1[:, :2] - np.stack([o1[:, 2], 0 * o1[:, 2]], 1))[::-1]]); ol = np.concatenate([ol, ol[:1]]); L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ol, axis=0), axis=1))]); tt = np.linspace(0, L_[-1], 97); ol = np.stack([np.interp(tt, L_, ol[:, k]) for k in (0, 1)], 1)[:-1]; ol = np.stack([ND.gaussian_filter1d(ol[:, k], 1.6, mode='wrap') for k in (0, 1)], 1); nr = np.roll(ol, -1, 0) - np.roll(ol, 1, 0); nr = np.stack([-nr[:, 1], nr[:, 0]], 1); nr /= np.linalg.norm(nr, axis=1, keepdims=True); ce = ol.mean(0); nr = nr if ((ol - ce) * nr).sum(1).mean() > 0 else -nr
        pr = [(-.012, .0215), (.0035, .0215), (.0050, .0195), (.0050, .013), (.0035, .012), (.0045, .010), (.0045, .001), (.0025, .0), (-.03, .0)]; S_ = np.array([np.concatenate([ol + nr * a, np.full((96, 1), b)], 1) for a, b in pr])
        if not d.HERSELF:   # closed underneath, in to the middle line: with only a rim one saw into it, and its ragged inner edge, whenever a heel was lifted
            i0, i1 = np.argmin(ol[:, 1]), np.argmax(ol[:, 1]); sd_ = [np.arange(i0, i0 + (i1 - i0) % 96 + 1) % 96, np.arange(i1, i1 + (i0 - i1) % 96 + 1) % 96]; y_ = ol[:, 1].clip(ol[i0, 1] + .022, ol[i1, 1] - .022); mid_ = np.mean([np.interp(y_, *(ol[k][np.argsort(ol[k][:, 1])][:, [1, 0]].T)) for k in sd_], 0); mid_ = np.stack([mid_, y_], 1); S_[-1] = np.concatenate([ol * .5 + mid_ * .5, np.zeros((96, 1))], 1); S_ = np.concatenate([S_, np.concatenate([mid_, np.zeros((96, 1))], 1)[None]]); pr = pr[:-1] + [(-.018, .0), (-.036, .0)]
        S_ = np.concatenate([S_, S_[:, :1]], 1); vs = np.concatenate([[0], np.cumsum([np.hypot(a2 - a1, b2 - b1) for (a1, b1), (a2, b2) in zip(pr[:-1], pr[1:])])]); so = Chart(S_, tt - tt[-1] / 2, vs); so = so if (so.N[3] * np.concatenate([nr, nr[:1]])[:, [0, 1, 1]] * [1, 1, 0]).sum(1).mean() > 0 else Chart(S_[:, ::-1], so.u, vs)
        def toes(w, P):
            """boot and sole bend at the ball of the foot, all in one: one bone for all toes"""
            b = s.J[f'toe2-1.{L}'][0]; k = smooth(b[1] + .030, b[1] - .022, P[:, 1]) * (P[:, 2] < .12); i, j = s.B.index(f'toe2-1.{L}'), s.B.index(f'foot.{L}'); w = w.copy(); w[:, i] = w[:, j] * k; w[:, j] *= 1 - k; return w
        def only_foot(P): w = np.zeros((len(P), len(s.B))); w[:, s.B.index(f'foot.{L}')] = 1; return toes(w, P)
        for sd, L in ((1, 'L'), (-1, 'R')):
            ch = left if sd > 0 else mirror(left); w = lambda P, u=0, v=0: toes(s.weigh(P, 6, (f'lowerleg01.{L}', f'lowerleg02.{L}', f'foot.{L}')), P); p = Sheet((-U, U, 0, v[-1]), 1500, 80); D = np.array(d.LEA) * .92
            for k_, (y, a) in enumerate(((va - .052, .0016), (va - .030, .0026), (va - .008, .0030), (va + .014, .0022))): y_ = y + .010 * np.cos(p.u / U * np.pi) * (1 if k_ % 2 else -1) + .004 * p.noise(.05, k_, 2); p.h -= a * np.exp(-((p.v - y_) / .0045) ** 2) * smooth(U * .8, U * .4, np.abs(p.u)); p.h += a * .8 * np.exp(-((p.v - y_ - .010) / .006) ** 2) * smooth(U * .8, U * .4, np.abs(p.u))
            leather(p, D, .003, 0); cap = p.v - vt - .012 * (p.u / U * 2) ** 2; k = smooth(-.0004, .0006, cap); p.h += .0016 * k; p.tint(D * .82, k * .7); vam = np.minimum(p.v - va + .004, U * .60 - np.abs(p.u)); k2 = smooth(-.0004, .0006, vam); p.h += .0012 * k2
            for q in (cap, vam): stt = (np.abs(q - .0035) < .0006) & (np.sin((p.u + p.v) * 2 * np.pi / .006) > -.3); p.tint((.46, .39, .28), stt * .8); p.dark(.4, smooth(.0012, 0, np.abs(q)))
            bind(p, p.v, .012, np.array(d.LEA) * .8); p.tint((.36, .30, .23), .30 * smooth(va, vt, p.v) * smooth(-1., 1., p.noise(.03, 8, 3)) + .30 * smooth(U * .55, U * .9, np.abs(p.u)) * smooth(va - .02, va + .05, p.v)); p.age(.35, .45); A.put('boot', p, ch, .0065, wt=w, keep=.55, back=0.)
            p = Sheet((so.u[0], so.u[-1], 0, vs[-1]), 1500, 83); p.c[:] = np.array([.105, .080, .062]); p.c *= (1 + .10 * p.noise(.01, 1))[..., None]; stt = (np.abs(p.v - .0125) < .0008) & (np.sin(p.u * 2 * np.pi / .007) > -.2); p.tint((.46, .39, .28), stt * .8); p.tint((.36, .30, .23), .35 * smooth(.022, .032, p.v)); A.put('sole', p, so if sd > 0 else mirror(so), .0045, wt=lambda P, u, v: only_foot(P), keep=.7)
            d.shin(L, sd, ch, va, U, w)
    def shin(d, L, sd, ch, va, U, w): pass
def finish(s):
    """fewer triangles where nobody would see them: the same for everybody"""
    for o in s.parts + [o for o in bpy.data.objects if o.type == 'MESH']:
        k = {'head': .55, 'hand_L': .35, 'hand_R': .35, 'teeth': .2}.get(o.name.split('.')[0])
        if k and not o.get('few'): o['few'] = 1; m = o.modifiers.new('few', 'DECIMATE'); m.ratio = k; o.modifiers.move(len(o.modifiers) - 1, 0); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='few')
