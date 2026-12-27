// Whole adventures with gear and mastery put together by chance: what they give, and that nobody loses their way with any of it. node tests/kitruns.mjs [part] [of]
import { CLASSES } from '../js/sim/data.js'; import { LAST, sound, STEPS } from '../js/sim/kit.js'; import { play } from './lib.mjs'; import { ok, done } from './ok.mjs';
const part = +(process.argv[2] || 0), of = +(process.argv[3] || 1), got = []; let chest = 0, boss = 0, bad = 0, n = 0;
for (let s = part; s < 12; s += of) { n++; const c = Object.keys(CLASSES)[s % 3]; let k = (s * 7919 + 4177) % (LAST + 1); while (!sound(k)) k = (k + 101) % (LAST + 1); let g = 0;
  const r = play({ seed: 77 + s * 131, party: [c], kits: [k], skill: .75, max: 60 * 60 * 40, each: w => { for (const e of w.ev) { if (e.k === 'learn') g += Object.values(e.got)[0]; if (e.k === 'gift') e.from === 'chest' ? chest++ : boss++; } } }); got.push(g); if (!r.won) bad++; }
console.log('  mastery from one adventure:', got.join(' ')); ok(`${n} adventures with gear come to an end, each with one gift from the guardian`, !bad && boss === n); ok('one gives the first step, but not all three', got.every(g => g >= STEPS[0] && g < STEPS[2] * .75));
done();
