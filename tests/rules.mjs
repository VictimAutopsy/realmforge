// The promises a fight makes to the person playing. Each one is checked against the real rules, not a copy.
import { newWorld, step, snapshot, restore } from '../js/sim/sim.js';
import { makeFoe } from '../js/sim/ai.js';
import { B, MOVES, CLASSES, DIFF, FOES } from '../js/sim/data.js';
import { ok, done } from './ok.mjs';
const N = { mx: 0, mz: 0, yaw: 0, pitch: 0, b: 0 }, yard = (o = {}) => { const w = newWorld({ mode: 'yard', seed: 5, ...o }); return w; };
const run = (w, n, f = () => N) => { const ev = []; for (let i = 0; i < n; i++) { step(w, [typeof f === 'function' ? f(i) : f]); ev.push(...w.ev.map(e => ({ ...e, i }))); } return ev; };
const foe = (w, kind, d, st = 'move') => { const p = w.players[0]; const e = makeFoe(w, kind, p.x, p.z + d, 'yard'); e.st = st; e.cd = 9999; return e; };
const hitting = (w, kind, mv, d) => { const e = foe(w, kind, d); e.mv = mv; e.st = 'atk'; e.t = 0; e.tgt = w.players[0].id; e.extra = 0; return e; };

{ // a blow does nothing before it is seen, and only inside its reach
  const w = yard(), e = foe(w, 'hound', 2.2, 'idle'); const ev = run(w, 60, i => ({ ...N, b: i === 0 ? B.LIGHT : 0 })), h = ev.find(x => x.k === 'hit');
  ok('a light blow lands, in its active part', h && h.i >= MOVES.l1.su && h.i <= MOVES.l1.su + MOVES.l1.ac);
  const w2 = yard(); foe(w2, 'hound', 6, 'idle'); ok('and does not reach what is far', !run(w2, 60, i => ({ ...N, b: i === 0 ? B.LIGHT : 0 })).some(x => x.k === 'hit'));
}
{ // buffering: press early, it comes out; three presses make the chain
  const w = yard(), ev = run(w, 130, i => ({ ...N, b: i % 14 < 3 ? B.LIGHT : 0 })).filter(x => x.k === 'swing').map(x => x.mv); ok('pressing on makes the three-blow chain', ev.slice(0, 4).join() === 'l1,l2,l3,l1');
  const w2 = yard(), e2 = run(w2, 60, i => ({ ...N, mx: 1, b: i === 0 ? B.LIGHT : i === 14 ? B.HEAVY : i === 18 ? B.DODGE : 0 })).filter(x => x.k === 'dodge' || x.k === 'swing'); ok('the newest press wins over an older one', e2[1].k === 'dodge');
}
{ // a dodge calls off a wind-up early, not late
  const f = at => { const w = yard(); return run(w, 40, i => ({ ...N, mx: 1, b: i === 0 ? B.LIGHT : i === at ? B.DODGE : 0 })).find(x => x.k === 'dodge')?.i; };
  ok('a dodge answers at once early in a swing', f(4) === 4); ok('and waits once you are committed', f(11) > 18);
}
for (const [mv, kind, d] of [['bite', 'hound', 1.6], ['mace', 'enforcer', 2], ['limb', 'rootbound', 2.6], ['sweep', 'guardian', 4.4]]) {
  const m = MOVES[mv], go = f => { const w = yard(); hitting(w, kind, mv, d); w.players[0].yaw = 0; return run(w, m.su + m.ac + 12, f).map(x => x.k); };
  ok(mv + ' hurts who stands there', go(() => N).includes('hurt'));
  ok(mv + ' passes through a dodge made just before', (r => r.includes('evade') && !r.includes('hurt'))(go(i => ({ ...N, mz: 1, b: i === m.su - 4 ? B.DODGE : 0 }))) || !go(i => ({ ...N, mz: -1, b: i === m.su - 4 ? B.DODGE : 0 })).includes('hurt'));
  ok(mv + ' is held by a block', (r => r.includes('blocked') && !r.includes('hurt'))(go(i => ({ ...N, b: i > 4 ? B.BLOCK : 0 }))));
  ok(mv + ' is turned by a block at the last moment', go(i => ({ ...N, b: i >= m.su - 3 ? B.BLOCK : 0 })).includes('parry'));
  ok(mv + ' can be read: at least 0.4 s of warning', m.su >= 24);
}
{ // hammering the block button is not a parry
  const m = MOVES.mace, w = yard(); hitting(w, 'enforcer', 'mace', 2); ok('hammering block does not parry', !run(w, 60, i => ({ ...N, b: i % 8 < 4 ? B.BLOCK : 0 })).some(x => x.k === 'parry'));
}
{ // interrupting
  const w = yard(), e = hitting(w, 'enforcer', 'mace', 2.2); const ev = run(w, 60, i => ({ ...N, b: i < 1 ? B.SKILL : 0 })); ok('a heavy blow into a wind-up cuts it short', ev.some(x => x.k === 'cut') && !ev.some(x => x.k === 'hurt'));
  const w2 = yard(), q = foe(w2, 'enforcer', 2.1); run(w2, 40, i => ({ ...N, b: i === 0 ? B.LIGHT : 0 })); ok('a raised shield stops a light blow', q.hp > q.maxHp - 6);
}
{ // from behind: longer warning
  const f = yaw => { const w = yard(); const e = foe(w, 'hound', 1.8); e.cd = 0; w.lastAtk = -999; w.players[0].yaw = yaw; const ev = run(w, 200, { ...N, yaw, b: B.STRAFE }); return ev.find(x => x.k === 'tell'); };
  ok('a blow from behind is announced for longer', f(Math.PI)?.extra > 5 && f(0)?.extra === 0);
}
{ // turns: a crowd never piles on
  for (const [party, most] of [[1, 1], [2, 2], [4, 3]]) { const w = yard({ party: Array.from({ length: party }, (_, i) => ({ cls: 'rift', bot: { skill: 0 } })) }); for (let i = 0; i < 9; i++) { const e = foe(w, 'hound', 6); e.x += i - 4; e.cd = 0; e.hp = e.maxHp = 1e6; } for (const p of w.players) { p.hp = p.maxHp = 1e6; } let top = 0; for (let i = 0; i < 2400; i++) { step(w, w.players.map(() => N)); top = Math.max(top, w.foes.filter(e => e.st === 'atk' && e.t <= MOVES[e.mv].su + e.extra + MOVES[e.mv].ac).length); } ok(`nine hounds on ${party}: never more than ${most} at once (${top})`, top <= most && top > 0); }
}
{ // the same whatever the camera: the world is never told which it is
  const { readFileSync, readdirSync } = await import('node:fs'), src = readdirSync(new URL('../js/sim/', import.meta.url)); ok('the rules never ask about the camera', !src.some(f => /\bcamera\.\w|firstPerson|\bwindow\.\w|\bdocument\.\w|Math\.random|Date\.now/.test(readFileSync(new URL('../js/sim/' + f, import.meta.url), 'utf8'))));
}
{ // down, and up again
  const w = yard(); w.mode = 'run'; const p = w.players[0]; p.hp = 1; hitting(w, 'hound', 'bite', 1.5); const ev = run(w, 260); ok('alone, you get up once by yourself', ev.some(x => x.k === 'down') && ev.some(x => x.k === 'wind') && p.st !== 'down');
  const w2 = yard({ party: [{ cls: 'rift' }, { cls: 'way' }] }); w2.mode = 'run'; const [a, b] = w2.players; b.st = 'down'; b.hp = 0; b.x = a.x + 1; b.z = a.z; const e2 = run(w2, 160, { ...N, b: B.USE }); ok('a friend can be helped up', e2.some(x => x.k === 'rise') && b.hp > 0);
}
{ // saving in the middle of a fight changes nothing
  const mk = () => newWorld({ seed: 9, party: [{ cls: 'rift', bot: { skill: .6, lead: true } }, { cls: 'way', bot: { skill: .6 } }] }); const a = mk(); for (let i = 0; i < 2400; i++) step(a); const b = restore(snapshot(a)); for (let i = 0; i < 2400; i++) { step(a); step(b); } ok('a saved world goes on exactly as the one never saved', snapshot(a) === snapshot(b)); ok('and the same start gives the same fight', (() => { const c = mk(); for (let i = 0; i < 4800; i++) step(c); return snapshot(c) === snapshot(a); })());
}
{ // losing at the wagon is not the end of the story
  const w = newWorld({ seed: 3, party: [{ cls: 'rift' }] }), p = w.players[0]; w.foes.find(e => e.kind === 'enforcer' && e.st === 'stand') && Object.assign(p, { x: -.8, z: 72.4 }); run(w, 3); run(w, 3, { ...N, b: B.USE }); ok('the sergeant can be spoken to', !!w.talk); run(w, 2, { ...N, choice: 1 }); p.wind = 0; p.hp = 1; const ev = run(w, 1500); ok('losing there changes the road but never closes it', w.run.facts.wagon === 'lost' && w.run.stage === 'cross' && p.st !== 'down');
}
done();
