// The Weaver: the gamemaster. It decides which chapters come, in what order, which scenes they are made of and who stands in them, from what was done before.
// Three minds: the Author (the whole story), the Director (the last few minutes) and the Architect (the land and the powers in it).
// What it thinks with stands in mind.js: it learns what the party values, knows what every scene does, and plays the real rules on in its head before it decides.
// It only ever chooses between written scenes that fit. The same seed and the same answers give the same story: no clock, no Math.random, no pictures.
import { PEOPLE, HEROES, PIECES, TRUTHS, PROMISES, SIDES, LANDS, lives, has, bond, cap } from './cast.js';
import { SCENES, LEADS, MOVES } from './book.js'; import { epilogue } from './end.js';
import { fresh, features, guess, learn, worth, dream, opinion, question } from './mind.js'; import { tell } from './echo.js'; import { chat } from './chat.js'; import { named, spot } from './known.js'; import { lead, ask, hint, after, placed } from './pages.js'; import { before, changes } from './change.js'; import { sofar, stand, crossroads } from './sofar.js';

export const TALE = 1;   // raise it when old saves would no longer be right
export const BY = Object.fromEntries(SCENES.map(s => [s.id, s]));
export const REGIONS = ['peak', 'tide', 'ash'], EARNED = ['column', 'ashroad', 'door', 'pursuit'], FIRST = ['road', 'forest', 'city'];
const list = x => x === undefined || x === null ? [] : Array.isArray(x) ? x : [x], val = (x, t, c) => typeof x === 'function' ? x(t, c) : x, cut = (x, a, b) => Math.max(a, Math.min(b, x));

export function rnd(t) { t.r = (t.r + 0x6D2B79F5) | 0; let x = Math.imul(t.r ^ t.r >>> 15, 1 | t.r); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; }
const note = (t, by, s) => { if (!t.dream) t.log.push({ n: t.n, by, s }); };

export function begin(seed, hero) {
  const t = { v: TALE, seed, r: seed | 0, hero, n: 0, piece: '', q: [], done: [], seen: {}, f: {}, tr: {}, b: {}, p: {}, path: {}, met: {}, w: 0, fr: {}, pl: {}, know: {}, led: {}, sup: { crown: 3, accord: 1, remnant: 2, circle: 2, fleet: 2 }, moved: {}, last: {}, mind: fresh(), reg: [], earned: [], heat: .2, flat: 0, inter: 0, was: '', stay: 0, force: [], news: [], left: [], log: [], jr: [], said: '', now: null, end: null, picks: [] };
  enter(t, 'festival'); go(t); return meet(t);
}
/** the same campaign again up to a point: that is how one step back works, and how a save is checked */
export function replay(seed, hero, picks) { const t = begin(seed, hero); for (const i of picks) choose(t, i); return t; }

// ---- what a deed does. Everything a scene can change goes through here
export function apply(t, e, c = {}, from = '') {
  e = val(e, t, c); if (!e) return; const add = (o, m, lo = -9, hi = 9) => { m = val(m, t, c); for (const k in m) o[k] = cut((o[k] || 0) + m[k], lo, hi); };
  if (e.f) Object.assign(t.f, val(e.f, t, c));
  if (e.tr) add(t.tr, e.tr, -5, 5); if (e.b) add(t.b, e.b, -5, 9); if (e.path) add(t.path, e.path, -5, 9); if (e.sup) add(t.sup, e.sup, 0, 5);
  if (e.w) t.w = cut(t.w + val(e.w, t, c), 0, 10);
  if (e.fr) Object.assign(t.fr, val(e.fr, t, c));
  if (e.pl) { const m = val(e.pl, t, c); for (const k in m) t.pl[k] = { ...t.pl[k], ...m[k] }; }
  if (e.p) { const m = val(e.p, t, c); for (const k in m) if (m[k] === 'back') t.p[k] = 'home'; else if (t.p[k] !== 'dead') { t.p[k] = m[k]; if (m[k] === 'dead') { const h = PEOPLE[k].heir; if (h && lives(t, h)) note(t, 'Architect', `${PEOPLE[k].n} is dead. ${PEOPLE[h].n} takes over, with other ideas.`); } } }
  for (const k of list(val(e.tell, t, c))) if (!t.know[k]) { t.know[k] = from || t.piece; note(t, 'Author', `A truth is out: ${TRUTHS[k].n}.`); }
  for (const k of list(val(e.plant, t, c))) if (!t.led[k]) t.led[k] = 'planted'; else if (t.led[k] === 'planted') t.led[k] = 'developed';
  for (const k of list(val(e.pay, t, c))) t.led[k] = 'resolved';
  if (e.j) t.jr.push({ n: t.n, piece: t.piece, s: val(e.j, t, c) });
  if (e.next) t.force.push(...list(val(e.next, t, c)));
  if (e.riv) { const m = val(e.riv, t, c); t.riv = { ...t.riv, ...m }; }
  if (e.end) t.end = val(e.end, t, c);
}

// ---- the Author
/** the people who can play a part, the one you have most to do with first */
function castOf(t, s) {
  const c = {}, used = new Set([t.hero]);
  for (const k in s.cast || {}) { const l = s.cast[k](t).filter(id => lives(t, id) && !used.has(id)); if (!l.length) return null; const best = l.map(id => [bond(t, id) * (HEROES.includes(id) ? .3 : 1) - (HEROES.includes(id) ? (t.met[id] || 0) * .45 : 0) - (t.lastCast === id ? 1.5 : 0) + rnd(t), id]).sort((a, b) => b[0] - a[0])[0][1]; used.add(best); c[k] = best; }
  return c;
}
const full = c => Object.fromEntries(Object.entries(c || {}).map(([k, id]) => [k, { id, ...PEOPLE[id] }]));
const fits = (t, s) => !t.seen[s.id] && (!s.when || s.when(t)) && list(s.who).every(id => lives(t, id));
/** no two gamemasters are alike: in every campaign it is fond of other scenes */
function taste(t, id) { let h = t.seed | 0; for (let i = 0; i < id.length; i++) h = Math.imul(h ^ id.charCodeAt(i), 0x01000193) ^ h >>> 13; return ((h ^ h >>> 15) >>> 0) / 4294967296 * 1.6; }
/** what fits is weighed by what it would mean to these people. Where it is worth the trouble, the best few are played on in the head first */
function pick(t, l, by = 'Author', far = 0) {
  const can = l.filter(s => fits(t, s)).map(s => ({ s, c: castOf(t, s) })).filter(x => x.c); if (!can.length) return null;
  for (const x of can) { const w = worth(t, x.s, full(x.c), Object.values(x.c)); x.why = w.why; x.v = val(x.s.score ?? 1, t, x.c) * (.8 + .4 * rnd(t)) + w.v + shadow(t, x.s) + taste(t, x.s.id); } can.sort((a, b) => b.v - a.v);
  let saw = ''; if (far && !t.dream && can.length > 1) { const top = can.slice(0, 3); for (const x of top) { x.d = 0; for (let k = 1; k <= 2; k++) x.d += dream(t, RULES, d => show(d, x.s, x.c), far, k) / 2; x.v += x.d; } top.sort((a, b) => b.v - a.v); if (top[0] !== can[0]) saw = ` It looked weaker at first than “${can[0].s.n}”, but it leads to more.`; can.splice(0, top.length, ...top); }
  const b = can[0], why = [b.s.why && val(b.s.why, t, full(b.c)), b.why].filter(Boolean).join(', and '); if (can.length > 1 || why) note(t, by, `“${b.s.n}”${why ? ', because ' + why : ''}.${can.length > 1 ? ` It could also have been ${can.slice(1, 4).map(x => '“' + x.s.n + '”').join(', ')}.` : ''}${saw}`);
  return b;
}
const dup = (x, n = 3) => Array.isArray(x) ? x.map(y => dup(y, n - 1)) : x && typeof x === 'object' && n ? Object.fromEntries(Object.entries(x).map(([k, y]) => [k, y && typeof y === 'object' ? dup(y, n - 1) : y])) : x;
/** the real rules, for playing on in the head: a copy of the world with other dice, so that it sees what may come and not what will */
const RULES = {
  copy: (t, k) => { const d = { ...t }; for (const q in d) d[q] = dup(d[q]); d.log = []; d.jr = []; d.picks = []; d.news = [...t.news]; d.now = t.now; d.dream = true; d.r = Math.imul(t.r ^ 0x9E3779B9, k * 2 + 1) | 0; return d; }, dice: rnd, choose: (d, i) => choose(d, i),
  options: d => { const v = view(d); return { i: v.o.map(o => o.i), x: asks(d, v), who: d.now.c ? [...list(BY[d.now.id].who), ...Object.values(d.now.c)] : [] }; },
};
/** what choosing a road says about somebody */
const ROAD = { road: { tr: { marrow: 1 } }, forest: { tr: { circle: 2 } }, city: { tell: 1, tr: { crown: 1 } }, peak: { tell: 1, tr: { remnant: 1 } }, tide: { tr: { fleet: 2 } }, ash: { tr: { accord: 1 }, path: { seren: -1 } }, column: { tr: { crown: 2 } }, ashroad: { tr: { accord: 2 } }, door: { tr: { remnant: 2 } }, pursuit: { try: 1, b: { thief: 1 } } };
/** what stands to choose on this page, as the mind reads it. Whether somebody manages a task says nothing about what they value */
function asks(t, v) {
  const N = t.now; if (N.k === 'try' || v.o.length < 2) return v.o.map(() => null); if (N.k === 'hub') return v.o.map(o => features(t, N.o[o.i] ? ROAD[N.o[o.i].p] : { w: 1 }, {}));
  if (N.k === 'where') return v.o.map(o => { const s = BY[N.o[o.i]], X = list(val(s.o, t, {})).map(q => features(t, q, full(castOf({ ...t }, s) || {}))); return X[0].map((_, k) => X.reduce((n, x) => n + x[k], 0) / X.length); });
  const o = optsOf(t), c = full(N.c); return v.o.map(q => features(t, o[q.i], c));
}
/** whoever may go too far later has to be met before: until then their scenes come first */
const GREAT = ['maerwyn', 'seren', 'caelan', 'ilyth', 'nemea'];
const shadow = (t, s) => t.done.length > 2 ? list(s.who).filter(id => GREAT.includes(id) && (t.met[id] || 0) < 3).reduce((n, id) => n + .3 + .15 * Math.max(0, t.path[id] || 0), 0) : 0;
function show(t, s, c = castOf(t, s) || {}, k = 'scene', where = '') {
  t.n++; t.seen[s.id] = t.n; const C = full(c); for (const id of [...list(s.who), ...Object.values(c)]) t.met[id] = (t.met[id] || 0) + 1, t.last[id] = t.n; const who = Object.values(c)[0]; if (who) t.lastCast = who;
  const said = t.dream ? '' : chat(s.id, id => has(t, id)); t.now = { k, id: s.id, c, text: val(s.text, t, C) + (said && '\n' + said), piece: t.piece, first: t.fresh }; if (!t.dream) { t.now.lead = lead(t, s, C, where, t.was); if (t.fresh) t.now.far = sofar(t); } t.fresh = false;
  const h = s.heat ?? .3; t.heat = cut(t.heat * .72 + h * .5, 0, 1); t.flat = h < .35 ? t.flat + 1 : 0; t.was = s.slot; apply(t, s.fx, C, s.id); return true;
}
/** the people one travels with have a story of their own, and nobody's is forgotten: the next part always goes to whoever has had the least so far */
function heart(t, where) {
  const l = SCENES.filter(s => s.arc && (!s.where || s.where === where) && fits(t, s)), n = k => SCENES.filter(s => s.arc === k && t.seen[s.id]).length; if (!l.length) return false; const last = k => Math.max(0, ...SCENES.filter(s => s.arc === k).map(s => t.seen[s.id] || 0));
  const s = l.map(s => [n(s.arc) + (t.n - last(s.arc) < 5 ? 1 : 0) + rnd(t) * .5 - bond(t, s.arc) * .02, s]).sort((a, b) => a[0] - b[0])[0][1]; note(t, 'Author', `It’s ${PEOPLE[s.arc].s}’s turn: “${s.n}”.`); show(t, s, undefined, 'scene', where); t.now.spot = where; return true;
}
/** whoever is going too far is seen doing it, while somebody can still say something */
function sign(t) {
  const l = SCENES.filter(s => s.slot === 'sign' && fits(t, s) && (t.path[s.who] || 0) >= 2 && !(s.who === 'caelan' && t.f.caelan === 'irons')).sort((a, b) => t.path[b.who] - t.path[a.who]);
  if (l.length) { t.force.push(l[0].id); note(t, 'Author', `${PEOPLE[l[0].who].s} is going too far. They ought to see it while there is still time.`); }
}
/** nobody goes into the last act without having been put to the test */
const tests = t => { for (const h of HEROES) if (!t.f['of' + h]) t.force.push((h === t.hero ? 'own.' : 'heart.') + h + '3'); };
const chapter = piece => piece === 'act1' ? FIRST : [piece];
function enter(t, id) { const p = PIECES[id]; t.piece = id; t.q = []; for (const st of p.steps) for (let i = 0; i < (st === 'open' ? p.opens : 1); i++) { t.q.push(st); if (st === 'open' && p.meal && !i) t.q.push('meal'); } t.fresh = true; t.inter = 0; t.heat *= .6; t.left = SCENES.filter(s => s.at === id && s.slot === 'open').map(s => s.id); note(t, 'Author', `The next chapter is “${p.n}”.`); if (REGIONS.includes(id)) t.pl[id] = { ...t.pl[id], st: state(t) }; }
/** how a region is found: the first as it should be, the second pressed, the third gone wrong. Waiting makes it later */
const state = t => ['calm', 'pressed', 'wrong'][Math.min(2, t.reg.length + (t.waited ? 1 : 0))];

function endPiece(t) {
  const id = t.piece; t.done.push(id); if (REGIONS.includes(id)) t.reg.push(id); if (EARNED.includes(id)) t.earned.push(id); t.waited = false; t.stay = 0; if (id === 'loom') { t.end.lines = epilogue(t); t.now = null; return true; }
  t.piece = 'between'; world(t); const act1 = FIRST.every(p => t.done.includes(p));
  for (const k in TRUTHS) if (!t.know[k] && chapter(TRUTHS[k].by).every(p => t.done.includes(p)) && !t.force.includes(TRUTHS[k].late)) { t.force.push(TRUTHS[k].late); note(t, 'Author', `Nobody has told them yet: ${TRUTHS[k].n}. The second source comes now.`); }
  if (id === 'festival') { onward(t, t.f.way); return false; }
  if (!act1) { t.q = ['visit', 'hub']; return false; }
  if (!t.done.includes('calls')) { onward(t, 'calls'); return false; }
  if (t.reg.length + t.earned.length > 1 && !['bargain', 'cost', 'siege', 'hollow'].includes(id)) sign(t); if (id === 'bargain') tests(t);
  if (t.reg.length + t.earned.length < 4) { t.q = ['visit', 'visit', 'hub']; return false; }
  const then = { bargain: 'cost', cost: 'siege', siege: 'hollow', hollow: 'loom' }[id] || 'bargain';
  if (then === 'bargain') for (const r of REGIONS) if (!t.reg.includes(r)) { t.pl[r] = { ...t.pl[r], st: 'lost' }; t.force.push('lost.' + r); note(t, 'Architect', `${cap(LANDS[r])} falls: nobody came.`); }
  if (then === 'siege') t.foe = foe(t); onward(t, then); if (then === 'bargain' || then === 'siege') t.q.unshift('visit'); return false;
}
const onward = (t, id) => { t.q = ['to:' + id]; };
/** who has gone too far. It follows from deeds, and only from people one has met often enough to have seen it coming */
function foe(t) {
  const why = id => (t.path[id] || 0) * (id === 'ilyth' ? .4 : id === 'nemea' ? .45 : .5) + Math.min(8, t.met[id] || 0) * .2 + Math.abs(bond(t, id)) * .3 + taste(t, 'foe.' + id) * 1.4;   // of those who have gone far enough, the one who means most to these people
  const l = GREAT.filter(id => lives(t, id) && (t.met[id] || 0) >= 3).map(id => [t.path[id] || 0, id]).sort((a, b) => (b[0] >= 3) - (a[0] >= 3) || why(b[1]) - why(a[1])), top = l[0];
  const id = top && top[0] >= 3 ? top[1] : t.w >= 6 ? 'old' : 'regent'; note(t, 'Author', id === 'old' || id === 'regent' ? `Nobody has gone too far. What was left behind decides: ${id === 'old' ? 'an old defence wakes in the forced ruins' : 'a warlord moves into the gap'}.` : `${PEOPLE[id].n} has gone too far, and of those who might have, it is the one who means most to them. The others: ${l.slice(1).map(([v, i]) => PEOPLE[i].s + ' ' + v).join(', ')}.`); return id;
}
/** a chapter that has to be earned is played on in the head before it is offered: what would come of it, with these people? */
function think(t, p) { if (t.dream) return 0; let n = 0; for (let k = 1; k <= 2; k++) n += dream(t, RULES, d => { enter(d, p); go(d); }, 14, k) / 2; note(t, 'Author', `In its head it plays on “${PIECES[p].n}”: ${n > 1.5 ? 'a good deal would come of it' : n > 1 ? 'something would come of it' : 'not much would come of it'}.`); return n; }
/** where the story can go from here. Each is offered by somebody, for a reason */
export function leads(t) {
  if (FIRST.some(p => !t.done.includes(p))) return FIRST.filter(p => !t.done.includes(p));
  const n = t.reg.length + t.earned.length, R = REGIONS.filter(r => !t.reg.includes(r)), E = t.earned.length < 2 ? EARNED.filter(e => !t.earned.includes(e) && LEADS[e].when(t)) : [];
  if (!n) return R; if (n === 3 && t.reg.length < 2) return R; if (n === 3 && !t.earned.length || !R.length) return E.sort((a, b) => LEADS[b].score(t) - LEADS[a].score(t)).slice(0, 2); if (t.earned.length === 2 && t.reg.length < 2) return R;
  const like = Object.fromEntries(E.map(e => [e, LEADS[e].score(t) + think(t, e)])); return [...E.sort((a, b) => like[b] - like[a]).slice(0, R.length > 1 ? 1 : 2), ...R].slice(0, 3);
}
function hub(t) {
  const L = leads(t), news = t.news.splice(0).slice(-2), txt = [], old = t.done.length > 1 ? tell(t, rnd(t)) : ''; if (old) { news.push(old); note(t, 'Author', 'It remembers something small that they did.'); } t.n++; if (news.length) txt.push((t.dream ? '' : '' + (t.stay ? 'There’s been some more news in the meantime, from people coming past the gate.' : 'There’s been some news while you were away, from people coming past the gate.') + '\n') + news.join('\n')); const o = L.map(p => { const l = LEADS[p], k = val(l.text, t); if (!(t.heard ||= []).includes(k)) { t.heard.push(k); txt.push(k); } return { p, s: val(l.s, t), h: val(l.h, t) }; });
  if (!txt.length) txt.push(['It’s been quiet since yesterday. Marrow’s got you all peeling something. Nobody’s said anything about going, and everyone’s boots are standing by the door.', 'Another quiet morning. There’s porridge. The map’s lying on the table with a jar on every corner, and you all keep walking past it.'][t.n % 2]);
  t.now = { k: 'hub', text: txt.join('\n'), o, stay: t.stay < 2, piece: 'between' }; Object.assign(t.now, crossroads(t)); t.idle = false; note(t, 'Author', `On offer: ${L.map(p => PIECES[p].n).join(', ')}.`); t.heat *= .5; return true;
}

// ---- the Director: it looks at the last few minutes, and never at how well they fight
// who and what one meets on the road is met on the road: on the way to a place, or on the way home from it, and never in the middle of being there
const PLACES = ['forest', 'city', 'peak', 'tide', 'ash'];
function direct(t) {
  const p = PIECES[t.piece]; if (!p || t.inter >= p.inter || !t.q.length || t.fresh || ['calm', 'trouble', 'visit'].includes(t.was) || !(PLACES.includes(t.piece) ? t.q[0] === 'arrive' || t.q[0] === 'home' && t.was === 'after' : t.q[0] === 'open' || t.piece === 'road' && t.q[0] === 'home')) return false;
  const pool = k => SCENES.filter(s => s.slot === k); let b = null, k;
  if (t.heat > .4) { k = 'calm'; if (rnd(t) < .75) b = pick(t, pool(k), 'Director', 5); if (b) note(t, 'Director', 'The last hour was hard. Now it is quiet.'); }
  else if (!EARNED.includes(t.piece) && rnd(t) < .5) { k = 'visit'; b = pick(t, pool(k).filter(s => placed(s) === 'road'), 'Director', 7); }
  if (!b && t.heat <= .4 && t.flat >= 2) { k = 'trouble'; b = pick(t, pool(k), 'Director', 5); if (b) note(t, 'Director', 'It has been calm for a long time. Something happens.'); }
  if (!b) { if (t.lastNo !== t.n) { t.lastNo = t.n; note(t, 'Director', 'Nothing. An empty road is a card like any other.'); } return false; }
  t.inter++; if (t.q[0] === 'home') t.homing = true; return show(t, b.s, b.c);
}

// ---- the Architect: the powers take a step, whether anybody looks or not
function world(t, n = 2) {
  if (t.done.length < 1) return; const used = new Set();
  for (let i = 0; i < n; i++) { const can = MOVES.filter(m => !t.moved[m.id] && !used.has(m.by) && m.when(t)).map(m => [val(m.score ?? 1, t) * (.75 + .5 * rnd(t)), m]).sort((a, b) => b[0] - a[0]); if (!can.length) return; const m = can[0][1]; used.add(m.by); t.moved[m.id] = t.n; apply(t, m, {}, 'news'); t.news.push(val(m.s, t)); note(t, 'Architect', `${cap(SIDES[m.by] || m.by)}: ${m.n}.`); }
}

// ---- how it goes on
function go(t) {
  for (let i = 0; i < 80; i++) {
    if (t.force.length) { const s = BY[t.force.shift()]; if (!t.seen[s.id]) { const c = castOf(t, s); if (c) return show(t, s, c); } continue; }
    if (t.piece !== 'between' && direct(t)) return true;
    const st = t.q.shift(); if (st === 'visit') { if (rnd(t) < .6) { const b = pick(t, SCENES.filter(s => s.slot === 'visit' && placed(s) !== 'road'), 'Director', 7); if (b) return show(t, b.s, b.c); } continue; } if (!st) { if (endPiece(t)) return true; continue; }
    if (st.startsWith('to:')) { enter(t, st.slice(3)); continue; } if (st === 'hub') return hub(t);
    if (st === 'open') { if (places(t)) return true; continue; }
    if (st === 'walk' || st === 'home') { if (heart(t, st)) return true; continue; }
    const b = pick(t, SCENES.filter(s => (s.at === t.piece || s.at === '*') && s.slot === st)); if (b) return show(t, b.s, b.c);
  }
  throw Error('the story has come to a halt in ' + t.piece);
}
/** the places of a chapter that can be reached now. What is not reached before time runs out happens without you */
function places(t) {
  const P = PIECES[t.piece], l = t.left.map(id => BY[id]).filter(s => fits(t, s)); if (!l.length) return false; const first = l.length && !t.left.some(id => t.seen[id]) && !SCENES.some(s => s.at === t.piece && s.slot === 'open' && t.seen[s.id]);
  t.now = { k: 'where', text: first ? val(P.ask, t) : '', o: l.map(s => s.id), piece: t.piece, first: false, ...stand(t, first, t.q.filter(x => x === 'open').length + 1, l.length) }; return true;
}
function missed(t) { if (t.q.includes('open') || !PIECES[t.piece]?.opens) return; const l = t.left.map(id => BY[id]).filter(s => fits(t, s)); t.left = []; if (!l.length) return; const said = l.map(s => { const m = val(s.miss, t); if (m) apply(t, m, {}, s.id); return m?.then; }).filter(Boolean); t.said = [t.said, val(PIECES[t.piece].late, t), ...said].filter(Boolean).join('\n'); note(t, 'Architect', `You didn’t get to: ${l.map(s => '“' + s.n + '”').join(', ')}. It happened without you.`); }

const optsOf = t => { const s = BY[t.now.id]; return list(val(s.o, t, full(t.now.c))); };
/** what is on the page now: the words, and what can be done */
export function view(t) {
  const N = t.now, P = PIECES[t.piece]; if (!N) return { end: t.end, said: t.said, piece: 'The end', o: [] };
  const head = { piece: P ? P.n : 'Between', act: P?.act ?? (t.done.includes('calls') ? 2 : t.done.length ? 1 : 0), land: P && t.piece !== 'siege' ? LANDS[t.piece === 'cost' && t.f.thin || P.land] || LANDS[P.land] : 'The refuge', q: N.first ? P?.q : '', said: t.said, text: N.text, lead: N.lead || '', ask: N.ask || '', n: BY[N.id]?.n || '', spot: spot(t, BY[N.id]), who: N.who || [] };
  if (N.k === 'hub') return { ...head, n: 'Where to?', o: [...N.o.map((l, i) => ({ i, s: l.s, h: l.h })), ...(N.stay ? [{ i: N.o.length, s: 'Stay here, and see who turns up', h: 'The world won’t wait' }] : [])] };
  if (N.k === 'where') return { ...head, n: '', o: N.o.map((id, i) => ({ i, s: val(BY[id].go, t), h: val(BY[id].gh, t) || '' })) };
  const S = BY[N.id], book = N.lead !== undefined, o = optsOf(t); if (N.k === 'try') { const q = o[N.oi]; return { ...head, did: val(q.s, t, full(N.c)), lead: '', text: val(q.lead, t, full(N.c)) || '', task: val(q.try, t, full(N.c)), o: [{ i: 0, s: 'You manage it' }, { i: 1, s: 'You fail at it' }] }; }
  const l = o.map((q, i) => ({ q, i })).filter(({ q }) => !q.if || q.if(t)).map(({ q, i }) => ({ i, s: val(q.s, t, full(N.c)), h: book && hint(S, i) || val(q.h, t, full(N.c)) || '', game: !!q.try })); return { ...head, ask: book ? ask(t, S, full(N.c)) : '', o: l.length ? l : [{ i: -1, s: 'Go on' }] };
}
export function choose(t, i) { pickOne(t, i); return t.dream ? t : meet(t); }
/** who and what is named on the page now, and what of it for the first time */
function meet(t) { const N = t.now; if (!N) return t; const v = view(t), k = t.known ||= {}; N.who = named(t, [t.out?.said, t.out?.late, v.lead, v.text, v.ask, v.task, ...v.o.map(o => o.s)].filter(Boolean).join('\n')); for (const id of N.who) k[id] ??= t.picks.length; return t; }
function pickOne(t, i) {
  const N = t.now; if (!N) return t; const V = view(t), at = V.o.findIndex(o => o.i === i); if (at < 0) throw Error('that cannot be chosen');
  if (!t.dream) { const X = asks(t, V); if (X.length > 1 && X[0]) { const g = learn(t.mind, X, at); if (g && t.mind.n > 25 && g.p < .12) { note(t, 'Weaver', `It had expected “${V.o[g.best].s}”. They did “${V.o[at].s}”. It thinks again about who they are.`); } } }
  t.picks.push(i); t.said = ''; t.out = null; const real = !t.dream, old = real && N.k !== 'hub' && N.k !== 'where' ? N.old || before(t) : null, was = { n: V.n, s: N.k === 'try' ? V.did : V.o[at].s, tried: N.k === 'try' ? i ? '-' : '+' : '' };
  if (N.k === 'hub') {
    if (i === N.o.length) { t.stay++; t.waited = true; world(t, 1); note(t, 'Author', 'They want none of it. The plan is made again from here.'); const b = pick(t, SCENES.filter(s => s.slot === 'stay')); t.q = ['hub']; if (b) return show(t, b.s, b.c), t; t.idle = true; go(t); return t; }
    enter(t, N.o[i].p); go(t); return t;
  }
  if (N.k === 'where') { const s = BY[N.o[i]]; t.left = t.left.filter(id => id !== s.id); show(t, s); return t; }
  const c = full(N.c), s = BY[N.id]; if (i >= 0) { const q = optsOf(t)[N.k === 'try' ? N.oi : i];
    if (N.k !== 'try' && q.try) { apply(t, { ...q, next: undefined }, c, s.id); t.now = { ...N, k: 'try', oi: i }; if (old) t.now.old = old; return t; }
    const e = N.k === 'try' ? val(i ? q.no : q.ok, t, c) : q; t.said = val(e.then, t, c) || ''; apply(t, e, c, s.id); if (N.k === 'try') t.f.failed = (t.f.failed || 0) + i;
    if (real) t.out = { ...was, said: [t.said, after(t, s, c, N.k === 'try' ? N.oi : i, was.tried)].filter(Boolean).join('\n'), fx: changes(old, t, [N.text, N.lead, t.said, ask(t, s, c), was.s, ...Object.values(c).map(x => x.n)].join('\n'), list(s.who)) };
  }
  if (s.slot === 'open') { const x = t.said; missed(t); const late = t.said.slice(x.length).trim(); if (real && late) t.out = { ...(t.out || { ...was, said: '', fx: [] }), late }; } if (t.out && !t.out.said && !t.out.late && !t.out.fx.length) t.out = null; go(t); return t;
}
/** what the Weaver has in mind, for the page that shows it */
export function mind(t) {
  const M = t.mind, L = [], P = Object.entries(t.path).filter(([, v]) => v > 0).sort((a, b) => b[1] - a[1]); if (P.length && !t.foe) L.push('Who may go too far: ' + P.map(([k, v]) => `${PEOPLE[k].s} ${v}`).join(', ') + ' (3 is enough)');
  if (t.foe) L.push('Who has gone too far: ' + (PEOPLE[t.foe]?.n || (t.foe === 'old' ? 'nobody. An old defence has woken' : 'nobody. The Red Regent moves into the gap')));
  if (M.n > 7) { const o = opinion(M); L.push('What it thinks of you: ' + (o.length ? o.join('; ') : 'it cannot make you out yet')); const q = question(M); if (q) L.push('What it would like to ask you: ' + q); L.push(`It has guessed ${M.hit} of your ${M.n} choices right (by luck it would be ${Math.round(M.luck)})`); }
  const T = Object.entries(t.tr).filter(([, v]) => v); if (T.length) L.push('Trust: ' + T.map(([k, v]) => `${SIDES[k]} ${v > 0 ? '+' : ''}${v}`).join(', '));
  const B = Object.entries(t.b).filter(([, v]) => v > 0).sort((a, b) => b[1] - a[1]).slice(0, 6); if (B.length) L.push('Who you care about: ' + B.map(([k]) => PEOPLE[k].s).join(', '));
  L.push(`How thin the world is: ${t.w} of 10`); const K = Object.keys(TRUTHS).filter(k => t.know[k]); L.push(`Truths known: ${K.length} of ${Object.keys(TRUTHS).length}`);
  const O = Object.entries(t.led).filter(([, v]) => v !== 'resolved').map(([k]) => PROMISES[k].n); if (O.length) L.push('Still owed: ' + O.join('; ')); L.push(`How tense it is: ${Math.round(t.heat * 100)} %`); return L;
}
