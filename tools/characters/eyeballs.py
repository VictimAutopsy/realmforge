# New eyes for a body that is already there (docs/eyes.md). .tools/blender/blender -b --factory-startup --python-exit-code 9 --python tools/characters/eyeballs.py -- <name>
# Written into art/heroes/<name>/new/: eyes.json (where the balls sit, how big), lids.bin (which points of face and lashes move when she blinks, and how far),
# eye_c.webp (left half: the iris, seen from the front, its pupil at PUPIL; right half: the white and its veins), eye_o.webp (left eye, right eye: how much sky each spot of the ball sees between the lids, how much of what is above, how far it is from the lower lid).
# The ball itself, the clear dome over the iris and everything light does there are sums in js/view/eyeball.js.
import sys, os, json, importlib.util
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); sys.path.insert(0, os.path.join(R, 'tools', 'characters')); sys.path.append(os.path.join(R, '.tools', 'py'))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
import numpy as np; from mathutils import Vector; from mathutils.bvhtree import BVHTree; from PIL import Image; from person import *
import human as H
PUPIL = .34      # how much of the iris the pupil takes in the picture
WIDE = 1.12      # the picture of the ball goes this much further than the ball
G = lambda V: np.stack([V[..., 0], V[..., 2], -V[..., 1]], -1)     # as the game has it: x to her left, y up, z ahead
def ball(s):
    """the ball under the old eyes: middle, radius, how far the dome stands out, how wide the iris is (m)"""
    V, Q, uv, rf, pw = H.proxy('eyes_high-poly', s.P); V = G(s.to(V)); o = []
    for sd in (1, -1):
        v = V[V[:, 0] * sd > 0]; back = v[v[:, 2] < np.percentile(v[:, 2], 55)]; A = np.c_[2 * back, np.ones(len(back))]; c = np.linalg.lstsq(A, (back ** 2).sum(1), rcond=None)[0]; m = c[:3]; d = np.linalg.norm(v - m, axis=1); r = np.percentile(d[v[:, 2] < m[2] + .3 * np.ptp(v[:, 2])], 92); top = v[np.hypot(*(v - m)[:, :2].T) < .003]; o.append((m, r, (top - m)[:, 2].max()))
    print('balls', [(np.round(m * 1000, 2).tolist(), round(r * 1000, 2), round(a * 1000, 2)) for m, r, a in o], flush=True); return o
def move(P, race, k=1.): Q = P.copy(); [H._shape(Q, f'expression/units/{race}/eye-{a}-closure', k) for a in ('left', 'right')]; return Q
def finer(s, X, q):
    """the skin as the game has it: drawn smooth once (figure.py, skin). The new points have to go along as well"""
    ids, inv = np.unique(q, return_inverse=True); m = bpy.data.meshes.new('f'); m.from_pydata(X[ids].tolist(), [], inv.reshape(q.shape).tolist()); o = bpy.data.objects.new('f', m); bpy.context.scene.collection.objects.link(o); d = o.modifiers.new('fine', 'SUBSURF'); d.levels = d.render_levels = 1; d.boundary_smooth = 'PRESERVE_CORNERS'; g = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(g).data; v = e.vertices; a = np.empty(len(v) * 3, 'f4'); v.foreach_get('co', a); a = a.reshape(-1, 3).astype(float); k = np.empty(len(e.edges) * 2, int); e.edges.foreach_get('vertices', k); k = k.reshape(-1, 2); f = np.array([list(p.vertices)[:4] for p in e.polygons if len(p.vertices) == 4])
    return np.concatenate([a, a[k].mean(1), a[f].mean(1)])      # and what lies between them: some points of the game are none of these, and a lid has two layers a millimetre apart, so a guess from further off is wrong
def bark(sz, r, k=(1, 1)):
    """soft noise that closes on itself from left to right"""
    n = np.fft.rfft2(r.standard_normal(sz)); y = np.fft.fftfreq(sz[0])[:, None] * sz[0]; x = np.fft.rfftfreq(sz[1])[None] * sz[1]; n *= np.exp(-((y / k[0]) ** 2 + (x / k[1]) ** 2)); a = np.fft.irfft2(n, sz); return a / a.std()
def iris(L, n=640):
    r0 = np.random.default_rng(12); y, x = (np.mgrid[:n, :n] + .5) / n * 2 - 1; r = np.hypot(x, y); t = (np.arctan2(y, x) / (2 * np.pi)) % 1; sz = (256, 2048); polar = lambda a: ND.map_coordinates(a, [np.clip(r, 0, 1) * 255, t * 2047], order=1, mode='grid-wrap')
    fib = bark(sz, r0, (3, 170)) * .6 + bark(sz, r0, (6, 420)) * .5; wave = bark(sz, r0, (5, 14)); t = (t + .0035 * polar(wave) * np.clip(r - .3, 0, 1)) % 1; f = polar(fib); big = polar(bark(sz, r0, (2, 9))); e = lambda a, b, v: smooth(a, b, v)
    col = .50 + .030 * big; inner = 1 - e(col - .05, col + .13, r); c = np.array(L['inner']) * inner[..., None] + np.array(L['outer']) * (1 - inner[..., None]); c = c * np.clip(1 + .30 * f, .35, 2.1)[..., None]
    c = c * (1 + .28 * np.exp(-((r - col) / .035) ** 2))[..., None]     # the collar, where the two muscles meet
    cr = np.clip(polar(bark(sz, r0, (14, 26))) - 1.35, 0, 1.2) * e(.42, .52, r) * e(.86, .74, r); c = c * (1 - .55 * cr)[..., None]      # crypts: little dark hollows
    fur = np.exp(-((r - .72 - .012 * big) / .012) ** 2) + np.exp(-((r - .82 - .010 * big) / .010) ** 2); c = c * (1 - .13 * fur)[..., None]
    k = e(.84, 1.0, r + .012 * polar(bark(sz, r0, (2, 40)))); c = c * (1 - k[..., None]) + np.array(L['rim']) * k[..., None]; p = e(PUPIL + .022, PUPIL - .012, r + .004 * f); ruff = np.exp(-((r - PUPIL - .02) / .016) ** 2); c = c * (1 - .55 * ruff)[..., None]; return c * (1 - p[..., None]) + .0015 * p[..., None]
def white(n=640):
    r0 = np.random.default_rng(4); y, x = (np.mgrid[:n, :n] + .5) / n * 2 - 1; y, x = -y * WIDE, x * WIDE; X = np.abs(x); c = np.ones((n, n, 1)) * np.array([.500, .412, .360]); red = np.zeros((n, n))
    from PIL import ImageDraw
    big = Image.new('L', (n * 3, n * 3)); d = ImageDraw.Draw(big)
    def vein(p, a, w, left):     # from the corners towards the iris, winding, forking, thinner and thinner
        while left > 0 and w > .35:
            q = p + np.array([np.cos(a), np.sin(a)]) * .016; m = lambda v: tuple(((v[0] / WIDE + 1) / 2 * n * 3, (1 - v[1] / WIDE) / 2 * n * 3)); d.line([m(p), m(q)], fill=int(min(255, 90 + 70 * w)), width=max(1, round(w))); p = q; a += r0.normal(0, .26) - .06 * np.sin(a - (np.pi if p[0] > 0 else 0)); w *= .985; left -= 1
            if np.hypot(*p) < .43: return
            if r0.random() < .055: vein(p, a + r0.choice([-1, 1]) * r0.uniform(.4, .9), w * .7, left * .7)
    for sd in (-1, 1):
        for i in range(15): z = r0.normal(0, .26); vein(np.array([sd * np.sqrt(max(.05, .97 - z * z)), z]), (np.pi if sd > 0 else 0) + r0.normal(0, .3), r0.uniform(1.4, 4.2), r0.integers(18, 44))
    v = np.asarray(big.resize((n, n), Image.BOX)) / 255.; v = v + ND.gaussian_filter(v, 2.) * 1.2; red = .42 * v + .20 * smooth(.45, .98, X) + .05 * noise3(np.stack([x, y, 0 * x], -1).reshape(-1, 3), .3, 5, 3).reshape(n, n); return c * np.exp(-np.clip(red, 0, 1.2)[..., None] * np.array([.18, 1.05, .95])) * np.array([1, 1., .985])
def between(s, m, r, tree, n=96):
    """what a spot on the ball sees between the lids"""
    g = np.random.default_rng(1); y, x = (np.mgrid[:n, :n] + .5) / n * 2 - 1; y, x = -y * WIDE, x * WIDE; q = np.hypot(x, y); z = np.sqrt(np.clip(1 - q * q, .02, 1)); D = np.stack([x, y, z], -1); D /= np.linalg.norm(D, axis=-1, keepdims=True); K = 96; i = np.arange(K) + .5; h = np.sqrt(1 - i / K); ph = np.pi * (1 + 5 ** .5) * i; ring = np.stack([np.cos(ph) * np.sqrt(1 - h * h), np.sin(ph) * np.sqrt(1 - h * h), h], 1); up = np.array([0, .55, .835]); o = np.zeros((n, n, 3)); shut = np.zeros((n, n), bool); far = .035
    for a in range(n):
        for b in range(n):
            w = D[a, b]; p = m + w * (r + .0002); h0 = tree.ray_cast(Vector(p), Vector(w), .009); shut[a, b] = h0[0] is not None; e = np.cross(w, [0, 1., .1]); e /= np.linalg.norm(e); f = np.cross(e, w); s0 = s1 = w1 = 0.
            for v in ring @ np.stack([e, f, w]): c = tree.ray_cast(Vector(p), Vector(v), far); s = 1. if c[0] is None else .55 * (c[3] / far) ** 1.5; k = max(0, v @ up) ** 6; s0 += s; s1 += s * k; w1 += k
            o[a, b, 0] = s0 / K; o[a, b, 1] = s1 / max(w1, 1e-6)
    def gap(b):     # the rows between the lids in this column: from the middle of the eye up and down until skin is in the way
        c = int((0.04 / WIDE + 1) / 2 * n); free = ~shut[:, b] & (q[:, b] < .98)
        if not free[c]: return np.zeros(0, int)
        i = j = c
        while i > 0 and free[i - 1]: i -= 1
        while j < n - 1 and free[j + 1]: j += 1
        return np.arange(i, j + 1)
    for b in range(n):     # the lashes of the upper lid, which the rays do not know: a soft shade under its edge
        op = gap(b)
        if len(op): t = (np.arange(n) - op.min()) * WIDE * 2 * r / n; k = smooth(-.0002, .0040, t); o[:, b, 0] *= .45 + .55 * k; o[:, b, 1] *= .40 + .60 * k
    low = np.zeros((n, n)); dot = WIDE * 2 * r / n
    for b in range(n):
        op = gap(b)
        if len(op): e = op.max() + 1; k = np.arange(n); low[:, b] = (e - k) * dot / .004 * (k >= op.min())
    o[..., 2] = np.clip(low, 0, 1); o[shut] = o[shut] * [.35, .35, 0]; o[..., :2] = ND.gaussian_filter(o[..., :2], (1., 1., 0)); rows = np.arange(n); xs, up_, lo_ = [], [], []
    for b in range(n):
        op = gap(b)
        if len(op) > 3 and np.all(np.diff(op) == 1): xs.append(x[0, b] * r * 1000); up_.append(y[op.min(), b] * r * 1000); lo_.append(y[op.max(), b] * r * 1000)
    global EDGE; EDGE.append([[round(float(c), 5) for c in np.polyfit(xs, e, 3)[::-1]] for e in (up_, lo_)]); print('edges (mm, up and low)', EDGE[-1], round(min(xs), 1), round(max(xs), 1), flush=True)
    return o
EDGE = []     # the edges of the open lids, as sums of x (mm from the middle of the ball)
if __name__ == '__main__':
    name = sys.argv[sys.argv.index('--') + 1]; sp = importlib.util.spec_from_file_location(name, f'{R}/tools/characters/people/{name}.py'); mod = importlib.util.module_from_spec(sp); sp.loader.exec_module(mod); s = getattr(mod, name.capitalize())(); out = os.environ.get('OUT') or f'{R}/art/heroes/{name}/new'; os.makedirs(out, exist_ok=True); L = s.EYE
    B = ball(s); X = G(s.X[:H.N]); T = np.concatenate([s.q[:, [0, 1, 2]], s.q[:, [0, 2, 3]]]); tree = BVHTree.FromPolygons(X.tolist(), T.tolist()); Pc = move(s.P, L['race'])
    O = [between(s, m, r, tree) for m, r, t in B]; pts = []; hq = s.q[s.bones('head')[s.q].mean(1) > .5]
    for a, b in [(finer(s, s.X[:H.N], hq), finer(s, s.X[:H.N] + s.to(Pc)[:H.N] - s.to(s.P)[:H.N], hq))] + [(s.to(H.proxy('eyelashes_' + s.LASHES, s.P)[0]), s.to(H.proxy('eyelashes_' + s.LASHES, Pc)[0]))]:
        a, b = G(a), G(b); i = (np.linalg.norm(b - a, axis=1) > 2e-5) | (np.minimum(*(np.linalg.norm(a - m, axis=1) for m, r, t in B)) < .030); a, b = a[i], b[i]      # those that stay where they are as well: their neighbours have to know
        for (m, r, t), sd in zip(B, (1, -1)):
            k = a[:, 0] * sd > 0; d = b[k] - m; l = np.linalg.norm(d, axis=1, keepdims=True); w = d / l; o = np.hypot(w[:, 0], w[:, 1])[:, None]; need = r + .0006 + (t - r) * np.clip(1.3 - o * 2.6, 0, 1); outer = np.linalg.norm(a[k] - m, axis=1, keepdims=True); b[k] = m + w * np.where(outer > r - .0015, np.maximum(l, need), l)      # shut, a lid lies on the ball, also on its dome
        low_ = np.zeros(len(a))     # 1 on the lower lid. It does not rise: it slides towards the nose, three millimetres or so (Doane 1980), and sinks when she looks down
        for (m, r, t), sd, e in zip(B, (1, -1), EDGE):
            k = a[:, 0] * sd > 0; x, y, z = ((a[k] - m) * 1000).T; X = np.clip(x, -13, 13); line = np.polyval(e[1][::-1], X); w = smooth(1.6, .2, y - line) * smooth(-13., -1.5, y - line) * smooth(17., 11., np.abs(x)) * (z > 4); low_[k] = w; b[k, 0] -= sd * .0028 * w * smooth(10., 1., sd * x)
        pts.append(np.hstack([a, b - a, low_[:, None]])); print('lids', len(a), 'furthest', round(np.linalg.norm(b - a, axis=1).max() * 1000, 1), 'mm', flush=True)
    np.concatenate(pts).astype('<f4').tofile(f'{out}/lids.bin'); save = lambda a, f, **o: Image.fromarray(np.round(np.clip(a, 0, 1) * 255).astype(np.uint8)).save(f'{out}/{f}.webp', method=6, **o)
    mid = np.mean([(e[0][0] + e[1][0]) / 2 for e in EDGE]) + 1.64; tilt = round(float(np.arcsin(-mid / 1000 / B[0][1])), 4) if abs(mid) > .5 else 0     # where the iris has to stand to look straight ahead out of these lids (Rhea's eyes were right: a millimetre and a half above the middle)
    save(np.hstack([iris(L), white()]) ** (1 / 2.2), 'eye_c', quality=92); save(np.hstack(O), 'eye_o', lossless=True); json.dump({'at': [np.round(m, 6).tolist() for m, r, t in B], 'r': round(float(np.mean([b[1] for b in B])), 6), 'top': round(float(np.mean([b[2] for b in B])), 6), 'iris': .0060, 'pupil': PUPIL, 'edge': EDGE, 'wide': WIDE, 'tilt': tilt}, open(f'{out}/eyes.json', 'w')); print(open(f'{out}/eyes.json').read())
