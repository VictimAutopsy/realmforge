// A guest on a bad line: 120 ms there and back, uneven, some messages lost. Does he stay in the same world, and do his own moves stay smooth?
import { newWorld, snapshot } from '../js/sim/sim.js'; import { Host, Guest } from '../js/sim/net.js'; import { botInput } from '../js/sim/bot.js'; import { ok, done } from './ok.mjs';
const copy = o => JSON.parse(JSON.stringify(o));
for (const [ping, jit, loss] of [[60, 10, 0], [120, 25, .03], [220, 40, .05]]) {
  let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647, one = () => Math.round((ping / 2 + r() * jit) / 1000 * 60);
  const w = newWorld({ seed: 21, party: [{ cls: 'rift', bot: { skill: .7, lead: true } }, { cls: 'way' }] }), H = new Host(w), wire = []; let G = null, bytes = 0, off = [], ghost = { bot: { skill: .7 }, ai: null };
  const lead = Math.ceil((ping / 2 + jit) / 1000 * 60) + 3 + Math.round(loss * 100);   // the worse the line, the further ahead he runs
  for (let t = 0; t < 60 * 70; t++) {
    const { msg } = H.tick(); if (msg) { bytes += JSON.stringify(msg).length; if (!G) G = new Guest(copy(msg), 1, lead); else if (r() >= loss) wire.push([t + one(), 'g', copy(msg)]); }
    for (const m of wire.filter(m => m[0] <= t)) m[1] === 'g' ? G.hear(m[2]) : H.hear(1, m[2]); for (let i = wire.length; i--;) if (wire[i][0] <= t) wire.splice(i, 1);
    if (G) { const p = G.w.players[1]; const was = { bot: p.bot, ai: p.ai, rs: G.w.rs }; p.bot = ghost.bot; p.ai = ghost.ai; const inp = botInput(G.w, p); ghost.ai = p.ai; p.bot = was.bot; p.ai = was.ai; G.w.rs = was.rs; const o = G.tick(inp); if (r() >= loss) wire.push([t + one(), 'h', copy(o.msg)]); }
  }
  const f = G.fixes.slice(5).sort((a, b) => a - b), q = k => f[Math.min(f.length - 1, Math.floor(f.length * k))], p = G.w.players[1], h = w.players[1];
  console.log(`  ${ping} ms, ${loss * 100}% lost: corrections of his own place, middle ${q(.5).toFixed(3)} m, 95% ${q(.95).toFixed(3)} m, worst ${q(1).toFixed(2)} m; ${(bytes / 70 / 1024).toFixed(0)} KB a second before packing`);
  ok(`at ${ping} ms the guest's own moves are not pulled about`, q(.5) < .02 && q(.95) < .35);
  ok('and both see the same fight', Math.hypot(p.x - h.x, p.z - h.z) < 4 && Math.abs(G.w.foes.length - w.foes.length) <= 2 && h.stats.dealt > 100);
}
done();
