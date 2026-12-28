// The ground of the slice: where you can stand, what is solid, how to get from one place to another.
// Nothing here draws. World-module state (is the bridge standing?) is an input, so host and clients always agree.
export const hyp = Math.hypot;
export const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
export const wrap = a => { a = (a + Math.PI) % (Math.PI * 2); return a < 0 ? a + Math.PI : a - Math.PI; };
export const turnTo = (a, b, m) => a + clamp(wrap(b - a), -m, m);

export const PLACES = {
  refuge: { x: 0, z: 0, r: 15 }, clearing: { x: 0, z: 45, r: 14 }, wagon: { x: 0, z: 72, r: 11 },
  grove: { x: 38, z: 64, r: 11.5 }, approach: { x: 0, z: 112, r: 13 }, arena: { x: 0, z: 157, r: 21 },
};
const cap = (x0, z0, x1, z1, r) => ({ x0, z0, x1, z1, r });
export const AREA = [
  ...Object.values(PLACES).map(p => cap(p.x, p.z, p.x, p.z, p.r)),
  cap(0, 10, 0, 34, 4.6), cap(0, 56, 0, 66, 4.8), cap(0, 78, 0, 102, 3), cap(10, 48, 30, 58, 4.4),
  cap(42, 70, 42, 104, 4.6), cap(42, 104, 12, 112, 4.6), cap(0, 122, 0, 140, 4.6),
];
export const RIVER = { z0: 85.5, z1: 92.5, bridge: 1.9, fordX: 42, ford: 4.2 };
export const FIRES = [
  { id: 'fire0', x: 0, z: 2.5, name: 'the refuge' }, { id: 'fire1', x: -6.5, z: 77, name: 'the south bank' }, { id: 'fire2', x: 3.2, z: 130, name: 'the ruin door' },
];

// Another country has a map of its own (js/sim/haven.js). Which one is meant stands in the world: w.mod.map. Without one it is Whisperwood, and everything below is about that.
export const CHARTS = {}; let M = null;
export function chart(id) { M = CHARTS[id] || null; return M; }
export const places = () => M ? M.places : PLACES;

export const segD = (x, z, c) => {
  const dx = c.x1 - c.x0, dz = c.z1 - c.z0, l = dx * dx + dz * dz;
  const t = l ? clamp(((x - c.x0) * dx + (z - c.z0) * dz) / l, 0, 1) : 0;
  const px = c.x0 + dx * t, pz = c.z0 + dz * t; return [hyp(x - px, z - pz), px, pz];
};
/** less than 0 inside the land one can walk, more than 0 in the thick forest */
export function areaD(x, z) { if (M) return M.areaD(x, z); let d = 1e9; for (const c of AREA) d = Math.min(d, segD(x, z, c)[0] - c.r); return d; }
export const riverOpen = (mod, x) => (mod.bridge === 'whole' && Math.abs(x) < RIVER.bridge) || Math.abs(x - RIVER.fordX) < RIVER.ford;

const C = (x, z, r, h = 5, k = 'tree') => ({ x, z, r, h, k });
const X = (x, z, hx, hz, yaw, h, k) => ({ x, z, hx, hz, yaw, h, k, r: hyp(hx, hz) });
const SOLID = [
  C(0, 2.5, .8, .5, 'fire'), C(-6.5, 77, .6, .5, 'fire'), C(3.2, 130, .6, .5, 'fire'),
  X(-9, 3, 2.2, 1.7, .5, 2.4, 'tent'), X(8.5, 5.5, 2.2, 1.7, -.7, 2.4, 'tent'), X(7.5, -7, 2.2, 1.7, 2.4, 2.4, 'tent'),
  C(-7, 41, .8), C(8, 51.5, .9), C(-5, 53.5, .55, .9, 'rock'), C(9, 40, 1.0, 1.4, 'rock'),
  X(5.4, 73.5, 1.3, 2.5, .35, 2.2, 'wagon'), C(-7.5, 68, .8), 
  C(33, 60, .9), C(44.5, 61, 1.0), C(36, 71.5, .8), C(34.5, 66.8, .6, 1.6, 'tablet'), C(40.6, 68.4, .42, .6, 'chest'),
  C(-7, 108, .9), C(7.5, 117, .8), C(-6, 118, 1.1, 1.6, 'rock'), C(8, 106, .7, 1.2, 'rock'),
  X(-3.9, 134, .9, .9, 0, 6, 'pillar'), X(3.9, 134, .9, .9, 0, 6, 'pillar'),
  ...Array.from({ length: 8 }, (_, i) => { const a = (i + .5) / 8 * Math.PI * 2; return X(Math.sin(a) * 16.5, 157 + Math.cos(a) * 16.5, .85, .85, a, i % 3 ? 5 : 2.4, 'pillar'); }),
];
export const solids = () => M ? M.solids : SOLID;

/** put a body of radius r back where it may stand */
export function resolve(mod, a, r = a.r) {
  for (const s of solids()) {
    if (s.hx === undefined) {
      const dx = a.x - s.x, dz = a.z - s.z, d = hyp(dx, dz), m = s.r + r;
      if (d < m) { if (d < 1e-4) a.x += m; else { a.x = s.x + dx / d * m; a.z = s.z + dz / d * m; } }
    } else {
      if (Math.abs(a.x - s.x) > s.r + r || Math.abs(a.z - s.z) > s.r + r) continue;
      const c = Math.cos(s.yaw), n = Math.sin(s.yaw), dx = a.x - s.x, dz = a.z - s.z;
      let lx = dx * c - dz * n, lz = dx * n + dz * c; const qx = clamp(lx, -s.hx, s.hx), qz = clamp(lz, -s.hz, s.hz);
      let ex = lx - qx, ez = lz - qz; const d = hyp(ex, ez);
      if (d >= r) continue;
      if (d > 1e-4) { lx = qx + ex / d * r; lz = qz + ez / d * r; }
      else if (s.hx - Math.abs(lx) < s.hz - Math.abs(lz)) lx = Math.sign(lx || 1) * (s.hx + r); else lz = Math.sign(lz || 1) * (s.hz + r);
      a.x = s.x + lx * c + lz * n; a.z = s.z - lx * n + lz * c;
    }
  }
  if (M) return M.edge(mod, a, r);
  // the edge of the forest
  let best = 1e9, bx = 0, bz = 0, br = 0;
  for (const c of AREA) { const [d, px, pz] = segD(a.x, a.z, c); if (d - c.r < best) { best = d - c.r; bx = px; bz = pz; br = c.r; } }
  if (best > -r) { const dx = a.x - bx, dz = a.z - bz, d = hyp(dx, dz) || 1, m = Math.max(0, br - r); if (d > m) { a.x = bx + dx / d * m; a.z = bz + dz / d * m; } }
  // the river
  const R = RIVER;
  if (a.z > R.z0 - r && a.z < R.z1 + r && !riverOpen(mod, a.x)) {
    const inside = a.z > R.z0 && a.z < R.z1, wasOn = inside && ((mod.bridge === 'whole' && Math.abs(a.x) < R.bridge + 1.2) || Math.abs(a.x - R.fordX) < R.ford + 1.2);
    if (wasOn) { if (Math.abs(a.x) < 6) a.x = clamp(a.x, -R.bridge, R.bridge); else a.x = clamp(a.x, R.fordX - R.ford, R.fordX + R.ford); }
    else a.z = a.z < (R.z0 + R.z1) / 2 ? R.z0 - r : R.z1 + r;
  }
}
/** can something fly from one to the other? */
export function sight(x0, z0, x1, z1, y = 1.2) {
  const L = hyp(x1 - x0, z1 - z0); if (L < .01) return true;
  const ux = (x1 - x0) / L, uz = (z1 - z0) / L;
  for (const s of solids()) {
    if (s.h < y) continue;
    const t = clamp((s.x - x0) * ux + (s.z - z0) * uz, 0, L), d = hyp(x0 + ux * t - s.x, z0 + uz * t - s.z);
    if (d < (s.hx === undefined ? s.r : Math.min(s.hx, s.hz)) && t > .1 && t < L - .1) return false;
  }
  return true;
}
/** can somebody walk straight from one to the other? */
export function walkable(mod, x0, z0, x1, z1, r = .45) {
  const L = hyp(x1 - x0, z1 - z0), n = Math.max(1, Math.ceil(L / .7)), ux = (x1 - x0) / (L || 1), uz = (z1 - z0) / (L || 1);
  for (let i = 1; i < n; i++) {
    const x = x0 + (x1 - x0) * i / n, z = z0 + (z1 - z0) * i / n;
    if (areaD(x, z) > -r * .6) return false;
    if (!M && z > RIVER.z0 - .3 && z < RIVER.z1 + .3 && !((mod.bridge === 'whole' && Math.abs(x) < RIVER.bridge - .2) || Math.abs(x - RIVER.fordX) < RIVER.ford - .3)) return false;
  }
  for (const s of solids()) {
    const t = (s.x - x0) * ux + (s.z - z0) * uz; if (t < 0 || t > L) continue;
    if (hyp(x0 + ux * t - s.x, z0 + uz * t - s.z) >= s.r + r) continue; if (!M || s.hx === undefined) return false;
    // long things, tables and stalls: by their real shape
    const c = Math.cos(s.yaw), q = Math.sin(s.yaw); for (let i = Math.max(0, t - s.r - r); i <= Math.min(L, t + s.r + r); i += .4) { const dx = x0 + ux * i - s.x, dz = z0 + uz * i - s.z; if (Math.abs(dx * c - dz * q) < s.hx + r && Math.abs(dx * q + dz * c) < s.hz + r) return false; }
  }
  return true;
}
const WOOD = [[0, 6.5], [0, -6], [4, 12], [0, 20], [0, 33], [3, 45], [-2, 47], [0, 58], [0, 64], [-1, 70], [-1, 76], [0, 81], [0, 97], [10, 48], [20, 53], [29, 57.5], [38, 58], [39, 66], [42, 72], [42, 82], [42, 97], [40, 104], [26, 108.5], [13, 111], [0, 104], [1, 112], [0, 122], [0, 128], [0, 134], [0, 140], [0, 150], [8, 157], [-8, 157], [0, 166], [-4, 73], [-1.5, 67], [40, 70.5], [30, 62], [35, 63.5], [8.4, 70.2], [8.6, 75], [6.5, 78.6], [3, 78], [2.6, 69.4], [7.2, 71]];
const G = {};
function graph(mod) {
  const NODES = M ? M.nodes : WOOD, k = M ? M.id : mod.bridge; if (G[k]) return G[k];
  return G[k] = NODES.map((a, i) => NODES.map((b, j) => [j, hyp(a[0] - b[0], a[1] - b[1])]).filter(([j, d]) => j !== i && d < 26 && walkable(mod, a[0], a[1], NODES[j][0], NODES[j][1])));
}
/** the next point to walk to on the way from a to b, or null when there is none */
export function nav(mod, x, z, tx, tz) {
  const NODES = M ? M.nodes : WOOD; if (walkable(mod, x, z, tx, tz)) return [tx, tz];
  const g = graph(mod), D = NODES.map((n) => { const d = hyp(n[0] - tx, n[1] - tz); return d < 30 && walkable(mod, n[0], n[1], tx, tz, .3) ? d : 1e9; }), done = NODES.map(() => 0);
  if (D.every(d => d > 1e8)) NODES.forEach((n, i) => { const d = hyp(n[0] - tx, n[1] - tz); if (d < 9) D[i] = d + 4; });
  for (;;) { let u = -1; for (let i = 0; i < D.length; i++) if (!done[i] && D[i] < 1e8 && (u < 0 || D[i] < D[u])) u = i; if (u < 0) break; done[u] = 1; for (const [v, d] of g[u]) if (D[u] + d < D[v]) D[v] = D[u] + d; }
  let best = null, bd = 1e8;
  NODES.forEach((n, i) => { const d = hyp(n[0] - x, n[1] - z); if (D[i] < 1e8 && d > .5 && d + D[i] < bd && walkable(mod, x, z, n[0], n[1], .3)) { bd = d + D[i]; best = n; } });
  if (!best) { let q = 1e9; for (let i = 0; i < NODES.length; i++) { const n = NODES[i], d = hyp(n[0] - x, n[1] - z); if (d > .6 && d < q && D[i] < 1e8) { q = d; best = n; } } }
  return best;
}
/** height of the ground; the same for arrows and for the picture */
export function groundY(x, z) {
  if (M) return M.groundY(x, z);
  const d = areaD(x, z);
  let y = Math.sin(x * .13 + 1) * Math.cos(z * .11) * .22 + Math.sin(x * .05 - z * .07) * .2;
  if (z > 134) y *= clamp((140 - z) / 6, 0, 1);
  if (d > -1) y += Math.min(1, (d + 1) / 12) * (2.2 + Math.sin(x * .21) * .8 + Math.cos(z * .17) * .9);
  const rm = (RIVER.z0 + RIVER.z1) / 2, rd = Math.abs(z - rm) / ((RIVER.z1 - RIVER.z0) / 2);
  if (rd < 1.6) { const ford = Math.abs(x - RIVER.fordX) < 7 ? .32 : 1, k = 1 - clamp((rd - .55) / 1.05, 0, 1); y = y * (1 - k) - 1.5 * ford * k * k * (3 - 2 * k); }
  return y;
}
/** what feet stand on: the bridge deck where there is one */
export function standY(mod, x, z) {
  if (M) return M.groundY(x, z);
  if (mod.bridge === 'whole' && Math.abs(x) < 2.6 && z > RIVER.z0 - 2.6 && z < RIVER.z1 + 2.6) {
    const k = (z - (RIVER.z0 + RIVER.z1) / 2) / 6.1; return Math.max(groundY(x, z), .28 + (1 - k * k) * .42);
  }
  return groundY(x, z);
}
