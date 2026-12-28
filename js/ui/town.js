// What Havenreach sounds like. Recordings, each at its own place in the town: one hears where the fountain is, and the band before one sees it.
// sound/ holds them, tools/sound/ how they were made, sound/CREDITS.txt where they are from.
import { SQ, STREET, FOUNT, DANCE, RING, PLAY, BAND, TABLES, COOK, STALLS, GATE, ROAD } from '../sim/haven.js';
const hyp = Math.hypot, cl = (v, a, b) => Math.max(a, Math.min(b, v)), rnd = (a, b) => a + Math.random() * (b - a), any = l => l[Math.random() * l.length | 0];
const STEPS = ['stone', 'wood', 'earth'].flatMap(k => [1, 2, 3, 4, 5].map(i => `step_${k}${i}`)), TUNES = ['jig', 'air', 'branle'];
export const FILES = ['crowd1', 'crowd2', 'tables', 'fountain', 'roast', 'cloth', 'fire', 'dusk', 'hawk1', 'hawk2', 'hawk3', 'hawkw1', 'hawkw2', 'kids', 'ooh', 'cheer', 'men', 'women', 'horse', 'cart', 'dishes1', 'dishes2', 'clink1', 'clink2', 'chop', 'coins', 'coins2', 'dog1', 'dog2', 'cat', 'hen1', 'hen2', 'door1', 'door2', 'creak', 'owl', 'crow', 'pour', 'wood1', 'wood2', 'pot', ...STEPS, ...TUNES];
/** always there: what, where, how loud, from how near it is at its full, how far it carries, how far into its recording it starts, how fast */
const LOOPS = [
  ['fountain', FOUNT.x, 1.6, FOUNT.z, .5, 7, 1.5, 0, 1], ['roast', COOK.x, 1, COOK.z, .32, 2.5, 1.9, 0, 1], ['fire', COOK.x - 4, .6, COOK.z, .5, 2.5, 1.9, 3, 1],
  ['tables', -11, 1.2, -29, .55, 9, 1.8, 0, 1], ['tables', 13, 1.2, -29, .5, 9, 1.8, 6.1, .96],
  // people, where they stand closest: walking past them it changes, as it should
  ['crowd2', -24, 1.6, 1, .5, 9, 1.7, 2, 1.03], ['crowd1', 34, 1.6, 27, .5, 9, 1.7, 5, .97], ['crowd2', -36, 1.6, 30, .5, 9, 1.7, 11, .95], ['crowd1', 38, 1.6, -14, .45, 8, 1.8, 13, 1.02], ['crowd1', -110, 1.6, -103, .28, 5, 2, 8, .98], ['crowd2', -66, 1.6, -84, .3, 5, 2, 15, 1.01], ['crowd1', -45.4, 1.6, -54, .32, 5, 2, 17, 1.04], ['crowd2', -156, 1.6, -108, .16, 4, 2, 5, .96],
  ['cloth', -128, 7, -104, .4, 5, 1.8, 0, 1], ['cloth', 0, 9, 50, .4, 8, 1.6, 3, .9], ...[[-135.6, -99.6], [-135.6, -108.4]].map(([x, z], i) => ['fire', x, 1.6, z, .4, 2, 2, i * 5, .95 + i * .1]), ['fire', ROAD.pot.x, .5, ROAD.pot.z, .45, 2, 2, 9, 1],
];
const stalls = (from = 0) => { const s = any(STALLS.slice(from)); return [s.x, 1.6, s.z]; }, tables = () => { const t = any(TABLES); return [t.x + rnd(-4, 4), 1, t.z]; }, inStreet = () => { const i = Math.random() * 4 | 0, k = Math.random(), [a, b] = STREET[i], [c, d] = STREET[i + 1]; return [a + (c - a) * k, 1.6, b + (d - b) * k]; }, at = (x, y, z) => () => [x, y, z];
/** now and then: which, where, how many seconds between, how loud, from how near, how far it carries, how different each time. first: how long until the first */
const NOW = [
  { k: ['hawk1', 'hawk2', 'hawk3'], at: stalls, w: [16, 34], v: .5, r: 5, f: 1.5, d: .05 }, { k: ['hawkw1', 'hawkw2'], at: stalls, w: [24, 46], v: .45, r: 5, f: 1.5, d: .05 },
  { k: ['kids'], at: at(PLAY.x, 1, PLAY.z), w: [14, 26], v: .45, r: 5, f: 1.7, d: .04 }, { k: ['ooh'], at: at(RING.x, 1.5, RING.z), w: [22, 38], v: .5, r: 6, f: 1.6, d: .03 },
  { k: ['men'], at: () => Math.random() < .6 ? tables() : stalls(), w: [18, 40], v: .4, r: 4, f: 1.7, d: .06 }, { k: ['women'], at: () => Math.random() < .5 ? inStreet() : stalls(), w: [20, 44], v: .3, r: 3.5, f: 1.8, d: .06 },
  { k: ['dishes1', 'dishes2', 'clink1', 'clink2', 'pour'], at: tables, w: [2.5, 7], v: .3, r: 3, f: 1.7, d: .08 }, { k: ['chop', 'coins', 'coins2', 'wood1', 'wood2', 'pot'], at: stalls, w: [1.6, 4.5], v: .3, r: 3, f: 1.8, d: .1 },
  { k: ['door1', 'door2', 'creak', 'wood2'], at: inStreet, w: [7, 18], v: .3, r: 4, f: 1.7, d: .08 }, { k: ['cat'], at: inStreet, w: [50, 120], v: .22, r: 3, f: 1.8, d: .06 }, { k: ['dog1', 'dog2'], n: [2, 4], at: () => Math.random() < .5 ? [-172, .6, -112] : inStreet(), w: [35, 80], v: .3, r: 6, f: 1.3, d: .03 },
  { k: ['horse'], at: at(ROAD.cart.x + 3, 1.4, ROAD.cart.z), w: [18, 34], v: .5, r: 4, f: 1.7, d: .04 }, { k: ['cart'], at: at(-150, .6, -101), w: [45, 90], v: .35, r: 5, f: 1.6, d: .04 }, { k: ['hen1', 'hen2'], at: at(-176, .3, -100), w: [16, 40], v: .25, r: 3, f: 1.9, d: .07 }, { k: ['crow'], at: () => [rnd(-190, -140), 14, rnd(-130, -80)], w: [30, 70], v: .3, r: 14, f: 1.2, d: .08 }, { k: ['owl'], at: at(-190, 8, -128), w: [60, 130], v: .3, r: 14, f: 1.1, d: .03 },
];
/** how much of a crowd is around: all of it in the square, less in the street, a rumour of it outside the wall */
export function folkAt(x, z) { const o = Math.max(0, hyp(Math.max(0, Math.abs(x) - SQ.hx), Math.max(0, Math.abs(z) - SQ.hz))), s = Math.exp(-o / 16); return x < GATE.x ? .1 : Math.max(s, .3); }
export class Town {
  /** C: the audio, amb and mus: where the people and where the band go to, dir: where the files are */
  constructor(C, amb, mus, dir) {
    this.C = C; this.B = {}; this.in = 0; this.live = 0; this.beds = {}; this.loops = []; this.now = NOW.map(n => ({ ...n, t: rnd(1, n.w[1]) })); this.t = 0; this.fired = {}; this.fails = [];
    const g = v => { const n = C.createGain(); n.gain.value = v; return n; }; this.g = g; this.amb = g(0); this.amb.connect(amb); this.mus = g(0); this.mus.connect(mus);
    // stone walls all round answer. One echo for all of it, how much goes in depends on the place
    const n = C.sampleRate * 1.7 | 0, ir = C.createBuffer(2, n, C.sampleRate); for (let c = 0; c < 2; c++) { const d = ir.getChannelData(c); let l = 0; for (let i = 0; i < n; i++) { const t = i / C.sampleRate, k = Math.exp(-.5 - t * 9); l += (Math.random() * 2 - 1 - l) * (.12 + .5 * k); d[i] = t < .018 ? 0 : l * Math.exp(-t * 4.2); } for (let i = 0; i < 9; i++) d[(.02 + .012 * i * (1 + .3 * i / 9) + c * .004) * C.sampleRate | 0] += (i % 2 ? -1 : 1) * .5 / (1 + i * .5); }
    const mk = to => { const s = g(.2), r = C.createConvolver(); r.buffer = ir; s.connect(r); r.connect(to); return s; }; this.wetA = mk(this.amb); this.wetM = mk(this.mus);
    this.ready = Promise.all(FILES.map(k => fetch(new URL(`${dir}/${k}.ogg`, import.meta.url)).then(r => { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); }).then(b => new OfflineAudioContext(1, 1, 32000).decodeAudioData(b)).then(b => { this.B[k] = b; }).catch(e => { this.fails.push(k + ' ' + e.message); })));
  }
  /** a sound at a place: the farther, the fainter and the duller */
  place(b, [x, y, z], v, r, f, { loop = false, rate = 1, from = 0, wet = this.wetA, dry = this.amb, when = 0 } = {}) {
    const C = this.C, s = C.createBufferSource(), l = C.createBiquadFilter(), p = C.createPanner(), a = this.g(v); s.buffer = b; s.loop = loop; s.playbackRate.value = rate; l.type = 'lowpass'; l.Q.value = .3; p.panningModel = 'equalpower'; p.distanceModel = 'inverse'; p.refDistance = r; p.rolloffFactor = f; p.positionX.value = x; p.positionY.value = y; p.positionZ.value = z; l.frequency.value = this.dull(x, z, r);
    s.connect(l); l.connect(a); a.connect(p); p.connect(dry); p.connect(wet); s.start(C.currentTime + when, from % b.duration); const o = { s, l, a, p, x, z, r, v }; s.onended = () => { p.disconnect(); o.over = true; }; return o;
  }
  dull(x, z, r) { const e = this.eye; if (!e) return 9000; const d = Math.max(0, hyp(x - e.x, z - e.z) - r), hid = this.zone(e.x, e.z) !== this.zone(x, z); return cl(17000 * Math.exp(-d / (hid ? 30 : 60)), 700, 17000) * (hid ? .6 : 1); }
  zone(x, z) { return Math.abs(x) < SQ.hx + 3 && Math.abs(z) < SQ.hz + 30 ? 2 : x < GATE.x ? 0 : 1; }
  /** people who talk grow louder and fall silent again, each group by itself: a crowd that is always the same is only a noise */
  swell(o) { if (!(this.t < o.until)) { o.until = this.t + rnd(2200, 7000); o.sw = Math.random() < .3 ? rnd(.25, .5) : rnd(.6, 1.35); } return o.sw; }
  far(x, z) { return hyp(x - this.eye.x, z - this.eye.z); }
  /** called with every picture. e: where one hears from, and which way one looks */
  update(e, quiet = 1) {
    const C = this.C, t = performance.now(); this.live = t; const fresh = !this.in; if (!fresh && t - this.t < 90) return; const dt = fresh ? 0 : (t - this.t) / 1000; this.t = t; this.eye = e; this.in = 1; const now = C.currentTime, to = (p, v, k = .25) => p.setTargetAtTime(v, now, k), L = C.listener;
    if (L.positionX) { const q = fresh ? .001 : .06; to(L.positionX, e.x, q); to(L.positionY, e.y, q); to(L.positionZ, e.z, q); to(L.forwardX, e.fx, q); to(L.forwardY, 0, q); to(L.forwardZ, e.fz, q); } else { L.setPosition(e.x, e.y, e.z); L.setOrientation(e.fx, 0, e.fz, 0, 1, 0); }
    to(this.amb.gain, quiet, .4); to(this.mus.gain, quiet, .4); const zone = this.zone(e.x, e.z), folk = folkAt(e.x, e.z), wet = [.05, .3, .2][zone]; to(this.wetA.gain, wet); to(this.wetM.gain, wet * 1.3);
    // the murmur from everywhere, under those one is near to
    for (const [k, v] of [['crowd2', .17], ['dusk', .9]]) { if (!this.B[k]) continue; let b = this.beds[k]; if (!b) { b = this.beds[k] = { s: C.createBufferSource(), l: C.createBiquadFilter(), a: this.g(0) }; b.s.buffer = this.B[k]; b.s.loop = true; b.l.type = 'lowpass'; b.s.connect(b.l); b.l.connect(b.a); b.a.connect(this.amb); b.s.start(0, Math.random() * b.s.buffer.duration); } if (k === 'dusk') to(b.a.gain, zone ? .02 : v); else { to(b.a.gain, v * folk * this.swell(b), 1.2); to(b.l.frequency, 500 + 9000 * folk ** 1.5); } }
    if (!this.set && LOOPS.every(l => this.B[l[0]])) { this.set = 1; for (const [k, x, y, z, v, r, f, from, rate] of LOOPS) this.loops.push(this.place(this.B[k], [x, y, z], v, r, f, { loop: true, rate, from })); }
    for (const o of this.loops) { const d = this.far(o.x, o.z); to(o.l.frequency, this.dull(o.x, o.z, o.r)); to(o.a.gain, d > 95 ? 0 : this.zone(o.x, o.z) !== zone ? o.v * .45 : o.v * (o.s.buffer === this.B.crowd1 || o.s.buffer === this.B.crowd2 || o.s.buffer === this.B.tables ? this.swell(o) : 1), d > 95 ? .25 : 1.2); }
    for (const n of this.now) { if ((n.t -= dt) > 0) continue; n.t = rnd(...n.w); const k = any(n.k), b = this.B[k], p = n.at(); if (!b || this.far(p[0], p[2]) > n.r * 9 + 12) { n.t *= .4; continue; } const m = n.n ? Math.round(rnd(...n.n)) : 1; for (let i = 0; i < m; i++) this.place(b, p, n.v * rnd(.75, 1.1) * (this.zone(p[0], p[2]) !== zone ? .45 : 1), n.r, n.f, { rate: 1 + rnd(-n.d, n.d), when: i * rnd(.38, .5) }); this.fired[k] = (this.fired[k] || 0) + 1; }
    this.band(zone);
  }
  /** they play a tune, people clap, they drink something, they play the next */
  band(zone) {
    const now = this.C.currentTime, P = [BAND.x, 1.8, BAND.z]; if (this.tune && !this.tune.over) { const o = this.tune, t = this.dull(o.x, o.z, o.r); o.l.frequency.setTargetAtTime(t, now, .25); o.a.gain.setTargetAtTime(zone === 2 ? o.v : o.v * .5, now, .4); return; }
    if (this.tune) { this.tune = null; this.next = now + rnd(9, 14); this.B.cheer && this.place(this.B.cheer, [DANCE.x, 1.5, DANCE.z], .5, 7, 1.6, { rate: rnd(.97, 1.03) }); return; }
    if (now < (this.next || 0)) return; const i = this.n = (this.n ?? -1) + 1, b = this.B[TUNES[i % 3]]; if (!b) { this.n--; return; } this.tune = this.place(b, P, .8, 7, 1.35, { dry: this.mus, wet: this.wetM, from: i ? 0 : 12 }); this.fired[TUNES[i % 3]] = 1;
  }
  /** nobody is there any more */
  leave() { if (!this.in) return; this.in = 0; const t = this.C.currentTime; for (const a of [this.amb, this.mus]) a.gain.setTargetAtTime(0, t, .3); }
  /** what one walks on */
  under(x, z) { return x < GATE.x - 8 ? 'earth' : hyp(x - DANCE.x, z - DANCE.z) < DANCE.r ? 'wood' : 'stone'; }
}
