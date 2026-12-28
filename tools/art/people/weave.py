# What clothes are made of, seen close by: seven small seamless pictures. r, g how the surface leans, b how deep it lies, a how light it is
import numpy as np; from PIL import Image; from scipy import ndimage as nd
n = 256; r = np.random.default_rng(4); y, x = np.mgrid[0:n, 0:n] / n; T = 2 * np.pi
def ns(f, s, ax=1.): a = np.fft.fft2(r.normal(size=(n, n))); k = np.hypot(np.fft.fftfreq(n)[:, None] * n, np.fft.fftfreq(n)[None] * n * ax); z = np.real(np.fft.ifft2(a * np.exp(-((k - f) / s) ** 2))); return z / z.std()
g = lambda a, s: nd.gaussian_filter(a, s, mode='wrap')
wool = .55 * np.sin(T * (20 * x + 20 * y) + .5 * ns(12, 8)) * (1 + .25 * ns(8, 5)) + .22 * ns(46, 18) + .16 * ns(5, 4)
linen = .5 * np.abs(np.sin(T * 24 * x)) * (np.sin(T * 24 * x) * np.sin(T * 24 * y) > 0) + .5 * np.abs(np.sin(T * 24 * y)) * (np.sin(T * 24 * x) * np.sin(T * 24 * y) <= 0) + .10 * ns(6, 4) + .16 * ns(14, 12, .10)
p = r.uniform(0, 1, (420, 2)); d = np.sort(np.stack([np.hypot((x - a + .5) % 1 - .5, (y - b + .5) % 1 - .5) for a, b in p]), 0); leather = np.clip((d[1] - d[0]) * 40, 0, 1) * .9 + .5 * ns(5, 4)
def plates():
    """small ceramic plates laid over one another like slates: round below, each a little higher at its foot"""
    h = np.zeros((n, n)); c = np.zeros((n, n)); m = 8
    for j in range(-1, m + 1):
        for i in range(-1, m + 1):
            cx, cy = (i + .5 * (j % 2)) / m, j / m; dx, dy = (x - cx + .5) % 1 - .5, y - cy; dx = dx * m; dy = dy * m; ins = (np.abs(dx) < .485) & (dy > -.1) & (dy < 1.55 - 1.0 * np.maximum(0, np.abs(dx)) ** 2.2 * 2.2); e = np.minimum((.485 - np.abs(dx)) * 14, (1.55 - 2.2 * np.abs(dx) ** 2.2 - dy) * 9); z = (.35 + .55 * dy / 1.55 + .10 * np.clip(e, 0, 1) + .22 * np.exp(-(dx / .35) ** 2)) ; z = np.where(ins, z * np.clip(e + .55, 0, 1), 0); up = z > 0; h = np.where(up, z, h); c = np.where(up, r.normal() * .5, c)
    return h * 1.5 + .10 * c
mail = plates(); hair = .8 * ns(26, 16, .06 ** .5 * .0 + 1) * 0 + sum(k * np.sin(T * (f * x + .35 * np.sin(T * y + q) + .18 * np.sin(T * (2 * y + q * 2)))) for f, k, q in ((9, .5, 0), (17, .45, 1.3), (31, .35, 2.1), (53, .22, 4.)))
metal = .6 * ns(7, 5) + .16 * ns(60, 30); wood = sum(k * np.sin(T * (f * x + .12 * np.sin(T * y + q))) for f, k, q in ((7, .5, 0), (15, .4, 2), (29, .3, 1))) + .2 * ns(20, 10, .2)
out = np.zeros((n * 7, n, 4), 'u1')
for i, (h, s, t) in enumerate(((wool, .9, .10), (linen, 1.3, .10), (leather, 1.6, .16), (mail, 2.6, .30), (hair, 1.8, .22), (metal, 1.0, .08), (wood, 1.5, .2))):
    h = g(h, .8); gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * s; gy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * s; l = np.sqrt(gx ** 2 + gy ** 2 + 1); z = (h - np.percentile(h, 3)) / (np.percentile(h, 97) - np.percentile(h, 3)); z = np.clip(z, 0, 1); c = .5 + t * (z - .5) * 2 * .8 + .04 * ns(3, 2); out[i * n:(i + 1) * n] = np.clip(np.stack([.5 - .5 * gx / l, .5 - .5 * gy / l, z, c], 2) * 255, 0, 255)[::-1]   # seen from below upwards, as the game reads it
Image.fromarray(out, 'RGBA').save('work/weave.png')
