// Whole runs from the first step to the last, by people of very different skill. Nobody may ever get stuck, and every ending must be reachable.
import { play } from './lib.mjs'; import { ok, done } from './ok.mjs'; import { snapshot } from '../js/sim/sim.js';
const part = +(process.argv[2] || 0), of = +(process.argv[3] || 1), seen = {}; let n = 0, stuck = 0, sb = 0, open = 0; const by = {};
const P = [['rift'], ['way'], ['rift', 'way'], ['way', 'rift', 'way'], ['thread'], ['rift', 'way', 'thread'], ['thread', 'rift']];
for (let s = 0; s < 126; s++) { if (s % of !== part) continue; n++;
  const r = play({ seed: 1000 + s * 7919, party: P[s % P.length], skill: [.15, .4, .65, .9][(s >> 1) % 4], pick: 1 + s % 3, still: s % 4 < 2, diff: ['story', 'adventurer', 'veteran'][Math.floor(s / P.length) % 3], max: 60 * 60 * 60 }), R = r.w.run;
  if (!r.won) { stuck++; const p = r.w.players[0]; console.log('  not finished', s, R.stage, p.x.toFixed(0), p.z.toFixed(0), p.st, R.setbacks, r.w.encs.map(e => e.id + ':' + e.st).join()); } sb += R.setbacks; { const k = r.w.diff + ' ' + P[s % P.length].map(c => c[0]).join('+') + ' skill ' + [.15, .4, .65, .9][(s >> 1) % 4]; (by[k] ||= []).push(R.setbacks); }
  if (Object.values(R.promises).some(v => v === 'planted' || v === 'developed')) open++; if (R.end?.some(l => !l)) open++;
  for (const k of ['wagon', 'guardian', 'bridge', 'patrol']) seen[k + ':' + R.facts[k]] = 1 + (seen[k + ':' + R.facts[k]] || 0); for (const l of R.log) seen['s:' + l.picked] = 1 + (seen['s:' + l.picked] || 0); }
ok(`all ${n} runs came to an end`, !stuck); ok('nothing the story promised was left hanging', !open); console.log('  setbacks a run', (sb / n).toFixed(2)); console.log('  falls: ' + Object.entries(by).sort().map(([k, v]) => k + ': ' + v.join(' ')).join(', ')); console.log('  seen ' + JSON.stringify(seen));
done();
