# Rhea Kestrel, the Riftbreaker, after the painting on the cover of the owner's Bible: 32, 6'1, quarry worker; broken temple ceramic over a quilted tunic
import os, json, numpy as np, bpy, human as H, figure as Fg
from figure import *
from wear import *
import wear as We
CHAR = (.150, .150, .158); RUST = (.315, .105, .082); LINEN = (.60, .52, .40); LEA = (.27, .165, .105); BRONZE = (.40, .30, .165); TEAL = np.array([.30, .52, .47])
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
            hz = s.hairline(P); hz = hz * (.72 - .30 * smooth(.6, .95, -N[..., 1])); c = c * (1 - hz[..., None]) + np.array([.085, .060, .046]) * hz[..., None]; ro += .1 * hz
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
    L, G, A = np.hstack(C), np.hstack(G), np.hstack(A); L = L * (.74 + .30 * smooth(0, .4, y) + .14 * smooth(.5, 1, y)); col = np.array([.262, .180, .130]) * L[..., None] ** 1.1; return np.clip(col, 0, 1), G * .00022, np.clip(.70 - .08 * (L - .8), .55, .85), A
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
        """swept back and loosely tied at the nape, as in the painting, then a braid. A dark cap, big locks over it, smaller ones over those, single hairs, and what has come loose round the face"""
        r = r_(4); m = s.eyes.mean(0); C = s.X[s.q].mean(1); hl = s.hairline(s.X[:H.N]); hd = s.bones('head')[:H.N]; tie = s.J['head'][0] * [0, 1, 1] + [0, .098, .020]; far = lambda V: np.linalg.norm(V - tie, axis=-1); c = m + [0, .085, .02]
        Eq = s.ears(); hl = np.where(Eq, 0, hl); s.earx = Eq; k = (hl[s.q].min(1) > .6) & (hd[s.q].min(1) > .4); ids, inv = np.unique(s.q[k], return_inverse=True); inv = inv.reshape(-1, 4); V = s.X[ids].copy(); out = (V - c) / np.linalg.norm(V - c, axis=1, keepdims=True)
        e = np.sort(np.concatenate([inv[:, [0, 1]], inv[:, [1, 2]], inv[:, [2, 3]], inv[:, [3, 0]]]), 1); ue, n = np.unique(e, axis=0, return_counts=True); rim = V[np.unique(ue[(n == 1) & (ue[:, 0] != ue[:, 1])])]; ds = cKDTree(rim).query(V)[0]; V += out * (-.0008 + .0062 * smooth(0, .055, ds) + .005 * smooth(.05, .12, V[:, 1] - m[1]) * smooth(-.02, .05, V[:, 2] - m[2]))[:, None]
        col, hg, ro, al = strands_(); mat = painted('hair', col, hg, (1024 / .22, 300 / .02), ro, bump=.55, alpha=al); mat.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .05; mat.use_backface_culling = False
        F = [[int(a) for a in dict.fromkeys(f)] for f in inv.tolist()]; o = s.add('hair_cap', V, F, np.zeros((len(V), 2)) + .5, painted('hair_cap', np.ones((8, 8, 3)) * [.080, .055, .041], rough=np.full((8, 8), .9))); sd = o.modifiers.new('fine', 'SUBSURF'); sd.levels = 1; o.modifiers.move(1, 0); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='fine')
        co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', co); V2 = co.reshape(-1, 3); cap = BVHTree.FromPolygons(V2.tolist(), [list(p.vertices) for p in o.data.polygons])
        def near(x): g, no, _, _ = cap.find_nearest(Vector(x)); g, no = np.array(g), np.array(no); return g, no if no @ (g - c) > 0 else -no
        def flow(x, steps=20, part=1., wob=0.):
            """from here to the tie, over the head"""
            x, no = near(x); Q, nn = [x], [no]; v = None; b0 = smooth(.0, .13, tie[1] - .03 - x[1]); step = max(far(x) * (1.22 + .28 * b0), .03) / (steps - 1) * part
            for j in range(steps - 1):
                up = smooth(.0, .13, tie[1] - .03 - x[1]) * (1 - .75 * smooth(.02, .075, abs(x[0]))); g = tie + [0, 0, .30 * up] - x; g /= np.linalg.norm(g); g = g + np.cross(no, g) * wob * np.cos(j / steps * 5); g -= no * (g @ no); g /= np.linalg.norm(g) + 1e-9; v = g if v is None else v * .55 + g * .45
                if far(x) < .018: x = x + (tie - x) * .25
                else: x, no = near(x + v / (np.linalg.norm(v) + 1e-9) * step)
                Q.append(x); nn.append(no)
            return ND.gaussian_filter1d(np.array(Q), 1., axis=0, mode='nearest'), ND.gaussian_filter1d(np.array(nn), 2., axis=0, mode='nearest')
        fr = rim[(rim[:, 1] < m[1] + .072) | (rim[:, 2] > m[2] + .03)]; fr = fr[fr[:, 1] < tie[1] - .02]; a = np.arctan2(fr[:, 0], fr[:, 2] - m[2] + .03); fr = fr[np.argsort(a)]; a = np.sort(a); front = np.stack([ND.gaussian_filter1d(np.interp(np.linspace(a[0], a[-1], 600), a, fr[:, k_]), 6, mode='nearest') for k_ in range(3)], 1)
        Et = cKDTree(s.X[:H.N][Eq]); inear = lambda V, g=0.: Et.query(V)[0] < .0030 + g; top = V2[(far(V2) > .045) & ~inear(V2, .006)]
        P, N, W, K, E_ = [], [], [], [], []; u = np.linspace(0, 1, 15)
        def lay(x, lift, wid, kind, rim_=False, part=1., wob=.1, wave=.003, behind=False):
            Q, nn = flow(x, 15, part, wob); t = np.gradient(Q, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; sd = np.cross(t, nn); ph = r.uniform(0, 6.28); f = r.uniform(4, 9); Q = Q + sd * (wave * np.sin(u * f + ph) * np.sin(np.pi * u))[:, None] + nn * (lift * np.interp(u, [0, .16, .75, 1], [.10 if rim_ else .4, 1, .9, .35]) * (1 + .25 * np.sin(u * f * 1.3 + ph)))[:, None]
            if rim_:   # it begins on the skin before the cap, each lock somewhere else, and rises: no line to be seen
                g0, n0, _, _ = s.bvh.find_nearest(Vector(Q[0] - t[1] * r.uniform(.000, .017))); g0, n0 = np.array(g0), np.array(n0); Q[0] = g0 - n0 * .0010; Q[1] = Q[1] * .6 + g0 * .4 + n0 * .0025
            if inear(Q[:-2]).any() or inear(Q[:3], .006).any() and not behind: return
            P.append(Q); N.append(nn); W.append(wid); K.append(kind); E_.append(rim_)
        bh = s.X[:H.N][(hl > .4) & (np.abs(s.X[:H.N][:, 0]) > .035) & (s.X[:H.N][:, 1] > m[1] + .112) & (s.X[:H.N][:, 2] < m[2] + .035)]
        for i in range(90): lay(bh[r.integers(len(bh))] + r.normal(0, .003, 3), r.uniform(.002, .006), r.uniform(.012, .020), r.integers(0, 4), i % 2 == 0, behind=True)
        side = V2[(np.abs(V2[:, 0]) > .040) & (V2[:, 2] < m[2] + .05) & ~inear(V2, .004)]
        for i in range(130): lay(top[r.integers(len(top))], r.uniform(.001, .005), r.uniform(.020, .032), r.integers(0, 3))
        for i in range(70): lay(side[r.integers(len(side))], r.uniform(.001, .005), r.uniform(.014, .024), r.integers(0, 3))
        for i in range(380): lay(front[r.integers(600)] + r.normal(0, .002, 3), r.uniform(.001, .006), r.uniform(.011, .022), r.integers(0, 4), True, wob=.20, wave=.005)
        rough_ = s.X[:H.N][(hl > .10) & (hl < .75) & (s.X[:H.N][:, 1] < m[1] + .085)]
        for i in range(170): lay(rough_[r.integers(len(rough_))] + r.normal(0, .003, 3), r.uniform(.001, .003), r.uniform(.009, .015), r.integers(3, 6), True, part=r.uniform(.35, .8), behind=True)   # short ones, so that it thins out instead of ending
        for i in range(200): lay(top[r.integers(len(top))], r.uniform(.003, .009), r.uniform(.012, .022), r.integers(1, 5), wob=.35, wave=.009, part=r.uniform(.7, 1.05))
        for i in range(150): lay(front[r.integers(600)] + r.normal(0, .003, 3), r.uniform(.003, .012), r.uniform(.009, .018), r.integers(3, 6), True, wob=.45, wave=.012, part=r.uniform(.4, 1.05))
        E_ = np.array(E_); P, N, W, K = np.array(P), np.array(N), np.array(W), np.array(K)
        for e, tp in ((~E_, ((0, .55), (.18, 1), (.65, .85), (1, .25))), (E_, ((0, .10), (.10, .45), (.30, 1), (.65, .85), (1, .25)))): V, F, U, No = locks(P[e], N[e], W[e], K[e], 6, .20, 3, tp); s.add('hair', V, F, U, mat, bone='head', nrm=No)   # a root at the edge of the face is thin, or one sees where the band begins
        # what has come loose: from a parting on top it arches over the forehead and falls beside the face, down to the jaw
        P, N, W, K = [], [], [], []; t = np.linspace(0, 1, 20)
        def out_(p, d): h_, no, _, _ = s.bvh.find_nearest(Vector(p)); h_, no = np.array(h_), np.array(no); e = (p - h_) @ no; return p + no * max(0, d - e)
        def shell(p, d):   # straight out from the middle of the head: the nearest skin would pull points together, and the strand gets kinks
            c_ = np.array([0, m[1] + .085, min(p[2], m[2] + .070)]); v = p - c_; l = np.linalg.norm(v); v = v / l; h_ = s.bvh.ray_cast(Vector(c_ + v * .3), Vector(-v), .3)[0]; return p if h_ is None else c_ + v * max(l, np.linalg.norm(np.array(h_) - c_) + d)
        def clear(q): d = r.uniform(.0035, .0055); q = np.array([shell(p, d) if j else p for j, p in enumerate(q)]); return np.concatenate([q[:1], np.array([shell(p, d * .9) for p in ND.gaussian_filter1d(q, .8, axis=0, mode='nearest')[1:]])])
        for sd in (-1, 1):
            for g_, (x0, y0, x1, zb, x2, ln, n_, wd) in enumerate(((.008, .048, .046, .040, .062, .095, 6, .012), (.010, .055, .058, .030, .070, .140, 9, .015), (.018, .062, .066, .020, .075, .165, 9, .015), (.030, .060, .072, .010, .078, .150, 8, .013), (.004, .040, .030, .046, .048, .075, 4, .010))):
                if g_ == 4 and sd > 0: x1 = .036
                j = r.uniform(.88, 1.14)
                for i in range(n_):
                    e = r.normal(0, 1, 6); a0 = near(m + [sd * (x0 + .004 * e[0]), y0 + .005 * e[1], .120])[0] + [0, 0, .003]; a1 = m + [sd * (x1 * .62 + .003 * e[0]), .006 + .004 * e[1], .078 + .004 * e[2]]; a2 = m + [sd * (x1 + .003 * e[2]), .004 + .55 * max(x1 - .045, 0) + .003 * e[3], zb]; a3 = m + [sd * (x2 + .004 * e[3]), .010 + .75 * max(x2 - .045, 0) + .005 * e[4], zb - ln * j * .55]; a4 = m + [sd * (x2 - .008 + .007 * e[4]), .006 + .75 * max(x2 - .045, 0) + .007 * e[5], zb - ln * j * (r.uniform(.85, 1.15) if g_ < 4 else r.uniform(.45, 1.5))]
                    q = line([a0, a1, a2, a3, a4], 20); q = clear(q); no = np.array([np.array(s.bvh.find_nearest(Vector(p))[1]) for p in q]); no = ND.gaussian_filter1d(no, 2, axis=0, mode='nearest'); no /= np.linalg.norm(no, axis=1, keepdims=True); P.append(q); N.append(no); W.append(wd * r.uniform(.7, 1.25)); K.append(3 if i == 0 and g_ < 4 else r.integers(3, 6) if i < 3 and g_ < 4 else r.integers(4, 6))
        for pts, n_, wd in (([(.012, .046, .100), (.004, .012, .074), (.020, .002, .048), (.040, .004, .022), (.056, .016, -.012), (.060, .024, -.040)], 6, .013), ([(-.006, .046, .100), (-.018, .010, .074), (-.036, .004, .046), (-.050, .010, .018), (-.060, .022, -.016)], 5, .012), ([(.004, .046, .100), (.010, .010, .076), (.012, .000, .052), (.022, -.002, .034)], 4, .009)):
            for i in range(n_):
                e = r.normal(0, 1, (len(pts), 3)) * np.linspace(.0015, .006, len(pts))[:, None]; q = line(m + np.array(pts) + e, 20); q[0] = near(q[0])[0]; q = clear(q); no = ND.gaussian_filter1d(np.array([np.array(s.bvh.find_nearest(Vector(p))[1]) for p in q]), 2, axis=0, mode='nearest'); no /= np.linalg.norm(no, axis=1, keepdims=True); P.append(q); N.append(no); W.append(wd * r.uniform(.7, 1.2)); K.append((3, 4, 4, 5, 4, 5)[i])
        for sd, n_ in ((-1, 30), (1, 18)):
            for i in range(n_):
                e = r.normal(0, 1, 9); ln = r.uniform(.6, 1.1); q = line(m + np.array([[sd * (.058 + .004 * e[0]), .124 + .008 * e[1], .022 + .010 * e[2]], [sd * (.074 + .004 * e[3]), .128 + .006 * e[4], -.020], [sd * (.084 + .006 * e[5]), .122 + .008 * e[6], -.020 - .055 * ln], [sd * (.088 + .010 * e[7]), .118 + .010 * e[8], -.020 - .115 * ln]]), 20); q[0] = near(q[0])[0]; q = np.array([out_(p, .004 + .010 * r.random() * 0 + .003 * abs(e[0])) if j else p for j, p in enumerate(q)]); q = ND.gaussian_filter1d(q, 1.2, axis=0, mode='nearest'); P.append(q); N.append(np.tile([sd * .8, .5, .1], (20, 1))); W.append(r.uniform(.009, .017)); K.append(r.integers(2, 6))
        V, F, U, No = locks(P, np.array(N), W, K, 6, .12, 3, ((0, .7), (.2, 1), (.6, .9), (1, .35))); s.add('strands', V, F, U, mat, bone='head', nrm=No)
        s.tail(tie, mat, r)
    def tail(s, tie, mat, r):
        """bound low with a cord and otherwise left alone: down her back, uneven, a little to her right"""
        P, N, W, K = [], [], [], []; o = tie + [0, .006, .004]
        for i in range(150):
            a = r.uniform(0, 6.28); d = np.array([np.cos(a), .75 * np.sin(a), 0]); k = r.uniform(.15, 1) ** .6; big = i < 80; ln = r.uniform(.17, .27) if big else r.uniform(.08, .24); w_ = r.uniform(.004, .012); ph = r.uniform(0, 6.28, 2); u = np.linspace(0, 1, 16)
            sp = .009 + .020 * np.sin(np.minimum(u * 2.4, 1.9)) + (.012 * u if big else .030 * u); c = o + np.stack([-.048 * u ** 1.2, .016 * np.sin(np.minimum(u * 5, 1.57)) + .010 * u, .006 * np.sin(np.minimum(u * 8, 3.14)) - ln * u ** 1.12], 1); q = c + d * (sp * k)[:, None] + np.stack([w_ * u * np.sin(u * 6 + ph[0]), w_ * u * np.sin(u * 5 + ph[1]) * .6, 0 * u], 1); q[0] = o + d * .008; q[:, 1] = np.maximum(q[:, 1], np.interp(q[:, 2], [1.40, 1.55, 1.64, 1.70], [.118, .102, .078, .0])); P.append(q); N.append(np.tile(d + [0, .15, .1], (16, 1))); W.append(r.uniform(.014, .024) if big else r.uniform(.008, .016)); K.append(r.integers(0, 4) if big else r.integers(3, 6))
        V, F, U, No = locks(P, np.array(N), W, K, 6, .15, 3, ((0, .6), (.15, 1), (.7, .85), (1, .3))); hd = np.zeros(len(s.B)); hd[s.B.index('head')] = 1; bk = np.zeros(len(s.B)); bk[s.B.index('spine01')] = 1; k = smooth(tie[2] - .02, tie[2] - .20, V[:, 2])[:, None]; s.add('tail', V, F, U, mat, hd * (1 - k) + bk * k, nrm=No)
        G = []; q = np.linspace(0, 2 * np.pi, 21); T = np.array([0, .55, -.83]); X = np.array([1., 0, 0]); Y = np.cross(T, X)
        for t in np.linspace(-.007, .007, 20): rr = .0150 + .0014 * np.abs(np.cos(t / .014 * np.pi * 3)); G.append(o + T * t + np.cos(q)[:, None] * X * rr + np.sin(q)[:, None] * Y * rr)
        I = np.arange(20 * 21).reshape(20, 21); F = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); s.add('cord', np.array(G).reshape(-1, 3), F, np.zeros((420, 2)) + .5, s.cordmat(), bone='head')
    def cordmat(s):
        if not hasattr(s, '_cm'): s._cm = H.material('cord', srgb((.36, .25, .16)), .85)
        return s._cm
class Dress:
    """what she wears, from the painting: measured there, a pixel is 1.38 mm"""
    def __init__(d, s):
        d.s = s; d.A = Atlas(s); arm = s.bones('upperarm01.L', 'upperarm01.R')[:H.N]; hd = s.bones('neck02')[:H.N]; q = s.q[(arm[s.q].max(1) < .45) & (hd[s.q].max(1) < .5)]; bv = BVHTree.FromPolygons(s.X[:H.N].tolist(), [[*dict.fromkeys(f)] for f in q.tolist()])
        z = np.linspace(1.545, .84, 72); ax = np.stack([0 * z, np.interp(z, [.84, .95, 1.1, 1.3, 1.5], [-.015, -.012, -.045, -.05, -.025]), z], 1); d.body = tube(bv, ax, np.array([0, -1., 0]), soft=(3.2, 2.0), arc=20); d.z0 = 1.545; d.tun = d.body.out(.012, 1.2)
        d.torso(); d.arms(); d.skirt(); d.belts(); d.trousers(); d.boots(); d.tool(-.120, 1.130, .235, .0085, False, .012, 91); d.tool(.115, 1.115, .215, .0115, True, .020, 92)
    def v(d, z): return d.z0 - z
    def torso(d):
        s, A = d.s, d.A; U = d.tun.u[-1]; w = lambda P, u, v: d.wt(P)
        t = Sheet((-U, U, -.0, d.v(1.05)), 1150, 1); quilt(t, CHAR, .034, .075, .0055); f = smooth(.006, .001, np.abs(t.u - .004)); t.h = t.h - .003 * f * (t.v > d.v(1.24)); 
        for y in np.arange(d.v(1.215), d.v(1.10), .022):   # laces down the middle
            for k in (-1, 1): q = np.abs((t.v - y) - k * (t.u - .004) * .7); on = (q < .0021) & (np.abs(t.u - .004) < .015); t.h += .0022 * on; t.tint((.36, .27, .18), on * .9)
        t.age(.55, .35); A.put('tunic', t, d.tun, .009, wt=w, keep=.6)
        # the cuirass: what is left of a temple wall
        c = Sheet((-.262, .262, .015, .385), 2300, 2); I, T, D = 'i', 't', 'd'
        L = [([(-.150, .030), (-.105, .028), (-.075, .062), (-.040, .090), (.0, .102), (.0, .137), (-.050, .122), (-.095, .088), (-.150, .066)], .004, I), ([(.150, .030), (.105, .028), (.075, .062), (.040, .090), (.0, .102), (.0, .137), (.048, .124), (.098, .092), (.150, .070)], .0045, I),
             ([(-.150, .066), (-.095, .088), (-.050, .122), (.0, .137), (.004, .176), (-.020, .222), (-.090, .236), (-.150, .216), (-.172, .160), (-.156, .115)], .002, T), ([(-.156, .150), (-.172, .160), (-.150, .216), (-.170, .262), (-.232, .270), (-.250, .225), (-.205, .180)], .0, T),
             ([(.150, .070), (.098, .092), (.048, .124), (.0, .137), (.004, .176), (-.012, .205), (.060, .222), (.150, .205), (.168, .150)], .003, I), ([(.168, .150), (.150, .205), (.156, .250), (.236, .262), (.250, .215), (.205, .172)], .0, I),
             ([(-.150, .216), (-.090, .236), (-.020, .222), (-.012, .205), (.060, .222), (.062, .262), (.0, .252), (-.080, .276), (-.170, .306), (-.178, .262)], .001, D), ([(.060, .222), (.150, .205), (.156, .250), (.150, .292), (.062, .262)], .0015, I),
             ([(-.232, .270), (-.170, .262), (-.170, .306), (-.150, .345), (-.222, .352), (-.246, .310)], .0, T), ([(-.170, .306), (-.080, .276), (.0, .252), (.0, .315), (-.070, .338), (-.150, .362), (-.156, .330)], .005, I), ([(.0, .252), (.062, .262), (.150, .292), (.172, .330), (.150, .362), (.072, .338), (.0, .315)], .005, I), ([(.156, .250), (.236, .262), (.246, .310), (.222, .352), (.172, .345), (.150, .292)], .0, T)]
        lab = plates(c, [(p, u) for p, u, k in L], gap=.0011, th=.012, bevel=.0032, wobble=.0012, rag=.0008); iv = np.isin(lab, [i + 1 for i, l in enumerate(L) if l[2] == I]).astype(float); te = np.isin(lab, [i + 1 for i, l in enumerate(L) if l[2] == T]).astype(float); r = r_(3)
        base = c.h.copy(); stone(c, iv, te); cracks(c, 13, 4, .0010, .0013, .42); cracks(c, 30, 8, .0005, .0005, .22); gapm = lab == 0; c.tint((.085, .07, .06), gapm); c.r = np.where(gapm, .95, c.r); e = smooth(.012, .0, np.abs(c.d - .010)) * (lab > 0)
        ln = smooth(.0014, .0006, np.abs(c.d - .0085)) * np.isin(lab, (1, 2, 10, 11)); c.h -= .0010 * ln; c.dark(.18, ln)   # a line cut along the ivory
        for p in ((-.222, .240), (.222, .235), (-.226, .330), (.226, .330), (-.122, .330), (.122, .330), (-.120, .050), (.120, .052)): rivet(c, p, .0058)
        c.age(.75, .8); d.cu = d.tun.out(.004, 2.2); A.put('cuirass', c, d.cu, .0042, off=.001, keep=.45, wt=lambda P, u, v: d.only(P, 'spine02', 'spine01'), soft=.0016, back=.010)
        # the back: simpler, larger pieces
        u0 = U; b = Sheet((-.225, .225, .03, .36), 1700, 3); L = [([(-.150, .035), (.0, .045), (.0, .170), (-.060, .185), (-.170, .160)], .002, T), ([(.0, .045), (.150, .035), (.172, .150), (.070, .190), (.0, .170)], .003, I), ([(-.170, .160), (-.060, .185), (-.030, .300), (-.120, .340), (-.215, .300), (-.215, .2)], .001, I), ([(-.060, .185), (.0, .170), (.070, .190), (.110, .260), (.030, .345), (-.030, .300)], .002, D), ([(.070, .190), (.172, .150), (.215, .2), (.215, .30), (.120, .340), (.030, .345), (.110, .260)], .002, T)]
        lab = plates(b, [(p, u) for p, u, k in L], gap=.0012, th=.012, bevel=.0032, wobble=.0012, rag=.0008); stone(b, np.isin(lab, (2, 3)).astype(float), np.isin(lab, (1, 5)).astype(float)); cracks(b, 13, 14, .001, .0013, .45); b.tint((.085, .07, .06), lab == 0); d.key(b, (.085, .105), .07, 3, 0., lab); b.age(.75, .8); G = np.concatenate([d.cu.G[:, len(d.cu.u) // 2:-1], d.cu.G[:, :len(d.cu.u) // 2 + 1]], 1); ub = np.concatenate([d.cu.u[len(d.cu.u) // 2:-1] - U, d.cu.u[:len(d.cu.u) // 2 + 1] + U]); A.put('backplate', b, Chart(G, ub, d.cu.v), .005, off=.001, keep=.45, wt=lambda P, u, v: d.only(P, 'spine02', 'spine01'), back=.010)
        # straps at the sides hold both
        for sd in (-1, 1):
            for y in (.245, .325): p = Sheet((sd * .335 - .125, sd * .335 + .125, y - .013, y + .013), 1700, 5); p.h += .003; leather(p, LEA, .003, .005); d.buckle(p, (sd * .300, y), .015, .012); p.age(.6, .6); A.put('strap', p, d.cu, .006, off=.001, keep=.7, wt=w)
        # over the shoulders, from back to front
        for sd in (-1, 1):
            P = line([(sd * .100, -.150, 1.470), (sd * .108, -.118, 1.515), (sd * .112, -.06, 1.543), (sd * .108, .0, 1.545), (sd * .100, .052, 1.505), (sd * .095, .078, 1.45)], 40); ch = along(P, np.tile([sd * 1., 0, -.42], (40, 1)) / 1.085 * sd, .046); p = Sheet((-.022, .022, .0, ch.v[-1]), 1700, 6); p.h += .004; leather(p, LEA, .003, .005); rivet(p, (0, .020), .006); p.age(.6, .6); A.put('shoulder_strap', p, ch, .006, off=.0, keep=.7, back=.004, only=('spine01', 'clavicle.L', 'clavicle.R'))
        # the collar stands open in front
        n = 73; th = np.linspace(-2.72, 2.72, n) ; nk = s.J['neck01'][0]; rows = []
        for v_, (z, rx, ry, y) in zip((0, .4, .75, 1.), ((1.628, .083, .090, -.028), (1.600, .079, .084, -.020), (1.565, .081, .084, -.016), (1.520, .104, .098, -.024))): op = smooth(1.9, 2.75, np.abs(th)); rows.append(np.stack([np.sin(th) * rx * (1 + .10 * op * (1 - v_)), y + np.cos(th) * ry * (1 - .02 * op), z - .055 * op * (1 - v_) - .02 * op * v_ + 0 * th], 1))
        R = np.array(rows); G = np.stack([np.stack([np.interp(np.linspace(0, 1, 24), (0, .4, .75, 1.), R[:, j, k]) for k in range(3)], -1) for j in range(n)], 1); G = np.stack([ND.gaussian_filter1d(G[..., k], 1.5, axis=0, mode='nearest') for k in range(3)], -1)[:, ::-1]; ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(G[10], axis=0), axis=1))]); ch = Chart(G, ln - ln[-1] / 2, np.linspace(0, .118, 24)); p = Sheet((ch.u[0], ch.u[-1], 0, .118), 1400, 7); quilt(p, CHAR, .024, .2, .0045); p.h += .003 * smooth(.007, .004, p.v) + .002 * smooth(.010, .006, np.abs(np.abs(p.u) - ch.u[-1])); p.age(.5, .5); A.put('collar', p, ch, .006, keep=.6, back=.007, only=('spine01', 'neck01'), soft=.0015)
    def wt(d, P): w = d.s.weigh(P, 12); return w
    def only(d, P, *b): w = np.zeros((len(P), len(d.s.B))); k = smooth(1.28, 1.44, P[..., 2]); w[:, d.s.B.index(b[0])] = 1 - k; w[:, d.s.B.index(b[1])] = k; return w
    def key(d, c, at, size, turns, turn, lab=None, col=None, fill=None):
        """a square spiral of the Firstborn, cut in, dust in the cut"""
        fx = np.maximum(np.abs((c.u - at[0]) * np.cos(turn) + (c.v - at[1]) * np.sin(turn)), np.abs(-(c.u - at[0]) * np.sin(turn) + (c.v - at[1]) * np.cos(turn)))
        if fill is not None: c.tint(np.asarray(fill), smooth(size * .585, size * .575, fx + .0015 * c.noise(.012, 44)) * .92 * smooth(-1.9, -.9, c.noise(.010, 45)) * (1 if lab is None else lab > 0))
        e = spiral(c, at, size, turns, turn=turn); a = groove(c, e, size / turns / 4.6, .0019); a = a * (lab > 0) if lab is not None else a; c.dark(.45, a)
        if col is not None: c.tint(col, a * .75)
        fx = np.maximum(np.abs((c.u - at[0]) * np.cos(turn) + (c.v - at[1]) * np.sin(turn)), np.abs(-(c.u - at[0]) * np.sin(turn) + (c.v - at[1]) * np.cos(turn))); f = groove(c, np.abs(fx - size * .60), size / turns / 5.5, .0016); c.dark(.4, f)
    def buckle(d, p, at, w, h):
        x, y = np.abs(p.u - at[0]), np.abs(p.v - at[1]); q = np.maximum(x - w, y - h); k = np.abs(q) < .0022; p.h = np.where(k, p.h + .0035 * np.sqrt(np.clip(1 - (q / .0022) ** 2, 0, 1)), p.h); pin = (y < .0013) & (x < w); p.h += .0025 * pin; k = k | pin; p.tint(BRONZE, k); p.m = np.where(k, .9, p.m); p.r = np.where(k, .40, p.r)
    def arms(d):
        s, A = d.s, d.A; d.arm = {}
        for sd, L in ((1, 'L'), (-1, 'R')):
            am = s.bones(f'upperarm01.{L}')[:H.N] - s.bones(f'finger1-1.{L}', *[f'finger{k}-2.{L}' for k in (2, 3, 4, 5)])[:H.N]; q = s.q[am[s.q].min(1) > .5]; bv = BVHTree.FromPolygons(s.X[:H.N].tolist(), [[*dict.fromkeys(f)] for f in q.tolist()]); J = lambda n, k=0: s.J[f'{n}.{L}'][k]
            P = line([J('upperarm01') + [sd * -.01, 0, .02], J('upperarm02'), J('lowerarm01') * .97 + J('lowerarm02') * .03, J('lowerarm02'), J('wrist'), J('finger3-1') * .85 + J('wrist') * .15], 100); ch = tube(bv, P, np.array([sd * .6, 0, .8]), n=64, soft=(1.6, 1.4), arc=62, reach=.12); d.arm[L] = ch; el = float(ch.v[np.argmin(np.linalg.norm(P - J('lowerarm01'), axis=1))]); wr = float(ch.v[np.argmin(np.linalg.norm(P - J('wrist'), axis=1))]); kn = ch.v[-1]; d.el, d.wr, d.kn = el, wr, kn; U = ch.u[-1]; w = lambda P, u, v: s.weigh(P, 10)
            # the short quilted sleeve
            sl = ch.out(.013, 2.); e = el - .055; G = sl.G + sl.N * (.010 * smooth(e - .09, e, sl.v))[:, None, None]; sl = Chart(G, sl.u, sl.v); p = Sheet((-U, U, -.0, e + .01), 1100, 11 + (sd > 0)); quilt(p, CHAR, .030, .06, .005); p.on = p.v < e + .004 * p.noise(.03, 5) - .0; p.h += .0025 * smooth(.010, .006, e - p.v); p.age(.55, .5); A.put('sleeve', p, sl, .008, wt=w, keep=.6, back=.006)
            if L == 'R':   # linen all the way, and a plate over the forearm
                p = Sheet((-U, U, e - .03, wr + .012), 1500, 12); bandage(p, LINEN, .036, .4, 1); p.age(.75, .3); A.put('linen', p, ch.out(.0035, 1.), .006, wt=w, keep=.55)
                g = Sheet((-.062, .062, el + .035, wr - .005), 2300, 13); y0, y1 = g.box[2:]; m = (y0 + y1) / 2; L_ = [([(-.050, y0 + .012), (-.012, y0 + .002), (.046, y0 + .008), (.058, m - .035), (.052, m + .004), (-.054, m + .012), (-.060, m - .04)], .002), ([(-.054, m + .012), (.052, m + .004), (.056, m + .05), (.040, y1 - .006), (-.010, y1 - .001), (-.044, y1 - .010), (-.052, m + .05)], .001)]
                lab = plates(g, L_, gap=.003, th=.010, bevel=.005); stone(g, np.zeros(g.size), (lab > 0).astype(float)); cracks(g, 26, 5, .0009, .0012, .5); g.tint((.085, .07, .06), lab == 0); d.key(g, (.0, m - .045), .040, 2, 0., lab); d.key(g, (.002, m + .052), .034, 2, 0., lab); g.age(.75, .9); A.put('vambrace', g, ch.out(.0075, 2.5), .0040, keep=.5, bone='lowerarm02.R', back=.007, soft=.0015)
                for y in (m - .012 - .045, m + .062): p = Sheet((-U, U, y - .012, y + .012), 1700, 15); p.h += .003; leather(p, LEA, .003, .0045); d.buckle(p, (.028, y), .012, .011); p.age(.6, .6); G = ch.out(.0065, 1.2); bump = .0135 * smooth(.072, .055, np.abs(G.u)); G = Chart(G.G + G.N * bump[None, :, None], G.u, G.v); A.put('vambrace_strap', p, G, .006, wt=lambda P, u, v: s.weigh(P, 6, ('lowerarm01.R', 'lowerarm02.R')), keep=.7)
            else:   # bare below the sleeve, then linen, and a leather guard with laces
                p = Sheet((-U, U, el + .085, wr + .012), 1500, 16); bandage(p, LINEN, .034, -.4, 2); p.age(.75, .3); A.put('linen', p, ch.out(.0030, 1.), .006, wt=w, keep=.55)
                g = Sheet((-.075, .075, el + .075, wr - .028), 1900, 17); g.on = sdf(np.abs(g.u) < .073 - .012 * np.abs(2 * (g.v - g.box[2]) / (g.box[3] - g.box[2]) - 1) ** 3, g.per) > .001; g.h += .004; leather(g, (.30, .18, .11), .004, .006); [groove(g, np.abs(g.v - y), .0016, .0009) for y in (g.box[2] + .03, g.box[3] - .03)]; g.age(.7, .7); A.put('guard', g, ch.out(.0070, 2.), .005, keep=.5, wt=lambda P, u, v: s.weigh(P, 6, ('lowerarm01.L', 'lowerarm02.L')), back=.004)
                for y in (el + .10, wr - .055): p = Sheet((-U, U, y - .010, y + .010), 1700, 18); p.h += .0028; leather(p, (.22, .135, .09), .003, 0); d.buckle(p, (.0, y), .010, .009); p.age(.6, .6); A.put('guard_strap', p, ch.out(.0105, 1.5), .006, wt=lambda P, u, v: s.weigh(P, 6, ('lowerarm01.L', 'lowerarm02.L')), keep=.7)
            p = Sheet((-U, U, wr - .004, kn), 1700, 19); bandage(p, (.33, .255, .185), .022, .3, 3); p.age(.7, .4); A.put('palm', p, ch.out(.0022, .6), .005, wt=w, keep=.7)
        d.shoulders()
    def shoulders(d):
        s, A = d.s, d.A
        # her right: a whole piece of wall
        pr = dome([(.082, 1.652), (.110, 1.640), (.180, 1.650), (.255, 1.632), (.316, 1.578), (.340, 1.470)], (.118, .158, .172, .168), .215, -.030, -1, spread_=1.22); W = pr.u[-1]; V = pr.v[-1]; c = Sheet((-W, W, 0, V), 2300, 31); k = V / 2
        L = [([(-W + .010, .034), (-.100, .004), (-.010, .012), (.070, .003), (W - .02, .026), (W - .004, .120), (.090, .150), (.030, .185), (-.050, .170), (-W + .012, .185)], .005), ([(-W + .012, .185), (-.050, .170), (.030, .185), (.010, V - .012), (-.060, V - .002), (-W + .022, V - .020)], .003), ([(W - .004, .120), (.090, .150), (.030, .185), (.010, V - .012), (.080, V - .004), (W - .016, V - .024)], .001)]
        lab = plates(c, L, gap=.0014, th=.022, bevel=.006, rag=.0014); stone(c, np.isin(lab, (1, 2)).astype(float), (lab == 3).astype(float)); rim = smooth(.0024, .0012, np.abs(c.d - .014)) * (lab > 0); c.h -= .0016 * rim; c.dark(.22, rim)
        T_ = (.50, .245, .160); d.key(c, (-.085, .080), .074, 3, .10, lab); d.key(c, (-.078, .222), .072, 2, .04, lab, fill=T_); d.key(c, (.035, .070), .058, 2, -.12, lab); d.key(c, (.095, .225), .066, 2, 0., lab, fill=TEAL * .85); d.key(c, (.120, .080), .050, 2, .1, lab); cracks(c, 11, 34, .0013, .0018, .45); c.tint((.085, .07, .06), lab == 0); c.age(.8, .95, .005); w = lambda P, u, v: d.mix(P, 'R', v / V * .45); A.put('pauldron', c, pr, .0045, keep=.45, wt=w, back=.016, soft=.0018)
        d.lames(-1, 'R', 3, .128, .070, .215, 1.475, 41); 
        # her left: smaller, so that the arm is free
        pl = dome([(.096, 1.590), (.145, 1.592), (.205, 1.570), (.250, 1.520), (.270, 1.458)], (.075, .096, .104, .100), .110, -.030, 1, spread_=1.15); W = pl.u[-1]; V = pl.v[-1]; c = Sheet((-W, W, 0, V), 2300, 32); L = [([(-W + .006, .02), (-.03, .004), (.04, .008), (W - .008, .024), (W - .004, .088), (.02, .100), (-W + .004, .092)], .003), ([(-W + .004, .092), (.02, .100), (W - .004, .088), (W - .012, V - .012), (.0, V - .002), (-W + .012, V - .012)], .001)]
        lab = plates(c, L, gap=.0013, th=.015, bevel=.005); stone(c, np.zeros(c.size), (lab > 0).astype(float)); ed = smooth(.013, .011, c.d) * (lab > 0); c.tint(np.array([.78, .70, .57]), ed * .9); d.key(c, (-.005, .052), .058, 2, .1, lab, TEAL); d.key(c, (.0, V - .040), .030, 2, 0., lab, TEAL * .9); cracks(c, 14, 35, .0010, .0014, .45); c.tint((.085, .07, .06), lab == 0); c.age(.75, .9); A.put('pauldron_left', c, pl, .0045, keep=.45, wt=lambda P, u, v: d.mix(P, 'L', v / V * .45), back=.012, soft=.0018); d.lames(1, 'L', 2, .098, .055, .205, 1.470, 45)
    def mix(d, P, L, k): w = np.zeros((len(P), len(d.s.B))); w[:, d.s.B.index(f'shoulder01.{L}')] = 1 - k; w[:, d.s.B.index(f'upperarm01.{L}')] = k; return w
    def lames(d, sd, L, n, W, D, x0, z0, seed):
        """strips under the big plate, down the arm: the edge of each in the green-blue of the ruins"""
        ch0 = d.arm[L].out(.014, 2.5); hw = .165 if sd < 0 else .135
        for i in range(n):
            v0 = .062 + i * .037; ln = .056; w = hw - .010 * i; G = ch0.G + ch0.N * (.012 + .019 * smooth(v0, v0 + ln, ch0.v) + .002 * (n - i))[:, None, None]; ch = Chart(G, ch0.u, ch0.v); q = Sheet((-w, w, v0, v0 + ln), 2100, seed + i); x = q.v - v0; V = ln; lab = plates(q, [([(-w + .006, v0 + .002), (w - .006, v0 + .002), (w - .003, v0 + ln * .55), (w - .016, v0 + ln - .010), (w * .5, v0 + ln - .003), (0, v0 + ln - .001), (-w * .5, v0 + ln - .003), (-w + .016, v0 + ln - .010), (-w + .003, v0 + ln * .55)], 0)], gap=.001, th=.009, bevel=.004); stone(q, np.zeros(q.size), (lab > 0).astype(float)); e = smooth(.0145, .013, q.d) * smooth(.45, .62, x / ln); q.tint(TEAL if (i + (sd > 0)) % 2 == 0 else np.array([.60, .52, .41]), e * .88 * smooth(-1.8, -.8, q.noise(.012, 4))); g = groove(q, np.abs(q.d - .0150), .0014, .0010) * smooth(.4, .6, x / ln); q.dark(.3, g); cracks(q, 16, seed + i + 50, .0010, .0013, .45)
            for y in (-w * .80, w * .80): rivet(q, (y, v0 + ln * .34), .0045)
            q.age(.75, .9); d.A.put('lame', q, ch, .0045, keep=.5, bone=f'upperarm0{1 if i == 0 else 2}.{L}', back=.008, soft=.0015)
    def skirt(d):
        s, A = d.s, d.A; top = d.v(1.10); d.sk = sk = hang(d.tun, top, .60, .16, .006, .030); U = sk.u[-1]; w = lambda P, u, v: d.legs(P)
        for (a, b, hem, sd) in ((-.262, .012, .372, 51), (.018, .285, .385, 52), (.292, 2 * U - .272, .350, 53)):   # quilted, three pieces with slits
            p = Sheet((a, b, 0, .40), 1150, sd); quilt(p, CHAR, .036, .085, .0055); x = (p.u - a) / (b - a) * 2 - 1; q = sdf((p.v < hem) & (np.abs(p.u - (a + b) / 2) < (b - a) / 2 - .001), p.per); rd = np.hypot(np.maximum(np.abs(p.u - (a + b) / 2) - (b - a) / 2 + .035, 0), np.maximum(p.v - hem + .035, 0)); p.on = (q > 0) & (rd < .035 + .0025 * p.noise(.015, 7)); e = sdf(p.on, p.per); p.h += .0022 * smooth(.010, .007, e) - .0015 * smooth(.0022, .0008, np.abs(e - .0105)) + .012 * smooth(0, .25, p.v) * p.noise(.09, 8, 2); p.age(.7, .5); G = sk.G; ch = Chart(np.concatenate([G[:, :-1], G], 1), np.concatenate([sk.u[:-1], sk.u + 2 * U]), sk.v); A.put('skirt', p, ch, .009, wt=w, keep=.6, back=.007)
        # torn rust cloth over it
        for i, (a, b, hem, off, sd, tear) in enumerate(((-.235, .085, .43, .014, 61, .11), (-.120, .035, .60, .024, 62, .10), (.36, .62, .45, .014, 63, .10), (-.42, -.21, .40, .018, 64, .09))):
            p = Sheet((a, b, 0, sk.v[-1]), 1150, sd); x = (p.u - a) / (b - a); r = r_(sd); n = 3.4 if b - a > .2 else 2; ph = r.uniform(0, 6.28, 3); wv = x * n * 2 * np.pi * (1 - .12 * p.v / .6) + 1.1 * np.sin(p.v * 7 + ph[0]) + .8 * p.noise(.12, 5, 2); f = .5 + .5 * np.sin(wv); f = f ** 1.6; amp = .002 + .020 * smooth(0, .34, p.v); p.h += .006 * ridge(aniso(p.size, .030 * p.per, .30 * p.per, sd + 5, 2, .25)) * smooth(0, .10, p.v); p.h += amp * f + .004 * p.noise(.10, 6, 2) * smooth(.05, .3, p.v) + .0009 * p.noise(.022, 9, 3); p.c = np.clip(np.asarray(RUST) * (1 + .13 * p.noise(.09, 1) + .16 * (f - .5) + .05 * p.noise(.003, 2, 2))[..., None], 0, 1); wv = np.sin(p.u * 2 * np.pi / .0021) * np.sin(p.v * 2 * np.pi / .0021); p.h += .00012 * wv; p.c *= (1 + .05 * wv)[..., None]; p.r[:] = .92
            sl = .05 * np.sin(x * 3.0 + ph[1]); e = hem + sl - tear * np.abs(noise((1, p.size[1]), .055 * p.per, sd, 4)[0])[None] * 1.0 - .022 * np.abs(noise((1, p.size[1]), .010 * p.per, sd + 1, 3)[0])[None]; hol = p.noise(.016, 14, 3) > 2.35 - 1.1 * smooth(.16, .0, e - p.v); p.on = (p.v < e) & (np.minimum(x, 1 - x) * (b - a) > .004 + .004 * p.noise(.02, 12)) & ~hol; p.on = ND.binary_opening(p.on, iterations=3); lb, nn = ND.label(p.on); p.on = lb == np.argmax(np.bincount(lb.ravel())[1:]) + 1; de = sdf(p.on, p.per); p.tint((.17, .075, .06), .6 * smooth(.012, 0, de)); p.tint((.40, .31, .22), .42 * smooth(.20, .02, e - p.v) * smooth(-.6, .8, p.noise(.03, 15))); p.age(.5, .25)
            A.put('cloth', p, Chart(np.concatenate([sk.G[:, :-1], sk.G], 1), np.concatenate([sk.u[:-1], sk.u + 2 * U]), sk.v), .0065, off=off, wt=w, keep=.5)
    def legs(d, P):
        """hangs from the hips; lower down it goes a little with the leg that is nearer"""
        s = d.s; k = .62 * smooth(1.02, .70, P[:, 2]); l = smooth(-.07, .07, P[:, 0]); w = np.zeros((len(P), len(s.B))); w[:, s.B.index('spine05')] = 1 - k; w[:, s.B.index('upperleg01.L')] = k * l; w[:, s.B.index('upperleg01.R')] = k * (1 - l); return w
    def belts(d):
        s, A = d.s, d.A; U = d.tun.u[-1]; w = lambda P, u, v: s.weigh(P, 10, ('spine05', 'spine04', 'spine03'))
        ex = Chart(np.concatenate([d.tun.G[d.tun.v < d.v(1.105)], d.sk.G[1:]]), d.tun.u, np.concatenate([d.tun.v[d.tun.v < d.v(1.105)], d.v(1.10) + d.sk.v[1:]])); d.ex = ex
        p = Sheet((-U, U, d.v(1.185), d.v(1.075)), 1300, 21); y = p.v - p.box[2]; q = y + .018 * np.sin(p.u * 5 + .5) + .010 * p.noise(.10, 1, 2); f = np.sin(q / .110 * 2 * np.pi * 3.2 + 1.2 * p.noise(.14, 2, 2)); g = .5 + .5 * f; p.h += .004 + .0075 * g ** .75 * smooth(0, .012, y) * smooth(0, .012, .11 - y) + .0008 * p.noise(.012, 3, 3); p.on = (y > .004 + .003 * p.noise(.05, 6)) ; p.c = np.clip(np.asarray(RUST) * (1 + .12 * p.noise(.08, 4) + .35 * (g - .5) + .05 * p.noise(.003, 5, 2))[..., None], 0, 1); p.r[:] = .92; p.age(.55, .3); A.put('sash', p, ex, .006, off=.003, wt=w, keep=.5)
        for i, (z, sl, ph, wd, off) in enumerate(((1.098, .004, .3, .040, .0125), (1.058, .040, .0, .036, .0190))):
            mid = lambda u, z=z, sl=sl, ph=ph: d.v(z) + sl * np.sin(u / U * np.pi + ph); ch = ring(ex.out(0, 1.5), -U, U, mid, wd + .004); p = Sheet((-U, U, -wd / 2, wd / 2), 1700, 22 + i); p.h += .0045; leather(p, LEA if i == 0 else (.24, .145, .095), .004, .0055)
            for x in np.arange(.05, .17, .020): e = np.hypot(p.u - x - .02, p.v); p.h -= .003 * (e < .0022); p.dark(.8, e < .0022)
            d.buckle(p, (.02 if i == 0 else -.05, 0), .019, wd / 2 + .001); p.age(.6, .7); A.put('belt', p, ch, .006, off=off, wt=w, keep=.6)
        # the end of the belt hangs down
        P, N = ex.at(np.full(30, -.030), np.linspace(d.v(1.10), d.v(.925), 30)); P = P + N * .034; P = np.stack([ND.gaussian_filter1d(P[:, k], 3, mode='nearest') for k in range(3)], 1); ch = along(P, np.tile([1., 0, 0], (30, 1)), .036); p = Sheet((-.018, .018, 0, ch.v[-1]), 1900, 24); p.h += .004; p.on = (p.v < ch.v[-1] - .004 - .6 * np.abs(p.u)); leather(p, LEA, .0035, .005); t = (ch.v[-1] - p.v - .6 * np.abs(p.u)) < .028; p.tint(BRONZE, t); p.m = np.where(t, .9, p.m); p.r = np.where(t, .42, p.r); p.h += .0012 * t; p.age(.6, .7); A.put('belt_end', p, ch, .005, wt=lambda P, u, v: d.legs(P), keep=.7, back=.004)
        for u, z, sz, sd in ((-.215, 1.035, .088, 25), (.225, 1.030, .092, 26)): d.pouch(u, z, sz, sd)
    def trousers(d):
        """wide work trousers, patched at the knee, pushed into the boots"""
        s, A = d.s, d.A
        for sd, L in ((1, 'L'), (-1, 'R')):
            lg = s.bones(f'upperleg01.{L}')[:H.N]; q = s.q[lg[s.q].min(1) > .35]; bv = BVHTree.FromPolygons(s.X[:H.N].tolist(), [[*dict.fromkeys(f)] for f in q.tolist()]); J = lambda n, k=0: s.J[f'{n}.{L}'][k]; P = line([[sd * .098, -.02, .965], J('upperleg02'), J('lowerleg01'), J('lowerleg02'), J('foot') + [0, 0, .03]], 110); ch = tube(bv, P, np.array([sd * .22, -1., 0]), n=72, soft=(3, 2), arc=50, reach=.16); U = ch.u[-1]; vk = float(ch.v[np.argmin(np.linalg.norm(P - J('lowerleg01'), axis=1))]); vb = float(np.interp(-.375, -P[:, 2], ch.v)); d.vb = vb
            ez = np.interp(ch.v, [0, .15, vk - .12, vk, vk + .06, vb - .055, vb - .01, vb + .03, vb + .06], [.008, .011, .026, .019, .026, .036, .026, .004, .002]); G = ch.G + ch.N * ez[:, None, None]; ch = Chart(np.stack([ND.gaussian_filter(G[..., k], (1.5, 0), mode='nearest') for k in range(3)], -1), ch.u, ch.v); p = Sheet((-U, U, .0, vb + .055), 1050, 71 + sd); k = p.per; sz = p.size
            low = smooth(vb - .17, vb - .05, p.v) * smooth(vb + .02, vb - .01, p.v); kn = np.exp(-((p.v - vk) / .075) ** 2); th = smooth(.02, .12, p.v) * smooth(vk - .02, vk - .10, p.v); back = smooth(.05, .16, np.abs(p.u))
            f1 = ridge(aniso(sz, .15 * k, .040 * k, 5 + sd, 2, .25)); f2 = ridge(aniso(sz, .13 * k, .030 * k, 9 + sd, 2, -.3)); f3 = ridge(aniso(sz, .05 * k, .22 * k, 13 + sd, 2, .0)); p.h += .0135 * low * f1 + .005 * low * f2 + kn * back * .010 * f2 + th * (.0075 * f3 + .004 * f1) + (1 - low) * smooth(vk, vk + .06, p.v) * .007 * (f1 + f3) * .7 + .0010 * p.noise(.012, 3, 3)
            seam = groove(p, np.abs(p.u - sd * .125 - .004 * np.sin(p.v * 9)), .002, .0012); wv = np.sin((p.u + p.v) * 2 * np.pi / .0024); p.h += .00010 * wv; p.c = np.clip(np.array([.285, .250, .185]) * (1 + .06 * p.noise(.09, 1) + .04 * p.noise(.012, 2, 3) + .05 * wv)[..., None], 0, 1); p.r[:] = .93
            r = r_(70 + sd); wq = lambda q, m_: poly(q, sz, p.box, k)
            for q, c in (([(-.058, vk - .062), (.050, vk - .070), (.064, vk + .010), (.052, vk + .062), (-.046, vk + .056), (-.066, vk - .004)], (.315, .275, .20)), ([(.02, vk - .19), (.075, vk - .20), (.082, vk - .150), (.028, vk - .142)], (.20, .175, .135))):
                m_ = p.inside([(a + sd * .004, b) for a, b in q], .003, .03, 3); e = sdf(m_, k); p.tint(np.array(c) * (1 + .10 * p.noise(.03, 6) + .05 * wv)[..., None], smooth(-.0002, .0008, e)); p.h += .0022 * smooth(0, .0015, e) + .0008 * smooth(.008, .003, np.abs(e - .003)); a = np.arctan2(p.v - vk, p.u); st = (np.sin((p.u - p.v) * 2 * np.pi / .0085) > .35) * (np.abs(e) < .0045); p.h += .0008 * st; p.tint((.50, .43, .30), st * .7)
            dust = smooth(vb - .30, vb, p.v) * smooth(-1., 1., p.noise(.05, 8)) * .55 + .45 * np.exp(-((p.v - vk) / .05) ** 2 - (p.u / .05) ** 2); p.tint((.40, .33, .24), dust * .40); p.age(.38, .30, .010); A.put('trousers', p, ch, .0085, wt=lambda P, u, v: s.weigh(P, 12), keep=.5, soft=.003)
    def boots(d):
        """the free boots of the pack, soft and dusty, with bands round the shaft"""
        s, A = d.s, d.A; V, T, F, FT, f = s.fit('rehmanpolanski_viking_boots'); a = picture_of(next(v for k, v in f.items() if k.endswith('.png')))[..., :3]; g = a.mean(2); lo = ND.gaussian_filter(g, 12); n = noise(g.shape, 60, 3); col = np.clip(a ** 1.05 * np.array([.86, .84, .86]) * (1 + .12 * n)[..., None], 0, 1); col = col * .72 + np.array([.36, .29, .21]) * .28 * (1 + .3 * n)[..., None]
        uv = T[np.concatenate([np.array(x) for x in FT])]; m = painted('boots', col, (g - lo) * .004 + .00025 * noise(g.shape, 5, 4, 3), 1024 / .45, np.clip(.80 - .25 * (g - lo), .5, .95)); k = smooth(.13, .24, V[:, 2]); g_ = smooth(.13, .07, V[:, 2])
        for sd, L in ((1, 'L'), (-1, 'R')):   # slimmer round the leg, a stouter foot
            q = V[:, 0] * sd > 0; ax = np.stack([np.interp(V[q][:, 2], [s.J[f'lowerleg02.{L}'][1][2], s.J[f'lowerleg01.{L}'][1][2], s.J[f'lowerleg01.{L}'][0][2]], [b[c] for b in (s.J[f'lowerleg02.{L}'][1], s.J[f'lowerleg01.{L}'][1], s.J[f'lowerleg01.{L}'][0])]) for c in (0, 1)], 1); W_ = V[q].copy(); W_[:, :2] = ax + (W_[:, :2] - ax) * (1 - .13 * k[q])[:, None]; W_[:, 0] += (W_[:, 0] - ax[:, 0]) * .13 * g_[q]; W_[:, 1] += (W_[:, 1] - ax[:, 1]) * .07 * g_[q]; V[q] = W_
        o = s.add('boots', V, F, uv, m, s.weigh(V, 6)); d.boot = V
        for sd, L in ((1, 'L'), (-1, 'R')):
            k = (V[:, 0] * sd > 0) & (V[:, 2] > .10); Vk = V; fs = [f_ for f_ in F if all(Vk[i, 0] * sd > 0 for i in f_)]; bv = BVHTree.FromPolygons(V.tolist(), [[*dict.fromkeys(f_)] for f_ in fs]); top = float(V[k][:, 2].max()); z = np.linspace(top + .004, .105, 60); c = np.array([[V[k & (np.abs(V[:, 2] - zz) < .02)][:, 0].mean(), (V[k & (np.abs(V[:, 2] - zz) < .02)][:, 1].min() + V[k & (np.abs(V[:, 2] - zz) < .02)][:, 1].max()) / 2, zz] for zz in np.clip(z, .105, top - .012)]); c[:, 2] = z; c = np.stack([ND.gaussian_filter1d(c[:, i], 3, mode='nearest') for i in range(3)], 1); ch = tube(bv, c, np.array([sd * .2, -1., 0]), n=64, soft=(1.5, 1.2), arc=30, reach=.14); U = ch.u[-1]; H_ = ch.v[-1]; w = lambda P, u, v: s.weigh(P, 6, (f'lowerleg01.{L}', f'lowerleg02.{L}', f'foot.{L}'))
            cf = Sheet((-U, U, .0, .075), 1300, 81 + sd); e = .062 + .008 * cf.noise(.05, 1, 2) ; cf.on = (cf.v < e) & (cf.v > .001); cf.h += .005 + .0035 * ridge(aniso(cf.size, .10 * 1300, .02 * 1300, 5, 2, .2)); leather(cf, (.30, .235, .165), .003, .006); cf.age(.8, .5); A.put('cuff', cf, ch.out(.006, 1.5), .007, wt=w, keep=.6, back=.005)
            wr = Sheet((-U, U, .070, H_ - .004), 1500, 84 + sd); on = np.zeros(wr.size, bool); hh = np.zeros(wr.size)
            for q0, sl, wd in ((.10, .10, .008), (.135, -.12, .008), (.170, .10, .008), (.200, -.09, .008), (.150, .02, .010)):
                y = q0 + sl * U * .55 * np.cos(wr.u / U * np.pi) * .5 + .003 * wr.noise(.06, int(q0 * 1000), 2); q = np.abs(wr.v - y); hh = np.maximum(hh, .0045 * np.sqrt(np.clip(1 - (q / wd) ** 2, 0, 1)) * (q < wd)); on |= q < wd * .92
            wr.on = on; wr.h = hh; leather(wr, (.235, .165, .115), .002, 0); wr.age(.7, .6); A.put('laces', wr, ch.out(.0015, .8), .0048, wt=w, keep=.55)
    def tool(d, u, z, ln, wd, blade, lean, seed):
        """a wooden grip above the belt, iron below it"""
        P, N = d.ex.at(np.array([u, u + lean]), np.array([d.v(z), d.v(z - ln)])); a = P[0] + N[0] * .034; b = P[1] + N[1] * .036; t = (b - a) / np.linalg.norm(b - a); no = N[0] - t * (N[0] @ t); no /= np.linalg.norm(no); x = np.cross(t, no); L_ = np.linalg.norm(b - a); v = np.linspace(0, L_, 46); q = v / L_; gr = .46; hw = np.where(q < gr, .0095 + .0018 * np.sin(q / gr * 3.1) + .002 * (q < .05), np.interp(q, [gr, gr + .04, .90, 1], [.006, wd, wd * (.9 if blade else 1.05), .0015 if blade else wd * 1.05])); hd = np.where(q < gr, .0085, np.interp(q, [gr, 1], [.0045, .0016])); an = np.linspace(-np.pi, np.pi, 21); G = a + v[:, None, None] * t + (np.sin(an)[None, :] * hw[:, None])[..., None] * x + (np.cos(an)[None, :] * hd[:, None])[..., None] * no
        ch = Chart(G, an * .010, v); ch.N = ch.N if (ch.N[23, 10] @ no) > 0 else -ch.N; p = Sheet((-np.pi * .010, np.pi * .010, 0, L_), 1900, seed); gm = p.v < L_ * gr; f = aniso(p.size, .0016 * 1900, .05 * 1900, seed, 3); p.c = np.clip(np.where(gm[..., None], np.array([.33, .215, .125]) * (1 + .22 * f)[..., None], np.array([.42, .42, .42]) * (1 + .10 * f + .10 * p.noise(.01, 2))[..., None]), 0, 1); p.m = np.where(gm, 0, .85); p.r = np.where(gm, .72, .42 + .08 * f); p.h += .0002 * f; k = np.abs(p.v - L_ * gr) < .006; p.tint(BRONZE, k); p.h += .0012 * k; p.age(.6, .5); d.A.put('tool', p, ch, .0045, keep=.6, wt=lambda P, u, v: d.legs(P))
    def pouch(d, u, z, w, seed):
        """a leather box with a lid, soft from use"""
        P, N = d.ex.at(np.array([u]), np.array([d.v(z)])); P, N = P[0] + N[0] * .010, N[0] * [1, 1, .15]; N /= np.linalg.norm(N); X = np.cross([0, 0, 1.], N); X /= np.linalg.norm(X); X = -X if X[0] * 1 < 0 and abs(X[0]) > .3 else X; Y = np.cross(N, X); Y = -Y if Y[2] > 0 else Y; h = w * 1.18; dp = .042; n = 33
        a, b = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n)); sq = lambda t: np.sign(t) * np.abs(t) ** .9; e = np.maximum(np.abs(a), np.abs(b)); hgt = dp * np.sqrt(np.clip(1 - np.abs(a) ** 5, 0, 1)) * np.sqrt(np.clip(1 - np.abs(b) ** 5, 0, 1)); fx = np.sign(a) * np.minimum(np.abs(a) * 1.0, 1); G = P + (fx * w / 2)[..., None] * X + (b * h / 2)[..., None] * Y + hgt[..., None] * N; 
        if np.cross(G[17, 16] - G[16, 16], G[16, 17] - G[16, 16]) @ N < 0: G = G[:, ::-1]
        ch = Chart(G, np.linspace(-w * .72, w * .72, n), np.linspace(0, h * 1.35, n)); H_ = h * 1.35; p = Sheet((-w * .72, w * .72, 0, H_), 1700, seed); p.h += .001; leather(p, (.29, .18, .115), .002, 0); lid = p.v < H_ * .56 - .10 * np.abs(p.u); dl = sdf(lid, p.per); p.h += .004 * smooth(0, .003, dl); p.dark(.5, smooth(.004, 0, -dl) * (dl < 0)); g = groove(p, np.abs(dl - .006), .0012, .0007); t = (np.sin(p.u * 2 * np.pi / .0065) > -.2) * smooth(.0009, .0004, np.abs(dl - .006)); p.tint((.50, .40, .27), t * .7); tb = (np.abs(p.u) < .011) & (p.v < H_ * .70) & (p.v > H_ * .30); dt = sdf(tb, p.per); p.h += .003 * smooth(0, .002, dt); p.tint((.22, .135, .09), tb * .8); rivet(p, (0, H_ * .62), .0055); p.age(.75, .8); d.A.put('pouch', p, ch, .0055, keep=.6, wt=lambda P, u, v: d.legs(P) * .35 + d.s.weigh(P, 10, ('spine05',)) * .65)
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
