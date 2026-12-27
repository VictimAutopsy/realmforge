// How each fight goes: how long, how many blows were begun and landed, what it cost. node tests/fights.mjs [skill] [runs] [diff]
import { play } from './lib.mjs';
const skill = +(process.argv[2] || .6), N = +(process.argv[3] || 30), diff = process.argv[4] || 'adventurer', only = +(process.argv[5] || 0);   // the last: only parties of that size, so four of these can run side by side
for (const party of [['rift'], ['way'], ['rift', 'way'], ['rift', 'way', 'rift', 'way']].filter(q => !only || q.length === only)) {
  const A = {}; let min = 0, sb = 0, won = 0, down = 0, still = 0;
  for (let s = 1; s <= N; s++) {
    let cur = null, t0 = 0;
    const r = play({ seed: s * 131, party, skill, pick: 1 + s % 3, still: s % 2 === 0, diff, each: w => {
      const E = w.encs.find(e => e.st === 'live'); if (E && cur !== E.id) { cur = E.id; t0 = w.tick; const a = A[cur] ||= { n: 0, t: 0, tell: 0, hurt: 0, cut: 0, dmg: 0 }; a.n++; }
      if (cur) { const a = A[cur]; for (const e of w.ev) { if (e.k === 'tell') a.tell++; if (e.k === 'hurt') { a.hurt++; a.dmg += e.dmg; } if (e.k === 'cut') a.cut++; } if (!E) { a.t += w.tick - t0; cur = null; } }
    } });
    min += r.min; sb += r.w.run.setbacks; won += r.won; down += r.log.down | 0; still += r.w.run.facts.guardian === 'stilled';
  }
  console.log(`${party.join('+').padEnd(20)} finished ${won}/${N}  ${(min / N).toFixed(1)} min  setbacks ${(sb / N).toFixed(2)}  downs ${(down / N).toFixed(2)}  stilled ${still}`);
  for (const k in A) { const a = A[k]; console.log(`   ${k.padEnd(9)} ${(a.t / a.n / 60).toFixed(0).padStart(4)} s  begun ${(a.tell / a.n).toFixed(1).padStart(5)}  landed ${(a.hurt / a.n).toFixed(1).padStart(4)}  cut short ${(a.cut / a.n).toFixed(1)}  damage ${(a.dmg / a.n).toFixed(0)}`); }
}
