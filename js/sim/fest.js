// The story in 3D, as far as it is built: the road to the east gate, the street, the market square, up to the supper tables. After that it goes on as text, with the same state.
// What happens is decided by js/tale/ exactly as in the text: w.run.tale is its state, and every choice made here is one of its choices (`pickIt`). Here stands only how it looks when people do it: who says what, and where.
// Few words. Nobody tells what one can see, people talk to each other, and whoever is played is “me”.
import { begin as open, view, choose as pickIt } from '../tale/weaver.js'; import { PEOPLE } from '../tale/cast.js';
import { MODES } from './story.js'; import { emit } from './sim.js'; import { B } from './data.js'; import { hyp, wrap, clamp, turnTo, chart, nav, resolve, walkable } from './geo.js'; import { GATE, ROAD, KNOTS, COOK, TABLES, BALC, LADDERS } from './haven.js';
import { rnd } from './sim.js';

/** whose body and whose way of moving */
export const HERO = { rhea: { cls: 'rift', kind: 'rift' }, idris: { cls: 'way', kind: 'way' }, lyra: { cls: 'thread', kind: 'thread' }, bram: { cls: 'rift', kind: 'bram' } };
const W = Math.PI / 2, E = -W, near = { x: 0, z: -16.6 };       // looking west, looking east

// ---- the first words, over the land. Taken from the text
const CARDS = {
  rhea: ['You’re Rhea Kestrel. You cut stone for a living, you’re good at it, and you never stay anywhere for long.', 'You haven’t come to dance. You’ve been hauling blocks up to that castle for nine days, and you’d like your money.'],
  idris: ['You’re Idris Vale. You draw maps, mostly of roads that aren’t on anybody else’s.', 'There’s one road you can’t finish drawing. In a crowd this size, somebody’s got to know where it goes.'],
  lyra: ['You’re Lyra Sable. You were at the academy, until you measured something that can’t be true.', 'The ground under that castle is getting smaller, and you’ve brought a rod to prove it.'],
  bram: ['You’re Bram Halden. You used to have a green wagon with a lot of people on it, and now you’ve got an apron.', 'Tonight Sister Marrow is feeding the entire square, and you’re here to carry things.'],
};
export const PAN = 60 * 15;

// ---- what one can do before the gate: two things, and the one that is done is the choice. at: where one stands for it
const R = ROAD; export const FIRST = {
  rhea: { s: 'There’s time to stop first', o: [
    { x: R.trough.x, z: R.trough.z - 1.4, l: 'Wash the dust off', say: [['me', 'That’s nine days of castle.', 'wash'], ['boy', 'Are you a statue?'], ['me', 'Not yet.']] },
    { x: R.bench.x, z: R.bench.z + 1.3, l: 'Count your tools', say: [['me', 'Eleven. Twelve. Thirteen. Fourteen.', 'wash'], ['me', 'It’s always fourteen.']] }] },
  idris: { s: 'There’s time to ask somebody', o: [
    { x: R.stone.x, z: R.stone.z - 1.2, l: 'Have another look at the map', say: [['me', 'There’s the bridge. There’s the milestone. I’ve even done the ruts.', 'read'], ['me', 'And then there’s just paper.']] },
    { x: R.cart.x + .3, z: R.cart.z + 2, l: 'Ask the man selling pears', say: [['me', 'There’s an old road in Whisperwood, with a good stone bridge. Do you know it?', 'talk'], ['pear', 'Never heard of it. Pear?', 'talk'], ['me', 'Yes. All right.']] }] },
  lyra: { s: 'There’s time to get ready for the guard', o: [
    { x: R.stone.x, z: R.stone.z - 1.2, l: 'Check the rod', say: [['me', 'Exactly as long as it was this morning.', 'read'], ['me', 'That’s the whole point of a rod. It’s the ground that’s wrong.']] },
    { x: R.donkey.x + .2, z: R.donkey.z + 1.9, l: 'Practise on the donkey', say: [['me', 'Good evening! Did you know you’re all standing on slightly less than yesterday?', 'talk'], ['me', 'No. Good evening, PLEASE don’t be alarmed.', 'talk'], ['me', 'No.']] }] },
  bram: { s: 'There’s time for one thing first', o: [
    { x: R.pot.x, z: R.pot.z - 1.7, l: 'Taste the soup', say: [['me', 'It wants salt.', 'wash'], ['marrow', 'It wants eating.']] },
    { x: R.bowls.x, z: R.bowls.z - 1.7, l: 'Count the bowls', say: [['me', 'Three hundred and ten. Eleven. Twelve.', 'wash'], ['marrow', 'That’ll do.'], ['me', 'It won’t, you know.'], ['marrow', 'No.']] }] },
};
/** the man with the pears tells what everybody here knows. It has to be said once, and he says it to everyone */
const WORLD = {
  rhea: [['pear', 'Nine days you’ve been going up and down with those stones, and you still look up at it.'], ['me', 'It’s good stone.']],
  idris: [['pear', 'First time here? Everybody stops there. That’s the castle. The Queen lives in it.', 'point'], ['me', 'It wasn’t this big on the map.']],
  lyra: [['pear', 'You again. Are you still measuring it?'], ['me', 'It’s still shrinking.', 'talk']],
  bram: [['pear', 'More tables? She’ll have you carrying the castle next.', 'point'], ['me', 'She’s asked about the castle.']],
};
const TOLD = h => [...WORLD[h], ['pear', 'Well, it’s the Festival of Threads tonight. Two winters ago the whole kingdom was starving, and look at them.', 'point'], ['pear', 'Then last year, from one night to the next, every barn was full.', 'talk'], ['me', { rhea: 'Who filled them?', idris: 'What, just like that?', lyra: 'That isn’t possible.', bram: 'I remember. Nobody could tell me how.' }[h]], ['pear', { lyra: 'No. It isn’t, is it? But there it was.' }[h] || 'Nobody’s ever explained it.', 'shrug'], ['pear', 'People don’t ask. They dance.']];

// ---- the gate. at: where it is, say: what is said before the choice, then: what is said after it, go: who walks where, with: who comes along, way: what they talk about on the way
const GATEPLAY = {
  rhea: { x: R.desk.x, z: R.desk.z - 2, l: 'See the paymaster', s: 'The paymaster’s table, by the gate',
    say: [['clerk', 'Kestrel. Castle stone. Seven days.', 'talk'], ['me', 'Nine.'], ['clerk', 'It says seven.', 'point'], ['me', 'I was there for all nine of them.', 'talk'], ['clerk', 'There’s a festival.', 'shrug'], ['lyra', 'It’s for MEASURING. It’s a measuring rod. It measures!', 'talk'], ['guard', 'It’s as long as a pike, miss.'], ['idris', 'Excuse me. Does anyone know an old road in Whisperwood? No? Thank you. Thanks anyway.', 'talk']],
    then: [
      { say: [['me', 'The rod’s mine.', 'point'], ['guard', 'Right you are. Enjoy the festival.', 'wave'], ['lyra', 'It isn’t hers, though.', 'talk'], ['me', 'Walk.']], with: ['lyra'], way: [['lyra', 'I’m Lyra Sable. Do you want to know what it’s really for?'], ['rhea', 'No.'], ['lyra', 'The ground under the castle. It gets one finger’s width shorter, every night. Since last year!', 'talk'], ['rhea', 'Ground doesn’t do that.'], ['lyra', 'That’s what THEY said. So I measured it again.', 'talk']] },
      { say: [['clerk', 'Name?'], ['me', 'You’ve got my name.'], ['clerk', 'I’m putting it on a different list.', 'talk'], ['varek', 'Two days, was it? Here.', 'give'], ['varek', 'Varek Thorn. You shouldn’t have had to ask twice. I’m sorry.', 'talk'], ['clerk', 'Commander, I was only…', 'shrug'], ['guard', 'Go on, then. In with you, miss. And take your stick.', 'wave']], go: { lyra: 1 } }] },
  idris: { x: -144.8, z: -104, l: 'Ask the people in the queue', s: 'Ask about the road, in the queue at the gate',
    say: [['me', 'Excuse me. There’s a road out of Whisperwood, over a good stone bridge. It’s got ruts, it’s got a milestone.', 'talk'], ['me', 'And then it stops, in an empty clearing.', 'shrug'], ['rhea', 'Maybe they ran out of road.', 'talk'], ['me', 'You’re the first one all day who’s let me finish.'], ['rhea', 'Rhea Kestrel. I cut stone. I like a road.'], ['lyra', 'It is NOT a weapon. Look!', 'hit'], ['guard', 'That’s my foot, miss.']],
    then: [
      { say: [['me', 'Look, it’s like this. Here, in the dust.', 'wash'], ['rhea', 'How deep are the ruts?', 'wash'], ['me', 'Like that.'], ['rhea', 'That’s carts. Loaded, and every day for years.'], ['rhea', 'So where were they going?'], ['me', 'YES. Thank you. I’ve been asking that for a year, and people offer me a chair.', 'talk'], ['rhea', 'I’ve got to see a man about my money. Ask the rest of them.', 'wave'], ['guard', 'Next! Come on, in you go.', 'wave']] },
      { say: [['me', 'It’s for the dancing. She measures the dancers.', 'talk'], ['guard', 'What for?'], ['me', 'Would you want one too long?'], ['guard', 'No. No, I wouldn’t. In you go, then.', 'wave']], with: ['lyra'], way: [['lyra', 'What IS the legal limit?', 'talk'], ['idris', 'For dancers?'], ['lyra', 'I’m Lyra. I don’t measure dancers. I measure the ground. It’s shrinking!'], ['idris', 'Idris. I’ve lost a road. We should talk.']] }] },
  lyra: { x: -138.4, z: -104, l: 'Talk to the guard', s: 'The guard at the east gate has got your bag',
    say: [['guard', 'And what’s that for?', 'point'], ['me', 'It’s for the ground under the castle. Every morning since last year, it’s been one finger’s width shorter than the day before.', 'talk'], ['guard', 'Shorter.'], ['me', 'YES!'], ['guard', 'Is she all right?', 'point'], ['rhea', 'I’ve only just met her.', 'shrug'], ['idris', 'Oh, do let her finish. Please.', 'talk']],
    then: [
      { say: [['me', 'It’s a walking stick.'], ['guard', 'Why didn’t you say so? In you go.', 'wave']], with: ['rhea', 'idris'], way: [['rhea', 'You went purple.'], ['lyra', 'I did not.'], ['rhea', 'I’ve never seen anybody go purple over a stick. I’m Rhea.', 'talk'], ['idris', 'Idris Vale. I give lessons, if you’d like. In lying. The first one’s free.', 'talk']] },
      { say: [['me', 'Shorter. As in, less of it. One finger, every day, for a year. That’s this much.', 'talk'], ['guard', 'That’s nice.'], ['caelan', 'How much?'], ['caelan', 'Since when?', 'talk'], ['me', 'Since last year. Since the harvest. Why?'], ['guard', 'They’re calling you, Master Caelan. Up at the steps.', 'point'], ['guard', 'You’d better go in, miss. Stick and all.', 'wave']], go: { caelan: 1 } }] },
  bram: { x: R.stack.x + 1.2, z: R.stack.z - 2, l: 'Help with the tables', s: 'The hired tables, by the gate',
    say: [['me', 'What do they call you?', 'talk'], ['wenna', 'Wenna. We’ve walked four days. They say it’s free.'], ['marrow', 'You’ll never keep all those names.'], ['me', 'That’s Wenna. That’s Colm. That’s Colm’s mother, she’s cross with him.', 'point'], ['marrow', 'Hm. Here’s another table.', 'give'], ['rhea', 'I’ll take two.'], ['idris', 'I’ll have the small one.'], ['lyra', 'One moment. I’ve got to measure mine.', 'talk']],
    then: [
      { say: [['me', 'And that one as well.', 'point'], ['marrow', 'That’s one too many.'], ['me', 'Yes.'], ['marrow', 'I’ll find a cloth for it.'], ['guard', 'Tables for the square! Let them through!', 'wave']], go: { rhea: 1, idris: 1, lyra: 1 }, with: ['marrow'], way: [['marrow', 'You know they’ll all come. Every one of them.'], ['bram', 'I counted on it.'], ['marrow', 'Did you count the spoons?']] },
      { say: [['me', 'Here. It’s only bread, but there’s plenty of it.', 'give'], ['rhea', 'One. Two. Three.'], ['lyra', 'Do you always do that?', 'talk'], ['rhea', 'Do what?'], ['idris', 'Lovely weather, isn’t it?'], ['guard', 'Tables for the square! Let them through!', 'wave']], go: { marrow: 1 }, with: ['rhea', 'idris', 'lyra'], way: [['idris', 'What did you do before tables?'], ['bram', 'I had a wagon. A green one.'], ['lyra', 'How long was it?', 'talk'], ['bram', 'Long enough.']] }] },
};
/** what is called out on coming into the square, by whoever came along */
const OH = { lyra: 'Oh! They’ve strung threads from the roofs. That’s got to be a thousand threads.', rhea: 'I put some of that up there. Third row, on the left.', idris: 'Well. That’s not on any of my maps.', marrow: 'There. Now you see why I said tables.' };

// ---- people in the square who have something to say already. The six things one can do here come with the next part
const SQUARE = {
  varek: { x: 32.6, z: -17.6, yaw: -2.2, n: 'The officer', l: 'Speak with the officer', s: t => t.f.asked === 'wages' ? 'Two days, wasn’t it? Go and eat. You’ve earned that supper twice.' : 'Shield up! Up! If you can see my face, so can my sword. You can have a go after supper.' },
  ada: { x: 43.6, z: 12.4, yaw: -1.7, n: 'The woman with the box', l: 'Look at the box', s: () => 'No lid, no lock, no seam. One of them brought a hammer. Come back when you’ve eaten. It’s been shut for ninety years, it can wait.' },
  mira: { x: 51.4, z: -9.4, yaw: -1.6, n: 'The smith', l: 'Speak with the smith', s: () => 'Supper first, love. I don’t sell to people who are thinking about soup.' },
  garran: { x: 58.6, z: -39.4, yaw: -1.2, n: 'The landlord', l: 'Speak with the landlord', s: () => 'There’s soup in the square, and it’s free. There’s onion soup in here, and it’s better. Not that I said so.' },
  tovin: { x: -9.4, z: 12.6, yaw: 2.6, n: 'A boy', l: 'Speak with the boy', s: () => 'There’s a race later. You need a lantern, and you’ve got to get to the top of the bell tower. I’ve lost three times. Do you ever dream about shoes?' },
};
const NAME = { guard: 'The gate guard', clerk: 'The paymaster', pear: 'The man with the pears', boy: 'A small boy', wenna: 'Wenna', clerk2: 'The paymaster' };

// ---- what one hears in passing. It hangs over whoever says it, and is only there for those who come near (js/ui/hud.js)
const mid = (a, b) => ({ x: (a.x + b.x) / 2, z: (a.z + b.z) / 2 });
const at = (x, z) => { let b = KNOTS[0], d = 1e9; for (const k of KNOTS) { const q = hyp(k.x - x, k.z - z); if (q < d && !k.told) { d = q; b = k; } } b.told = true; return { x: b.x, z: b.z, y: 2.15 }; };
export const HEARD = [
  { x: -150, z: -108.6, y: 2.1, s: ['Four days, we’ve walked.', 'And how long have we stood here?', 'Five.'] }, { x: -179, z: -108.6, y: 2.1, s: ['Is it true that it’s free?', 'It was free last year.', 'And who pays?', 'Shh.'] },
  { ...mid(BALC[0], BALC[1]), y: 4.9, s: ['Nell! Your milk’s boiling over!', 'Well, take it OFF, then!'] }, { x: LADDERS[0].x, z: LADDERS[0].z, y: 3.7, s: ['Left a bit. Left! My left.', 'That’s where it was before.'] }, { x: LADDERS[1].x, z: LADDERS[1].z, y: 3.7, s: ['Is that lantern straight?', 'It’s a lantern. It’s round.'] },
  { ...at(-118, -109), s: ['You’ve got straw in your hair.', 'It’s a festival.', 'It’s straw.'] }, { ...at(-110, -98), s: ['Third barn’s full as well.', 'What did you plant?', 'Nothing. I didn’t plant a thing.'] }, { ...at(-174, -114), s: ['Look at it. How does it stay up?', 'Same as your trousers.'] },
  { ...at(-38, -14), s: ['She’s coming out on the steps, they say. When the horn goes.', 'The Queen? In person?', 'In a hat, I should think.'] }, { ...at(-50, 20), s: ['My brother didn’t see last summer.', 'I know. Have a drink with me.'] }, { ...at(0, 20), s: ['Who’s that up there with the sword?', 'The first king. Or a different one.'] }, { ...at(18, 18), s: ['I don’t like it. Where did it all come from?', 'It came from the ground, like always.', 'I dug that ground.'] },
  { ...at(-16, 30), s: ['Try this one.', 'What is it?', 'It’s on a stick.'] }, { ...at(35, 30), s: ['He says he can guess your weight.', 'He can keep it to himself.'] }, { ...at(28, -10), s: ['He’s only letting them win because they’re small.', 'He let ME win.', 'Yes.'] }, { ...at(-52, -20), s: ['Are you going to ask her to dance?', 'I’m waiting for the right tune.', 'That’s four tunes.'] },
  { ...at(48, -30), s: ['Can you smell onions?', 'That’ll be Garran’s.'] }, { ...at(20, 40), s: ['There used to be five of us at this.', 'Lift your cup, then.'] }, { ...at(-30, 40), s: ['They tie a thread for every year there’s been a kingdom.', 'Who counts them?', 'Nobody, any more.'] },
  { x: ROAD.cart.x, z: ROAD.cart.z, y: 2.1, s: ['Pears! Last pears before the wall!'] }, { x: -25, z: 17, y: 2.4, s: ['And round again! Mind the baker!'] },
];

// ---- the evening
const run = w => w.run, me = w => w.players[0], who = (w, id) => w.npcs.find(n => n.id === id), hero = w => w.run.tale.hero;
const body = (w, id, x, z, yaw, o = {}) => { const h = HERO[id]; w.npcs.push({ id, kind: h ? h.kind : id, x, z, yaw, name: h ? PEOPLE[id].n : NAME[id] || SQUARE[id]?.n || PEOPLE[id]?.n || id, ...o }); };
export function begin(w) {
  const h = w.hero || 'rhea', p = me(w); chart('haven');
  w.run = { stage: 'before', facts: {}, chron: [], log: [], promises: {}, anchor: null, setbacks: 0, rested: 0, end: null, t: 0, tale: open(w.seed, h), pan: PAN, play: null, was: false, chat: [], chatT: 0, far: {} }; w.mod.gate = 'shut';
  p.look = HERO[h].kind; p.name = PEOPLE[h].n; p.x = -192; p.z = -103.4; p.yaw = W;
  body(w, 'guard', -136.4, -101.6, E - .3); body(w, 'guard2', -136.4, -106.4, E + .2, { kind: 'guard', name: 'The other guard' }); body(w, 'clerk', R.desk.x, R.desk.z + 1.1, Math.PI); body(w, 'pear', R.cart.x + 1, R.cart.z + 1.5, -.3); body(w, 'varek', -140, -98.6, -2.2);
  if (h !== 'lyra') body(w, 'lyra', h === 'bram' ? -153.6 : -138.4, h === 'bram' ? -100.6 : -101.9, h === 'bram' ? -.9 : W + .1);
  if (h !== 'idris') body(w, 'idris', ...({ rhea: [-147.4, -105.6, 2.9], lyra: [-140.8, -106, 1.1], bram: [-148, -100.6, .6] }[h]));
  if (h !== 'rhea') body(w, 'rhea', ...({ idris: [-143.2, -105.6, -.9], lyra: [-141, -104.6, 1.4], bram: [-149.8, -100.3, .5] }[h]));
  if (h === 'rhea') body(w, 'boy', R.trough.x + 2.2, R.trough.z - 1.3, -1.8); if (h === 'lyra') body(w, 'caelan', -144.6, -99.8, -.6);
  if (h === 'bram') { body(w, 'marrow', -163.4, -97.4, -2); body(w, 'wenna', -152.6, -102.2, .5); body(w, 'colm', -155.2, -101.4, 1.3, { name: 'Colm' }); body(w, 'mother', -155.6, -102.9, .9, { name: 'Colm’s mother' }); } else body(w, 'marrow', COOK.x + 1.4, COOK.z - 2.5, Math.PI);
  body(w, 'ada', SQUARE.ada.x, SQUARE.ada.z, SQUARE.ada.yaw, { name: SQUARE.ada.n }); for (const id of ['mira', 'garran', 'tovin']) body(w, id, SQUARE[id].x, SQUARE[id].z, SQUARE[id].yaw);
}
const speak = (w, id, s, act) => { const h = hero(w), k = id === 'me' ? h : id, n = k === h ? null : who(w, k), t = 60 * (1.15 + s.length * .052); if (n) { n.act = act || (s.length > 12 ? 'talk' : ''); n.actT = t; if (!n.walk) n.face = true; } else { me(w).act = act || ''; me(w).actT = t; } emit(w, 'say', { who: k === h ? PEOPLE[h].s : HERO[k] ? PEOPLE[k].s : n?.name || NAME[k] || k, s, by: k, live: true }); return t; };
/** people say something, one after another. x, z: who walks away has not heard the rest, and can come back for it */
const play = (w, id, lines, x, z) => { w.run.play = { id, lines, i: -1, t: 0, x, z }; w.run.chat = []; };
const ask = w => { const t = run(w).tale, v = view(t); w.talk = { id: 'fest', who: '', s: v.ask, o: v.o.map(o => [o.s, o.h]), ix: v.o.map(o => o.i), votes: {}, t: 0, side: true }; emit(w, 'talk', {}); };
/** a choice of the story, made by what was done */
function make(w, i) { const t = run(w).tale, v = view(t), n = v.o.findIndex(o => o.i === i); pickIt(t, i); run(w).chron.push({ t: w.tick, s: v.o[n].s + '.' }); emit(w, 'made', { i }); }

/** what is over: a talk has been heard to its end */
function heard(w, id) {
  const r = run(w), h = hero(w), G = GATEPLAY[h];
  if (id === 'gate') { ask(w); return; }
  if (id === 'then') { w.mod.gate = 'open'; r.stage = 'walk'; const T = G.then[r.took]; for (const k in T.go || {}) send(w, k); for (const k of T.with || []) { const n = who(w, k); if (n) n.follow = true; } r.chat = (T.way || []).slice(); r.chatT = 150; for (const k of ['rhea', 'idris', 'lyra', 'varek']) { const n = who(w, k); if (n && !n.follow && !n.go) send(w, k); } emit(w, 'gate', {}); emit(w, 'stage', {}); return; }
  if (id === 'first') { r.stage = 'gate'; if (h === 'bram') { const m = who(w, 'marrow'); m.go = [-148.6, -101.2]; m.end = .3; } emit(w, 'stage', {}); return; }
  if (id === 'supper') { r.stage = 'supper'; emit(w, 'supper', {}); }
}
/** where they go when they are done at the gate: the three to their table, the others to their work */
function send(w, k) { const n = who(w, k), T = TABLES[1], to = { rhea: [T.x - 1.6, T.z - 2.3, .2], idris: [T.x + .2, T.z - 2.4, -.3], lyra: [T.x + 1.9, T.z - 2.3, -.5], bram: [T.x, T.z - 2.4, 0], varek: [SQUARE.varek.x, SQUARE.varek.z, SQUARE.varek.yaw], marrow: [COOK.x + 1.4, COOK.z - 2.5, Math.PI], caelan: [-2.4, 41.4, 0] }[k]; if (!n || !to) return; n.go = to.slice(0, 2); n.end = to[2]; n.follow = false; }

export function nearest(w, p) {
  const r = run(w); if (r.play || w.talk || r.pan) return null; let b = null, bd = 1e9; const see = (id, x, z, q, label, t) => { const d = hyp(x - p.x, z - p.z); if (d < q && d < bd) { bd = d; b = { id, x, z, label, t: t || 1 }; } }, h = hero(w);
  if (r.stage === 'before') FIRST[h].o.forEach((o, i) => see('first' + i, o.x, o.z, 2.1, o.l)); if (!r.facts.told && !(h === 'idris' && r.stage === 'before')) see('told', R.cart.x + .3, R.cart.z + 2, 2.3, 'Speak with the man selling pears');
  if (r.stage === 'gate') see('gate', GATEPLAY[h].x, GATEPLAY[h].z, 2.6, GATEPLAY[h].l);
  if (r.stage === 'walk' || r.stage === 'square') { see('cat', -79.7, -88.3, 1.9, 'Stroke the cat'); see('supper', near.x, near.z, 3, h === 'bram' ? 'Report to Sister Marrow' : 'Ask for some soup'); for (const k in SQUARE) { const n = who(w, k); if (n && !n.go && !n.follow && hyp(n.x - SQUARE[k].x, n.z - SQUARE[k].z) < 1.5) see('sq:' + k, n.x, n.z, 2.6, SQUARE[k].l); } }
  return b;
}
export function used(w, p, id) {
  const r = run(w), h = hero(w);
  if (id.startsWith('first')) { const i = +id[5], o = FIRST[h].o[i]; make(w, i); r.stage = 'busy'; play(w, 'first', o.say, o.x, o.z); return; }
  if (id === 'told') { r.facts.told = true; play(w, 'told', TOLD(h), R.cart.x, R.cart.z); return; }
  if (id === 'gate') { const G = GATEPLAY[h]; play(w, 'gate', G.say, G.x, G.z); return; }
  if (id === 'cat') { emit(w, 'found', { s: r.facts.cat ? 'Not again, it seems.' : 'It lets you. Once.' }); emit(w, 'purr', {}); r.facts.cat = true; return; }
  if (id === 'supper') { play(w, 'supper', h === 'bram' ? [['marrow', 'You. Sit. Eat.', 'point'], ['marrow', 'There’s one place left, with those three who helped you.', 'point']] : [['marrow', 'You look as if you’ve walked. You can go there.', 'point'], ['marrow', 'One place left, with those three. Mind the scarf, it’s been in the soup.', 'talk']], near.x, near.z); return; }
  if (id.startsWith('sq:')) { const k = id.slice(3); speak(w, k, SQUARE[k].s(r.tale), 'talk'); r.chatT = 200; }
}
export function decide(w, id, n) { const T = w.talk, i = T.ix[n - 1], r = run(w), G = GATEPLAY[hero(w)]; w.talk = null; r.took = i; make(w, i); emit(w, 'chose', { id, n }); r.stage = 'busy'; play(w, 'then', G.then[i].say, null, null); }

export function tick(w) {
  const r = run(w), p = me(w), h = hero(w), use = !!(p.prev & B.USE), tap = use && !r.was; r.was = use; r.t++; p.stam = 100; p.hp = p.maxHp; p.winded = false; if (p.actT > 0 && --p.actT <= 0) p.act = '';
  if (r.pan) { if (r.pan === PAN - 30) emit(w, 'card', { s: 'Havenreach, on the evening of the Festival of Threads', big: true }); if (r.pan === PAN - 250) emit(w, 'card', { s: CARDS[h][0] }); if (r.pan === PAN - 560) emit(w, 'card', { s: CARDS[h][1] }); r.pan--; if (tap && r.pan > 40 && r.pan < PAN - 20) r.pan = 40; if (!r.pan) { r.pe = r.t; emit(w, 'card', { s: '' }); emit(w, 'stage', {}); } }
  // what is being said
  const P = r.play; if (P) {
    if (P.x !== null && hyp(p.x - P.x, p.z - P.z) > 11) { r.play = null; if (P.id === 'told') r.facts.told = false; if (P.id === 'first') heard(w, 'first'); }
    else if (--P.t <= 0 || tap && P.i >= 0 && P.n - P.t > 14) { P.i++; const l = P.lines[P.i]; if (!l) { r.play = null; heard(w, P.id); } else { P.t = P.n = Math.round(speak(w, ...l)); for (const n of w.npcs) if (n.face === undefined && P.x !== null) n.look = true; } }
  } else if (r.chat.length && !w.talk && --r.chatT <= 0) { const [k, s, a] = r.chat.shift(); r.chatT = speak(w, k, s, a) + 50; }
  if (r.stage === 'before' && !r.facts.told && !r.play && !r.pan && r.t > (r.pe || 0) + 80 && h !== 'idris' && hyp(p.x - R.cart.x, p.z - R.cart.z) < 7.5) used(w, p, 'told');
  if (r.stage === 'walk' && p.z > -44 && p.x > -54) { r.stage = 'square'; emit(w, 'grand', {}); const f = w.npcs.find(n => n.follow); if (f && OH[f.id]) { r.chat = [[f.id, OH[f.id], 'point']]; r.chatT = 100; } emit(w, 'stage', {}); }
  if (r.stage === 'square' && r.chat.length === 0 && !r.play && hyp(p.x + 20, p.z + 18) < 30) for (const n of w.npcs) if (n.follow && r.chatT <= 0) send(w, n.id); if (r.chatT > 0 && !r.chat.length) r.chatT--;
  { const v = hyp(p.x - (r.lx ?? p.x), p.z - (r.lz ?? p.z)) * 60; for (const [k, c] of [['pvx', p.x - (r.lx ?? p.x)], ['pvz', p.z - (r.lz ?? p.z)]]) r[k] = (r[k] || 0) + ((v < 9 ? c * 60 : 0) - (r[k] || 0)) * .15; r.lx = p.x; r.lz = p.z; } for (const n of w.npcs) move(w, n, p);
}
/** whoever comes along walks at one's side, not in one's way: from behind one would only see their back. In a narrow place they fall behind. Two of them take a side each */
function beside(w, n, p) {
  if (!(n.sd > 0)) { n.sd = 20; const y = p.yaw, side = w.npcs.filter(o => o.follow).indexOf(n) % 2 ? -1 : 1, at = s => [p.x + Math.cos(y) * 1.75 * s + Math.sin(y) * .7, p.z - Math.sin(y) * 1.75 * s + Math.cos(y) * .7]; n.side = [side, -side].find(s => walkable(w.mod, p.x, p.z, ...at(s), .4)) || 0; n.to = n.side ? at(n.side) : [p.x, p.z]; n.to = [n.to[0] - p.x, n.to[1] - p.z]; n.at ||= [n.x - p.x, n.z - p.z]; } n.sd--; for (const i of [0, 1]) n.at[i] += (n.to[i] - n.at[i]) * .08;
  return [p.x + n.at[0], p.z + n.at[1]];
}
/** those who walk: after somebody, or to a place. Everybody else turns to whoever is close */
function move(w, n, p) {
  if (n.actT > 0 && --n.actT <= 0) n.act = ''; const to = n.go || n.follow && beside(w, n, p); n.walk = false; n.v ||= 0;
  if (to) {
    // they set off, slow down and turn like people: how fast they go only ever changes little by little, or it looks like stuttering
    const d = hyp(to[0] - n.x, to[1] - n.z), stop = n.go ? .3 : n.side ? .5 : 2.1; if (n.go && d < stop) { n.go = null; n.hy = n.end; }
    let want = n.go ? Math.min(4.1, .7 + d * 2.4) : !n.follow || d < stop || n.v < .05 && d < stop + .6 ? 0 : Math.min(6.9, hyp(w.run.pvx, w.run.pvz) * .92 + (d - stop) * 1.7);
    if (want > 0 || n.v > .05) {
      if (!(n.nt > 0)) { n.nt = 10; const q = nav(w.mod, n.x, n.z, to[0], to[1]); n.nx = q ? q[0] : to[0]; n.nz = q ? q[1] : to[1]; n.st8 = n.nx === to[0] && n.nz === to[1]; } n.nt--; const near = hyp(n.nx - n.x, n.nz - n.z), side = n.follow && n.side && !n.go && d < 5 && n.st8 || n.follow && n.side && !n.go && d < 1.6, vx = side ? w.run.pvx + (to[0] - n.x) * 1.5 : 0, vz = side ? w.run.pvz + (to[1] - n.z) * 1.5 : 0;
      // close to somebody's side one goes the way they go, and only drifts to one's place. Going for the place itself one would turn to and fro all the time
      if (side) { const v = hyp(vx, vz); want = Math.min(6.9, v < .5 ? 0 : v); } const a = side ? want > 0 ? Math.atan2(vx, vz) : n.hd ?? n.yaw : near < .25 ? n.hd ?? n.yaw : Math.atan2(n.nx - n.x, n.nz - n.z); if (n.v < .3) n.hd = n.yaw; const off = Math.abs(wrap(a - (n.hd ?? n.yaw))); if (off > .9) want = Math.min(want, 1.4);
      n.v += clamp(want - n.v, -.16, .12); n.hd = turnTo(n.hd ?? n.yaw, a, n.v < 1.6 ? .2 : .13); n.yaw = turnTo(n.yaw, n.hd, .1); const far = hyp(p.x - n.x, p.z - n.z), b = { x: n.x + Math.sin(n.hd) * n.v / 60, z: n.z + Math.cos(n.hd) * n.v / 60, r: .4 }; for (const o of w.npcs) if (o !== n) { const c = hyp(b.x - o.x, b.z - o.z); if (c < .85 && c > .01) { const k = (.85 - c) * .12 / c; b.x += (b.x - o.x) * k; b.z += (b.z - o.z) * k; } }
      // nobody may stand at a corner for ever. Whoever has got no further for two seconds goes straight on, but only where nobody sees it: nobody walks through a wall
      if (n.thru > 0 && far > 30) n.thru--; else { n.thru = 0; resolve(w.mod, b, .3); } if (w.tick % 60 === 0) { if (want > 1 && n.ox !== undefined && hyp(n.x - n.ox, n.z - n.oz) < .7) n.stuck = (n.stuck || 0) + 1; else n.stuck = 0; if (n.stuck > 1) n.thru = 50; n.ox = n.x; n.oz = n.z; } n.x = b.x; n.z = b.z; n.walk = n.v > .12; n.far = far; if (n.walk) return;
    }
  } else n.v = 0;
  const d = hyp(p.x - n.x, p.z - n.z), a = Math.atan2(p.x - n.x, p.z - n.z); n.hy ??= n.yaw; if (d < .75 && d > .01) { const k = (.75 - d) * .16 / d; p.x += (p.x - n.x) * k; p.z += (p.z - n.z) * k; }
  n.yaw = turnTo(n.yaw, n.act && d < 6 || n.follow ? a : n.hy, .06);
}
export function goal(w) {
  const r = run(w), h = hero(w), G = GATEPLAY[h]; if (w.talk) return { s: 'Decide' }; if (r.pan) return { s: '' };
  if (r.stage === 'before') { const p = me(w), o = FIRST[h].o.slice().sort((a, b) => hyp(a.x - p.x, a.z - p.z) - hyp(b.x - p.x, b.z - p.z))[0]; return { x: o.x, z: o.z, s: FIRST[h].s, near: 1.2, use: true }; }
  if (r.stage === 'gate') return { x: G.x, z: G.z, s: G.s, near: 1.6, use: true };
  if (r.stage === 'walk') return { x: -42, z: -34, s: 'Through the gate and up Shutter Row, to the square' };
  if (r.stage === 'square') return { x: near.x, z: near.z, s: h === 'bram' ? 'Sister Marrow wants you at the long tables' : 'It smells of soup. The long tables', near: 1.8, use: true }; return { s: '' };
}
MODES.fest = { begin, nearest, used, decide, tick, goal };
