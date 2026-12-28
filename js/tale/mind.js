// How the Weaver thinks. It is an intelligence made for this one game: no service, no connection, nothing that is asked elsewhere.
//   It learns the party.    Before every choice it guesses what they will do. Afterwards it sees what they did, and corrects its picture of what they value.
//   It knows the game.      It has no list of what things do: it reads the effects of every scene, and it can play the real rules on, in its head, from where the party stands now.
//   It wants a good story.  A scene is worth much when they would be torn about it, when much hangs on it, when it is about people they care for, and when it keeps something that was promised.
// It does not cheat: what it imagines is rolled with dice of its own, so it knows what may come and never what will. And it never judges how well anybody fights.
import { PEOPLE, HEROES, SIDES, PROMISES, bond } from './cast.js';
const val = (x, t, c) => typeof x === 'function' ? x(t, c) : x, list = x => x === undefined || x === null ? [] : Array.isArray(x) ? x : [x], cut = (x, a, b) => Math.max(a, Math.min(b, x));

/** what a choice says about whoever makes it. Each is learned as a number: how much they are drawn to it, or put off by it */
export const TRAITS = [
  ['crown', 'stands by the Crown', 'turns against the Crown'], ['accord', 'stands by the Accord', 'turns against the Accord'], ['remnant', 'trusts the Remnant', 'keeps away from the Remnant'], ['circle', 'listens to the Circle', 'does not care for the Circle'], ['fleet', 'likes the Free Fleet', 'does not trust the Fleet'], ['marrow', 'does things for those who have nobody', 'leaves the weak to others'],
  ['bond', 'puts people first', 'keeps people at a distance'], ['cold', 'can hurt a friend for a cause', 'will not hurt a friend'], ['drive', 'pushes people to the edge', 'does not push anybody'], ['soothe', 'talks people back from the edge', 'does not talk people back'], ['risk', 'puts up with the damage', 'is careful with the world'], ['truth', 'wants to know, and to say it', 'would rather not dig'], ['act', 'acts', 'talks, or waits'],
];
const K = TRAITS.map(x => x[0]), N = K.length;
export const fresh = () => ({ w: K.map(() => 0), n: 0, hit: 0, luck: 0, sure: 0, told: '' });

/** what is in a choice, read from what it really does */
export function features(t, q, c) {
  const x = new Array(N).fill(0), at = k => K.indexOf(k), one = (e, m) => {
    e = val(e, t, c); if (!e) return; const tr = val(e.tr, t, c) || {}, B = val(e.b, t, c) || {}, b = Object.values(B), p = Object.values(val(e.path, t, c) || {});
    for (const k in tr) if (at(k) >= 0) x[at(k)] += m * tr[k] / 2;
    for (const id in B) { const k = at(PEOPLE[id]?.side); if (k >= 0) x[k] += m * B[id] / 4; }   // whoever is good to one of them has something for all of them
    x[at('bond')] += m * Math.min(1.5, b.reduce((n, v) => n + Math.max(0, v), 0) / 2); x[at('cold')] += m * b.reduce((n, v) => n + Math.max(0, -v), 0) / 2; x[at('drive')] += m * p.reduce((n, v) => n + Math.max(0, v), 0) / 2; x[at('soothe')] += m * p.reduce((n, v) => n + Math.max(0, -v), 0) / 2;
    x[at('risk')] += m * (val(e.w, t, c) || 0) / 2; if (list(val(e.tell, t, c)).length || list(val(e.pay, t, c)).length) x[at('truth')] += m;
  };
  one({ ...q, ok: 0, no: 0 }, 1); if (q.try) { x[at('act')] = 1; one(q.ok, .75); one(q.no, .25); } return x;
}
const dot = (a, b) => { let n = 0; for (let i = 0; i < N; i++) n += a[i] * b[i]; return n; };
/** how likely they are to do each of these */
export function guess(m, X) { const u = X.map(x => dot(m.w, x)), top = Math.max(...u), e = u.map(v => Math.exp(v - top)), s = e.reduce((a, b) => a + b, 0); return e.map(v => v / s); }
/** they have chosen: was that what it had expected? The picture moves by exactly as much as it was wrong */
export function learn(m, X, i) {
  if (X.length < 2) return null; const p = guess(m, X), best = p.indexOf(Math.max(...p)), rate = .5 / Math.sqrt(1 + m.n / 40); m.n++; if (best === i) m.hit++; m.luck += 1 / X.length; m.sure += p[i];
  for (let k = 0; k < N; k++) { let mean = 0; for (let j = 0; j < X.length; j++) mean += p[j] * X[j][k]; m.w[k] = cut(m.w[k] * .997 + rate * (X[i][k] - mean), -3, 3); }
  return { p: p[i], best };
}
/** how torn they would be, 0 to 1: nothing if it knows what they will do, all if every way seems as likely */
export const torn = p => p.length < 2 ? 0 : -p.reduce((n, v) => n + (v > 0 ? v * Math.log(v) : 0), 0) / Math.log(p.length);
/** how far apart the choices are: nothing hangs on two ways that come to the same */
const apart = X => { if (X.length < 2) return 0; let n = 0, k = 0; for (let i = 0; i < X.length; i++) for (let j = i + 1; j < X.length; j++) { k++; for (let f = 0; f < N; f++) n += Math.abs(X[i][f] - X[j][f]); } return Math.min(1, n / k / 4); };

export const choices = (t, s, c) => list(val(s.o, t, c)).filter(q => !q.if || q.if(t));
/** what a scene would be worth to this party, now, and the best reason for it in words */
export function worth(t, s, c, ids) {
  const m = t.mind, o = choices(t, s, c), X = o.map(q => features(t, q, c)), p = X.length > 1 ? guess(m, X) : [1], r = [];
  const hard = torn(p) * apart(X); r.push([hard * .9, 'they would be torn about it']);
  const who = [...list(s.who), ...ids].filter(id => !HEROES.includes(id)), dear = Math.max(0, ...who.map(id => bond(t, id))); r.push([Math.min(1, dear / 5) * .45, () => `they care about ${PEOPLE[who.sort((a, b) => bond(t, b) - bond(t, a))[0]]?.s}`]);
  const owed = [...o.flatMap(q => list(val(q.pay, t, c))), ...list(val(val(s.fx, t, c)?.pay, t, c))].filter(k => t.led[k] && t.led[k] !== 'resolved'); if (owed.length) r.push([.4, () => `it owes them an answer: ${PROMISES[owed[0]].n}`]);
  const long = who.filter(id => t.last[id] && t.n - t.last[id] > 25); if (long.length) r.push([.2, () => `${PEOPLE[long[0]].s} has not been seen for a long time`]);
  if (s.why) r.push([.45, '']);   // something they did comes back
  const again = who.filter(id => t.last[id] && t.n - t.last[id] < 4 && s.slot !== 'after').length ? -.35 : 0; r.sort((a, b) => b[0] - a[0]);
  return { v: r.reduce((n, x) => n + x[0], 0) + again, why: r[0][0] > .22 && r[0][1] ? val(r[0][1]) : '' };
}

/** play on in the head. rules: { copy, start, view, choose, options }: the real ones. Gives back how good a stretch of story came of it */
export function dream(t, rules, start, steps, k) {
  const d = rules.copy(t, k); start(d); let v = 0, n = 0; const kinds = new Set(), folk = new Set(), paid0 = Object.values(d.led).filter(x => x === 'resolved').length, h = [];
  for (let i = 0; i < steps && d.now && !d.end; i++) {
    const X = rules.options(d), p = X.x.length > 1 && X.x[0] ? guess(d.mind, X.x) : X.i.map(() => 1 / X.i.length); if (d.now.k === 'scene') { v += torn(p) * apart(X.x) * 1.2; n++; kinds.add(d.was); for (const id of X.who) folk.add(id); h.push(d.heat); }
    let r = rules.dice(d), j = 0; while (j < p.length - 1 && (r -= p[j]) > 0) j++; rules.choose(d, X.i[j]);
  }
  if (!n) return 0; const paid = Object.values(d.led).filter(x => x === 'resolved').length - paid0, wave = Math.max(...h) - Math.min(...h);
  return v / n + paid * .25 + kinds.size / n * .3 + Math.min(1, folk.size / n) * .4 + Math.min(1, wave) * .4;
}

/** its opinion of the party, in words, the surest first */
export function opinion(m, n = 4) { return m.w.map((w, i) => [Math.abs(w), w > 0 ? TRAITS[i][1] : TRAITS[i][2]]).filter(x => x[0] > .35).sort((a, b) => b[0] - a[0]).slice(0, n).map(([v, s]) => s + (v > 1.1 ? '' : v > .65 ? ' (fairly sure)' : ' (a feeling)')); }
/** the two things they value that pull in different ways: what a gamemaster would ask them about */
export function question(m) { const l = m.w.map((w, i) => [w, i]).filter(x => Math.abs(x[0]) > .5).sort((a, b) => Math.abs(b[0]) - Math.abs(a[0])); if (l.length < 2) return ''; const s = ([w, i]) => w > 0 ? TRAITS[i][1] : TRAITS[i][2]; return `What do they do when it is one or the other: “${s(l[0])}”, or “${s(l[1])}”?`; }
