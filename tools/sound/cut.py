"""From the raw recordings to what the game plays: python cut.py <folder of made takes> <folder of game-sound-effects sounds> <folder of the band> <out>
Takes out rumble, evens the loudness, makes loops go round without a seam, cuts calls apart. Needs ffmpeg with vorbis, numpy, scipy."""
import subprocess, sys, os, numpy as np
from scipy.signal import butter, sosfiltfilt
EL, CC, BAND, OUT = sys.argv[1:5]; SR = 44100; os.makedirs(OUT, exist_ok=True)
def read(f, ch): return np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(float)
def filt(x, lo=70, hi=None):
    x = sosfiltfilt(butter(2, lo, 'high', fs=SR, output='sos'), x, axis=0); return sosfiltfilt(butter(2, hi, 'low', fs=SR, output='sos'), x, axis=0) if hi else x
def loud(x, r):  # by its louder tenths, so that pauses do not count; never clipped, a soft knee instead
    k = SR // 10; e = np.sqrt((x[:len(x) // k * k].reshape(-1, k, x.shape[1]) ** 2).mean((1, 2))); x = x * r / np.sort(e)[int(len(e) * .8)]; a = np.abs(x); return np.where(a > .5, np.sign(x) * (.5 + .3 * np.tanh((a - .5) / .3)), x)
def loop(x, c=1.2):
    x = x[int(.08 * SR):-int(.08 * SR)]; n = int(c * SR); u = np.linspace(0, 1, n)[:, None]; y = x[:-n].copy(); y[:n] = y[:n] * np.sqrt(u) + x[-n:] * np.sqrt(1 - u); return y
def flat(x, much=.3):  # a bed has no single loud moments: one would know it by them each time it comes round
    k = int(.25 * SR); e = np.sqrt(np.convolve((x ** 2).mean(1), np.ones(k) / k, 'same')) + 1e-6; m = np.median(e); g = np.where(e > m, (m / e) ** much, 1); return x * g[:, None]
def ends(x, a=.012, b=.12): n, m = int(a * SR), int(b * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n)[:, None]; x[-m:] *= np.linspace(1, 0, m)[:, None] ** 1.5; return x
def parts(x, gap=.28, least=.5):
    k = SR // 50; e = np.sqrt((x[:len(x) // k * k].reshape(-1, k, x.shape[1]) ** 2).mean((1, 2))); on = e > e.max() * .07; out, s, q = [], None, 0
    for i, v in enumerate(list(on) + [False] * int(gap * 50 + 2)):
        if v: s = i if s is None else s; q = 0
        elif s is not None:
            q += 1
            if q > gap * 50: out.append((s, i - q + 1)); s = None; q = 0
    return [x[max(0, a * k - 600):b * k + 4000] for a, b in out if (b - a) / 50 >= least]
def put(name, x, q=4):
    m = np.abs(x).max(); x = x * min(1, .6 / m); p = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ac', str(x.shape[1]), '-ar', str(SR), '-i', '-', '-map_metadata', '-1', '-fflags', '+bitexact', '-c:a', 'libvorbis', '-q:a', str(q), f'{OUT}/{name}.ogg'], input=x.astype(np.float32).tobytes(), check=True); print(name, x.shape[1], round(len(x) / SR, 1), os.path.getsize(f'{OUT}/{name}.ogg') // 1024, 'KB')
# ---- what is always there
for n, f, ch, lo in [('crowd1', 'mkt', 2, 110), ('crowd2', 'sq', 2, 110)]: put(n, loud(loop(flat(filt(read(f'{EL}/{f}.mp3', ch), lo))), .1), 4)
for n, f, c, lo, r in [('tables', 'tav', 1.2, 110, .1), ('fountain', 'fount', 1.2, 120, .1), ('roast', 'roast', 1, 200, .08), ('cloth', 'flag', 1, 90, .08)]: put(n, loud(loop(flat(filt(read(f'{EL}/{f}.mp3', 1), lo), .35), c), r), 3)
put('fire', loud(loop(filt(read(f'{CC}/opengameart/campfire-1.mp3', 1), 90), 1.5), .08), 3)
put('dusk', loud(loop(flat(filt(read(f'{CC}/opengameart/forest-1.mp3', 1), 300), .4), 1.5), .08), 3)
# ---- what happens now and then
for n, f in [('hawk', 'vm'), ('hawkw', 'vw')]:
    for i, x in enumerate(sorted(parts(filt(read(f'{EL}/{f}.mp3', 1), 120)), key=len, reverse=True)[:3]): put(f'{n}{i + 1}', loud(ends(x), .14), 3)
for n, f in [('kids', 'kids'), ('ooh', 'ooh'), ('cheer', 'cheer'), ('men', 'men'), ('women', 'women'), ('horse', 'horse'), ('cart', 'cart')]: put(n, loud(ends(filt(read(f'{EL}/{f}.mp3', 1), 100), .05, .5), .13), 3)
for n, f in [('dishes1', 'opengameart/dishes-1'), ('dishes2', 'opengameart/dishes-3'), ('clink1', 'freesound/porcelain-1'), ('clink2', 'freesound/porcelain-3'), ('chop', 'opengameart/chop_food-2'), ('coins', 'rpg-audio/handleCoins'), ('coins2', 'rpg-audio/handleCoins2'), ('dog1', 'opengameart/dog-1'), ('dog2', 'opengameart/dog-3'), ('cat', 'opengameart/cat-2'), ('hen1', 'freesound/chicken-1'), ('hen2', 'freesound/chicken-3'), ('door1', 'rpg-audio/doorClose_1'), ('door2', 'rpg-audio/doorOpen_2'), ('creak', 'rpg-audio/creak2'), ('owl', 'freesound/owl-1'), ('crow', 'opengameart/crow-1'), ('pour', 'opengameart/pour-2'), ('wood1', 'impact-sounds/impactWood_medium_001'), ('wood2', 'impact-sounds/impactWood_light_002'), ('pot', 'rpg-audio/metalPot2')]: put(n, loud(ends(filt(read(f'{CC}/{f}.mp3', 1), 90), .004, .06), .13), 3)
# ---- feet: on stone, on wood, on earth
for n, f in [('stone', 'concrete'), ('wood', 'wood'), ('earth', 'grass')]:
    for i in range(5): x = filt(read(f'{CC}/impact-sounds/footstep_{f}_00{i}.mp3', 1), 90, 7000); x = filt(x, 220 if n == 'stone' else 120); put(f'step_{n}{i + 1}', x / np.abs(x).max() * .7, 2)
for n in ('jig', 'branle', 'air'): put(n, read(f'{BAND}/{n}.wav', 1), 4)
