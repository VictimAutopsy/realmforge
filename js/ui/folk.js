// The people of Havenreach talking, and their band. Nothing is recorded: it is worked out once, away from the picture (folkwork.js), and then only played.
// A crowd is not hiss that swells. It is many throats, each with its own height, its own speed and its own pauses: that is what an ear listens for.
export const RATE = 22050; const TAU = Math.PI * 2;
const dice = s => () => { s = s * 16807 % 2147483647; return s / 2147483647; };
// the first three hollows of the mouth for each vowel, in hertz, for a man. A woman's lie higher, a child's higher still
const VOWEL = [[730, 1090, 2440], [530, 1840, 2480], [390, 1990, 2550], [570, 840, 2410], [440, 1020, 2240], [500, 1500, 2500], [640, 1190, 2390], [300, 870, 2240], [660, 1720, 2410]];

/** somebody who talks, off and on, for as long as the piece is. It goes round without a seam */
function voice(L, R, r, o) {
  const n = L.length, kind = o.kind, base = kind === 0 ? 92 + r() * 42 : kind === 1 ? 172 + r() * 62 : 265 + r() * 70, k = kind === 0 ? 1 : kind === 1 ? 1.16 : 1.34, fast = .8 + r() * .45, gl = o.g * Math.cos((o.pan + 1) * Math.PI / 4), gr = o.g * Math.sin((o.pan + 1) * Math.PI / 4), lpk = 1 - Math.exp(-TAU * o.top / RATE), white = dice(1 + Math.floor(r() * 1e9));
  const y1 = [0, 0, 0, 0], y2 = [0, 0, 0, 0], A = [0, 0, 0, 0], B = [0, 0, 0, 0], Cc = [0, 0, 0, 0], BW = [100, 120, 180, 280], F = [500, 1500, 2500, 3500 * k], G = [...F]; let ph = r(), amp = 0, na = 0, lp = 0, hp = 0, was = 0, i = Math.floor(r() * n), jit = 0, pf = base, shim = 1, sl = 0; const end = i + n, wait = () => (r() < .35 ? 1.2 + r() * 3.4 : .25 + r() * .9) / (o.busy || 1);
  const run = (d, f0a, f0b, va, no, bright) => { const m = Math.floor(d * RATE); for (let j = 0; j < m && i < end; j++, i++) { if (j % 48 === 0) for (let q = 0; q < 4; q++) { F[q] += (G[q] - F[q]) * .13; const rr = Math.exp(-Math.PI * BW[q] / RATE); Cc[q] = -rr * rr; B[q] = 2 * rr * Math.cos(TAU * F[q] / RATE); A[q] = 1 - B[q] - Cc[q]; } 
      pf += (f0a + (f0b - f0a) * j / m - pf) * .0011; ph += pf * (1 + jit) / RATE; if (ph >= 1) { ph -= 1; jit = (r() - .5) * .05; shim = .82 + r() * .36; } amp += (va - amp) * .006; na += (no - na) * .012; const w = white() * 2 - 1, g = ph < .42 ? .5 - .5 * Math.cos(Math.PI * ph / .42) : ph < .58 ? Math.cos(Math.PI / 2 * (ph - .42) / .16) : 0, src = (g - was) * 7; was = g; let x = src * amp * shim + w * amp * .09 * g + w * na * (1 - bright) * .3; for (let q = 0; q < 4; q++) { const y = A[q] * x + B[q] * y1[q] + Cc[q] * y2[q]; y2[q] = y1[q]; y1[q] = y; x = y; }
      const s = w - hp; hp += (w - hp) * .55; sl += (x - sl) * .2; x = x * .95 + (x - sl) * 2.6; x += s * na * bright * o.s; lp += (x - lp) * lpk; const at = i % n; L[at] += lp * gl; R[at] += lp * gr; } };
  run(wait() * r(), base, base, 0, 0, 0);
  while (i < end) {
    if (r() < .055) { // somebody laughs
      const c = 4 + Math.floor(r() * 5); let f = base * (1.5 + r() * .5); G[0] = 720 * k; G[1] = 1250 * k; G[2] = 2500 * k; for (let q = 0; q < c; q++) { run(.045 + r() * .02, f, f, 0, .5, .3); run(.075 + r() * .035, f * 1.06, f * .94, .95 - q * .08, .12, .2); f *= .94; } run(.05, f, f, 0, 0, 0); run(wait(), base, base, 0, 0, 0); continue;
    }
    const c = 4 + Math.floor(r() * 11), ask = r() < .3; let f = base * (1.12 + r() * .2); for (let q = 0; q < c && i < end; q++) {
      const heavy = r() < .4, d = (heavy ? .13 + r() * .1 : .06 + r() * .06) / fast * (q === c - 1 ? 1.5 : 1), v = VOWEL[Math.floor(r() * VOWEL.length)], on = r(), t = f * (heavy ? 1.05 + r() * .4 : .85 + r() * .2);
      if (on < .3) { run(.03 + r() * .03, t, t, 0, 0, 0); run(.012, t, t, 0, .8, .7); } else if (on < .5) run(.05 + r() * .05, t, t, .04, .55 + r() * .4, 1); else if (on < .72) { G[0] = 270 * k; G[1] = 1200 * k; run(.04 + r() * .03, t, t, .38, 0, 0); } else { G[0] = 330 * k; run(.03, t, t, .5, 0, 0); }
      for (let z = 0; z < 3; z++) G[z] = v[z] * k * (.95 + r() * .1); run(d, t * (heavy ? 1.12 : 1), q === c - 1 ? t * (ask ? 1.55 : .66) : t * (heavy ? .84 : .9 + r() * .16), (heavy ? 1 : .62) * (1 - q / c * .25), .02, .2); f *= .985; }
    run(wait(), f, f * .9, 0, 0, 0);
  }
}
/** the walls of the square give everything back a little later */
function stone(X, wet, seed) { const n = X.length, out = new Float32Array(n); for (const d0 of [.0437, .0531, .0613, .0719]) { const d = Math.floor((d0 + seed * .0017) * RATE), b = new Float32Array(d); let p = 0, l = 0; for (let j = 0; j < n + RATE; j++) { const i = j % n, y = b[p]; l += (y - l) * .35; b[p] = X[i] + l * .72; if (j >= RATE) out[i] += y * .25; p = (p + 1) % d; } } for (let i = 0; i < n; i++) X[i] += out[i] * wet; }
function level(l, want) { let s = 0, m = 0, n = 0; for (const X of l) for (const v of X) { s += v * v; n++; } const k = want / Math.sqrt(s / n || 1); for (const X of l) for (let i = 0; i < X.length; i++) { const v = X[i] * k; X[i] = Math.tanh(v * 1.1) / 1.1; m = Math.max(m, Math.abs(X[i])); } return m; }

/** many people. far: hundreds of them all over the square, else a handful one walks past. Gives way after every voice */
export function* murmur(far) {
  const n = Math.floor((far ? 17.3 : 23.9) * RATE), L = new Float32Array(n), R = new Float32Array(n), r = dice(far ? 77 : 4242), c = far ? 80 : 11; for (let i = 0; i < c; i++) { const q = r(), k = q < .46 ? 0 : q < .88 ? 1 : 2; voice(L, R, r, far ? { kind: k, g: .25 + r() * .75, pan: r() * 1.8 - .9, top: 1400 + r() * 3200, busy: 1.6, s: .5 } : { kind: k, g: .4 + r() * .6, pan: r() * 1.8 - .9, top: 3000 + r() * 4000, busy: 1, s: .45 }); yield i / c; }
  stone(L, far ? .7 : .22, 1); yield 1; stone(R, far ? .7 : .22, 2); yield 1; level([L, R], .1); return [L, R];
}

// ---- a round dance in six, of our own making: two parts of eight bars, each twice, and then all of it again with the flute
export const D3 = 293.66, BEAT = .168; const NOTE = n => D3 * 2 ** ([0, 2, 4, 5, 7, 9, 10][(n % 7 + 7) % 7] / 12 + Math.floor(n / 7)), TUNE = ['4 . 2 0 . 2', '4 5 4 2 . 0', '1 . 3 5 . 3', '4 2 1 0 -1 -3', '4 . 2 0 . 2', '4 5 6 7 . 5', '6 4 2 3 1 -1', '0 . 0 0 . .', '7 . 5 7 . 9', '8 7 5 4 . 2', '6 . 4 6 . 8', '7 5 4 2 . 4', '7 . 9 8 . 7', '6 5 4 5 . 7', '4 2 1 3 1 -1', '0 . 0 0 . .'].map(b => b.split(' ')), BASS = [0, 0, 3, 4, 0, 0, 4, 0, 0, 0, 6, 0, 0, 3, 4, 0];
/** two parts: what plays the tune, and what beats the time. From far off only the first is heard: a beat by itself is a heart, or a clock */
export function* dance() {
  const steps = 384, n = Math.floor(steps * BEAT * RATE), X = new Float32Array(n), Dr = new Float32Array(n), r = dice(99), add = (T, i, v) => { T[(i % n + n) % n] += v; };
  /** a bow on a string: the string's own harmonics through the wood of the fiddle, a little shake once the note stands */
  const bow = (at, f, d, g) => { const m = Math.floor(d * RATE), c = Math.min(22, Math.floor(8000 / f)), W = []; for (let h = 1; h <= c; h++) { const q = h * f, body = .25 + 1 / (1 + ((q - 290) / 90) ** 2) + .9 / (1 + ((q - 520) / 130) ** 2) + .5 / (1 + ((q - 1150) / 300) ** 2) + 1.1 / (1 + ((q - 2700) / 800) ** 2); W.push(body / h); } const sum = W.reduce((a, b) => a + b); let p = r(), nz = 0; const T = sine(W.map(w => w / sum)); for (let j = 0; j < m + 900; j++) { const t = j / RATE, vib = t > .13 ? Math.min(1, (t - .13) * 8) * .0055 * Math.sin(TAU * 5.6 * t) : 0, slide = t < .03 ? -.012 * (1 - t / .03) : 0; p = (p + f * (1 + vib + slide) / RATE) % 1; const e = Math.min(1, j / 700) * (j > m ? 1 - (j - m) / 900 : 1) * (.82 + .18 * Math.exp(-t * 9)); nz += (r() - .5 - nz) * .4; const q = p * 512, i0 = q | 0; add(X, at + j, ((T[i0] + (T[i0 + 1] - T[i0]) * (q - i0)) + nz * .05) * e * g); } };
  const sine = W => { const T = new Float32Array(513); for (let i = 0; i < 513; i++) for (let h = 0; h < W.length; h++) T[i] += W[h] * Math.sin(TAU * (h + 1) * i / 512); return T; };
  /** a plucked string */
  const pluck = (at, f, g, d = 1.1) => { const N = Math.max(2, Math.round(RATE / f)), b = new Float32Array(N); let l = 0; for (let i = 0; i < N; i++) { l += (r() * 2 - 1 - l) * .5; b[i] = l; } const mean = b.reduce((a, v) => a + v, 0) / N; for (let i = 0; i < N; i++) b[i] -= mean; let p = 0; const m = Math.floor(d * RATE); for (let j = 0; j < m; j++) { const q = (p + 1) % N, y = b[p]; b[p] = (y + b[q]) * .498; p = q; add(X, at + j, y * g * (j > m - 800 ? (m - j) / 800 : 1)); } };
  const flute = (at, f, d, g) => { const m = Math.floor(d * RATE); let p = 0, a = 0, a2 = 0; for (let j = 0; j < m + 1200; j++) { const t = j / RATE, e = Math.min(1, j / 1100) * (j > m ? 1 - (j - m) / 1200 : 1); p += TAU * f * (1 + .004 * Math.sin(TAU * 5 * t) * Math.min(1, t * 4)) / RATE; a += (r() - .5 - a) * .25; a2 += (a - a2) * .05; add(X, at + j, (Math.sin(p) + .22 * Math.sin(2 * p) + .07 * Math.sin(3 * p) + (a - a2) * .35) * e * g); } };
  /** a hand on a skin: more slap than boom. A boom is all that is left of a band from far off, and it sounds like a heart */
  const hand = (at, f, d, g, slap) => { const m = Math.floor(d * RATE * 2.5); let p = 0, l = 0; for (let j = 0; j < m; j++) { const t = j / RATE; p += TAU * f * (1 + .25 * Math.exp(-t * 60)) / RATE; const w = r() * 2 - 1; l += (w - l) * .45; add(Dr, at + j, (Math.sin(p) * Math.exp(-t / d * 2.2) * (1 - slap * .6) + Math.sin(p * 1.59) * .4 * Math.exp(-t / d * 4) + (l * .7 + (w - l) * .3) * slap * Math.exp(-t * 55)) * g * Math.min(1, j / 40)); } };
  const bells = (at, g) => { let h = 0; for (let j = 0; j < 1800; j++) { const w = r() * 2 - 1, v = w - h; h += (w - h) * .7; add(Dr, at + j, v * g * Math.exp(-j / 420) * Math.min(1, j / 60)); } };
  const DRUM = ['D.tktk', 'D.tk.t', 'D.kD.t', 'D.tkt.', 'Dtktkt', 'D..k.t'];
  for (let i = 0; i < steps; i++) {
    const k = i % 192, part = k < 96 ? 0 : 8, bar = part + Math.floor(k % 48 / 6), s = i % 6, v = TUNE[bar][s], late = q => Math.floor((i * BEAT + (r() - .5) * q + (s === 1 || s === 4 ? .008 : 0)) * RATE), again = i > 191, last = bar % 8 === 7;
    if (v !== '.') { let l = 1; while (s + l < 6 && TUNE[bar][s + l] === '.') l++; const f = NOTE(+v) * 2; bow(late(.012), f, BEAT * l * .93, s === 0 ? .32 : s === 3 ? .28 : .23); if (l > 1 && r() < .4) bow(late(.01), NOTE(+v + 1) * 2, .045, .15); if (again) flute(late(.018), NOTE(+v + (part ? 0 : 2)) * 2, BEAT * l * .9, .13); }
    const c = BASS[bar]; if (s === 0 || s === 3) { const up = s ? [2, 4, 7] : [0, 4, 7]; pluck(late(.008), NOTE(c) / 2, s ? .3 : .42, 1); up.forEach((q, j) => pluck(late(.006) + j * 260 + 200, NOTE(c + q), .17)); } else if (s === 2 || s === 5) pluck(late(.01), NOTE(c + (r() < .5 ? 4 : 2)), .15, .5);
    if (s === 0) for (const [q, g] of [[.5, .035], [.7492, .026]]) bow(Math.floor(i * BEAT * RATE), D3 * q, BEAT * 6, g);
    const h = DRUM[last ? 4 : Math.floor(i / 6) * 7 % (again ? 5 : 4) + (again && r() < .2 ? 1 : 0)][s]; if (h === 'D') hand(late(.01), 128 + r() * 6, .13, .3 + r() * .08, .35); else if (h === 't') hand(late(.012), 205, .06, .12 + r() * .08, .9); else if (h === 'k') hand(late(.012), 238, .05, .08 + r() * .06, 1); if (s === 3 || last && s % 2 === 0) bells(late(.012), .07 + r() * .04); if (i % 6 === 5) yield i / steps;
  }
  yield 1; { let l = 0, l2 = 0; const k = 1 - Math.exp(-TAU * 45 / RATE); for (let i = 0; i < n; i++) { const v = X[i]; l += (v - l) * k; const w = v - l; l2 += (w - l2) * k; X[i] = w - l2; } }  stone(X, .3, 0); yield 1; stone(Dr, .3, 1); let q = 0; for (let i = 0; i < n; i++) q += (X[i] + Dr[i]) ** 2; q = .12 / Math.sqrt(q / n); for (const T of [X, Dr]) for (let i = 0; i < n; i++) T[i] = Math.tanh(T[i] * q * 1.1) / 1.1; return [X, Dr];
}
