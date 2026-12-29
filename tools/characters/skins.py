# The new skin, on a body that is already there: node of its own, nothing of the finished heroes is touched. .tools/blender/blender -b --factory-startup --python tools/characters/skins.py -- <name>
# Written into art/heroes/<name>/new/, and only used when "New skin" is on in the settings (js/view/skin2.js reads it). docs/skin.md says where all of it comes from.
# What is different from skin_mat in person.py: the face has a picture of its own (it was a fiftieth of one before); colour is blood and pigment, not paint; lines and pores are heights at their real size;
# and the game is told for every place how much sky it sees, how round it is and how thin, which is what light in skin depends on.
import sys, os, json, importlib.util, time
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); sys.path.insert(0, os.path.join(R, 'tools', 'characters')); sys.path.append(os.path.join(R, '.tools', 'py'))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
import numpy as np; from mathutils import Vector; from PIL import Image; from person import *
import human as H
MEL = np.array([.30, .64, 1.08]); BLOOD = np.array([.10, .80, .60])     # what pigment and blood take from red, green and blue (linear light); after Jimenez and others 2010, and Donner and Jensen
LOW, HIGH = -130e-6, 50e-6     # what black and white mean in the picture of heights (m)
ROUND = 260.                   # what 1 means in the picture of roundness, before the root (1/m): a ball of four millimetres
THICK = .024                   # and in that of thickness (m)
def fields(s):
    """for every point of the body: (how much of the sky it sees, how round it is there, how thick it is behind)"""
    N = H.N; X = s.X[:N]; no = np.array([[*n] for n in s.normal(X)]); f = s.q; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 3]], f[:, [3, 0]]]); e = e[e[:, 0] != e[:, 1]]; e = np.unique(np.sort(e, 1), axis=0)
    # smooth normals out of the faces
    P = X[f]; fn = np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1]); vn = np.zeros((N, 3)); [np.add.at(vn, f[:, k], fn) for k in range(4)]; vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-12; vn *= np.sign((vn * no).sum(1, keepdims=True) + 1e-9)
    d = X[e[:, 1]] - X[e[:, 0]]; k = ((vn[e[:, 1]] - vn[e[:, 0]]) * d).sum(1) / np.maximum((d * d).sum(1), 1e-10); n = np.zeros(N); c = np.zeros(N)
    for a in (0, 1): np.add.at(c, e[:, a], np.maximum(k, 0)); np.add.at(n, e[:, a], 1)   # hollow counts as flat, or it takes away from the round next to it (Ghost of Tsushima)
    c /= np.maximum(n, 1)
    def soft(v, t):
        for _ in range(t): o = np.zeros(N); np.add.at(o, e[:, 0], v[e[:, 1]]); np.add.at(o, e[:, 1], v[e[:, 0]]); v = .5 * v + .5 * o / np.maximum(n, 1)
        return v
    c = soft(c, 2); show = np.unique(s.q[(s.bones('head', 'neck01')[s.q].max(1) > .05) | (s.bones('lowerarm01.L', 'lowerarm01.R')[s.q].max(1) > .05)]); r = np.random.default_rng(5); g = np.arange(72) + .5; ph = np.pi * (1 + 5 ** .5) * g; z = np.sqrt(1 - g / 72); ring = np.stack([np.cos(ph) * np.sqrt(1 - z * z), np.sin(ph) * np.sqrt(1 - z * z), z], 1)
    ao = np.ones(N); th = np.full(N, THICK)
    for i in show:
        q = vn[i]; a = np.cross(q, [.3, .8, .52]); a /= np.linalg.norm(a); b = np.cross(q, a); D = ring @ np.stack([a, b, q]); o = Vector(X[i] + q * .0006); hit = 0.
        for w in D: h = s.bvh.ray_cast(o, Vector(w), .07); hit += (1 - h[3] / .07) ** .7 if h[0] is not None else 0.
        ao[i] = 1 - hit / 72; t = []
        for w in D[:14]: h = s.bvh.ray_cast(Vector(X[i] - q * .0004), Vector(-w), THICK); t.append(h[3] if h[0] is not None else THICK)
        th[i] = np.mean(t)
    return soft(ao, 1), c, soft(th, 1)
def dots(P, there, per, want, wide, seed):
    """little pits, `want` of them on a square metre (a picture), `wide` (a picture, m) across: (pit 0..1, which)"""
    r = np.random.default_rng(seed); q = P[there]; w = want[there]; area = 1 / (per[0] * per[1]); top = w.max(); n = int(len(q) * area * top); i = r.integers(0, len(q), n); i = i[r.random(n) < w[i] / top]; p = q[i] + r.normal(0, .3 / per[0], (len(i), 3)); t = cKDTree(p); near, _ = t.query(p, 2, workers=4); ok = (near[:, 1] > .55 / np.sqrt(w[i] + 1)) | (r.random(len(i)) < .3); p, i = p[ok], i[ok]; deep = r.uniform(.45, 1., len(i)); size = wide[there][i] * r.uniform(.75, 1.25, len(i)); e, j = cKDTree(p).query(q, 3, workers=4)
    o = np.zeros(there.shape); o[there] = (np.exp(-(e / size[j]) ** 2) * deep[j]).max(1); return o
def cells(P, there, gap, seed, jit=1.):
    """the net of fine lines that all skin has: 0 on the little fields, 1 in the furrow between two"""
    r = np.random.default_rng(seed); q = P[there]; lo = q.min(0); g = np.unique(np.floor((q - lo) / gap).astype(int), axis=0); p = lo + (g + .5 + r.uniform(-.5, .5, g.shape) * jit) * gap; e, _ = cKDTree(p).query(q, 2, workers=4); o = np.zeros(there.shape); o[there] = np.exp(-((e[:, 1] - e[:, 0]) / (.20 * gap)) ** 2); return o
def paint(s, P, N, there, per, box, size, face):
    sh = there.shape; q = P.reshape(-1, 3); nz = lambda a, k, o=3: noise3(q, a, k, o).reshape(sh); lin = lambda c: np.clip(c, 0, 1) ** 2.2
    base = skins(box, size, s.SKIN); px = per[0] * .0025; low = ND.gaussian_filter(base, (px, per[1] * .0025, 0)); base = (low + (base - low) * .35) ** 1.06 * (s.TONE / s.TONE.mean() * s.PALE)   # the photograph only says the broad things: what is fine in it is blurred, and its light is not ours
    blood = .055 * nz(.0065, 3) + .050 * nz(.0024, 5) + .022 * nz(.0009, 7, 2); pig = .040 * nz(.011, 11) + .022 * nz(.0016, 13, 2); h = np.zeros(sh); ro = np.full(sh, .50) + .025 * nz(.012, 17); dirt = np.zeros(sh); net = cells(P, there, .00062, 3); net2 = cells(P, there, .0017, 4)
    if face:
        eL, eR = s.eyes; m = (eL + eR) / 2; u = P[..., 0] - m[0]; v = P[..., 2] - m[2]; back = P[..., 1] - m[1]; front = smooth(.2, .7, -N[..., 1]); raw = u, v; u, v = s.places(u, v); d = lambda x, z, a, b: np.exp(-(((u - x) / a) ** 2 + ((v - z) / b) ** 2)) * front; two = lambda x, z, a, b: d(x, z, a, b) + d(-x, z, a, b)
        g = lin(base); lip = smooth(.10, .26, (g[..., 0] - g[..., 1]) / (g[..., 0] + .02) - ND.gaussian_filter((g[..., 0] - g[..., 1]) / (g[..., 0] + .02), px * 9)) * smooth(.12, .45, d(0, -.077, .034, .016)); lip = np.clip(ND.gaussian_filter(lip, 2), 0, 1); ear = smooth(.006, .001, cKDTree(s.X[:H.N][s.ears()]).query(q, workers=4)[0].reshape(sh)); neck = smooth(-.115, -.16, v)
        nose = np.clip(d(0, -.032, .015, .022) + two(.014, -.042, .008, .009), 0, 1); inner = np.clip(two(.030, -.040, .020, .022), 0, 1); outer = np.clip(two(.052, -.045, .024, .034), 0, 1); brow = np.clip(d(0, .048, .062, .026), 0, 1); chin = np.clip(d(0, -.110, .026, .018), 0, 1); under = np.clip(two(.032, -.014, .019, .007), 0, 1); lids = np.clip(two(.032, .004, .020, .012), 0, 1); bare = (1 - lip) * (1 - .85 * under) * (1 - .8 * lids)
        blood += .15 * two(.042, -.036, .021, .016) + .19 * d(0, -.040, .012, .010) + .17 * two(.0145, -.045, .006, .007) + .22 * ear + .10 * chin + .04 * lids + .06 * two(.032, -.008, .018, .004) - .07 * brow - .06 * two(.026, -.070, .010, .012); pig += .07 * brow + .06 * nose + .10 * under - .03 * neck
        thread = np.exp(-(nz(.0042, 23, 3) / .045) ** 2) * smooth(.1, .9, nz(.009, 29)); blood += .11 * thread * np.clip(two(.017, -.044, .010, .010) + .6 * two(.040, -.040, .018, .013), 0, 1)
        want = (1 / .00105 ** 2) * np.clip(.95 * nose + .85 * inner + .55 * brow + .55 * chin + .35 * outer + .12, 0, 1.1) * bare * (1 - .8 * ear); wide = .00013 + .00006 * nose + .00004 * inner; pit = dots(P, there, per, want, wide, 31); deep = 34e-6 + 26e-6 * nose + 20e-6 * inner; h -= pit * deep; pig += .10 * pit * (nose + .4 * inner)
        h -= net * 2.6e-6 * (1 - lip) + net2 * 5e-6 * np.clip(outer + neck + lids + under, 0, 1)
        # lips: creases from one edge to the other, never straight and never twice the same
        w = u / .00125 + .9 * nz(.004, 37, 2) + .35 * nz(.0012, 41, 2); crease = np.abs(np.sin(np.pi * w)) ** .55; h -= lip * (1 - crease) * 85e-6 * (.55 + .45 * np.clip(nz(.003, 43), -1, 1)); h -= lip * net * 12e-6; blood += lip * (.16 + .10 * nz(.0022, 47) + .10 * (1 - crease)); pig += .04 * lip
        # fine lines: across the forehead, out from the corners of the eyes, under them, round the neck. Hardly deeper than a hair is thick: she is thirty-two
        def line(f, wide): return np.exp(-(f / wide) ** 2)
        for z, k in ((.036, .8), (.047, 1.), (.059, .7)): h -= line(v - z - .05 * u ** 2 / .06 - .0016 * nz(.018, int(z * 1e4)), .00042) * 34e-6 * s.LINES * k * brow * smooth(-.6, .5, nz(.012, 53))
        for sd in (1, -1):
            x, y = sd * u - .049, v - .001; an = np.arctan2(y, np.maximum(x, 1e-4)); rr = np.hypot(x, y)
            for a in (-.52, -.20, .12, .42): h -= line((an - a - .12 * nz(.01, 59)) * rr, .00030) * 30e-6 * s.LINES * smooth(.001, .005, x) * smooth(.017, .008, rr) * front
        h -= under * 12e-6 * np.abs(np.sin(np.pi * (v + .25 * np.abs(u)) / .0011 + 1.2 * nz(.003, 61, 2))) ** 2
        for z in (-.150, -.172): h -= line(v - z - .35 * np.abs(u) ** 1.3 - .002 * nz(.02, 67), .0006) * 40e-6 * s.LINES * smooth(.0, .5, -N[..., 1])
        ro += -.12 * nose - .06 * brow - .05 * chin + .03 * outer - .17 * lip - .05 * lids + .05 * neck
        cheek = there & (np.abs(u) > .025) & (np.abs(u) < .045) & (v > -.045) & (v < -.020) & (front > .3); du = lambda x, z, a, b: np.exp(-(((raw[0] - x) / a) ** 2 + ((raw[1] - z) / b) ** 2)) * front
        c0 = np.full(sh + (3,), .5); c1, h1, r1, dirt = s.features(c0, np.zeros(sh), np.zeros(sh), smooth(.25, 1.6, nz(.055, 3) + .55 * nz(.016, 5)), *raw, du, front, P, N, there, per, nz(.055, 3), sh); c1 = c1 if s.CHEEK is None else c1 / np.median(c1[cheek], 0) * .5; c1 = 1 - .80 * (1 - c1 / .5); h += np.clip(np.where(np.abs(h1) > 1e-6, ND.gaussian_filter(h1, per[0] * .00035) * .16, 0), -45e-6, 8e-6); ro += .5 * r1; dirt = np.clip(dirt + neck * .25, 0, 1) * .55
        for x, z, a in s.MOLES: e = np.hypot(u - x, v - z); k = np.exp(-(e / a) ** 4) * front; pig += 1.1 * k; h += 28e-6 * k
    else:
        pit = dots(P, there, per, np.full(sh, 1 / .0021 ** 2), np.full(sh, .00016), 31); h -= pit * 16e-6 + net * 8e-6 + net2 * 13e-6; c1 = 1.; J = [s.J[b['name']][0] for b in H.BM['bones'] if b['name'].startswith('finger') and b['name'][8:9] in '123' or b['name'].startswith('finger')]; kn = np.exp(-(cKDTree(np.array(J)).query(q, workers=4)[0].reshape(sh) / .012) ** 2); blood += .16 * kn; ro += .03; dirt = np.clip(smooth(.25, 1.6, nz(.055, 3) + .55 * nz(.016, 5)) * .7 + .10, 0, 1)
        vein = np.exp(-(nz(.030, 71, 2) / .07) ** 2) * smooth(-.3, .8, nz(.05, 73)); blood -= .05 * vein; pig += .05 * vein
    c = lin(base) * np.exp(-(np.clip(pig, -.2, 2)[..., None] * MEL + np.clip(blood, -.25, 1.2)[..., None] * BLOOD)); c = c * (np.asarray(c1) ** 2.2)
    if s.CHEEK is not None:     # the photographs are of other people: the cheek gets its colour, all the rest goes along
        if face and not hasattr(s, '_warm'): s._warm = lin(s.CHEEK) / np.median(c[cheek], 0); print('warmer by', np.round(s._warm, 2), flush=True)
        c = c * s._warm
    dirt = np.clip(dirt, 0, 1) * s.DUST; c = c * (1 - dirt[..., None]) + lin(np.array([.42, .315, .235])) * dirt[..., None]; ro += .30 * dirt
    if face: hz = s.hairline(P) * smooth(.0045, .0085, cKDTree(s.X[:H.N][s.ears()]).query(q, workers=4)[0].reshape(sh)); hz *= .88 - .22 * smooth(.6, .95, -N[..., 1]); c = lin(np.clip(c, 0, 1) ** (1 / 2.2) * (1 - hz[..., None]) + np.array(s.SCALP) * hz[..., None]); ro += .1 * hz; h *= 1 - hz
    return np.clip(c, 0, 1) ** (1 / 2.2), h, np.clip(ro, .28, .95)
def piece(s, name, keep, crop, size, F, face, out):
    """crop: (left, top, right, bottom) of the piece's own picture, as the game's uv go"""
    q, qu = s.q[keep], s.qu[keep]; u = H.UV[qu]; lo, hi = u.min((0, 1)) - .002, u.max((0, 1)) + .002; ids, inv = np.unique(q, return_inverse=True); inv = inv.reshape(q.shape); uid, ui = np.unique(qu, return_inverse=True); ui = ui.reshape(q.shape); V = s.X[ids]; no = s.normal(V); at = np.zeros((len(uid), 9)); k = inv.ravel(); at[ui.ravel()] = np.hstack([V, no, np.stack([f[ids] for f in F], 1)])[k]
    U = (H.UV[uid] - lo) / (hi - lo); x0, y0, x1, y1 = crop; U = np.stack([(U[:, 0] - x0) / (x1 - x0), 1 - ((1 - U[:, 1]) - y0) / (y1 - y0)], 1); T = np.concatenate([ui[:, [0, 1, 2]], ui[:, [0, 2, 3]]]); W = U[T]; T = T[(W.max(1) > -.01).all(1) & (W.min(1) < 1.01).all(1)]; r, m = raster(U, T, at, size); r = spread(r, m); P, n = r[..., :3], r[..., 3:6]; per = finer(P, m)
    b = np.array([lo[0] + x0 * (hi - lo)[0], lo[1] + (1 - y1) * (hi - lo)[1]]), np.array([lo[0] + x1 * (hi - lo)[0], lo[1] + (1 - y0) * (hi - lo)[1]]); print(f'{name}: {per[0] / 1000:.1f} x {per[1] / 1000:.1f} dots a millimetre', flush=True)
    c, h, ro = paint(s, P, n, m, per, b, size, face); c = spread(c, m); save = lambda a, f, **o: Image.fromarray(np.round(np.clip(a, 0, 1) * 255).astype(np.uint8)).save(f'{out}/{name}_{f}.webp', method=6, **o)
    save(c, 'c', quality=90); save((h - LOW) / (HIGH - LOW), 'h', quality=88); small = lambda a: np.asarray(Image.fromarray(a.astype(np.float32)).resize((size[1] // 4, size[0] // 4), Image.BOX)); save(np.dstack([small(r[..., 6]), small(ro), small(np.sqrt(np.clip(r[..., 7] / ROUND, 0, 1)))]), 'f', quality=92); save(small(r[..., 8] / THICK), 't', quality=90)
    if crop != (0., 0., 1., 1.):     # and the rest of the piece, roughly: what lies outside of the fine picture (the foot of the neck, under the hair)
        b = lo, hi; z = (1024, 1024); U = (H.UV[uid] - lo) / (hi - lo); r, m = raster(U, np.concatenate([ui[:, [0, 1, 2]], ui[:, [0, 2, 3]]]), at, z); r = spread(r, m); c, _, _ = paint(s, r[..., :3], r[..., 3:6], m, finer(r[..., :3], m), b, z, face); save(spread(c, m), 'w', quality=86)
    return [round(float(x), 6) for x in crop] + [round(float(x)) for x in (per[1], per[0])]
if __name__ == '__main__':
    name = sys.argv[sys.argv.index('--') + 1]; sp = importlib.util.spec_from_file_location(name, f'{R}/tools/characters/people/{name}.py'); mod = importlib.util.module_from_spec(sp); sp.loader.exec_module(mod); s = getattr(mod, name.capitalize())(); out = os.environ.get('OUT') or f'{R}/art/heroes/{name}/new'; os.makedirs(out, exist_ok=True); t = time.time()
    F = fields(s); print(f'fields {time.time() - t:.0f} s', flush=True); Q = int(os.environ.get('SIZE', 2048)); C = s.X[s.q].mean(1); n = s.J['neck01'][0]; keep = (s.bones('head')[s.q].mean(1) > .5) | ((C[:, 2] > n[2] - .035) & (np.abs(C[:, 0]) < .11) & (s.bones('upperarm01.L', 'upperarm01.R')[s.q].mean(1) < .05)); J = {}
    J['skin_head'] = piece(s, 'skin_head', keep, mod.FACEBOX if hasattr(mod, 'FACEBOX') else (.755, .145, 1., .845), (Q * 2, Q * 3 // 4), F, True, out); print(f'face {time.time() - t:.0f} s', flush=True)
    for L, bare in zip('RL', s.SHOWS): J['skin_hand_' + L] = piece(s, 'skin_hand_' + L, s.bones(bare)[s.q].mean(1) > .5, (0., 0., 1., 1.), (Q * 3 // 4, Q * 3 // 4) if bare.startswith('wrist') else (Q * 3 // 2, Q // 2), F, False, out)
    json.dump(J, open(f'{out}/skin.json', 'w')); print(f'done {time.time() - t:.0f} s', J, flush=True)
