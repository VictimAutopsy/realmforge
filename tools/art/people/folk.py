# The people of the town, one by one: a body, a face, and clothes that are really draped over them. Run with the number of the figure; gives work/<name>.npz
import sys, os, hashlib, time; import os; HERE = os.environ.get('PPL') or os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from figure import *
import drape
from mathutils.bvhtree import BVHTree
from mathutils import Vector
ROLE = dict(top=0, low=1, skin=2, hair=3, boot=4, trim=5, iron=6, wood=7, white=8, eye=9, belt=10, mail=11, brass=12, straw=13, hat=14, lash=15)
OPT = dict(always=0, hatA=1, hatB=2, hood=3, beard=4, apron=5, cape=6, bag=7, cup=8, basket=9, tool=10, bare=11, collar=12)
arm = ARM; leg = LEG
def edges(q): e = np.sort(np.concatenate([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 3]], q[:, [3, 0]]]), 1); e = e[e[:, 0] != e[:, 1]]; return np.unique(e, axis=0, return_counts=True)
def cut(Q, keep, *arr): q = Q[keep]; u, i = np.unique(q, return_inverse=True); return i.reshape(-1, 4), u, [a[u] for a in arr]
def sub(V, Q, *A):
    """each face in four, drawn smooth. A goes along"""
    e, c = edges(Q); n = len(V); key = {tuple(x): n + i for i, x in enumerate(e)}; f0 = n + len(e); F4 = []
    f = lambda a: np.concatenate([a, a[e].mean(1), a[Q].mean(1)]) if a is not None else None
    for i, q in enumerate(Q): m = [key.get((min(q[k], q[(k + 1) % 4]), max(q[k], q[(k + 1) % 4])), q[k]) for k in range(4)]; F4 += [[q[k], m[k], f0 + i, m[k - 1]] for k in range(4)]
    F4 = np.array(F4); V2 = f(V); L, d = lap(len(V2), F4); e2, c2 = edges(F4); b = np.zeros(len(V2), bool); b[e2[c2 == 1].ravel()] = True; S = L @ V2; V2 = np.where(b[:, None], V2, .5 * V2 + .5 * S); return V2, F4, [f(a) for a in A]
class Piece:
    def __init__(s, V, Q, role, uv, w, name='', opt=0, keep=1.): s.V = np.asarray(V, float); s.Q = np.asarray(Q, int); s.role = np.full(len(s.Q), role) if np.isscalar(role) else np.asarray(role); s.uv = np.asarray(uv, float); w = np.asarray(w, float); s.w = w / (w.sum(1, keepdims=True) + 1e-9); s.name = name; s.opt = opt; s.keep = keep
def noise(V, f, seed=1):
    r = np.random.default_rng(seed); o = 0
    for k in range(5): d = r.normal(size=3); d /= np.linalg.norm(d); o = o + np.sin(V @ d * f * r.uniform(.7, 1.4) + r.uniform(0, 6.3) + 1.3 * np.sin(V @ r.normal(size=3) * f * .4))
    return o / 3
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x) - a) / (b - a), 0, 1))
def hashed(f):
    """what took long to work out is kept"""
    def g(*a, **k):
        h = hashlib.md5(); [h.update(np.ascontiguousarray(np.round(x, 5)).tobytes() if isinstance(x, np.ndarray) else (b''.join(np.ascontiguousarray(np.round(np.asarray(y, float), 5)).tobytes() for z in x for y in z) if isinstance(x, list) else repr(x).encode() if not (isinstance(x, tuple) and any(isinstance(e, np.ndarray) for e in x)) else b''.join(np.asarray(e).tobytes() if isinstance(e, np.ndarray) else repr(e).encode() for e in x))) for x in list(a) + sorted(k.items(), key=lambda q: q[0])] + [h.update(open(HERE + '/drape.py', 'rb').read())]; p = f'{HERE}/cache/{h.hexdigest()}.npz'; os.makedirs(HERE + '/cache', exist_ok=True)
        if os.path.exists(p): z = np.load(p); return z['a'], z['b']
        r = f(*a, **k); np.savez_compressed(p, a=r[0], b=r[1]); return r
    return g
SIM = hashed(lambda *a, **k: drape.sim(*a, **k))
class Fig:
    def __init__(s, P, name, head=1.10, hand=1.10, armout=.16):
        X, s.j = rest(P, armout); j = s.j; s.name = name
        # as in a painted story: head and hands a touch larger than life
        c = j['neck'] + [0, .03, .02]; k = PWA[:, [3, 4, 23]] @ [.35, 1, 1]; X = X + (X - c) * (k * (head - 1))[:, None]
        for t, sg in ((8, 1), (12, -1)): c = j['wr'] * [sg, 1, 1]; X = X + (X - c) * ((PWA[:, t] + PWA[:, 26 if sg > 0 else 27]) * (hand - 1))[:, None]
        j['fg'] = j['wr'] + (j['fg'] - j['wr']) * hand
        j['head'] = c0 = (j['neck'] + [0, .03, .02]) + (j['head'] - j['neck'] - [0, .03, .02]) * head; j['jaw'] = (j['neck'] + [0, .03, .02]) + (j['jaw'] - j['neck'] - [0, .03, .02]) * head
        s.XA = X; s.X = X[:13380]; s.L, s.d = lap(13380, QF)
        k = smooth(j['belt_'] if 'belt_' in j else j['spine'][1], j['chest'][1], X[:13380, 1]) * smooth(j['neck'][1] - .06, j['neck'][1] - .13, X[:13380, 1]) * smooth(.02, .06, X[:13380, 2]) * (arm(PW) < .3)
        for _ in range(170): X[:13380] = X[:13380] + (s.L @ X[:13380] - X[:13380]) * (k * .9)[:, None]; s.N = normals(s.X, QF); s.parts = []; s.top = s.X[:, 1].max(); s.k = s.top / 1.754; s.belt = j['spine'][1] + .02 * s.k; s.hip = j['H'][1]
        s.skull = np.array([0, s.top - .115 * head * max(s.k, .9), 0]); q = s.X[(PW[:, 4] > .9) & (s.X[:, 1] > s.top - .09)][:, 2]; s.skull[2] = (q.min() + q.max()) / 2; s.arms = arm(PW) > .5; q = ~s.arms[QF].any(1); s.noarms = (s.X, QF[q]); s.all = (s.X, QF); s.col = []; m = PW[:, 8] + PW[:, 12] + PW[:, 26] + PW[:, 27] < .3; s.nohands = (s.X, QF[m[QF].all(1)])
    def add(s, *a, **k): p = Piece(*a, **k); s.parts.append(p); return p
    # ---- cloth over a part of the body
    def patch(s, sel, ease, role, it=12, name='', grow=0., pin=None, frames=36, fine=1, rim=.01, opt=0, over=(), only=None, keep=1., edge=None, floor=None, bend=.5, tidy=2, post=None, gravity=1., sub_=1, tent=0.):
        """sel(X, PW): which corners it covers; ease: how far off it lies. grow: how much too large the cloth is, then it is draped; pin(V, w, edge) says where it is held"""
        X0, N0, W0 = (s.X, s.N, PW); m = sel(X0, W0); f = m[QF].all(1); q, u, (X, N, w) = cut(QF, f, X0, N0, W0); L, d = lap(len(u), q); e = ease(X) if callable(ease) else np.full(len(u), float(ease)); Nn = N.copy()
        for _ in range(6): Nn = L @ Nn
        Nn /= np.linalg.norm(Nn, axis=1)[:, None] + 1e-9; V = X + Nn * e[:, None]; uq, ct = edges(q); B = uq[ct == 1]; ei = np.unique(B); nb = {k: [] for k in ei}; [(nb[a].append(b), nb[b].append(a)) for a, b in B]; e2 = np.array([(nb[k] + nb[k])[:2] for k in ei])
        for i in range(it):
            V2 = L @ V; V2[ei] = .5 * V[ei] + .25 * (V[e2[:, 0]] + V[e2[:, 1]]); k = ((V2 - X) * Nn).sum(1); V = V2 + Nn * np.maximum(0, e * .8 - k)[:, None]
        if tent:
            j = s.j; ys = np.arange(s.belt - .04, j['S'][1] + .03, .015); H = [s.hull(y, .012, 0.) for y in ys]; RR = np.array([h[0] for h in H]); CC = np.array([h[1][1] for h in H]); RR = np.array([RR[max(0, i - 1):i + 2].mean(0) for i in range(len(ys))]); iy = np.clip((V[:, 1] - ys[0]) / .015, 0, len(ys) - 1.001); i0 = iy.astype(int); fy = iy - i0; cz = CC[i0] * (1 - fy) + CC[i0 + 1] * fy; a = np.mod(np.arctan2(V[:, 0], V[:, 2] - cz), 2 * np.pi) / (2 * np.pi) * 56; ia = a.astype(int) % 56; fa = a - a.astype(int); g = lambda ii: RR[ii, ia] * (1 - fa) + RR[ii, (ia + 1) % 56] * fa; Rh = g(i0) * (1 - fy) + g(i0 + 1) * fy + e * .8; R0 = np.hypot(V[:, 0], V[:, 2] - cz); kk = tent * smooth(j['S'][1] + .01, j['S'][1] - .06, V[:, 1]) * smooth(.45, .15, arm(w)); f = 1 + np.maximum(0, Rh / np.maximum(R0, 1e-3) - 1) * kk; V = np.c_[V[:, 0] * f, V[:, 1], cz + (V[:, 2] - cz) * f]
            for _ in range(5): V2 = L @ V; V2[ei] = V[ei]; V = V2
        for _ in range(4): w = L @ w
        w /= w.sum(1, keepdims=True)
        if floor is not None: V[:, 1] = np.maximum(V[:, 1], floor)
        w0 = w
        for _ in range(sub_): V, q, (w,) = sub(V, q, w)
        uv = s.uvs(V, q, w)
        if grow:
            uq, ct = edges(q); ed = np.zeros(len(V), bool); ed[uq[ct == 1].ravel()] = True; p = pin(V, w, ed) if pin else ed * 1.; V, q2 = SIM(V, q, p, [s.nohands, *over], grow=grow, frames=frames, sub=0, bend=bend, gravity=gravity, tight=smooth(s.j['S'][1] - .10, s.j['S'][1] - .02, V[:, 1])); L, _ = lap(len(V), q)
            for _ in range(tidy): V = np.where(ed[:, None], V, .6 * V + .4 * (L @ V))
        if post is not None: V = post(V, w)
        p = s.add(V, q, role, uv, w, name, opt, keep); 
        if rim: s.rim(p, rim)
        return p
    def under(s, outer, *names, gap=.005, deep=.09):
        """what is worn below lies below: pushed in where it would come through, and left away where nobody sees it"""
        ao = arm(outer.w)[outer.Q].mean(1); mk = lambda m: BVHTree.FromPolygons([Vector(v) for v in outer.V], [tuple(dict.fromkeys(int(i) for i in q)) for q in outer.Q[m]]) if m.any() else None; BB = (mk(ao < .75), mk(ao > .25)); uq, ct = edges(outer.Q); rimT = cKDTree(outer.V[np.unique(uq[ct == 1])]) if (ct == 1).any() else None
        for p in s.parts:
            if p is outer or p.name not in names: continue
            hid = np.zeros(len(p.V), bool); ap = arm(p.w)
            for _ in range(2):
                for i, v in enumerate(p.V):
                    B = BB[int(ap[i] > .5)]
                    if B is None: continue
                    l, n, _i, d = B.find_nearest(Vector(v), .03)
                    if l is None: continue
                    n = np.array(n); l = np.array(l); o = v - l; h = o @ n; side = np.linalg.norm(o - n * h)
                    if side < .012 and -gap < h < .03: p.V[i] = v - n * (h + gap); h = -gap
                    hid[i] = side < .004 and h <= -gap * .9
            if rimT is not None: hid &= rimT.query(p.V)[0] > np.where(ap > .5, .035, deep if (ao > .6).any() else np.where(ap > .08, .13, deep))
            k = ~hid[p.Q].all(1); p.Q = p.Q[k]; p.uv = p.uv[k]; p.role = p.role[k]; u, i = np.unique(p.Q, return_inverse=True); p.Q = i.reshape(-1, 4); p.V = p.V[u]; p.w = p.w[u]
    def rim(s, p, t):
        """the edge of cloth has a thickness: turned inwards"""
        uq, ct = edges(p.Q); B = uq[ct == 1]; n = len(p.V); u, i = np.unique(B, return_inverse=True); i = i.reshape(-1, 2); N = normals(p.V, p.Q); In = p.V[u] - N[u] * t; ori = set(); 
        for a, b, c, d in p.Q: ori.update(((a, b), (b, c), (c, d), (d, a)))
        own = {}
        for fi, f in enumerate(p.Q):
            for k in range(4): own[(f[k], f[(k + 1) % 4])] = (fi, k)
        q = []; uv = []; r = []
        for (a, b), (i0, i1) in zip(B, i):
            if (a, b) in ori: a, b, i0, i1 = b, a, i1, i0
            fi, k = own[(b, a)]; q.append([a, b, n + i1, n + i0]); ub, ua = p.uv[fi][k], p.uv[fi][(k + 1) % 4]; uv.append([ua, ub, ub + [.004, .006], ua + [.004, .006]]); r.append(p.role[fi])
        p.V = np.vstack([p.V, In]); p.Q = np.vstack([p.Q, q]); p.w = np.vstack([p.w, p.w[u]]); p.uv = np.concatenate([p.uv, uv]); p.role = np.r_[p.role, r]
    def uvs(s, V, q, w):
        """how the weave runs: round the body or the limb, and up. In metres"""
        j = s.j; C = V[q].mean(1); a = w[q].mean(1); A = arm(a) > .5; G = leg(a) > .5; cx = np.where(A, np.sign(C[:, 0]) * (j['S'][0] + j['wr'][0]) / 2, np.where(G, np.sign(C[:, 0]) * j['K'][0], 0)); P = V[q]; th = np.arctan2(P[..., 0] - cx[:, None], P[..., 2]); th0 = th[:, :1]; th = th0 + np.arctan2(np.sin(th - th0), np.cos(th - th0)); R = np.where(A, .06, np.where(G, .08, .16)) * s.k; return np.stack([th * R[:, None], P[..., 1]], 2)
    def hull(s, y, dy=.02, ease=0., n=56, over=()):
        """how far cloth lies from the middle at a height, drawn tight round everything there"""
        X = s.X[~s.arms & (np.abs(s.X[:, 1] - y) < dy)]; X = np.vstack([X] + [p.V[(np.abs(p.V[:, 1] - y) < dy) & (arm(p.w) < .5)] for p in s.parts if p.name in over]); Q = X[:, [0, 2]]; th = np.arange(n) / n * 2 * np.pi; D = np.stack([np.sin(th), np.cos(th)], 1); c = np.array([0, (Q[:, 1].max() + Q[:, 1].min()) / 2]); h = ((Q - c) @ D.T).max(0); r = np.min(h[None] / np.maximum(np.cos(th[:, None] - th[None]), 1e-3) + 1e3 * (np.cos(th[:, None] - th[None]) < .05), 1); return r + ease, c
    def hw(s, V, side=1.):
        """what a skirt hangs on: the hips above, then the bones that swing with the legs"""
        w = np.zeros((len(V), NB)); y = V[:, 1]; k = s.k; a = smooth(s.hip + .06 * k, s.hip - .12 * k, y); kn = smooth(s.j['K'][1] + .07 * k, s.j['K'][1] - .07 * k, y); f = np.clip(.5 + V[:, 2] / (.16 * k), 0, 1); w[:, 0] = 1 - a; w[:, 19] = a * f * (1 - kn); w[:, 20] = a * f * kn; w[:, 21] = a * (1 - f) * (1 - kn); w[:, 22] = a * (1 - f) * kn; an = np.arctan2(np.abs(V[:, 0]), V[:, 2]); q = smooth(.12, .75, an) * smooth(3., 2.3, an) * .95 * side; w[:, 19:23] *= (1 - q)[:, None]; L_ = V[:, 0] > 0; w[:, 13] = a * q * L_ * (1 - kn); w[:, 16] = a * q * ~L_ * (1 - kn); w[:, 14] = a * q * L_ * kn; w[:, 17] = a * q * ~L_ * kn; return w      # the sides go with the thigh of their own side
    def skirt(s, y0, y1, flare, role, n=132, rows=26, grow=.05, folds=9, seed=3, ease=.01, name='skirt', opt=0, a0=0., over=(), hug=(), frames=44, trim=0, amp=.03, keep=1., rim=.008, bend=.5, hem=None, weights=None, back=0., trole=None):
        """a skirt, or (a0 > 0) an apron or a coat, open in front by a0 each side, or (a0 < 0) only the front"""
        lo, hi = (a0, 2 * np.pi - a0) if a0 >= 0 else (a0, -a0); full = a0 == 0; m = n if full else n + 1; th = lo + np.arange(m) / n * (hi - lo); r0, c0 = s.hull(y0, .02, ease, 72, hug); hp = max(y1 + .05, s.hip - .03 * s.k); rh, ch = s.hull(hp, .03, ease + .008, 72, hug); tt = np.arange(73) / 72 * 2 * np.pi; g = lambda r: np.interp(np.mod(th, 2 * np.pi), tt, np.r_[r, r[0]]); r0 = g(r0); rh = g(rh); r = np.random.default_rng(seed); f = sum(np.cos(k * th + r.uniform(0, 6.28)) for k in r.integers(folds - 2, folds + 4, 3)) / 2; V = []
        for i in range(rows + 1):
            t = i / rows; y = y0 + (y1 - y0) * t; k = np.clip((y0 - y) / max(1e-6, y0 - hp), 0, 1); k = k * k * (3 - 2 * k); R = r0 * (1 - k) + rh * k; c = c0 * (1 - k) + ch * k; d = y0 - y; R = R + flare * d + amp * t * f + back * d * np.maximum(0, -np.cos(th)); V.append(np.stack([np.sin(th) * R + c[0], np.full(m, y) + (hem(th) * t if hem else 0), np.cos(th) * R + c[1]], 1))
        V = np.concatenate(V); q = np.array([[i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m] for i in range(rows) for j in range(n)]); L = (hi - lo) * (r0.mean() + flare * (y0 - y1) * .6); u = np.array([[[j / n * L, (y0 - y1) * (1 - i / rows)], [j / n * L, (y0 - y1) * (1 - (i + 1) / rows)], [(j + 1) / n * L, (y0 - y1) * (1 - (i + 1) / rows)], [(j + 1) / n * L, (y0 - y1) * (1 - i / rows)]] for i in range(rows) for j in range(n)]); p = np.zeros(len(V)); p[:m] = 1
        if grow is not None: V, _ = SIM(V, q, p, [s.noarms, *over], grow=grow, frames=frames, sub=0, bend=bend); Lp, _ = lap(len(V), q); k = np.arange(len(V)); inn = (k >= m) & (k < len(V) - m) & (True if full else ((k % m) > 0) & ((k % m) < m - 1)); V = np.where(inn[:, None], .6 * V + .4 * (Lp @ V), V)
        ro = np.full(len(q), role); 
        if trim: ro[-trim * n:] = ROLE['trim'] if trole is None else trole
        pc = s.add(V, q, ro, u, s.hw(V) if weights is None else weights(V), name, opt, keep); s.rim(pc, rim); return pc
    def slim(s, hem, by=.24, names=('hose', 'skin')):
        """the thighs under a skirt are made thinner, so that they never come through"""
        j = s.j
        for p in s.parts:
            if p.name not in names: continue
            V = p.V; q = by * smooth(hem, hem + .12 * s.k, V[:, 1]) * smooth(s.hip + .05 * s.k, s.hip - .05 * s.k, V[:, 1]) * (arm(p.w) < .5); t = np.clip((V[:, 1] - j['K'][1]) / (j['H'][1] - j['K'][1]), 0, 1); ax = np.stack([np.sign(V[:, 0]) * (j['K'][0] + (j['H'][0] - j['K'][0]) * t), V[:, 1], np.full(len(V), j['H'][2])], 1); p.V = V + (ax - V) * q[:, None]
    def seam(s, p, field, level=0., r=.0019, role=None, name='seam', keep=lambda V: True, lift=.0006):
        """a line of thread along the cloth, where a number given for each corner passes a level"""
        f = field(p.V, p.w) - level; seg = []; key = {}; pts = []; ws = []
        def at(a, b):
            k = (min(a, b), max(a, b))
            if k not in key: t = f[a] / (f[a] - f[b]); key[k] = len(pts); pts.append(p.V[a] * (1 - t) + p.V[b] * t); ws.append(p.w[a] * (1 - t) + p.w[b] * t)
            return key[k]
        for q in p.Q:
            c = [at(q[i], q[(i + 1) % 4]) for i in range(4) if q[i] != q[(i + 1) % 4] and (f[q[i]] > 0) != (f[q[(i + 1) % 4]] > 0)]
            if len(c) == 2 and c[0] != c[1]: seg.append(c)
        if not seg: return
        nb = {}; [(nb.setdefault(a, []).append(b), nb.setdefault(b, []).append(a)) for a, b in seg]; seen = set(); P = np.array(pts); W_ = np.array(ws); N = normals(p.V, p.Q); T = cKDTree(p.V)
        for st in sorted(nb, key=lambda k: len(nb[k])):
            if st in seen: continue
            ch = [st]; seen.add(st)
            while True:
                x = [k for k in nb[ch[-1]] if k not in seen]
                if not x: break
                ch.append(x[0]); seen.add(x[0])
            if len(ch) < 8: continue
            if st in nb[ch[-1]] and len(ch) > 8: ch.append(st)
            c = P[ch]; w = W_[ch]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; m = max(4, int(l[-1] / .016)); t = np.linspace(0, l[-1], m); c = np.stack([np.interp(t, l, c[:, i]) for i in range(3)], 1); w = np.stack([np.interp(t, l, w[:, i]) for i in range(NB)], 1)
            if not keep(c): continue
            s.tube(c + N[T.query(c)[1]] * lift, r, p.role[0] if role is None else role, w, name, p.opt, 4, cap=False)
    def sewn(s, p, side=True, arms=True):
        if arms: s.seam(p, lambda V, w: arm(w), .5)
        if side: s.seam(p, lambda V, w: np.where((arm(w) < .5) & (np.abs(V[:, 0]) > .05), V[:, 2] - s.j['spine'][2], np.sign(V[:, 2] - s.j['spine'][2]) * 1.), 0.)
    def solid(s, p, pad=0): return (p.V + (normals(p.V, p.Q) * pad if pad else 0), p.Q)
    def cape(s, y0, r0, length, role, a0=.35, n=120, rows=34, name='cape', opt=6, over=(), frames=50, point=0., trim=0, seed=5, spread=1.05, grow=.03, front=0., keep=1., clasp=True, bend=.8, stiff=15):
        """a cloak or a shawl: thrown out like a cone round the neck, and left to fall over the shoulders"""
        th = a0 + np.arange(n + 1) / n * (2 * np.pi - 2 * a0); V = []; c = np.array([0, s.j['neck'][2] - .01]); m = n + 1; sh = s.j['S'][0] + .06 * s.k; r_ = np.random.default_rng(seed); f = sum(np.cos(k * th + r_.uniform(0, 6.28)) for k in (7, 9, 12)) / 3
        for i in range(rows + 1):
            t = i / rows; d = t * (length + point * np.maximum(0, -np.cos(th)) ** 3 + front * np.maximum(0, np.cos(th)) ** 2); over_ = np.minimum(d, sh * 1.1); down = d - over_; V.append(np.stack([np.sin(th) * (r0 + over_ * spread * .92 + down * .16 + .02 * f * t), y0 - over_ * .34 - down * .97, np.cos(th) * (r0 * .95 + over_ * spread * .74 + down * .16 + .02 * f * t) + c[1]], 1))
        V = np.concatenate(V); q = np.array([[i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1] for i in range(rows) for j in range(n)]); R = r0 + .3 * length; u = np.array([[[(j + a) / n * R * 5.2, (1 - (i + b) / rows) * length] for a, b in ((0, 0), (0, 1), (1, 1), (1, 0))] for i in range(rows) for j in range(n)]); p = np.zeros(len(V)); p[:m] = 1; V, _ = SIM(V, q, p, [s.all, *over], grow=grow, frames=frames, sub=0, bend=bend, dist=.006, stiff=stiff); Lp, _ = lap(len(V), q); k = np.arange(len(V)); inn = (k >= m) & (k < len(V) - m) & ((k % m) > 0) & ((k % m) < m - 1); V = np.where(inn[:, None], .55 * V + .45 * (Lp @ V), V); ro = np.full(len(q), role)
        if trim: ro[-trim * n:] = ROLE['trim']
        w = np.zeros((len(V), NB)); T = cKDTree(s.X[~(PW[:, 4] > .5)]); wb = PW[~(PW[:, 4] > .5)]; dd, ii = T.query(V, 6); wt = 1 / (dd + .02); near = (wb[ii] * wt[..., None]).sum(1) / wt.sum(1)[:, None]; hang = s.hw(V, 0); hang[:, 2] = 0; below = smooth(s.belt + .10 * s.k, s.belt - .10 * s.k, V[:, 1]); up = near.copy(); ar = arm(up); kk = .72 if name in ('shawl', 'hoodcape') else .45; up[:, 6:9] *= kk; up[:, 10:13] *= kk; up[:, 26:28] = 0; up[:, 2] += ar * (1 - kk); w = up * (1 - below)[:, None] + hang * below[:, None]
        for _ in range(8): w = Lp @ w
        pc = s.add(V, q, ro, u, w, name, opt, keep); s.rim(pc, .006); 
        if clasp: s.lump([0, y0 - .02, s.j['neck'][2] + r0 * .95 + .012], [.016, .016, .008], ROLE['brass'], 2, 'clasp', opt, 8, 5)
        return pc
    def double(s, p, t):
        """cloth one sees from both sides"""
        N = normals(p.V, p.Q); n = len(p.V); uq, ct = edges(p.Q); B = uq[ct == 1]; ori = set(); [ori.update(((a, b), (b, c), (c, d), (d, a))) for a, b, c, d in p.Q]; own_r = {(f[k], f[(k + 1) % 4]): r_ for f, r_ in zip(p.Q.tolist(), p.role) for k in range(4)}; q2 = p.Q[:, ::-1] + n; e = [[b, a, n + a, n + b] if (a, b) in ori else [a, b, n + b, n + a] for a, b in B]; p.V = np.vstack([p.V, p.V - N * t]); p.uv = np.concatenate([p.uv, p.uv[:, ::-1], np.zeros((len(e), 4, 2)) + np.array([[0, 0], [.01, 0], [.01, .01], [0, .01]])]); p.role = np.r_[p.role, p.role, np.array([[*x] for x in [[own_r.get((a, b), own_r.get((b, a), p.role[0]))] for a, b in B]]).ravel()]; p.Q = np.vstack([p.Q, q2, e]); p.w = np.vstack([p.w, p.w])
    def band(s, y, h, role, ease=.004, t=.007, tilt=0., name='belt', n=44, sag=0., hug=('tunic', 'gown', 'vest', 'skirt'), opt=0, w=None, lap_=1.):
        th = np.arange(n) / n * 2 * np.pi; pr = [(-h / 2, -.004), (-h / 2, t * .7), (-h / 2 * .8, t), (h / 2 * .8, t), (h / 2, t * .7), (h / 2, -.004)]; r, c = s.hull(y, h, ease, n, hug); V = np.concatenate([np.stack([np.sin(th) * (r + b) + c[0], y + a + tilt * np.cos(th) - sag * np.maximum(0, np.cos(th)) ** 2, np.cos(th) * (r + b) + c[1]], 1) for a, b in pr]); m = len(pr); q = np.array([[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m - 1) for j in range(n)]); uv = np.array([[[j * .022, pr[i][0]], [(j + 1) * .022, pr[i][0]], [(j + 1) * .022, pr[i + 1][0]], [j * .022, pr[i + 1][0]]] for i in range(m - 1) for j in range(n)]); W_ = np.zeros((len(V), NB)); W_[:, 0 if w is None else w] = 1; s.front = np.array([0, y + tilt - sag, r[0] + c[1] + t])
        for p in s.parts:
            if (p.name in hug or p.name == 'shirt') and p.name != 'skirt' and opt == 0:
                d = p.V[:, [0, 2]] - c; a = np.mod(np.arctan2(d[:, 0], d[:, 1]), 2 * np.pi); R0 = np.hypot(*d.T); rb = np.interp(a, np.r_[th, 2 * np.pi], np.r_[r, r[0]]) + t; z = p.V[:, 1] - y - h / 2; f = np.interp(z, [-h, -.004, .004, .018, .045, .085], [-t - .004, -t - .002, .001 * lap_, .008 * lap_ - (1 - lap_) * t, -(1 - lap_) * t * 2, -.05]) - (.004 if p.name == 'shirt' else 0); R1 = np.where((z > -h) & (z < .085) & (arm(p.w) < .5), np.maximum(R0, rb + f), R0); p.V[:, [0, 2]] = c + d * (R1 / R0)[:, None]
        return s.add(V, q, role, uv, W_, name, opt)
    def lump(s, c, r, role, part, name='', opt=0, n=12, m=8, fn=None, keep=1.):
        V = np.array([[np.sin(np.pi * i / m) * np.sin(2 * np.pi * k / n), np.cos(np.pi * i / m), np.sin(np.pi * i / m) * np.cos(2 * np.pi * k / n)] for i in range(m + 1) for k in range(n)]); U = V.copy(); V = V * r + c; V = fn(U, V) if fn else V; q = np.array([[i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n] for i in range(m) for k in range(n)]); R = float(np.mean(r)); uv = np.array([[[(k + a) / n * 6.28 * R, -(i + b) / m * 3.14 * R] for a, b in ((0, 0), (0, 1), (1, 1), (1, 0))] for i in range(m) for k in range(n)]); return s.add(V, q, role, uv, s.one(part, len(V)), name, opt, keep)
    def one(s, part, n): w = np.zeros((n, NB)); w[:, part] = 1; return w
    def lathe(s, pr, c, role, part, name='', opt=0, n=28, fn=None, sq=(1, 1), keep=1., su=1.):
        """turned round an upright line: hats, helmets. pr: (radius, height), from below to above, seen from outside"""
        V = np.concatenate([np.stack([np.sin(np.arange(n) / n * 2 * np.pi) * r * sq[0], np.full(n, y), np.cos(np.arange(n) / n * 2 * np.pi) * r * sq[1]], 1) for r, y in pr]); V = fn(V) if fn else V; V = V + c; m = len(pr); q = np.array([[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(m - 1) for k in range(n)]); l = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(pr), axis=0).T))]; uv = np.array([[[(k + a) / n * 6.28 * .11 * su, l[i + b]] for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))] for i in range(m - 1) for k in range(n)]); return s.add(V, q, role, uv, s.one(part, len(V)), name, opt, keep)
    def tube(s, pts, r, role, w, name='', opt=0, n=6, keep=1., cap=True, flat=1.):
        """a cord, a strap, a stick. w: a part, or weights for each point"""
        P = np.asarray(pts, float); m = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; a = np.array([0, 1, 0.]) if abs(T[0, 1]) < .8 else np.array([0, 0, 1.]); V = []; r = np.broadcast_to(r, m)
        for i in range(m): u = np.cross(T[i], a); u /= np.linalg.norm(u) + 1e-9; v = np.cross(T[i], u); a = np.cross(u, T[i]); a = a if a @ -v > 0 else -a; a = -v; V.append(P[i] + np.stack([np.cos(k / n * 6.2832) * u * r[i] + np.sin(k / n * 6.2832) * v * r[i] * flat for k in range(n)]))
        if cap: V = [np.repeat(P[:1], n, 0)] + V + [np.repeat(P[-1:], n, 0)]
        W_ = s.one(w, m) if np.isscalar(w) else np.asarray(w); W_ = np.vstack([W_[:1], W_, W_[-1:]]) if cap else W_; M = len(V); V = np.concatenate(V); q = np.array([[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(M - 1) for k in range(n)]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; l = np.r_[l[:1], l, l[-1:]] if cap else l; uv = np.array([[[(k + a) / n * 6.28 * r.mean(), l[i + b]] for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))] for i in range(M - 1) for k in range(n)]); return s.add(V, q, role, uv, np.repeat(W_, n, 0), name, opt, keep)
    # ---- the body where it is seen, the eyes, hair and shoes
    def skin(s, hide):
        m = ~hide(s.X, PW); f = m[QF].any(1); q, u, (X, w) = cut(QF, f, s.X, PW); w = s.lids(X, w); p = s.add(X, q, ROLE['skin'], UV[QU[f]], w, 'skin'); return p
    def eyec(s):
        c = s.XA[BM['joints']['eye.L____head']].mean(0); V, *_ = proxy('eyes_low-poly', s.XA); L_ = V[V[:, 0] > 0]; return c, np.linalg.norm(L_ - c, axis=1).max() * .97
    def lids(s, X, w):
        """which corners come down when somebody blinks: the upper lids"""
        c, r = s.eyec(); w = w.copy(); a = X.copy(); a[:, 0] = np.abs(a[:, 0]); d = np.linalg.norm((a - c) * [1 / 1.25, 1, 1], axis=1); up = a[:, 1] - c[1]; k = smooth(r * 1.75, r * 1.12, d) * smooth(-.1 * r, .35 * r, up) * (a[:, 2] > c[2]); s.eye = (c, r); w = w * (1 - k)[:, None]; w[:, 24] = k; return w
    def eyes(s):
        c, r = s.eyec()
        for sg in (1, -1):
            n, m = 16, 7; V = []; uv = []; C = c * [sg, 1, 1]
            for i in range(m + 1): a = i / m * 1.45; R = r * (1 + .03 * smooth(.62, .0, a)); V += [[np.sin(a) * np.sin(k / n * 6.2832) * R, np.sin(a) * np.cos(k / n * 6.2832) * R, np.cos(a) * R] for k in range(n)]
            q = np.array([[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(m) for k in range(n)]); V = np.array(V); P2 = V[:, :2] / r + [0, .095]; s.add(V + C, q, ROLE['eye'], P2[q], s.one(4, len(V)), 'eye')
    def hair(s, n, opt=0, lift=0., grow=1., cutoff=None, stray=60, keep=1., w=None, squeeze=0.):
        V, Q, uv, r, rw = proxy('hair_' + n, s.XA); from scipy.sparse.csgraph import connected_components as cc; g = sp.coo_matrix((np.ones(len(Q)), (Q[:, 0], Q[:, 1])), (len(V), len(V))) + sp.coo_matrix((np.ones(len(Q)), (Q[:, 1], Q[:, 2])), (len(V), len(V))) + sp.coo_matrix((np.ones(len(Q)), (Q[:, 2], Q[:, 3])), (len(V), len(V))); c = cc(g, False)[1]; cnt = np.bincount(c); ok = cnt[c] >= stray
        if cutoff is not None: ok &= cutoff(V)
        q, u, (V, ) = cut(Q, ok[Q].all(1), V); uv = uv[ok[Q].all(1)]; W_ = (PWA[r[u]] * np.abs(rw[u])[..., None]).sum(1); W_[:, 4] += W_[:, 23] + W_[:, 24]; W_[:, [23, 24]] = 0; low = smooth(s.j['neck'][1] + .02, s.j['neck'][1] - .1, V[:, 1])[:, None]; b = s.one(4, len(V)); b2 = s.one(2, len(V)); W_ = b * (1 - low) + b2 * low; N = normals(V, q); d = V - s.skull; V = V + N * lift; V = V - (V - s.skull) * (squeeze * smooth(s.top - .22, s.top - .1, V[:, 1]))[:, None]; p = s.add(V, q, ROLE['hair'], uv * [.5, .5], W_ if w is None else w(V), 'hair', opt, keep); s.scalp(p); s.wisps(p, s.nw); return p
    nw = 44
    def scalp(s, h):
        B = BVHTree.FromPolygons([Vector(v) for v in h.V], [tuple(dict.fromkeys(int(i) for i in q)) for q in h.Q]); uq, ct = edges(h.Q); T = cKDTree(h.V[np.unique(uq[ct == 1])]) if (ct == 1).any() else None
        for p in s.parts:
            if p.name != 'skin': continue
            N = normals(p.V, p.Q); up = p.V[:, 1] > s.j['neck'][1] + .05; hid = np.array([u and B.ray_cast(Vector(v - n * .012), Vector(n), .075)[0] is not None for u, v, n in zip(up, p.V, N)]); 
            if T is not None: hid &= T.query(p.V)[0] > .016
            k = ~hid[p.Q].all(1); p.Q = p.Q[k]; p.uv = p.uv[k]; p.role = p.role[k]; l, n_, i_, d_ = None, None, None, None
            for i in np.nonzero(up & (p.V[:, 1] > s.eye[0][1] - .03))[0]:
                l, n_, i_, d_ = B.find_nearest(Vector(p.V[i]), .012)
                if l is not None and abs((Vector(p.V[i]) - l).normalized() @ n_ if d_ > 1e-6 else 1) > .8 and (Vector(p.V[i]) - l) @ n_ > -.002 and n_ @ Vector(N[i]) > .3: p.V[i] = np.array(l - n_ * .002)
    def wisps(s, h, n, seed=3):
        """single strands along the brow, the temples and the nape"""
        if not n: return
        uq, ct = edges(h.Q); B = uq[ct == 1]; r = np.random.default_rng(seed); L, _ = lap(len(h.V), h.Q); In = L @ (L @ h.V); ei = np.unique(B); P = h.V[ei]; N = normals(h.V, h.Q)[ei]; c, er = s.eye; F_ = (P[:, 2] > s.skull[2] - .015) & (P[:, 1] > c[1] - .035) | (P[:, 1] < c[1]) & (P[:, 1] > s.j['neck'][1] + .02) & (np.abs(P[:, 0]) < .075) & (P[:, 2] < s.skull[2]); D = cKDTree(s.X).query(P)[0]; F_ &= D < .016; ei = ei[F_]
        if len(ei) < 8: return
        S = s.bvh(1)
        for i in r.choice(ei, min(n, len(ei)), replace=False):
            p0 = h.V[i]; d = p0 - In[i]; d /= np.linalg.norm(d) + 1e-9; sd = np.sign(p0[0]) or 1; fr = p0[1] > c[1] + .02; d = d * (.55 if fr else 1) + [sd * .75 * fr, -.25, 0] + r.normal(size=3) * .22; ln = r.uniform(.008, .022) if fr else r.uniform(.010, .026); pts = []; p = p0 - d * .010
            for k in range(5):
                l, n_, _, _ = S.find_nearest(Vector(p)); n_ = np.array(n_); l = np.array(l); h_ = (p - l) @ n_; p = p + n_ * (max(h_, .0012 + .003 * np.sin(k / 4 * 3.1)) - h_); pts.append(p); d = d - n_ * (d @ n_); d = d / (np.linalg.norm(d) + 1e-9) + [0, -.18, 0]; p = p + d * (ln / 4 + .003)
            s.tube(pts, np.array([.0026, .0023, .0017, .0010, .0002]) * r.uniform(.8, 1.3), ROLE['hair'], 4, 'wisp', h.opt, 4, cap=False, flat=.45)
    def mouthful(s):
        """teeth and a tongue"""
        m = s.mouth(); f = max(.8, s.k); n = 10; a = np.linspace(-.9, .9, n + 1)
        for up, b in ((1, 4), (-1, 23)):
            V = np.concatenate([np.stack([np.sin(a) * .0195 * f, np.full(n + 1, m[1] + y * f), m[2] - .033 * f + np.cos(a) * .019 * f - z * f], 1) for y, z in (((.0120, .001), (.0085, 0), (.0040, .0006), (.0044, .003)) if up > 0 else ((-.0045, .0045), (-.0042, .0022), (-.0085, .0018), (-.0125, .003)))]); q = np.array([[i * (n + 1) + k, (i + 1) * (n + 1) + k, (i + 1) * (n + 1) + k + 1, i * (n + 1) + k + 1] for i in range(3) for k in range(n)]); s.add(V, q, ROLE['eye'], np.tile(np.array([[.62, -.25]]), (len(q), 4, 1)), s.one(b, len(V)), 'teeth')
        i = np.argmin(np.linalg.norm(s.X - m - [0, -.004, 0], axis=1)); fi = np.nonzero((QF == i).any(1))[0][0]; u = UV[QU[fi]].mean(0); p = s.lump([0, m[1] - .0075 * f, m[2] - .026 * f], [.0155 * f, .0055 * f, .021 * f], ROLE['skin'], 23, 'tongue', 0, 8, 5); p.uv = np.broadcast_to(u, p.uv.shape).copy()
    def shoes(s, role, n='shoes_shoes02', top=None, cuff=0., name='shoe', wide=1.03):
        """a turned shoe, with a sole; and if top is given, the shaft of a boot above it, that falls in folds"""
        V, Q, uv, r, rw = proxy(n, s.XA); from scipy.sparse.csgraph import connected_components as cc; a = np.concatenate([Q[:, [i, (i + 1) % 4]] for i in range(4)]); c = cc(sp.coo_matrix((np.ones(len(a)), (a[:, 0], a[:, 1])), (len(V), len(V))), False)[1]; e = [k for k in np.unique(c) if V[c == k][:, 2].max() - V[c == k][:, 2].min() > .12 * s.k]; ok = np.isin(c, e); q, u, (V,) = cut(Q, ok[Q].all(1), V); uv = uv[ok[Q].all(1)] * .3; W_ = (PWA[r[u]] * np.abs(rw[u])[..., None]).sum(1); C = V.mean(0) * 0
        for sg in (1, -1): m = np.sign(V[:, 0]) == sg; ce = V[m].mean(0); V[m] = ce + (V[m] - ce) * [wide, 1.02, wide]
        V[:, 1] += .012 * s.k; s.add(V, q, role, uv, W_, name); s.sole(V, W_)
        if top is not None:
            A = s.j['A'][1]; k = s.k; s.patch(lambda X, w: (X[:, 1] < top) & (X[:, 1] > A - .035 * k) & (leg(w) > .3) & (X[:, 2] < .075 * k), lambda X: .010 + .012 * smooth(A + .1 * k, top, X[:, 1]), role, 14, 'shaft', grow=.10, frames=30, rim=.008, bend=2., pin=lambda V, w, e: np.where(e, 1., 0))
            if cuff:
                a = s.parts[-1]; f = a.V[a.Q][..., 1].mean(1) > top - cuff; q, u, (V, w) = cut(a.Q, f, a.V, a.w); N = normals(V, q); L, _ = lap(len(V), q); N = L @ (L @ N); V = V + N / (np.linalg.norm(N, axis=1)[:, None] + 1e-9) * .010 - [0, .006, 0]; pc = s.add(V, q, ROLE['belt'], a.uv[f], w, 'cuff'); s.double(pc, .004)
    def sole(s, V, W_):
        for sg in (1, -1):
            m = np.sign(V[:, 0]) == sg; P = V[m]; z0, z1 = P[:, 2].min(), P[:, 2].max(); n = 36; ring = []; zz = np.linspace(z0, z1, n // 2 + 1); low = P[P[:, 1] < P[:, 1].min() + .035 * s.k]
            L_ = []; R_ = []
            for z in zz: b = low[np.abs(low[:, 2] - z) < (z1 - z0) / n * 1.6]; b = b if len(b) else low[np.argsort(np.abs(low[:, 2] - z))[:4]]; L_.append([b[:, 0].min() - .001, z]); R_.append([b[:, 0].max() + .001, z])
            ring = np.array(L_ + R_[::-1]); ring[:, 1] += np.where(ring[:, 1] > z1 - .01, .003, np.where(ring[:, 1] < z0 + .01, -.003, 0)); N = len(ring); rs = ring.copy()
            for _ in range(4): rs = .5 * rs + .25 * (np.roll(rs, 1, 0) + np.roll(rs, -1, 0))
            ring = rs; y = P[:, 1].min(); h = max(y + .010, .014); V2 = np.vstack([np.c_[ring[:, 0], np.full(N, yy), ring[:, 1]] for yy in (0, h * .9, h)]); ci = ring.mean(0); V2[2 * N:, [0, 2]] = ci + (V2[2 * N:, [0, 2]] - ci) * .93; V2 = np.vstack([V2, [[ci[0], h, ci[1]]]]); q = [[i * N + k, i * N + (k + 1) % N, (i + 1) * N + (k + 1) % N, (i + 1) * N + k] for i in range(2) for k in range(N)] + [[2 * N + k, 2 * N + (k + 1) % N, 3 * N, 3 * N] for k in range(N)]; q = np.array(q); a = V2[q]; nn = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); o = a.mean(1) - [ci[0], h * .4, ci[1]]
            if (nn * o).sum() < 0: q = q[:, ::-1]
            w = np.zeros((len(V2), NB)); w[:, 15 if sg > 0 else 18] = 1; s.add(V2, q, ROLE['belt'], np.stack([V2[q][..., 0], V2[q][..., 2]], 2), w, 'sole')
    def bvh(s, cap=None):
        k = 'b' + str(cap); q = QF[((PW[:, 3] + PW[:, 4] + PW[:, 23] + PW[:, 24])[QF] > .5).all(1)] if cap else QF
        if not hasattr(s, k): setattr(s, k, BVHTree.FromPolygons([Vector(v) for v in s.X], [tuple(int(i) for i in f) for f in q]))
        return getattr(s, k)
    def beard(s, len_=.09, full=1., opt=4, seed=2, stache=True, side=1.):
        """thick hair on the jaw, that falls to a point"""
        m = s.mouth(); f = max(.8, s.k); sk = s.skull; c = np.array([0, m[1] + .012 * f, sk[2] + .012 * f]); B = s.bvh(1); nA, nT = 56, 22; aa = np.linspace(-1.62, 1.62, nA + 1); V = []; uv = []; r = np.random.default_rng(seed); ph = r.uniform(0, 6.28, 4)
        for i in range(nT + 1):
            t = i / nT
            for a in aa:
                b = abs(a); up = np.interp(b, [0, .28, .42, .60, .85, 1.25, 1.62], [-.30, -.27, -.05, .04, .02, .16, .40]) + .03 * np.sin(a * 23 + ph[0]); lo = np.interp(b, [0, .7, 1.2, 1.62], [-1.32, -1.15, -.85, -.45]); e = up + (lo - up) * t; d = np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)]); o = c + d * .24; l, n, _, _ = B.ray_cast(Vector(o), Vector(-d)); p = np.array(l) if l is not None else c + d * .08; bul = np.sin(np.pi * np.clip(t * .97, 0, 1)) ** .8; g = np.sin(a * 44 + 2.2 * np.sin(a * 8 + t * 5 + ph[1])) * .5 + np.sin(a * 21 + ph[2]) * .5; mid = np.exp(-(a / .55) ** 2); dr = smooth(.15, .75, t) * (1 - .55 * smooth(.8, 1, t)); p = p + d * (bul * (.007 + .008 * full * side) + .0022 * g * bul) + np.array([-p[0] * dr * .4 * mid, -dr * (len_ * mid * (1 + .10 * g) + .010 * full), dr * mid * .018]); V.append(p); uv.append([a * .11, -t * .12 - dr * len_ * mid]); V[-1] = V[-1] - d * .003 * smooth(.10, 0, t)
        V = np.array(V); n_ = nA + 1; q = np.array([[i * n_ + k, (i + 1) * n_ + k, (i + 1) * n_ + k + 1, i * n_ + k + 1] for i in range(nT) for k in range(nA)]); w = np.zeros((len(V), NB)); y = smooth(m[1] + .02, m[1] - .02, V[:, 1]) * smooth(sk[2] - .01, sk[2] + .03, V[:, 2]); w[:, 23] = y; w[:, 4] = 1 - y; p = s.add(V, q, ROLE['hair'], np.array(uv)[q], w, 'beard', opt)
        if stache:
            for sg in (1, -1):
                for h_, (y0, y1, x1) in enumerate(((.0145, -.004, .036), (.0115, -.010, .034), (.0085, -.013, .028))):
                    t = np.linspace(0, 1, 7); P = np.stack([sg * (x1 * t) * f, m[1] + (y0 + (y1 - y0) * t ** 1.5) * f, np.zeros(7)], 1)
                    for i in range(7): l, *_ = B.ray_cast(Vector((P[i, 0], P[i, 1], .5)), Vector((0, 0, -1))); P[i, 2] = l[2] + .0012 - .0004 * h_
                    s.tube(P, (.0050 * np.sin(np.pi * (.30 + .66 * t)) + .0006) * f, ROLE['hair'], 4, 'stache', opt, 6, flat=.55)
    def cowl(s, o, y0, y1=None, ease=.012, role=8, name='kerchief', opt=1, grow=.05, back=0., n=64, m=30, frames=26, hug=(), peak=0., rim=.009, slope=0., bend=.4, keep=1., it=6):
        """cloth over the head. o(y): how far round it is open in front at each height, as angle from the middle. slope: how much lower it lies behind"""
        H = s.X[(PW[:, 3] + PW[:, 4] + PW[:, 23] > .4)]; H = np.vstack([H] + [p.V for p in s.parts if p.name in hug]); top = s.top + ease; y1 = top; ys = y0 + (y1 - y0) * np.sin(np.linspace(0, 1, m + 1) * np.pi / 2) ** .92; V = []; cz = s.skull[2]
        for i, y in enumerate(ys):
            dy_ = np.abs(H[:, 1] - min(y, s.top - .006)); b = H[dy_ < max(.012, np.partition(dy_, 40)[40])][:, [0, 2]]; a0 = o(y); th = a0 + np.arange(n + 1) / n * (2 * np.pi - 2 * a0); D = np.stack([np.sin(th), np.cos(th)], 1); c = np.array([0, cz]); al = np.arange(96) / 96 * 2 * np.pi; A = np.stack([np.sin(al), np.cos(al)], 1); h = ((b - c) @ A.T).max(0); cs = np.cos(th[:, None] - al[None]); r = np.min(h[None] / np.maximum(cs, 1e-3) + 1e3 * (cs < .05), 1); k = np.sqrt(max(0, 1 - max(0, (y - (s.top - .03)) / (top - s.top + .03)) ** 2)) if y > s.top - .03 else 1; r = (r + ease + back * np.maximum(0, -np.cos(th)) * np.interp(y, [y0, (y0 + y1) / 2, y1], [.3, 1, .4])) * k + peak * np.maximum(0, -np.cos(th)) ** 6 * np.exp(-((y - s.top + .055) / .035) ** 2); V.append(np.stack([D[:, 0] * r, y - slope * (1 - np.cos(th)) / 2 * np.interp(y, [y0, y1], [1, 0]), D[:, 1] * r + cz], 1)); V[-1][:, [0, 2]] -= (D * (np.minimum(ease - .003, max(0, ease - .003)) * np.exp(-np.minimum(th - a0, 2 * np.pi - a0 - th) / .16) * (a0 > .2) * smooth(s.top - .015, s.top - .04, y))[:, None])
        V = np.concatenate(V); q = np.array([[i * (n + 1) + k, i * (n + 1) + k + 1, (i + 1) * (n + 1) + k + 1, (i + 1) * (n + 1) + k] for i in range(m) for k in range(n)]); closed = np.array([o(y) < 1e-3 for y in ys]); K = np.arange(len(V)).reshape(m + 1, n + 1); mp = np.arange(len(V)); mp[K[closed][:, n]] = K[closed][:, 0]; mp[K[m]] = K[m, 0]; q = mp[q]; u, i = np.unique(q, return_inverse=True); q = i.reshape(-1, 4); V = V[u]; f = np.array([len(set(x)) > 2 for x in q]); q = q[f]; L, _ = lap(len(V), q); uq, ct = edges(q); ed = np.zeros(len(V), bool); ed[uq[ct == 1].ravel()] = True; nb = {}; [(nb.setdefault(a, []).append(b), nb.setdefault(b, []).append(a)) for a, b in uq[ct == 1]]; ei = np.array(sorted(nb)); e2 = np.array([(nb[k] + nb[k])[:2] for k in ei])
        pole = int(np.argmax(np.bincount(q.ravel())))
        for _ in range(it): V2 = L @ V; V2[ei] = .5 * V[ei] + .25 * (V[e2[:, 0]] + V[e2[:, 1]]); V = V2
        V = V + normals(V, q) * .004
        if grow: p = np.where(ed, 1., np.where(V[:, 1] > s.top - .01, .6, 0)); V, _ = SIM(V, q, p, [s.all] + [s.solid(p, .002) for p in s.parts if p.name in hug], grow=grow, frames=frames, sub=0, bend=bend); V = np.where(ed[:, None], V, .6 * V + .4 * (L @ V))
        for _ in range(3): V[pole] = (L @ V)[pole] + [0, .0014, 0]; nr = np.linalg.norm(V - V[pole], axis=1) < .022; V[nr] = .4 * V[nr] + .6 * (L @ V)[nr]
        T = cKDTree(s.X); d, ii = T.query(V, 5); w = PW[ii].mean(1); w[:, 4] += w[:, 23] + w[:, 24]; w[:, [23, 24]] = 0; hd = smooth(s.j['neck'][1] + .05, s.j['neck'][1] + .12, V[:, 1])[:, None]; w = w * (1 - hd) + s.one(4, len(V)) * hd
        for _ in range(6): w = L @ w
        th = np.arctan2(V[:, 0], V[:, 2] - cz); uv = np.stack([th * .1, V[:, 1]], 1)[q]; b = uv[..., 0].max(1) - uv[..., 0].min(1) > .3; uv[b, :, 0] = np.where(uv[b, :, 0] < 0, uv[b, :, 0] + .628, uv[b, :, 0]); p = s.add(V, q, role, uv, w, name, opt, keep); s.rim(p, .006); return p
    def mouth(s):
        X = s.X; m = (np.abs(X[:, 0]) < .004) & (PW[:, 4] + PW[:, 23] > .5) & (X[:, 2] > s.skull[2] + .04); P = X[m]; a = P[np.argsort(P[:, 1])]; jw = PW[m][np.argsort(P[:, 1])][:, 23]; lo = a[jw > .5]; hi = a[jw <= .5]; k = lo[lo[:, 1].argmax()]; return k
