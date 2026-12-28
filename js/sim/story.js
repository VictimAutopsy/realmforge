// The run: what waits on the road, what is asked of you, and what follows from it.
// The director only chooses between written pieces whose conditions are true, and only at safe moments. It never touches a fight in progress.
import { vote, count, hand, play, WAIT } from './vote.js';
import { RULES as R, CLASSES, FOES } from './data.js';
import { hyp, PLACES, FIRES, RIVER } from './geo.js';
import { rnd, emit, alive, stand, foeOk, makePlayer } from './sim.js';
import { makeFoe } from './ai.js'; import { flasksOf, learned, WORTH } from './kit.js';

/** the parts of the story that have a file of their own: { begin, nearest, used, decide, tick, goal } by w.mode. js/sim/fest.js puts itself here when it is loaded */
export const MODES = {};
const P = PLACES, at = (p, a, r) => [p.x + Math.sin(a) * r, p.z + Math.cos(a) * r];
export const CHEST = { x: 40.6, z: 68.4, yaw: -2.5 };
export function begin(w) {
  if (MODES[w.mode]) return MODES[w.mode].begin(w);
  w.run = { stage: 'road', facts: {}, chron: [], log: [], promises: {}, anchor: 'fire0', setbacks: 0, rested: 0, end: null, t: 0 };
  if (w.mode === 'yard') { w.run.stage = 'yard'; w.players.forEach((p, i) => { p.x = i * 1.5 - (w.players.length - 1) * .75; p.z = 36; }); return; }
  w.npcs.push({ id: 'marrow', kind: 'marrow', x: 2.4, z: 3.4, yaw: -2, name: 'Sister Marrow' });
  w.npcs.push({ id: 'ada', kind: 'ada', x: 2.6, z: 71.6, yaw: 2.6, name: 'Ada Wren' }, { id: 'ref1', kind: 'refugee', x: 3.4, z: 76, yaw: 2.9 }, { id: 'ref2', kind: 'refugee', x: 7.2, z: 71.4, yaw: -2.6 });
  w.npcs.push({ id: 'chest', kind: 'chest', ...CHEST });
  const g = [makeFoe(w, 'enforcer', -.8, 74.2, 'wagon', { st: 'stand', yaw: 1.2 }), makeFoe(w, 'marksman', -3.6, 75.6, 'wagon', { st: 'stand', yaw: 1.4 })];
  if (w.players.length > 1) g.push(makeFoe(w, 'enforcer', 1.8, 77.2, 'wagon', { st: 'stand', yaw: 2.4 }));
  w.encs.push({ id: 'wagon', place: 'wagon', st: 'talk', r: 0 });
  w.run.sergeant = g[0].id;
  direct(w, 'clearing'); direct(w, 'grove');
}
const facts = w => w.run.facts, tell = (w, s) => { w.run.chron.push({ t: w.tick, s }); emit(w, 'chronicle', { s }); };
const promise = (w, id, st) => { if (w.run.promises[id] !== st) w.run.promises[id] = st; };

/** how many more of a kind come for the people who came along */
const extra = (more, each = 0) => Math.floor(more * each + .5);
function enc(w, id, place, list, o = {}) {
  const p = P[place], more = w.players.length - 1; w.encs.push({ id, place, st: 'wait', r: o.r ?? p.r - 1, wave: o.wave || null });
  list.forEach(([k, a, r, each]) => { for (let i = 0; i < 1 + extra(more, each); i++) { const [x, z] = at(p, a + i * .5, r); makeFoe(w, k, x, z, id, { yaw: Math.atan2(p.x - x, p.z - 6 - z) }); } });
}
// what the director may choose from. when: may it happen at all; score: how well it fits now; go: make it so.
export const STORYLETS = [
  { id: 'circling', slot: 'clearing', when: () => true, score: () => 1, go: w => enc(w, 'clearing', 'clearing', [['hound', 0, 8, .5], ['hound', .9, 9], ['hound', -.9, 9, .7]]) },
  { id: 'split-pack', slot: 'clearing', when: () => true, score: () => 1, go: w => enc(w, 'clearing', 'clearing', [['hound', .5, 8, .5], ['hound', -.4, 9]], { wave: [['hound', 2.2, 10, .5], ['hound', -2.2, 10]] }) },
  { id: 'the-old-one', slot: 'clearing', when: w => w.diff !== 'story', score: () => .7, go: w => enc(w, 'clearing', 'clearing', [['rootbound', .1, 7, .5], ['hound', -1, 10, .7]]) },

  { id: 'grove-asleep', slot: 'grove', when: () => true, score: () => 1, go: w => enc(w, 'grove', 'grove', [['rootbound', .5, 5, .5], ['hound', 1.6, 7, .7]]) },
  { id: 'grove-two', slot: 'grove', when: w => w.diff !== 'story', score: () => .8, go: w => enc(w, 'grove', 'grove', [['rootbound', .4, 6, .5], ['rootbound', 2, 6]]) },

  { id: 'bridge-falls', slot: 'crossing', when: w => w.players.every(p => Math.abs(p.z - 89) > 7), score: w => facts(w).wagon === 'fought' ? 1.2 : .7, go: w => { w.mod.bridge = 'fallen'; facts(w).bridge = 'fallen'; emit(w, 'bridge', {}); tell(w, 'The old crossing gave way. The ford lies west, through the grove.'); } },
  { id: 'bridge-holds', slot: 'crossing', when: () => true, score: w => w.stress > .5 ? 1.6 : 1, go: w => { facts(w).bridge = 'whole'; } },

  { id: 'crown-hunters', slot: 'approach', when: w => facts(w).wagon === 'fought' && facts(w).patrol !== 'spared', score: () => 1.5, go: w => { enc(w, 'approach', 'approach', [['enforcer', .3, 6], ['marksman', -.4, 10, .5], ['enforcer', -.8, 7, .7]]); facts(w).hunted = true; } },
  { id: 'patrol-ahead', slot: 'approach', when: w => facts(w).wagon === 'aside', score: () => 1.4, go: w => { w.encs.push({ id: 'approach', place: 'approach', st: 'done', r: 0 }); w.npcs.push({ id: 'sold1', kind: 'soldier', x: -4, z: 113, yaw: 2.4, name: 'Crown soldier' }, { id: 'sold2', kind: 'soldier', x: -5.6, z: 111, yaw: 1.4 }); facts(w).cleared = true; } },
  { id: 'drawn-to-it', slot: 'approach', when: () => true, score: () => 1, go: w => enc(w, 'approach', 'approach', [['hound', .2, 8, .5], ['hound', 1, 8], ['rootbound', -.5, 7, .7]]) },
  { id: 'roots-awake', slot: 'approach', when: w => !facts(w).groveDone, score: () => .9, go: w => enc(w, 'approach', 'approach', [['rootbound', .5, 6, .5], ['rootbound', -.7, 8]]) },
  { id: 'quiet-road', slot: 'approach', when: w => w.stress > .62, score: () => 3, go: w => { enc(w, 'approach', 'approach', [['hound', .2, 8, .7]]); w.npcs.push({ id: 'herbs', kind: 'herbs', x: -5, z: 104.5, yaw: 0 }); } },
];
/** choose one, note why, and do it at once: there is no plan that can be half true */
export function direct(w, slot) {
  const can = STORYLETS.filter(s => s.slot === slot && s.when(w)).map(s => [s.score(w) * (.55 + rnd(w) * .9), s]).sort((a, b) => b[0] - a[0]);
  const pick = can[0][1]; w.run.log.push({ tick: w.tick, slot, picked: pick.id, over: can.slice(1).map(c => c[1].id), stress: +w.stress.toFixed(2) }); pick.go(w); return pick.id;
}

// ---- what can be used, and what using it does
const REST = 40, STILL = 120;
export function nearest(w, p) {
  if (MODES[w.mode]) return MODES[w.mode].nearest(w, p);
  let b = null, bd = 1e9; const see = (id, x, z, r, label, t, dead) => { const d = hyp(x - p.x, z - p.z); if (d < r && d < bd) { bd = d; b = { id, x, z, label, t: t || 1 }; } };
  for (const q of w.players) if (q !== p && q.st === 'down') see('up:' + q.id, q.x, q.z, 2, 'Help ' + q.name.split(' ')[0] + ' up', R.reviveT);
  if (b) return b; if (w.mode === 'yard') return null; const f = facts(w), calm = !fighting(w);
  for (const e of w.foes) if (e.kind === 'guardian' && e.open > 0 && e.phase === 3 && f.words) see('still:' + e.id, e.x, e.z, e.r + 2.1, 'Speak the keeper’s words', STILL);
  if (b) return b; if (!calm) return null;
  for (const k of FIRES) see(k.id, k.x, k.z, 2.6, 'Rest', REST);
  if (!f.wagon) { const s = w.foes.find(e => e.id === w.run.sergeant); if (s) see('sergeant', s.x, s.z, 2.6, 'Speak with the sergeant'); }
  if (f.saved) see('ada', npc(w, 'ada').x, npc(w, 'ada').z, 2.3, 'Speak with Ada'); see('marrow', 2.4, 3.4, 2.1, 'Speak with Sister Marrow');
  if (!f.tablet && enemyDone(w, 'grove')) see('tablet', 34.5, 66.8, 2.4, 'Read the stone', 50);
  const b2 = npc(w, 'chest'); if (b2 && enemyDone(w, 'grove')) see('chest', b2.x, b2.z, 2.2, 'Open the chest', 40);
  const h = npc(w, 'herbs'); if (h) see('herbs', h.x, h.z, 2, 'Gather herbs', 30);
  if (npc(w, 'sold1')) see('sold1', -4, 113, 2.2, 'Speak with the soldier');
  if (w.run.stage === 'fragment') see('fragment', P.arena.x, P.arena.z, 2.6, 'Take the fragment');
  return b;
}
export const npc = (w, id) => w.npcs.find(n => n.id === id);
export const fighting = w => w.encs.some(e => e.st === 'live');
const enemyDone = (w, id) => w.encs.find(e => e.id === id)?.st === 'done';

const TALK = {
  sergeant: w => ({ who: 'Crown sergeant', s: 'Relief grain is Crown stores. The wagon comes with us, and so do its people, until it is counted. Stand aside, traveller.', o: [
    ['Leave them be. All of them.', 'Fight the patrol'], ['Take my draughts instead. They are worth more than grain.', w.players[0].flasks > 1 ? 'Costs 2 draughts' : 'You have too few', w.players.reduce((n, p) => n + p.flasks, 0) >= 2], ['It is not my wagon.', 'Walk on']] }),
  fragment: w => { const f = facts(w); return { who: 'A piece of the Loom', s: 'It is warm, and lighter than it looks. Someone will have to decide what becomes of it.', o: [
    ['Carry it to the refuge, and keep it under guard.', 'Marrow shelters whoever comes for it'],
    ['Give it to the Crown.', f.wagon === 'fought' ? 'They would not take it from you' : 'The patrol is close', f.wagon !== 'fought'],
    ['Break it.', 'It will never be used again']] }; },
};
function say(w, who, s) { emit(w, 'say', { who, s }); }
export function used(w, p, id) {
  if (MODES[w.mode]) return MODES[w.mode].used(w, p, id);
  const f = facts(w);
  if (id.startsWith('up:')) { const q = w.players.find(o => 'up:' + o.id === id); if (q && q.st === 'down') { stand(w, q, R.reviveHp); p.stats.revive++; } return; }
  if (id.startsWith('still:')) { const e = w.foes.find(o => 'still:' + o.id === id); if (e) { e.st = 'yield'; e.t = 0; e.open = 0; emit(w, 'still', { id: e.id }); f.guardian = 'stilled'; bossEnd(w); } return; }
  if (id.startsWith('fire')) { w.run.anchor = id; w.run.rested++; for (const q of w.players) { q.hp = q.maxHp; q.flasks = Math.max(q.flasks, flasksOf(q)); q.wind = 1; q.stam = R.stamMax; q.cd = 0; if (!alive(q)) stand(w, q, 1); } w.stress *= .4; emit(w, 'rest', { id }); return; }
  if (id === 'sergeant' || id === 'fragment') { w.talk = { id, by: p.id, votes: {}, t: 0, ...TALK[id](w) }; emit(w, 'talk', {}); return; }
  if (id === 'chest') { w.npcs = w.npcs.filter(n => n.id !== 'chest'); f.chest = true; tell(w, 'Somebody hid a chest in the grove, and never came back for it.'); emit(w, 'gift', { from: 'chest', seed: w.seed }); return; }
  if (id === 'herbs') { w.npcs = w.npcs.filter(n => n.id !== 'herbs'); for (const q of w.players) q.flasks = Math.min(flasksOf(q) + 1, q.flasks + 1); emit(w, 'found', { s: 'Herbs. One more draught for everybody.' }); return; }
  if (id === 'tablet') { f.tablet = true; learn(w, 'the stone in the grove'); say(w, 'The stone', 'Keeper, the hands that made you are gone. Rest. The door is ours to hold.'); return; }
  if (id === 'ada') { learn(w, 'Ada Wren'); say(w, 'Ada Wren', w.run.stage === 'over' ? 'You came back.' : 'The thing at the ruin is a keeper. The records give the words that end its watch: say them when it kneels, near the end. It might listen.'); return; }
  if (id === 'marrow') { say(w, 'Sister Marrow', f.wagon ? 'I count everyone who comes in by that road.' : 'A wagon should have been here by noon. The north road, over the river. Nobody I send comes back quickly.'); return; }
  if (id === 'sold1') { say(w, 'Crown soldier', 'We cleared the road for you. The sergeant says that makes us even. I did not like taking that grain.'); }
}
function learn(w, from) { const f = facts(w); if (!f.words) { f.words = from; promise(w, 'words', 'developed'); tell(w, 'You learned the keeper’s words from ' + from + '.'); emit(w, 'found', { s: 'The keeper’s words. Speak them when it kneels, near the end.' }); } }

/** choices belong to the people playing; companions follow. More than one person: they vote, and a tie is played out (vote.js) */
const people = w => w.players.filter(q => !q.bot || q.bot.lead);
export function choose(w, p, n) {
  const T = w.talk; if (!T || !people(w).includes(p)) return; if (T.rps) return hand(T, p.id, n); if (!T.o[n - 1] || T.o[n - 1][2] === false) return; vote(T, p.id, n); poll(w);
}
function poll(w) { const T = w.talk, v = people(w); if (!Object.keys(T.votes).length || (v.some(q => !T.votes[q.id]) && T.t < WAIT)) return; const n = count(T); if (n) decide(w, T.id, n); else emit(w, 'tie', {}); }
function talking(w) { const T = w.talk; T.t++; if (!T.rps) return poll(w); const n = play(T, () => rnd(w), id => !people(w).some(q => q.id === id)); if (n) decide(w, T.id, n); }
function decide(w, id, n) {
  if (MODES[w.mode]) return MODES[w.mode].decide(w, id, n);
  const f = facts(w); w.talk = null; emit(w, 'chose', { id, n });
  const g = w.foes.filter(e => e.enc === 'wagon' && foeOk(e)), E = w.encs.find(e => e.id === 'wagon');
  if (id === 'sergeant') {
    promise(w, 'wagon', 'developed');
    if (n === 1) fight(w);
    else {
      if (n === 2) { let c = 2; for (const q of w.players) while (c > 0 && q.flasks > 0) { q.flasks--; c--; } f.wagon = 'paid'; f.saved = true; promise(w, 'wagon', 'resolved'); say(w, 'Crown sergeant', 'Fair. We saw no wagon.'); tell(w, 'You bought the wagon’s way with your own draughts.'); }
      else { f.wagon = 'aside'; promise(w, 'wagon', 'resolved'); say(w, 'Crown sergeant', 'Wise. We will have the road ahead clear for you.'); tell(w, 'You let the Crown take the wagon.'); w.npcs = w.npcs.filter(k => k.id === 'marrow'); }
      for (const e of g) { e.st = 'leave'; e.t = 0; } E.st = 'done'; crossing(w);
    }
  }
  if (id === 'fragment') { f.fragment = ['', 'kept', 'crown', 'broken'][n]; tell(w, ['', 'The fragment went to the refuge, under guard.', 'You gave the fragment to the Crown.', 'You broke the fragment. Something far off went quiet.'][n]); finish(w); }
}
function fight(w) { const f = facts(w); if (f.wagon) return; f.wagon = 'fought'; w.talk = null; const E = w.encs.find(e => e.id === 'wagon'); E.st = 'live'; for (const e of w.foes) if (e.enc === 'wagon' && e.st === 'stand') { e.st = 'move'; e.t = 0; e.cd = 50; } emit(w, 'fight', { enc: 'wagon' }); }
function crossing(w) { w.run.stage = 'cross'; direct(w, 'crossing'); }

/** who stands there when a fight begins */
const roll = (w, E) => w.foes.filter(e => e.enc === E.id).map(e => ({ id: e.id, kind: e.kind, x: e.hx, z: e.hz, yaw: e.yaw }));
/** once a tick: has something begun, ended, or gone wrong? */
export function tick(w) {
  if (MODES[w.mode]) { if (w.talk) talking(w); return MODES[w.mode].tick(w); }
  const r = w.run; r.t++;
  if (w.mode === 'yard') {
    if (w.players.every(p => p.st === 'down' && p.t > 90)) { for (const e of w.foes.filter(foeOk)) { const n = makeFoe(w, e.kind, e.hx, e.hz, e.enc); w.foes.pop(); Object.assign(e, n, { id: e.id, st: 'move', cd: 90 }); } w.zones = []; w.shots = []; }   // practice begins again as well
    for (const p of w.players) { if (p.st === 'down' && p.t > 90) stand(w, p, 1); p.flasks = flasksOf(p); if (w.tick % 30 === 0 && !w.foes.some(foeOk)) p.hp = p.maxHp; } return; }
  if (w.talk) talking(w);
  if (w.ev.some(e => e.k === 'provoke' && e.enc === 'wagon')) fight(w);
  const up = w.players.filter(alive);
  for (const E of w.encs) {
    if (E.st === 'wait') { const p = P[E.place]; if (up.some(q => hyp(q.x - p.x, q.z - p.z) < E.r)) { E.st = 'live'; if (!E.roll) { E.roll = roll(w, E); E.wave0 = E.wave; } for (const e of w.foes) if (e.enc === E.id && e.st === 'idle') { e.st = 'move'; e.t = 0; e.cd = 25 + Math.floor(rnd(w) * 70); } emit(w, 'fight', { enc: E.id }); } }
    else if (E.st === 'live') {
      const left = w.foes.filter(e => e.enc === E.id && foeOk(e));
      if (E.wave && left.length <= 1) { const p = P[E.place]; const v = E.wave; E.wave = null; v.forEach(([k, a, rr, each]) => { for (let i = 0; i < 1 + extra(w.players.length - 1, each); i++) { const [x, z] = at(p, a + i * .4, rr); const e = makeFoe(w, k, x, z, E.id); e.st = 'move'; e.cd = 90; } }); emit(w, 'howl', {}); }
      else if (!left.length) { E.st = 'done'; emit(w, 'clear', { enc: E.id }); award(w, E); after(w, E); }
      else if (!up.some(q => left.some(e => hyp(e.x - q.x, e.z - q.z) < 34)) && up.length) { E.st = 'wait'; for (const e of left) { e.st = 'idle'; e.x = e.hx; e.z = e.hz; e.hp = Math.max(e.hp, e.maxHp * .6); } emit(w, 'lost', {}); }
    }
  }
  if (r.stage === 'cross' && up.some(q => q.z > RIVER.z1 - 1)) { r.stage = 'ruin'; if (!facts(w).groveDone) direct(w, 'approach'); else direct(w, 'approach'); }
  if (r.stage === 'ruin' && up.some(q => q.z > 125) && !w.encs.some(e => e.id === 'arena')) { w.encs.push({ id: 'arena', place: 'arena', st: 'wait', r: 14.5 }); const g = makeFoe(w, 'guardian', 0, 163, 'arena'); r.boss = g.id; promise(w, 'words', facts(w).words ? 'developed' : 'planted'); }
  // everybody down: the story goes on, a little worse
  if (!up.length && w.players.every(p => p.t > 130) && !(w.players.length === 1 && w.players[0].wind > 0)) setback(w);
}
/** a fight is won: everybody learns from it, more from what they did well. Whatever was done in a fight that was lost counts for nothing (`setback`) */
function award(w, E) { if (E.paid) return; E.paid = true; const got = {}; for (const p of w.players) { got[p.id] = learned(E.worth || 0, p.well); p.well = 0; } emit(w, 'learn', { enc: E.id, seed: w.seed, got }); }
function after(w, E) {
  const f = facts(w);
  if (E.id === 'wagon') { f.saved = true; f.patrol = w.foes.some(e => e.enc === 'wagon' && e.st === 'yield') ? 'spared' : 'killed'; promise(w, 'wagon', 'resolved'); tell(w, f.patrol === 'spared' ? 'You drove the patrol off the wagon, and let the last of them live.' : 'You killed the patrol that stopped the wagon.'); for (const e of w.foes) if (e.st === 'yield' && e.enc === 'wagon') { e.st = 'leave'; e.t = 0; } crossing(w); }
  if (E.id === 'grove') { f.groveDone = true; tell(w, npc(w, 'chest') ? 'The grove is quiet again. There is a chest among the stones.' : 'The grove is quiet again.'); }
  if (E.id === 'arena' && !f.guardian) { f.guardian = 'broken'; bossEnd(w); }
}
function bossEnd(w) { const f = facts(w), E = w.encs.find(e => e.id === 'arena'); E.st = 'done'; E.worth = Math.max(E.worth || 0, WORTH.guardian); award(w, E); emit(w, 'gift', { from: 'guardian', seed: w.seed }); w.zones = []; w.run.stage = 'fragment'; promise(w, 'words', f.guardian === 'stilled' ? 'resolved' : 'open'); tell(w, f.guardian === 'stilled' ? 'You spoke the words, and the First Guardian laid down its watch.' : 'You broke the First Guardian.'); emit(w, 'bossend', { how: f.guardian }); }
function setback(w) {
  const f = facts(w), r = w.run; r.setbacks++; for (const p of w.players) p.well = 0; let s = 'You were carried back to ' + FIRES.find(k => k.id === r.anchor).name + '.';
  for (const E of w.encs) if (E.st === 'live' || E.roll && E.st === 'wait') {
    if (E.id === 'wagon') { E.st = 'done'; f.wagon = 'lost'; w.foes = w.foes.filter(e => e.enc !== 'wagon'); w.npcs = w.npcs.filter(k => k.id === 'marrow'); promise(w, 'wagon', 'resolved'); s = 'The patrol took the wagon and left you in the road.'; crossing(w); }
    else {   // the whole fight begins again: those who had fallen are back, with all their health, and whoever came later has not come yet
      E.st = 'wait'; E.worth = 0; E.wave = E.wave0 ?? E.wave; const all = E.roll || roll(w, E); w.foes = w.foes.filter(e => e.enc !== E.id);
      for (const o of all) makeFoe(w, o.kind, o.x, o.z, E.id, { yaw: o.yaw }).id = o.id;   // the same numbers, so that nothing has to be built anew to show them
    }
  }
  w.zones = []; w.shots = []; w.stress = .3; const k = FIRES.find(o => o.id === r.anchor);
  w.players.forEach((p, i) => { p.x = k.x + Math.sin(i * 1.4 + 2.6) * 2; p.z = k.z + Math.cos(i * 1.4 + 2.6) * 2; p.yaw = 0; p.wind = 1; p.flasks = Math.max(p.flasks, 2); p.hp = p.maxHp; stand(w, p, 1); });
  tell(w, s); emit(w, 'setback', { s });
}
function finish(w) {
  const f = facts(w), out = [];
  out.push({ fought: f.patrol === 'spared' ? 'The people of the wagon reached the refuge. The soldier you spared told the truth about the grain.' : 'The people of the wagon reached the refuge. The Crown has your description.', paid: 'The people of the wagon reached the refuge, and ate their own grain.', aside: 'Marrow kept a table laid for the wagon until the food went cold.', lost: 'Nobody at the refuge blamed you for the wagon. Nobody spoke of it either.' }[f.wagon]);
  out.push(f.guardian === 'stilled' ? 'The Guardian stands at the ruin with its lamp out. Birds use it.' : 'The ruin has no keeper now. Others have already been seen there.');
  out.push({ kept: 'The fragment lies under the refuge floor. Three people know.', crown: 'The fragment went south under seal. The bells rang, and nobody was told why.', broken: 'Where the fragment broke, nothing casts a shadow at noon.' }[f.fragment]);
  if (f.bridge === 'fallen') out.push('The crossing is still down. People have worn a new road through the grove.');
  w.run.end = out; w.run.stage = 'over'; emit(w, 'end', { out });
}
/** where the road leads next: for the marker on screen, and for whoever plays by themself */
export function goal(w) {
  if (MODES[w.mode]) return MODES[w.mode].goal(w);
  const r = w.run, f = facts(w), still = !!f.words; if (r.stage === 'yard') return { s: 'Practice', still };
  if (w.talk) return { x: w.players[0].x, z: w.players[0].z, s: 'Decide', still };
  if (r.stage === 'road') return { x: -.8, z: 74.2, near: 1.8, use: true, s: 'Find the wagon on the north road', still };
  if (r.stage === 'cross') return f.saved && !f.words && f.askAda !== false && !fighting(w) && npc(w, 'ada') ? { x: npc(w, 'ada').x, z: npc(w, 'ada').z, near: 1.7, use: true, s: 'Ada has something to say', still } : w.mod.bridge === 'whole' ? { x: 0, z: 97, s: 'Cross the river', still } : { x: 42, z: 98, s: 'The bridge is down. Find the ford to the west', still };
  if (r.stage === 'ruin') return r.anchor !== 'fire2' && w.players.some(p => p.z > 118) && !fighting(w) ? { x: 3.2, z: 130, near: 1.9, use: true, s: 'Rest at the ruin door', still } : { x: 0, z: 150, s: w.encs.some(e => e.id === 'arena' && e.st === 'live') ? 'Bring down the First Guardian' : 'Enter the ruin', still };
  if (r.stage === 'fragment') return { x: 0, z: 157, near: 1.8, use: true, s: 'Something is left where it stood', still };
  return { x: 0, z: 0, s: 'It is done', still };
}
export function yardSpawn(w, kind) { const a = rnd(w) * 1 - .5; const e = makeFoe(w, kind, Math.sin(a) * 8, 45 + Math.cos(a) * 8, 'yard'); e.st = 'move'; emit(w, 'howl', {}); return e; }
