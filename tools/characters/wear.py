# What somebody wears. Every piece is a flat drawing first: heights in metres, colour, where it is shiny, and its outline; then it is laid over the body on a chart (metres round, metres down) and gets its real shape.
# What is large in the heights becomes shape, what is fine goes into the normal map. All pieces of a figure end in one picture (Atlas), so that the game draws them at once
import bpy, numpy as np, human as H
from figure import *
def inside_blur(a, m, r):
    """softened, but only out of what is inside the outline"""
    if m.all(): return ND.gaussian_filter(a, (r, r) + (0,) * (a.ndim - 2), mode='nearest')
    k = ND.gaussian_filter(m.astype(float), r) + 1e-6; k = k if a.ndim == 2 else k[..., None]; mm = m if a.ndim == 2 else m[..., None]; return ND.gaussian_filter(a * mm, (r, r) + (0,) * (a.ndim - 2)) / k
def aniso(size, su, sv, seed=0, oct=2, tilt=0.):
    """clouds that are longer one way (pixels across, pixels down), tilt: how they lean"""
    r = r_(seed); o = np.zeros(size); a = 1.; t = 0; Y, X = np.meshgrid(np.arange(size[0]), np.arange(size[1]), indexing='ij'); Y = Y + tilt * X
    for i in range(oct): g = r.standard_normal((64, 64)); o += a * ND.map_coordinates(g, [Y / sv * 2 ** i + 9.1 * i, X / su * 2 ** i + 5.7 * i], order=3, mode='grid-wrap'); t += a * a; a *= .45
    return o / t ** .5
def ridge(n, sharp=1.3): return np.clip(1 - np.abs(n) / 1.1, 0, 1) ** sharp
def sdf(m, per): return (ND.distance_transform_edt(m) - ND.distance_transform_edt(~m)) / per   # metres inside (+) or outside (-) of an outline
def poly(P, size, box, per):
    """inside of a polygon given in metres (across, down)"""
    from PIL import ImageDraw; i = Image.new('L', (size[1] * 2, size[0] * 2)); ImageDraw.Draw(i).polygon([((x - box[0]) * per * 2, (y - box[2]) * per * 2) for x, y in P], fill=255); return np.asarray(i.resize((size[1], size[0]), Image.BILINEAR)) > 127
class Chart:
    """a surface as a table of places: rows down, columns round. u (metres across from the middle), v (metres down from the top)"""
    def __init__(s, G, u, v): s.G = G; s.u = u; s.v = v; s.N = s._n(G)
    closed = False
    def _n(s, G):
        a = np.gradient(G, axis=1); b = np.gradient(G, axis=0); n = np.cross(b, a)
        if np.allclose(G[:, 0], G[:, -1], atol=1e-6): n[:, 0] = n[:, -1] = np.cross(b[:, 0], (G[:, 1] - G[:, -2]) / 2); s.closed = True   # it goes all the way round
        return n / (np.linalg.norm(n, axis=2, keepdims=True) + 1e-12)
    def at(s, u, v):
        c = np.interp(u, s.u, np.arange(len(s.u))); r = np.interp(v, s.v, np.arange(len(s.v))); f = lambda A: np.stack([ND.map_coordinates(A[..., k], [r, c], order=1, mode='nearest') for k in range(3)], -1); n = f(s.N); return f(s.G), n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12)
    def out(s, d, soft=0):
        """the same surface further out; soft: rounder, in cells"""
        G = s.G + s.N * d
        if soft: c = s.closed; g = G[:, :-1] if c else G; G = np.stack([ND.gaussian_filter(g[..., k], soft, mode=('nearest', 'wrap' if c else 'nearest')) for k in range(3)], -1); G = np.concatenate([G, G[:, :1]], 1) if c else G
        return Chart(G, s.u, s.v)
def tube(bvh, axis, ref, n=96, reach=.5, u0=None, soft=(1.2, 1.2), least=.02, arc=None):
    """a chart round an axis (points from top to bottom), from rays outwards. ref: the direction of u = 0. When the axis runs down, u grows to the right of whoever looks at it, as in a drawing"""
    A = np.asarray(axis, float); t = np.gradient(A, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); m = len(A); th = np.linspace(-np.pi, np.pi, n + 1); R = np.full((m, n + 1), np.nan); D = np.zeros((m, n + 1, 3))
    for i in range(m):
        r = ref - t[i] * (ref @ t[i]); r /= np.linalg.norm(r); q = np.cross(r, t[i]); D[i] = np.cos(th)[:, None] * r + np.sin(th)[:, None] * q
        for j in range(n): h = bvh.ray_cast(Vector(A[i]), Vector(D[i, j]), reach); R[i, j] = np.nan if h[0] is None else max(h[3], least)
    R[:, n] = R[:, 0]; bad = np.isnan(R); R = spread(R, ~bad); W = np.concatenate([R[:, :-1]] * 3, 1); W = ND.gaussian_filter(W, soft, mode='nearest'); R = W[:, n:2 * n + 1]
    G = A[:, None] + D * R[..., None]; v = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]); row = G[m // 2] if arc is None else G[arc]; a = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(row, axis=0), axis=1))]); a = a - np.interp(0, th, a); L = a[-1] - a[0]; a = np.where(a < 0, a / -a[0], a / a[-1]) * L / 2; return Chart(G, a, v)   # as far to one side as to the other
def along(P, side, width, n=9, up=None):
    """a chart along a line (a strap): v runs along it, u across. side: which way is across, at each point"""
    P = np.asarray(P, float); u = np.linspace(-width / 2, width / 2, n); G = P[:, None] + u[None, :, None] * np.asarray(side)[:, None]; return Chart(G, u, np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]))
def line(P, n=60):
    """a smooth line through points"""
    P = np.asarray(P, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1) ** .5)]); t = np.linspace(0, d[-1], n); m = np.gradient(P, d, axis=0) if len(P) > 2 else np.repeat((P[1:] - P[:1]) / d[-1], 2, 0); i = np.clip(np.searchsorted(d, t, 'right') - 1, 0, len(P) - 2); h = (d[i + 1] - d[i])[:, None]; x = ((t - d[i])[:, None]) / h
    return (2 * x ** 3 - 3 * x ** 2 + 1) * P[i] + (x ** 3 - 2 * x ** 2 + x) * h * m[i] + (-2 * x ** 3 + 3 * x ** 2) * P[i + 1] + (x ** 3 - x ** 2) * h * m[i + 1]
class Sheet:
    """a drawing: box (u0, u1, v0, v1) in metres, per: pixels in a metre"""
    def __init__(s, box, per, seed=0):
        s.box = box; s.per = per; s.size = (max(int(round((box[3] - box[2]) * per)), 8), max(int(round((box[1] - box[0]) * per)), 8)); s.v, s.u = np.meshgrid(box[2] + (np.arange(s.size[0]) + .5) / per, box[0] + (np.arange(s.size[1]) + .5) / per, indexing='ij'); s.h = np.zeros(s.size); s.c = np.ones(s.size + (3,)) * .5; s.r = np.full(s.size, .8); s.m = np.zeros(s.size); s.g = np.zeros(s.size + (3,)); s.on = np.ones(s.size, bool); s.seed = seed
    def noise(s, scale, k=0, oct=4): return noise(s.size, max(scale * s.per, 1), s.seed * 131 + k, oct)
    def inside(s, P, rag=0., scale=.02, k=0):
        """a polygon; rag: how broken its edge is, in metres"""
        m = poly(P, s.size, s.box, s.per); return m if not rag else sdf(m, s.per) + rag * s.noise(scale, 60 + k) > 0
    def tint(s, col, m=None): m = np.ones(s.size) if m is None else np.asarray(m, float); s.c = s.c * (1 - m[..., None]) + np.asarray(col) * m[..., None]
    def dark(s, k, m): s.c = s.c * (1 - np.clip(k * m, 0, 1))[..., None]
    def light(s, k, m, col=(1, .95, .85)): a = np.clip(k * m, 0, 1)[..., None]; s.c = s.c * (1 - a) + (s.c * .35 + np.asarray(col) * .65) * a
    def age(s, dirt=.5, wear=.5, scale=.004, col=(.23, .175, .125)):
        """dirt lies where it is deep, edges are rubbed light: what makes a drawing look made"""
        px = scale * s.per; d = (ND.gaussian_filter(s.h, px) - s.h) / scale; deep = np.clip(d * 3.2, 0, 1); high = np.clip(-d * 3.2, 0, 1); n = s.noise(.03, 91); n2 = s.noise(.006, 92, 3); w = np.clip(high * wear * (1 + .7 * n2), 0, 1); s.c = s.c * (1 - .62 * w[..., None]) + np.clip(s.c * 1.35 + .10, 0, 1) * .62 * w[..., None]
        k = np.clip(deep * dirt * (1.1 + .4 * n) + dirt * .16 * smooth(.3, 1.6, n), 0, .92)[..., None]; s.c = s.c * (1 - k) + np.asarray(col) * (s.c * .6 + .4) * k; s.r = np.clip(s.r + .15 * k[..., 0], .1, 1)
def stone(s, ivory, terra, seed=0):
    """fired clay, old: speckled, stained, cracked fine. ivory, terra: where which (0 to 1); what is neither is the dark red"""
    n = s.noise(.05, 1); f = s.noise(.004, 2, 3); sp = s.noise(.0016, 3, 1); st = s.noise(.02, 4); base = np.array([.325, .160, .120]) * (1 - ivory - terra)[..., None] + np.array([.615, .535, .420]) * ivory[..., None] + np.array([.475, .270, .200]) * terra[..., None]
    c = base * (1 + .07 * n + .035 * f)[..., None]; c = c * (1 - .16 * smooth(.5, 1.5, st)[..., None] * np.array([.6, .9, 1.2])); c = c * (1 - .22 * smooth(1.9, 2.6, sp))[..., None]; s.c = np.clip(c, 0, 1); s.r = np.clip(.74 + .06 * f - .10 * smooth(.6, 1.4, n), .4, .95); s.h = s.h + .00010 * f + .00005 * sp
def cracks(s, cells, seed, width=.0011, deep=.0012, part=.55, warp=.010):
    """a net of cracks, only some of it: cells across a metre"""
    r = r_(seed); w = np.array([s.box[1] - s.box[0], s.box[3] - s.box[2]]); n = max(int(cells ** 2 * w[0] * w[1]), 4); P = r.uniform(-.1, 1.1, (n, 2)) * w + [s.box[0], s.box[2]]; X = np.stack([s.u + warp * s.noise(.03, seed + 5, 3), s.v + warp * s.noise(.03, seed + 6, 3)], -1); d, i = cKDTree(P).query(X.reshape(-1, 2), 2); e = ((d[:, 1] - d[:, 0]) / 2).reshape(s.size); keep = (r.random((n, n)) < part); keep = keep | keep.T; k = keep[i[:, 0], i[:, 1]].reshape(s.size); wd = width * (1 + .5 * s.noise(.02, seed + 7)); a = np.clip(1 - e / np.maximum(wd, 2e-4), 0, 1) * k; s.h = s.h - deep * smooth(0, .8, a); s.dark(.62, smooth(.1, .9, a)); return a
r_ = np.random.default_rng
def groove(s, d, width, deep): 
    """cuts a line in. d: how far each place is from it"""
    a = smooth(width / 2 + .0007, width / 2 - .0002, d); s.h = s.h - deep * a; return a
def spiral(s, at, size, turns=3, square=True, turn=0.):
    """how far each place is from a square spiral, as cut by the Firstborn"""
    c, k = np.cos(turn), np.sin(turn); x = s.u - at[0]; y = s.v - at[1]; X, Y = x * c + y * k, -x * k + y * c; st = size / (turns * 2 + 1); P = [(0., 0.)]; L = st; dx, dy = 1, 0
    for i in range(turns * 4 - 1): P.append((P[-1][0] + dx * L, P[-1][1] + dy * L)); dx, dy = -dy, dx; L += st if i % 2 else 0
    P = np.array(P); P -= (P.min(0) + P.max(0)) / 2; b = np.full(s.size, 9.)
    for p, q in zip(P[:-1], P[1:]): e = q - p; t = np.clip(((X - p[0]) * e[0] + (Y - p[1]) * e[1]) / (e @ e + 1e-12), 0, 1); b = np.minimum(b, np.hypot(X - p[0] - t * e[0], Y - p[1] - t * e[1]))
    return b
def leather(s, col=(.27, .165, .105), edge=.003, stitch=.0075):
    """grain, darker rubbed edges, a row of stitches"""
    d = sdf(s.on, s.per); n = s.noise(.03, 11); f = s.noise(.0022, 12, 2); cr = np.abs(s.noise(.010, 13, 3)); s.c = np.clip(np.asarray(col) * (1 + .09 * n + .05 * f - .14 * smooth(.10, .0, cr))[..., None], 0, 1); s.r = np.clip(.60 + .05 * f - .06 * n, .4, .85); s.h = s.h + .00007 * f - .00012 * smooth(.08, 0, cr) + .0012 * smooth(0, edge, d)
    if stitch: a = groove(s, np.abs(d - stitch), .0012, .0006); t = (np.sin((s.v + s.u * .9) * 2 * np.pi / .0065) > -.2) * smooth(.0009, .0004, np.abs(d - stitch)); s.h = s.h + .0007 * t; s.tint((.50, .40, .27), t * .75)
def weave(s, col, thread=.0011, tone=.05):
    """plain cloth: threads one can see from near, hardly any clouds"""
    a, b = np.sin(s.u * 2 * np.pi / thread / 2), np.sin(s.v * 2 * np.pi / thread / 2); w = a * b * .5 + .25 * (np.abs(a) + np.abs(b)); s.h = s.h + .00010 * w; s.c = np.clip(np.asarray(col) * (1 + tone * s.noise(.12, 51, 2) + .6 * tone * s.noise(.004, 52, 2) + .07 * (w - .3))[..., None], 0, 1); s.r = np.full(s.size, .92)
def quilt(s, col, wide=.028, puff=.0032, seam=(0., .2)):
    """padded cloth in long channels, sewn by hand: smooth between the seams, puckered at them"""
    weave(s, col, .0014, .04); x = s.u / wide + .035 * s.noise(.09, 21, 2); i = np.floor(x); a = np.abs(x - i - .5) * 2; pk = ridge(aniso(s.size, .040 * s.per, .0062 * s.per, 23, 2), 1.6); s.h = s.h + puff * np.sqrt(np.clip(1 - a ** 2.6, 0, 1)) + .0010 * pk * smooth(.25, .95, a); t = smooth(.93, .98, a) * (np.sin(s.v * 2 * np.pi / .006) > -.3); s.tint(np.asarray(col) * 1.9 + .03, t * .5); s.dark(.45, smooth(.80, 1, a)); s.dark(-.10, smooth(.6, 0, a))
def bind(s, d, width, col, stitch=True, high=.0016):
    """a strip sewn round an edge: leather or a band of cloth. d: how far each place is from that edge"""
    k = smooth(width, width - .0008, d) * (d > -.01); s.tint(np.asarray(col) * (1 + .05 * s.noise(.012, 53) + .04 * s.noise(.002, 54, 2))[..., None], k); s.h = s.h * (1 - k * .75) + (high * np.sqrt(np.clip(1 - (2 * d / width - 1) ** 4, 0, 1)) + .0012) * k; s.r = s.r * (1 - k) + .62 * k
    if stitch: t = np.abs(d - width + .0022); on = (t < .0006) & (np.sin((s.u + s.v) * 2 * np.pi / .006) > -.3); s.tint((.46, .39, .28), on * .8); s.h = s.h + .0004 * on
    return k
def meander(s, t, x, high, col, under):
    """the pattern of the Firstborn as a woven border. t: across the band (0 to 1), x: along it (metres), high: how wide the band is"""
    q = (x / (high * 1.2)) % 1. * 1.2; Q = [(.06, .16), (.98, .16), (.98, .84), (.30, .84), (.30, .48), (.66, .48)]; b = np.full(s.size, 9.)
    for a_, c_ in zip(Q[:-1], Q[1:]): b = np.minimum(b, np.maximum(np.maximum(min(a_[0], c_[0]) - q, q - max(a_[0], c_[0])), np.maximum(min(a_[1], c_[1]) - t, t - max(a_[1], c_[1]))))
    m = b < .055; k = (t > 0) & (t < 1); s.tint(col, k * .95); s.tint(under, m * .92); s.h = s.h + .0005 * k; return k
def soil(s, d, up=0.):
    """a little dirt where cloth ends"""
    s.tint((.20, .16, .125), .38 * smooth(.09, 0, d + .02 * s.noise(.03, 95, 3)) * smooth(-1.2, 1., s.noise(.02, 96, 3)) + up)
def bandage(s, col, wide=.034, slope=.35, seed=0):
    """strips of linen wound round, each over the last, a little crooked"""
    P = s.box[1] - s.box[0]; k = max(round(slope * P / wide), 1) * wide / P; x = (s.v + s.u * k + .004 * s.noise(.07, 31 + seed)) / wide; i = np.floor(x); f = x - i; r = r_(seed); tn = r.uniform(.82, 1.08, 200)[(i.astype(int)) % 200]; fr = s.noise(.004, 33 + seed, 2); s.h = s.h + .0022 * (1 - f) ** .8 * smooth(0, .06, f + .015 * fr) + .0005 * s.noise(.010, 34 + seed, 3) + .0004 * np.sin((f + .1 * s.noise(.03, 35)) * 19)
    wv = .5 + .5 * np.sin(s.u * 2 * np.pi / .0019) * np.sin(s.v * 2 * np.pi / .0019); s.c = np.clip(np.asarray(col)[None, None] * (tn * (1 + .10 * s.noise(.03, 36) + .10 * (wv - .5) - .30 * smooth(.10, 0, f) + .04 * fr))[..., None], 0, 1); s.r = np.full(s.size, .93)
class Atlas:
    """keeps the drawings until all pieces are there, then puts them into one picture"""
    def __init__(s, fig, side=4096): s.f = fig; s.side = side; s.L = []
    def put(s, name, sh, chart, step=.004, off=0., keep=.5, bone=None, only=None, back=0., soft=.0022, wt=None, lift=None, near=6, fold=0., shade=1.):
        """lays a drawing on a chart. step: how fine the net is, keep: how much of it stays, back: closed behind with that thickness, fold: how much its folds are worn light on their ridges and dirty in their depth"""
        if fold:
            G_ = chart.G[:, :-1] if chart.closed else chart.G; f_ = 0
            for sg in (1.2, 3.): b_ = np.stack([ND.gaussian_filter(G_[..., k], sg, mode=('nearest', 'wrap' if chart.closed else 'nearest')) for k in range(3)], -1); f_ = f_ + ((G_ - b_) * (chart.N[:, :-1] if chart.closed else chart.N)).sum(-1) / .0014 / sg
            f_ = np.concatenate([f_, f_[:, :1]], 1) if chart.closed else f_; f_ = ND.map_coordinates(np.clip(f_, -1.2, 1.2) if s.f.name == 'rhea' else np.tanh(ND.gaussian_filter(f_, 1.) * .30), [np.interp(sh.v, chart.v, np.arange(len(chart.v))), np.interp(sh.u, chart.u, np.arange(len(chart.u)))], order=1); sh.c = np.clip(sh.c * (1 + fold * (np.where(f_ > 0, .22 * f_, .42 * f_) if s.f.name == 'rhea' else np.where(f_ > 0, .07 * f_, .15 * f_)))[..., None], 0, 1)      # only a hint: light and `dusk` do the rest. Painted dark as well, deep pleats were black shapes with straight edges
        per = sh.per; whole = chart.closed and abs(sh.box[0] - chart.u[0]) < 1e-4 and abs(sh.box[1] - chart.u[-1]) < 1e-4
        if whole:   # where both ends meet they have to be alike
            e = np.minimum(np.arange(sh.size[1]), np.arange(sh.size[1])[::-1]) / per; k = .5 * smooth(.030, 0, e)[None]
            for n_ in 'hrmcg': a_ = getattr(sh, n_); q_ = k if a_.ndim == 2 else k[..., None]; setattr(sh, n_, a_ * (1 - q_) + a_[:, ::-1] * q_)
            j = e < .5 / per * 3; sh.on = sh.on | (sh.on[:, ::-1] & j[None])
        d = sdf(sh.on, sh.per); q = max(int(step * per), 1); e = smooth(.0045, .0015, d)
        if not sh.on.all(): sh.c = sh.c * (1 - e[..., None]) + inside_blur(sh.c, sh.on, .004 * per) * e[..., None]; sh.r = sh.r * (1 - e) + inside_blur(sh.r, sh.on, .004 * per) * e; sh.h = sh.h * (1 - e) + inside_blur(sh.h, sh.on, .003 * per) * e
        lo = inside_blur(sh.h, sh.on, soft * per); lo = spread(lo, sh.on) if not sh.on.all() else lo; sh.fine = (sh.h - lo) * (1 - .8 * e); rows = np.arange(0, sh.size[0] + q, q).clip(0, sh.size[0] - 1); cols = np.arange(0, sh.size[1] + q, q).clip(0, sh.size[1] - 1); rows = np.unique(rows); cols = np.unique(cols); Y, X = np.meshgrid(rows.astype(float), cols.astype(float), indexing='ij'); full = sh.on.all()
        if not full:
            gy, gx = np.gradient(ND.gaussian_filter(d, 1.5)); gl = np.hypot(gx, gy) + 1e-9; D = d[rows][:, cols]; near_ = np.abs(D) < step * 1.05; GX = (gx / gl)[rows][:, cols]; GY = (gy / gl)[rows][:, cols]; X = X - np.where(near_, GX * D * per, 0); Y = Y - np.where(near_, GY * D * per, 0); X = X.clip(0, sh.size[1] - 1); Y = Y.clip(0, sh.size[0] - 1); ok = D > -step * 1.05
            cen = d[((rows[:-1] + rows[1:]) // 2)][:, ((cols[:-1] + cols[1:]) // 2)] > 0; cell = cen & (ok[:-1, :-1] & ok[1:, :-1] & ok[:-1, 1:] & ok[1:, 1:])
        else: cell = np.ones((len(rows) - 1, len(cols) - 1), bool)
        h = ND.map_coordinates(lo, [Y, X], order=1); u = sh.box[0] + (X + .5) / per; v = sh.box[2] + (Y + .5) / per
        if full or whole: u[:, 0] = sh.box[0]; u[:, -1] = sh.box[1]
        P, N = chart.at(u, v); V = P + N * (h + off + (lift(u, v) if lift else 0))[..., None]; n = V.shape[1]; I = np.arange(V.shape[0] * n).reshape(-1, n); F = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1)[cell]; ids, inv = np.unique(F, return_inverse=True); F = inv.reshape(-1, 4); V = V.reshape(-1, 3)[ids]; Q = P.reshape(-1, 3)[ids]; NN = N.reshape(-1, 3)[ids]; U = np.stack([(X.ravel()[ids] + .5) / sh.size[1], 1 - (Y.ravel()[ids] + .5) / sh.size[0]], 1); s.L.append(dict(name=name, sh=sh, V=V, F=F, U=U, keep=keep, bone=bone, only=only, back=back, N=NN, w=wt(Q, u.ravel()[ids], v.ravel()[ids]) if wt else None, near=near, chart=chart, off=off, shade=shade)); return s.L[-1]
    def dusk(s, far=.055, rays=20):
        """how much of the sky each place sees, painted in: so it is dark under plates and belts wherever she stands"""
        V, F, o = [], [], 0
        for p in s.L: V.append(p['V']); F += (p['F'] + o).tolist(); o += len(p['V'])
        X = s.f.X[:H.N]; V.append(X); F += [[int(i) + o for i in dict.fromkeys(f)] for f in s.f.q.tolist()]; bv = BVHTree.FromPolygons(np.concatenate(V).tolist(), F); r = r_(7); a = r.uniform(0, 2 * np.pi, rays); z = np.sqrt((np.arange(rays) + .5) / rays); D = np.stack([np.cos(a) * np.sqrt(1 - z * z), np.sin(a) * np.sqrt(1 - z * z), z], 1); cast = bv.ray_cast
        for p in s.L:
            if not p['shade']: continue
            sh = p['sh']; st = .009; nv = max(int((sh.box[3] - sh.box[2]) / st), 3); nu = max(int((sh.box[1] - sh.box[0]) / st), 3); vv, uu = np.meshgrid(np.linspace(sh.box[2], sh.box[3], nv), np.linspace(sh.box[0], sh.box[1], nu), indexing='ij'); P, N = p['chart'].at(uu, vv); hh = ND.map_coordinates(ND.gaussian_filter(sh.h, 3), [(vv - sh.box[2]) * sh.per - .5, (uu - sh.box[0]) * sh.per - .5], order=1, mode='nearest'); P = P + N * (hh + p['off'] + .0025)[..., None]
            t = np.cross(N, [.3, .8, .52]); t /= np.linalg.norm(t, axis=-1, keepdims=True) + 1e-9; b = np.cross(N, t); A = np.zeros((nv, nu)); own = BVHTree.FromPolygons(p['V'].tolist(), p['F'].tolist()) if s.f.name != 'rhea' else None      # the piece itself is coarser than its drawing and spans the depth of a fold: what lies under it there would come out black, with edges like its triangles
            for i in range(nv):
                for j in range(nu):
                    o_ = Vector(P[i, j]); k = 0.
                    if own:
                        n_ = Vector(N[i, j]); at, no_, _, _ = own.ray_cast(o_ - n_ * .003, n_, .025)
                        if at is not None and no_.dot(n_) > .2: o_ = at + n_ * .0025
                    for d in (D[:, :1] * t[i, j] + D[:, 1:2] * b[i, j] + D[:, 2:] * N[i, j]).tolist(): h_ = cast(o_, d, far)[3]; k += 1 if h_ is None else h_ / far * .8
                    A[i, j] = k / rays
            if p['name'] == 'tails':      # where both halves of a coat just touch along the slit, some places are inside the other one: blots down its edge
                A = ND.grey_closing(A, (7, 1)); lo = int(.10 / st)
                for c in (*range(4), *range(nu - 4, nu)): A[lo:, c] = np.maximum(A[lo:, c], ND.gaussian_filter1d(ND.percentile_filter(A[lo:, c], 80, 31, mode='nearest'), 4, mode='nearest'))
            A = ND.gaussian_filter(A, .8); A = ND.map_coordinates(A, [(sh.v - sh.box[2]) / (sh.box[3] - sh.box[2]) * (nv - 1), (sh.u - sh.box[0]) / (sh.box[1] - sh.box[0]) * (nu - 1)], order=1); k = (1 - .72 * p['shade'] * (1 - smooth(.05, .82, A)))[..., None]
            # light goes to and fro in the folds of light cloth and takes its colour (Jimenez 2016, for the shade of games): without it an ivory coat looks smeared with soot. Rhea's was painted before
            if s.f.name != 'rhea': a = np.clip(sh.c, 0, 1) ** 2.2; k = np.maximum(k, (((2.0404 * a - .3324) * k - 4.7951 * a + .6417) * k + 2.7552 * a + .6903) * k) ** (1 / 2.2)
            sh.c = sh.c * k
    def close(s):
        """packs the drawings, makes the pictures and the pieces"""
        s.dusk()
        S = s.side; L = sorted(s.L, key=lambda p: -p['sh'].size[0]); pad = 6; k = 1.
        while True:   # shelves
            x = y = row = 0; pl = []; ok = True
            for p in L:
                h, w = [int(np.ceil(a * k)) + 2 * pad for a in p['sh'].size]
                if w > S: ok = False; break
                if x + w > S: x = 0; y += row; row = 0
                if y + h > S: ok = False; break
                pl.append((x, y, w, h)); x += w; row = max(row, h)
            if ok: break
            k *= .97
        C = np.zeros((S, S, 3)) + .3; Nm = np.zeros((S, S, 3)) + [.5, .5, 1.]; R = np.zeros((S, S)) + .8; M = np.zeros((S, S)); G = np.zeros((S, S, 3)); lit = False
        for p, (x, y, w, h) in zip(L, pl):
            sh = p['sh']; iw, ih = w - 2 * pad, h - 2 * pad; z = lambda a, o=1: ND.map_coordinates(a, np.meshgrid((np.arange(-pad, ih + pad) + .5) / ih * a.shape[0] - .5, (np.arange(-pad, iw + pad) + .5) / iw * a.shape[1] - .5, indexing='ij'), order=o, mode='nearest'); sl = (slice(y, y + h), slice(x, x + w)); mk = sh.on; 
            f = (lambda a: spread(a, mk)) if not mk.all() else (lambda a: a); nm = normals(f(sh.fine), sh.per); cc = f(sh.c)
            for c in range(3): C[sl + (c,)] = z(cc[..., c]); Nm[sl + (c,)] = z(nm[..., c]); G[sl + (c,)] = z(sh.g[..., c])
            R[sl] = z(f(sh.r)); M[sl] = z(f(sh.m)); lit |= sh.g.max() > 0; p['uv'] = np.stack([(x + pad + p['U'][:, 0] * iw) / S, 1 - (y + pad + (1 - p['U'][:, 1]) * ih) / S], 1)
        print(f'pictures at {k:.2f} of what was drawn, {len(L)} pieces, {100 * (y + row) / S:.0f} % full'); mat = painted(s.f.name + '_worn', C, normal=Nm, rough=R, metal=M, glow=G if lit else None); mat.use_backface_culling = False; O = []
        for p in L:
            V, F, uv = p['V'], p['F'], p['uv']; w = p['w']
            if p['back']: n = len(V); V = np.concatenate([V, V - p['N'] * p['back']]); e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]); ky = np.sort(e, 1); _, ix, c = np.unique(ky, axis=0, return_index=True, return_counts=True); b = e[ix[c == 1]]; F = np.concatenate([F, F[:, ::-1] + n, np.stack([b[:, 1], b[:, 0], b[:, 0] + n, b[:, 1] + n], 1)]); uv = np.concatenate([uv, uv]); w = np.concatenate([w, w]) if w is not None else None
            if w is None and not p['bone']: w = s.f.weigh(V, p['near'], p['only'])
            o = s.f.add(p['name'], V, F, uv, mat, w, p['bone'])
            if p['keep'] < 1: d = o.modifiers.new('few', 'DECIMATE'); d.ratio = p['keep']; d.use_collapse_triangulate = True; o.modifiers.move(len(o.modifiers) - 1, 0); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='few')
            O.append(o)
        return O
def plates(s, L, gap=.0030, th=.010, bevel=.0045, rag=.0014, wobble=.0022, base=.35, chip=.0055):
    """broken pieces side by side with gaps between. L: (outline, how much thicker). Gives which piece is where (0 for none)"""
    lab = np.zeros(s.size, int); dd = np.full(s.size, -9.); X = s.u + wobble * s.noise(.035, 70, 3); Y = s.v + wobble * s.noise(.035, 71, 3)
    for i, (P, up) in enumerate(L):
        jx = np.clip(((X - s.box[0]) * s.per).astype(int), 0, s.size[1] - 1); jy = np.clip(((Y - s.box[2]) * s.per).astype(int), 0, s.size[0] - 1); m = poly(P, s.size, s.box, s.per)[jy, jx]; d = sdf(m & (lab == 0), s.per) - gap / 2 + rag * (s.noise(.022, 72 + i, 2) - .3) - chip * smooth(1.3, 2.3, s.noise(.020, 84 + i, 2)); d = ND.gaussian_filter(d, .0009 * s.per); k = d > 0; lab[k & (lab == 0)] = i + 1; on = k & (lab == i + 1); b = np.clip(d / bevel, 0, 1); s.h = np.where(on, (th + up) * (.42 + .58 * (1 - (1 - b) ** 2.2)), s.h); dd = np.where(on, d, dd)
    s.d = dd; al = lab > 0; full = ND.binary_closing(np.pad(al, 40), iterations=max(int((gap + .004) * s.per * .8), 1))[40:-40, 40:-40] | al; s.on = full; s.h = np.where(al, s.h, th * base); return lab
def ring(chart, u0, u1, mid, width, n=120, k=7):
    """a band laid over a chart: mid(u) is where its middle runs"""
    u = np.linspace(u0, u1, n); v = np.linspace(-width / 2, width / 2, k); U, Vv = np.meshgrid(u, v); P, _ = chart.at(U, mid(U) + Vv); return Chart(P, u, v)
def dome(prof, W, D, y, side, n=41, spread_=1.25, tilt=0.):
    """a shell over a shoulder. prof: (outwards, height) from the neck to the arm; W half its width, D how far it reaches down in front and behind"""
    p = line([(a, b, 0) for a, b in prof], 41)[:, :2]; t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); nx, nz = -t[:, 1], t[:, 0]; ph = np.linspace(-spread_, spread_, n); W = np.interp(np.linspace(0, 1, 41), np.linspace(0, 1, len(W)), W) if np.ndim(W) else np.full(41, W); G = np.zeros((41, n, 3)); s_ = np.sin(ph); c_ = 1 - np.cos(ph)
    for i in range(41): G[i, :, 0] = side * (p[i, 0] - nx[i] * -1 * -c_ * D); G[i, :, 1] = y + W[i] * s_ * -side + tilt * (p[i, 0] - p[0, 0]); G[i, :, 2] = p[i, 1] - nz[i] * c_ * D
    ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); return Chart(G, ph * np.mean(W), ln)
def hang(chart, v0, down, flare=.18, ease=.012, under=0., n=40, axis=None, most=None):
    """what hangs from a line of a chart: straight down and outwards, never inside of what is under it"""
    top, _ = chart.at(chart.u, np.full(len(chart.u), v0)); c = np.array([0, top[:, 1].mean(), 0]) if axis is None else np.asarray(axis); d = (top - c) * [1, 1, 0]; R0 = np.linalg.norm(d, axis=1); d = d / R0[:, None]; vs = np.linspace(0, down, n); G = np.zeros((n, len(chart.u), 3)); R = R0 + ease; G[0] = c * [1, 1, 0] + d * R[:, None] + np.stack([0 * R, 0 * R, top[:, 2]], 1)
    for i in range(1, n):
        dz = vs[i] - vs[i - 1]; q, _ = chart.at(chart.u, np.full(len(chart.u), v0 + vs[i])); Rb = np.linalg.norm((q - c) * [1, 1, 0], axis=1) if v0 + vs[i] < chart.v[-1] else R * 0; R = np.maximum(R + flare * dz, Rb + ease + under * smooth(0, .09, vs[i])); R = ND.gaussian_filter1d(R, 1.5, mode='wrap'); R[0] = R[-1] = (R[0] + R[-1]) / 2; G[i] = c * [1, 1, 0] + d * R[:, None]; G[i, :, 2] = top[:, 2] - vs[i]
    G = np.stack([ND.gaussian_filter(G[..., k], (2, 0), mode='nearest') for k in range(3)], -1); return Chart(G, chart.u, vs)
def rivet(s, at, r=.006, up=.004, col=(.52, .38, .19)):
    d = np.hypot(s.u - at[0], s.v - at[1]); k = d < r; s.h = np.where(k, s.h + up * np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1)), s.h); s.h = s.h - .0012 * smooth(.0022, 0, np.abs(d - r - .0012)); s.tint(col, k); s.m = np.where(k, .9, s.m); s.r = np.where(k, .42 + .1 * s.noise(.003, 77), s.r)

def rod(P, r, k=8, closed=False, flat=1., up=None):
    """a bent rod: for buckles, rings, cords. Gives places and faces"""
    P = np.asarray(P, float); n = len(P); T = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; up = np.array([0, 0, 1.]) if up is None else np.asarray(up); X = np.cross(T, up); X /= np.linalg.norm(X, axis=1, keepdims=True) + 1e-9; Y = np.cross(X, T); a = np.linspace(0, 2 * np.pi, k, endpoint=False); r = np.broadcast_to(np.asarray(r, float), (n,)); V = P[:, None] + (np.cos(a)[None, :, None] * X[:, None] + np.sin(a)[None, :, None] * Y[:, None] * flat) * r[:, None, None]; I = np.arange(n * k).reshape(n, k); J = np.roll(I, -1, 1); nx = np.roll(I, -1, 0); nj = np.roll(J, -1, 0); F = np.stack([I, J, nj, nx], -1); F = F if closed else F[:-1]; return V.reshape(-1, 3), F.reshape(-1, 4)
def mirror(c): return Chart(c.G[:, ::-1] * [-1, 1, 1], -c.u[::-1], c.v)
