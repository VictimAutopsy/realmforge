# Idris Vale, the Wayfarer, after the words of the owner's Bible (there is no painting of him): 27, 5'11, long limbs and narrow shoulders, warm brown skin, black curls that escape a loose tie, green-brown eyes, narrow cheeks, an uneven beard.
# Ivory travel cloth that overlaps like folded maps, copper with a scallop that repeats, an ochre scarf tied to one side, wrapped boots, two fingers in leather for the string, the arrow case lying across the small of his back
from person import *
HAIR = (.150, .130, .122); IVORY = np.array([.640, .545, .415]); DEEP = np.array([.455, .385, .285]); OCHRE = np.array([.580, .345, .105]); INK = np.array([.235, .170, .120]); COPPER = (.60, .350, .230)
# his face: idris.like.json holds the measures of the concept picture the owner picked (face A), likeness.py found the shapes for them. Only the body is set by hand
FACE = {**json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'idris.face.json'))), 'mouth/mouth-laugh-lines-in': .20,
        'torso/torso-vshape-decr': .15, 'torso/torso-scale-horiz-decr': .35, 'armslegs/l-upperarm-shoulder-muscle-decr': .35, 'armslegs/l-lowerarm-scale-vert-incr': .25, 'armslegs/l-upperarm-scale-vert-incr': .20, 'armslegs/l-hand-fingers-length-incr': .30, 'armslegs/lowerlegs-height-incr': .30, 'neck/neck-scale-vert-incr': .20, 'neck/neck-scale-horiz-decr': .10}
class Idris(Person):
    SKIN = (('young_african_male', .25), ('young_caucasian_male', .50), ('young_asian_male', .25)); TONE = np.array([.735, .690, .640]); PALE = 1.; DUST = .12; SCALP = (.060, .044, .036); BROWS = None; WARM = np.array([.700, .532, .438])
    def __init__(s): super().__init__('idris', 'male', 'young', 'caucasian', 'averagemuscle', 'averageweight', FACE, 1.80)
    def seen(s, P): m = s.eyes.mean(0); return np.abs(P[..., 0] - m[0]) * 1000, (P[..., 2] - m[2]) * 1000, (P[..., 1] - m[1]) * 1000   # millimetres from between the eyes: to the side, up, back
    def beard(s, P):
        """0 to 1, how thick it grows: full on chin and jaw, a few hairs on the cheek, a tuft under the lip; upper(): a thin moustache with a gap in its middle. A little uneven, never in spots, and never on a lip"""
        x, v, y = s.seen(P); f = P.reshape(-1, 3); n = noise3(f, .012, 31, 3).reshape(x.shape); top = np.interp(y, [-34, -20, 0, 15, 30, 49, 60, 70], [-97, -95, -92, -85, -73, -55, -28, -10]); top = np.where(y < -12, np.where(x < 10, -101, np.interp(x, [10, 17, 26, 34], [-99, -92, -84, -80])), top) + 3 * n
        cheek = smooth(3, -4, v - top); full = smooth(8, -26, v - top); under = smooth(-8, 5, v - np.interp(y, [-20, 20, 45, 62, 90], [-128, -128, -116, -100, -80])); jaw = cheek * (.14 + .86 * full) * under * smooth(80, 66, y) * smooth(-1.6, .4, .9 - n * .9)
        tuft = smooth(11, 5, x + .5 * (v + 85)) * smooth(-84.5, -86.5, v) * (y < 0)
        return np.clip(np.maximum(jaw, tuft * .8), 0, 1)
    def upper(s, P):
        x, v, y = s.seen(P); edge = np.interp(x, [0, 4, 9, 18, 27, 34], [-62.5, -61.5, -61.8, -64.5, -68.5, -80]); mo = smooth(-.3, 1.6, v - edge) * smooth(2.2, -1.5, v - np.interp(x, [0, 8, 16, 25, 34], [-56.5, -55, -57, -62.5, -73])) * smooth(33, 21, x) * (.30 + .70 * smooth(1, 5, x)) * (y < 6); return np.clip(mo * 1.2, 0, 1)
    def brow(s, P):
        x, v, y = s.seen(P); lo = np.interp(x, [7, 12, 24, 36, 47, 57], [8.4, 8.8, 10.8, 13.0, 13.4, 10.4]); hi = np.interp(x, [7, 12, 24, 36, 47, 57], [13.0, 15.4, 17.8, 19.6, 18.0, 12.0]); return smooth(-.9, .9, v - lo) * smooth(.9, -.9, v - hi) * smooth(7, 12, x) * smooth(58, 50, x) * (.55 + .45 * smooth(9, 20, x)) * (y < 20)
    def facial(s):
        """the hairs of his face, each one of them: (places, widths). The skin has the same ones drawn on it"""
        if not hasattr(s, '_fa'):
            m = s.eyes.mean(0); sg = lambda p: np.sign(p[:, 0] - m[0])
            def down(p): x, v, y = s.seen(p); lip = smooth(-80, -70, v) * (y < 6); return np.stack([sg(p) * (x * .012 + .9 * lip), -.25 + 0 * x, -1. + 0 * x], 1) + np.stack([0 * x, .7 * smooth(20, 60, y), 0 * x], 1) * .6
            def out(p): x, v, y = s.seen(p); mid = np.interp(x, [7, 24, 36, 57], [11, 14.3, 16.3, 11.2]); return np.stack([sg(p) * np.interp(x, [7, 14, 26], [.25, .8, 1.]), 0 * x, np.interp(x, [7, 14, 30, 57], [1., .55, .10, -.45]) - .10 * (v - mid)], 1)
            ln = lambda p: (lambda x, v, y: .0028 + .0040 * smooth(-88, -108, v) * smooth(45, 5, y) + .0012 * (v > -75) * (y < 6))(*s.seen(p)); s._fa = [stubble(s, 14000, s.beard, down, ln, (.00006, .00010), .30, 5), None, stubble(s, 2000, s.brow, out, (.0050, .0085), (.00006, .00010), .16, 6, .12)]
            s._fa[1] = stubble(s, 2100, s.upper, down, (.0036, .0062), (.00006, .00010), .26, 8, .22)
        return s._fa
    def lash(s, a): a[int(a.shape[0] * .525):, :, 3] *= .30; return a   # the lower ones: a man's are hardly seen
    def teeth(s, V): return V + [0, .006, 0]   # his mouth is shut: they would show as white dots in its corners
    def features(s, c, h, ro, dirt, u, v, d, front, P, N, there, per, n1, size):
        x, z, y = s.seen(P); q = P.reshape(-1, 3); k = there & (x > 25) & (x < 45) & (z > -45) & (z < -20) & (front > .3); c = c * (s.WARM / c[k].mean(0)); mul = lambda c, m, a: c * (1 - m[..., None] * (1 - np.array(a))); no = noise3(q, .006, 51, 3).reshape(x.shape); two = lambda a, b, e, f: d(a, b, e, f) + d(-a, b, e, f)
        c = mul(c, d(0, .045, .045, .022), (1.02, 1.01, .94)); c = mul(c, np.clip(d(0, -.034, .012, .014) * .8 + two(.038, -.036, .020, .015) * .7 + d(0, -.100, .016, .010) * .4, 0, 1), (1.01, .90, .87)); ear = smooth(.012, .004, cKDTree(s.X[:H.N][s.ears()]).query(q)[0].reshape(x.shape)); c = mul(c, ear, (1., .88, .84))   # blood under the skin: nose, cheeks, ears; the forehead is yellower
        c = mul(c, two(.030, -.015, .016, .0055), (.96, .93, .93)); c = mul(c, two(.017, .004, .007, .008), (.86, .82, .80)); c = mul(c, two(.031, .008, .018, .004), (.95, .92, .91)); c = c * (1 + .022 * no[..., None])                                                                                     # tired eyes, the hollow beside the nose, the lid
        fr = spots(P, there, per, np.clip(two(.034, -.022, .018, .013) + d(0, -.018, .012, .012), 0, 1) * .45); c = mul(c, fr, (.86, .77, .70))
        # lines that stay when one has laughed and squinted a lot. Narrow, and very shallow
        def crease(e, w, deep, m): nonlocal c, h; g = np.exp(-(e / w) ** 2) * m; c = mul(c, g * deep, (.80, .74, .70)); h = h - g * deep * .00016
        for z0, a, l in ((40, .5, 30), (48, .7, 36), (56, .4, 28)): crease(z - z0 - 2.2 * np.cos(x / 16) - .8 * noise3(q * [1, 0, 0], .011, z0, 2).reshape(x.shape), .7, a * .55, smooth(l, l * .5, x) * front)
        for a in (-.42, -.05, .34): e = (z + 1.5) - (x - 49) * a - .02 * (x - 49) ** 2; crease(e, .45, .45, smooth(49.5, 52, x) * smooth(63, 55, x) * (y < 45))
        t = np.clip((-z - 40) / 32, 0, 1); crease(x - (19 + 15 * t ** 1.15), 1.6, .55, smooth(-38, -44, z) * smooth(-76, -64, z) * (y < 12) * front)
        # lips: hardly redder than he is, darker above, without a line round them
        up = np.interp(x, [0, 3, 8.5, 18, 27], [-65.0, -64.6, -64.9, -67.6, -71.]); lo = np.interp(x, [0, 8, 15, 21, 27], [-81.6, -80.8, -78.2, -74.6, -71.2]); lip = smooth(-1.1, .9, up - z) * smooth(-1.4, 1.0, z - lo) * smooth(28, 25, x) * (y < -6); top = smooth(-72.4, -71., z); co = np.array([.600, .380, .325]) * (1 - top[..., None]) + np.array([.490, .310, .262]) * top[..., None]; g = noise3(q * [1, .05, .12], .0011, 61, 2).reshape(x.shape)
        c = c * (1 - .72 * lip[..., None]) + co * (1 + .05 * g[..., None]) * .72 * lip[..., None]; h = h - lip * .00003 * np.clip(g, 0, 2); ro = ro - .13 * lip
        ro = ro - .10 * d(0, -.030, .010, .022) - .06 * d(0, .045, .035, .02) - .05 * two(.036, -.018, .012, .008) + .03 * no
        for (Q, w), dark in zip(s.facial(), (.66, .66, .80)): a, b = stubbled(P, there, Q); c = mul(c, b * .34, (.60, .62, .64)); c = c * (1 - a[..., None] * dark) + np.array([.115, .085, .070]) * a[..., None] * dark; ro = ro + .10 * a
        return c, h, ro, dirt * .5 * (1 - lip) * (1 - .8 * two(.032, 0, .022, .013))
    def hairline(s, P):
        """1 where hair grows, on the scalp"""
        m = s.eyes.mean(0); x = P[..., 0] - m[0]; X = np.abs(x); Y = P[..., 1] - m[1]; Z = P[..., 2] - m[2]; top = .069 + .004 * smooth(.004, .022, X) - .35 * np.clip(X - .030, 0, 1) - .7 * np.clip(X - .050, 0, 1)
        f = Z - top + np.clip(Y - .045, 0, .2) * 1.15; side = np.minimum(Y - np.interp(Z, [-.034, -.018, 0, .02, .045, .066], [.076, .063, .056, .046, .032, .018]), Z + .034); side = np.where(Z < .010, np.minimum(side, .079 - Y), side); f = np.maximum(f, np.where(X > .046, side, -1.))
        n = noise3(P.reshape(-1, 3), .008, 9, 2).reshape(P.shape[:-1]); return smooth(-.006, .012, f + .0035 * n) * (Z > -.062 - .010 * smooth(.03, 0, X))
    def eye(s, a):
        """green-brown, lighter in a ring outside, and a thin dark edge. Not luminous (the Bible's word)"""
        g = a.mean(2); sat = a.max(2) - a.min(2); on = ND.binary_fill_holes(ND.binary_closing((ND.gaussian_filter(sat, 2) > .16) | (g < .25), iterations=4)); on = ND.binary_opening(on, iterations=6); iris = ND.gaussian_filter(on.astype(float), 2); gl = ND.binary_dilation(on & (sat < .12) & (g > .5), iterations=5); gg = ND.gaussian_filter(np.where(gl, np.median(g[on]), g), 1.); lo, hi = np.percentile(gg[on], 4), np.percentile(gg[on], 97); t = np.clip((gg - lo) / (hi - lo), 0, 1)
        r = np.zeros(on.shape); lab, k = ND.label(on)
        for i in range(1, k + 1): e = ND.distance_transform_edt(lab == i); r = np.where(lab == i, 1 - e / e.max(), r)
        c = np.array([.34, .205, .095]) * (1 - smooth(.35, .62, r))[..., None] + np.array([.265, .245, .125]) * smooth(.35, .62, r)[..., None]; c = c * (1 + .50 * smooth(.60, .76, r) * (1 - smooth(.86, .97, r)))[..., None] * (1 - .60 * smooth(.88, 1., r))[..., None]; a = a * (1 - iris[..., None]) * np.array([.90, .865, .84]) + iris[..., None] * (.015 + t[..., None] ** 1.05 * c); Y, X = np.mgrid[:on.shape[0], :on.shape[1]]; k_ = np.ones(on.shape)
        for i in range(1, k + 1):   # the shade of the lid lies on the ball: without it an eye looks like glass
            y, x = np.nonzero(lab == i); R = (len(y) / np.pi) ** .5
            if R < on.shape[0] * .05: continue
            q = np.hypot(X - x.mean(), Y - y.mean()) < R * 2.7; b, e = (y.mean() - Y) / R, np.abs(X - x.mean()) / R; k_ = np.where(q, (1 - .55 * smooth(.0, 1.15, b)) * (1 - .22 * smooth(1., 2.1, e)) * (1 - .15 * smooth(.6, 1.2, -b)), k_)
        return a * k_[..., None]
    def hair(s):
        """black hair in loose waves, drawn back and tied low behind his head, high over the skull; the tied end is a bunch of curls, and round the face a good many have got away"""
        tie = s.eyes.mean(0) + [0, .143, -.022]; g = Groom(s, s.hairline, tie, part=-.006, colour=HAIR, points=48); r = g.r; u = g.uu; g.cap(); wave = lambda turn, size, locks, own=.10, start=.045: dict(turn=turn, size=size, locks=locks, own=own, start=start, up=.35)
        g.comb(6800, hi=.50, height=.0125, relief=.0034, levels=((110, .85, .05), (700, .70, .05)), frizz=.00015, curl=wave(.105, .0050, 120, .07, .08)); g.comb(5600, hi=.50, height=.0215, relief=.0062, levels=((60, .90, .05), (420, .74, .05)), frizz=.00015, curl=wave(.098, .0080, 60, .06, .09)); g.comb(1700, lo=.02, hi=.4, where=lambda p, l: l < .8, height=.010, relief=.003, levels=((160, .75, .05),), curl=wave(.080, .0036, 160))
        # what is tied
        n = 4600; K = 62; ck = np.sort(r.integers(0, K, n)); a = r.uniform(0, 6.283, K); b = r.random(K) ** .5; D = np.stack([np.cos(a) * b * .62, .40 + np.sin(a) * b * .42, -.75 + 0 * a], 1); D /= np.linalg.norm(D, axis=1, keepdims=True); ln = r.uniform(.070, .112, K); o = tie + [0, .006, -.004]
        Q = o + (D[ck] * ln[ck][:, None])[:, None] * u[None, :, None]; Q[..., 1] += (.020 * np.sin(np.pi * np.minimum(u * 1.5, 1)))[None]; Q[..., 2] += (.014 * np.sin(np.pi * np.minimum(u * 1.8, 1)))[None]; Q = Q + (r.normal(0, .0021, (n, 1, 3)) * np.sin(np.pi * np.minimum(u * 1.1, 1))[None, :, None]); Q[:, 0] = o + r.normal(0, .0045, (n, 3)) * [1, .4, 1]; Q = g.curl(Q, .036, .0072, own=.12, start=.018, seed=5, of=ck); g.put_(Q, r.uniform(.80, 1., n), r.uniform(.00010, .00015, n), r.normal(0, .08, K)[ck])
        def lose(pts, n, turn=.058, size=.0036, seed=1):
            pts = g.m + np.array(pts); b = line(pts, g.M); q = np.repeat(b[None], n, 0) + r.normal(0, .0015, (n, 1, 3)) * (1 - .45 * u[None, :, None]); q = g.curl(q, turn, size, locks=1, own=.12, start=.018, seed=seed); a_ = [g.near(x[0]) for x in q]; q[:, 0] = [p - m_ * .0006 for p, m_ in a_]; q = np.array([[g.shell(p, .0026 * min(1, j / 4)) for j, p in enumerate(k)] for k in q]); q[:, 1:] = ND.gaussian_filter1d(q, .7, axis=1, mode='nearest')[:, 1:]; g.put_(q, r.uniform(.72, 1., n), r.uniform(.00009, .00014, n), .05, .4)
        L = [([(.034, .020, .070), (.050, .004, .066), (.062, .004, .044), (.068, .010, .018), (.070, .018, -.012), (.072, .024, -.036)], 74), ([(.022, .016, .074), (.038, -.004, .072), (.050, -.006, .054), (.057, .000, .034), (.058, .004, .018)], 46), ([(.050, .034, .058), (.068, .026, .044), (.078, .030, .016), (.082, .036, -.016), (.084, .040, -.050)], 66), ([(.058, .052, .044), (.080, .048, .026), (.090, .052, -.004), (.090, .056, -.034)], 48), ([(.010, .016, .077), (.020, -.008, .082), (.030, -.016, .070), (.036, -.014, .056)], 30),
             ([(-.030, .020, .071), (-.047, .004, .068), (-.060, .002, .046), (-.066, .010, .018), (-.066, .016, -.004)], 70), ([(-.046, .032, .060), (-.066, .024, .048), (-.077, .028, .020), (-.081, .034, -.012), (-.083, .040, -.040)], 64), ([(-.056, .050, .046), (-.079, .046, .028), (-.089, .050, -.004), (-.091, .056, -.040)], 50), ([(-.018, .016, .075), (-.034, -.004, .074), (-.046, -.006, .058), (-.053, -.002, .040)], 40)]
        for i, (p, k) in enumerate(L): lose(p, k, seed=20 + i)
        for i, x in enumerate((-.058, -.036, -.014, .012, .034, .056)): lose([(x, .128, -.034), (x * 1.15, .140, -.058), (x * 1.25, .134, -.086 - .006 * (i % 3))], 36, .040, .0050, 40 + i)
        for Q, w in s.facial(): g.short(Q, w, .04)
        s.cordring(o + [0, -.004, .002]); g.look(); g.write('idris')
class Kit(Dress):
    """the kit of a Wayfarer, one set: cloth that is folded away like a map and shows its creases, each layer a little shorter than the one below; brown leather on every edge; copper, always with the same row of scallops. Cut close: narrow above, tapering round the hips"""
    WORN = 'trousers coat tails under belts quiver scarf arms boots'; LEA = (.225, .132, .078); WOOL = (.175, .152, .128); METAL = COPPER; name = 'copper'
    def cloth(d, p, col, fold=(.112, .140), at=(.0, .0), deep=1.):
        """travel cloth that lies folded in a pack: sharp creases, every second field a shade darker"""
        weave(p, col, .0013, .045); x = (p.u - at[0]) / fold[0] + .5; y = (p.v - at[1]) / fold[1] + .5; f = (np.floor(x) + np.floor(y)) % 2; p.c *= (1 + .035 * (f - .5) * deep)[..., None]
        for q, w in ((x, fold[0]), (y, fold[1])): a = np.abs(q - np.round(q)) * w; k = np.exp(-(a / .0045) ** 2) * (.75 + .25 * p.noise(.03, 41, 2)); p.h += .0016 * k * deep; p.light(.22 * deep, np.exp(-(a / .0012) ** 2)); p.dark(.10 * deep, np.exp(-((a - .005) / .003) ** 2))
        p.h += .0010 * ridge(aniso(p.size, .10 * p.per, .014 * p.per, p.seed + 3, 2, .3), 1.4)
    def map_(d, p, m):
        """a map in brown ink: hills in lines, a road in dots, a river. m: where (0 to 1)"""
        n = p.noise(.055, 71, 3); a = np.abs(n * 3.2 - np.round(n * 3.2)); g = np.hypot(*np.gradient(n * 3.2)) * p.per; ink = smooth(.0011, .0005, a / (g + 1e-6)); p.tint((.70, .62, .47), m); p.tint(INK, ink * m * .55); w = p.noise(.10, 72, 2); gw = np.hypot(*np.gradient(w)) * p.per + 1e-6; p.tint((.26, .37, .38), smooth(.0022, .0012, np.abs(w - .15) / gw) * m * .7); r = p.noise(.13, 73, 2); gr = np.hypot(*np.gradient(r)) * p.per + 1e-6; p.tint((.55, .17, .09), smooth(.0014, .0008, np.abs(r + .1) / gr) * (np.sin((p.u + p.v) * 2 * np.pi / .010) > -.2) * m * .8)
    def scallops(d, p, x, y, r=.0085, m=1.):
        """the row of copper scallops. x: along it, y: how far below its straight edge"""
        q = (x / (2 * r)) % 1. * 2 * r - r; e = np.maximum(np.hypot(q, y - r * .55) - r * .97, -y); k = smooth(.0003, -.0004, np.where(y < r * .55, np.maximum(-y, np.abs(q) * 0 - 1), e)) * (y > 0) * m; p.tint(COPPER, k); p.m = np.where(k > .5, .9, p.m); p.r = np.where(k > .5, .40, p.r); p.h += .0017 * k; g = np.abs(np.hypot(q, y - r * .4) - r * .52); p.h -= .0008 * smooth(.0010, .0004, g) * k; p.dark(.35, smooth(.0012, .0004, g) * k); return k
    def coat(d):
        """wrapped over: three layers, each edge a finger's breadth behind the last, held by three copper buckles"""
        s, A = d.s, d.A; U = d.U; w = lambda P, u=0, v=0: d.wt(P); V1 = d.v(d.z(1.078)); p = Sheet((-U, U, 0, V1), 1400, 1); d.cloth(p, IVORY); a, b = np.array([.050, .030]), np.array([-.118, d.v(d.z(1.12))]); t = (b - a) / np.linalg.norm(b - a); e = -((p.u - a[0]) * t[1] - (p.v - a[1]) * t[0]) * -1; f = smooth(.33, .27, p.u) * (p.u > -.30)
        for i, (o, up) in enumerate(((-.046, .0024), (-.023, .0024), (0., .0034))):
            q = e - o; k = smooth(-.0003, .0008, q) * f; p.h += up * k; p.dark(.50, smooth(-.0045, 0, q) * (q < 0) * f); p.c *= (1 + ((-.16, .09, .13)[i]) * k)[..., None]
            if i < 2: st = (np.abs(q - .0045) < .0006) & (np.sin(p.v * 2 * np.pi / .006) > -.3); p.tint(INK, st * f * .7)
        k = smooth(.0088, .0080, e) * smooth(-.0004, .0004, e) * f; p.tint(np.array(d.LEA) * 1.05, k); p.h += .0010 * k; p.r = np.where(k > .5, .62, p.r); st = (np.abs(e - .0068) < .0006) & (np.sin(p.v * 2 * np.pi / .006) > -.3); p.tint(d.LINE, st * f * .8)
        for x in (U * .53, -U * .53): sm = np.abs(p.u - x); groove(p, sm, .0018, .0010); p.dark(.35, smooth(.002, 0, sm))
        sm = np.minimum(np.abs(p.u - U), np.abs(p.u + U)); groove(p, sm, .0018, .0010); p.age(.30, .25, .003); A.put('coat', p, d.tun, .008, off=.001, wt=w, keep=.6); d.cu = d.tun.out(.0110, 1.6)
        for v in (.165, .245, .325):
            u = a[0] + t[0] / t[1] * (v - a[1]); d.strap('coat_strap', d.cu, (u - .075, u + .052, v - .0095, v + .0095), w, .0015, seed=6); d.buckle(d.cu, (u + .010, v), .0135, .0135, w, .0085, .0023)
    def tails(d):
        """below the belt: two halves that hang close and end above the knee, the front corner of each turned back so that the map drawn inside shows; over them a shorter layer, cut aslant"""
        s, A = d.s, d.A; top = d.v(d.z(1.10)); d.sk = sk = hang(d.tun, top, .60, .115, .003, .016); U = d.U; L_ = .455; u = np.linspace(.0, U, 58); v = np.linspace(0, L_ + .02, 56); G = sk.at(*np.meshgrid(u, v))[0]; G[:, 0, 0] = 0; G[:, -1, 0] = 0; pin = np.zeros(G.shape[:2]); pin[:3] = 1; pin[:, 0] = np.maximum(pin[:, 0], .25); pin[:, -1] = np.maximum(pin[:, -1], .25)
        D = drape(G, flat(u - U / 2, v, lambda v: 1 + .42 * v), pin, d.solid[:1] + d.solid[1:2], frames=40, bend=9., stiff=25., mass=.5, thick=.004, self_=False); left = Chart(D, u, v); d.half = {'L': left, 'R': mirror(left)}; [d.solid.append((c.G.reshape(-1, 3), grid(*c.G.shape[:2], False))) for c in d.half.values()]; 
        for sd, L in ((1, 'L'), (-1, 'R')):
            w = lambda P, u=0, v=0, sd=sd: d.legs(P, own=sd)
            for i, (a, b) in enumerate(((.004, U * .53), (U * .54, U - .004))):
                a, b = sorted((a * sd, b * sd)); p = Sheet((a, b, 0, L_ + .02), 1300, 51 + i); d.cloth(p, IVORY * (.97 if i else 1.), at=(a, 0)); x = np.abs(p.u - (a + b) / 2); h_ = (b - a) / 2; hem = L_ - .03 * (np.abs(p.u) / U) * (1 if not i else 0) - .015 * i; q = np.minimum(h_ - .001 - x, hem - p.v); p.on = q > 0; soil(p, hem - p.v, .0); bind(p, np.where(p.v < .03, h_ - .001 - x, q), .0080, d.LEA)
                if not i:   # the corner, turned back
                    fr = np.abs(p.u) - .004; c = .118 - fr - (hem - p.v) * .62; k = smooth(-.0003, .0008, c) * p.on; p.dark(.45, smooth(-.006, 0, c) * (c < 0)); d.map_(p, k); p.h = p.h * (1 - k) + .0036 * k; q2 = smooth(.0060, .0053, c) * k; p.tint(np.array(d.LEA), q2); p.h += .0008 * q2
                p.age(.30, .25, .003); A.put('tails', p, d.half[L], .009, wt=w, keep=.6, back=.005, fold=.6)
            a, b = sorted((.010 * sd, U * .80 * sd)); p = Sheet((a, b, 0, .30), 1300, 57); d.cloth(p, IVORY * 1.03, at=(a, .03)); hem = .285 - .30 * np.clip(np.abs(p.u) - .010, 0, 1) - .012 * np.abs(((np.abs(p.u) / .118) % 1.) - .5) * 2; q = np.minimum(np.minimum(np.abs(p.u) - .0105, U * .80 - .001 - np.abs(p.u)), (hem - p.v) * .93); p.on = q > 0; bind(p, np.where(p.v < .03, np.abs(p.u) - .0105, q), .0070, d.LEA); st = (np.abs(q - .016) < .0006) & (np.sin((p.u + p.v) * 2 * np.pi / .006) > -.3); p.tint(INK, st * .6); p.age(.30, .25, .003); A.put('overskirt', p, d.half[L].out(.0125, 1.2), .008, wt=w, keep=.6, back=.0035, fold=.4)
    def under(d):
        """what one sees between the halves when he strides out: a panel of the darker cloth, before and behind"""
        U = d.U; l, m = d.half['L'], d.half['R']
        for a, b in ((m, l), (l, m)): two = Chart(np.concatenate([a.G[:, :-1], b.G], 1), np.concatenate([a.u[:-1] - a.u[-1], b.u - b.u[0]]), l.v); w = .058; u = np.linspace(-w, w, 24); v = np.linspace(0, .43, 40); G, N = two.at(*np.meshgrid(u, v)); G = G - N * .014; G = np.stack([ND.gaussian_filter(G[..., k], (3, 4), mode='nearest') for k in range(3)], -1); p = Sheet((-w, w, 0, .43), 1100, 47); d.cloth(p, DEEP * .72); soil(p, .43 - p.v); bind(p, .43 - p.v, .008, d.LEA); d.A.put('under', p, Chart(G, u, v), .010, wt=lambda P, u, v: d.legs(P, .15), keep=.6)
    def legs(d, P, wide=.05, own=0):
        """longer than Rhea's: it has to go with the thighs. own: a half of the coat goes with its own leg and with no other, so the slits open when he strides out"""
        s = d.s; k = .82 * smooth(d.z(1.06), d.z(.70), P[:, 2]); l = np.full(len(P), .5 + .5 * own) if own else smooth(-wide, wide, P[:, 0]); w = np.zeros((len(P), len(s.B))); w[:, s.B.index('spine05')] = 1 - k; w[:, s.B.index('upperleg01.L')] = k * l; w[:, s.B.index('upperleg01.R')] = k * (1 - l); return w
    def belts(d):
        """one belt with a scalloped clasp; on his left a flat case for maps, and two of them rolled beside it"""
        s, A = d.s, d.A; U = d.U; w = lambda P, u=0, v=0: s.weigh(P, 10, ('spine05', 'spine04', 'spine03')); ex = d.ex_(); mid = lambda u: d.v(d.z(1.094)) + .006 * np.cos(u / U * np.pi); ch = ring(ex.out(0, 2.), -U, U, mid, .054); p = Sheet((-U, U, -.025, .025), 1700, 22); p.h += .0050; leather(p, d.LEA, .004, .0055)
        d.scallops(p, p.u, p.v + .0125, .0080, (np.abs(p.u) > .055) & (np.abs(p.u) < U * .62)); p.age(.35, .45); A.put('belt', p, ch, .006, off=.0205, wt=w, keep=.6); d.buckle(ch, (0, 0), .029, .030, w, .0275, .0036)
        d.pouch(.215, d.z(1.050), .100, 25); d.pouch(-.225, d.z(1.052), .076, 26)
        for k, (u, ln, r, up) in enumerate(((.300, .205, .0150, .050), (.332, .175, .0125, .042))):
            P, N = ex.at(np.array([u, u + .010]), np.array([d.v(d.z(1.10) + up), d.v(d.z(1.10) + up - ln)])); a, b = P[0] + N[0] * [1, 1, 0] * .046, P[1] + N[1] * [1, 1, 0] * .056; t = (b - a) / np.linalg.norm(b - a); no = N[0] - t * (N[0] @ t); no /= np.linalg.norm(no); x = np.cross(no, t); v = np.linspace(0, ln, 30); an = np.linspace(-np.pi, np.pi, 25); rr = r * np.where(v < .003, .3 + .7 * v / .003, np.where(v > ln - .003, .3 + .7 * (ln - v) / .003, 1.)); rr[0] = rr[-1] = .002; G = a + v[:, None, None] * t + (np.sin(an)[None] * rr[:, None])[..., None] * x + (np.cos(an)[None] * rr[:, None])[..., None] * no; c = Chart(G, an * r, v); c = c if c.N[15, 12] @ no > 0 else Chart(G[:, ::-1], an * r, v)
            p = Sheet((-np.pi * r, np.pi * r, 0, ln), 1900, 95 + k); weave(p, (.66, .575, .43), .0009, .05); d.map_(p, np.ones(p.size) * .9); [p.dark(.55, smooth(.005, .001, q) * .8) for q in (p.v, ln - p.v)]; tie = np.abs(p.v - ln * .60) < .008; p.tint(d.LEA, tie); p.h += .0022 * tie; p.age(.3, .3); A.put('map', p, c, .005, wt=w, keep=.7)
    def quiver(d):
        """the arrow case lies across the small of his back, mouth to the right and a little higher, so that nothing stands above his shoulders (the Bible: "keeps his back silhouette low")"""
        s, A = d.s, d.A; P, N = d.ex_().at(np.array([d.U]), np.array([d.v(d.z(1.095))])); y = P[0, 1] + .024; z = d.z(1.095); a, b = np.array([-.285, y + .040, z + .052]), np.array([.262, y + .040, z - .040]); t = (b - a) / np.linalg.norm(b - a); no = np.array([0, 1., 0]); x = np.cross(no, t); L_ = np.linalg.norm(b - a); R = .0400; an = np.linspace(-np.pi, np.pi, 41)
        v = np.concatenate([np.linspace(-.05, 0, 6), np.linspace(.004, L_, 60)]); q = np.clip(v / L_, 0, 1); r = R * np.interp(q, [0, .02, .10, .8, .97, 1], [1.10, 1.13, 1.0, .88, .80, .02]); m = v < 0; r[m] = R * .98; ax = np.where(m, -v, v); ax[0] = .05; r[0] = .001; G = a + ax[:, None, None] * t + (np.sin(an)[None] * r[:, None])[..., None] * x + (np.cos(an)[None] * r[:, None])[..., None] * no * .92; c = Chart(G, an * R, v); c = c if c.N[40, 20] @ no > 0 else Chart(G[:, ::-1], an * R, v); w = lambda P, u=0, v=0: s.weigh(P, 10, ('spine05',)); U = np.pi * R
        p = Sheet((-U, U, -.05, L_), 1700, 61); leather(p, d.LEA, 0., 0); inn = p.v < 0; p.c = np.where(inn[..., None], p.c * .25, p.c); f = p.noise(.05, 3, 2); p.c *= (1 + .05 * f)[..., None]
        for y0, h_ in ((.004, .017), (L_ * .52, .017), (L_ - .060, .017)): d.scallops(p, p.u, p.v - y0, U / 14); k = (p.v > y0 - .003) & (p.v < y0 + .002); p.tint(COPPER, k); p.m = np.where(k, .9, p.m); p.r = np.where(k, .4, p.r); p.h += .0016 * k
        for y0 in (L_ * .22, L_ * .74): k = smooth(.0118, .0108, np.abs(p.v - y0)); p.h += .0035 * k; p.tint(np.array(d.LEA) * .72, k); st = (np.abs(np.abs(p.v - y0) - .0085) < .0006) & (np.sin(p.u * 2 * np.pi / .006) > -.3); p.tint(d.LINE, st * .8)
        d.map_(p, .0 * p.v); p.age(.40, .5); A.put('quiver', p, c, .006, wt=w, keep=.6, shade=.8); g = r_(8); M_ = []
        for i in range(8):
            o = a + (x * np.cos(i * 2.4) + no * np.sin(i * 2.4)) * R * .72 * ((i + .5) / 8) ** .5; ln = g.uniform(.095, .130); e = o - t * ln + (x * np.cos(i * 2.4) + no * np.sin(i * 2.4)) * .008; f = (e - o) / np.linalg.norm(e - o); V, F = rod(np.array([o + t * .03, e]), .0036, 6, up=no); M_.append((V, F, w(V))); col = (IVORY * 1.05, OCHRE * .95, np.array([.20, .15, .12]))
            for j in range(3):
                an_ = i * 1.3 + j * 2.094; h_ = x * np.cos(an_) + no * np.sin(an_); h_ = h_ - f * (h_ @ f); h_ /= np.linalg.norm(h_); q0 = e - f * .012; rows = [q0 - f * .062 * k for k in np.linspace(0, 1, 6)]; G = np.array([[o_ + h_ * .003, o_ + h_ * (.003 + .0125 * hh)] for o_, hh in zip(rows, (.35, 1, 1, .8, .45, .05))]); G = np.stack([G[:, 0], (G[:, 0] + G[:, 1]) / 2, G[:, 1]], 1); ch = Chart(G, np.linspace(-.006, .006, 3), np.linspace(0, .062, 6)); p = Sheet((-.006, .006, 0, .062), 1700, 63 + i); p.c[:] = col[(i + (j > 0)) % 3 if j == 0 else i % 3]; k = np.abs(np.sin((p.v + p.u * .8) * 2 * np.pi / .0028)); p.dark(.25, k); p.r[:] = .85; A.put('feather', p, ch, .012, bone='spine05', keep=1., shade=.4)
        o_ = 0; V, F, W = [], [], []
        for a_, f_, w_ in M_: V.append(a_); F.append(f_ + o_); W.append(w_); o_ += len(a_)
        s.add('shafts', np.concatenate(V), np.concatenate(F), np.zeros((o_, 2)) + .5, H.material('wood', srgb((.42, .30, .19)), .7), np.concatenate(W))
    def scarf(d):
        """ochre, wound twice and pinned on his left; both ends go back over that shoulder and hang down behind, clear of the string"""
        s, A = d.s, d.A; Z = d.z; n = 129; th = np.linspace(-np.pi, np.pi, n); front = .5 + .5 * np.cos(th); R = []; dy = -.012
        for rx, ry, y, z, dr in ((.058, .062, -.022, 1.592, .030), (.066, .070, -.024, 1.612, .034), (.084, .088, -.026, 1.604, .040), (.103, .102, -.028, 1.574, .048), (.112, .108, -.026, 1.540, .058), (.104, .100, -.022, 1.512, .060), (.090, .088, -.018, 1.506, .054)): rx, ry = rx * .94, ry * .94; R.append(np.stack([np.sin(th) * rx, y + dy - np.cos(th) * (ry + .012 * front), Z(z) - dr * front ** 1.6 + .008 * np.sin(th * 1. + .6)], 1))
        R = np.array(R); G = np.stack([line(R[:, j], 64) for j in range(n)], 1); G = np.stack([ND.gaussian_filter1d(G[..., k], 2.2, axis=0, mode='nearest') for k in range(3)], -1); G[:, -1] = G[:, 0]; ln = np.linalg.norm(np.diff(G[32], axis=0), axis=1).sum() / 2; v = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(G[:, n // 2], axis=0), axis=1))]); ch = Chart(G, th / np.pi * ln, v); ch = ch if ch.N[32, n // 2][1] < 0 else Chart(G[:, ::-1], th / np.pi * ln, v); p = Sheet((-ln, ln, 0, v[-1]), 1500, 31); weave(p, OCHRE, .0020, .06)
        # four windings, each lying over the next like a pipe with a soft edge: that is in the shape itself; only the small folds are drawn. No wavy dark lines, they look like grown wood
        wound = lambda u, v_: v_ / v[-1] * 4.4 + .62 * np.sin(u / ln * np.pi + .8) + .20 * np.sin(u / ln * 2 * np.pi - .4) + .07 * np.sin(u / ln * 5 * np.pi + 1.); lump = lambda X: (lambda f: np.sin(np.pi * np.clip(f, 0, 1) ** .72) ** .75)(X - np.floor(X)); u_, v_ = np.meshgrid(ch.u, ch.v); ends = smooth(0, .012, v_) * smooth(v[-1], v[-1] - .012, v_); ch = Chart(ch.G + ch.N * (.0085 * lump(wound(u_, v_)) * ends)[..., None], ch.u, ch.v)
        X = wound(p.u, p.v); f = X - np.floor(X); big = lump(X); small = ridge(aniso(p.size, .11 * p.per, .011 * p.per, 5, 2, .12), 1.6); p.h += .0012 * small + .0010 * big; p.dark(.42, smooth(.30, 0, big)); p.dark(.10, 1 - small); p.light(.10, small * big, (.80, .56, .24)); hem = f - .10; p.tint(IVORY * .9, (np.abs(hem) < .022) * .8); p.tint(INK * 1.3, (np.abs(hem - .055) < .010) * .8); p.age(.20, .1, .003); hold = lambda P, u=0, v=0: s.weigh(P, 8, ('spine01', 'neck01')); A.put('scarf', p, ch, .0055, wt=hold, keep=.6, soft=.0016)
        for i, (x0, W, z1, seed, off) in enumerate(((.062, .066, 1.135, 33, .0), (.026, .058, 1.235, 34, .010))):
            bk = lambda z: float(np.interp(z, [1.0, 1.10, 1.25, 1.35, 1.42, 1.48, 1.54], [.070, .058, .068, .073, .071, .053, .030])) + .026; zs = [1.556, 1.520, 1.46, 1.38, 1.28, (1.28 + z1) / 2, z1]; P = np.array([[x0 * .8 + .012 * k / 6, max(bk(Z(z)), .074 if k < 2 else 0) + off + (.012 if k == 0 else 0), Z(z)] for k, z in enumerate(zs)]); P = line(P, 50); L_ = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); v = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); u = np.linspace(-W, W, 30); q = u / W; k = v / L_; nar = np.interp(k, [0, .12, .35, 1], [.45, .55, .80, 1.])[:, None]; G = P[:, None] + np.stack([u[None] * nar * .82, 0 * u[None] * nar, 0 * u[None] * nar], -1); wv = (np.sin(q * 6.4 + 1.1 + i * 2 + .5 * k[:, None]) * .6 + np.sin(q * 11. - .7 * k[:, None] + i) * .3) * (.0095 - .003 * k[:, None]); G[..., 1] += wv + .010 - .10 * np.maximum(np.abs(G[..., 0]) - .10, 0); G[..., 0] += .010 * np.sin(k * 5.)[:, None] * k[:, None]; ch = Chart(G, u, v); ch = ch if ch.N[25, 15][1] > 0 else Chart(G[:, ::-1], u, v)
            p = Sheet((-W, W, 0, L_), 1500, seed); weave(p, OCHRE, .0016, .05); e = np.minimum(W - .001 - np.abs(p.u), L_ - .030 - p.v); fr = (p.v > L_ - .030) & (np.sin(p.u * 2 * np.pi / .0065 + .8 * p.noise(.01, 7, 2)) > -.15); p.on = (np.abs(p.u) < W - .001) & ((p.v < L_ - .030) | (fr & (p.v < L_ - .003 - .010 * np.abs(p.noise(.006, 9, 1)))))
            for q0, wd, c in ((.012, .0035, IVORY * .9), (.022, .0016, INK * 1.3), (.034, .0070, IVORY * .9), (.046, .0016, INK * 1.3)): m = np.abs(L_ - .030 - p.v - q0) < wd; p.tint(c, m * .85)
            soil(p, L_ - p.v); p.age(.25, .1, .003); hold2 = lambda P, u=0, v=0: d.only(P, 'spine02', 'spine01'); A.put('scarf_end', p, ch, .006, wt=hold2, keep=.7, back=.0022, fold=.9, soft=.0024)
        P, N = Chart(R[2:5], th / np.pi * ln, np.linspace(0, .06, 3)).at(np.array([ln * .30]), np.array([.030])); n_ = np.array([np.sin(np.pi * .30), -np.cos(np.pi * .30), .15]); c = P[0] + n_ * .010; a_ = np.linspace(0, 2 * np.pi, 24, endpoint=False); x_ = np.cross(n_, [0, 0, 1.]); x_ /= np.linalg.norm(x_); y_ = np.cross(x_, n_); r = .0155 * (1 + .10 * np.abs(np.cos(a_ * 4))); V, F = rod(c + (np.cos(a_) * r)[:, None] * x_ + (np.sin(a_) * r)[:, None] * y_, .0027, 8, True, up=n_); d.M.append((V, F, hold(V))); V, F = rod(np.array([c - x_ * .026 - y_ * .006, c + n_ * .004, c + x_ * .024 + y_ * .006]), .0017, 6, up=n_); d.M.append((V, F, hold(V)))
    def shoulder(d, L, sd):
        """one piece from the neck over the shoulder to a third of the way down the arm: it lies over the seam where sleeve and coat meet, cut in points"""
        s, A = d.s, d.A; J = lambda n: s.J[f'{n}.L'][0]; a, b = J('upperarm01'), J('lowerarm01'); P = line([[.050, a[1] + .006, d.z(1.462)], [.115, a[1] + .004, d.z(1.468)], a + [0, 0, .004], a * .72 + b * .28, a * .42 + b * .58], 60); ch = tube(s.bvh, P, np.array([0, 0, 1.]), n=72, soft=(2.2, 1.6), arc=30, reach=.30)
        ch = ch.out(.0235 if sd > 0 else .0175, 2.4) # the coat is three layers thick on his left
        ch = ch if sd > 0 else mirror(ch); V = float(ch.v[-1]); W = .165; p = Sheet((-W, W, .012, V * .80), 1400, 15); d.cloth(p, IVORY * 1.02, (.110, .110), (0, .03))
        x = np.abs(p.u); hem = V * .78 - .20 * x - .010 + .018 * np.abs(((p.u / .055) % 1.) - .5) * 2; side = W - .012 - x - .16 * smooth(V * .35, 0, p.v) * .25; q = np.minimum(side, (hem - p.v) * .93); q = np.minimum(q, (p.v - .013) * 1.2); p.on = q > 0; bind(p, q, .0070, d.LEA); st = (np.abs(q - .015) < .0006) & (np.sin((p.u + p.v) * 2 * np.pi / .006) > -.3); p.tint(INK, st * .6); p.age(.30, .25, .003); A.put('shoulder', p, ch, .007, wt=lambda P, u, v: s.weigh(P, 12, soft=True), keep=.65, back=.004, fold=.3)
    def arms(d):
        """left and right alike: the coat's sleeve to the elbow, a finer one down to the wrist, a bracer of leather with scallops; two fingers of the right hand in leather, for the string"""
        s, A = d.s, d.A; hide = H.material('hide', srgb(np.array(d.LEA) * .85), .62)
        for sd, L in ((1, 'L'), (-1, 'R')):
            ch = d.armc(L); el, wr, kn = d.el, d.wr, ch.v[-1]; U = ch.u[-1]; w = lambda P, u=0, v=0: s.weigh(P, 10, soft=True); fore = lambda P, u=0, v=0: s.weigh(P, 6, (f'lowerarm01.{L}', f'lowerarm02.{L}'))
            e = el - .020; sl = ch.out(.0085, 2.); sl = Chart(sl.G + sl.N * (.006 * smooth(e - .10, e, sl.v))[:, None, None], sl.u, sl.v); p = Sheet((-U, U, 0, e + .001), 1300, 11 + (sd > 0)); d.cloth(p, IVORY, (.100, .120), (0, .02)); bind(p, e - p.v, .0085, d.LEA); st = (np.abs(e - p.v - .018) < .0006) & (np.sin(p.u * 2 * np.pi / .006) > -.3); p.tint(INK, st * .6); p.age(.30, .25, .003); A.put('sleeve', p, sl, .008, wt=w, keep=.6, back=.004)
            d.shoulder(L, sd)
            p = Sheet((-U, U, e - .025, wr + .010), 1500, 12); weave(p, DEEP, .0013, .05); pk = ridge(aniso(p.size, .09 * p.per, .012 * p.per, 23, 2, .2), 1.4); p.h += .0018 * pk * smooth(.05, .02, np.abs(p.v - el)) + .0006 * pk; p.age(.30, .15); A.put('linen', p, ch.out(.0045, 1.4), .006, wt=w, keep=.55, fold=.4)
            y0, y1 = el + .055, wr - .010; W = .074; g = Sheet((-W, W, y0, y1), 1900, 13); g.h += .0030; r = .016; cx, cy = np.maximum(np.abs(g.u) - (W - .002 - r), 0), np.maximum(np.abs(g.v - (y0 + y1) / 2) - ((y1 - y0) / 2 - .002 - r), 0); q = np.minimum(np.minimum(W - .002 - np.abs(g.u), (y1 - y0) / 2 - .002 - np.abs(g.v - (y0 + y1) / 2)), np.where((cx > 0) & (cy > 0), r - np.hypot(cx, cy), 9.)); g.on = q > 0; leather(g, d.LEA, .003, .0055); d.scallops(g, g.u, g.v - y0 - .012, .0082, np.abs(g.u) < W - .012); d.scallops(g, g.u, y1 - .012 - g.v, .0082, np.abs(g.u) < W - .012)
            for x in (-.020, 0, .020): k = groove(g, np.abs(g.u - x) + 9 * (np.abs(g.v - (y0 + y1) / 2) > (y1 - y0) / 2 - .034), .0020, .0012); g.dark(.35, k)
            g.age(.4, .55); A.put('bracer', g, ch.out(.0085, 2.2), .005, wt=fore, keep=.55, back=.004); G = ch.out(.0075, 1.4); G = Chart(G.G + G.N * (.0045 * smooth(.088, .070, np.abs(G.u)))[None, :, None], G.u, G.v)
            for y in (y0 + .040, (y0 + y1) / 2 + .004, y1 - .040): d.strap('bracer_strap', G, (-U, U, y - .0070, y + .0070), fore, .0016, buckle=sd * .088)
            p = Sheet((-U, U, wr - .004, kn), 1700, 19); bandage(p, DEEP * .80, .020, .3 * sd, 3); p.age(.35, .2); A.put('palm', p, ch.out(.0022, .6), .005, wt=w, keep=.7)
        for b in ('finger2-1.R', 'finger3-1.R', 'finger1-2.L'):   # what the string and the arrow touch
            keep = s.bones(b)[s.q].min(1) > .55; ids, inv = np.unique(s.q[keep], return_inverse=True); V = s.X[ids]; no = s.normal(V); s.add('stall', V + no * .0011, [[int(i) for i in dict.fromkeys(f)] for f in inv.reshape(-1, 4).tolist()], np.zeros((len(V), 2)) + .5, hide, s.w[ids])
    def shin(d, L, sd, ch, va, U, w):
        """wrapped from the ankle to below the knee, a cord crossed over it, tied off with one strap"""
        A = d.A; y0, y1 = .010, va + .012; p = Sheet((-U, U, y0, y1), 1500, 85); bandage(p, DEEP * .92, .036, .35 * sd, 5); x = p.u / U * np.pi; h = (y1 - y0) / 3.
        for s_ in (1, -1): q = ((p.v - y0) / h + s_ * x / (2 * np.pi)) % 1.; q = np.minimum(q, 1 - q) * h; k = smooth(.0042, .0034, q); p.h += .0030 * np.sqrt(np.clip(1 - (q / .0042) ** 2, 0, 1)); p.tint(np.array(d.LEA) * .9, k); p.dark(.40, smooth(.008, .004, q) * (1 - k))
        p.tint((.33, .27, .20), .35 * smooth(y0 + .08, y1, p.v) * smooth(-1., 1., p.noise(.03, 8, 3))); p.age(.35, .25); A.put('wraps', p, ch.out(.0035, 1.2), .006, wt=w, keep=.6, back=.003); d.strap('wrap_strap', ch.out(.0062, 1.4), (-U, U, y0 + .010, y0 + .025), w, .0016, buckle=sd * .070)
def build():
    s = Idris(); on = os.environ.get('ONLY', 'head hair hands dress').split()
    for k in ('head', 'hair', 'hands'):
        if k in on: getattr(s, k)()
    if 'dress' in on: d = Kit(s); d.A.close()
    finish(s); P = [('clavicle.R', 'y', -4), ('upperarm01.R', 'y', -26), ('upperarm01.R', 'x', 5), ('lowerarm01.R', 'x', 5), ('lowerarm01.R', 'y', 4), ('upperarm01.L', 'y', 25), ('lowerarm01.L', 'y', 8), ('upperarm01.L', 'x', -5), ('lowerarm01.L', 'x', -8), ('upperleg01.R', 'y', -2), ('upperleg01.L', 'y', 3), ('upperleg01.L', 'x', -7), ('lowerleg01.L', 'x', 7), ('neck02', 'z', 7), ('head', 'z', 8), ('head', 'y', -4), ('spine03', 'z', -5)]
    for L in 'LR':
        for f in (2, 3, 4, 5):
            for j, a in ((1, 20), (2, 32), (3, 20)): P.append((f'finger{f}-{j}.{L}', 'curl', a + 3 * f))
    bpy.context.scene['pose'] = json.dumps(P); return s
