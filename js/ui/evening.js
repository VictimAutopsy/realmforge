// The story in 3D, as far as it is built (js/sim/fest.js): how one comes in, what is kept, and how it goes on as text. There is one story and one save of it:
// `tale` is the same as the text has (js/ui/tale.js), `fest` is where one stands in it. If somebody has read on since, the text is right and `fest` is not used any more.
import { newWorld, snapshot, restore, VERSION } from '../sim/sim.js'; import { TALE } from '../tale/weaver.js'; import { PEOPLE, HEROES } from '../tale/cast.js'; import { HERO, HEARD } from '../sim/fest.js';
const LOOK = { rhea: 'A stone cutter. She wants her pay', idris: 'A mapmaker. He’s lost a road', lyra: 'A scholar. She’s measured something that can’t be true', bram: 'He used to lead a wagon. Tonight he carries tables' };
export class Evening {
  /** io: menu, op, esc, store, ver, play(world), fresh() the text has to be read in anew, read() go on as text, title() */
  constructor(io) { Object.assign(this, io); this.heard = HEARD; }
  tale() { const s = this.store.get('tale'); return s?.t?.v === TALE ? s.t : null; }
  /** the kept evening, if the story has not gone on without it */
  kept() { const s = this.store.get('fest'), t = this.tale(); return s?.world && t && s.tv === TALE && s.v === VERSION && t.seed === s.seed && t.hero === s.hero && t.picks.length === s.n ? s : null; }
  open() {
    const { op, esc, menu } = this, s = this.kept(), t = this.tale(); if (s) return menu(`<div class="sheet small" id="fest"><h2>The story</h2><p>You’re ${esc(PEOPLE[t.hero].n)}, at the Festival of Threads.</p>${op('fest-on', 'Go on').replace('<button', '<button data-first')}${op('fest-who', 'Begin again', 'As anybody you like. This one is lost')}${op('title', 'Back')}</div>`);
    if (t && !t.end && t.picks.length) return menu(`<div class="sheet small" id="fest"><h2>The story</h2><p>You’ve a story under way as ${esc(PEOPLE[t.hero].n)}. From where you are, it goes on as text.</p>${op('tale', 'Go on reading it').replace('<button', '<button data-first')}${op('fest-who', 'Begin again, at the festival', 'As anybody you like. This one is lost')}${op('title', 'Back')}</div>`); this.who();
  }
  who() { const { op, esc, menu } = this; menu(`<div class="sheet" id="fest"><h2>The story</h2><p>It begins at the Festival of Threads, before the castle of Havenreach. The first evening is being built now: the road, the gate, the street and the square are there. From the supper on it goes on as text, with everything you’ve done.</p><div class="lab">Who are you?</div><div class="two">${HEROES.map(h => op('fest-hero', esc(PEOPLE[h].n), esc(LOOK[h]), h)).join('')}</div><div class="row">${op('title', 'Back')}</div></div>`); }
  act(a, v) {
    if (a === 'fest') this.open(); else if (a === 'fest-who') this.who(); else if (a === 'fest-on') { const s = this.kept(); try { this.play(restore(s.world)); } catch (e) { console.warn(e); this.store.set('fest', null); this.open(); } }
    else if (a === 'fest-hero') { const w = newWorld({ seed: (Math.random() * 2 ** 31) | 0, mode: 'fest', map: 'haven', hero: v, party: [{ cls: HERO[v].cls }] }); this.store.set('fest', null); this.play(w); this.keep(w); }
    else if (a === 'fest-read') this.read();
  }
  /** after every step of the story, and when one leaves */
  keep(w) { const t = w.run.tale; this.store.set('tale', { ver: this.ver, open: false, st: 1, t }); this.store.set('fest', w.run.stage === 'supper' ? null : { v: w.v, tv: TALE, seed: t.seed, hero: t.hero, n: t.picks.length, at: Date.now(), world: snapshot(w) }); this.fresh(); }
  /** the soup is on the table. What comes now is text, for the time being */
  over(w) { this.keep(w); const { op, menu } = this; menu(`<div class="sheet small" id="fest"><h2>Supper</h2><p>That’s as far as it’s built. From here your story goes on as text, at the table, with everything you’ve said and done so far.</p>${op('fest-read', 'Go on reading').replace('<button', '<button data-first')}${op('title', 'Title', 'It’s kept')}</div>`); }
}
