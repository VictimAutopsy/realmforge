// The Horizon Bow (Bible: horn, copper hinges, a row of scallops; it folds for travelling and opens as it comes to hand). y runs up along it, z towards whoever is aimed at, x to the archer's left; the middle of the grip is at 0.
// It bends as a real one does: the string keeps its length, so how far the limbs come back follows from how far it is drawn.
import { THREE, mat, mesh, group, rbox } from './kit.js';
/** where the string hangs at rest behind the grip, and where on the string an arrow lies (m) */
export const BRACE = .142, NOCK = .046;
const HINGE = [.108, .010], ONE = [[0, 0], [.09, .030], [.20, .044], [.30, .028], [.365, -.012]], TWO = [[0, 0], [.06, -.040], [.13, -.092], [.19, -.122], [.225, -.126], [.250, -.112]], NOTCH = [.214, -.129], P1 = ONE.at(-1), D = Math.PI / 2;
const turn = ([y, z], a) => [y * Math.cos(a) - z * Math.sin(a), y * Math.sin(a) + z * Math.cos(a)], tip = b => { const p = turn(NOTCH, -b * .62), q = turn([P1[0] + p[0], P1[1] + p[1]], -b * .38); return [HINGE[0] + q[0], HINGE[1] + q[1]]; }, far = (b, d) => { const t = tip(b); return Math.hypot(t[0], t[1] + d); }, LONG = far(0, BRACE);
/** how much the limbs give when the string is this far behind the grip */
export const bent = d => { if (d <= BRACE) return 0; let lo = 0, hi = 1.5; for (let i = 0; i < 14; i++) { const m = (lo + hi) / 2; if (far(m, d) > LONG) lo = m; else hi = m; } return lo; };
/** a strip of horn along points [y, z], wide in x and flat; w, t: half its width and thickness along the way */
function limb(pts, w, t, n = 18, m = 12) {
  const c = new THREE.CatmullRomCurve3(pts.map(([y, z]) => new THREE.Vector3(0, y, z))), P = [], I = [], at = (l, u) => { const x = u * (l.length - 1), i = Math.min(l.length - 2, Math.floor(x)); return l[i] + (l[i + 1] - l[i]) * (x - i); }, p = new THREE.Vector3(), d = new THREE.Vector3();
  for (let i = 0; i <= n; i++) { const u = i / n; c.getPoint(u, p); c.getTangent(u, d); const a = at(w, u), b = at(t, u); for (let j = 0; j < m; j++) { const q = j / m * 2 * Math.PI, s = Math.sin(q), k = Math.cos(q), x = Math.sign(s) * Math.abs(s) ** .7 * a, h = Math.sign(k) * Math.abs(k) ** .8 * b; P.push(x, p.y - d.z * h, p.z + d.y * h); } }
  for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const a = i * m + j, b = i * m + (j + 1) % m; I.push(a, b, a + m, b, b + m, a + m); } for (let j = 1; j < m - 1; j++) { I.push(0, j + 1, j); const o = n * m; I.push(o, o + j, o + j + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
}
/** the arrow in his hand, as those in the quiver are: slim, three feathers close behind the string. It lies along z, its end at -.39 */
function shaft() {
  const g = group(mesh(new THREE.CylinderGeometry(.0036, .0036, .77, 8), mat(0xb59a6a, { rough: .7 }), 0, 0, 0, D), mesh(limb([[0, 0], [.022, 0], [.052, 0], [.070, 0]], [.0040, .0105, .0070, .0006], [.0040, .0030, .0020, .0006], 10, 8), mat(0x8d8f93, { metal: .5, rough: .4 }), 0, 0, .383, D), mesh(new THREE.CylinderGeometry(.0044, .0044, .014, 8), mat(0x2c2119), 0, 0, -.383, D)), V = [[0, .002], [.010, .013], [.030, .0145], [.055, .009], [.072, .002]];
  for (let i = 0; i < 3; i++) { const p = [], a = i * 2.0944 + .5, s = Math.sin(a), c = Math.cos(a); for (let j = 0; j < 4; j++) { const [z0, r0] = V[j], [z1, r1] = V[j + 1], P = (z, r) => [s * r, c * r, -.368 + z]; p.push(...P(z0, .002), ...P(z1, .002), ...P(z1, r1), ...P(z0, .002), ...P(z1, r1), ...P(z0, r0)); } const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); q.computeVertexNormals(); g.add(mesh(q, mat(i ? 0xc08a35 : 0xe0d2b0, { rough: .85, side: THREE.DoubleSide }))); }
  g.children.forEach(c => { c.castShadow = false; }); return g;
}
/** gives P its weapon and P.arrow, and P.string(d, fold, shake): the string this far behind the grip, folded from 0 (open) to 1 */
export function horizon(P, tinted) {
  const horn = mat(0x54382a, { rough: .42, own: true, scale: 11, amt: .4, rim: .25 }), pale = mat(0xb79a6c, { rough: .4, scale: 14, amt: .35 }), cop = mat(0xb0683e, { metal: .5, rough: .38, amt: .25, scale: 14, rim: .3 }), hide = mat(0x4a3021, { rough: .9 }), line = mat(0xe4d7b8, { rough: .8 }), w = P.wep, cyl = (a, b, h, n = 16) => new THREE.CylinderGeometry(a, b, h, n); P.tint = tinted([horn, .5]); P.arrow = shaft();
  w.add(mesh(cyl(.0148, .0148, .125, 18), hide, 0, 0, 0), ...Array.from({ length: 9 }, (_, i) => mesh(new THREE.TorusGeometry(.0140, .0017, 5, 16), hide, 0, -.054 + i * .0125, 0, D + (i % 2 ? .1 : -.1))), mesh(rbox(.008, .008, .026, .003), cop, .017, NOCK - .010, .002));
  P.limbs = [1, -1].map(s => {
    const half = new THREE.Group(), a = new THREE.Group(), b = new THREE.Group(); half.scale.y = s; w.add(half); half.add(mesh(limb([[.052, 0], [.075, .003], [.100, .009]], [.0150, .0175, .0165], [.0150, .0140, .0115], 6, 14), horn), mesh(cyl(.0115, .0115, .040), cop, 0, HINGE[0], HINGE[1], 0, 0, D), mesh(cyl(.0165, .0165, .008), cop, 0, .058, .001)); a.position.set(0, ...HINGE); half.add(a); a.add(mesh(limb(ONE, [.0150, .0172, .0168, .0150, .0130], [.0092, .0090, .0082, .0074, .0070], 22), horn), mesh(limb(ONE.map(([y, z]) => [y, z - .0062]), [.0110, .0125, .0120, .0108, .0092], [.0050, .0050, .0046, .0042, .0040], 22), pale));
    /* the row of scallops: at each hinge it lies over the horn like scales */ for (let r = 0; r < 3; r++) for (let i = 0; i < 2 + r % 2; i++) { const n = 2 + r % 2, m = mesh(new THREE.SphereGeometry(.0075, 10, 7), cop, (i - (n - 1) / 2) * .0118, .018 + r * .0115, .0135 + r * .0030); m.scale.set(1, 1.15, .42); a.add(m); }
    b.position.set(0, ...P1); a.add(b); b.add(mesh(cyl(.0095, .0095, .033), cop, 0, 0, 0, 0, 0, D), mesh(limb(TWO, [.0128, .0118, .0100, .0080, .0066, .0050], [.0070, .0064, .0058, .0052, .0048, .0040], 20), horn), mesh(cyl(.0085, .0098, .016, 12), cop, 0, .196, -.1235, -.25), mesh(new THREE.SphereGeometry(.0068, 10, 8), pale, 0, .250, -.112));
    return { half, a, b, s };
  });
  P.cord = [1, -1].map(() => { const m = mesh(cyl(.0015, .0015, 1, 6), line); m.castShadow = false; w.add(m); return m; }); const serve = mesh(cyl(.0024, .0024, .07, 6), hide); w.add(serve); serve.castShadow = false; const Y = new THREE.Vector3(0, 1, 0), v = new THREE.Vector3();
  P.string = (d, fold = 0, shake = 0) => {
    const b = bent(d), f = fold * fold * (3 - 2 * fold); for (const { half, a, b: c, s } of P.limbs) { a.rotation.x = -b * .38 + f * 3.02; c.rotation.x = -b * .62 - f * 2.86; half.position.x = s * .0165 * f; }
    const t = tip(b), open = fold < .06; P.cord.forEach((m, i) => { m.visible = open; if (!open) return; const s = i ? -1 : 1; v.set(0, t[0] * s - NOCK, t[1] + d + shake); m.position.set(0, NOCK + v.y / 2, -d - shake + v.z / 2); m.scale.y = v.length(); m.quaternion.setFromUnitVectors(Y, v.normalize()); }); serve.visible = open; serve.position.set(0, NOCK, -d - shake);
  };
  P.string(BRACE, 0);
}
