"""Hair, the same way for everybody, and as the large engines have it since 2020 (Unreal's grooms, Frostbite, Unity's Enemies, TressFX): every strand is a curve of its own, nothing is painted and nothing lies in strips.
Groom combs strands over a head, from the skin to where they are bound, gathers them in locks, and works out how dense the hair is everywhere: with that the game counts how many hairs lie between a spot and the sun.
write() makes public/models/<name>.hair, which js/view/strands.js draws; look() is the same hair for Blender's pictures, it is never exported."""
import json, struct, os, numpy as np, scipy.ndimage as ND
from scipy.spatial import cKDTree
from mathutils import Vector, Matrix
from figure import *
from wear import smooth, line
M = 20   # points along a strand

class Groom:
    """hair combed over one head. f: the figure, line(P): 1 where hair grows, tie: where it is bound, part: how far to her left it is parted, colour as one sees it"""
    N = 22
    def __init__(g, f, line_, tie, part=.014, sweep=1.75, colour=(.25, .17, .125), seed=4, points=M, slide=False):
        g.slide = slide   # round the ears: pushed up from afar (Rhea), or lying flat and sliding along them, as tied hair does (everybody after her)
        g.M = points   # along a strand: curls need more than straight hair
        g.f, g.line, g.tie, g.part, g.sweep, g.colour = f, line_, np.asarray(tie), part, sweep, np.array(colour) ** 2.2; g.r = np.random.default_rng(seed); X = f.X[:H.N]; g.m = f.eyes.mean(0); g.c = g.m + [0, .085, .02]; g.ear = f.ears(); g.hl = np.where(g.ear, 0, line_(X)); hd = f.bones('head')[:H.N]; g.hd = hd; g.EX = X[g.ear]; g.Et = cKDTree(g.EX); Z = X[g.hl > .3]; D = Z - g.c; g.L = np.linalg.norm(D, axis=1); g.egg = cKDTree(D / g.L[:, None])
        T = f.q[(g.hl[f.q].max(1) > .22) & (hd[f.q].min(1) > .3)]; A = f.X[T]; ar = np.linalg.norm(np.cross(A[:, 2] - A[:, 0], A[:, 3] - A[:, 1]), axis=1); g.T, g.ar = T, ar / ar.sum(); g.u = np.linspace(0, 1, g.N); g.uu = np.linspace(0, 1, g.M); g.P, g.A = [], []
    def far(g, V): return np.linalg.norm(V - g.tie, axis=-1)
    def near(g, x): a, n, _, _ = g.f.bvh.find_nearest(Vector(x)); return np.array(a), np.array(n)
    def on(g, x):
        """the skull without ears and hollows: only for finding the way"""
        d = x - g.c; d = d / np.linalg.norm(d, axis=-1, keepdims=True); q, i = g.egg.query(d, 10); w = 1 / (q + .02) ** 2; return g.c + d * ((g.L[i] * w).sum(-1) / w.sum(-1))[..., None], d
    def ways(g, R, push=1.6):
        """all of them at once: from the roots over the head to the tie, to both sides of the parting first, round the ears"""
        m, tie, n = g.m, g.tie, g.N; x, no = g.on(R); Q, nn = [x], [no]; st = ((g.far(x) * 1.18 + .01) / (n - 1))[:, None]; v = 0
        for j in range(n - 1):
            up = smooth(.0, .13, tie[1] - .03 - x[:, 1]) * (1 - .75 * smooth(.02, .075, np.abs(x[:, 0]))); a = tie + np.stack([0 * up, 0 * up, .30 * up], 1) - x; a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-9; a[:, 0] += g.sweep * np.tanh((x[:, 0] - g.part) / .026) * smooth(.105, .025, x[:, 1] - m[1]) * smooth(.085, .045, np.abs(x[:, 0])) * smooth(m[2] + .030, m[2] + .055, x[:, 2]); de, ie = g.Et.query(x); w = x - g.EX[ie]; w /= np.linalg.norm(w, axis=1, keepdims=True) + 1e-9; k = push * smooth(.026, .008, de) * (x[:, 2] > m[2] - .030)
            if g.slide: b = np.maximum(-(a * w).sum(1), 0) * smooth(.016, .005, de) * (x[:, 2] > m[2] - .045); a = a + w * b[:, None] * 1.1 + np.array([0, 0, 1.]) * (b * 1.2 * (w[:, 1] < .3))[:, None]
            else: a = a + (w + [0, 0, .8]) * k[:, None]
            a -= no * (a * no).sum(1, keepdims=True); a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-9; v = a if j == 0 else v * .6 + a * .4; close = g.far(x) < .022; y, n2 = g.on(x + v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-9) * st); x = np.where(close[:, None], x + (tie - x) * .3, y); no = np.where(close[:, None], no, n2); Q.append(x); nn.append(no)
        return ND.gaussian_filter1d(np.stack(Q, 1), 1.1, axis=1, mode='nearest'), ND.gaussian_filter1d(np.stack(nn, 1), 1.5, axis=1, mode='nearest')
    def shell(g, p, d):
        """pushed straight out from the middle of the head: the nearest skin would pull points together, and the strand gets kinks"""
        c = np.array([0, g.m[1] + .085, min(p[2], g.m[2] + .070)]); v = p - c; l = np.linalg.norm(v); v = v / l; h = g.f.bvh.ray_cast(Vector(c + v * .3), Vector(-v), .3)[0]; return p if h is None else c + v * max(l, np.linalg.norm(np.array(h) - c) + d)
    def cap(g):
        """the dark ground under it, as good as on the skin"""
        s = g.f; k = (g.hl[s.q].min(1) > .5) & (g.hd[s.q].min(1) > .4); ids, inv = np.unique(s.q[k], return_inverse=True); inv = inv.reshape(-1, 4); V = s.X[ids].copy(); out = (V - g.c) / np.linalg.norm(V - g.c, axis=1, keepdims=True); e = np.sort(np.concatenate([inv[:, [0, 1]], inv[:, [1, 2]], inv[:, [2, 3]], inv[:, [3, 0]]]), 1); ue, n = np.unique(e, axis=0, return_counts=True); rim = V[np.unique(ue[(n == 1) & (ue[:, 0] != ue[:, 1])])]; ds = cKDTree(rim).query(V)[0]; V += out * (-.0012 + .0032 * smooth(.004, .040, ds))[:, None]
        o = s.add('hair_cap', V, [[int(a) for a in dict.fromkeys(f)] for f in inv.tolist()], np.zeros((len(V), 2)) + .5, painted('hair_cap', np.ones((8, 8, 3)) * (g.colour * .30) ** (1 / 2.2), rough=np.full((8, 8), .95)), bone='head'); sd = o.modifiers.new('fine', 'SUBSURF'); sd.levels = 1; o.modifiers.move(len(o.modifiers) - 1, 0); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='fine')
    def seed(g, n, lo=.02, hi=.75, where=None):
        """n roots, as thick as hair grows there: at the edge a few, further in all of them"""
        R = np.zeros((0, 3)); r, X = g.r, g.f.X
        while len(R) < n:
            i = r.choice(len(g.T), n * 2, p=g.ar); f, h = r.random((2, n * 2, 1)); Q = X[g.T[i]]; p = Q[:, 0] * (1 - f) * (1 - h) + Q[:, 1] * f * (1 - h) + Q[:, 2] * f * h + Q[:, 3] * (1 - f) * h; l = g.line(p); ok = (l > r.uniform(lo, hi, len(p))) & (g.Et.query(p)[0] > .003)
            if where is not None: ok &= where(p, l)
            R = np.concatenate([R, p[ok]])
        return R[:n]
    def gather(g, Q, no, levels):
        """locks: big ones made of smaller ones. levels: (how many, how strongly, from where along the strand)"""
        n = len(Q); key = np.concatenate([Q[:, 0] * 1.5, Q[:, 6], Q[:, 12] * .6], 1); H = np.zeros(n); side = np.clip(g.r.normal(0, 1, (n, 1, 3)), -1.6, 1.6)
        for m, k, a in levels:
            c = g.r.choice(n, min(m, n), replace=False); i = c[cKDTree(key[c]).query(key + g.r.normal(0, .0012, key.shape), workers=4)[1]]; w = (k * g.r.uniform(.55, 1.15, n))[:, None] * smooth(a, a + .35, g.u[None] if Q.shape[1] == g.N else g.uu[None]); w = np.minimum(w, .93)[..., None]; bow = np.sin(np.pi * (g.u if Q.shape[1] == g.N else g.uu))[None, :, None] * .0030 * k * min(1, 150 / m) ** .5; sd = side[i] - no * (side[i] * no).sum(-1, keepdims=True); Q = Q * (1 - w) + (Q[i] + sd * bow) * w;   # along the head only: a lock that bows away from it is a loop against the sky
            h = np.clip(g.r.normal(0, 1, n), -1.7, 1.7)[i]; H += h * k
        return Q, H / max(1e-6, np.std(H))
    def wave(g, n, m, s): w = ND.gaussian_filter1d(g.r.normal(0, 1, (n, m + 12, 2)), s, axis=1)[:, 6:-6]; w = w / w.std(); return w - w[:, :1]
    def comb(g, n, height=.0115, levels=((150, .74, .08), (900, .55, .05), (5200, .45, .15)), frizz=.0003, relief=.0019, part=(1, 1), push=1.6, width=(.00010, .00015), lift=0., tone=0., curl=None, rise=.05, **where):
        """n strands from the skin to where the hair is bound"""
        r, u, m = g.r, g.u, g.m; R = g.seed(n, **where); Q, no = g.ways(R, push); Q, H = g.gather(Q, no, levels); t = np.gradient(Q, axis=1); t /= np.linalg.norm(t, axis=2, keepdims=True) + 1e-9; sd = np.cross(t, no); ds = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(Q, axis=1), axis=2), 1)], 1)
        d = r.random(n) ** .8; top = height * (1 - np.exp(-ds / rise)) * (.40 + .60 * smooth(-.02, .05, Q[..., 2] - m[2])) * (1 - .55 * smooth(.7, 1, u)); hi = .0006 + top * (.12 + .88 * d)[:, None] + relief * H[:, None] * smooth(.01, .06, ds) * (1 - smooth(.8, 1, u)); env = .0010 + top + relief * .35 * smooth(.01, .06, ds) * (1 - smooth(.8, 1, u)); hi = np.where(hi > env, env + .15 * (hi - env), hi); hi = np.maximum(hi, .0004) + lift * r.random(n)[:, None] * np.sin(np.pi * u) ** .8
        w = g.wave(n, g.N, 3.) * frizz * r.gamma(2., .5, n)[:, None, None]; Q = Q + no * (hi + np.abs(w[..., 0]) * .8)[..., None] + sd * (w[..., 1] * 1.4)[..., None]
        s_ = [g.near(x) for x in R]; p0 = np.array([x[0] for x in s_]); n0 = np.array([x[1] for x in s_]); Q[:, 0] = p0 - n0 * .0006; Q[:, 1] = (Q[:, 2] + p0 + n0 * .0008) / 2; de, ie = g.Et.query(Q, workers=4); Q = Q + ((Q - g.EX[ie]) / (de[..., None] + 1e-6) * .5 + np.array([0, 0, .5]) + no * .5) * (np.clip(.0035 - de, 0, 1))[..., None]; Q[:, 1:] = ND.gaussian_filter1d(Q, .9, axis=1, mode='nearest')[:, 1:]
        if curl: Q = g.curl(Q, **curl); Q[:, 2:] = ND.gaussian_filter1d(Q, 1., axis=1, mode='nearest')[:, 2:]
        ok = (g.Et.query(Q[:, 2:18].reshape(-1, 3), workers=4)[0].reshape(n, -1) > .0006).all(1); g.put_(Q[ok], r.uniform(*part, ok.sum()), r.uniform(*width, ok.sum()), tone + H[ok] * .05)
    def curl(g, Q, turn, size, locks=400, own=.35, start=.03, seed=11, of=None, up=1., end=False):
        """strands wound into curls: neighbours wind together, or it is a cloud and not a head of curls. turn: how long one winding is, size: how wide, both in metres; own: how much each strand goes its own way, up: how much of it stands off the head (less than 1: waves that lie flat, for what is combed; the outline stays calm), end: windings are counted from where the hair is bound, so all of a lock wave together wherever they began, of: which lock each belongs to, if that is known"""
        r = np.random.default_rng(seed); n, m = Q.shape[:2]; mid = Q[:, m // 2]; c = mid[r.choice(n, min(locks, n), replace=False)]; i = cKDTree(c).query(mid)[1] if of is None else of; k = len(c) if of is None else of.max() + 1; f = lambda a: a[i][:, None]; t = np.gradient(Q, axis=1); t = ND.gaussian_filter1d(t, 2., axis=1, mode='nearest'); t /= np.linalg.norm(t, axis=2, keepdims=True) + 1e-9
        out = Q - g.c; out = out - t * (out * t).sum(-1, keepdims=True); out /= np.linalg.norm(out, axis=2, keepdims=True) + 1e-9; sd = np.cross(t, out); ds = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(Q, axis=1), axis=2), 1)], 1); w = 2 * np.pi / (turn * f(r.uniform(.8, 1.3, k))) * f(r.choice([-1., 1.], k)); a = (ds - ds[:, -1:] * end) * w + f(r.uniform(0, 6.283, k)) + r.normal(0, own, n)[:, None]; s = size * f(r.uniform(.6, 1.25, k)) * smooth(0, start, ds) * (1 + r.normal(0, own * .5, n))[:, None]; return Q + sd * (np.cos(a) * s)[..., None] + out * ((np.sin(a) + .8) * s * up)[..., None]
    def put_(g, Q, part, width, tone, tail=0.):
        """keeps strands, brought to as many points as they have here; part: how much of the way they go"""
        n, m = Q.shape[:2]; J = np.clip(np.asarray(part)[:, None] * g.uu[None], 0, 1) * (m - 1); j = np.minimum(J.astype(int), m - 2); f = (J - j)[..., None]; I = np.arange(n)[:, None]; g.P.append(Q[I, j] * (1 - f) + Q[I, j + 1] * f); one = np.ones(n); g.A.append(np.stack([one * width, one * tone + g.r.normal(0, .13, n), g.r.random(n), one * tail], 1))
    def calm(g, over=.0008, soft=.0007):
        """what has been combed so far keeps its outline: no strand rises more than this over those within two centimetres (measured closer it presses dents). Seen against the sky those were little loops of wire"""
        P = np.concatenate(g.P); q, d = g.on(P.reshape(-1, 3)); e = ((P.reshape(-1, 3) - q) * d).sum(1); i = g.r.choice(len(e), min(len(e), 60000), replace=False); c = d[g.r.choice(len(d), 1500, replace=False)]; h = np.percentile(e[i][cKDTree(d[i]).query(c, 500, workers=4)[1]], 78, axis=1); o, j = cKDTree(c).query(d, 24, workers=4); o = np.exp(-(o / .13) ** 2) + 1e-9; top = (h[j] * o).sum(1) / o.sum(1) + over; x = np.maximum(e - top, 0); P = (P.reshape(-1, 3) - d * (x - soft * (1 - np.exp(-x / soft)))[:, None]).reshape(P.shape); n = np.cumsum([len(a) for a in g.P])[:-1]; g.P = np.split(P, n)
    def short(g, Q, width, tone, mix=.10):
        """beard and brows (from stubble): so many hairs of six points in one strand, strands.js draws each by itself. mix: how different their colours are: in a beard a good deal, some are red and some nearly white"""
        k = g.M // 6; assert g.M == k * 6; n = len(Q) // k; i = g.r.permutation(len(Q))[:n * k].reshape(n, k); g.P.append(Q[i].reshape(n, g.M, 3)); one = np.ones(n); g.A.append(np.stack([width[i].mean(1), one * tone + g.r.normal(0, mix, n) + (g.r.random(n) < mix * .35) * g.r.uniform(.4, .9, n), g.r.random(n), one * 40 / 255], 1))
    def stray(g, n, length=(.018, .050), off=.007, width=(.00005, .00008), where=None):
        """single fine hairs that stand off the outline, on every photograph of tied hair there are dozens: each goes along with one that is combed (where: which, by their points) and leaves it more and more. See-through like a beard, or they are wires"""
        r = g.r; P = np.concatenate(g.P); P = P[where(P)] if where else P; i = r.integers(0, len(P), n); Q = P[i]; s_ = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(Q, axis=1), axis=2), 1)], 1); l = np.minimum(r.uniform(*length, n), s_[:, -1] * .6); a = r.random(n) * (s_[:, -1] - l); u = np.linspace(0, 1, 6); O = np.stack([[np.interp(a[k] + l[k] * u, s_[k], Q[k, :, c]) for c in range(3)] for k in range(n)]).transpose(0, 2, 1)
        d = O - g.c; d /= np.linalg.norm(d, axis=2, keepdims=True); v = r.normal(0, .5, (n, 1, 3)) + d * r.gamma(2., .5, n)[:, None, None]; g.short(O + d * .0006 + v * off * (l / length[1])[:, None, None] * u[None, :, None] ** 1.7, r.uniform(*width, n), .10)
    def lock(g, pts, n, root=.006, spread=.0045, tip=.0012, width=(.00010, .00015), lift=(.0030, .0065), wave=.0016, tone=.05):
        """a lock that has come loose, along these points (seen from between the eyes): strands stand apart at the skin and in the middle, and run together at the tip"""
        r = g.r; pts = g.m + np.array(pts); base = line(pts, g.M); u = g.uu; s = root * (1 - u) ** 2 + spread * np.sin(np.pi * u) ** .7 + tip * u; k = max(3, n // 9); sub = r.normal(0, 1, (k, 3)); w = g.wave(n, g.M, 2.6) * wave; wk = g.wave(k, g.M, 3.5) * wave * 1.6; Q = []
        for i in range(n): a = i % k; e = sub[a] * .95 + r.normal(0, .28, 3); e[1] *= .5; q = base + e * s[:, None]; q[:, 0] += wk[a, :, 0] + w[i, :, 0] * .5; q[:, 2] += wk[a, :, 1] * .4; q[0] = g.near(q[0])[0]; d = r.uniform(*lift); q = np.array([g.shell(p, d * min(1, j / 5)) for j, p in enumerate(q)]); q[1:] = ND.gaussian_filter1d(q, 1.1, axis=0, mode='nearest')[1:]; a_, b_ = g.near(q[0]); q[0] = a_ - b_ * .0006; Q.append(q)
        g.put_(np.array(Q), r.uniform(.70, 1., n), r.uniform(*width, n), tone, .4)
    def write(g, name):
        """how dense the hair is, in little cubes; how much of the sky each spot sees; then everything into one file, y upwards as the game has it"""
        P = np.concatenate(g.P).astype('f8'); A = np.concatenate(g.A); o = g.r.permutation(len(P)); few = np.abs(A[:, 3] - 40 / 255) < .01; o = o[np.argsort(few[o], kind='stable')]; P, A = P[o], A[o];   # beard and brows last
        lo, hi = P.reshape(-1, 3).min(0) - .012, P.reshape(-1, 3).max(0) + .012; h = .004; D = np.ceil((hi - lo) / h).astype(int); hi = lo + D * h
        a, b = P[:, :-1].reshape(-1, 3), P[:, 1:].reshape(-1, 3); ln = np.linalg.norm(b - a, axis=1) * np.repeat(A[:, 0], g.M - 1) * ~((np.repeat(np.abs(A[:, 3] - 40 / 255) < .01, g.M - 1)) & (np.tile(np.arange(g.M - 1) % 6 == 5, len(P)))); G = np.zeros(D)
        for f in (.17, .5, .83): np.add.at(G, tuple((((a + (b - a) * f) - lo) / h).astype(int).T), ln / 3)
        G = ND.gaussian_filter(G / h ** 3, .7); C = np.stack(np.meshgrid(*[lo[i] + (np.arange(D[i]) + .5) * h for i in range(3)], indexing='ij'), -1); v = C - g.c; l = np.linalg.norm(v, axis=-1); q, i = g.egg.query((v / (l[..., None] + 1e-9)).reshape(-1, 3), 6, workers=4); skull = (g.L[i].mean(1).reshape(l.shape) - .002 > l) & (C[..., 2] > g.m[2] - .07)
        print('hairs across a centimetre, middling:', round(float(np.median(G[G > 60])) * .01, 1), 'most:', round(float(G.max()) * .01, 1)); S = np.where(skull, 4000., G); k = np.arange(26) + .5; th = np.arccos(1 - 2 * k / 26); ph = np.pi * (1 + 5 ** .5) * k; W = np.stack([np.cos(ph) * np.sin(th), np.sin(ph) * np.sin(th), np.cos(th)], 1); sky, tot = np.zeros(D), 0
        for w in W:
            t = np.zeros(D)
            for s in (.002, .006, .011, .017, .025, .036, .05): t += ND.map_coordinates(S, np.stack(np.broadcast_arrays(np.arange(D[0])[:, None, None] + w[0] * s / h, np.arange(D[1])[None, :, None] + w[1] * s / h, np.arange(D[2])[None, None, :] + w[2] * s / h)), order=1, mode='constant') * (.004 if s < .012 else .009)
            up = .55 + .45 * w[2]; sky += up * np.exp(-t * .45); tot += up
        sky = np.clip(sky / tot * 2.0, 0, 1); ao = ND.map_coordinates(sky, ((P.reshape(-1, 3) - lo) / h - .5).T, order=1, mode='nearest').reshape(P.shape[:2]); turn = lambda V: np.stack([V[..., 0], V[..., 2], -V[..., 1]], -1)
        tl = P[A[:, 3] > .9]; more = {}
        if len(tl):   # the guide the tail swings by: its middle, in 14 even steps, and how wide it is there
            ln = np.linalg.norm(np.diff(tl, axis=1), axis=2).sum(1); q = tl[ln > np.percentile(ln, 55)]; c = q.mean(0); cl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); s_ = np.linspace(0, cl[-1], 14); wd = np.abs(q[..., 0] - c[None, :, 0]).mean(0) * 1.6; c14 = np.stack([np.interp(s_, cl, c[:, i]) for i in range(3)], 1); more = dict(line=np.round(turn(c14), 5).tolist(), girth=np.round(np.maximum(np.interp(s_, cl, wd), .006), 5).tolist())
        L, H = turn(np.stack([lo, hi])); L, H = np.minimum(L, H), np.maximum(L, H); p = np.round((turn(P) - L) / (H - L) * 65535).astype('<u2'); d = np.clip(G / 3000 * 255, 0, 255).astype('u1'); d = d.transpose(0, 2, 1)[:, :, ::-1]   # x, height, towards us
        at = np.stack([np.clip(A[:, 0] / .0003, 0, 1), np.clip(.5 + A[:, 1] * .5, 0, 1), A[:, 2], A[:, 3]], 1); head = json.dumps(dict(n=len(P), m=g.M, lo=[round(float(x), 6) for x in L], hi=[round(float(x), 6) for x in H], grid=list(d.shape), most=3000, wide=.0003, centre=[round(float(x), 5) for x in turn(g.c)], colour=[round(float(x), 5) for x in g.colour], **(dict(face=int(few.sum())) if few.any() else {}), head='head', tail='spine01', **more)).encode(); head += b' ' * (-len(head) % 4)
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets_src', 'work', name + '.hair'); parts = [p.tobytes(), np.round(ao * 255).astype('u1').tobytes(), np.round(at * 255).astype('u1').tobytes(), d.transpose(2, 1, 0).tobytes()]; open(path, 'wb').write(b'RFHA' + struct.pack('<I', len(head)) + head + b''.join(parts)); print(name, len(P), 'strands', round(sum(map(len, parts)) / 1e6, 2), 'MB')
    def look(g):
        """for Blender's pictures only"""
        P = np.concatenate(g.P); A = np.concatenate(g.A); few = np.abs(A[:, 3] - 40 / 255) < .01; o_ = np.argsort(few, kind='stable'); P, A, few = P[o_], A[o_], few[o_]; d = bpy.data.hair_curves.new('strands_look'); d.add_curves([g.M] * int((~few).sum()) + [6] * int(few.sum() * (g.M // 6))); d.points.foreach_set('position', P.astype('f4').ravel()); r = d.attributes.get('radius') or d.attributes.new('radius', 'FLOAT', 'POINT'); r.data.foreach_set('value', (np.repeat(A[:, 0], g.M) * .5 * np.tile(np.interp(g.uu, [0, .7, 1], [1, 1, .35]), len(P))).astype('f4'))
        o = bpy.data.objects.new('strands_look', d); bpy.context.scene.collection.objects.link(o); m = bpy.data.materials.new('strands_look'); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); a = T.nodes.new('ShaderNodeBsdfHairPrincipled'); a.parametrization = 'COLOR'; a.inputs['Color'].default_value = (*(g.colour * .16), 1); a.inputs['Roughness'].default_value = .34; a.inputs['Radial Roughness'].default_value = .45; a.inputs['Random Roughness'].default_value = .2; e = T.nodes.new('ShaderNodeOutputMaterial'); T.links.new(a.outputs[0], e.inputs[0]); d.materials.append(m)
        rig = next(x for x in bpy.context.scene.objects if x.type == 'ARMATURE'); o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = 'head'; bpy.context.view_layer.update(); o.matrix_world = Matrix(); return o

def stubble(f, per, thick, way, length, width=(.00010, .00015), stand=.5, seed=7, bend=.16, tuft=(7, .5), swirl=.22):
    """short hairs on a face, beard or brow: (six points of every hair, widths) for Groom.short. f: the figure, per: hairs on a square centimetre where they are thickest (measured on people: cheek 30 to 80, chin 70 to 120, lip 80 to 110, each .12 to .15 mm wide, twice as wide as on the head), thick(P): how thick they grow (0 to 1), way(P): which way they lie,
    length(P): metres. They bow back to the skin, a few lean together with their tips (tuft: how many, how much), and the way they lie wanders a little from place to place (swirl): hairs all alike and evenly spread are a carpet. Where few grow they are also shorter and finer, so a beard has no edge"""
    X = f.X; r = np.random.default_rng(seed); hd = f.bones('head')[:H.N]; T = f.q[(thick(X[:H.N])[f.q].max(1) > .002) & (hd[f.q].min(1) > .3)]; A = X[T]; ar = np.linalg.norm(np.cross(A[:, 2] - A[:, 0], A[:, 3] - A[:, 1]), axis=1) / 2; n = int(ar.sum() * 1e4 * per); i = r.choice(len(T), n, p=ar / ar.sum()); a, h = r.random((2, n, 1)); q = A[i]
    p = q[:, 0] * (1 - a) * (1 - h) + q[:, 1] * a * (1 - h) + q[:, 2] * a * h + q[:, 3] * (1 - a) * h; t = thick(p) * smooth(.0030, .0060, cKDTree(X[:H.N][f.ears()]).query(p)[0]);   # none on the ears
    k = t > r.random(n); p, t = p[k], t[k]; n = len(p); u = np.array([0, .12, .34, .58, .80, 1.])[None, :, None]; s_ = [f.bvh.find_nearest(Vector(x)) for x in p]; p = np.array([tuple(a[0]) for a in s_]); no = np.array([tuple(a[1]) for a in s_])
    d = way(p); d = d + swirl * np.stack([noise3(p, .011, seed * 7 + j, 2) for j in range(3)], 1); d = d - no * (d * no).sum(1, keepdims=True); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; d = d + r.normal(0, bend, (n, 3)); own = r.normal(0, .16, (n, 1, 3)); l = (length(p) * r.uniform(.55, 1.15, n) * (.55 + .45 * smooth(0, .5, t)))[:, None, None]
    Q = p[:, None] - no[:, None] * .0004 + l * (no[:, None] * stand * (u - .55 * u * u) + d[:, None] * u * (.62 + .38 * u) + own * u * u)
    if tuft[1]: c = r.choice(n, max(1, n // tuft[0]), replace=False); e, j = cKDTree(p[c]).query(p); w = tuft[1] * r.uniform(.3, 1., n) * smooth(.0040, .0015, e) * smooth(.15, .70, t); w = w[:, None, None] * u ** 1.4; Q = Q * (1 - w) + Q[c[j]] * w
    return Q, r.uniform(*width, n) * (.70 + .30 * smooth(0, .5, t))
def stubbled(P, there, Q):
    """0 to 1 on the skin: the shade between those hairs. The hairs themselves are never painted"""
    q = np.concatenate([Q[:, :4], (Q[:, :3] + Q[:, 1:4]) / 2], 1).reshape(-1, 3); lo, hi = q.min(0) - .004, q.max(0) + .004; k = there & ((P > lo) & (P < hi)).all(-1); e, _ = cKDTree(q).query(P[k], 18, distance_upper_bound=.004, workers=4); s = np.zeros(there.shape); s[k] = np.minimum(1.25 * np.exp(-(np.minimum(e, .004) / .0019) ** 2).mean(1), 1); return s    # over eighteen points: a hair by itself has seven, so it gets no dark spot of its own
def rear(path, bones=('spine01', 'spine02', 'spine03'), step=.02):
    """when she is dressed: how far her back stands out, seen from behind, in little squares. The tail may not go in there. Goes to the end of the .hair file"""
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[4:8])[0]; head = json.loads(b[8:8 + n]); old = head.pop('back', None); data = b[8 + n:]; data = data[:-old['grid'][0] * old['grid'][1]] if old else data; S = bpy.context.scene; off = [o for o in S.objects if o.name.startswith(('hair_cap', 'strands_look', 'cord'))]; was = [o.hide_viewport for o in off]
    for o in off: o.hide_viewport = True
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); xs, zs = np.arange(-.36, .3601, step), np.arange(.55, 1.80, step); D = np.full((len(zs), len(xs)), np.nan)
    for j, z in enumerate(zs):
        for i, x in enumerate(xs):
            h, p, *_ = S.ray_cast(dg, Vector((float(x), .8, float(z))), Vector((0, -1, 0)))
            if h and p.y > -.12: D[j, i] = p.y
    ar = next(o for o in S.objects if o.type == 'ARMATURE').data.bones; V = []; arms = []   # the arms with all that is on them, as round bars
    for o in S.objects:
        if o.type == 'MESH' and o.visible_get() and not o.hide_render: e = o.evaluated_get(dg); m = e.to_mesh(); c = np.zeros(len(m.vertices) * 3); m.vertices.foreach_get('co', c); V.append(c.reshape(-1, 3) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation)); e.to_mesh_clear()
    V = np.concatenate(V)
    for L in 'LR':
        for b, e, wide in (('upperarm01.', 'lowerarm01.', .13), ('lowerarm01.', 'wrist.', .09)):
            p, q = np.array(ar[b + L].head_local), np.array(ar[e + L].head_local); u = q - p; t = (V - p) @ u / (u @ u); d = np.linalg.norm(V - p - t[:, None] * u, axis=1); k = (t > .25) & (t < .95) & (d < wide); arms.append(dict(bone=b + L, a=[round(float(v), 4) for v in (p[0], p[2], -p[1])], b=[round(float(v), 4) for v in (q[0], q[2], -q[1])], r=round(float(np.percentile(d[k], 88)) if k.any() else .05, 4)))
    for o, w in zip(off, was): o.hide_viewport = w
    F = np.where(np.isnan(D), -.12, D); F = np.maximum(F, ND.gaussian_filter(ND.maximum_filter(F, 3), .8)); v = np.where(ND.binary_dilation(~np.isnan(D)), np.clip((F + .14) / .40 * 255, 1, 255), 0).astype('u1'); rig = next(o for o in S.objects if o.type == 'ARMATURE').data.bones
    head['back'] = dict(grid=[len(xs), len(zs)], lo=[round(float(xs[0]), 4), round(float(zs[0]), 4)], step=step, zero=-.14, most=.40, bones=list(bones), heights=[round(rig[k].head_local.z, 4) for k in bones[:-1]], arms=arms); t = json.dumps(head).encode(); t += b' ' * (-len(t) % 4); open(path, 'wb').write(b'RFHA' + struct.pack('<I', len(t)) + t + data + v.tobytes()); print('the back:', len(xs), 'x', len(zs), 'squares,', int((v > 0).sum()), 'with something in them; arms', [a['r'] for a in arms])
