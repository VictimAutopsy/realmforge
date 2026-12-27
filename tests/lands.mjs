// Which attacks begin, which land, and what the one who was hit was doing. node tests/lands.mjs [runs] [skill] [party size] [diff]. A line that lands often on somebody who had no say in it is unfair.
import { play } from './lib.mjs'; const N = +(process.argv[2] || 12), skill = +(process.argv[3] || .85), n = +(process.argv[4] || 1), diff = process.argv[5] || 'adventurer', M = {};
for (let s = 1; s <= N; s++) { let was = {}; play({ seed: s * 77, party: ['rift', 'way', 'rift', 'way'].slice(0, n), skill, diff, pick: 1 + s % 3, each: w => {
  for (const e of w.ev) { if (e.k === 'tell') (M[e.mv] ||= { b: 0, l: 0, st: {} }).b++; if (e.k === 'hurt') { const f = w.foes.find(q => q.id === e.by), m = M[f?.mv] ||= { b: 0, l: 0, st: {} }, k = was[e.id] || '?'; m.l++; m.st[k] = (m.st[k] || 0) + 1; } }
  for (const p of w.players) was[p.id] = p.st + (p.winded ? '(winded)' : '') + (p.root > 0 ? '(rooted)' : ''); } }); }
for (const k in M) console.log(k.padEnd(9), String(M[k].b).padStart(5), 'begun', String(M[k].l).padStart(4), 'landed', (100 * M[k].l / M[k].b).toFixed(0).padStart(4) + '%', Object.entries(M[k].st).sort((a, b) => b[1] - a[1]).slice(0, 5).map(q => q.join(' ')).join(', '));
