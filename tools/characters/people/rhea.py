# Rhea Kestrel, the Riftbreaker, after the painting on the cover of the owner's Bible: 32, 6'1, quarry worker; broken temple ceramic over a quilted tunic
import os, json, numpy as np, bpy, human as H, figure as Fg
from figure import *
from wear import *
from drape import drape, flat, pipe, grid
import wear as We
CHAR = (.188, .181, .178); RUST = (.300, .095, .078); LINEN = (.50, .43, .335); LEA = (.190, .118, .078); WOOL = (.205, .178, .148); BRONZE = (.42, .31, .165); TEAL = np.array([.30, .52, .47])
TAN = np.array([.815, .690, .590]); r_ = np.random.default_rng
FACE = {'head/head-square': .10, 'head/head-oval': .45, 'chin/chin-prominent-incr': .12, 'chin/chin-bones-incr': .28, 'chin/chin-height-incr': .15, 'cheek/l-cheek-bones-incr': .55, 'cheek/l-cheek-volume-decr': .50, 'head/head-fat-decr': .25, 'nose/nose-hump-incr': .28, 'nose/nose-trans-out': .10, 'nose/nose-point-up': .1,
        'eyebrows/eyebrows-trans-down': .25, 'eyebrows/eyebrows-trans-forward': .25, 'eyes/l-eye-height2-decr': .28, 'eyes/l-eye-scale-incr': .34, 'mouth/mouth-scale-horiz-incr': .20, 'mouth/mouth-lowerlip-volume-incr': .35, 'mouth/mouth-upperlip-volume-incr': .30, 'mouth/mouth-angles-down': .04, 'neck/neck-scale-horiz-incr': .08, 'torso/torso-vshape-incr': .35, 'armslegs/l-lowerarm-muscle-incr': .5, 'armslegs/l-upperarm-muscle-incr': .4, 'armslegs/l-hand-scale-incr': .10}
def skins(box, size, seed=1):
    """the painted skins, young and older mixed, just the part that is needed"""
    lo, hi = box; o = 0
    for f, w in (('young_caucasian_female', .62), ('middleage_caucasian_female', .38)):
        a = H.read(f'{H.A}textures/skin_{f}.jpg')[..., :3]; h, W = a.shape[:2]; Y, X = np.meshgrid(np.linspace((1 - hi[1]) * h, (1 - lo[1]) * h, size[0]) - .5, np.linspace(lo[0] * W, hi[0] * W, size[1]) - .5, indexing='ij'); o = o + w * np.dstack([ND.map_coordinates(a[..., c], [Y, X], order=1, mode='nearest') for c in range(3)])
    return np.clip(o, 0, 1)
def skin_mat(name, size, s, face=False):
    def f(P, N, there, box):
        c = skins(box, size); g = c.mean(2); hi = g - ND.gaussian_filter(g, 5); q = P.reshape(-1, 3); n1 = noise3(q, .055, 3).reshape(size); n2 = noise3(q, .012, 5).reshape(size); pore = noise(size, 5, 7, 2)
        low = ND.gaussian_filter(c, (14, 14, 0)); c = low + (c - low) * .8; c = c ** 1.06 * (TAN / TAN.mean() * .84); c = c * (1 + .015 * n2[..., None] + .012 * pore[..., None]); ro = .56 + .05 * n1 + .03 * pore; h = hi * .00022 + pore * .000022
        dirt = smooth(.25, 1.6, n1 + .55 * n2)
        if face:
            eL, eR = s.eyes; m = (eL + eR) / 2; X, Y, Z = P[..., 0], P[..., 1], P[..., 2]; u = X - m[0]; v = Z - m[2]; front = smooth(.2, .7, -N[..., 1]); d = lambda x, z, a, b: np.exp(-(((u - x) / a) ** 2 + ((v - z) / b) ** 2)) * front
            red = d(0, -.038, .013, .012) * .8 + d(.042, -.035, .024, .016) * .75 + d(-.042, -.035, .024, .016) * .75 + d(0, .05, .05, .02) * .25; c = c * (1 - red[..., None] * np.array([.02, .15, .17]))   # sun on the nose and the cheeks
            sh = d(.032, -.013, .020, .008) + d(-.032, -.013, .020, .008); c = c * (1 - sh[..., None] * np.array([.10, .13, .12]))
            fr = noise(size, 6, 21, 1); fr = .8 * smooth(1.3, 2.1, fr) * (d(.035, -.030, .035, .018) + d(-.035, -.030, .035, .018) + d(0, -.03, .02, .014)); c = c * (1 - .28 * np.clip(fr, 0, 1)[..., None] * np.array([.5, .9, 1.]))
            ro -= .16 * d(0, -.030, .010, .022) + .09 * d(0, .045, .035, .02); lip = d(0, -.077, .024, .009); ro -= .10 * lip
            # scars: one through her left eyebrow, two old scratches on the right cheek
            def scar(p, w, deep, pale):
                nonlocal c, h, ro
                p = np.array(p); best = np.full(size, 9.); 
                for a, b in zip(p[:-1], p[1:]): e = b - a; t = np.clip(((u - a[0]) * e[0] + (v - a[1]) * e[1]) / (e @ e), 0, 1); best = np.minimum(best, np.hypot(u - a[0] - t * e[0], v - a[1] - t * e[1]))
                b = np.exp(-(best / w) ** 2) * front; rim = np.exp(-((best - 1.7 * w) / w) ** 2) * front; c = c * (1 - (b * pale)[..., None] * np.array([-.05, .16, .16])) * (1 - .10 * rim[..., None] * np.array([.4, 1, 1])); h = h - deep * b + deep * .35 * rim; ro = ro - .12 * b
            scar([(.0455, .030), (.0440, .020), (.0435, .010)], .0011, .00035, .45); scar([(-.030, -.028), (-.044, -.036), (-.056, -.040)], .0008, .00015, .9); scar([(-.036, -.040), (-.046, -.045)], .0007, .00012, .8)
            dirt = dirt * 1.0 + .85 * smooth(.0, 1.2, n1) * (d(-.05, -.045, .035, .03) + d(.055, .0, .02, .04) + d(.03, .055, .04, .02)); dirt = dirt * (1 - .8 * (d(.032, 0, .022, .013) + d(-.032, 0, .022, .013))) * (1 - .7 * lip)
            neck = smooth(-.115, -.16, v); dirt = np.clip(dirt + neck * .35, 0, 1)
            s.scalp = None
            hz = s.hairline(P) * smooth(.0045, .0085, cKDTree(s.X[:H.N][s.ears()]).query(P)[0]); hz = hz * (.88 - .22 * smooth(.6, .95, -N[..., 1])); c = c * (1 - hz[..., None]) + np.array([.085, .060, .046]) * hz[..., None]; ro += .1 * hz
        else: dirt = np.clip(dirt * 1.25 + .12, 0, 1)
        dirt = np.clip(dirt, 0, 1) * .42; c = c * (1 - dirt[..., None]) + np.array([.42, .315, .235]) * dirt[..., None]; ro = np.clip(ro + dirt * .35, .3, .95); per = size[1] / (np.ptp(P[there][:, 0]) * 1.6)
        return painted(name, c, h, per, ro, bump=.8, sub=.14)
    return f
def strands_(kinds=6, h=1024, w=300, seed=3):
    """the picture of hair: kinds side by side, from full locks to a few single hairs. Colour, heights, roughness, what is there"""
    C, G, A = [], [], []; y = np.linspace(0, 1, h)[:, None]; x = np.linspace(0, 1, w)[None]
    for k in range(kinds):
        r = r_(seed + k); n = (210, 190, 150, 90, 38, 14)[k]; lum = np.zeros((h, w)); top = np.full((h, w), -1.); a = np.zeros((h, w)); tone = np.interp(np.linspace(0, 1, w), np.linspace(0, 1, 9), r.uniform(.72, 1.22, 9))
        for i in range(n):
            c = .5 + (r.beta(1.7, 1.7) - .5) * .94; e = c + (.5 - c) * r.uniform(-.1, .55) + r.normal(0, .06); f = r.uniform(2, 7); ph = r.uniform(0, 6.28); ln = c + (e - c) * y ** 1.4 + r.uniform(.003, .020) * np.sin(y * f + ph); wd = r.uniform(.0040, .0080); s0 = r.uniform(0, .10) ** 1.0; s1 = (r.uniform(.80, 1.02) if r.random() < .7 else r.uniform(.40, .85)) if k < 3 else r.uniform(.55, 1.0); q = np.exp(-((x - ln) / (wd * (1 - .5 * smooth(s1 - .28, s1, y)))) ** 2) * smooth(s0, s0 + .035, y) * (1 - smooth(s1 - .15, s1, y)); z = r.random(); v = q * (.4 + .6 * z); on = (v > top) & (q > .25); t = tone[int(np.clip(c, 0, .999) * w)] * r.uniform(.70, 1.20) * (1.35 if r.random() < .10 else 1); lum = np.where(on, t * (.70 + .30 * q), lum); top = np.where(on, v, top); a = np.maximum(a, q)
        und = np.exp(-((x - .5) / .31) ** 6) * (1 - smooth(.50, .80, y)) * smooth(.08, .30, y) * (k < 3); lum = np.where(top < 0, .42, lum); C.append(lum); G.append(np.maximum(top, 0)); A.append(np.clip(np.maximum(a * 1.4, und), 0, 1))
    L, G, A = np.hstack(C), np.hstack(G), np.hstack(A); L = L * (.74 + .30 * smooth(0, .4, y) + .14 * smooth(.5, 1, y)); col = np.array([.232, .163, .124]) * L[..., None] ** 1.1; return np.clip(col, 0, 1), G * .00022, np.clip(.70 - .08 * (L - .8), .55, .85), A
class Rhea(Figure):
    def __init__(s):
        super().__init__('rhea', 'female', ('young', 'old', .12), 'caucasian', 'maxmuscle', 'averageweight', FACE, 1.85); s.eyes = np.array([s.J['eye.L'][0], s.J['eye.R'][0]])
    def ears(s):
        """which points of the body are ear"""
        if not hasattr(s, '_ear'):
            e = np.zeros(H.N, bool)
            for k in H.shapes('ear-wing-incr'): Q = np.zeros_like(H.P0); H._shape(Q, k, 1.); d = np.linalg.norm(Q[:H.N], axis=1); e |= d > .30 * d.max()
            s._ear = e
        return s._ear
    def hairline(s, P):
        """1 where hair grows, on the scalp"""
        m = s.eyes.mean(0); x = P[..., 0] - m[0]; X = np.abs(x); Y = P[..., 1] - m[1]; Z = P[..., 2] - m[2]; top = .061 - .0025 * np.cos(x / .012) * (X < .04) - .30 * np.clip(X - .035, 0, 1) - .9 * np.clip(X - .055, 0, 1)
        f = Z - top + np.clip(Y - .045, 0, .2) * 1.15; side = np.minimum(Y - np.interp(Z, [-.034, -.018, 0, .02, .045, .066], [.080, .066, .059, .050, .036, .020]), Z + .032); side = np.where(Z < .010, np.minimum(side, .079 - Y), side); f = np.maximum(f, np.where(X > .046, side, -1.))
        n = noise3(P.reshape(-1, 3), .008, 9, 2).reshape(P.shape[:-1]); return smooth(-.006, .012, f + .0035 * n) * (Z > -.066 - .010 * smooth(.03, 0, X))
    def head(s):
        hd = s.bones('head'); C = s.X[s.q].mean(1); n = s.J['neck01'][0]; keep = (hd[s.q].mean(1) > .5) | ((C[:, 2] > n[2] - .035) & (np.abs(C[:, 0]) < .11) & (s.bones('upperarm01.L', 'upperarm01.R')[s.q].mean(1) < .05)); o = s.skin('head', keep, skin_mat('skin_head', (2048, 2048), s, True), (2048, 2048))
        for n, x, r, al in (('eyes_high-poly', 'eyes_brown', .17, True), ('eyebrows_eyebrow001', 'eyebrows_eyebrow001', .75, True), ('eyelashes_eyelashes01', 'eyelashes_eyelashes01', .7, True), ('teeth_teeth_base', 'teeth_teeth_base', .3, False)):
            V, Q, uv, rf, pw = H.proxy(n, s.P); a = H.read(f'{H.A}textures/{x}.png'); z = n.split('_')[0]
            if z == 'eyes': a[..., :3] = eye(a[..., :3])
            if z == 'eyebrows': a[..., :3] = a[..., :3] * .30 + np.array([.045, .032, .024]); a[..., 3] = np.clip(a[..., 3] * 1.7, 0, 1)
            m = H.material(z, picture(z, a), r, alpha=al); p = H._mesh(z, s.to(V), Q, uv, [m]); H.bind(p, (s.w[rf] * np.abs(pw)[..., None]).sum(1), s.rig); s.parts.append(p)
    def hands(s):
        """the skin that shows: both hands, and her left arm from the sleeve down"""
        C = s.X[s.q].mean(1)
        for L in 'LR': a = s.bones(f'wrist.{L}' if L == 'R' else f'upperarm02.{L}')[s.q].mean(1) > .5; o = s.skin('hand_' + L, a, skin_mat('skin_hand_' + L, (1024, 1024), s), (1024, 1024))
    def hair(s):
        """every strand has its root in the skin. What grows in front lies over what grows further back, so it rises from the forehead by itself and nothing floats; swept back, tied low, a few strands come loose"""
        r = r_(4); m = s.eyes.mean(0); hl = s.hairline(s.X[:H.N]); hd = s.bones('head')[:H.N]; tie = s.J['head'][0] * [0, 1, 1] + [0, .098, .020]; far = lambda V: np.linalg.norm(V - tie, axis=-1); c = m + [0, .085, .02]; Eq = s.ears(); hl = np.where(Eq, 0, hl)
        # the dark ground under it: as good as on the skin
        k = (hl[s.q].min(1) > .5) & (hd[s.q].min(1) > .4); ids, inv = np.unique(s.q[k], return_inverse=True); inv = inv.reshape(-1, 4); V = s.X[ids].copy(); out = (V - c) / np.linalg.norm(V - c, axis=1, keepdims=True); e = np.sort(np.concatenate([inv[:, [0, 1]], inv[:, [1, 2]], inv[:, [2, 3]], inv[:, [3, 0]]]), 1); ue, n = np.unique(e, axis=0, return_counts=True); rim = V[np.unique(ue[(n == 1) & (ue[:, 0] != ue[:, 1])])]; ds = cKDTree(rim).query(V)[0]; V += out * (-.0012 + .0032 * smooth(.004, .040, ds))[:, None]
        col, hg, ro, al = strands_(); mat = painted('hair', col, hg, (1024 / .22, 300 / .012), ro, bump=.45, alpha=al); mat.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .05; mat.use_backface_culling = False
        F = [[int(a) for a in dict.fromkeys(f)] for f in inv.tolist()]; o = s.add('hair_cap', V, F, np.zeros((len(V), 2)) + .5, painted('hair_cap', np.ones((8, 8, 3)) * [.060, .043, .034], rough=np.full((8, 8), .95))); sd = o.modifiers.new('fine', 'SUBSURF'); sd.levels = 1; o.modifiers.move(1, 0); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='fine')
        Et = cKDTree(s.X[:H.N][Eq]); EX = s.X[:H.N][Eq]; sk = s.bvh
        def near(x):
            g, no, _, _ = sk.find_nearest(Vector(x)); g, no = np.array(g), np.array(no); return g, no
        # the skull without ears and hollows, only for finding the way: a smooth egg fitted from its middle outwards
        Z = s.X[:H.N][(hl > .3)]; D = Z - c; L = np.linalg.norm(D, axis=1); egg = cKDTree(D / L[:, None])
        def on(x): d = x - c; l = np.linalg.norm(d, axis=-1, keepdims=True); d = d / l; q, i = egg.query(d, 10); w = 1 / (q + .02) ** 2; return c + d * ((L[i] * w).sum(-1) / w.sum(-1))[..., None], d
        def ways(R, n=22, push=1.6):
            """all of them at once: from the roots over the head to the tie"""
            x, no = on(R); Q, nn = [x], [no]; v = 0; ln = far(x) * 1.18 + .01; st = (ln / (n - 1))[:, None]
            for j in range(n - 1):
                up = smooth(.0, .13, tie[1] - .03 - x[:, 1]) * (1 - .75 * smooth(.02, .075, np.abs(x[:, 0]))); g = tie + np.stack([0 * up, 0 * up, .30 * up], 1) - x; g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9; dx = x[:, 0] - .014; g[:, 0] += 1.75 * np.tanh(dx / .026) * smooth(.105, .025, x[:, 1] - m[1]) * smooth(.085, .045, np.abs(x[:, 0])) * smooth(m[2] + .030, m[2] + .055, x[:, 2]); de, ie = Et.query(x); aw = x - EX[ie]; aw /= np.linalg.norm(aw, axis=1, keepdims=True) + 1e-9; g = g + (aw + [0, 0, .8]) * (push * smooth(.026, .008, de) * (x[:, 2] > m[2] - .030))[:, None]; g -= no * (g * no).sum(1, keepdims=True); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9; v = g if j == 0 else v * .6 + g * .4; close = far(x) < .022
                y, n2 = on(x + v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-9) * st); x = np.where(close[:, None], x + (tie - x) * .3, y); no = np.where(close[:, None], no, n2); Q.append(x); nn.append(no)
            return ND.gaussian_filter1d(np.stack(Q, 1), 1.1, axis=1, mode='nearest'), ND.gaussian_filter1d(np.stack(nn, 1), 1.5, axis=1, mode='nearest')
        T = s.q[(hl[s.q].max(1) > .22) & (hd[s.q].min(1) > .3)]; A4 = s.X[T]; ar = np.linalg.norm(np.cross(A4[:, 2] - A4[:, 0], A4[:, 3] - A4[:, 1]), axis=1); ar /= ar.sum()
        def roots(n, a=.45, b=9., ear=9., mid=9.):
            R = np.zeros((0, 3))
            while len(R) < n:
                i = r.choice(len(T), n * 2, p=ar); f, g = r.random((2, n * 2)); Q = s.X[T[i]]; p = (Q[:, 0] * ((1 - f) * (1 - g))[:, None] + Q[:, 1] * (f * (1 - g))[:, None] + Q[:, 2] * (f * g)[:, None] + Q[:, 3] * ((1 - f) * g)[:, None]); h = s.hairline(p); R = np.concatenate([R, p[(h > a) & (h < b) & (Et.query(p)[0] > .003) & (Et.query(p)[0] < ear) & (np.hypot(p[:, 0] - .014, (p[:, 1] - m[1] - .03) * .6) < mid)]])
            return R[:n]
        gR = roots(170); gQ, gN = ways(gR); gt = cKDTree(gR); u = np.linspace(0, 1, 22); gw = np.cumsum(r.normal(0, 1, (170, 22, 2)), 1); gw = ND.gaussian_filter1d(gw - gw[:, :1], 3, axis=1) * .0012; gl = r.uniform(.6, 1.25, 170)
        P, N, W, K, T_ = [], [], [], [], []
        def grow(R, wid, kinds, clump, lift, stray=0., part=None, kind_=0, push=1.6, free=.0010):
            Q, no = ways(R, push=push); i = gt.query(R, 3)[1][np.arange(len(R)), r.integers(0, 2, len(R))]; ds = np.concatenate([np.zeros((len(R), 1)), np.cumsum(np.linalg.norm(np.diff(Q, axis=1), axis=2), 1)], 1); k = clump * smooth(.05, .55, u) * r.uniform(.6, 1.1, len(R))[:, None]; k = np.minimum(k, .96)[..., None]; Q = Q * (1 - k) + (gQ[i] + r.normal(0, .0022, (len(R), 1, 3))) * k; no = no * (1 - k) + gN[i] * k; no /= np.linalg.norm(no, axis=2, keepdims=True); t = np.gradient(Q, axis=1); t /= np.linalg.norm(t, axis=2, keepdims=True) + 1e-9; sd = np.cross(t, no)
            hi = (.0012 + .0105 * (1 - np.exp(-ds / .045)) * gl[i][:, None] * lift) * r.uniform(.55, 1.12, len(R))[:, None]; hi = hi * (1 - .5 * smooth(.75, 1, u)) - .0016 * smooth(.05, 0, u); low = .45 + .55 * smooth(-.02, .05, Q[..., 2] - m[2]); hi = hi * low
            ph = r.uniform(0, 6.28, (2, len(R), 1)); a = stray * np.sin(np.pi * np.minimum(u * 1.1, 1)); Q = Q + no * (hi + gw[i][..., 0] + a * np.abs(np.sin(u * 4 + ph[0])))[..., None] + sd * (gw[i][..., 1] * 1.6 + a * .8 * np.sin(u * 5 + ph[1]))[..., None]
            p0 = np.array([near(x)[0] for x in R]); n0 = np.array([near(x)[1] for x in R]); Q[:, 0] = p0 - n0 * .0012; Q[:, 1] = np.where((np.linalg.norm(Q[:, 1] - p0, axis=1) < .03)[:, None], Q[:, 1], (Q[:, 2] + p0) / 2)
            if part is not None: e = part[:, None] * u; J = e * 21; j0 = np.minimum(J.astype(int), 20); f = (J - j0)[..., None]; I = np.arange(len(R))[:, None]; Q = Q[I, j0] * (1 - f) + Q[I, j0 + 1] * f; no = no[I, j0] * (1 - f) + no[I, j0 + 1] * f
            de, ie = Et.query(Q); Q = Q + ((Q - EX[ie]) / (de[..., None] + 1e-6) * .5 + np.array([0, 0, .5]) + no * .5) * (np.clip(.0045 - de, 0, 1) * (de < .0045))[..., None]; Q[:, 1:] = ND.gaussian_filter1d(Q, .8, axis=1, mode='nearest')[:, 1:]; ok = (Et.query(Q[:, 2:18].reshape(-1, 3))[0].reshape(len(R), -1) > free).all(1)
            f = np.linspace(0, 21, 12); j0 = np.minimum(f.astype(int), 20); f = (f - j0)[None, :, None]; Q, no = (q[:, j0] * (1 - f) + q[:, j0 + 1] * f for q in (Q, no)); P.append(Q[ok]); N.append(no[ok]); W.append(wid[ok]); K.append(kinds[ok]); T_.append(np.full(ok.sum(), kind_))
        n = 520; grow(roots(n), r.uniform(.014, .020, n), r.integers(0, 2, n), .50, .55, .001)                                # the full ones underneath
        n = 170; grow(roots(n, .35, 9., .030), r.uniform(.009, .014, n), r.integers(0, 3, n), .35, .45); n = 260; grow(roots(n, .30, 9., .024), r.uniform(.007, .012, n), r.integers(0, 4, n), .10, .30, part=r.uniform(.25, .6, n), kind_=1, push=.35, free=0.)                       # close round the ear
        n = 1000; grow(roots(n, .60), r.uniform(.006, .011, n), r.integers(1, 5, n), .78, 1.35, .0022, kind_=2)                         # locks
        n = 420; grow(roots(n, .30, mid=.034), r.uniform(.005, .010, n), r.integers(1, 5, n), .45, 1.1, .0015, kind_=1)          # and enough of them at the parting
        n = 750; grow(roots(n, .10, .85), r.uniform(.004, .008, n), r.integers(2, 6, n), .55, .9, .0015, kind_=1)             # the edge: thin at the root, so no line is to be seen
        n = 420; grow(roots(n, .05, .60), r.uniform(.002, .005, n), r.integers(3, 6, n), .15, .30, .001, r.uniform(.10, .45, n), 1)
        n = 420; grow(roots(n, .5), r.uniform(.003, .006, n), r.integers(3, 6, n), .30, 1.55, .0065, r.uniform(.5, 1., n), 1)  # single hairs out of line
        P, N, W, K, T_ = map(np.concatenate, (P, N, W, K, T_))
        for e, co_, tp in ((T_ == 0, 3, ((0, .06), (.09, .45), (.20, 1), (.7, .9), (1, .45))), (T_ == 2, 2, ((0, .06), (.09, .45), (.20, 1), (.7, .9), (1, .45))), (T_ == 1, 2, ((0, .05), (.07, .35), (.22, 1), (.7, .9), (1, .35)))): V, F, U, No = locks(P[e], N[e], W[e], K[e], 6, .10, co_, tp); s.add('hair', V, F, U, mat, bone='head', nrm=No)
        # what has come loose: rooted at the hairline, out over the temple, down beside the face. Each a bundle of a few thin ones
        P, N, W, K = [], [], [], []
        def shell(p, d): c_ = np.array([0, m[1] + .085, min(p[2], m[2] + .070)]); v = p - c_; l = np.linalg.norm(v); v = v / l; h_ = sk.ray_cast(Vector(c_ + v * .3), Vector(-v), .3)[0]; return p if h_ is None else c_ + v * max(l, np.linalg.norm(np.array(h_) - c_) + d)
        def loose(pts, n_, wd, sp, kinds=(3, 4, 4, 5)):
            pts = m + np.array(pts); pts[0] = near(pts[0])[0]
            for i in range(n_):
                e = r.normal(0, 1, (len(pts), 3)) * np.linspace(.25, 1, len(pts))[:, None] ** 1.5 * sp; e[:, 1] *= .6; q = line(pts + e, 22); cut = r.uniform(.72, 1.) if i else 1.; q = np.stack([np.interp(np.linspace(0, cut, 22), np.linspace(0, 1, 22), q[:, a]) for a in range(3)], 1); q[0] = near(q[0])[0]; d = r.uniform(.002, .006) + .004 * abs(e[0, 0]) / sp; q = np.array([shell(p, d * min(1, j / 4)) for j, p in enumerate(q)]); q[1:] = ND.gaussian_filter1d(q, .9, axis=0, mode='nearest')[1:]; q[0] -= near(q[0])[1] * .001
                no = np.array([near(p)[1] for p in q]); no = ND.gaussian_filter1d(no, 2.5, axis=0, mode='nearest'); no /= np.linalg.norm(no, axis=1, keepdims=True); P.append(q); N.append(no); W.append(wd * r.uniform(.6, 1.2)); K.append(kinds[i % len(kinds)])
        loose([(-.018, .020, .066), (-.036, .000, .062), (-.056, .012, .036), (-.066, .026, .000), (-.068, .036, -.045), (-.060, .038, -.082)], 14, 0.0041, 0.0061)
        loose([(-.034, .024, .060), (-.050, .014, .050), (-.064, .026, .022), (-.071, .038, -.020), (-.074, .046, -.066)], 11, 0.0036, 0.0068)
        loose([(-.010, .016, .066), (-.020, -.006, .060), (-.040, .000, .040), (-.053, .012, .012), (-.058, .022, -.018)], 6, 0.0025, 0.0041, (4, 5, 5, 4))
        loose([(.022, .020, .066), (.040, .002, .060), (.060, .016, .032), (.070, .030, -.006), (.073, .040, -.055), (.066, .040, -.100)], 14, 0.0040, 0.0068)
        loose([(.040, .028, .056), (.056, .020, .044), (.069, .034, .010), (.077, .046, -.034), (.080, .050, -.080)], 9, 0.0033, 0.0081)
        loose([(.012, .016, .066), (.022, -.004, .058), (.030, -.004, .040), (.034, -.002, .026)], 4, 0.0022, 0.0041, (4, 5, 5))
        for sd, n_ in ((-1, 9), (1, 9)): loose([(sd * .060, .118, .018), (sd * .074, .124, -.022), (sd * .079, .118, -.060), (sd * .080, .110, -.105)], n_, .0060, .0065, (3, 4, 4, 5))
        V, F, U, No = locks(P, np.array(N), W, K, 6, .10, 3, ((0, .08), (.12, .45), (.30, 1), (.7, .85), (1, .35))); s.add('strands', V, F, U, mat, bone='head', nrm=No)
        s.tail(tie, mat, r)
    def tail(s, tie, mat, r):
        """bound low with a cord and otherwise left alone: uneven, over the back of her right shoulder, so that it is seen beside her neck from the front too"""
        P, N, W, K = [], [], [], []; o = tie + [-.004, .008, .002]; u = np.linspace(0, 1, 18); G_ = [(r.uniform(0, 6.28), r.uniform(.2, 1), r.uniform(.8, 1.15), r.uniform(0, 6.28)) for _ in range(16)]
        for i in range(330):
            g = G_[i % 16]; big = i < 190; a = g[0] + r.normal(0, .35); k = np.clip(g[1] + r.normal(0, .15), .05, 1.1); ln = (.200 if big else r.uniform(.09, .215)) * g[2] * r.uniform(.85, 1.06); w_ = r.uniform(.002, .007) * (1 if big else 2.); d = np.array([np.cos(a), .75 * np.sin(a), 0])
            sp = .0085 + .017 * np.sin(np.minimum(u * 2.6, 2.1)) + (.004 * u if big else .022 * u); q = o + np.stack([-.092 * u ** 1.05, .020 * np.sin(np.minimum(u * 5, 1.57)) - .010 * u, .010 * np.sin(np.minimum(u * 7, 3.14)) - ln * u ** 1.25], 1) + d * (sp * k)[:, None] + np.stack([w_ * u * np.sin(u * 5 + g[3]), .6 * w_ * u * np.sin(u * 4 + g[3]), 0 * u], 1); q[0] = o + d * .007; q[:, 1] = np.maximum(q[:, 1], np.interp(q[:, 2], [1.40, 1.55, 1.64, 1.70], [.112, .098, .074, .0])); P.append(q); N.append(np.tile(d + [-.1, .15, .1], (18, 1))); W.append(r.uniform(.008, .014) if big else r.uniform(.004, .008)); K.append(r.integers(0, 4) if big else r.integers(3, 6))
        V, F, U, No = locks(P, np.array(N), W, K, 6, .12, 3, ((0, .6), (.15, 1), (.7, .85), (1, .3))); hd = np.zeros(len(s.B)); hd[s.B.index('head')] = 1; bk = np.zeros(len(s.B)); bk[s.B.index('spine01')] = 1; k = smooth(tie[2] - .02, tie[2] - .20, V[:, 2])[:, None]; s.add('tail', V, F, U, mat, hd * (1 - k) + bk * k, nrm=No)
        G = []; q = np.linspace(0, 2 * np.pi, 21); T = np.array([-.35, .55, -.75]); T /= np.linalg.norm(T); X = np.cross(T, [0, 0, 1.]); X /= np.linalg.norm(X); Y = np.cross(T, X)
        for t in np.linspace(-.008, .008, 20): rr = .0135 + .0014 * np.abs(np.cos(t / .016 * np.pi * 4)); G.append(o + T * t + np.cos(q)[:, None] * X * rr + np.sin(q)[:, None] * Y * rr)
        I = np.arange(20 * 21).reshape(20, 21); F = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); s.add('cord', np.array(G).reshape(-1, 3), F, np.zeros((420, 2)) + .5, s.cordmat(), bone='head')
    def cordmat(s):
        if not hasattr(s, '_cm'): s._cm = H.material('cord', srgb((.36, .25, .16)), .85)
        return s._cm
class Dress:
    """what she wears: the kit of a Riftbreaker, one set. Dark quilted coat cut close, clay plates that match left and right, the same bronze, the same dark leather round every edge, the same woven border. Asked for by the owner: fitted, a uniform, nothing out of the lost and found"""
    def __init__(d, s):
        d.s = s; d.A = Atlas(s); d.M = []; arm = s.bones('upperarm01.L', 'upperarm01.R')[:H.N]; hd = s.bones('neck02')[:H.N]; q = s.q[(arm[s.q].max(1) < .45) & (hd[s.q].max(1) < .5)]; d.faces = lambda q: [[*dict.fromkeys(f)] for f in q.tolist()]; bv = BVHTree.FromPolygons(s.X[:H.N].tolist(), d.faces(q))
        z = np.linspace(1.545, .84, 72); ax = np.stack([0 * z, np.interp(z, [.84, .95, 1.1, 1.3, 1.5], [-.015, -.012, -.045, -.05, -.025]), z], 1); d.body = tube(bv, ax, np.array([0, -1., 0]), soft=(3.2, 2.0), arc=20); d.z0 = 1.545; d.tun = d.body.out(.0085, 1.2); d.U = d.tun.u[-1]
        d.solid = [(s.X[:H.N], d.faces(s.q))]
        for f in os.environ.get('WORN', 'trousers skirt tabard sash belts torso arms shoulders boots').split(): getattr(d, f)()
        d.metal()
    def v(d, z): return d.z0 - z
    def wt(d, P): return d.s.weigh(P, 12)
    def only(d, P, *b): w = np.zeros((len(P), len(d.s.B))); k = smooth(1.28, 1.44, P[..., 2]); w[:, d.s.B.index(b[0])] = 1 - k; w[:, d.s.B.index(b[1])] = k; return w
    def mix(d, P, L, k): w = np.zeros((len(P), len(d.s.B))); w[:, d.s.B.index(f'shoulder01.{L}')] = 1 - k; w[:, d.s.B.index(f'upperarm01.{L}')] = k; return w
    def legs(d, P):
        """hangs from the hips; lower down it goes a little with the leg that is nearer"""
        s = d.s; k = .62 * smooth(1.02, .70, P[:, 2]); l = smooth(-.07, .07, P[:, 0]); w = np.zeros((len(P), len(s.B))); w[:, s.B.index('spine05')] = 1 - k; w[:, s.B.index('upperleg01.L')] = k * l; w[:, s.B.index('upperleg01.R')] = k * (1 - l); return w
    # the same everywhere
    def key(d, c, at, size, turns, turn, lab=None, fill=None):
        """a square spiral of the Firstborn, cut in, dust in the cut"""
        X = (c.u - at[0]) * np.cos(turn) + (c.v - at[1]) * np.sin(turn); Y = -(c.u - at[0]) * np.sin(turn) + (c.v - at[1]) * np.cos(turn); fx = np.maximum(np.abs(X), np.abs(Y)); on = 1. if lab is None else (lab > 0).astype(float)
        if fill is not None: c.tint(np.asarray(fill), smooth(size * .585, size * .575, fx) * .9 * on * smooth(-2.2, -1.2, c.noise(.010, 45)))
        a = groove(c, spiral(c, at, size, turns, turn=turn), size / turns / 5.0, .0018) * on; f = groove(c, np.abs(fx - size * .60), size / turns / 6, .0014) * on; c.dark(.42, np.maximum(a, f))
    def buckle(d, ch, at, w, h, wt, off=.004, r=.0021):
        """a real one: a bronze frame, and the pin across"""
        a = np.linspace(0, 2 * np.pi, 28, endpoint=False); q = lambda t: np.sign(t) * np.abs(t) ** .45; u = at[0] + q(np.cos(a)) * w; v = at[1] + q(np.sin(a)) * h; P, N = ch.at(u, v); P = P + N * off; n = N.mean(0); V, F = rod(P, r, 8, True, up=n); d.M.append((V, F, wt(V))); u = np.linspace(at[0] - w * 1.02, at[0] + w * 1.08, 7); P, N = ch.at(u, np.full(7, at[1])); V, F = rod(P + N * (off + .0016), r * .72, 6, up=n); d.M.append((V, F, wt(V)))
    def metal(d):
        if not d.M: return
        m = H.material('bronze', srgb(BRONZE), .42); m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = .92; V, F, W, o = [], [], [], 0
        for a, f, w in d.M: V.append(a); F.append(f + o); W.append(w); o += len(a)
        d.s.add('bronze', np.concatenate(V), np.concatenate(F), np.zeros((o, 2)) + .5, m, np.concatenate(W))
    def strap(d, name, ch, box, wt, off, col=None, buckle=None, per=1700, back=0., seed=5):
        """a leather strap: straight, stitched, always the same leather"""
        p = Sheet(box, per, seed); p.h += .0034; leather(p, col or LEA, .003, .0045); p.age(.35, .45); d.A.put(name, p, ch, .006, off=off, wt=wt, keep=.7, back=back)
        if buckle is not None: d.buckle(ch, (buckle, (box[2] + box[3]) / 2), .0125, (box[3] - box[2]) / 2 + .0015, wt, off + .0052)
    def clay(d, c, L, seed, edge=None, **k):
        """fired clay in matching pieces: a clean bevel, a line cut along the edge, a few cracks"""
        lab = plates(c, [(p, u) for p, u, _ in L], **{**dict(gap=.0014, th=.011, bevel=.0030, wobble=.0002, rag=.0002, chip=.0030), **k}); of = lambda t: np.isin(lab, [i + 1 for i, l in enumerate(L) if l[2] == t]).astype(float); stone(c, of('i'), of('t')); cracks(c, 9, seed, .0009, .0012, .26); ln = smooth(.0013, .0006, np.abs(c.d - .0070)) * (lab > 0); c.h -= .0009 * ln; c.dark(.30, ln)
        if edge is not None: c.tint(edge, smooth(.0072, .0064, c.d) * (lab > 0) * .92)
        c.tint((.07, .06, .055), lab == 0); c.r = np.where(lab == 0, .95, c.r); return lab
    # cloth, from the skin outwards
    def trousers(d):
        """close-fitting, dark wool, a quilted pad on the knee; they go into the boots. One leg falls by itself, the other is its mirror image"""
        s, A = d.s, d.A; J = lambda n, k=0: s.J[f'{n}.L'][k]; q = s.q[s.bones('upperleg01.L')[:H.N][s.q].min(1) > .35]; F = d.faces(q); X = s.X[:H.N]; P = line([[.098, -.02, .965], J('upperleg02'), J('lowerleg01'), J('lowerleg02'), J('foot') + [0, 0, .03]], 110); c = tube(BVHTree.FromPolygons(X.tolist(), F), P, np.array([.22, -1., 0]), n=88, soft=(2, 1.5), arc=50, reach=.16)
        k = c.G[:, 0, 2] > .30; v = c.v[k]; G = c.G[k][:, :-1]; N = c.N[k][:, :-1]; C = np.linalg.norm(np.diff(c.G[k], axis=1), axis=2).sum(1); vk = float(v[np.argmin(np.linalg.norm(P[k] - J('lowerleg01'), axis=1))]); ez = np.interp(v, [0, vk - .10, vk, vk + .08, v[-1]], [.006, .008, .009, .012, .006]); vr = np.cumsum(np.diff(v, prepend=v[0]) * np.interp(v, [0, vk - .14, vk - .04, vk + .06, v[-1]], [1., 1.02, 1.12, 1.12, 1.14])); pin = np.zeros(G.shape[:2]); pin[:4] = 1; pin[-3:] = 1
        D = drape(G + N * ez[:, None, None], pipe(C + 2 * np.pi * ez * np.interp(v, [0, vk, v[-1]], [1., 1.15, 1.1]), vr, G.shape[1]), pin, [(X, F)], frames=45, closed=True, bend=.35, thick=.0025); D = np.concatenate([D, D[:, :1]], 1); u = c.u; U = u[-1]; left = Chart(D, u, vr); vk = float(np.interp(vk, v, vr)); d.leg = {'L': left, 'R': mirror(left)}
        for L in 'LR': g = d.leg[L].G[:, :-1]; d.solid.append((g.reshape(-1, 3), grid(*g.shape[:2], True)))
        for sd, L in ((1, 'L'), (-1, 'R')):
            p = Sheet((-U, U, 0, vr[-1]), 1250, 71 + sd); weave(p, WOOL, .0013); sm = np.abs(p.u - sd * U * .5); groove(p, sm, .0018, .0010); p.dark(.4, smooth(.002, 0, sm))
            for x in (.004,): st = (np.abs(sm - x) < .0005) & (np.sin(p.v * 2 * np.pi / .006) > -.3); p.tint((.40, .34, .25), st * .7)
            m = p.inside([(-.052, vk - .085), (.052, vk - .085), (.060, vk - .070), (.058, vk + .050), (.046, vk + .064), (-.046, vk + .064), (-.058, vk + .050), (-.060, vk - .070)]); e = sdf(m, p.per); k = smooth(-.0004, .0006, e); p.tint(np.array(LEA) * .95 * (1 + .06 * p.noise(.02, 5))[..., None], k); y = (p.v - vk) / .0215; f = np.abs(y - np.floor(y) - .5) * 2; p.h += k * (.0014 + .0026 * np.sqrt(np.clip(1 - f ** 3, 0, 1)) * smooth(.004, .010, e)); p.dark(.4, k * smooth(.86, 1, f) * smooth(.004, .010, e)); st = (np.abs(e - .0035) < .0006) & (np.sin((p.u + p.v) * 2 * np.pi / .006) > -.3); p.tint((.46, .39, .28), st * .8); p.r = np.where(m, .68, p.r); p.tint((.36, .30, .23), .20 * smooth(.45, .66, p.v) + .22 * k * smooth(.045, 0, np.hypot(p.u, p.v - vk)))
            A.put('trousers', p, d.leg[L], .0085, wt=lambda P, u, v: s.weigh(P, 12), keep=.55, soft=.003, fold=.6)
    def skirt(d):
        """the coat below the belt: two halves that hang close, open in front, behind and at the hips, every edge bound in leather"""
        s, A = d.s, d.A; top = d.v(1.10); hem = .352; d.sk = sk = hang(d.tun, top, .60, .20, .003, .018); U = d.U; u = np.linspace(.0, U, 58); v = np.linspace(0, .37, 48); G = sk.at(*np.meshgrid(u, v))[0]; G[:, 0, 0] = 0; G[:, -1, 0] = 0; pin = np.zeros(G.shape[:2]); pin[:3] = 1; pin[:, 0] = np.maximum(pin[:, 0], .25); pin[:, -1] = np.maximum(pin[:, -1], .25)
        D = drape(G, flat(u - U / 2, v, lambda v: 1 + .55 * v), pin, d.solid[:1] + d.solid[1:2], frames=40, bend=12., stiff=25., mass=.6, thick=.004, self_=False); left = Chart(D, u, v); d.half = {'L': left, 'R': mirror(left)}; [d.solid.append((c.G.reshape(-1, 3), grid(*c.G.shape[:2], False))) for c in d.half.values()]
        for sd, L in ((1, 'L'), (-1, 'R')):
            for i, (a, b) in enumerate(((.004, U * .53), (U * .54, U - .004))):
                a, b = sorted((a * sd, b * sd)); p = Sheet((a, b, 0, .37), 1250, 51 + i); quilt(p, CHAR); x = np.abs(p.u - (a + b) / 2); w = (b - a) / 2; r = .030; h = hem + .010 * (x / w) ** 2; q = np.minimum(w - .001 - x, h - p.v); cx, cy = np.maximum(x - (w - .001 - r), 0), np.maximum(p.v - (h - r), 0); q = np.where((cx > 0) & (cy > 0), r - np.hypot(cx, cy), q); p.on = q > 0; e = np.where(p.v < .03, np.minimum(w - .001 - x, 9), q); soil(p, q); bind(p, e, .0085, LEA); A.put('skirt', p, d.half[L], .009, wt=lambda P, u, v: d.legs(P), keep=.6, back=.006, fold=.5)
    def tabard(d):
        """red, with the woven border of the ruins: one in front, a shorter one behind"""
        A = d.A; U = d.U; two = Chart(np.concatenate([d.sk.G[:, :-1], d.sk.G], 1), np.concatenate([d.sk.u[:-1], d.sk.u + 2 * U]), d.sk.v)
        for mid, w, ln, sd in ((0., .098, .50, 61), (U, .105, .40, 62)):
            # it hangs straight down over the coat, in soft folds that open towards the hem
            u = np.linspace(-w, w, 46); v = np.linspace(0, ln, 64); G, N = two.at(*np.meshgrid(u + mid, np.minimum(v, .24))); t = G[-1] - G[np.searchsorted(v, .16)]; t = ND.gaussian_filter1d(t, 6, axis=0, mode='nearest'); t = t.mean(0) * .6 + t * .4; t /= np.linalg.norm(t, axis=1, keepdims=True); G = G + np.maximum(v - .24, 0)[:, None, None] * (t * .25 + [0, 0, -.75])[None]; G = np.stack([ND.gaussian_filter(G[..., k], (3, 5), mode='nearest') for k in range(3)], -1); k = smooth(.02, ln, v)[:, None]; q = u[None] / w
            f = np.sin(q * 7.2 + .5 + .5 * k) * .55 + np.sin(q * 12.5 + 1.9 - .9 * k) * .30 + .15 * np.sin(q * 3.1 - 1.); G = G + N.mean((0, 1)) * (.0145 + .021 * k * f)[..., None]; G[..., 0] += .012 * k * np.sin(v[:, None] * 6); ch = Chart(G, u, v)
            p = Sheet((-w, w, 0, ln), 1500, sd); weave(p, RUST, .0013, .035); tip = ln - .012 - .062 * np.abs(p.u) / w; e = np.minimum(w - .001 - np.abs(p.u), (tip - p.v) * .86); p.on = e > .0004 * p.noise(.004, 3, 2); low = p.v > ln - .075 - .062 * np.abs(p.u) / w * 0; side = (w - .001 - np.abs(p.u)) < (tip - p.v) * .86; hi = .020; meander(p, (e - .0075) / hi, np.where(side, p.v, p.u + .5), hi, (.50, .43, .33), np.array(RUST) * .62)
            for q0 in (.0060, .0290): k = smooth(.0011, .0006, np.abs(e - q0)); p.tint(TEAL * .72, k * .9); p.h += .0004 * k
            soil(p, tip - p.v); soil(p, tip - p.v - .03, .05 * smooth(.2, 1.6, p.noise(.035, 97, 3))); p.dark(.35, smooth(.05, 0, p.v)); d.key(p, (0, ln - .135), .052, 3, np.pi / 4, None) if 0 else None; q = spiral(p, (0, ln - .150), .062, 3); k = smooth(.0032, .0024, q); p.tint((.50, .43, .33), k * .92); p.h += .0005 * k; st = np.sin(p.v * 2 * np.pi / .0022); p.c *= (1 + .10 * k * st)[..., None]
            A.put('tabard', p, ch, .0075, wt=lambda P, u, v: d.legs(P), keep=.7, back=.0022, fold=.9, soft=.0028)
    def sash(d):
        """a length of the same red, wound tight under the belt: pressed together it lies in folds"""
        A = d.A; U = d.U; z1, z0 = 1.182, 1.086; H_ = z1 - z0; ch = d.ex_().out(.0025, 1.5); p = Sheet((-U, U, 0, H_), 1700, 21); weave(p, RUST, .0013, .035)
        # wound three times round, a little askew: each turn lies over the one below, and is itself gathered
        y = p.v / H_; turn = p.u / U; X = y * 3.0 + .42 * np.sin(turn * np.pi + .6) + .22 * np.sin(turn * 2 * np.pi - 1.) + .10 * p.noise(.09, 5, 2); f = X - np.floor(X); big = f ** .7 * smooth(1., .90, f); i = np.floor(X); Y = X * 3.4 + .5 * np.sin(turn * 3 * np.pi + i * 2.1) + .35 * p.noise(.05, 6, 2); g = Y - np.floor(Y); fine = np.sin(np.pi * g) ** 1.4
        en = smooth(0, .008, p.v) * smooth(0, .008, H_ - p.v); p.h += (.0030 + .0062 * big + .0022 * fine) * (.35 + .65 * en); p.dark(.60, smooth(.90, 1., f)); p.dark(.45, smooth(.16, 0, f)); p.dark(.30, 1 - smooth(0, .45, fine)); p.light(.10, big * fine, (.62, .26, .20))
        A.put('sash', p, Chart(ch.G, ch.u, ch.v - d.v(z1)), .0045, wt=lambda P, u, v: d.s.weigh(P, 10, ('spine05', 'spine04', 'spine03')), keep=.6, soft=.0016, back=.003)
    def ex_(d):
        if not hasattr(d, 'ex'): sk = getattr(d, 'sk', None) or hang(d.tun, d.v(1.10), .60, .20, .003, .018); k = d.tun.v < d.v(1.105); d.ex = Chart(np.concatenate([d.tun.G[k], sk.G[1:]]), d.tun.u, np.concatenate([d.tun.v[k], d.v(1.10) + sk.v[1:]]))
        return d.ex
    def belts(d):
        """one broad belt; on each hip the same pouch, before each the same sheath"""
        s, A = d.s, d.A; U = d.U; w = lambda P: s.weigh(P, 10, ('spine05', 'spine04', 'spine03')); ch = ring(d.ex_().out(0, 2.), -U, U, lambda u: d.v(1.094) + .007 * np.cos(u / U * np.pi), .058); p = Sheet((-U, U, -.027, .027), 1700, 22); p.h += .0050; leather(p, LEA, .004, .0055); y = np.abs(np.abs(p.v) - .0125); g = groove(p, y, .0014, .0008); p.dark(.3, g)
        for x in np.arange(.060, .15, .020): e = np.hypot(p.u - x, p.v); p.h -= .003 * (e < .0024); p.dark(.8, e < .0024)
        for x in np.concatenate([np.arange(-.165, -U, -.055), np.arange(.185, U, .055)]): rivet(p, (x, 0), .0050, .0030)
        p.age(.35, .5); A.put('belt', p, ch, .006, off=.0165, wt=lambda P, u, v: w(P), keep=.6); d.buckle(ch, (0, 0), .030, .032, w, .0240, .0036)
        for x in (.040,): d.strap('keeper', ch, (x - .008, x + .008, -.030, .030), lambda P, u=0, v=0: w(P), .0205)
        for sd in (-1, 1): d.pouch(sd * .245, 1.052, .088, 25); d.sheath(sd * .150, 1.112, .235, sd, 91)
    def pouch(d, u, z, w, seed):
        """a leather box with a lid"""
        P, N = d.ex_().at(np.array([u]), np.array([d.v(z)])); P, N = P[0] + N[0] * .012, N[0] * [1, 1, .1]; N /= np.linalg.norm(N); X = np.cross([0, 0, 1.], N); X /= np.linalg.norm(X); Y = np.cross(N, X); Y = -Y if Y[2] > 0 else Y; h = w * 1.10; dp = .036; n = 33
        a, b = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n)); hgt = dp * np.sqrt(np.clip(1 - np.abs(a) ** 7, 0, 1)) * np.sqrt(np.clip(1 - np.abs(b) ** 7, 0, 1)); G = P + (a * w / 2)[..., None] * X + (b * h / 2)[..., None] * Y + hgt[..., None] * N
        if np.cross(G[17, 16] - G[16, 16], G[16, 17] - G[16, 16]) @ N < 0: G = G[:, ::-1]
        ch = Chart(G, np.linspace(-w * .72, w * .72, n), np.linspace(0, h * 1.35, n)); H_ = h * 1.35; p = Sheet((-w * .72, w * .72, 0, H_), 1700, seed); p.h += .001; leather(p, LEA, .002, 0); lid = p.v < H_ * .60 - .5 * np.maximum(np.abs(p.u) - w * .3, 0); dl = sdf(lid, p.per); p.h += .0032 * smooth(0, .002, dl); p.dark(.5, smooth(.004, 0, -dl) * (dl < 0)); st = (np.abs(dl - .0045) < .0006) & (np.sin((p.u + p.v) * 2 * np.pi / .006) > -.3); p.tint((.46, .39, .28), st * .8); tb = (np.abs(p.u) < .009) & (p.v < H_ * .74); dt = sdf(tb, p.per); p.h += .0028 * smooth(0, .0015, dt); p.dark(.25, smooth(.002, 0, np.abs(dt))); rivet(p, (0, H_ * .66), .0052); p.age(.35, .5); d.A.put('pouch', p, ch, .0055, keep=.6, wt=lambda P, u, v: d.legs(P) * .35 + d.s.weigh(P, 10, ('spine05',)) * .65)
    def sheath(d, u, z, ln, sd, seed):
        """a mason's tool in a leather sheath: only the grip looks out"""
        ex = d.ex_(); P, N = ex.at(np.array([u, u + sd * .022]), np.array([d.v(z), d.v(z - ln)])); a = P[0] + N[0] * .036; b = P[1] + N[1] * .036; t = (b - a) / np.linalg.norm(b - a); no = N[0] - t * (N[0] @ t); no /= np.linalg.norm(no); x = np.cross(no, t); L_ = np.linalg.norm(b - a); v = np.linspace(0, L_, 60); q = v / L_; gr = .36; hw = np.where(q < gr, .0098 + .0014 * np.sin(q / gr * 3.1) + .0022 * smooth(.05, .02, q), np.interp(q, [gr, gr + .03, .90, .97, 1], [.0165, .0170, .0125, .0085, .002])); hd = np.where(q < gr, .0090, np.interp(q, [gr, .9, 1], [.0085, .0070, .002])); hw[0] = hd[0] = .002; an = np.linspace(-np.pi, np.pi, 25); G = a + v[:, None, None] * t + (np.sin(an)[None, :] * hw[:, None])[..., None] * x + (np.cos(an)[None, :] * hd[:, None])[..., None] * no
        ch = Chart(G, an * .011, v); ch = ch if (ch.N[30, 12] @ no) > 0 else Chart(G[:, ::-1], an * .011, v); p = Sheet((an[0] * .011, an[-1] * .011, 0, L_), 1900, seed); leather(p, LEA, .003, 0); gm = p.v < L_ * gr; f = aniso(p.size, .0016 * 1900, .05 * 1900, seed, 3); p.c = np.where(gm[..., None], np.clip(np.array([.23, .145, .085]) * (1 + .16 * f)[..., None], 0, 1), p.c); p.h += .0002 * f * gm
        for y, r in ((L_ * gr - .004, .005), (.007, .007), (L_ * .955, .013)): k = np.abs(p.v - y) < r; p.tint(BRONZE, k); p.h += .0010 * k; p.m = np.where(k, .9, p.m); p.r = np.where(k, .42, p.r)
        p.age(.35, .5); d.A.put('sheath', p, ch, .0045, keep=.6, wt=lambda P, u, v: d.legs(P))
    # what is hard
    def torso(d):
        s, A = d.s, d.A; U = d.U; w = lambda P, u=0, v=0: d.wt(P); t = Sheet((-U, U, -.0, d.v(1.05)), 1250, 1); quilt(t, CHAR); A.put('tunic', t, d.tun, .009, wt=w, keep=.6)
        both = lambda P: P + [(-a, b) for a, b in P[::-1] if abs(a) > 1e-6]; other = lambda P: [(-a, b) for a, b in P]
        neck = [(.0, .096), (.040, .085), (.075, .057), (.104, .026), (.150, .030), (.150, .066), (.098, .090), (.048, .120), (.0, .136)]; chest = [(.0, .136), (.048, .120), (.098, .090), (.150, .066), (.157, .115), (.172, .160), (.158, .216), (.085, .234), (.0, .226)]; band = [(.0, .226), (.085, .234), (.158, .216), (.170, .258), (.085, .278), (.0, .268)]; rim = [(.0, .268), (.085, .278), (.170, .258), (.176, .306), (.158, .350), (.078, .328), (.0, .306)]; up = [(.172, .160), (.205, .180), (.250, .222), (.234, .268), (.170, .258), (.158, .216)]; low = [(.170, .258), (.234, .268), (.246, .310), (.222, .350), (.158, .350), (.176, .306)]
        c = Sheet((-.262, .262, .015, .385), 2300, 2); nk = both(neck); L = [(nk, .004, 'i'), (chest, .002, 't'), (other(chest), .002, 't'), (both(band), .0005, 'd'), (both(rim), .004, 'i'), (up, 0., 't'), (other(up), 0., 't'), (low, .001, 'i'), (other(low), .001, 'i')]; lab = d.clay(c, L, 4); dn = -sdf(poly([(a, b) for a, b in nk], c.size, c.box, c.per), c.per)
        for q in (.016, .024): g = groove(c, np.abs(dn - q) + 9 * (c.v < .10), .0018, .0014) * np.isin(lab, (2, 3)); c.dark(.4, g)   # two lines that follow the neck
        for x in (.222,): [rivet(c, (sg * x, y), .0052) for sg in (-1, 1) for y in (.232, .328)]
        [rivet(c, (sg * x, y), .0052) for sg in (-1, 1) for x, y in ((.122, .049), (.125, .318), (.030, .290))]; c.age(.5, .6); d.cu = d.tun.out(.0045, 2.2); hold = lambda P, u=0, v=0: d.only(P, 'spine02', 'spine01'); A.put('cuirass', c, d.cu, .0042, off=.001, keep=.45, wt=hold, soft=.0014, back=.009)
        b = Sheet((-.225, .225, .03, .36), 1800, 3); top = [(.0, .044), (.075, .038), (.150, .036), (.170, .150), (.085, .172), (.052, .100), (.0, .070)]; dia = [(.0, .070), (.052, .100), (.085, .172), (.052, .240), (.0, .268)]; low = [(.085, .172), (.170, .150), (.215, .200), (.212, .300), (.120, .338), (.0, .345), (.0, .268), (.052, .240)]
        L = [(top, .002, 't'), (other(top), .002, 't'), (both(dia), .005, 'i'), (low, .002, 'd'), (other(low), .002, 'd')]; lab = d.clay(b, L, 14); d.key(b, (0, .168), .078, 3, 0., lab); b.age(.5, .6); h = len(d.cu.u) // 2; G = np.concatenate([d.cu.G[:, h:-1], d.cu.G[:, :h + 1]], 1); ub = np.concatenate([d.cu.u[h:-1] - U, d.cu.u[:h + 1] + U]); A.put('backplate', b, Chart(G, ub, d.cu.v), .005, off=.001, keep=.45, wt=hold, back=.009, soft=.0014)
        for sd in (-1, 1):
            for y in (.232, .328): d.strap('side_strap', d.cu, (sd * .335 - .125, sd * .335 + .125, y - .012, y + .012), w, .001, buckle=sd * .318)
            q_, n_ = d.cu.at(np.array([sd * .118, sd * .124]), np.array([.072, .050])); b_, m_ = d.cu.at(np.array([sd * (U - .125), sd * (U - .118)]), np.array([.045, .080])); P = line([*(q_ + n_ * .0225), (sd * .112, -.06, 1.546), (sd * .108, .0, 1.548), *(b_ + m_ * .0225)], 40); ch = along(P, np.tile([sd * 1., 0, -.42], (40, 1)) / 1.085 * sd, .046); p = Sheet((-.021, .021, .0, ch.v[-1]), 1700, 6); p.h += .004; leather(p, LEA, .003, .005); rivet(p, (0, .020), .0055); p.age(.35, .5); A.put('shoulder_strap', p, ch, .006, keep=.7, back=.004, wt=lambda P, u, v: s.weigh(P, 6, ('spine01', 'clavicle.L', 'clavicle.R')))
        # the collar stands up, open a hand's breadth in front
        n = 73; th = np.linspace(-2.86, 2.86, n); rows = []
        for v_, (z, rx, ry, y) in zip((0, .4, .75, 1.), ((1.622, .076, .082, -.024), (1.598, .074, .079, -.019), (1.565, .077, .081, -.016), (1.520, .102, .096, -.024))): op = smooth(2.2, 2.86, np.abs(th)); rows.append(np.stack([np.sin(th) * rx * (1 + .06 * op * (1 - v_)), y + np.cos(th) * ry, z - .034 * op * (1 - v_) - .02 * op * v_ + 0 * th], 1))
        R = np.array(rows); G = np.stack([np.stack([np.interp(np.linspace(0, 1, 24), (0, .4, .75, 1.), R[:, j, k]) for k in range(3)], -1) for j in range(n)], 1); G = np.stack([ND.gaussian_filter1d(G[..., k], 1.5, axis=0, mode='nearest') for k in range(3)], -1)[:, ::-1]; ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(G[10], axis=0), axis=1))]); ch = Chart(G, ln - ln[-1] / 2, np.linspace(0, .112, 24)); p = Sheet((ch.u[0], ch.u[-1], 0, .112), 1600, 7); quilt(p, CHAR, .024, .0026); e = np.minimum(p.v, ch.u[-1] - np.abs(p.u)); bind(p, e, .0085, LEA); A.put('collar', p, ch, .006, keep=.6, back=.006, wt=lambda P, u, v: s.weigh(P, 6, ('spine01', 'neck01')), soft=.0015)
    def armc(d, L):
        if not hasattr(d, 'arm'): d.arm = {}
        if L in d.arm: return d.arm[L]
        s = d.s; sd = 1 if L == 'L' else -1; am = s.bones(f'upperarm01.{L}')[:H.N] - s.bones(f'finger1-1.{L}', *[f'finger{k}-2.{L}' for k in (2, 3, 4, 5)])[:H.N]; q = s.q[am[s.q].min(1) > .5]; bv = BVHTree.FromPolygons(s.X[:H.N].tolist(), d.faces(q)); J = lambda n, k=0: s.J[f'{n}.{L}'][k]; P = line([J('upperarm01') + [sd * -.01, 0, .02], J('upperarm02'), J('lowerarm01') * .97 + J('lowerarm02') * .03, J('lowerarm02'), J('wrist'), J('finger3-1') * .85 + J('wrist') * .15], 100); ch = tube(bv, P, np.array([sd * .6, 0, .8]), n=64, soft=(1.6, 1.4), arc=62, reach=.12); d.el = float(ch.v[np.argmin(np.linalg.norm(P - J('lowerarm01'), axis=1))]); d.wr = float(ch.v[np.argmin(np.linalg.norm(P - J('wrist'), axis=1))]); d.arm[L] = ch; return ch
    def arms(d):
        """left and right alike: a quilted sleeve to above the elbow, linen, a clay plate on the forearm, wrapped palms"""
        s, A = d.s, d.A
        for sd, L in ((1, 'L'), (-1, 'R')):
            ch = d.armc(L); el, wr, kn = d.el, d.wr, ch.v[-1]; U = ch.u[-1]; w = lambda P, u=0, v=0: s.weigh(P, 10); fore = lambda P, u=0, v=0: s.weigh(P, 6, (f'lowerarm01.{L}', f'lowerarm02.{L}'))
            e = el - .050; sl = ch.out(.0095, 2.); sl = Chart(sl.G + sl.N * (.004 * smooth(e - .05, e, sl.v))[:, None, None], sl.u, sl.v); p = Sheet((-U, U, 0, e + .001), 1250, 11 + (sd > 0)); quilt(p, CHAR, .026); bind(p, e - p.v, .0095, LEA); A.put('sleeve', p, sl, .008, wt=w, keep=.6, back=.005)
            p = Sheet((-U, U, e - .018, wr + .012), 1700, 12); bandage(p, LINEN, .030, .4 * sd, 1); p.age(.35, .15); A.put('linen', p, ch.out(.0030, 1.), .006, wt=w, keep=.55)
            g = Sheet((-.060, .060, el + .045, wr - .006), 2300, 13); y0, y1 = g.box[2:]; lab = d.clay(g, [([(-.030, y0 + .002), (.030, y0 + .002), (.054, y0 + .026), (.056, y0 + .080), (.042, y1 - .010), (.022, y1 - .002), (-.022, y1 - .002), (-.042, y1 - .010), (-.056, y0 + .080), (-.054, y0 + .026)], .002, 't')], 5, (.58, .51, .40), th=.008); d.key(g, (0, (y0 + y1) / 2 - .002), .040, 3, 0., lab); g.age(.5, .6); A.put('vambrace', g, ch.out(.0070, 2.5), .0040, keep=.5, bone=f'lowerarm02.{L}', back=.006, soft=.0012)
            G = ch.out(.0060, 1.2); G = Chart(G.G + G.N * (.0095 * smooth(.070, .052, np.abs(G.u)))[None, :, None], G.u, G.v)
            for y in (y0 + .030, y1 - .024): d.strap('vambrace_strap', G, (-U, U, y - .0095, y + .0095), fore, .001, buckle=sd * .064)
            p = Sheet((-U, U, wr - .004, kn), 1700, 19); bandage(p, np.array(LINEN) * .62, .020, .3 * sd, 3); p.age(.35, .2); A.put('palm', p, ch.out(.0022, .6), .005, wt=w, keep=.7)
    def shoulders(d):
        """the same plate on both sides, the right one half as large again: that is the side she turns to a blow"""
        s, A = d.s, d.A; T_ = (.46, .235, .155)
        for sd, L, prof, W0, D, n in ((-1, 'R', [(.084, 1.644), (.112, 1.634), (.180, 1.642), (.252, 1.622), (.308, 1.568), (.332, 1.472)], (.108, .146, .158, .152), .195, 3), (1, 'L', [(.094, 1.600), (.130, 1.598), (.190, 1.592), (.236, 1.560), (.264, 1.510), (.276, 1.450)], (.078, .104, .114, .110), .140, 2)):
            ch = dome(prof, W0, D, -.030, sd, spread_=1.20); W = ch.u[-1]; V = ch.v[-1]; c = Sheet((-W, W, 0, V), 2300, 31 + n); k = V * .60; r = .030; out = [(-W + r, .003), (W - r, .003), (W - .003, r), (W - .003, k - .006)]; L_ = [(out + [(W * .4, k + .010), (0, k + .014), (-W * .4, k + .010), (-W + .003, k - .006), (-W + .003, r)], .004, 'i'), ([(-W + .003, k - .006), (-W * .4, k + .010), (0, k + .014), (W * .4, k + .010), (W - .003, k - .006), (W - .008, V - .030), (W - .034, V - .006), (0, V - .002), (-W + .034, V - .006), (-W + .008, V - .030)], .001, 't')]
            lab = d.clay(c, L_, 34 + n, th=.015 if n == 3 else .012, bevel=.005); z = .070 if n == 3 else .048
            for x in (-W * .56, 0, W * .56): d.key(c, (x, k * .52), z, 3 if n == 3 else 2, 0., lab)
            if n == 3: d.key(c, (-W * .50, k + (V - k) * .54), .050, 2, 0., lab, fill=TEAL * .62); d.key(c, (W * .50, k + (V - k) * .54), .050, 2, 0., lab, fill=TEAL * .62)
            else: d.key(c, (0, k + (V - k) * .56), .036, 2, 0., lab, fill=TEAL * .62)
            for x in (-W + .020, W - .020): rivet(c, (x, k - .022), .0052)
            c.age(.5, .65); A.put('pauldron', c, ch, .0045, keep=.45, wt=lambda P, u, v: d.mix(P, L, v / V * .45), back=.012, soft=.0016)
            ac = d.armc(L).out(.0125, 2.5); hw = .150 if n == 3 else .128
            for i in range(n):
                v0 = .070 + i * .040; ln = .054; w = hw - .010 * i; G = ac.G + ac.N * (.006 + .013 * smooth(v0, v0 + ln, ac.v) + .0025 * (n - i))[:, None, None]; q = Sheet((-w, w, v0, v0 + ln), 2300, 41 + i + n * 3); lab = d.clay(q, [([(-w + .004, v0 + .002), (w - .004, v0 + .002), (w - .003, v0 + ln * .62), (w - .020, v0 + ln - .007), (0, v0 + ln - .001), (-w + .020, v0 + ln - .007), (-w + .003, v0 + ln * .62)], 0, 't')], 50 + i, (.58, .51, .40) if i < n - 1 else TEAL * .68, th=.0065, bevel=.0022)
                for y in (-w * .82, w * .82): rivet(q, (y, v0 + ln * .45), .0045)
                q.age(.5, .6); A.put('lame', q, Chart(G, ac.u, ac.v), .0045, keep=.5, bone=f'upperarm0{1 if i == 0 else 2}.{L}', back=.006, soft=.0012)
    def boots(d):
        """made for her: a stout foot with a sole and a toe cap, a shaft that fits the calf, and a clay plate before the shin, strapped like the one on the arm"""
        s, A = d.s, d.A; X = s.X[:H.N]
        lz = np.linspace(.40, .16, 13); xk = X[:, 0] > .05; sh = []
        for z in lz: a = X[np.nonzero(xk & (np.abs(X[:, 2] - z) < .06))[0]]; k = np.abs(a[:, 2] - z); a = a[k < max(.012, np.sort(k)[11])]; g = d.leg['L'].G.reshape(-1, 3) if hasattr(d, 'leg') else a; g = g[np.abs(g[:, 2] - z) < .012]; a = np.concatenate([a, g]) if len(g) else a; m = .0065; sh.append([(a[:, 0].min() + a[:, 0].max()) / 2, a[:, 1].min() - m, z, a[:, 1].max() + m, z, (a[:, 0].max() - a[:, 0].min()) / 2 + m])
        sh = np.array(sh); sh = np.stack([ND.gaussian_filter1d(sh[:, k], 1.4, mode='nearest') for k in range(6)], 1); ax = s.J['foot.L'][0]; cx, cy = ax[0], ax[1] + .008; e = sh[-1]
        F = [(-.056, .146, .046, .108, .0415), (-.058, .126, .056, .070, .0405), (-.062, .112, .058, .038, .0400), (-.070, .100, .045, .016, .0395), (-.082, .089, .010, .012, .0400), (-.100, .078, -.045, .012, .0430), (-.122, .069, -.095, .012, .0475), (-.146, .064, -.132, .012, .0495), (-.168, .060, -.160, .012, .0480), (-.186, .053, -.181, .013, .0420), (-.199, .043, -.196, .016, .0310), (-.206, .032, -.205, .022, .0140), (-.207, .028, -.207, .026, .002)]
        st = np.concatenate([sh, [[cx + .004 * min(i, 6) / 6, cy + a, b, cy + c, f, w] for i, (a, b, c, f, w) in enumerate(F)]]); T = line(st, 120); n = 72; an = np.linspace(-np.pi, np.pi, n + 1); G = np.zeros((120, n + 1, 3)); foot = smooth(.13, .08, (T[:, 2] + T[:, 4]) / 2)
        for i, (x, ty, tz, by, bz, w) in enumerate(T):
            t = np.array([ty, tz]); b = np.array([by, bz]); c = np.cos(an); p = np.where(c < 0, 1 - .52 * foot[i], 1.); cc = np.sign(c) * np.abs(c) ** p; sn = np.sign(np.sin(an)) * np.abs(np.sin(an)) ** (1 - .22 * foot[i]); m = (t + b) / 2 + (t - b) / 2 * cc[:, None]; G[i] = np.stack([x + sn * w * (1 - .10 * foot[i] * np.maximum(cc, 0)), m[:, 0], m[:, 1]], 1)
        v = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(G[:, n // 2], axis=0), axis=1))]); U = np.linalg.norm(np.diff(G[20], axis=0), axis=1).sum() / 2; left = Chart(G, an / np.pi * U, v); va = float(v[np.argmin(np.abs(G[:, n // 2, 2] - .128))]); vt = float(v[np.argmin(np.abs(G[:, n // 2, 1] - (cy - .150)))]); out = np.array([[x - w * 1.0, y] for x, y, w in [(q[0], (q[3] if q[4] < .03 else q[3]), q[5]) for q in T if q[4] < .030]]); 
        o1 = np.array([(q[0], q[3], q[5]) for q in T if q[4] < .035 or q[2] < .05]); o1 = np.concatenate([[[o1[0, 0], cy + .056, .016], [o1[0, 0], cy + .052, .029]], o1]); o1 = o1[np.argsort(-o1[:, 1])]; ol = np.concatenate([o1[:, :2] + np.stack([o1[:, 2], 0 * o1[:, 2]], 1), (o1[:, :2] - np.stack([o1[:, 2], 0 * o1[:, 2]], 1))[::-1]]); ol = np.concatenate([ol, ol[:1]]); L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ol, axis=0), axis=1))]); tt = np.linspace(0, L_[-1], 97); ol = np.stack([np.interp(tt, L_, ol[:, k]) for k in (0, 1)], 1)[:-1]; ol = np.stack([ND.gaussian_filter1d(ol[:, k], 1.6, mode='wrap') for k in (0, 1)], 1); nr = np.roll(ol, -1, 0) - np.roll(ol, 1, 0); nr = np.stack([-nr[:, 1], nr[:, 0]], 1); nr /= np.linalg.norm(nr, axis=1, keepdims=True); ce = ol.mean(0); nr = nr if ((ol - ce) * nr).sum(1).mean() > 0 else -nr
        pr = [(-.012, .0215), (.0035, .0215), (.0050, .0195), (.0050, .013), (.0035, .012), (.0045, .010), (.0045, .001), (.0025, .0), (-.03, .0)]; S_ = np.array([np.concatenate([ol + nr * a, np.full((96, 1), b)], 1) for a, b in pr]); S_ = np.concatenate([S_, S_[:, :1]], 1); vs = np.concatenate([[0], np.cumsum([np.hypot(a2 - a1, b2 - b1) for (a1, b1), (a2, b2) in zip(pr[:-1], pr[1:])])]); so = Chart(S_, tt - tt[-1] / 2, vs); so = so if (so.N[3] * np.concatenate([nr, nr[:1]])[:, [0, 1, 1]] * [1, 1, 0]).sum(1).mean() > 0 else Chart(S_[:, ::-1], so.u, vs)
        for sd, L in ((1, 'L'), (-1, 'R')):
            ch = left if sd > 0 else mirror(left); w = lambda P, u=0, v=0: s.weigh(P, 6, (f'lowerleg01.{L}', f'lowerleg02.{L}', f'foot.{L}')); p = Sheet((-U, U, 0, v[-1]), 1500, 80); D = np.array(LEA) * .92
            for k_, (y, a) in enumerate(((va - .052, .0016), (va - .030, .0026), (va - .008, .0030), (va + .014, .0022))): y_ = y + .010 * np.cos(p.u / U * np.pi) * (1 if k_ % 2 else -1) + .004 * p.noise(.05, k_, 2); p.h -= a * np.exp(-((p.v - y_) / .0045) ** 2) * smooth(U * .8, U * .4, np.abs(p.u)); p.h += a * .8 * np.exp(-((p.v - y_ - .010) / .006) ** 2) * smooth(U * .8, U * .4, np.abs(p.u))
            leather(p, D, .003, 0); cap = p.v - vt - .012 * (p.u / U * 2) ** 2; k = smooth(-.0004, .0006, cap); p.h += .0016 * k; p.tint(D * .82, k * .7); vam = np.minimum(p.v - va + .004, U * .60 - np.abs(p.u)); k2 = smooth(-.0004, .0006, vam); p.h += .0012 * k2
            for q in (cap, vam): stt = (np.abs(q - .0035) < .0006) & (np.sin((p.u + p.v) * 2 * np.pi / .006) > -.3); p.tint((.46, .39, .28), stt * .8); p.dark(.4, smooth(.0012, 0, np.abs(q)))
            bind(p, p.v, .012, np.array(LEA) * .8); p.tint((.36, .30, .23), .30 * smooth(va, vt, p.v) * smooth(-1., 1., p.noise(.03, 8, 3)) + .30 * smooth(U * .55, U * .9, np.abs(p.u)) * smooth(va - .02, va + .05, p.v)); p.age(.35, .45); A.put('boot', p, ch, .0065, wt=w, keep=.55, back=0.)
            p = Sheet((so.u[0], so.u[-1], 0, vs[-1]), 1500, 83); p.c[:] = np.array([.105, .080, .062]); p.c *= (1 + .10 * p.noise(.01, 1))[..., None]; stt = (np.abs(p.v - .0125) < .0008) & (np.sin(p.u * 2 * np.pi / .007) > -.2); p.tint((.46, .39, .28), stt * .8); p.tint((.36, .30, .23), .35 * smooth(.022, .032, p.v)); A.put('sole', p, so if sd > 0 else mirror(so), .0045, bone=f'foot.{L}', keep=.7)
            # the plate before the shin
            gv = Chart(ch.out(.0065, 1.5).G, ch.u, ch.v); y0, y1 = .012, va - .050; gw = .056; g = Sheet((-gw, gw, y0, y1), 2300, 85); lab = d.clay(g, [([(-.030, y0 + .010), (0, y0 + .002), (.030, y0 + .010), (gw - .004, y0 + .036), (gw - .006, y0 + .110), (.034, y1 - .012), (0, y1 - .002), (-.034, y1 - .012), (-gw + .006, y0 + .110), (-gw + .004, y0 + .036)], .002, 't')], 7, (.58, .51, .40), th=.008); d.key(g, (0, y0 + .066), .046, 3, 0., lab); g.age(.55, .6); shin = f'lowerleg02.{L}'; A.put('greave', g, gv, .0042, keep=.5, bone=f'lowerleg01.{L}', back=.006, soft=.0012); G2 = ch.out(.0060, 1.2); G2 = Chart(G2.G + G2.N * (.0100 * smooth(.066, .050, np.abs(G2.u)))[None, :, None], G2.u, G2.v)
            for y in (y0 + .034, y1 - .038): d.strap('greave_strap', G2, (-U, U, y - .0105, y + .0105), w, .001, buckle=sd * .066)
def eye(a):
    """amber-brown, darker round the edge, without the highlight that was painted in"""
    g = a.mean(2); sat = a.max(2) - a.min(2); on = ND.binary_fill_holes(ND.binary_closing((ND.gaussian_filter(sat, 2) > .16) | (g < .25), iterations=4)); on = ND.binary_opening(on, iterations=6); iris = ND.gaussian_filter(on.astype(float), 2); gl = ND.binary_dilation(on & (sat < .12) & (g > .5), iterations=5); gg = np.where(gl, np.median(g[on]) if on.any() else .3, g); gg = ND.gaussian_filter(gg, 1.); lo, hi = (np.percentile(gg[on], 4), np.percentile(gg[on], 97)) if on.any() else (0, 1); t = np.clip((gg - lo) / (hi - lo), 0, 1); return a * (1 - iris[..., None]) * .90 + iris[..., None] * (.02 + t[..., None] ** 1.1 * np.array([.40, .245, .12]))
def build():
    s = Rhea(); on = os.environ.get('ONLY', 'head hair hands dress').split()   # ONLY='head hair': the rest is left out, for trying things out
    for k in ('head', 'hair', 'hands'):
        if k in on: getattr(s, k)()
    if 'dress' in on: d = Dress(s); d.A.close()
    for o in s.parts + [o for o in bpy.data.objects if o.type == 'MESH']:
        k = {'head': .55, 'hand_L': .35, 'hand_R': .35, 'teeth': .2}.get(o.name.split('.')[0])
        if k and not o.get('few'): o['few'] = 1; m = o.modifiers.new('few', 'DECIMATE'); m.ratio = k; o.modifiers.move(len(o.modifiers) - 1, 0); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='few')
    P = [('clavicle.R', 'y', -4), ('upperarm01.R', 'y', -24), ('upperarm01.R', 'x', 6), ('lowerarm01.R', 'x', 6), ('lowerarm01.R', 'y', 4), ('upperarm01.L', 'y', 21), ('lowerarm01.L', 'y', 8), ('upperarm01.L', 'x', -4), ('lowerarm01.L', 'x', -4), ('upperleg01.R', 'y', -3), ('upperleg01.L', 'y', 2), ('upperleg01.L', 'x', -5), ('lowerleg01.L', 'x', 5), ('neck02', 'z', -6), ('head', 'z', -8), ('head', 'x', 3), ('spine03', 'z', 5)]
    for L, g in (('L', 1), ('R', -1)):
        for f in (2, 3, 4, 5):
            for j, a in ((1, 26), (2, 38), (3, 24)): P.append((f'finger{f}-{j}.{L}', 'curl', a + 3 * f))
    bpy.context.scene['pose'] = json.dumps(P); return s
