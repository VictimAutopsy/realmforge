// What somebody owns: things found, what they wear, and how far each of their heroes has come. Kept next to the settings, for all adventures.
// Knows nothing of pages, so that tests can run it as it is. js/main.js shows it, js/sim/kit.js says what each thing does.
import { CLASSES } from '../sim/data.js'; import { GEAR, CHARMS, MASTERY, STEPS, FIRST, pack } from '../sim/kit.js';
const HERO = Object.keys(CLASSES), KEEP = 60, whole = v => Number.isFinite(+v) && +v > 0 ? Math.floor(+v) : 0;
export class Kits {
  /** store: get(name, else) and set(name, value) */
  constructor(store, dice = Math.random) {
    this.store = store; this.dice = dice; const o = store.get('kits', null) || {}, ids = l => l.map(x => x.id), only = (l, ok) => Array.isArray(l) ? ok.filter(k => l.includes(k)) : [];
    // whatever wrote it: made whole and sound, and nothing is worn that is not owned
    this.gear = Object.fromEntries(HERO.map(h => [h, only(o.gear?.[h], ids(GEAR[h]))])); this.charms = only(o.charms, ids(CHARMS)); this.exp = Object.fromEntries(HERO.map(h => [h, whole(o.exp?.[h])]));
    this.wear = Object.fromEntries(HERO.map(h => { const w = o.wear?.[h] || {}; return [h, { w: this.gear[h].includes(w.w) ? w.w : '', c: this.charms.includes(w.c) ? w.c : '', m: MASTERY[h].map((s, i) => i < this.rank(h) && s.o.some(x => x.id === w.m?.[i]) ? w.m[i] : '') }]; }));
    this.had = Array.isArray(o.had) ? o.had.slice(-KEEP).map(String) : []; this.owed = (Array.isArray(o.owed) ? o.owed : []).filter(g => CLASSES[g?.cls] && Array.isArray(g.o) && g.o.length && g.o.every(id => this.thing(g.cls, id)));
  }
  keep() { this.store.set('kits', { gear: this.gear, charms: this.charms, exp: this.exp, wear: this.wear, had: this.had, owed: this.owed }); }
  rank(h) { return STEPS.filter(n => this.exp[h] >= n).length; }
  thing(h, id) { return GEAR[h].find(x => x.id === id) || CHARMS.find(x => x.id === id); }
  /** the number the world knows it by */
  code(h) { const w = this.wear[h]; if (!w) return 0; return pack({ w: GEAR[h].findIndex(x => x.id === w.w) + 1, c: CHARMS.findIndex(x => x.id === w.c) + 1, m: MASTERY[h].map((s, i) => s.o.findIndex(x => x.id === w.m[i]) + 1) }); }
  /** the same fight, or the same chest, gives once: an adventure can be gone on with from before it */
  once(key) { if (this.had.includes(key)) return false; this.had.push(key); this.had = this.had.slice(-KEEP); return true; }
  /** what was learned in a fight that was won. Gives how much, and whether a new step was reached */
  learn(h, n, key) { if (!(n > 0) || !this.once(key)) return { n: 0, up: false }; const was = this.rank(h); this.exp[h] += Math.round(n); this.keep(); return { n: Math.round(n), up: this.rank(h) > was }; }
  /** something was found: two things to choose from, none of which one has. It is owed until it is chosen, even if the game is closed in between */
  gift(h, from, key) {
    if (!this.once(key)) return null; const waits = this.owed.flatMap(g => g.o), left = l => l.map(x => x.id).filter(id => !this.gear[h].includes(id) && !this.charms.includes(id) && !waits.includes(id)), arms = left(GEAR[h]), charms = left(CHARMS), l = from === 'guardian' ? arms.length ? arms : charms : charms.length ? charms : arms;
    if (!l.length) { this.exp[h] += 20; this.keep(); return { cls: h, o: [] }; } const o = []; while (l.length && o.length < 2) o.push(l.splice(Math.floor(this.dice() * l.length), 1)[0]); const g = { cls: h, from, o }; this.owed.push(g); this.keep(); return g;
  }
  /** one of the two is chosen, and put on */
  take(id) { const g = this.owed[0]; if (!g || !g.o.includes(id)) return false; this.owed.shift(); if (GEAR[g.cls].some(x => x.id === id)) { this.gear[g.cls].push(id); this.wear[g.cls].w = id; } else { this.charms.push(id); this.wear[g.cls].c = id; } this.keep(); return true; }
  /** the lines of the page: like those of the settings (js/ui/settings.js), so that the same hands can work them */
  rows(h) {
    const w = this.wear[h], say = x => x ? [x.d, x.c].filter(Boolean).join(' ') : '';
    return [
      { k: 'w', n: 'Weapon', s: `${this.gear[h].length} of ${GEAR[h].length} found`, v: w.w, o: [['', FIRST[h]], ...GEAR[h].filter(x => this.gear[h].includes(x.id)).map(x => [x.id, x.n])], d: v => say(GEAR[h].find(x => x.id === v)) || (this.gear[h].length ? 'What they came with. It gives nothing, and takes nothing.' : 'What they came with. The guardian of the ruin keeps others.') },
      { k: 'c', n: 'Charm', s: `${this.charms.length} of ${CHARMS.length} found`, v: w.c, o: [['', 'None'], ...CHARMS.filter(x => this.charms.includes(x.id)).map(x => [x.id, x.n])], d: v => say(CHARMS.find(x => x.id === v)) || (this.charms.length ? 'Every hero can wear one.' : 'Somebody hid a chest in the grove, east of the road.') },
      ...MASTERY[h].map((s, i) => this.rank(h) > i ? { k: 'm' + i, n: s.n, v: w.m[i], o: [['', 'As it was'], ...s.o.map(x => [x.id, x.n])], d: v => s.o.find(x => x.id === v)?.d || `Two other ways to do it: ${s.o.map(x => x.n).join(', or ')}.` } : { k: 'm' + i, n: s.n, no: `Mastery ${STEPS[i]}`, d: () => `Comes with mastery ${STEPS[i]}: ${s.o.map(x => x.n).join(', or ')}.` })];
  }
  put(h, k, v) { const w = this.wear[h], r = this.rows(h).find(r => r.k === k); if (!r?.o?.some(q => q[0] === v)) return false; if (k[0] === 'm') w.m[+k[1]] = v; else w[k] = v; this.keep(); return true; }
  /** how far on the way to the last step, and what the next one asks for */
  road(h) { const n = this.exp[h]; return { n, next: STEPS[this.rank(h)] || 0, part: Math.min(1, n / STEPS.at(-1)), marks: STEPS.slice(0, -1).map(s => s / STEPS.at(-1)) }; }
}
