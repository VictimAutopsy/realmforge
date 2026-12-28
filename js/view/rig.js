// People. Hands go where the weapon is and feet stay where they are put; elbows and knees are worked out from that.
// Every swing is three poses (wound up, through, spent) laid over the ticks in data.js, so what you see is exactly when it can hit.
import { THREE, mat, rbox, mesh, group, lump, PAL } from './kit.js';
import { MOVES, RULES } from '../sim/data.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z), Y = V(0, 1, 0), lerp = (a, b, k) => a + (b - a) * k, sat = k => k < 0 ? 0 : k > 1 ? 1 : k, sm = k => { k = sat(k); return k * k * (3 - 2 * k); }, out = k => 1 - (1 - sat(k)) ** 3;
const t0 = V(0, 0, 0), t1 = V(0, 0, 0), t2 = V(0, 0, 0), t3 = V(0, 0, 0), q0 = new THREE.Quaternion(), q1 = new THREE.Quaternion(), m0 = new THREE.Matrix4();

// h: right hand; d: which way the weapon points; tw: chest turned (+ left); ln: leaning forward; cr: knees bent; l: left hand when it is not on the weapon; st: stride
const K = (h, d, tw = 0, ln = 0, cr = 0, o = {}) => ({ h, d, tw, ln, cr, ...o });
const SWING = {
  l1: [K([-.5, 1.42, -.08], [-.55, .5, -.67], -.85, -.05, .06), K([-.02, 1.2, .62], [-.25, .02, .97], .05, .14, .12), K([.42, 1.02, .34], [.93, -.2, .3], .85, .16, .12)],
  l2: [K([.46, 1.36, .02], [.72, .42, -.55], .9, 0, .06), K([.02, 1.16, .62], [.2, .02, .98], 0, .14, .13), K([-.52, 1.0, .28], [-.95, -.12, .28], -.85, .16, .13)],
  l3: [K([-.12, 1.9, -.12], [-.05, .35, -.94], -.2, -.22, 0), K([0, 1.68, .56], [0, .55, .83], 0, .1, .1), K([.04, .86, .66], [.05, -.42, .9], .12, .52, .32)],
  h: [K([-.44, 1.62, -.22], [-.35, .3, -.89], -1.05, -.14, .12), K([-.04, 1.4, .6], [-.2, .3, .93], 0, .16, .18), K([.4, .78, .44], [.72, -.5, .48], .95, .42, .32)],
  hc: [K([-.5, 1.15, -.2], [-.75, .1, -.65], -1.2, .05, .26), K([-.05, 1.12, .66], [-.1, 0, 1], 0, .2, .26), K([.46, 1.06, .3], [.96, .02, .25], 1.1, .16, .2)],
  run: [K([-.5, .92, -.3], [-.25, -.35, -.9], -.95, .3, .3), K([-.1, 1.05, .6], [-.1, .05, .99], 0, .22, .2), K([.2, 1.6, .5], [.35, .8, .48], .7, -.02, .02)],
  riposte: [K([-.34, 1.24, -.3], [.05, .02, 1], -.95, 0, .16), K([-.12, 1.28, .5], [.02, 0, 1], .1, .2, .2), K([-.02, 1.3, .86], [0, -.02, 1], .5, .36, .26)],
  rift: [K([-.1, 2.0, -.02], [0, .9, -.42], -.15, -.26, -.04), K([0, 1.65, .55], [0, .45, .89], 0, .12, .14), K([.02, .62, .68], [0, -.75, .66], .08, .66, .5)],
  mace: [K([-.42, 1.98, -.16], [-.12, .55, -.82], -.7, -.16, 0, { l: [.34, 1.2, .3] }), K([-.18, 1.66, .5], [0, .5, .86], 0, .1, .1, { l: [.4, 1.15, .2] }), K([-.02, .9, .62], [.12, -.5, .86], .55, .46, .24, { l: [.46, 1.1, 0] })],
  back: [K([.5, 1.3, 0], [.75, .35, -.5], .95, .02, .14, { l: [.3, 1.2, .2] }), K([.05, 1.2, .62], [.2, .02, .98], 0, .16, .16, { l: [.42, 1.1, 0] }), K([-.55, 1.05, .3], [-.95, -.1, .25], -.95, .2, .16, { l: [.5, 1.1, -.1] })],
  ram: [K([-.45, .95, -.35], [-.2, .5, -.8], .8, .22, .32, { l: [.2, 1.12, .3] }), K([-.45, .95, -.2], [-.2, .6, -.7], .45, .42, .26, { l: [.05, 1.22, .62] }), K([-.42, 1.0, -.1], [-.2, .7, .1], .1, .3, .24, { l: [0, 1.28, .7] })],
  bash: [K([-.42, 1.1, -.12], [-.2, .8, -.5], .75, -.06, .14, { l: [.3, 1.2, .1] }), K([-.42, 1.1, .1], [-.2, .8, .4], 0, .12, .16, { l: [.12, 1.28, .5] }), K([-.42, 1.1, -.05], [-.2, .8, .3], -.7, .26, .2, { l: [-.02, 1.3, .72] })],
  butt: [K([-.4, 1.25, -.1], [.3, .4, .85], -.8, -.05, .08, { l: [-.12, 1.3, .25] }), K([-.05, 1.3, .45], [.7, .3, .6], .1, .12, .1, { l: [.25, 1.35, .5] }), K([.2, 1.3, .5], [.95, .1, .2], .8, .16, .12, { l: [.5, 1.35, .35] })],
  limb: [K([-.95, 1.55, -.45], [-.6, .3, -.7], -1.15, -.1, .1, { l: [.5, 1.0, .5] }), K([-.2, 1.1, 1.05], [0, 0, 1], .1, .2, .24, { l: [.7, 1.1, 0] }), K([.8, .85, .6], [.9, -.2, .3], 1.15, .3, .24, { l: [.8, 1.3, -.4] })],
  limb2: [K([.85, 1.2, .35], [.8, .2, -.3], 1.15, .12, .2, { l: [.95, 1.7, -.4] }), K([.1, 1.1, .8], [.3, 0, .9], .1, .24, .26, { l: [.25, 1.2, 1.05] }), K([-.5, .95, .3], [-.8, -.2, .4], -1.1, .3, .26, { l: [-.75, .85, .65] })],
  burst: [K([-.7, 2.1, .1], [0, 1, 0], 0, -.3, -.05, { l: [.7, 2.1, .1] }), K([-.5, 1.1, .6], [0, -1, .2], 0, .45, .4, { l: [.5, 1.1, .6] }), K([-.6, .3, .45], [0, -1, .1], 0, .8, .7, { l: [.6, .3, .45] })],
  snare: [K([-.55, 1.9, .1], [0, 1, 0], 0, -.25, 0, { l: [.55, 1.9, .1] }), K([-.35, 1.0, .75], [0, -1, .3], 0, .5, .35, { l: [.35, 1.0, .75] }), K([-.35, .35, .8], [0, -1, .2], 0, .85, .62, { l: [.35, .35, .8] })],
  kick: [K([-.3, 1.3, -.1], [0, 1, .2], -.4, -.22, .06, { l: [.25, 1.35, .35], kick: .3 }), K([-.35, 1.3, -.05], [0, 1, .2], .1, -.26, .04, { l: [.3, 1.3, .2], kick: 1 }), K([-.3, 1.3, .1], [0, 1, .2], .2, -.05, .06, { l: [.3, 1.3, .3], kick: .5 })],
  // the Threadbinder: right hand, left hand, both; then hauling in, and tying something down
  c1: [K([-.4, 1.3, .06], [-.1, .8, .5], -.55, -.03, .06, { l: [.16, 1.2, .42] }), K([-.12, 1.4, .66], [0, .25, .97], .15, .06, .08, { l: [.24, 1.1, .26] }), K([-.06, 1.38, .7], [.1, .1, .99], .4, .08, .08, { l: [.28, 1.08, .18] })],
  c2: [K([-.16, 1.2, .42], [0, .7, .7], .55, -.03, .06, { l: [.4, 1.3, .06] }), K([-.24, 1.1, .26], [0, .7, .7], -.15, .06, .08, { l: [.12, 1.4, .66] }), K([-.28, 1.08, .18], [0, .7, .7], -.4, .08, .08, { l: [.06, 1.38, .7] })],
  c3: [K([-.12, 1.18, .16], [.2, .9, .3], 0, -.12, .12, { l: [.12, 1.18, .16] }), K([-.13, 1.36, .66], [.1, .4, .9], 0, .1, .1, { l: [.13, 1.36, .66] }), K([-.15, 1.36, .72], [0, .3, .95], 0, .16, .12, { l: [.15, 1.36, .72] })],
  pull: [K([-.26, 1.3, .66], [0, .4, .9], 0, .16, .1, { l: [.26, 1.3, .66] }), K([-.36, 1.16, .28], [0, .9, .3], 0, -.04, .16, { l: [.36, 1.16, .28] }), K([-.56, 1.12, -.1], [-.3, .8, -.3], 0, -.2, .22, { l: [.56, 1.12, -.1] })],
  knot: [K([-.24, 1.82, .22], [.3, .9, .2], 0, -.14, 0, { l: [.24, 1.82, .22] }), K([-.36, 1.3, .6], [-.2, .2, .9], 0, .14, .12, { l: [.36, 1.3, .6] }), K([-.34, .84, .52], [-.1, -.5, .8], 0, .3, .26, { l: [.34, .84, .52] })],
};
SWING.thicket = SWING.snare;
const HOLD = {
  sword: { idle: K([-.22, 1.0, .26], [.34, -.72, .6], -.2, .05, .06), ready: K([-.2, 1.08, .32], [.3, .62, .72], -.38, .1, .12), run: K([-.34, 1.24, .06], [-.12, .5, -.86], -.12, .26, .1), block: K([-.34, 1.2, .42], [.9, .38, .2], -.12, .1, .16), down: K([-.5, .3, .3], [-.8, 0, .6], 0, 1.2, .62) },
  mace: { idle: K([-.42, .92, .08], [-.1, -.5, .85], 0, .03, .04, { l: [.4, 1.05, .16] }), ready: K([-.42, 1.12, .1], [-.15, .7, .6], .28, .08, .12, { l: [.2, 1.18, .42] }), run: K([-.45, 1.1, -.05], [-.2, .6, -.3], .1, .22, .1, { l: [.26, 1.15, .35] }), block: K([-.42, 1.1, 0], [-.2, .7, .4], .4, .1, .16, { l: [.1, 1.2, .46] }), down: K([-.5, .3, .2], [-.8, 0, .6], 0, .9, .8, { l: [.4, .3, .4] }) },
  bow: { idle: K([-.34, .95, .08], [0, 1, 0], 0, .03, .04, { l: [.34, 1.0, .22] }), ready: K([-.24, 1.15, .22], [0, 1, 0], -.35, .06, .1, { l: [.26, 1.2, .42] }), run: K([-.38, 1.1, .1], [0, 1, 0], 0, .26, .08, { l: [.36, 1.1, .2] }), block: K([-.2, 1.42, .3], [0, 1, 0], -.7, .03, .08, { l: [.12, 1.45, .66] }), down: K([-.4, .3, .3], [0, 1, 0], 0, 1.1, .62, { l: [.4, .3, .3] }) },
  xbow: { idle: K([-.2, 1.05, .22], [.1, -.35, .93], -.2, .04, .05, { l: [.12, 1.05, .45] }), ready: K([-.18, 1.2, .2], [.05, -.05, 1], -.35, .06, .1, { l: [.06, 1.22, .52] }), run: K([-.2, 1.15, .15], [.4, .3, .86], -.1, .22, .08, { l: [.12, 1.2, .42] }), block: K([-.16, 1.44, .16], [0, 0, 1], -.4, .06, .1, { l: [.02, 1.42, .52] }), down: K([-.5, .3, .2], [-.8, 0, .6], 0, .9, .8, { l: [.4, .3, .4] }) },
  cast: { idle: K([-.27, .98, .2], [0, .4, .9], -.08, .02, .03, { l: [.27, .94, .12] }), ready: K([-.2, 1.2, .42], [0, .75, .66], -.25, .06, .1, { l: [.2, 1.06, .34] }), run: K([-.38, 1.06, .14], [0, .5, .8], 0, .24, .08, { l: [.38, 1.04, .14] }), block: K([-.05, 1.34, .58], [0, .95, .3], -.3, .08, .14, { l: [.16, 1.14, .4] }), down: K([-.4, .28, .35], [0, 0, 1], 0, 1.1, .64, { l: [.4, .28, .35] }) },
  bare: { idle: K([-.3, .88, .08], [0, -1, 0], 0, .02, .02, { l: [.3, .88, .08] }), ready: K([-.55, .95, .4], [0, -1, .3], 0, .18, .14, { l: [.55, 1.0, .4] }), run: K([-.5, .9, .3], [0, -1, 0], 0, .3, .14, { l: [.5, .9, .3] }), block: K([-.2, 1.2, .4], [0, 1, 0], 0, .1, .1, { l: [.2, 1.2, .4] }), down: K([-.4, .25, .4], [0, -1, 0], 0, 1.1, .7, { l: [.4, .25, .4] }) },
};
HOLD.spear = { idle: K([-.38, 1.12, .2], [-.02, 1, .02], 0, .02, .02, { l: [.29, .88, .07] }) }; for (const k of ['ready', 'run', 'block', 'down']) HOLD.spear[k] = HOLD.spear.idle;
// at the festival: the weapon hangs on the back and the hands are free
const CALM = { idle: K([-.3, .87, .08], [0, -1, 0], 0, .02, .02, { l: [.3, .87, .08] }), run: K([-.36, 1.12, .2], [0, 0, 1], 0, .22, .08, { l: [.36, 1.12, .2] }), rod: K([-.36, 1.08, .24], [0, 1, .04], 0, .02, .02, { l: [.28, .9, .1] }) };
/** what hands do while somebody talks. T: seconds, p: the hand that does more (-1 right), other: the other one */
const GEST = {
  talk: (T, G, p, o) => { const a = Math.sin(T * 3.1), b = Math.sin(T * 1.9 + 1); p[0] = .3 + .05 * b; p[1] = 1.14 + .1 * a; p[2] = .4 + .04 * b; if (o) { o[0] = .3; o[1] = 1.0 + .1 * Math.sin(T * 2.3 + 2) * (b > 0 ? 1 : 0); o[2] = .3; } G.tw += .06 * b; }, point: (T, G, p) => { p[0] = .24; p[1] = 1.42 + .015 * Math.sin(T * 4); p[2] = .72; },
  shrug: (T, G, p, o) => { p[0] = .48; p[1] = 1.16 + .03 * Math.sin(T * 5); p[2] = .28; if (o) { o[0] = .48; o[1] = 1.16; o[2] = .28; } }, wave: (T, G, p) => { p[0] = .4 + .1 * Math.sin(T * 9); p[1] = 1.76; p[2] = .2; }, wash: (T, G, p, o) => { G.ln = .5; G.cr += .1; p[0] = .14 + .04 * Math.sin(T * 5); p[1] = .98; p[2] = .56; if (o) { o[0] = .13; o[1] = .98 + .03 * Math.sin(T * 6); o[2] = .54; } },
  read: (T, G, p, o) => { G.ln = .1; p[0] = .15; p[1] = 1.2; p[2] = .42; if (o) { o[0] = .15; o[1] = 1.2; o[2] = .42; } }, give: (T, G, p, o) => { p[0] = .13; p[1] = 1.12; p[2] = .62; if (o) { o[0] = .13; o[1] = 1.12; o[2] = .62; } }, hit: (T, G, p) => { p[0] = .36; p[1] = 1.2 + .2 * Math.max(0, Math.sin(T * 6)); p[2] = .4; },
};
const mix = (a, b, k, o) => { for (let i = 0; i < 3; i++) { o.h[i] = lerp(a.h[i], b.h[i], k); o.d[i] = lerp(a.d[i], b.d[i], k); const al = a.l || a.h, bl = b.l || b.h; o.l[i] = lerp(al[i], bl[i], k); } o.tw = lerp(a.tw, b.tw, k); o.ln = lerp(a.ln, b.ln, k); o.cr = lerp(a.cr, b.cr, k); o.kick = lerp(a.kick || 0, b.kick || 0, k); return o; };
const blank = () => ({ h: [0, 0, 0], d: [0, 0, 1], l: [0, 0, 0], tw: 0, ln: 0, cr: 0, kick: 0 });

export class Person {
  constructor(s) {
    this.s = s; this.g = new THREE.Group(); this.body = new THREE.Group(); this.g.add(this.body); const k = this.k = s.size || 1, w = s.wide || 1;
    this.L = { ua: .29 * k * (s.arm || 1), fa: .28 * k * (s.arm || 1), th: .45 * k, sh: .45 * k, hip: .93 * k, sw: .2 * k * w, hw: .105 * k * w, neck: 1.5 * k };
    const seg = (r0, r1, l, m) => { const g = new THREE.CapsuleGeometry(1, 1, 5, 10), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i), a = sat((y + .5) / 1), r = lerp(r0, r1, a); p.setXYZ(i, p.getX(i) * r, y > .5 ? l / 2 + (y - .5) * r : y < -.5 ? -l / 2 + (y + .5) * r : y * l, p.getZ(i) * r); } g.computeVertexNormals(); return mesh(g, m); };
    const L = this.L, q = k * (s.limb || 1); this.p = {};
    for (const d of ['L', 'R']) { this.p['ua' + d] = seg(.052 * q, .068 * q, L.ua, s.sleeve); this.p['fa' + d] = seg(.04 * q, .055 * q, L.fa, s.fore || s.sleeve); this.p['th' + d] = seg(.068 * q, .098 * q, L.th, s.leg); this.p['sh' + d] = seg(.05 * q, .07 * q, L.sh, s.shin || s.leg);
      this.p['hd' + d] = mesh(rbox(.085 * q, .11 * q, .1 * q, .035 * q), s.hand || s.skin); this.p['ft' + d] = group(mesh(rbox(.115 * q, .1 * q, .3 * q, .045 * q), s.boot, 0, .05 * q, .07 * q)); }
    Object.values(this.p).forEach(o => this.body.add(o));
    this.pel = group(mesh(rbox(.34 * k * w, .22 * k, .24 * k, .09 * k), s.hipM || s.leg)); this.chest = new THREE.Group(); this.head = new THREE.Group(); this.wep = new THREE.Group(); this.off = new THREE.Group();
    const tor = mesh(rbox(.4 * k * w, .5 * k, .27 * k, .12 * k, 5), s.torso, 0, .24 * k, 0), pp = tor.geometry.attributes.position; for (let i = 0; i < pp.count; i++) { const y = pp.getY(i) / (.25 * k); pp.setX(i, pp.getX(i) * (.84 + .16 * y)); } this.chest.add(tor);
    this.body.add(this.pel, this.chest, this.head, this.wep, this.off); s.dress?.(this, k); this.now = blank(); this.goalP = blank(); this.gait = 0; this.sp = 0; this.dir = 0; this.roll = 0; this.look = 0; this.pitch = 0; this.hurt = 0; this.spin = 0; this.ready = 0; this.feet = [V(0, 0, 0), V(0, 0, 0)]; this.tip = V(0, 0, 0); this.base = V(0, 0, 0); this.first = false;
    this.lean2 = 0; this.fall = 0; this.lx = 0; this.lz = 0;
  }
  /** a: { mv, t, st, speed (m/s), dirRel (which way it moves against where it looks), ready, block, draw, charge, pitch, down, dodgeRel } */
  pose(a, dt) {
    const s = this.s, H = HOLD[s.hold], G = this.goalP, k = this.k, L = this.L, calm = !!a.calm && s.hold !== 'spear', rod = calm && !!this.rod, two = s.two && !calm, bow = s.hold === 'bow' && !calm; let quick = 12, spin = 0, roll = 0, sink = 0;
    const base = calm ? a.speed > 4.6 ? CALM.run : rod ? CALM.rod : CALM.idle : a.down ? H.down : a.block ? H.block : a.speed > 5 ? H.run : a.ready ? H.ready : H.idle; mix(base, base, 0, G);
    const m = a.m || a.mv && MOVES[a.mv], S = a.mv && SWING[a.mv];
    if (m && S) {
      const su = m.su + (a.extra || 0), t = a.t, e = su + m.ac; quick = 60;
      if (t <= su - 1) { const q = out(t / (su * .62)); mix(base, S[0], q, G); if (t > su * .62) { const c = (t - su * .62) / (su * .38); G.tw += Math.sign(S[0].tw || 1) * .12 * c; G.cr += .03 * c; } }
      else if (t <= e) { const q = sm((t - su + 1) / (m.ac + 1)); q < .5 ? mix(S[0], S[1], q * 2, G) : mix(S[1], S[2], q * 2 - 1, G); if (a.mv === 'hc' || m.arc === 360 && this.s.hold !== 'bare') spin = q * Math.PI * 2; }
      else { const q = sm((t - e - m.rc * .3) / (m.rc * .7)); mix(S[2], base, q, G); }
    } else if (a.charge) { const q = out(a.charge / 16); mix(base, SWING.h[0], q, G); const c = sat((a.charge - 16) / 30); G.cr += .14 * c; G.tw -= .15 * c; if (a.charge > 46) { G.h[0] += Math.sin(a.charge * 1.3) * .008; } quick = 30; }
    else if (a.draw !== undefined) { const q = sat(a.draw); mix(H.block, H.block, 0, G); G.tw = -1.0; G.l = [.16, 1.46, .74]; G.h = [lerp(.1, -.2, q), 1.47, lerp(.6, .1, q)]; quick = 26; }
    else if (a.aimX) { mix(H.block, H.block, 0, G); quick = 14; }
    else if (a.drink) { G.h = [-.08, 1.55, .24]; G.d = [0, .4, 1]; if (s.hold === 'bow') G.h = [-.05, 1.56, .22]; G.ln = -.12; quick = 14; }
    else if (a.kneel) { mix(HOLD.bare.down, HOLD.bare.down, 0, G); G.ln = .5; G.cr = .5; quick = 5; }
    else if (a.use) { G.ln = .5; G.cr = .34; G.h = [-.12, .7, .55]; if (G.l) G.l = [.16, .7, .55]; quick = 9; }
    if (a.act && GEST[a.act]) { const T = performance.now() / 1000, left = rod || s.hold === 'spear', p = left ? G.l : G.h, o = left ? null : G.l; GEST[a.act](T, G, p, o); if (left) { if (a.act === 'hit') { G.h[1] += .16 * Math.max(0, Math.sin(T * 6)); } } else p[0] = -p[0]; this.nod = Math.sin(T * 4.3) * .07; quick = 9; } else this.nod = 0;
    if (a.dodge !== undefined) { roll = sm(a.dodge) * Math.PI * 2; sink = Math.sin(sat(a.dodge) * Math.PI) * .42; G.cr = Math.max(G.cr, .3); quick = 30; }
    const f = 1 - Math.exp(-quick * dt), N = this.now; mix(N, G, f, N); this.hurt = Math.max(0, this.hurt - dt * 4); this.pitch = lerp(this.pitch, a.pitch || 0, 1 - Math.exp(-20 * dt));

    // the walk: feet swing by distance covered, so they do not slide
    const sp = a.dodge !== undefined ? 0 : a.speed, stride = sp > 5 ? 2.5 : 1.35 + sp * .16; this.gait += sp * dt / (stride * k) * Math.PI * 2; this.sp = lerp(this.sp, sp, 1 - Math.exp(-10 * dt)); this.dir += Math.atan2(Math.sin(a.dirRel - this.dir), Math.cos(a.dirRel - this.dir)) * (1 - Math.exp(-14 * dt));
    const mo = sat(this.sp / 1.2), rn = sat((this.sp - 4.8) / 1.5), bob = Math.abs(Math.sin(this.gait)) * (.025 + .04 * rn) * mo, up0 = a.calm ? .075 * (1 - .55 * mo) * (1 - rn) : 0, hipY = L.hip - (N.cr - up0) * k - bob - .015 - sink * k, br = Math.sin(performance.now() / 900 + this.L.sw * 60) * .008;
    const hipT = N.tw * .32, side = Math.sin(this.dir), fwd = Math.cos(this.dir), jerk = this.hurt * .35;
    this.pel.position.set(0, hipY, -N.ln * .12 * k); this.pel.rotation.set(N.ln * .25, hipT, 0);
    q0.setFromEuler(new THREE.Euler(N.ln - jerk + mo * .05 * fwd, N.tw, -side * .06 * mo, 'YXZ')); this.chest.quaternion.copy(q0); this.chest.position.set(0, hipY + .1 * k + br, -N.ln * .1 * k);
    const sc = this.chest.position, sh = t => t.multiplyScalar(1).applyQuaternion(q0).add(sc);
    // hands: given for a body of normal size, turned up or down with where he looks
    const piv = L.neck - .1, turnP = v => { if (!this.pitch) return v; const y = v.y - piv, z = v.z, c = Math.cos(this.pitch), n = Math.sin(this.pitch); v.y = piv + y * c + z * n; v.z = z * c - y * n; return v; };
    const dy = -N.cr * k * .75 - sink * k - bob, wr = turnP(t1.set(N.h[0] * k * (s.reach || 1), N.h[1] * k, N.h[2] * k * (s.reach || 1))).clone(), wd = V(N.d[0], N.d[1], N.d[2]).normalize(); if (this.first && two) { wr.z += .12; wr.y += .06; } if (this.pitch) { const c = Math.cos(this.pitch), n = Math.sin(this.pitch), y = wd.y, z = wd.z; wd.y = y * c + z * n; wd.z = z * c - y * n; } wr.y += dy + br;
    const wl = two ? wr.clone().addScaledVector(wd, -.24 * k) : turnP(t1.set(N.l[0] * k * (s.reach || 1), N.l[1] * k, N.l[2] * k * (s.reach || 1))).clone(); if (!two) wl.y += dy + br;
    if (!bow && !two && s.hold !== 'xbow' && !m) { const sw = Math.sin(this.gait) * (calm ? .2 : .16) * mo; if (!rod && s.hold !== 'spear') wr.z += sw; wl.z -= sw; }
    const shR = sh(V(-L.sw, .4 * k, 0)), shL = sh(V(L.sw, .4 * k, 0)); this.limb('uaR', 'faR', shR, wr, L.ua, L.fa, t2.set(-.6, -.6, -.7)); this.limb('uaL', 'faL', shL, wl, L.ua, L.fa, t2.set(.6, -.6, -.7)); this.p.hdR.position.copy(wr); this.p.hdL.position.copy(wl);
    this.p.hdR.quaternion.setFromUnitVectors(Y, wd); this.p.hdL.quaternion.copy(two ? this.p.hdR.quaternion : this.p.faL.quaternion);
    // weapon
    if (calm && s.hold !== 'cast') { const c = this.chest; if (s.hold === 'bow') { this.wep.position.set(0, .27 * k, -.27 * k); q1.setFromEuler(new THREE.Euler(0, Math.PI / 2, .62, 'ZYX')); } else if (s.two) { this.wep.position.set(-.2 * k, .62 * k, -.235 * k); q1.setFromEuler(new THREE.Euler(.06, 0, Math.PI + .46, 'ZYX')); } else { this.wep.position.set(0, .3 * k, -.24 * k); q1.setFromEuler(new THREE.Euler(0, Math.PI, .3)); } this.wep.position.applyQuaternion(c.quaternion).add(c.position); this.wep.quaternion.copy(c.quaternion).multiply(q1); if (this.bend) this.bend(0, this.body, wr, wl); }
    else if (s.hold === 'bow') { this.wep.position.copy(wl); this.wep.quaternion.setFromEuler(new THREE.Euler(-this.pitch, 0, a.draw !== undefined || a.aimX ? .12 : .5, 'YXZ')); this.bend?.(a.draw !== undefined ? sat(a.draw) : 0, this.body, wr, wl); }
    else { this.wep.position.copy(wr); q1.setFromUnitVectors(Y, wd); this.wep.quaternion.copy(q1); }
    if (this.rod) { this.rod.visible = calm; if (calm) { this.rod.position.copy(wr); this.rod.quaternion.copy(q0.setFromUnitVectors(Y, wd)); q0.copy(this.chest.quaternion); } }
    this.rings?.(a, dt, wr, wl, wd);
    if (s.shield) { this.off.position.copy(wl); this.off.quaternion.setFromEuler(new THREE.Euler(0, N.tw * .5 + (a.block || m && a.mv === 'bash' ? -.15 : .25), 0)); }
    // feet
    for (let i = 0; i < 2; i++) {
      const R = i === 1, ph = this.gait + (R ? Math.PI : 0), sx = R ? -1 : 1, c = Math.cos(ph), up = Math.max(0, -Math.sin(ph)), amp = stride * .25 * k * mo, st = (1 - mo) * (a.calm ? .07 : .17 + N.cr * .75) * (R ? -1 : 1) - (1 - mo) * .02, foot = t3.set(sx * (L.hw + .03 + N.cr * .16 * k), .0, st * k);
      foot.x += side * c * amp; foot.z += fwd * c * amp; foot.y += up * (.12 + .16 * rn) * k * mo; if (a.dodge !== undefined) { foot.y += sink * .5; foot.z *= .5; } if (N.kick > .02 && R) { foot.y += N.kick * .85 * k; foot.z += N.kick * .75 * k; }
      if (a.down) { foot.z -= .35 * k; }
      const hip = V(sx * L.hw, hipY - .03 * k, this.pel.position.z), an = foot.clone(); an.y += .09 * k; this.limb(R ? 'thR' : 'thL', R ? 'shR' : 'shL', hip, an, L.th, L.sh, t2.set(sx * .18, .1, 1)); const F = this.p[R ? 'ftR' : 'ftL']; F.position.copy(an); F.position.y -= .09 * k; F.rotation.set(up * .7 * mo * (rn + .4) - (N.kick > .02 && R ? N.kick * 1.2 : 0), hipT * .4 + sx * -.0 - sx * .12 * -1, 0);
    }
    this.head.position.copy(sh(V(0, .5 * k, .01))); this.look = lerp(this.look, a.look || 0, 1 - Math.exp(-8 * dt)); this.head.rotation.set(N.ln * .35 - this.pitch * .7 - jerk * .6 + (this.nod || 0), N.tw * .25 + this.look, 0, 'YXZ');
    // the whole of him: rolling, spinning, falling
    this.spin = spin; this.body.position.set(0, 0, 0); this.body.rotation.set(0, spin, 0);
    if (roll) { const ax = t0.set(Math.cos(a.dodgeRel), 0, -Math.sin(a.dodgeRel)); q0.setFromAxisAngle(ax, roll); this.body.quaternion.copy(q0); const c = t1.set(0, .55 * k, 0); this.body.position.copy(c).sub(c.clone().applyQuaternion(q0)); }
    this.fall = lerp(this.fall, a.dead ? 1 : 0, 1 - Math.exp(-7 * dt)); if (this.fall > .01) { q0.setFromAxisAngle(t0.set(1, 0, 0), -1.5 * this.fall * (a.deadF || 1)); this.body.quaternion.premultiply(q0); this.body.position.y += .12 * this.fall; }
    if (this.edge) { this.g.updateWorldMatrix(true, false); this.body.updateWorldMatrix(false, false); this.wep.updateWorldMatrix(false, false); this.tip.set(0, this.edge[1], 0).applyMatrix4(this.wep.matrixWorld); this.base.set(0, this.edge[0], 0).applyMatrix4(this.wep.matrixWorld); }
  }
  /** two bones from a to b, bending towards pole */
  limb(n1, n2, a, b, l1, l2, pole) {
    const d = V(0, 0, 0).subVectors(b, a); let l = d.length(); const mx = (l1 + l2) * .995; if (l > mx) { d.multiplyScalar(mx / l); b.copy(a).add(d); l = mx; } if (l < .08) l = .08; const u = d.clone().normalize(), c = (l1 * l1 + l * l - l2 * l2) / (2 * l1 * l), an = Math.acos(THREE.MathUtils.clamp(c, -1, 1)), po = pole.clone().addScaledVector(u, -pole.dot(u)).normalize(), e = a.clone().addScaledVector(u, Math.cos(an) * l1).addScaledVector(po, Math.sin(an) * l1);
    const put = (o, p, q) => { o.position.addVectors(p, q).multiplyScalar(.5); o.quaternion.setFromUnitVectors(Y, t0.subVectors(p, q).normalize()); }; put(this.p[n1], a, e); put(this.p[n2], e, b);
  }
  firstPerson(on) { if (this.first === on) return; this.first = on; this.head.visible = !on; this.chest.visible = !on; this.pel.visible = !on; if (this.s.two && !this.calm) this.wep.scale.set(on ? .62 : 1, on ? .88 : 1, on ? .62 : 1); }
}
