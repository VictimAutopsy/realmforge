// Who there is in the story, what has to be learned in it, and what it has promised. Words and names only: the Weaver (weaver.js) does the thinking.
const he = ['he', 'him', 'his'], she = ['she', 'her', 'her'], they = ['they', 'them', 'their'];
const P = (n, s, pr, home, side, o = {}) => ({ n, s, he: pr[0], him: pr[1], his: pr[2], home, side, ...o });
/** n: whole name, s: how one says it. home: where they live, side: whose they are, job: what they do at the refuge, heir: who takes over */
export const PEOPLE = {
  rhea: P('Rhea Kestrel', 'Rhea', she, 'refuge', 'party', { hero: 'Riftbreaker', d: 'She cuts stone, and she fights with something she could cut it with. She counts everyone before she leaves a room.' }),
  idris: P('Idris Vale', 'Idris', he, 'refuge', 'party', { hero: 'Wayfarer', d: 'He draws maps, and he’s good with a bow. There’s a road he knows by heart, and nobody can tell him where it goes.' }),
  lyra: P('Lyra Sable', 'Lyra', she, 'refuge', 'party', { hero: 'Threadbinder', d: 'They threw her out of the academy for measuring something that couldn’t be true. She measured it again.' }),
  bram: P('Bram Halden', 'Bram', he, 'refuge', 'party', { hero: 'Oathkeeper', d: 'He used to have a green wagon, for people with nowhere to go. He still knows all of their names.' }),
  maerwyn: P('Queen Maerwyn', 'Maerwyn', she, 'haven', 'crown', { heir: 'elowen' }),
  elowen: P('Princess Elowen', 'Elowen', she, 'haven', 'crown', { heir: 'varek' }),
  varek: P('Commander Varek Thorn', 'Varek', he, 'haven', 'crown', { heir: 'elowen' }),
  caelan: P('Caelan Voss', 'Caelan', he, 'haven', 'none', { heir: 'tern' }),
  marrow: P('Sister Marrow', 'Marrow', she, 'refuge', 'marrow', { heir: 'garran' }),
  mira: P('Mira Copperhand', 'Mira', she, 'haven', 'none', { job: 'the forge' }),
  oren: P('Oren Bell', 'Oren', he, 'haven', 'none', { job: 'the news' }),
  lysa: P('Lysa Reed', 'Lysa', she, 'haven', 'none', { job: 'the letters' }),
  garran: P('Garran Holt', 'Garran', he, 'haven', 'none', { job: 'the kitchen' }),
  ada: P('Ada Wren', 'Ada', she, 'haven', 'none', { job: 'the records' }),
  tovin: P('Tovin Reed', 'Tovin', he, 'haven', 'none', { job: 'everybody’s errands', child: true }),
  nyssa: P('Nyssa Vey', 'Nyssa', she, 'haven', 'none', { job: 'the watch' }),
  sergeant: P('Sergeant Holl', 'Holl', he, 'haven', 'crown'),
  fara: P('Fara Moss', 'Fara', she, 'wood', 'circle', { heir: 'erynd' }),
  nemea: P('Nemea, the Rootmother', 'Nemea', she, 'wood', 'circle', { heir: 'fara' }),
  erynd: P('Erynd Moss', 'Erynd', he, 'wood', 'circle'),
  wick: P('Wick', 'Wick', he, 'wood', 'none'),
  edda: P('Edda Snow', 'Edda', she, 'peak', 'none', { job: 'the ropes' }),
  kellan: P('Kellan Pike', 'Kellan', he, 'peak', 'none', { job: 'the watch' }),
  hessa: P('Hessa Ironroot', 'Hessa', she, 'peak', 'none', { heir: 'kellan' }),
  tessa: P('Tessa Flint', 'Tessa', she, 'peak', 'none', { job: 'the workshop' }),
  maren: P('Maren Flint', 'Maren', she, 'peak', 'none', { job: 'the workshop' }),
  ilyth: P('Archon Ilyth', 'Ilyth', they, 'peak', 'remnant', { heir: 'tern' }),
  tern: P('Brother Tern', 'Tern', he, 'peak', 'remnant', { heir: 'ada', job: 'the records' }),
  rook: P('Captain Rook Fenwick', 'Rook', he, 'tide', 'fleet', { heir: 'nara' }),
  nara: P('Nara Tide', 'Nara', she, 'tide', 'fleet', { job: 'the well' }),
  ivo: P('Ivo Salt', 'Ivo', he, 'tide', 'none', { job: 'the lamp on the wall' }),
  perrin: P('Perrin Lock', 'Perrin', he, 'tide', 'none', { job: 'the stores' }),
  sable: P('Sable Finch', 'Sable', they, 'tide', 'none', { job: 'the songs' }),
  seren: P('Seren Ashfall', 'Seren', she, 'ash', 'accord', { heir: 'dorian' }),
  dorian: P('Dorian Ashfall', 'Dorian', he, 'ash', 'accord', { heir: 'seren' }),
  jory: P('Jory Ash', 'Jory', he, 'ash', 'none', { job: 'the gate' }),
  vela: P('Vela Understone', 'Vela', she, 'hollow', 'none', { job: 'the cellars' }),
  saint: P('The Hollow Saint', 'the Hollow Saint', they, 'hollow', 'none'),
  aster: P('Aster Renn', 'Aster', they, 'hollow', 'none'),
};
export const HEROES = ['rhea', 'idris', 'lyra', 'bram'];
export const SIDES = { crown: 'the Crown', accord: 'the Ashen Accord', remnant: 'the Firstborn Remnant', circle: 'the Verdant Circle', fleet: 'the Free Fleet', marrow: 'the sanctuaries' };
export const LANDS = { haven: 'Havenreach', wood: 'Whisperwood', peak: 'Frostpeak', tide: 'Blackwater', ash: 'the Ashen Fields', hollow: 'the Hollow' };

/** what the story is about. `by`: the chapter after which it must be known; `late`: the scene that tells it if nothing else has */
export const TRUTHS = {
  real: { n: 'The artifact isn’t a relic. It changes things', by: 'act1', late: 'late.real' },
  spread: { n: 'The fracture is spreading', by: 'act1', late: 'late.spread' },
  before: { n: 'It didn’t start at the festival', by: 'act1', late: 'late.before' },
  price: { n: 'Every change is paid for somewhere else', by: 'act1', late: 'late.price' },
  crown: { n: 'The Crown did it before, and a village paid', by: 'act1', late: 'late.crown' },
  kind: { n: 'The Firstborn died of kindness: they tried to undo death', by: 'bargain', late: 'late.kind' },
  cut: { n: 'Your own threads have been cut', by: 'cost', late: 'late.cut' },
  keeper: { n: 'The Loom has a keeper who never had a choice', by: 'hollow', late: 'hol.turn' },
};
/** what the story has shown and owes an answer to. `close`: how it ends in the epilogue if nothing has answered it before */
export const PROMISES = {
  houses: { n: 'The houses that were gone, and only the marked remember', close: t => t.f.back8 === 'street' ? 'The houses with the blue shutters are standing on that square in Havenreach, with everybody in them. They don’t know that they were ever gone. You four know, and you know who paid for it.' : 'There’s a row of little trees on the square now, one for every house that was there. You had to be the ones to plant them. No one else knew how many.' },
  mark: { n: 'What the mark on your hand means', close: () => 'The mark’s gone pale. It still aches when there’s a frost.' },
  caelan: { n: 'What Caelan knew', close: t => t.p.caelan === 'dead' ? 'Ada’s got Caelan’s notebook in the archive. The last page is just names. He’d checked the spelling.' : 'Caelan’s teaching children to read. He never uses anything he wrote himself.' },
  roadto: { n: 'The road that leads nowhere', close: t => t.know.crown ? 'There’s a sign again on the road through the wood, and it’s got a name on it. Aldermere. Idris did the lettering three times.' : 'That road still stops in a clearing, at a doorstep. Somebody keeps it swept.' },
  wagon: { n: 'The late wagon', close: t => t.f.wagon === 'left' || t.f.wagon === 'lost' ? 'No one at the refuge ever says a word about that wagon. They still put out the two plates.' : 'Hob and Anneke, from the wagon, got married. They’ve called the mule after you.' },
  sergeant: { n: 'The sergeant on the north road', close: t => t.p.sergeant === 'dead' ? 'There’s a Crown helmet on a post, up by the north road. You know whose it was. Somebody keeps polishing it.' : 'Holl’s out of the army. He sells apples. You get one every time you go past, and he won’t hear a word about it.' },
  wick: { n: 'Wick, who robs people for a living', close: t => t.f.wick === 'caught' ? 'Wick’s written to you from prison. The soup’s better than yours, he says. It’s in the first line.' : 'Wick’s got a shop, and it’s an honest one. Everyone counts their change twice, and he’s very hurt.' },
  letters: { n: 'Lysa’s undelivered letters', close: () => 'Lysa delivered the last of the old letters in spring. She’d carried it through a war. It was a bill.' },
  tower: { n: 'The tower in Tovin’s dreams', close: () => 'Tovin’s stopped dreaming about the tower. He’s built it instead, out of crates. It leans. You aren’t allowed to say so.' },
  rook: { n: 'Rook’s price', close: t => t.f.rook === 'yes' ? 'There’s no crown flying over Blackwater. Every year you get a barrel from Rook. “As agreed,” it says on the lid.' : 'Rook still won’t sail for you. He does wave, though. He uses the whole arm.' },
  returned: { n: 'The miners who came back', close: t => t.end?.id === 'unwritten' ? 'There’s a table at Frostpeak with eleven places. No one’s ever said that you can’t sit there. No one does.' : t.f.gallery === 'closed' ? 'Some of the miners who came back are still there. No one asks them about it any more. They like that best.' : 'The miners who came back still get together once a month. There are fewer of them each time, and they drink to that.' },
  child: { n: 'The child from Aldermere', close: () => 'There’s a page in Ada’s archive with one line on it. Pip, aged six. Liked frogs.' },
  jory: { n: 'What Jory sold', close: t => t.f.jory === 'buried' ? 'Jory’s never told anybody else. He does the gate. If there’s a soldier coming through he looks at his boots.' : 'Jory’s paper’s up on the wall in Havenreach, in the big hall, behind glass. He hasn’t been to see it. “Is it straight?” he asked you once.' },
  price: { n: 'Who pays', close: () => 'Everywhere you go, there’s somebody who can tell you what it cost. You always ask, these days.' },
  statues: { n: 'The statues with half a line on each', close: () => 'There are still statues in that wood that no one’s read to the end.' },
  brood: { n: 'The brood of Whisperwolves', close: () => 'The Edgewater wolves have got puppies again. The village has got a better fence.' },
};
/** the pieces a campaign is made of. q: what it asks, steps: how it goes, opens: how many of its places there is time for, inter: how many visitors, troubles and quiet hours the Director may put in */
const usual = ['walk', 'arrive', 'open', 'turn', 'night', 'climax', 'after', 'home', 'talk'];
export const PIECES = {
  festival: { n: 'The Festival of Threads', act: 0, land: 'haven', q: 'If you could change one thing, what would it be?', steps: ['before', 'gate', 'supper', 'asking', 'open', 'lantern', 'ceremony', 'quiet', 'break', 'choice', 'route', 'refuge', 'sum', 'trust'], opens: 3, inter: 0, ask: '“We’ll keep you a place for the ceremony,” they say. You’ve got an hour, and everything’s lit up. Where do you go?', late: 'Up at the castle they’ve lit the torches on the steps. That means it’s nearly time.' },
  road: { n: 'The North Road', act: 1, land: 'wood', q: 'Can you find Caelan before the Crown does?', steps: ['arrive', 'walk', ...usual.slice(2)], opens: 3, inter: 1, meal: true, ask: 'So this is the north road, along the edge of Whisperwood. You aren’t going to get round all of it.', late: 'You can’t stop anywhere else now. Caelan’s got too much of a start already.' },
  forest: { n: 'The Living Forest', act: 1, land: 'wood', q: 'Can you heal it, and who’s going to have to stop?', steps: usual, opens: 3, inter: 1, meal: true, ask: 'There’s more than one thing wrong in the deep wood. Where do you go?', late: 'There’s smoke over the trees now, a lot of it. There’s no time left to go anywhere else.' },
  city: { n: 'The City Under Law', act: 1, land: 'haven', q: 'What does the Crown know, and who ought to hear about it?', steps: usual, opens: 3, inter: 1, meal: true, ask: 'You can only move about by day, there’s a curfew at sundown. Who do you go and see?', late: 'They’ve started searching houses. You can’t go and see anybody else now.' },
  calls: { n: 'Three calls', act: 1, land: 'wood', q: '', steps: ['calls', 'talk'], opens: 0, inter: 0 },
  peak: { n: 'The Mountain’s Debt', act: 2, land: 'peak', q: 'Would you shut a door that gives people back?', steps: usual, opens: 3, inter: 2, meal: true, ask: 'The wind’s dropped, and it might stay like that for a few days. Where do you go?', late: 'The wind’s back, and there’s snow in it. Nobody’s going any farther than the next hut now.' },
  tide: { n: 'The Impossible Tide', act: 2, land: 'tide', q: 'What do you owe to people nobody else remembers?', steps: usual, opens: 3, inter: 2, meal: true, ask: t => t.pl.tide?.st === 'wrong' ? 'You’ve borrowed a boat. Where do you row to first?' : 'The water’s a long way out. Where do you go while you can still walk there?', late: t => t.pl.tide?.st === 'wrong' ? 'The wind’s getting up, and somebody wants the boat back.' : 'The sea’s on its way back. You can see it from the quay. By tomorrow you won’t be able to walk out there any more.' },
  ash: { n: 'The War That Stayed', act: 2, land: 'ash', q: 'Is the truth worth another war?', steps: usual, opens: 3, inter: 2, meal: true, ask: t => t.pl.ash?.st === 'wrong' ? 'The dead are lying down again, for the moment, and nobody’s shooting. Where do you want to be?' : 'It’ll stay more or less quiet till dark. Where do you want to be?', late: 'The sun’s going down. On both sides they’re calling everybody in.' },
  column: { n: 'The Queen’s Column', act: 2, land: 'wood', q: 'How far would you go along with an order?', steps: ['arrive', 'open', 'night', 'climax', 'after', 'home', 'talk'], opens: 1, inter: 1, earned: true, ask: 'An hour’s rest for the column. What do you do with it?', late: 'That’s the drum. You’re moving again.' },
  ashroad: { n: 'The Ash Road', act: 2, land: 'ash', q: 'What can you do to people, if you’re in the right?', steps: ['arrive', 'open', 'night', 'climax', 'after', 'home', 'talk'], opens: 2, inter: 1, earned: true, ask: 'Three nights, one after the other. How do you get them through this one?', late: 'It’s the last night. There’s only the main road left.' },
  door: { n: 'The Open Door', act: 2, land: 'peak', q: 'Would you stay?', steps: ['arrive', 'open', 'night', 'climax', 'after', 'home', 'talk'], opens: 2, inter: 0, earned: true, ask: 'It’s the evening of the festival, and nothing’s happened. Who do you go and see?', late: 'A horn, up on the castle steps. You know that horn.' },
  pursuit: { n: 'The Pursuit', act: 2, land: 'wood', q: 'Who needed it more?', steps: ['arrive', 'open', 'night', 'climax', 'after', 'home', 'talk'], opens: 2, inter: 1, earned: true, ask: 'Your thief’s been talking to people. Who do you ask?', late: 'The trail’s a day old, and there’s only one way it goes.' },
  bargain: { n: 'The Bargain', act: 2, land: 'peak', q: 'So now you know what it does. What are you going to do with it?', steps: ['table', 'record', 'demo', 'bill', 'decide', 'home'], opens: 0, inter: 0 },
  cost: { n: 'What It Cost', act: 3, land: 'wood', q: 'What can you still save?', steps: ['arrive', 'walk', 'open', 'turn', 'night', 'climax', 'after', 'home', 'talk', 'friend'], opens: 2, inter: 0, ask: 'There are six spots here where the world’s wearing through. If you go to one and remember it properly it’ll hold for a while longer. You’ll only get to two of them.', late: 'The other places have gone quiet. You didn’t get to them in time.' },
  siege: { n: 'The Long Night', act: 3, land: 'haven', q: 'Who comes when you call?', steps: ['evening', 'open', 'eve', 'word', 'truce', 'post', 'wall', 'wall', 'loss', 'stood', 'turn', 'after'], opens: 2, inter: 0, ask: 'You’ve only got a few days. Who do you ask, and what do you mend?', late: 'The sun’s going down, and that was the last of your days. All the birds have gone up over the south wood.' },
  hollow: { n: 'The Hollow', act: 4, land: 'hollow', q: 'What would you say to the ones who tried it first?', steps: ['way', 'arrive', 'open', 'garden', 'garden', 'turn', 'night', 'last', 'climax'], opens: 2, inter: 0, ask: 'The stairs go two ways here. There’s something enormous working away down there.', late: 'In the end all the stairs come out in the same garden.' },
  loom: { n: 'The Last Thread', act: 4, land: 'hollow', q: 'Should anyone have this?', steps: ['there', 'eater', 'choose'], opens: 0, inter: 0 },
};
export const ACTS = ['Prologue', 'Act I: The Fractured Kingdom', 'Act II: The Threads of Power', 'Act III: Contested Kingdom', 'Act IV: The Last Thread'];

// ---- small questions a scene may ask
export const has = (t, id) => t.hero !== id && !['dead', 'gone'].includes(t.p[id]);
export const lives = (t, id) => t.p[id] !== 'dead' && t.p[id] !== 'gone';
export const home = (t, id) => t.p[id] === 'home';
export const mates = t => HEROES.filter(h => has(t, h));
export const tr = (t, k) => t.tr[k] || 0;
export const bond = (t, k) => t.b[k] || 0;
export const way = (t, k) => t.path[k] || 0;
export const did = (t, id) => !!t.seen[id];
export const past = (t, piece) => t.done.includes(piece);
export const hold = t => Object.keys(t.fr).filter(k => t.fr[k] === 'kept');
/** somebody who can speak for another who is gone */
export const voice = (t, id) => { let q = id; for (let i = 0; i < 4 && q && !lives(t, q); i++) q = PEOPLE[q].heir; return q && lives(t, q) ? q : 'garran'; };
export const nm = id => PEOPLE[id].s;
/** the first of these whom one is not playing: somebody has to say it. `three`: the ones who travel with you */
export const one = (t, ...l) => l.find(h => h !== t.hero), three = t => HEROES.filter(h => h !== t.hero);
export const cap = s => s[0].toUpperCase() + s.slice(1);
