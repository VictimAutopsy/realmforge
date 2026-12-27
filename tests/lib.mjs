import { newWorld, step } from '../js/sim/sim.js';
export function play({ seed = 1, diff = 'adventurer', party, skill = .6, pick = 1, still = false, max = 60 * 60 * 25, each } = {}) {
  const w = newWorld({ seed, diff, party: party.map((c, i) => ({ cls: c, bot: { skill, lead: i === 0, still, pick: x => x.talk.id === 'sergeant' ? pick : 1 } })) });
  // functions cannot live in a world that is saved, so the picker is handed in from outside
  const log = {}; while (!w.run.end && w.tick < max) { step(w); for (const e of w.ev) log[e.k] = (log[e.k] || 0) + 1; each?.(w); }
  return { w, log, min: w.tick / 3600, won: !!w.run.end };
}
