"""Helpers for the surfaces: every one is a height first, sculpted by sums, and is painted afterwards from its own shape: worn edges light, hollows dark, broad strokes of colour. All of it goes round without a seam."""
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, uniform_filter
from scipy.spatial import cKDTree
N = 1024; Y, X = np.mgrid[0:N, 0:N] / N
rng = lambda s: np.random.default_rng(s)
G = lambda a, s: gaussian_filter(a, s, mode='wrap')
def ss(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def noise(seed, lo=2, hi=64, beta=1.6, sx=1., sy=1.):
    """clouds between lo and hi waves to a tile, 0 in the middle, about 1 wide. sx, sy: stretched along x or y"""
    f = np.fft.fftfreq(N) * N; FX, FY = np.meshgrid(f, f); r = np.hypot(FX * sx, FY * sy) + 1e-9; a = r ** -beta * ss(lo * .5, lo, r) * (1 - ss(hi, hi * 1.6, r)); a[0, 0] = 0
    z = np.fft.ifft2(np.fft.fft2(rng(seed).normal(size=(N, N))) * a).real; return z / z.std()
def at(a, x, y, order=1): return map_coordinates(a, [(y % 1) * N, (x % 1) * N], order=order, mode='grid-wrap')
def ridged(seed, lo, hi, beta=1.2): return 1 - np.minimum(1, np.abs(noise(seed, lo, hi, beta)) * 1.2)
def paint(rgb, r=5):
    """strokes: of the four corners round each place the calmest wins, which draws flat patches with firm edges, as a brush does"""
    L = rgb.mean(2); best = np.full(L.shape, 9e9); out = rgb.copy()
    for dy in (-1, 1):
        for dx in (-1, 1):
            o = (dy * r // 2, dx * r // 2); m = uniform_filter(L, r, mode='wrap'); v = uniform_filter(L * L, r, mode='wrap') - m * m; v = np.roll(v, o, (0, 1)); c = np.stack([np.roll(uniform_filter(rgb[..., i], r, mode='wrap'), o, (0, 1)) for i in range(3)], 2); w = v < best; best = np.where(w, v, best); out = np.where(w[..., None], c, out)
    return out
class Cells:
    """stones, bricks, tiles: which one each place belongs to (id), how far its edge is (d, in tiles), and where in it one is (lx, ly, about -1 to 1)"""
    def __init__(s, id, d, lx, ly, n): s.id, s.d, s.lx, s.ly, s.n = id, d, lx, ly, n
    def per(s, seed, lo=0, hi=1): return rng(seed).uniform(lo, hi, s.n)[s.id]
    def facets(s, seed, k=5, slope=.5, top=(.62, 1.)):
        """hewn, not cast: every stone is cut by a few planes of its own"""
        h = np.full(s.d.shape, 9.)
        for i in range(k): a = rng(seed + i * 7).uniform(0, 6.283, s.n); g = rng(seed + i * 7 + 1).uniform(.1, 1, s.n) * slope; c = rng(seed + i * 7 + 2).uniform(*top, s.n); h = np.minimum(h, (c + .25)[s.id] - (np.cos(a) * g)[s.id] * s.lx - (np.sin(a) * g)[s.id] * s.ly)
        return h
def voronoi(pts, wx=0, wy=0, metric=1.):
    """pts in tiles; metric stretches y"""
    P = np.concatenate([pts + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]); ids = np.tile(np.arange(len(pts)), 9); q = np.stack([(X + wx).ravel(), (Y + wy).ravel() * metric], 1); P2 = P * [1, metric]; d, i = cKDTree(P2).query(q, 3)
    a, b = P2[i[:, 0]], P2[i[:, 1]]; e = np.einsum('ij,ij->i', (a + b) / 2 - q, (b - a) / np.maximum(1e-9, np.linalg.norm(b - a, axis=1))[:, None]); a2 = P2[i[:, 2]]; e2 = np.einsum('ij,ij->i', (a + a2) / 2 - q, (a2 - a) / np.maximum(1e-9, np.linalg.norm(a2 - a, axis=1))[:, None]); sz = .5 / np.sqrt(len(pts))
    # a soft least of the two nearest edges rounds the corners
    k = sz * .22; m = np.minimum(e, e2) - np.maximum(k - np.abs(e - e2), 0) ** 2 / (4 * k); l = (q - a) / sz; sh = lambda v: v.reshape(N, N); return Cells(sh(ids[i[:, 0]]), sh(m), sh(l[:, 0]), sh(l[:, 1]), len(pts))
def relax(n, seed, it=6):
    p = rng(seed).uniform(0, 1, (n, 2)); g = np.stack(np.meshgrid(np.arange(96) / 96, np.arange(96) / 96), -1).reshape(-1, 2)
    for _ in range(it):
        P = np.concatenate([p + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]); _, i = cKDTree(P).query(g); k = i % n; o = P[i] - p[k]; s = np.zeros((n, 2)); c = np.zeros(n); np.add.at(s, k, g - o); np.add.at(c, k, 1); p = np.where(c[:, None] > 0, s / np.maximum(1, c)[:, None], p) % 1
    return p
def courses(rows, per, seed, wx=0, wy=0, vary=.3, rvary=.25, split=0.):
    """laid in rows: each row as high as it likes, each stone as wide. split: how many are two low ones on top of each other"""
    r = rng(seed); hs = r.uniform(1 - rvary, 1 + rvary, rows); ys = np.concatenate([[0], np.cumsum(hs / hs.sum())]); x, y = (X + wx) % 1, (Y + wy) % 1; row = np.clip(np.searchsorted(ys, y, 'right') - 1, 0, rows - 1); id = np.zeros((N, N), int); d = np.zeros((N, N)); lx = np.zeros((N, N)); ly = np.zeros((N, N)); n = 0
    for j in range(rows):
        m = row == j; k = max(2, int(round(per * (1 + r.uniform(-.15, .15))))); w = r.uniform(1 - vary, 1 + vary, k); xs = np.concatenate([[0], np.cumsum(w / w.sum())]); off = r.uniform(); xx = (x[m] + off) % 1; c = np.clip(np.searchsorted(xs, xx, 'right') - 1, 0, k - 1); a, b = xs[c], xs[c + 1]; y0, y1 = np.full(xx.shape, ys[j]), np.full(xx.shape, ys[j + 1]); add = np.zeros(xx.shape, int)
        if split: s = r.uniform(size=k) < split; mid = y0 + (y1 - y0) * r.uniform(.4, .6, k)[c]; up = y[m] > mid; y0 = np.where(s[c] & up, mid, y0); y1 = np.where(s[c] & ~up, mid, y1); add = np.where(s[c] & up, k, 0)
        e1 = np.minimum(xx - a, b - xx); e2 = np.minimum(y[m] - y0, y1 - y[m]); q = .012; e = np.minimum(e1, e2) - np.maximum(q - np.abs(e1 - e2), 0) ** 2 / (4 * q); id[m] = n + c + add; d[m] = e; lx[m] = (xx - (a + b) / 2) / (b - a) * 2; ly[m] = (y[m] - (y0 + y1) / 2) / (y1 - y0) * 2; n += k * 2
    return Cells(id, d, lx, ly, n)
def hexc(*l): return np.array([[int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)] for c in l]) ** 2.2
def mixc(a, b, t): return a + (b - a) * t[..., None]
def finish(h, rgb, scale, edge=.35, cav=.55, cool=(.55, .52, .62), warm=(1.12, 1.04, .9), strokes=5, rough=0, eh=6, nd=1.):
    """h in metres, scale: metres to a tile. Gives colour (0 to 1, as light), normal and how open it lies"""
    px = scale / N; ao = np.ones((N, N))
    for s, k in ((3, .5), (9, .75), (26, .8)): ao *= 1 - k * np.clip((G(h, s) - h) / (s * px * 1.1), 0, 1)
    ao = np.clip(ao, .08, 1); cu = np.clip((h - G(h, eh)) / (eh * px * .28), -1, 1); rub = ss(.15, .75, cu + noise(901, 6, 60, 1.) * .13)
    c = rgb * (1 - cav * (1 - ao))[..., None]; c = mixc(c, c * np.array(cool) * 1.25, 1 - ao); c = mixc(c, np.clip(c * np.array(warm) * 1.5 + .03, 0, 1), rub * edge); c = paint(np.clip(c, 0, 1), strokes)
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * px) * nd; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * px) * nd; l = np.sqrt(gx * gx + gy * gy + 1); return c, np.stack([-gx / l, -gy / l], 2), ao
