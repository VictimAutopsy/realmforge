// Guests on bad lines: uneven, some messages lost, out of order. Do they stay in the same world, do their own moves stay smooth, and does everything that happens reach them once?
import { newWorld } from '../js/sim/sim.js'; import { Host, Guest, diff, patch, plain } from '../js/sim/net.js'; import { botInput } from '../js/sim/bot.js'; import { ok, done } from './ok.mjs'; import zlib from 'node:zlib';
const copy = o => JSON.parse(JSON.stringify(o)), S = JSON.stringify;
{ const a = { x: 1, l: [1, { q: 2 }, 3], g: { a: 1, b: 2 }, n: null }, b = { x: 1.5, l: [1, { q: 5, r: [1] }], g: { b: 2, c: null }, n: { z: 1 } }; ok('a difference put on again gives the same', S(patch(a, copy(diff(a, b)))) === S({ ...b }) || JSON.stringify(sort(patch(a, copy(diff(a, b))))) === JSON.stringify(sort(b))); patch({}, JSON.parse('{"__proto__":[{"bad":1}]}')); ok('and nothing gets in by the back door', ({}).bad === undefined); }
function sort(v) { return Array.isArray(v) ? v.map(sort) : v && typeof v === 'object' ? Object.fromEntries(Object.keys(v).sort().map(k => [k, sort(v[k])])) : v; }
for (const [ping, jit, loss] of [[60, 10, 0], [120, 25, .03], [220, 40, .05]]) {
  let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647, one = () => (ping / 2 + r() * jit) / 1000 * 60;
  const w = newWorld({ seed: 21, party: [{ cls: 'rift', bot: { skill: .7, lead: true } }, { cls: 'way' }] }), H = new Host(w), wire = []; let bytes = 0, big = 0, acc = 0, ghost = { bot: { skill: .7 }, ai: null }, hits = 0, seen = 0, says = 0, seenSay = 0, early = [], pace = [];
  const G = new Guest(copy(H.whole()), 1, 4); H.clear(1);
  for (let t = 0; t < 60 * 80; t++) {
    const { ev, due } = H.tick(); if (ev.length) { wire.push([t + one(), 'e', copy([w.tick, ev])]); hits += ev.filter(e => e.k === 'hit').length; says += ev.filter(e => e.k === 'say' || e.k === 'chronicle').length; }
    if (due) { const m = H.pack(1), z = zlib.deflateRawSync(S(m)).length; bytes += z; big = Math.max(big, z); if (r() >= loss) wire.push([t + one(), 'g', copy(m)]); early.push(m.m); }
    for (const m of wire.filter(m => m[0] <= t)) m[1] === 'g' ? G.hear(m[2]) : m[1] === 'e' ? G.heard(...m[2]) : H.hear(1, m[2]); for (let i = wire.length; i--;) if (wire[i][0] <= t) wire.splice(i, 1);
    G.settle(); acc += G.pace(); while (acc >= 1) { acc--; const p = G.w.players[1], was = { bot: p.bot, ai: p.ai, rs: G.w.rs }; p.bot = ghost.bot; p.ai = ghost.ai; const inp = botInput(G.w, p); ghost.ai = p.ai; p.bot = was.bot; p.ai = was.ai; G.w.rs = was.rs; const o = G.tick(inp); seen += o.ev.filter(e => e.k === 'hit').length; seenSay += o.ev.filter(e => e.k === 'say' || e.k === 'chronicle').length; if (r() >= loss) wire.push([t + one(), 'h', copy(o.msg)]); }
  }
  const f = G.fixes.slice(100).sort((a, b) => a - b), q = k => f[Math.min(f.length - 1, Math.floor(f.length * k))], p = G.w.players[1], h = w.players[1], e = early.slice(400);
  console.log(`  ${ping} ms, ${loss * 100}% lost: corrections of their own place, middle ${q(.5).toFixed(3)} m, 95% ${q(.95).toFixed(3)} m, worst ${q(1).toFixed(2)} m; ${(bytes / 80 / 1024).toFixed(1)} KB a second, largest ${big}; presses come ${Math.min(...e)} to ${Math.max(...e)} steps early; blows ${hits}, seen ${seen}`);
  ok(`at ${ping} ms the guest's own moves are not pulled about`, q(.5) < .02 && q(.95) < .35); ok('both see the same fight', Math.hypot(p.x - h.x, p.z - h.z) < 4 && Math.abs(G.w.foes.length - w.foes.length) <= 2 && h.stats.dealt > 100);
  ok('the clocks find each other', e.filter(v => v >= 0).length > e.length * .9 && e.filter(v => v > 14).length < e.length * .1); ok('every word of the story arrives, once', Math.abs(says - seenSay) <= 1); ok('blows are seen about as often as they fall', Math.abs(seen - hits) <= Math.max(6, hits * .2));
}
{ // a line that dies for four seconds, and nonsense from outside
  const w = newWorld({ seed: 4, party: [{ cls: 'rift' }, { cls: 'way' }] }), H = new Host(w), G = new Guest(copy(H.whole()), 1, 4), N = { mx: 0, mz: 1, yaw: 0, pitch: 0, b: 0 }; const go = (n, line) => { for (let t = 0; t < n; t++) { const { due } = H.tick({ 0: N }); if (due && line) G.hear(copy(H.pack(1))); G.settle(); if (!G.lost) { const o = G.tick(N); if (line) H.hear(1, copy(o.msg)); } } };
  go(120, true); go(240, false); ok('without a word from the host the guest stands still', G.lost); go(60, true); ok('and finds back by itself', !G.lost && Math.hypot(G.w.players[1].x - w.players[1].x, G.w.players[1].z - w.players[1].z) < 1.5 && Math.abs(G.w.tick - w.tick) < 45);
  for (const m of [null, {}, { i: 'x' }, { i: [null, [1], ['a', []], [w.tick + 2, ['x', NaN, null, {}, 1e99, -5, 77]], [1e12, []]], a: 'q' }]) H.hear(1, m); for (let i = 0; i < 5; i++) H.tick({ 0: N }); ok('nonsense from a guest does no harm', Number.isFinite(w.players[1].x) && w.players[1].x === w.players[1].x);
  let threw = 0; for (const m of [{ t: 1e9, b: 0, d: {} }, { t: 1e9, b: 0, d: null }]) try { G.hear(m); } catch { threw++; } ok('and a broken world from a host is noticed', threw === 2);
}
{ // a press that comes late: the hero goes on walking, and an answer in a talk is not lost
  const w = newWorld({ seed: 4, party: [{ cls: 'rift' }, { cls: 'way' }] }), H = new Host(w), N = { mx: 0, mz: 0, yaw: 0, pitch: 0, b: 0 }, l = c => [0, 1, 0, 0, 0, 0, c], p = w.players[1]; for (let i = 0; i < 40; i++) { H.hear(1, { i: [[w.tick + 1, l(0)]] }); H.tick({ 0: N }); } const z = p.z; for (let i = 0; i < 12; i++) H.tick({ 0: N }); ok('when presses come late, the friend goes on walking', p.z - z > .7);
  for (let i = 0; i < 60; i++) H.tick({ 0: N }); const z2 = p.z; for (let i = 0; i < 20; i++) H.tick({ 0: N }); ok('but not for ever', p.z - z2 < .05); H.hear(1, { i: [[w.tick - 2, l(1002)]] }); H.tick({ 0: N }); ok('and what was chosen still counts', p.want === 2);
}
done();
