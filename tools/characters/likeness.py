# Finds the shapes of a face that has the measures of a concept picture. The picture is only measured: where eyes, nose, mouth, jaw and profile are, in millimetres from the middle between the eyes.
# python likeness.py <people/name.like.json> writes people/name.face.json (the shapes, for the person's script) and prints how far each measure is off. Needs numpy, scipy and bpy (as a package) or Blender's own python
import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import human as H
from scipy.optimize import least_squares
N = H.N; EYE = [b for b in H.BM['bones'] if b['name'] == 'eye.L'][0]['head']; EYE = H.BM['joints'][EYE]; Q = H.F[(H.F < N).all(1)]; ED = np.unique(np.sort(np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]), 1), axis=0)
POINTS = dict(inner=6854, outer=11472, lid_up=11465, lid_low=6831, alar=7056, mouth=11941, bow=7215, tip=297, base=5072, lip_top=362, lip_line=474, lip_low=492, chin=780, brow=6953)
MID = [i for i in range(N) if abs(H.P0[i, 0]) < 1e-4]
SHAPES = '''nose/nose-base-down|up nose/nose-compression-compress|uncompress nose/nose-curve-concave|convex nose/nose-flaring-decr|incr nose/nose-greek-decr|incr nose/nose-hump-decr|incr nose/nose-point-down|up nose/nose-point-width-decr|incr nose/nose-scale-depth-decr|incr nose/nose-scale-horiz-decr|incr nose/nose-scale-vert-decr|incr nose/nose-septumangle-decr|incr
 nose/nose-trans-backward|forward nose/nose-trans-down|up nose/nose-volume-decr|incr nose/nose-width1-decr|incr nose/nose-width2-decr|incr nose/nose-width3-decr|incr mouth/mouth-angles-down|up mouth/mouth-lowerlip-height-decr|incr mouth/mouth-lowerlip-volume-decr|incr mouth/mouth-lowerlip-middle-down|up mouth/mouth-scale-depth-decr|incr mouth/mouth-scale-horiz-decr|incr
 mouth/mouth-scale-vert-decr|incr mouth/mouth-trans-backward|forward mouth/mouth-trans-down|up mouth/mouth-upperlip-height-decr|incr mouth/mouth-upperlip-volume-decr|incr mouth/mouth-upperlip-middle-down|up mouth/mouth-philtrum-volume-decr|incr chin/chin-bones-decr|incr chin/chin-height-decr|incr chin/chin-jaw-drop-decr|incr chin/chin-prognathism-decr|incr chin/chin-prominent-decr|incr chin/chin-width-decr|incr
 eyes/l-eye-corner1-down|up eyes/l-eye-corner2-down|up eyes/l-eye-height1-decr|incr eyes/l-eye-height2-decr|incr eyes/l-eye-height3-decr|incr eyes/l-eye-eyefold-angle-down|up eyes/l-eye-bag-decr|incr eyes/l-eye-push1-in|out eyes/l-eye-push2-in|out eyes/l-eye-scale-decr|incr eyes/l-eye-trans-in|out forehead/forehead-nubian-decr|incr forehead/forehead-scale-vert-decr|incr forehead/forehead-temple-decr|incr forehead/forehead-trans-backward|forward
 head/head-fat-decr|incr head/head-scale-depth-decr|incr head/head-scale-horiz-decr|incr head/head-scale-vert-decr|incr cheek/l-cheek-bones-decr|incr cheek/l-cheek-inner-decr|incr cheek/l-cheek-volume-decr|incr eyebrows/eyebrows-trans-backward|forward eyebrows/eyebrows-trans-down|up own/face-narrow-decr|incr'''.split()
SHAPES = [(s.rsplit('-', 1)[0] + '-' + s.rsplit('-', 1)[1].split('|')[0], s.rsplit('-', 1)[0] + '-' + s.split('|')[1]) for s in SHAPES]
def ears():
    e = np.zeros(N, bool)
    for k in H.shapes('ear-wing-incr'): q = np.zeros_like(H.P0); H._shape(q, k, 1.); d = np.linalg.norm(q[:N], axis=1); e |= d > .05 * d.max()
    return e
def main(f):
    L = json.load(open(f)); base = H.shape(*L['who'], L['fixed']); y0, y1 = base[:N, 1].min(), base[:N, 1].max(); D = []
    for a, b in SHAPES:
        q = [np.zeros_like(base), np.zeros_like(base)]
        for i, k in enumerate((a, b)):
            H._shape(q[i], k, 1.); ('/l-' in k) and H._shape(q[i], k.replace('/l-', '/r-'), 1.)
        D.append(q)
    el = ears(); mid = np.array(MID); ed = ED[~(el[ED].any(1))]; mm = L['tall'] * 1000 / (y1 - y0); top = [i for i in MID if (base[i, 1] - y0) * mm > L['tall'] * 1000 - 330]; me = ed[np.isin(ed, top).all(1)]; use = lambda w: base + sum((q[1] * x if x > 0 else q[0] * -x) for x, q in zip(w, D))
    def seen(w):
        P = use(w); k = L['tall'] * 1000 / (P[:N, 1].max() - P[:N, 1].min()); e = P[EYE].mean(0); X = (P[:N] - e * [0, 1, 1]) * k; o = {'pupil': (e[0] * k, 0, 0)}; o.update({n: X[i] for n, i in POINTS.items()}); b = X[POINTS['base'], 2]
        def cut(E, h, ax, ok): A, B = X[E[:, 0]], X[E[:, 1]]; m = ((A[:, 1] - h) * (B[:, 1] - h) <= 0) & (np.abs(A[:, 1] - B[:, 1]) > 1e-6); t = (h - A[m, 1]) / (B[m, 1] - A[m, 1]); q = A[m] + (B[m] - A[m]) * t[:, None]; q = q[ok(q)]; return q[:, ax].max()
        r = []
        for n, v, g in L['skull']:   # a picture from ahead says nothing of these, and without them the fit squashes the head to please the face (it once cut off three centimetres, and the owner saw a flat head)
            q = X[~el]; m = X[mid]; r.append((f'skull {n}', dict(top=X[:, 1].max(), wide=2 * np.abs(q[(q[:, 1] > 20) & (q[:, 1] < 80), 0]).max(), long=m[(m[:, 1] > 8) & (m[:, 1] < 45), 2].max() - m[m[:, 1] > -30, 2].min())[n], v, g))
        for n, ax, v, g in L['points']: r.append((f'{n} {"xyz"[ax]}', o[n][ax] - (b if ax == 2 else 0), v, g))
        for h, v, g in L['width']: r.append((f'width at {h}', cut(ed, h, 0, lambda q, h=h: q[:, 2] > (-25 if h < -80 else -75)), v, g))
        for h, v, g in L['profile']: r.append((f'profile at {h}', cut(me, h, 2, lambda q: q[:, 2] > 5) - b, v, g))
        return r
    soft = L.get('soft', 1.2); fun = lambda w: np.concatenate([[(a - v) * g for _, a, v, g in seen(w)], soft * w]); lim = np.array([L.get('least', {}).get(a.split('/')[1].rsplit('-', 1)[0], L.get('most', .8)) for a, b in SHAPES]); s = least_squares(fun, np.zeros(len(D)) + 1e-3, bounds=(-lim, lim), diff_step=1e-3, max_nfev=25)
    for (n, a, v, g), (_, a0, _, _) in zip(seen(s.x), seen(np.zeros(len(D)))): print(f'{n:16s} {a0:7.1f} -> {a:7.1f}   wanted {v:7.1f} {"  <--" if abs(a - v) > 2 else ""}')
    # and the last millimetre: 'exact' points, each with the way it goes
    P = use(s.x); k = L['tall'] * 1000 / (P[:N, 1].max() - P[:N, 1].min()); e = P[EYE].mean(0); at, by = [], []
    for v, x, y in L.get('exact', []):
        q = (P[v] - e * [0, 1, 1]) * k; m = np.array([0 if x is None else x - q[0], 0 if y is None else y - q[1], 0]) / k; o = int(np.argmin(np.linalg.norm(P[:N] - P[v] * [-1, 1, 1], axis=1))); at += [v, o]; by += [m, m * [-1, 1, 1]]; print(f'point {v}: goes {np.round(m * k, 1)}')
    if at: c = P[at]; wide = L.get('wide', 6.) / k; K = np.exp(-(np.linalg.norm(c[:, None] - c[None], axis=2) / wide) ** 2); by = np.linalg.solve(K + np.eye(len(K)) * .02, np.array(by)); extra = dict(pull=dict(at=[int(i) for i in at], by=np.round(by, 5).tolist(), wide=round(wide, 5)))
    else: extra = {}
    W = {(b if x > 0 else a): round(abs(float(x)), 2) for x, (a, b) in zip(s.x, SHAPES) if abs(x) > .03}; o = f.replace('.like.json', '.face.json'); json.dump({**L['fixed'], **W, **extra}, open(o, 'w'), indent=0); print(len(W), 'shapes in', o)
main(sys.argv[1])
