// What a hero wears and what they have learned. Nothing in here is simply better: each thing gives, and most of them take.
// One number says all of it (`pack`), so it is part of the plain world, goes into a saved adventure, and can be sent to a friend.
// mv: moves that change (an object laid over the one in MOVES, or a sum made from it). Everything else is asked for by name where it happens: has(p, 'bell').
import { MOVES, CLASSES, RULES as R } from './data.js';

/** three weapons for each hero. The first place, 0, is what they came with */
export const FIRST = { rift: 'Sundering Blade', way: 'Horizon Bow', thread: 'Three Rings' };
export const GEAR = {
  rift: [
    { id: 'bell', n: 'Watchbell Edge', hue: 0x7fd8ff, d: 'Turning a blow aside sends a shock through the ground around you.', c: 'Blocking costs half as much breath again.' },
    { id: 'harvest', n: 'Long Harvest', hue: 0xb6e06a, d: 'The third blow goes all the way round you, and further out.', c: 'It takes a moment longer.', mv: { l3: { arc: 360, reach: 3, su: 23 } } },
    { id: 'oath', n: 'Ashen Oath', hue: 0xff7a4a, d: 'The heavy blow is fully charged in half the time.', c: 'Each charged blow costs you a little health.', mv: { h: { charge: 27 } } },
  ],
  way: [
    { id: 'fork', n: 'Forked Bow', hue: 0xb6e06a, d: 'A full draw looses three arrows, side by side.', c: 'They hit a little less hard, and only one of them counts on the same enemy.' },
    { id: 'heart', n: 'Heartwood Bow', hue: 0xff9a4a, d: 'A fully drawn arrow goes through whoever it hits, and on to the next.', c: 'A full draw takes a third longer.' },
    { id: 'swallow', n: 'Swallow Bow', hue: 0x7fd8ff, d: 'Just after a dodge the bow is drawn at once.', c: 'Arrows hit a little less hard.' },
  ],
  thread: [
    { id: 'spindle', n: 'Spindle Rings', hue: 0x7fd8ff, d: 'Every third needle throws a second thread to whoever stands nearest.', c: 'Pulling hits a little less hard.', mv: { pull: { dmg: 8.5 } } },
    { id: 'thimble', n: 'Weaver’s Thimble', hue: 0xf08ad0, d: 'One thread stays behind on everybody when you pull.', c: 'Pulling costs more breath.', mv: { pull: { stam: 23 } } },
    { id: 'cold', n: 'Cold Thread', hue: 0xa8b8ff, d: 'Pulling four threads or more leaves an enemy unable to move for a moment. Not the very largest.', c: 'The knot takes longer to come back.' },
  ],
};
/** charms: anybody can wear one */
export const CHARMS = [
  { id: 'cup', n: 'Ember Cup', d: 'You drink in little more than half the time.', c: 'A draught heals less.' },
  { id: 'glass', n: 'Cracked Hourglass', d: 'A dodge or a block at the last moment brings your skill back sooner.', c: 'You have a tenth less health.' },
  { id: 'lens', n: 'Hunter’s Lens', d: 'You hit enemies who stagger or cannot move much harder.', c: 'You hit all others a little less hard.' },
  { id: 'strap', n: 'Runner’s Strap', d: 'Dodging costs a third less breath.', c: 'You carry one draught fewer.' },
  { id: 'thorn', n: 'Thorn Clasp', d: 'Whoever strikes you up close is hurt by it.', c: 'A draught heals less.' },
  { id: 'moth', n: 'Moth Lantern', d: 'You get a little health back for every enemy you bring down.', c: 'Your breath comes back slower.' },
];
/** what is learned: three steps for each hero, and at each one a choice between two ways of doing the same thing */
export const STEPS = [40, 120, 240];
export const MASTERY = {
  rift: [
    { n: 'Riposte', o: [{ id: 'answer', n: 'Answer to all', d: 'The riposte strikes everybody in front of you and to your sides.', mv: { riposte: { arc: 230, reach: 3.1 } } }, { id: 'judge', n: 'Judgement', d: 'The riposte hits much harder, but the moment for it is shorter.', mv: { riposte: { dmg: 84 } } }] },
    { n: 'Riftbreak', o: [{ id: 'long', n: 'Long rift', d: 'The rift runs much further, and is a little narrower.' }, { id: 'round', n: 'Broken ground', d: 'The ground breaks all around you instead of in a line.' }] },
    { n: 'Heavy blow', o: [{ id: 'steady', n: 'Unmoved', d: 'Being hit no longer stops you while you charge. It still hurts.' }, { id: 'quick', n: 'Short swing', d: 'A heavy blow you do not charge comes much sooner, and hits a little less hard.', mv: { h: { su: 16, dmg: 32 } } }] },
  ],
  way: [
    { n: 'Kick', o: [{ id: 'vault', n: 'Vault', d: 'A kick that lands throws you back out of reach.' }, { id: 'heel', n: 'Turning kick', d: 'The kick goes all the way round.', mv: { kick: { arc: 360, reach: 2.1 } } }] },
    { n: 'Pinning shot', o: [{ id: 'through', n: 'Through and through', d: 'It goes through whoever it hits, and pins everybody on its way.' }, { id: 'net', n: 'Net of roots', d: 'It pins everybody close to where it lands, and hits less hard.' }] },
    { n: 'The bow', o: [{ id: 'breath', n: 'Held breath', d: 'Hold a full draw a moment longer and the arrow hits half as hard again.' }, { id: 'stride', n: 'On the move', d: 'Drawing and aiming hardly slow you down.' }] },
  ],
  thread: [
    { n: 'Ward', o: [{ id: 'snag', n: 'Snagging ward', d: 'Every blow it holds leaves a thread on whoever struck.' }, { id: 'web', n: 'Woven ward', d: 'Raised at the last moment, it ties everybody near you.' }] },
    { n: 'Binding knot', o: [{ id: 'wide', n: 'Wide knot', d: 'It covers far more ground, but holds for less long.', mv: { knot: { r: 6, hold: 80 } } }, { id: 'feet', n: 'Close knot', d: 'It closes around you, and almost at once.', mv: { knot: { at: 8 } } }] },
    { n: 'Pull', o: [{ id: 'ravel', n: 'Unravel', d: 'Every thread you pull brings the knot back a little sooner.' }, { id: 'scatter', n: 'Loose ends', d: 'Whoever falls to a pull throws threads to those nearest.' }] },
  ],
};

export const NONE = { w: 0, c: 0, m: [0, 0, 0] };
/** weapon (0 to 3), charm (0 to 6), and for each step 0, 1 or 2, as one number */
export const pack = ({ w, c, m }) => w + 4 * c + 32 * (m[0] + 3 * m[1] + 9 * m[2]);
export const LAST = 4 * 8 * 27 - 1;
export const unpack = k => { const m = Math.floor(k / 32); return { w: k % 4, c: Math.floor(k / 4) % 8, m: [m % 3, Math.floor(m / 3) % 3, Math.floor(m / 9) % 3] }; };
export const sound = k => Number.isInteger(k) && k >= 0 && k <= LAST && Math.floor(k / 4) % 8 <= CHARMS.length;

const memo = new Map(), BARE = { has: new Set(), mv: {} };
function kit(p) {
  if (!p.kit) return BARE; const key = p.cls + p.kit; let o = memo.get(key); if (o) return o;
  const k = unpack(p.kit), l = [GEAR[p.cls]?.[k.w - 1], CHARMS[k.c - 1], ...k.m.map((v, i) => MASTERY[p.cls]?.[i].o[v - 1])].filter(Boolean); o = { has: new Set(l.map(x => x.id)), mv: {} };
  for (const x of l) for (const a in x.mv || {}) o.mv[a] = { ...(o.mv[a] || MOVES[a]), ...x.mv[a] }; memo.set(key, o); return o;
}
export const has = (p, id) => kit(p).has.has(id);
/** a move as this one does it */
export const moveOf = (p, mv) => kit(p).mv[mv] || MOVES[mv];
export const hueOf = p => { const w = (p.kit || 0) % 4; return w ? GEAR[p.cls][w - 1].hue : 0; };
// ---- numbers that depend on what somebody wears
export const hpOf = p => Math.round(CLASSES[p.cls].hp * (has(p, 'glass') ? .9 : 1));
export const flasksOf = p => R.flasks - (has(p, 'strap') ? 1 : 0);
export const drawOf = p => has(p, 'heart') ? 45 : 34;
export const cdOf = p => Math.round(CLASSES[p.cls].skillCd * (has(p, 'cold') ? 1.3 : 1));
export const drinkOf = p => has(p, 'cup') ? 36 : R.drinkT;
export const healOf = p => R.drinkHeal - (has(p, 'cup') || has(p, 'thorn') ? .1 : 0);
export const REST = { knock: .92, spot: 1.3 };   // the lens: against everybody, and against those who stagger or cannot move

// ---- how a hero gets better at being that hero. What is done well in a fight only counts when the fight is won (story.js, `award`)
export const WORTH = { hound: 4, enforcer: 8, marksman: 6, rootbound: 10, guardian: 40 };
/** for a fight worth so much, and so much of it done well: half for winning, half for how */
export const learned = (worth, well) => Math.round(worth * (.5 + .5 * Math.min(1, (well || 0) / (worth * .6 || 1))));
