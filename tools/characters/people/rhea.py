# Rhea Kestrel, the Riftbreaker, after the painting on the cover of the owner's Bible: 32, 6'1, quarry worker; broken temple ceramic over a quilted tunic
# What everybody has is in person.py; here is what is only hers
from person import *
HAIR = (.330, .245, .190); CHAR = (.188, .181, .178); RUST = (.300, .095, .078); LINEN = (.50, .43, .335); LEA = (.190, .118, .078); WOOL = (.205, .178, .148); BRONZE = (.42, .31, .165); TEAL = np.array([.30, .52, .47])
TAN = np.array([.815, .690, .590])
FACE = {'head/head-square': .10, 'head/head-oval': .45, 'chin/chin-prominent-incr': .12, 'chin/chin-bones-incr': .28, 'chin/chin-height-incr': .15, 'cheek/l-cheek-bones-incr': .55, 'cheek/l-cheek-volume-decr': .50, 'head/head-fat-decr': .25, 'nose/nose-hump-incr': .28, 'nose/nose-trans-out': .10, 'nose/nose-point-up': .1,
        'eyebrows/eyebrows-trans-down': .25, 'eyebrows/eyebrows-trans-forward': .25, 'eyes/l-eye-height2-decr': .28, 'eyes/l-eye-scale-incr': .34, 'mouth/mouth-scale-horiz-incr': .20, 'mouth/mouth-lowerlip-volume-incr': .35, 'mouth/mouth-upperlip-volume-incr': .30, 'mouth/mouth-angles-down': .04, 'neck/neck-scale-horiz-incr': .08, 'torso/torso-vshape-incr': .35, 'armslegs/l-lowerarm-muscle-incr': .5, 'armslegs/l-upperarm-muscle-incr': .4, 'armslegs/l-hand-scale-incr': .10}
class Rhea(Person):
    SKIN = (('young_caucasian_female', .62), ('middleage_caucasian_female', .38)); TONE = TAN; MOLES = ((.047, -.062, .0009), (-.021, -.098, .0007), (-.055, .012, .0006), (.030, -.128, .0011))
    def __init__(s): super().__init__('rhea', 'female', ('young', 'old', .12), 'caucasian', 'maxmuscle', 'averageweight', FACE, 1.85)
    def features(s, c, h, ro, dirt, u, v, d, front, P, N, there, per, n1, size):
        red = d(0, -.038, .013, .012) * .8 + d(.042, -.035, .024, .016) * .75 + d(-.042, -.035, .024, .016) * .75 + d(0, .05, .05, .02) * .25; c = c * (1 - red[..., None] * np.array([.02, .15, .17]))   # sun on the nose and the cheeks
        sh = d(.032, -.013, .020, .008) + d(-.032, -.013, .020, .008); c = c * (1 - sh[..., None] * np.array([.10, .13, .12]))
        fr = spots(P, there, per, d(.035, -.030, .035, .018) + d(-.035, -.030, .035, .018) + d(0, -.03, .02, .014)); c = c * (1 - .30 * np.clip(fr, 0, 1)[..., None] * np.array([.5, .9, 1.]))
        ro -= .16 * d(0, -.030, .010, .022) + .09 * d(0, .045, .035, .02); lip = d(0, -.077, .024, .009); ro -= .10 * lip
        # scars: one through her left eyebrow, two old scratches on the right cheek
        def scar(p, w, deep, pale):
            nonlocal c, h, ro
            p = np.array(p); best = np.full(size, 9.); 
            for a, b in zip(p[:-1], p[1:]): e = b - a; t = np.clip(((u - a[0]) * e[0] + (v - a[1]) * e[1]) / (e @ e), 0, 1); best = np.minimum(best, np.hypot(u - a[0] - t * e[0], v - a[1] - t * e[1]))
            b = np.exp(-(best / w) ** 2) * front; rim = np.exp(-((best - 1.7 * w) / w) ** 2) * front; c = c * (1 - (b * pale)[..., None] * np.array([-.05, .16, .16])) * (1 - .10 * rim[..., None] * np.array([.4, 1, 1])); h = h - deep * b + deep * .35 * rim; ro = ro - .12 * b
        scar([(.0455, .030), (.0440, .020), (.0435, .010)], .0011, .00035, .45); scar([(-.030, -.028), (-.044, -.036), (-.056, -.040)], .0008, .00015, .9); scar([(-.036, -.040), (-.046, -.045)], .0007, .00012, .8)
        dirt = dirt * .22 + .40 * smooth(-.6, 1.4, n1) * (d(-.05, -.045, .035, .03) + d(.055, .0, .02, .04)); dirt = dirt * (1 - .8 * (d(.032, 0, .022, .013) + d(-.032, 0, .022, .013))) * (1 - .7 * lip)
        return c, h, ro, dirt
    def hairline(s, P):
        """1 where hair grows, on the scalp"""
        m = s.eyes.mean(0); x = P[..., 0] - m[0]; X = np.abs(x); Y = P[..., 1] - m[1]; Z = P[..., 2] - m[2]; top = .061 - .0025 * np.cos(x / .012) * (X < .04) - .30 * np.clip(X - .035, 0, 1) - .9 * np.clip(X - .055, 0, 1)
        f = Z - top + np.clip(Y - .045, 0, .2) * 1.15; side = np.minimum(Y - np.interp(Z, [-.034, -.018, 0, .02, .045, .066], [.080, .066, .059, .050, .036, .020]), Z + .032); side = np.where(Z < .010, np.minimum(side, .079 - Y), side); f = np.maximum(f, np.where(X > .046, side, -1.))
        n = noise3(P.reshape(-1, 3), .008, 9, 2).reshape(P.shape[:-1]); return smooth(-.006, .012, f + .0035 * n) * (Z > -.066 - .010 * smooth(.03, 0, X))
    def eye(s, a):
        """amber-brown, darker round the edge, without the highlight that was painted in"""
        g = a.mean(2); sat = a.max(2) - a.min(2); on = ND.binary_fill_holes(ND.binary_closing((ND.gaussian_filter(sat, 2) > .16) | (g < .25), iterations=4)); on = ND.binary_opening(on, iterations=6); iris = ND.gaussian_filter(on.astype(float), 2); gl = ND.binary_dilation(on & (sat < .12) & (g > .5), iterations=5); gg = np.where(gl, np.median(g[on]) if on.any() else .3, g); gg = ND.gaussian_filter(gg, 1.); lo, hi = (np.percentile(gg[on], 4), np.percentile(gg[on], 97)) if on.any() else (0, 1); t = np.clip((gg - lo) / (hi - lo), 0, 1); return a * (1 - iris[..., None]) * .90 + iris[..., None] * (.02 + t[..., None] ** 1.1 * np.array([.40, .245, .12]))
    def hair(s):
        """every hair a strand of its own (tools/characters/hair.py): swept from a parting, tied low, a few come loose"""
        tie = s.J['head'][0] * [0, 1, 1] + [0, .098, .040]; g = Groom(s, s.hairline, tie, part=.014, colour=HAIR); r = g.r; g.cap()
        et, ef = g.EX[:,2].max(), g.EX[:,1].min(); burn=lambda p: smooth(ef+.012,ef-.004,p[:,1])*smooth(et+.022,et-.004,p[:,2])*(np.abs(p[:,0])>.045); keep=lambda p,l: r.random(len(p))>burn(p)*1.05
        g.comb(20000, hi=.50, where=keep); g.comb(700, lo=.02, hi=.5, where=lambda p,l: (burn(p)>.35)&(g.Et.query(p)[0]>.012), part=(.08,.16), height=.003, push=.2, width=(.00006,.0001), levels=((60,.4,.1),), lift=.001); g.comb(3200, lo=.05, hi=.5, where=lambda p,l: (l<.95)&(np.abs(p[:,0]-.014)<.045)&(p[:,1]<g.m[1]+.06), height=.009)
        g.comb(2200, lo=.02, hi=.22, where=lambda p,l: (l<.6)&(burn(p)<.4), part=(.12,.5), height=.004, width=(.00006,.00009), levels=((300,.4,.2),), lift=.002, tone=.15)
        g.comb(240, height=.0125, part=(.6,1.), lift=.0016, frizz=.0004, levels=((60,.4,.2),), width=(.00008,.00012), tone=.1)
        L=g.lock; near_=dict(root=.0045, spread=.0022, tip=.0006); thin=dict(root=.003, spread=.0016, tip=.0008, width=(.00009,.00013))
        L([(-.020, .024, .066), (-.038, .004, .064), (-.058, .012, .038), (-.069, .024, .002), (-.071, .034, -.042), (-.062, .034, -.086)], 150, **near_); L([(-.036, .026, .060), (-.052, .014, .050), (-.067, .026, .020), (-.075, .038, -.020), (-.077, .044, -.062)], 45, **thin)
        L([(.024, .024, .066), (.042, .004, .062), (.062, .016, .034), (.073, .028, -.004), (.076, .037, -.052), (.066, .036, -.104)], 170, **near_); L([(.030, .022, .064), (.050, .010, .054), (.068, .024, .022), (.078, .036, -.018), (.078, .042, -.074)], 60, **thin); L([(.044, .030, .055), (.060, .022, .040), (.073, .036, .006), (.081, .046, -.036), (.083, .050, -.080)], 30, **thin)
        for sd in (-1, 1): L([(sd * .060, .118, .018), (sd * .074, .124, -.022), (sd * .080, .118, -.060), (sd * .078, .108, -.105)], 60, **thin)
        # the tail: long, down to the small of her back (the owner: "longer hair like lara croft"). It falls back from the cord, lies on the armour between her shoulders and hangs straight from there
        n = 10500; u = np.linspace(0, 1, M) ** 1.35; o = tie + [-.002, .008, .002]; K = 120; ck = r.integers(0, K, n); a = r.uniform(0, 6.283, K)[ck] + r.normal(0, .22, n); k = np.clip(np.sqrt(r.random(K))[ck] * .92 + r.normal(0, .09, n), .02, 1.1); ln = .53 * r.uniform(.84, 1.06, K)[ck] * np.where(r.random(n) < .16, r.uniform(.45, .9, n), r.uniform(.90, 1.02, n))
        z = o[2] + .012 * np.sin(np.minimum(u * 16, 3.14)) - ln[:, None] * u; mid = np.interp(z, [1.15, 1.42, 1.50, 1.58, 1.65, 1.70, o[2]], [.121, .121, .114, .104, .096, .084, o[1]]); x = o[0] - .048 * smooth(0, .75, u)[None] + .010 * np.sin(u * 5.2)[None]; sp = (.0080 + .0290 * smooth(0, .22, u)) * (1 - .62 * smooth(.45, 1.02, u)); Q = np.stack([x + (np.cos(a) * k)[:, None] * sp, mid + .62 * (np.sin(a) * k)[:, None] * sp, z], -1)
        w = g.wave(K, M, 3.0)[ck] * .0042 * u[None, :, None] ** .8 + g.wave(n, M, 2.6) * .0009 * u[None, :, None] ** .6; Q[..., 0] += w[..., 0]; Q[..., 1] += w[..., 1] * .7; Q[:, 0] = o + np.stack([np.cos(a), .75 * np.sin(a), 0 * a], 1) * .0085 * np.sqrt(k)[:, None]; back = np.interp(Q[..., 2], [1.10, 1.14, 1.22, 1.30, 1.38, 1.46, 1.54, 1.62, 1.66, 1.70], [.082, .056, .058, .075, .096, .095, .074, .062, .020, .0]); Q[..., 1] = np.maximum(Q[..., 1], back + .004 + k[:, None] * .004); Q[:, 1:] = ND.gaussian_filter1d(Q, .9, axis=1, mode='nearest')[:, 1:]; g.put_(Q, np.ones(n), r.uniform(.00010, .00015, n), r.normal(0, .09, K)[ck], 1.)
        s.cordring(o); g.look(); g.write('rhea')
class Kit(Dress):
    """the kit of a Riftbreaker, one set. Dark quilted coat cut close, clay plates that match left and right, the same bronze, the same dark leather round every edge, the same woven border. Asked for by the owner: fitted, a uniform, nothing out of the lost and found"""
    WORN = 'trousers skirt tabard sash belts torso arms shoulders boots'; HERSELF = True; AXIS = (-.015, -.012, -.045, -.05, -.025); TOP = [.098, -.02, .965]
    def key(d, c, at, size, turns, turn, lab=None, fill=None):
        """a square spiral of the Firstborn, cut in, dust in the cut"""
        X = (c.u - at[0]) * np.cos(turn) + (c.v - at[1]) * np.sin(turn); Y = -(c.u - at[0]) * np.sin(turn) + (c.v - at[1]) * np.cos(turn); fx = np.maximum(np.abs(X), np.abs(Y)); on = 1. if lab is None else (lab > 0).astype(float)
        if fill is not None: c.tint(np.asarray(fill), smooth(size * .585, size * .575, fx) * .9 * on * smooth(-2.2, -1.2, c.noise(.010, 45)))
        a = groove(c, spiral(c, at, size, turns, turn=turn), size / turns / 5.0, .0018) * on; f = groove(c, np.abs(fx - size * .60), size / turns / 6, .0014) * on; c.dark(.42, np.maximum(a, f))
    def clay(d, c, L, seed, edge=None, **k):
        """fired clay in matching pieces: a clean bevel, a line cut along the edge, a few cracks"""
        lab = plates(c, [(p, u) for p, u, _ in L], **{**dict(gap=.0014, th=.011, bevel=.0030, wobble=.0002, rag=.0002, chip=.0030), **k}); of = lambda t: np.isin(lab, [i + 1 for i, l in enumerate(L) if l[2] == t]).astype(float); stone(c, of('i'), of('t')); cracks(c, 9, seed, .0009, .0012, .26); ln = smooth(.0013, .0006, np.abs(c.d - .0070)) * (lab > 0); c.h -= .0009 * ln; c.dark(.30, ln)
        if edge is not None: c.tint(edge, smooth(.0072, .0064, c.d) * (lab > 0) * .92)
        c.tint((.07, .06, .055), lab == 0); c.r = np.where(lab == 0, .95, c.r); return lab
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
            A.put('tabard', p, ch, .0075, wt=lambda P, u, v: d.legs(P, .22), keep=.7, back=.0022, fold=.9, soft=.0028)
    def sash(d):
        """a length of the same red, wound tight under the belt: pressed together it lies in folds"""
        A = d.A; U = d.U; z1, z0 = 1.182, 1.086; H_ = z1 - z0; ch = d.ex_().out(.0025, 1.5); p = Sheet((-U, U, 0, H_), 1700, 21); weave(p, RUST, .0013, .035)
        # wound three times round, a little askew: each turn lies over the one below, and is itself gathered
        y = p.v / H_; turn = p.u / U; X = y * 3.0 + .42 * np.sin(turn * np.pi + .6) + .22 * np.sin(turn * 2 * np.pi - 1.) + .10 * p.noise(.09, 5, 2); f = X - np.floor(X); big = f ** .7 * smooth(1., .90, f); i = np.floor(X); Y = X * 3.4 + .5 * np.sin(turn * 3 * np.pi + i * 2.1) + .35 * p.noise(.05, 6, 2); g = Y - np.floor(Y); fine = np.sin(np.pi * g) ** 1.4
        en = smooth(0, .008, p.v) * smooth(0, .008, H_ - p.v); p.h += (.0030 + .0062 * big + .0022 * fine) * (.35 + .65 * en); p.dark(.60, smooth(.90, 1., f)); p.dark(.45, smooth(.16, 0, f)); p.dark(.30, 1 - smooth(0, .45, fine)); p.light(.10, big * fine, (.62, .26, .20))
        A.put('sash', p, Chart(ch.G, ch.u, ch.v - d.v(z1)), .0045, wt=lambda P, u, v: d.s.weigh(P, 10, ('spine05', 'spine04', 'spine03')), keep=.6, soft=.0016, back=.003)
    def belts(d):
        """one broad belt; on each hip the same pouch, before each the same sheath"""
        s, A = d.s, d.A; U = d.U; w = lambda P: s.weigh(P, 10, ('spine05', 'spine04', 'spine03')); ch = ring(d.ex_().out(0, 2.), -U, U, lambda u: d.v(1.094) + .007 * np.cos(u / U * np.pi), .058); p = Sheet((-U, U, -.027, .027), 1700, 22); p.h += .0050; leather(p, LEA, .004, .0055); y = np.abs(np.abs(p.v) - .0125); g = groove(p, y, .0014, .0008); p.dark(.3, g)
        for x in np.arange(.060, .15, .020): e = np.hypot(p.u - x, p.v); p.h -= .003 * (e < .0024); p.dark(.8, e < .0024)
        for x in np.concatenate([np.arange(-.165, -U, -.055), np.arange(.185, U, .055)]): rivet(p, (x, 0), .0050, .0030)
        p.age(.35, .5); A.put('belt', p, ch, .006, off=.0165, wt=lambda P, u, v: w(P), keep=.6); d.buckle(ch, (0, 0), .030, .032, w, .0240, .0036)
        for x in (.040,): d.strap('keeper', ch, (x - .008, x + .008, -.030, .030), lambda P, u=0, v=0: w(P), .0205)
        for sd in (-1, 1): d.pouch(sd * .245, 1.052, .088, 25); d.sheath(sd * .150, 1.112, .235, sd, 91)
    def sheath(d, u, z, ln, sd, seed):
        """a mason's tool in a leather sheath: only the grip looks out"""
        ex = d.ex_(); P, N = ex.at(np.array([u, u + sd * .022]), np.array([d.v(z), d.v(z - ln)])); a = P[0] + N[0] * .036; b = P[1] + N[1] * .036; t = (b - a) / np.linalg.norm(b - a); no = N[0] - t * (N[0] @ t); no /= np.linalg.norm(no); x = np.cross(no, t); L_ = np.linalg.norm(b - a); v = np.linspace(0, L_, 60); q = v / L_; gr = .36; hw = np.where(q < gr, .0098 + .0014 * np.sin(q / gr * 3.1) + .0022 * smooth(.05, .02, q), np.interp(q, [gr, gr + .03, .90, .97, 1], [.0165, .0170, .0125, .0085, .002])); hd = np.where(q < gr, .0090, np.interp(q, [gr, .9, 1], [.0085, .0070, .002])); hw[0] = hd[0] = .002; an = np.linspace(-np.pi, np.pi, 25); G = a + v[:, None, None] * t + (np.sin(an)[None, :] * hw[:, None])[..., None] * x + (np.cos(an)[None, :] * hd[:, None])[..., None] * no
        ch = Chart(G, an * .011, v); ch = ch if (ch.N[30, 12] @ no) > 0 else Chart(G[:, ::-1], an * .011, v); p = Sheet((an[0] * .011, an[-1] * .011, 0, L_), 1900, seed); leather(p, LEA, .003, 0); gm = p.v < L_ * gr; f = aniso(p.size, .0016 * 1900, .05 * 1900, seed, 3); p.c = np.where(gm[..., None], np.clip(np.array([.23, .145, .085]) * (1 + .16 * f)[..., None], 0, 1), p.c); p.h += .0002 * f * gm
        for y, r in ((L_ * gr - .004, .005), (.007, .007), (L_ * .955, .013)): k = np.abs(p.v - y) < r; p.tint(BRONZE, k); p.h += .0010 * k; p.m = np.where(k, .9, p.m); p.r = np.where(k, .42, p.r)
        p.age(.35, .5); d.A.put('sheath', p, ch, .0045, keep=.6, wt=lambda P, u, v: d.legs(P))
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
    def arms(d):
        """left and right alike: a quilted sleeve to above the elbow, linen, a clay plate on the forearm, wrapped palms"""
        s, A = d.s, d.A
        for sd, L in ((1, 'L'), (-1, 'R')):
            ch = d.armc(L); el, wr, kn = d.el, d.wr, ch.v[-1]; U = ch.u[-1]; w = lambda P, u=0, v=0: s.weigh(P, 10, soft=True); fore = lambda P, u=0, v=0: s.weigh(P, 6, (f'lowerarm01.{L}', f'lowerarm02.{L}'))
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
    def shin(d, L, sd, ch, va, U, w):
        """a clay plate before the shin, strapped like the one on the arm"""
        A = d.A
        # the plate before the shin
        gv = Chart(ch.out(.0065, 1.5).G, ch.u, ch.v); y0, y1 = .012, va - .050; gw = .056; g = Sheet((-gw, gw, y0, y1), 2300, 85); lab = d.clay(g, [([(-.030, y0 + .010), (0, y0 + .002), (.030, y0 + .010), (gw - .004, y0 + .036), (gw - .006, y0 + .110), (.034, y1 - .012), (0, y1 - .002), (-.034, y1 - .012), (-gw + .006, y0 + .110), (-gw + .004, y0 + .036)], .002, 't')], 7, (.58, .51, .40), th=.008); d.key(g, (0, y0 + .066), .046, 3, 0., lab); g.age(.55, .6); shin = f'lowerleg02.{L}'; A.put('greave', g, gv, .0042, keep=.5, bone=f'lowerleg01.{L}', back=.006, soft=.0012); G2 = ch.out(.0060, 1.2); G2 = Chart(G2.G + G2.N * (.0100 * smooth(.066, .050, np.abs(G2.u)))[None, :, None], G2.u, G2.v)
        for y in (y0 + .034, y1 - .038): d.strap('greave_strap', G2, (-U, U, y - .0105, y + .0105), w, .001, buckle=sd * .066)
def build():
    s = Rhea(); on = os.environ.get('ONLY', 'head hair hands dress').split()   # ONLY='head hair': the rest is left out, for trying things out
    for k in ('head', 'hair', 'hands'):
        if k in on: getattr(s, k)()
    if 'dress' in on: d = Kit(s); d.A.close()
    finish(s)
    P = [('clavicle.R', 'y', -4), ('upperarm01.R', 'y', -24), ('upperarm01.R', 'x', 6), ('lowerarm01.R', 'x', 6), ('lowerarm01.R', 'y', 4), ('upperarm01.L', 'y', 21), ('lowerarm01.L', 'y', 8), ('upperarm01.L', 'x', -4), ('lowerarm01.L', 'x', -4), ('upperleg01.R', 'y', -3), ('upperleg01.L', 'y', 2), ('upperleg01.L', 'x', -5), ('lowerleg01.L', 'x', 5), ('neck02', 'z', -6), ('head', 'z', -8), ('head', 'x', 3), ('spine03', 'z', 5)]
    for L, g in (('L', 1), ('R', -1)):
        for f in (2, 3, 4, 5):
            for j, a in ((1, 26), (2, 38), (3, 24)): P.append((f'finger{f}-{j}.{L}', 'curl', a + 3 * f))
    bpy.context.scene['pose'] = json.dumps(P); return s

