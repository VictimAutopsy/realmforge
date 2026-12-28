"""The surfaces of the town. python surfaces.py <out folder> [names]: makes <name>.c.webp (colour) and <name>.n.webp (red and green: which way it leans, blue: how open it lies), and index.json"""
import sys, os, json, numpy as np
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from surf import *
def stones(cell, seed, joint, high, scale, pal, f=.5, round_=.018, rough=.004, moss=0., crack=.25, topv=(.55, 1.), hue=.5, k=5):
    n1, n2 = noise(seed + 50, 8, 90, 1.3), noise(seed + 51, 40, 300, 1.); d = cell.d + n1 * joint * .28 + n2 * joint * .1; e = np.clip((d - joint) / round_, 0, 1); dome = np.sqrt(np.clip(1 - (1 - e) ** 2, 0, 1)); fac = cell.facets(seed, k, f, topv)
    ch = ridged(seed + 3, 5, 40) ** 3 * ss(.05, .0, cell.d - joint * 1.6) * cell.per(seed + 4, 0, 1); web = voronoi(relax(26, seed + 5, 1), *warp(seed + 17, .012, 4, 40)); cr = ss(.0022, .0006, web.d) * (cell.per(seed + 6) < crack); h = high * dome * np.clip(fac, .1, 1.3) - high * .35 * ch * dome - high * .3 * cr * dome + rough * (noise(seed + 7, 20, 220, 1.) * .5 + noise(seed + 8, 4, 30, 1.5) * .8) * (.3 + .7 * dome)
    P = hexc(*pal[0]); c = P[(cell.per(seed + 10) * len(P)).astype(int)]; v = 1 + (cell.per(seed + 11) - .5) * hue; tone = noise(seed + 12, 2, 10, 1.6) * .10 + noise(seed + 13, 8, 60, 1.2) * .07 + np.clip(fac - .8, -.4, .4) * .5; c = c * (v * (1 + tone))[..., None]
    c = mixc(c, c * [1.14, .98, .8], ss(.3, 1.6, noise(seed + 14, 3, 14, 1.5))); c = mixc(c, c * [.82, .92, 1.1], ss(.4, 1.6, noise(seed + 15, 3, 12, 1.5))); jo = hexc(pal[1])[0] * (1 + .15 * n2)[..., None]; c = mixc(jo, c, ss(.05, .45, e)); c = c * (1 - .45 * cr[..., None])
    if moss: m = ss(.2, 1.1, noise(seed + 16, 3, 40, 1.2) + (1 - e) * 1.5 - 1.1) * moss; c = mixc(c, hexc('5c6b3a')[0] * (1 + .3 * n2)[..., None], np.clip(m, 0, 1)); h = h + high * .1 * m
    return h, np.clip(c, .005, 1)
def warp(seed, a, lo=2, hi=10): return noise(seed, lo, hi, 1.8) * a, noise(seed + 1, lo, hi, 1.8) * a
def ashlar(): w = warp(11, .0035); return *stones(courses(7, 4.2, 5, *w, .34, .28, .16), 100, .0055, .055, 2.8, (['b8a988', 'a89a7e', 'c7b795', '9b9080', 'b39f7c', 'a99c8c'], '5f574c'), f=.32, round_=.016), 2.8
def rubble(): w = warp(21, .006); return *stones(voronoi(relax(52, 8, 3), *w, metric=1.45), 200, .0075, .07, 2.4, (['a3967e', '8f8674', 'b5a586', '7f7a72', 'a88f6e', '958a80'], '6d6354'), f=.42, round_=.03, moss=.35), 2.4
def castle(): w = warp(31, .0022); return *stones(courses(6, 3.4, 9, *w, .3, .2, .1), 300, .0035, .07, 4.8, (['cabd9f', 'bbae93', 'd3c5a4', 'b3a893', 'c4b28e'], '7a7060'), f=.24, round_=.01, crack=.18, hue=.34), 4.8
def cobble():
    r = rng(3); rows = 15; pts = []  # setts laid in rows that swing, each a little askew
    for j in range(rows):
        n = 11 + (j * 7 % 3 == 0); o = r.uniform()
        for i in range(n): pts.append([((i + o + r.uniform(-.13, .13)) / n) % 1, (j + .5 + r.uniform(-.12, .12)) / rows + .012 * np.sin((i + o) / n * 6.283 * 2)])
    w = warp(41, .003); h, c = stones(voronoi(np.array(pts) % 1, *w, metric=1.25), 400, .0048, .034, 2.2, (['8d8478', '9c9080', '7a7470', 'a5947c', '86796c', '938b86'], '4a4037'), f=.3, round_=.022, rough=.0022, moss=.18, crack=.1, topv=(.6, 1.)); s = noise(44, 2, 6, 2.); return h + .008 * s, c * (1 + .06 * s)[..., None], 2.2
def flags(): w = warp(51, .003); return *stones(voronoi(relax(22, 5, 2), *w), 500, .0045, .03, 2.6, (['b1a58f', 'a0967f', 'bfb296', '938b7e'], '5b5144'), f=.14, round_=.012, rough=.003, crack=.5, hue=.4), 2.6
def tiles(shape='round', rows=10, per=8, seed=600, pal=('b0563a', 'a14a32', 'c0683f', '8c4433', 'b76a4a', '9a5240'), scale=2.0, th=.024):
    """each row lies on the one below: thick at its lower end, and the one above throws its shadow on it"""
    r = rng(seed); wx, wy = warp(seed + 1, .0018, 2, 8); y = ((Y + wy) % 1) * rows; h = np.zeros((N, N)); id = np.zeros((N, N), int); done = np.zeros((N, N), bool); edge = np.zeros((N, N)); u0 = np.zeros((N, N)); v0 = np.zeros((N, N)); dep = np.zeros((N, N))
    for lay in range(2, -1, -1):  # rows further up lie on top and hang down over this one
        j = np.floor(y).astype(int) - lay + 1; top = y - j; tilt = r.uniform(-.05, .05, rows * per); xx = ((X + wx) % 1) * per + (j % 2) * .5; i = np.floor(xx).astype(int); u = xx - i - .5; k = (j % rows) * per + i % per; dy = r.uniform(-.09, .09, rows * per)[k]; v = top - dy + tilt[k] * u * 2
        low = 1.28 - (0 if shape == 'square' else .42 * (1 - np.sqrt(np.clip(1 - (u / .5) ** 2, 0, 1)))) - (r.uniform(size=rows * per)[k] < .07) * ss(.0, .5, u * r.choice([-1, 1], rows * per)[k]) * .16
        inn = (v < low) & (v >= -.12) & (np.abs(u) < .478 + .01 * noise(seed + 3, 10, 60)); new = inn & ~done if lay < 2 else inn
        if lay == 2: new = inn
        take = inn & (~done); pass_ = th * (.35 + .65 * np.clip(v / 1.28, 0, 1)) + r.uniform(-.004, .004, rows * per)[k] + (r.uniform(-.012, .012, rows * per)[k]) * u - .010 * (u * 2) ** 2; e = np.minimum(low - v, .478 - np.abs(u))
        h = np.where(take, pass_ - .010 * (1 - ss(0, .05, e)) + 0 * lay, h); id = np.where(take, k, id); edge = np.where(take, e, edge); u0 = np.where(take, u, u0); v0 = np.where(take, v, v0); done |= take
    n1, n2 = noise(seed + 7, 6, 50, 1.2), noise(seed + 8, 30, 250, 1.); h = np.where(done, h, 0) + .0014 * n1 + .0007 * n2; P = hexc(*pal); per_ = rng(seed + 9).uniform(size=rows * per); c = P[(per_[id] * len(P)).astype(int)] * (1 + (rng(seed + 10).uniform(-.22, .22, rows * per))[id] + .07 * n1)[..., None]; c = mixc(c, c * [.62, .66, .7], ss(.2, 1.5, noise(seed + 12, 2, 20, 1.4)) * .55); c = mixc(c, hexc('77804a')[0] * (1 + .25 * n2)[..., None], ss(.7, 1.7, noise(seed + 13, 3, 60, 1.1)) * .55); c = c * np.where(done, 1, .22)[..., None]; c = c * (.72 + .28 * ss(.0, .35, 1.28 - v0 + .2))[..., None]; return h, np.clip(c, .004, 1), scale
def roof(): return tiles()
def slate(): return tiles('square', 12, 9, 700, ('5b6577', '4c566a', '6b7488', '555a6c', '737a86', '4a5262'), 2.4, .016)
def grain(seed, sx, sy, knots=5, size=.05):
    """wood: the lines run along y and go round the knots"""
    r = rng(seed); xx = X + noise(seed, 1, 5, 2.) * .012; kn = np.zeros((N, N))
    for _ in range(knots): a, b = r.uniform(size=2); s = size * r.uniform(.5, 1.2); dx = (X - a + .5) % 1 - .5; dy = ((Y - b + .5) % 1 - .5) * .33; q = np.exp(-(dx * dx + dy * dy) / s ** 2 * 18); xx = xx + np.sign(dx) * q * s * .5; kn = np.maximum(kn, np.exp(-(dx * dx + dy * dy) / s ** 2 * 130))
    a = noise(seed + 1, 20, 260, .7, 1, 14); b = noise(seed + 2, 6, 60, 1., 1, 10); return at(a, xx, Y) * .55 + at(b, xx, Y) * .8, kn
def planks(n=6, seed=800, pal=('a5815a', '96724d', 'b48f66', '86664a', '9c7a5a'), scale=1.6, gap=.0045, cross=2.):
    r = rng(seed); w = r.uniform(.75, 1.25, n); xs = np.concatenate([[0], np.cumsum(w / w.sum())]); xx = (X + noise(seed + 3, 1, 5, 2) * .0012) % 1; c = np.clip(np.searchsorted(xs, xx, 'right') - 1, 0, n - 1); d = np.minimum(xx - xs[c], xs[c + 1] - xx); u = (xx - (xs[c] + xs[c + 1]) / 2) / (xs[c + 1] - xs[c]) * 2; off = r.uniform(size=n); g, kn = grain(seed + 5, 1, 1, 7, .05); g = at(g, X, Y + off[c]); kn = at(kn, X, Y + off[c])
    e = ss(gap * .5, gap * 2.6, d + noise(seed + 6, 6, 80, 1.2) * .0008); ends = np.zeros((N, N)); yj = r.uniform(size=n); dy = np.abs((Y - yj[c] + .5) % 1 - .5); e = np.minimum(e, ss(.0012, .005, dy)); nail = np.zeros((N, N))
    for s in (-1, 1): nail = np.maximum(nail, ss(.0065, .0045, np.hypot((np.abs(u) - .55) * (xs[c + 1] - xs[c]) / 2, ((Y - yj[c] + .5) % 1 - .5) - s * .022)))
    split = ss(1.7, 2.4, at(noise(seed + 8, 10, 60, .9, 1, 22), X, Y + off[c] * .7)); h = .014 * e * (1 + r.uniform(-.25, .25, n)[c]) - .003 * u * u - .0011 * g - .004 * split - .002 * kn + .0016 * nail; P = hexc(*pal); col = P[r.integers(0, len(P), n)[c]] * (1 + r.uniform(-.16, .16, n)[c] - .13 * g + noise(seed + 9, 2, 9, 1.6) * .07)[..., None]; col = mixc(col, col * [.5, .42, .4], np.clip(kn * 1.2 + split * .8, 0, 1)); col = mixc(col, col * [.9, .98, 1.1], ss(.3, 1.5, noise(seed + 10, 3, 20, 1.3))); col = mixc(hexc('241b16')[0] + 0 * col, col, ss(.0, .7, e)); col = mixc(col, hexc('3a3634')[0] + 0 * col, nail * .85); return h, np.clip(col, .004, 1), scale
def boards(): return planks()
def beam():
    """one hewn beam to a tile and a half: marks of the adze across, long cracks along. Kept light, its colour comes from the thing it is on"""
    g, kn = grain(901, 1, 1, 5, .07); cell = voronoi(relax(46, 77, 3), *warp(903, .01), metric=.62); adze = G(cell.facets(910, 3, .3, (.76, 1.)), 5); cr = ss(1.5, 2.3, noise(905, 8, 50, .9, 1, 26)); h = .012 * np.clip(adze, .2, 1.2) - .0018 * g - .011 * cr - .003 * kn + .002 * noise(906, 3, 20); c = hexc('a88d6e')[0] * (1 - .16 * g + .30 * (adze - .8) + noise(907, 2, 8, 1.6) * .08)[..., None]; c = mixc(c, c * [.42, .38, .4], np.clip(cr + kn * .8, 0, 1)); c = mixc(c, c * [.85, .95, 1.12], ss(.3, 1.5, noise(908, 2, 14))); return h, np.clip(c, .01, 1), 1.2
def plaster():
    s = noise(1001, 2, 14, 1.8); tr = at(noise(1002, 6, 70, 1.25, 1, 3.2), X + noise(1004, 1, 4, 2) * .05, Y + noise(1005, 1, 4, 2) * .05); tr2 = at(noise(1003, 6, 70, 1.25, 3.2, 1), X + .04 * s, Y); a = ss(-.5, .5, noise(1006, 2, 6, 1.6)); t = tr * a + tr2 * (1 - a); gone = ss(2.2, 2.4, noise(1007, 2, 26, 1.7)); web = voronoi(relax(30, 60, 1), *warp(1010, .02, 3, 30)); cr = ss(.0024, .0008, web.d) * ss(.9, 1.6, noise(1008, 2, 8, 1.6)); f = noise(1009, 60, 330, .8)
    h = .0032 * t + .006 * s * .6 + .0005 * f - .004 * cr; br, bc = stones(courses(15, 6, 61, 0, 0, .1, .1), 1100, .005, .022, 3.2, (['a68468', '9a7660', 'b0907a', '937466'], '8c8272'), f=.2, round_=.008); h = h * (1 - gone) + (br - .034) * gone; c = hexc('d9cfbd')[0] * (1 + .05 * t + .06 * s)[..., None]; c = mixc(c, c * [.80, .74, .66], ss(.5, 1.8, noise(1012, 2, 24, 1.4, 1, 4)) * .7); c = mixc(c, c * [1.06, 1.0, .9], ss(.2, 1.4, noise(1013, 2, 10))); c = c * (1 - .5 * cr)[..., None]; c = mixc(c, bc, gone); return h, np.clip(c, .01, 1), 3.2
def straw():
    h = np.zeros((N, N)) - 1; 
    for i in range(7): a = [(1, 26), (1, 20), (1, 30)][i % 3]; n = noise(1200 + i, 26, 210, .55, *a); t = at(n, X + (i - 3) * .06 * np.sin(Y * 6.283) , Y); h = np.maximum(h, t + i * .12)
    RG = .05 * noise(1220, 3, 20, 1.2) + .09 * noise(1223, 40, 260, .4, 1, 9); b = np.floor(Y * 5 + RG); fr = Y * 5 + RG - b; h2 = .012 * h + .05 * fr; c = hexc('b89a5e')[0] * (1 + .17 * h + .12 * noise(1221, 2, 10))[..., None]; c = mixc(c, c * [.45, .42, .42], ss(.12, .0, fr) * .8); c = mixc(c, c * [.72, .74, .78], ss(.3, 1.6, noise(1222, 2, 16))); return h2, np.clip(c, .01, 1), 2.0
def earth():
    s = noise(1301, 2, 12, 1.8); m = noise(1302, 8, 120, 1.25); peb = voronoi(relax(420, 90, 2), *warp(1303, .004, 4, 30)); on = peb.per(1304) < .30; r = peb.per(1305, .006, .017); p = np.sqrt(np.clip(1 - (1 - np.clip((peb.d + r - .0165) / r, 0, 1)) ** 2, 0, 1)) * on; h = .030 * s + .006 * m + .016 * p * np.clip(peb.facets(1306, 3, .3), .3, 1.2); lump_ = voronoi(relax(160, 91, 2), *warp(1310, .012, 4, 40)); h = h + .006 * ss(0, .02, lump_.d) * ss(-.5, 1, noise(1311, 2, 9))
    c = hexc('8a6f51')[0] * (1 + .13 * s + .10 * m)[..., None]; c = mixc(c, c * [1.18, 1.08, .92], ss(.1, 1.3, s)); c = mixc(c, c * [.66, .62, .62], ss(.2, 1.6, -s)); P = hexc('a19683', '8b8378', 'b3a287', '77716c'); c = mixc(c, P[(peb.per(1307) * 4).astype(int)] * (1 + .1 * m)[..., None], ss(.15, .6, p)); return h, np.clip(c, .01, 1), 3.4
def turf():
    h = np.zeros((N, N)); c = np.zeros((N, N, 3)); r = rng(1400); P = hexc('5f6f38', '4f6034', '77813f', '8a8a4a', '45552f', '6a7a3c'); z = np.full((N, N), -9.); s = noise(1401, 2, 10, 1.7)
    for i in range(3600):  # blades, one by one
        x, y, a, l = r.uniform(), r.uniform(), r.normal(-1.57, .75), r.uniform(.03, .065); k = 26; bend = r.normal(0, .5); t = np.linspace(0, 1, k); px = x + np.cumsum(np.cos(a + bend * t)) * l / k; py = y + np.cumsum(np.sin(a + bend * t)) * l / k; b = r.uniform(.0, 1.); col = P[r.integers(0, 6)] * r.uniform(.7, 1.3)
        for q in range(k):
            w = 3.4 * (1 - t[q]) + .8; cx, cy = px[q] * N, py[q] * N; x0, y0 = int(cx - w), int(cy - w); n = int(w * 2) + 2; ix = np.arange(x0, x0 + n); iy = np.arange(y0, y0 + n); gx, gy = np.meshgrid(ix, iy); on = (gx - cx) ** 2 + (gy - cy) ** 2 < w * w; v = b + t[q] * .6; a1, a2 = gy % N, gx % N; m = on & (v > z[a1, a2]); a1, a2 = a1[m], a2[m]; z[a1, a2] = v; c[a1, a2] = col * (.45 + .75 * t[q])
    bare = z < -5; c[bare] = hexc('4d4030')[0]; z = np.where(bare, -.3, z); h = .012 * z + .02 * s; c = c * (1 + .12 * s)[..., None]; c = mixc(c, c * [1.35, 1.15, .7], ss(.4, 1.6, noise(1405, 2, 14)) * .6); return h, np.clip(c, .004, 1), 1.8
def cloth():
    k = 128; u, v = X * k, Y * k; over = ((np.floor(u) + np.floor(v)) % 2).astype(bool); a = np.abs(np.sin(np.pi * u)); b = np.abs(np.sin(np.pi * v)); th = 1 + .22 * noise(1501, 20, 200, .8, 1, 20); th2 = 1 + .22 * noise(1502, 20, 200, .8, 20, 1); w = np.where(over, a * th + .35 * b, b * th2 + .35 * a); f = noise(1503, 2, 9, 1.8, 1, 2.6); h = .0011 * w + .010 * f; c = hexc('d8d0c4')[0] * (.80 + .16 * w + .05 * f + .03 * noise(1504, 6, 50))[..., None]; c = mixc(c, c * [.8, .76, .72], ss(.6, 1.9, noise(1505, 2, 20)) * .6); return h, np.clip(c, .01, 1), 1.0
def iron():
    cell = voronoi(relax(150, 95, 3), *warp(1601, .006)); f = cell.facets(1610, 2, .7, (.6, 1.)); n = noise(1602, 10, 200, 1.1); h = .004 * np.clip(f, 0, 1.2) + .0005 * n; c = hexc('6a6a70')[0] * (1 + .35 * (f - .8) + .06 * n)[..., None]; c = mixc(c, hexc('7a4a30')[0] * (1 + .2 * n)[..., None], ss(.8, 1.9, noise(1603, 3, 60, 1.2)) * .7); return h, np.clip(c, .01, 1), .8
def painted():
    """boards under paint that has come off along the edges and the grain. The colour comes from the thing"""
    h, c, s = planks(5, 1700, ('9c7f60', '8e7256', 'a88a68'), 1.0, .005); lum = c.mean(2); n = noise(1711, 6, 150, 1.15, 1, 5); cu = np.clip((h - G(h, 7)) / .0022, -1, 1); off = ss(.55, .85, n * .34 + cu * .7 + noise(1712, 2, 8) * .22); joint = ss(.004, .012, h); p = hexc('dcd8d0')[0] * (.86 + .4 * (lum - lum.mean()) / lum.mean() * .35 + .05 * n)[..., None]; c = mixc(p * (.12 + .88 * joint)[..., None], c * .75, off); return h + .0012 * (1 - off), np.clip(c, .01, 1), s
def block():
    """stone in one piece, as steps, sills and trim are made of: worn, chipped, without a joint"""
    cell = voronoi(relax(34, 71, 3), *warp(1801, .02, 3, 30)); f = G(cell.facets(1810, 3, .22, (.8, 1.)), 3); n = noise(1802, 6, 90, 1.25); n2 = noise(1803, 40, 300, .9); web = voronoi(relax(14, 72, 1), *warp(1804, .016, 3, 40)); cr = ss(.002, .0006, web.d) * ss(.2, .9, noise(1805, 2, 6)); pit = ss(1.5, 2.3, noise(1806, 14, 90, .9)); h = .014 * f + .0022 * n + .0009 * n2 - .006 * cr - .005 * pit; c = hexc('b6a88d')[0] * (1 + .4 * (f - .85) + .06 * n + noise(1807, 2, 8, 1.6) * .09)[..., None]; c = mixc(c, c * [1.12, .98, .8], ss(.3, 1.5, noise(1808, 2, 14))); c = mixc(c, c * [.8, .88, 1.02], ss(.3, 1.5, noise(1809, 2, 12))); c = c * (1 - .4 * cr - .3 * pit)[..., None]; return h, np.clip(c, .01, 1), 1.8
ALL = dict(ashlar=(ashlar, {}), rubble=(rubble, {}), castle=(castle, dict(eh=8)), cobble=(cobble, dict(edge=.28)), flags=(flags, {}), plaster=(plaster, dict(edge=.12, eh=5)), beam=(beam, dict(edge=.4)), boards=(boards, dict(edge=.4)), painted=(painted, dict(edge=.15)), roof=(roof, dict(edge=.4)), slate=(slate, dict(edge=.35)), straw=(straw, dict(edge=.3, strokes=3)), earth=(earth, dict(edge=.2)), turf=(turf, dict(edge=.15, strokes=3)), cloth=(cloth, dict(edge=0, strokes=3)), iron=(iron, dict(edge=.6)), block=(block, dict(edge=.35)))
def one(a):
    k, out = a; f, o = ALL[k]; h, c, s = f(); c, n, ao = finish(h, c, s, **o); mean = c.reshape(-1, 3).mean(0); img = lambda x: Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)); srgb = np.clip(c, 0, 1) ** (1 / 2.2)
    img(srgb).save(f'{out}/{k}.c.webp', quality=88, method=6); img(np.dstack([n * .5 + .5, ao])).save(f'{out}/{k}.n.webp', quality=92, method=6); lo, hi = np.percentile(h, .5), np.percentile(h, 99.7); deep = float(hi - lo); img((h - lo) / deep).save(f'{out}/{k}.h.webp', quality=90, method=6); print(k, s, 'm, mean', mean.round(3), 'open', ao.mean().round(2), 'lean', np.abs(n).mean().round(2), os.path.getsize(f'{out}/{k}.c.webp') // 1024, os.path.getsize(f'{out}/{k}.n.webp') // 1024, 'KB', flush=True); return k, [s, [round(float(v), 4) for v in mean], round(deep, 4)]
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); names = sys.argv[2:] or list(ALL); p = f'{out}/index.json'; old = {k: v for k, *v in json.load(open(p))} if os.path.exists(p) else {}
    with ProcessPoolExecutor(3) as ex: old.update(dict(ex.map(one, [(k, out) for k in names])))
    json.dump([[k, *old[k]] for k in old], open(p, 'w'))
