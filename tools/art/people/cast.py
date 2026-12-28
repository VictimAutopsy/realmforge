from folk import *
R = ROLE; O = OPT
def neckline(s, vee=.0, w=.05, low=0.): j = s.j; k = s.k; return lambda X: X[:, 1] < j['neck'][1] + .004 * k + .8 * np.maximum(0, np.abs(X[:, 0]) - .070 * k) * (X[:, 2] < j['neck'][2] + .06) - .10 * np.maximum(0, X[:, 2] - j['neck'][2]) - low - (vee * k) * np.clip(1 - np.abs(X[:, 0]) / (w * k), 0, 1) * (X[:, 2] > j['neck'][2])
def shirt(s, role=None, ease=.008, sleeve=.02, name='shirt', grow=.09):
    j = s.j; k = s.k; hi = j['neck'][1] + .02 * k; role = R['white'] if role is None else role
    return s.patch(lambda X, w: (X[:, 1] < hi + .8 * np.maximum(0, np.abs(X[:, 0]) - .070 * k) - .35 * (X[:, 2] - j['neck'][2])) & np.where(arm(w) < .5, X[:, 1] > s.belt - .02, X[:, 1] > j['wr'][1] + sleeve * k), ease, role, 10, name, grow=grow, bend=.3, rim=.006, tent=.8, pin=lambda V, w, e: np.where(e, 1., 0))
def collar(s, h=.026, role=None, open_=.30, tie=True, opt=12):
    """a linen band round the neck, a little open, with a tie"""
    j = s.j; k = s.k; n = 44; th = open_ + np.arange(n + 1) / n * (6.2832 - 2 * open_); T = s.bvh(); c = np.array([0, j['neck'][2] + .012 * k]); V = []; role = R['white'] if role is None else role; y0 = j['neck'][1] + .004 * k
    for q, (dr, dy) in enumerate(((.0085, -.014), (.0055, .004), (.0045, h * .6), (.0055, h), (.0085, h + .0015), (.0095, h * .72), (.0105, h * .45))):
        for a in th: y = y0 + (dy + .024 * -np.cos(a) - .012 * np.exp(-(min(a - open_, 6.2832 - open_ - a) / .35) ** 2)) * k; d = np.array([np.sin(a), 0, np.cos(a)]); l, *_ = T.ray_cast(Vector((d[0] * .3, y, c[1] + d[2] * .3)), Vector(-d)); r = np.hypot(l[0], l[2] - c[1]) if l is not None else .06; V.append([d[0] * (r + dr * k), y, c[1] + d[2] * (r + dr * k)])
    V = np.array(V); m = n + 1; q = np.array([[i * m + a, i * m + a + 1, (i + 1) * m + a + 1, (i + 1) * m + a] for i in range(6) for a in range(n)]); L, _ = lap(len(V), q); V = .5 * V + .5 * (L @ V); w = s.one(3, len(V)); w[:, 2] = .45; w[:, 3] = .55; uv = np.array([[[(a + x) * .010, (i + y) * .007] for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))] for i in range(6) for a in range(n)]); s.add(V, q, role, uv, w, 'collar', opt)
    if tie:
        for sg in (1, -1): p = V[(3 * m + (0 if sg > 0 else n))]; t = np.linspace(0, 1, 7); s.tube(np.stack([p[0] * (1 - t) + sg * (.004 + .012 * t) * k, p[1] - .012 * np.sin(t * 3.1) * k - .075 * t * k, p[2] + .006 + (.012 * np.sin(t * 1.6) + .018 * t) * k], 1), .0022, role, np.stack([(1 - t)[:, None] * w[0] + t[:, None] * s.one(2, 1)[0]])[0], 'lace', opt, 5)
def tunic(s, hem, role=0, ease=.018, grow=.10, vee=.10, flare=.30, short=None, trim=1, name='tunic', fold=9, seed=4, over=(), split=False):
    j = s.j; k = s.k; nl = neckline(s, vee); lo = s.belt - .012 * k; stop = j['wr'][1] + .03 * k if short is None else short
    t = s.patch(lambda X, w: nl(X) & np.where(arm(w) < .5, X[:, 1] > lo, X[:, 1] > stop), ease, role, 14, name, grow=grow, rim=.009, tent=.85, pin=lambda V, w, e: np.where(e, np.where(arm(w) > .5, .85, 1.), 0), over=[s.solid(o) for o in over])
    s.under(t, 'shirt')
    if trim: C = t.V[t.Q].mean(1); a = arm(t.w)[t.Q].mean(1); t.role[(a > .5) & (C[:, 1] < stop + .035 * k) & (t.role == role)] = R['trim']
    s.skirt(s.belt, hem, flare, role, trim=trim, seed=seed, hug=(name,), folds=fold, grow=.05, over=[s.solid(p, .004) for p in s.parts if p.name == 'hose']); s.slim(hem + .03 * k); strip(s, 'hose', hem + .14 * k); s.sewn(t); s.seam(t, lambda V, w: nl_(s, V, vee), -.016, keep=lambda c: True); return t
def nl_(s, V, vee, w=.05, low=0.): j = s.j; k = s.k; return V[:, 1] - (j['neck'][1] + .004 * k - .10 * np.maximum(0, V[:, 2] - j['neck'][2]) - low - (vee * k) * np.clip(1 - np.abs(V[:, 0]) / (w * k), 0, 1) * (V[:, 2] > j['neck'][2]))
def hose(s, role=1, lo=None, ease=.006, grow=0, name='hose', hi=None):
    j = s.j; lo = j['A'][1] - .02 if lo is None else lo; s.patch(lambda X, w: (X[:, 1] < (hi or s.hip + .06 * s.k)) & ~s.arms & (X[:, 1] > lo), ease, role, 8, name, grow=grow, rim=.006, sub_=1 if grow else 0, pin=(lambda V, w, e: np.where(e | (V[:, 1] > s.hip), 1., 0)) if grow else None)
def belt(s, h=.042, tail=.22, hug=('tunic', 'gown', 'vest', 'skirt'), y=None, role=None, lap_=1.):
    k = s.k; s.band((s.belt if y is None else y) - .004, h * k, R['belt'] if role is None else role, .004, .006, hug=hug, name='belt', lap_=lap_); f = s.front; b = h * k * .62
    P = np.array([[-1, 1], [1, 1], [1, -1], [-1, -1], [-1, 1], [1, 1]]) * [b * 1.05, b]; s.tube(np.c_[P[:, 0] + .004, P[:, 1] + f[1], np.full(6, f[2] + .004)], .0038 * k, R['brass'], 0, 'buckle', n=5); s.tube([[.004 - b, f[1], f[2] + .006], [.004 + b, f[1], f[2] + .008]], .0028, R['brass'], 0, 'buckle', n=5)
    if tail: n = 7; t = np.linspace(0, 1, n); x = .02 * k + .035 * k * np.minimum(1, t * 3) + .004 * np.sin(t * 5); y = f[1] - tail * k * t ** 1.2; zz = []; S = [p for p in s.parts if p.name in ('skirt', 'apron')]; V = np.vstack([p.V for p in S]) if S else s.X; T = cKDTree(V[V[:, 2] > 0][:, :2]); VV = V[V[:, 2] > 0]; zz = np.array([max(VV[T.query([a, b_], 6)[1]][:, 2].max() + .006, 0) for a, b_ in zip(x, y)]); W_ = s.hw(np.c_[x, y, zz]); s.tube(np.c_[x, y, zz], .013 * k, R['belt'] if role is None else role, W_, 'tail', n=6, flat=.22)
def onbody(s, x, y, side=1, names=('skirt', 'tunic', 'vest', 'gown', 'apron')):
    """the point on whatever is worn there, seen from the side"""
    V = np.vstack([p.V[(np.abs(p.V[:, 1] - y) < .03) & (arm(p.w) < .3)] for p in s.parts if p.name in names]); a = np.arctan2(V[:, 0], V[:, 2]); d = np.abs(np.arctan2(np.sin(a - x), np.cos(a - x))) < .15; V = V[d]; r = np.hypot(V[:, 0], V[:, 2]).max(); return np.array([np.sin(x) * r, y, np.cos(x) * r])
def pouch(s, a=1.0, opt=0, r=.045):
    k = s.k; p = onbody(s, a, s.belt - .05 * k); c = p + np.array([np.sin(a), 0, np.cos(a)]) * .022 * k - [0, .035 * k, 0]; hh = s.hw(c[None])[0]; ca, sa = np.cos(a), np.sin(a)
    def fn(U, V): L = U * [r * k, r * 1.2 * k, r * .6 * k]; L[:, 0] *= 1 + .22 * smooth(.3, -.7, U[:, 1]); L[:, 1] -= .010 * k * np.abs(np.sin(U[:, 0] * 9)) * (U[:, 1] > .5); return c + np.stack([L[:, 0] * ca + L[:, 2] * sa, L[:, 1], -L[:, 0] * sa + L[:, 2] * ca], 1)
    s.lump([0, 0, 0], [r * k] * 3, R['belt'], 0, 'pouch', opt, 14, 9, fn); s.parts[-1].w[:] = hh; q = c + np.array([sa, 0, ca]) * r * .62 * k; s.lump(q + [0, .012 * k, 0], [.007 * k] * 3, R['brass'], 0, 'pouch', opt, 6, 4); s.parts[-1].w[:] = hh
    s.tube([c + [0, r * 1.05 * k, 0], c + [0, r * 1.5 * k, 0]], .008 * k, R['belt'], 0, 'pouch', opt, 5)
def felt(s, opt=1, role=None, kind='brim', tilt=-.10, size=1.):
    """hats, turned up a little here and there"""
    k = max(.92, s.k) * size; X = s.X[PW[:, 4] > .8]; y0 = s.top - .092 * k; rx = np.abs(X[X[:, 1] > y0][:, 0]).max() + .013; Z = X[X[:, 1] > y0][:, 2]; rz = (Z.max() - Z.min()) / 2 + .013; c = np.array([0, y0, (Z.max() + Z.min()) / 2]); role = R['hat'] if role is None else role
    def bend(V):
        a = np.arctan2(V[:, 0], V[:, 2]); r = np.hypot(V[:, 0], V[:, 2]); o = np.maximum(0, r - 1.06) * (.55 if kind == 'straw' else 1); V = V * [rx, k, rz]; V[:, 1] += o * k * (.075 * np.cos(a * 2 + .4) + .05 * np.sin(a * 3 + 1) - .02 + (.10 * np.maximum(0, -np.cos(a)) if kind == 'brim' else 0)); top = smooth(.05 * k, .12 * k, V[:, 1]) * (r < 1.05); V[:, 0] += .012 * top * k; V[:, 1] -= top * .018 * k * np.exp(-(V[:, 0] / .035) ** 2) * (kind == 'brim'); t = tilt; V[:, 1:] = V[:, 1:] @ np.array([[np.cos(t), np.sin(t)], [-np.sin(t), np.cos(t)]]); return V
    if kind == 'brim': pr = [(1.0, .004), (1.35, -.004), (1.72, -.006), (1.78, -.001), (1.72, .005), (1.35, .009), (1.07, .013), (1.035, .03), (1.02, .06), (.97, .09), (.86, .118), (.62, .137), (.3, .143), (.0, .144)]
    if kind == 'straw': pr = [(1.0, .002), (1.4, -.010), (1.80, -.022), (1.83, -.018), (1.80, -.014), (1.4, .0), (1.08, .012), (1.04, .03), (1.02, .066), (.93, .088), (.70, .100), (.35, .105), (.0, .1055)]
    if kind == 'cap': pr = [(.99, -.004), (1.03, -.005), (1.06, .008), (1.055, .026), (1.03, .032), (1.05, .040), (1.04, .066), (.92, .092), (.66, .108), (.32, .114), (.0, .1145)]
    if kind == 'beret': pr = [(.99, -.004), (1.03, -.004), (1.05, .014), (1.2, .026), (1.42, .045), (1.46, .062), (1.36, .080), (1.05, .095), (.6, .103), (.0, .104)]
    p = s.lathe(pr, c, role, 4, 'hat', opt, 36, bend); 
    if kind in ('brim', 'straw'): s.lathe([(1.06, .013), (1.088, .016), (1.078, .036), (1.045, .039)], c, R['trim'], 4, 'hatband', opt, 36, bend)
    if kind in ('brim', 'beret'): feather(s, c + [rx * 1.02, .02 * k, .01], opt, k)
    return p
def feather(s, c, opt, k):
    n = 9; t = np.linspace(0, 1, n); P = np.stack([.02 * t + .05 * t ** 2, .13 * t - .02 * t ** 3, -.03 * t - .14 * t ** 2], 1) * k + c; w = .016 * k * np.sin(np.pi * np.clip(t * .9 + .08, 0, 1)) ** .7; V = np.concatenate([P + np.c_[np.zeros(n), w * .5, w], P + np.c_[.004 * np.ones(n), w * 0, w * 0], P - np.c_[np.zeros(n), w * .5, w]]); q = np.array([[a * n + i, a * n + i + 1, (a + 1) * n + i + 1, (a + 1) * n + i] for a in range(2) for i in range(n - 1)]); p = s.add(V, q, R['white'], np.stack([V[q][..., 2], V[q][..., 1]], 2), s.one(4, len(V)), 'feather', opt); s.double(p, .002)
def kerchief(s, opt=1, role=None, neck=False, grow=.05):
    """linen over the hair; and round the neck, as married women wear it"""
    k = max(.9, s.k); c, r = s.eyec(); role = R['white'] if role is None else role; m = s.mouth()[1]; e = c[1]; ny = s.j['neck'][1]
    if neck: o = lambda y: np.interp(y, [m - .062 * k, m - .050 * k, m - .02 * k, e, e + .035 * k, e + .062 * k, e + .072 * k], [0, .55, .95, 1.08, 1.0, .55, 0]); s.cowl(o, ny - .015 * k, ease=.012, role=role, opt=opt, grow=grow + .03, slope=-.0, back=.01, hug=('hair',)); return
    o = lambda y: np.interp(y, [ny + .06 * k, e - .03 * k, e + .015 * k, e + .045 * k, e + .068 * k, e + .078 * k], [2.45, 1.75, 1.35, 1.0, .5, 0]); p = s.cowl(o, ny + .085 * k, ease=.014, role=role, opt=opt, grow=grow, back=.014, hug=('hair',)); z = p.V[:, 2].min(); y = ny + .105 * k; s.lump([0, y, z - .002], [.022 * k, .018 * k, .016 * k], role, 4, 'kerchief', opt, 10, 6)
    for sg in (1, -1): t = np.linspace(0, 1, 7); s.tube(np.stack([sg * (.012 + .03 * t) * k, y - .13 * t * k, z - .008 - .02 * np.sin(t * 2.5) * k], 1), (.006 + .020 * t) * k, role, 4, 'kerchief', opt, 7, flat=.25)
def hood(s, role, opt=3, up=True, cape_=.30, peak=.03, over=('tunic', 'gown', 'vest', 'coat')):
    """a hood with its own shoulder cape"""
    k = s.k; c, r = s.eyec(); ny = s.j['neck'][1]; m = s.mouth()[1]; e = c[1]; R0 = .098
    if up: h = s.cowl(lambda y: np.interp(y, [m - .075 * k, m - .06 * k, m - .02 * k, e, e + .045 * k, e + .078 * k, e + .090 * k], [0, .45, .80, .98, .95, .55, 0]), ny - .050 * k, ease=.022, role=role, name='hood', opt=opt, grow=.05, back=.012, peak=peak * k, rim=.012, bend=.8, hug=('hair',)); v = h.V[h.V[:, 1] < h.V[:, 1].min() + .012]; R0 = np.hypot(v[:, 0], v[:, 2] - s.j['neck'][2] + .01).min() / k
    else:
        def fn(V): a = np.arctan2(V[:, 0], V[:, 2]); V = V.copy(); g = .010 * np.sin(a * 7 + V[:, 1] * 60) + .008 * np.sin(a * 11 + 2 + V[:, 1] * 40); f = 1 + .35 * np.maximum(0, -np.cos(a)); V[:, [0, 2]] *= (1 + g / .1)[:, None]; V[:, 1] = V[:, 1] * f + .02 * -np.cos(a) - .02; V[:, 2] -= .03 * np.maximum(0, -np.cos(a)); return V * k
        s.lathe([(.078, .0), (.115, -.02), (.140, .0), (.135, .035), (.112, .055), (.085, .045), (.072, .01)], [0, ny + .022 * k, s.j['neck'][2] - .012], role, 2, 'hood', opt, 40, fn)
    s.cape(ny - .012 * k if up else ny + .012 * k, (max(.075, R0 - .008) if up else .085) * k, cape_ * k, role, a0=.02, opt=opt, n=100, rows=20, name='hoodcape', frames=36, over=[s.solid(p, .004) for p in s.parts if p.name in over], clasp=False, trim=1)
def laces(s, y0, y1, n=6, w=.022, names=('vest',), role=None):
    k = s.k; V = np.vstack([p.V for p in s.parts if p.name in names]); V = V[V[:, 2] > 0]; T = cKDTree(V[:, :2]); at = lambda x, y: np.array([x, y, V[T.query([x, y], 5)[1]][:, 2].max() + .003]); ys = np.linspace(y0, y1, n)
    for i in range(n - 1):
        for sg in (1, -1): a, b = at(sg * w * k, ys[i]), at(-sg * w * k, ys[i + 1]); m = (a + b) / 2 + [0, 0, .004]; s.tube([a, m, b], .0028 * k, R['white'] if role is None else role, 2, 'lace', n=5, keep=.6)
    for y in ys:
        for sg in (1, -1): s.lump(at(sg * w * k, y), [.0045 * k] * 3, R['brass'], 2, 'lace', n=6, m=4)
def vest(s, role, y1=None, open_=.0, tip=.012, name='vest', ease=.022, low=.0, vee=.20, wid=.065, grow=.03, sleeve=False, tent=.8, tidy=2):
    """a jerkin or a bodice, without sleeves, close to the body"""
    j = s.j; k = s.k; nl = neckline(s, vee, wid, low); lo = s.belt - .012 * k if y1 is None else y1; return s.patch(lambda X, w: (X[:, 1] > lo) & nl(X) & (arm(w) < .30) & ((X[:, 1] < j['neck'][1] + tip) | (np.abs(X[:, 0]) > (.085 if tip > 0 else .125) * k)) & ((X[:, 2] <= .03) | (open_ == 0) | (np.abs(X[:, 0]) > open_ * k)), ease, role, 22, name, grow=grow, bend=3., rim=.012, frames=24, pin=lambda V, w, e: e * 1., tent=tent, tidy=tidy)
def buttons(s, y0, y1, n, names, x=.0, role=None):
    V = np.vstack([p.V for p in s.parts if p.name in names]); V = V[V[:, 2] > 0]; T = cKDTree(V[:, :2])
    for y in np.linspace(y0, y1, n): s.lump([x, y, V[T.query([x, y], 5)[1]][:, 2].max() + .002], [.008 * s.k, .008 * s.k, .005 * s.k], R['brass'] if role is None else role, 2, 'button', n=8, m=5)
def basket(s):
    """held before the body with both hands"""
    k = s.k; c = np.array([0, 0, 0.]); f = lambda V: V * [1.35, 1, 1] + [0, 0, 0]; s.lathe([(.09, 0), (.115, .03), (.128, .08), (.135, .115), (.148, .118), (.148, .132), (.133, .134), (.118, .10), (.0, .095)], c, R['straw'], 25, 'basket', 9, 24, f)
    r = np.random.default_rng(3)
    for i in range(9): a = r.uniform(0, 6.28); q = r.uniform(.0, .085); s.lump([np.sin(a) * q * 1.3, .135 + r.uniform(0, .02), np.cos(a) * q], [.036, .034, .036], R['trim'] if i % 3 else R['straw'], 25, 'basket', 9, 9, 6)
def cup(s): s.lathe([(.0, -.05), (.030, -.05), (.036, -.02), (.034, .02), (.040, .055), (.036, .055), (.030, .02), (.0, .015)], [0, 0, 0], R['wood'], 25, 'cup', 8, 14); s.lathe([(.037, .030), (.040, .032), (.040, .040), (.038, .042)], [0, 0, 0], R['brass'], 25, 'cup', 8, 14); s.tube([[.036, .035, 0], [.062, .03, 0], [.064, -.01, 0], [.034, -.03, 0]], .005, R['wood'], 25, 'cup', 8, 6)
def head_hide(s, chest=None):
    """what of the body is seen: the head, and the neck down to the edge of what is worn; the hands"""
    j = s.j; y = j['neck'][1] - .05 * s.k if chest is None else chest; return lambda X, w: ((X[:, 1] < y) & (arm(w) < .5)) | ((arm(w) >= .5) & (X[:, 1] > j['wr'][1] + .13 * s.k))
def save(s): 
    d = {}; 
    for i, p in enumerate(s.parts): d.update({f'V{i}': p.V, f'Q{i}': p.Q, f'r{i}': p.role, f'u{i}': p.uv, f'w{i}': p.w, f'm{i}': np.array([p.name, p.opt, p.keep], object)})
    np.savez(f'{HERE}/work/{s.name}.npz', n=len(s.parts), face=np.array([*(lambda n_: n_[np.argmax(n_[:, 2])][1:])(s.X[(np.abs(s.X[:, 0]) < .012) & (PW[:, 4] > .5) & (s.X[:, 1] < s.eyec()[0][1]) & (s.X[:, 1] > s.mouth()[1])]), s.mouth()[1], s.j['neck'][1]]), j=np.array(s.j, object), eye=np.array(s.eyec(), object), **d); print(s.name, len(s.parts), 'pieces', sum(len(p.Q) for p in s.parts) * 2, 'triangles')
C = {}
def fig(f): C[f.__name__] = f; return f
def finish(s, chest=None):
    s.eyes(); s.mouthful(); cup(s); basket(s)
    for p in list(s.parts):
        if p.name in ('shirt', 'gown', 'tunic', 'vest', 'coat', 'robe', 'sleeve') and p.opt == 0: s.under(p, 'skin', gap=.003, deep=.02)
    save(s)
E_ = 'expression/units/caucasian/'; SMILE = {E_ + 'mouth-corner-puller': .45, E_ + 'mouth-elevation': .15, E_ + 'eye-left-slit': .25, E_ + 'eye-right-slit': .25}
def lk(smile=1., **d):
    """a face: which of its shapes, how strongly. a_b is a/b, what begins with l- goes for both sides"""
    o = {a: b * smile for a, b in SMILE.items()}
    for a, v in d.items():
        a = a.replace('__', '/').replace('_', '-'); o[a] = v
        if '/l-' in a: o[a.replace('/l-', '/r-')] = v
    for a in o:
        if a not in TM['targets']: raise SystemExit('no such shape: ' + a)
    return o
def legs(s, lo=None, grow=0, role=1): hose(s, role, lo, .012 if grow else .006, grow)
def strip(s, name, above):
    """what nobody sees under a skirt is left away"""
    for p in s.parts:
        if p.name == name: k = (p.V[p.Q][..., 1].max(1) < above); p.Q = p.Q[k]; p.uv = p.uv[k]; p.role = p.role[k]
def wide(s, stop, ease, role, grow=.14, name='sleeve', opt=0, up=None):
    """a sleeve of its own, wide and gathered at its end"""
    j = s.j; return s.patch(lambda X, w: (arm(w) > .45) & (X[:, 1] > stop) & (X[:, 1] < (up or 9)), lambda X: ease * (.5 + .5 * smooth(j['S'][1] + .02, j['S'][1] - .12, X[:, 1])), role, 8, name, grow=grow, bend=.2, rim=.006, opt=opt, pin=lambda V, w, e: np.where(e, 1., 0))
def gown(s, hem, role=0, sleeve=None, ease=.014, flare=.34, trim=1, vee=.16, wid=.09, low=0., grow=.05, full=False, folds=11, n=150, rows=30, front=False, seed=8):
    """a dress: close above, wide below"""
    j = s.j; k = s.k; nl = neckline(s, vee, wid, low); lo = s.belt - .012 * k; stop = j['wr'][1] + .03 * k if sleeve is None else sleeve; t = s.patch(lambda X, w: nl(X) & np.where(arm(w) < .5, X[:, 1] > lo, X[:, 1] > stop), ease, role, 16, 'gown', tent=.75, grow=grow, rim=.008, pin=lambda V, w, e: np.where(e, 1., 0)); s.under(t, 'shirt'); s.skirt(s.belt, hem, flare, role, n=n, rows=rows, trim=trim, seed=seed, hug=('gown',), folds=folds, grow=.05, frames=50, amp=.04, over=[s.solid(p, .004) for p in s.parts if p.name == 'hose']); s.slim(hem + .03 * k); strip(s, 'hose', hem + .16 * k); s.sewn(t); return t
def bodice(s, role=5, vee=.02, low=.075, lace=True):
    """laced in front, over the shift"""
    j = s.j; k = s.k; v = vest(s, role, vee=vee, wid=.10, low=low, ease=.013, grow=.0, open_=.016 if lace else 0., tent=1., tidy=26); s.under(v, 'shirt', 'gown'); s.seam(v, lambda V, w: np.abs(np.arctan2(V[:, 0], V[:, 2])) - .62, 0.)
    if lace: laces(s, s.belt + .03 * k, j['neck'][1] - low - .075 * k, 7, .024)
    return v
def apron(s, role=8, y1=None, half=.85, opt=5, hug=('gown', 'vest', 'skirt', 'tunic'), ties=True):
    k = s.k; p = s.skirt(s.belt - .004, y1 or s.j['K'][1] - .06, .16, role, n=54, rows=24, a0=-half, name='apron', opt=opt, hug=hug, over=[s.solid(q, .004) for q in s.parts if q.name == 'skirt'], ease=.012, amp=.010, frames=36); s.band(s.belt, .026 * k, role, .004, .005, name='apronband', hug=hug, opt=opt)
    if ties:
        q = onbody(s, np.pi, s.belt)
        for sg in (1, -1): t = np.linspace(0, 1, 8); s.tube(np.stack([sg * (.01 + .05 * np.sin(t * 2.6)) * k, s.belt + (.03 * np.sin(t * 3.1) - .02 * t) * k, q[2] - .012 - .01 * np.sin(t * 3) + 0 * t], 1), (.008 + .006 * np.sin(t * 3.1)) * k, role, 0, 'bow', opt, 6, flat=.35); s.tube(np.stack([sg * (.008 + .035 * t) * k, s.belt - .22 * t * k, q[2] - .014 - .05 * t], 1), (.007 + .010 * t) * k, role, 0, 'bow', opt, 6, flat=.25)
def bag(s, opt=7, side=-1):
    """a satchel on a strap across the body"""
    k = s.k; names = ('tunic', 'gown', 'vest', 'skirt', 'apron'); V = np.vstack([p.V for p in s.parts if p.name in names and p.opt == 0]); W_ = np.vstack([p.w for p in s.parts if p.name in names and p.opt == 0]); a = np.linspace(0, 2 * np.pi, 33)[:-1]; hi = np.array([-side * .11 * k, s.j['neck'][1] - .02 * k, 0]); lo = np.array([side * .20 * k, s.hip - .02 * k, 0]); ax = lo - hi; L_ = np.linalg.norm(ax); ax /= L_; pts = []; B = BVHTree.FromPolygons([Vector(v) for p in s.parts if p.name in names and p.opt == 0 for v in p.V], [tuple(dict.fromkeys(int(i) + o for i in q)) for p, o in zip([p for p in s.parts if p.name in names and p.opt == 0], np.cumsum([0] + [len(p.V) for p in s.parts if p.name in names and p.opt == 0])) for q in p.Q]); mid = (hi + lo) / 2 + [0, 0, .01]
    for t in a: d = ax * np.cos(t) * -1 + np.array([0, 0, 1.]) * np.sin(t); f = 1.; l, *_ = B.ray_cast(Vector(mid + d * .7), Vector(-d), .7); pts.append(np.array(l) + d * .006 if l is not None else mid + d * .2)
    P = np.array(pts + pts[:1]); 
    for _ in range(3): P[1:-1] = .5 * P[1:-1] + .25 * (P[:-2] + P[2:])
    T = cKDTree(V); w = W_[T.query(P)[1]]; s.tube(P, .017 * k, R['belt'], w, 'strap', opt, 6, cap=False, flat=.25); c = P[np.argmin(P[:, 1])] + [side * .035 * k, -.07 * k, 0]
    def fn(U, V): V = np.sign(U) * np.abs(U) ** .45; V[:, 1] = np.sign(U[:, 1]) * np.abs(U[:, 1]) ** .55; return c + V * np.array([.034, .085, .10]) * k
    s.lump([0, 0, 0], [.07] * 3, R['belt'], 0, 'bag', opt, 20, 12, fn)
    def fl(U, V): V = np.sign(U) * np.abs(U) ** .45; return c + np.array([side * .008, .028, 0]) * k + V * np.array([.036, .062, .104]) * k
    s.lump([0, 0, 0], [.07] * 3, R['boot'], 0, 'bag', opt, 20, 10, fl); s.lump(c + np.array([side * .044, -.028, 0]) * k, [.006 * k, .010 * k, .010 * k], R['brass'], 0, 'bag', opt, 8, 5)
def staff(s): s.tube(np.stack([.006 * np.sin(np.linspace(0, 9, 14)), np.linspace(0, 1.42, 14), .008 * np.sin(np.linspace(0, 7, 14))], 1), .015, R['wood'], 25, 'tool', 10, 7); s.lump([0, 1.45, 0], [.026, .03, .026], R['wood'], 25, 'tool', 10, 9, 6)
def spear(s):
    s.tube(np.stack([np.zeros(6), np.linspace(.02, 2.15, 6), np.zeros(6)], 1), .0145, R['wood'], 25, 'tool', 0, 8); n = 9; t = np.linspace(0, 1, n); w = np.interp(t, [0, .18, .35, .8, 1], [.016, .020, .042, .026, .0015]); V = np.concatenate([np.stack([a * w, 2.15 + .34 * t, b * np.interp(t, [0, .2, .5, 1], [.016, .013, .010, .001])], 1) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))]); q = np.array([[a * n + i, a * n + i + 1, ((a + 1) % 4) * n + i + 1, ((a + 1) % 4) * n + i] for a in range(4) for i in range(n - 1)]); s.add(V, q, R['iron'], V[q][..., :2], s.one(25, len(V)), 'tool'); s.lathe([(.018, 2.08), (.022, 2.10), (.020, 2.17), (.014, 2.18)], [0, 0, 0], R['iron'], 25, 'tool', 0, 10)
def fiddle_(s):
    n = 26; m = 5; a = np.arange(n) / n * 2 * np.pi; r = .052 + .014 * np.cos(2 * a) + .010 * np.cos(4 * a) ** 2 - .004 * np.cos(a); X = np.stack([np.sin(a) * r * 1.05, np.zeros(n), np.cos(a) * r * 1.75], 1); V = []; 
    for dy, k in ((-.016, 0), (-.017, .9), (-.012, 1), (.012, 1), (.017, .92), (.021, .5), (.022, 0)): V.append(X * [k, 1, k] + [0, dy, 0])
    V = np.concatenate(V); q = np.array([[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(6) for k in range(n)]); T = lambda P: np.asarray(P) @ rot([1, 0, 0], .12).T @ rot([0, 1, 0], .55).T; f = lambda V, q, r_: s.add(T(V), q, r_, np.stack([V[q][..., 0], V[q][..., 2]], 2), s.one(25, len(V)), 'tool', 10); f(V, q, R['wood']); s.tube(T([[0, .020, .02], [0, .026, .09], [0, .018, .20], [0, .012, .235]]), .009, R['belt'], 25, 'tool', 10, 7); s.lump(T([[0, .010, .245]])[0], [.012, .014, .016], R['belt'], 25, 'tool', 10, 8, 5)
    for x in (-.006, -.002, .002, .006): s.tube(T([[x, .026, -.07], [x, .036, -.01], [x * .7, .027, .21]]), .0009, R['iron'], 25, 'tool', 10, 3)
    s.tube(T([[-.02, .024, -.01], [0, .036, -.01], [.02, .024, -.01]]), .003, R['white'], 25, 'tool', 10, 5)
    # the bow is in the right hand
    h = s.j['wr'] * [-1, 1, 1] + [0, -.085 * s.k, .03]; s.tube([h + [0, .02, -.05], h + [0, .03, .15], h + [0, .025, .35], h + [0, .005, .52]], .004, R['wood'], 12, 'tool', 10, 5); s.tube([h + [0, .008, -.04], h + [0, .0, .52]], .0018, R['white'], 12, 'tool', 10, 4)
def drum_(s):
    s.lathe([(.0, -.09), (.150, -.09), (.158, -.085), (.158, -.066), (.150, -.064), (.150, .064), (.158, .066), (.158, .085), (.150, .09), (.0, .088)], [0, 0, 0], R['wood'], 25, 'tool', 9 + 2, 26); s.lathe([(.0, .0895), (.148, .0905)], [0, 0, 0], R['white'], 25, 'tool', 11, 26, lambda V: V) ; s.parts[-1].Q = s.parts[-1].Q[:, ::-1]
    for i in range(14): a, b, c = [q / 14 * 6.2832 for q in (i, i + .5, i + 1)]; s.tube([[np.sin(a) * .154, .066, np.cos(a) * .154], [np.sin(b) * .154, -.066, np.cos(b) * .154], [np.sin(c) * .154, .066, np.cos(c) * .154]], .0028, R['straw'], 25, 'tool', 11, 4)
    for sg, b in ((1, 8), (-1, 12)): h = s.j['wr'] * [sg, 1, 1] + [0, -.085 * s.k, .03]; s.tube([h + [0, 0, -.05], h + [0, 0, .22]], .006, R['wood'], b, 'tool', 11, 6); s.lump(h + [0, 0, .23], [.013] * 3, R['wood'], b, 'tool', 11, 8, 5)
def staff_hoe(s):
    s.tube(np.stack([.004 * np.sin(np.linspace(0, 9, 12)), np.linspace(0, 1.52, 12), .005 * np.sin(np.linspace(0, 7, 12))], 1), .0135, R['wood'], 25, 'tool', 10, 7); s.tube([[0, 1.50, -.02], [0, 1.53, .05], [0, 1.50, .11]], .011, R['iron'], 25, 'tool', 10, 6); V = np.array([[x, y, z] for t in (0, .005) for (y, z, w) in ((1.505, .10, .035), (1.44, .125, .075), (1.36, .135, .085)) for x, y, z in ((-w, y, z + t), (w, y, z + t))]); q = np.array([[0, 1, 3, 2], [2, 3, 5, 4], [7, 6, 8, 9], [9, 8, 10, 11], [4, 5, 11, 10], [1, 0, 6, 7], [0, 2, 8, 6], [2, 4, 10, 8], [3, 1, 7, 9], [5, 3, 9, 11]]); s.add(V, q[:, ::-1], R['iron'], V[q][..., :2], s.one(25, len(V)), 'tool', 10)
def lantern(s, at, part=25, opt=10, k=1.):
    at = np.array(at, float); s.lathe([(.0, -.075), (.040, -.075), (.044, -.068), (.036, -.060), (.036, -.058)], at, R['brass'], part, 'tool', opt, 8); s.lathe([(.034, -.058), (.036, .0), (.034, .058)], at, R['straw'], part, 'tool', opt, 8); s.lathe([(.036, .056), (.046, .060), (.044, .068), (.022, .094), (.008, .100), (.0, .104)], at, R['brass'], part, 'tool', opt, 8)
    for i in range(4): a = i * np.pi / 2 + .4; s.tube([at + [np.sin(a) * .037, y, np.cos(a) * .037] for y in (-.062, 0, .062)], .0030, R['brass'], part, 'tool', opt, 4)
    s.tube([at + [0, .10, 0], at + [0, .125, 0]], .003, R['iron'], part, 'tool', opt, 4)
def beads(s, y1=.26, n=34, names=('gown', 'robe', 'vest', 'tunic', 'shirt')):
    """a string of wooden beads down the breast"""
    k = s.k; j = s.j; V = np.vstack([p.V for p in s.parts if p.name in names]); W_ = np.vstack([p.w for p in s.parts if p.name in names]); m = V[:, 2] > 0; T = cKDTree(V[m][:, :2]); VV = V[m]; WW = W_[m]
    for i in range(n): a = (i + .5) / n * 2 - 1; x = .075 * k * np.sin(a * np.pi / 2) * (1 if abs(a) > .5 else abs(np.sin(a * np.pi)) ** .6 + 0); y = j['neck'][1] - .01 - y1 * k * np.cos(a * np.pi / 2) ** .8; ii = T.query([x, y], 5)[1]; s.lump([x, y, VV[ii][:, 2].max() + .006], [.0085 * k] * 3 if abs(a) > .04 else [.014 * k] * 3, R['wood'] if abs(a) > .04 else R['brass'], 2, 'bead', 0, 7, 5); s.parts[-1].w[:] = WW[ii[0]]
def pack(s, opt=7):
    """a frame of wood on the back with a bundle under a cover, a rolled blanket on top and a ledger at the side"""
    k = s.k; j = s.j; V = np.vstack([p.V for p in s.parts if p.name in ('tunic', 'gown', 'vest', 'coat') and p.opt == 0]); zb = V[(np.abs(V[:, 0]) < .1) & (V[:, 1] > s.belt)][:, 2].min() - .018; y0 = s.belt - .02; y1 = j['neck'][1] + .10 * k
    for x in (-.13, .13): s.tube([[x * k, y0 - .06, zb], [x * k, (y0 + y1) / 2, zb - .006], [x * .92 * k, y1 + .06, zb - .02]], .011, R['wood'], 2, 'pack', opt, 6)
    for y in (y0, (y0 + y1) / 2, y1 + .02): s.tube([[-.15 * k, y, zb - .006], [.15 * k, y, zb - .006]], .009, R['wood'], 2, 'pack', opt, 6)
    def bx(c, r, sq=.35, wob=.008): 
        def fn(U, V): V = np.sign(U) * np.abs(U) ** sq; V = V / np.maximum(1, np.abs(V).max(1))[:, None]; return c + V * r + wob * noise(U * r, 40, 3)[:, None] * U
        return fn
    s.lump([0, 0, 0], [.13] * 3, R['low'], 2, 'pack', opt, 28, 16, bx([0, (y0 + y1) / 2 + .01, zb - .10 * k], np.array([.145, (y1 - y0) / 2 / k + .01, .085]) * k)); s.lump([0, 0, 0], [.13] * 3, R['trim'], 2, 'pack', opt, 28, 10, bx([0, y1 - .035 * k, zb - .10 * k], np.array([.153, .055, .094]) * k, .4))
    t = np.linspace(-1, 1, 9); s.tube(np.stack([t * .19 * k, y1 + .070 * k + .004 * np.sin(t * 9), np.full(9, zb - .08 * k)], 1), .052 * k * (1 - .10 * np.abs(t) ** 6), R['top'], 2, 'pack', opt, 14)
    for x in (-.09, .09): s.tube([[x * k + .054 * k * 0, y1 + .070 * k + .055 * k * np.cos(a), zb - .08 * k + .055 * k * np.sin(a)] for a in np.linspace(0, 6.28, 12)], .006, R['belt'], 2, 'pack', opt, 5); s.tube([[x * k, y1 + .02, zb - .20 * k], [x * k, (y0 + y1) / 2, zb - .200 * k], [x * k, y0 - .03, zb - .17 * k]], .009, R['belt'], 2, 'pack', opt, 5, flat=.4)
    s.lump([0, 0, 0], [.05] * 3, R['boot'], 2, 'pack', opt, 16, 8, bx([.175 * k, y0 + .10 * k, zb - .09 * k], np.array([.022, .085, .062]) * k, .2, 0))
    X = np.vstack([p.V for p in s.parts if p.name in ('tunic', 'gown', 'vest', 'coat') and p.opt == 0]); T = cKDTree(X)
    for sg in (1, -1):
        P = np.array([[sg * .09, y1 - .02, zb + .0], [sg * .095, j['S'][1] + .045 * k, j['S'][2] - .02], [sg * .10, j['S'][1] + .02 * k, j['S'][2] + .055], [sg * .115, j['chest'][1] + .03 * k, j['S'][2] + .10], [sg * .15, s.belt + .10 * k, j['S'][2] + .05], [sg * .14, s.belt + .02, zb + .01]]); from scipy.interpolate import CubicSpline; P = CubicSpline(np.arange(6), P)(np.linspace(0, 5, 22)); d, i = T.query(P); N = np.vstack([normals(p.V, p.Q) for p in s.parts if p.name in ('tunic', 'gown', 'vest', 'coat') and p.opt == 0]); h = ((P - X[i]) * N[i]).sum(1); P = P + N[i] * np.maximum(0, .009 - h)[:, None] - N[i] * np.maximum(0, h - .012)[:, None] * .9; s.tube(P, .019 * k, R['belt'], 2, 'pack', opt, 6, cap=False, flat=.22)
def patch_(s, x, y, w=.045, names=('skirt', 'hose', 'tunic', 'shaft')):
    """something mended"""
    pass
@fig
def farmer():
    """lean and weathered: linen, a straw hat, a hoe"""
    s = Fig(body('male', ('young', 'old', .35), more=lk(head__head_rectangular=.6, nose__nose_hump_incr=.8, nose__nose_scale_depth_incr=.5, cheek__l_cheek_bones_incr=.9, cheek__l_cheek_inner_decr=.6, chin__chin_prominent_incr=.6, eyebrows__eyebrows_trans_forward=.6, ears__l_ear_wing_incr=.3)), 'farmer'); s.skin(head_hide(s)); s.lids(s.X, PW); hose(s, lo=.22); shirt(s); tunic(s, s.j['K'][1] + .05); collar(s); belt(s); pouch(s, -1.0); s.shoes(R['boot'], top=.33); s.hair('culturalibre_hair_02', stray=30); s.beard(.03, opt=4); felt(s, 1); felt(s, 2, R['straw'], 'straw'); hood(s, R['hat'], 3); apron(s, R['white']); staff_hoe(s); finish(s)
@fig
def smith():
    """broad, sleeves rolled up, a leather jerkin and an apron"""
    s = Fig(body('male', ('young', 'old', .45), weight='maxweight', muscle='maxmuscle', more=lk(.7, torso__torso_vshape_incr=.35, torso__torso_scale_horiz_incr=.28, neck__neck_scale_horiz_incr=.5, stomach__stomach_pregnant_incr=.15, head__head_square=.9, head__head_fat_incr=.4, nose__nose_width2_incr=.8, nose__nose_scale_horiz_incr=.6, nose__nose_volume_incr=.5, chin__chin_width_incr=.7, chin__chin_bones_incr=.7, eyebrows__eyebrows_trans_forward=.5, eyebrows__eyebrows_trans_down=.3)), 'smith', armout=.24, hand=1.14); j = s.j; s.lids(s.X, PW); el = j['E'][1] - .03; s.skin(lambda X, w: ((X[:, 1] < j['neck'][1] - .13) & (arm(w) < .5)) | ((arm(w) >= .5) & (X[:, 1] > el + .05))); hose(s, 1, .25, .014, .06); s.patch(lambda X, w: (X[:, 1] < j['neck'][1] + .005 + .9 * np.maximum(0, np.abs(X[:, 0]) - .075) - .45 * np.maximum(0, X[:, 2] - j['neck'][2])) & np.where(arm(w) < .5, X[:, 1] > s.belt - .014, X[:, 1] > el), .012, R['white'], 10, 'shirt', grow=.09, bend=.3, tent=.8); s.sewn(s.parts[-1], side=False)
    for sg in (1, -1): e = np.array([sg * (j['E'][0] + .003), el, j['E'][2] + .004]); r = np.abs(s.X[s.arms & (np.abs(s.X[:, 1] - el) < .02) & (s.X[:, 0] * sg > 0)] - e)[:, 0].max(); s.lathe([(r - .006, -.016), (r + .010, -.020), (r + .017, -.008), (r + .013, .006), (r + .018, .018), (r + .012, .032), (r + .002, .040), (r - .008, .040)], e, R['white'], 7 if sg > 0 else 11, 'cuffs', 0, 24, lambda V: V * [1, 1, 1.1] + np.c_[V[:, 0] * 0, .004 * np.sin(np.arctan2(V[:, 0], V[:, 2]) * 3), V[:, 0] * 0])
    v = vest(s, R['belt'], open_=.018, vee=.12, wid=.125, tent=.3, tip=-.03); s.under(v, 'shirt'); s.skirt(s.belt, s.hip - .13, .25, R['belt'], grow=.02, rows=12, hug=('vest',), bend=6., a0=.06, name='skirt', amp=.01, over=[s.solid(p, .004) for p in s.parts if p.name == 'hose']); s.seam(v, lambda V, w: np.abs(np.arctan2(V[:, 0], V[:, 2])) - 1.5, 0.); belt(s, .05, 0, lap_=.3); s.skirt(s.belt - .01, j['K'][1] - .04, .10, R['white'], n=60, a0=-.95, name='apron', opt=5, hug=('vest', 'skirt'), over=[s.solid(p, .004) for p in s.parts if p.name == 'skirt'], ease=.018, amp=.008); laces(s, s.belt + .07, j['neck'][1] - .14, 6, .03); s.shoes(R['boot'], top=.37, cuff=.05); s.hair('short01', stray=30); s.beard(.07, 1.); felt(s, 1, None, 'cap'); kerchief(s, 2, R['trim']); finish(s)
@fig
def elder():
    """one of the temple: ivory cloth in layers, wooden beads, a lantern on a staff"""
    s = Fig(body('male', 'old', more=lk(head__head_invertedtriangular=.6, head__head_age_incr=.5, nose__nose_point_down=.6, nose__nose_scale_vert_incr=.5, cheek__l_cheek_volume_decr=.6, eyes__l_eye_bag_incr=.6, ears__l_ear_scale_incr=.5, mouth__mouth_laugh_lines_in=.6)), 'elder'); j = s.j; s.lids(s.X, PW); s.skin(head_hide(s)); legs(s, .10); shirt(s); gown(s, .07, sleeve=j['wr'][1] + .06, vee=.09, wid=.05, flare=.20, ease=.02, grow=.02, folds=8); collar(s, tie=False); belt(s, .034, .3)
    # the outer layer: a long panel before and behind
    v = vest(s, R['trim'], vee=.16, wid=.07, ease=.034, grow=.03); s.under(v, 'gown')
    for a in (0, np.pi): s.skirt(s.belt - .015, .30, .16, R['trim'], n=60, rows=26, a0=-.62, hug=('vest', 'gown', 'skirt', 'belt'), over=[s.solid(p, .004) for p in s.parts if p.name == 'skirt'], name='apron', amp=.012, ease=.014, trim=2, trole=R['top']) if a == 0 else None
    beads(s); s.shoes(R['boot']); s.hair('short02', stray=30); s.beard(.15, 1.2); hood(s, R['hat'], 3); s.cape(j['neck'][1] + .015, .085, 1.02, R['hat'], a0=.55, opt=6, over=[s.solid(p, .004) for p in s.parts if p.name in ('gown', 'skirt', 'vest')], trim=1); felt(s, 1, None, 'cap'); s.tube(np.stack([.006 * np.sin(np.linspace(0, 9, 14)), np.linspace(0, 1.62, 14), .008 * np.sin(np.linspace(0, 7, 14))], 1), .015, R['wood'], 25, 'tool', 10, 7); s.tube([[0, 1.60, 0], [0, 1.68, .05], [0, 1.66, .13]], .010, R['wood'], 25, 'tool', 10, 6); lantern(s, [0, 1.52, .13]); finish(s)
@fig
def traveller():
    """a merchant of the roads: a long coat, a pack on a frame, a staff"""
    s = Fig(body('male', 'young', race='african', more=lk(chin__chin_prominent_incr=.4, head__head_oval=.6, cheek__l_cheek_bones_incr=.6, nose__nose_width2_incr=.3, eyebrows__eyebrows_trans_forward=.3)), 'traveller'); j = s.j; s.lids(s.X, PW); s.skin(head_hide(s)); hose(s, 1, .30, .013, .06); shirt(s); v = tunic(s, j['K'][1] - .02, vee=.17, flare=.22, seed=11); buttons(s, s.belt + .05, j['neck'][1] - .20, 5, ('tunic',)); collar(s); belt(s, .048); pouch(s, .9); s.shoes(R['boot'], top=.44, cuff=.06); s.hair('afro01', stray=30); s.beard(.02, .5, stache=True); pack(s); s.cape(j['neck'][1] + .015, .085, .72, R['hat'], a0=.42, opt=6, over=[s.solid(p, .004) for p in s.parts if p.name in ('tunic', 'skirt')], trim=1); hood(s, R['hat'], 3); felt(s, 1); staff(s); finish(s)
@fig
def guard():
    """the town guard: a vest of blue-grey ceramic plates, the bronze badge of the district, a spear"""
    s = Fig(body('male', 'young', muscle='maxmuscle', more=lk(.35, torso__torso_vshape_incr=.25, chin__chin_width_incr=.6, head__head_square=.6, cheek__l_cheek_bones_incr=.6, nose__nose_hump_incr=.35, eyebrows__eyebrows_trans_forward=.3)), 'guard', armout=.22); j = s.j; k = s.k; s.lids(s.X, PW); s.skin(head_hide(s)); hose(s, 1, .30, .012, .05); el = j['E'][1]
    t = tunic(s, j['K'][1] + .07, vee=.05, ease=.014, grow=.08, flare=.22, seed=12); collar(s, tie=False); v = vest(s, R['mail'], vee=.0, ease=.040, grow=0., tent=1.); s.under(v, 'tunic', 'shirt'); s.seam(v, lambda V, w: np.abs(np.arctan2(V[:, 0], V[:, 2])) - 1.57, 0., r=.004, role=R['belt'])
    uq, ct = edges(v.Q); s.skirt(s.belt - .01, s.hip - .10, .30, R['mail'], n=96, rows=10, hug=('vest',), grow=0., bend=8., amp=.004, name='tabard', frames=26, over=[s.solid(p, .004) for p in s.parts if p.name == 'skirt'], ease=.006); belt(s, .052, .16, hug=('vest', 'tabard'), lap_=.2); pouch(s, -1.1)
    # the shoulder plates and the badge
    for sg, b in ((1, 6), (-1, 10)):
        S = j['S'] * [sg, 1, 1]
        for i, (y, r) in enumerate(((.034, .084), (-.004, .090), (-.042, .088))): s.lathe([(r - .003, -.030), (r + .004, -.028), (r + .003, .0), (r * .93, .030), (r * .66, .054), (r * .32, .066), (.0, .069)] if i == 0 else [(r - .003, -.030), (r + .004, -.028), (r + .002, -.004), (r * .95, .016)], S + [sg * (.014 + .007 * i), y, -.004], R['mail'], b, 'shoulder', 0, 24, lambda V, sg=sg: (V * [1, 1, 1.02]) @ rot([0, 0, 1], sg * .35).T, keep=.8)
        w0, w1 = j['wr'] * [sg, 1, 1], j['E'] * [sg, 1, 1]; d = (w1 - w0) / np.linalg.norm(w1 - w0); Rm = between(np.array([0, 1., 0]), d); s.lathe([(.036, .010), (.043, .012), (.042, .05), (.048, .10), (.055, .150), (.053, .154)], w0, R['belt'], b + 1, 'bracer', 0, 20, lambda V, Rm=Rm: V @ Rm.T, sq=(1, 1.1))
        for y in (.04, .085, .13): r = np.interp(y, [.01, .05, .10, .15], [.044, .043, .049, .056]); s.lathe([(r, -.005), (r + .003, -.004), (r + .003, .004), (r, .005)], w0 + d * y, R['boot'], b + 1, 'bracer', 0, 18, lambda V, Rm=Rm: V @ Rm.T, sq=(1, 1.1))
    V = v.V[v.V[:, 2] > 0]; T = cKDTree(V[:, :2]); c = np.array([.062 * k, j['chest'][1] + .115 * k]); z = V[T.query(c, 8)[1]][:, 2].max(); n = np.array([.18, .12, 1.]); n /= np.linalg.norm(n); Rn = between(np.array([0, 1., 0]), n); ang = lambda V: np.arctan2(V[:, 0], V[:, 2]); s.lathe([(.034, -.004), (.034, .003), (.029, .006), (.026, .0045), (.012, .0055), (.009, .010), (.0, .011)], [c[0], c[1], z + .004], R['brass'], 2, 'badge', 0, 24, lambda V: (V * np.c_[1 + .10 * np.cos(ang(V) * 6), np.ones(len(V)), 1 + .10 * np.cos(ang(V) * 6)] * [1, 1, 1.15]) @ Rn.T)
    s.shoes(R['boot'], top=.42, cuff=.05); s.hair('short01', stray=30); s.beard(.0, .1, opt=4)
    X = s.X[PW[:, 4] > .8]; y0 = s.top - .078; Z = X[X[:, 1] > y0][:, 2]; rx = np.abs(X[X[:, 1] > y0][:, 0]).max() + .020; rz = (Z.max() - Z.min()) / 2 + .019; hc = [0, y0, (Z.max() + Z.min()) / 2]
    s.lathe([(.96, -.006), (1.10, -.012), (1.42, -.032), (1.45, -.029), (1.42, -.024), (1.10, .0), (1.02, .008), (1.025, .026), (.99, .03), (.98, .055), (.89, .090), (.68, .114), (.36, .126), (.06, .130), (.04, .144), (.0, .146)], hc, R['iron'], 4, 'helm', 1, 40, lambda V: V * [rx, 1, rz] + np.stack([V[:, 0] * 0, .006 * np.exp(-(V[:, 0] / .10) ** 2) * (V[:, 1] > .05), V[:, 0] * 0], 1)); s.tube([[np.sin(a) * rx * 1.04, y0 + .016, np.cos(a) * rz * 1.04 + hc[2]] for a in np.linspace(0, 6.2832, 33)], .004, R['brass'], 4, 'helm', 1, n=5, cap=False); s.cape(j['neck'][1] + .0, .105, 1.0, R['hat'], a0=1.15, opt=6, over=[s.solid(p, .004) for p in s.parts if p.name in ('vest', 'skirt', 'tabard', 'tunic', 'shoulder')], clasp=False); spear(s); finish(s)
@fig
def minstrel():
    """a doublet with wide sleeves, a soft cap with a feather, and what he plays"""
    s = Fig(body('male', 'young', race='asian', weight='minweight', more=lk(head__head_triangular=.4, nose__nose_point_up=.3, cheek__l_cheek_bones_incr=.5, chin__chin_prominent_incr=.3)), 'minstrel'); j = s.j; k = s.k; s.lids(s.X, PW); s.skin(head_hide(s)); hose(s); shirt(s); t = tunic(s, s.hip - .10, vee=.06, flare=.42, ease=.014, grow=.03, fold=14, seed=21, short=j['S'][1] - .09); wide(s, j['E'][1] - .01, .045, R['trim'], .20, up=j['S'][1] + .02); s.patch(lambda X, w: (arm(w) > .5) & (X[:, 1] < j['E'][1] + .02) & (X[:, 1] > j['wr'][1] + .02), .007, R['top'], 6, 'forearm', grow=.05, pin=lambda V, w, e: e * 1.); collar(s, .034, tie=False); buttons(s, s.belt + .05, j['neck'][1] - .10, 7, ('tunic',)); belt(s, .03, .12); s.shoes(R['boot']); s.hair('bob02', stray=30); s.beard(.03, .3); felt(s, 1, None, 'beret'); s.cape(j['neck'][1] + .012, .085, .48, R['hat'], a0=.6, opt=6, over=[s.solid(p, .004) for p in s.parts if p.name in ('tunic', 'skirt', 'sleeve')], trim=1); fiddle_(s); drum_(s); finish(s)
@fig
def youth():
    """somebody's apprentice: round, untidy, a cream shirt, an apron with tools"""
    s = Fig(body('male', 'young', weight=('averageweight', 'maxweight', .4) if 0 else 'averageweight', more=lk(1.2, head__head_round=.8, head__head_fat_incr=.5, nose__nose_point_up=.7, nose__nose_scale_vert_decr=.5, cheek__l_cheek_volume_incr=.7, chin__chin_height_decr=.4, ears__l_ear_wing_incr=.4)), 'youth'); j = s.j; k = s.k; s.lids(s.X, PW); s.skin(head_hide(s)); hose(s, 1, .20, .013, .07); t = tunic(s, s.hip - .12, R['white'], vee=.13, flare=.30, ease=.018, grow=.12, seed=33, trim=0); belt(s, .04, .1); pouch(s, 1.2); a = apron(s, R['trim'], half=1.05, opt=5); s.shoes(R['boot'], top=.24); s.hair('short02', stray=30); s.beard(.0, .1); felt(s, 1, None, 'cap'); hood(s, R['hat'], 3); s.cape(j['neck'][1] + .015, .085, .55, R['hat'], a0=.5, opt=6, over=[s.solid(p, .004) for p in s.parts if p.name in ('tunic', 'skirt')], trim=1); finish(s)
@fig
def maid():
    """a laced bodice over a shift with full sleeves, a long skirt, an apron, a braid"""
    s = Fig(body('female', 'young', more=lk(head__head_oval=.6, eyes__l_eye_scale_incr=.45, eyes__l_eye_corner2_up=.4, mouth__mouth_upperlip_volume_incr=.4, nose__nose_point_up=.4)), 'maid'); j = s.j; k = s.k; s.lids(s.X, PW); s.skin(head_hide(s, j['neck'][1] - .11)); legs(s, .10)
    f = lambda X: j['neck'][1] - .030 * k - .12 * np.maximum(0, X[:, 2] - j['neck'][2]); s.patch(lambda X, w: (X[:, 1] < f(X)) & np.where(arm(w) < .5, X[:, 1] > s.belt - .014, X[:, 1] > j['wr'][1] + .03), lambda X: .009 + .020 * smooth(j['S'][0] + .0, j['S'][0] + .05, np.abs(X[:, 0])), R['white'], 8, 'shirt', grow=.12, bend=.2, tent=.8, pin=lambda V, w, e: e * 1.); s.sewn(s.parts[-1], side=False); bodice(s, R['trim']); s.skirt(s.belt + .004, .055, .40, R['low'], n=160, rows=34, folds=12, hug=('vest',), frames=54, trim=1, amp=.045); s.slim(.10); strip(s, 'hose', .22); belt(s, .02, 0, role=R['trim'], hug=('vest', 'skirt'), lap_=.4); apron(s); s.shoes(R['boot']); s.hair('braid01', stray=60); kerchief(s, 1); felt(s, 2, R['straw'], 'straw'); shawl(s); finish(s)
def shawl(s, opt=6, length=.36, role=None):
    k = s.k; s.cape(s.j['neck'][1] - .005 * k, .090 * k, length * k, R['hat'] if role is None else role, a0=.10, n=96, rows=22, name='shawl', opt=opt, point=.20 * k, front=.10 * k, trim=2, frames=40, bend=6., stiff=30, grow=.0, over=[s.solid(p, .006) for p in s.parts if p.name in ('gown', 'vest', 'skirt', 'shirt', 'hair')])
@fig
def matron():
    """she keeps a stall: stout, her hair wrapped, an ochre apron, a purse"""
    s = Fig(body('female', ('young', 'old', .45), weight='maxweight', more=lk(head__head_round=.9, head__head_fat_incr=.6, cheek__l_cheek_volume_incr=.8, nose__nose_volume_incr=.6, neck__neck_double_incr=.4, eyes__l_eye_bag_incr=.3)), 'matron'); j = s.j; s.lids(s.X, PW); s.skin(head_hide(s)); legs(s, .10); shirt(s); gown(s, .055, sleeve=j['wr'][1] + .07, vee=.10, wid=.07, grow=.07, flare=.32); belt(s, .03, .2); apron(s, R['white'], half=.95); s.shoes(R['boot']); s.hair('elvs_reverse_french_braid_bun', stray=60)
    for p in s.parts:   # the knot lies flat, for the linen has to go over it
        if p.name == 'hair': h = p.V[:, 1] - s.top - .004; p.V[:, 1] -= .97 * np.maximum(0, h)
    kerchief(s, 1, neck=True); kerchief(s, 2, R['trim']); pouch(s, 1.25); shawl(s, length=.42); finish(s)
@fig
def lady():
    """a rich gown with hanging sleeves, a girdle, a circlet"""
    s = Fig(body('female', 'young', race='asian', more=lk(.6, head__head_oval=.7, cheek__l_cheek_bones_incr=.6, mouth__mouth_lowerlip_volume_incr=.4, neck__neck_scale_vert_incr=.3)), 'lady'); j = s.j; k = s.k; s.lids(s.X, PW); s.skin(head_hide(s, j['neck'][1] - .15)); legs(s, .10); s.patch(lambda X, w: (arm(w) > .5) & (X[:, 1] > j['wr'][1] + .01), .006, R['trim'], 6, 'shirt', grow=.05, pin=lambda V, w, e: e * 1.); gown(s, .045, sleeve=j['E'][1] + .02, vee=.03, wid=.10, low=.045, trim=2, flare=.42, n=160, rows=34, folds=12, seed=31); s.seam(s.parts[[p.name for p in s.parts].index('gown')], lambda V, w: nl_(s, V, .03, .10, .045), -.018, r=.004, role=R['trim'])
    for sg in (1, -1):   # the sleeves open at the elbow and hang to the knee
        e = np.array([sg * j['E'][0], j['E'][1] + .05, j['E'][2]]); n = 48; rows = 22; th = np.arange(n) / n * 2 * np.pi; V = np.concatenate([np.stack([np.sin(th) * (.060 + .035 * t) + e[0] + sg * .03 * t, e[1] - (.10 + .30 * np.maximum(0, -np.cos(th)) ** 1.0 + .06) * t, np.cos(th) * (.062 + .09 * t) + e[2] - .05 * t], 1) for t in np.linspace(0, 1, rows + 1)]); q = np.array([[i * n + a, (i + 1) * n + a, (i + 1) * n + (a + 1) % n, i * n + (a + 1) % n] for i in range(rows) for a in range(n)]); p = np.zeros(len(V)); p[:n] = 1; V, _ = SIM(V, q, p, [s.nohands], grow=.02, frames=36, sub=0, bend=.4); t = np.repeat(np.linspace(0, 1, rows + 1), n); w = np.zeros((len(V), NB)); b = 6 if sg > 0 else 10; w[:, b] = 1 - smooth(.02, .3, t) * .8; w[:, b + 1] = smooth(.02, .3, t) * .8; ro = np.full(len(q), R['top']); ro[-n * 2:] = R['trim']; pc = s.add(V, q, ro, np.array([[[(a + x) * .012, -(i + y) * .02] for x, y in ((0, 0), (0, 1), (1, 1), (1, 0))] for i in range(rows) for a in range(n)]), w, 'hanging'); s.rim(pc, .004)
    s.band(s.belt - .035 * k, .022, R['brass'], .004, .005, tilt=-.035, name='girdle', hug=('gown', 'skirt'), lap_=.3); f = s.front; t = np.linspace(0, 1, 9); P = np.stack([.004 * np.sin(t * 9), f[1] - .42 * t, np.full(9, f[2])], 1); V = np.vstack([p.V for p in s.parts if p.name == 'skirt']); V = V[V[:, 2] > 0]; T = cKDTree(V[:, :2]); P[:, 2] = [V[T.query(a[:2], 6)[1]][:, 2].max() + .006 for a in P]; s.tube(P, .006, R['brass'], s.hw(P), 'girdle', n=6); s.lump(P[-1], [.012, .018, .010], R['brass'], 19, 'girdle', 0, 8, 6); s.shoes(R['boot']); s.hair('rehmanpolanski_hair_bun_brown', stray=60); y = s.eyec()[0][1] + .062
    X = np.vstack([p.V for p in s.parts if p.name in ('hair', 'skin')]); ring = []
    for a in np.linspace(0, 6.2832, 41)[:-1]: yy = y - .022 * np.cos(a) * -1 * -1; m = X[(np.abs(X[:, 1] - yy) < .008) & (X[:, 1] > j['neck'][1] + .08)]; d = np.array([np.sin(a), np.cos(a)]); c = np.array([0, s.skull[2]]); g = np.abs((m[:, [0, 2]] - c) @ [d[1], -d[0]]) < .012; h = ((m[g][:, [0, 2]] - c) @ d); r = h[(h > 0) & (h < .15)].max() + .003; ring.append([d[0] * r, yy, d[1] * r + s.skull[2]])
    s.tube(np.array(ring + ring[:1]), .0042, R['brass'], 4, 'circlet', 2, 6, cap=False); s.lump(np.array(ring[0]) + [0, .0, .003], [.008, .011, .005], R['trim'], 4, 'circlet', 2, 8, 6); s.cape(j['neck'][1] - .005, .095, 1.12, R['hat'], a0=.95, opt=6, over=[s.solid(p, .004) for p in s.parts if p.name in ('gown', 'skirt', 'hanging')], trim=1); hood(s, R['hat'], 3); finish(s)
@fig
def granny():
    """old, a kerchief and a great shawl"""
    s = Fig(body('female', 'old', more=lk(head__head_triangular=.4, head__head_age_incr=.4, nose__nose_hump_incr=.6, nose__nose_point_down=.5, cheek__l_cheek_volume_decr=.4, mouth__mouth_laugh_lines_in=.6, eyes__l_eye_bag_incr=.6)), 'granny'); j = s.j; s.lids(s.X, PW); s.skin(head_hide(s)); legs(s, .10); shirt(s); gown(s, .06, sleeve=j['wr'][1] + .05, vee=.10, wid=.06, grow=.09, flare=.26, folds=9, seed=17); belt(s, .026, .1); apron(s, half=.8); s.shoes(R['boot']); s.hair('rehmanpolanski_hair_bun_brown', stray=60); kerchief(s, 1); kerchief(s, 2, neck=True); shawl(s, length=.46); staff(s); finish(s)
@fig
def dyer():
    """young and dark, sleeves up, a short jacket, a scarf round her hair"""
    s = Fig(body('female', 'young', race='african', more=lk(1.2, mouth__mouth_lowerlip_volume_incr=.4, cheek__l_cheek_bones_incr=.6, head__head_diamond=.4, eyes__l_eye_scale_incr=.35)), 'dyer'); j = s.j; k = s.k; s.lids(s.X, PW); el = j['E'][1] - .02; s.skin(lambda X, w: ((X[:, 1] < j['neck'][1] - .12) & (arm(w) < .5)) | ((arm(w) >= .5) & (X[:, 1] > el + .05))); legs(s, .20); s.patch(lambda X, w: (X[:, 1] < j['neck'][1] - .025 * k - .12 * np.maximum(0, X[:, 2] - j['neck'][2])) & np.where(arm(w) < .5, X[:, 1] > s.belt - .014, X[:, 1] > el), lambda X: .009 + .014 * smooth(j['S'][0] + .0, j['S'][0] + .05, np.abs(X[:, 0])), R['white'], 8, 'shirt', grow=.11, bend=.2, tent=.8, pin=lambda V, w, e: e * 1.); s.sewn(s.parts[-1], side=False); bodice(s, R['top'], vee=.05, low=.05); s.skirt(s.belt + .004, .16, .36, R['top'], n=150, rows=30, folds=10, hug=('vest',), frames=50, trim=2, amp=.04, seed=41); s.slim(.20); strip(s, 'hose', .32); belt(s, .05, .15, hug=('vest', 'skirt'), lap_=.4); apron(s, R['low'], half=1.0); pouch(s, 1.2); s.shoes(R['boot'], top=.24); s.hair('rehmanpolanski_hair_bun_brown', stray=60); kerchief(s, 1, R['trim']); felt(s, 2, R['straw'], 'straw'); shawl(s); finish(s)
@fig
def boy():
    """a tunic he will grow into"""
    s = Fig(body('male', 'child', more=lk(1.3, head__head_round=.4, eyes__l_eye_scale_incr=.3, ears__l_ear_wing_incr=.5)), 'boy', head=1.06, hand=1.05); j = s.j; s.lids(s.X, PW); s.skin(head_hide(s)); hose(s, 1, .16, .010, .08); shirt(s, ease=.007); tunic(s, j['K'][1] + .03, vee=.09, flare=.26, ease=.018, grow=.12, seed=51); collar(s, tie=False); belt(s, .034, .16); s.shoes(R['boot'], top=.20); s.hair('short02', stray=30); felt(s, 1, None, 'cap'); hood(s, R['hat'], 3); finish(s)
@fig
def girl():
    """a smock over a frock, two braids or a kerchief"""
    s = Fig(body('female', 'child', more=lk(1.3, head__head_round=.5, eyes__l_eye_scale_incr=.35)), 'girl', head=1.06, hand=1.05); j = s.j; s.lids(s.X, PW); s.skin(head_hide(s)); legs(s, .08); shirt(s, ease=.007); gown(s, .16, sleeve=j['wr'][1] + .06, vee=.07, wid=.06, grow=.10, flare=.34, n=130, rows=26, folds=9, seed=61); belt(s, .026, 0); apron(s, half=1.1); s.shoes(R['boot']); s.hair('elvs_double_mh_braid', stray=60); kerchief(s, 1); felt(s, 2, R['straw'], 'straw'); shawl(s, length=.34); finish(s)
