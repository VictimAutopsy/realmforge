// The promises a fight makes to the person playing. Each one is checked against the real rules, not a copy.
import { newWorld, step, snapshot, restore, hurtPlayer } from '../js/sim/sim.js';
import { makeFoe, begin, foeHit } from '../js/sim/ai.js';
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
for (const [mv, kind, d] of [['bite', 'hound', 1.6], ['snap', 'hound', 1.6], ['mace', 'enforcer', 2], ['back', 'enforcer', 2], ['bash', 'enforcer', 1.7], ['limb', 'rootbound', 2.6], ['limb2', 'rootbound', 2.6], ['sweep', 'guardian', 4.4], ['sweep2', 'guardian', 4.4]]) {
  const m = MOVES[mv], go = f => { const w = yard(); hitting(w, kind, mv, d); w.players[0].yaw = 0; return run(w, m.su + m.ac + 12, f).map(x => x.k); };
  ok(mv + ' hurts who stands there', go(() => N).includes('hurt'));
  ok(mv + ' passes through a dodge made just before', (r => r.includes('evade') && !r.includes('hurt'))(go(i => ({ ...N, mz: 1, b: i === m.su - 4 ? B.DODGE : 0 }))) || !go(i => ({ ...N, mz: -1, b: i === m.su - 4 ? B.DODGE : 0 })).includes('hurt'));
  ok(mv + ' is held by a block', (r => r.includes('blocked') && !r.includes('hurt'))(go(i => ({ ...N, b: i > 4 ? B.BLOCK : 0 }))));
  ok(mv + ' is turned by a block at the last moment', go(i => ({ ...N, b: i >= m.su - 3 ? B.BLOCK : 0 })).includes('parry'));
  ok(mv + (m.link ? ' follows another: at least 0.26 s of warning' : ' can be read: at least 0.4 s of warning'), m.su >= (m.link ? 16 : 24));
}
// what comes running, or strikes all round: a dodge at the right moment gets one out of it, whichever way it goes
for (const [mv, kind, d] of [['rake', 'hound', 3.4], ['pounce', 'hound', 5], ['ram', 'enforcer', 5], ['spin', 'guardian', 4.4]]) {
  const m = MOVES[mv], go = (at, sd) => { const w = yard(); hitting(w, kind, mv, d); return run(w, m.su + m.ac + 10, i => ({ ...N, mx: sd, b: i === at ? B.DODGE : 0 })).map(x => x.k); }; let good = 0; for (let at = m.su - 14; at < m.su + m.ac; at++) for (const sd of [-1, 1]) if (!go(at, sd).includes('hurt')) good++;
  ok(mv + ' hurts who stands there', go(-1, 0).includes('hurt')); ok(`${mv} can be dodged, and not only in one instant (${good} ways)`, good >= 8);
}
{ // marks on the ground: from the middle of them there is always a way out, at a run or with one dodge
  for (const [mv, d] of [['stomp', 2.2], ['hammer', 6], ['slam', 4], ['drive', 7], ['sector', 7]]) for (const phase of [1, 3]) { const m = MOVES[mv]; let best = 1; for (let a = 0; a < 16 && best; a++) for (const dg of [0, 1]) { const w = yard(), e = foe(w, 'guardian', d); e.phase = phase; begin(w, e, mv, w.players[0], { link: true }); const dx = Math.sin(a * Math.PI / 8), dz = Math.cos(a * Math.PI / 8); const ev = run(w, m.su + 80, i => i < 14 ? N : { ...N, mx: dx, mz: dz, yaw: Math.atan2(dx, dz), b: dg && i === m.su - 8 ? B.DODGE : i < m.su + 4 ? B.SPRINT : 0 }); if (!ev.some(x => x.k === 'hurt')) { best = 0; break; } } if (phase === 1 || mv !== 'sector') ok(`${mv} in stage ${phase}: there is a way out after a quarter second of thinking`, !best); }
  { const w = yard(), e = foe(w, 'guardian', 14); w.players[0].z += 4; e.phase = 3; begin(w, e, 'rain', w.players[0], { link: true }); let an = 0; const ev = run(w, 220, i => { an += .021; return { ...N, mx: Math.sin(1.57 + an), mz: Math.cos(1.57 + an), b: B.SPRINT }; }); ok('who keeps running is not hit by what falls', !ev.some(x => x.k === 'hurt')); }
  { const f = at => { const w = yard(), e = foe(w, 'guardian', 7); begin(w, e, 'wake', w.players[0], { link: true }); return run(w, 170, i => ({ ...N, mz: 1, b: i === at ? B.DODGE : 0, ...(i < at - 1 ? { mz: 0 } : {}), ...(i > at + 30 ? { mz: 0 } : {}) })).some(x => x.k === 'hurt'); }; let n = 0; for (let t = 60; t < 130; t++) if (!f(t)) n++; ok(`the wave can be dodged through, within ${n} ticks`, n >= 10 && f(-9)); }
}
{ // blows that wait. Who dodges by habit is caught; who watches for the glint is not, at the speed people really react (a quarter second and a little for the screen)
  for (const [mv, kind, d] of [['mace', 'enforcer', 2], ['pounce', 'hound', 5], ['limb', 'rootbound', 2.6], ['sweep', 'guardian', 4.4]]) { const m = MOVES[mv]; let habit = 0, slow = 0, n = 0;
    for (const hold of [.6, .8, 1]) { const T = m.su + Math.round(m.hold * hold), go = f => { const w = yard(), e = hitting(w, kind, mv, d); e.extra = T - m.su; e.glint = T - DIFF.adventurer.glint; let g = 0; const ks = []; for (let i = 0; i < T + m.ac + 12; i++) { step(w, [{ ...N, mx: 1, ...(f(i, g) ? { b: B.DODGE } : { mx: 0 }) }]); for (const x of w.ev) { if (x.k === 'glint') g = i; ks.push(x.k); } } return ks.includes('hurt'); };
      n++; if (go(i => i === m.su - 7)) habit++; for (const r of [15, 17, 19]) if (go((i, g) => g && i === g + r)) slow++; }
    ok(`${mv} held: habit is caught (${habit} of ${n}), and watching is enough`, habit >= 1 && slow === 0); }
}
{ // whoever was hit gets his feet back before anything can hit him again
  const w = yard(), p = w.players[0]; const e = hitting(w, 'enforcer', 'mace', 1.6); hitting(w, 'enforcer', 'mace', 1.7).t = -30; hitting(w, 'enforcer', 'mace', 1.5).t = -46; const h = run(w, 140).filter(x => x.k === 'hurt').map(x => x.i); ok('no second blow while one cannot move', h.length < 2 || h[1] - h[0] > 50);
}
{ // variety: in a minute with each of them, one meets most of what it can do, and no two in a row are the same for long
  for (const [k, want] of [['hound', 4], ['enforcer', 4], ['marksman', 3], ['rootbound', 4]]) { const w = yard({ seed: 3, party: [{ cls: 'rift', bot: { skill: 1 } }] }), seen = new Set(); let l = '', same = 0, top = 0; for (let i = 0; i < 5400; i++) { if (!w.foes.some(e => e.st !== 'dead' && e.st !== 'yield')) { const e = foe(w, k, 5); e.cd = 20; } for (const p of w.players) p.hp = p.maxHp; step(w); for (const e of w.ev) if (e.k === 'tell') { seen.add(e.mv); same = e.mv === l ? same + 1 : 0; l = e.mv; top = Math.max(top, same); } } ok(`the ${k} shows ${seen.size} different attacks in a minute and a half`, seen.size >= want); ok(`and not the same one again and again (${top + 1} at most)`, top < 5); }
}
{ // the guardian: three stages, each with more than the last, each announced
  const by = [0, new Set(), new Set(), new Set()]; let right = 0; for (const seed of [8, 9, 10, 11, 12, 13, 14, 15]) { const w = yard({ seed, party: [{ cls: 'rift', bot: { skill: 1 } }, { cls: 'way', bot: { skill: 1 } }] }), e = foe(w, 'guardian', 9), ph = []; e.cd = 30; for (let i = 0; i < 60 * 240 && e.st !== 'dead'; i++) { for (const p of w.players) p.hp = p.maxHp; step(w); for (const v of w.ev) { if (v.k === 'tell') by[e.phase].add(v.mv); if (v.k === 'phase') ph.push(v.n); } } if (ph.join() === '2,3' && e.st === 'dead') right++; }
  ok('the guardian goes through its stages in order', right === 8); ok(`with more in each: ${by.slice(1).map(q => q.size).join(', ')}`, by[1].size >= 5 && by[2].size > by[1].size && by[3].size > by[2].size && [...by[1]].every(k => (MOVES[k].stage || 1) === 1));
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
{ // a party votes: most votes win, and a tie is rock, paper, scissors
  const at = n => { const w = newWorld({ seed: 3, party: ['rift', 'way', 'thread', 'rift'].slice(0, n).map(cls => ({ cls })) }); w.talk = { id: 'fragment', by: w.players[0].id, votes: {}, t: 0, who: '', s: '', o: [['a', '', true], ['b', '', true], ['c', '', true]] }; return w; };
  const say = (w, l) => { step(w, w.players.map((p, i) => ({ ...N, choice: l[i] || 0 }))); return w.ev; }, wait = (w, n) => { const ev = []; for (let i = 0; i < n && w.talk; i++) ev.push(...say(w, [])); return ev; }, got = w => w.run.facts.fragment, is = ['', 'kept', 'crown', 'broken'];
  let w = at(2); say(w, [2]); ok('two people: one vote alone decides nothing', !!w.talk && !got(w)); say(w, [0, 2]); ok('two people of one mind: it is done at once', got(w) === is[2]);
  w = at(3); say(w, [1, 3, 3]); ok('three people: most votes win, also against the one who asked', got(w) === is[3]);
  w = at(4); say(w, [1, 2, 2, 2]); ok('four people: three against one', got(w) === is[2]);
  w = at(2); say(w, [1, 3]); ok('two people, two answers: rock, paper, scissors', !!w.talk.rps); say(w, [1, 3]); ok('the press that voted is not a throw', !Object.keys(w.talk.rps.hand).length); wait(w, 30); say(w, [1]); ok('one hand waits for the other', !w.talk.rps.show); say(w, [0, 1]); ok('the same hand twice: nobody wins', w.talk.rps.show && w.talk.rps.left.length === 2); wait(w, 200); ok('and they play again', w.talk.rps.n === 2 && !w.talk.rps.show); say(w, [2, 3]); wait(w, 200); ok('scissors cut paper, and the winner’s answer is what happens', !w.talk && got(w) === is[3]);
  for (const [a, b, win] of [[1, 3, 0], [2, 1, 0], [3, 2, 0], [3, 1, 1], [1, 2, 1], [2, 3, 1]]) { w = at(2); say(w, [1, 2]); wait(w, 30); say(w, [a, b]); wait(w, 200); if (got(w) !== is[win + 1]) ok(`hands ${a} and ${b}`, false); }
  w = at(4); say(w, [1, 1, 2, 2]); wait(w, 30); say(w, [0, 1, 0, 1]); ok('two against two: only the first to speak for each side throws', !Object.keys(w.talk.rps.hand).length); say(w, [1, 0, 2]); wait(w, 200); ok('and paper wraps rock', got(w) === is[2]);
  w = at(3); say(w, [1, 2, 3]); wait(w, 30); say(w, [1, 2, 3]); ok('three hands, all different: nobody wins', w.talk.rps.left.length === 3); wait(w, 200); say(w, [1, 1, 3]); wait(w, 200); ok('one is out, the other two go on', w.talk.rps.o.join() === '1,2'); wait(w, 30); say(w, [2, 1, 1]); wait(w, 200); ok('until one is left', got(w) === is[1]);
  for (const n of [2, 3, 4]) { w = at(n); w.players.forEach((p, i) => { if (i) p.bot = { skill: .6 }; }); say(w, [2]); if (w.talk || got(w) !== is[2]) ok('alone with ' + (n - 1) + ' companions', false); } w = at(4); w.players[2].bot = { skill: .6 }; w.players[3].bot = { skill: .6 }; say(w, [1, 2, 2, 2]); ok('companions have no vote: alone one decides at once, and two people with two companions can be at a tie', !!w.talk?.rps && w.talk.rps.o.length === 2);
  w = at(2); say(w, [1, 2]); w.players[1].bot = { skill: .5 }; wait(w, 1500); ok('somebody who leaves in the middle does not hold it up', !w.talk && !!got(w));
  w = at(2); say(w, [1, 2]); wait(w, 6000); ok('somebody who falls asleep does not either', !w.talk && !!got(w)); w = at(2); say(w, [2]); wait(w, 1300); ok('nor somebody who never votes', got(w) === is[2]);
  w = at(2); say(w, [1, 2]); wait(w, 40); const c = restore(snapshot(w)); for (const v of [w, c]) { say(v, [3, 1]); wait(v, 60); } ok('a kept world goes on in the middle of the game', snapshot(w) === snapshot(c));
}
{ // when the whole party falls, the whole fight begins again
  const fallAt = (w, x, z) => { const p = w.players[0]; Object.assign(p, { x, z, wind: 1 }); run(w, 5); };
  const lose = w => { const p = w.players[0]; p.wind = 0; p.hp = 0; p.st = 'down'; p.t = 0; p.bleed = 1; run(w, 400); };
  const w = newWorld({ seed: 3, party: [{ cls: 'rift' }] }); w.run.stage = 'ruin'; fallAt(w, 0, 126); fallAt(w, 0, 152); const g = w.foes.find(e => e.kind === 'guardian'), id = g.id; ok('the boss wakes', w.encs.find(e => e.id === 'arena').st === 'live');
  for (let n = 0; n < 4; n++) { const b = w.foes.find(e => e.kind === 'guardian'); b.hp = b.maxHp * .2; b.phase = 3; b.open = 50; makeFoe(w, 'hound', 0, 150, 'arena'); lose(w); const c = w.foes.filter(e => e.enc === 'arena'); ok('fall ' + (n + 1) + ' to the boss: it has all its health again, and is in its first stage', c.length === 1 && c[0].hp === c[0].maxHp && c[0].phase === 1 && c[0].id === id && !c[0].open && w.players[0].st !== 'down'); fallAt(w, 0, 152); }
  { const bite = n => { const v = newWorld({ seed: 3, party: [{ cls: 'rift' }] }), p = v.players[0], h = v.foes.find(e => e.enc === 'clearing'); for (let k = 0; k < n; k++) { fallAt(v, h.hx, h.hz + 3); lose(v); } fallAt(v, h.hx, h.hz + 3); const e = v.foes.find(e => e.id === h.id), hp = p.hp = p.maxHp, eh = e.hp; Object.assign(p, { safe: 0, st: 'free', block: false }); hurtPlayer(v, e, p, { dmg: 20, w: 'light' }, 0); foeHit(v, p, e, 10, 1, {}); return [hp - p.hp, eh - e.hp, v.foes.length].join(); }; ok('and eight falls later everything hits as hard as before', bite(0) === bite(8)); }
  const v = newWorld({ seed: 3, party: [{ cls: 'rift' }] }), E = v.encs.find(e => e.id === 'clearing'), P0 = v.foes.filter(e => e.enc === 'clearing').length, wave = JSON.stringify(E.wave), h = v.foes.find(e => e.enc === 'clearing'); fallAt(v, h.hx, h.hz + 3); v.foes = v.foes.filter(e => e !== h); E.wave = null; lose(v); const l = v.foes.filter(e => e.enc === 'clearing'); ok('elsewhere too: the ones already beaten are back', l.length === P0 && l.every(e => e.hp === e.maxHp && e.st === 'idle') && JSON.stringify(E.wave) === wave);
  const y = yard(), b = foe(y, 'guardian', 6); b.hp = 50; b.phase = 3; lose(y); ok('and in the practice yard', b.hp > b.maxHp * .95 && b.phase === 1 && y.foes.length === 1);
}
{ // the Threadbinder: needles leave threads, pulling uses them up, the knot ties a group, the ward ties whoever struck it
  const T = { party: [{ cls: 'thread' }] }, th = (w, n = 200, f = i => ({ ...N, b: B.LIGHT })) => run(w, n, f);
  { const w = yard(T), e = foe(w, 'rootbound', 7, 'idle'), ev = th(w, 130); ok('holding the button throws one needle after another', ev.filter(x => x.k === 'swing').map(x => x.mv).slice(0, 4).join() === 'c1,c2,c3,c1'); ok('every needle that lands leaves a thread, five at most', ev.some(x => x.k === 'thread') && e.th >= 3 && (th(w, 200), e.th === 5)); ok('and needles alone do not stop what is big', !ev.some(x => x.k === 'cut')); run(w, 620); ok('threads do not hold for ever', e.th === 0); }
  { const w = yard(T), e = foe(w, 'rootbound', 7, 'idle'); w.players[0].yaw = 0; const ev = run(w, 60, i => ({ ...N, yaw: .25, b: i === 0 ? B.LIGHT : 0 })); ok('a needle finds its way to who is nearly in front', ev.some(x => x.k === 'hit')); const v = yard(T); foe(v, 'rootbound', 7, 'idle'); ok('but not to who is behind', !run(v, 60, i => ({ ...N, yaw: 3, b: i === 0 ? B.LIGHT : 0 })).some(x => x.k === 'hit')); }
  { const pull = n => { const w = yard(T), e = foe(w, 'rootbound', 7, 'idle'); e.th = n; e.thT = 400; const h = e.hp, d0 = e.z - w.players[0].z, ev = run(w, 60, i => ({ ...N, b: i === 0 ? B.HEAVY : 0 })); return { d: h - e.hp, th: e.th, near: d0 - (e.z - w.players[0].z), no: ev.some(x => x.k === 'no' && x.why === 'thread') }; }, a = pull(1), b = pull(5), c = pull(0); ok('pulling hurts more the more threads there are, and uses them up', b.d > a.d * 4 && b.th === 0); ok('and brings them closer', b.near > 1.5); ok('with nothing tied there is nothing to pull', c.no && c.d === 0); }
  { const w = yard(T), l = [foe(w, 'hound', 7), foe(w, 'hound', 7), foe(w, 'hound', 8)]; l[0].x -= 3; l[1].x += 3; l.forEach(e => { e.st = 'idle'; }); const far = () => Math.max(...l.map(e => Math.hypot(e.x - l[2].x, e.z - l[2].z))), d0 = far(); w.players[0].lock = l[2].id; run(w, 90, i => ({ ...N, lock: l[2].id, b: i === 0 ? B.SKILL : 0 })); ok('the knot drags a group together, ties and holds it', far() < d0 * .75 && l.every(e => e.th === MOVES.knot.threads && e.pin > 0)); ok('and needs its time again', w.players[0].cd > 400); }
  { const w = yard(T), g = foe(w, 'guardian', 6, 'open'), z = g.z; g.open = 300; g.th = 5; g.thT = 400; run(w, 60, i => ({ ...N, b: i === 0 ? B.HEAVY : 0 })); ok('what is too big stays where it is', Math.abs(g.z - z) < .6); }
  { const w = yard(T), e = hitting(w, 'enforcer', 'mace', 2); w.players[0].yaw = 0; const ev = run(w, MOVES.mace.su + 12, i => ({ ...N, b: i >= MOVES.mace.su - 3 ? B.BLOCK : 0 })); ok('a ward at the last moment ties the attacker to it', ev.some(x => x.k === 'parry') && e.th === 3 && e.st === 'stagger'); }
  { const w = yard(T), e = hitting(w, 'marksman', 'bolt', 8); e.yaw = Math.PI; w.players[0].yaw = 0; const h = e.hp, D = DIFF.adventurer.parry; let ev = []; for (let t = 0; t < 200; t++) { const s = w.shots.find(s => s.team === 'e'), near = s && Math.abs(s.z - w.players[0].z) < 3; step(w, [{ ...N, b: near || (w.players[0].block && t < 199 && !ev.some(x => x.k === 'parry')) ? B.BLOCK : 0 }]); ev.push(...w.ev); } ok('and a bolt goes back to who shot it', ev.some(x => x.k === 'parry') && e.hp < h); }
  { const w = yard({ party: [{ cls: 'rift' }] }), go = n => { const w = yard(), e = foe(w, 'rootbound', 2.2, 'idle'); e.th = n; e.thT = 400; const h = e.hp; run(w, 70, i => ({ ...N, b: i < 2 ? B.HEAVY : 0 })); return [h - e.hp, e.th]; }, a = go(0), b = go(4); ok('a heavy blow of a friend breaks the threads, and it hurts', b[0] > a[0] + 15 && b[1] === 0); }
  { const w = yard(T), e = foe(w, 'hound', 7); e.th = 3; e.thT = 100; th(w, 20); const s = snapshot(w), a = restore(s), b = restore(s); th(a, 200); th(b, 200); ok('the same twice over', snapshot(a) === snapshot(b)); }
}
done();
