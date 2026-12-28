// Who there is in the story, what has to be learned in it, and what it has promised. Words and names only: the Weaver (weaver.js) does the thinking.
const he = ['he', 'him', 'his'], she = ['she', 'her', 'her'], they = ['they', 'them', 'their'];
const P = (n, s, pr, home, side, o = {}) => ({ n, s, he: pr[0], him: pr[1], his: pr[2], home, side, ...o });
/** n: whole name, s: how one says it. home: where they live, side: whose they are, job: what they do at the refuge, heir: who takes over */
export const PEOPLE = {
  rhea: P('Rhea Kestrel', 'Rhea', she, 'refuge', 'party', { hero: 'Riftbreaker', d: 'A stonebreaker with a two-handed blade. She counts her friends before she leaves a room.' }),
  idris: P('Idris Vale', 'Idris', he, 'refuge', 'party', { hero: 'Wayfarer', d: 'A mapmaker with a bow. He knows a road that leads to nowhere anybody remembers.' }),
  lyra: P('Lyra Sable', 'Lyra', she, 'refuge', 'party', { hero: 'Threadbinder', d: 'Thrown out of the academy for measurements nobody could explain.' }),
  bram: P('Bram Halden', 'Bram', he, 'refuge', 'party', { hero: 'Oathkeeper', d: 'He once kept a travelling refuge. He remembers every name in it.' }),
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
  real: { n: 'The artifact is no relic. It changes things', by: 'act1', late: 'late.real' },
  spread: { n: 'The fracture is spreading', by: 'act1', late: 'late.spread' },
  before: { n: 'It did not begin at the festival', by: 'act1', late: 'late.before' },
  price: { n: 'Every change is paid for somewhere else', by: 'act1', late: 'late.price' },
  crown: { n: 'The Crown did it before, and a village paid', by: 'act1', late: 'late.crown' },
  kind: { n: 'The Firstborn died of kindness: they tried to undo death', by: 'bargain', late: 'late.kind' },
  cut: { n: 'Your own thread is cut', by: 'cost', late: 'late.cut' },
  keeper: { n: 'The Loom has a keeper who never had a choice', by: 'hollow', late: 'hol.turn' },
};
/** what the story has shown and owes an answer to. `close`: how it ends in the epilogue if nothing has answered it before */
export const PROMISES = {
  houses: { n: 'The houses that were gone, and only the marked remember', close: () => 'On the square there is a row of small trees now, one for each house that was gone. You planted them, because nobody else knew how many there had been.' },
  mark: { n: 'What the mark on your hand means', close: () => 'The mark has gone pale. On cold mornings it still aches.' },
  caelan: { n: 'What Caelan knew', close: t => t.p.caelan === 'dead' ? 'Caelan’s notebook lies in Ada’s archive. The last page is a list of names.' : 'Caelan teaches children to read. He never teaches them from his own books.' },
  roadto: { n: 'The road that leads nowhere', close: t => t.know.crown ? 'The road through the wood has a sign again, and the sign has a name on it: Aldermere.' : 'The road still ends in a clearing with one doorstep. Somebody keeps it swept.' },
  wagon: { n: 'The late wagon', close: t => t.f.wagon === 'left' || t.f.wagon === 'lost' ? 'Nobody at the refuge ever says a word about the wagon. They set two more places than they need.' : 'The two from the wagon have married. They named the mule after you.' },
  sergeant: { n: 'The sergeant on the north road', close: t => t.p.sergeant === 'dead' ? 'Somebody put a Crown helmet on a post by the north road. You know whose it was.' : 'Holl left the army and sells apples. He gives you one each time and will not discuss it.' },
  wick: { n: 'Wick, who robs people for a living', close: t => t.f.wick === 'caught' ? 'Wick sends word from prison that the soup is better than yours.' : 'Wick has opened an honest shop. Everybody counts their change twice, out of habit.' },
  letters: { n: 'Lysa’s undelivered letters', close: () => 'Lysa delivered the last of the old letters in spring. It was a bill.' },
  tower: { n: 'The tower in Tovin’s dreams', close: () => 'Tovin has stopped dreaming of the tower. He has built it instead, out of crates, and it leans.' },
  rook: { n: 'Rook’s price', close: t => t.f.rook === 'yes' ? 'No crown flies over Blackwater. Rook sends a barrel each year with the words “as agreed”.' : 'Rook still does not sail for you. He does wave.' },
  returned: { n: 'The miners who came back', close: t => t.f.gallery === 'closed' ? 'Some of the miners who came back are still there. Nobody asks them anything any more. They like that best.' : 'The miners who came back meet each month. Fewer come each time, and each time they drink to that.' },
  child: { n: 'The child from Aldermere', close: () => 'In Ada’s archive one page has a single line on it: Pip, aged six, liked frogs.' },
  jory: { n: 'What Jory sold', close: t => t.f.jory === 'buried' ? 'Jory has never told anyone else. He keeps the gate, and looks at the ground when a soldier passes.' : 'Jory’s paper hangs in the hall in Havenreach, behind glass. He has not been to see it.' },
  price: { n: 'Who pays', close: () => 'In every place you pass, somebody can tell you what it cost. You have learned to ask.' },
  statues: { n: 'The statues with half a line on each', close: () => 'There are still statues in the wood that nobody has read to the end.' },
  brood: { n: 'The brood of Whisperwolves', close: () => 'The wolves of Edgewater have young again. The village has bought a better fence.' },
};
/** the pieces a campaign is made of. q: what it asks, steps: how it goes, opens: how many of its places there is time for, inter: how many visitors, troubles and quiet hours the Director may put in */
const usual = ['arrive', 'open', 'turn', 'night', 'talk', 'climax', 'after'];
export const PIECES = {
  festival: { n: 'The Festival of Threads', act: 0, land: 'haven', q: 'What would you change, if you could?', steps: ['gate', 'open', 'lantern', 'ceremony', 'quiet', 'break', 'choice', 'route', 'refuge', 'trust'], opens: 3, inter: 0, ask: 'The booths are lit and there is time before the ceremony. Where do you go?', late: 'A horn sounds from the castle steps. The stalls empty towards it.' },
  road: { n: 'The North Road', act: 1, land: 'wood', q: 'Can you find Caelan before the Crown does?', steps: usual, opens: 3, inter: 2, ask: 'South Whisperwood lies in front of you. There is not time for everything.', late: 'The light is going. What you have not reached today has happened without you.' },
  forest: { n: 'The Living Forest', act: 1, land: 'wood', q: 'Can what is wrong be healed, and who has to stop?', steps: usual, opens: 3, inter: 2, ask: 'The deep wood has more than one wound. Where do you go?', late: 'Smoke over the trees. There is no more time to choose where to be.' },
  city: { n: 'The City Under Law', act: 1, land: 'haven', q: 'What does the Crown know, and who should hear it?', steps: usual, opens: 3, inter: 2, ask: 'Curfew is at sundown. Whom do you go to, and what do you look for?', late: 'The curfew bell. What you have not seen by now stays shut.' },
  calls: { n: 'Three calls', act: 1, land: 'wood', q: '', steps: ['calls'], opens: 0, inter: 0 },
  peak: { n: 'The Mountain’s Debt', act: 2, land: 'peak', q: 'Would you close a door that gave people back?', steps: usual, opens: 3, inter: 1, ask: 'The wind has dropped for a few hours. Which way do you use them?', late: 'The whiteout comes down again. Whoever is outside now stays outside.' },
  tide: { n: 'The Impossible Tide', act: 2, land: 'tide', q: 'What do you owe to people nobody else remembers?', steps: usual, opens: 3, inter: 1, ask: 'The water is far out. Where do you go while the way is dry?', late: 'The sea is coming back, all of it at once.' },
  ash: { n: 'The War That Stayed', act: 2, land: 'ash', q: 'Is the truth worth another war?', steps: usual, opens: 3, inter: 1, ask: 'The truce lasts until dark. Where do you spend it?', late: 'The sun touches the trenches, and both sides pull in their pickets.' },
  column: { n: 'The Queen’s Column', act: 2, land: 'wood', q: 'How far do you follow an order?', steps: ['arrive', 'open', 'night', 'climax', 'after'], opens: 1, inter: 1, earned: true, ask: 'The column rests for an hour. What do you do with it?', late: 'The drum. The column moves.' },
  ashroad: { n: 'The Ash Road', act: 2, land: 'ash', q: 'What may you do when you are in the right?', steps: ['arrive', 'open', 'night', 'climax', 'after'], opens: 2, inter: 1, earned: true, ask: 'Three nights, one after the other. How do you bring them through tonight?', late: 'The last night. There is only the main road left.' },
  door: { n: 'The Open Door', act: 2, land: 'peak', q: 'Would you stay?', steps: ['arrive', 'open', 'night', 'climax', 'after'], opens: 2, inter: 0, earned: true, ask: 'It is the evening of the festival, and nothing has happened. Whom do you go to see?', late: 'The horn from the castle steps. You know this horn.' },
  pursuit: { n: 'The Pursuit', act: 2, land: 'wood', q: 'Who needed it more?', steps: ['arrive', 'open', 'night', 'climax', 'after'], opens: 2, inter: 1, earned: true, ask: 'The trail splits among the people the thief met. Whom do you ask?', late: 'The trail is a day old now, and it leads only one way.' },
  bargain: { n: 'The Bargain', act: 2, land: 'peak', q: 'Now that you know what it does, what will you do with it?', steps: ['table', 'record', 'demo', 'bill', 'decide'], opens: 0, inter: 0 },
  cost: { n: 'What It Cost', act: 3, land: 'wood', q: 'What can still be saved?', steps: ['arrive', 'open', 'turn', 'night', 'climax', 'after', 'friend'], opens: 2, inter: 0, ask: 'Three places from before, each worn thin. You can hold two of them for a while.', late: 'The third one goes quiet. You did not hear it go.' },
  siege: { n: 'The Long Night', act: 3, land: 'haven', q: 'Who comes when you call?', steps: ['evening', 'open', 'word', 'truce', 'post', 'wall', 'wall', 'loss', 'turn', 'after'], opens: 2, inter: 0, ask: 'One more day, perhaps. Whom do you ask, and what do you mend?', late: 'Birds go up over the south wood. They are coming.' },
  hollow: { n: 'The Hollow', act: 4, land: 'hollow', q: 'What would you say to the ones who tried first?', steps: ['way', 'arrive', 'open', 'garden', 'garden', 'turn', 'night', 'climax'], opens: 2, inter: 0, ask: 'The stair divides. Somewhere below, something enormous is working.', late: 'All stairs lead to the same garden in the end.' },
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
export const cap = s => s[0].toUpperCase() + s.slice(1);
