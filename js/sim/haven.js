// Havenreach on the evening of the festival: the road and the village before the east gate, the street with the blue shutters, the market square below the castle.
// Where one can walk and what is in the way. What it looks like is in js/view/city.js, who is there in js/sim/fest.js. +z is north, +x is WEST.
// The measures are those of real ones: the square is as large as the esplanade below Edinburgh's castle, and the street is narrow so that it hides all of it until one comes out.
import { CHARTS, hyp, clamp, segD } from './geo.js';

const cap = (x0, z0, x1, z1, r) => ({ x0, z0, x1, z1, r }), C = (x, z, r, h, k, o) => ({ x, z, r, h, k, ...o }), X = (x, z, hx, hz, yaw, h, k, o) => ({ x, z, hx, hz, yaw, h, k, r: hyp(hx, hz), ...o });
let s0 = 11; const rr = (a = 0, b = 1) => { s0 = s0 * 16807 % 2147483647; return a + (b - a) * s0 / 2147483647; };

export const SQ = { hx: 62, hz: 46 };                     // half of the square
export const GATE = { x: -130, z: -104, w: 3.4 };         // the arch in the wall
export const STREET = [[-114, -104], [-90, -98], [-66, -84], [-45.4, -67], [-45.4, -38]]; export const STREET_R = 4.4;
/** a place in the street: on which stretch, how far along it, how far from its middle (more than 0: on the left hand). And which way one looks from there to the middle */
export const onSt = (i, s, p) => { const [a, b] = STREET[i], [c, d] = STREET[i + 1], l = hyp(c - a, d - b), u = (c - a) / l, v = (d - b) / l, k = p > 0 ? -1 : 1; return { x: a + u * s + v * p, z: b + v * s - u * p, yaw: Math.atan2(v * k, -u * k), along: Math.atan2(-v, u) }; };
/** balconies with somebody on them, and ladders */
export const BALC = [onSt(1, 19.5, 5.7), onSt(1, 20.5, -5.7), onSt(2, 14, -5.7)], BALC_Y = 3.4, LADDERS = [onSt(0, 16.5, -4.95), onSt(2, 9, 4.95)];
const BOX2 = onSt(2, 14, 3.5);
export const FOUNT = { x: 0, z: 4, r: 7.4 }, DANCE = { x: -25, z: 7, r: 8.2 }, RING = { x: 38, z: -22, r: 6 }, PLAY = { x: 25, z: 8 }, BAND = { x: -25, z: 18.6 };
export const STAIRS = { hx: 12, z0: 46, z1: 74, up: 7 };

export const AREAS = [cap(-196, -104, -120, -104, 7), cap(-166, -104, -166, -104, 13), cap(-136, -104, -122, -104, GATE.w), cap(-115, -104, -115, -104, 10.5), ...STREET.slice(1).map((b, i) => cap(...STREET[i], ...b, STREET_R))];
AREAS[0].x1 = -140.2;
const boxD = (x, z) => { const a = Math.abs(x) - SQ.hx, b = Math.abs(z) - SQ.hz; return a > 0 && b > 0 ? hyp(a, b) : Math.max(a, b); };
const areaD = (x, z) => { let d = boxD(x, z); for (const c of AREAS) d = Math.min(d, segD(x, z, c)[0] - c.r); return d; };

// ---- what stands in the square. face: which way its front looks
export const STALLS = [];
const stall = (x, z, yaw) => STALLS.push({ x, z, yaw, n: STALLS.length });
for (const s of [-1, 1]) {
  for (let i = 0; i < 4; i++) stall(s * (13.5 + i * 8), 24 + (i % 2) * .7, Math.PI);
  for (let i = 0; i < 5; i++) stall(s * (17 + i * 8.6), 36 - (i % 2) * .8, Math.PI);
  for (let i = 0; i < 9; i++) if (!(s < 0 && i < 2)) stall(s * 54, -34 + i * 8.2, -s * Math.PI / 2);
  for (let i = 0; i < 3; i++) stall(s * 41.5, -4 + i * 8, -s * Math.PI / 2);
}
export const TABLES = []; for (const z of [-20, -26, -32, -38]) for (const x of [-19.5, -7, 7, 19.5]) TABLES.push({ x, z, l: 9.4 });
export const COOK = { x: 0, z: -12.6 };
/** props on the road before the gate */
export const ROAD = { cart: { x: -187, z: -108.9, yaw: .15 }, trough: { x: -174, z: -96.6 }, bench: { x: -170.4, z: -112.4 }, stone: { x: -176.5, z: -99.2 }, donkey: { x: -166, z: -113.4, yaw: .7 }, pot: { x: -166.5, z: -95.4 }, bowls: { x: -160, z: -95.8, yaw: .1 }, desk: { x: -143.4, z: -98.6 }, stack: { x: -151, z: -98.4 } };

/** they carry the lanterns over the tables */
export const POLES = [-17, -40].flatMap(z => [-26, -13.2, 13.2, 26].map(x => [x, z]));
const R = ROAD, SOLIDS = [
  C(FOUNT.x, FOUNT.z, FOUNT.r, 1.05, 'fount'), C(FOUNT.x, FOUNT.z, 1.7, 13, 'mast'), C(DANCE.x, DANCE.z, DANCE.r, .3, 'dance'), X(BAND.x, BAND.z, 4.4, 1.9, 0, 1.6, 'band'), C(RING.x, RING.z, RING.r + .3, 1.1, 'ring'), X(PLAY.x, PLAY.z + 7, 2.4, 1.2, 0, 3.6, 'puppets'), C(PLAY.x, PLAY.z + 1, 4.6, .8, 'watch'),
  X(COOK.x, COOK.z, 6.4, 1.5, 0, 1.5, 'cook'), ...STALLS.map(s => X(s.x, s.z, 2.1, 1.25, s.yaw, 2.5, 'stall')), ...TABLES.map(t => X(t.x, t.z, t.l / 2 + .3, 1.35, 0, 1.2, 'table')),
  X(0, SQ.hz + .1, STAIRS.hx + 2, .8, 0, 1.9, 'guards'), X(45, 12.4, .5, 1.2, 0, 1.4, 'box'), ...POLES.map(([x, z]) => C(x, z, .16, 4.8, 'pole')), ...[[-135.6, 4.4], [-124, 4.6]].flatMap(([x, z]) => [-1, 1].map(s => C(x, GATE.z + s * z, .5, 2, 'fire'))),
  X(R.cart.x, R.cart.z, 1.9, 1.1, R.cart.yaw, 1.5, 'cart'), X(R.trough.x, R.trough.z, 1.5, .5, 0, .8, 'trough'), X(R.bench.x, R.bench.z, 1.3, .35, 0, .6, 'bench'), C(R.stone.x, R.stone.z, .42, 1, 'stone'), X(R.donkey.x, R.donkey.z, .45, 1.1, R.donkey.yaw, 1.3, 'donkey'), C(R.pot.x, R.pot.z, 1, 1.3, 'pot'), X(R.bowls.x, R.bowls.z, 1.9, 1, R.bowls.yaw, 1.4, 'wagon2'), X(R.desk.x, R.desk.z + .55, 1.3, 1.1, 0, 2.5, 'desk'), X(R.stack.x, R.stack.z, 2, .9, 0, 1.3, 'stack'),
  X(-137.5, -98.4, .5, 2.4, 0, 1.2, 'rail'), C(-108, -110.5, 1, 1.4, 'barrels'), C(-120, -96.8, 1.1, 1.5, 'barrels'), X(-84, -98.2, 1.4, .5, .5, 1, 'boxes'), X(BOX2.x, BOX2.z, 1.1, .5, BOX2.along, 1, 'boxes'),
];
// people who stand together and talk. They stay where they are, and one walks round them
/** where people walk, and where nothing may stand: from the street to everywhere else */
export const LANES = [[[-45.4, -38], [-40, -14], [-14, -8.4], [14, -8.4], [39, -8.6], [46.6, -8.6], [47, 6], [47, 30]], [[-45.4, -38], [-47.5, -10], [-47.5, 30], [0, 30], [47, 30]], [[0, 14], [0, 42.5]], [[-47.5, 30], [-46, 42.5], [46, 42.5], [47, 30]], [[-10.8, -8.4], [-11.6, 16], [0, 16], [11.6, 16], [10.8, -8.4]], [[14, -8.4], [27.8, -13], [27.8, -42.5], [-34, -42.5], [-45.4, -38]], [[46.6, -8.6], [47, -41], [27.8, -42.5]], [[-40, -14], [-29.5, -15.5], [-30, -42]]];
const laneD = (x, z) => { let d = 99; for (const L of LANES) for (let i = 1; i < L.length; i++) d = Math.min(d, segD(x, z, cap(...L[i - 1], ...L[i], 0))[0]); return d; };
export const KNOTS = [];
for (let i = 0; i < 6000 && KNOTS.length < 62; i++) {
  const x = rr(-58, 58), z = rr(-43, 43), n = 3 + Math.floor(rr(0, 3.6)), r = .55 + n * .13; if (laneD(x, z) < r + 1.9 || boxD(x, z) > -1.6 - r) continue;
  if (SOLIDS.some(s => { const d = hyp(x - s.x, z - s.z); return s.hx === undefined ? d < s.r + r + 1 : Math.max(Math.abs(x - s.x) - (Math.abs(Math.sin(s.yaw)) > .5 ? s.hz : s.hx), Math.abs(z - s.z) - (Math.abs(Math.sin(s.yaw)) > .5 ? s.hx : s.hz)) < r + 1; }) || KNOTS.some(k => hyp(k.x - x, k.z - z) < k.r + r + 1.4)) continue; KNOTS.push({ x, z, r, n });
}
KNOTS.push({ x: -118, z: -109.6, r: .95, n: 3 }, { x: -110, z: -98, r: 1, n: 4 }, { x: -174.4, z: -113.6, r: 1, n: 4 }, { x: -158.5, z: -112.3, r: 1.1, n: 4 }, { x: -185, z: -99.2, r: .9, n: 3 });
SOLIDS.push(...KNOTS.map(k => C(k.x, k.z, k.r, 1.7, 'knot')));

/** the queue before the gate, from the front to the back */
export const QUEUE = Array.from({ length: 19 }, (_, i) => ({ x: -146.5 - i * 1.3 - (i % 3) * .2 - (i > 11 ? 13.4 : 0), z: -108.6 + Math.sin(i * 1.7) * .45 }));   // with a gap, for the way to the bench
SOLIDS.push(X(-154, -108.7, 8.1, .75, 0, 1.7, 'queue'), X(-179.2, -108.7, 4, .75, 0, 1.7, 'queue'));

const nodes = [[-190, -104], [-178, -104], [-166, -102], [-152, -103], [-142, -103], [-136, -104], [-128, -104], [-122, -104], [-115, -104], ...STREET.slice(1), [-169, -106], [-168.6, -110.6], [-164.6, -111.2], [-78, -91], [0, -42.5], [0, -35], [0, -29], [0, -23], [0, -16.6], [12, -16.6], [-12, -16.6], [-27, -16.4], [27, -16.4], [-55.7, -75.5], [-45.4, -52]]; for (const L of LANES) for (let i = 1; i < L.length; i++) { const [a, b] = L[i - 1], [c, d] = L[i], n = Math.max(1, Math.round(hyp(c - a, d - b) / 11)); for (let j = 0; j <= n; j++) { const x = a + (c - a) * j / n, z = b + (d - b) * j / n; if (!nodes.some(q => hyp(q[0] - x, q[1] - z) < 1)) nodes.push([x, z]); } }

CHARTS.haven = {
  id: 'haven', areaD, solids: SOLIDS, nodes,
  places: { road: { x: -168, z: -104, r: 32, n: 'The road to the east gate' }, gate: { x: -115, z: -104, r: 14, n: 'Inside the east gate' }, street: { x: -74, z: -80, r: 40, n: 'Shutter Row' }, square: { x: 0, z: 0, r: 78, n: 'The market square' } },
  groundY(x, z) { if (z > STAIRS.z0 && Math.abs(x) < STAIRS.hx + 40) return clamp((z - STAIRS.z0) / (STAIRS.z1 - STAIRS.z0), 0, 1) * STAIRS.up; return 0; },
  /** keep a body inside. While the guards have not let anybody through, the arch is closed */
  edge(mod, a, r) {
    if (mod.gate === 'shut' && a.x > GATE.x - 5.6 - r && a.x < GATE.x) a.x = GATE.x - 5.6 - r;
    let best = boxD(a.x, a.z), m = null, bx = 0, bz = 0; for (const c of AREAS) { const [d, px, pz] = segD(a.x, a.z, c); if (d - c.r < best) { best = d - c.r; m = c; bx = px; bz = pz; } } if (best <= -r) return;
    if (!m) { a.x = clamp(a.x, -SQ.hx + r, SQ.hx - r); a.z = clamp(a.z, -SQ.hz + r, SQ.hz - r); return; }
    const dx = a.x - bx, dz = a.z - bz, d = hyp(dx, dz) || 1, q = Math.max(0, m.r - r); if (d > q) { a.x = bx + dx / d * q; a.z = bz + dz / d * q; }
  },
};
