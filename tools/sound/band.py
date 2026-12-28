"""The band on the square: three tunes of our own, played on recorded instruments. python band.py <MuseScore_General.sf3> <out folder>
Needs fluidsynth, numpy, scipy. Every player is recorded alone and set in the square afterwards, each a little early or late, as people are."""
import re, subprocess, sys, os, random, struct
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
SF, OUT = sys.argv[1], sys.argv[2]; SR = 44100; R = random.Random(5); os.makedirs(OUT, exist_ok=True)
SEMI = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def parse(s, flat=()):
    """letters as in ABC: C is middle C, c the octave above; ' and , move by octaves; a number is a length; z is silence"""
    out, t = [], 0.
    for acc, n, o, l in re.findall(r"([\^_]?)([A-Ga-gz])([',]*)(\d*(?:/\d+)?)", s.replace('|', '')):
        d = eval(l) if l and l[0] != '/' else (1 / int(l[1:]) if l else 1)
        if n != 'z':
            p = 60 + SEMI[n.upper()] + (12 if n.islower() else 0) + 12 * o.count("'") - 12 * o.count(',') + (acc == '^') - (acc == '_' or (not acc and n.upper() in flat)); out.append((t, d, p))
        t += d
    return out, t
CH = dict(Dm=(50, 57, 62, 65, 69), C=(48, 55, 60, 64, 67), F=(53, 57, 60, 65, 69), Am=(45, 57, 60, 64, 69), G=(43, 55, 59, 62, 67), Bb=(46, 58, 62, 65, 70), Gm=(43, 55, 58, 62, 67), A=(45, 57, 61, 64, 69), Em=(52, 59, 64, 67, 71), D=(50, 57, 62, 66, 69))
def vlq(n):
    b = [n & 127]; n >>= 7
    while n: b.append(n & 127 | 128); n >>= 7
    return bytes(reversed(b))
def play(ev, prog, name, bank=0, drums=False, tail=2.5):
    """ev: (seconds, kind, a, b)"""
    ch = 9 if drums else 0; ms = [(0, bytes([0xC0 | ch, prog]))]
    for t, k, a, b in ev: ms.append((max(0, t), bytes([{'on': 0x90, 'off': 0x80, 'cc': 0xB0}.get(k, 0xE0) | ch, a & 127, b & 127])))
    ms.sort(key=lambda m: (m[0], m[1][0] >> 4 == 9)); trk, last = b'', 0
    for t, m in ms: k = int(t * 1000); trk += vlq(k - last) + m; last = k
    trk += vlq(int(tail * 1000)) + b'\xff\x2f\x00'; trk = b'\x00\xff\x51\x03' + (1000000).to_bytes(3, 'big') + trk
    f = f'{OUT}/{name}.mid'; open(f, 'wb').write(b'MThd' + struct.pack('>IHHH', 6, 0, 1, 1000) + b'MTrk' + struct.pack('>I', len(trk)) + trk)
    subprocess.run(['fluidsynth', '-ni', '-q', '-g', '0.8', '-r', str(SR), '-R', '0', '-C', '0', '-F', f'{OUT}/{name}.wav', SF, f], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    x = wavfile.read(f'{OUT}/{name}.wav')[1].astype(np.float32) / 32768; os.remove(f); os.remove(f'{OUT}/{name}.wav'); return x.mean(1) if x.ndim > 1 else x
def tune(T, name):
    q = T['beat']; bar = T['bar']; J = lambda s: R.gauss(0, s); melody, chords, t0 = [], [], T.get('count', 0)
    pos = t0; parts = []
    for key in T['form']:
        n, ln = parse(T[key][0], T.get('flat', ())); cs = T[key][1].split(); assert abs(ln - len(cs) * bar / 2) < 1e-6 or abs(ln - len(cs) * bar) < 1e-6, (name, key, ln, len(cs), bar); parts.append((key, pos, n, cs, ln)); pos += ln
    total = pos
    def sec(b):
        """beats to seconds. A jig leans on the first of its three; the last bars slow down"""
        if T['six']: k = b % 3; lean = [0, 1.08, 2.03]; i = int(k); f = k - i; nx = lean[i + 1] if i < 2 else 3; b = b - k + lean[i] + (nx - lean[i]) * f
        s = b * q; e = (total - b) / bar; return s + (max(0, 1.5 - e) ** 2 * bar * q * .16)
    def lead(who, orn, late, legato, vel, octv=0, rest=()):
        ev, lastp = [], None
        for i, (key, at, notes, _, ln) in enumerate(parts):
            if i in rest: continue
            for j, (t, d, p) in enumerate(notes):
                b = at + t; strong = (b % (3 if T['six'] else 2)) < .01; first = (b % bar) < .01; s = sec(b) + J(.006) + late; e = sec(b + d * legato) + J(.008) + late; v = int(np.clip(vel + (13 if first else 6 if strong else -5) + J(4), 25, 120)); p2 = p + octv
                nx = notes[j + 1] if j + 1 < len(notes) else None
                if orn and strong and d >= 1.5 and R.random() < orn: ev += [('g', s, .045, p2 + (2 if (p2 % 12) not in (4, 11, 9) else 1), v - 8)]; s += .045
                elif orn and d >= 1.9 and nx and R.random() < orn * .7: m = s + (e - s) * .5; ev += [('n', s, m - s, p2, v), ('g', m, .05, p2 + (2 if (p2 % 12) not in (4, 11, 9) else 1), v - 10)]; s = m + .05; v -= 6
                ev.append(('n', s, max(.05, e - s), p2, v))
        return ev
    def mid(ev, swell=0):
        o = [(0, 'cc', 7, 100)]
        for k, s, d, p, v in ev:
            o += [(s, 'on', p, v), (s + d, 'off', p, 0)]
            if swell and d > .22:
                for u in range(6): o.append((s + d * u / 6, 'cc', 11, int(88 + 36 * np.sin(np.pi * (u + .6) / 6.4)))); o.append((s + d * u / 6, 'cc', 1, int(max(0, u - 1) * 13)))
            elif swell: o += [(s, 'cc', 11, 112), (s, 'cc', 1, 0)]
        return o
    St = {}
    N = len(parts)
    St['fid'] = play(mid(lead('fid', .4, .004, .98, T['v'][0], 0, T['rest'].get('fid', ())), 1), 110 if T['fid'] == 'folk' else 40, 'a')
    St['fid2'] = play(mid(lead('fid2', .15, .019, .95, T['v'][0] - 14, -12, T['rest'].get('fid2', ())), 1), 40, 'b')
    St['rec'] = play(mid(lead('rec', .5, .011, .9, T['v'][1], T.get('recoct', 12), T['rest'].get('rec', ())), .5), 74, 'c')
    # the lute: the bass on the strong ones, the rest rolled after it
    ev = []; dul = []
    for i, (key, at, _, cs, ln) in enumerate(parts):
        step = ln / len(cs)
        for j, c in enumerate(cs):
            n = CH[c]; b = at + j * step; pat = T['lute']
            for u, what, v in pat:
                if u >= step: continue
                s = sec(b + u) + J(.007); v2 = v + J(5)
                if what == 'b': ev.append(('n', s, step * q * .9, n[0], int(v2)))
                elif what == 'f': ev.append(('n', s, step * q * .9, n[1], int(v2)))
                else:
                    ns = n[2:] if what == 'd' else n[:1:-1]
                    for w, p in enumerate(ns): ev.append(('n', s + w * (.011 + abs(J(.003))), q * 1.4, p, int(np.clip(v2 - w * 4, 20, 110))))
            if i in T['dul']:
                for u in np.arange(0, step, 1 if T['six'] else 1): dul.append(('n', sec(b + u) + J(.006), q * 1.2, n[[2, 4, 3, 4, 2, 3][int(u) % 6]] + 12, int((58 if u == 0 else 44) + J(5))))
    St['lute'] = play(mid(ev), 24, 'd'); St['dul'] = play(mid(dul) if dul else [(0, 'cc', 7, 100)], 15, 'e')
    # a tambourine and a hand drum, both held back: a drum that carries by itself sounds like a heart
    ev = []; b = 0
    for i, (key, at, _, cs, ln) in enumerate(parts):
        if i in T['rest'].get('drum', ()): continue
        for k in range(int(round(ln / bar))):
            for u, what, v in T['drum']:
                if R.random() < .06 and u: continue
                ev.append(('n', sec(at + k * bar + u) + J(.007), .2, what, int(np.clip(v + J(7), 12, 110))))
    St['tam'] = play(mid([e for e in ev if e[3] == 54]) , 0, 'f', drums=True); St['hand'] = play(mid([e for e in ev if e[3] != 54]), 0, 'g', drums=True)
    L = max(map(len, St.values())); St = {k: np.pad(v, (0, L - len(v))) for k, v in St.items()}
    hp = lambda x, f: sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x); lp = lambda x, f: sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
    def norm(x, r): e = np.sqrt((x[np.abs(x) > 1e-3] ** 2).mean()) if (np.abs(x) > 1e-3).any() else 1; return x * r / e
    M = T['mix']; dry = norm(hp(St['fid'], 180), M[0]) + norm(hp(St['fid2'], 150), M[1]) + norm(hp(St['rec'], 400), M[2]) + norm(hp(St['lute'], 70), M[3]) + norm(hp(St['dul'], 200), M[4]) + norm(hp(lp(St['tam'], 9000), 1500), M[5]) + norm(hp(lp(St['hand'], 2600), 110), M[6])
    # the wooden stage and the houses round the square, near ones only: how far off it is comes in the game
    g = np.random.default_rng(3); n = int(.5 * SR); ir = g.normal(size=n) * np.exp(-np.arange(n) / SR * 11) * .05; ir[0] = 1
    for d, a in [(.013, .28), (.021, -.2), (.034, .22), (.052, .14), (.071, -.1)]: ir[int(d * SR)] += a
    wet = hp(fftconvolve(dry, ir)[:L], 60); wet = np.tanh(wet / np.abs(wet).max() * 1.5); end = np.nonzero(np.abs(wet) > .003)[0][-1] + SR // 10; wet = wet[:end] / np.abs(wet).max() * .82; wet[-2000:] *= np.linspace(1, 0, 2000)
    wavfile.write(f'{OUT}/{name}.wav', SR, (wet * 32767).astype(np.int16)); print(name, round(len(wet) / SR, 1), 's')
JIG = dict(beat=60 / 112 / 3, bar=6, six=True, fid='violin', v=(84, 72), form='AABBCCAB', count=0,
  A=("d2A AFA|d2e fed|c2G GEG|c2d edc|d2A AFA|d2e f2g|afd ecA|d3 d2A|", 'Dm Dm C C Dm Bb Dm Dm'),
  B=("a2a gfg|a2g f2d|g2g fef|g2f e2c|a2a gfg|afd d2f|gfe dcA|d3 d3|", 'Dm Dm C C Dm Bb C Dm'),
  C=("F2A d2c|A2F D2E|F2G A2c|G3 E2C|F2A d2c|A2F G2A|c2A GFE|D3 D3|", 'Dm Dm F C Dm F C Dm'),
  rest=dict(rec=(0, 4), fid2=(0, 1), drum=(0,), fid=()), dul=(2, 3, 6, 7), mix=(.16, .07, .06, .085, .045, .018, .05),
  lute=[(0, 'b', 78), (2, 'u', 52), (3, 'f', 62), (5, 'u', 50), (1, 'x', 38)], drum=[(0, 47, 66), (2, 54, 40), (3, 48, 48), (5, 54, 46), (5, 48, 34), (3, 54, 58)])
BRANLE = dict(beat=60 / 226, bar=8, six=False, fid='violin', v=(80, 76), form='AABBCA', recoct=0,
  A=("G2B2 d2B2|cBAG A2D2|G2B2 d2g2|=fedc d4|".replace('=', '') + "G2B2 d2B2|cBAG A2D2|GABc d2F2|G4 G4|", 'G Am G F G Am G G'),
  B=("g2f2 e2d2|c2e2 d4|edcB c2A2|BAGF G4|g2f2 e2d2|cdec d2B2|cBAG F2A2|G4 G4|", 'G C F G G C F G'),
  C=("D2G2 A2B2|c2B2 A4|B2c2 d2e2|d8|e2d2 c2B2|A2c2 B2G2|A2B2 AGFA|G4 G4|", 'G Am G G C Am F G'),
  rest=dict(rec=(0,), fid2=(0, 1), drum=(0,)), dul=(1, 2, 3, 5), mix=(.14, .06, .085, .085, .04, .018, .045),
  lute=[(0, 'b', 76), (2, 'd', 56), (4, 'f', 64), (6, 'd', 54), (7, 'u', 40)], drum=[(0, 47, 62), (2, 54, 48), (4, 48, 46), (6, 54, 54), (7, 54, 34)])
AIR = dict(beat=60 / 132, bar=3, six=False, fid='violin', v=(70, 70), form='AABA', recoct=12, flat=('B',),
  A=("D2E|F2G|A3|d2c|A2G|F2E|D2E|C3|D2E|F2G|A2d|c2A|B2A|G2E|D3|D3|", 'Dm Dm Dm Gm F Dm Bb C Dm Dm F F Gm C Dm Dm'),
  B=("f3|e2d|c2A|A3|B2d|c2A|G3|A3|f3|e2d|c2A|d3|B2A|G2E|D3|D3|", 'F C F F Bb F C Am F C F Dm Gm C Dm Dm'),
  rest=dict(fid=(0,), fid2=(0, 1), drum=(0,)), dul=(1, 2, 3), mix=(.12, .055, .08, .095, .045, .012, .02),
  lute=[(0, 'b', 70), (1, 'd', 48), (2, 'u', 42)], drum=[(0, 48, 34), (2, 54, 26)])
for n, T in (('jig', JIG), ('branle', BRANLE), ('air', AIR)): tune(T, n)
